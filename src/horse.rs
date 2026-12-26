//! An articulated bay destrier. Y is up and the horse faces local -Z.
//! The leg IK, saddle and rider use the very same oscillating thorax frame.
use crate::textures::{attach_tangents, surface_pair, SurfaceKind};
use bevy::{
    asset::RenderAssetUsages,
    prelude::*,
    render::{mesh::Indices, render_resource::PrimitiveTopology},
};
use std::f32::consts::{PI, TAU};

pub struct HorsePlugin;
impl Plugin for HorsePlugin {
    fn build(&self, app: &mut App) {
        app.add_plugins((crate::hoof::LegPlugin, crate::saddle::SaddlePlugin))
            .add_systems(Startup, spawn)
            .add_systems(Update, animate.after(crate::animate));
    }
}

fn eased(x: f32) -> f32 {
    let x = x.clamp(0., 1.);
    x * x * (3. - 2. * x)
}

pub fn body(speed: f32, phase: f32, vertical: f32, air: bool) -> Transform {
    if !air && speed <= crate::riding::IDLE_SPEED {
        return Transform::IDENTITY;
    }
    let active = eased(speed / 1.8);
    let run = eased((speed - 3.) / 3.);
    let p = phase * TAU;
    let rise = if air {
        0.
    } else {
        active * (-0.022 * (p * 2.).cos() * (1. - run) - 0.066 * p.cos() * run)
    };
    let pitch = if air {
        (vertical * 0.043).clamp(-0.24, 0.24)
    } else {
        active * (0.022 * (p * 2.).sin() * (1. - run) + 0.059 * p.sin() * run)
    };
    let pivot = Vec3::Y * 1.4;
    let rotation = Quat::from_rotation_x(pitch);
    Transform::from_translation(pivot - rotation * pivot + Vec3::Y * rise).with_rotation(rotation)
}

#[derive(Component)]
struct Courser;

#[derive(Component)]
enum Flex {
    Poll,
    Tail,
}

const BIT: Vec3 = Vec3::new(0., 1.6, -1.69);
const DOCK: Vec3 = Vec3::new(0., 1.41, 0.953);

