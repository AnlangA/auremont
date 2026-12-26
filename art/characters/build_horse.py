"""Build Auremont dual mount assets (.blend + .glb + manifest.json + registry.json)
based on CC0 Quaternius Ultimate Animated Animal Pack Horse.glb:
  1. warhorse        (Knight's Bay Warhorse -> art/characters/horse.blend, assets/mounts/warhorse/)
  2. princess_horse  (Princess's Sakura Pearl Steed -> art/characters/princess_horse.blend, assets/mounts/princess_horse/)

Both mounts scale cleanly to ~1.51m withers height in real meters (1u = 1m), ground hooves at
Z = 0.0 in AnimalArmature|Idle, preserve Socket_Saddle parented to Torso2 (use_deform = False)
with identical seat height/contour, and export the 4 NLA clips (Idle, Walk, Gallop, Gallop_Jump).

Run via:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P art/characters/build_horse.py
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import common_rig as rig  # noqa: E402


HORSE_GLB_PATH = HERE / "sources" / "horse" / "Horse.glb"
HORSE_SCALE_FACTOR = 0.43  # Scales ~3.51m unscaled withers -> ~1.51m real-world horse

KEPT_ANIMS = (
    "AnimalArmature|Idle",
    "AnimalArmature|Walk",
    "AnimalArmature|Gallop",
    "AnimalArmature|Gallop_Jump",
)


@dataclass(frozen=True)
class MountVariantSpec:
    variant_id: str
    role_key: str
    display_name: str
    display_name_zh: str
    blend_filename: str
    mesh_prefix: str
    coat_overrides: Dict[str, Tuple[Tuple[float, float, float, float], float, float]]
    cloth_main_hex: str
    cloth_trim_hex: str
    cloth_piping_hex: Optional[str]
    saddle_dark_hex: str
    saddle_warm_hex: str
    metal_stirrup_hex: str
    metal_bridle_hex: str
    bridle_strap_hex: str
    ribbon_hex: Optional[str] = None
    ribbon_knot_hex: Optional[str] = None
    add_princess_bows: bool = False


WARHORSE_SPEC = MountVariantSpec(
    variant_id="warhorse",
    role_key="knight",
    display_name="Bay Warhorse",
    display_name_zh="枣红战马",
    blend_filename="horse.blend",
    mesh_prefix="Warhorse",
    coat_overrides={
        "Main": (rig.hex_rgba("#7D3B1D"), 0.0, 0.72),        # Rich bay chestnut coat
        "Main_Light": (rig.hex_rgba("#A3552B"), 0.0, 0.70),  # Warm highlight muzzle/chest
        "Main_Dark": (rig.hex_rgba("#4A2110"), 0.0, 0.72),   # Deep bay points
        "Hair": (rig.hex_rgba("#1A1311"), 0.0, 0.76),        # Jet-black mane & tail
        "Muzzle": (rig.hex_rgba("#2B1C18"), 0.0, 0.68),      # Soft dark muzzle
        "Hooves": (rig.hex_rgba("#282320"), 0.0, 0.36),      # Satin dark hooves
        "Eye_Black": ((0.015, 0.015, 0.018, 1.0), 0.0, 0.14),
        "Eye_White": ((0.88, 0.87, 0.84, 1.0), 0.0, 0.28),
    },
    cloth_main_hex="#18305E",
    cloth_trim_hex="#D8AE48",
    cloth_piping_hex=None,
    saddle_dark_hex="#3B2113",
    saddle_warm_hex="#5C331B",
    metal_stirrup_hex="#9AA4B0",
    metal_bridle_hex="#D8AE48",
    bridle_strap_hex="#3B2113",
    ribbon_hex=None,
    ribbon_knot_hex=None,
    add_princess_bows=False,
)

PRINCESS_HORSE_SPEC = MountVariantSpec(
    variant_id="princess_horse",
    role_key="princess",
    display_name="Sakura Pearl Steed",
    display_name_zh="樱粉白马",
    blend_filename="princess_horse.blend",
    mesh_prefix="PrincessHorse",
    coat_overrides={
        "Main": (rig.hex_rgba("#F5F2EE"), 0.0, 0.64),        # Snowy pearl-white / warm ivory coat
        "Main_Light": (rig.hex_rgba("#FFFDFB"), 0.0, 0.62),  # Pure pearl-ivory highlights
        "Main_Dark": (rig.hex_rgba("#DDD7D2"), 0.0, 0.66),   # Soft warm-stone shading points
        "Hair": (rig.hex_rgba("#EADCC9"), 0.0, 0.68),        # Champagne-ivory mane & tail
        "Muzzle": (rig.hex_rgba("#E8BFC2"), 0.0, 0.64),      # Soft rose-blush muzzle
        "Hooves": (rig.hex_rgba("#A89C94"), 0.0, 0.34),      # Pearl-taupe satin hooves
        "Eye_Black": ((0.015, 0.015, 0.018, 1.0), 0.0, 0.12),
        "Eye_White": ((0.94, 0.92, 0.91, 1.0), 0.0, 0.24),
    },
    cloth_main_hex="#F49CB8",
    cloth_trim_hex="#FFF7FA",
    cloth_piping_hex="#E6B65C",
    saddle_dark_hex="#C49B82",
    saddle_warm_hex="#E8D8C8",
    metal_stirrup_hex="#E6B65C",
    metal_bridle_hex="#E6B65C",
    bridle_strap_hex="#EFE5DC",
    ribbon_hex="#EC6F99",
    ribbon_knot_hex="#F9B8CE",
    add_princess_bows=True,
)


def _scale_action_locations(act: bpy.types.Action, factor: float) -> None:
    """Scale all bone `.location` keyframes cleanly when baking armature scale to 1.0."""
    if hasattr(act, "layers"):
        for lyr in act.layers:
            for st in lyr.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith(".location"):
                            for kp in fc.keyframe_points:
                                kp.co.y *= factor
                                kp.handle_left.y *= factor
                                kp.handle_right.y *= factor
                            fc.update()
    elif hasattr(act, "fcurves"):
        for fc in act.fcurves:
            if fc.data_path.endswith(".location"):
                for kp in fc.keyframe_points:
                    kp.co.y *= factor
                    kp.handle_left.y *= factor
                    kp.handle_right.y *= factor
                fc.update()


def _refine_horse_materials(
    horse_mesh: bpy.types.Object,
    overrides: Dict[str, Tuple[Tuple[float, float, float, float], float, float]],
) -> None:
    """Fix Quaternius default Metallic=0.4 into natural fur, mane, hooves & glossy eyes."""
    for mat in horse_mesh.data.materials:
        if mat is None or not mat.use_nodes:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        if mat.name in overrides:
            rgba, met, rough = overrides[mat.name]
            bsdf.inputs["Base Color"].default_value = rgba
            bsdf.inputs["Metallic"].default_value = met
            bsdf.inputs["Roughness"].default_value = rough
        else:
            bsdf.inputs["Metallic"].default_value = 0.0
            bsdf.inputs["Roughness"].default_value = 0.68
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.30
        mat.blend_method = "OPAQUE"
        mat.use_backface_culling = True


def _sample_rest_back_profile(world_pts: List[Vector], y: float, half_w: float = 0.14) -> float:
    """Estimate top spine surface Z in world space around longitudinal coordinate `y`."""
    pts = [p for p in world_pts if abs(p.y - y) <= 0.14 and abs(p.x) <= half_w and p.z > 1.10]
    if pts:
        return max(p.z for p in pts)
    return 1.46


def _sample_rest_barrel_halfwidth(world_pts: List[Vector], y: float, z: float) -> float:
    """Estimate half-width |X| in world space at `(y, z)` so tack hugs cleanly without bloating."""
    pts = [abs(p.x) for p in world_pts if abs(p.y - y) <= 0.14 and abs(p.z - z) <= 0.14]
    if pts:
        return max(pts)
    return 0.23


def _add_oriented_satin_bow(
    p: rig.PartSculptor,
    center: Vector,
    normal: Vector,
    u_hint: Vector,
    scale: float,
    mat_ribbon: int,
    mat_knot: int,
) -> None:
    """Sculpt a tidy double-loop satin ribbon bow with central knot & trailing tails flush to `normal`."""
    n = normal.normalized()
    u_axis = u_hint - n * u_hint.dot(n)
    if u_axis.length < 1e-6:
        u_axis = Vector((1.0, 0.0, 0.0))
    u_axis.normalize()
    v_axis = n.cross(u_axis).normalized()
    rot_m = Matrix((u_axis, v_axis, n)).transposed()
    rot_e = tuple(rot_m.to_euler("XYZ"))

    knot_pos = center + n * (0.008 * scale)
    p.add_ellipsoid(
        tuple(knot_pos),
        (0.013 * scale, 0.012 * scale, 0.010 * scale),
        seg_u=12,
        seg_v=8,
        mat_idx=mat_knot,
        rot_euler=rot_e,
    )

    for sgn in (-1.0, 1.0):
        # Ribbon loop extending along +-u_axis with gentle upward arch along +n
        loop_rings = []
        for s in (0.14, 0.44, 0.78, 1.0):
            u = sgn * s * 0.048 * scale
            n_off = (0.009 + 0.007 * math.sin(math.pi * s)) * scale
            r_v = 0.015 * scale * (0.48 + 0.76 * math.sin(math.pi * s))
            r_n = 0.007 * scale * (0.55 + 0.65 * math.sin(math.pi * s))
            ring = []
            for k in range(12):
                ang = 2.0 * math.pi * k / 12
                local = Vector((u, r_v * math.cos(ang), n_off + r_n * math.sin(ang)))
                ring.append(tuple(center + rot_m @ local))
            loop_rings.append(ring)
        p.add_ring_loft(loop_rings, mat_idx=mat_ribbon)

        # Flowing ribbon tail angled diagonally downward along -v_axis
        tail_start = center + rot_m @ Vector((sgn * 0.010 * scale, -0.006 * scale, 0.007 * scale))
        tail_end = center + rot_m @ Vector((sgn * 0.029 * scale, -0.052 * scale, 0.006 * scale))
        p.add_capsule(
            tuple(tail_start),
            tuple(tail_end),
            0.0065 * scale,
            0.0050 * scale,
            seg=8,
            cap_rings=1,
            mat_idx=mat_ribbon,
        )


def _build_tack(
    arm_obj: bpy.types.Object,
    horse_mesh: bpy.types.Object,
    spec: MountVariantSpec,
) -> Tuple[List[bpy.types.Object], Vector]:
    """Construct saddlecloth, contoured saddle, girth strap, stirrups, bridle, and optional
    satin ribbon bow accents in world space, transform into `arm_obj` local space, skin cleanly
    (normalized weights <= 4), and return `(created_meshes, world_seat_pos)`.
    """
    mw = arm_obj.matrix_world.copy()
    inv_mw = mw.inverted()
    world_pts = [mw @ v.co for v in horse_mesh.data.vertices]

    cloth_trim_is_metallic = spec.cloth_piping_hex is None
    mats = [
        rig.make_pbr_material(f"{spec.mesh_prefix}_ClothMain", rig.hex_rgba(spec.cloth_main_hex), metallic=0.0, roughness=0.78, sheen=0.0 if cloth_trim_is_metallic else 0.18),
        rig.make_pbr_material(
            f"{spec.mesh_prefix}_ClothTrim",
            rig.hex_rgba(spec.cloth_trim_hex),
            metallic=0.85 if cloth_trim_is_metallic else 0.0,
            roughness=0.30 if cloth_trim_is_metallic else 0.72,
            sheen=0.0 if cloth_trim_is_metallic else 0.18,
        ),
        rig.make_pbr_material(f"{spec.mesh_prefix}_LeatherDark", rig.hex_rgba(spec.saddle_dark_hex), metallic=0.0, roughness=0.52),
        rig.make_pbr_material(f"{spec.mesh_prefix}_LeatherWarm", rig.hex_rgba(spec.saddle_warm_hex), metallic=0.0, roughness=0.46),
        rig.make_pbr_material(f"{spec.mesh_prefix}_StirrupMetal", rig.hex_rgba(spec.metal_stirrup_hex), metallic=0.88, roughness=0.28),
        rig.make_pbr_material(f"{spec.mesh_prefix}_BridleMetal", rig.hex_rgba(spec.metal_bridle_hex), metallic=0.88, roughness=0.26),
        rig.make_pbr_material(f"{spec.mesh_prefix}_BridleStrap", rig.hex_rgba(spec.bridle_strap_hex), metallic=0.0, roughness=0.50),
    ]
    M_CLOTH, M_TRIM, M_LEATH_D, M_LEATH_W, M_STIRRUP, M_BRIDLE_M, M_BRIDLE_S = range(7)

    if spec.cloth_piping_hex is not None:
        mats.append(rig.make_pbr_material(f"{spec.mesh_prefix}_ClothPiping", rig.hex_rgba(spec.cloth_piping_hex), metallic=0.85, roughness=0.26))
        M_PIPING = len(mats) - 1
    else:
        M_PIPING = M_TRIM

    if spec.ribbon_hex is not None:
        mats.append(rig.make_pbr_material(f"{spec.mesh_prefix}_SatinRibbon", rig.hex_rgba(spec.ribbon_hex), metallic=0.0, roughness=0.42, coat=0.14, sheen=0.25))
        M_RIBBON = len(mats) - 1
        knot_hex = spec.ribbon_knot_hex or spec.ribbon_hex
        mats.append(rig.make_pbr_material(f"{spec.mesh_prefix}_RibbonKnot", rig.hex_rgba(knot_hex), metallic=0.0, roughness=0.46, coat=0.10, sheen=0.22))
        M_KNOT = len(mats) - 1
    else:
        M_RIBBON = M_TRIM
        M_KNOT = M_TRIM

    created: List[bpy.types.Object] = []

    def skin_torso(obj: bpy.types.Object) -> None:
        for v in obj.data.vertices:
            v.co = inv_mw @ v.co
        obj.data.update()

        def wfn(co: Vector, _mi: int) -> Dict[str, float]:
            wco = mw @ co
            y = wco.y
            if y >= 0.31:
                t = max(0.0, min(1.0, (y - 0.31) / 0.31))
                return {"Back": t, "Torso": 1.0 - t}
            if y >= -0.04:
                t = max(0.0, min(1.0, (y + 0.04) / 0.35))
                return {"Torso": t, "Torso2": 1.0 - t}
            if y >= -0.44:
                t = max(0.0, min(1.0, (y + 0.44) / 0.40))
                return {"Torso2": t, "Torso3": 1.0 - t}
            return {"Torso3": 1.0}

        rig.assign_weights(obj, arm_obj, wfn, max_influences=4)
        created.append(obj)

    z_back_front = _sample_rest_back_profile(world_pts, -0.22)
    z_back_mid = _sample_rest_back_profile(world_pts, 0.00)
    z_back_rear = _sample_rest_back_profile(world_pts, 0.24)
    seat_y = -0.03
    seat_surface_z = z_back_mid + 0.036  # Identical seat height for Knight & Princess

    # 1. Unified Tailored Saddlecloth (single manifold shell with per-panel material assignment)
    pcloth = rig.PartSculptor("saddlecloth", mats)

    def cloth_pt(u: float, v: float, extra: float = 0.009) -> Tuple[float, float, float]:
        y = -0.30 + 0.64 * v
        z_top = _sample_rest_back_profile(world_pts, y, half_w=0.10)
        theta = (u - 0.5) * math.pi * 1.10  # +-99 deg arc around upper barrel
        bw = _sample_rest_barrel_halfwidth(world_pts, y, z_top - 0.20)
        rx = bw + extra
        rz = 0.255
        x = math.sin(theta) * rx
        z = (z_top - rz + extra) + math.cos(theta) * rz
        return (x, y, z)

    def cloth_normal(u: float) -> Vector:
        theta = (u - 0.5) * math.pi * 1.10
        return Vector((math.sin(theta), 0.0, math.cos(theta))).normalized()

    u_steps, v_steps = 20, 14
    thickness = 0.011
    c_pts = [[Vector(cloth_pt(i / u_steps, j / v_steps, 0.009)) for i in range(u_steps + 1)] for j in range(v_steps + 1)]
    outer_v: List[List[bmesh.types.BMVert]] = []
    inner_v: List[List[bmesh.types.BMVert]] = []
    for j in range(v_steps + 1):
        row_o, row_i = [], []
        for i in range(u_steps + 1):
            p = c_pts[j][i]
            ip, inext = max(0, i - 1), min(u_steps, i + 1)
            jp, jn = max(0, j - 1), min(v_steps, j + 1)
            du = c_pts[j][inext] - c_pts[j][ip]
            dv = c_pts[jn][i] - c_pts[jp][i]
            nrm = du.cross(dv)
            nrm = nrm.normalized() if nrm.length > 1e-7 else Vector((0, 1, 0))
            row_o.append(pcloth.bm.verts.new(p + nrm * (0.5 * thickness)))
            row_i.append(pcloth.bm.verts.new(p - nrm * (0.5 * thickness)))
        outer_v.append(row_o)
        inner_v.append(row_i)

    def panel_mat(i: int, j: int) -> int:
        if spec.cloth_piping_hex is not None:
            # Princess horse: ivory border around front, rear, and lower side hems
            if j == 0 or j >= v_steps - 2 or i == 0 or i == u_steps - 1:
                return M_TRIM
            return M_CLOTH
        # Warhorse: gold trim border along rear and front edges
        if j == 0 or j >= v_steps - 2:
            return M_TRIM
        return M_CLOTH

    for j in range(v_steps):
        for i in range(u_steps):
            m_idx = panel_mat(i, j)
            pcloth._face((outer_v[j][i], outer_v[j][i + 1], outer_v[j + 1][i + 1], outer_v[j + 1][i]), m_idx)
            pcloth._face((inner_v[j][i], inner_v[j + 1][i], inner_v[j + 1][i + 1], inner_v[j][i + 1]), m_idx)

    for i in range(u_steps):
        pcloth._face((outer_v[0][i], inner_v[0][i], inner_v[0][i + 1], outer_v[0][i + 1]), M_TRIM)
        pcloth._face((outer_v[v_steps][i], outer_v[v_steps][i + 1], inner_v[v_steps][i + 1], inner_v[v_steps][i]), M_TRIM)

    for j in range(v_steps):
        edge_mat = M_TRIM if spec.cloth_piping_hex is not None else panel_mat(0, j)
        pcloth._face((outer_v[j][0], outer_v[j + 1][0], inner_v[j + 1][0], inner_v[j][0]), edge_mat)
        pcloth._face((outer_v[j][u_steps], inner_v[j][u_steps], inner_v[j + 1][u_steps], outer_v[j + 1][u_steps]), edge_mat)

    for i in range(u_steps):
        for row in (outer_v[0], inner_v[0], outer_v[v_steps], inner_v[v_steps]):
            e = pcloth.bm.edges.get((row[i], row[i + 1]))
            if e is not None:
                e[pcloth.crease_layer] = 0.65

    if spec.cloth_piping_hex is not None:
        # Smooth rose-gold piping along the inner border seam + delicate curved quilting ribs
        for v_pipe in (1.0 / v_steps, (v_steps - 2) / v_steps):
            pipe_pts = [(cloth_pt(0.05 + 0.90 * (k / 16), v_pipe, 0.0145), 0.0045, 0.0045) for k in range(17)]
            pcloth.add_tube(pipe_pts, seg=8, cap_start=True, cap_end=True, mat_idx=M_PIPING)
        for u_hem in (1.0 / u_steps, (u_steps - 1) / u_steps):
            hem_pts = [(cloth_pt(u_hem, 1.0 / v_steps + ((v_steps - 3) / v_steps) * (k / 12), 0.0145), 0.0042, 0.0042) for k in range(13)]
            pcloth.add_tube(hem_pts, seg=8, cap_start=True, cap_end=True, mat_idx=M_PIPING)
        # Curved ivory quilting ribs hugging the lower flanks cleanly
        for u_q in (0.14, 0.22):
            for u_val in (u_q, 1.0 - u_q):
                q_pts = [(cloth_pt(u_val, 0.12 + 0.68 * (k / 8), 0.0138), 0.0028, 0.0028) for k in range(9)]
                pcloth.add_tube(q_pts, seg=6, cap_start=True, cap_end=True, mat_idx=M_TRIM)

    if spec.add_princess_bows:
        # Sculpted satin ribbon bow accents tucked inside the rear corners of the sakura panel
        for u_bow, u_sgn in ((0.15, -1.0), (0.85, 1.0)):
            v_bow = 0.74
            bow_center = Vector(cloth_pt(u_bow, v_bow, 0.016))
            n_bow = cloth_normal(u_bow)
            _add_oriented_satin_bow(
                pcloth,
                bow_center,
                n_bow,
                Vector((0.0, 1.0, 0.15 * u_sgn)),
                scale=1.12,
                mat_ribbon=M_RIBBON,
                mat_knot=M_KNOT,
            )

    skin_torso(pcloth.build_object(f"{spec.mesh_prefix}_SaddleCloth", subsurf_levels=1))

    # 2. Contoured Saddle (Pommel, Deep Seat, Cantle, Flaps, Crest Studs, Girth, Stirrups)
    psad = rig.PartSculptor("saddle", mats)

    def seat_pt(u: float, v: float) -> Tuple[float, float, float]:
        y = -0.22 + 0.42 * v
        theta = (u - 0.5) * math.pi * 0.72
        z_base = _sample_rest_back_profile(world_pts, y, half_w=0.10) + 0.022
        bw = _sample_rest_barrel_halfwidth(world_pts, y, z_base - 0.18) + 0.018
        pommel = 0.048 * math.exp(-((v - 0.04) / 0.12) ** 2)
        cantle = 0.072 * math.exp(-((v - 0.95) / 0.15) ** 2)
        arch = (pommel + cantle) * max(0.0, math.cos(theta))
        x = math.sin(theta) * min(bw, 0.255)
        z = (z_base - 0.22 + arch) + math.cos(theta) * 0.22
        return (x, y, z)

    psad.add_thick_shell(16, 12, seat_pt, thickness=0.018, mat_outer=M_LEATH_W, mat_inner=M_LEATH_D, wrap_u=False, crease_border=True)
    psad.add_ellipsoid((0.0, -0.20, z_back_front + 0.074), (0.048, 0.016, 0.020), seg_u=10, seg_v=6, mat_idx=M_BRIDLE_M)
    psad.add_ellipsoid((0.0, 0.18, z_back_rear + 0.078), (0.058, 0.018, 0.024), seg_u=10, seg_v=6, mat_idx=M_BRIDLE_M)

    z_belly = min(
        p.z for p in world_pts
        if abs(p.y + 0.10) <= 0.14 and p.z > 0.70 and abs(p.x) < 0.16
    )
    psad.add_ring_loft(
        [
            [(math.cos(2 * math.pi * k / 24) * 0.258, -0.122, 0.5 * (z_belly + z_back_mid) + math.sin(2 * math.pi * k / 24) * (0.5 * (z_back_mid - z_belly) + 0.016)) for k in range(24)],
            [(math.cos(2 * math.pi * k / 24) * 0.258, -0.078, 0.5 * (z_belly + z_back_mid) + math.sin(2 * math.pi * k / 24) * (0.5 * (z_back_mid - z_belly) + 0.016)) for k in range(24)],
        ],
        mat_idx=M_LEATH_D,
    )

    for sgn in (-1.0, 1.0):
        sx = sgn * 0.282
        sy = -0.065
        # Stirrup leather hanging from saddle skirt down to stirrup eye
        psad.add_capsule((sgn * 0.256, sy + 0.015, seat_surface_z - 0.08), (sx, sy, 0.995), 0.0095, 0.0085, seg=8, cap_rings=1, mat_idx=M_LEATH_D)
        # Authentic equestrian stirrup iron arch opening front-to-back (-Y/+Y) so boot slides cleanly through
        half_w = 0.052
        yaw = sgn * 0.14  # gentle natural outward turnout
        ca, sa = math.cos(yaw), math.sin(yaw)

        def stir_pt(u_lat: float, z_val: float) -> Tuple[float, float, float]:
            return (sx + u_lat * ca, sy + u_lat * sa, z_val)

        arch_pts = [
            (stir_pt(-half_w, 0.892), 0.0070, 0.0070),
            (stir_pt(-half_w, 0.935), 0.0068, 0.0068),
            (stir_pt(-half_w * 0.72, 0.976), 0.0068, 0.0068),
            (stir_pt(0.0, 0.996), 0.0078, 0.0078),
            (stir_pt(half_w * 0.72, 0.976), 0.0068, 0.0068),
            (stir_pt(half_w, 0.935), 0.0068, 0.0068),
            (stir_pt(half_w, 0.892), 0.0070, 0.0070),
        ]
        psad.add_tube(arch_pts, seg=8, cap_start=True, cap_end=True, mat_idx=M_STIRRUP)
        # Flat wide foot tread bar spanning across the sole underneath the boot
        psad.add_capsule(stir_pt(-half_w, 0.890), stir_pt(half_w, 0.890), 0.0105, 0.0105, seg=10, cap_rings=1, mat_idx=M_STIRRUP)

    skin_torso(psad.build_object(f"{spec.mesh_prefix}_Saddle", subsurf_levels=1))

    # 3. Bridle, Noseband, Contoured Forehead Browband, Bit Rings (& Browband Satin Bow) skinned to Head
    pbr = rig.PartSculptor("bridle", mats)
    head_pts = [p for p in world_pts if p.y < -0.95 and p.z > 1.35]
    if head_pts:
        hy_front = min(p.y for p in head_pts) + 0.08
        hz_nose = min(p.z for p in head_pts) + 0.10
        hx_w = max(abs(p.x) for p in head_pts if p.y < -1.15) + 0.012
        # Noseband strap across muzzle bridge
        pbr.add_capsule((-hx_w, hy_front + 0.04, hz_nose + 0.06), (hx_w, hy_front + 0.04, hz_nose + 0.06), 0.009, 0.009, seg=8, cap_rings=1, mat_idx=M_BRIDLE_S)
        for sgn in (-1.0, 1.0):
            bx = sgn * (hx_w + 0.004)
            # Cheek strap running cleanly along outside of cheek up to ear base / browband junction
            pbr.add_tube(
                [
                    ((bx, hy_front + 0.04, hz_nose + 0.06), 0.0075, 0.0075),
                    ((sgn * 0.125, -1.27, 1.72), 0.0075, 0.0075),
                    ((sgn * 0.136, -1.165, 1.845), 0.0075, 0.0075),
                ],
                seg=8,
                cap_start=True,
                cap_end=True,
                mat_idx=M_BRIDLE_S,
            )
            # Bit ring hardware
            pbr.add_ellipsoid((bx, hy_front + 0.04, hz_nose + 0.04), (0.008, 0.018, 0.018), seg_u=10, seg_v=6, mat_idx=M_BRIDLE_M)

        # Curved forehead browband hugging outside the skull (x = +-0.150 at temple)
        brow_pts = [
            ((-0.136, -1.165, 1.845), 0.007, 0.007),
            ((-0.150, -1.225, 1.850), 0.007, 0.007),
            ((-0.095, -1.285, 1.855), 0.007, 0.007),
            ((0.000, -1.305, 1.858), 0.008, 0.008),
            ((0.095, -1.285, 1.855), 0.007, 0.007),
            ((0.150, -1.225, 1.850), 0.007, 0.007),
            ((0.136, -1.165, 1.845), 0.007, 0.007),
        ]
        pbr.add_tube(brow_pts, seg=8, cap_start=True, cap_end=True, mat_idx=M_BRIDLE_M)

        if spec.add_princess_bows:
            # Sculpted satin bow perched cleanly on the center forehead browband
            _add_oriented_satin_bow(
                pbr,
                Vector((0.0, -1.312, 1.858)),
                Vector((0.0, -0.82, 0.57)),
                Vector((1.0, 0.0, 0.0)),
                scale=1.08,
                mat_ribbon=M_RIBBON,
                mat_knot=M_KNOT,
            )
            # Small rose-gold rosette studs on the outer temple junctions (no sunken bows)
            for sgn in (-1.0, 1.0):
                pbr.add_ellipsoid((sgn * 0.152, -1.225, 1.850), (0.010, 0.016, 0.016), seg_u=10, seg_v=6, mat_idx=M_BRIDLE_M)

    bridle_obj = pbr.build_object(f"{spec.mesh_prefix}_Bridle", subsurf_levels=1)
    for v in bridle_obj.data.vertices:
        v.co = inv_mw @ v.co
    bridle_obj.data.update()
    rig.assign_weights(bridle_obj, arm_obj, lambda _co, _mi: {"Head": 1.0}, max_influences=4)
    created.append(bridle_obj)

    # 4. Sculpted Equestrian Reins running smoothly from both bit rings back to rider's hands above pommel
    # Skinned monotonically Head -> Neck3 -> Neck2 -> Neck1 -> Torso3 -> Torso2 so the front stays locked
    # to the bit rings and the grip bridge stays 100% locked to Socket_Saddle (Torso2) across all gaits.
    if head_pts:
        preins = rig.PartSculptor("reins", mats)
        rein_r = 0.0070
        rein_mat = M_RIBBON if spec.add_princess_bows else M_BRIDLE_S
        bit_y = hy_front + 0.045
        bit_z = hz_nose + 0.040
        bit_x = hx_w + 0.006

        # Continuous catenary strap: Left bit -> Left neck -> Left hand -> Center bight -> Right hand -> Right neck -> Right bit
        left_path = [
            ((bit_x, bit_y, bit_z), rein_r, rein_r),
            ((0.175, -1.32, 1.515), rein_r, rein_r),
            ((0.184, -1.10, 1.530), rein_r, rein_r),
            ((0.206, -0.88, 1.555), rein_r, rein_r),
            ((0.224, -0.66, 1.595), rein_r, rein_r),
            ((0.214, -0.48, 1.645), rein_r, rein_r),
            ((0.148, -0.35, 1.685), rein_r, rein_r),
            ((0.092, -0.285, 1.700), rein_r, rein_r),
        ]
        bight_path = [
            ((0.048, -0.275, 1.684), rein_r, rein_r),
            ((0.000, -0.268, 1.674), rein_r, rein_r),
            ((-0.048, -0.275, 1.684), rein_r, rein_r),
        ]
        right_path = [(((-p[0]), p[1], p[2]), r1, r2) for (p, r1, r2) in reversed(left_path)]
        preins.add_tube(left_path + bight_path + right_path, seg=8, cap_start=True, cap_end=True, mat_idx=rein_mat)

        # Neat metallic buckle / rein stops near both bit rings
        for sgn in (-1.0, 1.0):
            preins.add_ellipsoid((sgn * (bit_x + 0.003), bit_y + 0.025, bit_z), (0.010, 0.013, 0.010), seg_u=8, seg_v=6, mat_idx=M_BRIDLE_M)

        reins_obj = preins.build_object(f"{spec.mesh_prefix}_Reins", subsurf_levels=1)
        for v in reins_obj.data.vertices:
            v.co = inv_mw @ v.co
        reins_obj.data.update()

        def rein_wfn(co: Vector, _mi: int) -> Dict[str, float]:
            y = (mw @ co).y
            if y <= -1.26:
                return {"Head": 1.0}
            if y <= -1.02:
                t = (y - (-1.26)) / 0.24
                return {"Head": 1.0 - t, "Neck3": t}
            if y <= -0.82:
                t = (y - (-1.02)) / 0.20
                return {"Neck3": 1.0 - t, "Neck2": t}
            if y <= -0.62:
                t = (y - (-0.82)) / 0.20
                return {"Neck2": 1.0 - t, "Neck1": t}
            if y <= -0.44:
                t = (y - (-0.62)) / 0.18
                return {"Neck1": 1.0 - t, "Torso3": t}
            if y <= -0.32:
                t = (y - (-0.44)) / 0.12
                return {"Torso3": 1.0 - t, "Torso2": t}
            return {"Torso2": 1.0}

        rig.assign_weights(reins_obj, arm_obj, rein_wfn, max_influences=4)
        created.append(reins_obj)

    return created, Vector((0.0, seat_y, seat_surface_z))


def _normalize_weights(obj: bpy.types.Object, arm_obj: bpy.types.Object, fallback_bone: str) -> None:
    valid_bones = set(arm_obj.data.bones.keys())
    if fallback_bone not in obj.vertex_groups:
        obj.vertex_groups.new(name=fallback_bone)
    fb_vg = obj.vertex_groups[fallback_bone]
    vg_by_idx = {vg.index: vg for vg in obj.vertex_groups}

    for v in obj.data.vertices:
        pairs = []
        for g in v.groups:
            vg = vg_by_idx.get(g.group)
            if vg is not None and vg.name in valid_bones and g.weight > 1e-6:
                pairs.append((vg, float(g.weight)))
        if not pairs:
            fb_vg.add([v.index], 1.0, "REPLACE")
            continue
        pairs.sort(key=lambda kv: kv[1], reverse=True)
        kept = pairs[:4]
        for vg, _ in pairs[4:]:
            vg.remove([v.index])
        wsum = sum(w for _, w in kept)
        if wsum <= 1e-8:
            fb_vg.add([v.index], 1.0, "REPLACE")
        else:
            for vg, w in kept:
                vg.add([v.index], w / wsum, "REPLACE")


def build_mount_variant(spec: MountVariantSpec) -> Path:
    rig.reset_scene()

    # 1. Import CC0 Quaternius Horse.glb
    bpy.ops.import_scene.gltf(filepath=str(HORSE_GLB_PATH))
    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    horse_mesh = next(o for o in bpy.data.objects if o.type == "MESH" and o.name == "Horse")

    # Remove unused glTF leaf empties (*_end)
    for o in list(bpy.data.objects):
        if o.type == "EMPTY" and o.name.endswith("_end"):
            bpy.data.objects.remove(o, do_unlink=True)

    # 2. Bake scale cleanly into real meters (1u = 1m) and scale all location F-curves
    s_total = 100.0 * HORSE_SCALE_FACTOR
    if arm_obj.animation_data:
        arm_obj.animation_data.action = None
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.scale = (s_total, s_total, s_total)
    bpy.context.view_layer.update()
    arm_obj.select_set(True)
    horse_mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    for act in list(bpy.data.actions):
        if act.name in KEPT_ANIMS:
            act.use_fake_user = True
            _scale_action_locations(act, s_total)
        else:
            bpy.data.actions.remove(act, do_unlink=True)

    # 3. Ground hooves at Z = 0.0 in Idle frame 1 (shifting strictly along world +Z -> arm local)
    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()
    arm_obj.animation_data.action = bpy.data.actions["AnimalArmature|Idle"]
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = horse_mesh.evaluated_get(dg)
    idle_min_z = min((ev.matrix_world @ v.co).z for v in ev.data.vertices)
    if abs(idle_min_z) > 1e-4:
        delta_local = arm_obj.matrix_world.to_3x3().inverted() @ Vector((0.0, 0.0, -idle_min_z))
        for v in horse_mesh.data.vertices:
            v.co += delta_local
        horse_mesh.data.update()
        bpy.context.view_layer.objects.active = arm_obj
        bpy.ops.object.mode_set(mode="EDIT")
        for eb in arm_obj.data.edit_bones:
            eb.head += delta_local
            eb.tail += delta_local
        bpy.ops.object.mode_set(mode="OBJECT")

    arm_obj.animation_data.action = None
    rig._pose_reset(arm_obj)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()

    # Merge split Quaternius vertices for smooth equine muscle shading & custom coat materials
    bm_h = bmesh.new()
    bm_h.from_mesh(horse_mesh.data)
    bmesh.ops.remove_doubles(bm_h, verts=bm_h.verts, dist=1e-4)
    for f in bm_h.faces:
        f.smooth = True
    bm_h.normal_update()
    bm_h.to_mesh(horse_mesh.data)
    bm_h.free()
    horse_mesh.data.update()
    _refine_horse_materials(horse_mesh, spec.coat_overrides)
    _normalize_weights(horse_mesh, arm_obj, "Body")

    # 4. Add custom tack + Socket_Saddle bone parented to Torso2 (use_deform = False)
    tack_meshes, seat_pos = _build_tack(arm_obj, horse_mesh, spec)
    for tm in tack_meshes:
        fallback = "Head" if tm.name.endswith("_Bridle") else "Torso2"
        _normalize_weights(tm, arm_obj, fallback)

    inv_mw = arm_obj.matrix_world.inverted()
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones
    if "Socket_Saddle" in eb:
        eb.remove(eb["Socket_Saddle"])
    sock = eb.new("Socket_Saddle")
    sock.head = inv_mw @ seat_pos
    sock.tail = inv_mw @ (seat_pos + Vector((0.0, 0.0, 0.14)))
    sock.parent = eb["Torso2"]
    sock.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")

    # 5. Push the 4 kept animations cleanly onto NLA tracks
    for tr in list(arm_obj.animation_data.nla_tracks):
        arm_obj.animation_data.nla_tracks.remove(tr)
    for name in KEPT_ANIMS:
        act = bpy.data.actions[name]
        tr = arm_obj.animation_data.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 1, act)
        st.name = name

    arm_obj.animation_data.action = None
    rig._pose_reset(arm_obj)

    blend_path = HERE / spec.blend_filename
    out_dir = ROOT / "assets" / "mounts" / spec.variant_id
    out_dir.mkdir(parents=True, exist_ok=True)
    glb_path = out_dir / f"{spec.variant_id}.glb"

    rig.save_blend(str(blend_path))
    rig.export_character_glb(arm_obj, str(glb_path))

    manifest = {
        "schema_version": 1,
        "id": spec.variant_id,
        "display_name": spec.display_name,
        "display_name_zh": spec.display_name_zh,
        "model_path": f"{spec.variant_id}.glb",
        "scene_index": 0,
        "scale": 1.0,
        "yaw_offset_rad": 3.14159265,
        "socket_saddle": "Socket_Saddle",
        "walk_stride_m": 1.9,
        "gallop_stride_m": 5.2,
        "animations": {
            "idle": "AnimalArmature|Idle",
            "walk": "AnimalArmature|Walk",
            "gallop": "AnimalArmature|Gallop",
            "jump": "AnimalArmature|Gallop_Jump",
        },
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    all_meshes = [horse_mesh] + tack_meshes
    total_v = sum(len(m.data.vertices) for m in all_meshes)
    print(
        f"[build_horse] Saved {blend_path} and {glb_path} ({total_v} verts across {len(all_meshes)} meshes), Socket_Saddle={tuple(round(x, 3) for x in seat_pos)}",
        flush=True,
    )
    return glb_path


def write_mount_registry() -> Path:
    reg_path = ROOT / "assets" / "mounts" / "registry.json"
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    reg_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "mounts": {
                    WARHORSE_SPEC.role_key: f"mounts/{WARHORSE_SPEC.variant_id}/manifest.json",
                    PRINCESS_HORSE_SPEC.role_key: f"mounts/{PRINCESS_HORSE_SPEC.variant_id}/manifest.json",
                },
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    return reg_path


def build_horse() -> Tuple[Path, Path]:
    warhorse_glb = build_mount_variant(WARHORSE_SPEC)
    princess_horse_glb = build_mount_variant(PRINCESS_HORSE_SPEC)
    reg_path = write_mount_registry()
    print(f"[build_horse] Updated {reg_path}", flush=True)
    return warhorse_glb, princess_horse_glb


if __name__ == "__main__":
    build_horse()
