//! Two-link IK for the procedural ranger's saddle and rowing bench.
use super::Bone;
use crate::motion::{Action, Motion};
use bevy::prelude::*;
use std::f32::consts::TAU;

fn links(aim: Vec3, pole: Vec3, upper: f32, lower: f32) -> (Quat, Quat) {
    let span = aim
        .length()
        .clamp((upper - lower).abs() + 0.0001, upper + lower - 0.0001);
    let dir = aim.normalize_or_zero();
    let mid = (upper * upper - lower * lower + span * span) / (2. * span);
    let away = (pole - dir * pole.dot(dir)).normalize_or_zero();
    let elbow = dir * mid + away * (upper * upper - mid * mid).max(0.).sqrt();
    let rot = Quat::from_rotation_arc(Vec3::NEG_Y, elbow.normalize());
    let fore = Quat::from_rotation_arc(Vec3::NEG_Y, (dir * span - elbow).normalize());
    (rot, fore)
}

pub(super) fn mounted(bone: Bone, m: &Motion, t: f32) -> Transform {
    use Bone::*;
    let t = if m.action == Action::Idle { 0. } else { t };
    let gallop = (m.speed / 10.).clamp(0., 1.);
    let air = f32::from(matches!(m.action, Action::Jump | Action::Fall));
    let wave = m.phase * TAU;
    let rise = (0.018 + 0.016 * (wave - 0.4).sin()) * gallop + air * 0.027;
    let height = 1.775 + rise;
    let lean =
        0.076 + 0.16 * gallop + air * 0.24 + 0.025 * gallop * wave.cos() + 0.011 * (t * 2.1).sin();
    let chest = Quat::from_rotation_x(-lean);
    let spine = Vec3::new(0., height + 0.105, 0.);
    let mut xform = Transform::IDENTITY;
    xform.rotation = match bone {
        Root => return Transform::from_xyz(0., height - 0.975, 0.),
        Pelvis => Quat::IDENTITY,
        Chest => chest,
        Head => {
            Quat::from_rotation_x(lean * 0.76 - 0.012 * wave.sin() * gallop)
                * Quat::from_rotation_y(0.042 * (t * 1.7).sin() * (1. - gallop))
        }
        Plume => {
            Quat::from_rotation_x(-0.18 - 0.34 * gallop - 0.16 * air + 0.07 * wave.sin() * gallop)
                * Quat::from_rotation_y(0.08 * (t * 2.3).sin() + 0.06 * wave.cos() * gallop)
        }
        Scabbard => {
            // Angle the scabbard smoothly behind the left stirrup & saddle flap.
            xform.translation = Vec3::new(-0.04, 0.02, 0.06);
            Quat::from_rotation_y(-0.18)
                * Quat::from_rotation_z(-0.26)
                * Quat::from_rotation_x(-0.28 - 0.09 * gallop + 0.04 * wave.sin() * gallop)
        }
        Arm(s) | Elbow(s) | Hand(s) => {
            let side = s as f32;
            let pivot = spine + chest * Vec3::new(side * 0.235, 0.334, 0.);
            let wrist = Vec3::new(side * 0.141, 2.055, -0.353);
            let (arm, fore) = links(
                wrist - pivot,
                Vec3::new(side * 0.43, -1., 0.88),
                0.298,
                0.256,
            );
            match bone {
                Arm(_) => chest.inverse() * arm,
                Elbow(_) => arm.inverse() * fore,
                _ => fore.inverse() * Quat::from_rotation_x(0.55),
            }
        }
        Thigh(s) | Knee(s) | Foot(s) => {
            let side = s as f32;
            let hip = Vec3::new(side * 0.166, height - 0.044, 0.);
            let ankle = Vec3::new(side * 0.478, 1.012, -0.162);
            let (thigh, shin) = links(ankle - hip, Vec3::new(side * 0.93, 0., -1.), 0.43, 0.419);
            match bone {
                Thigh(_) => {
                    xform.translation.x = side * 0.066;
                    thigh
                }
                Knee(_) => thigh.inverse() * shin,
                _ => shin.inverse() * Quat::from_rotation_y(-0.086 * side),
            }
        }
        Cape(i) => {
            let flutter =
                (wave + 1.1 * i as f32).sin() * gallop * 0.062 + 0.022 * (t * 2.9 + i as f32).sin();
            Quat::from_rotation_x(
                [
                    lean - 0.34 - 0.18 * gallop - 0.14 * air,
                    -0.25 - 0.11 * gallop,
                    -0.12 + 0.07 * gallop,
                    -0.06 + 0.08 * gallop,
                ][i as usize]
                    + flutter,
            )
        }
    };
    xform
}