fn animate(
    v: Res<crate::View>,
    t: Res<Time>,
    climate: Option<Res<crate::weather::Climate>>,
    mounts: Option<Res<crate::character::Mounts>>,
    legacy_mode: Option<Res<crate::ranger::LegacyRangerMode>>,
    gallery: Option<Res<crate::gallery::Tour>>,
    reel: Option<Res<crate::reel::Reel>>,
    mut base: Single<(&mut Transform, &mut Visibility), With<Courser>>,
    mut joints: Query<(&Flex, &mut Transform), Without<Courser>>,
) {
    let (pose, vis) = &mut *base;
    let suppress_procedural = mounts.as_ref().is_some_and(|m| m.all_loaded())
        && !legacy_mode.as_ref().is_some_and(|m| m.enabled)
        && gallery.is_none()
        && reel.is_none();
    let show = !suppress_procedural && !v.aerial && (!v.mounted || v.third);
    **vis = if show {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if !show {
        return;
    }
    let (p, h, yaw, speed, phase, vertical, air) = if v.mounted {
        let m = &v.motion;
        (
            v.pos,
            m.feet,
            m.facing,
            m.speed,
            m.phase,
            m.vertical,
            matches!(
                m.action,
                crate::motion::Action::Jump | crate::motion::Action::Fall
            ),
        )
    } else {
        (
            v.horse_pos,
            crate::ground(v.horse_pos),
            v.horse_heading,
            0.,
            0.,
            0.,
            false,
        )
    };
    let time = t.elapsed_secs();
    let wind = climate.as_ref().map_or(0.16, |c| c.wind());
    **pose = Transform::from_xyz(p.x, h, -p.y)
        .with_rotation(Quat::from_rotation_y(-yaw))
        .mul_transform(body(speed, phase, vertical, air));
    let gallop = eased((speed - 3.) / 3.);
    let moving = eased(speed / 2.);
    for (part, mut transform) in &mut joints {
        let (center, q) = match part {
            Flex::Tail => (
                DOCK,
                Quat::from_rotation_z(
                    (time * (2.6 + wind * 2.2)).sin() * (0.16 + 0.14 * wind)
                        + (phase * TAU).sin() * moving * 0.11,
                ) * Quat::from_rotation_x(
                    -0.08
                        - moving * 0.19
                        - gallop * 0.36
                        - wind * 0.14
                        - 0.075 * (time * 3.7).sin()
                        - f32::from(air) * 0.20,
                ),
            ),
            Flex::Poll => (
                BIT,
                Quat::from_rotation_y(
                    (time * 0.92).sin() * 0.042 * (1. - moving)
                        + (time * 0.41).cos() * 0.024 * (1. - moving),
                ) * Quat::from_rotation_x(
                    (time * 1.45).sin() * 0.016 * (1. - moving)
                        + moving * (phase * TAU).sin() * 0.042
                        - gallop * 0.055
                        - f32::from(air) * 0.08,
                ),
            ),
        };
        transform.rotation = q;
        transform.translation = center - q * center;
    }
}

const BAY: u32 = 0x7d442b;
const FLANK: u32 = 0x67341e;
const EAR: u32 = 0x43221a;
const HAIR: u32 = 0x201618;
const BROWN: u32 = 0x45261c;
const BLACK: u32 = 0x150f12;
const CREAM: u32 = 0xe8cfa4;
const BRASS: u32 = 0xd29e4a;
const STEEL: u32 = 0x6f7c88;
const CRIMSON: u32 = 0x7e212a;

const HIDE: usize = 0;
const MANE: usize = 1;
const TACK: usize = 2;
const GOLD: usize = 3;
const EYE: usize = 4;
const ARMOR: usize = 5;
type Pieces = [Skin; 6];

fn v(x: f32, y: f32, z: f32) -> Vec3 {
    Vec3::new(x, y, z)
}

#[derive(Default)]
struct Skin {
    points: Vec<[f32; 3]>,
    uv: Vec<[f32; 2]>,
    color: Vec<[f32; 4]>,
    indices: Vec<u32>,
}

impl Skin {
    fn finish(self) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, self.points)
        .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, self.uv)
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, self.color)
        .with_inserted_indices(Indices::U32(self.indices))
        .with_computed_smooth_normals();
        attach_tangents(&mut mesh);
        mesh
    }
    #[allow(clippy::too_many_arguments)]
    fn section(
        &mut self,
        center: Vec3,
        a: Vec3,
        b: Vec3,
        col: u32,
        n: usize,
        first: bool,
        light: f32,
        v_coord: f32,
    ) {
        let start = self.points.len() as u32;
        let k = n as u32;
        let rgb = Color::srgb_u8((col >> 16) as u8, (col >> 8) as u8, col as u8).to_linear();
        for i in 0..k {
            let u_frac = i as f32 / k as f32;
            let (s, c) = (TAU * u_frac).sin_cos();
            let r = a * c + b * s;
            let p = center + r;
            self.points.push(p.to_array());
            self.uv.push([u_frac * 2.5, v_coord * 2.5]);
            // Subtle dorsal-to-ventral coat highlight & faint organic dappling.
            let dorsal = (r.y * 0.24).clamp(-0.14, 0.16);
            let dapple = 0.025 * (18. * p.x + 15. * p.z).sin() * (14. * p.y + 9. * p.z).cos();
            let l = (light * (1. + dorsal + dapple)).max(0.45);
            self.color
                .push([rgb.red * l, rgb.green * l, rgb.blue * l, 1.]);
            if !first {
                let j = start + i;
                let next = start + (i + 1) % k;
                self.indices.extend([j - k, next - k, j, j, next - k, next]);
            }
        }
    }
    fn ball(&mut self, p: Vec3, r: Vec3, q: Quat, col: u32, n: usize) {
        let m = n / 2;
        for i in 0..=m {
            let t = i as f32 / m as f32;
            let (s, c) = ((t - 0.5) * PI).sin_cos();
            // Avoid degenerate near-zero pole pinching that causes smooth-normal dots.
            let rad = c.max(0.015);
            self.section(
                p + q * Vec3::Y * r.y * s,
                q * Vec3::X * r.x * rad,
                q * Vec3::NEG_Z * r.z * rad,
                col,
                n,
                i == 0,
                1. + s * 0.05,
                t,
            );
        }
    }
    fn cord(&mut self, path: &[(Vec3, f32)], col: u32, n: usize) {
        let mut axis = Vec3::X;
        let denom = (path.len().saturating_sub(1)).max(1) as f32;
        for (i, &(p, r)) in path.iter().enumerate() {
            let t = (path[(i + 1).min(path.len() - 1)].0 - path[i.saturating_sub(1)].0)
                .normalize_or_zero();
            if axis.dot(t).abs() > 0.985 {
                axis = t.any_orthonormal_vector();
            }
            let b = t.cross(axis).normalize_or_zero();
            axis = b.cross(t);
            self.section(
                p,
                axis * r.max(0.0005),
                b * r.max(0.0005),
                col,
                n,
                i == 0,
                1.,
                i as f32 / denom,
            );
        }
    }
    fn thread(&mut self, points: &[Vec3], r: f32, col: u32) {
        let path: Vec<_> = points.iter().map(|&p| (p, r)).collect();
        self.cord(&path, col, 10);
    }
    // A dorsal or vertical spline, using four controls per cubic section.
    fn plate(&mut self, nu: usize, nv: usize, col: u32, mut at: impl FnMut(f32, f32) -> Vec3) {
        let start = self.points.len() as u32;
        let stride = nu as u32 + 1;
        let rgb = Color::srgb_u8((col >> 16) as u8, (col >> 8) as u8, col as u8).to_linear();
        for j in 0..=nv {
            let vf = j as f32 / nv as f32;
            for i in 0..=nu {
                let uf = i as f32 / nu as f32;
                let p = at(uf, vf);
                let l = 0.94 + 0.08 * (uf * PI).sin();
                self.points.push(p.to_array());
                self.uv.push([uf * 1.5, vf * 2.]);
                self.color
                    .push([rgb.red * l, rgb.green * l, rgb.blue * l, 1.]);
                if i < nu && j < nv {
                    let a = start + j as u32 * stride + i as u32;
                    self.indices
                        .extend([a, a + 1, a + stride, a + 1, a + stride + 1, a + stride]);
                }
            }
        }
    }
    fn loft(&mut self, profile: &[[f32; 4]], up: bool, col: u32) {
        let total = (profile.len() - 1) * 4;
        for j in 0..=total {
            let i = j / 4;
            let t = (j % 4) as f32 / 4.;
            let pt = |k: usize| Vec4::from_array(profile[k.min(profile.len() - 1)]);
            let a = pt(i.saturating_sub(1));
            let b = pt(i);
            let c = pt(i + 1);
            let d = pt(i + 2);
            let f = 0.5
                * (2. * b
                    + (c - a) * t
                    + (2. * a - 5. * b + 4. * c - d) * t * t
                    + (3. * (b - c) + d - a) * t * t * t);
            let r = f.z.max(0.004);
            let h = f.w.max(0.004);
            let (p, y) = if up {
                (v(0., f.x, f.y), Vec3::NEG_Z)
            } else {
                (v(0., f.y, f.x), Vec3::Y)
            };
            self.section(
                p,
                Vec3::X * r,
                y * h,
                col,
                40,
                j == 0,
                1.,
                j as f32 / total as f32,
            );
        }
    }
}

