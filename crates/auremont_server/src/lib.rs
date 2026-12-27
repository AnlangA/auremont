//! Authoritative headless multiplayer server for Auremont.
//!
//! Pure-Rust TCP/NDJSON server (`std::net` + `auremont-proto`) with bounded
//! per-client outbound channels so slow or stalled sockets never block the
//! authoritative tick loop.

use auremont_proto::{
    encode_line, read_msg_bounded, ActiveInteraction, CharacterRole, ClientMsg,
    InteractionEndReason, InteractionKind, NetAction, ParkedBoat, PlayerState, ProtoError,
    ServerMsg, WindowMask, BOAT_COUNT, PROTOCOL_VERSION,
};
use serde::Deserialize;
use std::{
    collections::{BTreeMap, BTreeSet},
    error::Error,
    fmt,
    io::{self, BufReader, BufWriter, Write},
    net::{Shutdown, SocketAddr, TcpListener, TcpStream},
    sync::{
        atomic::{AtomicBool, Ordering},
        mpsc::{self, Receiver, RecvTimeoutError, SyncSender, TrySendError},
        Arc,
    },
    thread::{self, JoinHandle},
    time::{Duration, Instant},
};

/// Default socket address when neither `--bind` nor `AUREMONT_BIND` is set.
pub const DEFAULT_BIND: &str = "0.0.0.0:7878";

/// Default authoritative simulation tick rate in Hz.
pub const DEFAULT_TICK_HZ: u32 = 30;

/// Default maximum simultaneous playable clients (Knight + Princess).
pub const DEFAULT_MAX_CLIENTS: usize = 2;

/// Bounded capacity of each client's outbound message queue.
pub const OUTBOUND_QUEUE_CAPACITY: usize = 64;

const HANDSHAKE_TIMEOUT: Duration = Duration::from_secs(5);
const INTERACTION_PROXIMITY_HORIZ: f32 = 4.2;
const INTERACTION_PROXIMITY_VERT: f32 = 1.2;
const INTERACTION_CANCEL_HORIZ: f32 = 5.0;
const PENDING_REQUEST_TTL_SECS: f32 = 4.0;
const WRITER_IO_TIMEOUT: Duration = Duration::from_secs(5);

const KNIGHT_SPAWN_POS: [f32; 2] = [0.0, -60.0];
const PRINCESS_SPAWN_POS: [f32; 2] = [2.2, -60.0];

/// Default spawn/park position of the Knight's bay warhorse in world coordinates.
pub const KNIGHT_HORSE_SPAWN_POS: [f32; 2] = [2.5375, -61.25];

/// Default spawn/park position of the Princess's sakura pearl steed in world coordinates.
pub const PRINCESS_HORSE_SPAWN_POS: [f32; 2] = [-2.5375, -61.25];

/// Runtime configuration for [`spawn_server`] and [`run_server`].
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ServerConfig {
    pub bind: String,
    pub tick_hz: u32,
    pub max_clients: usize,
}

impl Default for ServerConfig {
    fn default() -> Self {
        Self {
            bind: DEFAULT_BIND.to_owned(),
            tick_hz: DEFAULT_TICK_HZ,
            max_clients: DEFAULT_MAX_CLIENTS,
        }
    }
}

/// Errors produced while starting or running the multiplayer server.
#[derive(Debug)]
pub enum ServerError {
    InvalidConfig(String),
    Io(io::Error),
}

impl fmt::Display for ServerError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidConfig(msg) => write!(f, "invalid server configuration: {msg}"),
            Self::Io(err) => write!(f, "server i/o error: {err}"),
        }
    }
}

impl Error for ServerError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::InvalidConfig(_) => None,
            Self::Io(err) => Some(err),
        }
    }
}

impl From<io::Error> for ServerError {
    fn from(err: io::Error) -> Self {
        Self::Io(err)
    }
}

/// Handle to a running background server instance.
///
/// Dropping the handle triggers a clean shutdown and joins server threads.
pub struct ServerHandle {
    addr: SocketAddr,
    shutdown: Arc<AtomicBool>,
    event_tx: mpsc::Sender<ServerEvent>,
    tick_thread: Option<JoinHandle<()>>,
    accept_thread: Option<JoinHandle<()>>,
}

impl ServerHandle {
    /// Returns the actual bound local socket address (useful with `127.0.0.1:0`).
    #[must_use]
    pub const fn addr(&self) -> SocketAddr {
        self.addr
    }

    /// Signals the server to stop, closes active sockets, and waits for threads to exit.
    pub fn shutdown(mut self) {
        self.stop_inner();
    }

