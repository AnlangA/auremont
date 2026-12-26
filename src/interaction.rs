//! Knight <-> Princess dual-hero runtime, companion AI, and duo action interaction state machine.
//!
//! R4 compliance: contains zero hardcoded character `.glb` paths, mesh/material names,
//! or bone names. All animations and prop sockets are addressed through `LogicalAnim`
//! and `AttachSocket`.

use crate::{
    character::{
        attach_rose_prop, character_playback_speed, default_horse_pos_for,
        play_logical_anim_with_speed, AttachSocket, CharacterActor, CharacterCatalog,
        CharacterProp, Characters, LogicalAnim, Mounts,
    },
    motion::{point, Action, Lake, Motion, World as WalkWorld},
    surface::Surface,
    walk::Town,
    View, PLAN,
};
use auremont_proto::{CharacterRole, InteractionEndReason, InteractionKind, NetAction};
use bevy::prelude::*;
use std::f32::consts::{PI, TAU};

pub const WATER_LEVEL: f32 = crate::motion::WATER;
pub const LOCAL_INTERACT_MAX_DIST: f32 = 3.8;
pub const NET_INTERACT_MAX_DIST: f32 = 4.2;
pub const INTERACT_CANCEL_DIST: f32 = 5.0;
pub const INTERACT_MAX_HEIGHT_DIFF: f32 = 1.2;
pub const COMPANION_CATCHUP_DIST: f32 = 20.0;
pub const GIFT_TRANSFER_TIME_SECS: f32 = 1.15;
pub const PENDING_REQUEST_TTL_SECS: f32 = 4.0;
pub const APPROACH_MAX_SECS: f32 = 1.2;
pub const COOLDOWN_SECS: f32 = 0.4;
pub const SADDLE_SEAT_OFFSET_Y: f32 = 0.85;
pub const SADDLE_SEAT_OFFSET_Z: f32 = 0.02;

/// Single-player companion AI mode.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub enum CompanionMode {
    #[default]
    Follow,
    Stay,
}

impl CompanionMode {
    #[must_use]
    pub const fn toggle(self) -> Self {
        match self {
            Self::Follow => Self::Stay,
            Self::Stay => Self::Follow,
        }
    }
}

/// Phase of the Knight <-> Princess interaction state machine.
#[derive(Debug, Clone, Default, PartialEq)]
pub enum InteractionPhase {
    #[default]
    Idle,
    PendingRequest {
        seq: u32,
        initiator: CharacterRole,
        kind: InteractionKind,
        ttl: f32,
    },
    Approaching {
        seq: u32,
        initiator: CharacterRole,
        kind: InteractionKind,
        elapsed: f32,
    },
    Active {
        seq: u32,
        initiator: CharacterRole,
        target: CharacterRole,
        kind: InteractionKind,
        elapsed: f32,
        duration: f32,
        prop_transferred: bool,
    },
    Cooldown(f32),
}

/// Reasons why starting an interaction can be rejected.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum InteractionRejectReason {
    Busy,
    NotGrounded,
    Mounted,
    TooFar,
    HeightDifference,
}

/// Pose, locomotion, and owned mount state of one character actor in the world.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ActorControllerState {
    pub pos: Vec2,
    pub feet: f32,
    pub facing: f32,
    pub speed: f32,
    pub phase: f32,
    pub action: Action,
    pub mounted: bool,
    pub boat: Option<usize>,
    pub horse_pos: Vec2,
    pub horse_heading: f32,
}

impl ActorControllerState {
    #[must_use]
    pub fn at(pos: Vec2, facing: f32) -> Self {
        Self::at_for(CharacterRole::Knight, pos, facing)
    }

    #[must_use]
    pub fn at_for(role: CharacterRole, pos: Vec2, facing: f32) -> Self {
        Self {
            pos,
            feet: crate::ground(pos),
            facing,
            speed: 0.0,
            phase: 0.0,
            action: Action::Idle,
            mounted: false,
            boat: None,
            horse_pos: default_horse_pos_for(role),
            horse_heading: 0.0,
        }
    }

    #[must_use]
    pub const fn is_grounded(&self) -> bool {
        matches!(self.action, Action::Idle | Action::Walk | Action::Run)
            && !self.mounted
            && self.boat.is_none()
    }

    #[must_use]
    pub const fn to_net_action(&self) -> NetAction {
        if let Some(id) = self.boat {
            return NetAction::Row(id as u8);
        }
        if self.mounted {
            return NetAction::Mount;
        }
        match self.action {
            Action::Idle => NetAction::Idle,
            Action::Walk => NetAction::Walk,
            Action::Run => NetAction::Run,
            Action::Jump => NetAction::Jump,
            Action::Fall => NetAction::Fall,
            Action::Roll => NetAction::Roll,
            Action::Climb => NetAction::Climb,
            Action::Mantle => NetAction::Mantle,
            Action::Swim => NetAction::Swim,
        }
    }

    #[must_use]
    pub const fn from_net_action(action: NetAction) -> Action {
        match action {
            NetAction::Idle | NetAction::Mount | NetAction::Row(_) => Action::Idle,
            NetAction::Walk => Action::Walk,
            NetAction::Run => Action::Run,
            NetAction::Jump => Action::Jump,
            NetAction::Fall => Action::Fall,
            NetAction::Roll => Action::Roll,
            NetAction::Climb => Action::Climb,
            NetAction::Mantle => Action::Mantle,
            NetAction::Swim => Action::Swim,
        }
    }
}

/// Validates preconditions for initiating or accepting a duo interaction.
pub fn can_interact(
    a: &ActorControllerState,
    b: &ActorControllerState,
    max_dist: f32,
) -> Result<(), InteractionRejectReason> {
    if a.mounted || b.mounted {
        return Err(InteractionRejectReason::Mounted);
    }
    if !a.is_grounded() || !b.is_grounded() {
        return Err(InteractionRejectReason::NotGrounded);
    }
    if a.pos.distance(b.pos) > max_dist {
        return Err(InteractionRejectReason::TooFar);
    }
    if (a.feet - b.feet).abs() > INTERACT_MAX_HEIGHT_DIFF {
        return Err(InteractionRejectReason::HeightDifference);
    }
    Ok(())
}

/// Queued outbound interaction/role actions consumed by `network.rs` when online.
#[derive(Debug, Clone, PartialEq)]
pub enum OutboundInteractionCmd {
    Request { seq: u32, kind: InteractionKind },
    Accept { seq: u32 },
    Cancel { seq: u32 },
    RoleSwitch { target_role: CharacterRole },
}

