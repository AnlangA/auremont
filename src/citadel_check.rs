//! Continuous routes through the High Citadel, checked by the in-game gallery.
use crate::{
    casement::Windows,
    motion::{point, Action, Motion, World},
    View, PLAN,
};
use bevy::prelude::*;

const TERRACE: f32 = 25.;
const LEVELS: [f32; 8] = [0., 5.64, 11.55, 16.8, 22.2, 27.4, 32.6, 37.8];

fn site(x: f32, y: f32) -> Vec2 {
    Vec2::new(x, y + 139.) * PLAN
}

fn round_trip(world: &World, path: &[[f32; 3]]) {
    let mut pos = site(path[0][0], path[0][1]);
    let mut actor = Motion::at(pos, 0.);
    for &[x, y, level] in path.iter().skip(1).chain(path.iter().rev().skip(1)) {
        let target = site(x, y);
        let delta = target - pos;
        actor.walk(&mut pos, delta, 1., world);
        assert!(
            actor.action != Action::Fall
                && pos.distance(target) < 0.08
                && (actor.feet - TERRACE - level).abs() < 0.16,
            "Citadel path to ({x}, {y}, {level}) blocked at ({:.2}, {:.2}, {:.2})",
            pos.x / PLAN,
            pos.y / PLAN - 139.,
            actor.feet - TERRACE
        );
    }
}

pub(crate) fn trial(world: &World) {
    for s in [-1., 1.] {
        // Clear the inward sweep of the main doors before turning into the aisles.
        let mut bells = vec![
            [0., -24., 0.],
            [0., -22.3, 0.],
            [s * 6., -22.3, 0.],
            [s * 6., -23.25, 0.],
        ];
        let mut nave = bells.clone();
        nave.extend([[s * 10.86, -23.25, 0.], [s * 10.86, -9.72, LEVELS[1]]]);
        for i in 0..8 {
            let northbound = i % 2 == 0;
            let x = s * if northbound { 22.15 } else { 24.33 };
            let (a, b) = if northbound {
                (-23.25, -14.17)
            } else {
                (-14.17, -23.25)
            };
            let floor = LEVELS[i];
            let top = if s < 0. { 43.82 } else { 40.71 };
            bells.push([x, a, floor]);
            bells.push([x, b, LEVELS.get(i + 1).copied().unwrap_or(top)]);
        }
        round_trip(world, &bells);

        for i in 1..LEVELS.len() - 1 {
            let x = s * if i % 2 == 1 { 10.18 } else { 12.46 };
            let (a, b) = if i % 2 == 1 {
                (-9.72, 1.92)
            } else {
                (1.92, -9.72)
            };
            let level = LEVELS[i + 1];
            nave.push([x, a, LEVELS[i]]);
            nave.push([x, b, level]);
            if (22.2..=32.6).contains(&level) {
                // Take the inner aisle around the stairwell and cross into the belfry.
                nave.extend([
                    [s * 8., b, level],
                    [s * 8., -18.71, level],
                    [s * 20.15, -18.71, level],
                    [s * 8., -18.71, level],
                    [s * 8., b, level],
                    [x, b, level],
                ]);
            }
        }
        nave.extend([
            [0., -10., 37.8],
            [0., -0.6, 37.8],
            [-1.2, -0.6, 37.8],
            [-1.2, 9.8, 43.25],
            [1.2, 9.8, 43.25],
            [1.2, -0.6, 48.75],
            [-1.2, -0.6, 48.75],
            [-1.2, 9.8, 54.25],
        ]);
        round_trip(world, &nave);
    }
    info!("High Citadel: gate to both belfries, three cross passages per side and the lantern, both ways");
}

/// Measure sightlines from inside before opening the shutters, then repeat
/// after the animated geometry has settled. The second pass closes them.
pub(crate) fn windows(world: &World, windows: &mut Windows, opening: bool) {
    let mut viewer = View {
        aerial: false,
        ..default()
    };
    let mut check = |x: f32, y: f32, level: f32, outward: Vec2| {
        let expected = site(x, y);
        viewer.pos = expected - outward * 3.25;
        viewer.heading = outward.x.atan2(outward.y);
        viewer.motion.feet = TERRACE + level;
        let id = windows
            .target(&viewer, None)
            .expect("High Citadel window within reach");
        let (center, _, _) = windows.threshold(id);
        assert!(
            center.distance(expected) < 0.25,
            "Targeted W{id} instead of window at ({x}, {y}, {level})"
        );
        let origin = point(viewer.pos, viewer.motion.eye());
        let hit = world.surface.cast(origin, point(outward, 0.), 3.7);
        assert_eq!(
            hit.is_some(),
            opening,
            "W{id} at ({x}, {y}, {level}), obstruction {hit:?}"
        );
        windows.set_open(id, opening);
    };
    for s in [-1., 1.] {
        for floor in LEVELS {
            check(s * 18.97, -25.962, floor, Vec2::NEG_Y);
        }
        for floor in [22.2, 27.4] {
            check(s * 15.547, 6.56, floor, Vec2::X * s);
        }
    }
    check(0., -4.702, 43.25, Vec2::NEG_Y);
}
