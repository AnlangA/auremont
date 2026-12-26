//! Living-world atmosphere in three batched draws: soaring alpine birds,
//! fountain/waterfall mist + drifting petals & hearth smoke, and additive
//! lantern glare halos + twilight fireflies.
use crate::{lanterns::Fixtures, sky::Daylight, weather::Climate, Layout, View, PLAN};
use bevy::{
    asset::RenderAssetUsages,
    pbr::NotShadowCaster,
    prelude::*,
    render::{
        mesh::Indices,
        render_resource::{Extent3d, PrimitiveTopology, TextureDimension, TextureFormat},
        view::NoFrustumCulling,
    },
};
use std::f32::consts::{PI, TAU};

pub struct AmbiencePlugin;

impl Plugin for AmbiencePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup)
            .add_systems(PostUpdate, (animate_birds, animate_motes, animate_glows));
    }
}

#[derive(Component)]
struct BirdMesh;

#[derive(Component)]
struct MoteMesh;

#[derive(Component)]
struct GlowMesh;

struct BirdSpec {
    center: Vec3,
    radius_x: f32,
    radius_z: f32,
    speed: f32,
    phase: f32,
    flap_rate: f32,
    scale: f32,
    gull: bool,
}

#[derive(Resource)]
struct Flock(Vec<BirdSpec>);

fn hash(mut x: u32) -> f32 {
    x ^= x >> 16;
    x = x.wrapping_mul(0x7feb352d);
    x ^= x >> 15;
    x = x.wrapping_mul(0x846ca68b);
    x ^= x >> 16;
    (x as f64 / 4_294_967_296.) as f32
}

fn soft_glow_texture() -> Image {
    const RES: u32 = 32;
    let mut data = Vec::with_capacity((RES * RES * 4) as usize);
    for j in 0..RES {
        for i in 0..RES {
            let p = Vec2::new(i as f32 + 0.5, j as f32 + 0.5) / (RES as f32) * 2. - Vec2::ONE;
            let r2 = p.length_squared();
            let radial = (-r2 * 4.2).exp() * (1. - r2).clamp(0., 1.);
            let alpha = (radial * 255.).round() as u8;
            data.extend_from_slice(&[255, 255, 255, alpha]);
        }
    }
    Image::new(
        Extent3d {
            width: RES,
            height: RES,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        data,
        TextureFormat::Rgba8UnormSrgb,
        RenderAssetUsages::default(),
    )
}

fn empty_mesh() -> Mesh {
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::default(),
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0.; 3]; 3])
    .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, vec![[0.; 2]; 3])
    .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, vec![[0.; 4]; 3])
    .with_inserted_indices(Indices::U32(vec![0, 1, 2]))
}