    fn stop_inner(&mut self) {
        self.shutdown.store(true, Ordering::SeqCst);
        let _ = self.event_tx.send(ServerEvent::Shutdown);
        // Unblock listener.accept() cleanly if it is waiting on a blocking socket.
        let wake_addr = match self.addr {
            SocketAddr::V4(v4) if v4.ip().is_unspecified() => {
                SocketAddr::from(([127, 0, 0, 1], v4.port()))
            }
            SocketAddr::V6(v6) if v6.ip().is_unspecified() => {
                SocketAddr::from(([0, 0, 0, 0, 0, 0, 0, 1], v6.port()))
            }
            other => other,
        };
        let _ = TcpStream::connect_timeout(&wake_addr, Duration::from_millis(200));

        if let Some(handle) = self.accept_thread.take() {
            let _ = handle.join();
        }
        if let Some(handle) = self.tick_thread.take() {
            let _ = handle.join();
        }
    }
}

impl Drop for ServerHandle {
    fn drop(&mut self) {
        self.stop_inner();
    }
}

/// Spawns the authoritative server on background threads and returns a [`ServerHandle`].
///
/// # Errors
///
/// Returns [`ServerError::InvalidConfig`] on invalid tick rate / client cap or
/// [`ServerError::Io`] if binding the TCP listener fails.
pub fn spawn_server(config: ServerConfig) -> Result<ServerHandle, ServerError> {
    if config.tick_hz == 0 {
        return Err(ServerError::InvalidConfig(
            "tick_hz must be at least 1".into(),
        ));
    }
    if config.max_clients == 0 || config.max_clients > 2 {
        return Err(ServerError::InvalidConfig(
            "max_clients must be 1 or 2".into(),
        ));
    }

    let listener = TcpListener::bind(&config.bind)?;
    let addr = listener.local_addr()?;
    let shutdown = Arc::new(AtomicBool::new(false));
    let (event_tx, event_rx) = mpsc::channel::<ServerEvent>();

    let accept_thread = {
        let shutdown = Arc::clone(&shutdown);
        let event_tx = event_tx.clone();
        thread::Builder::new()
            .name("auremont-accept".into())
            .spawn(move || accept_loop(listener, shutdown, event_tx))?
    };

    let tick_thread = {
        let shutdown = Arc::clone(&shutdown);
        thread::Builder::new()
            .name("auremont-tick".into())
            .spawn(move || tick_loop(config, shutdown, event_rx))?
    };

    Ok(ServerHandle {
        addr,
        shutdown,
        event_tx,
        tick_thread: Some(tick_thread),
        accept_thread: Some(accept_thread),
    })
}

/// Runs the server in the foreground until an external shutdown signal or fatal error.
///
/// # Errors
///
/// Returns [`ServerError`] if configuration or socket binding fails.
pub fn run_server(config: ServerConfig) -> Result<(), ServerError> {
    let mut handle = spawn_server(config)?;
    eprintln!(
        "[auremont-server] listening on {} (protocol v{})",
        handle.addr(),
        PROTOCOL_VERSION
    );
    if let Some(tick) = handle.tick_thread.take() {
        let _ = tick.join();
    }
    handle.stop_inner();
    Ok(())
}

enum OutboundPacket {
    Frame(Arc<[u8]>),
    FrameAndClose(Arc<[u8]>),
}

enum ServerEvent {
    Connected {
        conn_id: u64,
        peer_addr: SocketAddr,
        outbound_tx: SyncSender<OutboundPacket>,
    },
    ClientMessage {
        conn_id: u64,
        msg: ClientMsg,
    },
    Disconnected {
        conn_id: u64,
    },
    Shutdown,
}

fn accept_loop(
    listener: TcpListener,
    shutdown: Arc<AtomicBool>,
    event_tx: mpsc::Sender<ServerEvent>,
) {
    let mut next_conn_id: u64 = 1;
    while !shutdown.load(Ordering::Acquire) {
        match listener.accept() {
            Ok((stream, peer_addr)) => {
                if shutdown.load(Ordering::Acquire) {
                    let _ = stream.shutdown(Shutdown::Both);
                    break;
                }
                if let Err(err) = stream.set_nodelay(true) {
                    eprintln!("[auremont-server] failed to set TCP_NODELAY for {peer_addr}: {err}");
                }
                let Ok(read_stream) = stream.try_clone() else {
                    let _ = stream.shutdown(Shutdown::Both);
                    continue;
                };
                let conn_id = next_conn_id;
                next_conn_id = next_conn_id.wrapping_add(1).max(1);

                let (outbound_tx, outbound_rx) =
                    mpsc::sync_channel::<OutboundPacket>(OUTBOUND_QUEUE_CAPACITY);

                if event_tx
                    .send(ServerEvent::Connected {
                        conn_id,
                        peer_addr,
                        outbound_tx,
                    })
                    .is_err()
                {
                    let _ = stream.shutdown(Shutdown::Both);
                    break;
                }

                let reader_tx = event_tx.clone();
                if let Err(err) = thread::Builder::new()
                    .name(format!("auremont-rd-{conn_id}"))
                    .spawn(move || client_reader(conn_id, read_stream, reader_tx))
                {
                    eprintln!("[auremont-server] failed to spawn reader thread: {err}");
                    let _ = event_tx.send(ServerEvent::Disconnected { conn_id });
                    let _ = stream.shutdown(Shutdown::Both);
                    continue;
                }

                if let Err(err) = thread::Builder::new()
                    .name(format!("auremont-wr-{conn_id}"))
                    .spawn(move || client_writer(stream, outbound_rx))
                {
                    eprintln!("[auremont-server] failed to spawn writer thread: {err}");
                    let _ = event_tx.send(ServerEvent::Disconnected { conn_id });
                }
            }
            Err(err) => {
                if shutdown.load(Ordering::Acquire) {
                    break;
                }
                eprintln!("[auremont-server] accept error: {err}");
                thread::sleep(Duration::from_millis(20));
            }
        }
    }
}

