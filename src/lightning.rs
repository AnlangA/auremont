//! Seeded cloud-to-ground discharges. Every channel has a fixed 3D path
//! for the duration of a strike, with a single soft pulse of radiance.
use crate::{sky::Sky, weather, View};
use bevy::{
    asset::RenderAssetUsages,
    pbr::NotShadowCaster,
    prelude::*,
    render::{mesh::Indices, render_resource::PrimitiveTopology, view::NoFrustumCulling},
};

pub struct LightningPlugin;

impl Plugin for LightningPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Storm>()
            .add_systems(Startup, setup)
            .add_systems(Update, discharge.after(weather::weather));
    }
}

#[derive(Resource)]
pub struct Storm {
    /// Relative illumination. Zero when the user disables flashes.
    pub flash: f32,
    pub enabled: bool,
    /// Thunder is keyed off this monotonically increasing count.
    pub event: u64,
    pub distance: f32,
    pub origin: Vec3,
    eye: Vec3,
    countdown: f32,
    age: f32,
    seed: u32,
}

const PULSE: f32 = 0.48;

impl Default for Storm {
    fn default() -> Self {
        Self {
            flash: 0.,
            enabled: true,
            event: 0,
            distance: 0.,
            origin: Vec3::ZERO,
            eye: Vec3::ZERO,
            countdown: 4.,
            age: PULSE,
            seed: 0x8e6017d9,
        }
    }
}

struct Dice(u32);

impl Dice {
    fn between(&mut self, a: f32, b: f32) -> f32 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 17;
        self.0 ^= self.0 << 5;
        a + (b - a) * ((self.0 >> 8) as f32 / 16_777_216.)
    }
}

impl Storm {
    /// Start a single stroke ahead of the observer, in Bevy world metres.
    /// This entry point is also used by the automated gallery.
    pub fn strike(&mut self, eye: Vec3, forward: Vec3) {
        let mut rng = Dice(self.seed);
        let ahead = forward.xz().try_normalize().unwrap_or(Vec2::NEG_Y);
        let sign = if self.event % 2 == 0 { 1. } else { -1. };
        let side = sign * rng.between(0.22, 0.43);
        let ray = (ahead + ahead.perp() * side).normalize();
        let radius = rng.between(158., 419.);
        // In high orbit, project the strike into the visible footprint.
        let reach = if eye.y > 130. && forward.y < -0.12 {
            let center = eye.y * forward.xz().length() / -forward.y;
            center.clamp(40., 1350.) + radius * 0.15
        } else {
            radius
        };
        let hit = eye.xz() + ray * reach;
        self.origin = Vec3::new(hit.x, -4.57, hit.y);
        self.distance = eye.distance(self.origin);
        self.eye = eye;
        self.event += 1;
        self.age = 0.;
        self.countdown = rng.between(10., 22.);
        self.seed = rng.0;
    }

    fn advance(&mut self, dt: f32) {
        self.age = (self.age + dt).min(PULSE);
        // Smooth attack and a long, uninterrupted afterglow.
        let rise = (self.age / 0.06).min(1.);
        let fade = ((PULSE - self.age) / (PULSE - 0.06)).min(1.);
        self.flash = if self.enabled {
            (rise * rise * (3. - 2. * rise)) * fade * fade
        } else {
            0.
        };
    }
}

#[derive(Default)]
struct Channel {
    positions: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
    indices: Vec<u32>,
}

