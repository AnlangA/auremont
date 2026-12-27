//! Collision and interaction in the Blender XY ground plane, in meters.
use bevy::prelude::*;
use serde::Deserialize;
use std::{
    collections::HashMap,
    f32::consts::{FRAC_PI_2, PI},
};

const RADIUS: f32 = 0.28;
const HALF_THICKNESS: f32 = 0.06;
const SKIN: f32 = 0.0001;
const REACH: f32 = 3.2;
const GRID_SIZE: f32 = 4.0;

#[derive(Default)]
struct Cell {
    blocks: Vec<usize>,
    doors: Vec<usize>,
    stairs: Vec<usize>,
}

fn cell_at(pos: Vec2) -> IVec2 {
    (pos / GRID_SIZE).floor().as_ivec2()
}

#[derive(Resource)]
pub struct Town {
    pub doors: Vec<Door>,
    blocks: Vec<Block>,
    stairs: Vec<Flight>,
    grid: HashMap<IVec2, Cell>,
}

/// A flight begins at the bottom riser. Overlapping flights in a stairwell
/// share XY coordinates, so the approach height selects the correct storey.
struct Flight {
    start: Vec2,
    uphill: Vec2,
    base: f32,
    width: f32,
    run: f32,
    rise: f32,
}

impl Flight {
    fn height(&self, pos: Vec2, feet: f32) -> Option<f32> {
        let offset = pos - self.start;
        let along = offset.dot(self.uphill);
        if along < 0. || along > self.run || self.uphill.perp_dot(offset).abs() > self.width * 0.5 {
            return None;
        }
        // Follow the pitch through the middle of each tread, so walking does
        // not jerk the camera or lose contact between closely spaced steps.
        let height = self.base + self.rise * along / self.run;
        ((height - feet).abs() <= 0.34).then_some(height)
    }
}

#[derive(Deserialize)]
pub struct Door {
    pub key: String,
    pub label: String,
    pub x: f32,
    pub y: f32,
    pub z: f32,
    pub a: f32,
    pub w: f32,
    pub double: bool,
    /// Target of the current swing.
    #[serde(skip)]
    pub open: bool,
    /// Angular fraction of a quarter-turn, including easing.
    #[serde(skip)]
    pub amount: f32,
}

struct Block {
    center: Vec2,
    half: Vec2,
    axis: Vec2,
    bounds: Vec2,
}

impl Block {
    fn new([x, y, width, depth, angle]: [f32; 5]) -> Self {
        let half = Vec2::new(width, depth) * 0.5;
        let axis = Vec2::from_angle(angle);
        let bounds = half.x * axis.abs() + half.y * axis.perp().abs() + Vec2::splat(RADIUS);
        Self {
            center: Vec2::new(x, y),
            half,
            axis,
            bounds,
        }
    }

    /// Project back to the closest point outside a rounded rectangle.
    fn push(&self, pos: Vec2) -> Option<Vec2> {
        let offset = pos - self.center;
        if offset.abs().cmpgt(self.bounds).any() {
            return None;
        }
        let local = Vec2::new(self.axis.dot(offset), self.axis.perp_dot(offset));
        let outward = local - local.clamp(-self.half, self.half);
        let d2 = outward.length_squared();
        if d2 >= RADIUS * RADIUS {
            return None;
        }
        let push = if d2 > 0.0 {
            outward * ((RADIUS + SKIN) / d2.sqrt() - 1.0)
        } else {
            // Support recovery from a spawn inside a wall.
            let edge = self.half - local.abs();
            if edge.x < edge.y {
                Vec2::X * local.x.signum() * (edge.x + RADIUS + SKIN)
            } else {
                Vec2::Y * local.y.signum() * (edge.y + RADIUS + SKIN)
            }
        };
        Some(self.axis.rotate(push))
    }
}

impl Door {
    fn center(&self) -> Vec2 {
        Vec2::new(self.x, self.y)
    }

    fn local(&self, pos: Vec2) -> Vec2 {
        Vec2::from_angle(-self.a).rotate(pos - self.center())
    }

    fn length(&self) -> f32 {
        if self.double {
            self.w * 0.5
        } else {
            self.w
        }
    }