/// Shared runtime state for dual-hero control, companion AI, and duo interactions.
#[derive(Resource, Debug, Clone)]
pub struct InteractionState {
    pub local_role: CharacterRole,
    pub companion_mode: CompanionMode,
    pub selected_kind: InteractionKind,
    pub phase: InteractionPhase,
    pub next_seq: u32,
    pub actors: [ActorControllerState; 2],
    pub status_toast: f32,
    pub status_message_zh: String,
    pub status_message_en: String,
    pub prop_entity: Option<Entity>,
    pub vfx_accum: f32,
    pub outbound_cmds: Vec<OutboundInteractionCmd>,
    pub online_mode: bool,
    pub gallery_override: bool,
    pub role_switch_camera_blend: f32,
}

impl Default for InteractionState {
    fn default() -> Self {
        let knight_start = Vec2::new(0.0, -48.0) * PLAN;
        let princess_start = knight_start + Vec2::new(2.2, 0.0);
        Self {
            local_role: CharacterRole::Knight,
            companion_mode: CompanionMode::Follow,
            selected_kind: InteractionKind::Greet,
            phase: InteractionPhase::Idle,
            next_seq: 1,
            actors: [
                ActorControllerState::at_for(CharacterRole::Knight, knight_start, 0.22),
                ActorControllerState::at_for(CharacterRole::Princess, princess_start, -0.35),
            ],
            status_toast: 0.0,
            status_message_zh: String::new(),
            status_message_en: String::new(),
            prop_entity: None,
            vfx_accum: 0.0,
            outbound_cmds: Vec::new(),
            online_mode: false,
            gallery_override: false,
            role_switch_camera_blend: 0.0,
        }
    }
}

impl InteractionState {
    #[must_use]
    pub const fn role_index(role: CharacterRole) -> usize {
        match role {
            CharacterRole::Knight => 0,
            CharacterRole::Princess => 1,
        }
    }

    #[must_use]
    pub fn actor(&self, role: CharacterRole) -> &ActorControllerState {
        &self.actors[Self::role_index(role)]
    }

    pub fn actor_mut(&mut self, role: CharacterRole) -> &mut ActorControllerState {
        &mut self.actors[Self::role_index(role)]
    }

    pub fn set_toast(&mut self, zh: impl Into<String>, en: impl Into<String>, secs: f32) {
        self.status_message_zh = zh.into();
        self.status_message_en = en.into();
        self.status_toast = secs;
    }

    #[must_use]
    pub fn localized_toast(&self, cn: bool) -> &str {
        if cn {
            &self.status_message_zh
        } else {
            &self.status_message_en
        }
    }

    /// Triggers or accepts an interaction in local or networked mode.
    pub fn trigger_or_accept(&mut self) -> Result<(), InteractionRejectReason> {
        let local = *self.actor(self.local_role);
        let partner_role = self.local_role.other();
        let partner = *self.actor(partner_role);

        match self.phase.clone() {
            InteractionPhase::Idle => {
                let limit = if self.online_mode {
                    NET_INTERACT_MAX_DIST
                } else {
                    LOCAL_INTERACT_MAX_DIST
                };
                can_interact(&local, &partner, limit)?;
                let seq = self.next_seq;
                self.next_seq = self.next_seq.wrapping_add(1).max(1);
                let kind = self.selected_kind;
                if self.online_mode {
                    self.phase = InteractionPhase::PendingRequest {
                        seq,
                        initiator: self.local_role,
                        kind,
                        ttl: PENDING_REQUEST_TTL_SECS,
                    };
                    self.outbound_cmds
                        .push(OutboundInteractionCmd::Request { seq, kind });
                    self.set_toast("已向同伴发出互动邀请", "Sent interaction request", 2.0);
                } else {
                    self.phase = InteractionPhase::Approaching {
                        seq,
                        initiator: self.local_role,
                        kind,
                        elapsed: 0.0,
                    };
                }
                Ok(())
            }
            InteractionPhase::PendingRequest {
                seq,
                initiator,
                kind: _,
                ttl: _,
            } if initiator != self.local_role => {
                can_interact(&local, &partner, NET_INTERACT_MAX_DIST)?;
                self.outbound_cmds
                    .push(OutboundInteractionCmd::Accept { seq });
                Ok(())
            }
            _ => Err(InteractionRejectReason::Busy),
        }
    }

    /// Resets offline solo state (both heroes and both parked horses) to Crown Bridge defaults.
    pub fn reset_offline(&mut self) {
        let knight_start = Vec2::new(0.0, -48.0) * PLAN;
        let princess_start = knight_start + Vec2::new(2.2, 0.0);
        self.local_role = CharacterRole::Knight;
        self.phase = InteractionPhase::Idle;
        self.actors = [
            ActorControllerState::at_for(CharacterRole::Knight, knight_start, 0.22),
            ActorControllerState::at_for(CharacterRole::Princess, princess_start, -0.35),
        ];
    }

    /// Switches controlled character in single-player or requests role swap online.
    pub fn switch_role(&mut self, view: &mut View, town: &Town) {
        if view.boats.active.is_some() || self.actors.iter().any(|actor| actor.boat.is_some()) {
            self.set_toast(
                "请先靠岸下船再切换角色",
                "Go ashore before switching roles",
                1.8,
            );
            return;
        }
        if self.online_mode {
            let target_role = self.local_role.other();
            self.outbound_cmds
                .push(OutboundInteractionCmd::RoleSwitch { target_role });
            self.set_toast("已请求切换角色", "Requested role switch", 1.8);
            return;
        }

        if !matches!(
            self.phase,
            InteractionPhase::Idle | InteractionPhase::Cooldown(_)
        ) {
            self.cancel_local(InteractionEndReason::Cancelled);
        }

        let old_role = self.local_role;
        let prev_horse_pos = if view.mounted {
            view.pos
        } else {
            view.horse_pos
        };
        let prev_horse_heading = if view.mounted {
            view.motion.facing
        } else {
            view.horse_heading
        };

        let mut dismounted_pos = view.pos;
        let mut dismounted_feet = view.motion.feet;
        let mut dismounted_action = view.motion.action;
        let mut dismounted_speed = view.motion.speed;

        if view.mounted {
            view.horse_pos = view.pos;
            view.horse_heading = view.motion.facing;
            view.mounted = false;

            let aim = Vec2::new(view.motion.facing.sin(), view.motion.facing.cos());
            for offset in [
                aim.perp() * 1.22,
                -aim.perp() * 1.22,
                -aim * 1.86,
                aim * 2.18,
            ] {
                let candidate = town.slide(view.pos, offset);
                if candidate.distance(view.pos + offset) < 0.06 {
                    dismounted_pos = candidate;
                    break;
                }
            }
            dismounted_feet = crate::ground(dismounted_pos);
            dismounted_action = Action::Idle;
            dismounted_speed = 0.0;
        }

        *self.actor_mut(old_role) = ActorControllerState {
            pos: dismounted_pos,
            feet: dismounted_feet,
            facing: view.motion.facing,
            speed: dismounted_speed,
            phase: view.motion.phase,
            action: dismounted_action,
            mounted: false,
            boat: None,
            horse_pos: prev_horse_pos,
            horse_heading: prev_horse_heading,
        };

        let new_role = old_role.other();
        self.local_role = new_role;
        let next = *self.actor(new_role);
        view.pos = next.pos;
        view.heading = next.facing;
        view.motion = crate::motion::Motion::at(next.pos, next.facing);
        view.motion.feet = next.feet;
        view.motion.action = next.action;
        view.horse_pos = next.horse_pos;
        view.horse_heading = next.horse_heading;
        view.mounted = false;
        view.aerial = false;
        view.auto_walk = false;
        self.role_switch_camera_blend = 1.0;

        match new_role {
            CharacterRole::Knight => self.set_toast("已切换控制：骑士", "Switched to Knight", 1.6),
            CharacterRole::Princess => {
                self.set_toast("已切换控制：公主", "Switched to Princess", 1.6)
            }
        }
    }

