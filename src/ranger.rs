//! Auremont's Waykeeper. All measurements are in metres, Y up, neutral pose
//! looking down -Z. Rigid armour follows the joints with smooth cross-fading.
//! The double-faced cloak is skinned separately with live wind and turn inertia
//! so the gold embroidery and crimson velvet lining flex continuously.
use crate::textures::{attach_tangents, surface_pair, SurfaceKind};
use bevy::{
    asset::RenderAssetUsages,
    math::Affine3A,
    prelude::*,
    render::{
        mesh::Indices,
        render_resource::{Face, PrimitiveTopology},
    },
};
use std::collections::HashMap;
use std::f32::consts::{PI, TAU};

#[path = "mountpose.rs"]
mod mountpose;

#[derive(Resource, Default)]
pub struct LegacyRangerMode {
    pub enabled: bool,
}

pub struct RangerPlugin;

impl Plugin for RangerPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<LegacyRangerMode>()
            .add_systems(Startup, outfit)
            .add_systems(Update, play_pose.after(crate::animate));
    }
}

#[derive(Component)]
struct Traveller;

#[derive(Component, Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub(crate) enum Bone {
    Root,
    Pelvis,
    Chest,
    Head,
    Plume,
    Scabbard,
    Arm(i8),
    Elbow(i8),
    Hand(i8),
    Thigh(i8),
    Knee(i8),
    Foot(i8),
    Cape(u8),
}

impl Bone {
    fn bind(self) -> Vec3 {
        match self {
            Self::Root => Vec3::ZERO,
            Self::Pelvis => Vec3::Y * 0.975,
            Self::Chest => Vec3::Y * 0.105,
            Self::Head => Vec3::Y * 0.452,
            Self::Plume => Vec3::new(0., 0.268, 0.042),
            Self::Scabbard => Vec3::new(-0.232, -0.028, 0.062),
            Self::Arm(s) => Vec3::new(s as f32 * 0.235, 0.334, 0.),
            Self::Elbow(_) => Vec3::NEG_Y * 0.298,
            Self::Hand(_) => Vec3::NEG_Y * 0.256,
            Self::Thigh(s) => Vec3::new(s as f32 * 0.1, -0.044, 0.),
            Self::Knee(_) => Vec3::NEG_Y * 0.43,
            Self::Foot(_) => Vec3::NEG_Y * 0.419,
            Self::Cape(0) => Vec3::new(0., 0.349, 0.157),
            Self::Cape(_) => Vec3::NEG_Y * 0.249,
        }
    }
}

#[derive(Component)]
struct Silk(Vec<Vec3>);

#[derive(Default)]
struct PoseSmoother {
    bones: HashMap<Bone, Transform>,
    last_pos: Option<Vec2>,
    last_mounted: bool,
    last_facing: f32,
    turn_rate: f32,
    was_airborne: bool,
    landing_dip: f32,
    cape_lag: f32,
}

fn wrap_angle(a: f32) -> f32 {
    a.sin().atan2(a.cos())
}

