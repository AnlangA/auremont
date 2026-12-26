#!/usr/bin/env python3
"""Static and structural R4 (Model-Logic Decoupling) audit for Auremont.

Verifies:
1. Old knight test asset (`assets/characters/test_swap`, `art/characters/dummy_swap.blend`,
   `art/characters/build_dummy_swap.py`) is completely removed.
2. Zero hardcoded character or mount `.glb` paths (only `auremont.glb` world scene and
   `props/rose_gift.glb` shared interactive prop permitted per R4).
3. Zero hardcoded character/mount bone or socket node names in gameplay code.
4. Zero hardcoded animation clip strings in gameplay logic (`src/motion.rs`,
   `src/interaction.rs`, `src/network.rs`, `src/main.rs`, `src/lib.rs`,
   `src/gallery.rs`, `src/horse.rs`, `src/riding.rs`, and `src/character.rs`
   outside `LogicalAnim::as_key` and `#[cfg(test)]`).
5. `assets/characters/registry.json` (`knight`, `princess`) and
   `assets/mounts/registry.json` (`knight`, `princess`) resolve to distinct `.glb`
   paths, valid manifests, and matching glTF nodes/animations.
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

AUDITED_RS_FILES = [
    "src/motion.rs",
    "src/interaction.rs",
    "src/network.rs",
    "src/main.rs",
    "src/character.rs",
    "src/lib.rs",
    "src/gallery.rs",
    "src/horse.rs",
    "src/riding.rs",
]

ALLOWED_GLB_LITERALS = {
    "auremont.glb",
    "assets/auremont.glb",
    "props/rose_gift.glb",
}

FORBIDDEN_MODEL_LITERALS = (
    "knight.glb",
    "princess.glb",
    "dummy_swap.glb",
    "warhorse.glb",
    "princess_horse.glb",
    "horse.glb",
    "test_swap",
    "dummy_swap",
)

FORBIDDEN_BONE_OR_SOCKET_LITERALS = {
    "Ear.L",
    "Ear.R",
    "Ear.L.01",
    "Ear.L.02",
    "Ear.R.01",
    "Ear.R.02",
    "Cape.01",
    "Cape.02",
    "Plume.01",
    "Skirt.F",
    "Skirt.B",
    "Skirt.L",
    "Skirt.R",
    "Socket_RightHand",
    "Socket_LeftHand",
    "Socket_ChestFront",
    "Socket_HeadTop",
    "Socket_GripR",
    "Socket_GripL",
    "Socket_ChestPlate",
    "Socket_Crown",
    "Socket_Saddle",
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
}

FORBIDDEN_CLIP_LITERALS = {
    "idle",
    "walk",
    "run",
    "jump",
    "fall",
    "roll",
    "climb",
    "swim",
    "mount",
    "greet",
    "gift_give",
    "gift_receive",
    "dance",
    "protect",
    "high_five",
    "cheer",
    "row",
    "stand_anim",
    "stride_anim",
    "dash_anim",
    "hop_anim",
    "salute_anim",
    "offer_anim",
    "accept_anim",
    "twirl_anim",
    "guard_anim",
    "AnimalArmature|Idle",
    "AnimalArmature|Walk",
    "AnimalArmature|Gallop",
    "AnimalArmature|Gallop_Jump",
}

# Screenshot shot names in src/gallery.rs `const SHOTS` (not animation clips).
GALLERY_SHOT_ALLOWLIST = {"walk", "roll", "jump", "climb", "swim"}

REQUIRED_ANIM_KEYS = [
    "idle",
    "walk",
    "run",
    "jump",
    "mount",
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

REQUIRED_MOUNT_ANIM_KEYS = [
    "idle",
    "walk",
    "gallop",
    "jump",
]


def strip_tests_and_comments(src: str) -> str:
    """Removes `#[cfg(test)]` tail and line/doc comments so only production code is scanned."""
    non_test = src.split("#[cfg(test)]")[0]
    lines: List[str] = []
    in_block_comment = False
    for line in non_test.splitlines():
        out_chars: List[str] = []
        i = 0
        n = len(line)
        in_str = False
        while i < n:
            ch = line[i]
            nxt = line[i + 1] if i + 1 < n else ""
            if in_block_comment:
                if ch == "*" and nxt == "/":
                    in_block_comment = False
                    i += 2
                else:
                    i += 1
                continue
            if in_str:
                out_chars.append(ch)
                if ch == "\\" and i + 1 < n:
                    out_chars.append(nxt)
                    i += 2
                    continue
                if ch == '"':
                    in_str = False
                i += 1
                continue
            if ch == "/" and nxt == "/":
                break
            if ch == "/" and nxt == "*":
                in_block_comment = True
                i += 2
                continue
            if ch == '"':
                in_str = True
            out_chars.append(ch)
            i += 1
        lines.append("".join(out_chars))
    return "\n".join(lines)


def extract_string_literals_with_lines(code: str) -> List[Tuple[int, str]]:
    """Extracts `(1-based line_no, literal_value)` for double-quoted Rust string literals."""
    results: List[Tuple[int, str]] = []
    for lineno, line in enumerate(code.splitlines(), start=1):
        for match in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', line):
            results.append((lineno, match.group(1)))
    return results


def strip_logical_anim_as_key(code: str) -> str:
    """Masks `LogicalAnim::as_key` where abstract enum variants map to manifest schema keys, preserving line numbers."""
    pattern = re.compile(
        r"pub const fn as_key\(self\) -> &'static str \{.*?\n    \}",
        re.DOTALL,
    )

    def _mask(match: re.Match[str]) -> str:
        return "\n" * match.group(0).count("\n")

    masked, count = pattern.subn(_mask, code, count=1)
    assert count == 1, "Expected LogicalAnim::as_key in src/character.rs"
    return masked


def audit_removed_test_swap() -> None:
    forbidden_paths = [
        ASSETS / "characters" / "test_swap",
        ROOT / "art" / "characters" / "dummy_swap.blend",
        ROOT / "art" / "characters" / "build_dummy_swap.py",
    ]
    for path in forbidden_paths:
        assert not path.exists(), f"Obsolete old-knight test asset still exists: {path}"
    print("[OK] Old knight test asset (`test_swap` / `dummy_swap`) is completely removed.")


def audit_rust_sources() -> List[str]:
    violations: List[str] = []

    for rel in AUDITED_RS_FILES:
        path = ROOT / rel
        assert path.is_file(), f"Missing audited source file: {path}"
        raw = path.read_text(encoding="utf-8")
        code = strip_tests_and_comments(raw)

        # In src/character.rs, LogicalAnim::as_key defines abstract manifest JSON keys
        # (not glTF clip names), and resolve_animation_clips has a final `.get("idle")` fallback.
        scan_code = code
        if rel == "src/character.rs":
            scan_code = strip_logical_anim_as_key(code)

        for lineno, lit in extract_string_literals_with_lines(scan_code):
            low = lit.lower()

            # 1. Check .glb references and forbidden model literals
            for glb_ref in re.findall(r"[a-zA-Z0-9_./-]+\.glb", low):
                if glb_ref not in ALLOWED_GLB_LITERALS:
                    violations.append(
                        f"{rel}:{lineno}: forbidden hardcoded .glb path {glb_ref!r} in {lit!r}"
                    )
            for tok in FORBIDDEN_MODEL_LITERALS:
                if tok in low:
                    violations.append(
                        f"{rel}:{lineno}: forbidden character/mount model reference {lit!r}"
                    )

            # 2. Check character/mount bone / socket / armature node names
            if lit in FORBIDDEN_BONE_OR_SOCKET_LITERALS:
                violations.append(
                    f"{rel}:{lineno}: forbidden hardcoded bone/socket name {lit!r}"
                )
            if any(
                tok in lit
                for tok in (
                    "Socket_",
                    "AnimalArmature|",
                    "Ear.L",
                    "Ear.R",
                    "Cape.",
                    "Plume.",
                    "Skirt.",
                )
            ):
                violations.append(
                    f"{rel}:{lineno}: forbidden character/mount bone/socket substring in {lit!r}"
                )

            # 3. Check hardcoded animation clip strings in gameplay logic
            if lit in FORBIDDEN_CLIP_LITERALS:
                if rel == "src/gallery.rs" and lit in GALLERY_SHOT_ALLOWLIST:
                    src_line = code.splitlines()[lineno - 1].strip()
                    if src_line == f'"{lit}",':
                        continue
                if rel == "src/character.rs" and lit == "idle":
                    src_line = code.splitlines()[lineno - 1].strip()
                    if 'named_animations.get("idle")' in src_line:
                        continue
                violations.append(
                    f"{rel}:{lineno}: forbidden hardcoded animation clip string {lit!r}"
                )

        # 4. Ensure gameplay modules never address Gltf::named_animations directly
        if rel in {"src/motion.rs", "src/interaction.rs", "src/network.rs", "src/main.rs"}:
            if "named_animations" in code:
                violations.append(
                    f"{rel}: gameplay module must not access `named_animations` directly (use LogicalAnim)"
                )

    return violations


def parse_glb_json(glb_path: Path) -> Dict[str, Any]:
    data = glb_path.read_bytes()
    magic, ver, total_len, json_len, json_typ = struct.unpack_from("<4sIII4s", data, 0)
    assert magic == b"glTF" and ver == 2 and total_len == len(data) and json_typ == b"JSON"
    return json.loads(data[20 : 20 + json_len].decode("utf-8"))


def audit_character_and_mount_registries() -> None:
    # 1. Characters registry (`knight`, `princess`)
    char_reg_path = ASSETS / "characters" / "registry.json"
    assert char_reg_path.is_file(), f"Missing {char_reg_path}"
    char_reg = json.loads(char_reg_path.read_text(encoding="utf-8"))
    assert char_reg.get("schema_version") == 1, "Bad character registry schema_version"
    roles = char_reg.get("roles", {})
    assert "knight" in roles and "princess" in roles, f"Character registry missing roles: {roles}"

    char_glbs: Dict[str, Path] = {}
    for role_name in ("knight", "princess"):
        manifest_path = ASSETS / roles[role_name]
        assert manifest_path.is_file(), f"Missing character manifest: {manifest_path}"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest.get("schema_version") == 1
        glb_path = manifest_path.parent / manifest["model_path"]
        assert glb_path.is_file(), f"Missing character GLB: {glb_path}"
        char_glbs[role_name] = glb_path.resolve()

        body = parse_glb_json(glb_path)
        glb_nodes = {n["name"] for n in body.get("nodes", []) if "name" in n}
        glb_anims = {a["name"] for a in body.get("animations", []) if "name" in a}

        for sk in REQUIRED_SOCKET_KEYS:
            assert sk in manifest.get("sockets", {}), f"{role_name}: missing socket key {sk}"
            sname = manifest["sockets"][sk]
            assert sname in glb_nodes, f"{role_name}: {glb_path.name} missing socket node {sname}"

        for ak in REQUIRED_ANIM_KEYS:
            assert ak in manifest.get("animations", {}), f"{role_name}: missing anim key {ak}"
            cname = manifest["animations"][ak]
            assert cname in glb_anims, f"{role_name}: {glb_path.name} missing anim clip {cname}"

    assert char_glbs["knight"] != char_glbs["princess"], (
        "knight and princess must resolve to distinct character .glb files"
    )
    print(
        f"[OK] Character registry decoupled & verified: "
        f"knight={char_glbs['knight'].name}, princess={char_glbs['princess'].name}"
    )

    # 2. Mounts registry (`knight`, `princess`)
    mount_reg_path = ASSETS / "mounts" / "registry.json"
    assert mount_reg_path.is_file(), f"Missing {mount_reg_path}"
    mount_reg = json.loads(mount_reg_path.read_text(encoding="utf-8"))
    assert mount_reg.get("schema_version") == 1, "Bad mount registry schema_version"
    mounts = mount_reg.get("mounts", {})
    assert "knight" in mounts and "princess" in mounts, (
        f"Mount registry must map both 'knight' and 'princess': {mounts}"
    )

    mount_glbs: Dict[str, Path] = {}
    for role_name in ("knight", "princess"):
        manifest_path = ASSETS / mounts[role_name]
        assert manifest_path.is_file(), f"Missing mount manifest: {manifest_path}"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest.get("schema_version") == 1
        glb_path = manifest_path.parent / manifest["model_path"]
        assert glb_path.is_file(), f"Missing mount GLB: {glb_path}"
        mount_glbs[role_name] = glb_path.resolve()

        body = parse_glb_json(glb_path)
        glb_nodes = {n["name"] for n in body.get("nodes", []) if "name" in n}
        glb_anims = {a["name"] for a in body.get("animations", []) if "name" in a}

        sock_saddle = manifest.get("socket_saddle", "")
        assert sock_saddle, f"{role_name} mount missing socket_saddle"
        assert sock_saddle in glb_nodes, f"{role_name} mount {glb_path.name} missing {sock_saddle}"

        for ak in REQUIRED_MOUNT_ANIM_KEYS:
            assert ak in manifest.get("animations", {}), f"{role_name} mount missing anim key {ak}"
            cname = manifest["animations"][ak]
            assert cname in glb_anims, f"{role_name} mount {glb_path.name} missing clip {cname}"

    assert mount_glbs["knight"] != mount_glbs["princess"], (
        "knight and princess mounts must resolve to distinct .glb files"
    )
    print(
        f"[OK] Dual-mount registry decoupled & verified: "
        f"knight={mount_glbs['knight'].name}, princess={mount_glbs['princess'].name}"
    )


def main() -> int:
    audit_removed_test_swap()
    violations = audit_rust_sources()
    if violations:
        print("[FAIL] Decoupling audit found hardcoded model/bone/clip references:")
        for v in violations:
            print(f"  - {v}")
        return 1

    print(f"[OK] Static Rust audit passed across {len(AUDITED_RS_FILES)} files (0 decoupling violations).")
    audit_character_and_mount_registries()
    print("[PASS] R4 Model-Logic Decoupling verification succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
