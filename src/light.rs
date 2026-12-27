//! Prefilter the sky panorama once for diffuse and glossy image-based lighting.
use bevy::{
    asset::RenderAssetUsages,
    image::ImageSampler,
    prelude::*,
    render::render_resource::{
        Extent3d, TextureDimension, TextureFormat, TextureViewDescriptor, TextureViewDimension,
    },
    tasks::{block_on, AsyncComputeTaskPool, Task},
};
use std::f32::consts::{PI, TAU};

pub fn probe(images: &mut Assets<Image>) -> EnvironmentMapLight {
    EnvironmentMapLight {
        diffuse_map: images.reserve_handle(),
        specular_map: images.reserve_handle(),
        intensity: 10_900.,
        ..default()
    }
}

/// Share the sky renderer’s decoded image. Only a small linear thumbnail of
/// its upper hemisphere crosses to the worker, even when the source is 4K.
pub fn filter_sky(
    mut events: EventReader<AssetEvent<Image>>,
    assets: Res<AssetServer>,
    mut images: ResMut<Assets<Image>>,
    probe: Single<&EnvironmentMapLight, With<Camera3d>>,
    mut pending: Local<Option<Task<(Image, Image)>>>,
) {
    for event in events.read() {
        let (AssetEvent::Added { id } | AssetEvent::Modified { id }) = event else {
            continue;
        };
        if !assets
            .get_path(*id)
            .is_some_and(|p| p.path() == std::path::Path::new("sky.hdr"))
        {
            continue;
        }
        if let Some(source) = images.get(*id) {
            let sky = Panorama::sample(source);
            *pending = Some(
                AsyncComputeTaskPool::get()
                    .spawn(async move { (sky.cubemap(true), sky.cubemap(false)) }),
            );
        }
    }
    if pending.as_ref().is_some_and(Task::is_finished) {
        let (diffuse, specular) = block_on(pending.take().unwrap());
        images.insert(probe.diffuse_map.id(), diffuse);
        images.insert(probe.specular_map.id(), specular);
    }
}

const WIDTH: usize = 512;
const HEIGHT: usize = WIDTH / 4;

struct Panorama(Vec<Vec3>);

impl Panorama {
    fn sample(source: &Image) -> Self {
        let mut pixels = Vec::with_capacity(WIDTH * HEIGHT);
        for y in 0..HEIGHT {
            for x in 0..WIDTH {
                let i = ((2 * x + 1) as u32 * source.width()) / (2 * WIDTH as u32);
                let j = ((2 * y + 1) as u32 * source.height()) / (4 * HEIGHT as u32);
                let c = source
                    .get_color_at(i, j)
                    .expect("HDR sky texel")
                    .to_linear();
                // Limit the direct solar disc: the directional light already
                // supplies the sun and its moving specular reflection.
                let rgb = Vec3::new(c.red, c.green, c.blue);
                pixels.push(rgb * (6. / rgb.max_element().max(6.)));
            }
        }
        Panorama(pixels)
    }

    fn radiance(&self, d: Vec3) -> Vec3 {
        // The lake and limestone ramparts shade the lower hemisphere. A
        // narrow blend at the tree line keeps rough surfaces seam-free.
        let lake = Vec3::new(0.028, 0.055, 0.066);
        let ground = lake.lerp(Vec3::new(0.065, 0.053, 0.042), (-d.y * 2.).clamp(0., 1.));
        if d.y <= 0. {
            return ground;
        }
        // Same cylindrical projection as the visible sky, at reference noon.
        let u = (d.z.atan2(d.x) / TAU + 0.19769).rem_euclid(1.) * WIDTH as f32;
        let v = (0.5 - (2. * d.y).atan2(d.xz().length()) / PI) * (2 * HEIGHT) as f32;
        let x = u as usize % WIDTH;
        let y = (v as usize).min(HEIGHT - 1);
        let sky = self.0[y * WIDTH + x] * Vec3::new(0.32, 0.35, 0.38);
        ground.lerp(sky, (d.y / 0.12).min(1.))
    }

