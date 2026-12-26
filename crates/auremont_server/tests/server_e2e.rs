use auremont_proto::{
    read_msg_bounded, write_line, CharacterRole, ClientMsg, InteractionEndReason, InteractionKind,
    NetAction, ServerMsg, PROTOCOL_VERSION,
};
use auremont_server::{
    spawn_horse_pos_for, spawn_server, ServerConfig, ServerHandle, KNIGHT_HORSE_SPAWN_POS,
    PRINCESS_HORSE_SPAWN_POS,
};
use std::{
    io::BufReader,
    net::{SocketAddr, TcpStream},
    time::{Duration, Instant},
};

struct TestClient {
    stream: TcpStream,
    reader: BufReader<TcpStream>,
    buf: Vec<u8>,
}

impl TestClient {
    fn connect(addr: SocketAddr) -> Self {
        let stream = TcpStream::connect(addr).expect("connect to test server");
        stream.set_nodelay(true).expect("set TCP_NODELAY");
        stream
            .set_read_timeout(Some(Duration::from_secs(4)))
            .expect("set read timeout");
        let reader_stream = stream.try_clone().expect("clone stream");
        Self {
            stream,
            reader: BufReader::new(reader_stream),
            buf: Vec::new(),
        }
    }

    fn send(&mut self, msg: &ClientMsg) {
        write_line(&mut self.stream, msg).expect("send client message");
    }

    fn recv(&mut self) -> Option<ServerMsg> {
        read_msg_bounded::<_, ServerMsg>(&mut self.reader, &mut self.buf)
            .expect("read server message")
    }

    fn recv_until<F>(&mut self, timeout: Duration, mut pred: F) -> ServerMsg
    where
        F: FnMut(&ServerMsg) -> bool,
    {
        let deadline = Instant::now() + timeout;
        while Instant::now() < deadline {
            match self.recv() {
                Some(msg) if pred(&msg) => return msg,
                Some(_) => continue,
                None => panic!("server closed connection before expected message"),
            }
        }
        panic!("timed out waiting for matching server message");
    }
}

fn start_test_server() -> ServerHandle {
    spawn_server(ServerConfig {
        bind: "127.0.0.1:0".into(),
        tick_hz: 30,
        max_clients: 2,
    })
    .expect("spawn server on ephemeral port")
}

#[test]
fn two_client_handshake_role_assignment_and_pose_broadcast() {
    let srv = start_test_server();
    let mut c1 = TestClient::connect(srv.addr());
    let mut c2 = TestClient::connect(srv.addr());

    c1.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Mac-A".into(),
        preferred_role: Some(CharacterRole::Princess),
    });
    let welcome1 = c1.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });
    let ServerMsg::Welcome {
        protocol_version,
        client_id: id1,
        assigned_role: role1,
        initial_pos: pos1,
        open_doors,
        ..
    } = welcome1
    else {
        unreachable!();
    };
    assert_eq!(protocol_version, PROTOCOL_VERSION);
    assert_eq!(role1, CharacterRole::Princess);
    assert_eq!(pos1, [2.2, -60.0]);
    assert!(open_doors.is_empty());

    // Second client asks for Princess too, should receive complementary Knight.
    c2.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Mac-B".into(),
        preferred_role: Some(CharacterRole::Princess),
    });
    let welcome2 = c2.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });
    let ServerMsg::Welcome {
        client_id: id2,
        assigned_role: role2,
        initial_pos: pos2,
        players,
        ..
    } = welcome2
    else {
        unreachable!();
    };
    assert_ne!(id1, id2);
    assert_eq!(role2, CharacterRole::Knight);
    assert_eq!(pos2, [0.0, -60.0]);
    assert_eq!(players.len(), 2);

    // Client 1 receives RoleAssigned for Client 2.
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::RoleAssigned {
                client_id,
                role: CharacterRole::Knight
            } if *client_id == id2
        )
    });

    // Ping / Pong check.
    c1.send(&ClientMsg::Ping { nonce: 7788 });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Pong { nonce: 7788 })
    });

    // PoseUpdate from Client 1 propagates to Client 2 in Snapshot.
    c1.send(&ClientMsg::PoseUpdate {
        seq: 1,
        pos: [3.5, -58.0],
        feet: 0.4,
        facing: 1.2,
        speed: 4.1,
        phase: 0.3,
        action: NetAction::Run,
        mounted: false,
        horse_pos: [-4.25, -59.5],
        horse_heading: 0.75,
    });
    let snap = c2.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => players
            .iter()
            .any(|p| p.client_id == id1 && (p.pos[0] - 3.5).abs() < 1e-4),
        _ => false,
    });
    let ServerMsg::Snapshot { players, .. } = snap else {
        unreachable!();
    };
    let p1 = players.iter().find(|p| p.client_id == id1).unwrap();
    assert_eq!(p1.action, NetAction::Run);
    assert!((p1.feet - 0.4).abs() < 1e-4);
    assert!((p1.horse_pos[0] - (-4.25)).abs() < 1e-4);
    assert!((p1.horse_pos[1] - (-59.5)).abs() < 1e-4);
    assert!((p1.horse_heading - 0.75).abs() < 1e-4);
}

