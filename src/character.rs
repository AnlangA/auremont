//! Fully decoupled character asset loader, animation graph binder, and socket prop attacher.
//!
//! R4 compliance: this module MUST NOT hardcode character-specific `.glb` paths,
//! mesh/material names, or bone names. All character definitions come from
//! `registry.json` and per-character `manifest.json` files.

use auremont_proto::CharacterRole;
use bevy::{
    asset::{
        io::{file::FileAssetReader, AssetSource},
        AssetApp,
    },
    gltf::{Gltf, GltfMaterialName},
    prelude::*,
    transform::TransformSystem,
};
use serde::{Deserialize, Serialize};
use std::{
    collections::{hash_map::Entry, HashMap, HashSet},
    env, fmt, fs,
    path::{Component, Path, PathBuf},
    time::Duration,
};

/// Shared interactive prop explicitly permitted by R4.
pub const PROP_ROSE_GIFT_ASSET: &str = "props/rose_gift.glb";

/// Logical animation states requested by gameplay logic.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum LogicalAnim {
    Idle,
    Walk,
    Run,
    Jump,
    Fall,
    Roll,
    Climb,
    Swim,
    Mount,
    Greet,
    GiftGive,
    GiftReceive,
    Dance,
    Protect,
    HighFive,
    Cheer,
    Row,
}

impl LogicalAnim {
    /// All logical animations in canonical order.
    pub const ALL: [Self; 17] = [
        Self::Idle,
        Self::Walk,
        Self::Run,
        Self::Jump,
        Self::Fall,
        Self::Roll,
        Self::Climb,
        Self::Swim,
        Self::Mount,
        Self::Greet,
        Self::GiftGive,
        Self::GiftReceive,
        Self::Dance,
        Self::Protect,
        Self::HighFive,
        Self::Cheer,
        Self::Row,
    ];

    /// Canonical manifest key string (`"idle"`, `"gift_give"`, etc.).
    #[must_use]
    pub const fn as_key(self) -> &'static str {
        match self {
            Self::Idle => "idle",
            Self::Walk => "walk",
            Self::Run => "run",
            Self::Jump => "jump",
            Self::Fall => "fall",
            Self::Roll => "roll",
            Self::Climb => "climb",
            Self::Swim => "swim",
            Self::Mount => "mount",
            Self::Greet => "greet",
            Self::GiftGive => "gift_give",
            Self::GiftReceive => "gift_receive",
            Self::Dance => "dance",
            Self::Protect => "protect",
            Self::HighFive => "high_five",
            Self::Cheer => "cheer",
            Self::Row => "row",
        }
    }

    /// Fallback chain tried in order when a specific clip is omitted or missing.
    #[must_use]
    pub const fn fallback_chain(self) -> &'static [Self] {
        match self {
            Self::Idle => &[Self::Idle],
            Self::Walk => &[Self::Walk, Self::Idle],
            Self::Run => &[Self::Run, Self::Walk, Self::Idle],
            Self::Jump => &[Self::Jump, Self::Idle],
            Self::Fall => &[Self::Fall, Self::Jump, Self::Idle],
            Self::Roll => &[Self::Roll, Self::Run, Self::Walk, Self::Idle],
            Self::Climb => &[Self::Climb, Self::Walk, Self::Idle],
            Self::Swim => &[Self::Swim, Self::Walk, Self::Idle],
            Self::Mount => &[Self::Mount, Self::Idle],
            Self::Greet => &[Self::Greet, Self::Idle],
            Self::GiftGive => &[Self::GiftGive, Self::Greet, Self::Idle],
            Self::GiftReceive => &[Self::GiftReceive, Self::Greet, Self::Idle],
            Self::Dance => &[Self::Dance, Self::Idle],
            Self::Protect => &[Self::Protect, Self::Idle],
            Self::HighFive => &[Self::HighFive, Self::Greet, Self::Idle],
            Self::Cheer => &[Self::Cheer, Self::Dance, Self::Greet, Self::Idle],
            Self::Row => &[Self::Row, Self::Mount, Self::Idle],
        }
    }

    /// Maps locomotion state to a logical animation clip.
    #[must_use]
    pub const fn from_action(action: crate::motion::Action, mounted: bool) -> Self {
        if mounted {
            return Self::Mount;
        }
        match action {
            crate::motion::Action::Idle => Self::Idle,
            crate::motion::Action::Walk => Self::Walk,
            crate::motion::Action::Run => Self::Run,
            crate::motion::Action::Jump => Self::Jump,
            crate::motion::Action::Fall => Self::Fall,
            crate::motion::Action::Roll => Self::Roll,
            crate::motion::Action::Climb | crate::motion::Action::Mantle => Self::Climb,
            crate::motion::Action::Swim => Self::Swim,
        }
    }

    /// Whether this logical animation should loop continuously while active.
    #[must_use]
    pub const fn is_looping(self) -> bool {
        matches!(
            self,
            Self::Idle
                | Self::Walk
                | Self::Run
                | Self::Fall
                | Self::Climb
                | Self::Swim
                | Self::Mount
                | Self::Dance
                | Self::Row
        )
    }
}

/// Abstract socket attachment points resolved through `manifest.sockets`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AttachSocket {
    RightHand,
    LeftHand,
    ChestFront,
    HeadTop,
}

impl AttachSocket {
    pub const ALL: [Self; 4] = [
        Self::RightHand,
        Self::LeftHand,
        Self::ChestFront,
        Self::HeadTop,
    ];

    #[must_use]
    pub const fn as_key(self) -> &'static str {
        match self {
            Self::RightHand => "right_hand",
            Self::LeftHand => "left_hand",
            Self::ChestFront => "chest_front",
            Self::HeadTop => "head_top",
        }
    }
}

/// Registry file (`assets/characters/registry.json`) mapping role names to manifests.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct CharacterRegistry {
    pub schema_version: u32,
    pub roles: HashMap<String, String>,
}

/// Per-character manifest (`assets/characters/<id>/manifest.json`).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct CharacterManifest {
    pub schema_version: u32,
    pub id: String,
    pub display_name: String,
    #[serde(default)]
    pub display_name_zh: String,
    pub model_path: String,
    #[serde(default)]
    pub scene_index: usize,
    #[serde(default = "default_scale")]
    pub scale: f32,
    #[serde(default)]
    pub yaw_offset_rad: f32,
    #[serde(default = "default_height")]
    pub height_m: f32,
    #[serde(default = "default_radius")]
    pub collision_radius_m: f32,
    #[serde(default = "default_mount_seat_offset_y")]
    pub mount_seat_offset_y: f32,
    #[serde(default = "default_mount_seat_offset_z")]
    pub mount_seat_offset_z: f32,
    #[serde(default = "default_character_walk_stride_m")]
    pub walk_stride_m: f32,
    #[serde(default = "default_character_run_stride_m")]
    pub run_stride_m: f32,
    #[serde(default)]
    pub animations: HashMap<LogicalAnim, String>,
    #[serde(default)]
    pub sockets: HashMap<AttachSocket, String>,
}

const fn default_scale() -> f32 {
    1.0
}

const fn default_height() -> f32 {
    1.7
}

const fn default_radius() -> f32 {
    0.28
}

const fn default_mount_seat_offset_y() -> f32 {
    0.0
}

const fn default_mount_seat_offset_z() -> f32 {
    0.0
}

const fn default_character_walk_stride_m() -> f32 {
    1.28
}

const fn default_character_run_stride_m() -> f32 {
    2.28
}

/// Default clip duration fallback (seconds) used before `AnimationClip` assets finish loading.
#[must_use]
pub const fn default_clip_duration_secs(anim: LogicalAnim) -> f32 {
    match anim {
        LogicalAnim::Walk => 1.3333,
        LogicalAnim::Run => 0.9167,
        _ => 1.0,
    }
}

/// Computes calibrated character playback speed so animation steps match ground speed cleanly.
#[must_use]
pub fn character_playback_speed(
    anim: LogicalAnim,
    horizontal_speed: f32,
    clip_duration_secs: f32,
    manifest: &CharacterManifest,
) -> f32 {
    match anim {
        LogicalAnim::Walk => {
            if horizontal_speed <= 0.05 {
                1.0
            } else {
                (horizontal_speed * clip_duration_secs.max(0.1) / manifest.walk_stride_m.max(0.25))
                    .clamp(0.75, 3.8)
            }
        }
        LogicalAnim::Run => {
            if horizontal_speed <= 0.05 {
                1.0
            } else {
                (horizontal_speed * clip_duration_secs.max(0.1) / manifest.run_stride_m.max(0.25))
                    .clamp(0.95, 4.2)
            }
        }
        LogicalAnim::Swim => (0.90 + horizontal_speed * 0.28).clamp(0.85, 2.5),
        LogicalAnim::Climb => (horizontal_speed / 1.35).clamp(0.25, 2.4),
        LogicalAnim::Row => 0.0,
        // Hold the last seated pose until the horse starts moving again.
        LogicalAnim::Mount if horizontal_speed <= crate::riding::IDLE_SPEED => 0.0,
        LogicalAnim::Idle
        | LogicalAnim::Jump
        | LogicalAnim::Fall
        | LogicalAnim::Roll
        | LogicalAnim::Mount
        | LogicalAnim::Greet
        | LogicalAnim::GiftGive
        | LogicalAnim::GiftReceive
        | LogicalAnim::Dance
        | LogicalAnim::HighFive
        | LogicalAnim::Cheer
        | LogicalAnim::Protect => 1.0,
    }
}

impl CharacterManifest {
    /// Localized display name helper.
    #[must_use]
    pub fn label(&self, cn: bool) -> &str {
        if cn && !self.display_name_zh.is_empty() {
            &self.display_name_zh
        } else {
            &self.display_name
        }
    }
}

/// Logical animation states requested for a mount/steed asset.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum MountAnim {
    Idle,
    Walk,
    Gallop,
    Jump,
}

impl MountAnim {
    pub const ALL: [Self; 4] = [Self::Idle, Self::Walk, Self::Gallop, Self::Jump];

    #[must_use]
    pub const fn fallback_chain(self) -> &'static [Self] {
        match self {
            Self::Idle => &[Self::Idle],
            Self::Walk => &[Self::Walk, Self::Idle],
            Self::Gallop => &[Self::Gallop, Self::Walk, Self::Idle],
            Self::Jump => &[Self::Jump, Self::Gallop, Self::Walk, Self::Idle],
        }
    }

    #[must_use]
    pub const fn is_looping(self) -> bool {
        matches!(self, Self::Idle | Self::Walk | Self::Gallop)
    }

    #[must_use]
    pub fn from_motion(mounted: bool, speed: f32, action: crate::motion::Action) -> Self {
        if !mounted {
            return Self::Idle;
        }
        if matches!(
            action,
            crate::motion::Action::Jump | crate::motion::Action::Fall
        ) {
            return Self::Jump;
        }
        if speed > 5.0 {
            Self::Gallop
        } else if speed > crate::riding::IDLE_SPEED {
            Self::Walk
        } else {
            Self::Idle
        }
    }
}