fn trunk(g: &mut Pieces) {
    // Full sculptural warhorse barrel: muscular chest, defined withers, deep ribcage,
    // and smoothly integrated powerful croup without harsh intersecting seams.
    g[HIDE].loft(
        &[
            [-0.972, 1.29, 0.004, 0.004],
            [-0.932, 1.282, 0.155, 0.175],
            [-0.855, 1.254, 0.245, 0.280],
            [-0.742, 1.241, 0.312, 0.376],
            [-0.575, 1.228, 0.352, 0.416],
            [-0.377, 1.204, 0.372, 0.392],
            [-0.146, 1.160, 0.400, 0.382],
            [0.083, 1.156, 0.400, 0.376],
            [0.305, 1.209, 0.362, 0.342],
            [0.467, 1.272, 0.352, 0.314],
            [0.641, 1.280, 0.378, 0.332],
            [0.820, 1.270, 0.356, 0.310],
            [0.952, 1.274, 0.258, 0.224],
            [1.018, 1.266, 0.118, 0.114],
            [1.032, 1.265, 0.004, 0.004],
        ],
        false,
        BAY,
    );
    for s in [-1., 1.] {
        // Blended pectoral & shoulder muscles and broad hindquarters.
        g[HIDE].ball(
            v(s * 0.172, 1.218, -0.594),
            v(0.188, 0.352, 0.268),
            Quat::from_rotation_x(0.28),
            BAY,
            30,
        );
        g[HIDE].ball(
            v(s * 0.164, 1.246, 0.688),
            v(0.220, 0.334, 0.304),
            Quat::from_rotation_x(-0.15),
            BAY,
            30,
        );
    }
    // Varying apertures bridge the withers, arched muscular crest of the neck, and poll.
    g[HIDE].loft(
        &[
            [1.07, -0.695, 0.105, 0.158],
            [1.289, -0.696, 0.295, 0.278],
            [1.43, -0.709, 0.272, 0.304],
            [1.551, -0.766, 0.236, 0.298],
            [1.72, -0.853, 0.202, 0.270],
            [1.875, -0.974, 0.158, 0.238],
            [2.03, -1.091, 0.122, 0.222],
            [2.155, -1.194, 0.111, 0.179],
            [2.216, -1.226, 0.078, 0.112],
            [2.229, -1.235, 0.016, 0.044],
        ],
        true,
        BAY,
    );
    for s in [-1., 1.] {
        g[HIDE].ball(
            v(0.110 * s, 1.679, -0.842),
            v(0.072, 0.354, 0.116),
            Quat::from_rotation_x(-0.482),
            BAY,
            26,
        );
    }
    // Royal leather breastplate collar (peytral) with embossed brass medallions & crimson tassels.
    for s in [-1., 1.] {
        let strap: Vec<_> = (0..=14)
            .map(|i| {
                let t = i as f32 / 14.;
                let a = t * PI * 0.56;
                v(
                    s * (0.375 * a.sin()),
                    1.34 - 0.12 * a.cos() + 0.15 * t,
                    -0.962 + 0.54 * (1. - a.cos()),
                )
            })
            .collect();
        g[TACK].thread(&strap, 0.022, BROWN);
        g[GOLD].thread(
            &strap
                .iter()
                .map(|&p| p + Vec3::new(0., 0.015, -0.008))
                .collect::<Vec<_>>(),
            0.0055,
            BRASS,
        );
        // Side brass phalerae medallions on the shoulder straps.
        let med = strap[7] + v(s * 0.014, -0.005, -0.012);
        g[GOLD].ball(med, v(0.018, 0.036, 0.036), Quat::IDENTITY, BRASS, 14);
        g[TACK].ball(
            med + v(s * 0.012, 0., 0.),
            v(0.008, 0.018, 0.018),
            Quat::IDENTITY,
            CRIMSON,
            10,
        );
    }
    // Central heraldic chest medallion & hanging crimson tassel on the breastplate.
    let chest_boss = v(0., 1.225, -0.972);
    g[GOLD].ball(
        chest_boss,
        v(0.054, 0.056, 0.020),
        Quat::IDENTITY,
        BRASS,
        18,
    );
    g[ARMOR].ball(
        chest_boss - Vec3::Z * 0.012,
        v(0.036, 0.038, 0.012),
        Quat::IDENTITY,
        STEEL,
        14,
    );
    g[GOLD].ball(
        chest_boss - Vec3::Z * 0.020,
        v(0.016, 0.016, 0.009),
        Quat::IDENTITY,
        BRASS,
        12,
    );
    g[TACK].cord(
        &[
            (chest_boss + v(0., -0.048, -0.004), 0.012),
            (chest_boss + v(0., -0.105, -0.008), 0.022),
            (chest_boss + v(0., -0.155, -0.010), 0.004),
        ],
        CRIMSON,
        10,
    );

    // Lush layered flowing mane following the neck crest right up to the poll.
    for i in 0..45 {
        let t = i as f32 / 44.;
        let crest = [
            (1.551, -0.470),
            (1.72, -0.584),
            (1.875, -0.738),
            (2.03, -0.871),
            (2.155, -1.016),
            (2.216, -1.115),
        ];
        let pos_f = t * (crest.len() - 1) as f32;
        let j = (pos_f.floor() as usize).min(crest.len() - 2);
        let u = pos_f - j as f32;
        let y = crest[j].0 * (1. - u) + crest[j + 1].0 * u;
        let z = crest[j].1 * (1. - u) + crest[j + 1].1 * u - 0.032;
        let x = if i % 4 == 0 { 0.068 } else { -0.072 };
        let shape = 0.165 + 0.040 * (t * 48.).sin();
        g[MANE].cord(
            &[
                (v(0., y - 0.08, z), 0.033),
                (v(0., y - 0.010, z + 0.024), 0.038),
                (v(x * 0.78, y + 0.012, z + 0.046), 0.029),
                (v(x * 1.48, y - 0.042, z + 0.074), 0.025),
                (v(x * 2.10, y - shape * 0.72, z + 0.088), 0.019),
                (v(x * 2.58, y - shape, z + 0.125), 0.002),
            ],
            [HAIR, 0x301f1f, 0x221515, 0x2a1b18][i % 4],
            7,
        );
    }
}

