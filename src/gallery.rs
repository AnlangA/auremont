//! Optional deterministic viewpoints to verify the asset and capture the real GPU output.
use super::*;
use bevy::render::view::screenshot::{save_to_disk, Screenshot};

#[derive(Resource)]
pub struct Tour;

#[allow(clippy::too_many_arguments)]
pub fn capture(
    mut commands: Commands,
    mut view: ResMut<View>,
    mut town: ResMut<Town>,
    mut climate: ResMut<Climate>,
    mut daylight: ResMut<crate::sky::Daylight>,
    mut frame: Local<usize>,
    lake: Res<crate::motion::Lake>,
    mut storm: ResMut<crate::lightning::Storm>,
    camera: Single<&Transform, With<Camera3d>>,
    surfaces: Res<crate::surface::Surface>,
    mut windows: ResMut<casement::Windows>,
    mut atlas: ResMut<crate::atlas::Atlas>,
    mut quit: EventWriter<AppExit>,
) {
    if !view.ready || !surfaces.ready || windows.is_moving() {
        return;
    }
    *frame += 1;
    let frame = *frame;
    const SHOTS: [&str; 43] = [
        "bevy",
        "rain",
        "snow",
        "mist",
        "door",
        "interior",
        "chapel",
        "walk",
        "highroad",
        "quay",
        "summer",
        "millwalk",
        "atlas",
        "ranger",
        "stride",
        "roll",
        "jump",
        "climb",
        "swim",
        "lightning",
        "ride",
        "horsejump",
        "suburbwalk",
        "hero_front",
        "dusk",
        "night",
        "abbey_ridge",
        "outer_pier",
        "alpine_view",
        "citadel_stairs",
        "citadel_council",
        "citadel_archive",
        "citadel_bell",
        "citadel_window",
        "lake_sunrise",
        "lake_sunset",
        "morning_court",
        "evening_court",
        "afterglow",
        "moonlight",
        "midnight",
        "valley_dawn",
        "valley_midnight",
    ];
    if frame == 1 {
        trial(&motion::World {
            town: &town,
            surface: &surfaces,
            lake: &lake,
        });
        view.hidden = true;
        view.third = false;
        climate.auto = false;
    }
    if frame <= 2 {
        let world = motion::World {
            town: &town,
            surface: &surfaces,
            lake: &lake,
        };
        check_balconies(&world, &mut windows, frame == 1);
        crate::citadel_check::windows(&world, &mut windows, frame == 1);
    }
    if frame < 32 {
        return;
    }
    let i = (frame - 32) / 18;
    if i >= SHOTS.len() {
        if i == SHOTS.len() {
            quit.send(AppExit::Success);
        }
        return;
    }
    let within = (frame - 32) % 18;
    if i == 19 && within == 6 {
        storm.strike(camera.translation, *camera.forward());
    }
    match within {
        0 => match i {
            1 => {
                view.jump(0);
                view.pos.y = -60. * PLAN;
                view.tilt = 0.215;
                climate.set(1, true);
            }
            2 => {
                view.jump(1);
                view.pos.y = -28. * PLAN;
                view.tilt = 0.22;
                climate.set(2, true);
            }
            3 => {
                view.jump(3);
                climate.set(3, true);
            }
            4 => {
                view.jump(1);
                view.pos = Vec2::new(-5.17, -23.63) * PLAN;
                view.heading = -FRAC_PI_2;
                view.tilt = 0.061;
                view.hidden = false;
                climate.set(0, true);
            }
            5 => {
                let n = town.doors.iter().position(|d| d.key == "Shop00").unwrap();
                assert!(town.toggle(n, view.pos));
                town.tick(1., view.pos);
                view.pos = town.slide(view.pos, Vec2::new(-4.35, 0.) * PLAN);
                assert!(view.pos.x < -8.);
                view.hidden = true;
                view.tilt = -0.021;
                climate.set(1, true);
            }
            6 => {
                view.jump(4);
                view.pos.x = -19.45 * PLAN;
                view.tilt = 0.28;
                climate.set(0, true);
            }
            7 => {
                view.jump(1);
                view.pos = Vec2::new(1.68, -14.73) * PLAN;
                view.tilt = 0.25;
            }
            8 => {
                view.jump(5);
                view.pos = Vec2::new(0., 61.) * PLAN;
                view.motion = motion::Motion::at(view.pos, 0.);
                view.tilt = 0.44;
                view.tilt = 0.52;
            }
            9 => {
                view.jump(6);
                view.pos = Vec2::new(61., -5.) * PLAN;
                view.heading = 0.13;
            }
            10 => {
                view.jump(17);
            }
            11 => {
                view.jump(10);
                view.pos = Vec2::new(-141., -170.5) * PLAN;
                view.heading = -0.36;
                view.tilt = 0.48;
            }
            12 => {
                view.jump(1);
                atlas.open = true;
            }
            13 => {
                atlas.open = false;
                view.jump(0);
                view.third = true;
                view.tilt = 0.26;
            }
            14..=18 => {
                view.jump(1);
                view.tilt = 0.16;
                view.pos.y = -15. * PLAN;
                let a = &mut *view;
                let w = motion::World {
                    town: &town,
                    surface: &surfaces,
                    lake: &lake,
                };
                let mut command = motion::Input {
                    axis: Vec2::Y,
                    wish: Vec2::Y,
                    facing: Vec2::Y,
                    grip: i == 17,
                    roll: i == 15,
                    jump: i == 16,
                    run: i == 14,
                    ..default()
                };
                if i == 17 {
                    a.pos = Vec2::new(0.43, -36.95) * PLAN;
                    a.tilt = 0.36;
                }
                if i == 18 {
                    a.jump(28);
                    command.facing = Vec2::NEG_Y;
                    command.wish = Vec2::NEG_Y;
                    a.tilt = 0.16;
                }
                for _ in 0..[11, 15, 14, 53, 110][i - 14] {
                    a.motion.advance(&mut a.pos, &command, &w, 1. / 60.);
                    command.grip = false;
                    command.jump = false;
                    command.roll = false;
                }
                info!("Action {} = {:?} at {:?}", SHOTS[i], a.motion.action, a.pos);
            }
            19 => {
                view.jump(0);
                view.aerial = true;
                climate.set(4, true);
            }
            20..=21 => {
                climate.set(0, true);
                view.jump(32);
                let v = &mut *view;
                v.pos.y = -545. * PLAN;
                let w = motion::World {
                    town: &town,
                    surface: &surfaces,
                    lake: &lake,
                };
                crate::riding::toggle(v, &w);
                assert!(v.mounted);
                for k in 0..58 {
                    let cmd = motion::Input {
                        wish: Vec2::Y,
                        axis: Vec2::Y,
                        facing: Vec2::Y,
                        jump: i == 21 && k == 36,
                        run: true,
                        ..default()
                    };
                    crate::riding::ride(v, &cmd, &w, 1. / 60.);
                }
                v.heading = if i == 20 { -0.65 } else { 1.10 };
                v.tilt = 0.16;
                info!(
                    "Mounted at {:?} speed={} feet={}",
                    v.pos, v.motion.speed, v.motion.feet
                );
                assert!(v.motion.speed > 9.);
                if i == 21 {
                    assert!(v.motion.feet > 1.);
                }
            }
            22 => {
                view.jump(32);
                view.heading = 0.26;
                view.tilt = 0.15;
            }
            23 => {
                // Close front 3/4 inspection of the Waykeeper & armored warhorse.
                daylight.set_preset(0, true);
                climate.set(0, true);
                view.jump(0);
                view.pos = Vec2::new(0., -48.) * PLAN;
                view.horse_pos = Vec2::new(2.03, -49.) * PLAN;
                view.horse_heading = -0.35;
                view.motion = motion::Motion::at(view.pos, 0.25);
                view.heading = std::f32::consts::PI - 0.35;
                view.tilt = 0.04;
                view.third = true;
                view.zoom = 0.65;
            }
            24 => {
                // Golden hour sunset over the royal palace, lake & market.
                view.zoom = 1.0;
                view.jump(0);
                view.aerial = true;
                climate.set(0, true);
                daylight.set_preset(1, true);
            }
            25 => {
                // Starry moonlit night in the Old Market with warm lanterns & fireflies.
                view.jump(1);
                view.pos = Vec2::new(0., -18.5) * PLAN;
                view.heading = 0.;
                view.tilt = 0.26;
                view.third = true;
                climate.set(0, true);
                daylight.set_preset(2, true);
            }
            26..=28 => {
                let world = motion::World {
                    town: &town,
                    surface: &surfaces,
                    lake: &lake,
                };
                daylight.set_preset(0, true);
                let (pos, height, heading) = match i {
                    26 => (Vec2::new(-17., -187.) * PLAN, Some(42.7), -0.45),
                    27 => (Vec2::new(487.58, 249.) * PLAN, None, 1.01),
                    _ => (Vec2::new(1102., 0.) * PLAN, None, -FRAC_PI_2),
                };
                assert!(travel::place(&mut view, &world, pos, height));
                view.heading = heading;
                view.motion.facing = heading;
                view.tilt = if i == 27 { -0.84 } else { -0.08 };
                view.third = false;
            }
            29..=33 => {
                let (x, y, z, heading, tilt) = match i {
                    29 => (10.7, -11.84, 5.64, 0.04, 0.21),
                    30 => (1.36, -17.1, 27.4, 0.65, -0.09),
                    31 => (-0.2, 8.42, 32.6, 0.65, -0.03),
                    32 => (-21.75, -23.37, 43.82, 0.26, 0.23),
                    _ => (12.35, -6.82, 27.4, FRAC_PI_2, 0.08),
                };
                view.pos = Vec2::new(x, y + 139.) * PLAN;
                view.motion = motion::Motion::at(view.pos, heading);
                view.motion.feet = 25. + z;
                view.heading = heading;
                view.tilt = tilt;
                view.third = false;
            }
            34..=37 => {
                let morning = i % 2 == 0;
                daylight.set_preset(if morning { sky::SUNRISE } else { sky::SUNSET }, true);
                view.jump(0);
                view.third = false;
                if i <= 35 {
                    let sun = daylight.sun_dir();
                    view.pos = Vec2::new(0., -53.) * PLAN;
                    view.heading = sun.x.atan2(-sun.z) + sun.x.signum() * 0.24;
                    view.tilt = 0.036;
                } else {
                    view.pos.y = -40. * PLAN;
                    view.tilt = 0.14;
                }
            }
            38..=42 => {
                let phase = match i {
                    38 => sky::AFTERGLOW,
                    39 => sky::NIGHT,
                    41 => sky::SUNRISE,
                    _ => sky::MIDNIGHT,
                };
                daylight.set_preset(phase, true);
                view.jump(0);
                view.third = false;
                view.pos.y = -53. * PLAN;
                view.heading = -1.58;
                view.tilt = 0.036;
                if i >= 41 {
                    view.aerial = true;
                }
            }
            _ => (),
        },
        9 => {
            let path = format!("previews/{}.png", SHOTS[i]);
            commands
                .spawn(Screenshot::primary_window())
                .observe(save_to_disk(path));
        }
        _ => (),
    }
}