fn build_flock() -> Vec<BirdSpec> {
    // Territories across the kingdom (Blender XY mapped to Bevy X, height Y, -Z).
    let zones: [(Vec3, f32, f32, usize, bool); 6] = [
        // High Citadel & Royal Palace spires (alpine swifts & falcons)
        (Vec3::new(0., 56., -132. * PLAN), 42., 34., 9, false),
        (Vec3::new(0., 35., -18. * PLAN), 32., 26., 8, false),
        // Lac des Aigles East & West Harbors (white lake gulls)
        (Vec3::new(82. * PLAN, 14., 22. * PLAN), 38., 30., 8, true),
        (Vec3::new(-84. * PLAN, 15., 38. * PLAN), 36., 28., 7, true),
        // South Harbor & Lighthouse
        (Vec3::new(72. * PLAN, 18., 118. * PLAN), 34., 26., 6, true),
        // South Garden Suburb
        (Vec3::new(0., 22., 508. * PLAN), 62., 44., 8, false),
    ];
    let mut birds = Vec::new();
    let mut id = 1u32;
    for (center, rx, rz, count, gull) in zones {
        for _ in 0..count {
            let dir = if id % 2 == 0 { 1. } else { -1. };
            let r_scale = 0.62 + 0.58 * hash(id * 7 + 1);
            let h_off = (hash(id * 7 + 2) - 0.5) * 14.;
            birds.push(BirdSpec {
                center: center + Vec3::Y * h_off,
                radius_x: rx * r_scale,
                radius_z: rz * r_scale,
                speed: dir * (0.14 + 0.11 * hash(id * 7 + 3)),
                phase: hash(id * 7 + 4) * TAU,
                flap_rate: 4.4 + 2.4 * hash(id * 7 + 5),
                scale: if gull { 0.85 } else { 0.68 } * (0.85 + 0.35 * hash(id * 7 + 6)),
                gull,
            });
            id += 1;
        }
    }
    birds
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let sprite = images.add(soft_glow_texture());
    commands.insert_resource(Flock(build_flock()));

    commands.spawn((
        Name::new("Alpine birds"),
        BirdMesh,
        Mesh3d(meshes.add(empty_mesh())),
        MeshMaterial3d(materials.add(StandardMaterial {
            perceptual_roughness: 0.78,
            metallic: 0.,
            cull_mode: None,
            double_sided: true,
            ..default()
        })),
        Visibility::Hidden,
        NotShadowCaster,
        NoFrustumCulling,
    ));

    commands.spawn((
        Name::new("Atmospheric mist & petals"),
        MoteMesh,
        Mesh3d(meshes.add(empty_mesh())),
        MeshMaterial3d(materials.add(StandardMaterial {
            base_color_texture: Some(sprite.clone()),
            unlit: true,
            alpha_mode: AlphaMode::Blend,
            cull_mode: None,
            ..default()
        })),
        Visibility::Hidden,
        NotShadowCaster,
        NoFrustumCulling,
    ));

    commands.spawn((
        Name::new("Lantern halos & fireflies"),
        GlowMesh,
        Mesh3d(meshes.add(empty_mesh())),
        MeshMaterial3d(materials.add(StandardMaterial {
            base_color_texture: Some(sprite),
            unlit: true,
            alpha_mode: AlphaMode::Add,
            cull_mode: None,
            fog_enabled: false,
            ..default()
        })),
        Visibility::Hidden,
        NotShadowCaster,
        NoFrustumCulling,
    ));
}

fn animate_birds(
    time: Res<Time>,
    view: Res<View>,
    climate: Res<Climate>,
    daylight: Res<Daylight>,
    flock: Res<Flock>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut entity: Single<(&Mesh3d, &mut Visibility), With<BirdMesh>>,
) {
    if !view.ready || climate.rain() > 0.65 || climate.snow() > 0.65 {
        *entity.1 = Visibility::Hidden;
        return;
    }
    let t = time.elapsed_secs();
    let night_dim = 1. - daylight.night() * 0.68;
    let mut positions = Vec::<[f32; 3]>::with_capacity(flock.0.len() * 8);
    let mut normals = Vec::<[f32; 3]>::with_capacity(flock.0.len() * 8);
    let mut uvs = Vec::<[f32; 2]>::with_capacity(flock.0.len() * 8);
    let mut colors = Vec::<[f32; 4]>::with_capacity(flock.0.len() * 8);
    let mut indices = Vec::<u32>::with_capacity(flock.0.len() * 18);

    for bird in &flock.0 {
        let angle = bird.phase + t * bird.speed;
        let (sa, ca) = angle.sin_cos();
        let pos = bird.center
            + Vec3::new(
                bird.radius_x * ca,
                (angle * 2. + bird.phase).sin() * 2.6,
                bird.radius_z * sa,
            );
        let vel = Vec3::new(
            -bird.radius_x * sa * bird.speed,
            (angle * 2. + bird.phase).cos() * 5.2 * bird.speed,
            bird.radius_z * ca * bird.speed,
        );
        let fwd = vel.normalize_or(Vec3::NEG_Z);
        let right_flat = fwd.cross(Vec3::Y).normalize_or(Vec3::X);
        // Bank gracefully into turns.
        let bank = (-bird.speed.signum() * 0.34).clamp(-0.45, 0.45);
        let up = (Vec3::Y * bank.cos() + right_flat * bank.sin()).normalize();
        let right = fwd.cross(up).normalize();

        // Alternate rhythmic flapping with long serene thermal glides.
        let glide_cycle = (t * 0.42 + bird.phase * 1.7).sin();
        let flapping = ((glide_cycle + 0.25) / 0.5).clamp(0., 1.);
        let flap = (t * bird.flap_rate + bird.phase * 3.1).sin() * flapping;
        let s = bird.scale;

        let nose = pos + fwd * (0.42 * s);
        let tail = pos - fwd * (0.48 * s);
        let tail_l = tail - right * (0.14 * s);
        let tail_r = tail + right * (0.14 * s);
        let mid_y = up * ((0.10 + 0.16 * flap) * s);
        let tip_y = up * ((0.06 + 0.36 * flap - 0.12 * flapping) * s);
        let mid_l = pos - right * (0.44 * s) + fwd * (0.04 * s) + mid_y;
        let mid_r = pos + right * (0.44 * s) + fwd * (0.04 * s) + mid_y;
        let tip_l = pos - right * (0.96 * s) - fwd * (0.14 * s) + tip_y;
        let tip_r = pos + right * (0.96 * s) - fwd * (0.14 * s) + tip_y;

        let body_col = if bird.gull {
            [0.86 * night_dim, 0.88 * night_dim, 0.90 * night_dim, 1.]
        } else {
            [0.14 * night_dim, 0.16 * night_dim, 0.20 * night_dim, 1.]
        };
        let tip_col = if bird.gull {
            [0.34 * night_dim, 0.38 * night_dim, 0.44 * night_dim, 1.]
        } else {
            [0.09 * night_dim, 0.10 * night_dim, 0.13 * night_dim, 1.]
        };

        let b = positions.len() as u32;
        let pts = [nose, tail_l, tail_r, mid_l, mid_r, tip_l, tip_r, pos];
        let cols = [
            body_col, tip_col, tip_col, body_col, body_col, tip_col, tip_col, body_col,
        ];
        for (p, c) in pts.into_iter().zip(cols) {
            positions.push(p.to_array());
            normals.push(up.to_array());
            uvs.push([0.5, 0.5]);
            colors.push(c);
        }
        // Body chevron + inner wing panels + outer primary wing tips.
        indices.extend_from_slice(&[
            b,
            b + 1,
            b + 7,
            b,
            b + 7,
            b + 2,
            b,
            b + 3,
            b + 7,
            b,
            b + 7,
            b + 4,
            b + 3,
            b + 5,
            b + 7,
            b + 4,
            b + 7,
            b + 6,
        ]);
    }

    if let Some(mesh) = meshes.get_mut(entity.0.id()) {
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
        mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, uvs);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
        mesh.insert_indices(Indices::U32(indices));
        *entity.1 = Visibility::Inherited;
    }
}

