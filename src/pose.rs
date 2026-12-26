//! Local joint animation for the ranger. The motion controller supplies root
//! travel; the stride, reach, spinal twist and weight transfer follow its phase.
use crate::{
    motion::{Action, Motion},
    ranger::Bone,
};
use bevy::prelude::*;
use std::f32::consts::{PI, TAU};

fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0., 1.);
    t * t * (3. - 2. * t)
}

fn lerp(a: f32, b: f32, x: f32) -> f32 {
    a + (b - a) * x
}
fn rx(a: f32) -> Quat {
    Quat::from_rotation_x(a)
}
fn ry(a: f32) -> Quat {
    Quat::from_rotation_y(a)
}
fn rz(a: f32) -> Quat {
    Quat::from_rotation_z(a)
}

// In the sagittal plane the axis of a resting limb points down. The
// two-link solution uses opposite bend directions for elbows and knees.
fn solve(a: f32, b: f32, down: f32, forward: f32, bend: f32) -> (f32, f32) {
    let c =
        ((down * down + forward * forward - a * a - b * b) / (2. * a * b)).clamp(-0.992, 0.9997);
    let flex = bend * c.acos();
    (
        forward.atan2(down) - (b * flex.sin()).atan2(a + b * flex.cos()),
        flex,
    )
}

// Per-side angles in radians. Splay acts away from the body's midline.
#[derive(Clone, Copy)]
struct Side {
    arm: f32,
    elbow: f32,
    hand: f32,
    spread: f32,
    thigh: f32,
    knee: f32,
    ankle: f32,
    abduction: f32,
}
impl Side {
    fn rest() -> Self {
        Self {
            arm: -0.12,
            elbow: 0.29,
            hand: -0.1,
            spread: 0.142,
            thigh: 0.092,
            knee: -0.176,
            ankle: 0.084,
            abduction: 0.05,
        }
    }
    fn plant(&mut self, down: f32, forward: f32, pitch: f32) {
        (self.thigh, self.knee) = solve(0.43, 0.419, down, forward, -1.);
        self.ankle = (pitch - self.thigh - self.knee).clamp(-0.89, 1.10);
    }
}

struct Frame {
    offset: Vec3,
    pelvis: Quat,
    chest: Quat,
    head: Quat,
    plume: Quat,
    scabbard: Quat,
    cape: [f32; 4],
    limbs: [Side; 2],
}

impl Frame {
    fn new(t: f32) -> Self {
        let breath = (t * 2.21).sin();
        let sway = (t * 0.96).sin();
        let mut f = Self {
            offset: Vec3::new(0.008 * sway, -0.005 + 0.002 * breath, 0.),
            pelvis: ry(sway * 0.028),
            chest: rx(-0.037 + 0.019 * breath) * ry(-sway * 0.015),
            head: ry(0.069 * (t * 0.64).sin()) * rx(0.036 - breath * 0.013),
            plume: rx(-0.05 + 0.045 * (t * 2.4).sin()) * ry(0.065 * (t * 1.65).sin()),
            scabbard: rx(0.03 * sway) * rz(-0.04),
            cape: [-0.047, -0.036, 0.017 * sway, -0.013 * breath],
            limbs: [Side::rest(); 2],
        };
        for (i, l) in f.limbs.iter_mut().enumerate() {
            l.arm += 0.018 * (t * 1.27 + i as f32 * 1.3).sin();
            l.spread += 0.012 * breath;
        }
        f
    }

