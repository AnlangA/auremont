//! Metre-scale player controller. The walking plane has a fast collision grid.
//! Aloft, sweeps and contact normals come directly from the rendered triangles.
use crate::{ground, surface::Surface, Town, PLAN};
use bevy::prelude::*;

pub(crate) const WATER: f32 = -4.5;
const GRAVITY: f32 = 16.8;
const WAIST: f32 = 1.4;
const GRIP: f32 = 0.45;

#[derive(Resource)]
pub struct Lake(pub Vec<u8>);
impl Lake {
    pub fn contains(&self, p: Vec2) -> bool {
        // Both headerless bakes use four cells per metre, centred on the city.
        const INNER_ONLY: usize = 5120 * 5120 / 8;
        const FULL_LAKE: usize = 13824 * 13824 / 8;
        let side = match self.0.len() {
            INNER_ONLY => 5120,
            FULL_LAKE => 13824,
            _ => return false,
        };
        let ij = ((p + Vec2::splat(side as f32 / 8.)) * 4.)
            .floor()
            .as_ivec2();
        if ij.min_element() < 0 || ij.max_element() >= side {
            return false;
        }
        let bit = (ij.x + side * ij.y) as usize;
        self.0[bit / 8] & (1 << (bit % 8)) != 0
    }
    fn slide(&self, mut p: Vec2, delta: Vec2) -> Vec2 {
        let n = (delta.length() / 0.12).ceil().max(1.) as usize;
        for _ in 0..n {
            let step = delta / n as f32;
            let trial = p + step;
            if self.contains(trial) {
                p = trial;
            } else if self.contains(Vec2::new(trial.x, p.y)) {
                p.x = trial.x;
            } else if self.contains(Vec2::new(p.x, trial.y)) {
                p.y = trial.y;
            }
        }
        p
    }
}

#[derive(Clone, Copy, Default, PartialEq, Eq, Debug)]
pub enum Action {
    #[default]
    Idle,
    Walk,
    Run,
    Jump,
    Fall,
    Roll,
    Climb,
    Mantle,
    Swim,
}

#[derive(Clone, Copy, Default)]
pub struct Motion {
    pub feet: f32,
    pub facing: f32,
    pub vertical: f32,
    pub speed: f32,
    pub action: Action,
    pub phase: f32,
    pub progress: f32,
    pub at_pier: bool,
    pub can_grip: bool,
    velocity: Vec2,
    elevated: bool,
    wall: Vec2,
    ladder: Option<Vec2>,
    lift: Vec3,
    edge: Vec3,
    wait: f32,
    coyote: f32,
    jump_buffer: f32,
}
#[derive(Clone, Copy, Default)]
pub struct Input {
    pub wish: Vec2,
    pub facing: Vec2,
    pub axis: Vec2,
    pub jump: bool,
    pub roll: bool,
    pub grip: bool,
    pub run: bool,
    /// When true (third-person exploration), standing idle preserves character
    /// facing so the player can orbit 360° to inspect the character from the front.
    pub free_orbit: bool,
}
pub struct World<'a> {
    pub town: &'a Town,
    pub lake: &'a Lake,
    pub surface: &'a Surface,
}
pub fn point(p: Vec2, h: f32) -> Vec3 {
    Vec3::new(p.x, h, -p.y)
}
fn xy(v: Vec3) -> Vec2 {
    Vec2::new(v.x, -v.z)
}
fn heading(v: Vec2) -> f32 {
    v.x.atan2(v.y)
}
pub(crate) fn piers() -> impl Iterator<Item = (Vec2, Vec2)> {
    static PIERS: std::sync::LazyLock<Vec<(Vec2, Vec2)>> = std::sync::LazyLock::new(|| {
        let piers: Vec<[f32; 3]> =
            serde_json::from_str(include_str!("../art/piers.json")).expect("Invalid pier layout");
        piers
            .into_iter()
            .map(|[x, y, a]| (Vec2::new(x, y) * PLAN, Vec2::new(a.sin(), -a.cos())))
            .collect()
    });
    PIERS.iter().copied()
}
fn pier(p: Vec2) -> Option<(Vec2, Vec2)> {
    piers().find(|&(end, out)| {
        let offset = p - end;
        offset.perp_dot(out).abs() < 2.85 && offset.dot(out).abs() < 2.7
    })
}