#[allow(clippy::too_many_arguments)]
fn play_pose(
    view: Res<crate::View>,
    time: Res<Time>,
    climate: Option<Res<crate::weather::Climate>>,
    gallery: Option<Res<crate::gallery::Tour>>,
    reel: Option<Res<crate::reel::Reel>>,
    characters: Option<Res<crate::character::Characters>>,
    legacy_mode: Option<Res<LegacyRangerMode>>,
    eye: Query<&Transform, (With<Camera3d>, Without<Traveller>, Without<Bone>)>,
    mut actor: Single<(&mut Transform, &mut Visibility), With<Traveller>>,
    mut parts: Query<(&Bone, &mut Transform), Without<Traveller>>,
    silk: Query<(&Silk, &Mesh3d)>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut state: Local<PoseSmoother>,
) {
    let (placement, vis) = &mut *actor;
    let suppress_legacy = characters.is_some()
        && !legacy_mode.as_ref().is_some_and(|m| m.enabled)
        && gallery.is_none()
        && reel.is_none();
    if suppress_legacy {
        **vis = Visibility::Hidden;
        state.last_pos = None;
        return;
    }
    // The chase arm can collapse against a wall. Hide the model for
    // the few frames the view is inside its helmet or cloak.
    let body = Vec3::new(view.pos.x, view.motion.feet, -view.pos.y);
    let embedded = eye.iter().any(|cam| {
        let d = cam.translation - body - Vec3::Y * if view.mounted { 0.8 } else { 0. };
        d.xz().length_squared() < 0.41 * 0.41 && (-0.2..1.92).contains(&d.y)
    });
    let show = !view.aerial && view.third && !embedded;
    **vis = if show {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if !show {
        state.last_pos = None;
        return;
    }

    let dt = time.delta_secs().clamp(0.0001, 0.08);
    let now = time.elapsed_secs();
    let motion = &view.motion;
    let wind = climate.as_ref().map_or(0.16, |c| c.wind());

    // A delayed shoulder or wrist would pull the hands away from the oars.
    let rowing = view.boats.active.is_some();
    let snap = rowing
        || gallery.is_some()
        || state.last_pos.is_none_or(|p| p.distance(view.pos) > 2.5)
        || state.last_mounted != view.mounted;
    if snap {
        state.turn_rate = 0.;
        state.cape_lag = 0.;
        state.landing_dip = 0.;
    } else {
        let raw_turn = wrap_angle(motion.facing - state.last_facing) / dt;
        let alpha = 1. - (-dt * 8.5).exp();
        state.turn_rate += (raw_turn.clamp(-4.5, 4.5) - state.turn_rate) * alpha;
        state.cape_lag += (state.turn_rate - state.cape_lag) * (1. - (-dt * 5.2).exp());
    }
    let airborne = matches!(
        motion.action,
        crate::motion::Action::Jump | crate::motion::Action::Fall
    );
    if !snap && state.was_airborne && !airborne && !view.mounted {
        state.landing_dip = 1.;
    }
    state.landing_dip = (state.landing_dip - dt * 4.5).max(0.);
    state.was_airborne = airborne;
    state.last_pos = (!rowing).then_some(view.pos);
    state.last_mounted = view.mounted;
    state.last_facing = motion.facing;

    placement.translation = body;
    placement.rotation = Quat::from_rotation_y(-motion.facing);
    if rowing {
        **placement = crate::boat::seat(view.pos, motion.facing);
        placement.rotate_local_y(PI);
    } else if view.mounted {
        let horse = crate::horse::body(motion.speed, motion.phase, motion.vertical, airborne);
        **placement = placement.mul_transform(horse);
    }

    // Subtle secondary expressiveness layered on top of the exact base pose:
    // head gaze toward camera, gentle banking into turns, and landing recoil.
    let gaze_allowed = !rowing
        && !matches!(
            motion.action,
            crate::motion::Action::Climb
                | crate::motion::Action::Mantle
                | crate::motion::Action::Roll
                | crate::motion::Action::Swim
        );
    let rel_yaw = if gaze_allowed && gallery.is_none() {
        wrap_angle(view.heading - motion.facing).clamp(-0.72, 0.72)
    } else {
        0.
    };
    let rel_pitch = if gaze_allowed && gallery.is_none() {
        (view.tilt * 0.42).clamp(-0.28, 0.34)
    } else {
        0.
    };
    let bank = if gaze_allowed {
        (-state.turn_rate * (motion.speed / 7.5).clamp(0., 1.) * 0.052).clamp(-0.14, 0.14)
    } else {
        0.
    };
    let dip = state.landing_dip * state.landing_dip;
    let cape_lag = state.cape_lag;

    let sample = |bone: Bone| {
        let mut p = if rowing {
            mountpose::row(bone, motion.phase)
        } else if view.mounted {
            mountpose::mounted(bone, motion, now)
        } else {
            crate::pose::pose(bone, motion, now)
        };
        match bone {
            Bone::Root if dip > 0.001 => {
                p.translation.y -= 0.085 * dip;
            }
            Bone::Chest => {
                p.rotation =
                    Quat::from_rotation_z(bank) * Quat::from_rotation_x(-0.09 * dip) * p.rotation;
            }
            Bone::Head if rel_yaw != 0. || rel_pitch != 0. => {
                // In local -Z forward space, negative yaw turns right (+heading).
                p.rotation = Quat::from_rotation_y(-rel_yaw * 0.62)
                    * Quat::from_rotation_x(rel_pitch)
                    * p.rotation;
            }
            Bone::Plume => {
                let flutter =
                    (now * (3.8 + wind * 5.2) + motion.phase * TAU).sin() * (0.04 + 0.08 * wind);
                p.rotation = Quat::from_rotation_x(-wind * 0.22 + flutter)
                    * Quat::from_rotation_y(-cape_lag * 0.09)
                    * p.rotation;
            }
            Bone::Thigh(_) if dip > 0.001 => {
                p.rotation = Quat::from_rotation_x(0.24 * dip) * p.rotation;
            }
            Bone::Knee(_) if dip > 0.001 => {
                p.rotation = Quat::from_rotation_x(-0.46 * dip) * p.rotation;
            }
            Bone::Foot(_) if dip > 0.001 => {
                p.rotation = Quat::from_rotation_x(0.22 * dip) * p.rotation;
            }
            _ => {}
        }
        p
    };

    for (&bone, mut xform) in &mut parts {
        let mut target = sample(bone);
        target.translation += bone.bind();
        let blended = if snap {
            target
        } else {
            let rate = match bone {
                Bone::Head | Bone::Plume | Bone::Scabbard => 12.,
                Bone::Root => 22.,
                _ => 17.,
            };
            let blend = 1. - (-dt * rate).exp();
            let prev = state.bones.get(&bone).copied().unwrap_or(target);
            Transform {
                translation: prev.translation.lerp(target.translation, blend),
                rotation: prev.rotation.slerp(target.rotation, blend),
                scale: Vec3::ONE,
            }
        };
        state.bones.insert(bone, blended);
        *xform = blended;
    }

    // Build joint transforms in chest space, blending adjacent joints
    // within six centimetres of each hinge, with live wind & centrifugal lag.
    let mut joints = [Affine3A::IDENTITY; 4];
    let mut parent = Affine3A::IDENTITY;
    for (i, joint) in joints.iter_mut().enumerate() {
        let bone = Bone::Cape(i as u8);
        let mut target = sample(bone);
        let extra_wind = -wind * [0.14, 0.11, 0.09, 0.07][i];
        let lag_roll = (state.cape_lag * [0.04, 0.07, 0.09, 0.11][i]).clamp(-0.34, 0.34);
        target.rotation =
            Quat::from_rotation_z(lag_roll) * Quat::from_rotation_x(extra_wind) * target.rotation;
        target.translation += bone.bind();
        let blended = if snap {
            target
        } else {
            let blend = 1. - (-dt * 12.).exp();
            let prev = state.bones.get(&bone).copied().unwrap_or(target);
            Transform {
                translation: prev.translation.lerp(target.translation, blend),
                rotation: prev.rotation.slerp(target.rotation, blend),
                scale: Vec3::ONE,
            }
        };
        state.bones.insert(bone, blended);
        parent *= blended.compute_affine();
        *joint = parent * Affine3A::from_translation(Vec3::Y * (0.249 * i as f32));
    }

    let speed_factor = (motion.speed / 8.5).clamp(0., 1.4);
    let swim_factor = f32::from(motion.action == crate::motion::Action::Swim);
    let wave_freq = 3.1 + wind * 4.5 + speed_factor * 3.8;
    let wave_amp = 0.011 + 0.014 * wind + 0.013 * speed_factor + 0.012 * swim_factor;

    for (bind, handle) in &silk {
        let Some(mesh) = meshes.get_mut(handle.id()) else {
            continue;
        };
        let Some(bevy::render::mesh::VertexAttributeValues::Float32x3(out)) =
            mesh.attribute_mut(Mesh::ATTRIBUTE_POSITION)
        else {
            continue;
        };
        for (&p, v) in bind.0.iter().zip(out) {
            let joint = (-p.y / 0.249 - 0.5).clamp(0., 3.);
            let a = joint.floor() as usize;
            let w = ((joint.fract() - 0.24) / 0.52).clamp(0., 1.);
            let weight = (-p.y / 0.91).clamp(0., 1.);
            let ripple = (now * wave_freq + p.x * 11.5 + p.y * 6.4).sin()
                + 0.45 * (now * (wave_freq * 1.63) - p.x * 18. + p.y * 9.2).cos();
            let swing_x = -state.cape_lag * 0.055 * weight * weight;
            let disp = Vec3::new(swing_x, 0., ripple * weight * weight * wave_amp);
            let displaced = p + disp;
            *v = joints[a]
                .transform_point3(displaced)
                .lerp(joints[(a + 1).min(3)].transform_point3(displaced), w)
                .to_array();
        }
        mesh.compute_smooth_normals();
    }
}

// Surface classes share one colour-neutral material per finish and a tint per
// vertex, paired with procedural tangent-space normal maps.
const CLOTH: usize = 0;
const HIDE: usize = 1;
const METAL: usize = 2;
const BRASS: usize = 3;
const VELVET: usize = 4;

const STORM: u32 = 0x223850;
const NAVY: u32 = 0x13243a;
const LINING: u32 = 0x6b1d28;
const CRIMSON: u32 = 0x8d1f2a;
const PITCH: u32 = 0x14151a;
const OX: u32 = 0x4b281c;
const SADDLE: u32 = 0x865638;
const SOLE: u32 = 0x261a17;
const STEEL: u32 = 0x6f7d89;
const BRIGHT_STEEL: u32 = 0x8795a2;
const IRON: u32 = 0x384350;
const GOLD: u32 = 0xd6a049;
const THREAD: u32 = 0xf2cd7c;
const ANTIQUE: u32 = 0x8e5f2b;
const RUBY: u32 = 0xa42228;

fn v(x: f32, y: f32, z: f32) -> Vec3 {
    Vec3::new(x, y, z)
}

#[derive(Default)]
struct Shape {
    pos: Vec<[f32; 3]>,
    uv: Vec<[f32; 2]>,
    col: Vec<[f32; 4]>,
    ix: Vec<u32>,
}

impl Shape {
    fn point(&mut self, p: Vec3, uv: [f32; 2], rgb: u32, lum: f32) -> u32 {
        let i = self.pos.len() as u32;
        let linear = Color::srgb_u8((rgb >> 16) as u8, (rgb >> 8) as u8, rgb as u8).to_linear();
        self.pos.push(p.to_array());
        self.uv.push(uv);
        self.col
            .push([linear.red * lum, linear.green * lum, linear.blue * lum, 1.]);
        i
    }
    fn finish(self) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, self.pos)
        .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, self.uv)
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, self.col)
        .with_inserted_indices(Indices::U32(self.ix))
        .with_computed_smooth_normals();
        attach_tangents(&mut mesh);
        mesh
    }
    // Horizontal sections (height, half width, half depth, depth offset).
    fn loft(&mut self, x: f32, rings: &[(f32, f32, f32, f32)], color: u32, n: usize, pleats: f32) {
        let base = self.pos.len() as u32;
        for (r, &(y, w, d, z)) in rings.iter().enumerate() {
            for i in 0..n {
                let a = i as f32 * TAU / n as f32;
                let wrinkle = (a * 9. + y * 3.4).cos();
                let k = 1. + pleats * wrinkle;
                let p = v(x + w * k * a.sin(), y, z + d * k * a.cos());
                let patina = 0.95 + 0.04 * (p.dot(v(51., 71., 109.))).sin() + pleats * wrinkle * 2.;
                self.point(p, [i as f32 / n as f32, y * 2.4], color, patina);
                let index = base + (r * n + i) as u32;
                let next = base + (r * n + (i + 1) % n) as u32;
                if r > 0 {
                    let s = n as u32;
                    self.ix
                        .extend([index - s, next - s, index, index, next - s, next]);
                }
                if i > 0 && i + 1 < n {
                    if r == 0 {
                        self.ix.extend([base, next, index]);
                    }
                    if r + 1 == rings.len() {
                        self.ix.extend([base + (n * r) as u32, index, next]);
                    }
                }
            }
        }
    }
    fn globe(&mut self, center: Vec3, r: Vec3, color: u32, n: usize) {
        let profile: Vec<_> = (0..=n / 2)
            .map(|i| {
                let a = PI * (i as f32 / (n / 2) as f32 - 0.5) * 0.985;
                (
                    center.y + r.y * a.sin(),
                    a.cos() * r.x,
                    a.cos() * r.z,
                    center.z,
                )
            })
            .collect();
        self.loft(center.x, &profile, color, n, 0.);
    }
    fn band(&mut self, x: f32, y: f32, z: f32, rx: f32, rz: f32, h: f32, color: u32) {
        self.loft(
            x,
            &[
                (y - h * 0.5, rx * 0.98, rz * 0.98, z),
                (y - h * 0.35, rx, rz, z),
                (y + h * 0.35, rx, rz, z),
                (y + h * 0.5, rx * 0.98, rz * 0.98, z),
            ],
            color,
            24,
            0.,
        );
    }
    fn line(&mut self, p: Vec3, q: Vec3, r: f32, color: u32) {
        let d = (q - p).normalize_or_zero();
        if d == Vec3::ZERO {
            return;
        }
        let t = d.any_orthonormal_vector();
        let b = d.cross(t);
        let base = self.pos.len() as u32;
        for (ci, c) in [p, q].into_iter().enumerate() {
            for i in 0..6 {
                let a = TAU * i as f32 / 6.;
                self.point(
                    c + (t * a.cos() + b * a.sin()) * r,
                    [i as f32 / 6., ci as f32 * p.distance(q) * 4.],
                    color,
                    1.,
                );
            }
        }
        for i in 0..6 {
            let a = base + i;
            let b = base + (i + 1) % 6;
            self.ix.extend([a, b, a + 6, a + 6, b, b + 6]);
            if i > 0 && i < 5 {
                self.ix.extend([base, b, a, base + 6, a + 6, b + 6]);
            }
        }
    }
    fn cord(&mut self, path: &[(Vec3, f32)], color: u32, n: usize) {
        if path.len() < 2 {
            return;
        }
        let mut axis = Vec3::X;
        let base = self.pos.len() as u32;
        let k = n as u32;
        for (i, &(p, r)) in path.iter().enumerate() {
            let tangent = (path[(i + 1).min(path.len() - 1)].0 - path[i.saturating_sub(1)].0)
                .normalize_or_zero();
            if axis.dot(tangent).abs() > 0.98 {
                axis = tangent.any_orthonormal_vector();
            }
            let b = tangent.cross(axis).normalize_or_zero();
            axis = b.cross(tangent);
            let v_coord = i as f32 / (path.len() - 1) as f32;
            let lum = 0.92 + 0.1 * (1. - v_coord);
            for j in 0..n {
                let a = TAU * j as f32 / n as f32;
                let offset = (axis * a.cos() + b * a.sin()) * r.max(0.0005);
                self.point(p + offset, [j as f32 / n as f32, v_coord * 3.], color, lum);
                if i > 0 {
                    let cur = base + (i * n + j) as u32;
                    let next = base + (i * n + (j + 1) % n) as u32;
                    self.ix
                        .extend([cur - k, next - k, cur, cur, next - k, next]);
                }
            }
        }
    }
    fn pin(&mut self, x: f32, y: f32, z: f32, r: f32, color: u32) {
        self.globe(v(x, y, z), Vec3::splat(r), color, 8);
    }
    fn plate(
        &mut self,
        nu: usize,
        nv: usize,
        color: u32,
        flip: bool,
        mut at: impl FnMut(f32, f32) -> Vec3,
    ) {
        let start = self.pos.len() as u32;
        let stride = nu as u32 + 1;
        for j in 0..=nv {
            let v_coord = j as f32 / nv as f32;
            for i in 0..=nu {
                let u_coord = i as f32 / nu as f32;
                let p = at(u_coord, v_coord);
                let shade = 0.94 + 0.06 * (u_coord * PI).sin();
                self.point(p, [u_coord, v_coord], color, shade);
                if i < nu && j < nv {
                    let a = start + j as u32 * stride + i as u32;
                    if flip {
                        self.ix
                            .extend([a, a + stride, a + 1, a + 1, a + stride, a + stride + 1]);
                    } else {
                        self.ix
                            .extend([a, a + 1, a + stride, a + 1, a + stride + 1, a + stride]);
                    }
                }
            }
        }
    }
}

