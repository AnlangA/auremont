//! Cross-platform multiplayer TCP NDJSON client (`std::net` only — zero Unix-only imports).

use crate::{
    casement::Windows,
    interaction::{
        interaction_kind_label, interaction_pair_spacing, ActorControllerState, InteractionPhase,
        InteractionState, OutboundInteractionCmd, PENDING_REQUEST_TTL_SECS,
    },
    motion::Motion,
    walk::Town,
    View,
};
use auremont_proto::{
    read_msg_bounded, write_line, ActiveInteraction, CharacterRole, ClientMsg,
    InteractionEndReason, NetAction, ParkedBoat, PlayerState, ServerMsg, PROTOCOL_VERSION,
};
use bevy::prelude::*;
use std::{
    env,
    io::BufReader,
    net::{TcpStream, ToSocketAddrs},
    sync::{
        mpsc::{self, Receiver, Sender, TryRecvError},
        Mutex,
    },
    thread,
    time::{Duration, Instant},
};

pub const DEFAULT_SERVER_ADDR: &str = "127.0.0.1:7878";
const CONNECT_TIMEOUT: Duration = Duration::from_secs(3);
const POSE_SEND_INTERVAL_SECS: f32 = 1.0 / 20.0;
const PING_INTERVAL_SECS: f32 = 1.0;

/// CLI / env configuration for multiplayer networking.
#[derive(Resource, Debug, Clone, PartialEq, Eq)]
pub struct NetworkConfig {
    pub server_addr: Option<String>,
    pub preferred_role: Option<CharacterRole>,
    pub client_name: String,
}

impl Default for NetworkConfig {
    fn default() -> Self {
        Self {
            server_addr: None,
            preferred_role: None,
            client_name: "AuremontPlayer".to_owned(),
        }
    }
}

impl NetworkConfig {
    #[must_use]
    pub fn from_env_and_args() -> Self {
        let args: Vec<String> = env::args().collect();
        Self::from_args_and_env(
            &args,
            env::var("AUREMONT_SERVER").ok(),
            env::var("AUREMONT_ROLE").ok(),
            env::var("AUREMONT_NAME").ok(),
        )
    }