    /// Cancels any active/pending interaction cleanly.
    pub fn cancel_local(&mut self, reason: InteractionEndReason) {
        match &self.phase {
            InteractionPhase::PendingRequest { seq, .. } | InteractionPhase::Active { seq, .. } => {
                if self.online_mode {
                    self.outbound_cmds
                        .push(OutboundInteractionCmd::Cancel { seq: *seq });
                }
            }
            InteractionPhase::Approaching { .. } => {}
            InteractionPhase::Idle | InteractionPhase::Cooldown(_) => return,
        }
        self.phase = InteractionPhase::Idle;
        if reason != InteractionEndReason::Completed {
            self.set_toast("互动已取消", "Interaction cancelled", 1.5);
        }
    }
}

/// Pairwise spacing for an active duo interaction.
#[must_use]
pub const fn interaction_pair_spacing(kind: InteractionKind) -> f32 {
    match kind {
        InteractionKind::Dance => 1.35,
        InteractionKind::HighFive => 0.76,
        InteractionKind::Cheer => 1.55,
        InteractionKind::Greet | InteractionKind::Gift | InteractionKind::Protect => 1.45,
    }
}

#[must_use]
pub fn interaction_kind_label(kind: InteractionKind, cn: bool) -> &'static str {
    let (zh, en) = match kind {
        InteractionKind::Greet => ("问候", "Greet"),
        InteractionKind::Gift => ("赠礼", "Gift"),
        InteractionKind::Dance => ("共舞", "Dance"),
        InteractionKind::Protect => ("守护", "Protect"),
        InteractionKind::HighFive => ("击掌", "High five"),
        InteractionKind::Cheer => ("欢呼", "Cheer"),
    };
    if cn {
        zh
    } else {
        en
    }
}

/// Maps an active interaction + role to the desired `LogicalAnim`.
#[must_use]
pub fn interaction_logical_anim(
    kind: InteractionKind,
    role: CharacterRole,
    initiator: CharacterRole,
) -> LogicalAnim {
    match kind {
        InteractionKind::Greet => LogicalAnim::Greet,
        InteractionKind::Gift => {
            if role == initiator {
                LogicalAnim::GiftGive
            } else {
                LogicalAnim::GiftReceive
            }
        }
        InteractionKind::Dance => LogicalAnim::Dance,
        InteractionKind::Protect => LogicalAnim::Protect,
        InteractionKind::HighFive => LogicalAnim::HighFive,
        InteractionKind::Cheer => LogicalAnim::Cheer,
    }
}

#[derive(Component)]
pub struct InteractionParticle {
    velocity: Vec3,
    age: f32,
    lifetime: f32,
    base_scale: f32,
}

#[derive(Resource)]
pub(crate) struct InteractionVfxAssets {
    mesh: Handle<Mesh>,
    pink_mat: Handle<StandardMaterial>,
    gold_mat: Handle<StandardMaterial>,
    chime_wav: Option<Handle<AudioSource>>,
}

/// Plugin managing dual-hero synchronization, companion AI, interactions, and VFX.
pub struct InteractionPlugin;

impl Plugin for InteractionPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<InteractionState>()
            .add_systems(Startup, setup_vfx_assets)
            .add_systems(
                Update,
                (
                    handle_interaction_inputs,
                    update_companion_ai,
                    step_interaction_state_machine,
                    sync_character_actors,
                    update_interaction_particles,
                )
                    .chain()
                    .after(crate::animate),
            );
    }
}

fn build_chime_wav() -> Vec<u8> {
    let sample_rate: u32 = 22050;
    let duration_secs = 0.55f32;
    let count = (sample_rate as f32 * duration_secs) as usize;
    let data_bytes = (count * 2) as u32;
    let mut wav = Vec::with_capacity(44 + data_bytes as usize);
    wav.extend_from_slice(b"RIFF");
    wav.extend_from_slice(&(36 + data_bytes).to_le_bytes());
    wav.extend_from_slice(b"WAVEfmt ");
    wav.extend_from_slice(&16u32.to_le_bytes());
    wav.extend_from_slice(&1u16.to_le_bytes());
    wav.extend_from_slice(&1u16.to_le_bytes());
    wav.extend_from_slice(&sample_rate.to_le_bytes());
    wav.extend_from_slice(&(sample_rate * 2).to_le_bytes());
    wav.extend_from_slice(&2u16.to_le_bytes());
    wav.extend_from_slice(&16u16.to_le_bytes());
    wav.extend_from_slice(b"data");
    wav.extend_from_slice(&data_bytes.to_le_bytes());
    for i in 0..count {
        let t = i as f32 / sample_rate as f32;
        let env = (1.0 - t / duration_secs).powi(2) * (t * 60.0).min(1.0);
        let s = (t * TAU * 587.33).sin() * 0.55
            + (t * TAU * 880.0).sin() * 0.35
            + (t * TAU * 1174.66).sin() * 0.2;
        let pcm = (s * env * 9000.0).clamp(-32760.0, 32760.0) as i16;
        wav.extend_from_slice(&pcm.to_le_bytes());
    }
    wav
}

fn setup_vfx_assets(
    mut commands: Commands,
    meshes: Option<ResMut<Assets<Mesh>>>,
    materials: Option<ResMut<Assets<StandardMaterial>>>,
    audio_sources: Option<ResMut<Assets<AudioSource>>>,
) {
    let (Some(mut meshes), Some(mut materials)) = (meshes, materials) else {
        return;
    };
    let mesh = meshes.add(Sphere::new(0.022).mesh().ico(1).unwrap());
    let pink_mat = materials.add(StandardMaterial {
        base_color: Color::srgb(1.0, 0.58, 0.76),
        emissive: LinearRgba::new(2.2, 0.65, 1.1, 1.0),
        unlit: true,
        ..default()
    });
    let gold_mat = materials.add(StandardMaterial {
        base_color: Color::srgb(1.0, 0.86, 0.45),
        emissive: LinearRgba::new(2.4, 1.75, 0.55, 1.0),
        unlit: true,
        ..default()
    });
    let chime_wav = audio_sources.map(|mut src| {
        src.add(AudioSource {
            bytes: build_chime_wav().into(),
        })
    });
    commands.insert_resource(InteractionVfxAssets {
        mesh,
        pink_mat,
        gold_mat,
        chime_wav,
    });
}