// The cape is shaped in the first cloak joint's frame. All embroidery and the
// inner crimson velvet lining are sampled on the same draped folds.
fn fold(u: f32, h: f32, layer: f32) -> Vec3 {
    let wave = (u * 18.5 + h * 2.1).sin();
    let weight = (h / 0.91).clamp(0., 1.);
    let width = 0.222 + 0.078 * weight + 0.026 * (h * 6.2).cos();
    let tip = weight.powi(5) * (u.abs() * 0.088 + 0.017 * wave - 0.036 * (u * 9.).cos());
    v(
        u * width,
        -h + tip,
        0.024 + 0.089 * weight - u * u * (0.086 + weight * 0.015)
            + (wave * 0.022 + (u * 34.2 + 0.9).cos() * 0.007) * (0.6 + 0.4 * weight)
            + layer,
    )
}

fn applique(mesh: &mut Shape, points: &[[f32; 2]], color: u32, depth: f32) {
    for p in points.windows(2) {
        let u = fold(p[0][0], p[0][1], depth);
        let v = fold(p[1][0], p[1][1], depth);
        mesh.line(u, v, 0.0025, color);
    }
}

fn mantle() -> Shape {
    let mut m = Shape::default();
    let (cols, rows) = (96u32, 64u32);
    // Outer royal navy & storm-blue wool shell (faces +Z outward).
    for row in 0..=rows {
        for col in 0..=cols {
            let u = col as f32 * 2. / cols as f32 - 1.;
            let h = row as f32 * 0.91 / rows as f32;
            let p = fold(u, h, 0.0015);
            let wear = (p.x * 323. + p.y * 921.).cos();
            let shade = 0.87 + 0.24 * (u * 18.5 + h * 2.1).sin() + 0.045 * wear;
            let edge = col.min(cols - col);
            let color = if edge == 0 || row == rows {
                LINING
            } else if edge <= 2 || row >= rows - 2 {
                GOLD
            } else if edge < 6 || row > rows - 6 {
                NAVY
            } else {
                STORM
            };
            let i = m.point(p, [u * 0.45 + 0.5, h * 1.8], color, shade);
            if col < cols && row < rows {
                let j = i + cols + 1;
                m.ix.extend([i, j, i + 1, j, j + 1, i + 1]);
            }
        }
    }
    // Dedicated inner crimson velvet lining (faces -Z inward with reversed winding).
    let inner_base = m.pos.len() as u32;
    for row in 0..=rows {
        for col in 0..=cols {
            let u = col as f32 * 2. / cols as f32 - 1.;
            let h = row as f32 * 0.91 / rows as f32;
            let p = fold(u, h, -0.0042);
            let shade = 0.85 + 0.18 * (u * 18.5 + h * 2.1).sin();
            let edge = col.min(cols - col);
            let color = if edge <= 1 || row >= rows - 1 {
                GOLD
            } else if edge < 4 || row > rows - 4 {
                LINING
            } else {
                CRIMSON
            };
            let i = m.point(p, [u * 0.45 + 0.5, h * 1.8], color, shade);
            if col < cols && row < rows {
                let j = i + cols + 1;
                m.ix.extend([i, i + 1, j, j, i + 1, j + 1]);
            }
        }
    }
    // Stitch the bottom hem between outer and inner shells so edge views stay solid.
    let stride = cols + 1;
    let outer_hem = rows * stride;
    let inner_hem = inner_base + rows * stride;
    for col in 0..cols {
        let o0 = outer_hem + col;
        let o1 = o0 + 1;
        let i0 = inner_hem + col;
        let i1 = i0 + 1;
        m.ix.extend([o0, i0, o1, o1, i0, i1]);
    }
    let path = |count: usize, f: &dyn Fn(f32) -> [f32; 2]| {
        (0..=count)
            .map(|i| f(i as f32 / count as f32))
            .collect::<Vec<_>>()
    };
    for s in [-1., 1.] {
        applique(
            &mut m,
            &path(32, &|t| [s * 0.913, t * 0.858]),
            ANTIQUE,
            0.0024,
        );
        for i in 1..13 {
            let h = i as f32 * 0.061;
            let u = 0.946 * s;
            m.globe(fold(u, h, 0.0028), v(0.0025, 0.0068, 0.0026), THREAD, 6);
        }
    }
    applique(&mut m, &path(96, &|t| [t * 2. - 1., 0.862]), THREAD, 0.0026);
    // Scalloped gold hem tassels & pendants along the bottom border.
    for i in 0..17 {
        let u = -0.92 + i as f32 * (1.84 / 16.);
        let root = fold(u, 0.904, 0.001);
        let tip = root + v(0., -0.024, 0.003);
        m.line(root, tip, 0.0024, GOLD);
        m.globe(tip, v(0.0046, 0.0068, 0.0046), THREAD, 6);
    }
    // The evening star over the lake. Two rings enclose the long vertical
    // needle and six short compass points. Open wings extend into the side folds.
    let centre = 0.342;
    for (rad, col) in [(0.092, GOLD), (0.107, ANTIQUE)] {
        applique(
            &mut m,
            &path(92, &|t| {
                [
                    (TAU * t).cos() * rad / 0.221,
                    centre + (TAU * t).sin() * rad,
                ]
            }),
            col,
            0.0032,
        );
    }
    for i in 0..8 {
        let t = i as f32 * PI / 4.;
        let len = if i == 2 {
            0.199
        } else if i == 6 {
            0.153
        } else if i % 2 == 0 {
            0.122
        } else {
            0.073
        };
        for s in [-1., 1.] {
            let base = m.pos.len() as u32;
            for j in 0..=24 {
                let f = j as f32 / 24.;
                let q = (1. - f) * if i % 2 == 0 { 0.027 } else { 0.016 };
                for w in [0., s * q] {
                    let x = ((len * f) * t.cos() - w * t.sin()) / 0.22;
                    let h = centre + len * f * t.sin() + w * t.cos();
                    let p = fold(x, h, 0.0052 + (1. - f) * 0.0022 - w.abs() * 0.05);
                    let a = m.point(p, [p.x, p.y], if s > 0. { THREAD } else { GOLD }, 0.96);
                    if j > 0 && (a - base) % 2 == 1 {
                        if s < 0. {
                            m.ix.extend([a - 3, a - 1, a - 2, a - 2, a - 1, a]);
                        } else {
                            m.ix.extend([a - 3, a - 2, a - 1, a - 2, a, a - 1]);
                        }
                    }
                }
            }
        }
    }
    m.globe(fold(0., centre, 0.0082), v(0.022, 0.022, 0.0085), GOLD, 14);
    m.globe(
        fold(0., centre, 0.0145),
        v(0.0135, 0.0135, 0.0065),
        RUBY,
        12,
    );
    for s in [-1., 1.] {
        for i in 0..4 {
            let k = i as f32;
            applique(
                &mut m,
                &path(24, &|t| {
                    let u = 0.44 + t * (0.36 - 0.04 * k);
                    [u * s, centre - 0.036 - 0.115 * t.powi(2) + 0.027 * k]
                }),
                if i % 2 == 0 { GOLD } else { ANTIQUE },
                0.0036,
            );
        }
        for i in 0..3 {
            let k = i as f32;
            applique(
                &mut m,
                &path(30, &|t| {
                    [
                        s * (0.31 - 0.049 * k) * (1. - t),
                        centre + 0.118 + 0.039 * k + t * 0.11,
                    ]
                }),
                GOLD,
                0.0032,
            );
        }
    }
    for i in 0..4 {
        let h = centre + 0.285 + i as f32 * 0.034;
        m.globe(fold(0., h, 0.004), v(0.0042, 0.0092, 0.0032), GOLD, 8);
    }
    m
}