fn client_reader(conn_id: u64, stream: TcpStream, event_tx: mpsc::Sender<ServerEvent>) {
    let mut reader = BufReader::new(stream);
    let mut buf = Vec::with_capacity(512);
    loop {
        match read_msg_bounded::<_, ClientMsg>(&mut reader, &mut buf) {
            Ok(Some(msg)) => {
                if event_tx
                    .send(ServerEvent::ClientMessage { conn_id, msg })
                    .is_err()
                {
                    break;
                }
            }
            Ok(None) => break,
            Err(ProtoError::Io(_)) => break,
            Err(err) => {
                eprintln!("[auremont-server] conn {conn_id} protocol error: {err}");
                break;
            }
        }
    }
    let _ = event_tx.send(ServerEvent::Disconnected { conn_id });
}

fn client_writer(stream: TcpStream, outbound_rx: Receiver<OutboundPacket>) {
    let _ = stream.set_write_timeout(Some(WRITER_IO_TIMEOUT));
    let mut writer = BufWriter::new(&stream);
    while let Ok(packet) = outbound_rx.recv() {
        match packet {
            OutboundPacket::Frame(bytes) => {
                if writer.write_all(&bytes).is_err() || writer.flush().is_err() {
                    break;
                }
            }
            OutboundPacket::FrameAndClose(bytes) => {
                let _ = writer.write_all(&bytes);
                let _ = writer.flush();
                break;
            }
        }
    }
    let _ = stream.shutdown(Shutdown::Both);
}

struct PendingConnection {
    peer_addr: SocketAddr,
    connected_at: Instant,
    outbound_tx: SyncSender<OutboundPacket>,
}

struct AuthenticatedClient {
    conn_id: u64,
    client_id: u32,
    peer_addr: SocketAddr,
    outbound_tx: SyncSender<OutboundPacket>,
    state: PlayerState,
}

#[derive(Debug, Clone)]
enum InteractionState {
    Idle,
    Pending {
        seq: u32,
        initiator: CharacterRole,
        target: CharacterRole,
        kind: InteractionKind,
        remaining_ttl: f32,
    },
    Active(ActiveInteraction),
}

#[derive(Deserialize)]
struct TownLayout {
    #[serde(default)]
    windows: Vec<Window>,
}

#[derive(Deserialize)]
struct Window {
    x: f32,
    y: f32,
    w: f32,
    #[serde(default)]
    open: bool,
}

struct RoomState {
    config: ServerConfig,
    next_client_id: u32,
    server_tick: u64,
    pending: BTreeMap<u64, PendingConnection>,
    clients: BTreeMap<u64, AuthenticatedClient>,
    open_doors: BTreeSet<u16>,
    windows: Vec<Window>,
    open_windows: WindowMask,
    parked_boats: BTreeMap<u8, ParkedBoat>,
    interaction: InteractionState,
}

impl RoomState {
    fn new(config: ServerConfig) -> Self {
        let town: TownLayout = serde_json::from_str(include_str!("../../../assets/town.json"))
            .expect("invalid bundled town.json");
        let mut open_windows = WindowMask::default();
        for (index, window) in town.windows.iter().enumerate() {
            if window.open {
                open_windows.toggle(index as u16);
            }
        }
        Self {
            config,
            next_client_id: 1,
            server_tick: 0,
            pending: BTreeMap::new(),
            clients: BTreeMap::new(),
            open_doors: BTreeSet::new(),
            windows: town.windows,
            open_windows,
            parked_boats: BTreeMap::new(),
            interaction: InteractionState::Idle,
        }
    }