// First test the closed panels, then wait for both animation and collision
// transforms to settle before walking out onto each balcony and back.
fn check_balconies(world: &motion::World, windows: &mut casement::Windows, opening: bool) {
    let mut walker = View {
        aerial: false,
        ..default()
    };
    let mut count = 0;
    for index in 0..windows.len() {
        if !windows.is_passage(index) {
            continue;
        }
        count += 1;
        let (center, inward, sill) = windows.threshold(index);
        let inside = center + inward * 1.55;
        let balcony = center - inward * 0.95;
        let mut pos = inside;
        walker.heading = (-inward.x).atan2(-inward.y);
        walker.pos = pos;
        walker.motion = motion::Motion::at(pos, walker.heading);
        walker.motion.feet = sill - 0.076;
        assert_eq!(
            windows.target(&walker, None),
            Some(index),
            "W{index} from inside"
        );
        walker.motion.walk(&mut pos, balcony - inside, 1., world);
        if opening {
            assert!(pos.distance(balcony) > 0.9, "W{index} closed");
        } else {
            assert!(
                pos.distance(balcony) < 0.02 && (walker.motion.feet - sill).abs() < 0.1,
                "W{index} balcony"
            );
            walker.pos = pos;
            walker.heading += std::f32::consts::PI;
            assert_eq!(
                windows.target(&walker, None),
                Some(index),
                "W{index} from outside"
            );
            walker.motion.walk(&mut pos, inside - balcony, 1., world);
            assert!(pos.distance(inside) < 0.02, "W{index} returning");
        }
        windows.set_open(index, opening);
    }
    assert!(count > 0, "Gallery needs the generated balconies");
    if !opening {
        info!("Verified {count} operable balcony entrances");
    }
}

