//! Four-beat walk, four-beat gallop and folded jump of the destrier.
//! The target of each stance hoof moves opposite to travel. The scapula,
//! elbow (or stifle) and carpus (or hock) follow by inverse kinematics.
use crate::{
    horse::body,
    motion::Action,
    textures::{attach_tangents, surface_pair, SurfaceKind},
    View,
};
use bevy::{
    asset::RenderAssetUsages,
    prelude::*,
    render::{mesh::Indices, render_resource::PrimitiveTopology},
};
use std::f32::consts::{PI, TAU};

pub struct LegPlugin;
impl Plugin for LegPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup)
            .add_systems(Update, gait.after(crate::animate));
    }
}

#[derive(Component)]
struct LegRig;
#[derive(Component)]
struct Part {
    leg: usize,
    piece: usize,
}

#[derive(Default)]
struct Form {
    p: Vec<[f32; 3]>,
    uv: Vec<[f32; 2]>,
    color: Vec<[f32; 4]>,
    ix: Vec<u32>,
}
const BAY: u32 = 0x79432c;
const SHADOW: u32 = 0x573122;
const SEAL: u32 = 0x372420;
const BLACK: u32 = 0x241d1b;
const EDGE: u32 = 0x171516;
const LEATHER: u32 = 0x513223;
const BRASS: u32 = 0xb69250;
const HORN: u32 = 0x56473e;
const IRON: u32 = 0x3a3b40;

impl Form {
    // Cross-sections go from the proximal end to the distal end.
    // A unit length along -Y can then be fitted between two live joints.
    fn rings(&mut self, dx: f32, profile: &[(f32, f32, f32, f32, u32)], n: usize) {
        let base = self.p.len() as u32;
        for (i, &(down, w, d, z, c)) in profile.iter().enumerate() {
            let rgb = Color::srgb_u8((c >> 16) as u8, (c >> 8) as u8, c as u8).to_linear();
            for j in 0..n {
                let a = j as f32 * TAU / n as f32;
                let (s, b) = a.sin_cos();
                let shade = 1. + 0.04 * (j as f32 * 45.1 + down * 6.2).sin() - 0.054 * b;
                self.p.push([dx + w * s, -down, z + d * b]);
                self.uv.push([j as f32 / n as f32 * 2., down * 2.2]);
                self.color
                    .push([rgb.red * shade, rgb.green * shade, rgb.blue * shade, 1.]);
                let u = base + (i * n + j) as u32;
                let v = base + (i * n + (j + 1) % n) as u32;
                let k = n as u32;
                if i > 0 {
                    self.ix.extend([u - k, u, v - k, v - k, u, v]);
                }
                if j != 0 && j + 1 < n {
                    if i == 0 {
                        self.ix.extend([base, u, v]);
                    }
                    if i == profile.len() - 1 {
                        self.ix.extend([base + i as u32 * k, v, u]);
                    }
                }
            }
        }
    }
    fn mesh(self) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, self.p)
        .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, self.uv)
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, self.color)
        .with_inserted_indices(Indices::U32(self.ix))
        .with_computed_smooth_normals();
        attach_tangents(&mut mesh);
        mesh
    }
}

