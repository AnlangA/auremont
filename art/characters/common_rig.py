"""Shared character sculpting, Subsurf, rigging, PBR material, and animation library
for Auremont (Blender 5.0.1).

Coordinate convention (Blender space):
- 1 unit = 1 metre
- +Z up, -Y front (character faces -Y), +X character's left, -X character's right
- Feet soles rest cleanly at Z = 0.0
- Root bone at origin (0, 0, 0)

glTF export convention:
- export_yup=True  -> Blender (X, Y, Z) maps to glTF (X, Z, -Y), so feet at Y=0, front +Z
- export_def_bones=False -> unweighted Socket_* nodes are preserved in the exported glTF
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import bpy
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector


CORE_BONES = [
    "Root",
    "Hips",
    "Spine",
    "Chest",
    "Neck",
    "Head",
    "Shoulder.L",
    "UpperArm.L",
    "LowerArm.L",
    "Hand.L",
    "Shoulder.R",
    "UpperArm.R",
    "LowerArm.R",
    "Hand.R",
    "Thigh.L",
    "Shin.L",
    "Foot.L",
    "Toe.L",
    "Thigh.R",
    "Shin.R",
    "Foot.R",
    "Toe.R",
]

SOCKET_BONES = [
    "Socket_RightHand",
    "Socket_LeftHand",
    "Socket_ChestFront",
    "Socket_HeadTop",
]


def reset_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.use_global_undo = False
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    return scene


def srgb_to_linear(c: Tuple[float, ...]) -> Tuple[float, float, float, float]:
    def conv(v: float) -> float:
        return ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92

    r, g, b = conv(c[0]), conv(c[1]), conv(c[2])
    a = c[3] if len(c) > 3 else 1.0
    return (r, g, b, a)


def hex_rgba(hex_str: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    s = hex_str.lstrip("#")
    r = int(s[0:2], 16) / 255.0
    g = int(s[2:4], 16) / 255.0
    b = int(s[4:6], 16) / 255.0
    return srgb_to_linear((r, g, b, alpha))


def make_pbr_material(
    name: str,
    color: Tuple[float, float, float, float] | str,
    *,
    metallic: float = 0.0,
    roughness: float = 0.5,
    coat: float = 0.0,
    coat_roughness: float = 0.15,
    sheen: float = 0.0,
    sheen_roughness: float = 0.5,
    emission: Optional[Tuple[float, float, float, float] | str] = None,
    emission_strength: float = 0.0,
    double_sided: bool = False,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    rgba = hex_rgba(color) if isinstance(color, str) else color
    mat.diffuse_color = rgba
    mat.metallic = metallic
    mat.roughness = roughness
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = coat_roughness
        if "Sheen Weight" in bsdf.inputs:
            bsdf.inputs["Sheen Weight"].default_value = sheen
            bsdf.inputs["Sheen Roughness"].default_value = sheen_roughness
        if emission is not None and emission_strength > 0.0:
            em = hex_rgba(emission) if isinstance(emission, str) else emission
            bsdf.inputs["Emission Color"].default_value = em
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def _assign_clean_box_uvs(me: bpy.types.Mesh) -> None:
    """Assigns 100% continuous UVs with zero seams across adjacent faces."""
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv_layer = me.uv_layers.active.data
    verts = me.vertices
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = verts[me.loops[li].vertex_index].co
            uv_layer[li].uv = ((co.x + co.y * 0.41) * 1.5 + 0.5, (co.z + co.y * 0.23) * 1.5)


class PartSculptor:
    """Builds a single clean manifold sub-mesh part with optional Catmull-Clark Subsurf,
    outward-guaranteed normals, clean UVs, and semantic region tagging.
    """

    def __init__(self, region: str, materials: Sequence[bpy.types.Material]) -> None:
        self.region = region
        self.materials = materials
        self.bm = bmesh.new()
        self.crease_layer = self.bm.edges.layers.float.new("crease_edge")

    def _face(self, verts: Sequence[bmesh.types.BMVert], mat_idx: int) -> Optional[bmesh.types.BMFace]:
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mat_idx
        f.smooth = True
        return f

    def add_ring_loft(
        self,
        rings: Sequence[Sequence[Tuple[float, float, float]]],
        *,
        mat_idx: int = 0,
        cap_bottom: bool = True,
        cap_top: bool = True,
        crease_rings: Sequence[int] = (),
        crease_val: float = 0.75,
    ) -> List[bmesh.types.BMVert]:
        """Builds a watertight loft from explicit 3D vertex rings (all rings same length)."""
        if len(rings) < 2:
            return []
        seg = len(rings[0])
        rv: List[List[bmesh.types.BMVert]] = []
        all_v: List[bmesh.types.BMVert] = []
        for ri, ring in enumerate(rings):
            row = [self.bm.verts.new(p) for p in ring]
            rv.append(row)
            all_v.extend(row)

        for ri in range(len(rings) - 1):
            r0, r1 = rv[ri], rv[ri + 1]
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((r0[si], r0[sn], r1[sn], r1[si]), mat_idx)

        if cap_bottom:
            c = sum((Vector(p) for p in rings[0]), Vector()) / seg
            vc = self.bm.verts.new(c)
            all_v.append(vc)
            r0 = rv[0]
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((vc, r0[sn], r0[si]), mat_idx)

        if cap_top:
            c = sum((Vector(p) for p in rings[-1]), Vector()) / seg
            vc = self.bm.verts.new(c)
            all_v.append(vc)
            rt = rv[-1]
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((vc, rt[si], rt[sn]), mat_idx)

        # Apply edge creases on requested ring indices
        crease_set = set(crease_rings)
        for ri in crease_set:
            if 0 <= ri < len(rv):
                row = rv[ri]
                for si in range(seg):
                    e = self.bm.edges.get((row[si], row[(si + 1) % seg]))
                    if e is not None:
                        e[self.crease_layer] = crease_val
        return all_v

    def add_loft(
        self,
        rings: Sequence[Tuple[float, float, float, float, float]],
        *,
        seg: int = 16,
        cap_bottom: bool = True,
        cap_top: bool = True,
        mat_idx: int = 0,
        shape_fn: Optional[Callable[[float, float], Tuple[float, float, float]]] = None,
        crease_rings: Sequence[int] = (),
        crease_val: float = 0.75,
    ) -> List[bmesh.types.BMVert]:
        """rings: list of (z, rx, ry, cx, cy); shape_fn(angle, v_frac) -> (rx_mul, ry_mul, dz)."""
        ring_pts: List[List[Tuple[float, float, float]]] = []
        n_rings = len(rings)
        for ri, (z, rx, ry, cx, cy) in enumerate(rings):
            vf = ri / max(1, n_rings - 1)
            row: List[Tuple[float, float, float]] = []
            for si in range(seg):
                a = 2.0 * math.pi * si / seg
                dx = rx * math.cos(a)
                dy = ry * math.sin(a)
                dz = 0.0
                if shape_fn is not None:
                    mx, my, dz_off = shape_fn(a, vf)
                    dx *= mx
                    dy *= my
                    dz += dz_off
                row.append((cx + dx, cy + dy, z + dz))
            ring_pts.append(row)
        return self.add_ring_loft(
            ring_pts,
            mat_idx=mat_idx,
            cap_bottom=cap_bottom,
            cap_top=cap_top,
            crease_rings=crease_rings,
            crease_val=crease_val,
        )

    def add_ellipsoid(
        self,
        center: Tuple[float, float, float],
        radii: Tuple[float, float, float],
        *,
        seg_u: int = 16,
        seg_v: int = 10,
        mat_idx: int = 0,
        rot_euler: Optional[Tuple[float, float, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        cx, cy, cz = center
        rx, ry, rz = radii
        rot = Euler(rot_euler, "XYZ").to_matrix() if rot_euler else Matrix.Identity(3)
        created: List[bmesh.types.BMVert] = []

        def xform(lx: float, ly: float, lz: float) -> bmesh.types.BMVert:
            p = rot @ Vector((lx, ly, lz)) + Vector((cx, cy, cz))
            v = self.bm.verts.new(p)
            created.append(v)
            return v

        v_bot = xform(0.0, 0.0, -rz)
        v_top = xform(0.0, 0.0, rz)
        rings: List[List[bmesh.types.BMVert]] = []
        for iv in range(1, seg_v):
            phi = -0.5 * math.pi + math.pi * (iv / seg_v)
            cp, sp = math.cos(phi), math.sin(phi)
            row = [
                xform(rx * cp * math.cos(2.0 * math.pi * iu / seg_u), ry * cp * math.sin(2.0 * math.pi * iu / seg_u), rz * sp)
                for iu in range(seg_u)
            ]
            rings.append(row)

        for iu in range(seg_u):
            inext = (iu + 1) % seg_u
            self._face((v_bot, rings[0][inext], rings[0][iu]), mat_idx)
        for iv in range(len(rings) - 1):
            r0, r1 = rings[iv], rings[iv + 1]
            for iu in range(seg_u):
                inext = (iu + 1) % seg_u
                self._face((r0[iu], r0[inext], r1[inext], r1[iu]), mat_idx)
        rt = rings[-1]
        for iu in range(seg_u):
            inext = (iu + 1) % seg_u
            self._face((v_top, rt[iu], rt[inext]), mat_idx)
        return created

    def add_capsule(
        self,
        p0: Tuple[float, float, float],
        p1: Tuple[float, float, float],
        r0: float,
        r1: Optional[float] = None,
        *,
        seg: int = 12,
        cap_rings: int = 3,
        mat_idx: int = 0,
    ) -> List[bmesh.types.BMVert]:
        if r1 is None:
            r1 = r0
        a = Vector(p0)
        b = Vector(p1)
        axis = b - a
        if axis.length < 1e-6:
            return self.add_ellipsoid(p0, (r0, r0, r0), seg_u=seg, seg_v=cap_rings * 2, mat_idx=mat_idx)
        z_dir = axis.normalized()
        up = Vector((0, -1, 0)) if abs(z_dir.y) < 0.9 else Vector((1, 0, 0))
        x_dir = up.cross(z_dir).normalized()
        y_dir = z_dir.cross(x_dir).normalized()

        created: List[bmesh.types.BMVert] = []
        rings: List[List[bmesh.types.BMVert]] = []
        v_bot = self.bm.verts.new(a - z_dir * r0)
        created.append(v_bot)
        for ci in range(1, cap_rings + 1):
            ang = -0.5 * math.pi + 0.5 * math.pi * (ci / cap_rings)
            ca, sa = math.cos(ang), math.sin(ang)
            row = []
            for si in range(seg):
                th = 2.0 * math.pi * si / seg
                v = self.bm.verts.new(a + (x_dir * math.cos(th) + y_dir * math.sin(th)) * (r0 * ca) + z_dir * (r0 * sa))
                created.append(v)
                row.append(v)
            rings.append(row)
        for ci in range(0, cap_rings):
            ang = 0.5 * math.pi * (ci / cap_rings)
            ca, sa = math.cos(ang), math.sin(ang)
            row = []
            for si in range(seg):
                th = 2.0 * math.pi * si / seg
                v = self.bm.verts.new(b + (x_dir * math.cos(th) + y_dir * math.sin(th)) * (r1 * ca) + z_dir * (r1 * sa))
                created.append(v)
                row.append(v)
            rings.append(row)
        v_top = self.bm.verts.new(b + z_dir * r1)
        created.append(v_top)

        for si in range(seg):
            sn = (si + 1) % seg
            self._face((v_bot, rings[0][sn], rings[0][si]), mat_idx)
        for ri in range(len(rings) - 1):
            rA, rB = rings[ri], rings[ri + 1]
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((rA[si], rA[sn], rB[sn], rB[si]), mat_idx)
        rt = rings[-1]
        for si in range(seg):
            sn = (si + 1) % seg
            self._face((v_top, rt[si], rt[sn]), mat_idx)
        return created

    def add_tube(
        self,
        points_radii: Sequence[Tuple[Tuple[float, float, float], float, float]],
        *,
        seg: int = 12,
        cap_start: bool = True,
        cap_end: bool = True,
        mat_idx: int = 0,
    ) -> List[bmesh.types.BMVert]:
        pts = [Vector(p[0]) for p in points_radii]
        n = len(pts)
        if n < 2:
            return []
        created: List[bmesh.types.BMVert] = []
        rings: List[List[bmesh.types.BMVert]] = []
        prev_up = Vector((0, -1, 0))
        for i, (pt, rx, ry) in enumerate(points_radii):
            if i == 0:
                t = (pts[1] - pts[0]).normalized()
            elif i == n - 1:
                t = (pts[-1] - pts[-2]).normalized()
            else:
                t = (pts[i + 1] - pts[i - 1]).normalized()
            if t.length < 1e-6:
                t = Vector((0, 0, 1))
            if abs(t.dot(prev_up)) > 0.96:
                prev_up = Vector((1, 0, 0)) if abs(t.x) < 0.8 else Vector((0, 0, 1))
            side = t.cross(prev_up).normalized()
            up = side.cross(t).normalized()
            prev_up = up
            row = []
            c = Vector(pt)
            for si in range(seg):
                a = 2.0 * math.pi * si / seg
                v = self.bm.verts.new(c + side * (rx * math.cos(a)) + up * (ry * math.sin(a)))
                created.append(v)
                row.append(v)
            rings.append(row)

        for i in range(n - 1):
            r0, r1 = rings[i], rings[i + 1]
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((r0[si], r0[sn], r1[sn], r1[si]), mat_idx)

        if cap_start:
            vc = self.bm.verts.new(pts[0])
            created.append(vc)
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((vc, rings[0][sn], rings[0][si]), mat_idx)
        if cap_end:
            vc = self.bm.verts.new(pts[-1])
            created.append(vc)
            for si in range(seg):
                sn = (si + 1) % seg
                self._face((vc, rings[-1][si], rings[-1][sn]), mat_idx)
        return created

    def add_box(
        self,
        center: Tuple[float, float, float],
        size: Tuple[float, float, float],
        *,
        bevel: float = 0.0,
        crease: float = 0.0,
        mat_idx: int = 0,
        rot_euler: Optional[Tuple[float, float, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        ret = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = ret["verts"]
        sx, sy, sz = size
        rot = Euler(rot_euler, "XYZ").to_matrix() if rot_euler else Matrix.Identity(3)
        c = Vector(center)
        for v in verts:
            v.co = rot @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + c
        faces = list({f for v in verts for f in v.link_faces})
        for f in faces:
            f.material_index = mat_idx
            f.smooth = True
        if bevel > 0.0:
            edges = list({e for v in verts for e in v.link_edges})
            b_ret = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=2, profile=0.5, affect="EDGES")
            verts = [v for v in set(verts) | set(b_ret.get("verts", [])) if v.is_valid]
        if crease > 0.0:
            for e in {e for v in verts if v.is_valid for e in v.link_edges}:
                e[self.crease_layer] = crease
        return verts

    def add_thick_shell(
        self,
        u_steps: int,
        v_steps: int,
        pos_fn: Callable[[float, float], Tuple[float, float, float]],
        *,
        thickness: float = 0.024,
        mat_outer: int = 0,
        mat_inner: Optional[int] = None,
        wrap_u: bool = False,
        crease_border: bool = False,
    ) -> List[bmesh.types.BMVert]:
        """Creates a closed manifold shell with healthy thickness (>= 20mm avoids shadow-map acne)."""
        if mat_inner is None:
            mat_inner = mat_outer
        nu = u_steps if wrap_u else u_steps + 1
        pts: List[List[Vector]] = []
        for j in range(v_steps + 1):
            vf = j / v_steps
            pts.append([Vector(pos_fn(i / u_steps, vf)) for i in range(nu)])

        outer: List[List[bmesh.types.BMVert]] = []
        inner: List[List[bmesh.types.BMVert]] = []
        created: List[bmesh.types.BMVert] = []

        for j in range(v_steps + 1):
            row_o, row_i = [], []
            for i in range(nu):
                p = pts[j][i]
                ip = (i - 1) % nu if wrap_u else max(0, i - 1)
                inext = (i + 1) % nu if wrap_u else min(nu - 1, i + 1)
                jp = max(0, j - 1)
                jn = min(v_steps, j + 1)
                du = pts[j][inext] - pts[j][ip]
                dv = pts[jn][i] - pts[jp][i]
                nrm = du.cross(dv)
                nrm = nrm.normalized() if nrm.length > 1e-7 else Vector((0, 1, 0))
                vo = self.bm.verts.new(p + nrm * (0.5 * thickness))
                vi = self.bm.verts.new(p - nrm * (0.5 * thickness))
                created.extend((vo, vi))
                row_o.append(vo)
                row_i.append(vi)
            outer.append(row_o)
            inner.append(row_i)

        u_limit = nu if wrap_u else nu - 1
        for j in range(v_steps):
            for i in range(u_limit):
                inext = (i + 1) % nu
                self._face((outer[j][i], outer[j][inext], outer[j + 1][inext], outer[j + 1][i]), mat_outer)
                self._face((inner[j][i], inner[j + 1][i], inner[j + 1][inext], inner[j][inext]), mat_inner)

        for i in range(u_limit):
            inext = (i + 1) % nu
            self._face((outer[0][i], inner[0][i], inner[0][inext], outer[0][inext]), mat_outer)
            self._face((outer[v_steps][i], outer[v_steps][inext], inner[v_steps][inext], inner[v_steps][i]), mat_outer)

        if not wrap_u:
            for j in range(v_steps):
                self._face((outer[j][0], outer[j + 1][0], inner[j + 1][0], inner[j][0]), mat_outer)
                self._face((outer[j][nu - 1], inner[j][nu - 1], inner[j + 1][nu - 1], outer[j + 1][nu - 1]), mat_outer)

        if crease_border:
            for i in range(u_limit):
                inext = (i + 1) % nu
                for row in (outer[0], inner[0], outer[v_steps], inner[v_steps]):
                    e = self.bm.edges.get((row[i], row[inext]))
                    if e is not None:
                        e[self.crease_layer] = 0.65

        return created

    def build_object(
        self,
        name: str,
        *,
        subsurf_levels: int = 1,
        mirror_x: bool = False,
        flip_normals: bool = False,
    ) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        # Ensure every disconnected closed shell has positive signed volume (outward normals)
        self.bm.faces.ensure_lookup_table()
        visited = set()
        for f_seed in self.bm.faces:
            if f_seed in visited:
                continue
            comp = []
            stack = [f_seed]
            visited.add(f_seed)
            while stack:
                f = stack.pop()
                comp.append(f)
                for e in f.edges:
                    for fn in e.link_faces:
                        if fn not in visited:
                            visited.add(fn)
                            stack.append(fn)
            vol = 0.0
            for f in comp:
                vs = f.verts
                for i in range(1, len(vs) - 1):
                    vol += vs[0].co.dot(vs[i].co.cross(vs[i + 1].co))
            if vol < -1e-9:
                bmesh.ops.reverse_faces(self.bm, faces=comp)
        if flip_normals:
            bmesh.ops.reverse_faces(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.materials:
            me.materials.append(mat)
        for poly in me.polygons:
            poly.use_smooth = True
        me.validate(verbose=False)
        me.update()

        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)

        if mirror_x:
            mod_m = obj.modifiers.new("Mirror", "MIRROR")
            mod_m.use_axis = (True, False, False)
            mod_m.use_clip = True
            bpy.ops.object.modifier_apply(modifier=mod_m.name)

        if subsurf_levels > 0:
            mod_s = obj.modifiers.new("Subsurf", "SUBSURF")
            mod_s.levels = subsurf_levels
            mod_s.render_levels = subsurf_levels
            mod_s.use_creases = True
            bpy.ops.object.modifier_apply(modifier=mod_s.name)

        _assign_clean_box_uvs(obj.data)
        obj.data.update()
        obj["part_region"] = self.region
        return obj


class CharacterAssembler:
    """Assembles multiple individually sculpted & subdivided PartSculptor objects,
    assigns per-part normalized skin weights, and joins them cleanly into one mesh.
    """

    def __init__(self, materials: Sequence[bpy.types.Material]) -> None:
        self.materials = list(materials)
        self.parts: List[bpy.types.Object] = []

    def new_part(self, region: str) -> PartSculptor:
        return PartSculptor(region, self.materials)

    def add_part(self, obj: bpy.types.Object) -> bpy.types.Object:
        self.parts.append(obj)
        return obj

    def finalize_and_skin(
        self,
        mesh_name: str,
        arm_obj: bpy.types.Object,
        weight_fn: Callable[[Vector, int, str], Dict[str, float]],
        *,
        max_influences: int = 4,
    ) -> bpy.types.Object:
        # Snap lowest vertex across all parts to Z = 0.0 before skinning
        min_z = min(v.co.z for obj in self.parts for v in obj.data.vertices)
        if abs(min_z) > 1e-5:
            for obj in self.parts:
                for v in obj.data.vertices:
                    v.co.z -= min_z
                obj.data.update()

        bone_names = {b.name for b in arm_obj.data.bones if b.use_deform}
        for obj in self.parts:
            region = str(obj.get("part_region", "default"))
            me = obj.data
            vert_mat = [0] * len(me.vertices)
            for poly in me.polygons:
                for vi in poly.vertices:
                    vert_mat[vi] = poly.material_index

            vgroups: Dict[str, bpy.types.VertexGroup] = {}

            def get_vg(bname: str) -> bpy.types.VertexGroup:
                vg = vgroups.get(bname)
                if vg is None:
                    vg = obj.vertex_groups.new(name=bname)
                    vgroups[bname] = vg
                return vg

            for v in me.vertices:
                raw = weight_fn(v.co.copy(), vert_mat[v.index], region)
                items = [(k, float(w)) for k, w in raw.items() if k in bone_names and w > 1e-6]
                if not items:
                    items = [("Hips" if "Hips" in bone_names else next(iter(bone_names)), 1.0)]
                items.sort(key=lambda kv: kv[1], reverse=True)
                items = items[:max_influences]
                total = sum(w for _, w in items)
                if total <= 1e-9:
                    items = [(items[0][0], 1.0)]
                    total = 1.0
                for bname, w in items:
                    get_vg(bname).add([v.index], w / total, "REPLACE")

        # Join all parts cleanly into a single skinned mesh object
        bpy.ops.object.select_all(action="DESELECT")
        for obj in self.parts:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = self.parts[0]
        if len(self.parts) > 1:
            bpy.ops.object.join()
        joined = bpy.context.view_layer.objects.active
        joined.name = mesh_name
        joined.data.name = mesh_name
        joined.data.validate(verbose=False)
        _assign_clean_box_uvs(joined.data)
        joined.data.update()

        joined.parent = arm_obj
        mod = joined.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        mod.use_vertex_groups = True
        return joined


# Keep legacy MeshBuilder alias for dummy_swap compatibility
class MeshBuilder(PartSculptor):
    def __init__(self) -> None:
        super().__init__("default", ())
        self._region_map: Dict[str, int] = {"default": 0}
        self.region_names: List[str] = ["default"]
        self._vert_regions: List[int] = []
        self._cur_rid = 0

    def set_region(self, name: str) -> None:
        if name not in self._region_map:
            self._region_map[name] = len(self.region_names)
            self.region_names.append(name)
        self._cur_rid = self._region_map[name]

    def finalize(self, name: str, materials: Sequence[bpy.types.Material]) -> bpy.types.Object:
        self.materials = materials
        obj = self.build_object(name, subsurf_levels=0)
        obj["region_names"] = list(self.region_names)
        return obj


@dataclass
class BoneDef:
    name: str
    head: Tuple[float, float, float]
    tail: Tuple[float, float, float]
    parent: Optional[str] = None
    deform: bool = True
    align_forward: Tuple[float, float, float] = (0.0, -1.0, 0.0)


def default_humanoid_bones(
    *,
    height: float = 1.78,
    hips_z: float = 0.94,
    shoulder_w: float = 0.195,
    hip_w: float = 0.095,
    arm_len: Tuple[float, float, float] = (0.29, 0.25, 0.11),
    leg_len: Tuple[float, float] = (0.44, 0.42),
    extra_bones: Sequence[BoneDef] = (),
) -> List[BoneDef]:
    s = height / 1.78
    spine_z = hips_z + 0.14 * s
    chest_z = spine_z + 0.18 * s
    shoulder_z = chest_z + 0.14 * s
    neck_z = chest_z + 0.20 * s
    head_z = neck_z + 0.10 * s
    head_top_z = height

    u_arm, l_arm, hand_l = arm_len
    thigh_l, shin_l = leg_len
    knee_z = hips_z - thigh_l
    ankle_z = max(0.075 * s, knee_z - shin_l)

    bones = [
        BoneDef("Root", (0.0, 0.0, 0.0), (0.0, 0.0, 0.26 * s), None, deform=True),
        BoneDef("Hips", (0.0, 0.0, hips_z), (0.0, 0.0, spine_z), "Root", deform=True),
        BoneDef("Spine", (0.0, 0.0, spine_z), (0.0, 0.0, chest_z), "Hips", deform=True),
        BoneDef("Chest", (0.0, 0.0, chest_z), (0.0, 0.0, neck_z), "Spine", deform=True),
        BoneDef("Neck", (0.0, 0.0, neck_z), (0.0, 0.0, head_z), "Chest", deform=True),
        BoneDef("Head", (0.0, 0.0, head_z), (0.0, 0.0, head_top_z), "Neck", deform=True),
    ]

    for side_sign, suffix in ((1.0, ".L"), (-1.0, ".R")):
        sx = side_sign * shoulder_w
        sh_in = side_sign * (0.06 * s)
        el_x = sx + side_sign * 0.035 * s
        wr_x = el_x + side_sign * 0.020 * s
        el_z = shoulder_z - u_arm
        wr_z = el_z - l_arm
        hand_z = wr_z - hand_l
        bones.extend(
            [
                BoneDef(f"Shoulder{suffix}", (sh_in, 0.0, shoulder_z), (sx, 0.0, shoulder_z), "Chest", deform=True),
                BoneDef(f"UpperArm{suffix}", (sx, 0.0, shoulder_z), (el_x, 0.01 * s, el_z), f"Shoulder{suffix}", deform=True),
                BoneDef(f"LowerArm{suffix}", (el_x, 0.01 * s, el_z), (wr_x, -0.02 * s, wr_z), f"UpperArm{suffix}", deform=True),
                BoneDef(f"Hand{suffix}", (wr_x, -0.02 * s, wr_z), (wr_x, -0.03 * s, hand_z), f"LowerArm{suffix}", deform=True),
            ]
        )

        hx = side_sign * hip_w
        bones.extend(
            [
                BoneDef(f"Thigh{suffix}", (hx, 0.0, hips_z - 0.02 * s), (hx, -0.005 * s, knee_z), "Hips", deform=True),
                BoneDef(f"Shin{suffix}", (hx, -0.005 * s, knee_z), (hx, 0.005 * s, ankle_z), f"Thigh{suffix}", deform=True),
                BoneDef(f"Foot{suffix}", (hx, 0.005 * s, ankle_z), (hx, -0.10 * s, 0.02 * s), f"Shin{suffix}", deform=True),
                BoneDef(f"Toe{suffix}", (hx, -0.10 * s, 0.02 * s), (hx, -0.18 * s, 0.015 * s), f"Foot{suffix}", deform=True),
            ]
        )

    r_wr_x = -(shoulder_w + 0.055 * s)
    l_wr_x = +(shoulder_w + 0.055 * s)
    palm_z = shoulder_z - u_arm - l_arm - 0.055 * s
    bones.extend(
        [
            BoneDef("Socket_RightHand", (r_wr_x, -0.025 * s, palm_z), (r_wr_x, -0.125 * s, palm_z), "Hand.R", deform=False),
            BoneDef("Socket_LeftHand", (l_wr_x, -0.025 * s, palm_z), (l_wr_x, -0.125 * s, palm_z), "Hand.L", deform=False),
            BoneDef("Socket_ChestFront", (0.0, -0.15 * s, chest_z + 0.08 * s), (0.0, -0.25 * s, chest_z + 0.08 * s), "Chest", deform=False),
            BoneDef("Socket_HeadTop", (0.0, 0.0, head_top_z + 0.03 * s), (0.0, 0.0, head_top_z + 0.13 * s), "Head", deform=False),
        ]
    )

    bones.extend(extra_bones)
    return bones


def create_armature(name: str, bone_defs: Sequence[BoneDef]) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(name)
    arm_obj = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb_map: Dict[str, bpy.types.EditBone] = {}
    for bd in bone_defs:
        eb = arm_data.edit_bones.new(bd.name)
        eb.head = Vector(bd.head)
        eb.tail = Vector(bd.tail)
        eb.use_deform = bd.deform
        eb.use_connect = False
        eb.align_roll(Vector(bd.align_forward))
        eb_map[bd.name] = eb

    for bd in bone_defs:
        if bd.parent and bd.parent in eb_map:
            eb_map[bd.name].parent = eb_map[bd.parent]

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm_obj


def assign_weights(
    mesh_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    weight_fn: Callable[..., Dict[str, float]],
    *,
    max_influences: int = 4,
) -> None:
    bone_names = {b.name for b in arm_obj.data.bones if b.use_deform}
    vgroups: Dict[str, bpy.types.VertexGroup] = {}

    def get_vg(bname: str) -> bpy.types.VertexGroup:
        vg = vgroups.get(bname)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=bname)
            vgroups[bname] = vg
        return vg

    me = mesh_obj.data
    vert_mat = [0] * len(me.vertices)
    for poly in me.polygons:
        for vi in poly.vertices:
            vert_mat[vi] = poly.material_index

    import inspect
    takes_region = len(inspect.signature(weight_fn).parameters) >= 3
    for v in me.vertices:
        raw = weight_fn(v.co.copy(), vert_mat[v.index], "default") if takes_region else weight_fn(v.co.copy(), vert_mat[v.index])
        items = [(k, float(w)) for k, w in raw.items() if k in bone_names and w > 1e-6]
        if not items:
            items = [("Hips" if "Hips" in bone_names else next(iter(bone_names)), 1.0)]
        items.sort(key=lambda kv: kv[1], reverse=True)
        items = items[:max_influences]
        total = sum(w for _, w in items)
        if total <= 1e-9:
            items = [(items[0][0], 1.0)]
            total = 1.0
        for bname, w in items:
            get_vg(bname).add([v.index], w / total, "REPLACE")

    mesh_obj.parent = arm_obj
    mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True


def snap_feet_to_zero(mesh_obj: bpy.types.Object, arm_obj: bpy.types.Object) -> float:
    min_z = min(v.co.z for v in mesh_obj.data.vertices)
    if abs(min_z) > 1e-5:
        for v in mesh_obj.data.vertices:
            v.co.z -= min_z
        mesh_obj.data.update()
    return min_z


def _armature_quat_to_bone_local(arm_obj: bpy.types.Object, bone_name: str, q_arm: Quaternion) -> Quaternion:
    rest_rot = arm_obj.data.bones[bone_name].matrix_local.to_3x3().to_quaternion()
    return rest_rot.inverted() @ q_arm @ rest_rot


def _armature_vec_to_bone_local(arm_obj: bpy.types.Object, bone_name: str, v_arm: Vector) -> Vector:
    rest_rot = arm_obj.data.bones[bone_name].matrix_local.to_3x3()
    return rest_rot.inverted() @ v_arm


def _rot_xyz(rx: float = 0.0, ry: float = 0.0, rz: float = 0.0) -> Quaternion:
    return Euler((rx, ry, rz), "XYZ").to_quaternion()


def _smoothstep(a: float, b: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - a) / (b - a))) if b != a else 0.0
    return t * t * (3.0 - 2.0 * t)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _pose_reset(arm_obj: bpy.types.Object) -> None:
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def _apply_pose_dict(
    arm_obj: bpy.types.Object,
    rot_map: Dict[str, Tuple[float, float, float]],
    loc_map: Optional[Dict[str, Tuple[float, float, float]]] = None,
    bone_alias: Optional[Dict[str, str]] = None,
) -> None:
    _pose_reset(arm_obj)
    alias = bone_alias or {}
    for logical, (rx, ry, rz) in rot_map.items():
        bname = alias.get(logical, logical)
        if bname not in arm_obj.pose.bones:
            continue
        pb = arm_obj.pose.bones[bname]
        pb.rotation_quaternion = _armature_quat_to_bone_local(arm_obj, bname, _rot_xyz(rx, ry, rz))
    if loc_map:
        for logical, vec in loc_map.items():
            bname = alias.get(logical, logical)
            if bname not in arm_obj.pose.bones:
                continue
            pb = arm_obj.pose.bones[bname]
            pb.location = _armature_vec_to_bone_local(arm_obj, bname, Vector(vec))


def _insert_pose_keyframe(
    arm_obj: bpy.types.Object,
    frame: int,
    tracked_bones: Sequence[str],
) -> None:
    for bname in tracked_bones:
        pb = arm_obj.pose.bones.get(bname)
        if pb is None:
            continue
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        if bname in ("Hips", "PelvisCore", "J_Bip_C_Hips"):
            pb.keyframe_insert(data_path="location", frame=frame)


def build_standard_animations(
    arm_obj: bpy.types.Object,
    *,
    style: str = "knight",
    clip_names: Optional[Dict[str, str]] = None,
    bone_alias: Optional[Dict[str, str]] = None,
) -> List[str]:
    alias = bone_alias or {}
    names = {
        "idle": "idle",
        "walk": "walk",
        "run": "run",
        "jump": "jump",
        "greet": "greet",
        "gift_give": "gift_give",
        "gift_receive": "gift_receive",
        "dance": "dance",
        "protect": "protect",
        "mount": "mount",
    }
    if clip_names:
        names.update(clip_names)

    is_princess = style == "princess"
    is_sentinel = style == "sentinel"

    logical_candidates = CORE_BONES + [
        "Cape.01", "Cape.02", "Plume.01",
        "Ear.L.01", "Ear.L.02", "Ear.R.01", "Ear.R.02",
        "Skirt.F", "Skirt.B", "Skirt.L", "Skirt.R",
    ]
    tracked = []
    for c in logical_candidates:
        bn = alias.get(c, c)
        if bn in arm_obj.pose.bones and bn not in tracked:
            tracked.append(bn)

    def eval_idle(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        q = 2.0 * math.pi * t
        br = math.sin(q)
        sw = math.cos(q)
        arm_spread = 0.24 if is_princess else 0.16
        rot = {
            "Hips": (0.0, 0.0, 0.025 * sw),
            "Spine": (0.02 * br, 0.0, -0.015 * sw),
            "Chest": (-0.025 + 0.02 * br, 0.0, -0.015 * sw),
            "Neck": (0.01 * br, 0.0, 0.0),
            "Head": (0.02 - 0.015 * br, 0.02 * sw, 0.03 * math.sin(q)),
            "UpperArm.L": (0.04 + 0.02 * br, -arm_spread, 0.04),
            "LowerArm.L": (-0.28 - 0.03 * br, 0.0, 0.0),
            "Hand.L": (-0.05, 0.04, 0.0),
            "UpperArm.R": (0.04 - 0.02 * br, arm_spread, -0.04),
            "LowerArm.R": (-0.28 + 0.03 * br, 0.0, 0.0),
            "Hand.R": (-0.05, -0.04, 0.0),
            "Thigh.L": (-0.04, -0.03, 0.03),
            "Shin.L": (0.07, 0.0, 0.0),
            "Foot.L": (-0.03, 0.0, 0.0),
            "Thigh.R": (-0.04, 0.03, -0.03),
            "Shin.R": (0.07, 0.0, 0.0),
            "Foot.R": (-0.03, 0.0, 0.0),
            "Cape.01": (0.04 + 0.02 * br, 0.0, 0.0),
            "Cape.02": (0.03 + 0.03 * sw, 0.0, 0.0),
            "Plume.01": (-0.05 + 0.04 * br, 0.0, 0.03 * sw),
            "Ear.L.01": (-0.03 + 0.03 * br, -0.02, 0.0),
            "Ear.L.02": (-0.04 + 0.05 * sw, -0.02, 0.0),
            "Ear.R.01": (0.03 * br, 0.03, 0.0),
            "Ear.R.02": (0.05 * sw, 0.02, 0.0),
            "Skirt.F": (-0.04 - 0.015 * br, 0.0, 0.0),
            "Skirt.B": (0.05 + 0.015 * br, 0.0, 0.0),
            "Skirt.L": (0.0, -0.04 - 0.015 * br, 0.0),
            "Skirt.R": (0.0, 0.04 + 0.015 * br, 0.0),
        }
        loc = {"Hips": (0.004 * sw, 0.0, -0.004 + 0.003 * br)}
        return rot, loc

    def eval_gait(t: float, run: bool) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        q = 2.0 * math.pi * t
        s = math.sin(q)
        c = math.cos(q)
        bob = abs(s)
        k = 1.0 if run else 0.0
        stride = _lerp(0.46, 0.78, k) * (0.82 if is_princess and not run else 1.0)
        arm_swing = _lerp(0.40, 0.78, k)
        lean = _lerp(0.08, 0.22, k)

        def leg_angles(ph: float) -> Tuple[float, float, float]:
            ang = 2.0 * math.pi * ph
            swing = math.sin(ang)
            lift = max(0.0, math.cos(ang))
            thigh_x = -stride * swing - (0.14 * lift if run else 0.06 * lift)
            shin_x = 0.08 + _lerp(0.62, 1.08, k) * lift + (0.12 if swing < 0 else 0.0)
            foot_x = -0.18 * lift + 0.12 * swing
            return thigh_x, shin_x, foot_x

        tl, sl, fl = leg_angles(t)
        tr, sr, fr = leg_angles((t + 0.5) % 1.0)

        max_fwd = max(-tl, -tr, 0.0)
        max_bwd = max(tl, tr, 0.0)
        arm_spread = 0.26 if is_princess else 0.18
        rot = {
            "Hips": (lean * 0.35, 0.04 * c, -0.09 * s),
            "Spine": (lean * 0.4, -0.03 * c, 0.06 * s),
            "Chest": (lean * 0.5, -0.02 * c, 0.10 * s),
            "Neck": (-lean * 0.4, 0.0, -0.04 * s),
            "Head": (-lean * 0.5, 0.0, -0.05 * s),
            "UpperArm.L": (arm_swing * s + 0.06, -arm_spread - 0.06 * k, 0.05),
            "LowerArm.L": (-_lerp(0.45, 1.15, k) - 0.18 * max(0.0, -s), 0.0, 0.0),
            "Hand.L": (-0.08, 0.0, 0.0),
            "UpperArm.R": (-arm_swing * s + 0.06, arm_spread + 0.06 * k, -0.05),
            "LowerArm.R": (-_lerp(0.45, 1.15, k) - 0.18 * max(0.0, s), 0.0, 0.0),
            "Hand.R": (-0.08, 0.0, 0.0),
            "Thigh.L": (tl, -0.03, 0.02),
            "Shin.L": (sl, 0.0, 0.0),
            "Foot.L": (fl, 0.0, 0.0),
            "Thigh.R": (tr, 0.03, -0.02),
            "Shin.R": (sr, 0.0, 0.0),
            "Foot.R": (fr, 0.0, 0.0),
            "Cape.01": (0.28 + 0.22 * k + 0.08 * bob, 0.0, -0.08 * s),
            "Cape.02": (0.24 + 0.20 * k + 0.10 * c, 0.0, -0.10 * s),
            "Plume.01": (-0.16 - 0.18 * k + 0.08 * bob, 0.0, 0.05 * s),
            "Ear.L.01": (-0.08 - 0.10 * k + 0.08 * bob, -0.04, 0.0),
            "Ear.L.02": (-0.10 - 0.12 * k + 0.10 * c, 0.0, 0.0),
            "Ear.R.01": (-0.06 - 0.08 * k + 0.07 * bob, 0.05, 0.0),
            "Ear.R.02": (-0.06 + 0.10 * c, 0.04, 0.0),
            "Skirt.F": (-0.12 - 0.36 * max_fwd, 0.0, 0.0),
            "Skirt.B": (0.12 + 0.38 * max_bwd + 0.08 * k, 0.0, 0.0),
            "Skirt.L": (0.0, -0.08 - 0.04 * k - 0.03 * bob, 0.0),
            "Skirt.R": (0.0, 0.08 + 0.04 * k + 0.03 * bob, 0.0),
        }
        drop = _lerp(0.035, 0.085, k) * (1.0 - bob) + (0.045 if run else 0.02)
        loc = {"Hips": (0.02 * s, 0.0, -drop)}
        return rot, loc

    def eval_jump(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        arc = math.sin(math.pi * t)
        rot = {
            "Hips": (0.10 * arc, 0.0, 0.0),
            "Spine": (0.08 * arc, 0.0, 0.0),
            "Chest": (0.08 * arc, 0.0, 0.0),
            "Head": (-0.12 * arc, 0.0, 0.0),
            "UpperArm.L": (-0.65 * arc - 0.1, -0.55 * arc - 0.24, 0.0),
            "LowerArm.L": (-0.75 * arc - 0.2, 0.0, 0.0),
            "UpperArm.R": (-0.50 * arc - 0.1, 0.55 * arc + 0.24, 0.0),
            "LowerArm.R": (-0.65 * arc - 0.2, 0.0, 0.0),
            "Thigh.L": (-0.72 * arc - 0.1, -0.06, 0.0),
            "Shin.L": (1.10 * arc + 0.15, 0.0, 0.0),
            "Foot.L": (-0.25 * arc, 0.0, 0.0),
            "Thigh.R": (-0.38 * arc - 0.08, 0.06, 0.0),
            "Shin.R": (0.75 * arc + 0.12, 0.0, 0.0),
            "Foot.R": (-0.20 * arc, 0.0, 0.0),
            "Cape.01": (0.48 * arc + 0.15, 0.0, 0.0),
            "Cape.02": (0.35 * arc + 0.10, 0.0, 0.0),
            "Plume.01": (-0.25 * arc, 0.0, 0.0),
            "Ear.L.01": (-0.18 * arc, -0.05, 0.0),
            "Ear.L.02": (-0.22 * arc, 0.0, 0.0),
            "Ear.R.01": (-0.14 * arc, 0.05, 0.0),
            "Ear.R.02": (-0.16 * arc, 0.0, 0.0),
            "Skirt.F": (-0.30 * arc - 0.08, 0.0, 0.0),
            "Skirt.B": (0.28 * arc + 0.08, 0.0, 0.0),
            "Skirt.L": (0.0, -0.24 * arc - 0.08, 0.0),
            "Skirt.R": (0.0, 0.24 * arc + 0.08, 0.0),
        }
        loc = {"Hips": (0.0, 0.0, 0.16 * arc - 0.04 * (1.0 - arc))}
        return rot, loc

    def eval_greet(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        w = _smoothstep(0.0, 0.32, t) * (1.0 - _smoothstep(0.68, 1.0, t))
        if is_princess:
            rot = {
                "Hips": (0.08 * w, 0.0, -0.08 * w),
                "Spine": (0.12 * w, 0.0, 0.04 * w),
                "Chest": (0.16 * w, 0.0, 0.04 * w),
                "Neck": (-0.08 * w, 0.0, 0.0),
                "Head": (-0.06 * w, 0.14 * w, -0.08 * w),
                "UpperArm.L": (-0.16 * w, -0.44 * w - 0.22, 0.12 * w),
                "LowerArm.L": (-0.42 * w - 0.2, 0.0, 0.0),
                "Hand.L": (0.0, -0.25 * w, 0.0),
                "UpperArm.R": (-0.16 * w, 0.44 * w + 0.22, -0.12 * w),
                "LowerArm.R": (-0.42 * w - 0.2, 0.0, 0.0),
                "Hand.R": (0.0, 0.25 * w, 0.0),
                "Thigh.L": (-0.52 * w, -0.06, 0.04),
                "Shin.L": (0.98 * w, 0.0, 0.0),
                "Foot.L": (-0.42 * w, 0.0, 0.0),
                "Thigh.R": (0.16 * w, 0.08, -0.10 * w),
                "Shin.R": (0.48 * w, 0.0, 0.0),
                "Foot.R": (-0.32 * w, 0.0, 0.0),
                "Ear.L.01": (-0.06 * w, -0.06 * w, 0.0),
                "Ear.L.02": (-0.12 * w, -0.05 * w, 0.0),
                "Ear.R.01": (0.08 * w, 0.08 * w, 0.0),
                "Ear.R.02": (0.12 * w, 0.06 * w, 0.0),
                "Skirt.F": (-0.22 * w - 0.05, 0.0, 0.0),
                "Skirt.B": (0.18 * w + 0.05, 0.0, 0.0),
                "Skirt.L": (0.0, -0.18 * w - 0.05, 0.0),
                "Skirt.R": (0.0, 0.18 * w + 0.05, 0.0),
            }
            loc = {"Hips": (0.0, 0.0, -0.15 * w)}
            return rot, loc
        else:
            rot = {
                "Hips": (0.14 * w, 0.0, 0.0),
                "Spine": (0.24 * w, 0.0, 0.0),
                "Chest": (0.28 * w, 0.0, 0.0),
                "Neck": (-0.10 * w, 0.0, 0.0),
                "Head": (-0.06 * w, 0.0, 0.0),
                "UpperArm.R": (-0.42 * w, 0.18, 0.65 * w),
                "LowerArm.R": (-1.35 * w - 0.2, 0.0, 0.35 * w),
                "Hand.R": (-0.10, 0.0, 0.0),
                "UpperArm.L": (0.28 * w, -0.22 * w - 0.18, -0.25 * w),
                "LowerArm.L": (-0.52 * w - 0.2, 0.0, 0.0),
                "Thigh.L": (-0.12 * w, -0.04, 0.04),
                "Shin.L": (0.18 * w + 0.05, 0.0, 0.0),
                "Foot.L": (-0.08 * w, 0.0, 0.0),
                "Thigh.R": (0.04 * w, 0.04, -0.04),
                "Shin.R": (0.08 * w + 0.05, 0.0, 0.0),
                "Foot.R": (-0.08 * w, 0.0, 0.0),
                "Cape.01": (0.36 * w + 0.14, 0.0, 0.0),
                "Cape.02": (0.22 * w + 0.10, 0.0, 0.0),
                "Plume.01": (-0.18 * w, 0.0, 0.0),
            }
            loc = {"Hips": (0.0, 0.04 * w, -0.04 * w)}
            return rot, loc

    def eval_gift_give(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        w = _smoothstep(0.0, 0.28, t) * (1.0 - _smoothstep(0.75, 1.0, t))
        rot = {
            "Hips": (0.05 * w, 0.0, -0.10 * w),
            "Spine": (0.10 * w, 0.0, 0.08 * w),
            "Chest": (0.12 * w, 0.0, 0.10 * w),
            "Head": (0.04 * w, 0.04 * w, -0.06 * w),
            "UpperArm.R": (-1.18 * w, 0.18, 0.24 * w),
            "LowerArm.R": (-0.34 * w - 0.15, 0.0, 0.0),
            "Hand.R": (0.12 * w, 0.0, 0.0),
            "UpperArm.L": (0.10 * w, -0.24, -0.12 * w),
            "LowerArm.L": (-0.42 * w - 0.2, 0.0, 0.0),
            "Thigh.L": (0.14 * w, -0.04, 0.03),
            "Shin.L": (0.10 * w + 0.05, 0.0, 0.0),
            "Thigh.R": (-0.18 * w, 0.04, -0.03),
            "Shin.R": (0.24 * w + 0.05, 0.0, 0.0),
            "Foot.R": (-0.06 * w, 0.0, 0.0),
            "Cape.01": (0.22 * w + 0.12, 0.0, 0.0),
            "Cape.02": (0.14 * w + 0.08, 0.0, 0.0),
            "Skirt.F": (-0.15 * w - 0.04, 0.0, 0.0),
            "Skirt.B": (0.15 * w + 0.05, 0.0, 0.0),
            "Skirt.L": (0.0, -0.10 * w - 0.04, 0.0),
            "Skirt.R": (0.0, 0.10 * w + 0.04, 0.0),
        }
        loc = {"Hips": (0.0, -0.05 * w, -0.03 * w)}
        return rot, loc

    def eval_gift_receive(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        w = _smoothstep(0.0, 0.30, t) * (1.0 - _smoothstep(0.76, 1.0, t))
        bounce = math.sin(2.0 * math.pi * t) * w
        rot = {
            "Hips": (0.04 * w, 0.0, 0.06 * w),
            "Spine": (0.05 * w, 0.0, -0.04 * w),
            "Chest": (0.06 * w, 0.0, -0.04 * w),
            "Head": (-0.06 * w, 0.16 * w, 0.08 * w),
            "UpperArm.R": (-0.98 * w, 0.22, 0.34 * w),
            "LowerArm.R": (-0.82 * w - 0.2, 0.0, 0.0),
            "Hand.R": (0.10 * w, 0.0, 0.0),
            "UpperArm.L": (-0.64 * w, -0.22, -0.45 * w),
            "LowerArm.L": (-1.15 * w - 0.2, 0.0, 0.0),
            "Thigh.L": (-0.12 * w, -0.03, 0.03),
            "Shin.L": (0.22 * w + 0.05, 0.0, 0.0),
            "Thigh.R": (-0.10 * w, 0.03, -0.03),
            "Shin.R": (0.18 * w + 0.05, 0.0, 0.0),
            "Ear.L.01": (-0.10 * w + 0.06 * bounce, -0.04, 0.0),
            "Ear.L.02": (-0.14 * w + 0.08 * bounce, 0.0, 0.0),
            "Ear.R.01": (0.06 * w + 0.05 * bounce, 0.06, 0.0),
            "Ear.R.02": (0.08 * bounce, 0.04, 0.0),
            "Cape.01": (0.18 * w + 0.12, 0.0, 0.0),
            "Cape.02": (0.12 * w + 0.08, 0.0, 0.0),
            "Skirt.F": (-0.16 * w - 0.04, 0.0, 0.0),
            "Skirt.B": (0.14 * w + 0.05, 0.0, 0.0),
            "Skirt.L": (0.0, -0.12 * w - 0.04, 0.0),
            "Skirt.R": (0.0, 0.12 * w + 0.04, 0.0),
        }
        loc = {"Hips": (0.0, 0.0, -0.02 * w + 0.015 * abs(bounce))}
        return rot, loc

    def eval_dance(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        q = 2.0 * math.pi * t
        s = math.sin(q)
        c = math.cos(q)
        s2 = math.sin(2.0 * q)
        rot = {
            "Hips": (0.04, 0.08 * s, 0.22 * s),
            "Spine": (-0.04, -0.05 * s, 0.14 * c),
            "Chest": (-0.04 + 0.04 * abs(c), -0.06 * s, 0.16 * c),
            "Head": (0.04 * c, 0.10 * s, -0.12 * c),
            "UpperArm.L": (-0.75 - 0.25 * s, -0.68 - 0.15 * c, 0.24 * s),
            "LowerArm.L": (-0.52 - 0.20 * c, 0.0, 0.0),
            "UpperArm.R": (-0.88 + 0.22 * s, 0.56 + 0.15 * c, -0.20 * s),
            "LowerArm.R": (-0.64 + 0.18 * c, 0.0, 0.0),
            "Thigh.L": (-0.22 * max(0.0, s) - 0.08, -0.10 * (1.0 + s) * 0.5, 0.05),
            "Shin.L": (0.34 * abs(s) + 0.10, 0.0, 0.0),
            "Thigh.R": (-0.22 * max(0.0, -s) - 0.08, 0.10 * (1.0 - s) * 0.5, -0.05),
            "Shin.R": (0.34 * abs(c) + 0.10, 0.0, 0.0),
            "Cape.01": (0.28 + 0.12 * abs(s), 0.14 * s, -0.22 * s),
            "Cape.02": (0.24 + 0.14 * abs(c), 0.18 * c, -0.24 * c),
            "Plume.01": (-0.12, 0.08 * s, 0.10 * c),
            "Ear.L.01": (-0.08 + 0.06 * s2, -0.08 * s, 0.0),
            "Ear.L.02": (-0.12 + 0.08 * c, -0.06 * s, 0.0),
            "Ear.R.01": (0.06 * s2, 0.08 * s, 0.0),
            "Ear.R.02": (0.08 * c, 0.06 * s, 0.0),
            "Skirt.F": (-0.14 - 0.08 * abs(s), 0.0, 0.08 * s),
            "Skirt.B": (0.14 + 0.08 * abs(c), 0.0, 0.08 * s),
            "Skirt.L": (0.0, -0.12 - 0.08 * max(0.0, s), 0.08 * c),
            "Skirt.R": (0.0, 0.12 + 0.08 * max(0.0, -s), 0.08 * c),
        }
        loc = {"Hips": (0.08 * s, 0.0, -0.02 + 0.03 * abs(s2))}
        return rot, loc

    def eval_protect(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        w = _smoothstep(0.0, 0.25, t) * (1.0 - _smoothstep(0.75, 1.0, t))
        pulse = math.sin(2.0 * math.pi * t) * w
        if is_princess:
            rot = {
                "Hips": (0.0, 0.04 * pulse, -0.08 * w),
                "Chest": (-0.06 * w, 0.0, 0.08 * w),
                "Head": (-0.10 * w, 0.14 * w, 0.06 * w),
                "UpperArm.L": (-0.82 * w, -0.24, -0.40 * w),
                "LowerArm.L": (-1.30 * w - 0.2, 0.0, 0.0),
                "UpperArm.R": (-0.82 * w, 0.24, 0.40 * w),
                "LowerArm.R": (-1.30 * w - 0.2, 0.0, 0.0),
                "Thigh.L": (-0.12 * w, -0.04, 0.03),
                "Shin.L": (0.20 * w + 0.06, 0.0, 0.0),
                "Thigh.R": (-0.08 * w, 0.04, -0.03),
                "Shin.R": (0.14 * w + 0.06, 0.0, 0.0),
                "Ear.L.01": (-0.12 * w + 0.06 * pulse, -0.05, 0.0),
                "Ear.L.02": (-0.14 * w, 0.0, 0.0),
                "Ear.R.01": (0.06 * w + 0.05 * pulse, 0.05, 0.0),
                "Skirt.F": (-0.14 * w - 0.04, 0.0, 0.0),
                "Skirt.B": (0.14 * w + 0.05, 0.0, 0.0),
                "Skirt.L": (0.0, -0.10 * w - 0.04, 0.0),
                "Skirt.R": (0.0, 0.10 * w + 0.04, 0.0),
            }
            loc = {"Hips": (0.0, 0.0, 0.02 * abs(pulse))}
            return rot, loc
        else:
            rot = {
                "Hips": (0.08 * w, 0.0, 0.22 * w),
                "Spine": (0.06 * w, 0.0, -0.10 * w),
                "Chest": (0.04 * w, 0.0, -0.14 * w),
                "Head": (-0.04 * w, 0.0, 0.04 * w),
                "UpperArm.R": (-1.32 * w, 0.24 * w + 0.18, 0.18 * w),
                "LowerArm.R": (-0.88 * w - 0.2, 0.0, 0.0),
                "UpperArm.L": (-0.58 * w, -0.35 * w - 0.20, -0.35 * w),
                "LowerArm.L": (-1.05 * w - 0.2, 0.0, 0.0),
                "Thigh.L": (-0.36 * w, -0.14 * w - 0.04, 0.06),
                "Shin.L": (0.58 * w + 0.06, 0.0, 0.0),
                "Foot.L": (-0.20 * w, 0.0, 0.0),
                "Thigh.R": (0.28 * w, 0.14 * w + 0.04, -0.06),
                "Shin.R": (0.24 * w + 0.06, 0.0, 0.0),
                "Foot.R": (-0.20 * w, 0.0, 0.0),
                "Cape.01": (0.40 * w + 0.15, 0.10 * w, 0.0),
                "Cape.02": (0.28 * w + 0.10, 0.12 * w, 0.0),
                "Plume.01": (-0.18 * w, 0.0, 0.0),
            }
            loc = {"Hips": (0.0, 0.0, -0.09 * w)}
            return rot, loc

    def eval_mount(t: float) -> Tuple[Dict[str, Tuple[float, float, float]], Dict[str, Tuple[float, float, float]]]:
        q = 2.0 * math.pi * t
        br = math.sin(q)
        rot = {
            "Hips": (-0.06, 0.0, 0.0),
            "Spine": (0.08 + 0.02 * br, 0.0, 0.0),
            "Chest": (0.06, 0.0, 0.0),
            "UpperArm.L": (-0.42, -0.24, -0.15),
            "LowerArm.L": (-0.72, 0.0, 0.0),
            "UpperArm.R": (-0.42, 0.24, 0.15),
            "LowerArm.R": (-0.72, 0.0, 0.0),
            "Thigh.L": (-0.82, -0.46, 0.08),
            "Shin.L": (0.85, 0.0, 0.0),
            "Thigh.R": (-0.82, 0.46, -0.08),
            "Shin.R": (0.85, 0.0, 0.0),
            "Cape.01": (0.36 + 0.04 * br, 0.0, 0.0),
            "Cape.02": (0.26 + 0.05 * br, 0.0, 0.0),
            "Skirt.F": (-0.64, 0.0, 0.0),
            "Skirt.B": (0.32, 0.0, 0.0),
            "Skirt.L": (0.0, -0.48, 0.0),
            "Skirt.R": (0.0, 0.48, 0.0),
        }
        loc = {"Hips": (0.0, 0.0, -0.14 + 0.01 * br)}
        return rot, loc

    specs = [
        ("idle", 48, eval_idle),
        ("walk", 28, lambda t: eval_gait(t, False)),
        ("run", 20, lambda t: eval_gait(t, True)),
        ("jump", 24, eval_jump),
        ("greet", 48, eval_greet),
        ("gift_give", 48, eval_gift_give),
        ("gift_receive", 48, eval_gift_receive),
        ("dance", 56, eval_dance),
        ("protect", 48, eval_protect),
        ("mount", 32, eval_mount),
    ]

    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()

    created_names: List[str] = []
    for logical_key, n_frames, fn in specs:
        if is_sentinel and logical_key == "mount":
            continue
        act_name = names[logical_key]
        act = bpy.data.actions.new(name=act_name)
        act.use_fake_user = True
        arm_obj.animation_data.action = act

        frames = list(range(1, n_frames + 1, 2))
        if frames[-1] != n_frames:
            frames.append(n_frames)

        for fr in frames:
            t = (fr - 1) / max(1, n_frames - 1)
            rot_map, loc_map = fn(t)
            _apply_pose_dict(arm_obj, rot_map, loc_map, bone_alias=alias)
            _insert_pose_keyframe(arm_obj, fr, tracked)

        track = arm_obj.animation_data.nla_tracks.new()
        track.name = act_name
        strip = track.strips.new(act_name, 1, act)
        strip.name = act_name
        created_names.append(act_name)

    arm_obj.animation_data.action = None
    _pose_reset(arm_obj)
    return created_names


def _add_armature_quat_delta(
    arm_obj: bpy.types.Object,
    bone_name: str,
    delta_arm_quat: Quaternion,
) -> None:
    """Compose an armature-space quaternion rotation delta onto a pose bone's local rotation."""
    pb = arm_obj.pose.bones.get(bone_name)
    if pb is None:
        return
    pb.rotation_mode = "QUATERNION"
    local_delta = _armature_quat_to_bone_local(arm_obj, bone_name, delta_arm_quat)
    pb.rotation_quaternion = (local_delta @ pb.rotation_quaternion).normalized()


