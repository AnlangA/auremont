# Character & Mount Asset Sources & Attribution

All external base models, rigs, animations, weapons, mounts, and textures archived in `art/characters/sources/` and `art/scans/` are released under **CC0 1.0 Universal (Public Domain Dedication)**.

## 1. Anime Base Characters (`Victoria_Rubin.vrm` & `Sakurada_Fumiriya.vrm`)
- **Original Author / Source**: Pixiv VRoid Studio official sample models, mirrored in [`madjin/vrm-samples`](https://github.com/madjin/vrm-samples) (`vroid/beta/Victoria_Rubin.vrm` and `vroid/beta/Sakurada_Fumiriya.vrm`).
- **License**: **CC0 1.0** (as documented in `art/characters/sources/vrm/README.md` and VRoid Studio sample terms: copyright waived, free to edit and distribute).
- **Local Files**: `art/characters/sources/vrm/Victoria_Rubin.vrm`, `art/characters/sources/vrm/Sakurada_Fumiriya.vrm`, `art/characters/sources/vrm/README.md`.
- **Usage in Auremont**:
  - `art/characters/sources/vrm/Victoria_Rubin.vrm`: Unmodified anime base face, hair, pastel pink-and-ivory ruffled dress, stockings, shoes, and humanoid armature for `art/characters/princess.blend` / `assets/characters/princess/princess.glb` (built by `art/characters/build_princess.py`), topped with an original sculpted My Melody-inspired bunny-ear hood (`zukin`).
  - `art/characters/sources/vrm/Sakurada_Fumiriya.vrm`: Anime male base face, sandy-chestnut hair, hands, proportions, and humanoid armature for `art/characters/knight.blend` / `assets/characters/knight/knight.glb` (built by `art/characters/build_knight.py`).

## 2. Mount Base (`Horse.glb`)
- **Original Author / Source**: [@Quaternius](https://quaternius.com) (`Ultimate Animated Animal Pack`), distributed via [`trebeljahr/quaternius-showcase`](https://github.com/trebeljahr/quaternius-showcase) (`public/glb/animals_pack/Horse.glb`).
- **License**: **CC0 1.0 Universal** (`art/characters/sources/horse/LICENSE`, `art/characters/sources/horse/README.md`).
- **Local Files**: `art/characters/sources/horse/Horse.glb`, `art/characters/sources/horse/LICENSE`, `art/characters/sources/horse/README.md`.
- **Usage in Auremont**: Scaled cleanly to 1:1 meters (~1.51 m withers), smooth-shaded with custom PBR materials, and outfitted with sculpted tack + `Socket_Saddle` in `art/characters/build_horse.py` into two role mounts:
  - Knight's Bay Warhorse (`art/characters/horse.blend` -> `assets/mounts/warhorse/warhorse.glb`): bay chestnut coat, jet-black mane/tail, dark leather saddle & bridle, royal-navy & gold saddlecloth, steel stirrups.
  - Princess's Sakura Pearl Steed (`art/characters/princess_horse.blend` -> `assets/mounts/princess_horse/princess_horse.glb`): pearl-white coat, champagne-ivory mane/tail, rose-blush muzzle, ivory-cream & rose-tan saddle, rose-gold bridle/stirrup hardware, and sakura-pink & ivory quilted saddlecloth with sculpted satin ribbon bow accents.

## 3. Humanoid Animation Library (`AnimationLibrary_Godot_Standard.gltf`)
- **Original Author / Source**: [@Quaternius](https://quaternius.com) (`Universal Animation Library`), distributed via [`J-Ponzo/gltf-universal-animation-library`](https://github.com/J-Ponzo/gltf-universal-animation-library).
- **License**: **CC0 1.0 Universal** (`art/characters/sources/anim_lib/LICENSE`).
- **Local Files**: `art/characters/sources/anim_lib/AnimationLibrary_Godot_Standard.gltf`, `art/characters/sources/anim_lib/AnimationLibrary_Godot_Standard.bin`, `art/characters/sources/anim_lib/LICENSE`, `art/characters/sources/anim_lib/README.md`.
- **Usage in Auremont**: Natural humanoid animation clips (`Idle_Loop`, `Walk_Loop`, `Walk_Formal_Loop`, `Jog_Fwd_Loop`, `Jump_Loop`, `Roll`, `Swim_Fwd_Loop`, `Dance_Loop`, `Sword_Idle`) retargeted onto both the Knight and Princess VRoid rigs via exact rest-pose orientation delta retargeting in `art/characters/common_rig.py`.

## 4. Knight Weapon (`KayKit Adventurers 1.0`)
- **Original Author / Source**: Kay Lousberg / KayKit (`KayKit - Character Pack : Adventurers`), [`KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0`](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0).
- **License**: **CC0 1.0 Universal** (`art/characters/sources/kaykit/LICENSE.txt`, `art/characters/sources/kaykit/README.md`).
- **Local Files**: `art/characters/sources/kaykit/sword_1handed.gltf`, `art/characters/sources/kaykit/sword_1handed.bin`, `art/characters/sources/kaykit/knight_texture.png`, `art/characters/sources/kaykit/LICENSE.txt`, `art/characters/sources/kaykit/README.md`.
- **Usage in Auremont**: Scaled and sheathed into the Knight's hip scabbard in `art/characters/build_knight.py`.

## 5. PBR Material Maps (`art/scans/`)
- **Original Author / Source**: Poly Haven (see `art/scans/index.json`).
- **License**: **CC0 1.0 Universal**.

## 6. Original Auremont Additions
- All My Melody-inspired bunny hood (`zukin`), asymmetrical bunny ears, yellow flower, satin ribbon bow, Royal Anime Knight steel/gold cuirass, sunburst chest emblem, Gothic pauldrons, vambraces, greaves, royal silver circlet, royal-navy/crimson velvet cape, hip scabbard, medieval warhorse saddle/saddlecloth/bridle, `princess_horse` sakura-pink & ivory quilted saddlecloth, ivory/rose-tan saddle, rose-gold hardware, and sculpted satin ribbon bow accents (`art/characters/princess_horse.blend` / `assets/mounts/princess_horse/princess_horse.glb`), and the rose gift prop (`art/characters/props.blend` / `assets/props/rose_gift.glb`) are original geometry/materials created specifically for Auremont.