    fn gait(&mut self, phase: f32, run: bool, speed: f32) {
        let k = f32::from(run);
        let power = if run {
            (speed / 7.0).clamp(0.73, 1.)
        } else {
            (speed / 3.1).clamp(0.35, 1.)
        };
        let q = TAU * phase;
        let compression = (q * 2. - if run { 0.18 } else { 1.02 }).sin();
        let h = if run {
            -0.079 - 0.082 * compression
        } else {
            -0.063 - 0.024 * compression
        };
        self.offset = Vec3::new(-q.sin() * lerp(0.037, 0.018, k), h, 0.);
        let turn = q.cos() * lerp(0.105, 0.161, k);
        self.pelvis = ry(-turn) * rz(0.047 * q.sin());
        self.chest =
            ry(turn * 1.89) * rx(-0.095 - 0.205 * k + 0.036 * compression) * rz(-0.061 * q.sin());
        self.head = ry(-turn * 0.8) * rx(0.084 + 0.18 * k - 0.022 * compression);
        self.plume = rx(-0.14 - 0.22 * k + 0.12 * compression) * ry(0.09 * q.sin());
        self.scabbard = rx(-0.08 - 0.18 * k + 0.065 * q.cos()) * rz(-0.08 - 0.05 * k);
        self.cape = [
            -0.23 - 0.24 * k,
            -0.17 + 0.054 * q.sin(),
            0.12 * compression,
            0.18 * (2. * q - 1.1).sin(),
        ];
        for (idx, l) in self.limbs.iter_mut().enumerate() {
            let p = (phase + 0.5 * idx as f32).rem_euclid(1.);
            let theta = p * TAU;
            let stance = lerp(0.59, 0.346, k);
            let front = lerp(0.349, 0.395, k) * power;
            let back = lerp(0.379, 0.471, k) * power;
            // Travel from heel contact through a planted support phase.
            // At toe-off raise the heel before bringing the ankle forward.
            let (forward, lift, pitch) = if p < stance {
                let w = p / stance;
                let toe = smooth(0.69, 1., w);
                (
                    lerp(front, -back, w),
                    0.022 * (1. - smooth(0., 0.23, w)) + toe * lerp(0.12, 0.204, k),
                    0.23 * (1. - smooth(0., 0.23, w)) - toe * lerp(0.51, 0.84, k),
                )
            } else {
                let w = (p - stance) / (1. - stance);
                let through = smooth(0.106, 0.903, w);
                let pickup = (PI * smooth(0., 0.88, w)).sin();
                let recover = lerp(0.12, 0.204, k) * (1. - smooth(0.17, 0.66, w));
                (
                    lerp(-back, front, through) - k * 0.127 * (PI * smooth(0., 0.42, w)).sin(),
                    recover + pickup * lerp(0.093, 0.299, k) + 0.022 * smooth(0.75, 1., w),
                    lerp(-lerp(0.51, 0.84, k), 0.23, smooth(0.22, 0.89, w)),
                )
            };
            l.plant(0.849 + h - lift, forward, pitch);
            l.abduction = 0.011 + 0.033 * (1. - (theta * 2.).cos());
            l.arm = -0.078 - k * 0.067 - lerp(0.44, 0.84, k) * power * (theta + 0.25 * k).cos();
            l.elbow = lerp(0.39, 1.29, k) - 0.22 * (theta - 0.19).cos();
            l.hand = -0.094;
            l.spread = 0.16 + 0.083 * k + 0.035 * theta.sin();
        }
    }

    fn flight(&mut self, v: f32) {
        let rise = smooth(-2.7, 4.6, v);
        self.pelvis = ry(-0.093);
        self.chest = rx(-0.115 - 0.116 * rise) * ry(0.243);
        self.head = rx(0.03 + 0.21 * rise);
        self.plume = rx(-0.28 + 0.34 * (1. - rise));
        self.scabbard = rx(-0.24 + 0.18 * (1. - rise)) * rz(-0.12);
        self.cape = [-0.42, -0.315 + 0.32 * rise, -0.13, 0.07];
        for (idx, l) in self.limbs.iter_mut().enumerate() {
            let lead = f32::from(idx == 0);
            l.thigh = 0.19 + 0.86 * lead * rise + 0.192 * (1. - rise) * (1. - lead);
            l.knee = -0.401 - 0.78 * rise;
            l.ankle = 0.087 + 0.231 * (1. - lead);
            l.arm = 0.09 + rise * (1.05 - 1.76 * lead);
            l.elbow = 0.48 + rise * 0.58;
            l.spread = 0.85 - rise * 0.58;
        }
    }