#[allow(clippy::too_many_arguments)]
fn push_quad(
    positions: &mut Vec<[f32; 3]>,
    uvs: &mut Vec<[f32; 2]>,
    colors: &mut Vec<[f32; 4]>,
    indices: &mut Vec<u32>,
    center: Vec3,
    right: Vec3,
    up: Vec3,
    half_w: f32,
    half_h: f32,
    color: [f32; 4],
) {
    let b = positions.len() as u32;
    let dx = right * half_w;
    let dy = up * half_h;
    positions.extend(
        [
            center - dx - dy,
            center + dx - dy,
            center + dx + dy,
            center - dx + dy,
        ]
        .map(|v| v.to_array()),
    );
    uvs.extend([[0., 1.], [1., 1.], [1., 0.], [0., 0.]]);
    colors.extend([color; 4]);
    indices.extend_from_slice(&[b, b + 1, b + 2, b, b + 2, b + 3]);
}

#[allow(clippy::too_many_arguments)]
fn animate_motes(
    time: Res<Time>,
    view: Res<View>,
    climate: Res<Climate>,
    daylight: Res<Daylight>,
    layout: Res<Layout>,
    camera: Single<&Transform, With<Camera3d>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut entity: Single<(&Mesh3d, &mut Visibility), With<MoteMesh>>,
) {
    if !view.ready {
        *entity.1 = Visibility::Hidden;
        return;
    }
    let t = time.elapsed_secs();
    let eye = camera.translation;
    let forward = *camera.forward();
    let right = *camera.right();
    let up = *camera.up();
    let wind = climate.wind();
    let night = daylight.night();
    let twilight = daylight.twilight();
    let sky_tint = Vec3::ONE
        .lerp(Vec3::new(1.08, 0.80, 0.56), twilight * 0.65)
        .lerp(Vec3::new(0.32, 0.42, 0.62), night * 0.85);

    let mut positions = Vec::with_capacity(960);
    let mut uvs = Vec::with_capacity(960);
    let mut colors = Vec::with_capacity(960);
    let mut indices = Vec::with_capacity(1440);

    // 1. Fountain & Citadel waterfall spray/mist plumes.
    let water_plumes: [(Vec3, f32, f32, usize); 5] = [
        // Old Market grand fountain
        (Vec3::new(0., 1.8, 2.45 * PLAN), 2.8, 1.35, 14),
        // High Citadel twin cascades (west & east)
        (Vec3::new(-31. * PLAN, 6.0, -92. * PLAN), 7.5, 4.8, 16),
        (Vec3::new(31. * PLAN, 6.0, -92. * PLAN), 7.5, 4.8, 16),
        // Academy & Abbey Vale fountains
        (Vec3::new(-148. * PLAN, 1.6, 33. * PLAN), 2.5, 1.25, 10),
        (Vec3::new(30. * PLAN, 1.6, 117. * PLAN), 2.5, 1.25, 10),
    ];
    for (source_idx, &(origin, spread, size, count)) in water_plumes.iter().enumerate() {
        let dist2 = eye.distance_squared(origin);
        if dist2 > 340. * 340. {
            continue;
        }
        let fade_far = 1. - ((dist2.sqrt() - 210.) / 130.).clamp(0., 1.);
        for i in 0..count {
            let seed = (source_idx as u32 + 1) * 97 + i as u32 * 13;
            let cycle = (t * (0.28 + 0.16 * hash(seed)) + hash(seed + 1)).fract();
            let angle = hash(seed + 2) * TAU;
            let r = spread * (0.18 + 0.82 * hash(seed + 3)) * (0.45 + 0.65 * cycle);
            let p = origin
                + Vec3::new(
                    angle.cos() * r + wind * cycle * 2.4,
                    cycle * spread * 1.15 - 0.5,
                    angle.sin() * r - wind * cycle * 1.2,
                );
            if (p - eye).dot(forward) < 0.8 {
                continue;
            }
            let alpha = (PI * cycle).sin() * if spread > 5. { 0.17 } else { 0.10 } * fade_far;
            let rad = size * (0.55 + 0.95 * cycle);
            push_quad(
                &mut positions,
                &mut uvs,
                &mut colors,
                &mut indices,
                p,
                right,
                up,
                rad,
                rad,
                [
                    0.82 * sky_tint.x,
                    0.92 * sky_tint.y,
                    0.97 * sky_tint.z,
                    alpha,
                ],
            );
        }
    }

    // 2. Gentle cozy hearth chimney smoke wisps across Old Town, Abbey Vale & South Garden.
    let chimneys: [Vec3; 8] = [
        Vec3::new(-12. * PLAN, 11.2, 22. * PLAN),
        Vec3::new(13. * PLAN, 10.8, 24. * PLAN),
        Vec3::new(-16. * PLAN, 10.6, 112. * PLAN),
        Vec3::new(18. * PLAN, 11.0, 108. * PLAN),
        Vec3::new(108. * PLAN, 12.2, 20. * PLAN),
        Vec3::new(-30. * PLAN, 10.8, 476. * PLAN),
        Vec3::new(30. * PLAN, 10.8, 476. * PLAN),
        Vec3::new(90. * PLAN, 10.8, 540. * PLAN),
    ];
    for (ci, &chimney) in chimneys.iter().enumerate() {
        let dist2 = eye.distance_squared(chimney);
        if dist2 > 290. * 290. {
            continue;
        }
        let fade_far = 1. - ((dist2.sqrt() - 180.) / 110.).clamp(0., 1.);
        for i in 0..8 {
            let seed = 700 + ci as u32 * 31 + i as u32 * 7;
            let age = (t * 0.14 + i as f32 / 8. + hash(seed) * 0.08).fract();
            let sway = (t * 0.9 + age * 5. + ci as f32).sin() * 0.65 * age;
            let p = chimney
                + Vec3::new(
                    (1.1 + wind * 4.5) * age + sway,
                    age * 11.5,
                    (-0.5 - wind * 2.2) * age,
                );
            if (p - eye).dot(forward) < 1.2 {
                continue;
            }
            let alpha = (age * 4.).min(1.) * (1. - age).powi(2) * 0.17 * fade_far;
            let rad = 0.62 + age * 2.2;
            push_quad(
                &mut positions,
                &mut uvs,
                &mut colors,
                &mut indices,
                p,
                right,
                up,
                rad,
                rad,
                [
                    0.76 * sky_tint.x,
                    0.74 * sky_tint.y,
                    0.72 * sky_tint.z,
                    alpha,
                ],
            );
        }
    }

    // 3. Drifting sunlit autumn leaves / golden pollen motes near the explorer on foot.
    let calm_day = (1. - climate.rain()).clamp(0., 1.)
        * (1. - climate.snow()).clamp(0., 1.)
        * (1. - night * 0.85);
    if !view.aerial && calm_day > 0.08 && eye.y > -4. {
        let span = 24.;
        let height = 9.5;
        let center = eye + forward * 6.;
        for i in 0..72u32 {
            let q = 3000 + i * 5;
            let drift_x = t * (0.45 + 1.4 * wind) * (0.7 + 0.5 * hash(q));
            let drift_z = -t * (0.25 + 0.7 * wind) * (0.7 + 0.5 * hash(q + 1));
            let fall_y = t * (0.35 + 0.45 * hash(q + 2));
            let wobble = Vec3::new(
                (t * 1.4 + hash(q + 3) * TAU).sin() * 0.48,
                (t * 1.1 + hash(q + 4) * TAU).cos() * 0.24,
                (t * 1.25 + hash(q) * TAU).cos() * 0.48,
            );
            let x = center.x + (hash(q) * span + drift_x - center.x).rem_euclid(span) - span * 0.5;
            let z =
                center.z + (hash(q + 1) * span + drift_z - center.z).rem_euclid(span) - span * 0.5;
            let y = center.y + (hash(q + 2) * height - fall_y - center.y).rem_euclid(height)
                - height * 0.42;
            let p = Vec3::new(x, y, z) + wobble;
            if y < -4.2 || layout.covered(Vec2::new(p.x, -p.z), p.y) {
                continue;
            }
            let depth = (p - eye).dot(forward);
            if !(1.1..21.).contains(&depth) {
                continue;
            }
            let edge = (1. - (depth / 21.).powi(2)) * ((depth - 1.1) / 2.2).clamp(0., 1.);
            let is_leaf = i % 3 == 0;
            let col = if is_leaf {
                let warm = [[0.92, 0.54, 0.16], [0.84, 0.28, 0.14], [0.95, 0.74, 0.24]]
                    [(i as usize / 3) % 3];
                [
                    warm[0] * sky_tint.x,
                    warm[1] * sky_tint.y,
                    warm[2] * sky_tint.z,
                    0.78 * edge * calm_day,
                ]
            } else {
                [
                    1.0 * sky_tint.x,
                    0.94 * sky_tint.y,
                    0.72 * sky_tint.z,
                    0.34 * edge * calm_day,
                ]
            };
            let w = if is_leaf { 0.068 } else { 0.028 };
            let h = if is_leaf {
                0.042 * (0.45 + 0.55 * (t * 3.2 + i as f32).sin().abs())
            } else {
                0.028
            };
            push_quad(
                &mut positions,
                &mut uvs,
                &mut colors,
                &mut indices,
                p,
                right,
                up,
                w,
                h,
                col,
            );
        }
    }

    if positions.is_empty() {
        *entity.1 = Visibility::Hidden;
        return;
    }
    if let Some(mesh) = meshes.get_mut(entity.0.id()) {
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, uvs);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
        mesh.insert_indices(Indices::U32(indices));
        *entity.1 = Visibility::Inherited;
    }
}

