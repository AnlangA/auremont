//! Surface foam, trailing ripples and spray in one translucent draw call.
//! Rings stay at their point of emission as the swimmer moves away.
use crate::{boat, motion::Action, View};
use bevy::{
    asset::RenderAssetUsages,
    pbr::NotShadowCaster,
    prelude::*,
    render::{mesh::Indices, render_resource::PrimitiveTopology, view::NoFrustumCulling},
};
use std::f32::consts::TAU;

const LAKE: f32 = -4.47;

pub struct SplashPlugin;

impl Plugin for SplashPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Wake>()
            .add_systems(Startup, setup)
            .add_systems(PostUpdate, update);
    }
}

#[derive(Component)]
struct SurfaceFx;

#[derive(Resource, Default)]
struct Wake {
    last: Option<Vec2>,
    travel: f32,
    rest: f32,
    seed: u32,
    rings: Vec<Ring>,
    drops: Vec<Drop>,
    skiffs: [SkiffTrail; boat::COUNT],
}

#[derive(Clone, Copy, Default)]
struct SkiffTrail {
    last: Option<Vec2>,
    submerged: bool,
}

struct Ring {
    origin: Vec2,
    dir: Vec2,
    t: f32,
    life: f32,
    rate: f32,
    strength: f32,
    phase: f32,
}

struct Drop {
    origin: Vec3,
    velocity: Vec3,
    t: f32,
    radius: f32,
}

#[derive(Default)]
struct Batch {
    vertices: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
    triangles: Vec<u32>,
}

fn world(p: Vec2) -> Vec3 {
    Vec3::new(p.x, LAKE, -p.y)
}

impl Batch {
    fn point(&mut self, p: Vec3, alpha: f32) {
        self.vertices.push(p.to_array());
        self.colors.push([0.81, 1.13, 1.25, alpha]);
    }

    fn draw_ring(&mut self, ring: &Ring) {
        let f = ring.t / ring.life;
        let strength = ring.strength * (1. - f).powi(2) * (ring.t * 18.).min(1.);
        if strength < 0.003 || f < 0. {
            return;
        }
        let radius = 0.12 + ring.t * ring.rate * (1. - 0.25 * f);
        let width = (0.046 + 0.052 * f) * (ring.strength + 0.25);
        let start = self.vertices.len() as u32;
        const SEGMENTS: u32 = 60;
        for i in 0..=SEGMENTS {
            let a = i as f32 * TAU / SEGMENTS as f32;
            let n = Vec2::from_angle(a);
            // Cut the front of the moving ring, leaving two foam arcs.
            let forward = n.dot(ring.dir);
            let near_bow = 1. - 0.84 * forward.max(0.);
            let side = 1. - 0.62 * forward.abs();
            let uneven =
                (7. * a + ring.phase + 2.1 * ring.t).sin() + 0.63 * (17. * a - ring.phase).cos();
            let crest = radius + 0.013 * uneven;
            let alpha = strength * near_bow * side * (0.74 + 0.16 * uneven);
            let center = world(ring.origin + n * crest);
            let across = Vec3::new(n.x, 0., -n.y) * width;
            self.point(center - across, 0.);
            self.point(center + Vec3::Y * (0.034 * strength), alpha);
            self.point(center + across * 0.69, 0.);
            if i > 0 {
                let b = start + 3 * (i - 1);
                for k in [b, b + 1] {
                    self.triangles
                        .extend([k, k + 1, k + 3, k + 1, k + 4, k + 3]);
                }
            }
        }
    }

