//! Black-box R4 (Model-Logic Decoupling) acceptance tests.
//!
//! Proves that Knight or Princess can be swapped to:
//! 1. Each other (`knight` <-> `princess` cross-swap via `ManifestOverrides`), or
//! 2. An ephemeral pure-Rust synthetic glTF 2.0 `.glb` + `manifest.json`
//!    generated inside a temporary directory (automatically cleaned up on `Drop`,
//!    zero files stored under `assets/` or `art/`), with completely distinct
//!    bones, sockets, animation clip names, `scale: 1.15`, and `yaw_offset_rad: PI`.
//!
//! Both paths load via Bevy's asset/animation/scene plugins. The synthetic
//! replacement exercises every duo interaction with its own clip names.

use auremont::{
    character::{
        inverse_prop_scale, missing_manifest_sockets, resolve_animation_clips, AttachSocket,
        CharacterCatalog, CharacterPlugin, CharacterProp, Characters, LogicalAnim,
        ManifestOverrides,
    },
    interaction::{
        interaction_logical_anim, ActorControllerState, InteractionPhase, InteractionPlugin,
        InteractionState,
    },
    motion::Lake,
    surface::Surface,
    walk::Town,
    CharacterRole, InteractionKind, View, PLAN,
};
use bevy::{
    asset::AssetPlugin,
    gltf::{Gltf, GltfPlugin},
    pbr::StandardMaterial,
    prelude::*,
    render::{
        mesh::{skinning::SkinnedMeshInverseBindposes, Mesh},
        texture::ImagePlugin,
    },
    scene::ScenePlugin,
    time::TimeUpdateStrategy,
};
use std::{
    collections::HashMap,
    fs,
    path::{Path, PathBuf},
    sync::atomic::{AtomicU64, Ordering},
    time::{Duration, Instant},
};

static TEMP_COUNTER: AtomicU64 = AtomicU64::new(1);

struct TempDirGuard {
    path: PathBuf,
}

impl TempDirGuard {
    fn new(prefix: &str) -> Self {
        let id = TEMP_COUNTER.fetch_add(1, Ordering::Relaxed);
        let path = std::env::temp_dir().join(format!(
            "auremont_model_swap_{prefix}_{}_{}",
            std::process::id(),
            id
        ));
        let _ = fs::remove_dir_all(&path);
        fs::create_dir_all(&path).expect("create external temp directory");
        Self { path }
    }
}

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.path);
    }
}

fn repo_assets_dir() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("assets")
}

fn push_padded_4(buf: &mut Vec<u8>, bytes: &[u8]) -> (usize, usize) {
    while buf.len() % 4 != 0 {
        buf.push(0);
    }
    let offset = buf.len();
    buf.extend_from_slice(bytes);
    let len = bytes.len();
    while buf.len() % 4 != 0 {
        buf.push(0);
    }
    (offset, len)
}