// The forest ridge and alpine terrain have no street-level collision plane.
// Their actual meshes remain authoritative even where they cross zero height.
pub(crate) fn wilderness(p: Vec2) -> bool {
    let q = p / PLAN;
    q.length_squared() > 700. * 700. || (q.x.abs() < 91. && (-224.0..-151.).contains(&q.y))
}

impl Motion {
    pub fn at(p: Vec2, facing: f32) -> Self {
        Self {
            feet: ground(p),
            facing,
            ..default()
        }
    }
    fn set(&mut self, a: Action) {
        if self.action != a {
            if !matches!(
                (self.action, a),
                (Action::Walk, Action::Run) | (Action::Run, Action::Walk)
            ) {
                self.phase = 0.;
            }
            self.action = a;
            self.progress = 0.;
        }
    }
    fn face(&mut self, v: Vec2, dt: f32) {
        if v.length_squared() < 0.001 {
            return;
        }
        let a = heading(v) - self.facing;
        self.facing += a.sin().atan2(a.cos()) * (1. - (-dt * 17.).exp());
    }
    pub fn eye(&self) -> f32 {
        if self.action == Action::Swim {
            return WATER + 0.45 + 0.041 * (self.phase * std::f32::consts::TAU).sin();
        }
        self.feet
            + if self.action == Action::Roll {
                1.65 - 0.95 * (self.progress * std::f32::consts::PI).sin()
            } else {
                1.65
            }
    }
    pub(crate) fn swim(&mut self) {
        self.set(Action::Swim);
        self.feet = WATER - WAIST;
        self.vertical = 0.;
        self.ladder = None;
        self.elevated = false;
    }
    fn enter_water(&mut self, p: &mut Vec2, lake: &Lake) {
        // The swimming mask includes a clearance band around terrain and piles.
        if !lake.contains(*p) {
            for i in 1..=24 {
                if let Some(q) = (0..20)
                    .map(|k| {
                        *p + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 20.)
                            * (0.15 * i as f32)
                    })
                    .find(|&q| lake.contains(q))
                {
                    *p = q;
                    break;
                }
            }
        }
        self.swim();
    }

    fn leave_shallows(&mut self, p: &mut Vec2, direction: Vec2, surface: &Surface) {
        // Traverse the last half metre of shallows on foot. Steep cliffs
        // still use the normal climb control, as do city walls and ladders.
        for reach in [0.46, 0.76, 1.06] {
            let shore = *p + direction * reach;
            let Some(hit) = surface.cast(point(shore, WATER + 0.8), Vec3::NEG_Y, 0.91) else {
                continue;
            };
            if hit.normal.y < 0.69
                || !surface.clear_segment(point(*p, WATER + 0.95), hit.point + Vec3::Y * 0.95, 0.26)
                || !surface.clear_segment(
                    hit.point + Vec3::Y * 0.45,
                    hit.point + Vec3::Y * 1.55,
                    0.25,
                )
            {
                continue;
            }
            *p = shore;
            self.set(Action::Walk);
            self.elevated = true;
            self.feet = hit.point.y;
            self.velocity = Vec2::ZERO;
            return;
        }
    }
    fn hull(&self, p: Vec2) -> [(Vec3, f32); 25] {
        let base = point(p, self.feet);
        let turn = Quat::from_rotation_y(-self.facing);
        let mut spheres = crate::pose::bounds(self);
        for (i, (q, r)) in spheres.iter_mut().enumerate() {
            *q = base + turn * (*q);
            // Contact tolerance for palms and soles. A wrist still has to clear the edge.
            if matches!(i, 9 | 19 | 14 | 24 | 13 | 23) {
                *r -= 0.014;
            }
        }
        spheres
    }
    pub fn clear_body(&self, p: Vec2, surface: &Surface) -> bool {
        self.hull(p)
            .iter()
            .all(|&(q, r)| !surface.overlaps_sphere(q, r))
    }
    fn sweep_pose(&self, p: Vec2, to: &Motion, q: Vec2, surface: &Surface) -> bool {
        let start = self.hull(p);
        let end = to.hull(q);
        start
            .into_iter()
            .zip(end)
            .all(|((a, r), (b, _))| surface.clear_segment(a, b, r))
    }
    fn arc(&self, s: f32) -> Vec3 {
        let blend = |x: f32| {
            let t = x.clamp(0., 1.);
            t * t * (3. - 2. * t)
        };
        let mut pos = self.lift.lerp(self.edge, blend((s - 0.52) / 0.48));
        pos.y = self.lift.y
            + (self.edge.y - self.lift.y) * blend(s / 0.60)
            + 0.10 * (s * std::f32::consts::PI).sin();
        pos
    }
    // Vet the whole animated pull-up before committing to it. Collision
    // includes the outer edges of both pauldrons and the tucked knees.
    fn mantle(&mut self, p: Vec2, dest: Vec2, z: f32, surface: &Surface) -> bool {
        let mut test = *self;
        test.set(Action::Mantle);
        test.lift = point(p, self.feet);
        test.edge = point(dest, z);
        test.vertical = 0.;
        test.velocity = Vec2::ZERO;
        test.ladder = None;
        test.elevated = true;
        let mut previous = *self;
        let mut at = p;
        for k in 0..=22 {
            let mut next = test;
            next.progress = k as f32 / 22.;
            let sample = next.arc(next.progress);
            next.feet = sample.y;
            if k == 22 {
                next.set(Action::Idle);
            }
            if !previous.sweep_pose(at, &next, xy(sample), surface) {
                return false;
            }
            previous = next;
            at = xy(sample);
        }
        *self = test;
        true
    }
    fn hold(&mut self, p: &mut Vec2, wall: Vec2, ladder: Option<Vec2>) {
        self.wall = wall;
        self.ladder = ladder;
        self.facing = heading(wall);
        self.vertical = 0.;
        self.velocity = Vec2::ZERO;
        if let Some(end) = ladder {
            *p = end - wall * 0.768;
        }
        self.set(Action::Climb);
    }
    // Trace at hand, chest, knee and toe heights. Multiple azimuths allow
    // the player's hands to find a post or turn a convex corner.
    fn contact(&self, p: Vec2, d: Vec2, surface: &Surface, range: f32) -> Option<(Vec2, Vec2)> {
        let mut best = None;
        let mut cost = f32::MAX;
        for angle in [0., 0.34, -0.34, 0.72, -0.72] {
            let dir = Vec2::from_angle(angle).rotate(d);
            for z in [1.29, 0.79, 1.66, 0.38, 0.16, 1.97] {
                let start = point(p - dir * 0.10, self.feet + z);
                let Some(h) = surface.cast(start, point(dir, 0.), range + 0.10) else {
                    continue;
                };
                if h.normal.y.abs() > 0.86 {
                    continue;
                }
                let inward = -xy(h.normal).normalize_or_zero();
                if inward.dot(d) < 0.05 {
                    continue;
                }
                let score = h.distance + angle.abs() * 0.36 + (z - 1.10).abs() * 0.11;
                if score < cost {
                    cost = score;
                    best = Some((xy(h.point) - inward * GRIP, inward));
                }
            }
        }
        best
    }
    fn ledge(&mut self, p: Vec2, wall: Vec2, surface: &Surface) -> bool {
        for step in [0.77, 0.54, 1.01, 1.29] {
            let dest = p + wall * step;
            let top = point(dest, self.feet + 1.88);
            let Some(hit) = surface.cast(top, Vec3::NEG_Y, 1.84) else {
                continue;
            };
            if hit.normal.y < 0.42 {
                continue;
            }
            let h = hit.point.y;
            if surface.cast(point(dest, h + 0.04), Vec3::Y, 1.75).is_some() {
                continue;
            }
            // Never pull through an intervening wall to a shelf behind it.
            if surface
                .cast(point(p, h + 0.21), point(wall, 0.), step)
                .is_some()
            {
                continue;
            }
            if surface
                .cast(
                    point(p, self.feet + 1.61),
                    Vec3::Y,
                    (h - self.feet).max(0.1),
                )
                .is_some()
            {
                continue;
            }
            if self.mantle(p, dest, h, surface) {
                return true;
            }
        }
        false
    }
    fn attach(&mut self, p: &mut Vec2, c: &Input, surface: &Surface) -> bool {
        if let Some((end, out)) = pier(*p) {
            if self.action == Action::Swim || (self.feet.abs() < 0.35 && (*p - end).length() < 2.9)
            {
                self.hold(p, -out, Some(end));
                return true;
            }
        }
        if let Some((target, wall)) = self.contact(*p, c.facing, surface, 1.18) {
            *p = target;
            self.hold(p, wall, None);
            return true;
        }
        false
    }
    fn climb(&mut self, p: &mut Vec2, c: &Input, w: &World, dt: f32) {
        if c.jump || c.grip {
            self.velocity = -self.wall * if c.jump { 3.5 } else { 0.45 };
            self.vertical = if c.jump { 4.55 } else { 0. };
            self.ladder = None;
            self.elevated = true;
            self.set(Action::Fall);
            return;
        }
        let step = c.axis.clamp_length_max(1.) * dt * if c.run { 3.3 } else { 2.12 };
        if let Some(end) = self.ladder {
            self.feet += step.y;
            if step.y > 0. && self.feet >= -1.23 {
                self.mantle(*p, end + self.wall * 0.86, 0., w.surface);
                return;
            }
            if self.feet <= WATER - WAIST {
                *p = end - self.wall * 0.98;
                self.swim();
                return;
            }
        } else {
            let side = -self.wall.perp() * step.x;
            let probe = *p + side;
            // A vault or a deep overhang can block the next reach. Search
            // along its underside for a nearby outer edge instead of
            // allowing the helmet or hands to pass through the ceiling.
            if step.y > 0. {
                let blocked = |q| {
                    w.surface
                        .cast(point(q, self.feet + 0.72), Vec3::Y, 1.23 + step.y)
                        .is_some()
                };
                if blocked(probe) {
                    if (1..=12).any(|j| !blocked(probe - self.wall * (j as f32 * 0.14))) {
                        *p = probe - self.wall * (dt * 1.77);
                        self.phase = (self.phase + dt * 0.73).fract();
                        self.speed = 1.77;
                    } else {
                        *p = probe;
                        self.speed = 0.;
                    }
                    return;
                }
            }
            if step.y > 0. && self.ledge(*p, self.wall, w.surface) {
                return;
            }
            if step.y < 0. {
                if let Some(floor) =
                    w.surface
                        .cast(point(probe, self.feet + 0.14), Vec3::NEG_Y, 0.34)
                {
                    self.feet = floor.point.y;
                    self.set(Action::Idle);
                    self.elevated = true;
                    return;
                }
            }
            let old = self.feet;
            self.feet += step.y;
            if let Some((q, dir)) = self.contact(probe, self.wall, w.surface, 1.04) {
                if q.distance(probe) < 0.68 {
                    *p = probe.lerp(q, 1. - (-dt * 23.).exp());
                    self.wall = self
                        .wall
                        .lerp(dir, 1. - (-dt * 20.).exp())
                        .normalize_or_zero();
                    self.facing = heading(self.wall);
                } else {
                    self.feet = old
                }
            } else if step.y > 0. {
                self.feet = old;
                if !self.ledge(*p, self.wall, w.surface) {
                    self.set(Action::Fall);
                    self.elevated = true;
                }
            } else {
                self.feet = old;
            }
            if self.feet <= WATER - WAIST && w.lake.contains(*p) {
                self.swim();
                return;
            }
        }
        self.phase = (self.phase
            + if step.y.abs() > 0.001 {
                step.y / 1.1
            } else {
                step.x / 1.1
            })
        .rem_euclid(1.);
        self.speed = step.length() / dt;
    }

    fn sweep(&self, p: Vec2, delta: Vec2, surface: &Surface, low: f32) -> Vec2 {
        let mut q = p;
        let count = (delta.length() / 0.15).ceil().max(1.) as u32;
        for _ in 0..count {
            let mut step = delta / count as f32;
            for height in [low, 0.88, 1.47] {
                if step.length_squared() < 0.0000001 {
                    break;
                }
                let v = step.normalize();
                if let Some(h) = surface.cast(
                    point(q, self.feet + height),
                    point(v, 0.),
                    0.24 + step.length(),
                ) {
                    if h.normal.y.abs() < 0.7 {
                        let n = xy(h.normal).normalize_or_zero();
                        step -= n * step.dot(n).min(0.);
                    }
                }
            }
            q += step;
            // Stop at the lake boundary beyond the outer snow peaks.
            q = q.clamp_length_max(1382. * PLAN);
        }
        q
    }

    /// Transition from street-level colliders to the mesh as soon as a foot
    /// reaches a stair. Sample each short step, including during a fast roll.
    pub(crate) fn walk(&mut self, p: &mut Vec2, velocity: Vec2, dt: f32, w: &World) {
        let delta = velocity * dt;
        let steps = (delta.length() / 0.12).ceil().max(1.);
        let step = delta / steps;
        for _ in 0..steps as usize {
            let on_stairs = w.town.stair_height(*p, self.feet).is_some();
            if !self.elevated && ((self.feet - ground(*p)).abs() > 0.35 || wilderness(*p)) {
                // Switching to a companion who is already upstairs.
                self.elevated = true;
            }
            if self.elevated || on_stairs {
                // Allow clearance above the next two risers without ignoring
                // handrails, solid walls or the landing at the top.
                let low = if on_stairs || w.town.stair_height(*p + step, self.feet).is_some() {
                    0.51
                } else {
                    0.33
                };
                *p = self.sweep(*p, step, w.surface, low);
            } else {
                *p = w.town.slide(*p, step);
            }
            if let Some(height) = w.town.stair_height(*p, self.feet) {
                self.feet = height;
                self.elevated = true;
            } else if self.elevated || on_stairs {
                let Some(hit) = w
                    .surface
                    .cast(point(*p, self.feet + 0.36), Vec3::NEG_Y, 0.89)
                else {
                    self.velocity = velocity;
                    self.set(Action::Fall);
                    return;
                };
                self.feet = hit.point.y;
                self.elevated =
                    (ground(*p) - self.feet).abs() >= 0.17 || w.lake.contains(*p) || wilderness(*p);
                if self.feet < WATER - 0.25 {
                    self.enter_water(p, w.lake);
                    return;
                }
            } else {
                self.feet = ground(*p);
            }
        }
    }

    fn airborne(&mut self, p: &mut Vec2, dt: f32, w: &World) {
        let old = self.feet;
        *p = self.sweep(*p, self.velocity * dt, w.surface, 0.33);
        self.vertical -= GRAVITY * dt;
        self.feet += self.vertical * dt;
        if self.vertical > 0. {
            if let Some(hit) =
                w.surface
                    .cast(point(*p, old + 1.57), Vec3::Y, 0.25 + self.vertical * dt)
            {
                self.feet = old.max(hit.point.y - 1.78);
                self.vertical = 0.;
            }
            return;
        }
        self.set(Action::Fall);
        let sea = w.lake.contains(*p);
        let mut floor = if sea || wilderness(*p) {
            WATER - 2.
        } else {
            ground(*p)
        };
        // A cached terrain height can lie above the head when dropping
        // from the side of a tall terrace. Keep gravity continuous.
        if floor > old + 0.27 {
            floor = if old < 0. { WATER - 2. } else { 0. };
        }
        if let Some(h) =
            w.surface
                .cast(point(*p, old + 0.18), Vec3::NEG_Y, 0.19 + (old - self.feet))
        {
            if h.normal.y > 0.27 && h.point.y > WATER + 0.015 {
                floor = h.point.y;
            }
        }
        if self.feet <= WATER - 0.64 && floor < WATER {
            self.enter_water(p, w.lake);
            return;
        }
        if self.feet <= floor + 0.015 {
            self.feet = floor;
            self.elevated = (floor - ground(*p)).abs() > 0.16 || sea || wilderness(*p);
            self.vertical = 0.;
            self.velocity = Vec2::ZERO;
            self.set(Action::Idle);
        }
    }

    pub fn advance(&mut self, p: &mut Vec2, c: &Input, w: &World, dt: f32) {
        let from = *p;
        let old = *self;
        self.integrate(p, c, w, dt);
        let attached = matches!(self.action, Action::Climb | Action::Mantle);
        let leaving =
            matches!(old.action, Action::Climb | Action::Mantle) && self.action == Action::Idle;
        if !attached && !leaving {
            return;
        }
        // Keep the previous good pose if geometry moves into the path.
        let checked = |q: Vec2| {
            if matches!(
                old.action,
                Action::Idle
                    | Action::Run
                    | Action::Walk
                    | Action::Swim
                    | Action::Jump
                    | Action::Fall
            ) {
                // On initial hand placement, the feet may already touch
                // the pavement. Sweep the core and check every joint at rest.
                let pre = old.hull(from);
                let post = self.hull(q);
                self.clear_body(q, w.surface)
                    && (0..5).all(|i| w.surface.clear_segment(pre[i].0, post[i].0, pre[i].1))
            } else {
                old.sweep_pose(from, self, q, w.surface)
            }
        };
        if checked(*p) {
            return;
        }
        if self.action == Action::Climb && self.ladder.is_none() {
            for t in [0.03, 0.07, 0.12, 0.185, 0.26] {
                let q = *p - self.wall * t;
                if checked(q) {
                    *p = q;
                    return;
                }
            }
        }
        *p = from;
        *self = old;
        self.speed = 0.;
        if old.action == Action::Mantle {
            self.set(Action::Climb);
        }
    }

    fn integrate(&mut self, p: &mut Vec2, c: &Input, w: &World, dt: f32) {
        if dt <= 0. {
            return;
        }
        self.wait = (self.wait - dt).max(0.);
        self.coyote = (self.coyote - dt).max(0.);
        self.jump_buffer = if c.jump {
            0.13
        } else {
            (self.jump_buffer - dt).max(0.)
        };
        let start = *p;
        self.at_pier = pier(*p).is_some();
        self.can_grip = self.at_pier
            || (w.surface.ready && self.contact(*p, c.facing, w.surface, 1.18).is_some());
        if self.action == Action::Mantle {
            self.progress = (self.progress + dt / 0.62).min(1.);
            let s = self.progress;
            let position = self.arc(s);
            self.feet = position.y;
            *p = xy(position);
            if s >= 1. {
                self.set(Action::Idle);
            }
            return;
        }
        if self.action == Action::Climb {
            self.climb(p, c, w, dt);
            return;
        }
        if c.grip && self.attach(p, c, w.surface) {
            return;
        }
        if self.action == Action::Swim {
            let v = c.wish * if c.run { 4.3 } else { 2.4 };
            self.velocity = self.velocity.lerp(v, 1. - (-dt * 6.2).exp());
            self.face(
                if c.wish == Vec2::ZERO {
                    c.facing
                } else {
                    c.wish
                },
                dt,
            );
            *p = w.lake.slide(*p, self.velocity * dt);
            if wilderness(*p) && c.wish != Vec2::ZERO && !w.lake.contains(*p + c.wish * 0.36) {
                self.leave_shallows(p, c.wish, w.surface);
                if self.action != Action::Swim {
                    return;
                }
            }
            if let Some((end, out)) = pier(*p) {
                let depth = (*p - end).dot(out);
                if (*p - end).perp_dot(out).abs() < 0.99 && depth < 0.86 && depth > -0.22 {
                    if (start - end).dot(out) > 0. {
                        *p += out * (0.86 - depth);
                    } else {
                        *p = start;
                    }
                    self.velocity *= 0.18;
                }
            }
            self.speed = p.distance(start) / dt;
            self.phase = (self.phase + dt * (0.38 + self.speed * 0.26)).fract();
            return;
        }
        let speed = if c.run { 5.95 } else { 1.85 };
        if matches!(self.action, Action::Jump | Action::Fall) {
            if c.jump && self.action == Action::Fall && self.coyote > 0. {
                self.coyote = 0.;
                self.jump_buffer = 0.;
                self.vertical = 6.61;
                self.velocity = c.wish * speed;
                self.set(Action::Jump);
            }
            if c.wish != Vec2::ZERO {
                self.velocity = self.velocity.lerp(c.wish * speed, 1. - (-dt * 4.7).exp());
            }
            self.airborne(p, dt, w);
            return;
        }
        if self.action == Action::Roll {
            self.progress = (self.progress + dt / 0.69).min(1.);
            let v = self.velocity * (0.52 + 0.69 * (self.progress * std::f32::consts::PI).sin());
            self.walk(p, v, dt, w);
            if self.action != Action::Roll {
                return;
            }
            self.phase = self.progress;
            if self.progress >= 1. {
                self.wait = 0.16;
                self.set(Action::Idle);
            }
            return;
        }
        let d = if c.wish != Vec2::ZERO {
            c.wish
        } else {
            c.facing
        };
        if c.wish != Vec2::ZERO || !c.free_orbit {
            self.face(d, dt);
        }
        if c.roll && self.wait == 0. {
            self.facing = heading(d);
            self.set(Action::Roll);
            self.velocity = d * 6.8;
            return;
        }
        if self.jump_buffer > 0. {
            self.jump_buffer = 0.;
            self.coyote = 0.;
            self.vertical = 6.61;
            self.velocity = c.wish * speed;
            self.set(Action::Jump);
            self.airborne(p, dt, w);
            return;
        }
        self.coyote = 0.11;
        if let Some((end, out)) = pier(*p) {
            if (*p - end).dot(out) > -0.52 && c.wish.dot(out) > 0.15 && self.feet.abs() < 0.38 {
                self.set(Action::Fall);
                self.velocity = out * 3.3;
                *p += out * 0.76;
                self.vertical = -0.4;
                return;
            }
        }
        self.walk(p, c.wish * speed, dt, w);
        if matches!(self.action, Action::Swim | Action::Fall) {
            return;
        }
        self.speed = p.distance(start) / dt;
        let a = if self.speed < 0.13 {
            Action::Idle
        } else if c.run {
            Action::Run
        } else {
            Action::Walk
        };
        self.set(a);
        let rate = if a == Action::Idle {
            0.23
        } else if c.run {
            self.speed / 2.72
        } else {
            self.speed / 1.42
        };
        self.phase = (self.phase + rate * dt).fract();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn lake_masks_share_origin_and_cell_resolution() {
        for side in [5120, 13824] {
            let mut lake = Lake(vec![0; side * side / 8]);
            let center = (side / 2 * side + side / 2) / 8;
            lake.0[center] = 1;
            assert!(lake.contains(Vec2::ZERO));
            assert!(lake.contains(Vec2::splat(0.249)));
            assert!(!lake.contains(Vec2::splat(-0.01)));
            assert!(!lake.contains(Vec2::X * 0.25));
            let radius = side as f32 / 8.;
            lake.0[0] = 1;
            assert!(lake.contains(Vec2::splat(-radius)));
            assert!(!lake.contains(Vec2::splat(-radius - 0.01)));
            assert!(!lake.contains(Vec2::splat(radius)));
        }
    }

    #[test]
    fn free_orbit_holds_character_facing_while_idle() {
        let town = Town::new(r#"{"blocks":[],"doors":[]}"#);
        let surface = Surface::default();
        let lake = Lake(vec![0; 5120 * 5120 / 8]);
        let world = World {
            town: &town,
            surface: &surface,
            lake: &lake,
        };
        let mut pos = Vec2::ZERO;
        let mut m = Motion::at(pos, 0.);
        let look_back = Input {
            facing: Vec2::NEG_Y,
            free_orbit: true,
            ..default()
        };
        for _ in 0..20 {
            m.advance(&mut pos, &look_back, &world, 1. / 60.);
        }
        assert!(
            m.facing.abs() < 1e-4,
            "idle hero should keep facing during orbit"
        );
        let move_right = Input {
            wish: Vec2::X,
            facing: Vec2::X,
            free_orbit: true,
            ..default()
        };
        for _ in 0..30 {
            m.advance(&mut pos, &move_right, &world, 1. / 60.);
        }
        assert!(
            m.facing > 1.0,
            "moving should smoothly face movement direction"
        );
    }
}