type Garb = [Shape; 5];

fn gorget(g: &mut Garb) {
    // Quilted under-doublet and high armored collar.
    g[CLOTH].loft(
        0.,
        &[
            (0.003, 0.159, 0.101, 0.),
            (0.104, 0.161, 0.113, 0.),
            (0.244, 0.214, 0.12, -0.005),
            (0.332, 0.241, 0.128, 0.),
            (0.371, 0.219, 0.118, 0.),
            (0.423, 0.113, 0.087, 0.),
            (0.482, 0.087, 0.076, 0.),
        ],
        NAVY,
        36,
        0.026,
    );
    // Articulated steel gorget collar protecting the throat & clavicles.
    g[METAL].loft(
        0.,
        &[
            (0.372, 0.164, 0.116, -0.006),
            (0.415, 0.122, 0.098, -0.005),
            (0.456, 0.097, 0.086, -0.003),
            (0.478, 0.092, 0.083, -0.002),
        ],
        BRIGHT_STEEL,
        32,
        0.,
    );
    g[BRASS].band(0., 0.475, -0.002, 0.095, 0.086, 0.011, GOLD);
    // Shaped Gothic cuirass with flared chest, waist taper and overlapping belly lames.
    g[METAL].loft(
        0.,
        &[
            (0.071, 0.152, 0.122, 0.),
            (0.18, 0.194, 0.136, -0.014),
            (0.262, 0.212, 0.154, -0.017),
            (0.324, 0.216, 0.144, -0.013),
            (0.378, 0.181, 0.108, 0.),
        ],
        STEEL,
        36,
        0.,
    );
    // Vertical Gothic tapul (central pectoral ridge) + embossed Auremont star on sternum.
    g[METAL].cord(
        &[
            (v(0., 0.10, -0.145), 0.007),
            (v(0., 0.19, -0.160), 0.010),
            (v(0., 0.27, -0.175), 0.011),
            (v(0., 0.34, -0.158), 0.008),
        ],
        BRIGHT_STEEL,
        8,
    );
    let star_c = v(0., 0.258, -0.174);
    g[BRASS].globe(star_c, v(0.017, 0.017, 0.008), GOLD, 12);
    g[VELVET].globe(star_c - Vec3::Z * 0.006, v(0.0085, 0.0085, 0.005), RUBY, 10);
    for i in 0..8 {
        let a = i as f32 * PI / 4.;
        let len = if i % 2 == 0 { 0.054 } else { 0.032 };
        let dx = a.cos() * len;
        let dy = a.sin() * len;
        let curve = dx * dx * 1.45 + dy * dy * 0.55;
        let tip = star_c + v(dx, dy, curve);
        g[BRASS].line(star_c - Vec3::Z * 0.002, tip, 0.0034, THREAD);
    }
    // Articulated fauld / plackart belly lames with brass border & rivets.
    for i in 0..3 {
        let y = 0.016 + i as f32 * 0.047;
        let x = 0.165 + i as f32 * 0.009;
        g[METAL].loft(
            0.,
            &[
                (y - 0.034, x + 0.01, 0.13, -0.005),
                (y + 0.009, x, 0.12, -0.004),
                (y + 0.024, x + 0.005, 0.124, -0.006),
            ],
            if i == 2 { STEEL } else { IRON },
            28,
            0.,
        );
        g[BRASS].band(0., y - 0.03, -0.005, x + 0.01, 0.132, 0.008, GOLD);
    }
    // Gothic chest flutes, cloak shoulder mantle, ornate fibula clasps & draped chain.
    for s in [-1., 1.] {
        for j in 0..3 {
            let y = 0.145 + 0.033 * j as f32;
            g[BRASS].line(
                v(0., y, -0.169),
                v(s * 0.158, y + 0.102, -0.118),
                0.0036,
                GOLD,
            );
        }
        // Sculpted shoulder mantle capelet with plush crimson trim.
        g[CLOTH].globe(
            v(s * 0.127, 0.371, 0.025),
            v(0.154, 0.062, 0.142),
            STORM,
            24,
        );
        g[BRASS].globe(
            v(s * 0.138, 0.361, -0.123),
            v(0.035, 0.036, 0.013),
            GOLD,
            18,
        );
        g[METAL].globe(
            v(s * 0.138, 0.361, -0.132),
            v(0.023, 0.025, 0.009),
            IRON,
            14,
        );
        g[VELVET].pin(s * 0.138, 0.361, -0.141, 0.010, RUBY);
        for k in 0..4 {
            let a = k as f32 * PI * 0.5;
            g[BRASS].pin(
                s * 0.138 + a.cos() * 0.026,
                0.361 + a.sin() * 0.026,
                -0.132,
                0.0055,
                THREAD,
            );
        }
    }
    for i in 0..3 {
        let x = i as f32;
        g[if i == 2 { VELVET } else { CLOTH }].loft(
            0.,
            &[
                (0.327 + 0.035 * x, 0.158 - 0.016 * x, 0.121, 0.01),
                (
                    0.371 + 0.033 * x,
                    0.229 - 0.04 * x,
                    0.155 - 0.014 * x,
                    0.014,
                ),
                (0.403 + 0.035 * x, 0.184 - 0.036 * x, 0.126, 0.021),
            ],
            if i == 2 { CRIMSON } else { STORM },
            36,
            0.055,
        );
    }
    // Draped brass fibula chain connecting the twin shoulder clasps across the chest.
    for i in 0..15 {
        let t = i as f32 / 14.;
        let sag = (PI * t).sin();
        let p = v(0.272 * (t - 0.5), 0.362 - 0.064 * sag, -0.132 - 0.042 * sag);
        g[BRASS].globe(
            p,
            v(0.0125, 0.0075, 0.008),
            if i % 2 == 0 { GOLD } else { THREAD },
            10,
        );
    }
    // Stitched leather cross-baldric with embossed brass studs & front buckle.
    let path = [
        v(-0.152, 0.377, -0.118),
        v(-0.106, 0.300, -0.156),
        v(-0.043, 0.24, -0.176),
        v(0.029, 0.167, -0.167),
        v(0.091, 0.097, -0.128),
        v(0.162, 0.018, -0.072),
    ];
    for pp in path.windows(2) {
        g[HIDE].line(pp[0], pp[1], 0.022, OX);
        g[HIDE].line(
            pp[0] - Vec3::Z * 0.008,
            pp[1] - Vec3::Z * 0.008,
            0.016,
            SADDLE,
        );
    }
    for p in path {
        g[BRASS].pin(p.x, p.y, p.z - 0.023, 0.0065, GOLD);
    }
}