    fn handle_event(&mut self, event: ServerEvent, now: Instant) -> bool {
        match event {
            ServerEvent::Connected {
                conn_id,
                peer_addr,
                outbound_tx,
            } => {
                self.pending.insert(
                    conn_id,
                    PendingConnection {
                        peer_addr,
                        connected_at: now,
                        outbound_tx,
                    },
                );
                true
            }
            ServerEvent::ClientMessage { conn_id, msg } => {
                self.handle_message(conn_id, msg);
                true
            }
            ServerEvent::Disconnected { conn_id } => {
                self.remove_connection(conn_id, true);
                true
            }
            ServerEvent::Shutdown => false,
        }
    }

    fn handle_message(&mut self, conn_id: u64, msg: ClientMsg) {
        if self.pending.contains_key(&conn_id) {
            if let ClientMsg::Hello {
                protocol_version,
                client_name,
                preferred_role,
            } = msg
            {
                self.handle_hello(conn_id, protocol_version, client_name, preferred_role);
            } else {
                // Reject unauthenticated traffic before Hello.
                self.reject_pending(conn_id, "handshake_required");
            }
            return;
        }

        if !self.clients.contains_key(&conn_id) {
            return;
        }

        match msg {
            ClientMsg::Hello { .. } => {}
            ClientMsg::PoseUpdate {
                pos,
                feet,
                facing,
                speed,
                phase,
                action,
                mounted,
                horse_pos,
                horse_heading,
                ..
            } => {
                if !is_finite_pose(pos, feet, facing, speed, phase, horse_pos, horse_heading) {
                    return;
                }
                if let NetAction::Row(id) = action {
                    if mounted
                        || usize::from(id) >= BOAT_COUNT
                        || self
                            .clients
                            .values()
                            .any(|other| other.conn_id != conn_id && other.state.action == action)
                    {
                        // The first accepted pose claims the boat. The next snapshot
                        // resolves simultaneous boarding on the other client.
                        return;
                    }
                    self.parked_boats.remove(&id);
                }
                if let Some(client) = self.clients.get_mut(&conn_id) {
                    let previous = parked_pose(&client.state);
                    client.state.pos = pos;
                    client.state.feet = feet;
                    client.state.facing = facing;
                    client.state.speed = speed;
                    client.state.phase = phase;
                    client.state.action = action;
                    client.state.mounted = mounted;
                    client.state.horse_pos = horse_pos;
                    client.state.horse_heading = horse_heading;
                    if let Some(boat) = previous.filter(|boat| action != NetAction::Row(boat.index))
                    {
                        self.park(boat);
                    }
                }
            }
            ClientMsg::DoorToggle { door_index } => {
                let open = if self.open_doors.remove(&door_index) {
                    false
                } else {
                    self.open_doors.insert(door_index);
                    true
                };
                self.broadcast(&ServerMsg::DoorState { door_index, open });
            }
            ClientMsg::WindowToggle { window_index } => {
                let Some(window) = self.windows.get(usize::from(window_index)) else {
                    return;
                };
                let player = &self.clients[&conn_id].state;
                let distance = (player.pos[0] - window.x).hypot(player.pos[1] - window.y);
                if player.action.boat().is_none() && distance <= 5.0 + window.w * 0.5 {
                    let open = self.open_windows.toggle(window_index);
                    self.broadcast(&ServerMsg::WindowState { window_index, open });
                }
            }
            ClientMsg::InteractionRequest { seq, kind } => {
                self.handle_interaction_request(conn_id, seq, kind);
            }
            ClientMsg::InteractionAccept { seq } => {
                self.handle_interaction_accept(conn_id, seq);
            }
            ClientMsg::InteractionCancel { seq } => {
                self.handle_interaction_cancel(seq);
            }
            ClientMsg::RoleSwitchRequest { target_role } => {
                self.handle_role_switch(conn_id, target_role);
            }
            ClientMsg::Ping { nonce } => {
                self.send_to(conn_id, &ServerMsg::Pong { nonce });
            }
        }
    }

