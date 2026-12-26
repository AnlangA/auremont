"""Automated verification for Auremont character & prop assets.

Validates:
- assets/characters/registry.json
- All character & mount manifests (knight, princess, warhorse, princess_horse)
- Matching .blend source files and .glb binary exports
- glTF2 binary header, JSON/BIN chunk alignment, embedded buffer integrity
- Finite vertex POSITION, NORMAL, TANGENT (if present), valid triangle indices
- Normalized JOINTS_0 / WEIGHTS_0 skin weights (max 4 influences, valid joint indices)
- Unweighted Socket_* nodes present in glTF nodes (confirming export_def_bones=False)
- All declared animations in manifest present in glTF with >0 samplers & keyframes
- Rest-pose ground contact near Y = 0.0
- assets/props/rose_gift.glb validity
"""

from __future__ import annotations

import json
import mmap
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ART_CHARS = ROOT / "art" / "characters"

REQUIRED_ANIM_KEYS = [
    "idle",
    "walk",
    "run",
    "jump",
    "greet",
    "gift_give",
    "gift_receive",
    "dance",
    "protect",
    "high_five",
    "cheer",
    "row",
]

REQUIRED_SOCKET_KEYS = [
    "right_hand",
    "left_hand",
    "chest_front",
    "head_top",
]


def parse_glb(glb_path: Path) -> Tuple[Dict[str, Any], bytes]:
    assert glb_path.is_file(), f"Missing GLB: {glb_path}"
    data = glb_path.read_bytes()
    assert len(data) >= 28, f"GLB too short: {glb_path}"
    magic, ver, total_len, json_len, json_typ = struct.unpack_from("<4sIII4s", data, 0)
    assert magic == b"glTF", f"Bad glTF magic in {glb_path}: {magic!r}"
    assert ver == 2, f"Expected glTF v2 in {glb_path}, got {ver}"
    assert total_len == len(data), f"Length mismatch in {glb_path}: header={total_len}, actual={len(data)}"
    assert json_typ == b"JSON", f"Expected JSON chunk in {glb_path}, got {json_typ!r}"
    body = json.loads(data[20 : 20 + json_len].decode("utf-8"))
    bin_off = 20 + json_len
    bin_len, bin_typ = struct.unpack_from("<I4s", data, bin_off)
    assert bin_typ == b"BIN\x00", f"Expected BIN chunk in {glb_path}, got {bin_typ!r}"
    assert bin_off + 8 + bin_len == len(data), f"BIN chunk size mismatch in {glb_path}"
    bin_buf = data[bin_off + 8 : bin_off + 8 + bin_len]
    for buf in body.get("buffers", []):
        assert "uri" not in buf, f"External buffer URI not allowed in {glb_path}: {buf}"
    for img in body.get("images", []):
        assert "uri" not in img, f"External image URI not allowed in {glb_path}: {img}"
    return body, bin_buf


def read_accessor(body: Dict[str, Any], bin_buf: bytes, idx: int) -> np.ndarray:
    acc = body["accessors"][idx]
    bv = body["bufferViews"][acc["bufferView"]]
    dt = np.dtype({
        5120: "<i1",
        5121: "u1",
        5122: "<i2",
        5123: "<u2",
        5125: "<u4",
        5126: "<f4",
    }[acc["componentType"]])
    width = {
        "SCALAR": 1,
        "VEC2": 2,
        "VEC3": 3,
        "VEC4": 4,
        "MAT4": 16,
    }[acc["type"]]
    offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", dt.itemsize * width)
    return np.ndarray(
        shape=(acc["count"], width),
        dtype=dt,
        buffer=bin_buf,
        offset=offset,
        strides=(stride, dt.itemsize),
    )