fn helm(g: &mut Garb) {
    // Inner dark mail/arming cap so ocular slit shows realistic shadow depth.
    g[CLOTH].loft(
        0.,
        &[
            (-0.024, 0.077, 0.079, 0.),
            (0.055, 0.091, 0.099, 0.),
            (0.164, 0.103, 0.118, -0.009),
            (0.202, 0.092, 0.108, -0.003),
        ],
        PITCH,
        24,
        0.,
    );
    // Main gothic sallet skull with swept silhouette and crisp dorsal crest.
    g[METAL].loft(
        0.,
        &[
            (0.068, 0.104, 0.112, 0.052),
            (0.088, 0.124, 0.130, 0.034),
            (0.142, 0.120, 0.129, 0.006),
            (0.198, 0.117, 0.121, 0.),
            (0.228, 0.105, 0.103, 0.003),
            (0.258, 0.069, 0.074, 0.004),
            (0.272, 0.031, 0.045, 0.011),
            (0.275, 0.009, 0.021, 0.012),
        ],
        STEEL,
        40,
        0.,
    );
    // Three overlapping articulated lobster-tail nape lames fanning behind the neck.
    for i in 0..3 {
        let t = i as f32;
        let y0 = 0.074 - t * 0.024;
        let z_shift = 0.044 + t * 0.022;
        let rad_x = 0.116 + t * 0.009;
        let rad_z = 0.106 + t * 0.012;
        g[METAL].plate(
            24,
            3,
            if i == 1 { BRIGHT_STEEL } else { STEEL },
            false,
            |u, vv| {
                let a = (u - 0.5) * PI * 1.15;
                let flare = 1. + vv * 0.09;
                v(
                    a.sin() * rad_x * flare,
                    y0 - vv * 0.028,
                    z_shift + a.cos() * rad_z * flare - 0.045,
                )
            },
        );
        // Gold piping along the bottom rim of each nape lame.
        let pts: Vec<_> = (0..=14)
            .map(|k| {
                let u = k as f32 / 14.;
                let a = (u - 0.5) * PI * 1.15;
                (
                    v(
                        a.sin() * rad_x * 1.09,
                        y0 - 0.028,
                        z_shift + a.cos() * rad_z * 1.09 - 0.045,
                    ),
                    0.0036,
                )
            })
            .collect();
        g[BRASS].cord(&pts, GOLD, 6);
    }
    // Gilded brow bands and encircling brass rivets.
    g[BRASS].band(0., 0.088, 0.034, 0.126, 0.132, 0.011, GOLD);
    for h in [0.156, 0.175] {
        g[BRASS].band(0., h, 0.006, 0.122, 0.130, 0.0075, GOLD);
    }
    for i in 0..24 {
        let a = i as f32 * TAU / 24.;
        g[BRASS].pin(
            0.121 * a.sin(),
            0.165,
            0.006 + 0.129 * a.cos(),
            0.0056,
            THREAD,
        );
    }
    // Sculpted sagittal comb keel running from brow to nape + crest socket.
    let ridge = [
        (v(0., 0.086, 0.168), 0.009),
        (v(0., 0.144, 0.137), 0.010),
        (v(0., 0.214, 0.116), 0.011),
        (v(0., 0.262, 0.072), 0.012),
        (v(0., 0.281, 0.021), 0.012),
        (v(0., 0.275, -0.035), 0.010),
        (v(0., 0.243, -0.095), 0.009),
        (v(0., 0.194, -0.131), 0.008),
    ];
    g[BRASS].cord(&ridge, GOLD, 8);
    // Ornamental plume socket at top-rear of crown.
    g[BRASS].loft(
        0.,
        &[
            (0.256, 0.021, 0.026, 0.042),
            (0.274, 0.025, 0.030, 0.042),
            (0.288, 0.018, 0.022, 0.042),
        ],
        GOLD,
        16,
        0.,
    );
    for s in [-1., 1.] {
        // Visor hinge rosettes & fluted chasing on rear skull.
        g[BRASS].globe(
            v(0.117 * s, 0.142, -0.014),
            v(0.015, 0.031, 0.028),
            GOLD,
            14,
        );
        g[METAL].pin(0.130 * s, 0.142, -0.014, 0.0085, IRON);
        g[BRASS].pin(0.136 * s, 0.142, -0.014, 0.0045, THREAD);
        for j in 0..3 {
            let h = 0.112 + j as f32 * 0.018;
            g[BRASS].line(
                v(0., h - 0.015, 0.160 - j as f32 * 0.011),
                v(s * 0.076, h + 0.013, 0.120 - j as f32 * 0.008),
                0.0026,
                ANTIQUE,
            );
        }
    }
    // Fluted hinged bevor (chin/jaw guard) + dark recessed eye slit + visor brow peak.
    g[METAL].loft(
        0.,
        &[
            (0.012, 0.063, 0.068, -0.042),
            (0.044, 0.098, 0.094, -0.053),
            (0.104, 0.109, 0.115, -0.048),
            (0.125, 0.111, 0.117, -0.050),
        ],
        IRON,
        32,
        0.,
    );
    g[BRASS].band(0., 0.123, -0.050, 0.112, 0.118, 0.006, GOLD);
    // Projecting visor upper brow shield leaving a dramatic horizontal ocular slit.
    g[METAL].loft(
        0.,
        &[
            (0.146, 0.119, 0.135, -0.038),
            (0.162, 0.120, 0.119, -0.028),
            (0.199, 0.112, 0.100, -0.026),
        ],
        BRIGHT_STEEL,
        32,
        0.,
    );
    g[BRASS].band(0., 0.148, -0.038, 0.120, 0.135, 0.007, GOLD);
    // Central nasal divider & angled breather slots.
    g[BRASS].line(v(0., 0.182, -0.144), v(0., 0.046, -0.148), 0.0065, GOLD);
    for i in -3..=3 {
        if i == 0 {
            continue;
        }
        let x = i as f32 * 0.0185;
        let z = -0.164 + 1.34 * x * x;
        g[HIDE].line(v(x, 0.112, z), v(x, 0.064, z + 0.010), 0.0042, PITCH);
    }
}

fn plume(g: &mut Garb) {
    // Gilded crest finial + layered crimson & gold horsehair cascade.
    g[BRASS].globe(v(0., 0.006, 0.), v(0.022, 0.026, 0.022), GOLD, 14);
    g[BRASS].band(0., 0.022, 0., 0.024, 0.024, 0.010, THREAD);
    for i in 0..18 {
        let u = i as f32 / 17. - 0.5;
        let layer = (i % 3) as f32;
        let spread = u * 0.095;
        let arch = 0.085 + 0.025 * (1. - u.abs() * 2.) + layer * 0.014;
        let length = 0.30 + 0.075 * (1. - u.abs() * 1.6) + (i % 2) as f32 * 0.025;
        let mut pts = Vec::with_capacity(9);
        for j in 0..=8 {
            let t = j as f32 / 8.;
            let y = 0.018 + arch * (t * PI * 0.85).sin() - length * t * t * 0.92;
            let z = 0.01 + t * (0.21 + 0.045 * layer) + 0.022 * (t * PI).sin();
            let x = spread * (0.15 + 0.95 * t) + 0.007 * (t * 7. + i as f32).sin();
            let rad = (0.0165 * (1. - 0.72 * t) + 0.002) * (1. - 0.15 * layer);
            pts.push((v(x, y, z), rad));
        }
        let col = if i % 5 == 2 {
            GOLD
        } else if i % 2 == 0 {
            CRIMSON
        } else {
            LINING
        };
        let slot = if i % 5 == 2 { BRASS } else { VELVET };
        g[slot].cord(&pts, col, 7);
    }
    // Twin slender heraldic ribbons trailing subtly along the nape.
    for s in [-1., 1.] {
        let ribbon: Vec<_> = (0..=8)
            .map(|j| {
                let t = j as f32 / 8.;
                (
                    v(
                        s * (0.022 + 0.032 * t + 0.01 * (t * 5.).sin()),
                        -0.02 - 0.27 * t,
                        0.055 + 0.145 * t,
                    ),
                    0.0055 * (1. - 0.45 * t),
                )
            })
            .collect();
        g[VELVET].cord(&ribbon, LINING, 6);
        let tip = ribbon.last().unwrap().0;
        g[BRASS].pin(tip.x, tip.y, tip.z, 0.006, THREAD);
    }
}