/// Probe a level with the same stepping and sliding as the player. Walking
/// straight from one flight to the next misses routes around a stairwell.
fn crosses_landing(world: &motion::World, origin: Vec2, target: Vec2, level: f32) -> bool {
    use std::collections::{BinaryHeap, HashSet};

    // Explore cells nearer the destination first. A 30 cm step is divided
    // into three body sweeps by Motion::walk, including rail and wall checks.
    const CELL: f32 = 0.30;
    let mut visited = HashSet::from([IVec2::ZERO]);
    let mut frontier = BinaryHeap::from([(0, 0)]);
    let mut walker = motion::Motion::at(origin, 0.);
    walker.feet = level;
    let mut states = vec![(IVec2::ZERO, walker)];
    let radius = origin.distance(target) + 3.;
    while let Some((_, index)) = frontier.pop() {
        let (cell, walker) = states[index];
        let from = origin + cell.as_vec2() * CELL;
        let step = |to: Vec2| {
            let mut pos = from;
            let mut next = walker;
            next.walk(&mut pos, to - from, 1., world);
            (next.action != motion::Action::Fall
                && pos.distance(to) < 0.01
                && (next.feet - level).abs() < 0.2)
                .then_some(next)
        };
        if from.distance(target) < 0.45 && step(target).is_some() {
            return true;
        }
        for direction in [IVec2::X, IVec2::Y, IVec2::NEG_X, IVec2::NEG_Y] {
            let neighbor = cell + direction;
            let to = origin + neighbor.as_vec2() * CELL;
            let distance = to.distance(target);
            if distance > radius || visited.contains(&neighbor) {
                continue;
            }
            if let Some(next) = step(to) {
                visited.insert(neighbor);
                frontier.push((-(distance * 100.) as i32, states.len()));
                states.push((neighbor, next));
            }
        }
    }
    false
}

