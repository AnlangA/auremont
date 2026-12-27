//! Pilotable lake skiffs. Positions are east/north metres, yaw clockwise from north.
use crate::{
    motion::{piers, point, Action, Input, Motion, World, WATER},
    View, PLAN,
};
pub use auremont_proto::BOAT_COUNT as COUNT;
use bevy::{prelude::*, transform::TransformSystem};
use std::f32::consts::TAU;

pub struct BoatPlugin;

impl Plugin for BoatPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(
            PostUpdate,
            (bind_parts, position_parts)
                .chain()
                .before(TransformSystem::TransformPropagate),
        );
    }
}

/// Feathered oars at the end of the recovery, clear of the water.
pub const REST: f32 = 0.75;

#[derive(Clone, Copy, Debug)]
pub struct Skiff {
    pub pos: Vec2,
    pub facing: f32,
    pub phase: f32,
    /// Signed speed along the keel. Negative when backing water.
    pub speed: f32,
    pub remote: bool,
}

#[derive(Debug)]
pub struct Fleet {
    pub skiffs: [Skiff; COUNT],
    pub active: Option<usize>,
    boarding_pos: Vec2,
    boarded_from_water: bool,
}

impl Default for Fleet {
    fn default() -> Self {
        // Same manifest as art/flotilla.py. IDs are stable across the GLB and wire protocol.
        let berths: [[f32; 3]; COUNT] =
            serde_json::from_str(include_str!("../art/skiffs.json")).expect("Skiff berths");
        Self {
            skiffs: berths.map(|[x, y, facing]| Skiff {
                pos: Vec2::new(x, y) * PLAN,
                facing,
                phase: REST,
                speed: 0.,
                remote: false,
            }),
            active: None,
            boarding_pos: Vec2::ZERO,
            boarded_from_water: false,
        }
    }
}

impl Fleet {
    pub fn leave(&mut self) {
        if let Some(id) = self.active.take() {
            self.skiffs[id].speed = 0.;
            self.skiffs[id].phase = REST;
        }
    }
}

fn bow(facing: f32) -> Vec2 {
    Vec2::new(facing.sin(), facing.cos())
}

impl Skiff {
    pub(crate) fn blade_tip(self, side: f32) -> Vec3 {
        oar(self, side).transform_point(Vec3::X * (1.95 * side))
    }

    // Squared distance to a capsule spine covering the keel from stern to bow.
    pub(crate) fn distance_squared(&self, p: Vec2) -> f32 {
        let forward = bow(self.facing);
        let d = p - self.pos;
        (d - forward * d.dot(forward).clamp(-1.48, 1.63)).length_squared()
    }

    /// Check the hull, oar sweep and seated passenger against shore, other skiffs
    /// and low arches. The lake mask alone only covers a swimmer's head height.
    fn fits(&self, fleet: &Fleet, world: &World) -> bool {
        let forward = bow(self.facing);
        let side = forward.perp();
        for (along, width) in [
            (-2.35, 0.45),
            (-1.55, 0.79),
            (0., 0.94),
            (1.4, 0.76),
            (2.55, 0.12),
        ] {
            let station = self.pos + forward * along;
            for offset in [-width, 0., width] {
                if !world.lake.contains(station + side * offset) {
                    return false;
                }
            }
        }
        for (id, other) in fleet.skiffs.iter().enumerate() {
            if Some(id) == fleet.active || other.pos.distance_squared(self.pos) > 6. * 6. {
                continue;
            }
            if [-1.48, 0., 1.63].iter().any(|&t| {
                other.distance_squared(self.pos + forward * t) < 2. * 2.
                    || self.distance_squared(other.pos + bow(other.facing) * t) < 2. * 2.
            }) {
                return false;
            }
        }
        if !world.surface.ready {
            return true;
        }
        let lock = self.pos - forward * 0.34;
        world.surface.clear_segment(
            point(self.pos - forward * 1.48, WATER + 0.48),
            point(self.pos + forward * 1.63, WATER + 0.48),
            0.94,
        ) && world.surface.clear_segment(
            point(lock - side * 2.80, WATER + 0.39),
            point(lock + side * 2.80, WATER + 0.39),
            0.24,
        ) && !world
            .surface
            .overlaps_sphere(point(self.pos, WATER + 1.40), 0.41)
    }
}

fn landing(pos: Vec2) -> Option<Vec2> {
    piers().find_map(|(end, out)| {
        let d = pos - end;
        (d.length_squared() <= 5.5 * 5.5 && d.dot(out) > 0.).then_some(end - out * 1.5)
    })
}

