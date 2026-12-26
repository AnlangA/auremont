//! PNGs in glTF contain only the finest level. A filtered pyramid avoids
//! shimmering mortar lines, roof tiles and vegetation when viewed from afar.
//! Also provides procedural micro-detail albedo/normal maps and tangent generation
//! for the runtime-sculpted character, warhorse, and tack meshes.
use bevy::{
    asset::RenderAssetUsages,
    image::{ImageAddressMode, ImageSampler, ImageSamplerDescriptor},
    prelude::*,
    render::{
        mesh::{Indices, VertexAttributeValues},
        render_resource::{Extent3d, TextureDimension, TextureFormat},
    },
};
use std::f32::consts::TAU;

fn srgb_to_linear(byte: u8) -> f32 {
    let x = byte as f32 / 255.;
    if x <= 0.04045 {
        x / 12.92
    } else {
        ((x + 0.055) / 1.055).powf(2.4)
    }
}

fn linear_to_srgb(x: f32) -> u8 {
    let x = x.clamp(0., 1.);
    let s = if x <= 0.0031308 {
        x * 12.92
    } else {
        1.055 * x.powf(1. / 2.4) - 0.055
    };
    (s * 255.).round() as u8
}

/// Generate a full linear-aware mipmap pyramid and enable 8x anisotropic filtering
/// on repeating glTF textures so distant masonry, tiles, and foliage stay crisp.
pub fn filter_maps(mut events: EventReader<AssetEvent<Image>>, mut images: ResMut<Assets<Image>>) {
    for event in events.read() {
        let AssetEvent::Added { id } = event else {
            continue;
        };
        let Some(im) = images.get(*id) else { continue };
        let (w, h) = (im.width() as usize, im.height() as usize);
        let is_srgb = im.texture_descriptor.format == TextureFormat::Rgba8UnormSrgb;
        let (addr_u, addr_v) = match im.sampler {
            ImageSampler::Descriptor(ref sampler)
                if matches!(
                    sampler.address_mode_u,
                    ImageAddressMode::Repeat | ImageAddressMode::ClampToEdge
                ) =>
            {
                (sampler.address_mode_u, sampler.address_mode_v)
            }
            _ => continue,
        };
        if !matches!(
            im.texture_descriptor.format,
            TextureFormat::Rgba8Unorm | TextureFormat::Rgba8UnormSrgb
        ) || im.texture_descriptor.mip_level_count != 1
            || !w.is_power_of_two()
            || !h.is_power_of_two()
            || w.min(h) < 128
            || im.data.len() != w * h * 4
        {
            continue;
        }
        let im = images.get_mut(*id).unwrap();
        let lut: [f32; 256] = std::array::from_fn(|i| srgb_to_linear(i as u8));
        let mut mw = w;
        let mut mh = h;
        let mut start = 0;
        im.data.reserve(w * h * 4 / 3);
        while mw > 1 || mh > 1 {
            let nw = (mw / 2).max(1);
            let nh = (mh / 2).max(1);
            let next = im.data.len();
            let step_x = if mw > 1 { 2 } else { 1 };
            let step_y = if mh > 1 { 2 } else { 1 };
            for y in 0..nh {
                let y0 = y * step_y;
                let y1 = (y0 + 1).min(mh - 1);
                for x in 0..nw {
                    let x0 = x * step_x;
                    let x1 = (x0 + 1).min(mw - 1);
                    let idx = [
                        start + (y0 * mw + x0) * 4,
                        start + (y0 * mw + x1) * 4,
                        start + (y1 * mw + x0) * 4,
                        start + (y1 * mw + x1) * 4,
                    ];
                    let pixel: [u8; 4] = std::array::from_fn(|c| {
                        if is_srgb && c < 3 {
                            let avg = 0.25
                                * (lut[im.data[idx[0] + c] as usize]
                                    + lut[im.data[idx[1] + c] as usize]
                                    + lut[im.data[idx[2] + c] as usize]
                                    + lut[im.data[idx[3] + c] as usize]);
                            linear_to_srgb(avg)
                        } else {
                            let sum = im.data[idx[0] + c] as u16
                                + im.data[idx[1] + c] as u16
                                + im.data[idx[2] + c] as u16
                                + im.data[idx[3] + c] as u16;
                            ((sum + 2) / 4) as u8
                        }
                    });
                    im.data.extend_from_slice(&pixel);
                }
            }
            mw = nw;
            mh = nh;
            start = next;
            im.texture_descriptor.mip_level_count += 1;
        }
        im.sampler = ImageSampler::Descriptor(ImageSamplerDescriptor {
            address_mode_u: addr_u,
            address_mode_v: addr_v,
            anisotropy_clamp: 8,
            ..ImageSamplerDescriptor::linear()
        });
    }
}

