"""Renders studio multi-angle & action-pose proof images from the exported GLB assets
into previews/characters/*.png.

Run via:
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P art/characters/render_characters.py
"""

from __future__ import annotations

import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT_DIR = ROOT / "previews" / "characters"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import common_rig as rig


def setup_studio_scene() -> bpy.types.Scene:
    scene = rig.reset_scene()
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.render.image_settings.file_format = "PNG"

    # Soft bright studio sky/ambient world
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.72, 0.78, 0.88, 1.0)
        bg.inputs[1].default_value = 0.75

    # Studio floor disc at Z = 0.0 (to verify feet sit cleanly on floor with soft contact shadow)
    mb = rig.MeshBuilder()
    floor_mat = rig.make_pbr_material("StudioFloor", "#d8dde6", metallic=0.0, roughness=0.72)
    mb.add_loft(
        [
            (-0.02, 4.5, 4.5, 0.0, 0.0),
            (0.00, 4.5, 4.5, 0.0, 0.0),
        ],
        seg=48,
        mat_idx=0,
    )
    floor_obj = mb.finalize("StudioFloor", [floor_mat])
    floor_obj.location = (0.0, 0.0, 0.0)

    # 3-Point Studio Lighting
    def add_area_light(name: str, loc: Tuple[float, float, float], target: Tuple[float, float, float], energy: float, size: float, color: Tuple[float, float, float]):
        ldata = bpy.data.lights.new(name, "AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        lobj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return lobj

    add_area_light("KeyLight", (-2.6, -3.2, 3.0), (0.0, 0.0, 0.95), 420.0, 2.2, (1.0, 0.96, 0.90))
    add_area_light("FillLight", (3.0, -2.2, 2.1), (0.0, 0.0, 0.90), 210.0, 2.8, (0.86, 0.92, 1.0))
    add_area_light("RimLight", (0.2, 3.2, 2.8), (0.0, 0.0, 1.05), 340.0, 2.0, (1.0, 0.98, 0.95))

    return scene


def set_camera(scene: bpy.types.Scene, eye: Tuple[float, float, float], target: Tuple[float, float, float], lens: float = 52.0) -> None:
    cam_obj = bpy.data.objects.get("StudioCam")
    if cam_obj is None:
        cam_data = bpy.data.cameras.new("StudioCam")
        cam_obj = bpy.data.objects.new("StudioCam", cam_data)
        scene.collection.objects.link(cam_obj)
    cam_obj.location = eye
    cam_obj.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 100.0
    scene.camera = cam_obj


def import_character_glb(glb_path: Path, name_prefix: str) -> bpy.types.Object:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    added = [o for o in bpy.data.objects if o not in before]
    arm_obj = None
    for o in added:
        if o.name.startswith("Icosphere"):
            o.hide_render = True
            o.hide_viewport = True
            continue
        o.name = f"{name_prefix}_{o.name}"
        if o.type == "ARMATURE":
            arm_obj = o
    assert arm_obj is not None, f"No armature imported from {glb_path}"
    return arm_obj


def import_prop_glb(glb_path: Path) -> bpy.types.Object:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    added = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in added if o.type == "MESH" and not o.name.startswith("Icosphere")]
    for o in added:
        if o.name.startswith("Icosphere"):
            o.hide_render = True
    assert meshes, f"No mesh imported from {glb_path}"
    return meshes[0]