    // Reflect the right leaf across the door's local Y axis.
    fn sides(&self) -> &'static [f32] {
        if self.double {
            &[1., -1.]
        } else {
            &[1.]
        }
    }

    fn leaf(&self, side: f32) -> Block {
        let angle = side * self.amount * FRAC_PI_2;
        let hinge = Vec2::X * (-side * self.w * 0.5);
        let half = Vec2::from_angle(angle) * (side * self.length() * 0.5);
        let center = self.center() + Vec2::from_angle(self.a).rotate(hinge + half);
        Block::new([
            center.x,
            center.y,
            self.length(),
            2.0 * HALF_THICKNESS,
            self.a + angle,
        ])
    }

    /// A leaf's center line sweeps out a circular sector. Its closest point
    /// is on the ray nearest the player, clamped to the length of the leaf.
    fn clear_to(&self, pos: Vec2, target: f32) -> bool {
        let local = self.local(pos);
        let lo = self.amount.min(target) * FRAC_PI_2;
        let hi = self.amount.max(target) * FRAC_PI_2;
        self.sides().iter().all(|&side| {
            let p = Vec2::new(local.x * side + self.w * 0.5, local.y);
            let ray = Vec2::from_angle(p.y.atan2(p.x).clamp(lo, hi));
            let closest = ray * p.dot(ray).clamp(0., self.length());
            p.distance(closest) >= RADIUS + HALF_THICKNESS - SKIN
        })
    }
}

impl Town {
    pub fn new(json: &str) -> Self {
        #[derive(Deserialize)]
        struct Layout {
            blocks: Vec<[f32; 5]>,
            doors: Vec<Door>,
            #[serde(default)]
            stairs: Vec<[f32; 7]>,
        }
        let layout: Layout = serde_json::from_str(json).expect("Invalid town layout");
        let blocks: Vec<_> = layout.blocks.into_iter().map(Block::new).collect();
        let mut grid = HashMap::<IVec2, Cell>::new();
        let mut index = |center: Vec2, bounds: Vec2, id: usize, door: bool| {
            let lo = cell_at(center - bounds);
            let hi = cell_at(center + bounds);
            for y in lo.y..=hi.y {
                for x in lo.x..=hi.x {
                    let cell = grid.entry(IVec2::new(x, y)).or_default();
                    if door {
                        cell.doors.push(id)
                    } else {
                        cell.blocks.push(id)
                    }
                }
            }
        };
        // Walls include the walker's radius. Index each door's entire swing
        // once, then test the moving leaf only against nearby walkers.
        for (i, b) in blocks.iter().enumerate() {
            index(b.center, b.bounds, i, false);
        }
        for (i, d) in layout.doors.iter().enumerate() {
            let extent = (0.5 * d.w).hypot(d.length()) + RADIUS + HALF_THICKNESS;
            index(d.center(), Vec2::splat(extent), i, true);
        }
        let mut stairs = Vec::with_capacity(layout.stairs.len());
        for [x, y, base, angle, width, run, rise] in layout.stairs {
            let start = Vec2::new(x, y);
            let uphill = Vec2::from_angle(angle).perp();
            let end = start + uphill * run;
            let margin = Vec2::splat(width * 0.5);
            let lo = cell_at(start.min(end) - margin);
            let hi = cell_at(start.max(end) + margin);
            for y in lo.y..=hi.y {
                for x in lo.x..=hi.x {
                    grid.entry(IVec2::new(x, y))
                        .or_default()
                        .stairs
                        .push(stairs.len());
                }
            }
            stairs.push(Flight {
                start,
                uphill,
                base,
                width,
                run,
                rise,
            });
        }
        Self {
            blocks,
            doors: layout.doors,
            stairs,
            grid,
        }
    }

    pub fn stair_height(&self, pos: Vec2, feet: f32) -> Option<f32> {
        self.grid
            .get(&cell_at(pos))?
            .stairs
            .iter()
            .filter_map(|&index| self.stairs[index].height(pos, feet))
            .min_by(|a, b| (a - feet).abs().total_cmp(&(b - feet).abs()))
    }

