//! Local weather simulation. Distances stay in metres, including the rain volume.
use crate::{
    sky::{Daylight, Sky},
    Layout, View,
};
use bevy::{
    asset::RenderAssetUsages,
    gltf::GltfMaterialName,
    pbr::NotShadowCaster,
    prelude::*,
    render::{
        camera::Exposure,
        mesh::Indices,
        render_resource::{Extent3d, PrimitiveTopology, TextureDimension, TextureFormat},
        view::NoFrustumCulling,
    },
};
use std::collections::HashMap;

const MODES: usize = 5;
const SEASON_SECONDS: f32 = 90.;

#[derive(Resource)]
pub struct Climate {
    pub index: usize,
    pub auto: bool,
    timer: f32,
    // Blend the actual weather instead of restarting a pairwise dissolve
    // when the player selects a third preset during a transition.
    weights: [f32; MODES],
    wind: f32,
    current: Vec2,
    drift: Vec2,
    descent: f32,
}

impl Default for Climate {
    fn default() -> Self {
        Self {
            index: 0,
            auto: true,
            timer: 0.,
            weights: [1., 0., 0., 0., 0.],
            wind: 0.16,
            current: Vec2::ZERO,
            drift: Vec2::ZERO,
            descent: 0.,
        }
    }
}

impl Climate {
    pub fn set(&mut self, n: usize, instant: bool) {
        self.index = n % MODES;
        self.timer = 0.;
        if instant {
            self.weights = [0.; MODES];
            self.weights[self.index] = 1.;
            self.wind = self.mean_wind();
        }
    }
    pub fn title(&self, cn: bool) -> &'static str {
        if cn {
            ["晴日", "阵雨", "飘雪", "山雾", "雷暴"][self.index]
        } else {
            ["Sunlight", "Rain", "Snow", "Mist", "Thunderstorm"][self.index]
        }
    }

    fn mix(&self, values: [f32; MODES]) -> f32 {
        self.weights
            .into_iter()
            .zip(values)
            .map(|(w, v)| w * v)
            .sum()
    }
    pub fn rain(&self) -> f32 {
        self.weights[1] * 0.66 + self.weights[4]
    }
    pub fn snow(&self) -> f32 {
        self.weights[2]
    }
    pub fn thunder(&self) -> f32 {
        self.weights[4]
    }
    pub fn wind(&self) -> f32 {
        self.wind
    }
    fn mean_wind(&self) -> f32 {
        self.mix([0.16, 0.44, 0.27, 0.092, 0.83])
    }

    fn advance(&mut self, dt: f32, t: f32) {
        self.timer += dt;
        // Let the player see a complete sky cycle before the first storm.
        let duration = if self.index == 0 {
            crate::sky::DAY_SECONDS
        } else {
            SEASON_SECONDS
        };
        if self.auto && self.timer >= duration {
            self.set(self.index + 1, false);
        }
        let rate = if self.auto { 0.48 } else { 2.2 };
        let decay = (-dt * rate).exp();
        for (i, w) in self.weights.iter_mut().enumerate() {
            let target = f32::from(i == self.index);
            *w = target + (*w - target) * decay;
        }
        if self.weights[self.index] > 0.9995 {
            self.weights = [0.; MODES];
            self.weights[self.index] = 1.;
        }
        // Integrate rather than multiplying wind by the simulation clock.
        // Retargeting a storm then changes velocity without teleporting drops.
        let gust = (t * 0.79).sin() * 0.142
            + (1.57 * t + 1.9).sin() * 0.086
            + (t * 0.24 + 0.24).sin() * 0.11;
        self.wind = (self.mean_wind() * (1. + gust)).clamp(0., 1.);
        let direction = Vec2::from_angle(0.19 + 0.44 * (t * 0.18).sin() + 0.12 * (t * 0.59).sin());
        self.current = direction * (self.wind * 7.8);
        self.drift += self.current * dt;
        self.descent += dt * (1. + self.thunder() * 0.21);
    }
}