fn check_landings(world: &motion::World, stairs: &[[f32; 7]]) {
    let mut reached = Vec::new();
    let mut pending = Vec::new();
    for &[x, y, base, angle, _, run, rise] in stairs {
        let uphill = Vec2::from_angle(angle).perp();
        let bottom = Vec2::new(x, y) - uphill * 0.4;
        let top = Vec2::new(x, y) + uphill * (run + 0.4);
        if (base - ground(bottom)).abs() < 0.2 {
            reached.push((top, base + rise));
        } else {
            pending.push(((bottom, base), (top, base + rise)));
        }
    }
    let total = pending.len();
    while !pending.is_empty() {
        let previous = pending.len();
        pending.retain(|&(low, high)| {
            // Some stands are entered through the upper aisle and descend
            // towards the front benches. Allow either end to join the graph.
            for ((start, level), exit) in [(low, high), (high, low)] {
                reached.sort_by(|a, b| {
                    a.0.distance_squared(start)
                        .total_cmp(&b.0.distance_squared(start))
                });
                if reached.iter().any(|&(pos, height)| {
                    (height - level).abs() < 0.1
                        && pos.distance(start) < 24.
                        && crosses_landing(world, pos, start, level)
                        && crosses_landing(world, start, pos, level)
                }) {
                    reached.push(exit);
                    return false;
                }
            }
            true
        });
        assert!(
            pending.len() < previous,
            "Unreachable upper flights (XY and height): {pending:?}"
        );
    }
    info!("Verified two-way connections for {total} upper flights");
}