/// Registry file (`assets/mounts/registry.json`) mapping mount ids to manifests.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct MountRegistry {
    pub schema_version: u32,
    pub mounts: HashMap<String, String>,
}

/// Per-mount manifest (`assets/mounts/<id>/manifest.json`).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MountManifest {
    pub schema_version: u32,
    pub id: String,
    #[serde(default)]
    pub display_name: String,
    #[serde(default)]
    pub display_name_zh: String,
    pub model_path: String,
    #[serde(default)]
    pub scene_index: usize,
    #[serde(default = "default_scale")]
    pub scale: f32,
    #[serde(default)]
    pub yaw_offset_rad: f32,
    #[serde(default)]
    pub socket_saddle: String,
    #[serde(default = "default_mount_walk_stride_m")]
    pub walk_stride_m: f32,
    #[serde(default = "default_mount_gallop_stride_m")]
    pub gallop_stride_m: f32,
    #[serde(default)]
    pub animations: HashMap<MountAnim, String>,
}

const fn default_mount_walk_stride_m() -> f32 {
    1.9
}

const fn default_mount_gallop_stride_m() -> f32 {
    5.2
}

/// Default mount clip duration fallback (seconds) used before `AnimationClip` assets finish loading.
#[must_use]
pub const fn default_mount_clip_duration_secs(anim: MountAnim) -> f32 {
    match anim {
        MountAnim::Walk => 1.1667,
        MountAnim::Gallop => 0.5833,
        MountAnim::Idle | MountAnim::Jump => 1.0,
    }
}

/// Computes calibrated mount playback speed so hooves match ground travel speed cleanly.
#[must_use]
pub fn mount_playback_speed(
    anim: MountAnim,
    horizontal_speed: f32,
    clip_duration_secs: f32,
    manifest: &MountManifest,
) -> f32 {
    match anim {
        MountAnim::Walk => {
            if horizontal_speed <= 0.05 {
                1.0
            } else {
                (horizontal_speed * clip_duration_secs.max(0.1) / manifest.walk_stride_m.max(0.3))
                    .clamp(0.75, 3.6)
            }
        }
        MountAnim::Gallop => {
            if horizontal_speed <= 0.05 {
                1.0
            } else {
                (horizontal_speed * clip_duration_secs.max(0.1) / manifest.gallop_stride_m.max(0.5))
                    .clamp(0.85, 3.0)
            }
        }
        MountAnim::Idle | MountAnim::Jump => 1.0,
    }
}

/// Default world spawn/park position of the Knight's bay warhorse.
#[must_use]
pub fn knight_default_horse_pos() -> Vec2 {
    Vec2::new(2.03, -49.0) * crate::PLAN
}

/// Default world spawn/park position of the Princess's sakura pearl steed.
#[must_use]
pub fn princess_default_horse_pos() -> Vec2 {
    Vec2::new(-2.03, -49.0) * crate::PLAN
}

/// Default world spawn/park position of the mount owned by `role`.
#[must_use]
pub fn default_horse_pos_for(role: CharacterRole) -> Vec2 {
    match role {
        CharacterRole::Knight => knight_default_horse_pos(),
        CharacterRole::Princess => princess_default_horse_pos(),
    }
}

/// CLI and env overrides for mount manifests:
/// `--knight-mount-manifest`, `--princess-mount-manifest`, and fallback `--mount-manifest`
/// (or `AUREMONT_KNIGHT_MOUNT_MANIFEST`, `AUREMONT_PRINCESS_MOUNT_MANIFEST`, `AUREMONT_MOUNT_MANIFEST`).
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct MountOverrides {
    pub knight_mount_manifest: Option<PathBuf>,
    pub princess_mount_manifest: Option<PathBuf>,
    pub mount_manifest: Option<PathBuf>,
}

impl MountOverrides {
    #[must_use]
    pub fn from_env_and_args() -> Self {
        let args: Vec<String> = env::args().collect();
        Self::from_args_and_env(
            &args,
            env::var_os("AUREMONT_KNIGHT_MOUNT_MANIFEST").map(PathBuf::from),
            env::var_os("AUREMONT_PRINCESS_MOUNT_MANIFEST").map(PathBuf::from),
            env::var_os("AUREMONT_MOUNT_MANIFEST").map(PathBuf::from),
        )
    }

    #[must_use]
    pub fn from_args_and_env(
        args: &[String],
        env_knight_mount: Option<PathBuf>,
        env_princess_mount: Option<PathBuf>,
        env_mount: Option<PathBuf>,
    ) -> Self {
        let mut knight_mount_manifest = env_knight_mount.filter(|p| !p.as_os_str().is_empty());
        let mut princess_mount_manifest = env_princess_mount.filter(|p| !p.as_os_str().is_empty());
        let mut mount_manifest = env_mount.filter(|p| !p.as_os_str().is_empty());
        let mut i = 0;
        while i < args.len() {
            if args[i] == "--knight-mount-manifest" {
                if let Some(val) = args.get(i + 1) {
                    knight_mount_manifest = Some(PathBuf::from(val));
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--knight-mount-manifest=") {
                knight_mount_manifest = Some(PathBuf::from(val));
            } else if args[i] == "--princess-mount-manifest" {
                if let Some(val) = args.get(i + 1) {
                    princess_mount_manifest = Some(PathBuf::from(val));
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--princess-mount-manifest=") {
                princess_mount_manifest = Some(PathBuf::from(val));
            } else if args[i] == "--mount-manifest" {
                if let Some(val) = args.get(i + 1) {
                    mount_manifest = Some(PathBuf::from(val));
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--mount-manifest=") {
                mount_manifest = Some(PathBuf::from(val));
            }
            i += 1;
        }
        Self {
            knight_mount_manifest,
            princess_mount_manifest,
            mount_manifest,
        }
    }

    #[must_use]
    pub fn for_role(&self, role: CharacterRole) -> Option<&Path> {
        match role {
            CharacterRole::Knight => self
                .knight_mount_manifest
                .as_deref()
                .or(self.mount_manifest.as_deref()),
            CharacterRole::Princess => self
                .princess_mount_manifest
                .as_deref()
                .or(self.mount_manifest.as_deref()),
        }
    }
}

/// Fully resolved mount manifest, disk path, and Bevy asset URI for one role.
#[derive(Debug, Clone, PartialEq)]
pub struct ResolvedMountAsset {
    pub role: CharacterRole,
    pub manifest: MountManifest,
    pub manifest_path: PathBuf,
    pub model_abs_path: PathBuf,
    pub asset_uri: String,
    pub external_source: Option<ExternalAssetSource>,
}

/// Resolved dual-mount catalog (one steed for Knight, one for Princess).
#[derive(Resource, Debug, Clone, PartialEq)]
pub struct MountCatalog {
    pub knight: ResolvedMountAsset,
    pub princess: ResolvedMountAsset,
}

fn resolve_mount_asset(
    assets_dir: &Path,
    manifest_path: PathBuf,
    role: CharacterRole,
    ext_source_id: &str,
) -> Result<ResolvedMountAsset, CharacterLoadError> {
    let raw_manifest =
        fs::read_to_string(&manifest_path).map_err(|source| CharacterLoadError::Io {
            path: manifest_path.clone(),
            source,
        })?;
    let manifest: MountManifest =
        serde_json::from_str(&raw_manifest).map_err(|source| CharacterLoadError::Json {
            path: manifest_path.clone(),
            source,
        })?;
    if manifest.schema_version != 1 {
        return Err(CharacterLoadError::InvalidSchema {
            path: manifest_path,
            version: manifest.schema_version,
        });
    }

    let (model_abs_path, asset_uri, external_source) = resolve_model_uri(
        assets_dir,
        &manifest_path,
        &manifest.model_path,
        ext_source_id,
    )?;

    Ok(ResolvedMountAsset {
        role,
        manifest,
        manifest_path,
        model_abs_path,
        asset_uri,
        external_source,
    })
}

impl MountCatalog {
    /// Loads `assets/mounts/registry.json` (or CLI/env overrides) if present.
    /// Returns `Ok(None)` when neither an override nor `assets/mounts/registry.json` exists.
    pub fn load_optional(assets_dir: &Path) -> Result<Option<Self>, CharacterLoadError> {
        let overrides = MountOverrides::from_env_and_args();
        Self::load_optional_with_overrides(assets_dir, &overrides)
    }

    pub fn load_optional_with_overrides(
        assets_dir: &Path,
        overrides: &MountOverrides,
    ) -> Result<Option<Self>, CharacterLoadError> {
        let registry_path = assets_dir.join("mounts").join("registry.json");
        let knight_override = overrides.for_role(CharacterRole::Knight);
        let princess_override = overrides.for_role(CharacterRole::Princess);

        let registry = if registry_path.is_file() {
            let raw_registry =
                fs::read_to_string(&registry_path).map_err(|source| CharacterLoadError::Io {
                    path: registry_path.clone(),
                    source,
                })?;
            let parsed: MountRegistry =
                serde_json::from_str(&raw_registry).map_err(|source| CharacterLoadError::Json {
                    path: registry_path.clone(),
                    source,
                })?;
            if parsed.schema_version != 1 {
                return Err(CharacterLoadError::InvalidSchema {
                    path: registry_path,
                    version: parsed.schema_version,
                });
            }
            Some(parsed)
        } else {
            None
        };

        let knight_manifest_path = if let Some(ov) = knight_override {
            resolve_manifest_path(assets_dir, ov)
        } else if let Some(rel) = registry.as_ref().and_then(|r| {
            r.mounts
                .get("knight")
                .or_else(|| r.mounts.get("warhorse"))
                .or_else(|| r.mounts.values().next())
        }) {
            assets_dir.join(rel)
        } else if let Some(ov) = princess_override {
            resolve_manifest_path(assets_dir, ov)
        } else {
            return Ok(None);
        };

        let princess_manifest_path = if let Some(ov) = princess_override {
            resolve_manifest_path(assets_dir, ov)
        } else if let Some(rel) = registry.as_ref().and_then(|r| {
            r.mounts
                .get("princess")
                .or_else(|| r.mounts.get("princess_horse"))
        }) {
            assets_dir.join(rel)
        } else {
            knight_manifest_path.clone()
        };

        let knight = resolve_mount_asset(
            assets_dir,
            knight_manifest_path,
            CharacterRole::Knight,
            "ext_mount_knight",
        )?;
        let princess = resolve_mount_asset(
            assets_dir,
            princess_manifest_path,
            CharacterRole::Princess,
            "ext_mount_princess",
        )?;

        Ok(Some(Self { knight, princess }))
    }

    #[must_use]
    pub fn get(&self, role: CharacterRole) -> &ResolvedMountAsset {
        match role {
            CharacterRole::Knight => &self.knight,
            CharacterRole::Princess => &self.princess,
        }
    }

    pub fn register_external_sources(&self, app: &mut App) {
        for resolved in [&self.knight, &self.princess] {
            if let Some(ext) = &resolved.external_source {
                let root = ext.root_dir.clone();
                app.register_asset_source(
                    ext.source_id.clone(),
                    AssetSource::build()
                        .with_reader(move || Box::new(FileAssetReader::new(root.clone()))),
                );
            }
        }
    }
}

/// Resolves all `MountAnim` clips against glTF named animations using fallback chains.
#[must_use]
pub fn resolve_mount_animation_clips<T: Clone>(
    manifest: &MountManifest,
    named_animations: &HashMap<String, T>,
) -> HashMap<MountAnim, T> {
    let mut clips = HashMap::new();

    let lookup_direct = |anim: MountAnim| -> Option<T> {
        let clip_name = manifest.animations.get(&anim)?;
        named_animations.get(clip_name).cloned()
    };

    let any_fallback =
        lookup_direct(MountAnim::Idle).or_else(|| named_animations.values().next().cloned());

    for anim in MountAnim::ALL {
        if let Some(direct) = lookup_direct(anim) {
            clips.insert(anim, direct);
            continue;
        }
        let mut chosen = None;
        for &candidate in anim.fallback_chain() {
            if candidate == anim {
                continue;
            }
            if let Some(clip) = lookup_direct(candidate) {
                chosen = Some(clip);
                break;
            }
        }
        if let Some(clip) = chosen {
            clips.insert(anim, clip);
        } else if let Some(last_resort) = any_fallback.clone() {
            clips.insert(anim, last_resort);
        }
    }

    clips
}

/// Top-level world-space entity for one decoupled mount (`Vec3::ONE` scale).
#[derive(Component, Debug, Clone, Copy)]
pub struct MountActor {
    pub role: CharacterRole,
}

/// Child visual entity carrying the mount `SceneRoot` (`yaw_offset_rad` and `manifest.scale`).
#[derive(Component, Debug, Clone, Copy)]
pub struct MountVisual {
    pub role: CharacterRole,
}

/// Runtime handles and resolved scene bindings for one role's mount.
#[derive(Debug, Clone)]
pub struct MountRuntime {
    pub role: CharacterRole,
    pub gltf_handle: Handle<Gltf>,
    pub scene_handle: Handle<Scene>,
    pub graph_handle: Option<Handle<AnimationGraph>>,
    pub anim_nodes: HashMap<MountAnim, AnimationNodeIndex>,
    pub anim_clips: HashMap<MountAnim, Handle<AnimationClip>>,
    pub anim_durations: HashMap<MountAnim, f32>,
    pub root_entity: Option<Entity>,
    pub visual_entity: Option<Entity>,
    pub player_entity: Option<Entity>,
    pub saddle_socket: Option<Entity>,
    pub current_anim: Option<MountAnim>,
    pub loaded: bool,
}

impl MountRuntime {
    fn new(role: CharacterRole, gltf_handle: Handle<Gltf>, scene_handle: Handle<Scene>) -> Self {
        Self {
            role,
            gltf_handle,
            scene_handle,
            graph_handle: None,
            anim_nodes: HashMap::new(),
            anim_clips: HashMap::new(),
            anim_durations: HashMap::new(),
            root_entity: None,
            visual_entity: None,
            player_entity: None,
            saddle_socket: None,
            current_anim: None,
            loaded: false,
        }
    }

    /// Returns the loaded clip duration in seconds, or a clean fallback if not yet loaded.
    #[must_use]
    pub fn clip_duration_secs(&self, anim: MountAnim) -> f32 {
        self.anim_durations
            .get(&anim)
            .copied()
            .unwrap_or_else(|| default_mount_clip_duration_secs(anim))
    }

    /// Populates any missing `anim_durations` entries once `AnimationClip` assets are ready.
    pub fn refresh_anim_durations(&mut self, clips: Option<&Assets<AnimationClip>>) {
        let Some(clips) = clips else {
            return;
        };
        if self.anim_durations.len() >= self.anim_clips.len() {
            return;
        }
        for (&anim, handle) in &self.anim_clips {
            if let Entry::Vacant(entry) = self.anim_durations.entry(anim) {
                if let Some(clip) = clips.get(handle) {
                    entry.insert(clip.duration().max(0.05));
                }
            }
        }
    }
}

/// Resource holding independent runtime mounts for both Knight and Princess.
#[derive(Resource, Debug, Clone)]
pub struct Mounts {
    pub knight: MountRuntime,
    pub princess: MountRuntime,
}

impl Mounts {
    #[must_use]
    pub fn get(&self, role: CharacterRole) -> &MountRuntime {
        match role {
            CharacterRole::Knight => &self.knight,
            CharacterRole::Princess => &self.princess,
        }
    }

    pub fn get_mut(&mut self, role: CharacterRole) -> &mut MountRuntime {
        match role {
            CharacterRole::Knight => &mut self.knight,
            CharacterRole::Princess => &mut self.princess,
        }
    }

    #[must_use]
    pub fn all_loaded(&self) -> bool {
        self.knight.loaded && self.princess.loaded
    }
}

/// Bevy plugin spawning and animating the decoupled glTF mounts (Knight + Princess).
pub struct MountPlugin;

impl Plugin for MountPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, spawn_mounts)
            .add_systems(
                Update,
                (bind_loaded_mounts, sync_mount_actors)
                    .chain()
                    .after(crate::interaction::step_interaction_state_machine),
            )
            .add_systems(
                PostUpdate,
                strip_mount_collision_tags.before(TransformSystem::TransformPropagate),
            );
    }
}