def set_armature_clip_frame(arm_obj: bpy.types.Object, clip_name: str, frame: int) -> None:
    ad = arm_obj.animation_data
    assert ad is not None, f"Missing animation_data on {arm_obj.name}"
    for tr in ad.nla_tracks:
        tr.mute = (tr.name != clip_name)
    ad.action = None
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def render_to_file(scene: bpy.types.Scene, path: Path, width: int, height: int) -> None:
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def stitch_2x2(paths: List[Path], out_path: Path) -> None:
    imgs = [bpy.data.images.load(str(p), check_existing=False) for p in paths]
    w, h = imgs[0].size[0], imgs[0].size[1]
    canvas = np.zeros((h * 2, w * 2, 4), dtype=np.float32)
    # Note: Blender image pixel buffer origin is bottom-left!
    # Top-left quadrant = rows [h:2h, 0:w], Top-right = [h:2h, w:2w]
    # Bottom-left = [0:h, 0:w], Bottom-right = [0:h, w:2w]
    placements = [(h, 0), (h, w), (0, 0), (0, w)]
    for img, (r0, c0) in zip(imgs, placements):
        arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
        canvas[r0 : r0 + h, c0 : c0 + w] = arr
    out_img = bpy.data.images.new("ContactSheet", width=w * 2, height=h * 2, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = str(out_path)
    out_img.file_format = "PNG"
    out_img.save()
    for img in imgs:
        bpy.data.images.remove(img)
    bpy.data.images.remove(out_img)


def render_solo_character(glb_path: Path, prefix: str, cam_dist: float, target_z: float, actions_spec: List[Tuple[str, int, Tuple[float, float, float]]]) -> None:
    scene = setup_studio_scene()
    arm = import_character_glb(glb_path, prefix)

    # Front 3/4 portrait
    set_armature_clip_frame(arm, "idle", 1)
    set_camera(scene, (-0.95 * cam_dist / 3.0, -cam_dist, target_z + 0.14), (0.0, 0.0, target_z), lens=48.0)
    render_to_file(scene, OUT_DIR / f"{prefix}_front.png", 900, 1080)

    # Back 3/4 portrait
    set_camera(scene, (0.95 * cam_dist / 3.0, cam_dist, target_z + 0.14), (0.0, 0.0, target_z), lens=48.0)
    render_to_file(scene, OUT_DIR / f"{prefix}_back.png", 900, 1080)

    # Head/torso/face close-up portrait
    set_camera(scene, (-0.38, -1.32, target_z + 0.56), (0.0, 0.0, target_z + 0.44), lens=60.0)
    render_to_file(scene, OUT_DIR / f"{prefix}_closeup.png", 900, 900)

    # Wide saddle-straddle mount inspection render
    set_armature_clip_frame(arm, "mount", 12)
    set_camera(scene, (-1.65, -2.15, target_z + 0.25), (0.0, 0.0, target_z - 0.05), lens=46.0)
    render_to_file(scene, OUT_DIR / f"{prefix}_mount.png", 900, 900)

    # 2x2 Action contact sheet
    with tempfile.TemporaryDirectory() as tmpd:
        tiles: List[Path] = []
        for idx, (clip, frame, eye) in enumerate(actions_spec):
            set_armature_clip_frame(arm, clip, frame)
            set_camera(scene, eye, (0.0, 0.0, target_z), lens=46.0)
            tile_path = Path(tmpd) / f"{prefix}_tile_{idx}.png"
            render_to_file(scene, tile_path, 760, 620)
            tiles.append(tile_path)
        stitch_2x2(tiles, OUT_DIR / f"{prefix}_actions.png")


def render_duo_interactions() -> None:
    knight_glb = ROOT / "assets" / "characters" / "knight" / "knight.glb"
    princess_glb = ROOT / "assets" / "characters" / "princess" / "princess.glb"
    rose_glb = ROOT / "assets" / "props" / "rose_gift.glb"

    # 1. duo_greet: Knight bowing + Princess curtsying facing each other
    scene = setup_studio_scene()
    k_arm = import_character_glb(knight_glb, "Knight")
    p_arm = import_character_glb(princess_glb, "Princess")
    rose = import_prop_glb(rose_glb)
    rose.hide_render = True

    # Note: imported glTF armatures face -Y in Blender at rz = 0 (since export_yup mapped -Y -> +Z and import maps +Z -> -Y? Wait: +Z_gltf -> -Y_blender? No: in duo_greet, rz=+pi/2 made them face -Y, meaning rz=0 faces +X or -X! Let's inspect: at rz=0, Knight's front was facing -Y in knight_front.png? Wait: in knight_front.png, cam was at y=-3.2, so front of imported glb faces -Y at rz=0! Turning toward +X (right) is rz = +pi/2, turning 40 deg inward toward partner is rz = +0.72 and -0.72!)
    k_arm.location = (-0.64, 0.0, 0.0)
    k_arm.rotation_euler = (0.0, 0.0, 0.78)   # face 45 deg toward Princess (+X, -Y)
    p_arm.location = (0.64, 0.0, 0.0)
    p_arm.rotation_euler = (0.0, 0.0, -0.78)  # face 45 deg toward Knight (-X, -Y)
    set_armature_clip_frame(k_arm, "greet", 18)
    set_armature_clip_frame(p_arm, "greet", 20)
    set_camera(scene, (0.0, -3.55, 1.22), (0.0, 0.0, 0.96), lens=44.0)
    render_to_file(scene, OUT_DIR / "duo_greet.png", 1280, 900)

    # 2. duo_gift: Knight presenting rose_gift attached to Socket_RightHand, Princess reaching warmly
    rose.hide_render = False
    k_arm.location = (-0.62, 0.0, 0.0)
    k_arm.rotation_euler = (0.0, 0.0, 0.88)
    p_arm.location = (0.62, 0.0, 0.0)
    p_arm.rotation_euler = (0.0, 0.0, -0.88)
    set_armature_clip_frame(k_arm, "gift_give", 18)
    set_armature_clip_frame(p_arm, "gift_receive", 20)
    sock_pb = k_arm.pose.bones["Socket_RightHand"]
    rose.matrix_world = k_arm.matrix_world @ sock_pb.matrix
    set_camera(scene, (0.10, -3.55, 1.24), (0.0, 0.0, 0.96), lens=44.0)
    render_to_file(scene, OUT_DIR / "duo_gift.png", 1280, 900)

    # 3. duo_dance: Synchronized waltz
    rose.hide_render = True
    k_arm.location = (-0.58, 0.0, 0.0)
    k_arm.rotation_euler = (0.0, 0.0, 0.65)
    p_arm.location = (0.58, 0.0, 0.0)
    p_arm.rotation_euler = (0.0, 0.0, -0.65)
    set_armature_clip_frame(k_arm, "dance", 18)
    set_armature_clip_frame(p_arm, "dance", 12)
    set_camera(scene, (0.0, -3.65, 1.22), (0.0, 0.0, 0.96), lens=44.0)
    render_to_file(scene, OUT_DIR / "duo_dance.png", 1280, 900)

    # 4. duo_protect: Knight guarding ahead/beside Princess cheering
    k_arm.location = (-0.36, -0.35, 0.0)
    k_arm.rotation_euler = (0.0, 0.0, -0.18)
    p_arm.location = (0.36, 0.30, 0.0)
    p_arm.rotation_euler = (0.0, 0.0, 0.12)
    set_armature_clip_frame(k_arm, "protect", 14)
    set_armature_clip_frame(p_arm, "protect", 16)
    set_camera(scene, (-0.55, -4.05, 1.28), (0.0, 0.0, 0.96), lens=44.0)
    render_to_file(scene, OUT_DIR / "duo_protect.png", 1280, 900)


def render_horse() -> None:
    mounts = [
        (ROOT / "assets" / "mounts" / "warhorse" / "warhorse.glb", "Warhorse", "horse"),
        (ROOT / "assets" / "mounts" / "princess_horse" / "princess_horse.glb", "PrincessHorse", "princess_horse"),
    ]
    for horse_glb, prefix, out_prefix in mounts:
        scene = setup_studio_scene()
        arm = import_character_glb(horse_glb, prefix)
        set_armature_clip_frame(arm, "AnimalArmature|Idle", 1)
        set_camera(scene, (-2.30, -3.15, 1.50), (0.0, -0.25, 1.02), lens=40.0)
        render_to_file(scene, OUT_DIR / f"{out_prefix}_front.png", 1024, 900)
        set_camera(scene, (-3.85, -0.20, 1.35), (0.0, -0.22, 1.02), lens=42.0)
        render_to_file(scene, OUT_DIR / f"{out_prefix}_side.png", 1080, 860)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_solo_character(
        ROOT / "assets" / "characters" / "knight" / "knight.glb",
        "knight",
        cam_dist=3.20,
        target_z=0.98,
        actions_spec=[
            ("walk", 8, (-2.30, -2.10, 1.12)),
            ("run", 6, (-2.40, -2.00, 1.12)),
            ("greet", 18, (-1.90, -2.55, 1.12)),
            ("protect", 14, (-1.85, -2.60, 1.12)),
        ],
    )
    render_solo_character(
        ROOT / "assets" / "characters" / "princess" / "princess.glb",
        "princess",
        cam_dist=3.15,
        target_z=0.96,
        actions_spec=[
            ("walk", 8, (-2.25, -2.05, 1.08)),
            ("greet", 20, (-1.75, -2.55, 1.06)),
            ("dance", 12, (-1.80, -2.55, 1.06)),
            ("protect", 16, (-1.75, -2.55, 1.06)),
        ],
    )
    render_duo_interactions()
    render_horse()
    print(f"[render_characters] All proof renders written to {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