// Frame-rate independent acceptance checks on the real GLB. Only used by --gallery.
fn trial(world: &motion::World) {
    crate::citadel_check::trial(world);
    use motion::{Action, Input};
    crate::travel::trial(world);
    // Use the actual exported walls, landings and water mask. A synthetic flat
    // world cannot catch a beam across a stairwell or a pier fouling an oar.
    #[derive(Deserialize)]
    struct Routes {
        stairs: Vec<[f32; 7]>,
    }
    let data = std::fs::read(asset_dir().join("town.json")).unwrap();
    let routes: Routes = serde_json::from_slice(&data).unwrap();
    let mut blocked = Vec::new();
    for &[x, y, base, angle, _, run, rise] in &routes.stairs {
        let direction = Vec2::from_angle(angle).perp();
        let start = Vec2::new(x, y) - direction * 0.22;
        let mut pos = start;
        let mut walker = motion::Motion::at(start, -angle);
        walker.feet = base;
        for sign in [1., -1.] {
            let distance = run + 0.51;
            let count = (distance / 0.28).ceil();
            for _ in 0..count as usize {
                walker.walk(
                    &mut pos,
                    direction * sign * 5.,
                    distance / (5. * count),
                    world,
                );
            }
            let (target, level) = if sign > 0. {
                (start + direction * distance, base + rise)
            } else {
                (start, base)
            };
            if pos.distance(target) > 0.12 || (walker.feet - level).abs() > 0.22 {
                blocked.push((start, base, sign, pos, walker.feet));
                break;
            }
        }
    }
    info!(
        "Stair traversal: {} flights, {} blocked",
        routes.stairs.len(),
        blocked.len()
    );
    assert!(blocked.is_empty(), "Blocked stair approaches: {blocked:?}");
    check_landings(world, &routes.stairs);
    for pier in 28..32 {
        let mut v = View::default();
        v.jump(pier);
        assert!(boat::toggle(&mut v, world));
        let origin = v.pos;
        let forward = Input {
            axis: Vec2::Y,
            ..default()
        };
        for _ in 0..60 {
            boat::row(&mut v, &forward, world, 1. / 60.);
        }
        assert!(v.pos.distance(origin) > 1., "Skiff stuck at pier {pier}");
    }
    let still = || Input {
        facing: Vec2::Y,
        ..default()
    };
    let mut v = View::default();
    let step = |v: &mut View, cmd: Input, n: usize| {
        for _ in 0..n {
            v.motion.advance(&mut v.pos, &cmd, world, 1. / 60.);
            if matches!(v.motion.action, Action::Climb | Action::Mantle) {
                assert!(
                    v.motion.clear_body(v.pos, world.surface),
                    "Body intersects at {:?}, height {}",
                    v.pos,
                    v.motion.feet
                );
            }
        }
    };
    v.jump(0);
    step(
        &mut v,
        Input {
            jump: true,
            ..still()
        },
        1,
    );
    step(&mut v, still(), 20);
    assert!(v.motion.feet > 1.1);
    step(&mut v, still(), 48);
    assert!(v.motion.feet.abs() < 0.05);
    let origin = v.pos;
    step(
        &mut v,
        Input {
            roll: true,
            ..still()
        },
        1,
    );
    step(&mut v, still(), 45);
    assert!(v.pos.y > origin.y + 3.);
    info!("Jump and forward roll passed");
    for i in 28..32 {
        v.jump(i);
        let out = v.direction();
        step(
            &mut v,
            Input {
                facing: out,
                wish: out,
                axis: Vec2::Y,
                ..still()
            },
            56,
        );
        step(
            &mut v,
            Input {
                facing: out,
                ..still()
            },
            44,
        );
        info!(
            "Pier {i}: {:?}, position {:?} at {:.3}",
            v.motion.action, v.pos, v.motion.feet
        );
        assert_eq!(v.motion.action, Action::Swim);
        let off = v.pos;
        step(
            &mut v,
            Input {
                facing: -out,
                wish: -out,
                axis: Vec2::Y,
                ..still()
            },
            75,
        );
        assert!(off.distance(v.pos) > 0.5);
        step(
            &mut v,
            Input {
                facing: -out,
                grip: true,
                ..still()
            },
            1,
        );
        assert_eq!(v.motion.action, Action::Climb);
        step(
            &mut v,
            Input {
                facing: -out,
                wish: -out,
                axis: Vec2::Y,
                ..still()
            },
            180,
        );
        info!(
            "Return from water: {:?}, height {:.2}",
            v.motion.action, v.motion.feet
        );
        assert!(v.motion.feet.abs() < 0.2);
    }
    // Climb straight up the closed crown gate.
    v.jump(0);
    v.pos = Vec2::new(0.43, -36.95) * PLAN;
    step(
        &mut v,
        Input {
            grip: true,
            ..still()
        },
        1,
    );
    assert_eq!(v.motion.action, Action::Climb);
    step(
        &mut v,
        Input {
            wish: Vec2::Y,
            axis: Vec2::Y,
            ..still()
        },
        74,
    );
    info!(
        "Gate grip: {:?}, height {:.2}",
        v.motion.action, v.motion.feet
    );
    assert!(v.motion.feet > 1.8);
    // A different surface, a low crenellation, should mantle without a ladder.
    v.jump(0);
    v.pos = Vec2::new(3.02, -52.50) * PLAN;
    let right = Vec2::X;
    step(
        &mut v,
        Input {
            grip: true,
            facing: right,
            ..still()
        },
        1,
    );
    step(
        &mut v,
        Input {
            axis: Vec2::Y,
            wish: right,
            facing: right,
            ..still()
        },
        4,
    );
    step(
        &mut v,
        Input {
            facing: right,
            ..still()
        },
        44,
    );
    info!(
        "Parapet mantle: {:?}, height {:.2}",
        v.motion.action, v.motion.feet
    );
    assert!(v.motion.feet > 0.64);

    // A long hold must never put the helmet through the vaulted arch.
    for (x, y, d) in [
        (0.43, -36.95, Vec2::Y),
        (-6.9, -23.63, Vec2::NEG_X),
        (0., -5.48, Vec2::Y),
    ] {
        v.jump(0);
        v.pos = Vec2::new(x, y) * PLAN;
        v.motion.facing = d.x.atan2(d.y);
        step(
            &mut v,
            Input {
                grip: true,
                facing: d,
                ..still()
            },
            1,
        );
        assert_eq!(v.motion.action, Action::Climb);
        step(
            &mut v,
            Input {
                facing: d,
                wish: d,
                axis: Vec2::Y,
                ..still()
            },
            185,
        );
        info!(
            "Body sweeps passed at ({x}, {y}) -> {:?} z={}",
            v.motion.action, v.motion.feet
        );
    }
    v.jump(32);
    crate::riding::toggle(&mut v, world);
    assert!(v.mounted);
    let mut top = 0f32;
    for k in 0..100 {
        crate::riding::ride(
            &mut v,
            &Input {
                wish: Vec2::Y,
                run: true,
                jump: k == 32,
                ..still()
            },
            world,
            1. / 60.,
        );
        top = top.max(v.motion.feet);
    }
    assert!(top > 1. && v.motion.feet.abs() < 0.05);
    crate::riding::toggle(&mut v, world);
    assert!(!v.mounted);
    info!("Riding, gallop, jump and dismount passed");
}

