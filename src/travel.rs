//! Point travel uses the same collision surfaces as walking and swimming.
use crate::{
    ground,
    motion::{self, point, Motion, World, WATER},
    View,
};
use bevy::prelude::*;

const WALKABLE: f32 = 0.64;
const TOP: f32 = 320.;

fn standing_height(world: &World, pos: Vec2, start: f32, depth: f32) -> Option<f32> {
    let hit = world.surface.cast(point(pos, start), Vec3::NEG_Y, depth)?;
    if hit.normal.y < WALKABLE || hit.point.y < WATER - 0.1 {
        return None;
    }
    let y = world
        .town
        .stair_height(pos, hit.point.y)
        .unwrap_or(hit.point.y);
    if !motion::wilderness(pos) && (y - ground(pos)).abs() < 0.17 && !world.town.clear_at(pos) {
        return None;
    }
    // Leave space for head and shoulders, and require support on both sides of
    // the stance so a fence, rope or roof finial cannot act as a landing pad.
    if !world
        .surface
        .clear_segment(point(pos, y + 0.46), point(pos, y + 1.64), 0.26)
    {
        return None;
    }
    for side in [Vec2::X, Vec2::NEG_X, Vec2::Y, Vec2::NEG_Y] {
        let foot = point(pos + side * 0.22, y + 0.34);
        let support = world.surface.cast(foot, Vec3::NEG_Y, 0.68)?;
        if support.normal.y < 0.48 {
            return None;
        }
    }
    Some(y)
}

fn destination(view: &View, world: &World, pos: Vec2, picked: Option<f32>) -> Option<Motion> {
    if !pos.is_finite() || !world.surface.ready {
        return None;
    }
    let mut result = Motion::at(pos, view.heading);
    // A map click prefers the street or interior. A 3D pick preserves the
    // selected storey, even when an arcade or bridge spans occupied water.
    let surface = match picked {
        Some(y) => standing_height(world, pos, y + 1.05, 2.65),
        None if motion::wilderness(pos) => standing_height(world, pos, TOP, TOP - WATER + 0.1),
        None => standing_height(world, pos, ground(pos) + 0.4, 0.78)
            .or_else(|| standing_height(world, pos, TOP, TOP - WATER + 0.1)),
    };
    if let Some(height) = surface {
        result.feet = height;
        return Some(result);
    }
    if picked.is_none_or(|y| y < WATER + 0.8)
        && world.lake.contains(pos)
        && world
            .surface
            .clear_segment(point(pos, WATER - 0.8), point(pos, WATER + 0.48), 0.24)
        && view
            .boats
            .skiffs
            .iter()
            .all(|boat| boat.distance_squared(pos) > 1.5 * 1.5)
    {
        result.swim();
        return Some(result);
    }
    None
}

/// Select the closest usable spot, without changing the current pose on failure.
pub fn place(view: &mut View, world: &World, requested: Vec2, picked: Option<f32>) -> bool {
    let mut candidates = std::iter::once(requested).chain(
        [0.55, 1.2, 2.2, 3.6, 5.].into_iter().flat_map(|radius| {
            (0..16).map(move |i| {
                requested + radius * Vec2::from_angle(std::f32::consts::TAU * i as f32 / 16.)
            })
        }),
    );
    let Some((pos, mut motion)) =
        candidates.find_map(|p| destination(view, world, p, picked).map(|m| (p, m)))
    else {
        view.travel_failed = 2.;
        return false;
    };
    if view.aerial {
        view.heading = -view.yaw;
        motion.facing = view.heading;
    }
    view.arrive(pos, motion, 0.08);
    view.waypoint = None;
    view.third = true;
    true
}

pub fn from_ray(view: &mut View, world: &World, ray: Ray3d) -> bool {
    let dir = *ray.direction;
    let distance = if dir.y < -0.0001 {
        ((WATER - ray.origin.y) / dir.y).clamp(0., 3800.)
    } else {
        3800.
    };
    let target = match world.surface.cast(ray.origin, dir, distance) {
        Some(hit) => hit.point,
        None => ray.origin + dir * distance,
    };
    if target.y > TOP || !target.is_finite() {
        view.travel_failed = 2.;
        return false;
    }
    place(view, world, Vec2::new(target.x, -target.z), Some(target.y))
}