fn spawn_mount_for_role(
    commands: &mut Commands,
    assets: &AssetServer,
    resolved: &ResolvedMountAsset,
    init_pos: Vec2,
    init_heading: f32,
) -> MountRuntime {
    let manifest = &resolved.manifest;
    let gltf_handle: Handle<Gltf> = assets.load(resolved.asset_uri.clone());
    let scene_handle: Handle<Scene> = assets
        .load(GltfAssetLabel::Scene(manifest.scene_index).from_asset(resolved.asset_uri.clone()));
    let mut rt = MountRuntime::new(resolved.role, gltf_handle, scene_handle.clone());

    let root_entity = commands
        .spawn((
            MountActor {
                role: resolved.role,
            },
            Name::new(format!("MountRoot_{}", resolved.role.as_str())),
            Transform::from_xyz(init_pos.x, crate::ground(init_pos), -init_pos.y)
                .with_rotation(Quat::from_rotation_y(-init_heading)),
            Visibility::Inherited,
        ))
        .id();

    let visual_entity = commands
        .spawn((
            MountVisual {
                role: resolved.role,
            },
            Name::new(format!("MountVisual_{}", resolved.role.as_str())),
            SceneRoot(scene_handle),
            Transform::from_rotation(Quat::from_rotation_y(manifest.yaw_offset_rad))
                .with_scale(Vec3::splat(manifest.scale)),
            Visibility::Inherited,
        ))
        .id();

    commands.entity(root_entity).add_child(visual_entity);
    rt.root_entity = Some(root_entity);
    rt.visual_entity = Some(visual_entity);
    rt
}

fn spawn_mounts(
    mut commands: Commands,
    assets: Res<AssetServer>,
    catalog: Option<Res<MountCatalog>>,
    interaction: Option<Res<crate::interaction::InteractionState>>,
    view: Option<Res<crate::View>>,
) {
    let Some(catalog) = catalog else {
        return;
    };
    let knight_pos = interaction
        .as_deref()
        .map(|i| i.actor(CharacterRole::Knight).horse_pos)
        .or_else(|| view.as_deref().map(|v| v.horse_pos))
        .unwrap_or_else(knight_default_horse_pos);
    let knight_heading = interaction
        .as_deref()
        .map(|i| i.actor(CharacterRole::Knight).horse_heading)
        .or_else(|| view.as_deref().map(|v| v.horse_heading))
        .unwrap_or(0.0);

    let princess_pos = interaction
        .as_deref()
        .map(|i| i.actor(CharacterRole::Princess).horse_pos)
        .unwrap_or_else(princess_default_horse_pos);
    let princess_heading = interaction
        .as_deref()
        .map(|i| i.actor(CharacterRole::Princess).horse_heading)
        .unwrap_or(0.0);

    let knight = spawn_mount_for_role(
        &mut commands,
        &assets,
        &catalog.knight,
        knight_pos,
        knight_heading,
    );
    let princess = spawn_mount_for_role(
        &mut commands,
        &assets,
        &catalog.princess,
        princess_pos,
        princess_heading,
    );
    commands.insert_resource(Mounts { knight, princess });
}

fn bind_loaded_mounts(
    mut commands: Commands,
    catalog: Option<Res<MountCatalog>>,
    mut mounts: Option<ResMut<Mounts>>,
    gltfs: Res<Assets<Gltf>>,
    clips: Option<Res<Assets<AnimationClip>>>,
    mut graphs: ResMut<Assets<AnimationGraph>>,
    children_q: Query<&Children>,
    names_q: Query<&Name>,
    mut players_q: Query<&mut AnimationPlayer>,
) {
    let (Some(catalog), Some(mounts)) = (catalog, mounts.as_deref_mut()) else {
        return;
    };
    for role in [CharacterRole::Knight, CharacterRole::Princess] {
        let rt = mounts.get_mut(role);
        if rt.loaded {
            continue;
        }
        let Some(gltf) = gltfs.get(&rt.gltf_handle) else {
            continue;
        };
        let Some(visual_entity) = rt.visual_entity else {
            continue;
        };
        let manifest = &catalog.get(role).manifest;

        if rt.graph_handle.is_none() {
            let named: HashMap<String, Handle<AnimationClip>> = gltf
                .named_animations
                .iter()
                .map(|(k, v)| (k.to_string(), v.clone()))
                .collect();
            let resolved = resolve_mount_animation_clips(manifest, &named);
            let mut graph = AnimationGraph::new();
            let mut handle_to_node: HashMap<Handle<AnimationClip>, AnimationNodeIndex> =
                HashMap::new();
            let mut anim_nodes = HashMap::new();
            let mut anim_clips = HashMap::new();
            for (logical, clip_handle) in resolved {
                let node_idx = if let Some(&existing) = handle_to_node.get(&clip_handle) {
                    existing
                } else {
                    let idx = graph.add_clip(clip_handle.clone(), 1.0, graph.root);
                    handle_to_node.insert(clip_handle.clone(), idx);
                    idx
                };
                anim_clips.insert(logical, clip_handle);
                anim_nodes.insert(logical, node_idx);
            }
            rt.anim_nodes = anim_nodes;
            rt.anim_clips = anim_clips;
            rt.graph_handle = Some(graphs.add(graph));
        }
        rt.refresh_anim_durations(clips.as_deref());

        let mut descendants = Vec::new();
        collect_descendants(visual_entity, &children_q, &mut descendants);
        if descendants.len() <= 1 {
            continue;
        }

        let mut found_player = None;
        for &entity in &descendants {
            if found_player.is_none() && players_q.get(entity).is_ok() {
                found_player = Some(entity);
            }
            if !manifest.socket_saddle.is_empty() {
                if let Ok(name) = names_q.get(entity) {
                    if name.as_str() == manifest.socket_saddle {
                        rt.saddle_socket = Some(entity);
                    }
                }
            }
        }

        let has_animations = !gltf.named_animations.is_empty();
        if has_animations && found_player.is_none() {
            continue;
        }

        if let (Some(player_ent), Some(graph_handle)) = (found_player, rt.graph_handle.clone()) {
            let mut transitions = AnimationTransitions::new();
            if let (Ok(mut player), Some(&idle_node)) = (
                players_q.get_mut(player_ent),
                rt.anim_nodes.get(&MountAnim::Idle),
            ) {
                transitions
                    .play(&mut player, idle_node, Duration::ZERO)
                    .repeat();
                rt.current_anim = Some(MountAnim::Idle);
            }
            commands
                .entity(player_ent)
                .insert((AnimationGraphHandle(graph_handle), transitions));
            rt.player_entity = Some(player_ent);
        }

        rt.loaded = true;
        info!(
            "Bound {:?} mount ({}) saddle_socket={:?} anims={}",
            role,
            manifest.id,
            rt.saddle_socket.is_some(),
            rt.anim_nodes.len()
        );
    }
}

