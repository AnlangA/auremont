"""Build Royal Anime Knight character (.blend + .glb + manifest.json)
based on CC0 VRoid model (Sakurada_Fumiriya.vrm), CC0 KayKit sword_1handed.gltf,
and CC0 Quaternius animations.

Run via:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P art/characters/build_knight.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import bpy
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import common_rig as rig  # noqa: E402


VRM_PATH = HERE / "sources" / "vrm" / "Sakurada_Fumiriya.vrm"
SWORD_GLTF_PATH = HERE / "sources" / "kaykit" / "sword_1handed.gltf"
KNIGHT_SCALE = 0.91  # Scales 1.92m Fumiriya -> ~1.75m heroic anime knight next to 1.62m Princess


def _set_principled_material(
    mat: bpy.types.Material,
    *,
    img: Optional[bpy.types.Image],
    blend_mode: str = "OPAQUE",
    roughness: float = 0.62,
    specular: float = 0.25,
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


def _recolor_knight_tops_image(img: bpy.types.Image) -> None:
    """Remap school jacket/shirt into royal-navy & silver-trimmed knight tunic/gambeson."""
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    rgb = arr[:, :, :3]
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]

    t = np.clip((lum - 0.36) / 0.22, 0.0, 1.0)[:, :, None]
    shade_dark = np.clip(0.55 + 0.55 * (lum / 0.45), 0.45, 1.05)[:, :, None]
    shade_light = np.clip(0.75 + 0.25 * lum, 0.70, 1.02)[:, :, None]

    navy = np.array([0.13, 0.21, 0.46], dtype=np.float32).reshape((1, 1, 3)) * shade_dark
    silver = np.array([0.78, 0.80, 0.86], dtype=np.float32).reshape((1, 1, 3)) * shade_light

    arr[:, :, :3] = np.clip(navy * (1.0 - t) + silver * t, 0.0, 1.0)
    arr[:, :, 3] = 1.0
    img.pixels.foreach_set(arr.ravel())
    img.update()
    try:
        img.pack()
    except Exception:
        pass


def _recolor_knight_bottoms_image(img: bpy.types.Image) -> None:
    """Remap school trousers into deep slate-navy knight chausses (opaque)."""
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    rgb = arr[:, :, :3]
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    shade = np.clip(0.65 + 0.80 * lum, 0.50, 1.05)[:, :, None]
    slate = np.array([0.16, 0.19, 0.28], dtype=np.float32).reshape((1, 1, 3)) * shade
    arr[:, :, :3] = np.clip(slate, 0.0, 1.0)
    arr[:, :, 3] = 1.0
    img.pixels.foreach_set(arr.ravel())
    img.update()
    try:
        img.pack()
    except Exception:
        pass


def _recolor_knight_shoes_image(img: bpy.types.Image) -> None:
    """Remap loafers into burnished steel-iron knight sabaton boots."""
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    rgb = arr[:, :, :3]
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    shade = np.clip(0.72 + 0.85 * lum, 0.55, 1.08)[:, :, None]
    steel = np.array([0.36, 0.39, 0.46], dtype=np.float32).reshape((1, 1, 3)) * shade
    arr[:, :, :3] = np.clip(steel, 0.0, 1.0)
    arr[:, :, 3] = 1.0
    img.pixels.foreach_set(arr.ravel())
    img.update()
    try:
        img.pack()
    except Exception:
        pass


def _extract_primary_image(mat: bpy.types.Material) -> Optional[bpy.types.Image]:
    if not mat or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image is not None:
            return n.image
    return None


def _strip_materials_from_mesh(mesh_obj: bpy.types.Object, mat_names_to_remove: Sequence[str]) -> None:
    remove_idxs = {
        idx
        for idx, m in enumerate(mesh_obj.data.materials)
        if m is not None and m.name in mat_names_to_remove
    }
    if not remove_idxs:
        return
    bm = bmesh.new()
    bm.from_mesh(mesh_obj.data)
    bm.faces.ensure_lookup_table()
    faces_del = [f for f in bm.faces if f.material_index in remove_idxs]
    if faces_del:
        bmesh.ops.delete(bm, geom=faces_del, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(mesh_obj.data)
    bm.free()
    mesh_obj.data.update()


def _normalize_mesh_weights(
    mesh_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    fallback_bone: str,
) -> None:
    valid_bones = {b.name for b in arm_obj.data.bones}
    me = mesh_obj.data
    vg_by_idx = {vg.index: vg for vg in mesh_obj.vertex_groups}

    fb_vg = mesh_obj.vertex_groups.get(fallback_bone)
    if fb_vg is None:
        fb_vg = mesh_obj.vertex_groups.new(name=fallback_bone)
        vg_by_idx[fb_vg.index] = fb_vg

    for v in me.vertices:
        pairs: List[Tuple[bpy.types.VertexGroup, float]] = []
        for g in v.groups:
            vg = vg_by_idx.get(g.group)
            if vg is not None and vg.name in valid_bones and g.weight > 1e-6:
                pairs.append((vg, float(g.weight)))
        if not pairs:
            fb_vg.add([v.index], 1.0, "REPLACE")
            continue
        pairs.sort(key=lambda kv: kv[1], reverse=True)
        kept = pairs[:4]
        dropped = pairs[4:]
        for vg, _ in dropped:
            vg.remove([v.index])
        wsum = sum(w for _, w in kept)
        if wsum <= 1e-8:
            fb_vg.add([v.index], 1.0, "REPLACE")
        else:
            for vg, w in kept:
                vg.add([v.index], w / wsum, "REPLACE")


def _add_knight_bones(arm_obj: bpy.types.Object) -> None:
    """Add Cape.01/Cape.02, Scabbard (for mount clearance), and the 4 Socket_* nodes."""
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones

    def add_bone(name: str, head: Tuple[float, float, float], tail: Tuple[float, float, float], parent_name: str, deform: bool = True) -> None:
        if name in eb:
            eb.remove(eb[name])
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.parent = eb[parent_name]
        b.use_deform = deform

    chest_pos = eb["J_Bip_C_UpperChest"].head.copy()
    hips_pos = eb["J_Bip_C_Hips"].head.copy()
    head_pos = eb["J_Bip_C_Head"].head.copy()
    r_hand = eb["J_Bip_R_Hand"].head.copy()
    l_hand = eb["J_Bip_L_Hand"].head.copy()

    # Draped cape bones anchored behind UpperChest
    add_bone("Cape.01", (0.0, 0.115, chest_pos.z + 0.10), (0.0, 0.165, chest_pos.z - 0.30), "J_Bip_C_UpperChest", deform=True)
    add_bone("Cape.02", (0.0, 0.165, chest_pos.z - 0.30), (0.0, 0.210, 0.42), "Cape.01", deform=True)

    # Hip scabbard bone (tilts cleanly outward in mount so sword never clips horse!)
    add_bone("Scabbard", (0.165, -0.02, hips_pos.z - 0.02), (0.235, 0.26, 0.48), "J_Bip_C_Hips", deform=True)

    # 4 unweighted socket nodes preserved via export_def_bones=False
    add_bone("Socket_RightHand", (r_hand.x - 0.045, r_hand.y - 0.010, r_hand.z - 0.015), (r_hand.x - 0.045, r_hand.y - 0.095, r_hand.z + 0.055), "J_Bip_R_Hand", deform=False)
    add_bone("Socket_LeftHand", (l_hand.x + 0.045, l_hand.y - 0.010, l_hand.z - 0.015), (l_hand.x + 0.045, l_hand.y - 0.095, l_hand.z + 0.055), "J_Bip_L_Hand", deform=False)
    add_bone("Socket_ChestFront", (0.0, -0.145, chest_pos.z + 0.05), (0.0, -0.255, chest_pos.z + 0.05), "J_Bip_C_UpperChest", deform=False)
    add_bone("Socket_HeadTop", (0.0, 0.0, head_pos.z + 0.22), (0.0, 0.0, head_pos.z + 0.34), "J_Bip_C_Head", deform=False)

    bpy.ops.object.mode_set(mode="OBJECT")


def _build_cuirass_from_tops(
    body_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    mat_steel: bpy.types.Material,
    mat_gold: bpy.types.Material,
) -> bpy.types.Object:
    """Conform a gleaming Gothic steel breastplate cleanly onto Fumiriya's VRoid chest/back
    (from Tops_01_CLOTH torso polygons), with gold collar/hem trim & exact chest skin weights.
    """
    cuirass = body_obj.copy()
    cuirass.data = body_obj.data.copy()
    cuirass.name = "Knight_Cuirass"
    cuirass.data.name = "Knight_Cuirass_Mesh"
    bpy.context.scene.collection.objects.link(cuirass)

    tops_idx = next(i for i, m in enumerate(cuirass.data.materials) if m and "Tops_01_CLOTH" in m.name)

    bm = bmesh.new()
    bm.from_mesh(cuirass.data)
    bm.faces.ensure_lookup_table()
    # Keep torso chest/abdomen faces of Tops_01_CLOTH (|x| < 0.148, z = 1.04 .. 1.44)
    keep = {
        f
        for f in bm.faces
        if f.material_index == tops_idx
        and abs(f.calc_center_median().x) < 0.148
        and 1.045 <= f.calc_center_median().z <= 1.440
    }
    del_f = [f for f in bm.faces if f not in keep]
    if del_f:
        bmesh.ops.delete(bm, geom=del_f, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")

    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * 0.009

    b_verts = {v for e in bm.edges if e.is_boundary for v in e.verts}
    for f in bm.faces:
        f.smooth = True
        f.material_index = 1 if any(v in b_verts for v in f.verts) else 0

    bm.to_mesh(cuirass.data)
    bm.free()

    cuirass.data.materials.clear()
    cuirass.data.materials.append(mat_steel)
    cuirass.data.materials.append(mat_gold)

    cuirass.modifiers.clear()
    sol = cuirass.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.008
    sol.offset = 1.0
    sol.use_rim = True
    bpy.context.view_layer.objects.active = cuirass
    bpy.ops.object.modifier_apply(modifier="Solidify")

    arm_mod = cuirass.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = arm_obj
    arm_mod.use_vertex_groups = True

    return cuirass


def _build_knight_armor_and_cape(arm_obj: bpy.types.Object, body_obj: bpy.types.Object) -> List[bpy.types.Object]:
    """Create steel/gold cuirass, chest sunburst crest & belt, pauldrons, vambraces,
    poleyns & greaves, royal circlet, royal-navy/crimson velvet cape, and hip-sheathed KayKit sword.
    """
    mats = [
        rig.make_pbr_material("Knight_SatinSteel", rig.hex_rgba("#C2CAD6"), metallic=0.86, roughness=0.28),
        rig.make_pbr_material("Knight_BrightSteel", rig.hex_rgba("#D8DFEA"), metallic=0.90, roughness=0.22),
        rig.make_pbr_material("Knight_Gold", rig.hex_rgba("#E4B64D"), metallic=0.88, roughness=0.28),
        rig.make_pbr_material("Knight_Ruby", rig.hex_rgba("#CC1E44"), metallic=0.10, roughness=0.30),
        rig.make_pbr_material("Knight_Leather", rig.hex_rgba("#3E2418"), metallic=0.0, roughness=0.72),
        rig.make_pbr_material("Knight_CapeNavy", rig.hex_rgba("#1C3268"), metallic=0.0, roughness=0.84),
        rig.make_pbr_material("Knight_CapeCrimson", rig.hex_rgba("#8C1E2E"), metallic=0.0, roughness=0.84),
    ]
    M_STEEL, M_BRIGHT, M_GOLD, M_RUBY, M_LEATHER, M_CAPE_NAVY, M_CAPE_CRIMSON = range(7)

    created: List[bpy.types.Object] = []

    def skin_part(obj: bpy.types.Object, region: str) -> None:
        def wfn(co: Vector, _mi: int) -> Dict[str, float]:
            x, y, z = co.x, co.y, co.z
            if region == "circlet":
                return {"J_Bip_C_Head": 1.0}
            if region == "chest":
                return {"J_Bip_C_UpperChest": 1.0}
            if region == "belt":
                return {"J_Bip_C_Hips": 0.85, "J_Bip_C_Spine": 0.15}
            if region == "scabbard":
                return {"Scabbard": 1.0}
            if region == "cape":
                if z > 1.32:
                    t = max(0.0, min(1.0, (1.44 - z) / 0.12))
                    return {"J_Bip_C_UpperChest": 1.0 - 0.65 * t, "Cape.01": 0.65 * t}
                elif z > 0.86:
                    t = max(0.0, min(1.0, (1.32 - z) / 0.46))
                    return {"Cape.01": 1.0 - t, "Cape.02": t}
                return {"Cape.02": 1.0}
            if region in ("arm_l", "arm_r"):
                side = "L" if region == "arm_l" else "R"
                if abs(x) < 0.25:
                    t = max(0.0, min(1.0, (abs(x) - 0.13) / 0.12))
                    return {f"J_Bip_{side}_Shoulder": 1.0 - 0.80 * t, f"J_Bip_{side}_UpperArm": 0.80 * t}
                elif abs(x) < 0.34:
                    return {f"J_Bip_{side}_UpperArm": 1.0}
                return {f"J_Bip_{side}_LowerArm": 0.92, f"J_Bip_{side}_Hand": 0.08}
            if region in ("leg_l", "leg_r"):
                side = "L" if region == "leg_l" else "R"
                if z > 0.52:
                    return {f"J_Bip_{side}_UpperLeg": 0.70, f"J_Bip_{side}_LowerLeg": 0.30}
                return {f"J_Bip_{side}_LowerLeg": 0.90, f"J_Bip_{side}_Foot": 0.10}
            return {"J_Bip_C_Hips": 1.0}

        rig.assign_weights(obj, arm_obj, wfn, max_influences=4)
        created.append(obj)

    # 1. Form-fitting Steel & Gold Cuirass
    cuirass = _build_cuirass_from_tops(body_obj, arm_obj, mats[M_STEEL], mats[M_GOLD])
    created.append(cuirass)

    # 2. Steel Gorget (covering school collar/V-neck), Chest Sunburst Emblem & Twin Gold Cape Clasps
    pch = rig.PartSculptor("chest", mats)
    # Sculpted steel gorget wrapping cleanly around neck & upper chest
    pch.add_ring_loft(
        [
            [(0.128 * math.sin(2.0 * math.pi * k / 24), -0.122 * math.cos(2.0 * math.pi * k / 24) + 0.005, 1.335) for k in range(24)],
            [(0.105 * math.sin(2.0 * math.pi * k / 24), -0.098 * math.cos(2.0 * math.pi * k / 24) + 0.006, 1.398) for k in range(24)],
            [(0.072 * math.sin(2.0 * math.pi * k / 24), -0.068 * math.cos(2.0 * math.pi * k / 24) + 0.006, 1.448) for k in range(24)],
        ],
        mat_idx=M_STEEL,
        crease_rings=(0, 2),
    )
    pch.add_ring_loft(
        [
            [(0.073 * math.sin(2.0 * math.pi * k / 24), -0.069 * math.cos(2.0 * math.pi * k / 24) + 0.006, 1.442) for k in range(24)],
            [(0.074 * math.sin(2.0 * math.pi * k / 24), -0.070 * math.cos(2.0 * math.pi * k / 24) + 0.006, 1.454) for k in range(24)],
        ],
        mat_idx=M_GOLD,
    )
    # Auremont Gold & Ruby Sunburst Crest gleaming cleanly OUTSIDE cuirass front (y = -0.144)
    cc = Vector((0.0, -0.144, 1.265))
    pch.add_ellipsoid(tuple(cc), (0.028, 0.009, 0.028), seg_u=12, seg_v=8, mat_idx=M_GOLD)
    pch.add_ellipsoid((cc.x, cc.y - 0.006, cc.z), (0.015, 0.007, 0.015), seg_u=10, seg_v=6, mat_idx=M_RUBY)
    for i in range(8):
        ang = i * math.pi / 4.0
        rl = 0.056 if i % 2 == 0 else 0.038
        pch.add_capsule(tuple(cc), (cc.x + math.cos(ang) * rl, cc.y - 0.004, cc.z + math.sin(ang) * rl), 0.004, 0.002, seg=6, cap_rings=2, mat_idx=M_GOLD)
    for sgn in (-1.0, 1.0):
        pch.add_ellipsoid((sgn * 0.125, -0.062, 1.412), (0.020, 0.016, 0.020), seg_u=10, seg_v=6, mat_idx=M_GOLD)
    # Sleek armored steel & gold gorget covering school shirt collar cleanly
    pch.add_ring_loft(
        [
            [(0.095 * math.sin(2 * math.pi * k / 24), -0.078 * math.cos(2 * math.pi * k / 24) - 0.004, 1.380) for k in range(24)],
            [(0.076 * math.sin(2 * math.pi * k / 24), -0.064 * math.cos(2 * math.pi * k / 24) - 0.002, 1.425) for k in range(24)],
        ],
        mat_idx=M_BRIGHT,
        crease_rings=(0, 1),
    )
    pch.add_ring_loft(
        [
            [(0.076 * math.sin(2 * math.pi * k / 24), -0.064 * math.cos(2 * math.pi * k / 24) - 0.002, 1.425) for k in range(24)],
            [(0.071 * math.sin(2 * math.pi * k / 24), -0.060 * math.cos(2 * math.pi * k / 24) - 0.002, 1.442) for k in range(24)],
        ],
        mat_idx=M_GOLD,
        crease_rings=(0, 1),
    )
    skin_part(pch.build_object("Knight_ChestCrest", subsurf_levels=1), "chest")

    # 3. Cinched Leather Sword Belt & Gold Buckle (proud of Cuirass waist at x=0.165, y=-0.142)
    pbl = rig.PartSculptor("belt", mats)
    pbl.add_ring_loft(
        [
            [(0.165 * math.sin(2.0 * math.pi * k / 28), -0.142 * math.cos(2.0 * math.pi * k / 28), 1.028) for k in range(28)],
            [(0.168 * math.sin(2.0 * math.pi * k / 28), -0.144 * math.cos(2.0 * math.pi * k / 28), 1.072) for k in range(28)],
        ],
        mat_idx=M_LEATHER,
        crease_rings=(0, 1),
    )
    pbl.add_box((0.0, -0.148, 1.050), (0.054, 0.016, 0.046), bevel=0.004, crease=0.6, mat_idx=M_GOLD)
    pbl.add_box((0.0, -0.154, 1.050), (0.024, 0.014, 0.022), bevel=0.003, crease=0.6, mat_idx=M_RUBY)
    skin_part(pbl.build_object("Knight_Belt", subsurf_levels=1), "belt")

    # 4. Curved Layered Gothic Pauldrons & Forearm Vambraces (VRoid T-pose arms along +-X at z ~ 1.40)
    sh_z = float(arm_obj.data.bones["J_Bip_L_UpperArm"].head_local.z)
    el_x = abs(float(arm_obj.data.bones["J_Bip_L_LowerArm"].head_local.x))
    wr_x = abs(float(arm_obj.data.bones["J_Bip_L_Hand"].head_local.x))
    sh_x = abs(float(arm_obj.data.bones["J_Bip_L_UpperArm"].head_local.x))

    for sgn, reg in ((1.0, "arm_l"), (-1.0, "arm_r")):
        pa = rig.PartSculptor(reg, mats)

        # Layered curved shoulder pauldron hugging upper deltoid
        def pauldron_fn(u: float, v: float, sg=sgn) -> Tuple[float, float, float]:
            ang = (u - 0.5) * 1.15 * math.pi
            x = sg * (sh_x - 0.015 + 0.135 * v)
            rad = 0.068 + 0.016 * math.sin(math.pi * v)
            return (x, math.sin(ang) * rad - 0.005, sh_z + 0.012 + math.cos(ang) * rad)

        pa.add_thick_shell(14, 6, lambda u, v: pauldron_fn(u, v * 0.85), thickness=0.012, mat_outer=M_BRIGHT, mat_inner=M_STEEL, wrap_u=False, crease_border=True)
        pa.add_thick_shell(14, 2, lambda u, v: pauldron_fn(u, 0.85 + 0.15 * v), thickness=0.013, mat_outer=M_GOLD, mat_inner=M_GOLD, wrap_u=False, crease_border=True)

        # Tapered forearm vambrace (from elbow to wrist) leaving hand & fingers clean
        def arm_ring(xp: float, r: float) -> List[Tuple[float, float, float]]:
            return [
                (xp, -0.010 + r * math.cos(2.0 * math.pi * k / 12), sh_z - 0.008 + r * math.sin(2.0 * math.pi * k / 12))
                for k in range(12)
            ]

        pa.add_ring_loft(
            [
                arm_ring(sgn * (el_x + 0.015), 0.050),
                arm_ring(sgn * ((el_x + wr_x) * 0.5), 0.046),
                arm_ring(sgn * (wr_x - 0.020), 0.039),
            ],
            mat_idx=M_STEEL,
        )
        # Gold wrist & elbow bands
        pa.add_ring_loft([arm_ring(sgn * (wr_x - 0.026), 0.041), arm_ring(sgn * (wr_x - 0.012), 0.040)], mat_idx=M_GOLD)
        pa.add_ellipsoid((sgn * el_x, 0.038, sh_z - 0.008), (0.030, 0.018, 0.032), seg_u=10, seg_v=6, mat_idx=M_GOLD)
        skin_part(pa.build_object(f"Knight_{reg}", subsurf_levels=1), reg)

    # 5. Winged Knee Poleyns & Sculpted Shin Greaves (leaving boots grounded at Z = 0.0)
    knee_z = float(arm_obj.data.bones["J_Bip_L_LowerLeg"].head_local.z)
    ankle_z = float(arm_obj.data.bones["J_Bip_L_Foot"].head_local.z)
    for sgn, reg in ((1.0, "leg_l"), (-1.0, "leg_r")):
        pl = rig.PartSculptor(reg, mats)
        lx = float(arm_obj.data.bones[f"J_Bip_{'L' if sgn > 0 else 'R'}_LowerLeg"].head_local.x)

        def leg_ring(z_pos: float, rx: float, ry: float, y_off: float = -0.005) -> List[Tuple[float, float, float]]:
            return [
                (lx + rx * math.cos(2.0 * math.pi * k / 14), y_off + ry * math.sin(2.0 * math.pi * k / 14), z_pos)
                for k in range(14)
            ]

        # Contoured calf greaves (z = ankle+0.03 .. knee-0.02)
        pl.add_ring_loft(
            [
                leg_ring(ankle_z + 0.035, 0.048, 0.052),
                leg_ring(ankle_z + 0.160, 0.056, 0.062),
                leg_ring(knee_z - 0.040, 0.058, 0.062),
            ],
            mat_idx=M_STEEL,
        )
        # Winged diamond poleyn over front knee
        pl.add_ellipsoid((lx, -0.055, knee_z), (0.046, 0.026, 0.052), seg_u=12, seg_v=8, mat_idx=M_BRIGHT)
        pl.add_box((lx + sgn * 0.054, -0.022, knee_z), (0.014, 0.040, 0.046), bevel=0.004, crease=0.6, mat_idx=M_GOLD)
        skin_part(pl.build_object(f"Knight_{reg}", subsurf_levels=1), reg)

    # 6. Royal Silver & Gold Circlet Crown on Brow (proud of front bangs so clearly visible!)
    pcr = rig.PartSculptor("circlet", mats)
    head_c = arm_obj.data.bones["J_Bip_C_Head"].head_local.copy()
    cz = head_c.z + 0.148
    pcr.add_ring_loft(
        [
            [(0.112 * math.sin(2.0 * math.pi * k / 28), -0.138 * math.cos(2.0 * math.pi * k / 28) + 0.002, cz - 0.012) for k in range(28)],
            [(0.110 * math.sin(2.0 * math.pi * k / 28), -0.136 * math.cos(2.0 * math.pi * k / 28) + 0.002, cz + 0.014) for k in range(28)],
        ],
        mat_idx=M_BRIGHT,
        crease_rings=(0, 1),
    )
    pcr.add_ellipsoid((0.0, -0.138, cz + 0.014), (0.024, 0.009, 0.028), seg_u=10, seg_v=8, mat_idx=M_GOLD)
    pcr.add_ellipsoid((0.0, -0.144, cz + 0.014), (0.013, 0.007, 0.016), seg_u=8, seg_v=6, mat_idx=M_RUBY)
    skin_part(pcr.build_object("Knight_Circlet", subsurf_levels=1), "circlet")

    # 7. Flowing Royal-Navy & Crimson-Lined Velvet Cape (hem at z = 0.42m, clear of ground & horse!)
    pc = rig.PartSculptor("cape", mats)

    def cape_pos(u: float, v: float) -> Tuple[float, float, float]:
        su = u * 2.0 - 1.0
        z = 1.44 - v * 1.02
        width = 0.175 + 0.145 * (v ** 0.85)
        x = su * width
        pleat = 0.018 * math.sin(su * 10.0) * (0.20 + 0.80 * v)
        y = 0.105 + 0.105 * (v ** 0.85) - (su * su) * (0.045 * (1.0 - 0.35 * v)) + pleat
        return (x, y, z)

    pc.add_thick_shell(22, 12, lambda u, v: cape_pos(u, v * 0.93), thickness=0.018, mat_outer=M_CAPE_NAVY, mat_inner=M_CAPE_CRIMSON, wrap_u=False, crease_border=True)
    pc.add_thick_shell(22, 2, lambda u, v: cape_pos(u, 0.93 + 0.07 * v), thickness=0.019, mat_outer=M_GOLD, mat_inner=M_GOLD, wrap_u=False, crease_border=True)
    skin_part(pc.build_object("Knight_Cape", subsurf_levels=1), "cape")

    # 8. Hip-Sheathed KayKit CC0 Sword + Concentric Leather/Gold Scabbard (weighted to 'Scabbard')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SWORD_GLTF_PATH))
    sw_obj = next(o for o in bpy.data.objects if o not in before and o.type == "MESH")
    sw_obj.name = "Knight_HipSword"
    sw_mat = next((m for m in sw_obj.data.materials if m), None)
    if sw_mat:
        sw_mat.blend_method = "OPAQUE"
        sw_mat.use_backface_culling = True
        for n in sw_mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Metallic"].default_value = 0.40
                n.inputs["Roughness"].default_value = 0.35
            if n.type == "TEX_IMAGE" and n.image and not n.image.packed_file:
                try:
                    n.image.pack()
                except Exception:
                    pass

    bpy.ops.object.select_all(action="DESELECT")
    sw_obj.select_set(True)
    bpy.context.view_layer.objects.active = sw_obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    sw_verts = sw_obj.data.vertices
    sw_c = sum((v.co for v in sw_verts), Vector((0.0, 0.0, 0.0))) / max(1, len(sw_verts))
    sw_rot = Euler((-2.25, 0.0, -0.10), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(0.36, 4)
    sw_target = Vector((0.185, 0.175, 0.805))
    for v in sw_verts:
        v.co = (sw_rot @ (v.co - sw_c)) + sw_target
    sw_obj.data.update()
    # Compute exact blade axis from transformed sword vertices so scabbard encloses blade cleanly
    sw_pts = [v.co.copy() for v in sw_verts]
    tip_pt = max(sw_pts, key=lambda p: p.y - p.z)
    hilt_pt = min(sw_pts, key=lambda p: p.y - p.z)
    skin_part(sw_obj, "scabbard")

    psc = rig.PartSculptor("scabbard", mats)
    scab_top = hilt_pt.lerp(tip_pt, 0.24)
    scab_bot = tip_pt + (tip_pt - hilt_pt).normalized() * 0.02
    psc.add_capsule(tuple(scab_top), tuple(scab_bot), 0.026, 0.017, seg=10, cap_rings=2, mat_idx=M_LEATHER)
    psc.add_capsule(tuple(scab_top), tuple(scab_top.lerp(scab_bot, 0.14)), 0.030, 0.028, seg=10, cap_rings=2, mat_idx=M_GOLD)
    psc.add_capsule(tuple(scab_bot.lerp(scab_top, 0.14)), tuple(scab_bot), 0.022, 0.013, seg=10, cap_rings=2, mat_idx=M_GOLD)
    skin_part(psc.build_object("Knight_Scabbard", subsurf_levels=1), "scabbard")

    return created


def build_knight() -> Path:
    rig.reset_scene()

    # 1. Import CC0 Male VRoid base (Sakurada_Fumiriya.vrm)
    bpy.ops.import_scene.gltf(filepath=str(VRM_PATH))

    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body_obj = bpy.data.objects["Body"]
    face_obj = bpy.data.objects["Face"]
    hair_obj = bpy.data.objects["Hair001"]

    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere") or (o.type == "EMPTY" and len(o.children) == 0):
            bpy.data.objects.remove(o, do_unlink=True)

    # 2. Rotate 180 deg Z (-Y front) and scale 0.91 (~1.75m heroic knight)
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.rotation_mode = "XYZ"
    arm_obj.rotation_euler = (0.0, 0.0, math.pi)
    arm_obj.scale = (KNIGHT_SCALE, KNIGHT_SCALE, KNIGHT_SCALE)
    bpy.context.view_layer.update()
    arm_obj.select_set(True)
    for ch in arm_obj.children:
        if ch.type == "MESH":
            ch.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # 3. Clear shape keys, strip school tie, convert VRM materials to knight palette
    for mobj in (body_obj, face_obj, hair_obj):
        if mobj.data.shape_keys is not None:
            mobj.shape_key_clear()
    _strip_materials_from_mesh(body_obj, ["M00_001_01_AccessoryNeck_01_CLOTH"])

    for mat in list(bpy.data.materials):
        if not (mat.name.startswith("M00_") or mat.name.startswith("F00_")):
            continue
        img = _extract_primary_image(mat)
        if "Tops_01_CLOTH" in mat.name and img is not None:
            _recolor_knight_tops_image(img)
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.56, specular=0.30, double_sided=False)
        elif "Bottoms_01_CLOTH" in mat.name and img is not None:
            _recolor_knight_bottoms_image(img)
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.70, specular=0.22, double_sided=False)
        elif "Shoes_01_CLOTH" in mat.name and img is not None:
            _recolor_knight_shoes_image(img)
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.36, metallic=0.52, specular=0.45, double_sided=False)
        elif "Body_00_SKIN" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="CLIP", roughness=0.62, specular=0.22, double_sided=False)
        elif "Face_00_SKIN" in mat.name or "FaceMouth_00_FACE" in mat.name or "EyeWhite_00_EYE" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.60, specular=0.20, double_sided=False)
        elif "EyeIris_00_EYE" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="CLIP", roughness=0.38, specular=0.35, double_sided=False)
        elif any(k in mat.name for k in ("FaceEyeline", "FaceEyelash", "FaceBrow", "EyeHighlight", "EyeExtra")):
            _set_principled_material(mat, img=img, blend_mode="BLEND", roughness=0.55, specular=0.20, double_sided=False)
        elif "HairBack_00_HAIR" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="CLIP", roughness=0.62, specular=0.24, double_sided=False)
        elif "Hair_00_HAIR" in mat.name:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.56, specular=0.26, double_sided=False)
        else:
            _set_principled_material(mat, img=img, blend_mode="OPAQUE", roughness=0.65, specular=0.22, double_sided=False)

    # 4. Add Knight Cape/Scabbard/Socket bones & sculpted armor + cape + sword
    _add_knight_bones(arm_obj)
    extra_meshes = _build_knight_armor_and_cape(arm_obj, body_obj)

    # 5. Normalize all skin weights & ground strictly from boots (Shoes_01_CLOTH / Body)
    _normalize_mesh_weights(body_obj, arm_obj, "J_Bip_C_Hips")
    _normalize_mesh_weights(face_obj, arm_obj, "J_Bip_C_Head")
    _normalize_mesh_weights(hair_obj, arm_obj, "J_Bip_C_Head")
    for em in extra_meshes:
        _normalize_mesh_weights(em, arm_obj, "J_Bip_C_Hips")

    all_meshes = [body_obj, face_obj, hair_obj] + extra_meshes
    min_z = min(v.co.z for v in body_obj.data.vertices)
    if abs(min_z) > 1e-4:
        for m in all_meshes:
            for v in m.data.vertices:
                v.co.z -= min_z
            m.data.update()

    # 6. Retarget all 14 CC0 animations onto Fumiriya's VRoid rig (including wide-straddle mount)
    clips = rig.retarget_animation_library(arm_obj, style="knight")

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
        f"[build_knight] mount hips_z={mount_hips_z:.3f}m | rel_sock: "
        f"kneeL=({l_knee.x:+.3f},{l_knee.y+seat_off_z:+.3f},{l_knee.z+seat_off_y:+.3f}) "
        f"footL=({l_foot.x:+.3f},{l_foot.y+seat_off_z:+.3f},{l_foot.z+seat_off_y:+.3f}) "
        f"footR=({r_foot.x:+.3f},{r_foot.y+seat_off_z:+.3f},{r_foot.z+seat_off_y:+.3f}) "
        f"toeL=({l_toe.x:+.3f},{l_toe.y+seat_off_z:+.3f},{l_toe.z+seat_off_y:+.3f}) "
        f"handL=({l_hand.x:+.3f},{l_hand.y+seat_off_z:+.3f},{l_hand.z+seat_off_y:+.3f})",
        flush=True,
    )

    blend_path = HERE / "knight.blend"
    out_dir = ROOT / "assets" / "characters" / "knight"
    out_dir.mkdir(parents=True, exist_ok=True)
    glb_path = out_dir / "knight.glb"

    rig.save_blend(str(blend_path))
    rig.export_character_glb(arm_obj, str(glb_path))

    manifest = {
        "schema_version": 1,
        "id": "knight",
        "display_name": "Auremont Knight",
        "display_name_zh": "奥雷蒙骑士",
        "model_path": "knight.glb",
        "scene_index": 0,
        "scale": 1.0,
        "yaw_offset_rad": 3.14159265,
        "height_m": 1.75,
        "collision_radius_m": 0.28,
        "mount_seat_offset_y": seat_off_y,
        "mount_seat_offset_z": seat_off_z,
        "walk_stride_m": 1.28,
        "run_stride_m": 2.28,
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
    print(f"[build_knight] Saved {blend_path} and {glb_path} ({total_v} verts across {len(all_meshes)} meshes)", flush=True)
    return glb_path


if __name__ == "__main__":
    build_knight()