fn available(v: &View) -> Option<usize> {
    if v.mounted || v.aerial {
        return None;
    }
    let deck = matches!(v.motion.action, Action::Idle | Action::Walk | Action::Run)
        && v.motion.feet.abs() < 0.4
        && piers().any(|(end, out)| {
            let offset = v.pos - end;
            (-3.0..=0.3).contains(&offset.dot(out)) && offset.perp_dot(out).abs() < 2.75
        });
    if !deck && v.motion.action != Action::Swim {
        return None;
    }
    v.boats
        .skiffs
        .iter()
        .enumerate()
        .filter(|(_, b)| {
            !b.remote
                && if deck {
                    landing(b.pos).is_some_and(|q| q.distance(v.pos) < 3.5)
                } else {
                    b.distance_squared(v.pos) < 2.2 * 2.2
                }
        })
        .min_by(|(_, a), (_, b)| {
            a.pos
                .distance_squared(v.pos)
                .total_cmp(&b.pos.distance_squared(v.pos))
        })
        .map(|(i, _)| i)
}

pub fn hint(v: &View) -> Option<[&'static str; 2]> {
    if v.boats.active.is_some() {
        return Some(if landing(v.pos).is_some() {
            [
                "W/S 划船 · 松开滑行 · A/D 转向 · E 靠岸",
                "W/S Row · Release to glide · A/D Steer · E Land",
            ]
        } else {
            [
                "W/S 划船 · 松开滑行 · A/D 转向 · E 下水",
                "W/S Row · Release to glide · A/D Steer · E Swim",
            ]
        });
    }
    available(v).map(|_| {
        [
            "[ E ]  上船    W/S 划船    A/D 转向",
            "[ E ]  Board skiff    W/S Row    A/D Steer",
        ]
    })
}

fn take_seat(v: &mut View, boat: Skiff) {
    v.pos = boat.pos;
    v.motion.feet = WATER;
    v.motion.facing = boat.facing;
    v.motion.phase = boat.phase;
    v.motion.speed = boat.speed.abs();
}

fn step_off(v: &mut View, pos: Vec2, swim: bool) {
    v.boats.leave();
    v.auto_walk = false;
    v.pos = pos;
    v.motion = Motion::at(pos, v.heading);
    if swim {
        v.motion.swim();
    }
}

/// Resolve a simultaneous multiplayer boarding claim before applying the
/// incoming authoritative pose. The losing player stays by the original berth.
pub fn eject(v: &mut View) {
    // Return to a position already known to be valid even in narrow channels.
    step_off(v, v.boats.boarding_pos, v.boats.boarded_from_water);
}

pub fn toggle(v: &mut View, world: &World) -> bool {
    if let Some(id) = v.boats.active {
        if let Some(pos) = landing(v.pos) {
            step_off(v, pos, false);
            return true;
        }
        let forward = bow(v.boats.skiffs[id].facing);
        for (side, along) in [(1.55, 0.7), (-1.55, 0.7), (0., -3.1), (0., 3.3)] {
            let pos = v.pos + forward.perp() * side + forward * along;
            if world.lake.contains(pos)
                && v.boats
                    .skiffs
                    .iter()
                    .all(|b| b.distance_squared(pos) > 1.3 * 1.3)
                && (!world.surface.ready || !world.surface.overlaps_sphere(point(pos, WATER), 0.4))
            {
                step_off(v, pos, true);
                return true;
            }
        }
        return false;
    }
    let Some(id) = available(v) else { return false };
    let boat = v.boats.skiffs[id];
    v.boats.active = Some(id);
    v.boats.boarding_pos = v.pos;
    v.boats.boarded_from_water = v.motion.action == Action::Swim;
    v.auto_walk = false;
    v.third = true;
    v.heading = boat.facing;
    v.tilt = -0.16;
    v.motion = Motion::default();
    take_seat(v, boat);
    true
}

/// Keep the baked water grid independent of the skiffs' changing positions.
pub fn avoid_hulls(v: &mut View, previous: Vec2) {
    if v.motion.action != Action::Swim {
        return;
    }
    for boat in &v.boats.skiffs {
        let distance = boat.distance_squared(v.pos);
        if distance < 1.20 * 1.20 && distance < boat.distance_squared(previous) {
            v.pos = previous;
            v.motion.speed = 0.;
            return;
        }
    }
}

