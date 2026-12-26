//! Foot and hoof contacts shed short-lived trails of dust, pebbles, rain spray,
//! or snow powder. All particles remain anchored in world space as you move on.
use crate::{motion::Action, weather::Climate, View};
use bevy::{
    asset::RenderAssetUsages,
    pbr::NotShadowCaster,
    prelude::*,
    render::{mesh::Indices, render_resource::PrimitiveTopology, view::NoFrustumCulling},
};

pub struct TrailPlugin;
impl Plugin for TrailPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup)
            .add_systems(PostUpdate, update);
    }
}

#[derive(Component)]
struct BootDust;

#[derive(Clone, Copy)]
enum SurfaceMood {
    Dry,
    Wet,
    Snow,
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    // One transparent draw, with per-vertex fade, for all scattered grit, spray, and powder.
    let mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::default(),
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0.; 3]; 3])
    .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, vec![[0.; 4]; 3])
    .with_inserted_indices(Indices::U32(vec![0, 1, 2]));
    commands.spawn((
        BootDust,
        Mesh3d(meshes.add(mesh)),
        MeshMaterial3d(materials.add(StandardMaterial {
            alpha_mode: AlphaMode::Blend,
            unlit: true,
            cull_mode: None,
            ..default()
        })),
        Visibility::Hidden,
        NotShadowCaster,
        NoFrustumCulling,
    ));
}

struct Grain {
    start: Vec3,
    velocity: Vec3,
    age: f32,
    life: f32,
    radius: f32,
    brightness: f32,
    grit: bool,
    mood: SurfaceMood,
}

#[derive(Default)]
struct Trail {
    last: Option<Vec3>,
    airborne: bool,
    rolling: bool,
    roll_travel: f32,
    running: bool,
    beat: i32,
    seed: u32,
    grains: Vec<Grain>,
}

impl Trail {
    fn sample(&mut self) -> f32 {
        self.seed = self.seed.wrapping_mul(1664525).wrapping_add(1013904223);
        (self.seed >> 8) as f32 / 16_777_216.
    }

    fn burst(&mut self, p: Vec3, forward: Vec3, side: Vec3, impact: f32, mood: SurfaceMood) {
        let n = (10. * impact).ceil() as usize;
        for i in 0..n {
            let grit = i > n / 3;
            let spread = self.sample() * 2. - 1.;
            let back = self.sample();
            let skew = side * spread - forward * (0.28 + back * 0.9);
            let lift = self.sample();
            let size = self.sample();
            let velocity = match (mood, grit) {
                (SurfaceMood::Wet, true) => skew * 1.15 + Vec3::Y * (0.85 + lift * 1.45),
                (_, true) => skew * 0.95 + Vec3::Y * (0.58 + lift * 1.25),
                (SurfaceMood::Snow, false) => skew * 0.45 + Vec3::Y * (0.22 + lift * 0.36),
                _ => skew * 0.38 + Vec3::Y * (0.14 + lift * 0.28),
            };
            let brightness = 0.55 + self.sample() * 0.45;
            self.grains.push(Grain {
                start: p + skew * 0.08 + Vec3::Y * 0.04,
                velocity,
                age: 0.,
                life: if grit {
                    0.18 + 0.18 * lift
                } else {
                    0.38 + 0.36 * lift
                },
                radius: if grit {
                    0.006 + 0.010 * size
                } else {
                    (0.082 + 0.095 * size) * impact.sqrt().min(1.45)
                },
                brightness,
                grit,
                mood,
            });
        }
    }