/// The ranger faces local -Z. The boat's bow is behind the rower.
pub(super) fn row(bone: Bone, phase: f32) -> Transform {
    use Bone::*;
    let pelvis = Vec3::Y * 0.085;
    let lean = 0.12 + 0.42 * (TAU * phase + 0.08).cos();
    let chest = Quat::from_rotation_x(-lean);
    let rotation = match bone {
        Root => return Transform::from_translation(pelvis - Pelvis.bind()),
        Pelvis => Quat::IDENTITY,
        Chest => chest,
        Head => Quat::from_rotation_x(lean * 0.86),
        Plume => Quat::from_rotation_x(-0.12),
        Scabbard => Quat::from_rotation_x(-0.36),
        Cape(0) => Quat::from_rotation_x(lean - 0.47),
        Cape(_) => Quat::from_rotation_x(-0.10),
        Arm(s) | Elbow(s) | Hand(s) => {
            let side = s as f32;
            let shoulder = pelvis + Chest.bind() + chest * Arm(s).bind();
            let mut grip = crate::boat::grip_local(phase, side);
            grip.z = -grip.z;
            let hand = Quat::from_rotation_x(1.23);
            let wrist = grip - hand * (Vec3::NEG_Y * 0.065);
            let (arm, fore) = links(
                wrist - shoulder,
                Vec3::new(side * 0.65, -0.8, 0.68),
                Elbow(s).bind().length(),
                Hand(s).bind().length(),
            );
            match bone {
                Arm(_) => chest.inverse() * arm,
                Elbow(_) => arm.inverse() * fore,
                _ => fore.inverse() * hand,
            }
        }
        Thigh(s) | Knee(s) | Foot(s) => {
            let hip = pelvis + Thigh(s).bind();
            let ankle = Vec3::new(s as f32 * 0.12, -0.308, -0.70);
            let (thigh, shin) = links(
                ankle - hip,
                Vec3::Y,
                Knee(s).bind().length(),
                Foot(s).bind().length(),
            );
            match bone {
                Thigh(_) => thigh,
                Knee(_) => thigh.inverse() * shin,
                _ => shin.inverse(),
            }
        }
    };
    Transform::from_rotation(rotation)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rower_holds_both_handles_as_the_blades_enter_and_leave_the_water() {
        use Bone::*;
        for i in 0..=64 {
            let phase = i as f32 / 64.0;
            let joint = |bone: Bone| {
                let mut local = row(bone, phase);
                local.translation += bone.bind();
                local
            };
            let chest = joint(Root) * joint(Pelvis) * joint(Chest);
            for side in [-1, 1] {
                let hand = chest * joint(Arm(side)) * joint(Elbow(side)) * joint(Hand(side));
                let grip = hand.transform_point(Vec3::NEG_Y * 0.065);
                let boat_grip = crate::boat::grip_local(phase, side as f32);
                assert!(grip.distance(boat_grip * Vec3::new(1., 1., -1.)) < 0.001);
            }
        }
    }

    #[test]
    fn feet_and_grip_remain_anchored_in_the_saddle() {
        use Bone::*;
        for action in [
            Action::Idle,
            Action::Walk,
            Action::Run,
            Action::Jump,
            Action::Fall,
        ] {
            for i in 0..=64 {
                let mut m = Motion::default();
                m.phase = i as f32 / 64.;
                m.speed = if action == Action::Idle {
                    0.
                } else {
                    m.phase * 12.
                };
                m.action = action;
                let joint = |b: Bone| {
                    let mut local = mounted(b, &m, m.phase * 7.);
                    local.translation += b.bind();
                    local
                };
                let pelvis = joint(Root) * joint(Pelvis);
                for s in [-1, 1] {
                    let k = s as f32;
                    let boot = pelvis * joint(Thigh(s)) * joint(Knee(s)) * joint(Foot(s));
                    let sole = boot.transform_point(Vec3::new(0., -0.082, -0.058));
                    assert!(sole.distance(Vec3::new(k * 0.478, 0.925, -0.22)) < 0.012);
                    let glove =
                        pelvis * joint(Chest) * joint(Arm(s)) * joint(Elbow(s)) * joint(Hand(s));
                    let hold = glove.transform_point(Vec3::NEG_Y * 0.065);
                    assert!(hold.distance(Vec3::new(k * 0.14, 2., -0.39)) < 0.01);
                }
            }
        }
    }
}