def verify_character(manifest_path: Path, blend_path: Path, require_mount: bool = False) -> None:
    assert manifest_path.is_file(), f"Missing manifest: {manifest_path}"
    assert blend_path.is_file(), f"Missing .blend: {blend_path}"
    manifest = json.loads(manifest_path.read_text())
    assert manifest.get("schema_version") == 1, f"Bad schema_version in {manifest_path}"
    cid = manifest["id"]

    # Resolve model_path relative to manifest parent, then assets/
    rel_model = manifest["model_path"]
    glb_path = manifest_path.parent / rel_model
    if not glb_path.is_file():
        glb_path = ASSETS / rel_model
    body, bin_buf = parse_glb(glb_path)

    nodes = body.get("nodes", [])
    node_names = {n["name"]: idx for idx, n in enumerate(nodes) if "name" in n}
    assert len(nodes) > 0, f"No nodes in {glb_path}"

    # Verify sockets exist in glTF nodes
    sockets = manifest.get("sockets", {})
    for sk in REQUIRED_SOCKET_KEYS:
        assert sk in sockets, f"{cid}: missing socket key '{sk}' in manifest"
        sname = sockets[sk]
        assert sname in node_names, f"{cid}: socket node '{sname}' missing from {glb_path} (check export_def_bones=False!)"

    # Verify skins
    skins = body.get("skins", [])
    assert len(skins) >= 1, f"{cid}: no skins in {glb_path}"
    skin_joint_count = len(skins[0]["joints"])
    assert skin_joint_count >= 18, f"{cid}: expected >=18 skin joints, got {skin_joint_count}"

    # Verify meshes, vertices, normals, weights
    meshes = body.get("meshes", [])
    assert len(meshes) >= 1, f"{cid}: no meshes in {glb_path}"
    total_verts = 0
    total_tris = 0
    min_y = float("inf")
    max_y = float("-inf")

    for mesh in meshes:
        for prim in mesh.get("primitives", []):
            attrs = prim["attributes"]
            assert "POSITION" in attrs, f"{cid}: missing POSITION"
            assert "NORMAL" in attrs, f"{cid}: missing NORMAL"
            assert "JOINTS_0" in attrs, f"{cid}: missing JOINTS_0 (skinning missing!)"
            assert "WEIGHTS_0" in attrs, f"{cid}: missing WEIGHTS_0 (skinning missing!)"

            pos = read_accessor(body, bin_buf, attrs["POSITION"])
            nrm = read_accessor(body, bin_buf, attrs["NORMAL"])
            joints = read_accessor(body, bin_buf, attrs["JOINTS_0"])
            weights = read_accessor(body, bin_buf, attrs["WEIGHTS_0"])

            assert len(pos) > 0 and np.isfinite(pos).all(), f"{cid}: non-finite POSITION"
            assert len(nrm) == len(pos) and np.isfinite(nrm).all(), f"{cid}: non-finite NORMAL"
            nrm_len = np.linalg.norm(nrm, axis=1)
            assert (nrm_len > 0.5).all(), f"{cid}: degenerate zero NORMAL"

            if "TANGENT" in attrs:
                tan = read_accessor(body, bin_buf, attrs["TANGENT"])
                assert len(tan) == len(pos) and np.isfinite(tan).all(), f"{cid}: non-finite TANGENT"

            assert len(joints) == len(pos) and (joints < skin_joint_count).all(), f"{cid}: out-of-range joint index"
            assert len(weights) == len(pos) and np.isfinite(weights).all(), f"{cid}: non-finite WEIGHTS_0"
            wsum = weights.sum(axis=1)
            assert np.allclose(wsum, 1.0, atol=0.02), f"{cid}: unnormalized skin weights (min={wsum.min():.4f}, max={wsum.max():.4f})"

            if "indices" in prim:
                idx = read_accessor(body, bin_buf, prim["indices"])
                assert idx.size > 0 and idx.size % 3 == 0, f"{cid}: invalid index count"
                assert idx.max() < len(pos), f"{cid}: index out of bounds"
                total_tris += idx.size // 3

            total_verts += len(pos)
            min_y = min(min_y, float(pos[:, 1].min()))
            max_y = max(max_y, float(pos[:, 1].max()))

    assert abs(min_y) < 0.02, f"{cid}: feet not grounded at Y=0.0 (min_y={min_y:.4f})"

    # Verify animations
    anim_map = manifest.get("animations", {})
    for req in REQUIRED_ANIM_KEYS:
        assert req in anim_map, f"{cid}: missing required animation key '{req}' in manifest"
    if require_mount:
        assert "mount" in anim_map, f"{cid}: missing 'mount' animation key in manifest"

    gltf_anims = {a["name"]: a for a in body.get("animations", []) if "name" in a}
    for logical_key, clip_name in anim_map.items():
        assert clip_name in gltf_anims, f"{cid}: animation clip '{clip_name}' (for '{logical_key}') missing in {glb_path}"
        anim = gltf_anims[clip_name]
        assert len(anim.get("samplers", [])) > 0, f"{cid}: clip '{clip_name}' has 0 samplers"
        assert len(anim.get("channels", [])) > 0, f"{cid}: clip '{clip_name}' has 0 channels"
        for ch in anim["channels"]:
            sampler = anim["samplers"][ch["sampler"]]
            times = read_accessor(body, bin_buf, sampler["input"])
            vals = read_accessor(body, bin_buf, sampler["output"])
            assert len(times) > 0 and np.isfinite(times).all(), f"{cid}: empty/non-finite times in '{clip_name}'"
            assert len(vals) > 0 and np.isfinite(vals).all(), f"{cid}: empty/non-finite values in '{clip_name}'"
            # Guard against frame-1 / loop-seam pose spikes (e.g. NLA bleed into mount frame 1)
            if logical_key == "mount" and ch["target"].get("path") == "rotation" and vals.ndim == 2 and vals.shape[1] == 4 and len(vals) >= 2:
                norms = np.linalg.norm(vals, axis=1, keepdims=True)
                q = vals / np.maximum(norms, 1e-8)
                dots = np.clip(np.abs(np.sum(q[:-1] * q[1:], axis=1)), 0.0, 1.0)
                max_step = float(np.max(2.0 * np.arccos(dots)))
                seam_dot = float(np.clip(abs(np.dot(q[0], q[-1])), 0.0, 1.0))
                seam_step = float(2.0 * np.arccos(seam_dot))
                node_name = nodes[ch["target"]["node"]].get("name", "?")
                assert max_step < 0.25, f"{cid}: mount clip rotation spike on '{node_name}' ({max_step:.3f} rad)"
                assert seam_step < 0.25, f"{cid}: mount clip loop-seam jump on '{node_name}' ({seam_step:.3f} rad)"

    print(
        f"[OK] {cid:10s} | {total_verts:5d} verts | {total_tris:5d} tris | "
        f"joints={skin_joint_count:2d} | clips={len(gltf_anims):2d} | "
        f"Y=[{min_y:+.4f}, {max_y:+.4f}] | sockets={list(sockets.values())}"
    )