    fn handle_hello(
        &mut self,
        conn_id: u64,
        protocol_version: u32,
        client_name: String,
        preferred_role: Option<CharacterRole>,
    ) {
        if protocol_version != PROTOCOL_VERSION {
            self.reject_pending(conn_id, "protocol_mismatch");
            return;
        }
        if self.clients.len() >= self.config.max_clients {
            self.reject_pending(conn_id, "room_full");
            return;
        }

        let Some(assigned_role) = self.pick_available_role(preferred_role) else {
            self.reject_pending(conn_id, "room_full");
            return;
        };

        let Some(pending) = self.pending.remove(&conn_id) else {
            return;
        };

        let client_id = self.next_client_id;
        self.next_client_id = self.next_client_id.wrapping_add(1).max(1);

        let initial_pos = spawn_pos_for(assigned_role);
        let trimmed_name = sanitize_name(&client_name, assigned_role);

        let player_state = PlayerState {
            client_id,
            role: assigned_role,
            name: trimmed_name,
            pos: initial_pos,
            feet: 0.0,
            facing: 0.0,
            speed: 0.0,
            phase: 0.0,
            action: NetAction::Idle,
            mounted: false,
            horse_pos: spawn_horse_pos_for(assigned_role),
            horse_heading: 0.0,
        };

        let existing_ids: Vec<u64> = self.clients.keys().copied().collect();
        self.clients.insert(
            conn_id,
            AuthenticatedClient {
                conn_id,
                client_id,
                peer_addr: pending.peer_addr,
                outbound_tx: pending.outbound_tx,
                state: player_state,
            },
        );

        let welcome = ServerMsg::Welcome {
            protocol_version: PROTOCOL_VERSION,
            client_id,
            assigned_role,
            initial_pos,
            open_doors: self.open_doors.iter().copied().collect(),
            open_windows: self.open_windows.clone(),
            parked_boats: self.parked_boats.values().copied().collect(),
            players: self.sorted_players(),
            active_interaction: self.active_interaction_clone(),
        };
        self.send_to(conn_id, &welcome);

        let notice = ServerMsg::RoleAssigned {
            client_id,
            role: assigned_role,
        };
        for other_id in existing_ids {
            self.send_to(other_id, &notice);
        }

        eprintln!(
            "[auremont-server] client {client_id} ({}) joined as {assigned_role}",
            pending.peer_addr
        );
    }

    fn reject_pending(&mut self, conn_id: u64, reason: &str) {
        if let Some(pending) = self.pending.remove(&conn_id) {
            if let Ok(frame) = encode_line(&ServerMsg::HelloReject {
                reason: reason.to_owned(),
            }) {
                let _ = pending
                    .outbound_tx
                    .try_send(OutboundPacket::FrameAndClose(Arc::from(frame)));
            }
        }
    }

    fn pick_available_role(&self, preferred: Option<CharacterRole>) -> Option<CharacterRole> {
        let knight_taken = self
            .clients
            .values()
            .any(|c| c.state.role == CharacterRole::Knight);
        let princess_taken = self
            .clients
            .values()
            .any(|c| c.state.role == CharacterRole::Princess);

        match preferred {
            Some(CharacterRole::Knight) if !knight_taken => Some(CharacterRole::Knight),
            Some(CharacterRole::Princess) if !princess_taken => Some(CharacterRole::Princess),
            _ if !knight_taken => Some(CharacterRole::Knight),
            _ if !princess_taken => Some(CharacterRole::Princess),
            _ => None,
        }
    }

    fn handle_role_switch(&mut self, conn_id: u64, target_role: CharacterRole) {
        if !matches!(self.interaction, InteractionState::Idle)
            || self
                .clients
                .values()
                .any(|c| c.state.action.boat().is_some())
        {
            return;
        }
        let target_taken = self
            .clients
            .values()
            .any(|c| c.conn_id != conn_id && c.state.role == target_role);
        if target_taken {
            return;
        }
        if let Some(client) = self.clients.get_mut(&conn_id) {
            if client.state.role == target_role {
                return;
            }
            client.state.role = target_role;
            client.state.mounted = false;
            client.state.horse_pos = spawn_horse_pos_for(target_role);
            client.state.horse_heading = 0.0;
            let msg = ServerMsg::RoleAssigned {
                client_id: client.client_id,
                role: target_role,
            };
            self.broadcast(&msg);
        }
    }

    fn handle_interaction_request(&mut self, conn_id: u64, seq: u32, kind: InteractionKind) {
        if !matches!(self.interaction, InteractionState::Idle) {
            self.send_to(
                conn_id,
                &ServerMsg::InteractionEnded {
                    seq,
                    reason: InteractionEndReason::Cancelled,
                },
            );
            return;
        }

        let Some(initiator_role) = self.clients.get(&conn_id).map(|c| c.state.role) else {
            return;
        };
        let target_role = initiator_role.other();

        let Some(init_state) = self.player_by_role(initiator_role) else {
            return;
        };
        let Some(targ_state) = self.player_by_role(target_role) else {
            self.send_to(
                conn_id,
                &ServerMsg::InteractionEnded {
                    seq,
                    reason: InteractionEndReason::Cancelled,
                },
            );
            return;
        };

        if let Err(reason) =
            validate_interaction_pair(init_state, targ_state, INTERACTION_PROXIMITY_HORIZ)
        {
            self.send_to(conn_id, &ServerMsg::InteractionEnded { seq, reason });
            return;
        }

        self.interaction = InteractionState::Pending {
            seq,
            initiator: initiator_role,
            target: target_role,
            kind,
            remaining_ttl: PENDING_REQUEST_TTL_SECS,
        };
        self.broadcast(&ServerMsg::InteractionProposed {
            seq,
            initiator: initiator_role,
            kind,
        });
    }