def _orthonormal_basis_from_axes(primary: Vector, secondary: Vector) -> Matrix:
    """Build a right-handed 3x3 basis matrix with columns (u, v, w) where u || primary."""
    u = primary.normalized()
    v = secondary - u * secondary.dot(u)
    if v.length < 1e-6:
        fallback = Vector((0.0, 1.0, 0.0)) if abs(u.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        v = fallback - u * fallback.dot(u)
    v.normalize()
    w = u.cross(v).normalized()
    return Matrix((u, v, w)).transposed()


def _set_bone_armature_aim(
    arm_obj: bpy.types.Object,
    bone_name: str,
    rest_dir: Vector,
    rest_front: Vector,
    target_dir: Vector,
    target_front: Vector,
) -> None:
    """Orient `bone_name` so its armature-space rest direction `rest_dir` maps to `target_dir`
    and its front reference `rest_front` aligns cleanly with `target_front`, compensating for
    its parent's current posed transform.
    """
    pb = arm_obj.pose.bones.get(bone_name)
    if pb is None:
        return
    b0 = _orthonormal_basis_from_axes(rest_dir, rest_front)
    b1 = _orthonormal_basis_from_axes(target_dir, target_front)
    d_world = b1 @ b0.transposed()

    if pb.parent is not None:
        d_parent = pb.parent.matrix.to_3x3() @ pb.parent.bone.matrix_local.to_3x3().inverted()
        d_rel = d_parent.inverted() @ d_world
    else:
        d_rel = d_world

    r_rest = pb.bone.matrix_local.to_3x3()
    r_local = r_rest.inverted() @ d_rel @ r_rest
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = r_local.to_quaternion().normalized()
    bpy.context.view_layer.update()


def _solve_two_bone_ik_armature(
    arm_obj: bpy.types.Object,
    upper_name: str,
    lower_name: str,
    end_name: str,
    target_arm: Vector,
    pole_dir_arm: Vector,
    rest_front_upper: Vector,
    rest_front_lower: Vector,
) -> Optional[Vector]:
    """Analytical 2-bone law-of-cosines IK solver in armature space (zero twist bugs)."""
    pb_u = arm_obj.pose.bones.get(upper_name)
    pb_l = arm_obj.pose.bones.get(lower_name)
    pb_e = arm_obj.pose.bones.get(end_name)
    if pb_u is None or pb_l is None or pb_e is None:
        return None

    b_u = arm_obj.data.bones[upper_name]
    b_l = arm_obj.data.bones[lower_name]
    b_e = arm_obj.data.bones[end_name]

    rest_u_dir = b_l.head_local - b_u.head_local
    rest_l_dir = b_e.head_local - b_l.head_local
    l1 = rest_u_dir.length
    l2 = rest_l_dir.length
    if l1 < 1e-4 or l2 < 1e-4:
        return None

    p0 = pb_u.head.copy()
    to_t = target_arm - p0
    dist = to_t.length
    min_d = abs(l1 - l2) + 0.012
    max_d = l1 + l2 - 0.008
    if dist < 1e-5:
        u_dir = rest_u_dir.normalized()
        dist = min_d
    else:
        u_dir = to_t / dist
        dist = max(min_d, min(max_d, dist))

    a = (l1 * l1 + dist * dist - l2 * l2) / (2.0 * dist)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))

    v_pole = pole_dir_arm - u_dir * pole_dir_arm.dot(u_dir)
    if v_pole.length < 1e-6:
        v_pole = rest_front_upper - u_dir * rest_front_upper.dot(u_dir)
    v_pole.normalize()

    mid_pt = p0 + u_dir * a + v_pole * h
    end_pt = p0 + u_dir * dist

    _set_bone_armature_aim(
        arm_obj,
        upper_name,
        rest_u_dir,
        rest_front_upper,
        mid_pt - p0,
        v_pole,
    )
    # Re-read exact posed lower head after upper bone update
    mid_actual = pb_l.head.copy()
    _set_bone_armature_aim(
        arm_obj,
        lower_name,
        rest_l_dir,
        rest_front_lower,
        end_pt - mid_actual,
        v_pole,
    )
    return mid_actual