    fn cubemap(&self, diffuse: bool) -> Image {
        let edge = if diffuse { 16u32 } else { 128 };
        let levels = if diffuse { 1 } else { 1 + edge.ilog2() };
        let mut bytes = Vec::new();
        for face in 0..6 {
            for level in 0..levels {
                let side = edge >> level;
                let filter = kernel(level, levels);
                for y in 0..side {
                    for x in 0..side {
                        let uv = |i: u32| (2. * i as f32 + 1.) / side as f32 - 1.;
                        let n = ray(face, uv(x), uv(y));
                        let t = n.any_orthonormal_vector();
                        let b = n.cross(t);
                        let mut sum = Vec3::ZERO;
                        for tap in &filter {
                            let dir = t * tap.x + b * tap.y + n * tap.z;
                            sum += self.radiance(dir) * tap.w;
                        }
                        bytes.extend_from_slice(&rgb9e5(sum).to_le_bytes());
                    }
                }
            }
        }
        let mut texture = Image::new_fill(
            Extent3d {
                width: edge,
                height: edge,
                depth_or_array_layers: 6,
            },
            TextureDimension::D2,
            &[0; 4],
            TextureFormat::Rgb9e5Ufloat,
            RenderAssetUsages::RENDER_WORLD,
        );
        texture.texture_descriptor.mip_level_count = levels;
        texture.texture_view_descriptor = Some(TextureViewDescriptor {
            dimension: Some(TextureViewDimension::Cube),
            ..default()
        });
        texture.sampler = ImageSampler::linear();
        texture.data = bytes;
        texture
    }
}

// Bevy negates Z before sampling the left-handed cubemap.
fn ray(face: usize, u: f32, v: f32) -> Vec3 {
    match face {
        0 => Vec3::new(1., -v, u),
        1 => Vec3::new(-1., -v, -u),
        2 => Vec3::new(u, 1., -v),
        3 => Vec3::new(u, -1., v),
        4 => Vec3::new(u, -v, -1.),
        _ => Vec3::new(-u, -v, 1.),
    }
    .normalize()
}

/// Cosine-weighted hemisphere for diffuse. For specular mips, importance
/// sample the GGX half vector at V=N and keep the reflected rays above the horizon.
fn kernel(level: u32, levels: u32) -> Vec<Vec4> {
    let diffuse = levels == 1;
    if !diffuse && level == 0 {
        return vec![Vec4::new(0., 0., 1., 1.)];
    }
    let alpha2 = (level as f32 / (levels - 1).max(1) as f32).powi(4);
    let samples = if diffuse { 256 } else { 64 };
    let mut taps = Vec::with_capacity(samples);
    let mut total = 0.;
    for i in 0..samples {
        let u = (i as f32 + 0.5) / samples as f32;
        let (cosine, weight) = if diffuse {
            ((1. - u).sqrt(), 1.)
        } else {
            let p = u / (1. + alpha2);
            let cos_l = 2. * (1. - p) / (1. + (alpha2 - 1.) * p) - 1.;
            (cos_l, cos_l)
        };
        let ring = (1. - cosine * cosine).max(0.).sqrt();
        let (s, c) = (i as f32 * 2.399_963_1).sin_cos();
        taps.push(Vec4::new(c * ring, s * ring, cosine, weight));
        total += weight;
    }
    for tap in &mut taps {
        tap.w /= total;
    }
    taps
}

/// Filterable, positive HDR colour with one shared exponent per texel.
fn rgb9e5(rgb: Vec3) -> u32 {
    let peak = rgb.max_element().max(2_f32.powi(-16));
    let exponent = (peak.log2().floor() + 16.) as u32;
    let rgb = (rgb * 2_f32.powi(24 - exponent as i32))
        .round()
        .min(Vec3::splat(511.))
        .as_uvec3();
    (exponent << 27) | (rgb.z << 18) | (rgb.y << 9) | rgb.x
}
