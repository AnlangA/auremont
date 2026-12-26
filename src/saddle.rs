//! Quilted caparison, shaped saddle, stirrups and the two reins.
//! All pieces are made in the same horse-local frame as the barrel.
use crate::{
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

pub struct SaddlePlugin;
impl Plugin for SaddlePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, equip)
            .add_systems(Update, follow.after(crate::animate));
    }
}
#[derive(Component)]
struct Tack;
#[derive(Component)]
struct Reins(bool);

fn follow(
    view: Res<View>,
    time: Res<Time>,
    mounts: Option<Res<crate::character::Mounts>>,
    legacy_mode: Option<Res<crate::ranger::LegacyRangerMode>>,
    gallery: Option<Res<crate::gallery::Tour>>,
    reel: Option<Res<crate::reel::Reel>>,
    mut anchor: Single<(&mut Transform, &mut Visibility), (With<Tack>, Without<Reins>)>,
    mut leads: Query<(&Reins, &mut Visibility), Without<Tack>>,
) {
    let v = &*view;
    let m = &v.motion;
    let suppress_procedural = mounts.as_ref().is_some_and(|m| m.all_loaded())
        && !legacy_mode.as_ref().is_some_and(|m| m.enabled)
        && gallery.is_none()
        && reel.is_none();
    let (p, y, yaw, speed, phase, vy, flying) = if v.mounted {
        (
            v.pos,
            m.feet,
            m.facing,
            m.speed,
            m.phase,
            m.vertical,
            matches!(m.action, Action::Jump | Action::Fall),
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
    let (tr, vis) = &mut *anchor;
    **tr = Transform::from_xyz(p.x, y, -p.y)
        .with_rotation(Quat::from_rotation_y(-yaw))
        .mul_transform(crate::horse::body(
            speed,
            phase,
            vy,
            flying,
            time.elapsed_secs(),
        ));
    **vis = if !suppress_procedural && !v.aerial && (!v.mounted || v.third) {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    for (kind, mut visible) in &mut leads {
        *visible = if !suppress_procedural && kind.0 == v.mounted {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
}

const OAK: u32 = 0x5d301e;
const EDGE: u32 = 0x331a13;
const BUFF: u32 = 0x9b6140;
const INDIGO: u32 = 0x1d3348;
const WINE: u32 = 0x71272c;
const WELT: u32 = 0xc49752;
const GOLD: u32 = 0xe0b468;
const BRONZE: u32 = 0x956236;
const STEEL: u32 = 0x676567;

#[derive(Default)]
struct Fabric {
    p: Vec<[f32; 3]>,
    uv: Vec<[f32; 2]>,
    c: Vec<[f32; 4]>,
    ix: Vec<u32>,
}
fn pos(x: f32, y: f32, z: f32) -> Vec3 {
    Vec3::new(x, y, z)
}

impl Fabric {
    fn point(&mut self, v: Vec3, uv: [f32; 2], color: u32) {
        let c = Color::srgb_u8((color >> 16) as u8, (color >> 8) as u8, color as u8).to_linear();
        let aged = 0.93 + 0.067 * v.dot(pos(126., 307., 182.)).sin();
        self.p.push(v.to_array());
        self.uv.push(uv);
        self.c
            .push([c.red * aged, c.green * aged, c.blue * aged, 1.]);
    }
    fn patch(
        &mut self,
        nu: usize,
        nv: usize,
        tint: u32,
        flip: bool,
        mut at: impl FnMut(f32, f32) -> Vec3,
    ) {
        let start = self.p.len() as u32;
        let w = nu as u32 + 1;
        for j in 0..=nv {
            let vf = j as f32 / nv as f32;
            for i in 0..=nu {
                let uf = i as f32 / nu as f32;
                self.point(at(uf, vf), [uf * 2., vf * 2.], tint);
                if i < nu && j < nv {
                    let a = start + j as u32 * w + i as u32;
                    if flip {
                        self.ix.extend([a, a + w, a + 1, a + 1, a + w, a + w + 1]);
                    } else {
                        self.ix.extend([a, a + 1, a + w, a + 1, a + w + 1, a + w]);
                    }
                }
            }
        }
    }
    fn tube(&mut self, points: &[Vec3], r: f32, col: u32) {
        if points.len() < 2 {
            return;
        }
        let mut tangent = (points[1] - points[0])
            .normalize_or_zero()
            .any_orthonormal_vector();
        self.patch(8, points.len() - 1, col, false, |a, b| {
            let k = (b * (points.len() - 1) as f32).round() as usize;
            let dir = (points[(k + 1).min(points.len() - 1)] - points[k.saturating_sub(1)])
                .normalize_or_zero();
            let right = dir.cross(tangent).normalize_or_zero();
            tangent = right.cross(dir);
            points[k] + r * (tangent * (a * TAU).cos() + right * (a * TAU).sin())
        });
    }
    fn seam(&mut self, n: usize, r: f32, tint: u32, at: impl Fn(f32) -> Vec3) {
        self.tube(
            &(0..=n).map(|i| at(i as f32 / n as f32)).collect::<Vec<_>>(),
            r,
            tint,
        );
    }
    fn jewel(&mut self, at: Vec3, size: Vec3, color: u32) {
        self.patch(10, 6, color, true, |u, t| {
            let a = u * TAU;
            let b = (t - 0.5) * 3.125;
            at + size * pos(a.cos() * b.cos(), b.sin(), a.sin() * b.cos())
        });
    }
    fn ring(&mut self, at: Vec3, ry: f32, rz: f32, r: f32, tint: u32) {
        self.seam(20, r, tint, |u| {
            at + pos(0., ry * (TAU * u).cos(), rz * (TAU * u).sin())
        });
    }
    fn finish(self) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, self.p)
        .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, self.uv)
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, self.c)
        .with_inserted_indices(Indices::U32(self.ix))
        .with_computed_smooth_normals();
        attach_tangents(&mut mesh);
        mesh
    }
}

// The rear corners of the cloth descend a little further than the front.
fn cloth(s: f32, u: f32, t: f32, pad: f32) -> Vec3 {
    let z = -0.46 + u * 1.105;
    let a = t * (1.796 + 0.206 * u + 0.043 * (u * PI * 6.).cos());
    let drape = (a.sin() * 0.31 + 0.69) * ((u * PI * 11.).cos() * 0.004);
    let top = 0.438 + 0.051 * (2. * u - 1.).powi(2);
    let radius = 0.433 + 0.026 * (2. * u - 1.).powi(2) + drape + pad;
    pos(s * radius * a.sin(), 1.178 + (top + pad) * a.cos(), z)
}
fn gear() -> [Fabric; 3] {
    let mut textile = Fabric::default();
    let mut leather = Fabric::default();
    let mut metal = Fabric::default();
    for s in [-1., 1.] {
        let cloth_at = |u, t, h| cloth(s, u, t, h);
        textile.patch(48, 32, INDIGO, s < 0., |u, t| cloth_at(u, t, 0.));
        textile.patch(48, 6, WINE, s < 0., |u, t| {
            cloth_at(u, 0.875 + t * 0.12, 0.005)
        });
        // Continue the wool down into the withers and the croup. The
        // skirt below the straps hangs free, with a rolled hem.
        for end in [0., 1.] {
            textile.patch(8, 28, 0x142134, (s < 0.) == (end == 1.), |u, t| {
                let depth = 0.142 * u * (1. - 0.86 * t.powi(3));
                cloth_at(end, t, -depth) + Vec3::Z * (end - 0.5) * 0.02 * (u * PI).sin()
            });
        }
        textile.patch(44, 3, WINE, s < 0., |u, t| cloth_at(u, 1., -0.019 * t));
        for u in [0.018, 0.052, 0.948, 0.982] {
            textile.seam(32, 0.005, WELT, |t| cloth_at(u, t, 0.008));
        }
        for t in [0.86, 0.887, 0.974, 1.] {
            textile.seam(50, 0.005, WELT, |u| cloth_at(u, t, 0.009));
        }
        for i in 0..17 {
            let u = (i as f32 + 0.5) / 17.;
            textile.seam(4, 0.0035, GOLD, |q| {
                let a = q * TAU;
                cloth_at(u + 0.017 * a.cos(), 0.93 + 0.028 * a.sin(), 0.012)
            });
        }
        // Padded leather saddle seat, shaped cantle and brass piping.
        let seat = |u: f32, t: f32| {
            let z = u * 0.657 - 0.309;
            let high = 0.078 * (1. - u).powi(7) + 0.128 * u.powi(7);
            let x = t * (0.19 + 0.073 * (u - 0.54).abs());
            pos(x * s, 1.64 + high - x * x * 1.22, z)
        };
        leather.patch(32, 9, 0x63341c, s < 0., seat);
        leather.patch(32, 5, OAK, s < 0., |u, t| {
            seat(u, 1.) + pos(s * t * 0.044, -t * 0.105, 0.)
        });
        leather.seam(28, 0.014, BUFF, |u| seat(u, 1.));
        for u in [0., 1.] {
            leather.patch(8, 5, EDGE, (s < 0.) == (u == 0.), |a, b| {
                seat(u, a) + pos(0., -b * 0.215, 0.)
            });
            leather.seam(12, 0.021, EDGE, |t| seat(u, t));
            metal.seam(14, 0.005, BRONZE, |t| {
                seat(u, t) + pos(0., 0.012, (u - 0.5) * 0.027)
            });
        }
        for k in 0..8 {
            metal.jewel(
                seat(0.09 + k as f32 * 0.113, 1.) + pos(s * 0.014, 0., 0.),
                Vec3::splat(0.008),
                GOLD,
            );
        }
        // Cinch under the belly, with stitched skirt above.
        let strap = |u: f32, t: f32| {
            let a = 0.59 + t * (PI - 0.59);
            pos(
                s * 0.462 * a.sin(),
                1.171 + 0.452 * a.cos(),
                -0.306 + u * 0.088,
            )
        };
        leather.patch(3, 26, EDGE, s < 0., strap);
        for u in [0.085, 0.915] {
            leather.seam(28, 0.004, BUFF, |t| strap(u, t) + pos(s * 0.003, 0., 0.));
        }
        leather.patch(18, 16, OAK, s < 0., |u, t| {
            cloth_at(
                0.147 + u * 0.398,
                0.253 + t * (0.457 + 0.09 * (u * PI).sin()),
                0.024,
            )
        });
        leather.seam(18, 0.009, BUFF, |u| {
            cloth_at(0.147 + u * 0.398, 0.71 + 0.09 * (u * PI).sin(), 0.025)
        });
        let buckle = pos(s * 0.47, 1.164, -0.262);
        metal.ring(buckle, 0.045, 0.061, 0.008, GOLD);
        metal.tube(
            &[buckle + Vec3::NEG_Z * 0.052, buckle + Vec3::Z * 0.02],
            0.006,
            BRONZE,
        );
        // The stirrup leather follows the side of the barrel.
        let strap_pt = |u: f32| {
            pos(
                s * (0.257 + 0.232 * (u * PI * 0.57).sin()),
                1.564 - 0.435 * u,
                -0.071 - 0.149 * u,
            )
        };
        leather.patch(3, 24, EDGE, s < 0., |u, t| {
            strap_pt(t) + Vec3::Z * (u - 0.5) * 0.039
        });
        metal.ring(strap_pt(1.), 0.025, 0.021, 0.0065, BRONZE);
        let stirrup = pos(s * 0.478, 0.925, -0.22);
        for offset in [-1., 1.] {
            metal.seam(14, 0.010, STEEL, |u| {
                stirrup + pos(offset * 0.088 * (1. - u * u).sqrt(), 0.18 * u, 0.)
            });
        }
        metal.tube(
            &[stirrup - Vec3::X * 0.09, stirrup + Vec3::X * 0.09],
            0.018,
            BRONZE,
        );
        // Moulded travel satchel, convex flap and two buckle straps.
        let bag = |u: f32, t: f32, layer: f32| {
            let a = 0.842 + t * 0.695;
            let r = 0.492 + 0.06 * (u * PI).sin() * (t * PI).sin() + layer;
            pos(s * r * a.sin(), 1.17 + r * a.cos(), 0.263 + 0.311 * u)
        };
        leather.patch(14, 14, OAK, s < 0., |u, t| bag(u, t, 0.));
        leather.patch(14, 9, BUFF, s < 0., |u, t| {
            bag(u, t * (0.36 + 0.11 * (PI * u).sin()), 0.009)
        });
        for end in [0., 1.] {
            leather.patch(4, 12, EDGE, (s < 0.) == (end == 0.), |u, t| {
                bag(end, t, -u * 0.079)
            });
            leather.patch(12, 4, EDGE, (s < 0.) == (end == 1.), |u, t| {
                bag(u, end, -t * 0.079)
            });
            leather.seam(14, 0.007, BUFF, |t| bag(end, t, 0.003));
        }
        for a in [0.19, 0.81] {
            leather.patch(2, 14, EDGE, s < 0., |u, t| {
                bag(a + (u - 0.5) * 0.11, t, 0.017)
            });
            metal.ring(bag(a, 0.51, 0.023), 0.028, 0.024, 0.006, GOLD);
            metal.jewel(bag(a, 0.74, 0.02), Vec3::splat(0.009), BRONZE);
        }
        metal.jewel(bag(0.5, 0.29, 0.014), pos(0.009, 0.034, 0.032), GOLD);
        metal.jewel(bag(0.5, 0.29, 0.023), pos(0.006, 0.019, 0.019), WINE);
    }
    leather.jewel(pos(0., 1.72, -0.293), pos(0.051, 0.057, 0.053), EDGE);
    metal.jewel(pos(0., 1.759, -0.291), pos(0.034, 0.026, 0.038), GOLD);
    // Rolled wool cloak/bedroll strapped cleanly behind the saddle cantle.
    textile.patch(20, 14, WINE, false, |u, t| {
        let a = t * TAU;
        let x = (u - 0.5) * 0.44;
        pos(x, 1.66 + 0.068 * a.sin(), 0.445 + 0.068 * a.cos())
    });
    for s in [-1., 1.] {
        leather.seam(16, 0.011, EDGE, |t| {
            let a = t * TAU;
            pos(s * 0.145, 1.66 + 0.072 * a.sin(), 0.445 + 0.072 * a.cos())
        });
        metal.jewel(pos(s * 0.145, 1.734, 0.445), Vec3::splat(0.012), GOLD);
    }
    [textile, leather, metal]
}
fn reins(mounted: bool) -> Fabric {
    let mut hide = Fabric::default();
    for s in [-1., 1.] {
        let bit = pos(0.12 * s, 1.60, -1.69);
        let grip = if mounted {
            pos(0.14 * s, 2., -0.39)
        } else {
            pos(0.18 * s, 1.686, -0.307)
        };
        let line = |t: f32| {
            let arc = (t * PI).sin();
            bit.lerp(grip, t)
                + pos(
                    s * arc * 0.139,
                    -arc * if mounted { 0.088 } else { 0.186 },
                    0.,
                )
        };
        hide.seam(27, 0.012, EDGE, line);
        hide.seam(27, 0.0035, BUFF, |t| line(t) + pos(s * 0.009, 0.005, 0.));
        for t in [0.027, 0.083, 0.84, 0.868] {
            hide.jewel(line(t), pos(0.016, 0.015, 0.008), WELT);
        }
        if !mounted {
            hide.seam(10, 0.012, EDGE, |u| grip.lerp(pos(0., 1.74, -0.286), u));
        } else {
            hide.seam(12, 0.009, EDGE, |u| grip.lerp(pos(0., 1.89, -0.356), u));
        }
    }
    hide
}

fn equip(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let (cloth_a, cloth_n) = surface_pair(SurfaceKind::TwillCloth);
    let (hide_a, hide_n) = surface_pair(SurfaceKind::PebbledLeather);
    let (metal_a, metal_n) = surface_pair(SurfaceKind::BrushedMetal);
    let root = commands
        .spawn((
            Name::new("Coronet • saddle"),
            Transform::default(),
            Visibility::Hidden,
            Tack,
        ))
        .id();
    let leather = mats.add(StandardMaterial {
        base_color_texture: Some(images.add(hide_a)),
        normal_map_texture: Some(images.add(hide_n)),
        metallic: 0.,
        perceptual_roughness: 0.48,
        clearcoat: 0.10,
        clearcoat_perceptual_roughness: 0.34,
        double_sided: true,
        cull_mode: None,
        ..default()
    });
    let cloth = mats.add(StandardMaterial {
        base_color_texture: Some(images.add(cloth_a)),
        normal_map_texture: Some(images.add(cloth_n)),
        metallic: 0.04,
        perceptual_roughness: 0.84,
        double_sided: true,
        cull_mode: None,
        ..default()
    });
    let brass = mats.add(StandardMaterial {
        base_color_texture: Some(images.add(metal_a)),
        normal_map_texture: Some(images.add(metal_n)),
        metallic: 0.86,
        perceptual_roughness: 0.25,
        clearcoat: 0.18,
        clearcoat_perceptual_roughness: 0.18,
        double_sided: true,
        cull_mode: None,
        ..default()
    });
    for (shape, handle) in gear().into_iter().zip([cloth, leather.clone(), brass]) {
        commands
            .spawn((Mesh3d(meshes.add(shape.finish())), MeshMaterial3d(handle)))
            .set_parent(root);
    }
    for b in [false, true] {
        commands
            .spawn((
                Mesh3d(meshes.add(reins(b).finish())),
                MeshMaterial3d(leather.clone()),
                Reins(b),
            ))
            .set_parent(root);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn harness_is_finite_and_uses_valid_indices() {
        for mesh in gear().into_iter().chain([reins(false), reins(true)]) {
            assert_eq!(mesh.p.len(), mesh.c.len());
            assert!(mesh.p.iter().flatten().all(|x| x.is_finite()));
            assert!(mesh.ix.iter().all(|i| (*i as usize) < mesh.p.len()));
            assert_eq!(mesh.ix.len() % 3, 0);
        }
    }
}