    fn climb(&mut self, motion: &Motion) {
        // On a ladder one full stride spans four physical rungs. Reference
        // height directly so that pausing or reversing still locks the wrists.
        let ladder = motion.at_pier;
        let stride = if ladder { 4. * 0.297 } else { 1.10 };
        let phase = if ladder {
            ((motion.feet + 1.596 + 0.218) / stride).rem_euclid(1.)
        } else {
            motion.phase.rem_euclid(1.)
        };
        let sway = (phase * TAU).sin();
        self.offset = Vec3::new(0.029 * sway, -0.065, if ladder { 0. } else { 0.098 });
        self.chest = rx(-0.206) * ry(-0.041 * sway);
        self.head = rx(0.409);
        self.plume = rx(-0.22);
        self.scabbard = rx(-0.28) * rz(0.04);
        self.cape = [0.062, -0.045, 0.027, 0.013];
        for (idx, l) in self.limbs.iter_mut().enumerate() {
            let p = (phase + idx as f32 * 0.5).rem_euclid(1.);
            let pull = |u: f32, planted: f32| {
                let free = ((u - planted) / (1. - planted)).clamp(0., 1.);
                let d = stride * (u - smooth(0., 1., free));
                (d, (PI * free).sin())
            };
            let (d, lift) = pull(p, 0.559);
            let side = idx as f32 * 2. - 1.;
            let low_grip = smooth(0.245, 0.56, d);
            let hand_contact = if ladder {
                0.459
            } else {
                0.367 - 0.016 * low_grip
            };
            let sh = self.offset + self.chest * Vec3::new(0.235 * side, 0.334, 0.);
            // Treat the gauntlet as part of a bent second link. The IK target
            // is the centre of the palm, not the wrist or fingertips.
            let wrist = lerp(0.71, 1.18, low_grip);
            let along = 0.256 + 0.071 * wrist.cos();
            let across = 0.071 * wrist.sin();
            let (a, e) = solve(
                0.298,
                along.hypot(across),
                d + sh.y + 1.08 - 1.596,
                hand_contact + sh.z - 0.117 * lift,
                1.,
            );
            l.arm = a + 0.206;
            l.elbow = e - across.atan2(along);
            l.hand = wrist;
            l.spread = 0.083 + 0.12 * lift;
            let (step, release) = pull((p + 0.5).fract(), 0.51);
            l.plant(
                0.183 + step,
                (if ladder { 0.33 } else { 0.34 }) - 0.12 * release,
                -0.18,
            );
            l.abduction = 0.19 + 0.115 * release;
        }
    }

    fn mantle(&mut self, t: f32) {
        // Stay clear of the face while rising. Transfer weight to the
        // leading knee only after the hips have reached the lip.
        let stand = smooth(0.66, 1., t);
        let over = smooth(0.45, 0.76, t) * (1. - stand);
        let up = smooth(0., 0.52, t);
        self.offset = Vec3::new(
            0.044 * over,
            -0.065 * (1. - stand) - 0.076 * over
                + 0.049 * smooth(0.71, 0.86, t) * (1. - smooth(0.895, 1., t)),
            0.121 * (1. - stand),
        );
        self.chest = rx(-0.196 * (1. - stand) - 0.469 * over) * rz(-0.08 * over);
        self.head = rx(0.249 * (1. - stand) + 0.121 * over);
        self.cape = [0.08 + 0.19 * over, -0.072, 0.086, 0.02];
        for (idx, l) in self.limbs.iter_mut().enumerate() {
            let front = f32::from(idx == 0);
            let (a, e) = solve(
                0.298,
                0.256,
                lerp(-0.21, 0.39, up),
                lerp(0.414, 0.265, up),
                1.,
            );
            l.arm = lerp(a + 0.196 + 0.114 * over, -0.12, stand);
            l.elbow = lerp(e, 0.29, stand);
            l.hand = lerp(0.715, -0.44, up) * (1. - stand);
            l.spread = 0.131 + 0.156 * over;
            l.thigh = lerp(0.686, 0.09, stand) + over * (0.94 * front - 0.105);
            l.knee = lerp(-1.198, -0.16, stand) - 0.631 * over;
            l.ankle = 0.22 * (1. - stand);
            l.abduction = 0.056 + 0.109 * over;
        }
    }