fn handle_interaction_inputs(
    keys: Res<ButtonInput<KeyCode>>,
    mut view: ResMut<View>,
    town: Res<Town>,
    mut state: ResMut<InteractionState>,
    atlas: Option<Res<crate::atlas::Atlas>>,
    gallery: Option<Res<crate::gallery::Tour>>,
    char_gallery: Option<Res<crate::gallery::CharacterTour>>,
    filming: Option<Res<crate::reel::Reel>>,
) {
    if gallery.is_some()
        || char_gallery.is_some()
        || filming.is_some()
        || state.gallery_override
        || !view.ready
        || atlas.as_ref().is_some_and(|a| a.open)
    {
        return;
    }

    // Mirror local View into the active role's ActorControllerState every frame.
    let local_role = state.local_role;
    let (horse_pos, horse_heading) = if view.mounted {
        (view.pos, view.motion.facing)
    } else {
        (view.horse_pos, view.horse_heading)
    };
    *state.actor_mut(local_role) = ActorControllerState {
        pos: view.pos,
        feet: view.motion.feet,
        facing: view.motion.facing,
        speed: view.motion.speed,
        phase: view.motion.phase,
        action: view.motion.action,
        mounted: view.mounted,
        boat: view.boats.active,
        horse_pos,
        horse_heading,
    };

    if keys.just_pressed(KeyCode::KeyZ) {
        state.switch_role(&mut view, &town);
    }

    if keys.just_pressed(KeyCode::KeyY) && !state.online_mode {
        state.companion_mode = state.companion_mode.toggle();
        match state.companion_mode {
            CompanionMode::Follow => state.set_toast("同伴模式：跟随", "Companion: Follow", 1.6),
            CompanionMode::Stay => state.set_toast("同伴模式：原地待命", "Companion: Stay", 1.6),
        }
    }

    if keys.just_pressed(KeyCode::KeyU) {
        state.selected_kind = state.selected_kind.next();
        let zh = interaction_kind_label(state.selected_kind, true);
        let en = interaction_kind_label(state.selected_kind, false);
        state.set_toast(
            format!("已选择{zh} · 按 I 互动"),
            format!("{en} · Press I to interact"),
            1.6,
        );
    }

    if keys.just_pressed(KeyCode::KeyI) {
        if let Err(err) = state.trigger_or_accept() {
            match err {
                InteractionRejectReason::TooFar => state.set_toast(
                    "距离太远，请靠近至 3.8 米内",
                    "Too far apart (move within 3.8 m)",
                    1.8,
                ),
                InteractionRejectReason::Mounted => {
                    state.set_toast("请先下马再进行双人互动", "Dismount before interacting", 1.8)
                }
                InteractionRejectReason::NotGrounded => state.set_toast(
                    "需双脚落地站稳后才能互动",
                    "Both characters must be grounded",
                    1.8,
                ),
                InteractionRejectReason::HeightDifference => {
                    state.set_toast("两人高度落差过大", "Height difference too large", 1.8)
                }
                InteractionRejectReason::Busy => {}
            }
        } else {
            view.auto_walk = false;
        }
    }
}

/// Use the player's stair and floor collision path. A companion pauses at an
/// unsupported edge instead of falling out of an interaction or through a deck.
fn companion_step(actor: &mut ActorControllerState, delta: Vec2, world: &WalkWorld) {
    let mut pos = actor.pos;
    let mut motion = Motion::at(pos, actor.facing);
    motion.feet = actor.feet;
    motion.walk(&mut pos, delta, 1.0, world);
    if motion.action != Action::Fall {
        actor.pos = pos;
        actor.feet = motion.feet;
    }
}

/// Advances companion movement along the same surfaces as the local player.
pub fn step_companion_follow(
    companion: &mut ActorControllerState,
    player: &ActorControllerState,
    town: &Town,
    surface: &Surface,
    lake: &Lake,
    dt: f32,
) {
    if dt <= 0.0 {
        return;
    }
    let dir = Vec2::new(player.facing.sin(), player.facing.cos()).normalize_or_zero();
    let dir = if dir.length_squared() < 0.01 {
        Vec2::Y
    } else {
        dir
    };

    if player.boat.is_some() || player.action == Action::Swim {
        companion.speed = 0.0;
        if companion.action != Action::Swim {
            companion.action = Action::Idle;
        }
        return;
    }
    let world = WalkWorld {
        town,
        surface,
        lake,
    };
    let dist_to_player = companion.pos.distance(player.pos);
    // The follow slot may be directly below a landing. Once both heroes
    // leave the stairs, recover on the player's floor with a supported step.
    let single_file = town.stair_height(player.pos, player.feet).is_some()
        || town.stair_height(companion.pos, companion.feet).is_some();
    let separate_floors =
        !single_file && (companion.feet - player.feet).abs() > INTERACT_MAX_HEIGHT_DIFF;
    if (dist_to_player > COMPANION_CATCHUP_DIST || separate_floors)
        && (player.is_grounded() || player.mounted)
    {
        for offset in [-dir * 2., dir.perp(), -dir.perp(), dir, -dir * 0.8] {
            let mut probe = *companion;
            probe.pos = player.pos;
            probe.feet = player.feet;
            probe.facing = player.facing;
            probe.speed = 0.;
            probe.action = Action::Idle;
            companion_step(&mut probe, offset, &world);
            if probe.pos.distance(player.pos) > 0.6 && (probe.feet - player.feet).abs() < 0.4 {
                *companion = probe;
                break;
            }
        }
        return;
    }

    let (slot, stopping_distance) = if single_file {
        (player.pos, 0.8)
    } else {
        (player.pos - dir * 1.9 + dir.perp() * 0.85, 1.35)
    };
    let to_slot = slot - companion.pos;
    let dist_to_slot = to_slot.length();

    if dist_to_slot > stopping_distance {
        let move_dir = to_slot / dist_to_slot;
        let run = dist_to_player > 5.0;
        let move_speed = if run { 5.95 } else { 1.85 };
        let prev = companion.pos;
        let step = move_dir * (move_speed * dt).min(dist_to_slot);
        companion_step(companion, step, &world);
        let moved = companion.pos.distance(prev);
        companion.speed = moved / dt;
        let target_yaw = move_dir.x.atan2(move_dir.y);
        let diff = (target_yaw - companion.facing)
            .sin()
            .atan2((target_yaw - companion.facing).cos());
        companion.facing += diff * (1.0 - (-dt * 10.0).exp());

        if companion.speed > 4.2 {
            companion.action = Action::Run;
        } else if companion.speed > 0.15 {
            companion.action = Action::Walk;
        } else {
            companion.action = Action::Idle;
        }
        let stride_m = match companion.action {
            Action::Run => 2.28,
            _ => 1.28,
        };
        companion.phase = (companion.phase + dt * (companion.speed / stride_m).max(0.25)).fract();
    } else {
        companion.speed = 0.0;
        companion.action = Action::Idle;
        if dist_to_player < 3.5 {
            let look = (player.pos - companion.pos).normalize_or_zero();
            if look.length_squared() > 0.01 {
                let target_yaw = look.x.atan2(look.y);
                let diff = (target_yaw - companion.facing)
                    .sin()
                    .atan2((target_yaw - companion.facing).cos());
                companion.facing += diff * (1.0 - (-dt * 5.0).exp());
            }
        }
    }
}