fn segment(leg: usize, piece: usize) -> Mesh {
    let fore = leg < 2;
    let outside = if leg % 2 == 0 { -1. } else { 1. };
    let sock = matches!(leg, 1 | 2);
    let light = if sock { 0xd1bc96 } else { BLACK };
    let mut m = Form::default();
    match piece {
        0 => {
            let r = if fore { 0.175 } else { 0.21 };
            let offset = if fore { -0.023 } else { 0.037 };
            m.rings(
                0.,
                &[
                    (-0.51, 0.022, 0.032, 0., BAY),
                    (-0.37, 0.106, r * 0.74, offset * 0.25, BAY),
                    (-0.16, 0.146, r * 1.05, offset, BAY),
                    (0.12, 0.155, r * 1.13, offset, BAY),
                    (0.43, 0.144, r * 1.03, offset * 0.4, BAY),
                    (0.72, 0.115, r * 0.84, 0., 0x713e28),
                    (0.95, 0.092, 0.105, 0., 0x6c3927),
                    (1.12, 0.062, 0.067, 0., SHADOW),
                    (1.19, 0.02, 0.017, 0., SHADOW),
                ],
                20,
            );
        }
        1 => {
            let r = if fore { 0.102 } else { 0.122 };
            let rear = if fore { 0.009 } else { 0.022 };
            m.rings(
                0.,
                &[
                    (-0.18, 0.042, 0.036, 0., BAY),
                    (-0.04, r * 0.93, r * 1.05, 0., BAY),
                    (0.12, r, r * 1.16, rear, 0x71402a),
                    (0.29, r * 0.91, r * 1.04, rear, 0x683426),
                    (0.52, r * 0.68, r * 0.80, 0.012, SHADOW),
                    (0.72, 0.058, 0.075, 0.007, 0x45261c),
                    (0.879, 0.059, 0.064, 0., SEAL),
                    (0.962, 0.064, 0.074, 0., SEAL),
                    (1.028, 0.059, 0.075, rear * 0.45, BLACK),
                    (1.106, 0.045, 0.048, 0., BLACK),
                    (1.128, 0.02, 0.02, 0., BLACK),
                ],
                18,
            );
        }
        2 => {
            // The back of the cannon has two rope-like tendons.
            m.rings(
                0.,
                &[
                    (-0.12, 0.036, 0.042, 0., SEAL),
                    (0., 0.06, 0.064, 0., SEAL),
                    (0.15, 0.046, 0.053, 0.003, BLACK),
                    (0.47, 0.039, 0.048, 0., BLACK),
                    (0.72, 0.038, 0.047, 0., BLACK),
                    (0.82, 0.041, 0.049, 0., light),
                    (0.973, 0.057, 0.068, 0.009, light),
                    (1.04, 0.054, 0.062, 0.007, light),
                    (1.114, 0.034, 0.036, 0., light),
                ],
                16,
            );
            for sign in [-1., 1.] {
                m.rings(
                    sign * 0.016,
                    &[
                        (0.087, 0.011, 0.012, 0.053, SEAL),
                        (0.35, 0.012, 0.016, 0.046, SEAL),
                        (0.86, 0.012, 0.014, 0.044, BLACK),
                        (1.012, 0.011, 0.012, 0.05, light),
                    ],
                    8,
                );
            }
            // Leather fastening rings with rubbed brass studs.
            for t in [0.255, 0.648] {
                let w = if t < 0.4 { 0.049 } else { 0.045 };
                m.rings(
                    0.,
                    &[
                        (t - 0.062, w, 0.063, 0.005, EDGE),
                        (t - 0.048, w + 0.002, 0.066, 0.005, 0x835735),
                        (t + 0.038, w + 0.002, 0.065, 0.005, LEATHER),
                        (t + 0.05, w, 0.063, 0.005, EDGE),
                    ],
                    16,
                );
                m.rings(
                    outside * (w + 0.002),
                    &[
                        (t - 0.04, 0.005, 0.014, 0., LEATHER),
                        (t - 0.03, 0.008, 0.017, 0., BRASS),
                        (t + 0.022, 0.008, 0.017, 0., BRASS),
                        (t + 0.032, 0.004, 0.014, 0., LEATHER),
                    ],
                    8,
                );
            }
        }
        3 => {
            m.rings(
                0.,
                &[
                    (-0.24, 0.029, 0.032, 0., light),
                    (0.02, 0.054, 0.056, 0., light),
                    (0.35, 0.043, 0.045, 0.004, light),
                    (0.72, 0.042, 0.044, 0., light),
                    (0.91, 0.05, 0.049, 0., light),
                    (1.13, 0.049, 0.05, 0., if sock { 0xb59d78 } else { SEAL }),
                ],
                16,
            );
            // Sculpted feathered fetlock tuft characteristic of a heavy destrier.
            m.rings(
                0.,
                &[
                    (-0.08, 0.032, 0.024, 0.042, BLACK),
                    (0.24, 0.038, 0.034, 0.054, BLACK),
                    (0.68, 0.029, 0.028, 0.062, EDGE),
                    (1.02, 0.009, 0.011, 0.068, EDGE),
                ],
                10,
            );
        }
        _ => {
            // Hoof origin is 83 mm above the clipping plane. The sloped
            // wall flares toward the toe; a recessed iron shoe forms the sole.
            m.rings(
                0.,
                &[
                    (-0.024, 0.045, 0.047, 0.007, light),
                    (-0.006, 0.057, 0.061, 0.003, light),
                    (0.004, 0.061, 0.065, 0., SEAL),
                    (0.012, 0.063, 0.072, -0.006, HORN),
                    (0.058, 0.069, 0.089, -0.021, 0x413933),
                    (0.067, 0.071, 0.094, -0.022, EDGE),
                    (0.072, 0.07, 0.093, -0.022, 0x646668),
                    (0.083, 0.068, 0.091, -0.022, IRON),
                ],
                24,
            );
            for z in [-0.065, -0.029, 0.006] {
                let x = outside * if z < -0.04 { 0.059 } else { 0.065 };
                m.rings(
                    x,
                    &[
                        (0.041, 0.004, 0.005, z, IRON),
                        (0.049, 0.006, 0.006, z, 0x98958a),
                        (0.053, 0.004, 0.005, z, IRON),
                    ],
                    6,
                );
            }
        }
    }
    m.mesh()
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let (coat_a, coat_n) = surface_pair(SurfaceKind::HorseCoat);
    let material = mats.add(StandardMaterial {
        base_color_texture: Some(images.add(coat_a)),
        normal_map_texture: Some(images.add(coat_n)),
        perceptual_roughness: 0.48,
        reflectance: 0.44,
        clearcoat: 0.14,
        clearcoat_perceptual_roughness: 0.34,
        ..default()
    });
    let legs = commands
        .spawn((
            LegRig,
            Transform::IDENTITY,
            Visibility::Hidden,
            Name::new("Destrier • legs"),
        ))
        .id();
    for leg in 0..4 {
        for piece in 0..5 {
            commands
                .spawn((
                    Part { leg, piece },
                    Mesh3d(meshes.add(segment(leg, piece))),
                    MeshMaterial3d(material.clone()),
                ))
                .set_parent(legs);
        }
    }
}