impl Channel {
    /// Fractal subdivision keeps the leader crooked even at close range.
    fn trace(&mut self, rng: &mut Dice, eye: Vec3, start: Vec3, end: Vec3, power: f32, depth: u32) {
        let span = start.distance(end);
        let mut path = vec![start, end];
        let mut deviation = span * 0.11;
        while path.len() < (129 >> depth) {
            let mut points = Vec::with_capacity(2 * path.len() - 1);
            for pair in path.windows(2) {
                points.push(pair[0]);
                let offset = Vec3::new(
                    rng.between(-1., 1.),
                    rng.between(-0.39, 0.39),
                    rng.between(-1., 1.),
                );
                points.push(pair[0].midpoint(pair[1]) + offset * deviation);
            }
            points.push(end);
            path = points;
            deviation *= 0.56;
        }

        // A white filament, inner violet bloom, and a broad transparent halo.
        // Cross-sections follow the local tangent, sharing vertices at bends.
        const PROFILE: [(f32, [f32; 4]); 9] = [
            (-15., [0., 0., 0., 1.]),
            (-4., [0.042, 0.055, 0.14, 1.]),
            (-1.4, [0.3, 0.46, 1.2, 1.]),
            (-0.62, [2.7, 3.3, 6., 1.]),
            (0., [9., 11., 17., 1.]),
            (0.62, [2.7, 3.3, 6., 1.]),
            (1.4, [0.3, 0.46, 1.2, 1.]),
            (4., [0.042, 0.055, 0.14, 1.]),
            (15., [0., 0., 0., 1.]),
        ];
        let width = (eye.distance(end) * 0.00175).clamp(0.27, 1.35);
        let mut axis = Vec3::ZERO;
        let mut halo = Vec3::ZERO;
        let n = path.len() - 1;
        for (i, &p) in path.iter().enumerate() {
            let tangent = path[(i + 1).min(n)] - path[i.saturating_sub(1)];
            let mut right = tangent.cross(eye - p).normalize_or_zero();
            if right.dot(axis) < 0. {
                right = -right;
            }
            axis = right;
            // Filter the wide corona over adjacent bends to keep the soft edge
            // from folding back onto itself when the bright core kinks.
            let chord = path[(i + 5).min(n)] - path[i.saturating_sub(5)];
            let mut wide = chord.cross(eye - p).normalize_or_zero();
            if wide.dot(axis) < 0. {
                wide = -wide;
            }
            halo = halo.lerp(wide, 0.42).normalize_or_zero();
            let taper = if depth == 0 {
                1.
            } else {
                1. - i as f32 / n as f32
            };
            let r = width * power.sqrt() * (0.28 + 0.72 * taper);
            let base = self.positions.len() as u32;
            for (x, mut color) in PROFILE {
                let side = axis.lerp(halo, (x.abs() / 5.0).min(1.0));
                self.positions.push((p + side * (x * r)).to_array());
                color[3] = power * taper;
                self.colors.push(color);
            }
            if i > 0 {
                let stride = PROFILE.len() as u32;
                for j in 1..stride {
                    let b = base + j;
                    self.indices
                        .extend([b - stride - 1, b - stride, b, b, b - 1, b - stride - 1]);
                }
            }
        }
        if depth == 2 {
            return;
        }
        let count = if depth == 0 { 9 } else { 2 };
        for i in 0..count {
            // Keep the branch roots off the last few metres of each channel.
            let t = (i as f32 + rng.between(0.15, 0.96)) / count as f32;
            let root = path[(t * n as f32 * 0.85) as usize];
            let delta = Vec3::new(
                rng.between(-0.28, 0.28),
                rng.between(-0.27, -0.06),
                rng.between(-0.2, 0.2),
            ) * span;
            let strength = power * rng.between(0.16, 0.43);
            self.trace(rng, eye, root, root + delta, strength, depth + 1);
        }
    }
    fn bolt(storm: &Storm) -> Mesh {
        let mut rng = Dice(storm.seed);
        let head = storm.origin
            + Vec3::new(
                rng.between(-52., 52.),
                rng.between(214., 283.),
                rng.between(-40., 40.),
            );
        let mut stroke = Channel::default();
        stroke.trace(&mut rng, storm.eye, head, storm.origin, 1., 0);
        Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, stroke.positions)
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, stroke.colors)
        .with_inserted_indices(Indices::U32(stroke.indices))
    }
}