pub fn row(v: &mut View, input: &Input, world: &World, dt: f32) {
    let Some(id) = v.boats.active else { return };
    let mut boat = v.boats.skiffs[id];
    let turn = input.axis.x;
    let thrust = input.axis.y;
    let cadence = if input.run { 1.04 } else { 0.70 };
    if turn != 0. || thrust != 0. {
        let direction = if thrust < 0. { -1. } else { 1. };
        boat.phase = (boat.phase + direction * dt * cadence).rem_euclid(1.);
    } else {
        // Finish the recovery without snapping the wrists or leaving the blades underwater.
        let delta = (REST - boat.phase + 0.5).rem_euclid(1.) - 0.5;
        boat.phase = (boat.phase + delta.clamp(-dt, dt)).rem_euclid(1.);
    }
    let speed = if input.run { 6.2 } else { 3.8 };
    let target = speed * thrust * if thrust < 0. { 0.58 } else { 1. };
    let drive = (boat.phase * TAU).sin().max(0.);
    let response = if thrust == 0. {
        // Coast through the recovery stroke, then settle firmly at the berth.
        0.85 + 0.85 / (1. + boat.speed.abs())
    } else {
        0.55 + drive * 4.1
    };
    boat.speed += (target - boat.speed) * (1. - (-dt * response).exp());
    if boat.speed.abs() < 0.02 && thrust == 0. {
        boat.speed = 0.;
    }
    // Evaluate yaw separately so that reversing away from a wall always works.
    // Substeps are shorter than one cell of the lake mask, even at sprint speed.
    let steps = ((boat.speed.abs() + 3. * turn.abs()) * dt / 0.18)
        .ceil()
        .max(1.) as usize;
    let step = dt / steps as f32;
    for _ in 0..steps {
        if turn != 0. {
            let yaw = turn * step * (0.96 + 0.49 * drive);
            let turned = Skiff {
                facing: boat.facing + yaw,
                ..boat
            };
            if turned.fits(&v.boats, world) {
                boat = turned;
                v.heading += yaw;
            }
        }
        if boat.speed != 0. {
            let next = Skiff {
                pos: boat.pos + bow(boat.facing) * (step * boat.speed),
                ..boat
            };
            if next.fits(&v.boats, world) {
                boat = next;
            } else {
                boat.speed = 0.;
            }
        }
    }
    v.boats.skiffs[id] = boat;
    take_seat(v, boat);
}

pub fn seat(pos: Vec2, facing: f32) -> Transform {
    Transform::from_translation(point(pos, WATER + 0.42))
        .with_rotation(Quat::from_rotation_y(-facing))
}

fn lock(side: f32) -> Vec3 {
    Vec3::new(side * 0.92, 0.15, 0.34)
}

/// In seat coordinates, +Z aft. Match the baked hand targets while keeping the
/// length from the thole pin to the grip fixed through the entire stroke.
pub fn grip_local(phase: f32, side: f32) -> Vec3 {
    let (s, c) = (phase * TAU).sin_cos();
    let dy = 0.155 + 0.132 * s;
    let dz = 0.21 * c;
    let dx = (0.76_f32.powi(2) - dy * dy - dz * dz).sqrt();
    lock(side) + Vec3::new(-side * dx, dy, dz)
}

fn oar(boat: Skiff, side: f32) -> Transform {
    let seat = seat(boat.pos, boat.facing);
    let shaft = (lock(side) - grip_local(boat.phase, side)).normalize();
    let swing = Quat::from_rotation_arc(Vec3::X * side, shaft);
    let feather = (-(boat.phase * TAU).sin() * 3.).clamp(0., 1.);
    let roll = Quat::from_rotation_x(side * feather * 1.43);
    Transform::from_translation(seat.transform_point(lock(side)))
        .with_rotation(seat.rotation * swing * roll)
}

#[derive(Component)]
struct BoatPart {
    id: usize,
    side: f32,
}

fn bind_parts(
    mut commands: Commands,
    nodes: Query<(Entity, &Name), (Added<Name>, Without<Mesh3d>)>,
) {
    for (entity, name) in &nodes {
        let Some((id, part)) = name.strip_prefix("Skiff_").and_then(|s| s.split_once('_')) else {
            continue;
        };
        let Ok(id) = id.parse::<usize>() else {
            continue;
        };
        let side = match part {
            "Hull" => 0.,
            "L" => -1.,
            "R" => 1.,
            _ => continue,
        };
        if id < COUNT {
            commands.entity(entity).insert(BoatPart { id, side });
        }
    }
}