    fn swim(&mut self, phase: f32, speed: f32, t: f32) {
        let swim = smooth(0.06, 1.37, speed);
        let q = TAU * phase;
        let bob = 0.034 * (t * 3.3).sin();
        self.offset = Vec3::new(0., lerp(-0.069, 0.247, swim) + bob, 0.);
        self.pelvis = rx(-0.124 - 1.19 * swim) * rz(0.11 * q.sin() * swim);
        self.chest = rz(0.24 * q.sin() * swim) * rx(0.098);
        self.head = rx(0.18 + 0.69 * swim) * ry(0.49 * q.sin() * swim);
        self.cape = [
            -0.21,
            -0.17 * (1. - swim),
            0.116 * q.sin(),
            0.16 * (q - 0.9).sin(),
        ];
        for (idx, l) in self.limbs.iter_mut().enumerate() {
            let p = (phase + idx as f32 * 0.5).rem_euclid(1.);
            let a = TAU * p;
            let catch = smooth(0., 0.59, p);
            let recover = smooth(0.59, 1., p);
            let pulled = (PI * catch).sin();
            let high = (PI * recover).sin();
            l.arm = lerp(
                0.34 + 0.28 * a.cos(),
                2.71 - 3.12 * catch - (TAU - 3.12) * recover,
                swim,
            );
            l.elbow = lerp(
                1.11 + 0.22 * a.sin(),
                0.18 + 0.9 * pulled + 1.31 * high,
                swim,
            );
            l.hand = -0.23 - 0.29 * pulled;
            l.spread = lerp(
                0.92 + 0.27 * a.cos(),
                0.11 + 0.21 * pulled + 0.365 * high,
                swim,
            );
            let kick = (a * 3.).sin();
            l.thigh = lerp(0.64 + 0.44 * a.cos(), 0.123 + 0.25 * kick, swim);
            l.knee = lerp(
                -1.0 - 0.49 * (a - 0.69).cos(),
                -0.36 + 0.3 * (a * 3. - 0.82).sin(),
                swim,
            );
            l.ankle = -0.61 * swim;
            l.abduction = lerp(0.27 + 0.15 * a.sin(), 0.06, swim);
        }
    }
    fn roll(&mut self, t: f32) {
        // The centre of rotation is the pelvis. Load the legs, dip the
        // leading shoulder, tuck the head, then transfer weight to the boots.
        let tuck = smooth(0., 0.22, t) * (1. - smooth(0.77, 1., t));
        let turn = t * 0.63 + smooth(0.10, 0.90, t) * 0.37;
        self.pelvis = rx(-TAU * turn) * ry(0.31 * tuck) * rz(-0.172 * tuck);
        self.chest = rx(-0.97 * tuck) * ry(-0.27 * tuck);
        self.head = rx(-0.86 * tuck);
        self.plume = rx(-0.35 * tuck);
        self.scabbard = rx(-0.36 * tuck) * rz(0.18 * tuck);
        self.cape = [0.47 * tuck, -0.21 * tuck, 0.037, 0.09];
        for (idx, l) in self.limbs.iter_mut().enumerate() {
            l.arm = lerp(-0.12, 0.991 + idx as f32 * 0.214, tuck);
            l.elbow = lerp(0.29, 1.23, tuck);
            l.spread = lerp(0.16, 0.25, tuck);
            l.thigh = lerp(0.091, 1.718 + idx as f32 * 0.16, tuck);
            l.knee = lerp(-0.176, -2.31, tuck);
            l.ankle = lerp(0.084, 0.52, tuck);
            l.abduction = 0.05 + tuck * 0.11;
        }
        // Find the current supporting contact of the folded rig. This keeps
        // the silhouette on the floor through the inversion, even as it curls.
        let chest = self.pelvis * self.chest;
        let sternum = self.pelvis * Vec3::Y * 0.105;
        let neck = sternum + chest * Vec3::Y * 0.452;
        let head = neck + chest * self.head * Vec3::new(0., 0.14, -0.008);
        let mut h = (0.142 - head.y).max(0.172 - neck.y).max(0.297);
        let mut tail = sternum + chest * Vec3::new(0., 0.349, 0.157);
        let mut q = chest;
        for a in self.cape {
            q *= rx(a);
            tail += q * Vec3::NEG_Y * 0.249;
            h = h.max(0.038 - tail.y);
        }
        for (idx, l) in self.limbs.iter().enumerate() {
            let side = 2. * idx as f32 - 1.;
            let hip = self.pelvis * Vec3::new(side * 0.1, -0.044, 0.);
            let upper = self.pelvis * rx(l.thigh) * rz(l.abduction * side);
            let knee = hip + upper * Vec3::NEG_Y * 0.43;
            let calf = upper * rx(l.knee);
            let ankle = knee + calf * Vec3::NEG_Y * 0.419;
            let toe = ankle + calf * rx(l.ankle) * Vec3::new(0., -0.078, -0.158);
            let shoulder = sternum + chest * Vec3::new(side * 0.235, 0.334, 0.);
            let arm = chest * rx(l.arm) * rz(l.spread * side);
            let elbow = shoulder + arm * Vec3::NEG_Y * 0.298;
            let hand = elbow + arm * rx(l.elbow) * Vec3::NEG_Y * 0.37;
            h = h
                .max(0.11 - knee.y)
                .max(0.085 - ankle.y)
                .max(-toe.y)
                .max(0.148 - shoulder.y)
                .max(0.074 - elbow.y)
                .max(0.048 - hand.y);
        }
        self.offset = Vec3::new(0.077 * tuck, h - 0.975, 0.);
    }