fn update_companion_ai(
    time: Res<Time>,
    view: Res<View>,
    town: Res<Town>,
    surface: Res<Surface>,
    lake: Res<Lake>,
    mut state: ResMut<InteractionState>,
) {
    if state.online_mode || state.gallery_override || !view.ready {
        return;
    }
    if !matches!(
        state.phase,
        InteractionPhase::Idle | InteractionPhase::Cooldown(_)
    ) {
        return;
    }
    let comp_role = state.local_role.other();
    // Returning to solo play also releases a previously networked rower.
    state.actor_mut(comp_role).boat = None;
    if state.companion_mode == CompanionMode::Stay {
        let comp = state.actor_mut(comp_role);
        comp.speed = 0.0;
        if comp.action != Action::Swim {
            comp.action = Action::Idle;
        }
        return;
    }

    let dt = time.delta_secs().clamp(0.0, 0.068);
    let player_state = *state.actor(state.local_role);
    step_companion_follow(
        state.actor_mut(comp_role),
        &player_state,
        &town,
        &surface,
        &lake,
        dt,
    );
}

pub(crate) fn step_interaction_state_machine(
    mut commands: Commands,
    time: Res<Time>,
    catalog: Option<Res<CharacterCatalog>>,
    characters: Option<Res<Characters>>,
    vfx_assets: Option<Res<InteractionVfxAssets>>,
    mix: Option<Res<crate::audio::Mix>>,
    town: Res<Town>,
    surface: Res<Surface>,
    lake: Res<Lake>,
    mut state: ResMut<InteractionState>,
) {
    let dt = time.delta_secs().clamp(0.0, 0.068);
    state.status_toast = (state.status_toast - dt).max(0.0);
    state.role_switch_camera_blend = (state.role_switch_camera_blend - dt * 2.5).max(0.0);

    let knight = *state.actor(CharacterRole::Knight);
    let princess = *state.actor(CharacterRole::Princess);
    let sep = knight.pos.distance(princess.pos);

    let mut clear_prop = false;
    let mut spawn_prop_for: Option<CharacterRole> = None;
    let mut spawn_vfx_burst: Option<(Vec3, InteractionKind)> = None;
    let mut play_chime = false;

    let phase = state.phase.clone();
    match phase {
        InteractionPhase::Idle => {
            if state.prop_entity.is_some() {
                clear_prop = true;
            }
        }
        InteractionPhase::Cooldown(rem) => {
            if state.prop_entity.is_some() {
                clear_prop = true;
            }
            if rem <= dt {
                state.phase = InteractionPhase::Idle;
            } else {
                state.phase = InteractionPhase::Cooldown(rem - dt);
            }
        }
        InteractionPhase::PendingRequest {
            seq,
            initiator,
            kind,
            ttl,
        } => {
            let local = *state.actor(state.local_role);
            if sep > INTERACT_CANCEL_DIST || !local.is_grounded() {
                state.cancel_local(InteractionEndReason::Cancelled);
            } else if ttl <= dt {
                state.phase = InteractionPhase::Idle;
                state.set_toast("互动请求已超时", "Interaction request timed out", 1.6);
            } else {
                state.phase = InteractionPhase::PendingRequest {
                    seq,
                    initiator,
                    kind,
                    ttl: ttl - dt,
                };
            }
        }
        InteractionPhase::Approaching {
            seq,
            initiator,
            kind,
            elapsed,
        } => {
            let target_role = initiator.other();
            let init_state = *state.actor(initiator);
            let mut targ_state = *state.actor(target_role);
            if can_interact(&init_state, &targ_state, INTERACT_CANCEL_DIST).is_err() {
                state.phase = InteractionPhase::Idle;
                clear_prop = true;
            } else {
                let desired_dist = interaction_pair_spacing(kind);
                let dir_from_init = (targ_state.pos - init_state.pos).normalize_or_zero();
                let dir_from_init = if dir_from_init.length_squared() < 0.01 {
                    Vec2::X
                } else {
                    dir_from_init
                };
                let target_pos = init_state.pos + dir_from_init * desired_dist;
                let to_target = target_pos - targ_state.pos;
                let dist = to_target.length();
                let contact = kind == InteractionKind::HighFive;
                let tolerance = if contact { 0.005 } else { 0.12 };
                if dist > tolerance && elapsed < APPROACH_MAX_SECS {
                    let speed = if contact { 3.0 } else { 2.0 };
                    let step = to_target.normalize_or_zero() * (speed * dt).min(dist);
                    companion_step(
                        &mut targ_state,
                        step,
                        &WalkWorld {
                            town: &town,
                            surface: &surface,
                            lake: &lake,
                        },
                    );
                    targ_state.action = Action::Walk;
                    targ_state.speed = speed;
                    let face_init = (init_state.pos - targ_state.pos).normalize_or_zero();
                    if face_init.length_squared() > 0.01 {
                        targ_state.facing = face_init.x.atan2(face_init.y);
                    }
                    *state.actor_mut(target_role) = targ_state;
                    state.phase = InteractionPhase::Approaching {
                        seq,
                        initiator,
                        kind,
                        elapsed: elapsed + dt,
                    };
                } else if contact
                    && ((sep - desired_dist).abs() > 0.025
                        || (init_state.feet - targ_state.feet).abs() > 0.08)
                {
                    state.phase = InteractionPhase::Idle;
                    state.set_toast("请在平坦空地上击掌", "High five on level, open ground", 1.8);
                } else {
                    // Align facing before activating.
                    let face_targ = (targ_state.pos - init_state.pos).normalize_or_zero();
                    if face_targ.length_squared() > 0.01 {
                        state.actor_mut(initiator).facing = face_targ.x.atan2(face_targ.y);
                        state.actor_mut(target_role).facing = (-face_targ).x.atan2((-face_targ).y);
                    }
                    state.actor_mut(target_role).action = Action::Idle;
                    state.actor_mut(target_role).speed = 0.0;
                    state.phase = InteractionPhase::Active {
                        seq,
                        initiator,
                        target: target_role,
                        kind,
                        elapsed: 0.0,
                        duration: kind.duration_secs(),
                        prop_transferred: false,
                    };
                    if kind == InteractionKind::Gift {
                        spawn_prop_for = Some(initiator);
                    }
                    if !contact {
                        let mid = (init_state.pos + targ_state.pos) * 0.5;
                        let mid_y = (init_state.feet + targ_state.feet) * 0.5 + 1.15;
                        spawn_vfx_burst = Some((Vec3::new(mid.x, mid_y, -mid.y), kind));
                        play_chime = true;
                    }
                }
            }
        }
        InteractionPhase::Active {
            seq,
            initiator,
            target,
            kind,
            elapsed,
            duration,
            mut prop_transferred,
        } => {
            let a = *state.actor(initiator);
            let b = *state.actor(target);
            let missed_contact = kind == InteractionKind::HighFive
                && ((sep - interaction_pair_spacing(kind)).abs() > 0.1
                    || (a.feet - b.feet).abs() > 0.08);
            if !state.gallery_override
                && (can_interact(&a, &b, INTERACT_CANCEL_DIST).is_err() || missed_contact)
            {
                state.cancel_local(InteractionEndReason::OutOfRange);
                clear_prop = true;
            } else {
                // Keep pair gently facing each other during interaction.
                let delta = b.pos - a.pos;
                if delta.length_squared() > 0.001 {
                    let dir = delta.normalize();
                    state.actor_mut(initiator).facing = dir.x.atan2(dir.y);
                    state.actor_mut(target).facing = (-dir).x.atan2((-dir).y);
                }

                if kind == InteractionKind::Gift && state.prop_entity.is_none() && !prop_transferred
                {
                    spawn_prop_for = Some(initiator);
                }

                let next_elapsed = elapsed + dt;
                if kind == InteractionKind::Gift
                    && !prop_transferred
                    && next_elapsed >= GIFT_TRANSFER_TIME_SECS
                {
                    prop_transferred = true;
                    clear_prop = true;
                    spawn_prop_for = Some(target);
                    let mid = (a.pos + b.pos) * 0.5;
                    let mid_y = (a.feet + b.feet) * 0.5 + 1.2;
                    spawn_vfx_burst = Some((Vec3::new(mid.x, mid_y, -mid.y), kind));
                }

                state.vfx_accum += dt;
                if kind == InteractionKind::HighFive {
                    // The knight raises the right palm, the princess the left.
                    let contact_time = duration * 0.5;
                    if elapsed < contact_time && next_elapsed >= contact_time {
                        let dir = (princess.pos - knight.pos).normalize_or_zero();
                        let palms = (a.pos + b.pos) * 0.5 - dir.perp() * 0.16;
                        spawn_vfx_burst =
                            Some((point(palms, (a.feet + b.feet) * 0.5 + 1.48), kind));
                        play_chime = true;
                    }
                } else if state.vfx_accum >= 0.35 {
                    state.vfx_accum = 0.0;
                    let mid = (a.pos + b.pos) * 0.5;
                    let mid_y = (a.feet + b.feet) * 0.5 + 1.15;
                    spawn_vfx_burst = Some((Vec3::new(mid.x, mid_y, -mid.y), kind));
                }

                if !state.gallery_override && next_elapsed >= duration {
                    clear_prop = true;
                    state.phase = InteractionPhase::Cooldown(COOLDOWN_SECS);
                } else {
                    state.phase = InteractionPhase::Active {
                        seq,
                        initiator,
                        target,
                        kind,
                        elapsed: next_elapsed,
                        duration,
                        prop_transferred,
                    };
                }
            }
        }
    }

    if clear_prop {
        if let Some(old) = state.prop_entity.take() {
            commands.entity(old).despawn_recursive();
        }
    }

    if let (Some(holder), Some(catalog), Some(chars)) =
        (spawn_prop_for, catalog.as_ref(), characters.as_ref())
    {
        if let Some(ent) = attach_rose_prop(
            &mut commands,
            catalog,
            chars,
            holder,
            AttachSocket::RightHand,
        ) {
            state.prop_entity = Some(ent);
        }
    }

    if let (Some((center, kind)), Some(assets)) = (spawn_vfx_burst, vfx_assets.as_ref()) {
        let count = match kind {
            InteractionKind::Dance | InteractionKind::Gift | InteractionKind::Cheer => 10,
            InteractionKind::HighFive => 12,
            InteractionKind::Greet | InteractionKind::Protect => 8,
        };
        for i in 0..count {
            let angle = (i as f32 / count as f32) * TAU + state.vfx_accum * 2.1;
            let radius = if kind == InteractionKind::HighFive {
                0.055
            } else {
                0.32 + (i % 3) as f32 * 0.14
            };
            let pos = center
                + Vec3::new(
                    angle.cos() * radius,
                    0.1 * (i % 2) as f32,
                    angle.sin() * radius,
                );
            let mat = match kind {
                InteractionKind::Gift | InteractionKind::Dance => {
                    if i % 2 == 0 {
                        assets.pink_mat.clone()
                    } else {
                        assets.gold_mat.clone()
                    }
                }
                InteractionKind::Greet => assets.pink_mat.clone(),
                InteractionKind::Protect | InteractionKind::HighFive | InteractionKind::Cheer => {
                    assets.gold_mat.clone()
                }
            };
            commands.spawn((
                InteractionParticle {
                    velocity: Vec3::new(
                        angle.cos() * 0.35,
                        0.65 + (i % 3) as f32 * 0.18,
                        angle.sin() * 0.35,
                    ),
                    age: 0.0,
                    lifetime: 0.95,
                    base_scale: 0.7 + (i % 3) as f32 * 0.25,
                },
                Mesh3d(assets.mesh.clone()),
                MeshMaterial3d(mat),
                Transform::from_translation(pos).with_scale(Vec3::splat(0.7)),
            ));
        }
    }

    if play_chime {
        if let (Some(assets), Some(mix)) = (vfx_assets.as_ref(), mix.as_ref()) {
            if !mix.muted && mix.volume > 0.0 {
                if let Some(wav) = &assets.chime_wav {
                    commands.spawn((
                        AudioPlayer::new(wav.clone()),
                        PlaybackSettings::DESPAWN
                            .with_volume(bevy::audio::Volume::new(0.45 * mix.volume)),
                    ));
                }
            }
        }
    }
}