def verify_prop(glb_path: Path, blend_path: Path) -> None:
    assert blend_path.is_file(), f"Missing prop .blend: {blend_path}"
    body, bin_buf = parse_glb(glb_path)
    meshes = body.get("meshes", [])
    assert len(meshes) >= 1, f"No meshes in {glb_path}"
    total_verts = 0
    total_tris = 0
    for mesh in meshes:
        for prim in mesh.get("primitives", []):
            attrs = prim["attributes"]
            pos = read_accessor(body, bin_buf, attrs["POSITION"])
            nrm = read_accessor(body, bin_buf, attrs["NORMAL"])
            assert len(pos) > 0 and np.isfinite(pos).all(), "Non-finite prop POSITION"
            assert len(nrm) == len(pos) and np.isfinite(nrm).all(), "Non-finite prop NORMAL"
            if "indices" in prim:
                idx = read_accessor(body, bin_buf, prim["indices"])
                assert idx.size > 0 and idx.size % 3 == 0 and idx.max() < len(pos)
                total_tris += idx.size // 3
            total_verts += len(pos)
    print(f"[OK] rose_gift  | {total_verts:5d} verts | {total_tris:5d} tris | glb={glb_path.stat().st_size} bytes")


def verify_mount(manifest_path: Path, blend_path: Path) -> None:
    assert manifest_path.is_file(), f"Missing mount manifest: {manifest_path}"
    assert blend_path.is_file(), f"Missing mount .blend: {blend_path}"
    manifest = json.loads(manifest_path.read_text())
    mid = manifest["id"]
    glb_path = manifest_path.parent / manifest["model_path"]
    body, bin_buf = parse_glb(glb_path)

    nodes = body.get("nodes", [])
    node_names = {n.get("name") for n in nodes if "name" in n}
    sock_saddle = manifest.get("socket_saddle", "")
    assert sock_saddle and sock_saddle in node_names, f"{mid}: missing socket '{sock_saddle}'"

    skins = body.get("skins", [])
    assert len(skins) == 1, f"{mid}: expected 1 skin, got {len(skins)}"
    skin_joint_count = len(skins[0]["joints"])

    total_verts = 0
    total_tris = 0
    min_y = float("inf")
    max_y = float("-inf")
    for mesh in body.get("meshes", []):
        for prim in mesh.get("primitives", []):
            attrs = prim["attributes"]
            pos = read_accessor(body, bin_buf, attrs["POSITION"])
            nrm = read_accessor(body, bin_buf, attrs["NORMAL"])
            assert len(pos) > 0 and np.isfinite(pos).all(), f"{mid}: non-finite POSITION"
            assert len(nrm) == len(pos) and np.isfinite(nrm).all(), f"{mid}: non-finite NORMAL"
            min_y = min(min_y, float(pos[:, 1].min()))
            max_y = max(max_y, float(pos[:, 1].max()))
            if "JOINTS_0" in attrs and "WEIGHTS_0" in attrs:
                joints = read_accessor(body, bin_buf, attrs["JOINTS_0"])
                weights = read_accessor(body, bin_buf, attrs["WEIGHTS_0"])
                assert int(joints.max()) < skin_joint_count, f"{mid}: out-of-range joint index"
                wsum = weights.sum(axis=1)
                assert np.allclose(wsum, 1.0, atol=0.02), f"{mid}: skin weights do not sum to 1"
            if "indices" in prim:
                idx = read_accessor(body, bin_buf, prim["indices"])
                assert idx.size > 0 and idx.size % 3 == 0 and idx.max() < len(pos)
                total_tris += idx.size // 3
            total_verts += len(pos)

    assert -0.08 <= min_y <= 0.08, f"{mid}: mount rest min_y={min_y:.4f} not near ground 0.0"

    gltf_anims = {a.get("name"): a for a in body.get("animations", [])}
    anims_map = manifest.get("animations", {})
    for req_key in ("idle", "walk", "gallop", "jump"):
        assert req_key in anims_map, f"{mid}: missing required mount animation key '{req_key}'"
        clip_name = anims_map[req_key]
        assert clip_name in gltf_anims, f"{mid}: mount clip '{clip_name}' missing in GLB"
        anim = gltf_anims[clip_name]
        assert len(anim.get("samplers", [])) > 0, f"{mid}: empty samplers in '{clip_name}'"
        for sampler in anim["samplers"]:
            times = read_accessor(body, bin_buf, sampler["input"])
            vals = read_accessor(body, bin_buf, sampler["output"])
            assert len(times) > 0 and np.isfinite(times).all()
            assert len(vals) > 0 and np.isfinite(vals).all()

    print(
        f"[OK] {mid:10s} | {total_verts:5d} verts | {total_tris:5d} tris | "
        f"joints={skin_joint_count:2d} | clips={len(gltf_anims):2d} | "
        f"Y=[{min_y:+.4f}, {max_y:+.4f}] | socket={sock_saddle}"
    )