fn sync_mount_actors(
    view: Res<crate::View>,
    catalog: Option<Res<MountCatalog>>,
    clips: Option<Res<Assets<AnimationClip>>>,
    interaction: Option<Res<crate::interaction::InteractionState>>,
    mut mounts: Option<ResMut<Mounts>>,
    legacy_mode: Option<Res<crate::ranger::LegacyRangerMode>>,
    gallery: Option<Res<crate::gallery::Tour>>,
    reel: Option<Res<crate::reel::Reel>>,
    mut root_q: Query<(&MountActor, &mut Transform, &mut Visibility)>,
    mut players_q: Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
) {
    let Some(mounts) = mounts.as_deref_mut() else {
        return;
    };
    mounts.knight.refresh_anim_durations(clips.as_deref());
    mounts.princess.refresh_anim_durations(clips.as_deref());
    let suppress =
        legacy_mode.as_ref().is_some_and(|m| m.enabled) || gallery.is_some() || reel.is_some();

    for (actor_tag, mut transform, mut vis) in &mut root_q {
        let role = actor_tag.role;
        let is_local = interaction
            .as_deref()
            .map_or(role == CharacterRole::Knight, |i| i.local_role == role);

        let (p, h, yaw, speed, phase, vertical, air, mounted, action) =
            if let Some(inter) = interaction.as_deref() {
                let actor = inter.actor(role);
                if actor.mounted {
                    (
                        actor.pos,
                        actor.feet,
                        actor.facing,
                        actor.speed,
                        actor.phase,
                        if is_local { view.motion.vertical } else { 0.0 },
                        matches!(
                            actor.action,
                            crate::motion::Action::Jump | crate::motion::Action::Fall
                        ),
                        true,
                        actor.action,
                    )
                } else {
                    (
                        actor.horse_pos,
                        crate::ground(actor.horse_pos),
                        actor.horse_heading,
                        0.0,
                        0.0,
                        0.0,
                        false,
                        false,
                        actor.action,
                    )
                }
            } else if role == CharacterRole::Knight {
                if view.mounted {
                    let m = &view.motion;
                    (
                        view.pos,
                        m.feet,
                        m.facing,
                        m.speed,
                        m.phase,
                        m.vertical,
                        matches!(
                            m.action,
                            crate::motion::Action::Jump | crate::motion::Action::Fall
                        ),
                        true,
                        m.action,
                    )
                } else {
                    (
                        view.horse_pos,
                        crate::ground(view.horse_pos),
                        view.horse_heading,
                        0.0,
                        0.0,
                        0.0,
                        false,
                        false,
                        view.motion.action,
                    )
                }
            } else {
                let p = princess_default_horse_pos();
                (
                    p,
                    crate::ground(p),
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    false,
                    false,
                    crate::motion::Action::Idle,
                )
            };

        let show = !suppress && !view.aerial && (!mounted || !is_local || view.third);
        *vis = if show {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if !show {
            continue;
        }

        *transform = Transform::from_xyz(p.x, h, -p.y)
            .with_rotation(Quat::from_rotation_y(-yaw))
            .mul_transform(crate::horse::body(speed, phase, vertical, air));

        let desired_anim = MountAnim::from_motion(mounted, speed, action);
        let rt = mounts.get_mut(role);
        let clip_dur = rt.clip_duration_secs(desired_anim);
        let playback_speed = catalog.as_deref().map_or(1.0, |cat| {
            mount_playback_speed(desired_anim, speed, clip_dur, &cat.get(role).manifest)
        });
        if let (Some(player_ent), Some(&node_idx)) =
            (rt.player_entity, rt.anim_nodes.get(&desired_anim))
        {
            if let Ok((mut player, mut transitions)) = players_q.get_mut(player_ent) {
                if rt.current_anim != Some(desired_anim) {
                    let active =
                        transitions.play(&mut player, node_idx, Duration::from_secs_f32(0.16));
                    if desired_anim.is_looping() {
                        active.repeat();
                    }
                    rt.current_anim = Some(desired_anim);
                }
                if let Some(active) = player.animation_mut(node_idx) {
                    if mounted && desired_anim == MountAnim::Idle {
                        // Idle also includes pawing. Mounting a parked horse must
                        // return it to the planted pose even midway through a paw.
                        active.set_seek_time(0.0).set_speed(0.0);
                    } else {
                        active.set_speed(playback_speed);
                    }
                }
            }
        }
    }
}

fn strip_mount_collision_tags(
    mut commands: Commands,
    tagged: Query<Entity, Added<GltfMaterialName>>,
    parents: Query<&Parent>,
    mounts: Query<(), Or<(With<MountActor>, With<MountVisual>)>>,
) {
    for entity in &tagged {
        let mut cur = entity;
        while let Ok(parent) = parents.get(cur) {
            let p = parent.get();
            if mounts.get(p).is_ok() {
                commands.entity(entity).remove::<GltfMaterialName>();
                break;
            }
            cur = p;
        }
    }
}

/// Errors produced when loading `registry.json` or character manifests.
#[derive(Debug)]
pub enum CharacterLoadError {
    Io {
        path: PathBuf,
        source: std::io::Error,
    },
    Json {
        path: PathBuf,
        source: serde_json::Error,
    },
    MissingRole {
        role: CharacterRole,
    },
    MissingModel {
        model_path: String,
        searched: Vec<PathBuf>,
    },
    InvalidSchema {
        path: PathBuf,
        version: u32,
    },
}

impl fmt::Display for CharacterLoadError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Io { path, source } => {
                write!(f, "failed reading {}: {source}", path.display())
            }
            Self::Json { path, source } => {
                write!(f, "failed parsing {}: {source}", path.display())
            }
            Self::MissingRole { role } => {
                write!(f, "character registry missing role {:?}", role.as_str())
            }
            Self::MissingModel {
                model_path,
                searched,
            } => write!(
                f,
                "could not resolve character model {:?} (searched {:?})",
                model_path, searched
            ),
            Self::InvalidSchema { path, version } => write!(
                f,
                "unsupported schema_version {} in {}",
                version,
                path.display()
            ),
        }
    }
}

impl std::error::Error for CharacterLoadError {}

/// External custom `AssetSource` registration needed for models outside `assets/`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ExternalAssetSource {
    pub source_id: String,
    pub root_dir: PathBuf,
}

/// Fully resolved character manifest, disk path, and Bevy asset URI.
#[derive(Debug, Clone, PartialEq)]
pub struct ResolvedCharacterAsset {
    pub role: CharacterRole,
    pub manifest: CharacterManifest,
    pub manifest_path: PathBuf,
    pub model_abs_path: PathBuf,
    pub asset_uri: String,
    pub external_source: Option<ExternalAssetSource>,
}

/// CLI and environment overrides for character manifests.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct ManifestOverrides {
    pub knight_manifest: Option<PathBuf>,
    pub princess_manifest: Option<PathBuf>,
}

impl ManifestOverrides {
    /// Reads `--knight-manifest` / `--princess-manifest` CLI args and
    /// `AUREMONT_KNIGHT_MANIFEST` / `AUREMONT_PRINCESS_MANIFEST` environment variables.
    /// CLI flags take precedence over environment variables.
    #[must_use]
    pub fn from_env_and_args() -> Self {
        let args: Vec<String> = env::args().collect();
        Self::from_args_and_env(
            &args,
            env::var_os("AUREMONT_KNIGHT_MANIFEST").map(PathBuf::from),
            env::var_os("AUREMONT_PRINCESS_MANIFEST").map(PathBuf::from),
        )
    }