fn smooth(x: f32) -> f32 {
    let u = x.clamp(0., 1.);
    u * u * (3. - 2. * u)
}

// A point at the intersection of two sagittal circles. Bend specifies
// which way the joint points, e.g. stifle forward vs hock backward.
fn joint(start: Vec3, end: Vec3, a: f32, b: f32, bend: f32) -> Vec3 {
    let d = end - start;
    let dist = d.length().max(0.0001);
    let along = ((dist * dist + a * a - b * b) / (2. * dist)).clamp(0., a);
    let outward = (a * a - along * along).max(0.).sqrt() * bend;
    start + d * (along / dist) + Vec3::new(0., d.z, -d.y) * (outward / dist)
}

fn solve(
    leg: usize,
    body: Transform,
    speed: f32,
    phase: f32,
    vertical: f32,
    air: bool,
) -> [Transform; 5] {
    let fore = leg < 2;
    let side = if leg % 2 == 0 { -1. } else { 1. };
    let run = smooth((speed - 3.86) / 3.4);
    let stride = 1.90 + 3.70 * run;
    let power = smooth(speed / 2.68);
    let walk_offset = [0.25, 0.75, 0., 0.50][leg];
    let gallop_offset = [0.875, 0.075, 0.56, 0.722][leg];
    let mut shift = gallop_offset - walk_offset;
    if shift > 0.5 {
        shift -= 1.
    } else if shift < -0.5 {
        shift += 1.
    }
    let q = (phase - walk_offset - run * shift).rem_euclid(1.);
    let stance = 0.55 - 0.345 * run;
    let t = smooth((q - stance) / (1. - stance));
    let swing = (PI * t).sin().max(0.);
    let moving = (q - stance * 0.5) * stride;
    // Smooth return curve has the same terminal slope as stance.
    let mut travel = (moving - stride * t) * power;
    let mut lift = (0.158 + 0.30 * run) * swing * power;
    let mut pitch = (-0.68 + 0.95 * t) * swing * power;
    let mut fold = swing * power;
    if air {
        let rise = smooth((vertical + 1.) / 6.);
        let land = smooth((-vertical - 0.2) / 6.3);
        let tuck = if fore { 1. - land } else { 1. - rise };
        let extend = if fore { -0.48 * land } else { 0.34 * rise };
        travel = if fore {
            0.11 + extend + side * 0.058
        } else {
            0.24 + extend + side * 0.047
        };
        lift = if fore {
            0.135 + 0.44 * tuck
        } else {
            0.08 + 0.33 * tuck
        };
        pitch = -0.22 - 0.43 * tuck;
        fold = tuck;
    }
    let z = if fore { -0.693 } else { 0.607 };
    let x = 0.22 * side;
    let foot = Vec3::new(x, 0.083 + lift, z + travel);
    let pastern_angle = 0.434 - 0.87 * fold;
    let fetlock = foot + Quat::from_rotation_x(pastern_angle) * Vec3::Y * 0.137;
    let mut shoulder = body.transform_point(Vec3::new(
        x,
        if fore { 1.28 } else { 1.29 },
        if fore { -0.61 } else { 0.63 },
    ));
    // Scapular glide and pelvic rotation extend the stride without
    // moving the load-bearing hoof relative to the terrain.
    shoulder.z += travel * (if fore { 0.25 } else { 0.16 });
    let (upper, lower, cannon): (f32, f32, f32) = if fore {
        (0.394, 0.439, 0.343)
    } else {
        (0.437, 0.46, 0.373)
    };
    let reach = shoulder.distance(fetlock);
    let chord = (reach - cannon + 0.003 + fold * 0.236).clamp(
        (upper * upper - lower * lower).abs().sqrt() + 0.03,
        upper + lower - 0.002,
    );
    let ankle = joint(
        shoulder,
        fetlock,
        chord,
        cannon,
        if fore { -1. } else { 1. },
    );
    let knee = joint(shoulder, ankle, upper, lower, if fore { 1. } else { -1. });
    let chain = [shoulder, knee, ankle, fetlock, foot];
    let mut result = [Transform::IDENTITY; 5];
    for j in 0..4 {
        let vector = chain[j + 1] - chain[j];
        result[j].translation = chain[j];
        result[j].rotation = Quat::from_rotation_arc(Vec3::NEG_Y, vector.normalize_or(Vec3::NEG_Y));
        result[j].scale.y = vector.length();
    }
    result[4] = Transform::from_translation(foot).with_rotation(Quat::from_rotation_x(pitch));
    result
}