def retarget_animation_library(
    arm_obj: bpy.types.Object,
    *,
    style: str = "knight",
    anim_lib_path: Optional[str] = None,
    clip_spec: Optional[List[Tuple[str, str, int, Optional[int]]]] = None,
) -> List[str]:
    """Retarget CC0 Quaternius AnimationLibrary_Godot_Standard.gltf clips onto target rig,
    adding dynamic secondary motion (Cape/Plume/Ears/Skirt) and expressive interaction poses.
    """
    from pathlib import Path

    if anim_lib_path is None:
        anim_lib_path = str(
            Path(__file__).resolve().parent
            / "sources"
            / "anim_lib"
            / "AnimationLibrary_Godot_Standard.gltf"
        )

    is_princess = style == "princess"
    is_vroid = ("J_Bip_C_Hips" in arm_obj.data.bones)

    before_objs = set(bpy.data.objects)
    before_acts = set(bpy.data.actions)
    before_meshes = set(bpy.data.meshes)
    before_arms = set(bpy.data.armatures)

    bpy.ops.import_scene.gltf(filepath=anim_lib_path)

    added_objs = [o for o in bpy.data.objects if o not in before_objs]
    src_acts = [a for a in bpy.data.actions if a not in before_acts]
    added_meshes = [m for m in bpy.data.meshes if m not in before_meshes]
    added_arms = [a for a in bpy.data.armatures if a not in before_arms]

    src_arm = next((o for o in added_objs if o.type == "ARMATURE"), None)
    assert src_arm is not None, f"No armature found in {anim_lib_path}"

    # Mapping ordered strictly parent-before-child so D_parent accumulates cleanly.
    if is_vroid:
        bone_map = [
            ("J_Bip_C_Hips", "DEF-hips"),
            ("J_Bip_C_Spine", "DEF-spine.001"),
            ("J_Bip_C_Chest", "DEF-spine.002"),
            ("J_Bip_C_UpperChest", "DEF-spine.003"),
            ("J_Bip_C_Neck", "DEF-neck"),
            ("J_Bip_C_Head", "DEF-head"),
            ("J_Bip_L_Shoulder", "DEF-shoulder.L"),
            ("J_Bip_L_UpperArm", "DEF-upper_arm.L"),
            ("J_Bip_L_LowerArm", "DEF-forearm.L"),
            ("J_Bip_L_Hand", "DEF-hand.L"),
            ("J_Bip_R_Shoulder", "DEF-shoulder.R"),
            ("J_Bip_R_UpperArm", "DEF-upper_arm.R"),
            ("J_Bip_R_LowerArm", "DEF-forearm.R"),
            ("J_Bip_R_Hand", "DEF-hand.R"),
            ("J_Bip_L_UpperLeg", "DEF-thigh.L"),
            ("J_Bip_L_LowerLeg", "DEF-shin.L"),
            ("J_Bip_L_Foot", "DEF-foot.L"),
            ("J_Bip_L_ToeBase", "DEF-toe.L"),
            ("J_Bip_R_UpperLeg", "DEF-thigh.R"),
            ("J_Bip_R_LowerLeg", "DEF-shin.R"),
            ("J_Bip_R_Foot", "DEF-foot.R"),
            ("J_Bip_R_ToeBase", "DEF-toe.R"),
        ]
        # Include finger curls so hands relax naturally instead of staying rigid T-pose
        for side_vrm, side_src in (("L", "L"), ("R", "R")):
            for v_pfx, s_pfx in (
                ("Index", "f_index"),
                ("Middle", "f_middle"),
                ("Ring", "f_ring"),
                ("Little", "f_pinky"),
                ("Thumb", "thumb"),
            ):
                for idx in (1, 2, 3):
                    bone_map.append((f"J_Bip_{side_vrm}_{v_pfx}{idx}", f"DEF-{s_pfx}.0{idx}.{side_src}"))
        hips_tgt_name = "J_Bip_C_Hips"
        thigh_l_name, thigh_r_name = "J_Bip_L_UpperLeg", "J_Bip_R_UpperLeg"
        shldr_l_name, shldr_r_name = "J_Bip_L_Shoulder", "J_Bip_R_Shoulder"
        uarm_l_name, larm_l_name, hand_l_name = "J_Bip_L_UpperArm", "J_Bip_L_LowerArm", "J_Bip_L_Hand"
        uarm_r_name, larm_r_name, hand_r_name = "J_Bip_R_UpperArm", "J_Bip_R_LowerArm", "J_Bip_R_Hand"
        spine_name, chest_name, neck_name, head_name = "J_Bip_C_Spine", "J_Bip_C_UpperChest", "J_Bip_C_Neck", "J_Bip_C_Head"
        mid_chest_name = "J_Bip_C_Chest"
        shin_l_name, shin_r_name = "J_Bip_L_LowerLeg", "J_Bip_R_LowerLeg"
        foot_l_name, foot_r_name = "J_Bip_L_Foot", "J_Bip_R_Foot"
        toe_l_name, toe_r_name = "J_Bip_L_ToeBase", "J_Bip_R_ToeBase"
    else:
        bone_map = [
            ("Hips", "DEF-hips"),
            ("Spine", "DEF-spine.001"),
            ("Chest", "DEF-spine.003"),
            ("Neck", "DEF-neck"),
            ("Head", "DEF-head"),
            ("Shoulder.L", "DEF-shoulder.L"),
            ("UpperArm.L", "DEF-upper_arm.L"),
            ("LowerArm.L", "DEF-forearm.L"),
            ("Hand.L", "DEF-hand.L"),
            ("Shoulder.R", "DEF-shoulder.R"),
            ("UpperArm.R", "DEF-upper_arm.R"),
            ("LowerArm.R", "DEF-forearm.R"),
            ("Hand.R", "DEF-hand.R"),
            ("Thigh.L", "DEF-thigh.L"),
            ("Shin.L", "DEF-shin.L"),
            ("Foot.L", "DEF-foot.L"),
            ("Toe.L", "DEF-toe.L"),
            ("Thigh.R", "DEF-thigh.R"),
            ("Shin.R", "DEF-shin.R"),
            ("Foot.R", "DEF-foot.R"),
            ("Toe.R", "DEF-toe.R"),
        ]
        hips_tgt_name = "Hips"
        thigh_l_name, thigh_r_name = "Thigh.L", "Thigh.R"
        shldr_l_name, shldr_r_name = "Shoulder.L", "Shoulder.R"
        uarm_l_name, larm_l_name, hand_l_name = "UpperArm.L", "LowerArm.L", "Hand.L"
        uarm_r_name, larm_r_name, hand_r_name = "UpperArm.R", "LowerArm.R", "Hand.R"
        spine_name, chest_name, neck_name, head_name = "Spine", "Chest", "Neck", "Head"
        mid_chest_name = "Chest"
        shin_l_name, shin_r_name = "Shin.L", "Shin.R"
        foot_l_name, foot_r_name = "Foot.L", "Foot.R"
        toe_l_name, toe_r_name = "Toe.L", "Toe.R"

    # Filter to valid bone pairs
    bone_map = [
        (tb, sb)
        for (tb, sb) in bone_map
        if tb in arm_obj.data.bones and sb in src_arm.data.bones
    ]

    src_world_3 = src_arm.matrix_world.to_3x3()
    tgt_world_3 = arm_obj.matrix_world.to_3x3()

    # Precompute T-pose -> rest-pose alignment for non-VRoid A-pose arm chain.
    align_map: Dict[str, Matrix] = {}
    if not is_vroid:
        for tb_name, sb_name in bone_map:
            if any(k in tb_name for k in ("UpperArm", "LowerArm", "Hand")):
                sb_rest = src_arm.data.bones[sb_name]
                tb_rest = arm_obj.data.bones[tb_name]
                s_dir = (src_world_3 @ (sb_rest.tail_local - sb_rest.head_local)).normalized()
                t_dir = (tgt_world_3 @ (tb_rest.tail_local - tb_rest.head_local)).normalized()
                if s_dir.length > 1e-4 and t_dir.length > 1e-4:
                    align_map[tb_name] = s_dir.rotation_difference(t_dir).to_matrix()

    src_hips_rest = src_arm.matrix_world @ src_arm.data.bones["DEF-hips"].head_local
    tgt_hips_rest = arm_obj.matrix_world @ arm_obj.data.bones[hips_tgt_name].head_local
    leg_scale = tgt_hips_rest.z / max(0.2, src_hips_rest.z)

    secondary_names = [
        "Cape.01", "Cape.02", "Plume.01", "Scabbard",
        "Ear.L.01", "Ear.L.02", "Ear.R.01", "Ear.R.02",
        "Skirt.F", "Skirt.B", "Skirt.L", "Skirt.R",
        "J_Sec_L_SkirtSide0", "J_Sec_R_SkirtSide0",
        "J_Sec_L_SkirtFront0", "J_Sec_R_SkirtFront0",
        "J_Sec_L_SkirtBack0", "J_Sec_R_SkirtBack0",
    ]
    tracked = [tb for tb, _ in bone_map] + [
        bn for bn in secondary_names if bn in arm_obj.pose.bones
    ]

    if src_arm.animation_data is None:
        src_arm.animation_data_create()
    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()

    def sample_src_into_target(src_clip_name: str, src_frame: float, *, zero_xy_drift: bool = False) -> None:
        act = bpy.data.actions.get(src_clip_name)
        assert act is not None, f"Missing CC0 source clip '{src_clip_name}'"
        src_arm.animation_data.action = act
        bpy.context.scene.frame_set(int(round(src_frame)))
        bpy.context.view_layer.update()

        d_tgt_map: Dict[str, Matrix] = {}
        for tb_name, sb_name in bone_map:
            sb = src_arm.pose.bones[sb_name]
            tb = arm_obj.pose.bones[tb_name]

            R_src_rest = src_world_3 @ sb.bone.matrix_local.to_3x3()
            R_src_pose = src_world_3 @ sb.matrix.to_3x3()
            D_world = R_src_pose @ R_src_rest.inverted()

            Q_align = align_map.get(tb_name)
            if Q_align is not None:
                D_world = D_world @ Q_align.inverted()

            parent_name = tb.parent.name if tb.parent else None
            D_parent = d_tgt_map.get(parent_name, Matrix.Identity(3))
            D_rel = D_parent.inverted() @ D_world

            R_tgt_rest = tgt_world_3 @ tb.bone.matrix_local.to_3x3()
            R_tgt_local = R_tgt_rest.inverted() @ D_rel @ R_tgt_rest

            tb.rotation_mode = "QUATERNION"
            tb.rotation_quaternion = R_tgt_local.to_quaternion().normalized()
            d_tgt_map[tb_name] = D_world

        # Hips root displacement scaled to target leg length
        src_hips_pose = src_arm.matrix_world @ src_arm.pose.bones["DEF-hips"].head
        disp_world = (src_hips_pose - src_hips_rest) * leg_scale
        if zero_xy_drift:
            disp_world.x = 0.0
            disp_world.y = 0.0
        arm_disp = tgt_world_3.inverted() @ disp_world
        arm_obj.pose.bones[hips_tgt_name].location = _armature_vec_to_bone_local(
            arm_obj, hips_tgt_name, arm_disp
        )

    def apply_secondary_motion(logical_key: str, t: float) -> None:
        q = 2.0 * math.pi * t
        s = math.sin(q)
        c = math.cos(q)
        is_fast = logical_key in ("run", "jump", "fall", "roll", "swim")

        if is_princess:
            # Measure approximate thigh forward swing & outward spread so Skirt never clips legs!
            def _leg_fwd_out(thigh_bn: str) -> Tuple[float, float]:
                pb = arm_obj.pose.bones.get(thigh_bn)
                if pb is None:
                    return 0.0, 0.0
                d_vec = (pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()) @ Vector((0.0, 0.0, -1.0))
                fwd = max(0.0, -d_vec.y)
                bwd = max(0.0, d_vec.y)
                return fwd, bwd

            fl_fwd, fl_bwd = _leg_fwd_out(thigh_l_name)
            fr_fwd, fr_bwd = _leg_fwd_out(thigh_r_name)
            max_fwd = max(fl_fwd, fr_fwd)
            max_bwd = max(fl_bwd, fr_bwd)

            skirt_f = -0.08 - 0.55 * max_fwd - (0.18 if logical_key == "mount" else 0.0)
            skirt_b = 0.08 + 0.45 * max_bwd + (0.28 if logical_key == "mount" else (0.12 if is_fast else 0.0))
            skirt_l = -0.08 - 0.14 * max_fwd - (0.42 if logical_key == "mount" else 0.0)
            skirt_r = 0.08 + 0.14 * max_fwd + (0.42 if logical_key == "mount" else 0.0)
            if logical_key == "dance":
                skirt_f -= 0.08 * abs(s)
                skirt_b += 0.08 * abs(c)
                skirt_l -= 0.06 * max(0.0, s)
                skirt_r += 0.06 * max(0.0, -s)

            for bn, ang_xyz in (
                ("Skirt.F", (skirt_f, 0.0, 0.04 * s if logical_key == "dance" else 0.0)),
                ("Skirt.B", (skirt_b, 0.0, 0.04 * s if logical_key == "dance" else 0.0)),
                ("Skirt.L", (0.0, skirt_l, 0.0)),
                ("Skirt.R", (0.0, skirt_r, 0.0)),
                ("J_Sec_L_SkirtSide0", (0.0, -0.05 - 0.12 * max_fwd - (0.36 if logical_key == "mount" else 0.0) - (0.05 * max(0.0, s) if logical_key == "dance" else 0.0), 0.0)),
                ("J_Sec_R_SkirtSide0", (0.0, 0.05 + 0.12 * max_fwd + (0.36 if logical_key == "mount" else 0.0) + (0.05 * max(0.0, -s) if logical_key == "dance" else 0.0), 0.0)),
                # SkirtFront/Back0 are children of UpperLeg in VRoid; drape smoothly over saddle & thighs on mount
                ("J_Sec_L_SkirtFront0", (-0.06 - 0.16 * max_fwd - (0.22 if logical_key == "mount" else 0.0), -0.06 if logical_key == "mount" else 0.0, 0.0)),
                ("J_Sec_R_SkirtFront0", (-0.06 - 0.16 * max_fwd - (0.22 if logical_key == "mount" else 0.0), 0.06 if logical_key == "mount" else 0.0, 0.0)),
                ("J_Sec_L_SkirtBack0", (0.06 + 0.22 * max_bwd + (0.72 if logical_key == "mount" else 0.0), -0.06 if logical_key == "mount" else 0.0, 0.0)),
                ("J_Sec_R_SkirtBack0", (0.06 + 0.22 * max_bwd + (0.72 if logical_key == "mount" else 0.0), 0.06 if logical_key == "mount" else 0.0, 0.0)),
                ("Ear.L.01", (-0.04 - (0.10 if is_fast else 0.0) + 0.04 * s, -0.02, 0.0)),
                ("Ear.L.02", (-0.06 - (0.12 if is_fast else 0.0) + 0.06 * c, -0.02, 0.0)),
                ("Ear.R.01", (0.02 + 0.04 * s - (0.06 if is_fast else 0.0), 0.03, 0.0)),
                ("Ear.R.02", (0.04 * c, 0.02, 0.0)),
            ):
                pb = arm_obj.pose.bones.get(bn)
                if pb is not None:
                    pb.rotation_mode = "QUATERNION"
                    pb.rotation_quaternion = _armature_quat_to_bone_local(arm_obj, bn, _rot_xyz(*ang_xyz))
        else:
            is_mount = logical_key in ("mount", "row")
            # On mount: Cape.01 sweeps cleanly over the saddle cantle, then Cape.02 curves
            # smoothly downward over the horse's hindquarters with clean croup clearance.
            cape_lift = 0.68 if is_mount else (0.28 if is_fast else (0.14 if logical_key in ("walk", "dance", "protect") else 0.05))
            cape2_lift = -0.28 if is_mount else (cape_lift * 0.8)
            scab_out = (0.22, -0.24, -0.06) if is_mount else (0.0, 0.0, 0.0)
            for bn, ang_xyz in (
                ("Cape.01", (cape_lift + (0.025 if is_mount else 0.04) * abs(s), 0.0, -(0.025 if is_mount else 0.04) * s)),
                ("Cape.02", (cape2_lift + 0.04 * c, 0.0, -(0.035 if is_mount else 0.06) * s)),
                ("Plume.01", (-0.06 - 0.14 * (1.0 if is_fast else 0.2) + 0.04 * s, 0.0, 0.03 * c)),
                ("Scabbard", scab_out),
            ):
                pb = arm_obj.pose.bones.get(bn)
                if pb is not None:
                    pb.rotation_mode = "QUATERNION"
                    pb.rotation_quaternion = _armature_quat_to_bone_local(arm_obj, bn, _rot_xyz(*ang_xyz))

    def paired_gesture(high_five: bool, t: float) -> None:
        """Blend from the idle clip into a shared palm contact or two overhead pumps."""
        weight = _smoothstep(0.03, 0.34, t) * (1.0 - _smoothstep(0.68, 0.98, t))
        if weight <= 0:
            return
        # Both clips reach their peak on the same frame for both rigs.
        if high_five:
            accent = _smoothstep(0.33, 0.50, t) * (1.0 - _smoothstep(0.50, 0.64, t))
        else:
            accent = math.sin(math.pi * _smoothstep(0.18, 0.82, t) * 2.0) ** 2
        lean = 0.15 * accent if high_five else -0.075 * accent
        _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(lean, 0, 0))
        _add_armature_quat_delta(arm_obj, head_name, _rot_xyz(-lean - 0.10 * weight, 0, 0))
        bpy.context.view_layer.update()
        for side, upper, lower, hand, tag in (
            (1, uarm_l_name, larm_l_name, hand_l_name, "L"),
            (-1, uarm_r_name, larm_r_name, hand_r_name, "R"),
        ):
            if high_five and (side > 0) != is_princess:
                continue
            pose = arm_obj.pose.bones
            original = {name: pose[name].rotation_quaternion.copy() for name in (upper, lower, hand)}
            if high_five:
                # Pair spacing is 0.76 m. Offset the wrist for palm thickness.
                wrist = Vector((side * (0.22 - 0.06 * accent), -0.18 - 0.185 * accent, 1.39 + 0.05 * accent))
                palm_axis = Vector((0, 0, 1))
                hand_back = Vector((0, 1, 0))
            else:
                wrist = pose[upper].head + Vector((side * 0.16, -0.13, 0.16 + 0.17 * accent))
                palm_axis = Vector((-side * 0.12, -0.25, 1))
                hand_back = Vector((side, 0, 0))
            _solve_two_bone_ik_armature(
                arm_obj, upper, lower, hand, wrist,
                Vector((side * 0.58, 0.32, -1.0)),
                Vector((0, 1, 0)), Vector((0, 1, 0)),
            )
            middle = arm_obj.data.bones.get(f"J_Bip_{tag}_Middle1")
            if middle:
                _set_bone_armature_aim(
                    arm_obj, hand, middle.head_local - pose[hand].bone.head_local,
                    Vector((0, 0, 1)), palm_axis, hand_back,
                )
                for finger in ("Index", "Middle", "Ring", "Little"):
                    for joint, angle in enumerate((0.95, 1.18, 0.72), 1):
                        name = f"J_Bip_{tag}_{finger}{joint}"
                        if name in pose:
                            curl = 0.0 if high_five else side * angle
                            target = _armature_quat_to_bone_local(arm_obj, name, _rot_xyz(0, curl, 0))
                            pose[name].rotation_quaternion = pose[name].rotation_quaternion.slerp(target, weight)
            for name, start in original.items():
                pose[name].rotation_quaternion = start.slerp(pose[name].rotation_quaternion, weight)

    def row_stroke(t: float) -> None:
        """Seat the rower facing aft. Grip positions follow the oarlocks in src/boat.rs."""
        bones = arm_obj.data.bones
        bench = bones[hips_tgt_name].head_local.z - 0.065
        up = Vector((0, 0, 1))
        forward = Vector((0, -1, 0))
        angle = math.tau * t
        # The hips hinge into the catch, then the back opens before the elbows
        # draw in. Counter-rotate the head to keep the gaze close to level.
        lean = 0.12 + 0.42 * math.cos(angle + 0.08)
        for bone, amount in (
            (hips_tgt_name, 0.60), (spine_name, 0.28), (chest_name, 0.12),
            (neck_name, -0.50), (head_name, -0.36),
        ):
            _add_armature_quat_delta(arm_obj, bone, _rot_xyz(amount * lean, 0, 0))
        bpy.context.view_layer.update()

        for side, thigh, shin, foot, toe in (
            (1, thigh_l_name, shin_l_name, foot_l_name, toe_l_name),
            (-1, thigh_r_name, shin_r_name, foot_r_name, toe_r_name),
        ):
            # Feet rest on the floorboards throughout the drive and recovery.
            leg = (bones[thigh].head_local - bones[shin].head_local).length
            leg += (bones[shin].head_local - bones[foot].head_local).length
            ankle = Vector((0.11 * side, -0.81 * leg, bench - 0.39 + bones[foot].head_local.z))
            _solve_two_bone_ik_armature(
                arm_obj, thigh, shin, foot, ankle, Vector((0.02 * side, 0, 1)), forward, forward,
            )
            if toe in bones:
                direction = bones[toe].head_local - bones[foot].head_local
                _set_bone_armature_aim(arm_obj, foot, direction, up, direction, up)

        # Blender -Y becomes boat-local +Z. The rigid inboard shaft measures
        # 0.76 m from the lock to the centre of each closed hand.
        rise = 0.155 + 0.132 * math.sin(angle)
        sweep = 0.21 * math.cos(angle)
        reach = math.sqrt(0.76 ** 2 - rise ** 2 - sweep ** 2)
        for side, upper, lower, hand, tag, socket in (
            (1, uarm_l_name, larm_l_name, hand_l_name, "L", "Socket_LeftHand"),
            (-1, uarm_r_name, larm_r_name, hand_r_name, "R", "Socket_RightHand"),
        ):
            grip = Vector((side * (0.92 - reach), -0.34 - sweep, bench + 0.15 + rise))
            shaft = Vector((side * reach, sweep, -rise)).normalized()
            palm_dir = shaft.cross(up).normalized() * side
            hand_back = up - shaft * up.dot(shaft)
            # Solve the wrist from the desired palm contact, accounting for
            # each rig's own socket offset as the oar feathers.
            rest_dir = Vector((side, 0, 0))
            rest_contact = bones[socket].head_local - bones[hand].head_local
            rotation = _orthonormal_basis_from_axes(palm_dir, hand_back)
            rotation @= _orthonormal_basis_from_axes(rest_dir, up).transposed()
            wrist = grip - rotation @ rest_contact
            _solve_two_bone_ik_armature(
                arm_obj, upper, lower, hand, wrist, Vector((side * 0.66, 0.65, -0.74)),
                -forward, -forward,
            )
            _set_bone_armature_aim(arm_obj, hand, rest_dir, up, palm_dir, hand_back)
            for finger in ("Index", "Middle", "Ring", "Little"):
                for joint, curl in enumerate((0.96, 1.16, 0.82), 1):
                    name = f"J_Bip_{tag}_{finger}{joint}"
                    _add_armature_quat_delta(arm_obj, name, _rot_xyz(0, side * curl, 0))
            _add_armature_quat_delta(arm_obj, f"J_Bip_{tag}_Thumb1", _rot_xyz(-0.2, side * 0.63, -side * 0.5))

    def apply_interaction_overlay(logical_key: str, t: float) -> None:
        if logical_key == "row":
            row_stroke(t)
            return
        if logical_key in ("high_five", "cheer"):
            paired_gesture(logical_key == "high_five", t)
            return
        if logical_key == "mount":
            # Symmetric, anatomically accurate equestrian riding pose solved via analytical 2-bone IK
            # directly from clean rest pose (no contrapposto Idle_Loop hip twist!).
            # Coordinates match horse Socket_Saddle + manifest offsets:
            #   mount_seat_offset_z = +0.060m (seated deep in saddle pocket ahead of cantle)
            #   mount_seat_offset_y = -rest_hips_z + 0.065m (hips at Socket_Saddle.z + 0.065m)
            #   Stirrup tread rel_sock = (+-0.282, -0.072, -0.602)
            #   Rein grip rel_sock     = (+-0.094, -0.245, +0.247)
            q = 2.0 * math.pi * t
            br = math.sin(q)
            sw = math.cos(q)
            seat_back = 0.060
            hips_above_sock = 0.065
            rest_hips_z = float(arm_obj.data.bones[hips_tgt_name].head_local.z)
            sock_z_in_rider = rest_hips_z - hips_above_sock

            # 1. Poised equestrian torso (ear-shoulder-hip-heel alignment) + gentle living breath
            pb_h = arm_obj.pose.bones[hips_tgt_name]
            pb_h.location = _armature_vec_to_bone_local(
                arm_obj, hips_tgt_name, Vector((0.0, 0.0, 0.006 * br))
            )
            _add_armature_quat_delta(arm_obj, hips_tgt_name, _rot_xyz(0.035 + 0.012 * br, 0.0, 0.0))
            _add_armature_quat_delta(
                arm_obj,
                spine_name,
                _rot_xyz((0.030 if is_princess else 0.050) + 0.014 * br, 0.0, 0.0),
            )
            if mid_chest_name != chest_name and mid_chest_name in arm_obj.pose.bones:
                _add_armature_quat_delta(
                    arm_obj,
                    mid_chest_name,
                    _rot_xyz((0.005 if is_princess else 0.030) + 0.010 * br, 0.0, 0.0),
                )
            _add_armature_quat_delta(
                arm_obj,
                chest_name,
                _rot_xyz((-0.025 if is_princess else 0.025) + 0.012 * br, 0.0, 0.0),
            )
            _add_armature_quat_delta(arm_obj, neck_name, _rot_xyz(-0.045 - 0.010 * br, 0.0, 0.0))
            _add_armature_quat_delta(
                arm_obj,
                head_name,
                _rot_xyz((-0.025 if is_princess else -0.055) - 0.012 * br, 0.0, 0.014 * sw),
            )
            # Relaxed dropped shoulders (avoid hunched silhouette)
            _add_armature_quat_delta(arm_obj, shldr_l_name, _rot_xyz(0.0, 0.075, -0.05))
            _add_armature_quat_delta(arm_obj, shldr_r_name, _rot_xyz(0.0, -0.075, 0.05))
            bpy.context.view_layer.update()

            # 2. Analytical 2-bone IK for both legs: knees hug the +-0.255m saddle flaps snugly
            #    and boot insteps land squarely inside the stirrup arches on the treads!
            sole_h = max(0.06, float(arm_obj.data.bones[foot_l_name].head_local.z))
            # Stirrup tread in Idle sits at rel_sock = (+-0.282, -0.092, -0.614); place ankle
            # ~0.068m (Knight) / ~0.056m (Princess) behind the tread so the ball of the boot
            # sits squarely on the tread bar with the iron arch framing the instep cleanly.
            ball_ahead = 0.056 if is_princess else 0.068
            ankle_y = (-0.092 + ball_ahead) - seat_back
            ankle_z = sock_z_in_rider + (-0.598 + sole_h)
            knee_pole_x = 0.54 if is_princess else 0.36
            knee_pole_y = -math.sqrt(max(0.01, 1.0 - knee_pole_x * knee_pole_x))

            for sgn, u_bn, l_bn, f_bn, t_bn in (
                (1.0, thigh_l_name, shin_l_name, foot_l_name, toe_l_name),
                (-1.0, thigh_r_name, shin_r_name, foot_r_name, toe_r_name),
            ):
                ankle_tgt = Vector((sgn * 0.282, ankle_y, ankle_z))
                pole_leg = Vector((sgn * knee_pole_x, knee_pole_y, 0.0)).normalized()
                _solve_two_bone_ik_armature(
                    arm_obj,
                    u_bn,
                    l_bn,
                    f_bn,
                    ankle_tgt,
                    pole_leg,
                    Vector((0.0, -1.0, 0.0)),
                    Vector((0.0, -1.0, 0.0)),
                )
                # Orient boot: slight heels-down equestrian dorsiflexion (+7 deg toe up) + 8 deg turnout
                if f_bn in arm_obj.data.bones and t_bn in arm_obj.data.bones:
                    rest_f_dir = arm_obj.data.bones[t_bn].head_local - arm_obj.data.bones[f_bn].head_local
                    if rest_f_dir.length > 1e-4:
                        q_foot = Euler((-0.11, 0.0, sgn * 0.14), "XYZ").to_quaternion()
                        tgt_f_dir = q_foot @ rest_f_dir.normalized()
                        tgt_f_up = q_foot @ Vector((0.0, 0.0, 1.0))
                        _set_bone_armature_aim(
                            arm_obj,
                            f_bn,
                            rest_f_dir,
                            Vector((0.0, 0.0, 1.0)),
                            tgt_f_dir,
                            tgt_f_up,
                        )

            # 3. Analytical 2-bone IK for both arms: relaxed elbows by ribs, hands thumbs-up gripping reins!
            wrist_y = (-0.245 + 0.044) - seat_back
            wrist_z = sock_z_in_rider + 0.198 + 0.008 * br
            for sgn, ua_bn, la_bn, h_bn, side_tag in (
                (1.0, uarm_l_name, larm_l_name, hand_l_name, "L"),
                (-1.0, uarm_r_name, larm_r_name, hand_r_name, "R"),
            ):
                wrist_tgt = Vector((sgn * 0.104, wrist_y, wrist_z))
                elbow_pole = Vector((sgn * 0.32, 0.64, -0.70)).normalized()
                _solve_two_bone_ik_armature(
                    arm_obj,
                    ua_bn,
                    la_bn,
                    h_bn,
                    wrist_tgt,
                    elbow_pole,
                    Vector((0.0, 1.0, 0.0)),
                    Vector((0.0, 1.0, 0.0)),
                )
                # Hand orientation: thumbs on top, palms facing inward gripping the reins cleanly
                mid_f_bn = f"J_Bip_{side_tag}_Middle1"
                if is_vroid and h_bn in arm_obj.data.bones and mid_f_bn in arm_obj.data.bones:
                    rest_h_dir = arm_obj.data.bones[mid_f_bn].head_local - arm_obj.data.bones[h_bn].head_local
                    if rest_h_dir.length > 1e-4:
                        tgt_h_dir = Vector((-sgn * 0.22, -0.96, 0.12)).normalized()
                        tgt_h_back = Vector((sgn * 0.94, -0.15, 0.30)).normalized()
                        _set_bone_armature_aim(
                            arm_obj,
                            h_bn,
                            rest_h_dir,
                            Vector((0.0, 0.0, 1.0)),
                            tgt_h_dir,
                            tgt_h_back,
                        )
                    # Curl fingers naturally around the leather/ribbon rein
                    for pfx in ("Index", "Middle", "Ring", "Little"):
                        for idx, curl in ((1, 0.92), (2, 1.05), (3, 0.72)):
                            f_bone = f"J_Bip_{side_tag}_{pfx}{idx}"
                            pb_f = arm_obj.pose.bones.get(f_bone)
                            if pb_f is not None:
                                pb_f.rotation_mode = "QUATERNION"
                                pb_f.rotation_quaternion = _armature_quat_to_bone_local(
                                    arm_obj, f_bone, _rot_xyz(0.0, sgn * curl, 0.0)
                                )
                    for idx, angs in (
                        (1, (-0.18, sgn * 0.42, -sgn * 0.42)),
                        (2, (0.0, sgn * 0.38, -sgn * 0.22)),
                        (3, (0.0, sgn * 0.32, 0.0)),
                    ):
                        t_bone = f"J_Bip_{side_tag}_Thumb{idx}"
                        pb_t = arm_obj.pose.bones.get(t_bone)
                        if pb_t is not None:
                            pb_t.rotation_mode = "QUATERNION"
                            pb_t.rotation_quaternion = _armature_quat_to_bone_local(
                                arm_obj, t_bone, _rot_xyz(*angs)
                            )
            bpy.context.view_layer.update()
            return

        w = _smoothstep(0.0, 0.28, t) * (1.0 - _smoothstep(0.74, 1.0, t))
        if w <= 1e-4:
            return
        # Note: in VRoid T-pose (arms along +-X, palms down -Z), the anatomical elbow hinge
        # bends forearms forward (-Y) via local Z rotation: -Z for Left arm, +Z for Right arm!
        if logical_key == "greet":
            if is_princess:
                # Sweet royal curtsy & gentle friendly wave
                _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(0.14 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, chest_name, _rot_xyz(0.12 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, head_name, _rot_xyz(-0.06 * w, 0.12 * w, -0.05 * w))
                _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(-0.22 * w, -0.18 * w, -0.15 * w))
                _add_armature_quat_delta(arm_obj, larm_l_name, _rot_xyz(0.0, 0.0, -0.55 * w))
                _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-0.22 * w, 0.18 * w, 0.15 * w))
                _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 0.55 * w))
                _add_armature_quat_delta(arm_obj, thigh_l_name, _rot_xyz(-0.42 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, shin_l_name, _rot_xyz(0.78 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, thigh_r_name, _rot_xyz(0.12 * w, 0.0, -0.06 * w))
                _add_armature_quat_delta(arm_obj, shin_r_name, _rot_xyz(0.32 * w, 0.0, 0.0))
                pb_h = arm_obj.pose.bones[hips_tgt_name]
                pb_h.location += _armature_vec_to_bone_local(arm_obj, hips_tgt_name, Vector((0.0, 0.0, -0.12 * w)))
            else:
                # Chivalrous anime knight chest-salute + bow
                _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(0.20 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, chest_name, _rot_xyz(0.24 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, head_name, _rot_xyz(-0.10 * w, 0.0, 0.0))
                _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-0.52 * w, 0.0, 0.38 * w))
                _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 1.25 * w))
                _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(0.20 * w, -0.12 * w, -0.12 * w))
        elif logical_key == "gift_give":
            # Present the rose cleanly forward in right hand
            _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(0.08 * w, 0.0, 0.06 * w))
            _add_armature_quat_delta(arm_obj, chest_name, _rot_xyz(0.08 * w, 0.0, 0.06 * w))
            _add_armature_quat_delta(arm_obj, head_name, _rot_xyz(0.05 * w, 0.04 * w, -0.05 * w))
            _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-1.05 * w, 0.0, 0.24 * w))
            _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 0.30 * w))
        elif logical_key == "gift_receive":
            # Happy gentle lean & hands brought warmly toward heart/gift
            _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(0.06 * w, 0.0, -0.04 * w))
            _add_armature_quat_delta(arm_obj, chest_name, _rot_xyz(0.06 * w, 0.0, 0.0))
            _add_armature_quat_delta(arm_obj, head_name, _rot_xyz(-0.05 * w, 0.12 * w, 0.05 * w))
            _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-0.68 * w, 0.0, 0.25 * w))
            _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 0.95 * w))
            _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(-0.55 * w, 0.0, -0.25 * w))
            _add_armature_quat_delta(arm_obj, larm_l_name, _rot_xyz(0.0, 0.0, -1.05 * w))
        elif logical_key == "protect":
            if is_princess:
                # Princess clasps hands warmly near heart leaning gently beside/behind Knight
                _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(-0.06 * w, 0.0, 0.08 * w))
                _add_armature_quat_delta(arm_obj, head_name, _rot_xyz(-0.06 * w, 0.14 * w, 0.06 * w))
                _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(-0.62 * w, 0.0, -0.32 * w))
                _add_armature_quat_delta(arm_obj, larm_l_name, _rot_xyz(0.0, 0.0, -1.25 * w))
                _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-0.62 * w, 0.0, 0.32 * w))
                _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 1.25 * w))
            else:
                # Knight heroic protective shield/arm guard stance (distinct from Dance_Loop!)
                _add_armature_quat_delta(arm_obj, spine_name, _rot_xyz(0.08 * w, 0.0, -0.14 * w))
                _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(-0.68 * w, 0.0, -0.45 * w))
                _add_armature_quat_delta(arm_obj, larm_l_name, _rot_xyz(0.0, 0.0, -0.95 * w))
                _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-0.48 * w, 0.0, 0.22 * w))
                _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 0.55 * w))
        elif logical_key == "dance":
            # Lively open-arm waltz flair layered onto Dance_Loop so dance is unmistakably distinct
            q = 2.0 * math.pi * t
            sw = math.sin(q)
            _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(-0.45 - 0.18 * sw, 0.0, -0.25))
            _add_armature_quat_delta(arm_obj, larm_l_name, _rot_xyz(0.0, 0.0, -0.35 - 0.15 * sw))
            _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-0.55 + 0.18 * sw, 0.0, 0.25))
            _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 0.35 + 0.15 * sw))
        elif logical_key == "climb":
            # Rhythmic climbing arm pull + knee drive on top of Idle
            q = 2.0 * math.pi * t
            s = math.sin(q)
            _add_armature_quat_delta(arm_obj, uarm_l_name, _rot_xyz(-1.35 - 0.45 * s, 0.0, 0.08))
            _add_armature_quat_delta(arm_obj, larm_l_name, _rot_xyz(0.0, 0.0, -0.85 + 0.35 * s))
            _add_armature_quat_delta(arm_obj, uarm_r_name, _rot_xyz(-1.35 + 0.45 * s, 0.0, -0.08))
            _add_armature_quat_delta(arm_obj, larm_r_name, _rot_xyz(0.0, 0.0, 0.85 - 0.35 * s))
            _add_armature_quat_delta(arm_obj, thigh_l_name, _rot_xyz(-0.58 + 0.42 * s, -0.06, 0.0))
            _add_armature_quat_delta(arm_obj, shin_l_name, _rot_xyz(0.88 - 0.32 * s, 0.0, 0.0))
            _add_armature_quat_delta(arm_obj, thigh_r_name, _rot_xyz(-0.58 - 0.42 * s, 0.06, 0.0))
            _add_armature_quat_delta(arm_obj, shin_r_name, _rot_xyz(0.88 + 0.32 * s, 0.0, 0.0))

    if clip_spec is None:
        clip_spec = [
            ("idle", "Idle_Loop", 30, None),
            ("walk", "Walk_Formal_Loop" if is_princess else "Walk_Loop", 32, None),
            ("run", "Jog_Fwd_Loop", 22, None),
            ("jump", "Jump_Loop", 24, None),
            ("fall", "Jump_Loop", 24, None),
            ("roll", "Roll", 28, None),
            ("climb", "Idle_Loop", 28, None),
            ("swim", "Swim_Fwd_Loop", 28, None),
            ("mount", "Idle_Loop", 24, None),
            ("greet", "Idle_Loop", 40, None),
            ("gift_give", "Idle_Loop", 40, None),
            ("gift_receive", "Idle_Loop", 40, None),
            ("dance", "Dance_Loop", 24, None),
            ("protect", "Idle_Loop" if is_princess else "Sword_Idle", 32, None),
            ("high_five", "Idle_Loop", 49, None),
            ("cheer", "Idle_Loop", 61, None),
            ("row", "Idle_Loop", 49, None),
        ]

    # Disable NLA evaluation while authoring individual actions so previously pushed
    # strips (e.g. horizontal `swim`) can never bleed into frame 1 of subsequent clips
    # like `mount` when view_layer.update() runs on a freshly created action.
    arm_obj.animation_data.use_nla = False
    created_actions: List[Tuple[str, bpy.types.Action]] = []
    for logical_key, src_clip_name, n_out_frames, _ in clip_spec:
        src_act = bpy.data.actions[src_clip_name]
        f0, f1 = float(src_act.frame_range[0]), float(src_act.frame_range[1])

        act = bpy.data.actions.new(name=logical_key)
        act.use_fake_user = True
        arm_obj.animation_data.action = act
        bpy.context.view_layer.update()

        # Sample at 2-frame intervals (plus final frame) for crisp smooth glTF export
        frames = list(range(1, n_out_frames + 1, 2))
        if frames[-1] != n_out_frames:
            frames.append(n_out_frames)

        for fr in frames:
            t = (fr - 1) / max(1, n_out_frames - 1)
            src_fr = f0 + t * (f1 - f0)
            _pose_reset(arm_obj)
            if logical_key not in ("mount", "row"):
                sample_src_into_target(
                    src_clip_name,
                    src_fr,
                    zero_xy_drift=(logical_key in ("walk", "run", "jump", "fall", "dance", "roll", "climb")),
                )
            apply_interaction_overlay(logical_key, t)
            apply_secondary_motion(logical_key, t)
            _insert_pose_keyframe(arm_obj, fr, tracked)

        created_actions.append((logical_key, act))

    arm_obj.animation_data.action = None
    arm_obj.animation_data.use_nla = True
    created_names: List[str] = []
    for logical_key, act in created_actions:
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = logical_key
        strip = track.strips.new(logical_key, 1, act)
        strip.name = logical_key
        created_names.append(logical_key)

    _pose_reset(arm_obj)

    # Clean up temporary source armature, mesh, and source actions
    for o in added_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in src_acts:
        if a.name not in created_names:
            bpy.data.actions.remove(a, do_unlink=True)
    for m in added_meshes:
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for ar in added_arms:
        if ar.users == 0:
            bpy.data.armatures.remove(ar)

    return created_names


def export_character_glb(arm_obj: bpy.types.Object, filepath: str) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    for child in arm_obj.children:
        child.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj

    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_def_bones=False,
        export_skins=True,
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_nla_strips=True,
        export_optimize_animation_size=False,
        export_tangents=False,
        export_apply=False,
    )


def save_blend(filepath: str) -> None:
    bpy.ops.wm.save_as_mainfile(filepath=filepath, compress=True)
