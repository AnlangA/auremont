//! Filter the light of the Alpine sky into two environment cubemaps.
//! Each mip of the reflection map integrates a wider cone, from glass to plaster.
use bevy::{
    asset::RenderAssetUsages,
    image::ImageSampler,
    prelude::*,
    render::render_resource::{
        Extent3d, TextureDimension, TextureFormat, TextureViewDescriptor, TextureViewDimension,
    },
};

fn ray(face: usize, u: f32, v: f32) -> Vec3 {
    match face {
        0 => Vec3::new(1., -v, -u),
        1 => Vec3::new(-1., -v, u),
        2 => Vec3::new(u, 1., v),
        3 => Vec3::new(u, -1., -v),
        4 => Vec3::new(u, -v, 1.),
        _ => Vec3::new(-u, -v, -1.),
    }
    .normalize()
}

fn radiance(d: Vec3) -> Vec3 {
    let sun = Vec3::new(-0.81, 0.46, 0.61).normalize();
    let h = d.y;
    let az = d.z.atan2(d.x);
    let mountains = 0.045 + 0.033 * (az * 11.).sin() + 0.036 * (az * 17.).cos();
    if h < mountains {
        let stone = Vec3::new(0.24, 0.19, 0.137);
        let lake = Vec3::new(0.11, 0.195, 0.218);
        return lake.lerp(stone, (-h * 1.94).clamp(0., 1.));
    }
    let sky = Vec3::new(0.75, 0.93, 1.08).lerp(Vec3::new(0.24, 0.47, 0.9), h.sqrt());
    let glint = d.dot(sun).max(0.);
    sky + Vec3::new(1., 0.82, 0.56) * (0.65 * glint.powi(6) + 2.3 * glint.powi(132))
}

fn environment_map(diffuse: bool) -> Image {
    let edge = if diffuse { 16u32 } else { 64 };
    let levels = if diffuse { 1 } else { 1 + edge.ilog2() };
    let mut bytes = Vec::new();
    for face in 0..6 {
        for level in 0..levels {
            let side = edge >> level;
            let rough = if diffuse {
                1.
            } else {
                level as f32 / (levels - 1) as f32
            };
            for y in 0..side {
                for x in 0..side {
                    let uv = |i: u32| (2. * i as f32 + 1.) / side as f32 - 1.;
                    let n = ray(face, uv(x), uv(y));
                    let t = n.any_orthonormal_vector();
                    let b = n.cross(t);
                    let mut sum = Vec3::ZERO;
                    let samples = if level == 0 && !diffuse { 1 } else { 48 };
                    for i in 0..samples {
                        let (s, c) = (i as f32 * 2.399_963_1).sin_cos();
                        let v = (i as f32 + 0.5) / samples as f32;
                        let cosine = (1. - v).powf(0.5 * rough.powi(4));
                        let d = n * cosine + (t * c + b * s) * (1. - cosine * cosine).sqrt();
                        sum += radiance(d);
                    }
                    let rgb = sum / (4. * samples as f32);
                    bytes.extend_from_slice(&rgb.to_array().map(|k| (k * 255.).round() as u8));
                    bytes.push(255);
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
        TextureFormat::Rgba8Unorm,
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

pub fn probe(images: &mut Assets<Image>) -> EnvironmentMapLight {
    EnvironmentMapLight {
        diffuse_map: images.add(environment_map(true)),
        specular_map: images.add(environment_map(false)),
        intensity: 10_900.,
        ..default()
    }
}
