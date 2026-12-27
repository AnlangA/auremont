//! Horse and rider share the ground solver, but the mounted shape is longer
//! than a standing person. Test the nose, shoulders, haunches and rider.
use super::{
    ground,
    motion::{point, Action, Input, Motion, World},
    View,
};
use bevy::prelude::*;

/// Keep locomotion, the rider clip and the saddle on the same gait threshold.
pub(crate) const IDLE_SPEED: f32 = 0.08;

fn volume(p: Vec2, y: f32, a: f32) -> [(Vec3, f32); 6] {
    let d = Vec2::new(a.sin(), a.cos());
    [
        (0., 1.26, 0.43),
        (-0.76, 1.32, 0.375),
        (0.7, 1.42, 0.36),
        (1.23, 1.85, 0.30),
        (0., 2.13, 0.28),
        (0., 2.53, 0.23),
    ]
    .map(|(l, h, r)| (point(p + d * l, y + h), r))
}

pub fn toggle(v: &mut View, w: &World) {
    let m = &v.motion;
    if !matches!(m.action, Action::Idle | Action::Walk | Action::Run)
        || crate::motion::wilderness(v.pos)
        || (m.feet - ground(v.pos)).abs() > 0.45
    {
        v.horse_hint = 1.6;
        return;
    }
    if v.mounted {
        let aim = Vec2::new(m.facing.sin(), m.facing.cos());
        for offset in [
            aim.perp() * 1.22,
            -aim.perp() * 1.22,
            -aim * 1.86,
            aim * 2.18,
        ] {
            let q = v.pos + offset;
            if w.town.slide(v.pos, offset).distance(q) < 0.06
                && !w.surface.overlaps_sphere(point(q, ground(q) + 1.44), 0.30)
            {
                v.horse_pos = v.pos;
                v.horse_heading = m.facing;
                v.mounted = false;
                v.pos = q;
                v.motion = Motion::at(q, v.heading);
                v.horse_hint = 0.;
                return;
            }
        }
    } else {
        let yaw = v.heading;
        if !volume(v.pos, m.feet, yaw)
            .iter()
            .any(|&(p, r)| w.surface.overlaps_sphere(p, r))
            && !w
                .surface
                .cast(point(v.pos, m.feet + 1.3), Vec3::Y, 1.62)
                .is_some()
        {
            v.motion = Motion::at(v.pos, yaw);
            v.mounted = true;
            v.third = true;
            v.horse_hint = 0.;
            return;
        }
    }
    v.horse_hint = 1.6;
}

pub fn ride(v: &mut View, input: &Input, w: &World, dt: f32) {
    if dt < 0.00001 {
        return;
    }
    let m = &mut v.motion;
    let mut air = matches!(m.action, Action::Jump | Action::Fall);
    let start = v.pos;
    let previous = m.facing;
    let desired = if input.wish == Vec2::ZERO {
        0.
    } else if input.run {
        12.6
    } else {
        3.85
    };
    let speed = m.speed + (desired - m.speed).clamp(-24. * dt, 17. * dt);
    if desired > 0. && !air {
        let d = input.wish.x.atan2(input.wish.y) - m.facing;
        m.facing += d.sin().atan2(d.cos()).clamp(-3.6 * dt, 3.6 * dt);
    }
    let veer = Vec2::new(m.facing.sin(), m.facing.cos());
    let mut q = w.town.slide(v.pos, veer * (speed * dt));
    if input.jump && !air {
        m.vertical = 7.25;
        m.action = Action::Jump;
        air = true;
    }
    let mut height = ground(q);
    if air {
        m.vertical -= 18.2 * dt;
        height = m.feet + m.vertical * dt;
        if height <= ground(q) && m.vertical <= 0. {
            height = ground(q);
            m.vertical = 0.;
            air = false;
        }
    }
    let old = volume(start, m.feet, previous);
    let fits = |p, y, a| {
        old.iter()
            .zip(volume(p, y, a))
            .all(|(&(u, r), (end, _))| w.surface.clear_segment(u, end, r))
    };
    if !fits(q, height, m.facing) {
        q = start;
        if !fits(q, height, m.facing) {
            m.facing = previous;
        }
        if !air {
            height = ground(start)
        } else if !fits(q, height, previous) && m.vertical > 0. {
            height = m.feet;
            m.vertical = 0.;
        }
    }
    m.feet = height;
    v.pos = q;
    m.speed = (v.pos - start).length() / dt;
    m.action = if air {
        if m.vertical > 0. {
            Action::Jump
        } else {
            Action::Fall
        }
    } else if m.speed > 5. {
        Action::Run
    } else if m.speed > IDLE_SPEED {
        Action::Walk
    } else {
        Action::Idle
    };
    if !air && m.speed > IDLE_SPEED {
        let stride = if m.action == Action::Run { 5.6 } else { 1.9 };
        m.phase = (m.phase + dt * m.speed / stride).fract();
    }
    v.horse_heading = m.facing;
    v.horse_pos = v.pos;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mounted_idle_holds_gait_and_seat_until_motion_resumes() {
        let town = crate::walk::Town::new(r#"{"blocks":[],"doors":[]}"#);
        let mut surface = crate::surface::Surface::default();
        surface.ready = true;
        let lake = crate::motion::Lake(vec![0; 5120 * 5120 / 8]);
        let world = World {
            town: &town,
            surface: &surface,
            lake: &lake,
        };
        let mut view = View::default();
        toggle(&mut view, &world);
        assert!(view.mounted);
        let forward = Input {
            wish: Vec2::Y,
            ..default()
        };
        let dt = 1. / 60.;
        for _ in 0..30 {
            ride(&mut view, &forward, &world, dt);
        }
        for _ in 0..30 {
            ride(&mut view, &Input::default(), &world, dt);
        }
        assert_eq!(view.motion.action, Action::Idle);
        let stopped = (view.pos, view.motion.phase, view.motion.facing);
        for _ in 0..360 {
            ride(&mut view, &Input::default(), &world, dt);
            let m = view.motion;
            assert_eq!((view.pos, m.phase, m.facing), stopped);
            assert_eq!(
                crate::horse::body(m.speed, m.phase, m.vertical, false),
                Transform::IDENTITY
            );
        }
        ride(&mut view, &forward, &world, dt);
        assert_eq!(view.motion.action, Action::Walk);
        assert_ne!(view.motion.phase, stopped.1);
    }
}