def main() -> int:
    reg_path = ASSETS / "characters" / "registry.json"
    assert reg_path.is_file(), f"Missing registry: {reg_path}"
    registry = json.loads(reg_path.read_text())
    assert registry.get("schema_version") == 1, "Bad registry schema_version"
    roles = registry.get("roles", {})
    assert "knight" in roles and "princess" in roles, f"Registry missing knight/princess: {roles}"

    verify_character(ASSETS / roles["knight"], ART_CHARS / "knight.blend", require_mount=True)
    verify_character(ASSETS / roles["princess"], ART_CHARS / "princess.blend", require_mount=True)
    verify_prop(ASSETS / "props" / "rose_gift.glb", ART_CHARS / "props.blend")

    mreg_path = ASSETS / "mounts" / "registry.json"
    assert mreg_path.is_file(), f"Missing mounts registry: {mreg_path}"
    mreg = json.loads(mreg_path.read_text())
    mounts = mreg.get("mounts", {})
    assert mreg.get("schema_version") == 1 and "knight" in mounts and "princess" in mounts, f"Bad mounts registry: {mreg}"
    verify_mount(ASSETS / mounts["knight"], ART_CHARS / "horse.blend")
    verify_mount(ASSETS / mounts["princess"], ART_CHARS / "princess_horse.blend")

    print("[PASS] All character, mount, and prop asset checks succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