#[derive(Component)]
struct Bolt;

#[derive(Component)]
struct StrikeLight;

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
) {
    commands.spawn((
        Bolt,
        Name::new("Storm • forked lightning"),
        Mesh3d(meshes.add(Rectangle::new(1., 1.))),
        MeshMaterial3d(mats.add(StandardMaterial {
            unlit: true,
            cull_mode: None,
            alpha_mode: AlphaMode::Add,
            fog_enabled: false,
            ..default()
        })),
        Visibility::Hidden,
        NotShadowCaster,
        NoFrustumCulling,
    ));
    commands.spawn((
        StrikeLight,
        Name::new("Storm • local illumination"),
        PointLight {
            color: Color::srgb(0.67, 0.8, 1.),
            intensity: 0.,
            range: 198.,
            radius: 16.,
            ..default()
        },
        Visibility::Hidden,
    ));
}

fn discharge(
    time: Res<Time>,
    keys: Res<ButtonInput<KeyCode>>,
    climate: Res<weather::Climate>,
    sky: Res<Sky>,
    view: Res<View>,
    camera: Single<&Transform, With<Camera3d>>,
    mut storm: ResMut<Storm>,
    mut last: Local<u64>,
    mut bolt: Single<(&Mesh3d, &MeshMaterial3d<StandardMaterial>, &mut Visibility), With<Bolt>>,
    mut light: Single<
        (&mut PointLight, &mut Transform, &mut Visibility),
        (With<StrikeLight>, Without<Camera3d>, Without<Bolt>),
    >,
    mut meshes: ResMut<Assets<Mesh>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut ambient: ResMut<AmbientLight>,
) {
    if keys.just_pressed(KeyCode::KeyL) {
        storm.enabled = !storm.enabled;
    }
    let dt = time.delta_secs();
    if view.ready && climate.index == 4 {
        storm.countdown -= dt;
        if storm.countdown <= 0. && sky.storm > 0.4 {
            storm.strike(camera.translation, *camera.forward());
        }
    } else {
        storm.countdown = 4.;
    }
    let (mesh, mat, visible) = &mut *bolt;
    let (lamp, pose, light_visible) = &mut *light;
    if *last != storm.event {
        *last = storm.event;
        if let Some(m) = meshes.get_mut(mesh.id()) {
            *m = Channel::bolt(&storm);
        }
        pose.translation = storm.origin + Vec3::Y * 46.;
    }
    storm.advance(dt);
    if storm.flash <= 0. {
        if **visible != Visibility::Hidden {
            **visible = Visibility::Hidden;
            **light_visible = Visibility::Hidden;
            lamp.intensity = 0.;
        }
        return;
    }
    **visible = Visibility::Inherited;
    **light_visible = Visibility::Inherited;
    if let Some(m) = mats.get_mut(mat.id()) {
        m.base_color = Color::linear_rgba(1., 1., 1., storm.flash);
    }
    lamp.intensity = 245_000_000. * storm.flash;
    // weather() restores base ambient each frame.
    ambient.brightness += 2460. * storm.flash;
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn one_gentle_pulse_per_event_and_accessibility_switch() {
        let mut s = Storm::default();
        s.strike(Vec3::Y * 2., Vec3::NEG_Z);
        assert!((150.0..430.).contains(&s.distance));
        assert_eq!(s.event, 1);
        let mut was_falling = false;
        for _ in 0..60 {
            let prev = s.flash;
            s.advance(0.01);
            if s.flash < prev {
                was_falling = true;
            }
            if was_falling {
                assert!(s.flash <= prev);
            }
        }
        assert_eq!(s.flash, 0.);
        s.enabled = false;
        s.strike(Vec3::Y * 2., Vec3::NEG_Z);
        s.advance(0.06);
        assert_eq!(s.flash, 0.);
        assert_eq!(s.event, 2);
    }
}