    fn draw_drop(&mut self, drop: &Drop, camera: &Transform) {
        let t = drop.t;
        let p = drop.origin + drop.velocity * t - Vec3::Y * (4.905 * t * t);
        if p.y <= LAKE {
            return;
        }
        let d = camera.translation.distance(p);
        if d < 0.22 {
            return;
        }
        let alpha = ((p.y - LAKE) * 18.).min(0.62);
        let v = drop.velocity - Vec3::Y * (9.81 * t);
        let r = 0.57 * drop.radius * (d / 1.45).min(1.);
        let u = *camera.right() * r;
        let h = *camera.up() * r + v * 0.005;
        // Centre fan with a transparent rim gives a rounded, soft droplet.
        let b = self.vertices.len() as u32;
        self.point(p, alpha);
        for i in 0..6 {
            let (s, c) = (TAU * i as f32 / 6.).sin_cos();
            self.point(p + h * s + u * c, 0.);
            self.triangles.extend([b, b + 1 + i, b + 1 + (i + 1) % 6]);
        }
    }
}

impl Wake {
    fn row(&mut self, fleet: &boat::Fleet) {
        for (id, skiff) in fleet.skiffs.iter().enumerate() {
            if fleet.active != Some(id) && !skiff.remote {
                self.skiffs[id] = SkiffTrail::default();
                continue;
            }
            let last = self.skiffs[id].last.unwrap_or(skiff.pos);
            let travel = skiff.pos - last;
            let dir = Vec2::new(skiff.facing.sin(), skiff.facing.cos());
            let side = dir.perp();
            // Leave the stern wash in world space as the boat travels away.
            if travel.length_squared() >= 0.52 * 0.52 {
                let course = dir * travel.dot(dir).signum();
                for s in [-1., 1.] {
                    self.ring(
                        skiff.pos - course * 1.78 + side * s * 0.58,
                        course,
                        0.,
                        2.1,
                        1.32,
                        0.71,
                    );
                }
                self.skiffs[id].last = Some(skiff.pos);
            } else if self.skiffs[id].last.is_none() {
                self.skiffs[id].last = Some(skiff.pos);
            }
            let down = skiff.blade_tip(1.).y < LAKE;
            if self.skiffs[id].submerged != down {
                for s in [-1., 1.] {
                    let tip = skiff.blade_tip(s);
                    let splash = Vec2::new(tip.x, -tip.z);
                    self.ring(splash, dir, 0., 1.51, 0.83, 0.77);
                    self.spray(splash, dir, if down { 11 } else { 6 }, 0.39);
                }
                self.skiffs[id].submerged = down;
            }
        }
    }

    fn random(&mut self) -> f32 {
        self.seed = self.seed.wrapping_mul(1664525).wrapping_add(1013904223);
        (self.seed >> 8) as f32 / 16_777_216.
    }

    fn ring(&mut self, origin: Vec2, dir: Vec2, delay: f32, life: f32, rate: f32, strength: f32) {
        let phase = self.random() * TAU;
        self.rings.push(Ring {
            origin,
            dir,
            t: -delay,
            life,
            rate,
            strength,
            phase,
        });
    }

    fn spray(&mut self, origin: Vec2, dir: Vec2, count: usize, impulse: f32) {
        for _ in 0..count {
            let normal = Vec2::from_angle(self.random() * TAU);
            let horizontal = normal * (0.46 + self.random() * 1.84) - dir * 0.68;
            let up = (1.2 + self.random() * 3.5) * impulse;
            let radius = 0.013 + 0.034 * self.random();
            let point = origin + normal * (0.13 + self.random() * 0.18);
            self.drops.push(Drop {
                origin: world(point) + Vec3::Y * 0.015,
                velocity: Vec3::new(horizontal.x, up, -horizontal.y),
                t: 0.,
                radius,
            });
        }
    }