    #[must_use]
    pub fn from_args_and_env(
        args: &[String],
        env_knight: Option<PathBuf>,
        env_princess: Option<PathBuf>,
    ) -> Self {
        let mut knight = env_knight.filter(|p| !p.as_os_str().is_empty());
        let mut princess = env_princess.filter(|p| !p.as_os_str().is_empty());

        let mut i = 0;
        while i < args.len() {
            if args[i] == "--knight-manifest" {
                if let Some(val) = args.get(i + 1) {
                    knight = Some(PathBuf::from(val));
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--knight-manifest=") {
                knight = Some(PathBuf::from(val));
            } else if args[i] == "--princess-manifest" {
                if let Some(val) = args.get(i + 1) {
                    princess = Some(PathBuf::from(val));
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--princess-manifest=") {
                princess = Some(PathBuf::from(val));
            }
            i += 1;
        }

        Self {
            knight_manifest: knight,
            princess_manifest: princess,
        }
    }
}

/// Resolved catalog of playable characters, inserted before `DefaultPlugins` so
/// external `AssetSource` readers can be registered cleanly.
#[derive(Resource, Debug, Clone)]
pub struct CharacterCatalog {
    pub assets_dir: PathBuf,
    pub knight: ResolvedCharacterAsset,
    pub princess: ResolvedCharacterAsset,
}

impl CharacterCatalog {
    /// Loads `assets/characters/registry.json` and applies CLI + env overrides.
    pub fn load(assets_dir: &Path) -> Result<Self, CharacterLoadError> {
        let overrides = ManifestOverrides::from_env_and_args();
        Self::load_with_overrides(assets_dir, &overrides)
    }

    /// Loads `registry.json` and resolves both roles using explicit overrides.
    pub fn load_with_overrides(
        assets_dir: &Path,
        overrides: &ManifestOverrides,
    ) -> Result<Self, CharacterLoadError> {
        let registry_path = assets_dir.join("characters").join("registry.json");
        let raw_registry =
            fs::read_to_string(&registry_path).map_err(|source| CharacterLoadError::Io {
                path: registry_path.clone(),
                source,
            })?;
        let registry: CharacterRegistry =
            serde_json::from_str(&raw_registry).map_err(|source| CharacterLoadError::Json {
                path: registry_path.clone(),
                source,
            })?;
        if registry.schema_version != 1 {
            return Err(CharacterLoadError::InvalidSchema {
                path: registry_path,
                version: registry.schema_version,
            });
        }

        let knight = resolve_role_from_registry(
            assets_dir,
            &registry,
            CharacterRole::Knight,
            overrides.knight_manifest.as_deref(),
        )?;
        let princess = resolve_role_from_registry(
            assets_dir,
            &registry,
            CharacterRole::Princess,
            overrides.princess_manifest.as_deref(),
        )?;

        Ok(Self {
            assets_dir: assets_dir.to_path_buf(),
            knight,
            princess,
        })
    }

    #[must_use]
    pub fn get(&self, role: CharacterRole) -> &ResolvedCharacterAsset {
        match role {
            CharacterRole::Knight => &self.knight,
            CharacterRole::Princess => &self.princess,
        }
    }

    /// Registers per-role external `AssetSource` readers (`"ext_knight"`, `"ext_princess"`)
    /// **before** `DefaultPlugins` whenever a manifest or `model_path` lies outside `assets/`.
    pub fn register_external_sources(&self, app: &mut App) {
        for resolved in [&self.knight, &self.princess] {
            if let Some(ext) = &resolved.external_source {
                let root = ext.root_dir.clone();
                app.register_asset_source(
                    ext.source_id.clone(),
                    AssetSource::build()
                        .with_reader(move || Box::new(FileAssetReader::new(root.clone()))),
                );
            }
        }
    }
}

fn path_to_uri_slashes(path: &Path) -> String {
    path.components()
        .filter_map(|c| match c {
            Component::Normal(s) => Some(s.to_string_lossy().into_owned()),
            _ => None,
        })
        .collect::<Vec<_>>()
        .join("/")
}

fn resolve_manifest_path(assets_dir: &Path, raw: &Path) -> PathBuf {
    if raw.is_absolute() {
        return raw.to_path_buf();
    }
    if raw.is_file() {
        return env::current_dir().map_or_else(|_| raw.to_path_buf(), |cwd| cwd.join(raw));
    }
    assets_dir.join(raw)
}

fn resolve_model_uri(
    assets_dir: &Path,
    manifest_path: &Path,
    model_path: &str,
    ext_source_id: &str,
) -> Result<(PathBuf, String, Option<ExternalAssetSource>), CharacterLoadError> {
    let manifest_dir = manifest_path
        .parent()
        .map(Path::to_path_buf)
        .unwrap_or_else(|| assets_dir.to_path_buf());
    let model_rel = Path::new(model_path);

    let candidate_manifest = if model_rel.is_absolute() {
        model_rel.to_path_buf()
    } else {
        manifest_dir.join(model_rel)
    };
    let candidate_assets = assets_dir.join(model_rel);

    let model_abs_path = if candidate_manifest.is_file() {
        candidate_manifest
    } else if candidate_assets.is_file() {
        candidate_assets
    } else {
        return Err(CharacterLoadError::MissingModel {
            model_path: model_path.to_owned(),
            searched: vec![candidate_manifest, candidate_assets],
        });
    };

    let canon_assets = fs::canonicalize(assets_dir).unwrap_or_else(|_| assets_dir.to_path_buf());
    let canon_model = fs::canonicalize(&model_abs_path).unwrap_or_else(|_| model_abs_path.clone());
    let canon_manifest_dir =
        fs::canonicalize(&manifest_dir).unwrap_or_else(|_| manifest_dir.clone());

    let (asset_uri, external_source) =
        if let Ok(rel_in_assets) = canon_model.strip_prefix(&canon_assets) {
            (path_to_uri_slashes(rel_in_assets), None)
        } else {
            let source_id = ext_source_id.to_owned();
            let (root_dir, rel_path) =
                if let Ok(rel_in_manifest) = canon_model.strip_prefix(&canon_manifest_dir) {
                    (canon_manifest_dir, rel_in_manifest.to_path_buf())
                } else {
                    let parent = canon_model
                        .parent()
                        .map(Path::to_path_buf)
                        .unwrap_or_else(|| canon_manifest_dir.clone());
                    let file_name = canon_model
                        .file_name()
                        .map(PathBuf::from)
                        .unwrap_or_else(|| PathBuf::from(model_path));
                    (parent, file_name)
                };
            let uri = format!("{source_id}://{}", path_to_uri_slashes(&rel_path));
            (
                uri,
                Some(ExternalAssetSource {
                    source_id,
                    root_dir,
                }),
            )
        };
    Ok((model_abs_path, asset_uri, external_source))
}

fn resolve_role_from_registry(
    assets_dir: &Path,
    registry: &CharacterRegistry,
    role: CharacterRole,
    override_path: Option<&Path>,
) -> Result<ResolvedCharacterAsset, CharacterLoadError> {
    let manifest_path = if let Some(ov) = override_path {
        resolve_manifest_path(assets_dir, ov)
    } else {
        let rel = registry
            .roles
            .get(role.as_str())
            .ok_or(CharacterLoadError::MissingRole { role })?;
        assets_dir.join(rel)
    };

    let raw_manifest =
        fs::read_to_string(&manifest_path).map_err(|source| CharacterLoadError::Io {
            path: manifest_path.clone(),
            source,
        })?;
    let manifest: CharacterManifest =
        serde_json::from_str(&raw_manifest).map_err(|source| CharacterLoadError::Json {
            path: manifest_path.clone(),
            source,
        })?;
    if manifest.schema_version != 1 {
        return Err(CharacterLoadError::InvalidSchema {
            path: manifest_path,
            version: manifest.schema_version,
        });
    }

    let source_id = format!("ext_{}", role.as_str());
    let (model_abs_path, asset_uri, external_source) =
        resolve_model_uri(assets_dir, &manifest_path, &manifest.model_path, &source_id)?;

    Ok(ResolvedCharacterAsset {
        role,
        manifest,
        manifest_path,
        model_abs_path,
        asset_uri,
        external_source,
    })
}

/// Result of resolving a character's `LogicalAnim` entries against `Gltf::named_animations`.
#[derive(Debug, Clone)]
pub struct ResolvedAnimationClips<T> {
    pub clips: HashMap<LogicalAnim, T>,
    pub fallbacks: Vec<(LogicalAnim, LogicalAnim)>,
}

/// Resolves every `LogicalAnim` using `manifest.animations` and the deterministic fallback chain.
pub fn resolve_animation_clips<T: Clone>(
    manifest: &CharacterManifest,
    named_animations: &HashMap<String, T>,
) -> ResolvedAnimationClips<T> {
    let mut clips = HashMap::new();
    let mut fallbacks = Vec::new();

    let lookup_direct = |anim: LogicalAnim| -> Option<T> {
        let clip_name = manifest.animations.get(&anim)?;
        named_animations.get(clip_name).cloned()
    };

    let any_fallback = lookup_direct(LogicalAnim::Idle)
        .or_else(|| named_animations.get("idle").cloned())
        .or_else(|| named_animations.values().next().cloned());

    for anim in LogicalAnim::ALL {
        if let Some(direct) = lookup_direct(anim) {
            clips.insert(anim, direct);
            continue;
        }
        let mut chosen = None;
        for &candidate in anim.fallback_chain() {
            if candidate == anim {
                continue;
            }
            if let Some(clip) = lookup_direct(candidate) {
                chosen = Some((candidate, clip));
                break;
            }
        }
        if let Some((fb_anim, clip)) = chosen {
            fallbacks.push((anim, fb_anim));
            clips.insert(anim, clip);
        } else if let Some(last_resort) = any_fallback.clone() {
            fallbacks.push((anim, LogicalAnim::Idle));
            clips.insert(anim, last_resort);
        }
    }

    ResolvedAnimationClips { clips, fallbacks }
}

/// Top-level world-space entity for a playable character (`Vec3::ONE` scale).
#[derive(Component, Debug, Clone, Copy)]
pub struct CharacterActor {
    pub role: CharacterRole,
}

/// Child visual entity carrying `SceneRoot` (`yaw_offset_rad` and `manifest.scale`).
#[derive(Component, Debug, Clone, Copy)]
pub struct CharacterVisual {
    pub role: CharacterRole,
}

/// Tag component for attached prop entities (e.g. `rose_gift.glb`) spawned under sockets.
#[derive(Component, Debug, Clone, Copy)]
pub struct CharacterProp {
    pub holder: CharacterRole,
    pub socket: AttachSocket,
}

/// Runtime handles and resolved scene bindings for one character role.
#[derive(Debug, Clone)]
pub struct CharacterRuntime {
    pub role: CharacterRole,
    pub gltf_handle: Handle<Gltf>,
    pub scene_handle: Handle<Scene>,
    pub graph_handle: Option<Handle<AnimationGraph>>,
    pub anim_nodes: HashMap<LogicalAnim, AnimationNodeIndex>,
    pub anim_clips: HashMap<LogicalAnim, Handle<AnimationClip>>,
    pub anim_durations: HashMap<LogicalAnim, f32>,
    pub(crate) row_start_secs: f32,
    pub actor_entity: Option<Entity>,
    pub visual_entity: Option<Entity>,
    pub player_entity: Option<Entity>,
    pub sockets: HashMap<AttachSocket, Entity>,
    pub current_anim: Option<LogicalAnim>,
    pub loaded: bool,
}

impl CharacterRuntime {
    fn new(role: CharacterRole, gltf_handle: Handle<Gltf>, scene_handle: Handle<Scene>) -> Self {
        Self {
            role,
            gltf_handle,
            scene_handle,
            graph_handle: None,
            anim_nodes: HashMap::new(),
            anim_clips: HashMap::new(),
            anim_durations: HashMap::new(),
            row_start_secs: 0.0,
            actor_entity: None,
            visual_entity: None,
            player_entity: None,
            sockets: HashMap::new(),
            current_anim: None,
            loaded: false,
        }
    }

    /// Returns the loaded clip duration in seconds, or a clean fallback if not yet loaded.
    #[must_use]
    pub fn clip_duration_secs(&self, anim: LogicalAnim) -> f32 {
        self.anim_durations
            .get(&anim)
            .copied()
            .unwrap_or_else(|| default_clip_duration_secs(anim))
    }

    /// Populates any missing `anim_durations` entries once `AnimationClip` assets are ready.
    pub fn refresh_anim_durations(&mut self, clips: Option<&Assets<AnimationClip>>) {
        let Some(clips) = clips else {
            return;
        };
        if self.anim_durations.len() >= self.anim_clips.len() {
            return;
        }
        for (&anim, handle) in &self.anim_clips {
            if let Entry::Vacant(entry) = self.anim_durations.entry(anim) {
                if let Some(clip) = clips.get(handle) {
                    // Blender may export the first key at frame one. Exclude
                    // that leading hold when matching hands to the oars.
                    if anim == LogicalAnim::Row {
                        self.row_start_secs = clip
                            .curves()
                            .values()
                            .flatten()
                            .map(|curve| curve.0.domain().start())
                            .filter(|start| start.is_finite())
                            .reduce(f32::min)
                            .unwrap_or(0.0);
                    }
                    entry.insert(clip.duration().max(0.05));
                }
            }
        }
    }
}

/// Resource tracking both characters and shared prop scenes.
#[derive(Resource)]
pub struct Characters {
    pub knight: CharacterRuntime,
    pub princess: CharacterRuntime,
    pub rose_gift_scene: Handle<Scene>,
}

impl Characters {
    #[must_use]
    pub fn get(&self, role: CharacterRole) -> &CharacterRuntime {
        match role {
            CharacterRole::Knight => &self.knight,
            CharacterRole::Princess => &self.princess,
        }
    }

    pub fn get_mut(&mut self, role: CharacterRole) -> &mut CharacterRuntime {
        match role {
            CharacterRole::Knight => &mut self.knight,
            CharacterRole::Princess => &mut self.princess,
        }
    }

    #[must_use]
    pub fn all_loaded(&self) -> bool {
        self.knight.loaded && self.princess.loaded
    }
}

/// Bevy plugin spawning decoupled Knight & Princess characters and binding animations/sockets.
pub struct CharacterPlugin;

impl Plugin for CharacterPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, spawn_characters)
            .add_systems(Update, bind_loaded_characters)
            .add_systems(
                PostUpdate,
                strip_character_collision_tags.before(TransformSystem::TransformPropagate),
            );
    }
}