#[test]
fn door_toggle_relay_and_late_joiner_sync() {
    let srv = start_test_server();
    let mut c1 = TestClient::connect(srv.addr());
    c1.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "C1".into(),
        preferred_role: Some(CharacterRole::Knight),
    });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });

    let mut c2 = TestClient::connect(srv.addr());
    c2.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "C2".into(),
        preferred_role: None,
    });
    c2.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });

    c1.send(&ClientMsg::DoorToggle { door_index: 42 });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::DoorState {
                door_index: 42,
                open: true
            }
        )
    });
    c2.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::DoorState {
                door_index: 42,
                open: true
            }
        )
    });

    // Drop c2 and connect c3: Welcome must carry open_doors = [42].
    drop(c2);
    let mut c3 = TestClient::connect(srv.addr());
    c3.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "C3".into(),
        preferred_role: None,
    });
    let welcome3 = c3.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });
    let ServerMsg::Welcome { open_doors, .. } = welcome3 else {
        unreachable!();
    };
    assert_eq!(open_doors, vec![42]);

    // Toggling again closes door 42 for both clients.
    c3.send(&ClientMsg::DoorToggle { door_index: 42 });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::DoorState {
                door_index: 42,
                open: false
            }
        )
    });
    c3.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::DoorState {
                door_index: 42,
                open: false
            }
        )
    });
}