    fn contacts(&mut self, view: &View, p: Vec3, distance: f32, mood: SurfaceMood) {
        let motion = &view.motion;
        let (s, c) = motion.facing.sin_cos();
        let forward = Vec3::new(s, 0., -c);
        let right = Vec3::new(c, 0., s);
        let roll = motion.action == Action::Roll;
        let run = motion.action == Action::Run;
        let air = matches!(motion.action, Action::Jump | Action::Fall);

        if view.mounted {
            let beat = ((motion.phase * 4.).floor() as i32).rem_euclid(4);
            if self.airborne && matches!(motion.action, Action::Idle | Action::Walk | Action::Run) {
                for z in [-0.68, 0.58] {
                    for x in [-0.22, 0.22] {
                        self.burst(p + forward * z + right * x, forward, right, 1.55, mood);
                    }
                }
            } else if run && distance > 0.002 && (!self.running || self.beat != beat) {
                let fore = beat < 2;
                let side = if beat % 2 == 0 { -0.23 } else { 0.23 };
                let z = if fore { 0.52 } else { -0.66 };
                self.burst(p + forward * z + right * side, forward, right, 1.35, mood);
            }
            self.airborne = air;
            self.running = run;
            self.rolling = false;
            self.beat = beat;
            return;
        }

        // Gait plants the left heel at 0, right at 0.5. The plume starts
        // when the sole pushes back into the surface just before toe-off.
        let beat = if (motion.phase - 0.263).rem_euclid(1.) < 0.5 {
            -1
        } else {
            1
        };
        if self.airborne
            && matches!(
                motion.action,
                Action::Idle | Action::Walk | Action::Run | Action::Roll
            )
        {
            for foot in [-0.15, 0.15] {
                self.burst(p + right * foot, forward, right, 1.2, mood);
            }
        } else if run && distance > 0.001 && (!self.running || self.beat != beat) {
            self.burst(
                p - forward * 0.245 + right * (0.12 * beat as f32),
                forward,
                right,
                1.,
                mood,
            );
        } else if roll {
            self.roll_travel += distance;
            if !self.rolling || self.roll_travel >= 0.55 {
                self.roll_travel = 0.;
                self.burst(p - forward * 0.24, forward, right, 0.72, mood);
            }
        }
        self.airborne = air;
        self.running = run;
        self.rolling = roll;
        self.beat = beat;
    }
}

fn update(
    time: Res<Time>,
    view: Res<View>,
    climate: Res<Climate>,
    camera: Single<&Transform, With<Camera3d>>,
    mut fx: Single<(&Mesh3d, &mut Visibility), With<BootDust>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut trail: Local<Trail>,
) {
    let p = Vec3::new(view.pos.x, view.motion.feet, -view.pos.y);
    let mood = if climate.snow() > 0.35 {
        SurfaceMood::Snow
    } else if climate.rain() > 0.2 {
        SurfaceMood::Wet
    } else {
        SurfaceMood::Dry
    };
    let distance = trail.last.map_or(0., |last| p.distance(last));
    if !view.third || view.aerial || distance > 3. || view.motion.action == Action::Swim {
        if trail.last.is_some() {
            *trail = Trail::default();
        }
        *fx.1 = Visibility::Hidden;
        return;
    }

    let dt = time.delta_secs();
    trail.grains.retain_mut(|g| {
        g.age += dt;
        g.age < g.life
    });
    trail.contacts(&view, p, distance, mood);
    trail.last = Some(p);
    if trail.grains.is_empty() {
        *fx.1 = Visibility::Hidden;
        return;
    }
    let Some(mesh) = meshes.get_mut(fx.0.id()) else {
        return;
    };
    let n = trail.grains.len();
    let mut positions = Vec::with_capacity(n * 9);
    let mut colors = Vec::with_capacity(n * 9);
    let mut indices = Vec::with_capacity(n * 24);
    for g in &trail.grains {
        let t = g.age;
        let f = t / g.life;
        let mut center = g.start + g.velocity * t;
        if g.grit {
            center.y -= 4.905 * t * t;
            if center.y < g.start.y - 0.035 {
                continue;
            }
        }
        let alpha = if g.grit {
            0.86 * (1. - f * f)
        } else {
            0.34 * (1. - f).powi(2) * (t * 25.).min(1.)
        };
        let r = g.radius * if g.grit { 1. } else { 0.44 + 1.85 * f };
        let w = *camera.right() * r;
        let h = *camera.up() * (r * if g.grit { 0.9 } else { 0.62 });
        let k = g.brightness;
        let rgb = match g.mood {
            SurfaceMood::Dry => [0.60 * k, 0.45 * k, 0.29 * k],
            SurfaceMood::Wet => [0.76 * k, 0.89 * k, 0.98 * k],
            SurfaceMood::Snow => [0.95 * k, 0.98 * k, 1.05 * k],
        };
        let b = positions.len() as u32;
        positions.push(center.to_array());
        colors.push([rgb[0], rgb[1], rgb[2], alpha]);
        for i in 0..8 {
            let (s, c) = (std::f32::consts::FRAC_PI_4 * i as f32).sin_cos();
            positions.push((center + w * c + h * s).to_array());
            colors.push([rgb[0], rgb[1], rgb[2], 0.]);
            indices.extend([b, b + 1 + i, b + 1 + (i + 1) % 8]);
        }
    }
    if indices.is_empty() {
        *fx.1 = Visibility::Hidden;
        return;
    }
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
    mesh.insert_indices(Indices::U32(indices));
    *fx.1 = Visibility::Inherited;
}