fn sync_character_actors(
    view: Res<View>,
    state: Res<InteractionState>,
    catalog: Option<Res<CharacterCatalog>>,
    clips: Option<Res<Assets<AnimationClip>>>,
    characters: Option<ResMut<Characters>>,
    mounts: Option<Res<Mounts>>,
    legacy_ranger: Option<Res<crate::ranger::LegacyRangerMode>>,
    mut actors_q: Query<(&CharacterActor, &mut Transform, &mut Visibility)>,
    mut players_q: Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
    gtr_q: Query<&GlobalTransform>,
    camera_q: Query<&Transform, (With<Camera3d>, Without<CharacterActor>)>,
    props_q: Query<Entity, With<CharacterProp>>,
    mut commands: Commands,
) {
    let Some(mut characters) = characters else {
        return;
    };
    let suppress_all = legacy_ranger.as_ref().is_some_and(|m| m.enabled);

    for (actor_tag, mut transform, mut vis) in &mut actors_q {
        if suppress_all {
            *vis = Visibility::Hidden;
            continue;
        }
        let role = actor_tag.role;
        let actor_state = state.actor(role);
        let is_local = role == state.local_role;

        let base_tr = Transform::from_xyz(actor_state.pos.x, actor_state.feet, -actor_state.pos.y)
            .with_rotation(Quat::from_rotation_y(-actor_state.facing));
        if actor_state.boat.is_some() {
            *transform = catalog.as_deref().map_or(base_tr, |cat| {
                crate::rowing::seated(actor_state, &cat.get(role).manifest)
            });
        } else if actor_state.mounted {
            let airborne = matches!(actor_state.action, Action::Jump | Action::Fall);
            let horse_tr = crate::horse::body(
                actor_state.speed,
                actor_state.phase,
                if is_local { view.motion.vertical } else { 0.0 },
                airborne,
            );
            let horse_world = base_tr.mul_transform(horse_tr);
            let (offset_y, offset_z) = catalog.as_deref().map_or((0.0, 0.0), |cat| {
                let m = &cat.get(role).manifest;
                (m.mount_seat_offset_y, m.mount_seat_offset_z)
            });
            let local_seat = mounts
                .as_deref()
                .map(|m| m.get(role))
                .filter(|r| r.loaded)
                .and_then(|rt| Some((rt.root_entity?, rt.saddle_socket?)))
                .and_then(|(root_ent, sock_ent)| {
                    let root_gtr = gtr_q.get(root_ent).ok()?;
                    let sock_gtr = gtr_q.get(sock_ent).ok()?;
                    let sock_in_mount = root_gtr
                        .affine()
                        .inverse()
                        .transform_point3(sock_gtr.translation());
                    Some(sock_in_mount + Vec3::new(0.0, offset_y, offset_z))
                })
                .unwrap_or_else(|| {
                    Vec3::new(
                        0.0,
                        SADDLE_SEAT_OFFSET_Y + offset_y,
                        SADDLE_SEAT_OFFSET_Z + offset_z,
                    )
                });
            let seat_world_pos = horse_world.transform_point(local_seat);
            *transform =
                Transform::from_translation(seat_world_pos).with_rotation(horse_world.rotation);
        } else {
            *transform = base_tr;
        }

        let body_pos = transform.translation;
        let cam_embedded = is_local
            && camera_q.iter().any(|cam| {
                let d = cam.translation - body_pos;
                d.xz().length_squared() < 0.36 * 0.36 && (-0.2..1.85).contains(&d.y)
            });

        let visible = if is_local {
            !view.aerial && view.third && !cam_embedded
        } else {
            !view.aerial
        };
        *vis = if visible {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };

        let rt = characters.get_mut(role);
        rt.refresh_anim_durations(clips.as_deref());
        if actor_state.boat.is_some() {
            crate::rowing::sync_stroke(rt, actor_state.phase, &mut players_q);
            continue;
        }
        let (target_anim, anim_speed_mps) = match &state.phase {
            InteractionPhase::Active {
                initiator, kind, ..
            } if !actor_state.mounted => (interaction_logical_anim(*kind, role, *initiator), 0.0),
            _ => (
                LogicalAnim::from_action(actor_state.action, actor_state.mounted),
                actor_state.speed,
            ),
        };
        let clip_dur = rt.clip_duration_secs(target_anim);
        let playback_speed = catalog.as_deref().map_or(1.0, |cat| {
            character_playback_speed(
                target_anim,
                anim_speed_mps,
                clip_dur,
                &cat.get(role).manifest,
            )
        });
        play_logical_anim_with_speed(rt, target_anim, 0.16, playback_speed, &mut players_q);
    }

    if !matches!(state.phase, InteractionPhase::Active { .. }) {
        for prop_ent in &props_q {
            commands.entity(prop_ent).despawn_recursive();
        }
    }
}