fn waist(g: &mut Garb) {
    // Pleated surcoat skirt with deep crimson velvet hem and gold border.
    g[CLOTH].loft(
        0.,
        &[
            (-0.168, 0.208, 0.144, 0.),
            (-0.057, 0.192, 0.135, 0.),
            (0.034, 0.156, 0.12, 0.),
            (0.096, 0.148, 0.11, 0.),
        ],
        NAVY,
        48,
        0.045,
    );
    g[VELVET].band(0., -0.162, 0., 0.212, 0.147, 0.024, CRIMSON);
    g[BRASS].band(0., -0.148, 0., 0.211, 0.146, 0.007, GOLD);
    // Double-stitched oxblood leather sword belt with brass rivets & ornate buckle.
    g[HIDE].band(0., 0.042, 0., 0.180, 0.138, 0.072, OX);
    for s in [-1., 1.] {
        g[HIDE].band(0., 0.041 + s * 0.028, 0., 0.183, 0.140, 0.009, SADDLE);
        for j in 0..5 {
            let a = s * (j as f32 * 0.282 + 0.44);
            g[BRASS].pin(0.181 * a.sin(), 0.046, -0.137 * a.cos(), 0.0064, GOLD);
        }
        // Sculpted 3-lame Gothic steel tassets hanging over the upper thighs.
        for lame in 0..3 {
            let l = lame as f32;
            let y_top = -0.022 - l * 0.050;
            let r_w = 0.186 + l * 0.007;
            let r_d = 0.145 + l * 0.006;
            g[METAL].plate(
                10,
                2,
                if lame == 0 { BRIGHT_STEEL } else { STEEL },
                s < 0.,
                |u, vv| {
                    let a = s * (0.20 + u * 0.85);
                    v(a.sin() * r_w, y_top - vv * 0.048, -a.cos() * r_d)
                },
            );
            let trim_pts: Vec<_> = (0..=8)
                .map(|k| {
                    let u = k as f32 / 8.;
                    let a = s * (0.20 + u * 0.85);
                    (
                        v(
                            a.sin() * (r_w + 0.003),
                            y_top - 0.048,
                            -a.cos() * (r_d + 0.003),
                        ),
                        0.0032,
                    )
                })
                .collect();
            g[BRASS].cord(&trim_pts, ANTIQUE, 6);
        }
        // Tasset suspension leather straps with brass buckles.
        for ang in [0.36_f32, 0.78] {
            let a = s * ang;
            g[HIDE].line(
                v(a.sin() * 0.183, 0.022, -a.cos() * 0.141),
                v(a.sin() * 0.189, -0.036, -a.cos() * 0.147),
                0.010,
                SOLE,
            );
            g[BRASS].pin(a.sin() * 0.194, -0.006, -a.cos() * 0.151, 0.007, GOLD);
        }
        // Ornate buckle frame bars.
        g[BRASS].line(
            v(s * 0.047, 0.015, -0.144),
            v(s * 0.047, 0.071, -0.144),
            0.0065,
            GOLD,
        );
        g[BRASS].line(
            v(-0.047, 0.043 + s * 0.028, -0.144),
            v(0.047, 0.043 + s * 0.028, -0.144),
            0.0065,
            GOLD,
        );
    }
    // Central buckle clasp + hanging belt tongue with brass chape.
    g[BRASS].globe(v(0., 0.043, -0.146), v(0.016, 0.016, 0.010), THREAD, 10);
    g[HIDE].cord(
        &[
            (v(0.032, 0.024, -0.147), 0.016),
            (v(0.036, -0.055, -0.154), 0.015),
            (v(0.038, -0.145, -0.159), 0.013),
        ],
        OX,
        8,
    );
    g[BRASS].globe(v(0.038, -0.154, -0.160), v(0.014, 0.020, 0.010), GOLD, 10);

    // Right hip: leather kidney pouch + Waykeeper's cylindrical map/scroll tube.
    let px = 0.194;
    let py = -0.042;
    g[HIDE].loft(
        px,
        &[
            (py - 0.068, 0.028, 0.057, 0.054),
            (py - 0.050, 0.043, 0.080, 0.051),
            (py + 0.041, 0.051, 0.084, 0.050),
            (py + 0.072, 0.033, 0.062, 0.046),
        ],
        OX,
        18,
        0.,
    );
    g[HIDE].band(px, py + 0.045, 0.053, 0.055, 0.088, 0.050, SADDLE);
    g[HIDE].line(
        v(px + 0.042, py + 0.069, 0.051),
        v(px + 0.053, py - 0.022, 0.051),
        0.011,
        SOLE,
    );
    g[BRASS].pin(px + 0.060, py + 0.006, 0.051, 0.009, GOLD);

    // Rolled leather map-scroll case slung horizontally across the lower-right back.
    let s0 = v(0.01, -0.022, 0.158);
    let s1 = v(0.175, -0.055, 0.118);
    g[HIDE].cord(
        &[(s0, 0.029), (s0.lerp(s1, 0.5), 0.030), (s1, 0.029)],
        SADDLE,
        14,
    );
    for end in [s0, s1] {
        g[BRASS].globe(end, v(0.031, 0.031, 0.031), GOLD, 12);
    }
    for f in [0.28_f32, 0.72] {
        let c = s0.lerp(s1, f);
        g[HIDE].globe(c, v(0.014, 0.033, 0.033), SOLE, 10);
        g[BRASS].pin(c.x, c.y, c.z + 0.033, 0.006, THREAD);
    }
}

fn scabbard(g: &mut Garb) {
    // Arming sword sheathed at the left hip: hilt rises forward-upward (-Z, +Y),
    // leather-bound scabbard sweeps cleanly backward-downward (+Z, -Y).
    let dir = v(-0.07, -0.78, 0.62).normalize();
    let hilt_dir = -dir;
    let mouth = v(0., 0.02, -0.02);
    let tip = mouth + dir * 0.78;
    // Leather-wrapped scabbard body with oval cross-section taper.
    let scabbard_path: Vec<_> = (0..=8)
        .map(|i| {
            let t = i as f32 / 8.;
            (mouth.lerp(tip, t), 0.0235 * (1. - 0.42 * t))
        })
        .collect();
    g[HIDE].cord(&scabbard_path, OX, 12);
    // Chased brass locket (mouth collar), mid suspension band, and pointed chape.
    g[BRASS].cord(
        &[(mouth - dir * 0.006, 0.027), (mouth + dir * 0.065, 0.026)],
        GOLD,
        12,
    );
    let mid = mouth + dir * 0.28;
    g[BRASS].cord(
        &[(mid - dir * 0.018, 0.024), (mid + dir * 0.018, 0.024)],
        GOLD,
        12,
    );
    g[BRASS].cord(
        &[
            (mouth + dir * 0.67, 0.018),
            (mouth + dir * 0.76, 0.012),
            (tip + dir * 0.03, 0.003),
        ],
        GOLD,
        10,
    );
    // Twin leather frog hanger straps linking scabbard bands up to the belt.
    g[HIDE].line(v(0.01, 0.06, -0.02), mouth + dir * 0.04, 0.009, SOLE);
    g[HIDE].line(v(0.02, 0.055, 0.06), mid, 0.009, SOLE);
    g[BRASS].pin(mouth.x - 0.022, mouth.y + 0.02, mouth.z, 0.009, ANTIQUE);
    g[BRASS].pin(mid.x - 0.020, mid.y + 0.01, mid.z, 0.0085, ANTIQUE);

    // Cruciform burnished-steel crossguard with gently curved quillons.
    let guard_c = mouth + hilt_dir * 0.024;
    let guard_side = dir.cross(Vec3::X).normalize_or(Vec3::Z);
    let guard_pts: Vec<_> = (-4i32..=4)
        .map(|i| {
            let u = i as f32 / 4.;
            let bend = dir * (u * u * 0.026);
            (
                guard_c + guard_side * (u * 0.115) + bend,
                0.0095 + 0.005 * (1. - u.abs()) + if i.abs() == 4 { 0.004 } else { 0. },
            )
        })
        .collect();
    g[METAL].cord(&guard_pts, BRIGHT_STEEL, 10);
    g[BRASS].globe(guard_c, v(0.021, 0.018, 0.024), GOLD, 12);

    // Wire-wrapped oxblood hilt grip & faceted brass scent-stopper pommel.
    let pommel = guard_c + hilt_dir * 0.165;
    g[HIDE].cord(
        &[
            (guard_c + hilt_dir * 0.015, 0.0165),
            (guard_c + hilt_dir * 0.085, 0.0150),
            (pommel - hilt_dir * 0.018, 0.0135),
        ],
        LINING,
        12,
    );
    for k in 1..4 {
        let p = guard_c.lerp(pommel, k as f32 * 0.22);
        g[BRASS].globe(p, Vec3::splat(0.0165), THREAD, 10);
    }
    g[BRASS].cord(
        &[
            (pommel - hilt_dir * 0.015, 0.014),
            (pommel + hilt_dir * 0.012, 0.026),
            (pommel + hilt_dir * 0.036, 0.021),
            (pommel + hilt_dir * 0.052, 0.006),
        ],
        GOLD,
        12,
    );
    g[VELVET].globe(pommel + hilt_dir * 0.018, v(0.028, 0.012, 0.012), RUBY, 10);
}

