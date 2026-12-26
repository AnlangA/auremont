"""Builds the shared interactive gift prop (art/characters/props.blend,
assets/props/rose_gift.glb).

Origin (0, 0, 0) is at the stem grip handle, stem extending along +Z (Blender)
which exports as +Y (glTF), matching Socket_RightHand local +Y axis.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import common_rig as rig


M_STEM = 0
M_LEAF = 1
M_PETAL_OUTER = 2
M_PETAL_INNER = 3
M_GOLD_RIBBON = 4
M_HEART_CHARM = 5


def build_props() -> Path:
    rig.reset_scene()

    mats = [
        rig.make_pbr_material("Rose_Stem", "#2e6f3e", metallic=0.0, roughness=0.52),
        rig.make_pbr_material("Rose_Leaf", "#3d8b4b", metallic=0.0, roughness=0.44, sheen=0.2),
        rig.make_pbr_material("Rose_PetalOuter", "#e83865", metallic=0.0, roughness=0.42, sheen=0.55),
        rig.make_pbr_material("Rose_PetalInner", "#ff668e", metallic=0.0, roughness=0.38, sheen=0.60),
        rig.make_pbr_material("Rose_GoldRibbon", "#f0be4a", metallic=0.82, roughness=0.24, coat=0.2),
        rig.make_pbr_material("Rose_HeartCharm", "#ff477e", metallic=0.15, roughness=0.18, coat=0.70, emission="#54061d", emission_strength=0.30),
    ]

    mb = rig.MeshBuilder()

    # 1. Slender emerald stem (grip at Z=0.0, base Z=-0.08, blossom at Z=0.25)
    mb.add_tube(
        [
            ((0.0, 0.0, -0.085), 0.0055, 0.0055),
            ((0.0, 0.0, 0.000), 0.0065, 0.0065),
            ((0.002, -0.003, 0.110), 0.0060, 0.0060),
            ((0.004, -0.005, 0.225), 0.0065, 0.0065),
        ],
        seg=12,
        mat_idx=M_STEM,
    )

    # 2. Emerald leaves along upper stem
    for side, z_l, yaw in ((1.0, 0.115, 0.45), (-1.0, 0.150, -0.55)):
        c = Vector((side * 0.032, -0.012, z_l))
        mb.add_ellipsoid(tuple(c), (0.034, 0.018, 0.004), seg_u=14, seg_v=6, mat_idx=M_LEAF, rot_euler=(0.35, side * -0.45, yaw))
        mb.add_capsule((0.002, -0.003, z_l - 0.012), tuple(c), 0.003, 0.002, seg=8, mat_idx=M_STEM)

    # 3. Calyx sepals under blossom
    head_c = Vector((0.004, -0.005, 0.236))
    for i in range(5):
        a = 2.0 * math.pi * i / 5.0
        p = head_c + Vector((0.026 * math.cos(a), 0.026 * math.sin(a), -0.004))
        mb.add_capsule(tuple(head_c - Vector((0, 0, 0.010))), tuple(p), 0.008, 0.002, seg=8, mat_idx=M_LEAF)

    # 4. Lush sculpted rose blossom (center bud + spiraling inner & outer cupped petals)
    bud_c = Vector((0.004, -0.005, 0.268))
    mb.add_ellipsoid(tuple(bud_c), (0.020, 0.020, 0.028), seg_u=16, seg_v=10, mat_idx=M_PETAL_INNER)

    # Inner petal ring (6 petals)
    for i in range(6):
        a = 2.0 * math.pi * i / 6.0 + 0.2
        r = 0.024
        pc = bud_c + Vector((r * math.cos(a), r * math.sin(a), 0.002))
        mb.add_ellipsoid(tuple(pc), (0.020, 0.008, 0.028), seg_u=14, seg_v=8, mat_idx=M_PETAL_INNER, rot_euler=(0.30, 0.0, a + math.pi * 0.5))

    # Outer petal ring (8 petals, slightly darker crimson-pink & flared open)
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0 + 0.55
        r = 0.036
        pc = bud_c + Vector((r * math.cos(a), r * math.sin(a), -0.004))
        mb.add_ellipsoid(tuple(pc), (0.026, 0.009, 0.030), seg_u=14, seg_v=8, mat_idx=M_PETAL_OUTER, rot_euler=(0.55, 0.0, a + math.pi * 0.5))

    # 5. Golden satin ribbon wrap + bow at grip (0, 0, 0) + dangling heart charm
    mb.add_loft([(-0.018, 0.010, 0.010, 0.0, 0.0), (0.018, 0.010, 0.010, 0.0, 0.0)], seg=16, mat_idx=M_GOLD_RIBBON)
    for sgn in (1.0, -1.0):
        mb.add_ellipsoid((sgn * 0.022, -0.012, 0.004), (0.018, 0.007, 0.012), seg_u=12, seg_v=8, mat_idx=M_GOLD_RIBBON, rot_euler=(0.1, sgn * -0.25, 0.0))
        mb.add_capsule((sgn * 0.006, -0.012, -0.004), (sgn * 0.018, -0.016, -0.038), 0.004, 0.005, seg=8, mat_idx=M_GOLD_RIBBON)

    # Small dangling heart charm right below bow
    hc = Vector((0.0, -0.016, -0.028))
    mb.add_ellipsoid((hc.x - 0.006, hc.y, hc.z + 0.004), (0.008, 0.005, 0.008), seg_u=10, seg_v=6, mat_idx=M_HEART_CHARM)
    mb.add_ellipsoid((hc.x + 0.006, hc.y, hc.z + 0.004), (0.008, 0.005, 0.008), seg_u=10, seg_v=6, mat_idx=M_HEART_CHARM)
    mb.add_capsule((hc.x, hc.y, hc.z - 0.010), (hc.x, hc.y, hc.z + 0.003), 0.002, 0.009, seg=10, mat_idx=M_HEART_CHARM)

    obj = mb.finalize("RoseGift", mats)

    blend_path = HERE / "props.blend"
    out_dir = ROOT / "assets" / "props"
    out_dir.mkdir(parents=True, exist_ok=True)
    glb_path = out_dir / "rose_gift.glb"

    rig.save_blend(str(blend_path))
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_animations=False,
        export_tangents=True,
        export_apply=True,
    )
    print(f"[build_props] Saved {blend_path} and {glb_path} ({len(obj.data.vertices)} verts)", flush=True)
    return glb_path


if __name__ == "__main__":
    build_props()