fn head(g: &mut Pieces) {
    // Long tapered nasal bridge, flared lower jaw and soft dark velvet muzzle.
    g[HIDE].loft(
        &[
            [1.54, -1.667, 0.052, 0.075],
            [1.628, -1.649, 0.096, 0.147],
            [1.727, -1.591, 0.096, 0.145],
            [1.807, -1.502, 0.099, 0.169],
            [1.897, -1.411, 0.114, 0.192],
            [2.004, -1.339, 0.143, 0.185],
            [2.116, -1.323, 0.139, 0.152],
            [2.213, -1.273, 0.108, 0.118],
            [2.25, -1.263, 0.014, 0.020],
        ],
        true,
        BAY,
    );
    g[HIDE].ball(
        v(0., 1.593, -1.686),
        v(0.126, 0.126, 0.155),
        Quat::from_rotation_x(0.61),
        EAR,
        30,
    );
    g[HIDE].ball(
        v(0., 1.528, -1.661),
        v(0.111, 0.066, 0.107),
        Quat::IDENTITY,
        0x392724,
        24,
    );
    g[HIDE].ball(
        v(0., 1.536, -1.75),
        v(0.105, 0.071, 0.101),
        Quat::IDENTITY,
        0x372322,
        24,
    );
    // Royal Gothic steel half-chamfron: one continuous sculpted brow & nasal plate
    // hugging the horse's facial bridge cleanly with gilded edge piping & star boss.
    let chamfron_at = |u: f32, t: f32| -> Vec3 {
        // t=0 at poll/forehead (2.15, -1.45), t=1 at lower nasal tip (1.76, -1.73).
        let y = 2.145 - 0.385 * t;
        let z_spine = -1.462 - 0.272 * t + 0.014 * (t * PI).sin();
        // Width tapers gracefully from brow shield (0.086) down to a pointed nasal tip (0.018).
        let half_w = 0.082 * (1. - 0.72 * t) + 0.018 * (t * PI).sin() * (1. - t);
        let s = u * 2. - 1.;
        let wrap = s * s * (0.036 * (1. - 0.45 * t));
        let keel = (1. - s.abs()) * 0.010;
        v(s * half_w, y, z_spine - keel + wrap)
    };
    g[ARMOR].plate(16, 16, STEEL, chamfron_at);
    // Chased golden dorsal keel + left & right gilded border piping along the chamfron.
    g[GOLD].cord(
        &(0..=12)
            .map(|i| {
                let t = i as f32 / 12.;
                (chamfron_at(0.5, t) - Vec3::Z * 0.005, 0.0065)
            })
            .collect::<Vec<_>>(),
        BRASS,
        8,
    );
    for side_u in [0.02_f32, 0.98] {
        g[GOLD].cord(
            &(0..=12)
                .map(|i| (chamfron_at(side_u, i as f32 / 12.), 0.0045))
                .collect::<Vec<_>>(),
            BRASS,
            6,
        );
    }
    g[GOLD].ball(
        chamfron_at(0.5, 0.16) - Vec3::Z * 0.010,
        v(0.036, 0.040, 0.014),
        Quat::from_rotation_x(-0.52),
        BRASS,
        18,
    );
    g[TACK].ball(
        chamfron_at(0.5, 0.16) - Vec3::Z * 0.020,
        v(0.015, 0.017, 0.008),
        Quat::from_rotation_x(-0.52),
        CRIMSON,
        12,
    );

    for s in [-1., 1.] {
        let q = Quat::from_rotation_z(-0.271 * s) * Quat::from_rotation_x(-0.265);
        g[HIDE].ball(
            v(s * 0.096, 1.976, -1.287),
            v(0.069, 0.155, 0.146),
            Quat::from_rotation_x(0.46),
            FLANK,
            24,
        );
        g[HIDE].ball(
            v(s * 0.068, 1.638, -1.765),
            v(0.053, 0.051, 0.055),
            q,
            0x482d24,
            18,
        );
        g[EYE].ball(
            v(s * 0.092, 1.644, -1.791),
            v(0.024, 0.034, 0.024),
            q,
            BLACK,
            18,
        );
        g[HIDE].thread(
            &[
                v(s * 0.122, 1.594, -1.694),
                v(s * 0.112, 1.526, -1.721),
                v(s * 0.08, 1.494, -1.766),
            ],
            0.007,
            BLACK,
        );
        g[HIDE].ball(
            v(s * 0.106, 2.03, -1.421),
            v(0.051, 0.061, 0.072),
            q,
            0x5e3626,
            22,
        );
        g[EYE].ball(
            v(s * 0.131, 2.032, -1.45),
            v(0.026, 0.024, 0.036),
            q,
            0x170f0b,
            22,
        );
        g[EYE].ball(
            v(s * 0.152, 2.041, -1.467),
            Vec3::splat(0.0052),
            q,
            0xf0d6b2,
            10,
        );
        g[HIDE].cord(
            &[
                (v(s * 0.112, 2.051, -1.502), 0.006),
                (v(s * 0.135, 2.064, -1.452), 0.014),
                (v(s * 0.136, 2.066, -1.39), 0.007),
            ],
            EAR,
            9,
        );
        // Leaf-shaped upright ears with recessed concha.
        g[HIDE].cord(
            &[
                (v(s * 0.056, 2.14, -1.248), 0.036),
                (v(s * 0.086, 2.234, -1.254), 0.051),
                (v(s * 0.11, 2.326, -1.284), 0.045),
                (v(s * 0.13, 2.39, -1.305), 0.024),
                (v(s * 0.134, 2.427, -1.331), 0.002),
            ],
            EAR,
            14,
        );
        g[HIDE].ball(
            v(s * 0.106, 2.313, -1.317),
            v(0.026, 0.085, 0.014),
            q,
            0x87503e,
            16,
        );
        // Brass bit rings and keeper buckles.
        let ring: Vec<_> = (0..=24)
            .map(|i| {
                let a = i as f32 * TAU / 24.;
                BIT + v(s * 0.131, 0.054 * a.cos(), 0.054 * a.sin())
            })
            .collect();
        g[GOLD].thread(&ring, 0.0085, BRASS);
        g[TACK].thread(
            &[
                v(s * 0.127, 1.642, -1.683),
                v(s * 0.12, 1.741, -1.602),
                v(s * 0.113, 1.826, -1.521),
                v(s * 0.135, 1.908, -1.435),
                v(s * 0.17, 2.018, -1.33),
                v(s * 0.147, 2.13, -1.271),
                v(s * 0.088, 2.233, -1.203),
                v(0., 2.25, -1.189),
            ],
            0.016,
            BROWN,
        );
        g[TACK].thread(
            &[
                v(s * 0.129, 1.647, -1.681),
                v(s * 0.125, 1.705, -1.709),
                v(s * 0.07, 1.744, -1.75),
                v(0., 1.751, -1.755),
            ],
            0.015,
            BROWN,
        );
        g[TACK].thread(
            &[
                v(s * 0.141, 2.126, -1.273),
                v(s * 0.139, 2.128, -1.388),
                v(s * 0.09, 2.108, -1.46),
                v(0., 2.091, -1.493),
            ],
            0.015,
            BROWN,
        );
        for (x, y, z) in [
            (0.17, 2.018, -1.33),
            (0.135, 1.908, -1.435),
            (0.126, 1.705, -1.71),
            (0.138, 2.128, -1.388),
        ] {
            g[GOLD].ball(v(x * s, y, z), Vec3::splat(0.025), q, BRASS, 12);
        }
    }
    // Delicate cream blaze showing below the chamfron nasal tip.
    g[HIDE].cord(
        &[(v(0., 1.76, -1.72), 0.015), (v(0., 1.70, -1.75), 0.012)],
        CREAM,
        8,
    );
    for i in -4..=4 {
        let x = i as f32 * 0.014;
        g[MANE].cord(
            &[
                (v(x, 2.222, -1.229), 0.018),
                (v(x, 2.247, -1.297), 0.024),
                (v(x * 0.68, 2.216, -1.381), 0.024),
                (v(x * 0.56 + 0.051, 2.136 + x, -1.47), 0.002),
            ],
            HAIR,
            7,
        );
    }
}