fn update_interaction_particles(
    mut commands: Commands,
    time: Res<Time>,
    mut particles: Query<(Entity, &mut InteractionParticle, &mut Transform)>,
) {
    let dt = time.delta_secs();
    for (entity, mut p, mut tr) in &mut particles {
        p.age += dt;
        if p.age >= p.lifetime {
            commands.entity(entity).despawn_recursive();
            continue;
        }
        tr.translation += p.velocity * dt;
        p.velocity.y -= 0.45 * dt;
        let t = p.age / p.lifetime;
        let s = p.base_scale * (1.0 - t).max(0.05) * (0.65 + 0.35 * (t * PI).sin());
        tr.scale = Vec3::splat(s);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::character::princess_default_horse_pos;

    #[test]
    fn interaction_preconditions_check_grounded_mounted_distance_and_height() {
        let k = ActorControllerState::at(Vec2::new(0.0, -60.0), 0.0);
        let p = ActorControllerState::at(Vec2::new(2.2, -60.0), 0.0);
        assert_eq!(can_interact(&k, &p, LOCAL_INTERACT_MAX_DIST), Ok(()));

        let mut far = p;
        far.pos.x = 4.5;
        assert_eq!(
            can_interact(&k, &far, LOCAL_INTERACT_MAX_DIST),
            Err(InteractionRejectReason::TooFar)
        );

        let mut jumping = p;
        jumping.action = Action::Jump;
        assert_eq!(
            can_interact(&k, &jumping, LOCAL_INTERACT_MAX_DIST),
            Err(InteractionRejectReason::NotGrounded)
        );

        let mut mounted = k;
        mounted.mounted = true;
        assert_eq!(
            can_interact(&mounted, &p, LOCAL_INTERACT_MAX_DIST),
            Err(InteractionRejectReason::Mounted)
        );

        let mut high = p;
        high.feet += 2.0;
        assert_eq!(
            can_interact(&k, &high, LOCAL_INTERACT_MAX_DIST),
            Err(InteractionRejectReason::HeightDifference)
        );
    }

    #[test]
    fn gift_interaction_transfers_prop_after_threshold_and_cancels_on_distance() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(
                std::time::Duration::from_secs_f32(1.0 / 30.0),
            ))
            .insert_resource(Town::new(r#"{"blocks":[],"doors":[]}"#))
            .init_resource::<Surface>()
            .insert_resource(Lake(vec![0; 5120 * 5120 / 8]))
            .init_resource::<InteractionState>()
            .add_systems(Update, step_interaction_state_machine);

        {
            let mut st = app.world_mut().resource_mut::<InteractionState>();
            st.selected_kind = InteractionKind::Gift;
            st.trigger_or_accept().expect("triggers gift");
            assert!(matches!(st.phase, InteractionPhase::Approaching { .. }));
        }

        // Advance through approach into Active.
        for _ in 0..80 {
            app.update();
            if matches!(
                app.world().resource::<InteractionState>().phase,
                InteractionPhase::Active { .. }
            ) {
                break;
            }
        }
        assert!(matches!(
            app.world().resource::<InteractionState>().phase,
            InteractionPhase::Active {
                prop_transferred: false,
                ..
            }
        ));

        // Advance past 1.15s transfer mark.
        for _ in 0..40 {
            app.update();
        }
        match app.world().resource::<InteractionState>().phase {
            InteractionPhase::Active {
                prop_transferred, ..
            } => assert!(prop_transferred, "gift prop should transfer after 1.15s"),
            ref other => panic!("expected Active with prop_transferred, got {other:?}"),
        }

        // Moving > 5.0m apart cancels cleanly back to Idle.
        app.world_mut()
            .resource_mut::<InteractionState>()
            .actor_mut(CharacterRole::Princess)
            .pos
            .x += 12.0;
        app.update();
        assert!(matches!(
            app.world().resource::<InteractionState>().phase,
            InteractionPhase::Idle
        ));
    }

    #[test]
    fn companion_follows_and_catches_up_over_20m() {
        let town = Town::new(r#"{"blocks":[],"doors":[]}"#);
        let surface = Surface::default();
        let lake = Lake(vec![0; 5120 * 5120 / 8]);

        let player = ActorControllerState::at(Vec2::new(0.0, -60.0), 0.0);
        let mut companion = ActorControllerState::at(Vec2::new(0.0, -66.0), 0.0);

        for _ in 0..30 {
            step_companion_follow(&mut companion, &player, &town, &surface, &lake, 1.0 / 30.0);
        }
        assert!(
            companion.pos.distance(player.pos) < 5.0,
            "companion should walk closer to player"
        );

        // Teleport player > 20m away and verify clean catch-up.
        let far_player = ActorControllerState::at(Vec2::new(0.0, 20.0), 0.0);
        step_companion_follow(
            &mut companion,
            &far_player,
            &town,
            &surface,
            &lake,
            1.0 / 30.0,
        );
        assert!(
            companion.pos.distance(far_player.pos) <= 2.5,
            "companion should catch up when separation > 20m"
        );
    }

    #[test]
    fn companion_keeps_the_storey_when_following_and_switching_roles() {
        let town = Town::new(r#"{"blocks":[],"doors":[],"stairs":[[0,0,3,0,1.5,4,2]]}"#);
        let surface = Surface::default();
        let lake = Lake(vec![0; 5120 * 5120 / 8]);
        let mut state = InteractionState::default();
        let mut player = ActorControllerState::at(Vec2::new(0., 3.), 0.);
        player.feet = 4.5;
        let companion = state.actor_mut(CharacterRole::Princess);
        companion.pos = Vec2::new(0., 0.5);
        companion.feet = 3.25;
        for _ in 0..60 {
            step_companion_follow(companion, &player, &town, &surface, &lake, 1. / 30.);
        }
        assert!(companion.feet > 4.);
        let mut view = View {
            pos: player.pos,
            motion: Motion::at(player.pos, player.facing),
            ..default()
        };
        view.motion.feet = player.feet;
        let feet = companion.feet;
        state.switch_role(&mut view, &town);
        assert_eq!(view.motion.feet, feet);
        assert_eq!(state.actor(CharacterRole::Knight).feet, player.feet);
    }

    #[test]
    fn interaction_kind_cycles_and_maps_logical_anims() {
        let mut kind = InteractionKind::Greet;
        kind = kind.next();
        assert_eq!(kind, InteractionKind::Gift);
        assert_eq!(
            interaction_logical_anim(kind, CharacterRole::Knight, CharacterRole::Knight),
            LogicalAnim::GiftGive
        );
        assert_eq!(
            interaction_logical_anim(kind, CharacterRole::Princess, CharacterRole::Knight),
            LogicalAnim::GiftReceive
        );
        kind = kind.next();
        assert_eq!(kind, InteractionKind::Dance);
        kind = kind.next();
        assert_eq!(kind, InteractionKind::Protect);
        kind = kind.next();
        assert_eq!(kind, InteractionKind::HighFive);
        kind = kind.next();
        assert_eq!(kind, InteractionKind::Cheer);
        kind = kind.next();
        assert_eq!(kind, InteractionKind::Greet);
    }

    #[test]
    fn solo_role_switch_parks_horse_sideways_and_preserves_each_roles_mount() {
        let town = Town::new(r#"{"blocks":[],"doors":[]}"#);
        let mut state = InteractionState::default();
        let mut view = View {
            ready: true,
            aerial: false,
            third: true,
            ..default()
        };

        // Knight mounts and rides to a custom position.
        let k_ride_pos = Vec2::new(8.0, -54.0);
        view.mounted = true;
        view.pos = k_ride_pos;
        view.motion = crate::motion::Motion::at(k_ride_pos, 0.5);
        view.horse_pos = k_ride_pos;
        view.horse_heading = 0.5;

        state.switch_role(&mut view, &town);

        // Now controlling Princess: Princess restores her own horse position; Knight's horse is parked at k_ride_pos
        // and Knight stepped sideways off the horse without clipping inside.
        assert_eq!(state.local_role, CharacterRole::Princess);
        assert!(!view.mounted);
        assert!(view.horse_pos.distance(princess_default_horse_pos()) < 1e-4);

        let knight = *state.actor(CharacterRole::Knight);
        assert!(!knight.mounted);
        assert!(knight.horse_pos.distance(k_ride_pos) < 1e-4);
        assert!((knight.horse_heading - 0.5).abs() < 1e-4);
        assert!(
            knight.pos.distance(k_ride_pos) >= 1.1,
            "Knight must step clear of parked horse, got dist={}",
            knight.pos.distance(k_ride_pos)
        );

        // Princess moves her horse to another spot and switches back to Knight.
        let p_park = Vec2::new(-7.5, -52.0);
        view.horse_pos = p_park;
        view.horse_heading = -0.8;
        state.switch_role(&mut view, &town);

        assert_eq!(state.local_role, CharacterRole::Knight);
        assert!(view.horse_pos.distance(k_ride_pos) < 1e-4);
        assert!(
            state
                .actor(CharacterRole::Princess)
                .horse_pos
                .distance(p_park)
                < 1e-4
        );
        assert!((state.actor(CharacterRole::Princess).horse_heading + 0.8).abs() < 1e-4);
    }
}