    pub(crate) fn clear_at(&self, pos: Vec2) -> bool {
        self.grid.get(&cell_at(pos)).is_none_or(|cell| {
            cell.blocks
                .iter()
                .all(|&id| self.blocks[id].push(pos).is_none())
                && cell.doors.iter().all(|&id| {
                    let door = &self.doors[id];
                    door.sides()
                        .iter()
                        .all(|&side| door.leaf(side).push(pos).is_none())
                })
        })
    }

    pub fn slide(&self, mut pos: Vec2, delta: Vec2) -> Vec2 {
        // Keep each step shorter than the player's radius, even on a long frame.
        let count = (delta.length() / (RADIUS * 0.4)).ceil().max(1.) as usize;
        let step = delta / count as f32;
        for _ in 0..count {
            let mut next = pos + step;
            // Several contact normals may apply together at a jamb or corner.
            for _ in 0..5 {
                let Some(cell) = self.grid.get(&cell_at(next)) else {
                    pos = next;
                    break;
                };
                let mut hit = false;
                for &id in &cell.blocks {
                    if let Some(push) = self.blocks[id].push(next) {
                        next += push;
                        hit = true;
                    }
                }
                for &id in &cell.doors {
                    let door = &self.doors[id];
                    for &side in door.sides() {
                        if let Some(push) = door.leaf(side).push(next) {
                            next += push;
                            hit = true;
                        }
                    }
                }
                if !hit {
                    pos = next;
                    break;
                }
            }
        }
        pos
    }