/// Analytic Lengyel tangent-space basis generator for procedural indexed triangle meshes.
/// Works without mikktspace and guarantees finite, orthonormal tangents for PBR normal maps.
pub fn attach_tangents(mesh: &mut Mesh) {
    let Some(VertexAttributeValues::Float32x3(pos)) = mesh.attribute(Mesh::ATTRIBUTE_POSITION)
    else {
        return;
    };
    let Some(VertexAttributeValues::Float32x3(norm)) = mesh.attribute(Mesh::ATTRIBUTE_NORMAL)
    else {
        return;
    };
    let Some(VertexAttributeValues::Float32x2(uv)) = mesh.attribute(Mesh::ATTRIBUTE_UV_0) else {
        return;
    };
    let Some(Indices::U32(indices)) = mesh.indices() else {
        return;
    };
    let n = pos.len();
    let mut tan1 = vec![Vec3::ZERO; n];
    let mut tan2 = vec![Vec3::ZERO; n];
    for tri in indices.as_chunks::<3>().0 {
        let (i0, i1, i2) = (tri[0] as usize, tri[1] as usize, tri[2] as usize);
        if i0 >= n || i1 >= n || i2 >= n {
            continue;
        }
        let p0 = Vec3::from_array(pos[i0]);
        let p1 = Vec3::from_array(pos[i1]);
        let p2 = Vec3::from_array(pos[i2]);
        let w0 = Vec2::from_array(uv[i0]);
        let w1 = Vec2::from_array(uv[i1]);
        let w2 = Vec2::from_array(uv[i2]);
        let e1 = p1 - p0;
        let e2 = p2 - p0;
        let d1 = w1 - w0;
        let d2 = w2 - w0;
        let det = d1.x * d2.y - d2.x * d1.y;
        if det.abs() < 1e-8 {
            continue;
        }
        let inv = 1. / det;
        let sdir = (e1 * d2.y - e2 * d1.y) * inv;
        let tdir = (e2 * d1.x - e1 * d2.x) * inv;
        for i in [i0, i1, i2] {
            tan1[i] += sdir;
            tan2[i] += tdir;
        }
    }
    let tangents: Vec<[f32; 4]> = (0..n)
        .map(|i| {
            let nrm = Vec3::from_array(norm[i]).normalize_or(Vec3::Y);
            let t = tan1[i];
            let ortho = (t - nrm * nrm.dot(t))
                .try_normalize()
                .unwrap_or_else(|| nrm.any_orthonormal_vector());
            let handedness = if nrm.cross(t).dot(tan2[i]) < 0. {
                -1.
            } else {
                1.
            };
            [ortho.x, ortho.y, ortho.z, handedness]
        })
        .collect();
    mesh.insert_attribute(Mesh::ATTRIBUTE_TANGENT, tangents);
}

#[derive(Clone, Copy)]
pub enum SurfaceKind {
    TwillCloth,
    PebbledLeather,
    BrushedMetal,
    HorseCoat,
}