#[test]
fn interaction_lifecycle_complete_cancel_out_of_range_and_disconnect() {
    let srv = start_test_server();
    let mut knight = TestClient::connect(srv.addr());
    let mut princess = TestClient::connect(srv.addr());

    knight.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Knight".into(),
        preferred_role: Some(CharacterRole::Knight),
    });
    knight.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });

    princess.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Princess".into(),
        preferred_role: Some(CharacterRole::Princess),
    });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });

    // 1. Full Greet interaction (2.4s) -> Completed.
    knight.send(&ClientMsg::InteractionRequest {
        seq: 1,
        kind: InteractionKind::Greet,
    });
    knight.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::InteractionProposed {
                seq: 1,
                initiator: CharacterRole::Knight,
                kind: InteractionKind::Greet
            }
        )
    });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::InteractionProposed {
                seq: 1,
                initiator: CharacterRole::Knight,
                kind: InteractionKind::Greet
            }
        )
    });

    princess.send(&ClientMsg::InteractionAccept { seq: 1 });
    let started = knight.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionStarted { seq: 1, .. })
    });
    let ServerMsg::InteractionStarted {
        anchor_pos,
        duration_secs,
        ..
    } = started
    else {
        unreachable!();
    };
    assert!((anchor_pos[0] - 1.1).abs() < 1e-4);
    assert!((anchor_pos[1] - (-60.0)).abs() < 1e-4);
    assert!((duration_secs - 2.4).abs() < 1e-4);

    knight.recv_until(Duration::from_secs(4), |m| {
        matches!(
            m,
            ServerMsg::InteractionEnded {
                seq: 1,
                reason: InteractionEndReason::Completed
            }
        )
    });
    princess.recv_until(Duration::from_secs(4), |m| {
        matches!(
            m,
            ServerMsg::InteractionEnded {
                seq: 1,
                reason: InteractionEndReason::Completed
            }
        )
    });

    // 2. Explicit Cancel during Dance.
    knight.send(&ClientMsg::InteractionRequest {
        seq: 2,
        kind: InteractionKind::Dance,
    });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionProposed { seq: 2, .. })
    });
    princess.send(&ClientMsg::InteractionAccept { seq: 2 });
    knight.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionStarted { seq: 2, .. })
    });
    knight.send(&ClientMsg::InteractionCancel { seq: 2 });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::InteractionEnded {
                seq: 2,
                reason: InteractionEndReason::Cancelled
            }
        )
    });

    // 3. OutOfRange when partner walks away > 5.0m during active interaction.
    knight.send(&ClientMsg::InteractionRequest {
        seq: 3,
        kind: InteractionKind::Protect,
    });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionProposed { seq: 3, .. })
    });
    princess.send(&ClientMsg::InteractionAccept { seq: 3 });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionStarted { seq: 3, .. })
    });
    princess.send(&ClientMsg::PoseUpdate {
        seq: 99,
        pos: [12.0, -60.0],
        feet: 0.0,
        facing: 0.0,
        speed: 4.0,
        phase: 0.1,
        action: NetAction::Run,
        mounted: false,
        horse_pos: PRINCESS_HORSE_SPAWN_POS,
        horse_heading: 0.0,
    });
    knight.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::InteractionEnded {
                seq: 3,
                reason: InteractionEndReason::OutOfRange
            }
        )
    });

    // 4. Request rejected when out of range, and disconnect ends active interaction + frees slot.
    princess.send(&ClientMsg::PoseUpdate {
        seq: 100,
        pos: [2.2, -60.0],
        feet: 0.0,
        facing: 0.0,
        speed: 0.0,
        phase: 0.0,
        action: NetAction::Idle,
        mounted: false,
        horse_pos: PRINCESS_HORSE_SPAWN_POS,
        horse_heading: 0.0,
    });
    // Wait until server processes PoseUpdate.
    knight.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => players
            .iter()
            .any(|p| p.role == CharacterRole::Princess && (p.pos[0] - 2.2).abs() < 1e-4),
        _ => false,
    });

    knight.send(&ClientMsg::InteractionRequest {
        seq: 4,
        kind: InteractionKind::Gift,
    });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionProposed { seq: 4, .. })
    });
    princess.send(&ClientMsg::InteractionAccept { seq: 4 });
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::InteractionStarted { seq: 4, .. })
    });

    // Knight disconnects mid-interaction -> Princess sees Disconnected, Knight slot becomes free.
    drop(knight);
    princess.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::InteractionEnded {
                seq: 4,
                reason: InteractionEndReason::Disconnected
            }
        )
    });

    let mut replacement_knight = TestClient::connect(srv.addr());
    replacement_knight.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Knight-2".into(),
        preferred_role: Some(CharacterRole::Knight),
    });
    let welcome = replacement_knight.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });
    assert!(matches!(
        welcome,
        ServerMsg::Welcome {
            assigned_role: CharacterRole::Knight,
            ..
        }
    ));
}

#[test]
fn rejects_third_client_and_protocol_mismatch() {
    let srv = start_test_server();

    // Protocol mismatch before room is even full.
    let mut bad_proto = TestClient::connect(srv.addr());
    bad_proto.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION + 99,
        client_name: "OldClient".into(),
        preferred_role: None,
    });
    assert_eq!(
        bad_proto.recv(),
        Some(ServerMsg::HelloReject {
            reason: "protocol_mismatch".into()
        })
    );
    assert_eq!(bad_proto.recv(), None);

    // Fill both slots.
    let mut c1 = TestClient::connect(srv.addr());
    c1.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "P1".into(),
        preferred_role: None,
    });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });

    let mut c2 = TestClient::connect(srv.addr());
    c2.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "P2".into(),
        preferred_role: None,
    });
    c2.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    });

    // 3rd client must receive HelloReject { reason: "room_full" } and clean EOF.
    let mut c3 = TestClient::connect(srv.addr());
    c3.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "P3".into(),
        preferred_role: None,
    });
    assert_eq!(
        c3.recv(),
        Some(ServerMsg::HelloReject {
            reason: "room_full".into()
        })
    );
    assert_eq!(c3.recv(), None);
}