    fn joint(&self, bone: Bone) -> Transform {
        use Bone::*;
        let limb = |s: i8| self.limbs[usize::from(s > 0)];
        Transform::from_rotation(match bone {
            Root => return Transform::from_translation(self.offset),
            Pelvis => self.pelvis,
            Chest => self.chest,
            Head => self.head,
            Plume => self.plume,
            Scabbard => self.scabbard,
            Arm(s) => rx(limb(s).arm) * rz(s as f32 * limb(s).spread),
            Elbow(s) => rx(limb(s).elbow),
            Hand(s) => rx(limb(s).hand),
            Thigh(s) => rx(limb(s).thigh) * rz(s as f32 * limb(s).abduction),
            Knee(s) => rx(limb(s).knee),
            Foot(s) => rx(limb(s).ankle) * ry(-0.07 * s as f32),
            Cape(i) => rx(self.cape[i as usize]),
        })
    }
}

/// The travel controller is the sole source of phase, so contacts stay in
/// lockstep with footsteps, rung sounds and the player's actual displacement.
fn sample(motion: &Motion, t: f32) -> Frame {
    let mut frame = Frame::new(t);
    let phase = motion.phase.rem_euclid(1.);
    match motion.action {
        Action::Idle => (),
        Action::Walk | Action::Run => frame.gait(phase, motion.action == Action::Run, motion.speed),
        Action::Jump | Action::Fall => frame.flight(motion.vertical),
        Action::Climb => frame.climb(motion),
        Action::Swim => frame.swim(phase, motion.speed, t),
        Action::Mantle => frame.mantle(motion.progress),
        Action::Roll => frame.roll(motion.progress),
    }
    frame
}

pub(crate) fn pose(bone: Bone, motion: &Motion, t: f32) -> Transform {
    sample(motion, t).joint(bone)
}