fn sleeves(g: &mut Garb, s: f32) {
    // Quilted crimson-lined gambeson upper sleeve.
    g[CLOTH].loft(
        0.,
        &[
            (-0.306, 0.056, 0.054, 0.),
            (-0.231, 0.066, 0.065, 0.),
            (-0.151, 0.075, 0.076, 0.),
            (-0.03, 0.085, 0.09, 0.),
            (0.032, 0.072, 0.075, 0.),
        ],
        LINING,
        24,
        0.054,
    );
    // Main pauldron dome with heroic flared silhouette.
    g[METAL].globe(
        v(0.014 * s, 0.004, 0.),
        v(0.112, 0.094, 0.132),
        BRIGHT_STEEL,
        28,
    );
    // Gothic haute-piece (upward neck-deflecting ridge on the inner shoulder edge).
    g[METAL].plate(10, 4, BRIGHT_STEEL, s < 0., |u, vv| {
        let a = (u - 0.5) * PI * 0.72;
        v(
            -s * 0.062 - s * vv * 0.014,
            0.052 + vv * 0.046 * (u * PI).sin(),
            a.sin() * 0.096,
        )
    });
    g[BRASS].cord(
        &(0..=8)
            .map(|k| {
                let u = k as f32 / 8.;
                let a = (u - 0.5) * PI * 0.72;
                (
                    v(-s * 0.076, 0.052 + 0.046 * (u * PI).sin(), a.sin() * 0.096),
                    0.004,
                )
            })
            .collect::<Vec<_>>(),
        GOLD,
        6,
    );
    // Circular front besagew (armpit rondel) with brass rim & central boss.
    let rondel = v(-s * 0.022, -0.056, -0.104);
    g[METAL].globe(rondel, v(0.048, 0.052, 0.012), STEEL, 16);
    g[BRASS].globe(rondel - Vec3::Z * 0.008, v(0.016, 0.016, 0.010), GOLD, 10);
    // Three overlapping articulated pauldron lames with gold border & rivets.
    for i in 0..3 {
        let t = i as f32;
        let y = -0.112 + t * 0.047;
        let x = 0.015 * s;
        g[METAL].loft(
            x,
            &[
                (y - 0.026, 0.092 + t * 0.012, 0.106 + t * 0.012, 0.),
                (y + 0.023, 0.078 + t * 0.012, 0.092 + t * 0.012, 0.),
                (y + 0.052, 0.064 + t * 0.013, 0.073 + t * 0.013, 0.),
            ],
            if i == 2 { STEEL } else { IRON },
            28,
            0.,
        );
        g[BRASS].band(
            x,
            y - 0.025,
            0.,
            0.093 + t * 0.012,
            0.107 + t * 0.012,
            0.009,
            GOLD,
        );
        for a in [-0.83_f32, 0., 0.83] {
            g[BRASS].pin(
                x + s * (0.090 + 0.012 * t) * a.cos(),
                y - 0.009,
                (0.103 + 0.012 * t) * a.sin(),
                0.006,
                THREAD,
            );
        }
    }
    g[HIDE].band(0., -0.239, 0., 0.073, 0.072, 0.038, OX);
}

fn vambrace(g: &mut Garb, s: f32) {
    g[HIDE].loft(
        0.,
        &[
            (-0.28, 0.043, 0.049, 0.),
            (-0.132, 0.052, 0.052, 0.),
            (-0.048, 0.069, 0.067, 0.),
            (0.012, 0.053, 0.052, 0.),
        ],
        OX,
        20,
        0.,
    );
    // Sculpted Gothic couter (elbow cop) with flaring side wing & gold boss.
    g[METAL].globe(
        v(s * 0.014, 0., 0.018),
        v(0.072, 0.068, 0.078),
        BRIGHT_STEEL,
        18,
    );
    g[METAL].globe(
        v(s * 0.062, -0.004, 0.008),
        v(0.024, 0.056, 0.062),
        STEEL,
        16,
    );
    g[BRASS].globe(
        v(s * 0.082, -0.004, 0.008),
        v(0.011, 0.018, 0.018),
        GOLD,
        10,
    );
    // Tapered fluted steel vambrace with brass longitudinal ridge & cuffs.
    g[METAL].loft(
        0.,
        &[
            (-0.226, 0.052, 0.055, 0.),
            (-0.168, 0.057, 0.059, 0.),
            (-0.106, 0.066, 0.068, 0.),
            (-0.067, 0.077, 0.078, 0.),
        ],
        STEEL,
        24,
        0.,
    );
    g[BRASS].line(
        v(s * 0.054, -0.225, 0.),
        v(s * 0.078, -0.068, 0.),
        0.0042,
        GOLD,
    );
    for (h, r) in [(-0.226, 0.056), (-0.075, 0.078)] {
        g[BRASS].band(0., h, 0., r, r, 0.012, GOLD);
    }
    for h in [-0.125, -0.185] {
        g[HIDE].band(0., h, 0., 0.064, 0.065, 0.012, SOLE);
    }
}

fn glove(g: &mut Garb, s: f32) {
    // Flared gothic gauntlet cuff & leather inner palm.
    g[METAL].loft(
        0.,
        &[
            (-0.052, 0.044, 0.053, 0.),
            (-0.012, 0.053, 0.058, 0.),
            (0.024, 0.062, 0.065, 0.004),
        ],
        STEEL,
        18,
        0.,
    );
    g[BRASS].band(0., 0.020, 0.004, 0.064, 0.067, 0.008, GOLD);
    g[HIDE].globe(v(0., -0.048, 0.), v(0.041, 0.077, 0.053), SOLE, 16);
    g[METAL].globe(
        v(s * 0.026, -0.064, 0.),
        v(0.025, 0.056, 0.055),
        BRIGHT_STEEL,
        16,
    );
    // Brass knuckle gadling ridge across the back of the hand.
    g[BRASS].line(
        v(s * 0.036, -0.090, -0.042),
        v(s * 0.036, -0.090, 0.042),
        0.0065,
        GOLD,
    );
    for j in 0..4 {
        let z = -0.034 + 0.022 * j as f32;
        let end = -0.146 + (j as f32 - 1.5).abs() * 0.011;
        g[METAL].line(v(s * 0.024, -0.088, z), v(s * 0.018, end, z), 0.0115, STEEL);
        g[HIDE].line(
            v(s * 0.018, end, z),
            v(-s * 0.022, end - 0.006, z),
            0.0105,
            OX,
        );
        g[BRASS].pin(s * 0.038, -0.092, z, 0.0075, THREAD);
    }
    g[METAL].line(
        v(-0.022 * s, -0.040, -0.035),
        v(-0.036 * s, -0.098, -0.048),
        0.015,
        IRON,
    );
}

fn chausses(g: &mut Garb, s: f32) {
    g[CLOTH].loft(
        0.,
        &[
            (-0.442, 0.06, 0.06, 0.),
            (-0.287, 0.078, 0.084, 0.),
            (-0.198, 0.093, 0.096, 0.),
            (-0.104, 0.101, 0.116, 0.),
            (0.056, 0.087, 0.092, 0.),
        ],
        PITCH,
        24,
        0.033,
    );
    // Fluted steel thigh cuisses with chased antique-gold borders.
    for j in 0..3 {
        let t = j as f32;
        let r = 0.095 + 0.003 * t;
        let h = -0.191 + t * 0.049;
        g[METAL].band(
            s * 0.013,
            h,
            -0.004,
            r,
            r + 0.017,
            0.064,
            if j == 2 { STEEL } else { IRON },
        );
        g[BRASS].band(s * 0.013, h - 0.027, -0.004, r, r + 0.017, 0.008, GOLD);
    }
    g[HIDE].band(0., -0.305, 0., 0.082, 0.087, 0.033, OX);
    g[BRASS].pin(s * 0.084, -0.304, 0., 0.012, GOLD);
}

fn greaves(g: &mut Garb, s: f32) {
    g[HIDE].loft(
        0.,
        &[
            (-0.432, 0.064, 0.081, -0.008),
            (-0.362, 0.051, 0.061, 0.),
            (-0.304, 0.049, 0.056, 0.002),
            (-0.167, 0.063, 0.072, 0.007),
            (-0.063, 0.062, 0.068, 0.003),
            (0.029, 0.059, 0.062, 0.),
        ],
        OX,
        24,
        0.012,
    );
    // Sculpted Gothic knee poleyn with outward leaf wing & brass boss.
    g[METAL].globe(v(0., 0., -0.035), v(0.083, 0.095, 0.069), BRIGHT_STEEL, 20);
    g[METAL].globe(v(s * 0.072, 0., -0.014), v(0.024, 0.062, 0.054), STEEL, 14);
    g[BRASS].globe(v(s * 0.091, 0., -0.014), v(0.010, 0.018, 0.018), GOLD, 10);
    // Contoured shin greaves with longitudinal brass ridge & leather buckle straps.
    g[METAL].loft(
        0.,
        &[
            (-0.34, 0.053, 0.065, 0.),
            (-0.278, 0.059, 0.070, 0.002),
            (-0.135, 0.077, 0.091, 0.007),
            (-0.082, 0.077, 0.089, 0.),
        ],
        IRON,
        24,
        0.,
    );
    for (h, r) in [(-0.091, 0.081), (-0.333, 0.057), (-0.389, 0.061)] {
        g[HIDE].band(0., h, 0., r, r + 0.016, 0.022, SADDLE);
        g[BRASS].pin(s * (r + 0.002), h, 0., 0.0095, GOLD);
    }
    g[BRASS].line(v(0., -0.092, -0.090), v(0., -0.34, -0.067), 0.0046, GOLD);
}