    fn handle_interaction_accept(&mut self, conn_id: u64, seq: u32) {
        let InteractionState::Pending {
            seq: pending_seq,
            initiator,
            target,
            kind,
            ..
        } = self.interaction.clone()
        else {
            return;
        };

        if seq != pending_seq {
            return;
        }
        let Some(sender_role) = self.clients.get(&conn_id).map(|c| c.state.role) else {
            return;
        };
        if sender_role != target {
            return;
        }

        let (Some(init_state), Some(targ_state)) =
            (self.player_by_role(initiator), self.player_by_role(target))
        else {
            self.interaction = InteractionState::Idle;
            self.broadcast(&ServerMsg::InteractionEnded {
                seq,
                reason: InteractionEndReason::Disconnected,
            });
            return;
        };

        if let Err(reason) =
            validate_interaction_pair(init_state, targ_state, INTERACTION_PROXIMITY_HORIZ)
        {
            self.interaction = InteractionState::Idle;
            self.broadcast(&ServerMsg::InteractionEnded { seq, reason });
            return;
        }

        let anchor_pos = [
            (init_state.pos[0] + targ_state.pos[0]) * 0.5,
            (init_state.pos[1] + targ_state.pos[1]) * 0.5,
        ];
        let dx = targ_state.pos[0] - init_state.pos[0];
        let dy = targ_state.pos[1] - init_state.pos[1];
        let anchor_yaw = if dx * dx + dy * dy > 1e-6 {
            dx.atan2(dy)
        } else {
            init_state.facing
        };
        let duration_secs = kind.duration_secs();

        self.interaction = InteractionState::Active(ActiveInteraction {
            seq,
            initiator,
            target,
            kind,
            elapsed_secs: 0.0,
            duration_secs,
            anchor_pos,
            anchor_yaw,
        });

        self.broadcast(&ServerMsg::InteractionStarted {
            seq,
            initiator,
            target,
            kind,
            duration_secs,
            anchor_pos,
            anchor_yaw,
        });
    }

    fn handle_interaction_cancel(&mut self, seq: u32) {
        let should_cancel = match &self.interaction {
            InteractionState::Pending { seq: p_seq, .. } => *p_seq == seq,
            InteractionState::Active(active) => active.seq == seq,
            InteractionState::Idle => false,
        };
        if should_cancel {
            self.interaction = InteractionState::Idle;
            self.broadcast(&ServerMsg::InteractionEnded {
                seq,
                reason: InteractionEndReason::Cancelled,
            });
        }
    }

    fn tick(&mut self, dt_secs: f32, now: Instant) {
        // Drop unauthenticated sockets that stall before sending Hello.
        let expired_pending: Vec<u64> = self
            .pending
            .iter()
            .filter(|(_, p)| now.duration_since(p.connected_at) >= HANDSHAKE_TIMEOUT)
            .map(|(id, _)| *id)
            .collect();
        for conn_id in expired_pending {
            self.pending.remove(&conn_id);
        }

        self.step_interaction(dt_secs);

        if self.clients.is_empty() {
            return;
        }

        self.server_tick = self.server_tick.wrapping_add(1);
        let snapshot = ServerMsg::Snapshot {
            server_tick: self.server_tick,
            players: self.sorted_players(),
            active_interaction: self.active_interaction_clone(),
        };
        self.broadcast(&snapshot);
    }

    fn step_interaction(&mut self, dt_secs: f32) {
        match self.interaction.clone() {
            InteractionState::Idle => {}
            InteractionState::Pending {
                seq,
                initiator,
                target,
                kind,
                remaining_ttl,
            } => {
                let (Some(a), Some(b)) =
                    (self.player_by_role(initiator), self.player_by_role(target))
                else {
                    self.interaction = InteractionState::Idle;
                    self.broadcast(&ServerMsg::InteractionEnded {
                        seq,
                        reason: InteractionEndReason::Disconnected,
                    });
                    return;
                };
                if let Err(reason) = validate_interaction_pair(a, b, INTERACTION_CANCEL_HORIZ) {
                    self.interaction = InteractionState::Idle;
                    self.broadcast(&ServerMsg::InteractionEnded { seq, reason });
                    return;
                }
                let next_ttl = remaining_ttl - dt_secs;
                if next_ttl <= 0.0 {
                    self.interaction = InteractionState::Idle;
                    self.broadcast(&ServerMsg::InteractionEnded {
                        seq,
                        reason: InteractionEndReason::TimedOut,
                    });
                } else {
                    self.interaction = InteractionState::Pending {
                        seq,
                        initiator,
                        target,
                        kind,
                        remaining_ttl: next_ttl,
                    };
                }
            }
            InteractionState::Active(mut active) => {
                let (Some(a), Some(b)) = (
                    self.player_by_role(active.initiator),
                    self.player_by_role(active.target),
                ) else {
                    self.interaction = InteractionState::Idle;
                    self.broadcast(&ServerMsg::InteractionEnded {
                        seq: active.seq,
                        reason: InteractionEndReason::Disconnected,
                    });
                    return;
                };
                if let Err(reason) = validate_interaction_pair(a, b, INTERACTION_CANCEL_HORIZ) {
                    self.interaction = InteractionState::Idle;
                    self.broadcast(&ServerMsg::InteractionEnded {
                        seq: active.seq,
                        reason,
                    });
                    return;
                }
                active.elapsed_secs += dt_secs;
                if active.elapsed_secs >= active.duration_secs {
                    self.interaction = InteractionState::Idle;
                    self.broadcast(&ServerMsg::InteractionEnded {
                        seq: active.seq,
                        reason: InteractionEndReason::Completed,
                    });
                } else {
                    self.interaction = InteractionState::Active(active);
                }
            }
        }
    }

