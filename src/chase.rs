//! Spring arm for the third-person explorer. All distances are in world metres.
use crate::{motion::Action, surface::Surface, View};
use bevy::prelude::*;

const LAKE: f32 = -4.5;
const CLEARANCE: f32 = 0.145;

#[derive(Default)]
pub struct Rig {
    last: Option<Vec3>,
    height: f32,
    length: f32,
    rise: f32,
    offset: f32,
    zoom: f32,
    fov: f32,
}

impl Rig {
    pub fn reset(&mut self) {
        self.last = None;
    }
    pub fn fov(&self) -> f32 {
        if self.fov > 0. {
            self.fov
        } else {
            1.03
        }
    }
}

// Sample the near-plane footprint as well as the eye. A thin jamb can otherwise
// clip the view even when the ray to the optical centre misses it.
fn clearance(
    origin: Vec3,
    arm: Vec3,
    mut trace: impl FnMut(Vec3, Vec3, f32) -> Option<f32>,
) -> f32 {
    let length = arm.length();
    let axis = arm / length;
    let right = Vec3::Y.cross(axis).normalize_or_zero() * 0.128;
    let up = axis.cross(right) * 0.78;
    let mut limit = length;
    for offset in [Vec3::ZERO, right + up, right - up, -right + up, -right - up] {
        let direction = (arm + offset).normalize();
        if let Some(distance) = trace(origin, direction, length + CLEARANCE + 0.01) {
            limit = limit.min(distance * direction.dot(axis) - CLEARANCE);
        }
    }
    limit.max(0.0)
}

pub fn camera(v: &View, surfaces: &Surface, state: &mut Rig, dt: f32) -> Transform {
    let feet = Vec3::new(v.pos.x, v.motion.feet, -v.pos.y);
    let swimming = v.motion.action == Action::Swim;
    let climbing = matches!(v.motion.action, Action::Climb | Action::Mantle);
    let anchor = if v.mounted {
        feet.y + 1.93
    } else if swimming {
        LAKE + 0.58
    } else {
        feet.y
            + match v.motion.action {
                Action::Roll => 0.86,
                Action::Climb | Action::Mantle => 1.08,
                _ => 1.31,
            }
    };
    let snap = state.last.is_none_or(|p| p.distance_squared(feet) > 9.);
    state.last = Some(feet);
    let blend = |rate: f32| {
        if snap {
            1.
        } else {
            1. - (-rate * dt.clamp(0., 0.1)).exp()
        }
    };
    // Keep yaw responsive. Ease only vertical movement and shoulder transitions.
    state.height += (anchor - state.height) * blend(13.);
    state.height = state.height.clamp(anchor - 0.29, anchor + 0.29);
    let mut origin = Vec3::new(feet.x, state.height.max(LAKE + 0.35), feet.z);
    if surfaces.ready && origin.y > anchor {
        if let Some(hit) = surfaces.cast(origin.with_y(anchor), Vec3::Y, origin.y - anchor + 0.14) {
            origin.y = (anchor + hit.distance - 0.14).max(anchor);
        }
    }
    let (sin, cos) = v.heading.sin_cos();
    let back = Vec3::new(-sin, 0., cos);
    let right = Vec3::new(cos, 0., sin);
    let tilt = (0.29 - v.tilt * 0.83).clamp(if swimming { 0.06 } else { -0.24 }, 1.20);
    let arm = back * tilt.cos() + Vec3::Y * tilt.sin();
    let desired_zoom = v.zoom.clamp(0.55, 1.95);
    if snap || state.zoom == 0. {
        state.zoom = desired_zoom;
    } else {
        state.zoom += (desired_zoom - state.zoom) * blend(11.);
    }
    // Dynamic speed FOV: gently widens on sprint and warhorse gallop for tactile speed feel.
    let speed_boost = if v.mounted {
        ((v.motion.speed - 4.5) / 8.5).clamp(0., 1.) * 0.125
    } else if v.motion.action == Action::Run {
        ((v.motion.speed - 3.5) / 4.0).clamp(0., 1.) * 0.072
    } else {
        0.
    };
    let target_fov = 1.03 + speed_boost;
    if snap || state.fov == 0. {
        state.fov = target_fov;
    } else {
        state.fov += (target_fov - state.fov) * blend(6.5);
    }

    let distance = (if v.boats.active.is_some() {
        6.5
    } else if v.mounted {
        5.45
    } else if climbing {
        3.17
    } else if swimming {
        3.35
    } else {
        3.72
    }) * state.zoom;
    let close_center = ((state.zoom - 0.55) / 0.35).clamp(0., 1.);
    let shoulder = if climbing {
        0.59
    } else {
        0.34 * (0.35 + 0.65 * close_center)
    };
    state.offset += (shoulder - state.offset) * blend(9.);
    let mut target = arm * distance + right * state.offset;
    target.y = target.y.max(LAKE + 0.28 - origin.y);
    let safe = |d: Vec3| {
        if !surfaces.ready {
            return d.length();
        }
        clearance(origin, d, |o, dir, max| {
            surfaces.cast(o, dir, max).map(|h| h.distance)
        })
    };
    let direct = safe(target);
    // When backing into a wall, slide the camera above the shoulders. Trace
    // the raised arm again so lintels and ceilings remain solid.
    let lift = (1.47 - direct).clamp(0., 1.);
    state.rise += (lift - state.rise) * blend(if lift > state.rise { 25. } else { 7. });
    let allowed = if state.rise > 0.01 {
        target += Vec3::Y * state.rise * 2.95;
        safe(target)
    } else {
        direct
    };
    // Retract immediately on contact, then ease away once the view is clear.
    state.length = (state.length + (allowed - state.length) * blend(7.5)).min(allowed);
    let eye = origin + target.normalize() * state.length;
    let look = origin + right * state.offset * 0.92 + Vec3::Y * (0.11 + 0.18 * v.tilt);
    // Close to a wall the gaze follows the input rather than flipping around
    // to look back at an anchor that has fallen behind the camera.
    let forward = Quat::from_rotation_y(-v.heading) * Quat::from_rotation_x(v.tilt) * Vec3::NEG_Z;
    let focus = (look - eye).normalize_or_zero();
    let gaze = forward.lerp(focus, ((state.length - 0.4) / 0.74).clamp(0., 1.));
    Transform::from_translation(eye).looking_to(gaze, Vec3::Y)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn arm_clears_wall_and_ceiling() {
        let arm = Vec3::new(0., 0., 3.7);
        let ray = |_: Vec3, direction: Vec3, _: f32| Some(1.2 / direction.z);
        assert!((clearance(Vec3::ZERO, arm, ray) - (1.2 - CLEARANCE)).abs() < 0.001);
        let slope = arm + Vec3::Y * 2.;
        let ceiling = |_: Vec3, dir: Vec3, _: f32| Some(0.6 / dir.y);
        assert!(clearance(Vec3::ZERO, slope, ceiling) * slope.normalize().y < 0.6);
        assert_eq!(clearance(Vec3::ZERO, arm, |_, _, _| None), 3.7);
    }
}