/// Prevents world static-mesh collision (`Surface::index_scene`) from baking
/// dynamic character or prop triangles into the castle's static BVH.
fn strip_character_collision_tags(
    mut commands: Commands,
    tagged: Query<Entity, Added<GltfMaterialName>>,
    parents: Query<&Parent>,
    actors: Query<
        (),
        Or<(
            With<CharacterActor>,
            With<CharacterVisual>,
            With<CharacterProp>,
        )>,
    >,
) {
    for entity in &tagged {
        let mut cur = entity;
        while let Ok(parent) = parents.get(cur) {
            let p = parent.get();
            if actors.get(p).is_ok() {
                commands.entity(entity).remove::<GltfMaterialName>();
                break;
            }
            cur = p;
        }
    }
}

fn spawn_role(
    commands: &mut Commands,
    assets: &AssetServer,
    resolved: &ResolvedCharacterAsset,
    initial_pos: Vec2,
    initial_facing: f32,
) -> CharacterRuntime {
    let gltf_handle: Handle<Gltf> = assets.load(resolved.asset_uri.clone());
    let scene_handle: Handle<Scene> = assets.load(
        GltfAssetLabel::Scene(resolved.manifest.scene_index).from_asset(resolved.asset_uri.clone()),
    );
    let mut rt = CharacterRuntime::new(resolved.role, gltf_handle, scene_handle.clone());

    let actor_entity = commands
        .spawn((
            CharacterActor {
                role: resolved.role,
            },
            Name::new(format!("ActorRoot_{}", resolved.role.as_str())),
            Transform::from_xyz(initial_pos.x, crate::ground(initial_pos), -initial_pos.y)
                .with_rotation(Quat::from_rotation_y(-initial_facing)),
            Visibility::Inherited,
        ))
        .id();

    let visual_entity = commands
        .spawn((
            CharacterVisual {
                role: resolved.role,
            },
            Name::new(format!("ModelVisual_{}", resolved.role.as_str())),
            SceneRoot(scene_handle),
            Transform::from_rotation(Quat::from_rotation_y(resolved.manifest.yaw_offset_rad))
                .with_scale(Vec3::splat(resolved.manifest.scale)),
            Visibility::Inherited,
        ))
        .id();

    commands.entity(actor_entity).add_child(visual_entity);
    rt.actor_entity = Some(actor_entity);
    rt.visual_entity = Some(visual_entity);
    rt
}

fn spawn_characters(
    mut commands: Commands,
    assets: Res<AssetServer>,
    catalog: Res<CharacterCatalog>,
) {
    let knight_pos = Vec2::new(0., -48.) * crate::PLAN;
    let princess_pos = knight_pos + Vec2::new(2.2, 0.);
    let knight = spawn_role(&mut commands, &assets, &catalog.knight, knight_pos, 0.22);
    let princess = spawn_role(
        &mut commands,
        &assets,
        &catalog.princess,
        princess_pos,
        -0.35,
    );
    let rose_gift_scene = assets.load(GltfAssetLabel::Scene(0).from_asset(PROP_ROSE_GIFT_ASSET));
    commands.insert_resource(Characters {
        knight,
        princess,
        rose_gift_scene,
    });
}

fn collect_descendants(root: Entity, children_q: &Query<&Children>, out: &mut Vec<Entity>) {
    out.push(root);
    if let Ok(children) = children_q.get(root) {
        for &child in children.iter() {
            collect_descendants(child, children_q, out);
        }
    }
}

fn bind_loaded_characters(
    mut commands: Commands,
    catalog: Res<CharacterCatalog>,
    mut characters: ResMut<Characters>,
    gltfs: Res<Assets<Gltf>>,
    clips: Option<Res<Assets<AnimationClip>>>,
    mut graphs: ResMut<Assets<AnimationGraph>>,
    children_q: Query<&Children>,
    names_q: Query<&Name>,
    mut players_q: Query<&mut AnimationPlayer>,
) {
    for role in [CharacterRole::Knight, CharacterRole::Princess] {
        let rt = characters.get_mut(role);
        if rt.loaded {
            continue;
        }
        let Some(gltf) = gltfs.get(&rt.gltf_handle) else {
            continue;
        };
        let Some(visual_entity) = rt.visual_entity else {
            continue;
        };
        let manifest = &catalog.get(role).manifest;

        if rt.graph_handle.is_none() {
            // Convert bevy_utils::HashMap to std HashMap for pure resolver helper.
            let named: HashMap<String, Handle<AnimationClip>> = gltf
                .named_animations
                .iter()
                .map(|(k, v)| (k.to_string(), v.clone()))
                .collect();
            let resolved_clips = resolve_animation_clips(manifest, &named);
            for (req, fb) in &resolved_clips.fallbacks {
                warn!(
                    "Character {:?} ({}) missing clip for {:?}, falling back to {:?}",
                    role, manifest.id, req, fb
                );
            }

            let mut graph = AnimationGraph::new();
            let mut handle_to_node: HashMap<Handle<AnimationClip>, AnimationNodeIndex> =
                HashMap::new();
            let mut anim_nodes = HashMap::new();
            let mut anim_clips = HashMap::new();
            for (logical, clip_handle) in resolved_clips.clips {
                let node_idx = if let Some(&existing) = handle_to_node.get(&clip_handle) {
                    existing
                } else {
                    let idx = graph.add_clip(clip_handle.clone(), 1.0, graph.root);
                    handle_to_node.insert(clip_handle.clone(), idx);
                    idx
                };
                anim_clips.insert(logical, clip_handle);
                anim_nodes.insert(logical, node_idx);
            }
            rt.anim_nodes = anim_nodes;
            rt.anim_clips = anim_clips;
            rt.graph_handle = Some(graphs.add(graph));
        }
        rt.refresh_anim_durations(clips.as_deref());

        let mut descendants = Vec::new();
        collect_descendants(visual_entity, &children_q, &mut descendants);
        if descendants.len() <= 1 {
            // SceneRoot hasn't spawned its hierarchy yet; retry next frame.
            continue;
        }

        // Resolve socket entities by manifest.sockets node names.
        let socket_targets: HashMap<&str, AttachSocket> = AttachSocket::ALL
            .into_iter()
            .filter_map(|sock| {
                manifest
                    .sockets
                    .get(&sock)
                    .map(|node_name| (node_name.as_str(), sock))
            })
            .collect();

        let mut found_player = None;
        for &entity in &descendants {
            if found_player.is_none() && players_q.get(entity).is_ok() {
                found_player = Some(entity);
            }
            if let Ok(name) = names_q.get(entity) {
                if let Some(&sock) = socket_targets.get(name.as_str()) {
                    rt.sockets.insert(sock, entity);
                }
            }
        }

        let has_animations = !gltf.named_animations.is_empty();
        if has_animations && found_player.is_none() {
            // Wait for AnimationPlayer component spawned inside scene subtree.
            continue;
        }

        if let (Some(player_ent), Some(graph_handle)) = (found_player, rt.graph_handle.clone()) {
            let mut transitions = AnimationTransitions::new();
            if let (Ok(mut player), Some(&idle_node)) = (
                players_q.get_mut(player_ent),
                rt.anim_nodes.get(&LogicalAnim::Idle),
            ) {
                transitions
                    .play(&mut player, idle_node, Duration::ZERO)
                    .repeat();
                rt.current_anim = Some(LogicalAnim::Idle);
            }
            commands
                .entity(player_ent)
                .insert((AnimationGraphHandle(graph_handle), transitions));
            rt.player_entity = Some(player_ent);
        }

        rt.loaded = true;
        info!(
            "Bound character {:?} ({}) sockets={:?} anims={}",
            role,
            manifest.id,
            rt.sockets.keys().collect::<Vec<_>>(),
            rt.anim_nodes.len()
        );
    }
}

/// Switches a character's active logical animation with smooth cross-fading and `1.0x` speed.
pub fn play_logical_anim(
    runtime: &mut CharacterRuntime,
    anim: LogicalAnim,
    fade_secs: f32,
    players: &mut Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
) {
    play_logical_anim_with_speed(runtime, anim, fade_secs, 1.0, players);
}

/// Switches a character's active logical animation with smooth cross-fading and updates playback speed every frame.
pub fn play_logical_anim_with_speed(
    runtime: &mut CharacterRuntime,
    anim: LogicalAnim,
    fade_secs: f32,
    playback_speed: f32,
    players: &mut Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
) {
    let Some(player_ent) = runtime.player_entity else {
        return;
    };
    let Some(&node_idx) = runtime.anim_nodes.get(&anim) else {
        return;
    };
    let Ok((mut player, mut transitions)) = players.get_mut(player_ent) else {
        return;
    };
    let speed = playback_speed.max(0.0);
    if runtime.current_anim == Some(anim) {
        if let Some(active) = player.animation_mut(node_idx) {
            active.set_speed(speed);
        }
        return;
    }
    let active = transitions.play(
        &mut player,
        node_idx,
        Duration::from_secs_f32(fade_secs.max(0.0)),
    );
    active.set_speed(speed);
    if anim.is_looping() {
        active.repeat();
    }
    runtime.current_anim = Some(anim);
}