fn boot(g: &mut Garb) {
    // Thick stitched leather sole, sculpted boot upper, armored sabaton toe cap & riding spur.
    g[HIDE].loft(
        0.,
        &[
            (-0.082, 0.069, 0.145, -0.065),
            (-0.066, 0.071, 0.150, -0.065),
            (-0.053, 0.071, 0.146, -0.063),
        ],
        SOLE,
        24,
        0.,
    );
    g[HIDE].loft(
        0.,
        &[
            (-0.059, 0.071, 0.146, -0.064),
            (-0.029, 0.067, 0.140, -0.068),
            (0.003, 0.062, 0.094, -0.029),
            (0.046, 0.056, 0.067, -0.008),
        ],
        OX,
        24,
        0.,
    );
    // Articulated armored sabaton toe lames.
    g[METAL].globe(v(0., -0.030, -0.158), v(0.058, 0.033, 0.056), STEEL, 18);
    g[BRASS].band(0., -0.036, -0.118, 0.064, 0.044, 0.008, ANTIQUE);
    // Gilded knight's riding spur: heel yoke, projecting neck, and star rowel.
    g[BRASS].cord(
        &[
            (v(-0.066, -0.034, -0.012), 0.0055),
            (v(-0.060, -0.036, 0.056), 0.006),
            (v(0., -0.036, 0.088), 0.007),
            (v(0.060, -0.036, 0.056), 0.006),
            (v(0.066, -0.034, -0.012), 0.0055),
        ],
        GOLD,
        8,
    );
    g[BRASS].line(v(0., -0.036, 0.088), v(0., -0.034, 0.132), 0.0055, GOLD);
    g[BRASS].globe(v(0., -0.034, 0.138), v(0.005, 0.018, 0.018), THREAD, 10);
}

fn piece(bone: Bone) -> Garb {
    let mut g: Garb = default();
    match bone {
        Bone::Root | Bone::Cape(_) => {}
        Bone::Pelvis => waist(&mut g),
        Bone::Chest => gorget(&mut g),
        Bone::Head => helm(&mut g),
        Bone::Plume => plume(&mut g),
        Bone::Scabbard => scabbard(&mut g),
        Bone::Arm(s) => sleeves(&mut g, s as f32),
        Bone::Elbow(s) => vambrace(&mut g, s as f32),
        Bone::Hand(s) => glove(&mut g, s as f32),
        Bone::Thigh(s) => chausses(&mut g, s as f32),
        Bone::Knee(s) => greaves(&mut g, s as f32),
        Bone::Foot(_) => boot(&mut g),
    }
    g
}

fn outfit(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let (cloth_alb, cloth_nrm) = surface_pair(SurfaceKind::TwillCloth);
    let (hide_alb, hide_nrm) = surface_pair(SurfaceKind::PebbledLeather);
    let (metal_alb, metal_nrm) = surface_pair(SurfaceKind::BrushedMetal);
    let cloth_a = images.add(cloth_alb);
    let cloth_n = images.add(cloth_nrm);
    let hide_a = images.add(hide_alb);
    let hide_n = images.add(hide_nrm);
    let metal_a = images.add(metal_alb);
    let metal_n = images.add(metal_nrm);

    let finishes = [
        // CLOTH: woven wool twill
        materials.add(StandardMaterial {
            base_color_texture: Some(cloth_a.clone()),
            normal_map_texture: Some(cloth_n.clone()),
            metallic: 0.,
            perceptual_roughness: 0.85,
            reflectance: 0.28,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // HIDE: pebbled & oiled leather
        materials.add(StandardMaterial {
            base_color_texture: Some(hide_a),
            normal_map_texture: Some(hide_n),
            metallic: 0.,
            perceptual_roughness: 0.50,
            reflectance: 0.42,
            clearcoat: 0.10,
            clearcoat_perceptual_roughness: 0.35,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // METAL: burnished gothic plate steel
        materials.add(StandardMaterial {
            base_color_texture: Some(metal_a.clone()),
            normal_map_texture: Some(metal_n.clone()),
            metallic: 0.80,
            perceptual_roughness: 0.30,
            reflectance: 0.62,
            clearcoat: 0.16,
            clearcoat_perceptual_roughness: 0.22,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // BRASS: chased gilded trim & spurs
        materials.add(StandardMaterial {
            base_color_texture: Some(metal_a),
            normal_map_texture: Some(metal_n),
            metallic: 0.88,
            perceptual_roughness: 0.24,
            reflectance: 0.72,
            clearcoat: 0.18,
            clearcoat_perceptual_roughness: 0.16,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // VELVET: crimson cloak trim, plume horsehair, cabochon jewels
        materials.add(StandardMaterial {
            base_color_texture: Some(cloth_a.clone()),
            normal_map_texture: Some(cloth_n.clone()),
            metallic: 0.06,
            perceptual_roughness: 0.68,
            reflectance: 0.38,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
    ];
    // Dedicated back-face culled material for the double-walled embroidered cloak
    // so outer navy wool and inner crimson velvet never Z-fight.
    let cape_material = materials.add(StandardMaterial {
        base_color_texture: Some(cloth_a),
        normal_map_texture: Some(cloth_n),
        metallic: 0.08,
        perceptual_roughness: 0.78,
        reflectance: 0.34,
        cull_mode: Some(Face::Back),
        double_sided: false,
        ..default()
    });

    let ranger = commands
        .spawn((
            Name::new("The Waykeeper"),
            Traveller,
            Transform::default(),
            Visibility::Hidden,
        ))
        .id();
    let mut joint = |parent, bone: Bone| {
        let entity = commands
            .spawn((
                Name::new(format!("{bone:?}")),
                bone,
                Transform::from_translation(bone.bind()),
                Visibility::Inherited,
            ))
            .set_parent(parent)
            .id();
        for (i, batch) in piece(bone).into_iter().enumerate() {
            if !batch.pos.is_empty() {
                commands
                    .spawn((
                        Mesh3d(meshes.add(batch.finish())),
                        MeshMaterial3d(finishes[i].clone()),
                    ))
                    .set_parent(entity);
            }
        }
        entity
    };
    use Bone::*;
    let root = joint(ranger, Root);
    let hips = joint(root, Pelvis);
    joint(hips, Scabbard);
    let chest = joint(hips, Chest);
    let head = joint(chest, Head);
    joint(head, Plume);
    for s in [-1, 1] {
        let arm = joint(chest, Arm(s));
        let fore = joint(arm, Elbow(s));
        joint(fore, Hand(s));
        let thigh = joint(hips, Thigh(s));
        let shin = joint(thigh, Knee(s));
        joint(shin, Foot(s));
    }
    let silk = mantle();
    let bind = Silk(silk.pos.iter().copied().map(Vec3::from_array).collect());
    commands
        .spawn((
            Name::new("Evening star • embroidered mantle"),
            bind,
            Mesh3d(meshes.add(silk.finish())),
            MeshMaterial3d(cape_material),
        ))
        .set_parent(chest);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ranger_meshes_are_finite_and_valid() {
        use Bone::*;
        for bone in [
            Pelvis,
            Chest,
            Head,
            Plume,
            Scabbard,
            Arm(-1),
            Arm(1),
            Elbow(-1),
            Hand(-1),
            Thigh(-1),
            Knee(-1),
            Foot(-1),
        ] {
            for shape in piece(bone) {
                assert_eq!(shape.pos.len(), shape.col.len());
                assert_eq!(shape.pos.len(), shape.uv.len());
                assert!(shape.pos.iter().flatten().all(|x| x.is_finite()));
                assert!(shape.ix.iter().all(|&i| (i as usize) < shape.pos.len()));
                assert_eq!(shape.ix.len() % 3, 0);
            }
        }
        let cape = mantle();
        assert_eq!(cape.pos.len(), cape.col.len());
        assert_eq!(cape.pos.len(), cape.uv.len());
        assert!(cape.pos.iter().flatten().all(|x| x.is_finite()));
        assert!(cape.ix.iter().all(|&i| (i as usize) < cape.pos.len()));
        assert_eq!(cape.ix.len() % 3, 0);
    }
}
