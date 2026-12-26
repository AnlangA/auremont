//! Warm, finite-range illumination for the emissive glass and flames.
//! The model batches many fixtures into each glTF primitive. Discover them
//! once, then reuse the same lights as the camera crosses the city.
use crate::sky::{Daylight, Sky};
use bevy::{gltf::GltfMaterialName, prelude::*, transform::TransformSystem};

const COUNT: usize = 24;
const DISTANCE: f32 = 42.;

pub struct LanternPlugin;

impl Plugin for LanternPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Fixtures>()
            .add_systems(Startup, make_pool)
            .add_systems(
                PostUpdate,
                discover.after(TransformSystem::TransformPropagate),
            )
            .add_systems(
                PostUpdate,
                illuminate.before(TransformSystem::TransformPropagate),
            );
    }
}

pub struct Fixture {
    pub center: Vec3,
    pub size: f32,
}

#[derive(Resource, Default)]
pub struct Fixtures(pub Vec<Fixture>);

#[derive(Component)]
struct GlowLight;

fn make_pool(mut commands: Commands) {
    for _ in 0..COUNT {
        commands.spawn((
            GlowLight,
            PointLight {
                color: Color::srgb(1., 0.643, 0.323),
                intensity: 0.,
                radius: 0.12,
                range: 3.,
                shadows_enabled: false,
                ..default()
            },
            Visibility::Hidden,
        ));
    }
}

fn discover(
    added: Query<(&Mesh3d, &GltfMaterialName, &GlobalTransform), Added<GltfMaterialName>>,
    meshes: Res<Assets<Mesh>>,
    mut fixtures: ResMut<Fixtures>,
) {
    let before = fixtures.0.len();
    for (id, name, transform) in &added {
        if name.0 != "glow" {
            continue;
        }
        let Some(mesh) = meshes.get(id.id()) else {
            continue;
        };
        let Ok(triangles) = mesh.triangles() else {
            continue;
        };
        // Merge neighbouring flamelets in a hearth or candelabrum. This also
        // joins disconnected triangles where sharp normals split the vertices.
        let mut bounds = Vec::<(Vec3, Vec3)>::new();
        for triangle in triangles {
            let [a, b, c] = triangle.vertices.map(|p| transform.transform_point(p));
            let low = a.min(b).min(c);
            let high = a.max(b).max(c);
            if (high - low).max_element() > 1. {
                continue;
            }
            let center = (low + high) * 0.5;
            if let Some((min, max)) = bounds
                .iter_mut()
                .find(|(x, y)| center.distance_squared((*x + *y) * 0.5) < 0.65 * 0.65)
            {
                *min = min.min(low);
                *max = max.max(high);
            } else {
                bounds.push((low, high));
            }
        }
        for (min, max) in bounds {
            let ext = max - min;
            // Skip flat luminous glass panes and large decorative windows.
            if ext.min_element() < 0.028 || ext.max_element() > 1.25 || ext.y < 0.06 {
                continue;
            }
            let center = (max + min) * 0.5;
            let size = ((ext.y - 0.12) / 0.24).clamp(0., 1.);
            fixtures.0.push(Fixture { center, size });
        }
    }
    if fixtures.0.len() != before {
        info!(
            "Mapped {} local flame and lantern positions",
            fixtures.0.len()
        );
    }
}

fn illuminate(
    camera: Single<&Transform, With<Camera3d>>,
    fixtures: Res<Fixtures>,
    sky: Res<Sky>,
    daylight: Res<Daylight>,
    time: Res<Time>,
    mut pool: Query<
        (&mut PointLight, &mut Transform, &mut Visibility),
        (With<GlowLight>, Without<Camera3d>),
    >,
    mut nearby: Local<Vec<(f32, usize)>>,
    mut cached_slots: Local<Vec<(usize, f32)>>,
    mut last_cam: Local<Option<(Vec3, Vec3, usize)>>,
) {
    let cam_pos = camera.translation;
    let forward = *camera.forward();
    let need_rescan = match *last_cam {
        Some((prev_pos, prev_fwd, prev_len)) => {
            prev_len != fixtures.0.len()
                || prev_pos.distance_squared(cam_pos) >= 1.0
                || prev_fwd.dot(forward) < 0.985
        }
        None => true,
    };

    if need_rescan {
        *last_cam = Some((cam_pos, forward, fixtures.0.len()));
        nearby.clear();
        for (i, fixture) in fixtures.0.iter().enumerate() {
            let v = fixture.center - cam_pos;
            let distance = v.length_squared();
            if distance < DISTANCE * DISTANCE {
                // Give lamps ahead priority, without switching off nearby light
                // sources just because the player turned away from the fixture.
                let depth = v.dot(forward);
                let cost = distance + (-depth - 2.).max(0.).powi(2) * 3.;
                nearby.push((cost, i));
            }
        }
        nearby.sort_unstable_by(|a, b| a.0.total_cmp(&b.0));
        // As the pool fills up, fade at the distance of the first unlit lamp.
        // Adjacent candidates can trade rank without visible popping.
        let limit = nearby
            .get(COUNT)
            .map_or(DISTANCE * DISTANCE, |x| x.0.min(DISTANCE * DISTANCE))
            .max(1.);
        cached_slots.clear();
        for &(cost, index) in nearby.iter().take(COUNT) {
            let x = ((1. - cost / limit) * 2.1).clamp(0., 1.);
            let fade = x * x * (3. - 2. * x);
            cached_slots.push((index, fade));
        }
    }

    let t = time.elapsed_secs();
    let night_boost = 1. + 1.15 * daylight.twilight() + 2.35 * daylight.night();
    let range_boost = 1. + 0.45 * daylight.twilight() + 0.85 * daylight.night();
    for (slot, (mut light, mut transform, mut visibility)) in pool.iter_mut().enumerate() {
        let Some(&(index, fade)) = cached_slots.get(slot) else {
            if *visibility != Visibility::Hidden {
                *visibility = Visibility::Hidden;
            }
            continue;
        };
        let source = &fixtures.0[index];
        let pos = source.center;
        if transform.translation != pos {
            transform.translation = pos;
        }
        if *visibility != Visibility::Inherited {
            *visibility = Visibility::Inherited;
        }
        let phase = pos.dot(Vec3::new(3.45, 1.38, 2.47));
        let flicker = 1. + 0.028 * (t * 7.3 + phase).sin() + 0.016 * (t * 13.1 - phase).sin();
        light.range = (1.8 + source.size * 2.4) * range_boost;
        light.intensity = (5200. + source.size * 24_000.)
            * (1. + 0.35 * sky.storm)
            * night_boost
            * flicker
            * fade;
    }
}