#[allow(clippy::too_many_arguments)]
fn animate_glows(
    time: Res<Time>,
    view: Res<View>,
    climate: Res<Climate>,
    daylight: Res<Daylight>,
    layout: Res<Layout>,
    fixtures: Res<Fixtures>,
    camera: Single<&Transform, With<Camera3d>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut entity: Single<(&Mesh3d, &mut Visibility), With<GlowMesh>>,
    mut nearest: Local<Vec<(f32, usize)>>,
) {
    if !view.ready {
        *entity.1 = Visibility::Hidden;
        return;
    }
    let t = time.elapsed_secs();
    let eye = camera.translation;
    let forward = *camera.forward();
    let right = *camera.right();
    let up = *camera.up();
    let night = daylight.night();
    let twilight = daylight.twilight();
    let mist_or_rain = (climate.rain() + if climate.index == 3 { 0.65 } else { 0. }).clamp(0., 1.);

    let mut positions = Vec::with_capacity(512);
    let mut uvs = Vec::with_capacity(512);
    let mut colors = Vec::with_capacity(512);
    let mut indices = Vec::with_capacity(768);

    // 1. Soft atmospheric lantern & hearth halos (warm subtle bloom at dusk, night, mist & rain).
    let halo_strength =
        (0.10 + 0.36 * twilight + 0.68 * night + 0.28 * mist_or_rain).clamp(0., 0.92);
    if halo_strength > 0.05 && !fixtures.0.is_empty() {
        nearest.clear();
        let max_r = if view.aerial { 260. } else { 78. };
        let max_r2 = max_r * max_r;
        for (i, f) in fixtures.0.iter().enumerate() {
            let v = f.center - eye;
            let d2 = v.length_squared();
            if d2 < max_r2 && d2 > 0.64 && v.dot(forward) > 0.2 {
                nearest.push((d2, i));
            }
        }
        nearest.sort_unstable_by(|a, b| a.0.total_cmp(&b.0));
        for &(d2, idx) in nearest.iter().take(40) {
            let f = &fixtures.0[idx];
            let d = d2.sqrt();
            let fade = (1. - (d / max_r).powi(2)) * ((d - 0.8) / 1.5).clamp(0., 1.);
            let phase = f.center.dot(Vec3::new(3.1, 1.7, 2.3));
            let flicker = 0.92 + 0.08 * (t * 6.8 + phase).sin();
            let size = (0.42 + f.size * 0.45) * (0.8 + 0.45 * night + 0.35 * mist_or_rain);
            let intensity = halo_strength * fade * flicker * (0.52 + 0.48 * f.size);
            push_quad(
                &mut positions,
                &mut uvs,
                &mut colors,
                &mut indices,
                f.center,
                right,
                up,
                size,
                size,
                [1.15 * intensity, 0.62 * intensity, 0.22 * intensity, 1.],
            );
        }
    }

    // 2. Evening & night fireflies dancing over lawns, gardens & waterside paths.
    let firefly_vis =
        ((twilight * 0.75 + night) * (1. - climate.rain()) * (1. - climate.snow())).clamp(0., 1.);
    if !view.aerial && firefly_vis > 0.12 && eye.y > -4. {
        let span = 28.;
        let center = eye + forward * 8.;
        for i in 0..48u32 {
            let q = 9000 + i * 5;
            let bx = center.x + (hash(q) * span - center.x).rem_euclid(span) - span * 0.5;
            let bz = center.z + (hash(q + 1) * span - center.z).rem_euclid(span) - span * 0.5;
            let phase = hash(q + 2) * TAU;
            let p = Vec3::new(
                bx + (t * 0.65 + phase).sin() * 1.1,
                crate::ground(Vec2::new(bx, -bz))
                    + 0.65
                    + hash(q + 3) * 2.4
                    + (t * 1.2 + phase * 1.7).sin() * 0.42,
                bz + (t * 0.58 + phase * 2.1).cos() * 1.1,
            );
            if layout.covered(Vec2::new(p.x, -p.z), p.y) {
                continue;
            }
            let depth = (p - eye).dot(forward);
            if !(1.2..24.).contains(&depth) {
                continue;
            }
            let pulse = (0.5 + 0.5 * (t * (1.9 + 1.5 * hash(q + 4)) + phase * 3.).sin()).powi(3);
            let fade = (1. - (depth / 24.).powi(2)) * pulse * firefly_vis;
            if fade < 0.02 {
                continue;
            }
            let r = 0.032 + 0.028 * pulse;
            push_quad(
                &mut positions,
                &mut uvs,
                &mut colors,
                &mut indices,
                p,
                right,
                up,
                r,
                r,
                [1.35 * fade, 1.02 * fade, 0.26 * fade, 1.],
            );
        }
    }

    if positions.is_empty() {
        *entity.1 = Visibility::Hidden;
        return;
    }
    if let Some(mesh) = meshes.get_mut(entity.0.id()) {
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, uvs);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
        mesh.insert_indices(Indices::U32(indices));
        *entity.1 = Visibility::Inherited;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn flock_and_glow_sprite_are_well_formed() {
        let flock = build_flock();
        assert!(flock.len() >= 40);
        assert!(flock.iter().all(|b| b.center.is_finite() && b.scale > 0.));
        let sprite = soft_glow_texture();
        assert_eq!(sprite.data.len(), 32 * 32 * 4);
        assert_eq!(sprite.data[3], 0);
        assert!(sprite.data[4 * (16 * 32 + 16) + 3] > 200);
    }
}
