//! Black-box end-to-end multiplayer acceptance test.
//!
//! Spawns the real `auremont-server` binary on `127.0.0.1:0` and connects two
//! real `auremont::network::NetworkState` client instances driven by Bevy `App`
//! schedules (`NetworkPlugin` + `InteractionPlugin`) to verify:
//! - Handshake (`Welcome`) and initial spawn separation
//! - 20 Hz `PoseUpdate` propagation
//! - `DoorToggle` / `DoorState` relay
//! - Full 2-client `InteractionRequest` -> `InteractionProposed` -> `InteractionAccept`
//!   -> `InteractionStarted` -> `InteractionEnded(Completed)` synchronization
//! - `Ping` / `Pong` RTT tracking
//! - Clean disconnect and server slot isolation

use auremont::{
    character::{knight_default_horse_pos, princess_default_horse_pos},
    interaction::{InteractionPhase, InteractionPlugin, InteractionState},
    motion::{Action, Lake, Motion},
    network::{ConnectionStatus, NetworkConfig, NetworkPlugin, NetworkState},
    surface::Surface,
    walk::Town,
    CharacterRole, InteractionKind, View,
};
use auremont_proto::ClientMsg;
use bevy::{prelude::*, time::TimeUpdateStrategy};
use std::{
    io::{BufRead, BufReader},
    path::{Path, PathBuf},
    process::{Child, Command, Stdio},
    time::{Duration, Instant},
};

const TEST_TOWN_JSON: &str = r#"{
    "blocks": [],
    "doors": [
        {"key": "BridgeGate", "label": "Bridge Gate", "x": 10.0, "y": -60.0, "z": 0.0, "a": 0.0, "w": 3.0, "double": true}
    ]
}"#;

struct ServerChild {
    child: Child,
    addr: String,
}

impl ServerChild {
    fn spawn() -> Self {
        let bin = ensure_server_binary();
        let mut child = Command::new(&bin)
            .args([
                "--bind",
                "127.0.0.1:0",
                "--tick-hz",
                "30",
                "--max-clients",
                "2",
            ])
            .stdout(Stdio::null())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap_or_else(|e| panic!("failed spawning {}: {e}", bin.display()));

        let stderr = child.stderr.take().expect("capture server stderr");
        let mut reader = BufReader::new(stderr);
        let mut line = String::new();
        let deadline = Instant::now() + Duration::from_secs(10);
        let addr = loop {
            line.clear();
            assert!(
                Instant::now() < deadline,
                "timed out waiting for auremont-server listening log"
            );
            let n = reader.read_line(&mut line).expect("read server stderr");
            assert!(n > 0, "auremont-server exited before listening");
            if let Some(rest) = line.strip_prefix("[auremont-server] listening on ") {
                let addr_part = rest.split_whitespace().next().expect("listening address");
                break addr_part.to_owned();
            }
        };

        // Keep draining stderr in the background so the pipe never stalls the server.
        std::thread::spawn(move || {
            let mut sink = String::new();
            while reader.read_line(&mut sink).unwrap_or(0) > 0 {
                sink.clear();
            }
        });

        Self { child, addr }
    }
}

impl Drop for ServerChild {
    fn drop(&mut self) {
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

fn ensure_server_binary() -> PathBuf {
    let manifest_dir = Path::new(env!("CARGO_MANIFEST_DIR"));
    let exe_name = if cfg!(windows) {
        "auremont-server.exe"
    } else {
        "auremont-server"
    };

    let status = Command::new("cargo")
        .current_dir(manifest_dir)
        .args([
            "build",
            "-p",
            "auremont-server",
            "--bin",
            "auremont-server",
            "--locked",
            "--offline",
        ])
        .status()
        .expect("invoke cargo build for auremont-server");
    assert!(status.success(), "cargo build -p auremont-server failed");

    let target_dir = std::env::var_os("CARGO_TARGET_DIR")
        .map(PathBuf::from)
        .unwrap_or_else(|| manifest_dir.join("target"));
    let bin = target_dir.join("debug").join(exe_name);
    assert!(bin.is_file(), "missing server binary at {}", bin.display());
    bin
}

fn build_client_app(server_addr: String, preferred_role: CharacterRole, name: &str) -> App {
    let mut app = App::new();
    let view = View {
        ready: true,
        aerial: false,
        third: true,
        ..default()
    };

    app.add_plugins(MinimalPlugins)
        .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_secs_f32(
            1.0 / 30.0,
        )))
        .insert_resource(NetworkConfig {
            server_addr: Some(server_addr),
            preferred_role: Some(preferred_role),
            client_name: name.to_owned(),
        })
        .insert_resource(view)
        .insert_resource(Town::new(TEST_TOWN_JSON))
        .insert_resource(Surface::default())
        .insert_resource(Lake(vec![0; 5120 * 5120 / 8]))
        .init_resource::<ButtonInput<KeyCode>>()
        .add_plugins((InteractionPlugin, NetworkPlugin));