    fn park(&mut self, boat: ParkedBoat) {
        self.parked_boats.insert(boat.index, boat);
        self.broadcast(&ServerMsg::BoatParked { boat });
    }

    fn remove_connection(&mut self, conn_id: u64, log_disconnect: bool) {
        self.pending.remove(&conn_id);
        let Some(removed) = self.clients.remove(&conn_id) else {
            return;
        };
        if let Some(boat) = parked_pose(&removed.state) {
            self.park(boat);
        }
        if log_disconnect {
            eprintln!(
                "[auremont-server] client {} ({}, {}) disconnected",
                removed.client_id, removed.state.role, removed.peer_addr
            );
        }

        let ended_seq = match &self.interaction {
            InteractionState::Pending {
                seq,
                initiator,
                target,
                ..
            } if *initiator == removed.state.role || *target == removed.state.role => Some(*seq),
            InteractionState::Active(active)
                if active.initiator == removed.state.role
                    || active.target == removed.state.role =>
            {
                Some(active.seq)
            }
            _ => None,
        };
        if let Some(seq) = ended_seq {
            self.interaction = InteractionState::Idle;
            self.broadcast(&ServerMsg::InteractionEnded {
                seq,
                reason: InteractionEndReason::Disconnected,
            });
        }
    }

    fn player_by_role(&self, role: CharacterRole) -> Option<&PlayerState> {
        self.clients
            .values()
            .find(|c| c.state.role == role)
            .map(|c| &c.state)
    }

    fn sorted_players(&self) -> Vec<PlayerState> {
        let mut out: Vec<PlayerState> = self.clients.values().map(|c| c.state.clone()).collect();
        out.sort_by_key(|p| p.client_id);
        out
    }

    fn active_interaction_clone(&self) -> Option<ActiveInteraction> {
        match &self.interaction {
            InteractionState::Active(active) => Some(active.clone()),
            InteractionState::Idle | InteractionState::Pending { .. } => None,
        }
    }

    fn send_to(&mut self, conn_id: u64, msg: &ServerMsg) {
        let Ok(bytes) = encode_line(msg) else {
            return;
        };
        let frame: Arc<[u8]> = Arc::from(bytes);
        self.send_frame(conn_id, frame);
    }

    fn broadcast(&mut self, msg: &ServerMsg) {
        if self.clients.is_empty() {
            return;
        }
        let Ok(bytes) = encode_line(msg) else {
            return;
        };
        let frame: Arc<[u8]> = Arc::from(bytes);
        let ids: Vec<u64> = self.clients.keys().copied().collect();
        for conn_id in ids {
            self.send_frame(conn_id, Arc::clone(&frame));
        }
    }

    fn send_frame(&mut self, conn_id: u64, frame: Arc<[u8]>) {
        let drop_client = match self.clients.get(&conn_id) {
            Some(client) => match client.outbound_tx.try_send(OutboundPacket::Frame(frame)) {
                Ok(()) => false,
                Err(TrySendError::Full(_)) => {
                    eprintln!(
                        "[auremont-server] dropping stalled client {} ({})",
                        client.client_id, client.peer_addr
                    );
                    true
                }
                Err(TrySendError::Disconnected(_)) => true,
            },
            None => false,
        };
        if drop_client {
            self.remove_connection(conn_id, false);
        }
    }
}

fn tick_loop(config: ServerConfig, shutdown: Arc<AtomicBool>, event_rx: Receiver<ServerEvent>) {
    let tick_period = Duration::from_secs_f64(1.0 / f64::from(config.tick_hz));
    let dt_secs = tick_period.as_secs_f32();
    let mut room = RoomState::new(config);
    let mut next_tick = Instant::now() + tick_period;

    while !shutdown.load(Ordering::Acquire) {
        let now = Instant::now();
        if now >= next_tick {
            room.tick(dt_secs, now);
            next_tick += tick_period;
            if next_tick < now {
                next_tick = now + tick_period;
            }
            continue;
        }

        let wait = next_tick.saturating_duration_since(now);
        match event_rx.recv_timeout(wait) {
            Ok(ev) => {
                if !room.handle_event(ev, Instant::now()) {
                    break;
                }
                while let Ok(more) = event_rx.try_recv() {
                    if !room.handle_event(more, Instant::now()) {
                        return;
                    }
                }
            }
            Err(RecvTimeoutError::Timeout) => {}
            Err(RecvTimeoutError::Disconnected) => break,
        }
    }
}