#[derive(Resource)]
pub struct CharacterTour;

#[allow(clippy::too_many_arguments)]
pub fn capture_characters(
    mut commands: Commands,
    mut view: ResMut<View>,
    mut climate: ResMut<Climate>,
    mut daylight: ResMut<crate::sky::Daylight>,
    surfaces: Res<crate::surface::Surface>,
    characters: Option<Res<crate::character::Characters>>,
    mounts: Option<Res<crate::character::Mounts>>,
    mut interaction: ResMut<crate::interaction::InteractionState>,
    mut windows: ResMut<casement::Windows>,
    mut frame: Local<usize>,
    mut quit: EventWriter<AppExit>,
) {
    let Some(chars) = characters else {
        return;
    };
    if !view.ready
        || !surfaces.ready
        || !chars.all_loaded()
        || !mounts.as_ref().is_none_or(|m| m.all_loaded())
    {
        return;
    }

    *frame += 1;
    let frame = *frame;
    const SHOTS: [&str; 14] = [
        "character_knight",
        "character_princess",
        "character_duo_greet",
        "character_duo_gift",
        "character_duo_dance",
        "character_duo_protect",
        "character_knight_ride",
        "character_princess_ride",
        "character_duo_ride",
        "character_duo_high_five",
        "character_duo_cheer",
        "character_rowing",
        "open_window",
        "shop_stair",
    ];

    if frame == 1 {
        let _ = std::fs::create_dir_all("previews");
        view.hidden = true;
        view.aerial = false;
        view.third = true;
        view.zoom = 0.65;
        view.heading = std::f32::consts::PI - 0.34;
        view.tilt = 0.04;
        climate.auto = false;
        climate.set(0, true);
        daylight.set_preset(0, true);
        interaction.gallery_override = true;
        // Park both horses out of frame on Crown Bridge shots.
        let off_k = Vec2::new(-18.0, -48.0) * PLAN;
        let off_p = Vec2::new(-20.0, -48.0) * PLAN;
        view.horse_pos = off_k;
        interaction
            .actor_mut(auremont_proto::CharacterRole::Knight)
            .horse_pos = off_k;
        interaction
            .actor_mut(auremont_proto::CharacterRole::Princess)
            .horse_pos = off_p;
    }

    if frame < 48 {
        return;
    }

    let i = (frame - 48) / 36;
    if i >= SHOTS.len() {
        if i == SHOTS.len() {
            quit.send(AppExit::Success);
        }
        return;
    }

    let within = (frame - 48) % 36;
    let bridge_center = Vec2::new(0.0, -48.0) * PLAN;
    let off_k = Vec2::new(-18.0, -48.0) * PLAN;
    let off_p = Vec2::new(-20.0, -48.0) * PLAN;

    if within == 0 {
        use crate::interaction::{
            interaction_pair_spacing, ActorControllerState, InteractionPhase,
        };
        use auremont_proto::{CharacterRole, InteractionKind};

        if let Some(old) = interaction.prop_entity.take() {
            commands.entity(old).despawn_recursive();
        }
        daylight.set_preset(0, true);
        climate.set(0, true);
        view.aerial = false;
        view.third = true;
        view.mounted = false;
        view.hidden = true;

        match i {
            0 => {
                // Solo Knight front 3/4 inspection on Crown Bridge.
                interaction.phase = InteractionPhase::Idle;
                interaction.local_role = CharacterRole::Knight;
                view.pos = bridge_center;
                view.motion = motion::Motion::at(bridge_center, 0.28);
                view.heading = std::f32::consts::PI - 0.34;
                view.tilt = 0.04;
                view.zoom = 0.65;
                let mut ks =
                    ActorControllerState::at_for(CharacterRole::Knight, bridge_center, 0.28);
                ks.horse_pos = off_k;
                let mut ps = ActorControllerState::at_for(
                    CharacterRole::Princess,
                    bridge_center + Vec2::new(16.0, 0.0),
                    0.0,
                );
                ps.horse_pos = off_p;
                *interaction.actor_mut(CharacterRole::Knight) = ks;
                *interaction.actor_mut(CharacterRole::Princess) = ps;
            }
            1 => {
                // Solo My Melody Princess front 3/4 inspection on Crown Bridge.
                interaction.phase = InteractionPhase::Idle;
                interaction.local_role = CharacterRole::Princess;
                view.pos = bridge_center;
                view.motion = motion::Motion::at(bridge_center, -0.26);
                view.heading = std::f32::consts::PI + 0.32;
                view.tilt = 0.05;
                view.zoom = 0.62;
                let mut ps =
                    ActorControllerState::at_for(CharacterRole::Princess, bridge_center, -0.26);
                ps.horse_pos = off_p;
                let mut ks = ActorControllerState::at_for(
                    CharacterRole::Knight,
                    bridge_center + Vec2::new(-16.0, 0.0),
                    0.0,
                );
                ks.horse_pos = off_k;
                *interaction.actor_mut(CharacterRole::Princess) = ps;
                *interaction.actor_mut(CharacterRole::Knight) = ks;
            }
            2..=5 | 9 | 10 => {
                let kind = match i {
                    2 => InteractionKind::Greet,
                    3 => InteractionKind::Gift,
                    4 => InteractionKind::Dance,
                    9 => InteractionKind::HighFive,
                    10 => InteractionKind::Cheer,
                    _ => InteractionKind::Protect,
                };
                let half = interaction_pair_spacing(kind) * 0.5;
                let knight_pos = bridge_center - Vec2::X * half;
                let princess_pos = bridge_center + Vec2::X * half;
                interaction.local_role = CharacterRole::Knight;
                let mut ks =
                    ActorControllerState::at_for(CharacterRole::Knight, knight_pos, FRAC_PI_2);
                ks.horse_pos = off_k;
                let mut ps =
                    ActorControllerState::at_for(CharacterRole::Princess, princess_pos, -FRAC_PI_2);
                ps.horse_pos = off_p;
                *interaction.actor_mut(CharacterRole::Knight) = ks;
                *interaction.actor_mut(CharacterRole::Princess) = ps;

                view.pos = bridge_center;
                view.motion = motion::Motion::at(bridge_center, 0.0);
                view.heading = 0.14;
                view.tilt = 0.06;
                view.zoom = 0.83;

                interaction.phase = InteractionPhase::Active {
                    seq: (i + 1) as u32,
                    initiator: CharacterRole::Knight,
                    target: CharacterRole::Princess,
                    kind,
                    elapsed: 0.0,
                    duration: kind.duration_secs(),
                    prop_transferred: false,
                };
            }
            6 | 7 => {
                // Mounted 3/4 inspection on each character's own mount on Crown Bridge.
                let rider = if i == 6 {
                    CharacterRole::Knight
                } else {
                    CharacterRole::Princess
                };
                let other = rider.other();
                interaction.phase = InteractionPhase::Idle;
                interaction.local_role = rider;
                view.pos = bridge_center;
                view.motion = motion::Motion::at(bridge_center, 0.15);
                view.mounted = true;
                view.horse_pos = bridge_center;
                view.horse_heading = 0.15;
                view.heading = std::f32::consts::PI - 1.12;
                view.tilt = 0.08;
                view.zoom = 0.66;

                let mut rider_state = ActorControllerState::at_for(rider, bridge_center, 0.15);
                rider_state.mounted = true;
                rider_state.horse_pos = bridge_center;
                rider_state.horse_heading = 0.15;
                *interaction.actor_mut(rider) = rider_state;

                let mut other_state =
                    ActorControllerState::at_for(other, bridge_center + Vec2::new(-20.0, 0.0), 0.0);
                other_state.horse_pos = bridge_center + Vec2::new(-22.0, 0.0);
                *interaction.actor_mut(other) = other_state;
            }
            8 => {
                // Side-by-side dual-mount inspection: Knight on warhorse & Princess on princess_horse.
                interaction.phase = InteractionPhase::Idle;
                interaction.local_role = CharacterRole::Knight;
                let knight_pos = bridge_center + Vec2::new(-1.15, 0.0);
                let princess_pos = bridge_center + Vec2::new(1.15, 0.0);

                view.pos = bridge_center;
                view.motion = motion::Motion::at(bridge_center, 0.0);
                view.mounted = true;
                view.horse_pos = knight_pos;
                view.horse_heading = 0.12;
                view.heading = std::f32::consts::PI - 0.18;
                view.tilt = 0.06;
                view.zoom = 0.93;

                let mut knight_state =
                    ActorControllerState::at_for(CharacterRole::Knight, knight_pos, 0.12);
                knight_state.mounted = true;
                knight_state.horse_pos = knight_pos;
                knight_state.horse_heading = 0.12;
                *interaction.actor_mut(CharacterRole::Knight) = knight_state;

                let mut princess_state =
                    ActorControllerState::at_for(CharacterRole::Princess, princess_pos, -0.12);
                princess_state.mounted = true;
                princess_state.horse_pos = princess_pos;
                princess_state.horse_heading = -0.12;
                *interaction.actor_mut(CharacterRole::Princess) = princess_state;
            }
            11 => {
                interaction.phase = InteractionPhase::Idle;
                let skiff = &mut view.boats.skiffs[0];
                skiff.pos.y -= 9.;
                skiff.phase = 0.25;
                let skiff = *skiff;
                view.boats.active = Some(0);
                view.pos = skiff.pos;
                view.motion = motion::Motion::at(skiff.pos, skiff.facing);
                view.motion.feet = motion::WATER;
                view.heading = skiff.facing + 0.82;
                view.tilt = -0.10;
                view.zoom = 1.04;
                let mut rower =
                    ActorControllerState::at_for(CharacterRole::Knight, skiff.pos, skiff.facing);
                rower.feet = motion::WATER;
                rower.boat = Some(0);
                rower.phase = skiff.phase;
                rower.horse_pos = off_k;
                *interaction.actor_mut(CharacterRole::Knight) = rower;
            }
            12 | 13 => {
                view.jump(1);
                view.third = false;
                view.pos = if i == 12 {
                    Vec2::new(-5.1, -21.) * PLAN
                } else {
                    Vec2::new(-8.32, -22.6) * PLAN
                };
                view.heading = if i == 12 { -FRAC_PI_2 } else { -1.13 };
                view.tilt = 0.04;
                view.motion = motion::Motion::at(view.pos, view.heading);
                if i == 12 {
                    let index = windows.target(&view, None).expect("Inn street window");
                    windows.set_open(index, true);
                }
            }
            _ => {}
        }
    } else if within == 31 {
        let path = format!("previews/{}.png", SHOTS[i]);
        info!("Capturing character gallery shot: {path}");
        commands
            .spawn(Screenshot::primary_window())
            .observe(save_to_disk(path));
    }
}
