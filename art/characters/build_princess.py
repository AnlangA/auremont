"""Build My Melody-inspired Princess character (.blend + .glb + manifest.json)
based on CC0 VRoid model (Victoria_Rubin.vrm) and CC0 Quaternius animations.

Keeps Victoria_Rubin.vrm's native anime face, hair, pastel pink-and-ivory ruffled dress,
stockings, and shoes intact, and adds a sculpted My Melody pink bunny-ear hood (zukin),
yellow 5-petal flower, satin bow, Socket_* attachment nodes, and wide-straddle mount pose.

Run via:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P art/characters/build_princess.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import common_rig as rig  # noqa: E402


VRM_PATH = HERE / "sources" / "vrm" / "Victoria_Rubin.vrm"
PRINCESS_SCALE = 0.94  # ~1.62m standing height (hood ears ~1.93m), natural next to 1.75m Knight


def _set_principled_material(
    mat: bpy.types.Material,
    *,
    img: Optional[bpy.types.Image],
    blend_mode: str = "OPAQUE",
    roughness: float = 0.62,
    specular: float = 0.22,
    metallic: float = 0.0,
    double_sided: bool = False,
    tint: Optional[Tuple[float, float, float]] = None,
    alpha_cutoff: float = 0.5,
) -> None:
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (320, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (40, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    if img is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.location = (-360, 0)
        tex.image = img
        if not img.packed_file:
            try:
                img.pack()
            except Exception:
                pass
        if tint is not None:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.location = (-130, 80)
            mix.inputs["Factor"].default_value = 1.0
            mix.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
            nt.links.new(tex.outputs["Color"], mix.inputs[6])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

        if blend_mode in ("CLIP", "BLEND"):
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    mat.blend_method = blend_mode
    if blend_mode == "CLIP":
        mat.alpha_threshold = alpha_cutoff
    mat.use_backface_culling = not double_sided


def _extract_primary_image(mat: bpy.types.Material) -> Optional[bpy.types.Image]:
    if not mat.use_nodes or mat.node_tree is None:
        return None
    imgs = [n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image is not None]
    if not imgs:
        return None
    return max(imgs, key=lambda im: (im.size[0] * im.size[1]) if im.size else 0)


def _normalize_mesh_weights(obj: bpy.types.Object, arm_obj: bpy.types.Object, fallback_bone: str) -> None:
    """Ensure every vertex has <=4 valid bone weights summing to 1.0."""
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


def _tuck_crown_hair_for_hood(hair_obj: bpy.types.Object) -> None:
    """Gently pull upper/back crown hair strands just inside the hood lining without touching
    front bangs, cheek locks, or the left side ponytail (x < -0.105).
    """
    crown = Vector((0.0, 0.012, 1.508))
    for v in hair_obj.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Preserve front bangs (y < -0.025) and left ponytail (x < -0.105, z < 1.58)
        if y < -0.025 or (x < -0.105 and z < 1.575):
            continue
        if z > 1.445:
            dv = Vector((x, y, z)) - crown
            ex = dv.x / 0.122
            ey = dv.y / 0.128
            ez = dv.z / 0.126
            r = math.sqrt(ex * ex + ey * ey + ez * ez)
            if r > 0.90:
                blend = max(0.0, min(1.0, (z - 1.445) / 0.055))
                tucked = crown + dv * (0.89 / r)
                v.co = v.co.lerp(tucked, 0.92 * blend)
    hair_obj.data.update()


def _add_princess_bones(arm_obj: bpy.types.Object) -> None:
    """Add My Melody bunny ear bones and the 4 Socket_* attachment nodes."""
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones

    def add_bone(
        name: str,
        head: Tuple[float, float, float],
        tail: Tuple[float, float, float],
        parent_name: str,
        deform: bool = True,
    ) -> None:
        if name in eb:
            eb.remove(eb[name])
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.parent = eb[parent_name]
        b.use_deform = deform

    # Asymmetrical My Melody bunny ears attached cleanly to Head
    add_bone("Ear.L.01", (0.070, 0.004, 1.630), (0.088, 0.006, 1.785), "J_Bip_C_Head", deform=True)
    add_bone("Ear.L.02", (0.088, 0.006, 1.785), (0.098, 0.000, 1.915), "Ear.L.01", deform=True)
    add_bone("Ear.R.01", (-0.072, 0.004, 1.630), (-0.114, -0.002, 1.755), "J_Bip_C_Head", deform=True)
    add_bone("Ear.R.02", (-0.114, -0.002, 1.755), (-0.172, -0.032, 1.682), "Ear.R.01", deform=True)

    r_hand = eb["J_Bip_R_Hand"].head.copy()
    l_hand = eb["J_Bip_L_Hand"].head.copy()
    chest_pos = eb["J_Bip_C_UpperChest"].head.copy()
    head_pos = eb["J_Bip_C_Head"].head.copy()

    add_bone(
        "Socket_RightHand",
        (r_hand.x - 0.042, r_hand.y - 0.010, r_hand.z - 0.015),
        (r_hand.x - 0.042, r_hand.y - 0.090, r_hand.z + 0.055),
        "J_Bip_R_Hand",
        deform=False,
    )
    add_bone(
        "Socket_LeftHand",
        (l_hand.x + 0.042, l_hand.y - 0.010, l_hand.z - 0.015),
        (l_hand.x + 0.042, l_hand.y - 0.090, l_hand.z + 0.055),
        "J_Bip_L_Hand",
        deform=False,
    )
    add_bone(
        "Socket_ChestFront",
        (0.0, -0.115, chest_pos.z + 0.045),
        (0.0, -0.215, chest_pos.z + 0.045),
        "J_Bip_C_UpperChest",
        deform=False,
    )
    add_bone(
        "Socket_HeadTop",
        (0.0, 0.005, head_pos.z + 0.255),
        (0.0, 0.005, head_pos.z + 0.375),
        "J_Bip_C_Head",
        deform=False,
    )

    bpy.ops.object.mode_set(mode="OBJECT")


def _oval_ring(cx: float, cy: float, cz: float, rx: float, ry: float, n: int = 24) -> List[Tuple[float, float, float]]:
    return [
        (cx + rx * math.cos(2.0 * math.pi * i / n), cy + ry * math.sin(2.0 * math.pi * i / n), cz)
        for i in range(n)
    ]


def _add_plush_bow(
    p: rig.PartSculptor,
    center: Vector,
    scale: float,
    mat_idx: int,
    rot_euler: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> None:
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    p.add_ellipsoid(
        tuple(center),
        (0.016 * scale, 0.014 * scale, 0.016 * scale),
        seg_u=12,
        seg_v=8,
        mat_idx=mat_idx,
        rot_euler=rot_euler,
    )
    for sgn in (-1.0, 1.0):
        loop_pts = []
        for s in (0.15, 0.45, 0.80, 1.0):
            u = sgn * s * 0.056 * scale
            r_x = 0.014 * scale * (0.45 + 0.85 * math.sin(math.pi * s))
            r_z = 0.022 * scale * (0.45 + 0.85 * math.sin(math.pi * s))
            ring = []
            for k in range(12):
                ang = 2.0 * math.pi * k / 12
                local = Vector((u, r_x * math.cos(ang), r_z * math.sin(ang)))
                ring.append(tuple(center + rot_m @ local))
            loop_pts.append(ring)
        p.add_ring_loft(loop_pts, mat_idx=mat_idx)


def _add_yellow_flower(
    p: rig.PartSculptor,
    center: Vector,
    normal: Vector,
    radius: float,
    mat_petal: int,
    mat_center: int,
) -> None:
    n_vec = normal.normalized()
    quat = Vector((0.0, 0.0, 1.0)).rotation_difference(n_vec)
    rot_m = quat.to_matrix()
    rot_e = tuple(quat.to_euler("XYZ"))

    p.add_ellipsoid(
        tuple(center + n_vec * (0.008 * radius / 0.032)),
        (0.013 * radius / 0.032, 0.013 * radius / 0.032, 0.009 * radius / 0.032),
        seg_u=12,
        seg_v=8,
        mat_idx=mat_center,
        rot_euler=rot_e,
    )
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0 + 0.25
        dir_xy = Vector((math.cos(ang), math.sin(ang), 0.14)).normalized()
        petal_c = center + rot_m @ (dir_xy * (0.020 * radius / 0.032))
        petal_q = quat @ Euler((0.0, 0.0, ang), "XYZ").to_quaternion()
        p.add_ellipsoid(
            tuple(petal_c),
            (0.017 * radius / 0.032, 0.014 * radius / 0.032, 0.007 * radius / 0.032),
            seg_u=12,
            seg_v=8,
            mat_idx=mat_petal,
            rot_euler=tuple(petal_q.to_euler("XYZ")),
        )


def _build_mymelody_hood(arm_obj: bpy.types.Object) -> List[bpy.types.Object]:
    """Build only the sleek My Melody pink bunny-ear hood (zukin), upright + drooped ears,
    sunny-yellow 5-petal flower, and satin bow fitted cleanly to Victoria_Rubin's head.
    """
    mats = [
        rig.make_pbr_material("MM_PinkHood", rig.hex_rgba("#F7A6C0"), metallic=0.0, roughness=0.68),
        rig.make_pbr_material("MM_PinkDeep", rig.hex_rgba("#E45B84"), metallic=0.0, roughness=0.56),
        rig.make_pbr_material("MM_PinkInner", rig.hex_rgba("#FDC6D8"), metallic=0.0, roughness=0.72),
        rig.make_pbr_material("MM_IvoryTrim", rig.hex_rgba("#FFF7F2"), metallic=0.0, roughness=0.64),
        rig.make_pbr_material("MM_YellowFlower", rig.hex_rgba("#FFD54A"), metallic=0.0, roughness=0.54),
        rig.make_pbr_material("MM_FlowerCenter", rig.hex_rgba("#F28A2E"), metallic=0.0, roughness=0.52),
    ]
    M_HOOD, M_PINK_DEEP, M_PINK_INNER, M_IVORY, M_YELLOW, M_CENTER = range(6)

    created: List[bpy.types.Object] = []

    def skin_part(obj: bpy.types.Object, region: str) -> None:
        def wfn(co: Vector, _mi: int) -> Dict[str, float]:
            x, _y, z = co.x, co.y, co.z
            if region == "ear_l":
                t = max(0.0, min(1.0, (z - 1.625) / 0.27))
                return {"Ear.L.01": 1.0 - t, "Ear.L.02": t}
            if region == "ear_r":
                t = max(0.0, min(1.0, (-x - 0.08) / 0.10))
                return {"Ear.R.01": 1.0 - t, "Ear.R.02": t}
            return {"J_Bip_C_Head": 1.0}

        rig.assign_weights(obj, arm_obj, wfn, max_influences=4)
        created.append(obj)

    # 1. Plush My Melody Bunny Hood (snug over head crown without dark gap, bangs & left ponytail visible)
    ph = rig.PartSculptor("hood", mats)
    head_c = Vector((0.0, 0.010, 1.494))

    def hood_surface(u: float, v: float) -> Tuple[float, float, float]:
        # Frame upper forehead & temples cleanly (+-118 deg) while cupping back crown to a closed pole
        theta = (u - 0.5) * 1.32 * math.pi
        ang = -0.22 + v * (0.5 * math.pi + 0.22)
        r_lat = 0.134 * math.cos(ang) + 0.011 * (1.0 - v)
        r_z = 0.142 * math.cos(ang) + 0.011 * (1.0 - v)
        x = math.sin(theta) * r_lat
        z = head_c.z + math.cos(theta) * r_z
        y = head_c.y - 0.014 + 0.156 * math.sin(ang)
        return (x, y, z)

    ph.add_thick_shell(
        30,
        12,
        lambda u, v: hood_surface(u, 0.04 + 0.96 * v),
        thickness=0.020,
        mat_outer=M_HOOD,
        mat_inner=M_PINK_INNER,
        wrap_u=False,
        crease_border=False,
    )
    ph.add_thick_shell(
        30,
        2,
        lambda u, v: hood_surface(u, 0.04 * v),
        thickness=0.014,
        mat_outer=M_IVORY,
        mat_inner=M_IVORY,
        wrap_u=False,
        crease_border=True,
    )

    _add_yellow_flower(
        ph,
        Vector((0.086, -0.076, 1.608)),
        Vector((0.60, -0.64, 0.48)),
        0.031,
        M_YELLOW,
        M_CENTER,
    )
    _add_plush_bow(
        ph,
        Vector((-0.088, -0.070, 1.594)),
        0.92,
        M_PINK_DEEP,
        rot_euler=(0.35, -0.45, -0.35),
    )
    skin_part(ph.build_object("Princess_Hood", subsurf_levels=1), "hood")

    # 2. Signature Asymmetrical Bunny Ears (tall upright +X ear, gracefully drooped -X ear)
    pl_ear = rig.PartSculptor("ear_l", mats)
    l_pts = [
        (0.068, 0.004, 1.616, 0.034, 0.025),
        (0.078, 0.006, 1.696, 0.036, 0.024),
        (0.088, 0.006, 1.786, 0.034, 0.021),
        (0.094, 0.002, 1.864, 0.027, 0.017),
        (0.096, -0.002, 1.914, 0.013, 0.010),
    ]
    pl_ear.add_ring_loft([_oval_ring(cx, cy, cz, rx, ry, 16) for cx, cy, cz, rx, ry in l_pts], mat_idx=M_HOOD)
    pl_ear.add_ellipsoid(
        (0.082, -0.014, 1.772),
        (0.018, 0.008, 0.078),
        seg_u=10,
        seg_v=8,
        mat_idx=M_PINK_INNER,
        rot_euler=(0.04, -0.10, 0.12),
    )
    skin_part(pl_ear.build_object("Princess_EarL", subsurf_levels=1), "ear_l")

    pr_ear = rig.PartSculptor("ear_r", mats)
    r_spine = [
        (Vector((-0.070, 0.004, 1.616)), 0.034, 0.025),
        (Vector((-0.096, 0.000, 1.692)), 0.035, 0.024),
        (Vector((-0.120, -0.006, 1.742)), 0.034, 0.022),
        (Vector((-0.154, -0.020, 1.726)), 0.031, 0.019),
        (Vector((-0.182, -0.038, 1.676)), 0.024, 0.015),
        (Vector((-0.192, -0.050, 1.626)), 0.013, 0.010),
    ]
    r_rings = []
    for i, (pt, rx, ry) in enumerate(r_spine):
        if i == 0:
            tang = (r_spine[1][0] - pt).normalized()
        elif i == len(r_spine) - 1:
            tang = (pt - r_spine[-2][0]).normalized()
        else:
            tang = (r_spine[i + 1][0] - r_spine[i - 1][0]).normalized()
        q = Vector((0.0, 0.0, 1.0)).rotation_difference(tang)
        rm = q.to_matrix()
        ring = []
        for k in range(16):
            ang = 2.0 * math.pi * k / 16
            ring.append(tuple(pt + rm @ Vector((rx * math.cos(ang), ry * math.sin(ang), 0.0))))
        r_rings.append(ring)
    pr_ear.add_ring_loft(r_rings, mat_idx=M_HOOD)
    skin_part(pr_ear.build_object("Princess_EarR", subsurf_levels=1), "ear_r")

    return created


def build_princess() -> Path:
    rig.reset_scene()

    # 1. Import CC0 Female VRoid base (Victoria_Rubin.vrm)
    bpy.ops.import_scene.gltf(filepath=str(VRM_PATH))

    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body_obj = bpy.data.objects["Body"]
    face_obj = bpy.data.objects["Face"]
    hair_obj = bpy.data.objects["Hair001"]

    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere") or (o.type == "EMPTY" and len(o.children) == 0):
            bpy.data.objects.remove(o, do_unlink=True)

    # 2. Rotate 180 deg Z (-Y front) and scale 0.94 (~1.62m standing height)
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.rotation_mode = "XYZ"
    arm_obj.rotation_euler = (0.0, 0.0, math.pi)
    arm_obj.scale = (PRINCESS_SCALE, PRINCESS_SCALE, PRINCESS_SCALE)
    bpy.context.view_layer.update()
    arm_obj.select_set(True)
    for ch in arm_obj.children:
        if ch.type == "MESH":
            ch.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # 3. Clear shape keys & convert VRM materials faithfully to glTF Principled BSDF
    for mobj in (body_obj, face_obj, hair_obj):
        if mobj.data.shape_keys is not None:
            mobj.shape_key_clear()

    for mat in list(bpy.data.materials):
        if not mat.name.startswith("F00_"):
            continue
        img = _extract_primary_image(mat)
        if "Body_00_SKIN" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="CLIP", roughness=0.64, specular=0.22, double_sided=False)
        elif "Tops_01_CLOTH" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.62, specular=0.22, double_sided=True)
        elif "Shoes_01_CLOTH" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.46, specular=0.32, double_sided=False)
        elif "Face_00_SKIN" in mat.name or "FaceMouth_00_FACE" in mat.name or "EyeWhite_00_EYE" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.62, specular=0.20, double_sided=False)
        elif "EyeIris_00_EYE" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="CLIP", roughness=0.38, specular=0.35, double_sided=False)
        elif any(k in mat.name for k in ("FaceEyeline", "FaceEyelash", "FaceBrow", "EyeHighlight", "EyeExtra")):
            _set_principled_material(mat, img=img, blend_mode="BLEND", roughness=0.55, specular=0.20, double_sided=False)
        elif "HairBack_00_HAIR" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="CLIP", roughness=0.62, specular=0.24, double_sided=True)
        elif "Hair_00_HAIR" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.56, specular=0.26, double_sided=False)
        else:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.65, specular=0.22, double_sided=False)

    # 4. Fit My Melody hood cleanly on crown + add Ear/Socket bones
    _tuck_crown_hair_for_hood(hair_obj)
    _add_princess_bones(arm_obj)
    extra_meshes = _build_mymelody_hood(arm_obj)

    # 5. Normalize all skin weights & ground shoes cleanly at Z = 0.0
    _normalize_mesh_weights(body_obj, arm_obj, "J_Bip_C_Hips")
    _normalize_mesh_weights(face_obj, arm_obj, "J_Bip_C_Head")
    _normalize_mesh_weights(hair_obj, arm_obj, "J_Bip_C_Head")
    for em in extra_meshes:
        _normalize_mesh_weights(em, arm_obj, "J_Bip_C_Head")

    all_meshes = [body_obj, face_obj, hair_obj] + extra_meshes
    min_z = min(v.co.z for v in body_obj.data.vertices)
    if abs(min_z) > 1e-4:
        for m in all_meshes:
            for v in m.data.vertices:
                v.co.z -= min_z
            m.data.update()

    # 6. Retarget all 14 CC0 animations onto Victoria_Rubin's VRoid rig (including wide-straddle mount)
    clips = rig.retarget_animation_library(arm_obj, style="princess")

    # Measure exact mount pose anchor & joint targets (relative to Socket_Saddle)
    arm_obj.animation_data.action = bpy.data.actions["mount"]
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()
    mount_hips_z = float((arm_obj.matrix_world @ arm_obj.pose.bones["J_Bip_C_Hips"].head).z)
    seat_off_y = round(-mount_hips_z + 0.065, 3)
    seat_off_z = 0.060
    mw = arm_obj.matrix_world
    l_knee = mw @ arm_obj.pose.bones["J_Bip_L_LowerLeg"].head
    l_foot = mw @ arm_obj.pose.bones["J_Bip_L_Foot"].head
    l_toe = mw @ arm_obj.pose.bones["J_Bip_L_ToeBase"].head
    l_hand = mw @ arm_obj.pose.bones["J_Bip_L_Hand"].head
    r_foot = mw @ arm_obj.pose.bones["J_Bip_R_Foot"].head
    arm_obj.animation_data.action = None
    rig._pose_reset(arm_obj)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    print(
        f"[build_princess] mount hips_z={mount_hips_z:.3f}m | rel_sock: "
        f"kneeL=({l_knee.x:+.3f},{l_knee.y+seat_off_z:+.3f},{l_knee.z+seat_off_y:+.3f}) "
        f"footL=({l_foot.x:+.3f},{l_foot.y+seat_off_z:+.3f},{l_foot.z+seat_off_y:+.3f}) "
        f"footR=({r_foot.x:+.3f},{r_foot.y+seat_off_z:+.3f},{r_foot.z+seat_off_y:+.3f}) "
        f"toeL=({l_toe.x:+.3f},{l_toe.y+seat_off_z:+.3f},{l_toe.z+seat_off_y:+.3f}) "
        f"handL=({l_hand.x:+.3f},{l_hand.y+seat_off_z:+.3f},{l_hand.z+seat_off_y:+.3f})",
        flush=True,
    )

    blend_path = HERE / "princess.blend"
    out_dir = ROOT / "assets" / "characters" / "princess"
    out_dir.mkdir(parents=True, exist_ok=True)
    glb_path = out_dir / "princess.glb"

    rig.save_blend(str(blend_path))
    rig.export_character_glb(arm_obj, str(glb_path))

    manifest = {
        "schema_version": 1,
        "id": "princess",
        "display_name": "Melody Princess",
        "display_name_zh": "美乐蒂公主",
        "model_path": "princess.glb",
        "scene_index": 0,
        "scale": 1.0,
        "yaw_offset_rad": 3.14159265,
        "height_m": 1.62,
        "collision_radius_m": 0.28,
        "mount_seat_offset_y": seat_off_y,
        "mount_seat_offset_z": seat_off_z,
        "walk_stride_m": 1.2,
        "run_stride_m": 2.16,
        "animations": {k: k for k in clips},
        "sockets": {
            "right_hand": "Socket_RightHand",
            "left_hand": "Socket_LeftHand",
            "chest_front": "Socket_ChestFront",
            "head_top": "Socket_HeadTop",
        },
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    total_v = sum(len(m.data.vertices) for m in all_meshes)
    print(f"[build_princess] Saved {blend_path} and {glb_path} ({total_v} verts across {len(all_meshes)} meshes)", flush=True)
    return glb_path


if __name__ == "__main__":
    build_princess()