/// Build a repeating tileable (albedo grain, tangent normal map) pair for procedural characters.
pub fn surface_pair(kind: SurfaceKind) -> (Image, Image) {
    const N: usize = 256;
    let mut height = vec![0.0_f32; N * N];
    let mut albedo = Vec::with_capacity(N * N * 4);
    let mut seed = match kind {
        SurfaceKind::TwillCloth => 53u32,
        SurfaceKind::PebbledLeather => 197u32,
        SurfaceKind::BrushedMetal => 409u32,
        SurfaceKind::HorseCoat => 733u32,
    };
    let mut rand = || {
        seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
        (seed >> 16) as f32 / 65535.
    };
    for y in 0..N {
        for x in 0..N {
            let r = rand();
            let u = TAU * x as f32 / N as f32;
            let v = TAU * y as f32 / N as f32;
            let stain = (u * 3. + (v * 4.).cos()).sin() * (v * 5. + (u * 8.).sin()).cos();
            let (h, lum) = match kind {
                SurfaceKind::TwillCloth => {
                    // Fine diagonal wool herringbone twill weave.
                    let warp = (u * 64. + v * 64.).sin();
                    let weft = (u * 64. - v * 64.).cos();
                    let weave = 0.52 * warp + 0.34 * weft + 0.14 * (u * 128.).sin();
                    (
                        0.45 * weave + 0.16 * stain + 0.12 * (r - 0.5),
                        0.82 + 0.06 * stain + 0.075 * weave + 0.08 * r,
                    )
                }
                SurfaceKind::PebbledLeather => {
                    // Organic leather pebble grain with subtle saddle patina.
                    let cell = (u * 26. + (v * 13.).sin() * 1.4).sin()
                        * (v * 26. + (u * 11.).cos() * 1.4).cos();
                    let pore = (u * 52. - v * 48.).sin() * 0.25;
                    (
                        0.55 * cell + 0.22 * pore + 0.18 * (r - 0.5),
                        0.83 + 0.065 * stain + 0.055 * cell + 0.07 * r - 0.14 * r.powi(12),
                    )
                }
                SurfaceKind::BrushedMetal => {
                    // Anisotropic burnished steel grain with micro-hammered dints.
                    let brush = (v * 92. + (u * 3.).sin() * 2.1).sin() * 0.42
                        + (v * 184. + (u * 7.).cos()).cos() * 0.22;
                    let hammer = (u * 9. + (v * 7.).sin()).sin() * (v * 9. + (u * 5.).cos()).cos();
                    (
                        0.28 * brush + 0.35 * hammer + 0.08 * (r - 0.5),
                        0.87 + 0.045 * hammer + 0.04 * brush + 0.05 * r - 0.12 * r.powi(16),
                    )
                }
                SurfaceKind::HorseCoat => {
                    // Fine silky directional hair strands + faint organic dappling.
                    let strands = (u * 140. + (v * 8.).sin() * 1.1).sin() * 0.32
                        + (u * 70. + (v * 16.).cos() * 0.6).cos() * 0.18;
                    let dapple = (u * 5. + (v * 6.).sin()).sin() * (v * 5. + (u * 4.).cos()).cos();
                    (
                        0.28 * strands + 0.14 * dapple + 0.08 * (r - 0.5),
                        0.91 + 0.042 * dapple + 0.028 * strands + 0.032 * r,
                    )
                }
            };
            height[y * N + x] = h;
            let c = (lum.clamp(0.45, 1.) * 255.).round() as u8;
            albedo.extend_from_slice(&[c, c, c, 255]);
        }
    }
    let strength = match kind {
        SurfaceKind::TwillCloth => 0.92,
        SurfaceKind::PebbledLeather => 0.52,
        SurfaceKind::BrushedMetal => 0.48,
        SurfaceKind::HorseCoat => 0.30,
    };
    let mut normal = Vec::with_capacity(N * N * 4);
    for y in 0..N {
        let ym = (y + N - 1) % N;
        let yp = (y + 1) % N;
        for x in 0..N {
            let xm = (x + N - 1) % N;
            let xp = (x + 1) % N;
            let dx = (height[y * N + xp] - height[y * N + xm]) * strength;
            let dy = (height[yp * N + x] - height[ym * N + x]) * strength;
            let nrm = Vec3::new(-dx, -dy, 1.).normalize();
            normal.extend_from_slice(&[
                ((nrm.x * 0.5 + 0.5) * 255.).round() as u8,
                ((nrm.y * 0.5 + 0.5) * 255.).round() as u8,
                ((nrm.z * 0.5 + 0.5) * 255.).round() as u8,
                255,
            ]);
        }
    }
    let wrap = |pixels: Vec<u8>| {
        let mut image = Image::new(
            Extent3d {
                width: N as u32,
                height: N as u32,
                depth_or_array_layers: 1,
            },
            TextureDimension::D2,
            pixels,
            TextureFormat::Rgba8Unorm,
            RenderAssetUsages::default(),
        );
        image.sampler = ImageSampler::Descriptor(ImageSamplerDescriptor {
            address_mode_u: ImageAddressMode::Repeat,
            address_mode_v: ImageAddressMode::Repeat,
            anisotropy_clamp: 8,
            ..ImageSamplerDescriptor::linear()
        });
        image
    };
    (wrap(albedo), wrap(normal))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn procedural_surface_pairs_have_valid_normals() {
        for kind in [
            SurfaceKind::TwillCloth,
            SurfaceKind::PebbledLeather,
            SurfaceKind::BrushedMetal,
            SurfaceKind::HorseCoat,
        ] {
            let (albedo, normal) = surface_pair(kind);
            assert_eq!(albedo.data.len(), 256 * 256 * 4);
            assert_eq!(normal.data.len(), 256 * 256 * 4);
            // Tangent-space normal Z channel must point outward (> 0.5 -> > 128).
            assert!(normal.data.as_chunks::<4>().0.iter().all(|px| px[2] > 128));
        }
    }
}