/// Attaches the shared interactive prop (`rose_gift.glb`) onto the specified role's socket
/// with inverse local scale `1.0 / manifest.scale` so prop world dimensions remain constant.
pub fn attach_rose_prop(
    commands: &mut Commands,
    catalog: &CharacterCatalog,
    characters: &Characters,
    holder: CharacterRole,
    socket: AttachSocket,
) -> Option<Entity> {
    let rt = characters.get(holder);
    let manifest = &catalog.get(holder).manifest;
    let inv_scale = 1.0 / manifest.scale.max(0.001);

    let (parent_entity, local_offset) = if let Some(&sock_entity) = rt.sockets.get(&socket) {
        (sock_entity, Vec3::ZERO)
    } else {
        let visual_entity = rt.visual_entity?;
        (
            visual_entity,
            Vec3::new(0.24 * inv_scale, 1.05 * inv_scale, 0.30 * inv_scale),
        )
    };

    let prop_entity = commands
        .spawn((
            CharacterProp { holder, socket },
            Name::new("SharedProp_RoseGift"),
            SceneRoot(characters.rose_gift_scene.clone()),
            Transform::from_translation(local_offset).with_scale(Vec3::splat(inv_scale)),
            Visibility::Inherited,
        ))
        .id();
    commands.entity(parent_entity).add_child(prop_entity);
    Some(prop_entity)
}

/// Computes the expected local scale of a prop attached beneath a scaled `ModelVisual`.
#[must_use]
pub fn inverse_prop_scale(manifest_scale: f32) -> Vec3 {
    Vec3::splat(1.0 / manifest_scale.max(0.001))
}