fn gait(
    view: Res<View>,
    time: Res<Time>,
    mounts: Option<Res<crate::character::Mounts>>,
    legacy_mode: Option<Res<crate::ranger::LegacyRangerMode>>,
    gallery: Option<Res<crate::gallery::Tour>>,
    reel: Option<Res<crate::reel::Reel>>,
    mut root: Single<(&mut Transform, &mut Visibility), With<LegRig>>,
    mut joints: Query<(&Part, &mut Transform), Without<LegRig>>,
) {
    let (placement, visible) = &mut *root;
    let suppress_procedural = mounts.as_ref().is_some_and(|m| m.all_loaded())
        && !legacy_mode.as_ref().is_some_and(|m| m.enabled)
        && gallery.is_none()
        && reel.is_none();
    let show = !suppress_procedural && !view.aerial && (!view.mounted || view.third);
    **visible = if show {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if !show {
        return;
    }
    let m = &view.motion;
    let (p, facing, height, speed, phase, vertical, air) = if view.mounted {
        (
            view.pos,
            m.facing,
            m.feet,
            m.speed,
            m.phase,
            m.vertical,
            matches!(m.action, Action::Jump | Action::Fall),
        )
    } else {
        (
            view.horse_pos,
            view.horse_heading,
            crate::ground(view.horse_pos),
            0.,
            0.,
            0.,
            false,
        )
    };
    placement.translation = Vec3::new(p.x, height, -p.y);
    placement.rotation = Quat::from_rotation_y(-facing);
    let torso = body(speed, phase, vertical, air, time.elapsed_secs());
    let poses: [[_; 5]; 4] =
        std::array::from_fn(|leg| solve(leg, torso, speed, phase, vertical, air));
    for (part, mut transform) in &mut joints {
        *transform = poses[part.leg][part.piece];
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn hooves_track_stance_and_fold_in_flight() {
        for leg in 0..4 {
            for speed in [0., 3.85, 12.6] {
                for i in 0..100 {
                    let pose = solve(leg, Transform::IDENTITY, speed, i as f32 / 100., 0., false);
                    assert!(pose[4].translation.y >= 0.0829);
                    for t in &pose {
                        assert!(t.translation.is_finite() && t.rotation.is_normalized());
                    }
                }
            }
            let jump = solve(leg, Transform::IDENTITY, 12.6, 0.5, 0., true);
            assert!(jump[4].translation.y > 0.32);
        }
    }
}