fn tail(g: &mut Pieces) {
    for i in 0..41 {
        let a = TAU * i as f32 / 41.;
        let tot = 0.88 + 0.28 * (i as f32 * 1.87).cos().abs();
        let mut strand = Vec::new();
        for j in 0..=16 {
            let t = j as f32 / 16.;
            let phase = 0.45 * (3.4 * t).sin() + a;
            let r = (0.032 + 0.095 * (PI * t).sin()) * (0.72 + 0.28 * (i as f32).cos());
            let center = DOCK
                + v(
                    phase.cos() * r + 0.028 * (7. * t).sin(),
                    -tot * t,
                    0.17 * (1. - (-t * 9.).exp()) + phase.sin() * r + 0.019 * (11. * t).sin(),
                );
            strand.push((center, (0.003 + 0.033 * (1. - t * t)) * (1. - 0.58 * t)));
        }
        g[MANE].cord(&strand, [0x171214, 0x2e1f19, 0x3b2720, 0x2b1c18][i % 4], 6);
    }
}

fn spawn(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let (coat_a, coat_n) = surface_pair(SurfaceKind::HorseCoat);
    let (tack_a, tack_n) = surface_pair(SurfaceKind::PebbledLeather);
    let (metal_a, metal_n) = surface_pair(SurfaceKind::BrushedMetal);
    let coat_alb = images.add(coat_a);
    let coat_nrm = images.add(coat_n);
    let tack_alb = images.add(tack_a);
    let tack_nrm = images.add(tack_n);
    let metal_alb = images.add(metal_a);
    let metal_nrm = images.add(metal_n);

    let root = commands
        .spawn((
            Courser,
            Name::new("Garnet • Bay warhorse"),
            Transform::default(),
            Visibility::Hidden,
        ))
        .id();
    let poll = commands
        .spawn((
            Flex::Poll,
            Name::new("Bridle and poll"),
            Transform::default(),
            Visibility::Inherited,
        ))
        .set_parent(root)
        .id();
    let dock = commands
        .spawn((
            Flex::Tail,
            Name::new("Horsehair"),
            Transform::default(),
            Visibility::Inherited,
        ))
        .set_parent(root)
        .id();
    let finishes = [
        // HIDE: groomed satin bay coat with micro-strand normal map & subtle coat sheen
        materials.add(StandardMaterial {
            base_color_texture: Some(coat_alb),
            normal_map_texture: Some(coat_nrm),
            perceptual_roughness: 0.46,
            metallic: 0.,
            reflectance: 0.45,
            clearcoat: 0.16,
            clearcoat_perceptual_roughness: 0.34,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // MANE: dark coarse horsehair
        materials.add(StandardMaterial {
            perceptual_roughness: 0.62,
            metallic: 0.04,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // TACK: oiled saddlery leather
        materials.add(StandardMaterial {
            base_color_texture: Some(tack_alb),
            normal_map_texture: Some(tack_nrm),
            perceptual_roughness: 0.50,
            metallic: 0.,
            clearcoat: 0.08,
            clearcoat_perceptual_roughness: 0.36,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // GOLD: chased gilded brass tack fittings
        materials.add(StandardMaterial {
            base_color_texture: Some(metal_alb.clone()),
            normal_map_texture: Some(metal_nrm.clone()),
            perceptual_roughness: 0.25,
            metallic: 0.88,
            clearcoat: 0.18,
            clearcoat_perceptual_roughness: 0.18,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // EYE: warm dark obsidian equine eye with crisp wet glint
        materials.add(StandardMaterial {
            perceptual_roughness: 0.14,
            metallic: 0.,
            reflectance: 0.55,
            clearcoat: 0.35,
            clearcoat_perceptual_roughness: 0.08,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
        // ARMOR: burnished gothic chamfron steel
        materials.add(StandardMaterial {
            base_color_texture: Some(metal_alb),
            normal_map_texture: Some(metal_nrm),
            perceptual_roughness: 0.29,
            metallic: 0.80,
            clearcoat: 0.16,
            clearcoat_perceptual_roughness: 0.22,
            cull_mode: None,
            double_sided: true,
            ..default()
        }),
    ];
    let sections: [(Entity, fn(&mut Pieces)); 3] = [(root, trunk), (poll, head), (dock, tail)];
    for (parent, model) in sections {
        let mut pieces = Pieces::default();
        model(&mut pieces);
        for (shape, finish) in pieces.into_iter().zip(&finishes) {
            if !shape.indices.is_empty() {
                commands
                    .spawn((
                        Mesh3d(meshes.add(shape.finish())),
                        MeshMaterial3d(finish.clone()),
                    ))
                    .set_parent(parent);
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn warhorse_meshes_are_finite_and_indexed() {
        for build in [trunk as fn(&mut Pieces), head, tail] {
            let mut pieces = Pieces::default();
            build(&mut pieces);
            for shape in pieces {
                assert_eq!(shape.points.len(), shape.color.len());
                assert_eq!(shape.points.len(), shape.uv.len());
                assert!(shape.points.iter().flatten().all(|x| x.is_finite()));
                assert!(shape
                    .indices
                    .iter()
                    .all(|&i| (i as usize) < shape.points.len()));
                assert_eq!(shape.indices.len() % 3, 0);
            }
        }
    }
}