    app.finish();
    app.cleanup();
    app
}

fn step_both_until<F>(app_a: &mut App, app_b: &mut App, timeout: Duration, label: &str, mut cond: F)
where
    F: FnMut(&App, &App) -> bool,
{
    let deadline = Instant::now() + timeout;
    while Instant::now() < deadline {
        app_a.update();
        app_b.update();
        if cond(app_a, app_b) {
            return;
        }
        std::thread::sleep(Duration::from_millis(12));
    }
    panic!("timed out waiting for: {label}");
}

#[test]
fn two_real_network_clients_sync_spawn_pose_doors_interaction_ping_and_disconnect() {
    let srv = ServerChild::spawn();
    let addr = srv.addr.clone();

    let mut knight_app = build_client_app(addr.clone(), CharacterRole::Knight, "MacKnight");
    let mut princess_app = build_client_app(addr, CharacterRole::Princess, "WinPrincess");

    // 1. Handshake (Welcome) & initial spawn separation.
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(5),
        "both clients Welcome & online",
        |k, p| {
            let kn = k.world().resource::<NetworkState>();
            let pn = p.world().resource::<NetworkState>();
            let ki = k.world().resource::<InteractionState>();
            let pi = p.world().resource::<InteractionState>();
            kn.status == ConnectionStatus::Online
                && pn.status == ConnectionStatus::Online
                && ki.online_mode
                && pi.online_mode
                && kn.remote.present
                && pn.remote.present
        },
    );

    {
        let kn = knight_app.world().resource::<NetworkState>();
        let pn = princess_app.world().resource::<NetworkState>();
        assert_ne!(kn.client_id, pn.client_id);
        assert_eq!(kn.assigned_role, Some(CharacterRole::Knight));
        assert_eq!(pn.assigned_role, Some(CharacterRole::Princess));

        let k_pos = knight_app
            .world()
            .resource::<InteractionState>()
            .actor(CharacterRole::Knight)
            .pos;
        let p_pos = princess_app
            .world()
            .resource::<InteractionState>()
            .actor(CharacterRole::Princess)
            .pos;
        let sep = k_pos.distance(p_pos);
        assert!(
            (sep - 2.2).abs() < 0.15,
            "expected ~2.2m initial spawn separation, got {sep:.3} (k={k_pos:?}, p={p_pos:?})"
        );
        let k_horse = knight_app
            .world()
            .resource::<InteractionState>()
            .actor(CharacterRole::Knight)
            .horse_pos;
        let p_horse = princess_app
            .world()
            .resource::<InteractionState>()
            .actor(CharacterRole::Princess)
            .horse_pos;
        assert!(
            k_horse.distance(knight_default_horse_pos()) < 0.05,
            "expected Knight horse at default, got {k_horse:?}"
        );
        assert!(
            p_horse.distance(princess_default_horse_pos()) < 0.05,
            "expected Princess horse at default, got {p_horse:?}"
        );
    }

    // 2. Simultaneous two-horse riding (`mounted = true` on both Knight & Princess).
    let k_ride_pos = Vec2::new(6.0, -56.0);
    let p_ride_pos = Vec2::new(-5.5, -55.0);
    {
        let mut kv = knight_app.world_mut().resource_mut::<View>();
        kv.mounted = true;
        kv.pos = k_ride_pos;
        kv.motion = Motion::at(k_ride_pos, 0.85);
        kv.motion.action = Action::Run;
        kv.motion.speed = 11.2;
        kv.horse_pos = k_ride_pos;
        kv.horse_heading = 0.85;

        let mut pv = princess_app.world_mut().resource_mut::<View>();
        pv.mounted = true;
        pv.pos = p_ride_pos;
        pv.motion = Motion::at(p_ride_pos, -0.72);
        pv.motion.action = Action::Walk;
        pv.motion.speed = 3.85;
        pv.horse_pos = p_ride_pos;
        pv.horse_heading = -0.72;
    }

    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(4),
        "both clients simultaneously observe each other mounted on separate horses",
        |k, p| {
            let ki = k.world().resource::<InteractionState>();
            let pi = p.world().resource::<InteractionState>();
            let remote_p = ki.actor(CharacterRole::Princess);
            let remote_k = pi.actor(CharacterRole::Knight);
            remote_p.mounted
                && remote_k.mounted
                && remote_p.pos.distance(p_ride_pos) < 0.25
                && remote_k.pos.distance(k_ride_pos) < 0.25
        },
    );

    // The remote hull and its passenger must agree even across a teleport to the water.
    let boat_id = auremont_proto::BOAT_COUNT - 1;
    let boat_pos = Vec2::new(77., -47.);
    {
        let mut rower = knight_app.world_mut().resource_mut::<View>();
        rower.mounted = false;
        rower.boats.active = Some(boat_id);
        rower.pos = boat_pos;
        rower.motion = Motion::at(boat_pos, 1.35);
        rower.motion.feet = -4.5;
        rower.motion.phase = 0.4;
        rower.motion.speed = 1.5;
    }
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "remote skiff and rower share pose and phase",
        |_, p| {
            let skiff = p.world().resource::<View>().boats.skiffs[boat_id];
            let rower = p
                .world()
                .resource::<InteractionState>()
                .actor(CharacterRole::Knight);
            skiff.remote
                && rower.boat == Some(boat_id)
                && skiff.pos == boat_pos
                && skiff.pos == rower.pos
                && skiff.facing == rower.facing
                && skiff.phase == rower.phase
                && skiff.phase == 0.4
        },
    );

    // Dismount at distinct parked spots and move riders together on foot,
    // verifying parked `horse_pos` / `horse_heading` replicate independently.
    let k_park_pos = Vec2::new(4.2, -57.5);
    let k_park_heading = 1.15f32;
    let p_park_pos = Vec2::new(-3.8, -57.2);
    let p_park_heading = -0.95f32;
    let k_foot_pos = Vec2::new(1.1, -59.6);
    let p_foot_pos = Vec2::new(2.2, -60.0);
    {
        let mut kv = knight_app.world_mut().resource_mut::<View>();
        kv.boats.leave();
        kv.mounted = false;
        kv.horse_pos = k_park_pos;
        kv.horse_heading = k_park_heading;
        kv.pos = k_foot_pos;
        kv.motion = Motion::at(k_foot_pos, 0.45);
        kv.motion.action = Action::Walk;
        kv.motion.speed = 1.85;

        let mut pv = princess_app.world_mut().resource_mut::<View>();
        pv.mounted = false;
        pv.horse_pos = p_park_pos;
        pv.horse_heading = p_park_heading;
        pv.pos = p_foot_pos;
        pv.motion = Motion::at(p_foot_pos, -0.30);
        pv.motion.action = Action::Idle;
        pv.motion.speed = 0.0;
    }

    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(4),
        "20Hz PoseUpdate & parked horse_pos/horse_heading propagated for both roles",
        |k, p| {
            let ki = k.world().resource::<InteractionState>();
            let pi = p.world().resource::<InteractionState>();
            let remote_p = ki.actor(CharacterRole::Princess);
            let remote_k = pi.actor(CharacterRole::Knight);
            let parked = p.world().resource::<View>().boats.skiffs[boat_id];
            !parked.remote
                && parked.pos == boat_pos
                && remote_k.boat.is_none()
                && !remote_p.mounted
                && !remote_k.mounted
                && remote_k.pos.distance(k_foot_pos) < 0.15
                && remote_k.action == Action::Walk
                && remote_k.horse_pos.distance(k_park_pos) < 0.15
                && (remote_k.horse_heading - k_park_heading).abs() < 0.1
                && remote_p.pos.distance(p_foot_pos) < 0.15
                && remote_p.horse_pos.distance(p_park_pos) < 0.15
                && (remote_p.horse_heading - p_park_heading).abs() < 0.1
        },
    );

    // Return Knight to Idle so both are grounded and Idle before interaction.
    {
        let mut view = knight_app.world_mut().resource_mut::<View>();
        view.motion.action = Action::Idle;
        view.motion.speed = 0.0;
    }
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "Knight Idle state synced",
        |_, p| {
            p.world()
                .resource::<InteractionState>()
                .actor(CharacterRole::Knight)
                .action
                == Action::Idle
        },
    );

    // 3. DoorToggle / DoorState relay across both clients.
    knight_app
        .world()
        .resource::<NetworkState>()
        .send(ClientMsg::DoorToggle { door_index: 0 });
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "DoorState(open=true) synced on both clients",
        |k, p| {
            k.world().resource::<Town>().doors[0].open && p.world().resource::<Town>().doors[0].open
        },
    );

    // 4. Full 2-client InteractionRequest -> InteractionProposed -> InteractionAccept
    //    -> InteractionStarted -> InteractionEnded(Completed).
    {
        let mut ki = knight_app.world_mut().resource_mut::<InteractionState>();
        ki.selected_kind = InteractionKind::Gift;
        ki.trigger_or_accept()
            .expect("Knight initiates Gift interaction");
        assert!(matches!(
            ki.phase,
            InteractionPhase::PendingRequest {
                initiator: CharacterRole::Knight,
                kind: InteractionKind::Gift,
                ..
            }
        ));
    }

    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "Princess receives InteractionProposed",
        |_, p| {
            matches!(
                p.world().resource::<InteractionState>().phase,
                InteractionPhase::PendingRequest {
                    initiator: CharacterRole::Knight,
                    kind: InteractionKind::Gift,
                    ..
                }
            )
        },
    );

    {
        let mut pi = princess_app.world_mut().resource_mut::<InteractionState>();
        pi.trigger_or_accept()
            .expect("Princess accepts Gift interaction");
    }

    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "both clients enter Active duo interaction",
        |k, p| {
            matches!(
                k.world().resource::<InteractionState>().phase,
                InteractionPhase::Active {
                    initiator: CharacterRole::Knight,
                    target: CharacterRole::Princess,
                    kind: InteractionKind::Gift,
                    ..
                }
            ) && matches!(
                p.world().resource::<InteractionState>().phase,
                InteractionPhase::Active {
                    initiator: CharacterRole::Knight,
                    target: CharacterRole::Princess,
                    kind: InteractionKind::Gift,
                    ..
                }
            )
        },
    );

    // Server authoritative Gift duration is 2.6s -> InteractionEnded(Completed) returns both to Idle.
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(6),
        "both clients complete interaction and return to Idle",
        |k, p| {
            matches!(
                k.world().resource::<InteractionState>().phase,
                InteractionPhase::Idle
            ) && matches!(
                p.world().resource::<InteractionState>().phase,
                InteractionPhase::Idle
            )
        },
    );

    // Check high-five contact after several controller updates in both clients.
    {
        let mut pi = princess_app.world_mut().resource_mut::<InteractionState>();
        pi.selected_kind = InteractionKind::HighFive;
        pi.trigger_or_accept().unwrap();
    }
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "Knight receives HighFive proposal",
        |k, _| {
            matches!(
                k.world().resource::<InteractionState>().phase,
                InteractionPhase::PendingRequest {
                    kind: InteractionKind::HighFive,
                    ..
                }
            )
        },
    );
    knight_app
        .world_mut()
        .resource_mut::<InteractionState>()
        .trigger_or_accept()
        .unwrap();
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "both avatars hold their high-five positions",
        |k, p| {
            [k, p].iter().all(|app| {
                matches!(
                    app.world().resource::<InteractionState>().phase,
                    InteractionPhase::Active {
                        kind: InteractionKind::HighFive,
                        elapsed,
                        ..
                    } if elapsed > 0.25
                )
            })
        },
    );
    let knight = knight_app.world().resource::<View>();
    let princess = princess_app.world().resource::<View>();
    let axis = princess.pos - knight.pos;
    assert!((axis.length() - 0.76).abs() < 0.001);
    for (view, direction) in [(knight, axis), (princess, -axis)] {
        let yaw = view.motion.facing;
        assert!(Vec2::new(yaw.sin(), yaw.cos()).dot(direction.normalize()) > 0.999);
    }

    // 5. Ping / Pong RTT check (trigger Ping timer past 1.0s).
    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(4),
        "both clients receive Pong and record RTT",
        |k, p| {
            k.world().resource::<NetworkState>().rtt_ms.is_some()
                && p.world().resource::<NetworkState>().rtt_ms.is_some()
        },
    );

    // 6. Clean disconnect.
    princess_app
        .world_mut()
        .resource_mut::<NetworkState>()
        .disconnect();
    assert_eq!(
        princess_app.world().resource::<NetworkState>().status,
        ConnectionStatus::Offline
    );

    step_both_until(
        &mut knight_app,
        &mut princess_app,
        Duration::from_secs(3),
        "Knight stays Online and sees Princess disconnect cleanly",
        |k, _| {
            let kn = k.world().resource::<NetworkState>();
            kn.status == ConnectionStatus::Online && !kn.remote.present
        },
    );

    knight_app
        .world_mut()
        .resource_mut::<NetworkState>()
        .disconnect();
    assert_eq!(
        knight_app.world().resource::<NetworkState>().status,
        ConnectionStatus::Offline
    );

    drop(srv);
}