    /// Interact with the doorway from either side. Aim at the opening or
    /// the nearby edge of a wide gate, including when the leaves are open.
    pub fn near(&self, pos: Vec2, forward: Vec2) -> Option<usize> {
        let forward = forward.normalize_or_zero();
        self.doors
            .iter()
            .enumerate()
            .filter_map(|(i, door)| {
                let local = door.local(pos);
                let half = door.w * 0.5;
                if local.x.abs() > half + 0.8 {
                    return None;
                }
                let nearest = Vec2::new(local.x.clamp(-half, half), 0.0);
                let distance = local.distance(nearest);
                // The player must still be able to close a monumental gate
                // after stepping clear of its inward swing.
                if distance > REACH.max(door.length() + 0.65) {
                    return None;
                }
                let aim = Vec2::from_angle(-door.a).rotate(forward);
                let alignment = aim
                    .dot((nearest - local).normalize_or_zero())
                    .max(aim.dot(-local.normalize_or_zero()));
                (distance < 0.55 || alignment > 0.35).then_some((i, distance - alignment * 0.5))
            })
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(i, _)| i)
    }

    /// Return false if the player must stand clear before swinging the leaf.
    pub fn toggle(&mut self, index: usize, pos: Vec2) -> bool {
        let door = &mut self.doors[index];
        let target = if door.open { 0. } else { 1. };
        if !door.clear_to(pos, target) {
            return false;
        }
        door.open = !door.open;
        true
    }

    pub fn tick(&mut self, dt: f32, pos: Vec2) {
        for door in &mut self.doors {
            let target = if door.open { 1. } else { 0. };
            if door.amount == target {
                continue;
            }
            // Recover phase from the angular fraction so a reversal is continuous.
            let phase = (1. - 2. * door.amount).acos() / PI;
            let duration = if door.double { 0.95 } else { 0.64 };
            let direction = if door.open { 1. } else { -1. };
            let next = (phase + direction * dt / duration).clamp(0., 1.);
            let amount = 0.5 - 0.5 * (next * PI).cos();
            // The walker can enter the sweep after the initial toggle.
            if door.clear_to(pos, amount) {
                door.amount = amount;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::PLAN;

    fn door() -> Town {
        Town::new(
            r#"{"blocks":[],"doors":[{"key":"Inn","label":"Inn",
            "x":0,"y":0,"z":0,"a":0,"w":1.65,"double":false}]}"#,
        )
    }

    #[test]
    fn slides_along_a_rotated_wall_without_tunneling() {
        let town = Town::new(r#"{"blocks":[[0,0,20,0.04,0.57]],"doors":[]}"#);
        let axis = Vec2::from_angle(0.57);
        let pos = town.slide(
            axis.rotate(Vec2::new(0., -2.)),
            axis.rotate(Vec2::new(3., 6.)),
        );
        assert!((axis.dot(pos) - 3.).abs() < 0.001);
        assert!((axis.perp_dot(pos) + 0.3).abs() < 0.001);
    }

    #[test]
    fn stand_clear_and_pause_if_someone_steps_into_the_swing() {
        let mut town = door();
        assert!(!town.toggle(0, Vec2::Y));
        assert!(!town.doors[0].open);
        let outside = -Vec2::Y;
        assert!(town.toggle(0, outside));
        town.tick(0.1, outside);
        let before = town.doors[0].amount;
        assert!(before > 0. && before < 1.);
        town.tick(1., Vec2::Y);
        assert_eq!(before, town.doors[0].amount);
        town.tick(1., outside);
        assert_eq!(town.doors[0].amount, 1.);
        assert!(!town.toggle(0, Vec2::ZERO));
        assert!(town.toggle(0, Vec2::Y * 2.));
        town.tick(1., outside);
        assert_eq!(town.doors[0].amount, 0.);
    }

    #[test]
    fn gate_can_be_reached_from_both_sides() {
        let mut town = door();
        let gate = &mut town.doors[0];
        gate.w = 5.4;
        gate.double = true;
        let inside = Vec2::Y * 2.;
        assert_eq!(town.near(inside, -Vec2::Y), Some(0));
        assert_eq!(town.near(-inside, Vec2::Y), Some(0));
        assert_eq!(town.near(-inside, -Vec2::Y), None);
        assert_eq!(town.near(-inside * 2., Vec2::Y), None);
        assert!(town.toggle(0, inside));
        town.tick(1., inside);
        for side in [-1., 1.] {
            let stopped = town.slide(inside, Vec2::X * side * 4.);
            assert!((stopped.x.abs() - 2.36).abs() < 0.001);
        }
        assert!(town.toggle(0, -inside));
        town.tick(1., -inside);
        assert!(town.slide(inside, -inside * 2.).y > 0.33);
    }

    #[test]
    fn can_close_wide_gates_from_beyond_the_sweep() {
        for w in [6.2, 7.8] {
            let mut town = Town::new(&format!(
                r#"{{"blocks":[],"doors":[{{"key":"North","label":"Gate","x":-4.2,"y":-8.1,"z":0,"a":0.5,"w":{w},"double":true}}]}}"#
            ));
            let gate = &town.doors[0];
            let inward = Vec2::from_angle(gate.a).perp();
            let origin = gate.center();
            let inside = origin + inward * (gate.length() + 0.5);
            assert!(town.toggle(0, inside));
            town.tick(1., inside);
            assert!(town.slide(inside, origin - inside).distance(origin) < 0.01);
            assert_eq!(town.near(inside, -inward), Some(0));
            assert!(town.toggle(0, inside));
            town.tick(1., inside);
            assert!(town.slide(inside, origin - inside).distance(origin) > 0.3);
        }
    }

    #[test]
    fn every_exported_door_opens_and_blocks_in_both_directions() {
        let mut town = exported_town();
        assert!(!town.doors.is_empty());
        for i in 0..town.doors.len() {
            let door = &town.doors[i];
            let key = door.key.clone();
            let normal = Vec2::from_angle(door.a).perp();
            let outside = door.center() - normal * (1.5 * PLAN);
            let inside = door.center() + normal * (1.6 * PLAN);
            let delta = inside - outside;
            assert_eq!(town.near(outside, normal), Some(i), "{key} outside");
            assert_eq!(town.near(inside, -normal), Some(i), "{key} inside");
            assert!(
                town.slide(outside, delta).distance(inside) > 1.5,
                "{key} closed"
            );
            assert!(town.toggle(i, outside), "{key} blocked");
            town.tick(1., outside);
            assert!(
                town.slide(outside, delta).distance(inside) < 0.01,
                "{key} entry"
            );
            assert!(
                town.slide(inside, -delta).distance(outside) < 0.01,
                "{key} exit"
            );
            assert!(town.toggle(i, outside), "{key} closing");
            town.tick(1., outside);
            assert!(
                town.slide(inside, -delta).distance(outside) > 1.5,
                "{key} closed"
            );
            // A visitor must also be able to operate the door from the
            // furnished side after stepping clear of the leaf.
            let return_pos = inside + normal * (0.4 * PLAN);
            assert_eq!(town.near(return_pos, -normal), Some(i), "{key} return");
            assert!(town.toggle(i, return_pos), "{key} opening from inside");
            town.tick(1., return_pos);
            assert!(
                town.slide(outside, return_pos - outside)
                    .distance(return_pos)
                    < 0.01,
                "{key} unreachable return position"
            );
            assert!(town.toggle(i, return_pos), "{key} closing from inside");
            town.tick(1., return_pos);
            assert_eq!(town.doors[i].amount, 0., "{key} not fully closed");
        }
    }

    fn exported_town() -> Town {
        Town::new(&std::fs::read_to_string("assets/town.json").expect("Missing exported town"))
    }

    #[test]
    fn bridge_connects_to_every_interior_with_doors_open() {
        let mut town = exported_town();
        for door in &mut town.doors {
            door.open = true;
            door.amount = 1.;
        }
        // Exported boxes and hinges are in metres. Only landmarks, travel
        // stops and bridge coordinates below use the unscaled site plan.
        let site = |x: i32, y: i32| Vec2::new(x as f32, y as f32) * PLAN;
        // Use the actual walker to flood-fill a 25 cm grid from the bridge.
        // Keep the sampling resolution unchanged as the layout grows.
        let start = (site(0, -50) * 4.).round().as_ivec2();
        let min = IVec2::new(-615, -735) * 4;
        let max = IVec2::new(615, 600) * 4;
        let width = (max.x - min.x + 1) as usize;
        let idx = |p: IVec2| ((p.y - min.y) as usize) * width + (p.x - min.x) as usize;
        let mut reached = vec![false; width * (max.y - min.y + 1) as usize];
        reached[idx(start)] = true;
        let mut stack = vec![start];
        while let Some(at) = stack.pop() {
            for direction in [IVec2::X, IVec2::Y, IVec2::NEG_X, IVec2::NEG_Y] {
                let next = at + direction;
                if next.cmplt(min).any() || next.cmpgt(max).any() || reached[idx(next)] {
                    continue;
                }
                let end = town.slide(at.as_vec2() * 0.25, direction.as_vec2() * 0.25);
                if end.distance(next.as_vec2() * 0.25) < 0.001 {
                    reached[idx(next)] = true;
                    stack.push(next);
                }
            }
        }
        let accessible = |p: Vec2| {
            let cell = (p * 4.).round().as_ivec2();
            cell.cmpge(min).all() && cell.cmple(max).all() && reached[idx(cell)]
        };
        let cells = reached.iter().filter(|&&visited| visited).count();
        // The previous published 123-door layout reached this many grid
        // cells at the same spacing and walker radius, with all doors open.
        const PRIOR_CELLS: usize = 2_571_230;
        println!(
            "Bridge walk at 0.25 m resolution: {cells} connected cells, {:.4} m² of reachable ground ({:.4}x), {} doors, {} travel stops",
            cells as f64 / 16.,
            cells as f64 / PRIOR_CELLS as f64,
            town.doors.len(),
            crate::STOPS.len(),
        );
        // The fast-travel point must be reachable on foot and free of
        // collision at the precise spawn coordinates (not just the nearest cell).
        let invalid_stops: Vec<_> = crate::STOPS
            .iter()
            .filter_map(|&(_, name, x, y, _, _)| {
                let p = Vec2::new(x, y) * PLAN;
                let obstructed = town.blocks.iter().any(|b| b.push(p).is_some())
                    || town.doors.iter().any(|d| !d.clear_to(p, 0.));
                (!accessible(p) || obstructed).then_some(name)
            })
            .collect();
        let missing: Vec<_> = town
            .doors
            .iter()
            .filter_map(|d| {
                let offset = Vec2::from_angle(d.a).perp() * (1.5 * PLAN);
                (!accessible(d.center() + offset) || !accessible(d.center() - offset))
                    .then_some(&d.key)
            })
            .collect();
        // These courts and side passages used to be entirely enclosed even
        // though the front doors and all travel points were reachable.
        let courtyards = [
            (-392.2, 272.5),
            (-368.2, 272.5),
            (-392.2, 291.5),
            (-368.2, 291.5),
            (-455.8, 229.5),
            (-431.8, 229.5),
            (-455.8, 210.5),
            (-431.8, 210.5),
            (-203.33, 243.19),
            (-182.67, 243.19),
            (0., 160.6),
            (37.18, 131.7),
            (-37.18, 131.7),
            (-148., -146.89),
        ];
        for (x, y) in courtyards {
            assert!(
                accessible(Vec2::new(x, y) * PLAN),
                "Unreachable court or passage at ({x}, {y})"
            );
        }
        for (end, out) in crate::motion::piers() {
            assert!(accessible(end - out * 1.5), "Unreachable pier at {end}");
            assert!(
                !accessible(end + out),
                "Ground walk leaks beyond pier at {end}"
            );
        }
        for flight in &town.stairs {
            let approach = flight.start - flight.uphill * 0.22;
            if (flight.base - crate::ground(approach)).abs() < 0.1 {
                assert!(accessible(approach), "Unreachable stair at {approach}");
            }
        }
        // Check the whole span and both landings. A midpoint check alone
        // can miss a blocked end when the opposite shore is reachable by detour.
        let bridges = [
            (site(-309, 60), site(-345, 60)),
            (site(309, 60), site(345, 60)),
            (site(-122, -176), site(-122, -225)),
            (site(122, -176), site(122, -225)),
            (site(-130, 303), site(-130, 345)),
            (site(130, 303), site(130, 345)),
            (site(0, -407), site(0, -443)),
        ];
        let blocked_bridges: Vec<_> = bridges
            .into_iter()
            .filter(|&(a, b)| {
                !accessible(a)
                    || !accessible(b)
                    || town.slide(a, b - a).distance(b) > 0.05
                    || town.slide(b, a - b).distance(a) > 0.05
            })
            .collect();
        let water = [
            (-61, -42),
            (61, -42),
            (-61, -120),
            (61, -120),
            (-162, 70),
            (162, 70),
            (165, -55),
            (0, -171),
            (0, 175),
            // Side channels on both sides of the new bridge crossings.
            (-200, -150),
            (200, -150),
            (-200, 0),
            (200, 0),
            (-200, 150),
            (200, 150),
            // Channel separating the plateau from the arts and knights' wards.
            (-150, 185),
            (-100, 185),
            (100, 185),
            (150, 185),
            // The outer channels, including both sides of each new bridge.
            (-315, 0),
            (315, 0),
            (0, 311),
            (0, -186),
            (-327, 45),
            (-327, 75),
            (327, 45),
            (327, 75),
            (-145, -201),
            (-99, -201),
            (145, -201),
            (99, -201),
            (-153, 324),
            (-107, 324),
            (153, 324),
            (107, 324),
            // Beyond the outermost embankments.
            (-488, 0),
            (488, 0),
            (0, 470),
            // South suburb bridge approaches and the three exposed shores.
            (-14, -420),
            (14, -420),
            (-14, -434),
            (14, -434),
            (-188, -515),
            (188, -515),
            (7, -582),
        ];
        let escapes: Vec<_> = water
            .into_iter()
            .filter(|&(x, y)| {
                let p = site(x, y);
                let cell = (p * 4.).round().as_ivec2();
                assert!(
                    cell.cmpge(min).all() && cell.cmple(max).all(),
                    "Water probe ({x}, {y}) lies outside the tested area"
                );
                accessible(p)
            })
            .collect();
        assert!(
            missing.is_empty() && escapes.is_empty() && invalid_stops.is_empty() && blocked_bridges.is_empty(),
            "Unreachable doors: {missing:?}. Escapes onto water: {escapes:?}. Unreachable or obstructed travel stops: {invalid_stops:?}. Inaccessible bridges: {blocked_bridges:?}"
        );
        assert!(
            cells >= 4 * PRIOR_CELLS,
            "The connected walkable area is below four times the previous layout"
        );
    }
}