fn write_synthetic_swap_asset(dest: &Path) -> PathBuf {
    let mut bin = Vec::<u8>::new();

    // 1. POSITION (3 x VEC3 f32)
    let positions: [[f32; 3]; 3] = [[0.0, 0.0, 0.0], [0.3, 0.0, 0.0], [0.0, 1.5, 0.0]];
    let mut pos_bytes = Vec::with_capacity(36);
    for p in positions {
        for c in p {
            pos_bytes.extend_from_slice(&c.to_le_bytes());
        }
    }
    let (pos_off, pos_len) = push_padded_4(&mut bin, &pos_bytes);

    // 2. NORMAL (3 x VEC3 f32)
    let mut nrm_bytes = Vec::with_capacity(36);
    for _ in 0..3 {
        for c in [0.0f32, 0.0, 1.0] {
            nrm_bytes.extend_from_slice(&c.to_le_bytes());
        }
    }
    let (nrm_off, nrm_len) = push_padded_4(&mut bin, &nrm_bytes);

    // 3. JOINTS_0 (3 x VEC4 u16)
    let joints: [[u16; 4]; 3] = [[0, 0, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0]];
    let mut jnt_bytes = Vec::with_capacity(24);
    for j in joints {
        for c in j {
            jnt_bytes.extend_from_slice(&c.to_le_bytes());
        }
    }
    let (jnt_off, jnt_len) = push_padded_4(&mut bin, &jnt_bytes);

    // 4. WEIGHTS_0 (3 x VEC4 f32)
    let mut wgt_bytes = Vec::with_capacity(48);
    for _ in 0..3 {
        for c in [1.0f32, 0.0, 0.0, 0.0] {
            wgt_bytes.extend_from_slice(&c.to_le_bytes());
        }
    }
    let (wgt_off, wgt_len) = push_padded_4(&mut bin, &wgt_bytes);

    // 5. indices (3 x u16)
    let mut idx_bytes = Vec::with_capacity(6);
    for idx in [0u16, 1, 2] {
        idx_bytes.extend_from_slice(&idx.to_le_bytes());
    }
    let (idx_off, idx_len) = push_padded_4(&mut bin, &idx_bytes);

    // 6. inverseBindMatrices (2 x MAT4 f32 identity matrices)
    let mut ibm_bytes = Vec::with_capacity(128);
    for _ in 0..2 {
        let ident = [
            1.0f32, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0,
        ];
        for c in ident {
            ibm_bytes.extend_from_slice(&c.to_le_bytes());
        }
    }
    let (ibm_off, ibm_len) = push_padded_4(&mut bin, &ibm_bytes);

    // 7. Shared animation keyframe times [0.0, 0.5] and translations [[0,0,0], [0,0.05,0]]
    let mut time_bytes = Vec::with_capacity(8);
    for t in [0.0f32, 0.5] {
        time_bytes.extend_from_slice(&t.to_le_bytes());
    }
    let (time_off, time_len) = push_padded_4(&mut bin, &time_bytes);

    let mut trans_bytes = Vec::with_capacity(24);
    for v in [[0.0f32, 0.0, 0.0], [0.0, 0.05, 0.0]] {
        for c in v {
            trans_bytes.extend_from_slice(&c.to_le_bytes());
        }
    }
    let (trans_off, trans_len) = push_padded_4(&mut bin, &trans_bytes);

    let anim_names = [
        "stand_anim",
        "stride_anim",
        "dash_anim",
        "hop_anim",
        "salute_anim",
        "offer_anim",
        "accept_anim",
        "twirl_anim",
        "guard_anim",
    ];
    let animations_json: Vec<serde_json::Value> = anim_names
        .iter()
        .map(|name| {
            serde_json::json!({
                "name": name,
                "samplers": [{
                    "input": 6,
                    "interpolation": "LINEAR",
                    "output": 7
                }],
                "channels": [{
                    "sampler": 0,
                    "target": {
                        "node": 1,
                        "path": "translation"
                    }
                }]
            })
        })
        .collect();

    let gltf_json = serde_json::json!({
        "asset": {
            "version": "2.0",
            "generator": "auremont-synthetic-swap-test"
        },
        "scene": 0,
        "scenes": [{
            "name": "Scene",
            "nodes": [0, 1]
        }],
        "nodes": [
            {
                "name": "SyntheticBody",
                "mesh": 0,
                "skin": 0
            },
            {
                "name": "ChassisRoot",
                "translation": [0.0, 0.0, 0.0],
                "children": [2, 4, 5, 6]
            },
            {
                "name": "Grip_R",
                "translation": [0.25, 1.0, 0.0],
                "children": [3]
            },
            {
                "name": "Socket_GripR",
                "translation": [0.0, 0.0, 0.0]
            },
            {
                "name": "Socket_GripL",
                "translation": [-0.25, 1.0, 0.0]
            },
            {
                "name": "Socket_ChestPlate",
                "translation": [0.0, 1.2, 0.15]
            },
            {
                "name": "Socket_Crown",
                "translation": [0.0, 1.65, 0.0]
            }
        ],
        "skins": [{
            "name": "SyntheticRig",
            "inverseBindMatrices": 5,
            "skeleton": 1,
            "joints": [1, 2]
        }],
        "meshes": [{
            "name": "SyntheticMesh",
            "primitives": [{
                "attributes": {
                    "POSITION": 0,
                    "NORMAL": 1,
                    "JOINTS_0": 2,
                    "WEIGHTS_0": 3
                },
                "indices": 4
            }]
        }],
        "animations": animations_json,
        "buffers": [{
            "byteLength": bin.len()
        }],
        "bufferViews": [
            { "buffer": 0, "byteOffset": pos_off, "byteLength": pos_len, "target": 34962 },
            { "buffer": 0, "byteOffset": nrm_off, "byteLength": nrm_len, "target": 34962 },
            { "buffer": 0, "byteOffset": jnt_off, "byteLength": jnt_len, "target": 34962 },
            { "buffer": 0, "byteOffset": wgt_off, "byteLength": wgt_len, "target": 34962 },
            { "buffer": 0, "byteOffset": idx_off, "byteLength": idx_len, "target": 34963 },
            { "buffer": 0, "byteOffset": ibm_off, "byteLength": ibm_len },
            { "buffer": 0, "byteOffset": time_off, "byteLength": time_len },
            { "buffer": 0, "byteOffset": trans_off, "byteLength": trans_len }
        ],
        "accessors": [
            { "bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0.0, 0.0, 0.0], "max": [0.3, 1.5, 0.0] },
            { "bufferView": 1, "componentType": 5126, "count": 3, "type": "VEC3" },
            { "bufferView": 2, "componentType": 5123, "count": 3, "type": "VEC4" },
            { "bufferView": 3, "componentType": 5126, "count": 3, "type": "VEC4" },
            { "bufferView": 4, "componentType": 5123, "count": 3, "type": "SCALAR" },
            { "bufferView": 5, "componentType": 5126, "count": 2, "type": "MAT4" },
            { "bufferView": 6, "componentType": 5126, "count": 2, "type": "SCALAR", "min": [0.0], "max": [0.5] },
            { "bufferView": 7, "componentType": 5126, "count": 2, "type": "VEC3" }
        ]
    });

    let mut json_bytes = serde_json::to_vec(&gltf_json).expect("serialize synthetic gltf");
    while json_bytes.len() % 4 != 0 {
        json_bytes.push(b' ');
    }

    let total_len = 12 + 8 + json_bytes.len() + 8 + bin.len();
    let mut glb = Vec::with_capacity(total_len);
    glb.extend_from_slice(b"glTF");
    glb.extend_from_slice(&2u32.to_le_bytes());
    glb.extend_from_slice(&(total_len as u32).to_le_bytes());
    glb.extend_from_slice(&(json_bytes.len() as u32).to_le_bytes());
    glb.extend_from_slice(b"JSON");
    glb.extend_from_slice(&json_bytes);
    glb.extend_from_slice(&(bin.len() as u32).to_le_bytes());
    glb.extend_from_slice(b"BIN\0");
    glb.extend_from_slice(&bin);

    let glb_path = dest.join("synthetic_swap.glb");
    fs::write(&glb_path, &glb).expect("write synthetic_swap.glb");

    let manifest = serde_json::json!({
        "schema_version": 1,
        "id": "synthetic_swap",
        "display_name": "Synthetic Swap",
        "display_name_zh": "测试替换模型",
        "model_path": "synthetic_swap.glb",
        "scene_index": 0,
        "scale": 1.15,
        "yaw_offset_rad": std::f32::consts::PI,
        "height_m": 1.7,
        "collision_radius_m": 0.28,
        "animations": {
            "idle": "stand_anim",
            "walk": "stride_anim",
            "run": "dash_anim",
            "jump": "hop_anim",
            "greet": "salute_anim",
            "gift_give": "offer_anim",
            "gift_receive": "accept_anim",
            "dance": "twirl_anim",
            "protect": "guard_anim"
        },
        "sockets": {
            "right_hand": "Socket_GripR",
            "left_hand": "Socket_GripL",
            "chest_front": "Socket_ChestPlate",
            "head_top": "Socket_Crown"
        }
    });
    let manifest_path = dest.join("manifest.json");
    fs::write(
        &manifest_path,
        serde_json::to_string_pretty(&manifest).expect("serialize synthetic manifest"),
    )
    .expect("write synthetic manifest.json");

    manifest_path
}

fn build_headless_character_app(assets_dir: &Path, catalog: CharacterCatalog) -> App {
    let mut app = App::new();
    // Must register external AssetSource readers before AssetPlugin.
    catalog.register_external_sources(&mut app);

    let view = View {
        aerial: false,
        third: true,
        ready: true,
        ..default()
    };

    app.add_plugins((
        MinimalPlugins,
        HierarchyPlugin,
        TransformPlugin,
        AssetPlugin {
            file_path: assets_dir.to_string_lossy().into_owned(),
            ..default()
        },
        ImagePlugin::default(),
        ScenePlugin,
        AnimationPlugin,
        GltfPlugin::default(),
    ));
    app.init_asset::<Mesh>()
        .init_asset::<StandardMaterial>()
        .init_asset::<SkinnedMeshInverseBindposes>()
        .register_type::<Visibility>()
        .register_type::<InheritedVisibility>()
        .register_type::<ViewVisibility>()
        .register_type::<Mesh3d>()
        .register_type::<MeshMaterial3d<StandardMaterial>>()
        .register_type::<bevy::render::mesh::skinning::SkinnedMesh>()
        .register_type::<bevy::render::primitives::Aabb>()
        .register_type::<bevy::gltf::GltfExtras>()
        .register_type::<bevy::gltf::GltfSceneExtras>()
        .register_type::<bevy::gltf::GltfMeshExtras>()
        .register_type::<bevy::gltf::GltfMaterialExtras>()
        .register_type::<bevy::gltf::GltfMaterialName>()
        .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_secs_f32(
            1.0 / 30.0,
        )))
        .insert_resource(catalog)
        .insert_resource(view)
        .insert_resource(Town::new(r#"{"blocks":[],"doors":[]}"#))
        .insert_resource(Surface::default())
        .insert_resource(Lake(vec![0; 5120 * 5120 / 8]))
        .init_resource::<ButtonInput<KeyCode>>()
        .add_plugins((CharacterPlugin, InteractionPlugin));

    app.finish();
    app.cleanup();
    app
}

fn wait_until_characters_loaded(app: &mut App) {
    let deadline = Instant::now() + Duration::from_secs(5);
    loop {
        app.update();
        if let Some(chars) = app.world().get_resource::<Characters>() {
            if chars.all_loaded() {
                return;
            }
            if Instant::now() >= deadline {
                let assets = app.world().resource::<AssetServer>();
                let k_gltf = assets.load_state(&chars.knight.gltf_handle);
                let p_gltf = assets.load_state(&chars.princess.gltf_handle);
                let k_scene = assets.load_state(&chars.knight.scene_handle);
                let p_scene = assets.load_state(&chars.princess.scene_handle);
                let k_desc = chars
                    .knight
                    .visual_entity
                    .map(|e| app.world().get::<Children>(e).map_or(0, |c| c.len()));
                let p_desc = chars
                    .princess
                    .visual_entity
                    .map(|e| app.world().get::<Children>(e).map_or(0, |c| c.len()));
                panic!(
                    "timed out waiting for characters: k_loaded={} p_loaded={} k_gltf={k_gltf:?} p_gltf={p_gltf:?} k_scene={k_scene:?} p_scene={p_scene:?} k_children={k_desc:?} p_children={p_desc:?}",
                    chars.knight.loaded, chars.princess.loaded
                );
            }
        } else if Instant::now() >= deadline {
            panic!("timed out: Characters resource missing");
        }
        std::thread::sleep(Duration::from_millis(5));
    }
}

#[test]
fn default_catalog_resolves_knight_and_princess_cleanly() {
    let assets_dir = repo_assets_dir();
    let catalog = CharacterCatalog::load_with_overrides(&assets_dir, &ManifestOverrides::default())
        .expect("default CharacterCatalog loads");

    assert_eq!(catalog.knight.manifest.id, "knight");
    assert_eq!(catalog.princess.manifest.id, "princess");
    assert!(catalog.knight.model_abs_path.is_file());
    assert!(catalog.princess.model_abs_path.is_file());
    assert!(catalog.knight.external_source.is_none());
    assert!(catalog.princess.external_source.is_none());
    assert!(missing_manifest_sockets(&catalog.knight.manifest).is_empty());
    assert!(missing_manifest_sockets(&catalog.princess.manifest).is_empty());

    let loaded = CharacterCatalog::load(&assets_dir).expect("CharacterCatalog::load works");
    assert_eq!(loaded.knight.manifest.id, "knight");
    assert_eq!(loaded.princess.manifest.id, "princess");
}

#[test]
fn paired_gestures_reach_contact_then_raise_both_hands() {
    let assets = repo_assets_dir();
    let catalog =
        CharacterCatalog::load_with_overrides(&assets, &ManifestOverrides::default()).unwrap();
    let mut app = build_headless_character_app(&assets, catalog);
    wait_until_characters_loaded(&mut app);
    let hand = |app: &App, role, socket| {
        let entity = app.world().resource::<Characters>().get(role).sockets[&socket];
        app.world()
            .get::<GlobalTransform>(entity)
            .unwrap()
            .translation()
    };
    for kind in [InteractionKind::HighFive, InteractionKind::Cheer] {
        let mut state = app.world_mut().resource_mut::<InteractionState>();
        state.selected_kind = kind;
        state.trigger_or_accept().unwrap();
        let mut min_distance = f32::INFINITY;
        let mut highest_pair = 0.0_f32;
        for _ in 0..150 {
            app.update();
            let state = app.world().resource::<InteractionState>();
            if matches!(state.phase, InteractionPhase::Idle) {
                break;
            }
            if matches!(state.phase, InteractionPhase::Active { .. }) {
                let knight = hand(&app, CharacterRole::Knight, AttachSocket::RightHand);
                let princess = hand(&app, CharacterRole::Princess, AttachSocket::LeftHand);
                let height = knight.y.min(princess.y);
                if height > 1.4 {
                    min_distance = min_distance.min(knight.distance(princess));
                }
                let both = height
                    .min(hand(&app, CharacterRole::Knight, AttachSocket::LeftHand).y)
                    .min(hand(&app, CharacterRole::Princess, AttachSocket::RightHand).y);
                highest_pair = highest_pair.max(both);
            }
        }
        if kind == InteractionKind::HighFive {
            assert!(min_distance < 0.06, "high-five missed by {min_distance} m");
        } else {
            assert!(
                highest_pair > 1.55,
                "raised hands only reached {highest_pair} m"
            );
        }
    }
}

#[test]
fn manifest_overrides_cross_swap_knight_and_princess_in_assets_dir() {
    let assets_dir = repo_assets_dir();
    let knight_manifest = assets_dir
        .join("characters")
        .join("knight")
        .join("manifest.json");
    let princess_manifest = assets_dir
        .join("characters")
        .join("princess")
        .join("manifest.json");

    // Swap Knight <-> Princess via ManifestOverrides
    let cross_swapped = CharacterCatalog::load_with_overrides(
        &assets_dir,
        &ManifestOverrides {
            knight_manifest: Some(princess_manifest.clone()),
            princess_manifest: Some(knight_manifest.clone()),
        },
    )
    .expect("cross-swap knight and princess via ManifestOverrides");
    assert_eq!(cross_swapped.knight.manifest.id, "princess");
    assert_eq!(cross_swapped.princess.manifest.id, "knight");

    // Also verify swapping Princess to Knight while Knight stays default
    let both_knight = CharacterCatalog::load_with_overrides(
        &assets_dir,
        &ManifestOverrides {
            knight_manifest: None,
            princess_manifest: Some(knight_manifest),
        },
    )
    .expect("swap princess to knight");
    assert_eq!(both_knight.knight.manifest.id, "knight");
    assert_eq!(both_knight.princess.manifest.id, "knight");

    // Verify swapped cross-catalog loads cleanly in headless Bevy app
    let mut app = build_headless_character_app(&assets_dir, cross_swapped);
    wait_until_characters_loaded(&mut app);
    let chars = app.world().resource::<Characters>();
    assert!(chars.all_loaded());
}

fn verify_external_swap_end_to_end(swapped_role: CharacterRole) {
    let assets_dir = repo_assets_dir();
    let ext_dir = TempDirGuard::new(swapped_role.as_str());
    let ext_manifest = write_synthetic_swap_asset(&ext_dir.path);

    let overrides = match swapped_role {
        CharacterRole::Knight => {
            let args = vec![
                "auremont".to_owned(),
                "--knight-manifest".to_owned(),
                ext_manifest.to_string_lossy().into_owned(),
            ];
            ManifestOverrides::from_args_and_env(
                &args,
                Some(PathBuf::from("/unused/env_should_lose.json")),
                None,
            )
        }
        CharacterRole::Princess => {
            let args = vec!["auremont".to_owned()];
            ManifestOverrides::from_args_and_env(&args, None, Some(ext_manifest.clone()))
        }
    };

    let catalog = CharacterCatalog::load_with_overrides(&assets_dir, &overrides)
        .expect("load catalog with external synthetic swap manifest");

    let expected_source_id = format!("ext_{}", swapped_role.as_str());
    let swapped_entry = catalog.get(swapped_role);
    assert_eq!(swapped_entry.manifest.id, "synthetic_swap");
    assert_eq!(
        swapped_entry.asset_uri,
        format!("{expected_source_id}://synthetic_swap.glb")
    );
    let ext_src = swapped_entry
        .external_source
        .as_ref()
        .expect("external asset source registered for temp dir");
    assert_eq!(ext_src.source_id, expected_source_id);
    assert!(catalog.get(swapped_role.other()).external_source.is_none());

    let mut app = build_headless_character_app(&assets_dir, catalog.clone());
    wait_until_characters_loaded(&mut app);

    // Inspect loaded Gltf named animations and resolved runtime sockets/clips.
    let (gltf_handle, right_socket_entity, loaded_anim_count, all_sockets_present) = {
        let chars = app.world().resource::<Characters>();
        let rt = chars.get(swapped_role);
        (
            rt.gltf_handle.clone(),
            *rt.sockets
                .get(&AttachSocket::RightHand)
                .expect("swapped RightHand socket resolved"),
            rt.anim_nodes.len(),
            AttachSocket::ALL
                .iter()
                .all(|sock| rt.sockets.contains_key(sock)),
        )
    };
    assert!(all_sockets_present, "all 4 abstract sockets must resolve");
    assert_eq!(
        loaded_anim_count,
        LogicalAnim::ALL.len(),
        "all LogicalAnim keys must bind (including fallback chains)"
    );

    let right_socket_name = app
        .world()
        .get::<Name>(right_socket_entity)
        .expect("socket entity has Name")
        .as_str()
        .to_owned();
    assert_eq!(right_socket_name, "Socket_GripR");

    // Verify resolve_animation_clips directly against real glTF named_animations from synthetic_swap.glb.
    {
        let gltfs = app.world().resource::<Assets<Gltf>>();
        let gltf = gltfs.get(&gltf_handle).expect("Gltf asset present");
        let named: HashMap<String, Handle<AnimationClip>> = gltf
            .named_animations
            .iter()
            .map(|(k, v)| (k.to_string(), v.clone()))
            .collect();
        assert!(named.contains_key("stand_anim"));
        assert!(named.contains_key("stride_anim"));
        assert!(named.contains_key("dash_anim"));
        assert!(named.contains_key("hop_anim"));
        assert!(named.contains_key("salute_anim"));
        assert!(named.contains_key("offer_anim"));
        assert!(named.contains_key("accept_anim"));
        assert!(named.contains_key("twirl_anim"));
        assert!(named.contains_key("guard_anim"));
        assert!(!named.contains_key("greet"));

        let resolved = resolve_animation_clips(&swapped_entry.manifest, &named);
        assert_eq!(resolved.clips.len(), LogicalAnim::ALL.len());
        // Fall -> Jump (hop_anim), Mount -> Idle (stand_anim)
        assert_eq!(
            resolved.clips.get(&LogicalAnim::Fall),
            resolved.clips.get(&LogicalAnim::Jump)
        );
        assert_eq!(
            resolved.clips.get(&LogicalAnim::Mount),
            resolved.clips.get(&LogicalAnim::Idle)
        );
        assert_eq!(
            resolved.clips.get(&LogicalAnim::HighFive),
            resolved.clips.get(&LogicalAnim::Greet)
        );
        assert_eq!(
            resolved.clips.get(&LogicalAnim::Cheer),
            resolved.clips.get(&LogicalAnim::Dance)
        );
        assert_eq!(
            resolved.clips.get(&LogicalAnim::Row),
            resolved.clips.get(&LogicalAnim::Idle)
        );
    }

    // Verify inverse prop scale preserves physical world size despite manifest.scale == 1.15.
    let expected_inv_scale = inverse_prop_scale(swapped_entry.manifest.scale);
    assert!((expected_inv_scale.x - (1.0 / 1.15)).abs() < 1e-4);

    // Place Knight and Princess cleanly within LOCAL_INTERACT_MAX_DIST on ground level.
    let knight_pos = Vec2::new(0.0, -48.0) * PLAN;
    let princess_pos = knight_pos + Vec2::new(2.0, 0.0);
    {
        let mut view = app.world_mut().resource_mut::<View>();
        view.pos = knight_pos;
        view.motion = auremont::motion::Motion::at(knight_pos, 0.0);
        let mut st = app.world_mut().resource_mut::<InteractionState>();
        st.local_role = CharacterRole::Knight;
        *st.actor_mut(CharacterRole::Knight) = ActorControllerState::at(knight_pos, 0.0);
        *st.actor_mut(CharacterRole::Princess) = ActorControllerState::at(princess_pos, 0.0);
    }

    // Exercise every interaction through Approaching -> Active -> Cooldown -> Idle.
    for kind in InteractionKind::ALL {
        {
            let mut st = app.world_mut().resource_mut::<InteractionState>();
            st.selected_kind = kind;
            st.trigger_or_accept()
                .unwrap_or_else(|e| panic!("failed triggering {kind:?}: {e:?}"));
            assert!(
                matches!(st.phase, InteractionPhase::Approaching { .. }),
                "{kind:?} should enter Approaching"
            );
        }

        // Advance Approaching -> Active
        let mut entered_active = false;
        for _ in 0..90 {
            app.update();
            if matches!(
                app.world().resource::<InteractionState>().phase,
                InteractionPhase::Active { .. }
            ) {
                entered_active = true;
                break;
            }
        }
        assert!(entered_active, "{kind:?} must reach Active phase");

        // Verify logical animation selection on both actors during Active.
        app.update();
        {
            let chars = app.world().resource::<Characters>();
            assert_eq!(
                chars.get(CharacterRole::Knight).current_anim,
                Some(interaction_logical_anim(
                    kind,
                    CharacterRole::Knight,
                    CharacterRole::Knight
                ))
            );
            assert_eq!(
                chars.get(CharacterRole::Princess).current_anim,
                Some(interaction_logical_anim(
                    kind,
                    CharacterRole::Princess,
                    CharacterRole::Knight
                ))
            );
        }

        // For Gift, verify rose_gift prop attaches to initiator's RightHand socket (Socket_GripR if Knight swapped)
        // with inverse scale, then transfers to target's RightHand socket after >= 1.15s.
        if kind == InteractionKind::Gift {
            let prop_before = app
                .world()
                .resource::<InteractionState>()
                .prop_entity
                .expect("Gift interaction spawns rose_gift prop");
            let prop_comp = app
                .world()
                .get::<CharacterProp>(prop_before)
                .expect("prop has CharacterProp");
            assert_eq!(prop_comp.holder, CharacterRole::Knight);
            assert_eq!(prop_comp.socket, AttachSocket::RightHand);

            let parent_before = app
                .world()
                .get::<Parent>(prop_before)
                .expect("prop parented to socket")
                .get();
            let knight_socket = *app
                .world()
                .resource::<Characters>()
                .get(CharacterRole::Knight)
                .sockets
                .get(&AttachSocket::RightHand)
                .unwrap();
            assert_eq!(parent_before, knight_socket);

            let scale_before = app
                .world()
                .get::<Transform>(prop_before)
                .expect("prop Transform")
                .scale;
            let expected_knight_scale =
                inverse_prop_scale(catalog.get(CharacterRole::Knight).manifest.scale);
            assert!(
                scale_before.distance(expected_knight_scale) < 1e-4,
                "expected prop scale {expected_knight_scale:?}, got {scale_before:?}"
            );

            // Advance past 1.15s transfer threshold.
            let mut transferred = false;
            for _ in 0..60 {
                app.update();
                if let InteractionPhase::Active {
                    prop_transferred: true,
                    ..
                } = app.world().resource::<InteractionState>().phase
                {
                    transferred = true;
                    break;
                }
            }
            assert!(transferred, "Gift prop must transfer after >= 1.15s");

            let prop_after = app
                .world()
                .resource::<InteractionState>()
                .prop_entity
                .expect("Gift prop re-attached to target");
            let prop_after_comp = app.world().get::<CharacterProp>(prop_after).unwrap();
            assert_eq!(prop_after_comp.holder, CharacterRole::Princess);

            let parent_after = app.world().get::<Parent>(prop_after).unwrap().get();
            let princess_socket = *app
                .world()
                .resource::<Characters>()
                .get(CharacterRole::Princess)
                .sockets
                .get(&AttachSocket::RightHand)
                .unwrap();
            assert_eq!(parent_after, princess_socket);

            let scale_after = app.world().get::<Transform>(prop_after).unwrap().scale;
            let expected_princess_scale =
                inverse_prop_scale(catalog.get(CharacterRole::Princess).manifest.scale);
            assert!(
                scale_after.distance(expected_princess_scale) < 1e-4,
                "expected transferred prop scale {expected_princess_scale:?}, got {scale_after:?}"
            );
        }

        // Advance Active -> Cooldown -> Idle.
        let mut saw_cooldown = false;
        let mut returned_idle = false;
        for _ in 0..180 {
            app.update();
            match app.world().resource::<InteractionState>().phase {
                InteractionPhase::Cooldown(_) => saw_cooldown = true,
                InteractionPhase::Idle => {
                    returned_idle = true;
                    break;
                }
                _ => {}
            }
        }
        assert!(saw_cooldown, "{kind:?} must pass through Cooldown");
        assert!(returned_idle, "{kind:?} must return to Idle");
        assert!(
            app.world()
                .resource::<InteractionState>()
                .prop_entity
                .is_none(),
            "prop entity must clear after {kind:?} completes"
        );
    }
}

#[test]
fn external_swap_knight_to_synthetic_loads_and_runs_all_interactions() {
    verify_external_swap_end_to_end(CharacterRole::Knight);
}

#[test]
fn external_swap_princess_to_synthetic_loads_and_runs_all_interactions() {
    verify_external_swap_end_to_end(CharacterRole::Princess);
}

#[test]
fn both_rowers_keep_their_hands_on_the_oars_through_the_stroke() {
    use auremont::boat::{grip_local, seat};

    let assets = repo_assets_dir();
    let catalog = CharacterCatalog::load_with_overrides(&assets, &ManifestOverrides::default())
        .expect("default character assets");
    let mut app = build_headless_character_app(&assets, catalog);
    wait_until_characters_loaded(&mut app);
    // Drive both actors directly, including a reverse stroke and a held rest.
    app.world_mut()
        .resource_mut::<InteractionState>()
        .gallery_override = true;
    for frame in (0..=48).chain([36, 36, 35, 34, 33]) {
        let phase = frame as f32 / 48.0;
        {
            let mut state = app.world_mut().resource_mut::<InteractionState>();
            for (i, actor) in state.actors.iter_mut().enumerate() {
                actor.boat = Some(i);
                actor.phase = phase;
                actor.facing = i as f32 + phase;
            }
        }
        app.update();
        let state = app.world().resource::<InteractionState>();
        let characters = app.world().resource::<Characters>();
        for role in [CharacterRole::Knight, CharacterRole::Princess] {
            let actor = state.actor(role);
            let bench = seat(actor.pos, actor.facing);
            let runtime = characters.get(role);
            assert_eq!(runtime.current_anim, Some(LogicalAnim::Row));
            for (hand, side) in [
                (AttachSocket::LeftHand, 1.0),
                (AttachSocket::RightHand, -1.0),
            ] {
                let contact = app
                    .world()
                    .get::<GlobalTransform>(runtime.sockets[&hand])
                    .unwrap();
                let grip = bench.transform_point(grip_local(phase, side));
                let error = grip.distance(contact.translation());
                assert!(
                    error < 0.015,
                    "{role:?} {hand:?} at {phase} missed by {error} m"
                );
            }
        }
    }
}