#[test]
fn role_switch_ungrounded_rejection_and_malformed_client_isolation() {
    let srv = start_test_server();
    let mut c1 = TestClient::connect(srv.addr());
    c1.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Solo".into(),
        preferred_role: Some(CharacterRole::Knight),
    });
    let ServerMsg::Welcome {
        client_id: id1,
        assigned_role,
        ..
    } = c1.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    })
    else {
        unreachable!();
    };
    assert_eq!(assigned_role, CharacterRole::Knight);

    // Vacant Princess slot can be claimed via RoleSwitchRequest.
    c1.send(&ClientMsg::RoleSwitchRequest {
        target_role: CharacterRole::Princess,
    });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::RoleAssigned {
                client_id,
                role: CharacterRole::Princess
            } if *client_id == id1
        )
    });

    // Second client joins and gets the now-vacant Knight slot.
    let mut c2 = TestClient::connect(srv.addr());
    c2.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Second".into(),
        preferred_role: None,
    });
    let ServerMsg::Welcome {
        assigned_role: role2,
        ..
    } = c2.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    })
    else {
        unreachable!();
    };
    assert_eq!(role2, CharacterRole::Knight);

    // Occupied role cannot be stolen.
    c1.send(&ClientMsg::RoleSwitchRequest {
        target_role: CharacterRole::Knight,
    });

    // Mounted/airborne player cannot start interaction.
    c2.send(&ClientMsg::PoseUpdate {
        seq: 1,
        pos: [0.0, -60.0],
        feet: 0.0,
        facing: 0.0,
        speed: 0.0,
        phase: 0.0,
        action: NetAction::Jump,
        mounted: false,
        horse_pos: KNIGHT_HORSE_SPAWN_POS,
        horse_heading: 0.0,
    });
    c1.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => players
            .iter()
            .any(|p| p.role == CharacterRole::Knight && p.action == NetAction::Jump),
        _ => false,
    });
    c1.send(&ClientMsg::InteractionRequest {
        seq: 10,
        kind: InteractionKind::Greet,
    });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::InteractionEnded {
                seq: 10,
                reason: InteractionEndReason::Cancelled
            }
        )
    });

    // Malformed JSON from an extra raw socket drops only that socket cleanly.
    let mut bad_raw = TcpStream::connect(srv.addr()).expect("connect raw");
    use std::io::Write;
    bad_raw
        .write_all(b"{corrupt json\n")
        .expect("write bad json");
    bad_raw.flush().expect("flush");
    drop(bad_raw);

    // Healthy clients remain unaffected.
    c1.send(&ClientMsg::Ping { nonce: 4242 });
    c1.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Pong { nonce: 4242 })
    });
}