    #[must_use]
    pub fn from_args_and_env(
        args: &[String],
        env_server: Option<String>,
        env_role: Option<String>,
        env_name: Option<String>,
    ) -> Self {
        let mut server_addr = env_server.filter(|s| !s.trim().is_empty());
        let mut preferred_role = env_role
            .as_deref()
            .and_then(|s| s.parse::<CharacterRole>().ok());
        let mut client_name = env_name
            .filter(|s| !s.trim().is_empty())
            .unwrap_or_else(|| "AuremontPlayer".to_owned());

        let mut i = 0;
        while i < args.len() {
            if args[i] == "--server" {
                if let Some(val) = args.get(i + 1) {
                    server_addr = Some(val.clone());
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--server=") {
                server_addr = Some(val.to_owned());
            } else if args[i] == "--role" {
                if let Some(val) = args.get(i + 1) {
                    preferred_role = val.parse::<CharacterRole>().ok();
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--role=") {
                preferred_role = val.parse::<CharacterRole>().ok();
            } else if args[i] == "--name" {
                if let Some(val) = args.get(i + 1) {
                    client_name = val.clone();
                    i += 2;
                    continue;
                }
            } else if let Some(val) = args[i].strip_prefix("--name=") {
                client_name = val.to_owned();
            }
            i += 1;
        }

        Self {
            server_addr,
            preferred_role,
            client_name,
        }
    }

    #[must_use]
    pub fn target_addr(&self) -> &str {
        self.server_addr.as_deref().unwrap_or(DEFAULT_SERVER_ADDR)
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ConnectionStatus {
    Offline,
    Connecting,
    Online,
    Error(String),
}

enum NetWorkerEvent {
    Connected,
    Message(ServerMsg),
    Disconnected(String),
}

enum WorkerCmd {
    Send(ClientMsg),
    Shutdown,
}

struct ActiveConnection {
    cmd_tx: Sender<WorkerCmd>,
    event_rx: Mutex<Receiver<NetWorkerEvent>>,
}

#[derive(Debug, Clone)]
struct PendingWelcome {
    client_id: u32,
    assigned_role: CharacterRole,
    initial_pos: [f32; 2],
    open_doors: Vec<u16>,
    players: Vec<PlayerState>,
    active_interaction: Option<ActiveInteraction>,
}

/// Smoothly interpolated remote partner state.
#[derive(Debug, Clone, Default)]
pub struct RemoteAvatar {
    pub present: bool,
    pub role: Option<CharacterRole>,
    pub name: String,
    pub target_pos: Vec2,
    pub target_feet: f32,
    pub target_facing: f32,
    pub target_speed: f32,
    pub target_phase: f32,
    pub target_action: auremont_proto::NetAction,
    pub target_mounted: bool,
    pub target_horse_pos: Vec2,
    pub target_horse_heading: f32,
}

/// Client multiplayer state resource.
#[derive(Resource)]
pub struct NetworkState {
    pub status: ConnectionStatus,
    pub overlay_open: bool,
    pub client_id: Option<u32>,
    pub assigned_role: Option<CharacterRole>,
    pub rtt_ms: Option<u32>,
    pub target_addr: String,
    pub preferred_role: Option<CharacterRole>,
    pub client_name: String,
    pub remote: RemoteAvatar,
    conn: Option<ActiveConnection>,
    pending_welcome: Option<PendingWelcome>,
    pending_role_sync: Option<CharacterRole>,
    pose_timer: f32,
    pose_seq: u32,
    ping_timer: f32,
    ping_nonce: u64,
    pending_ping: Option<(u64, Instant)>,
}

impl Default for NetworkState {
    fn default() -> Self {
        Self::from_config(&NetworkConfig::default())
    }
}

impl NetworkState {
    #[must_use]
    pub fn from_config(cfg: &NetworkConfig) -> Self {
        Self {
            status: ConnectionStatus::Offline,
            overlay_open: false,
            client_id: None,
            assigned_role: cfg.preferred_role,
            rtt_ms: None,
            target_addr: cfg.target_addr().to_owned(),
            preferred_role: cfg.preferred_role,
            client_name: cfg.client_name.clone(),
            remote: RemoteAvatar::default(),
            conn: None,
            pending_welcome: None,
            pending_role_sync: None,
            pose_timer: 0.0,
            pose_seq: 1,
            ping_timer: 0.0,
            ping_nonce: 1,
            pending_ping: None,
        }
    }

    #[must_use]
    pub fn is_connected(&self) -> bool {
        matches!(self.status, ConnectionStatus::Online) && self.conn.is_some()
    }

    #[must_use]
    pub fn is_active_or_connecting(&self) -> bool {
        matches!(
            self.status,
            ConnectionStatus::Online | ConnectionStatus::Connecting
        )
    }

    /// Starts an asynchronous background TCP connection to `addr`.
    pub fn connect(&mut self, addr: impl Into<String>) {
        self.disconnect();
        let addr = addr.into();
        self.target_addr = addr.clone();
        self.status = ConnectionStatus::Connecting;
        self.rtt_ms = None;
        self.pending_welcome = None;
        self.pending_role_sync = None;

        let (cmd_tx, cmd_rx) = mpsc::channel::<WorkerCmd>();
        let (event_tx, event_rx) = mpsc::channel::<NetWorkerEvent>();
        let client_name = self.client_name.clone();
        let preferred_role = self.preferred_role;
        let addr_clone = addr.clone();

        thread::Builder::new()
            .name("auremont-net-io".into())
            .spawn(move || {
                run_network_io_worker(addr_clone, client_name, preferred_role, cmd_rx, event_tx);
            })
            .expect("spawn network thread");

        self.conn = Some(ActiveConnection {
            cmd_tx,
            event_rx: Mutex::new(event_rx),
        });
    }

    /// Disconnects cleanly from the remote server.
    pub fn disconnect(&mut self) {
        if let Some(conn) = self.conn.take() {
            let _ = conn.cmd_tx.send(WorkerCmd::Shutdown);
        }
        self.status = ConnectionStatus::Offline;
        self.client_id = None;
        self.rtt_ms = None;
        self.pending_welcome = None;
        self.pending_role_sync = None;
        self.pending_ping = None;
        self.remote = RemoteAvatar::default();
    }

    pub fn send(&self, msg: ClientMsg) {
        if let Some(conn) = &self.conn {
            let _ = conn.cmd_tx.send(WorkerCmd::Send(msg));
        }
    }
}

fn connect_with_timeout(addr: &str) -> Result<TcpStream, String> {
    let addrs: Vec<_> = addr
        .to_socket_addrs()
        .map_err(|e| format!("resolve {addr}: {e}"))?
        .collect();
    if addrs.is_empty() {
        return Err(format!("no addresses resolved for {addr}"));
    }
    let mut last_err = None;
    for sock_addr in addrs {
        match TcpStream::connect_timeout(&sock_addr, CONNECT_TIMEOUT) {
            Ok(stream) => return Ok(stream),
            Err(e) => last_err = Some(e),
        }
    }
    Err(format!(
        "connect {addr}: {}",
        last_err.map_or_else(|| "unknown error".into(), |e| e.to_string())
    ))
}

fn run_network_io_worker(
    addr: String,
    client_name: String,
    preferred_role: Option<CharacterRole>,
    cmd_rx: Receiver<WorkerCmd>,
    event_tx: Sender<NetWorkerEvent>,
) {
    let stream = match connect_with_timeout(&addr) {
        Ok(s) => s,
        Err(err) => {
            let _ = event_tx.send(NetWorkerEvent::Disconnected(err));
            return;
        }
    };
    let _ = stream.set_nodelay(true);

    let mut writer = match stream.try_clone() {
        Ok(s) => s,
        Err(err) => {
            let _ = event_tx.send(NetWorkerEvent::Disconnected(err.to_string()));
            return;
        }
    };

    let hello = ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name,
        preferred_role,
    };
    if let Err(err) = write_line(&mut writer, &hello) {
        let _ = event_tx.send(NetWorkerEvent::Disconnected(err.to_string()));
        return;
    }

    let _ = event_tx.send(NetWorkerEvent::Connected);

    // Spawn dedicated writer thread so reads and writes never block each other.
    let writer_stream = match stream.try_clone() {
        Ok(s) => s,
        Err(err) => {
            let _ = event_tx.send(NetWorkerEvent::Disconnected(err.to_string()));
            return;
        }
    };
    let writer_handle = thread::Builder::new()
        .name("auremont-net-writer".into())
        .spawn(move || {
            let mut out = writer_stream;
            while let Ok(cmd) = cmd_rx.recv() {
                match cmd {
                    WorkerCmd::Send(msg) => {
                        if write_line(&mut out, &msg).is_err() {
                            break;
                        }
                    }
                    WorkerCmd::Shutdown => {
                        let _ = out.shutdown(std::net::Shutdown::Both);
                        break;
                    }
                }
            }
        })
        .ok();

    let mut reader = BufReader::new(stream);
    let mut buf = Vec::with_capacity(512);
    loop {
        match read_msg_bounded::<_, ServerMsg>(&mut reader, &mut buf) {
            Ok(Some(msg)) => {
                if event_tx.send(NetWorkerEvent::Message(msg)).is_err() {
                    break;
                }
            }
            Ok(None) => {
                let _ = event_tx.send(NetWorkerEvent::Disconnected(
                    "server closed connection".into(),
                ));
                break;
            }
            Err(err) => {
                let _ = event_tx.send(NetWorkerEvent::Disconnected(err.to_string()));
                break;
            }
        }
    }
    if let Some(h) = writer_handle {
        let _ = h.join();
    }
}

/// Bevy plugin for cross-platform multiplayer client synchronization and `F2` overlay.
pub struct NetworkPlugin;

impl Plugin for NetworkPlugin {
    fn build(&self, app: &mut App) {
        let cfg = app
            .world()
            .get_resource::<NetworkConfig>()
            .cloned()
            .unwrap_or_default();
        let mut state = NetworkState::from_config(&cfg);
        if let Some(ref addr) = cfg.server_addr {
            state.connect(addr.clone());
        }
        app.insert_resource(cfg).insert_resource(state).add_systems(
            Update,
            (
                handle_network_ui_keys,
                drain_network_messages,
                apply_pending_welcome,
                send_network_updates,
                interpolate_remote_avatar,
            )
                .chain()
                .after(crate::controls),
        );
    }
}

fn handle_network_ui_keys(
    keys: Res<ButtonInput<KeyCode>>,
    mut net: ResMut<NetworkState>,
    mut interaction: ResMut<InteractionState>,
    view: Res<View>,
    town: Res<Town>,
    atlas: Option<Res<crate::atlas::Atlas>>,
) {
    if atlas.as_ref().is_some_and(|a| a.open) {
        return;
    }
    if keys.just_pressed(KeyCode::F2) {
        net.overlay_open = !net.overlay_open;
    }
    if keys.just_pressed(KeyCode::F3) && net.overlay_open {
        if net.is_active_or_connecting() {
            net.disconnect();
            interaction.online_mode = false;
            interaction.set_toast("已断开联机", "Disconnected from server", 1.8);
        } else {
            let addr = net.target_addr.clone();
            net.connect(addr);
            interaction.set_toast("正在连接服务器…", "Connecting to server…", 1.8);
        }
    }

    // Boat boarding is handled by controls, which also resolves the window vs door target.
    if net.is_connected()
        && view.ready
        && !view.aerial
        && keys.just_pressed(KeyCode::KeyE)
        && view.boats.active.is_none()
        && crate::boat::hint(&view).is_none()
    {
        if let Some(window_index) = view.window_target {
            net.send(ClientMsg::WindowToggle {
                window_index: window_index as u16,
            });
        } else if let Some(door_idx) = view.near_door(&town) {
            net.send(ClientMsg::DoorToggle {
                door_index: door_idx as u16,
            });
        }
    }
}

fn drain_network_messages(
    mut net: ResMut<NetworkState>,
    mut town: ResMut<Town>,
    mut interaction: ResMut<InteractionState>,
    mut view: ResMut<View>,
    mut windows: Option<ResMut<Windows>>,
) {
    let mut events = Vec::new();
    let mut channel_closed = false;
    if let Some(conn) = &net.conn {
        if let Ok(rx) = conn.event_rx.lock() {
            loop {
                match rx.try_recv() {
                    Ok(ev) => events.push(ev),
                    Err(TryRecvError::Empty) => break,
                    Err(TryRecvError::Disconnected) => {
                        channel_closed = true;
                        break;
                    }
                }
            }
        }
    }

    for ev in events {
        match ev {
            NetWorkerEvent::Connected => {
                info!("TCP connected to {}", net.target_addr);
            }
            NetWorkerEvent::Disconnected(reason) => {
                warn!("Disconnected from server: {reason}");
                net.disconnect();
                net.status = ConnectionStatus::Error(reason.clone());
                interaction.online_mode = false;
                interaction.cancel_local(InteractionEndReason::Disconnected);
                interaction.set_toast(
                    format!("联机断开: {reason}"),
                    format!("Disconnected: {reason}"),
                    2.6,
                );
            }
            NetWorkerEvent::Message(msg) => {
                handle_server_msg(
                    msg,
                    &mut net,
                    &mut town,
                    &mut interaction,
                    &mut view,
                    windows.as_deref_mut(),
                );
            }
        }
    }

    if channel_closed && net.conn.is_some() {
        net.disconnect();
        interaction.online_mode = false;
        interaction.cancel_local(InteractionEndReason::Disconnected);
    }
}

fn park_boat(view: &mut View, boat: ParkedBoat) {
    let index = usize::from(boat.index);
    if view.boats.active == Some(index) {
        return;
    }
    if let Some(skiff) = view.boats.skiffs.get_mut(index) {
        skiff.pos = Vec2::from_array(boat.pos);
        skiff.facing = boat.facing;
        skiff.phase = crate::boat::REST;
        skiff.speed = 0.0;
        skiff.remote = false;
    }
}

fn handle_server_msg(
    msg: ServerMsg,
    net: &mut NetworkState,
    town: &mut Town,
    interaction: &mut InteractionState,
    view: &mut View,
    windows: Option<&mut Windows>,
) {
    match msg {
        ServerMsg::Welcome {
            protocol_version,
            client_id,
            assigned_role,
            initial_pos,
            open_doors,
            open_windows,
            parked_boats,
            players,
            active_interaction,
        } => {
            if protocol_version != PROTOCOL_VERSION {
                net.status = ConnectionStatus::Error(format!(
                    "protocol version mismatch ({protocol_version} != {PROTOCOL_VERSION})"
                ));
                net.disconnect();
                return;
            }
            net.status = ConnectionStatus::Online;
            net.client_id = Some(client_id);
            net.assigned_role = Some(assigned_role);
            interaction.online_mode = true;
            interaction.local_role = assigned_role;
            if let Some(windows) = windows {
                for index in 0..windows.len() {
                    windows.set_open(index, open_windows.is_open(index));
                }
            }
            view.boats = default();
            for boat in parked_boats {
                park_boat(view, boat);
            }
            update_remote_from_players(net, &players);
            net.pending_welcome = Some(PendingWelcome {
                client_id,
                assigned_role,
                initial_pos,
                open_doors,
                players,
                active_interaction,
            });
            info!(
                "Joined server as {:?} (client_id={client_id})",
                assigned_role
            );
        }
        ServerMsg::HelloReject { reason } => {
            warn!("Server rejected hello: {reason}");
            net.conn = None;
            net.status = ConnectionStatus::Error(reason.clone());
            interaction.online_mode = false;
            interaction.set_toast(
                format!("连接被拒绝: {reason}"),
                format!("Rejected: {reason}"),
                3.0,
            );
        }
        ServerMsg::Snapshot {
            server_tick: _,
            players,
            active_interaction,
        } => {
            update_remote_from_players(net, &players);
            if let Some(active) = active_interaction {
                if !matches!(interaction.phase, InteractionPhase::Active { .. }) {
                    interaction.phase = InteractionPhase::Active {
                        seq: active.seq,
                        initiator: active.initiator,
                        target: active.target,
                        kind: active.kind,
                        elapsed: active.elapsed_secs,
                        duration: active.duration_secs,
                        prop_transferred: active.elapsed_secs >= 1.15,
                    };
                }
            }
        }
        ServerMsg::DoorState { door_index, open } => {
            if let Some(door) = town.doors.get_mut(door_index as usize) {
                door.open = open;
            }
        }
        ServerMsg::WindowState { window_index, open } => {
            if let Some(windows) = windows {
                windows.set_open(usize::from(window_index), open);
            }
        }
        ServerMsg::BoatParked { boat } => {
            if net.remote.target_action == NetAction::Row(boat.index) {
                net.remote.target_action = NetAction::Idle;
            }
            park_boat(view, boat);
        }
        ServerMsg::InteractionProposed {
            seq,
            initiator,
            kind,
        } => {
            interaction.phase = InteractionPhase::PendingRequest {
                seq,
                initiator,
                kind,
                ttl: PENDING_REQUEST_TTL_SECS,
            };
            if initiator != interaction.local_role {
                interaction.set_toast(
                    format!(
                        "同伴邀请你{}，按 I 接受",
                        interaction_kind_label(kind, true)
                    ),
                    format!(
                        "{} invitation · Press I to accept",
                        interaction_kind_label(kind, false)
                    ),
                    3.2,
                );
            }
        }
        ServerMsg::InteractionStarted {
            seq,
            initiator,
            target,
            kind,
            duration_secs,
            anchor_pos,
            anchor_yaw,
        } => {
            if view.mounted || view.boats.active.is_some() {
                net.send(ClientMsg::InteractionCancel { seq });
                return;
            }
            let half = interaction_pair_spacing(kind) * 0.5;
            let dir = Vec2::new(anchor_yaw.sin(), anchor_yaw.cos());
            let center = Vec2::from_array(anchor_pos);
            let init_pos = center - dir * half;
            let targ_pos = center + dir * half;
            interaction.actor_mut(initiator).pos = init_pos;
            interaction.actor_mut(initiator).facing = anchor_yaw;
            interaction.actor_mut(target).pos = targ_pos;
            interaction.actor_mut(target).facing = (-dir).x.atan2((-dir).y);
            // The local controller copies View back into the actor every frame.
            // Commit the same anchor here to preserve contact throughout the gesture.
            let local = interaction.actor(interaction.local_role);
            view.auto_walk = false;
            view.pos = local.pos;
            view.motion = Motion::at(local.pos, local.facing);
            view.motion.feet = local.feet;

            interaction.phase = InteractionPhase::Active {
                seq,
                initiator,
                target,
                kind,
                elapsed: 0.0,
                duration: duration_secs,
                prop_transferred: false,
            };
            interaction.set_toast("双人互动开始", "Duo interaction started", 1.8);
        }
        ServerMsg::InteractionEnded { seq: _, reason } => {
            interaction.phase = InteractionPhase::Idle;
            if reason != InteractionEndReason::Completed {
                interaction.set_toast("互动已结束", "Interaction ended", 1.6);
            }
        }
        ServerMsg::RoleAssigned { client_id, role } => {
            if net.client_id == Some(client_id) {
                net.assigned_role = Some(role);
                interaction.local_role = role;
                net.pending_role_sync = Some(role);
                interaction.set_toast(
                    format!("角色已切换为 {}", role.as_str()),
                    format!("Assigned role: {}", role.as_str()),
                    2.0,
                );
            } else {
                net.remote.role = Some(role);
            }
        }
        ServerMsg::Pong { nonce } => {
            if let Some((sent_nonce, sent_at)) = net.pending_ping {
                if sent_nonce == nonce {
                    net.rtt_ms = Some(sent_at.elapsed().as_millis().min(9999) as u32);
                    net.pending_ping = None;
                }
            }
        }
    }
}

fn update_remote_from_players(net: &mut NetworkState, players: &[PlayerState]) {
    let my_id = net.client_id;
    let remote_player = players.iter().find(|p| Some(p.client_id) != my_id);
    if let Some(rp) = remote_player {
        net.remote.present = true;
        net.remote.role = Some(rp.role);
        net.remote.name.clone_from(&rp.name);
        net.remote.target_pos = Vec2::from_array(rp.pos);
        net.remote.target_feet = rp.feet;
        net.remote.target_facing = rp.facing;
        net.remote.target_speed = rp.speed;
        net.remote.target_phase = rp.phase;
        net.remote.target_action = rp.action;
        net.remote.target_mounted = rp.mounted;
        net.remote.target_horse_pos = Vec2::from_array(rp.horse_pos);
        net.remote.target_horse_heading = rp.horse_heading;
    } else {
        net.remote.present = false;
    }
}

fn apply_pending_welcome(
    mut net: ResMut<NetworkState>,
    mut view: ResMut<View>,
    mut town: ResMut<Town>,
    mut interaction: ResMut<InteractionState>,
) {
    if !view.ready {
        return;
    }
    if let Some(welcome) = net.pending_welcome.take() {
        for door_idx in welcome.open_doors {
            if let Some(door) = town.doors.get_mut(door_idx as usize) {
                door.open = true;
                door.amount = 1.0;
            }
        }

        let local_player = welcome
            .players
            .iter()
            .find(|p| p.client_id == welcome.client_id);
        let local_horse_pos = local_player
            .map(|p| Vec2::from_array(p.horse_pos))
            .unwrap_or_else(|| crate::character::default_horse_pos_for(welcome.assigned_role));
        let local_horse_heading = local_player.map_or(0.0, |p| p.horse_heading);
        let local_mounted = local_player.is_some_and(|p| p.mounted);

        let spawn = Vec2::from_array(welcome.initial_pos);
        view.aerial = false;
        view.third = true;
        view.mounted = local_mounted;
        view.pos = spawn;
        view.motion = Motion::at(spawn, view.heading);
        view.horse_pos = local_horse_pos;
        view.horse_heading = local_horse_heading;

        interaction.online_mode = true;
        interaction.local_role = welcome.assigned_role;
        *interaction.actor_mut(welcome.assigned_role) = ActorControllerState {
            pos: spawn,
            feet: crate::ground(spawn),
            facing: view.heading,
            speed: 0.0,
            phase: 0.0,
            action: crate::motion::Action::Idle,
            mounted: local_mounted,
            boat: None,
            horse_pos: local_horse_pos,
            horse_heading: local_horse_heading,
        };

        net.client_id = Some(welcome.client_id);
        net.pending_role_sync = None;
        if let Some(rp) = welcome
            .players
            .iter()
            .find(|p| p.client_id != welcome.client_id)
        {
            *interaction.actor_mut(rp.role) = ActorControllerState {
                pos: Vec2::from_array(rp.pos),
                feet: rp.feet,
                facing: rp.facing,
                speed: rp.speed,
                phase: rp.phase,
                action: ActorControllerState::from_net_action(rp.action),
                mounted: rp.mounted,
                boat: rp.action.boat(),
                horse_pos: Vec2::from_array(rp.horse_pos),
                horse_heading: rp.horse_heading,
            };
        }

        if let Some(active) = welcome.active_interaction {
            interaction.phase = InteractionPhase::Active {
                seq: active.seq,
                initiator: active.initiator,
                target: active.target,
                kind: active.kind,
                elapsed: active.elapsed_secs,
                duration: active.duration_secs,
                prop_transferred: active.elapsed_secs >= 1.15,
            };
        }

        let role_label = match welcome.assigned_role {
            CharacterRole::Knight => ("骑士", "Knight"),
            CharacterRole::Princess => ("公主", "Princess"),
        };
        interaction.set_toast(
            format!("已连接服务器 · 角色：{}", role_label.0),
            format!("Online · Role: {}", role_label.1),
            2.4,
        );
    }

    if let Some(new_role) = net.pending_role_sync.take() {
        view.mounted = false;
        let next = *interaction.actor(new_role);
        view.horse_pos = next.horse_pos;
        view.horse_heading = next.horse_heading;
        interaction.actor_mut(new_role).mounted = false;
    }
}

fn send_network_updates(
    time: Res<Time>,
    view: Res<View>,
    mut net: ResMut<NetworkState>,
    mut interaction: ResMut<InteractionState>,
) {
    let cmds = std::mem::take(&mut interaction.outbound_cmds);
    if !net.is_connected() {
        return;
    }

    for cmd in cmds {
        match cmd {
            OutboundInteractionCmd::Request { seq, kind } => {
                net.send(ClientMsg::InteractionRequest { seq, kind });
            }
            OutboundInteractionCmd::Accept { seq } => {
                net.send(ClientMsg::InteractionAccept { seq });
            }
            OutboundInteractionCmd::Cancel { seq } => {
                net.send(ClientMsg::InteractionCancel { seq });
            }
            OutboundInteractionCmd::RoleSwitch { target_role } => {
                net.send(ClientMsg::RoleSwitchRequest { target_role });
            }
        }
    }

    let dt = time.delta_secs().clamp(0.0, 0.1);
    net.pose_timer += dt;
    if view.ready && net.pose_timer >= POSE_SEND_INTERVAL_SECS {
        net.pose_timer = 0.0;
        let actor = *interaction.actor(interaction.local_role);
        let seq = net.pose_seq;
        net.pose_seq = net.pose_seq.wrapping_add(1);
        net.send(ClientMsg::PoseUpdate {
            seq,
            pos: actor.pos.to_array(),
            feet: actor.feet,
            facing: actor.facing,
            speed: actor.speed,
            phase: actor.phase,
            action: actor.to_net_action(),
            mounted: actor.mounted,
            horse_pos: actor.horse_pos.to_array(),
            horse_heading: actor.horse_heading,
        });
    }

    net.ping_timer += dt;
    if net.ping_timer >= PING_INTERVAL_SECS {
        net.ping_timer = 0.0;
        let nonce = net.ping_nonce;
        net.ping_nonce = net.ping_nonce.wrapping_add(1);
        net.pending_ping = Some((nonce, Instant::now()));
        net.send(ClientMsg::Ping { nonce });
    }
}

fn interpolate_remote_avatar(
    time: Res<Time>,
    net: Res<NetworkState>,
    mut interaction: ResMut<InteractionState>,
    mut view: ResMut<View>,
) {
    if !net.is_connected() || !net.remote.present {
        for skiff in &mut view.boats.skiffs {
            if skiff.remote {
                skiff.remote = false;
                skiff.speed = 0.;
                skiff.phase = crate::boat::REST;
            }
        }
        let partner = interaction.local_role.other();
        interaction.actor_mut(partner).boat = None;
        return;
    }
    let Some(remote_role) = net.remote.role else {
        return;
    };
    if remote_role == interaction.local_role {
        return;
    }
    // During Active duo interaction, local state machine locks alignment.
    if matches!(interaction.phase, InteractionPhase::Active { .. }) {
        return;
    }

    let dt = time.delta_secs().clamp(0.0, 0.068);
    let alpha = 1.0 - (-dt * 14.0).exp();
    let actor = interaction.actor_mut(remote_role);
    let boat = net.remote.target_action.boat();
    if actor.boat != boat || actor.pos.distance(net.remote.target_pos) > 8.0 {
        actor.pos = net.remote.target_pos;
        actor.feet = net.remote.target_feet;
        actor.facing = net.remote.target_facing;
        actor.phase = net.remote.target_phase;
    } else {
        actor.pos = actor.pos.lerp(net.remote.target_pos, alpha);
        actor.feet += (net.remote.target_feet - actor.feet) * alpha;
        let diff = (net.remote.target_facing - actor.facing)
            .sin()
            .atan2((net.remote.target_facing - actor.facing).cos());
        actor.facing += diff * alpha;
    }
    actor.speed = net.remote.target_speed;
    if boat.is_some() {
        let delta = (net.remote.target_phase - actor.phase + 0.5).rem_euclid(1.0) - 0.5;
        actor.phase = (actor.phase + delta * alpha).rem_euclid(1.0);
    } else {
        actor.phase = net.remote.target_phase;
    }
    actor.action = ActorControllerState::from_net_action(net.remote.target_action);
    actor.mounted = net.remote.target_mounted;
    actor.boat = boat;
    if let Some(index) = boat {
        if view.boats.active == Some(index) {
            crate::boat::eject(&mut view);
        }
        if let Some(skiff) = view.boats.skiffs.get_mut(index) {
            skiff.remote = true;
            skiff.pos = actor.pos;
            skiff.facing = actor.facing;
            skiff.phase = actor.phase;
            skiff.speed = actor.speed;
        }
    }
    if actor.horse_pos.distance(net.remote.target_horse_pos) > 8.0 {
        actor.horse_pos = net.remote.target_horse_pos;
        actor.horse_heading = net.remote.target_horse_heading;
    } else {
        actor.horse_pos = actor.horse_pos.lerp(net.remote.target_horse_pos, alpha);
        let h_diff = (net.remote.target_horse_heading - actor.horse_heading)
            .sin()
            .atan2((net.remote.target_horse_heading - actor.horse_heading).cos());
        actor.horse_heading += h_diff * alpha;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn network_config_parses_cli_and_env_overrides() {
        let args = vec![
            "auremont".into(),
            "--server".into(),
            "10.0.0.5:7878".into(),
            "--role=princess".into(),
        ];
        let cfg = NetworkConfig::from_args_and_env(
            &args,
            Some("127.0.0.1:7878".into()),
            Some("knight".into()),
            Some("Tester".into()),
        );
        assert_eq!(cfg.server_addr.as_deref(), Some("10.0.0.5:7878"));
        assert_eq!(cfg.preferred_role, Some(CharacterRole::Princess));
        assert_eq!(cfg.client_name, "Tester");
    }

    #[test]
    fn network_drains_welcome_even_before_view_ready_and_applies_once_ready() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins)
            .insert_resource(Town::new(
                r#"{"blocks":[],"doors":[{"key":"Gate","label":"Gate","x":0.0,"y":0.0,"z":0.0,"a":0.0,"w":4.0,"double":true}]}"#,
            ))
            .init_resource::<View>()
            .init_resource::<InteractionState>()
            .init_resource::<NetworkState>()
            .add_systems(
                Update,
                (drain_network_messages, apply_pending_welcome).chain(),
            );

        let (tx, rx) = mpsc::channel();
        let (cmd_tx, _cmd_rx) = mpsc::channel();
        {
            let mut net = app.world_mut().resource_mut::<NetworkState>();
            net.status = ConnectionStatus::Connecting;
            net.conn = Some(ActiveConnection {
                cmd_tx,
                event_rx: Mutex::new(rx),
            });
        }
        let windows = Windows::new(
            serde_json::from_str(
                r#"[{"key":"W0","x":2.0,"y":0.0,"z":1.0,"w":1.0,"h":1.5,"a":0.0}]"#,
            )
            .unwrap(),
        );
        app.insert_resource(windows);
        let mut open_windows = auremont_proto::WindowMask::default();
        open_windows.toggle(0);
        tx.send(NetWorkerEvent::Message(ServerMsg::Welcome {
            protocol_version: PROTOCOL_VERSION,
            client_id: 2,
            assigned_role: CharacterRole::Princess,
            initial_pos: [2.2, -60.0],
            open_doors: vec![0],
            open_windows,
            parked_boats: vec![ParkedBoat {
                index: 0,
                pos: [77.0, -48.0],
                facing: 0.2,
            }],
            players: vec![],
            active_interaction: None,
        }))
        .unwrap();

        // Before view.ready: Welcome is buffered, door not applied yet.
        app.update();
        assert!(app
            .world()
            .resource::<NetworkState>()
            .pending_welcome
            .is_some());
        assert!(!app.world().resource::<Town>().doors[0].open);
        assert!(app.world().resource::<Windows>().is_open(0));
        tx.send(NetWorkerEvent::Message(ServerMsg::WindowState {
            window_index: 0,
            open: false,
        }))
        .unwrap();

        // Once view.ready becomes true, buffered Welcome applies to Town & View.
        app.world_mut().resource_mut::<View>().ready = true;
        app.update();
        assert!(app
            .world()
            .resource::<NetworkState>()
            .pending_welcome
            .is_none());
        assert!(app.world().resource::<Town>().doors[0].open);
        assert!(!app.world().resource::<Windows>().is_open(0));
        assert_eq!(
            app.world().resource::<View>().boats.skiffs[0].pos,
            Vec2::new(77.0, -48.0)
        );
        assert_eq!(
            app.world().resource::<InteractionState>().local_role,
            CharacterRole::Princess
        );
        assert!(!app.world().resource::<View>().aerial);
    }
}