/// Exercise the same landing solver and movement code as the player on the
/// loaded GLB, including both directions of the mountain switchbacks.
pub(crate) fn trial(world: &World) {
    use crate::PLAN;
    use motion::{Action, Input};
    let mut view = View::default();
    let route: Vec<[f32; 3]> = serde_json::from_str(include_str!("../art/ridge.json")).unwrap();
    for sign in [1., -1.] {
        let mut pos = Vec2::new(0., if sign > 0. { -149. } else { -226. }) * PLAN;
        let mut walker = Motion::at(pos, 0.);
        for i in 0..route.len() {
            let [x, y, z] = route[if sign > 0. { i } else { route.len() - 1 - i }];
            let next = Vec2::new(x, y) * PLAN;
            let delta = next - pos;
            walker.walk(&mut pos, delta, 1., world);
            assert!(
                pos.distance(next) < 0.06 && (walker.feet - z).abs() < 0.16,
                "Ridge {i}: expected {next:?} at {z}, reached {pos:?} at {}",
                walker.feet
            );
        }
    }
    for (i, (end, out)) in motion::piers().enumerate() {
        let deck = end - out * 1.5;
        assert!(
            place(&mut view, world, deck, None)
                && view.pos.distance(deck) < 0.1
                && view.motion.action == Action::Idle,
            "No landing at pier {i}"
        );
        assert!(
            crate::boat::toggle(&mut view, world),
            "No skiff at pier {i}"
        );
        let berth = view.pos;
        let mut stroke = Input {
            axis: Vec2::Y,
            ..default()
        };
        for _ in 0..90 {
            crate::boat::row(&mut view, &stroke, world, 1. / 60.);
        }
        let released = view.pos;
        assert!(
            (released - berth).dot(out) > 3.,
            "Blocked departure at pier {i}"
        );
        for _ in 0..30 {
            crate::boat::row(&mut view, &Input::default(), world, 1. / 60.);
        }
        assert!(
            (view.pos - released).dot(out) > 0.8,
            "Blocked glide at pier {i}"
        );
        stroke.axis = Vec2::NEG_Y;
        for _ in 0..300 {
            crate::boat::row(&mut view, &stroke, world, 1. / 60.);
            if view.pos.distance(berth) < 0.2 {
                break;
            }
        }
        assert!(view.pos.distance(berth) < 0.2, "Blocked return at pier {i}");
        assert!(
            crate::boat::toggle(&mut view, world) && view.pos.distance(deck) < 0.1,
            "Cannot land at pier {i}"
        );
        let mut pos = end + out * 1.15;
        let mut swimmer = Motion::at(pos, (-out.x).atan2(-out.y));
        swimmer.swim();
        let mut input = Input {
            grip: true,
            facing: -out,
            wish: -out,
            axis: Vec2::Y,
            ..default()
        };
        for _ in 0..225 {
            swimmer.advance(&mut pos, &input, world, 1. / 60.);
            input.grip = false;
            if swimmer.action == Action::Idle {
                break;
            }
        }
        assert!(
            swimmer.action == Action::Idle && swimmer.feet.abs() < 0.1,
            "Ladder {i}: {:?} at {pos:?}",
            swimmer.action
        );
    }
    for (x, y) in [
        (61., -42.),
        (520., 60.),
        (-510., 60.),
        (0., -630.),
        (1300., 0.),
    ] {
        assert!(
            place(&mut view, world, Vec2::new(x, y) * PLAN, None)
                && view.motion.action == Action::Swim
        );
    }
    for angle in 0..8 {
        let bearing = Vec2::from_angle(angle as f32 * std::f32::consts::FRAC_PI_4);
        // Find a usable beach in each sector, then cross the edge of the
        // swim mask in both directions without a teleport or forced pose.
        let ashore = (0..16).any(|i| {
            let direction = Vec2::from_angle(i as f32 * 0.04).rotate(bearing);
            let Some(edge) = (3650..4400)
                .map(|n| direction * (n as f32 * 0.25))
                .find(|p| !world.lake.contains(*p))
            else {
                return false;
            };
            let mut pos = edge - direction * 0.6;
            let mut player = Motion::at(pos, 0.);
            player.swim();
            let input = Input {
                facing: direction,
                wish: direction,
                ..default()
            };
            for _ in 0..28 {
                player.advance(&mut pos, &input, world, 1. / 30.);
            }
            if player.action != Action::Walk || player.feet < WATER {
                return false;
            }
            for _ in 0..54 {
                player.advance(
                    &mut pos,
                    &Input {
                        facing: -direction,
                        wish: -direction,
                        ..default()
                    },
                    world,
                    1. / 30.,
                );
            }
            player.action == Action::Swim && world.lake.contains(pos)
        });
        assert!(ashore, "No accessible Alpine beach in sector {angle}");
        let summit = (990..1210)
            .step_by(4)
            .filter_map(|r| {
                let p = bearing * (r as f32 * PLAN);
                world.surface.cast(point(p, TOP), Vec3::NEG_Y, TOP)
            })
            .max_by(|a, b| a.point.y.total_cmp(&b.point.y))
            .unwrap();
        let ray = Ray3d::new(summit.point.with_y(TOP), Dir3::NEG_Y);
        assert!(
            from_ray(&mut view, world, ray) && view.motion.feet > 80.,
            "Mountain {angle} failed at {:?}",
            summit.point
        );
        let before = view.pos;
        view.motion.walk(&mut view.pos, bearing * 0.2, 1., world);
        assert!(view.pos.distance(before) > 0.1 && view.motion.feet > 80.);
    }
    let before = view.pos;
    assert!(!from_ray(
        &mut view,
        world,
        Ray3d::new(Vec3::Y * TOP, Dir3::Y)
    ));
    assert_eq!(view.pos, before);
    info!("Ridge round trip, all pier ladders and skiff round trips, open water and mountain landings verified");
}