#[test]
fn dual_horse_simultaneous_riding_parked_sync_and_role_switch_reset() {
    let srv = start_test_server();
    let mut knight = TestClient::connect(srv.addr());
    knight.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Knight".into(),
        preferred_role: Some(CharacterRole::Knight),
    });
    let ServerMsg::Welcome {
        client_id: knight_id,
        assigned_role: k_role,
        players: k_players,
        ..
    } = knight.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    })
    else {
        unreachable!();
    };
    assert_eq!(k_role, CharacterRole::Knight);
    assert_eq!(k_players[0].horse_pos, KNIGHT_HORSE_SPAWN_POS);
    assert_eq!(k_players[0].horse_heading, 0.0);

    let mut princess = TestClient::connect(srv.addr());
    princess.send(&ClientMsg::Hello {
        protocol_version: PROTOCOL_VERSION,
        client_name: "Princess".into(),
        preferred_role: Some(CharacterRole::Princess),
    });
    let ServerMsg::Welcome {
        client_id: princess_id,
        assigned_role: p_role,
        players: p_players,
        ..
    } = princess.recv_until(Duration::from_secs(2), |m| {
        matches!(m, ServerMsg::Welcome { .. })
    })
    else {
        unreachable!();
    };
    assert_eq!(p_role, CharacterRole::Princess);
    let p_self = p_players
        .iter()
        .find(|p| p.client_id == princess_id)
        .unwrap();
    assert_eq!(p_self.horse_pos, PRINCESS_HORSE_SPAWN_POS);
    assert_eq!(p_self.horse_heading, 0.0);

    // 1. Both players ride their respective mounts simultaneously.
    knight.send(&ClientMsg::PoseUpdate {
        seq: 10,
        pos: [6.5, -42.0],
        feet: 0.9,
        facing: 0.65,
        speed: 9.8,
        phase: 1.1,
        action: NetAction::Mount,
        mounted: true,
        horse_pos: [6.5, -42.0],
        horse_heading: 0.65,
    });
    princess.send(&ClientMsg::PoseUpdate {
        seq: 10,
        pos: [-5.75, -44.25],
        feet: 0.9,
        facing: -0.85,
        speed: 8.4,
        phase: 0.4,
        action: NetAction::Mount,
        mounted: true,
        horse_pos: [-5.75, -44.25],
        horse_heading: -0.85,
    });

    let dual_mounted_snap = knight.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => {
            let k_ok = players.iter().any(|p| {
                p.client_id == knight_id
                    && p.mounted
                    && p.action == NetAction::Mount
                    && (p.horse_pos[0] - 6.5).abs() < 1e-4
                    && (p.horse_pos[1] - (-42.0)).abs() < 1e-4
                    && (p.horse_heading - 0.65).abs() < 1e-4
            });
            let p_ok = players.iter().any(|p| {
                p.client_id == princess_id
                    && p.mounted
                    && p.action == NetAction::Mount
                    && (p.horse_pos[0] - (-5.75)).abs() < 1e-4
                    && (p.horse_pos[1] - (-44.25)).abs() < 1e-4
                    && (p.horse_heading - (-0.85)).abs() < 1e-4
            });
            k_ok && p_ok
        }
        _ => false,
    });
    assert!(matches!(dual_mounted_snap, ServerMsg::Snapshot { .. }));

    // 2. Both dismount and walk away while their parked horse_pos/horse_heading stay replicated.
    knight.send(&ClientMsg::PoseUpdate {
        seq: 11,
        pos: [8.0, -40.0],
        feet: 0.0,
        facing: 1.5,
        speed: 1.85,
        phase: 0.2,
        action: NetAction::Walk,
        mounted: false,
        horse_pos: [6.5, -42.0],
        horse_heading: 0.65,
    });
    princess.send(&ClientMsg::PoseUpdate {
        seq: 11,
        pos: [-3.9, -43.0],
        feet: 0.0,
        facing: 0.25,
        speed: 1.85,
        phase: 0.7,
        action: NetAction::Walk,
        mounted: false,
        horse_pos: [-5.75, -44.25],
        horse_heading: -0.85,
    });

    princess.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => {
            let k_ok = players.iter().any(|p| {
                p.client_id == knight_id
                    && !p.mounted
                    && p.action == NetAction::Walk
                    && (p.pos[0] - 8.0).abs() < 1e-4
                    && (p.horse_pos[0] - 6.5).abs() < 1e-4
                    && (p.horse_heading - 0.65).abs() < 1e-4
            });
            let p_ok = players.iter().any(|p| {
                p.client_id == princess_id
                    && !p.mounted
                    && p.action == NetAction::Walk
                    && (p.pos[0] - (-3.9)).abs() < 1e-4
                    && (p.horse_pos[0] - (-5.75)).abs() < 1e-4
                    && (p.horse_heading - (-0.85)).abs() < 1e-4
            });
            k_ok && p_ok
        }
        _ => false,
    });

    // 3. Princess disconnects, Knight remounts at a custom pose, then switches into vacant Princess
    //    role -> mounted must clear and horse_pos/horse_heading must reset to Princess defaults.
    drop(princess);
    knight.send(&ClientMsg::PoseUpdate {
        seq: 12,
        pos: [9.0, -39.0],
        feet: 0.9,
        facing: 1.1,
        speed: 6.0,
        phase: 0.9,
        action: NetAction::Mount,
        mounted: true,
        horse_pos: [9.0, -39.0],
        horse_heading: 1.1,
    });
    knight.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => {
            players.len() == 1
                && players[0].client_id == knight_id
                && players[0].mounted
                && (players[0].horse_pos[0] - 9.0).abs() < 1e-4
        }
        _ => false,
    });

    knight.send(&ClientMsg::RoleSwitchRequest {
        target_role: CharacterRole::Princess,
    });
    knight.recv_until(Duration::from_secs(2), |m| {
        matches!(
            m,
            ServerMsg::RoleAssigned {
                client_id,
                role: CharacterRole::Princess
            } if *client_id == knight_id
        )
    });

    let reset_snap = knight.recv_until(Duration::from_secs(2), |m| match m {
        ServerMsg::Snapshot { players, .. } => players.iter().any(|p| {
            p.client_id == knight_id
                && p.role == CharacterRole::Princess
                && !p.mounted
                && p.horse_pos == spawn_horse_pos_for(CharacterRole::Princess)
                && p.horse_heading == 0.0
        }),
        _ => false,
    });
    assert!(matches!(reset_snap, ServerMsg::Snapshot { .. }));
}