fn position_parts(view: Res<View>, time: Res<Time>, mut parts: Query<(&BoatPart, &mut Transform)>) {
    for (part, mut transform) in &mut parts {
        let boat = view.boats.skiffs[part.id];
        let mut next = if part.side == 0. {
            Transform::from_translation(point(boat.pos, WATER))
                .with_rotation(Quat::from_rotation_y(-boat.facing))
        } else {
            oar(boat, part.side)
        };
        // Use the same tide for all three pieces, with a different phase per hull.
        if view.boats.active != Some(part.id) && !boat.remote {
            next.translation.y += 0.018 * (time.elapsed_secs() * 2.1 + part.id as f32).sin();
        }
        transform.set_if_neq(next);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{motion::Lake, surface::Surface, Town};

    #[test]
    fn launch_from_each_pier_land_or_swim_and_reboard() {
        let world = World {
            town: &Town::new(r#"{"blocks":[],"doors":[]}"#),
            surface: &Surface::default(),
            lake: &Lake(std::fs::read("assets/lake.bin").unwrap()),
        };
        let mut used = std::collections::HashSet::new();
        for (end, out) in piers() {
            let mut v = View {
                aerial: false,
                pos: end - out * 1.5,
                ..default()
            };
            let start = v.pos;
            let id = available(&v).expect("Every pier needs a skiff");
            assert!(used.insert(id), "Two piers share skiff {id}");
            v.boats.skiffs[id].remote = true;
            assert!(!toggle(&mut v, &world));
            v.boats.skiffs[id].remote = false;
            assert!(toggle(&mut v, &world));
            let berth = v.pos;
            assert_eq!(v.motion.feet, WATER);
            assert!(toggle(&mut v, &world));
            assert!(v.pos.distance(start) < 0.5);
            assert_eq!(v.motion.action, Action::Idle);
            assert!(toggle(&mut v, &world));
            let forward = Input {
                axis: Vec2::Y,
                ..default()
            };
            for _ in 0..120 {
                row(&mut v, &forward, &world, 1. / 60.);
            }
            let release = v.pos;
            let speed = v.motion.speed;
            for _ in 0..30 {
                row(&mut v, &Input::default(), &world, 1. / 60.);
            }
            assert!(
                (v.pos - release).dot(out) > 0.8 && v.motion.speed < speed,
                "Glide at skiff {id}"
            );
            let parked = v.pos;
            assert!(parked.distance(berth) > 4.);
            assert!(toggle(&mut v, &world));
            assert_eq!(v.motion.action, Action::Swim);
            assert_eq!(v.boats.skiffs[id].pos, parked);
            let swimmer = v.pos;
            v.pos = parked;
            avoid_hulls(&mut v, swimmer);
            assert_eq!(v.pos, swimmer);
            assert!(toggle(&mut v, &world));
            eject(&mut v);
            assert_eq!(v.motion.action, Action::Swim);
            assert_eq!(v.pos, swimmer);
            assert!(toggle(&mut v, &world));
            assert_eq!(v.pos, parked);
            assert_eq!(v.motion.phase, REST);
            v.jump(0);
            assert_eq!(v.boats.active, None);
            assert_eq!(v.boats.skiffs[id].pos, parked);
        }
    }

    #[test]
    fn stops_at_shore_and_can_back_away() {
        let mut v = View::default();
        v.jump(28);
        let mut lake = Lake(vec![255; 5120 * 5120 / 8]);
        // A single dry row crossing the whole lake. Sprint substeps must catch it.
        let shore = -34.;
        let row_start = ((shore + 640.) * 4.) as usize * (5120 / 8);
        lake.0[row_start..row_start + 5120 / 8].fill(0);
        let world = World {
            town: &Town::new(r#"{"blocks":[],"doors":[]}"#),
            surface: &Surface::default(),
            lake: &lake,
        };
        assert!(toggle(&mut v, &world));
        let mut drive = Input {
            axis: Vec2::Y,
            run: true,
            ..default()
        };
        for _ in 0..80 {
            row(&mut v, &drive, &world, 0.068);
        }
        assert!((shore + 2.55..shore + 3.1).contains(&v.pos.y));
        assert_eq!(v.motion.speed, 0.);
        let stopped = v.pos;
        drive.axis = Vec2::NEG_Y;
        for _ in 0..25 {
            row(&mut v, &drive, &world, 0.068);
        }
        assert!(v.pos.y > stopped.y + 2.);
        for _ in 0..70 {
            row(&mut v, &Input::default(), &world, 0.068);
        }
        assert_eq!(v.motion.speed, 0.);
        assert!((v.motion.phase - REST).abs() < 0.0001);
    }

    #[test]
    fn actual_oar_handles_meet_grips_and_blades_dip() {
        let mut skiff = Fleet::default().skiffs[5];
        for side in [-1., 1.] {
            for i in 0..60 {
                skiff.phase = i as f32 / 60.;
                let grip =
                    seat(skiff.pos, skiff.facing).transform_point(grip_local(skiff.phase, side));
                let handle = oar(skiff, side).transform_point(Vec3::X * (-0.76 * side));
                assert!(grip.distance(handle) < 0.001);
            }
            skiff.phase = 0.25;
            assert!(skiff.blade_tip(side).y < WATER - 0.08);
            skiff.phase = REST;
            assert!(skiff.blade_tip(side).y > WATER + 0.35);
        }
    }
}