/// Helper for tests and verification: lists missing required socket names against manifest.
#[must_use]
pub fn missing_manifest_sockets(manifest: &CharacterManifest) -> Vec<AttachSocket> {
    let seen: HashSet<AttachSocket> = manifest.sockets.keys().copied().collect();
    AttachSocket::ALL
        .into_iter()
        .filter(|s| !seen.contains(s))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn temp_dir(name: &str) -> PathBuf {
        let dir = env::temp_dir().join(format!(
            "auremont_char_test_{}_{}",
            name,
            std::process::id()
        ));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    #[test]
    fn loads_registry_and_resolves_default_manifests() {
        let assets = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
        let catalog = CharacterCatalog::load_with_overrides(&assets, &ManifestOverrides::default())
            .expect("default character catalog loads");
        assert!(catalog.knight.model_abs_path.is_file());
        assert!(catalog.princess.model_abs_path.is_file());
        assert!(catalog.knight.external_source.is_none());
        assert!(catalog.princess.external_source.is_none());
        assert!(missing_manifest_sockets(&catalog.knight.manifest).is_empty());
        assert!(missing_manifest_sockets(&catalog.princess.manifest).is_empty());
        assert!(catalog.knight.manifest.mount_seat_offset_y.is_finite());
    }

    #[test]
    fn animation_fallback_chain_resolves_minimal_manifests() {
        let mut anims = HashMap::new();
        anims.insert(LogicalAnim::Idle, "stand_clip".into());
        anims.insert(LogicalAnim::Walk, "stride_clip".into());
        anims.insert(LogicalAnim::Jump, "hop_clip".into());
        anims.insert(LogicalAnim::Greet, "salute_clip".into());

        let manifest = CharacterManifest {
            schema_version: 1,
            id: "minimal_actor".into(),
            display_name: "Minimal Actor".into(),
            display_name_zh: String::new(),
            model_path: "actor.glb".into(),
            scene_index: 0,
            scale: 1.0,
            yaw_offset_rad: 0.0,
            height_m: 1.7,
            collision_radius_m: 0.28,
            mount_seat_offset_y: 0.85,
            mount_seat_offset_z: 0.02,
            walk_stride_m: default_character_walk_stride_m(),
            run_stride_m: default_character_run_stride_m(),
            animations: anims,
            sockets: HashMap::new(),
        };

        let mut named = HashMap::new();
        named.insert("stand_clip".to_owned(), 1u32);
        named.insert("stride_clip".to_owned(), 2u32);
        named.insert("hop_clip".to_owned(), 3u32);
        named.insert("salute_clip".to_owned(), 4u32);

        let resolved = resolve_animation_clips(&manifest, &named);
        assert_eq!(resolved.clips.get(&LogicalAnim::Idle), Some(&1));
        assert_eq!(resolved.clips.get(&LogicalAnim::Walk), Some(&2));
        // Fall -> Jump -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::Fall), Some(&3));
        // Roll -> Run -> Walk -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::Roll), Some(&2));
        // Climb -> Walk -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::Climb), Some(&2));
        // Swim -> Walk -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::Swim), Some(&2));
        // Mount -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::Mount), Some(&1));
        // GiftGive -> Greet -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::GiftGive), Some(&4));
        // Dance -> Idle
        assert_eq!(resolved.clips.get(&LogicalAnim::Dance), Some(&1));
        assert_eq!(resolved.clips.len(), LogicalAnim::ALL.len());
    }

    #[test]
    fn external_manifest_and_model_register_per_role_asset_source() {
        let assets = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
        let ext = temp_dir("ext_override");
        let ext_model = ext.join("custom_actor.glb");
        fs::write(&ext_model, b"glTFstub").unwrap();
        let ext_manifest = ext.join("manifest.json");
        fs::write(
            &ext_manifest,
            r#"{
                "schema_version": 1,
                "id": "ext_custom",
                "display_name": "External Hero",
                "model_path": "custom_actor.glb",
                "scale": 1.25,
                "yaw_offset_rad": 3.14159,
                "animations": { "idle": "stand_pose" },
                "sockets": { "right_hand": "Grip_R" }
            }"#,
        )
        .unwrap();

        let overrides = ManifestOverrides {
            knight_manifest: Some(ext_manifest.clone()),
            princess_manifest: None,
        };
        let catalog =
            CharacterCatalog::load_with_overrides(&assets, &overrides).expect("external override");
        assert_eq!(catalog.knight.manifest.id, "ext_custom");
        assert_eq!(catalog.knight.asset_uri, "ext_knight://custom_actor.glb");
        let src = catalog
            .knight
            .external_source
            .as_ref()
            .expect("external AssetSource created");
        assert_eq!(src.source_id, "ext_knight");
        assert_eq!(
            inverse_prop_scale(catalog.knight.manifest.scale),
            Vec3::splat(0.8)
        );
        let _ = fs::remove_dir_all(&ext);
    }

    #[test]
    fn cli_args_override_env_manifests() {
        let args = vec![
            "auremont".into(),
            "--knight-manifest".into(),
            "/cli/knight.json".into(),
            "--princess-manifest=/cli/princess.json".into(),
        ];
        let parsed = ManifestOverrides::from_args_and_env(
            &args,
            Some(PathBuf::from("/env/knight.json")),
            Some(PathBuf::from("/env/princess.json")),
        );
        assert_eq!(
            parsed.knight_manifest,
            Some(PathBuf::from("/cli/knight.json"))
        );
        assert_eq!(
            parsed.princess_manifest,
            Some(PathBuf::from("/cli/princess.json"))
        );
    }

    #[test]
    fn mount_manifest_override_and_fallback_resolve_cleanly() {
        let assets = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
        let default_catalog =
            MountCatalog::load_optional_with_overrides(&assets, &MountOverrides::default())
                .expect("default mount load")
                .expect("default mount catalog present");
        assert_eq!(default_catalog.knight.manifest.id, "warhorse");
        assert_eq!(default_catalog.princess.manifest.id, "princess_horse");
        assert!(default_catalog.knight.model_abs_path.is_file());
        assert!(default_catalog.princess.model_abs_path.is_file());

        let ext = temp_dir("ext_mount");
        let ext_model = ext.join("steed.glb");
        fs::write(&ext_model, b"glTFstub").unwrap();
        let ext_manifest = ext.join("manifest.json");
        fs::write(
            &ext_manifest,
            r#"{
                "schema_version": 1,
                "id": "custom_steed",
                "model_path": "steed.glb",
                "scale": 1.1,
                "yaw_offset_rad": 3.14159,
                "socket_saddle": "SaddleAnchor",
                "animations": {
                    "idle": "stand_clip",
                    "walk": "trot_clip"
                }
            }"#,
        )
        .unwrap();

        let args = vec![
            "auremont".into(),
            "--mount-manifest".into(),
            ext_manifest.to_string_lossy().into_owned(),
        ];
        let overrides = MountOverrides::from_args_and_env(&args, None, None, None);
        let catalog = MountCatalog::load_optional_with_overrides(&assets, &overrides)
            .expect("mount load")
            .expect("mount catalog present");
        assert_eq!(catalog.knight.manifest.id, "custom_steed");
        assert_eq!(catalog.princess.manifest.id, "custom_steed");
        assert_eq!(catalog.knight.asset_uri, "ext_mount_knight://steed.glb");
        assert_eq!(catalog.princess.asset_uri, "ext_mount_princess://steed.glb");
        assert_eq!(
            catalog
                .knight
                .external_source
                .as_ref()
                .map(|s| s.source_id.as_str()),
            Some("ext_mount_knight")
        );
        assert_eq!(
            catalog
                .princess
                .external_source
                .as_ref()
                .map(|s| s.source_id.as_str()),
            Some("ext_mount_princess")
        );

        let mut named = HashMap::new();
        named.insert("stand_clip".into(), 10u32);
        named.insert("trot_clip".into(), 20u32);
        let resolved = resolve_mount_animation_clips(&catalog.knight.manifest, &named);
        assert_eq!(resolved.get(&MountAnim::Idle), Some(&10));
        assert_eq!(resolved.get(&MountAnim::Walk), Some(&20));
        // Gallop -> Walk -> Idle
        assert_eq!(resolved.get(&MountAnim::Gallop), Some(&20));
        // Jump -> Gallop -> Walk -> Idle
        assert_eq!(resolved.get(&MountAnim::Jump), Some(&20));
        let _ = fs::remove_dir_all(&ext);
    }

    #[test]
    fn dual_mount_overrides_resolve_independently() {
        let assets = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
        let ext = temp_dir("ext_dual_mount");
        let knight_model = ext.join("knight_steed.glb");
        let princess_model = ext.join("princess_steed.glb");
        fs::write(&knight_model, b"glTFstubK").unwrap();
        fs::write(&princess_model, b"glTFstubP").unwrap();
        let knight_manifest = ext.join("knight_mount.json");
        let princess_manifest = ext.join("princess_mount.json");
        fs::write(
            &knight_manifest,
            r#"{
                "schema_version": 1,
                "id": "custom_warhorse",
                "model_path": "knight_steed.glb"
            }"#,
        )
        .unwrap();
        fs::write(
            &princess_manifest,
            r#"{
                "schema_version": 1,
                "id": "custom_palfrey",
                "model_path": "princess_steed.glb"
            }"#,
        )
        .unwrap();

        // Role-specific CLI flags override fallback `--mount-manifest` and env vars.
        let args = vec![
            "auremont".into(),
            "--mount-manifest=/unused/fallback.json".into(),
            "--princess-mount-manifest".into(),
            princess_manifest.to_string_lossy().into_owned(),
        ];
        let overrides = MountOverrides::from_args_and_env(
            &args,
            Some(knight_manifest.clone()),
            Some(PathBuf::from("/unused/env_princess.json")),
            Some(PathBuf::from("/unused/env_mount.json")),
        );
        let catalog = MountCatalog::load_optional_with_overrides(&assets, &overrides)
            .expect("dual mount override")
            .expect("dual mount catalog");
        assert_eq!(catalog.knight.manifest.id, "custom_warhorse");
        assert_eq!(
            catalog.knight.asset_uri,
            "ext_mount_knight://knight_steed.glb"
        );
        assert_eq!(catalog.princess.manifest.id, "custom_palfrey");
        assert_eq!(
            catalog.princess.asset_uri,
            "ext_mount_princess://princess_steed.glb"
        );

        // Only overriding Princess falls back Knight to registry's warhorse.
        let princess_only = MountOverrides {
            knight_mount_manifest: None,
            princess_mount_manifest: Some(princess_manifest),
            mount_manifest: None,
        };
        let partial = MountCatalog::load_optional_with_overrides(&assets, &princess_only)
            .expect("partial mount override")
            .expect("partial mount catalog");
        assert_eq!(partial.knight.manifest.id, "warhorse");
        assert_eq!(partial.princess.manifest.id, "custom_palfrey");

        let _ = fs::remove_dir_all(&ext);
    }

    #[test]
    fn stride_fields_default_cleanly_when_omitted_in_manifest() {
        let raw = r#"{
            "schema_version": 1,
            "id": "legacy_actor",
            "display_name": "Legacy Actor",
            "model_path": "actor.glb",
            "animations": { "idle": "stand_anim" },
            "sockets": { "right_hand": "Socket_GripR" }
        }"#;
        let parsed: CharacterManifest =
            serde_json::from_str(raw).expect("parse character manifest without stride fields");
        assert!((parsed.walk_stride_m - 1.28).abs() < 1e-5);
        assert!((parsed.run_stride_m - 2.28).abs() < 1e-5);

        let mount_raw = r#"{
            "schema_version": 1,
            "id": "legacy_mount",
            "model_path": "steed.glb"
        }"#;
        let mount_parsed: MountManifest =
            serde_json::from_str(mount_raw).expect("parse mount manifest without stride fields");
        assert!((mount_parsed.walk_stride_m - 1.9).abs() < 1e-5);
        assert!((mount_parsed.gallop_stride_m - 5.2).abs() < 1e-5);
    }

    #[test]
    fn character_playback_speed_calibrates_locomotion_without_sliding() {
        let manifest = CharacterManifest {
            schema_version: 1,
            id: "test".into(),
            display_name: "Test".into(),
            display_name_zh: String::new(),
            model_path: "test.glb".into(),
            scene_index: 0,
            scale: 1.0,
            yaw_offset_rad: 0.0,
            height_m: 1.75,
            collision_radius_m: 0.28,
            mount_seat_offset_y: 0.0,
            mount_seat_offset_z: 0.0,
            walk_stride_m: 1.28,
            run_stride_m: 2.28,
            animations: HashMap::new(),
            sockets: HashMap::new(),
        };

        // Walk at 1.85 m/s with 1.3333s clip -> ~1.927x
        let walk_spd = character_playback_speed(LogicalAnim::Walk, 1.85, 1.3333, &manifest);
        assert!(
            (walk_spd - 1.927).abs() < 0.05,
            "expected ~1.93x walk speed, got {walk_spd}"
        );
        assert!(
            (character_playback_speed(LogicalAnim::Walk, 0.02, 1.3333, &manifest) - 1.0).abs()
                < 1e-5
        );

        // Run at 5.95 m/s with 0.9167s clip -> ~2.392x
        let run_spd = character_playback_speed(LogicalAnim::Run, 5.95, 0.9167, &manifest);
        assert!(
            (run_spd - 2.392).abs() < 0.05,
            "expected ~2.39x run speed, got {run_spd}"
        );
        assert!(
            (character_playback_speed(LogicalAnim::Run, 0.0, 0.9167, &manifest) - 1.0).abs() < 1e-5
        );

        // Swim & climb scale smoothly within bounds
        let swim_spd = character_playback_speed(LogicalAnim::Swim, 4.3, 1.0, &manifest);
        assert!((swim_spd - (0.90 + 4.3 * 0.28)).abs() < 1e-5);
        let climb_spd = character_playback_speed(LogicalAnim::Climb, 2.025, 1.0, &manifest);
        assert!((climb_spd - 1.5).abs() < 1e-5);

        for speed in [0.0, crate::riding::IDLE_SPEED] {
            assert_eq!(
                character_playback_speed(LogicalAnim::Mount, speed, 1.0, &manifest),
                0.0
            );
        }
        assert_eq!(
            character_playback_speed(LogicalAnim::Mount, 3.85, 1.0, &manifest),
            1.0
        );

        // Non-locomotion animations remain 1.0x
        for anim in [
            LogicalAnim::Idle,
            LogicalAnim::Jump,
            LogicalAnim::Greet,
            LogicalAnim::GiftGive,
            LogicalAnim::Dance,
            LogicalAnim::Protect,
        ] {
            assert!((character_playback_speed(anim, 5.0, 1.0, &manifest) - 1.0).abs() < 1e-5);
        }
    }

    #[test]
    fn mount_playback_speed_calibrates_walk_and_gallop() {
        let manifest = MountManifest {
            schema_version: 1,
            id: "warhorse".into(),
            display_name: "Bay Warhorse".into(),
            display_name_zh: String::new(),
            model_path: "warhorse.glb".into(),
            scene_index: 0,
            scale: 1.0,
            yaw_offset_rad: 0.0,
            socket_saddle: "Socket_Saddle".into(),
            walk_stride_m: 1.9,
            gallop_stride_m: 5.2,
            animations: HashMap::new(),
        };

        let walk_spd = mount_playback_speed(MountAnim::Walk, 3.85, 1.1667, &manifest);
        assert!(
            (walk_spd - 2.364).abs() < 0.05,
            "expected ~2.36x mount walk speed, got {walk_spd}"
        );
        let gallop_spd = mount_playback_speed(MountAnim::Gallop, 12.6, 0.5833, &manifest);
        assert!(
            (gallop_spd - 1.413).abs() < 0.05,
            "expected ~1.41x mount gallop speed, got {gallop_spd}"
        );
        assert!(
            (mount_playback_speed(MountAnim::Walk, 0.01, 1.1667, &manifest) - 1.0).abs() < 1e-5
        );
        assert!((mount_playback_speed(MountAnim::Idle, 5.0, 1.0, &manifest) - 1.0).abs() < 1e-5);
        assert!((mount_playback_speed(MountAnim::Jump, 8.0, 1.0, &manifest) - 1.0).abs() < 1e-5);
    }

    #[test]
    fn mounted_idle_plants_the_horse_and_dismount_resumes_its_idle_clip() {
        let mut app = App::new();
        let mut graph = AnimationGraph::new();
        let idle = graph.add_clip(Handle::default(), 1.0, graph.root);
        let mut player = AnimationPlayer::default();
        let mut transitions = AnimationTransitions::new();
        transitions
            .play(&mut player, idle, Duration::ZERO)
            .repeat()
            .set_seek_time(2.6);
        let player_entity = app.world_mut().spawn((player, transitions)).id();
        let role = CharacterRole::Knight;
        let mut knight = MountRuntime::new(role, Handle::default(), Handle::default());
        knight.current_anim = Some(MountAnim::Idle);
        knight.player_entity = Some(player_entity);
        knight.anim_nodes.insert(MountAnim::Idle, idle);
        app.world_mut().spawn((
            MountActor { role },
            Transform::IDENTITY,
            Visibility::Inherited,
        ));
        app.insert_resource(Mounts {
            knight,
            princess: MountRuntime::new(
                CharacterRole::Princess,
                Handle::default(),
                Handle::default(),
            ),
        })
        .insert_resource(crate::View {
            mounted: true,
            aerial: false,
            ..default()
        })
        .add_systems(Update, sync_mount_actors);
        app.update();
        let player = app.world().get::<AnimationPlayer>(player_entity).unwrap();
        assert_eq!(player.animation(idle).unwrap().speed(), 0.0);
        assert_eq!(player.animation(idle).unwrap().seek_time(), 0.0);
        app.world_mut().resource_mut::<crate::View>().mounted = false;
        app.update();
        let player = app.world().get::<AnimationPlayer>(player_entity).unwrap();
        assert_eq!(player.animation(idle).unwrap().speed(), 1.0);
    }

    #[test]
    fn play_logical_anim_updates_speed_on_transition_and_each_frame() {
        let mut world = World::new();
        let mut clips = Assets::<AnimationClip>::default();
        let mut walk_clip = AnimationClip::default();
        walk_clip.set_duration(1.3333);
        let walk_handle = clips.add(walk_clip);
        let mut graph = AnimationGraph::new();
        let walk_node = graph.add_clip(walk_handle.clone(), 1.0, graph.root);

        let player_ent = world
            .spawn((AnimationPlayer::default(), AnimationTransitions::default()))
            .id();

        let mut rt =
            CharacterRuntime::new(CharacterRole::Knight, Handle::default(), Handle::default());
        rt.player_entity = Some(player_ent);
        rt.anim_nodes.insert(LogicalAnim::Walk, walk_node);
        rt.anim_clips.insert(LogicalAnim::Walk, walk_handle);

        // Before refresh, fallback duration applies; after refresh, clip asset duration is cached.
        assert!((rt.clip_duration_secs(LogicalAnim::Run) - 0.9167).abs() < 1e-4);
        rt.refresh_anim_durations(Some(&clips));
        assert!((rt.clip_duration_secs(LogicalAnim::Walk) - 1.3333).abs() < 1e-4);

        // Transition sets initial playback speed.
        let mut sys_state = bevy::ecs::system::SystemState::<
            Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
        >::new(&mut world);
        {
            let mut q = sys_state.get_mut(&mut world);
            play_logical_anim_with_speed(&mut rt, LogicalAnim::Walk, 0.1, 2.94, &mut q);
        }
        sys_state.apply(&mut world);
        assert_eq!(rt.current_anim, Some(LogicalAnim::Walk));
        let speed_after_transition = world
            .get::<AnimationPlayer>(player_ent)
            .expect("player")
            .animation(walk_node)
            .expect("active walk")
            .speed();
        assert!((speed_after_transition - 2.94).abs() < 1e-4);

        // Subsequent frame with same LogicalAnim updates playback speed dynamically.
        {
            let mut q = sys_state.get_mut(&mut world);
            play_logical_anim_with_speed(&mut rt, LogicalAnim::Walk, 0.1, 1.85, &mut q);
        }
        sys_state.apply(&mut world);
        let speed_after_update = world
            .get::<AnimationPlayer>(player_ent)
            .expect("player")
            .animation(walk_node)
            .expect("active walk")
            .speed();
        assert!((speed_after_update - 1.85).abs() < 1e-4);
    }
}