#[derive(Component)]
pub struct Precipitation(bool);

// An analytically softened disc, stretched by velocity to draw a streak.
// Vertex alpha controls perspective fading separately from the droplet edge.
fn particle_image() -> Image {
    const RES: u32 = 32;
    let mut rgba = Vec::with_capacity((RES * RES * 4) as usize);
    for j in 0..RES {
        for i in 0..RES {
            let texel = Vec2::new(i as f32 + 0.5, j as f32 + 0.5) / (RES as f32) * 2. - Vec2::ONE;
            let f = (1. - texel.length_squared()).max(0.);
            let alpha = f * f * (3. - 2. * f);
            rgba.extend([255, 255, 255, (alpha * 255.).round() as u8]);
        }
    }
    Image::new(
        Extent3d {
            width: RES,
            height: RES,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        rgba,
        TextureFormat::Rgba8UnormSrgb,
        RenderAssetUsages::default(),
    )
}

pub fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
) {
    let sprite = images.add(particle_image());
    for snow in [false, true] {
        let mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0., 0., 0.]; 4])
        .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, vec![[0., 0.]; 4])
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, vec![[1., 1., 1., 0.]; 4])
        .with_inserted_indices(Indices::U32(vec![0, 1, 2, 0, 2, 3]));
        commands.spawn((
            Precipitation(snow),
            Mesh3d(meshes.add(mesh)),
            MeshMaterial3d(materials.add(StandardMaterial {
                base_color_texture: Some(sprite.clone()),
                base_color: if snow {
                    Color::srgba(0.96, 0.98, 1., 0.96)
                } else {
                    Color::srgba(0.69, 0.83, 1., 0.52)
                },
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
}

#[allow(clippy::too_many_arguments)]
pub fn weather(
    time: Res<Time>,
    keys: Res<ButtonInput<KeyCode>>,
    view: Res<View>,
    atlas: Res<crate::atlas::Atlas>,
    mut climate: ResMut<Climate>,
    mut daylight: ResMut<Daylight>,
    mut sky: ResMut<Sky>,
    mut ambient: ResMut<AmbientLight>,
    mut sun: Single<(&mut DirectionalLight, &mut Transform), Without<Camera3d>>,
    mut cam: Single<(&mut DistanceFog, &mut EnvironmentMapLight, &mut Exposure), With<Camera3d>>,
    layout: Res<Layout>,
    mut indoors: Local<f32>,
) {
    let dt = time.delta_secs();
    if !atlas.open {
        if keys.just_pressed(KeyCode::KeyB) {
            climate.set(4, false);
            climate.auto = false;
        } else if keys.just_pressed(KeyCode::KeyF) {
            let n = climate.index + 1;
            climate.set(n, false);
            climate.auto = false;
        }
        if keys.just_pressed(KeyCode::KeyT) {
            climate.auto = !climate.auto;
            climate.timer = 0.;
        }
        if keys.just_pressed(KeyCode::F5) {
            daylight.set_preset(crate::sky::SUNRISE, false);
        } else if keys.just_pressed(KeyCode::F6) {
            daylight.set_preset(crate::sky::SUNSET, false);
        } else if keys.just_pressed(KeyCode::F7) {
            daylight.set_preset(crate::sky::AFTERGLOW, false);
        } else if keys.just_pressed(KeyCode::F8) {
            daylight.set_preset(crate::sky::MIDNIGHT, false);
        } else if keys.just_pressed(KeyCode::KeyO) {
            daylight.next_preset();
        }
        if keys.just_pressed(KeyCode::KeyP) {
            daylight.toggle_cycle();
        }
    }
    if view.ready {
        climate.advance(dt, time.elapsed_secs());
        daylight.advance(dt);
    }

    let mix = |values| climate.mix(values);
    let night = daylight.night();
    let twilight = daylight.twilight();
    let dawn = daylight.dawn();
    let midnight = daylight.midnight();
    sky.clouds = mix([0.22, 0.87, 0.90, 0.70, 1.]);
    sky.storm = mix([0., 0.74, 0.40, 0.20, 1.]);
    sky.snow = climate.snow();

    let (sun_light, sun_tr) = &mut *sun;
    let light_dir = daylight.light_dir();
    **sun_tr = Transform::from_translation(light_dir * 110.).looking_at(Vec3::ZERO, Vec3::Y);

    let day_lux = mix([46500., 4650., 8200., 12200., 1250.]);
    // Fade the direct light out at the horizon before the shadow source
    // changes to the moon. Diffuse sky and lantern light remain continuous.
    let height = daylight.sun_dir().y;
    let sun_visibility = ((height - 0.04) / 0.18).clamp(0., 1.);
    let moon_visibility = ((0.04 - height) / 0.20).clamp(0., 1.);
    let sunlight = day_lux * (1. - twilight * (0.40 - 0.15 * dawn));
    let night_lux = mix([2100., 680., 1150., 980., 420.]) * (1. - 0.32 * midnight);
    sun_light.illuminance = sunlight * sun_visibility + night_lux * moon_visibility * night;

    let day_rgb = Vec3::new(
        1.,
        mix([0.9, 0.965, 0.96, 0.94, 0.93]),
        mix([0.75, 1., 1., 0.88, 1.]),
    );
    let low_sun = Vec3::new(1., 0.55, 0.30).lerp(Vec3::new(1., 0.79, 0.54), dawn);
    let sun_rgb = if height < 0.04 {
        Vec3::new(0.72, 0.83, 1.)
    } else {
        day_rgb.lerp(low_sun, twilight * (1. - climate.rain() * 0.48))
    };
    sun_light.color = Color::srgb(sun_rgb.x, sun_rgb.y, sun_rgb.z);

    let shadow_tint = Vec3::new(0.87, 0.74, 0.88).lerp(Vec3::new(0.68, 0.85, 1.), dawn);
    let amb_rgb = Vec3::new(0.78, 0.88, 1.)
        .lerp(shadow_tint, twilight * 0.90)
        .lerp(Vec3::new(0.52, 0.64, 0.82), night);
    ambient.color = Color::srgb(amb_rgb.x, amb_rgb.y, amb_rgb.z);

    let covered = !view.aerial && layout.covered(view.pos, view.motion.feet + 1.65);
    *indoors += (f32::from(covered) - *indoors) * (1. - (-dt * 4.).exp());

    let day_amb = mix([1050., 1320., 1580., 1380., 690.]);
    ambient.brightness = day_amb * (1. - twilight * (0.32 - 0.19 * dawn)) * (1. - night * 0.78)
        + (210. - midnight * 90.) * night;

    let (fog, probe, exposure) = &mut *cam;
    let day_probe = mix([11000., 7480., 9900., 7900., 4080.]);
    probe.rotation = Quat::from_rotation_y(0.61_f32.atan2(-0.81) - light_dir.z.atan2(light_dir.x));
    probe.intensity = (day_probe * (1. - twilight * 0.34) * (1. - night * 0.9)
        + (1100. - midnight * 600.) * night)
        * (1. - *indoors * 0.33);

    // Gentle eye-adaptation indoors and under moonlight, keeping canonical Day at EV100 = 12.0.
    let target_ev = 12.0 - *indoors * 0.48 - twilight * 0.42 - night * 1.7;
    exposure.ev100 += (target_ev - exposure.ev100) * (1. - (-dt * 3.5).exp());

    // Carry the dome's horizon colours into the ranges behind the city.
    let day_fog = Vec3::new(
        mix([1.32, 0.49, 1.44, 1.18, 0.20]),
        mix([2.02, 0.63, 1.73, 1.55, 0.30]),
        mix([2.5, 0.77, 2.01, 1.93, 0.45]),
    );
    let twilight_fog = Vec3::new(2.56, 0.86, 0.38)
        .lerp(Vec3::new(2.42, 1.56, 0.99), dawn)
        .lerp(
            Vec3::new(1.82, 0.36, 0.12),
            ((0.1 - height) / 0.25).clamp(0., 1.),
        )
        * (1. - climate.rain() * 0.62);
    let night_fog = Vec3::new(0.045, 0.077, 0.161).lerp(Vec3::new(0.013, 0.024, 0.058), midnight);
    let fog_rgb = day_fog
        .lerp(twilight_fog, twilight * (1. - climate.rain() * 0.5) * 0.9)
        .lerp(night_fog, night);
    fog.color = Color::linear_rgb(fog_rgb.x, fog_rgb.y, fog_rgb.z);

    // Preserve local contrast and thin the haze as the camera climbs.
    let far = if view.aerial { view.radius } else { 0. };
    let height = if view.aerial {
        view.target.y
    } else {
        view.motion.feet
    };
    let above_mist = ((height - 36.) / 125.).clamp(0., 1.);
    let distance = far * 3.4 + mix([1720. + 1050. * above_mist, 135., 155., 44., 90.]);
    fog.directional_light_color = Color::linear_rgba(1., 0.91, 0.79, 0.058);
    fog.directional_light_exponent = 18.;
    fog.falloff = FogFalloff::ExponentialSquared {
        density: 1.36 / distance,
    };
}

#[derive(Default)]
pub struct Surfaces {
    stone: HashMap<AssetId<StandardMaterial>, (String, f32, LinearRgba)>,
    glow: Vec<AssetId<StandardMaterial>>,
}

pub fn wet_stone(
    climate: Res<Climate>,
    daylight: Res<Daylight>,
    added: Query<(&GltfMaterialName, &MeshMaterial3d<StandardMaterial>), Added<GltfMaterialName>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut surfaces: Local<Surfaces>,
    mut last: Local<([f32; MODES], f32, f32)>,
) {
    let mut changed = false;
    for (name, handle) in &added {
        let id = handle.id();
        if name.0 == "glow" {
            if !surfaces.glow.contains(&id) {
                surfaces.glow.push(id);
                changed = true;
            }
            continue;
        }
        if surfaces.stone.contains_key(&id) {
            continue;
        }
        if let Some(mat) = mats.get_mut(id) {
            if matches!(
                name.0.as_str(),
                "paving"
                    | "plaza"
                    | "basalt"
                    | "gravel"
                    | "slate"
                    | "blue"
                    | "tile"
                    | "grass"
                    | "rock"
                    | "stone"
            ) {
                surfaces.stone.insert(
                    id,
                    (
                        name.0.clone(),
                        mat.perceptual_roughness,
                        mat.base_color.to_linear(),
                    ),
                );
                changed = true;
            }
        }
    }
    let night = daylight.night();
    let twilight = daylight.twilight();
    if !changed
        && last.0 == climate.weights
        && (last.1 - night).abs() < 0.004
        && (last.2 - twilight).abs() < 0.004
    {
        return;
    }
    *last = (climate.weights, night, twilight);
    let rain = climate.rain();
    let snow = climate.snow();
    // Brighten hearth & lantern emissive warmth dramatically at dusk, night, and storm.
    let lamp_boost = 1. + twilight * 0.75 + night * 1.45 + rain * 0.35;
    for &id in &surfaces.glow {
        if let Some(mat) = mats.get_mut(id) {
            mat.emissive = LinearRgba::rgb(22. * lamp_boost, 7.6 * lamp_boost, 1.35 * lamp_boost);
        }
    }
    for (&id, (name, rough, tint)) in &surfaces.stone {
        let Some(mat) = mats.get_mut(id) else {
            continue;
        };
        let horizontal = !matches!(name.as_str(), "rock" | "stone");
        let wet = if horizontal { rain } else { rain * 0.48 };
        mat.perceptual_roughness = *rough * (1. - wet * 0.68);
        // Rain-slicked cobblestone & slate catch glossy clearcoat sky & lantern reflections.
        if horizontal && name != "grass" {
            mat.clearcoat = wet * 0.65;
            mat.clearcoat_perceptual_roughness = 0.09;
        }
        let cover = if horizontal { snow } else { 0. };
        mat.base_color = Color::linear_rgb(
            tint.red * (1. - wet * 0.37) + 1.1 * cover,
            tint.green * (1. - wet * 0.31) + 1.27 * cover,
            tint.blue * (1. - wet * 0.21) + 1.59 * cover,
        );
    }
}

// Stable distribution, so density can fade without moving the existing particles.
fn hash(mut x: u32) -> f32 {
    x ^= x >> 16;
    x = x.wrapping_mul(0x7feb352d);
    x ^= x >> 15;
    x = x.wrapping_mul(0x846ca68b);
    x ^= x >> 16;
    (x as f64 / 4294967296.) as f32
}

pub fn fall(
    time: Res<Time>,
    climate: Res<Climate>,
    daylight: Res<Daylight>,
    layout: Res<Layout>,
    camera: Single<&Transform, With<Camera3d>>,
    view: Res<View>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut query: Query<(&Precipitation, &Mesh3d, &mut Visibility)>,
    mut nearby: Local<Vec<[f32; 5]>>,
) {
    let eye = camera.translation;
    let t = time.elapsed_secs();
    let night = daylight.night();
    let twilight = daylight.twilight();
    let tint = Vec3::ONE
        .lerp(Vec3::new(1.06, 0.84, 0.68), twilight * 0.6)
        .lerp(Vec3::new(0.42, 0.52, 0.72), night * 0.85);
    let scale = if view.aerial { 3.2_f32 } else { 1. };
    let diameter = 34. * scale;
    let height = 22. * scale;
    let forward = *camera.forward();
    let center = eye + forward * diameter * 0.25;
    let right = *camera.right();
    let up = *camera.up();
    // Broad phase for the whole precipitation volume. A roof's circumscribed
    // circle contains all four corners, including for rotated buildings.
    nearby.clear();
    if climate.rain().max(climate.snow()) >= 0.008 && center.y - height * 0.5 < 55. {
        let origin = Vec2::new(center.x, -center.z);
        let extent = Vec2::splat(diameter * 0.5);
        nearby.extend(layout.shelters.iter().copied().filter(|&[x, y, w, d, _]| {
            let gap = ((Vec2::new(x, y) - origin).abs() - extent).max(Vec2::ZERO);
            gap.length_squared() <= (w * w + d * d) * 0.25
        }));
    }
    for (kind, id, mut visible) in &mut query {
        let snow = kind.0;
        let density = if snow { climate.snow() } else { climate.rain() };
        if density < 0.008 || eye.y < -4.5 {
            *visible = Visibility::Hidden;
            continue;
        }
        let n = (density * if snow { 6800. } else { 11400. }) as u32;
        let mut positions = Vec::<[f32; 3]>::with_capacity(n as usize * 4);
        let mut colors = Vec::<[f32; 4]>::with_capacity(n as usize * 4);
        let mut uvs = Vec::<[f32; 2]>::with_capacity(n as usize * 4);
        let mut indices = Vec::with_capacity(n as usize * 6);
        let (width_axis, length_axis) = if snow {
            (right * 0.033, up * 0.035)
        } else {
            let motion = Vec3::new(
                -climate.current.x,
                14.3 * (1. + 0.21 * climate.thunder()),
                -climate.current.y,
            );
            let cross = motion.cross(forward).try_normalize().unwrap_or(right);
            (cross * 0.0087, motion * 0.013)
        };
        for i in 0..n {
            let q = i * 4;
            let r = hash(q + 3);
            let (drift, dy) = if snow {
                let phase = hash(q) * std::f32::consts::TAU;
                let drift = climate.drift * (0.44 + 0.18 * r)
                    + Vec2::new((1.27 * t + phase).sin(), (1.62 * t + phase * 2.3).cos()) * 0.42;
                (drift, t * (0.82 + r * 0.68))
            } else {
                (
                    climate.drift * (0.86 + 0.24 * r),
                    climate.descent * (12.7 + r * 3.2),
                )
            };
            let x = center.x + (hash(q) * diameter + drift.x - center.x).rem_euclid(diameter)
                - diameter * 0.5;
            let z = center.z + (hash(q + 1) * diameter + drift.y - center.z).rem_euclid(diameter)
                - diameter * 0.5;
            let y =
                center.y + (hash(q + 2) * height - dy - center.y).rem_euclid(height) - height * 0.5;
            let p = Vec3::new(x, y, z);
            let offset = p - eye;
            let depth = offset.dot(forward) / scale;
            if depth < 0.53
                || y < -4.4
                || offset.dot(right).abs() > depth * scale * 1.75
                || offset.dot(up).abs() > depth * scale + 0.28
            {
                continue;
            }
            if y < 87. && Layout::covered_by(&nearby, Vec2::new(x, -z), y) {
                continue;
            }
            // Fade particles near the camera and at the boundaries of the
            // wrapping world-space volume. Prevent enormous near-camera flakes.
            let edge = (p - center).abs();
            let boundary = (0.5 * height - edge.y).min(0.5 * diameter - edge.x.max(edge.z));
            let fade =
                ((depth - 0.53) * 0.7).clamp(0., 1.) * (boundary / (3.5 * scale)).clamp(0., 1.);
            let alpha = fade * (0.42 + 0.58 * hash(q + 1));
            let d = (0.74 + r * 0.52) * scale.sqrt() * (depth / 3.).min(1.);
            let (side, axis) = (width_axis * d, length_axis * d);
            let b = positions.len() as u32;
            positions.extend(
                [
                    p - side - axis,
                    p + side - axis,
                    p + side + axis,
                    p - side + axis,
                ]
                .map(|v| v.to_array()),
            );
            colors.extend([[tint.x, tint.y, tint.z, alpha]; 4]);
            uvs.extend([[0., 1.], [1., 1.], [1., 0.], [0., 0.]]);
            indices.extend_from_slice(&[b, b + 1, b + 2, b, b + 2, b + 3]);
        }
        if positions.is_empty() {
            *visible = Visibility::Hidden;
            continue;
        }
        *visible = Visibility::Inherited;
        let mesh = meshes.get_mut(id.id()).unwrap();
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
        mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, uvs);
        mesh.insert_indices(Indices::U32(indices));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn storm_builds_and_fades_across_rapid_changes() {
        let mut c = Climate {
            auto: false,
            ..Default::default()
        };
        c.set(4, false);
        c.advance(0.33, 0.33);
        assert!(c.thunder() > 0. && c.thunder() < 1.);
        c.set(2, false);
        c.advance(0.3, 0.63);
        assert!(c.snow() > 0. && c.rain() > 0.);
        assert!((c.weights.iter().sum::<f32>() - 1.).abs() < 1e-5);
        c.set(4, true);
        assert_eq!(c.rain(), 1.);
        assert_eq!(c.thunder(), 1.);
        assert_eq!(c.snow(), 0.);
        c.auto = true;
        c.advance(90., 92.);
        assert_eq!(c.index, 0);
        assert_eq!(c.rain(), 0.);
    }
    #[test]
    fn sprite_has_soft_edges() {
        let disc = particle_image();
        assert_eq!(disc.data[3], 0);
        assert!(disc.data[4 * (16 * 32 + 16) + 3] > 248);
        assert!(disc
            .data
            .iter()
            .skip(3)
            .step_by(4)
            .any(|v| (70..200).contains(v)));
    }
}