    fn advance(&mut self, dt: f32, swimmer: Option<Vec2>, speed: f32) {
        for r in &mut self.rings {
            r.t += dt;
        }
        self.rings.retain(|r| r.t < r.life);
        for d in &mut self.drops {
            d.t += dt;
        }
        self.drops.retain(|d| d.t < d.velocity.y / 4.905 + 0.02);
        if let Some(p) = swimmer {
            if let Some(old) = self.last.filter(|q| q.distance(p) < 3.) {
                let travel = p - old;
                self.travel += travel.length();
                self.rest += dt;
                if self.travel >= 0.31 && speed > 0.12 {
                    let dir = travel.normalize_or_zero();
                    let side = dir.perp() * if self.seed & 1 == 0 { 0.23 } else { -0.23 };
                    self.ring(p - dir * 0.06, dir, 0., 1.78, 1.10, 0.69);
                    self.spray(p + side, dir, 9, 0.36);
                    self.travel %= 0.31;
                    self.rest = 0.;
                } else if self.rest >= 0.78 {
                    self.ring(p, Vec2::ZERO, 0., 1.85, 0.72, 0.42);
                    self.rest = 0.;
                }
            } else {
                self.travel = 0.;
                self.rest = 0.;
                self.ring(p, Vec2::ZERO, 0., 2.3, 2.18, 0.94);
                self.ring(p, Vec2::ZERO, 0.15, 2.15, 1.76, 0.76);
                self.ring(p, Vec2::ZERO, 0.38, 1.77, 1.23, 0.48);
                self.spray(p, Vec2::ZERO, 145, 1.);
            }
        }
        self.last = swimmer;
    }
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::default(),
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0., 0., 0.]; 3])
    .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, vec![[0., 0., 0., 0.]; 3])
    .with_inserted_indices(Indices::U32(vec![0, 1, 2]));
    commands.spawn((
        Name::new("Surface wake"),
        SurfaceFx,
        Mesh3d(meshes.add(mesh)),
        MeshMaterial3d(materials.add(StandardMaterial {
            unlit: true,
            alpha_mode: AlphaMode::Blend,
            cull_mode: None,
            fog_enabled: false,
            ..default()
        })),
        Visibility::Hidden,
        NotShadowCaster,
        NoFrustumCulling,
    ));
}

fn update(
    time: Res<Time>,
    view: Res<View>,
    cam: Single<&Transform, With<Camera3d>>,
    mut wake: ResMut<Wake>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut effect: Single<(&Mesh3d, &mut Visibility), With<SurfaceFx>>,
) {
    let swimming = view.motion.action == Action::Swim;
    wake.advance(
        time.delta_secs(),
        swimming.then_some(view.pos),
        view.motion.speed,
    );
    wake.row(&view.boats);
    if view.aerial || (wake.rings.is_empty() && wake.drops.is_empty()) {
        *effect.1 = Visibility::Hidden;
        return;
    }
    let mut batch = Batch::default();
    for r in &wake.rings {
        batch.draw_ring(r);
    }
    for drop in &wake.drops {
        batch.draw_drop(drop, &cam);
    }
    if batch.vertices.is_empty() {
        *effect.1 = Visibility::Hidden;
        return;
    }
    if let Some(mesh) = meshes.get_mut(effect.0.id()) {
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, batch.vertices);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, batch.colors);
        mesh.insert_indices(Indices::U32(batch.triangles));
        *effect.1 = Visibility::Inherited;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn wake_is_world_anchored_and_dissipates() {
        let mut w = Wake::default();
        let start = Vec2::new(68., -59.);
        w.advance(0.016, Some(start), 0.);
        assert_eq!(w.rings.len(), 3);
        assert_eq!(w.drops.len(), 145);
        w.advance(0.12, Some(start + Vec2::X * 0.5), 4.);
        assert_eq!(w.rings[0].origin, start);
        assert_eq!(w.rings.len(), 4);
        let mut b = Batch::default();
        for r in &w.rings {
            b.draw_ring(r);
        }
        for d in &w.drops {
            b.draw_drop(d, &Transform::default());
        }
        assert_eq!(b.vertices.len(), b.colors.len());
        assert!(b.vertices.iter().flatten().all(|v| v.is_finite()));
        assert!(b.triangles.iter().all(|i| (*i as usize) < b.vertices.len()));
        for i in 0..1800 {
            w.advance(1. / 60., Some(start + Vec2::X * (0.5 + i as f32 / 15.)), 4.);
            assert!(w.rings.len() < 30 && w.drops.len() < 250);
        }
        w.advance(3., None, 0.);
        assert!(w.rings.is_empty() && w.drops.is_empty());
    }
}