fn parked_pose(player: &PlayerState) -> Option<ParkedBoat> {
    let NetAction::Row(index) = player.action else {
        return None;
    };
    Some(ParkedBoat {
        index,
        pos: player.pos,
        facing: player.facing,
    })
}

fn spawn_pos_for(role: CharacterRole) -> [f32; 2] {
    match role {
        CharacterRole::Knight => KNIGHT_SPAWN_POS,
        CharacterRole::Princess => PRINCESS_SPAWN_POS,
    }
}

/// Returns the default world spawn/park coordinates for `role`'s dedicated mount.
#[must_use]
pub const fn spawn_horse_pos_for(role: CharacterRole) -> [f32; 2] {
    match role {
        CharacterRole::Knight => KNIGHT_HORSE_SPAWN_POS,
        CharacterRole::Princess => PRINCESS_HORSE_SPAWN_POS,
    }
}

fn sanitize_name(raw: &str, fallback_role: CharacterRole) -> String {
    let trimmed = raw.trim();
    if trimmed.is_empty() {
        return fallback_role.as_str().to_owned();
    }
    trimmed.chars().take(32).collect()
}

fn is_finite_pose(
    pos: [f32; 2],
    feet: f32,
    facing: f32,
    speed: f32,
    phase: f32,
    horse_pos: [f32; 2],
    horse_heading: f32,
) -> bool {
    pos[0].is_finite()
        && pos[1].is_finite()
        && feet.is_finite()
        && facing.is_finite()
        && speed.is_finite()
        && phase.is_finite()
        && horse_pos[0].is_finite()
        && horse_pos[1].is_finite()
        && horse_heading.is_finite()
}

fn validate_interaction_pair(
    a: &PlayerState,
    b: &PlayerState,
    max_horiz: f32,
) -> Result<(), InteractionEndReason> {
    if a.mounted || b.mounted || !a.action.is_grounded() || !b.action.is_grounded() {
        return Err(InteractionEndReason::Cancelled);
    }
    let dx = a.pos[0] - b.pos[0];
    let dy = a.pos[1] - b.pos[1];
    let horiz = dx.hypot(dy);
    let vert = (a.feet - b.feet).abs();
    if horiz > max_horiz || vert > INTERACTION_PROXIMITY_VERT {
        return Err(InteractionEndReason::OutOfRange);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn windows_require_proximity_and_a_boat_has_one_rower_until_release() {
        let mut room = RoomState::new(ServerConfig::default());
        room.windows = vec![
            Window {
                x: 0.,
                y: -60.,
                w: 2.,
                open: false,
            },
            Window {
                x: 10.,
                y: -60.,
                w: 2.,
                open: false,
            },
        ];
        let mut receivers = Vec::new();
        for conn_id in [1, 2] {
            let (outbound_tx, rx) = mpsc::sync_channel(16);
            receivers.push(rx);
            room.handle_event(
                ServerEvent::Connected {
                    conn_id,
                    peer_addr: "127.0.0.1:8000".parse().unwrap(),
                    outbound_tx,
                },
                Instant::now(),
            );
            room.handle_hello(conn_id, PROTOCOL_VERSION, String::new(), None);
        }
        for window_index in [0, 1, u16::MAX] {
            room.handle_message(1, ClientMsg::WindowToggle { window_index });
        }
        assert!(room.open_windows.is_open(0));
        assert!(!room.open_windows.is_open(1));
        assert!(!room.open_windows.is_open(usize::from(u16::MAX)));

        let pose = |action| ClientMsg::PoseUpdate {
            seq: 1,
            pos: [72., -33.],
            feet: -4.5,
            facing: 0.42,
            speed: 2.,
            phase: 0.8,
            action,
            mounted: false,
            horse_pos: [0., 0.],
            horse_heading: 0.,
        };
        room.handle_message(1, pose(NetAction::Row(0)));
        room.handle_message(2, pose(NetAction::Row(0)));
        assert_eq!(room.clients[&1].state.action, NetAction::Row(0));
        assert_eq!(room.clients[&2].state.action, NetAction::Idle);
        room.handle_message(1, pose(NetAction::Swim));
        assert_eq!(room.parked_boats[&0].pos, [72., -33.]);
        room.handle_message(2, pose(NetAction::Row(0)));
        assert!(room.parked_boats.is_empty());
        room.remove_connection(2, false);
        assert_eq!(room.parked_boats[&0].facing, 0.42);
    }
}