/// Animated, facing-local collision hull, based on the same joints that
/// drive the rendered armour. Transform by yaw only, then add feet position.
/// Helmet, throat, cuirass, abdomen, belt, then ten joints on each side.
/// Idle breathing is evaluated at its neutral phase. Cape cloth is flexible.
pub(crate) fn bounds(m: &Motion) -> [(Vec3, f32); 25] {
    let f = sample(m, 0.);
    let mut hull = [(Vec3::ZERO, 0.); 25];
    let hip = f.offset + Vec3::Y * 0.975;
    let chest = hip + f.pelvis * Vec3::Y * 0.105;
    let q = f.pelvis * f.chest;
    let neck = chest + q * Vec3::Y * 0.452;
    hull[0] = (neck + q * f.head * Vec3::new(0., 0.135, 0.003), 0.168);
    hull[1] = (neck - q * Vec3::Y * 0.047, 0.141);
    hull[2] = (chest + q * Vec3::new(0., 0.262, -0.008), 0.216);
    hull[3] = (chest + q * Vec3::Y * 0.089, 0.192);
    hull[4] = (hip - f.pelvis * Vec3::Y * 0.045, 0.214);
    for (i, s) in [-1i8, 1].into_iter().enumerate() {
        let side = s as f32;
        let shoulder = chest + q * Vec3::new(0.235 * side, 0.334, 0.);
        let arm = q * f.joint(Bone::Arm(s)).rotation;
        let elbow = shoulder + arm * Vec3::NEG_Y * 0.298;
        let forearm = arm * f.joint(Bone::Elbow(s)).rotation;
        let wrist = elbow + forearm * Vec3::NEG_Y * 0.256;
        let palm = wrist + forearm * f.joint(Bone::Hand(s)).rotation * Vec3::NEG_Y * 0.071;
        let leg = hip + f.pelvis * Vec3::new(0.1 * side, -0.044, 0.);
        let thigh = f.pelvis * f.joint(Bone::Thigh(s)).rotation;
        let knee = leg + thigh * Vec3::NEG_Y * 0.43;
        let calf = thigh * f.joint(Bone::Knee(s)).rotation;
        let ankle = knee + calf * Vec3::NEG_Y * 0.419;
        let foot = calf * f.joint(Bone::Foot(s)).rotation;
        let k = 5 + i * 10;
        hull[k] = (shoulder, 0.137);
        hull[k + 1] = (shoulder.lerp(elbow, 0.50), 0.112);
        hull[k + 2] = (elbow, 0.088);
        hull[k + 3] = (elbow.lerp(wrist, 0.55), 0.083);
        hull[k + 4] = (palm, 0.079);
        hull[k + 5] = (leg.lerp(knee, 0.47), 0.12);
        hull[k + 6] = (knee, 0.099);
        hull[k + 7] = (knee.lerp(ankle, 0.51), 0.10);
        hull[k + 8] = (ankle, 0.081);
        hull[k + 9] = (ankle + foot * Vec3::new(0., -0.026, -0.148), 0.059);
    }
    hull
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn knee_and_elbow_ik_land_at_target() {
        for (a, b, sign) in [(0.43, 0.419, -1.), (0.298, 0.35, 1.)] {
            for (d, z) in [(0.25, 0.38), (0.52, -0.18), (0.31, 0.22)] {
                let (u, v) = solve(a, b, d, z, sign);
                let end = rx(u) * Vec3::NEG_Y * a + rx(u + v) * Vec3::NEG_Y * b;
                assert!(end.distance(Vec3::new(0., -d, -z)) < 1e-5);
            }
        }
    }

    #[test]
    fn climbers_keep_the_planted_palm_at_the_same_height() {
        let mut motion = Motion::default();
        for step in 0..=25 {
            motion.phase = step as f32 * 0.02;
            motion.feet = motion.phase * 1.1;
            motion.action = Action::Climb;
            let (palm, r) = bounds(&motion)[9];
            assert!((palm.y + motion.feet - 1.596).abs() < 0.012);
            assert!((palm.z - r + 0.45).abs() < 0.036);
        }
    }

    #[test]
    fn climb_and_pull_up_avoid_the_wall_until_the_boot_clears_it() {
        let mut motion = Motion::default();
        for frame in 0..=160 {
            let t = frame as f32 / 160.;
            motion.action = Action::Climb;
            motion.phase = t;
            for (p, r) in bounds(&motion) {
                assert!(r - p.z <= 0.45, "grip at {t}: {p:?}, r={r}");
                assert!(p.y - r >= -0.01, "base of wall at {t}: {p:?}, r={r}");
            }
            motion.action = Action::Mantle;
            motion.progress = t;
            // Maximum approach distance and maximum step height of a mantle.
            let forward = 1.29 * smooth(0.52, 1., t);
            let lift = 1.88 * smooth(0., 0.60, t) + 0.09 * (PI * t).sin();
            for (p, r) in bounds(&motion) {
                let outside = (0.45 - forward + p.z).max(0.);
                let above = (lift + p.y - 1.88).max(0.);
                assert!(outside.hypot(above) >= r - 0.01, "lip at {t}: {p:?}, r={r}");
            }
        }
    }

    #[test]
    fn roll_is_one_complete_grounded_turn() {
        let mut f = Frame::new(0.);
        f.roll(0.);
        assert!(f.offset.y.abs() < 0.01);
        f.roll(0.5);
        assert!((f.pelvis * Vec3::Y).y < -0.9);
        assert!(f.offset.y < -0.3);
        f.roll(1.);
        assert!(f.offset.y.abs() < 0.01);
        assert!((f.pelvis * Vec3::Y).y > 0.99);
    }
}
