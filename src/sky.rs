//! A camera-centred sky rendered at infinite depth plus continuous time-of-day
//! astronomy driving the sun, moon, twilight scattering, and starfield.

use crate::lightning::Storm;
use bevy::{
    pbr::NotShadowCaster,
    prelude::*,
    render::{
        render_resource::{AsBindGroup, ShaderRef},
        view::NoFrustumCulling,
    },
};
use std::f32::consts::TAU;

#[derive(Resource, Default)]
pub struct Sky {
    pub clouds: f32,
    pub storm: f32,
    pub snow: f32,
}

impl Sky {
    fn uniform(&self) -> Vec4 {
        Vec4::new(self.clouds, self.storm, self.snow, 0.0)
    }
}

/// Time-of-day presets: Midday (default canonical lighting), Golden Dusk,
/// Starry Night, and Alpine Dawn.
pub const TIME_PRESETS: [f32; 4] = [13.5, 17.65, 23.0, 6.35];

#[derive(Resource)]
pub struct Daylight {
    /// Current solar hour in [0, 24). 13.5 aligns with the canonical October sun.
    pub hour: f32,
    pub target: f32,
    pub preset: usize,
    pub cycle: bool,
}

impl Default for Daylight {
    fn default() -> Self {
        Self {
            hour: TIME_PRESETS[0],
            target: TIME_PRESETS[0],
            preset: 0,
            cycle: false,
        }
    }
}

impl Daylight {
    pub fn set_preset(&mut self, index: usize, instant: bool) {
        self.preset = index % TIME_PRESETS.len();
        self.target = TIME_PRESETS[self.preset];
        self.cycle = false;
        if instant {
            self.hour = self.target;
        }
    }

    pub fn advance(&mut self, dt: f32) {
        if self.cycle {
            // 24 in-game hours per 4 minutes when continuous flow is enabled.
            self.hour = (self.hour + dt * 0.10).rem_euclid(24.);
            self.target = self.hour;
            self.preset = self.nearest_preset();
        } else {
            let mut delta = (self.target - self.hour).rem_euclid(24.);
            if delta > 12. {
                delta -= 24.;
            }
            if delta.abs() < 0.002 {
                self.hour = self.target;
            } else {
                self.hour = (self.hour + delta * (1. - (-dt * 3.8).exp())).rem_euclid(24.);
            }
        }
    }

    fn nearest_preset(&self) -> usize {
        if (5.0..9.2).contains(&self.hour) {
            3
        } else if (9.2..16.8).contains(&self.hour) {
            0
        } else if (16.8..20.2).contains(&self.hour) {
            1
        } else {
            2
        }
    }

    /// True solar direction in Bevy world space. Passes smoothly through the
    /// canonical (-0.81, 0.46, 0.61) vector at hour 13.5.
    pub fn sun_dir(&self) -> Vec3 {
        // Canonical sun at 13.5 has elev ~0.431 rad, azimuth ~2.495 rad (atan2(0.61, -0.81)).
        // Anchor noon = 12.0 slightly south (+Z), rising east (+X), setting west (-X).
        let canonical = Vec3::new(-0.81, 0.46, 0.61).normalize();
        if (self.hour - TIME_PRESETS[0]).abs() < 0.005 {
            return canonical;
        }
        let theta = (self.hour - 12.0) * (TAU / 24.0);
        // Solar arc tilted southward like October in the Alps (~45°N).
        let elev = (theta.cos() * 0.68 + 0.02).clamp(-0.95, 0.95).asin();
        let az = theta * 1.15 + 1.80;
        let arc = Vec3::new(az.cos() * elev.cos(), elev.sin(), az.sin() * elev.cos()).normalize();
        // Smoothly pin the exact canonical vector around 13.5 so transitions stay seamless.
        let dist =
            ((self.hour - TIME_PRESETS[0]).abs()).min(24. - (self.hour - TIME_PRESETS[0]).abs());
        let pin = (1. - dist / 2.2).clamp(0., 1.);
        let pin = pin * pin * (3. - 2. * pin);
        arc.lerp(canonical, pin).normalize()
    }

    /// Elevated moon direction roughly opposing the sun for night lighting & sky disc.
    pub fn moon_dir(&self) -> Vec3 {
        let s = self.sun_dir();
        Vec3::new(
            -s.x * 0.78 + 0.18,
            (-s.y * 0.85 + 0.25).clamp(0.16, 0.78),
            -s.z * 0.78 - 0.22,
        )
        .normalize()
    }

    /// Night weight in [0, 1]. Zero throughout daylight, smoothly rises after sunset.
    pub fn night(&self) -> f32 {
        let y = self.sun_dir().y;
        let t = ((-y + 0.06) / 0.24).clamp(0., 1.);
        t * t * (3. - 2. * t)
    }

    /// Twilight/golden-hour glow in [0, 1], peaking around sunrise and sunset.
    pub fn twilight(&self) -> f32 {
        let y = self.sun_dir().y;
        let band = (1. - ((y - 0.07) / 0.24).abs()).clamp(0., 1.);
        band * band * (3. - 2. * band)
    }

    /// Active shadow-casting directional light vector (sun by day, moon at night).
    pub fn light_dir(&self) -> Vec3 {
        let sun = self.sun_dir();
        if sun.y >= 0.04 {
            sun
        } else {
            self.moon_dir()
        }
    }

    pub fn title(&self, cn: bool) -> &'static str {
        let idx = self.nearest_preset();
        if cn {
            ["晴昼", "金暮", "星夜", "晨曦"][idx]
        } else {
            ["Day", "Dusk", "Night", "Dawn"][idx]
        }
    }

    pub fn clock_label(&self) -> String {
        let total = (self.hour * 60.).round() as u32 % (24 * 60);
        format!("{:02}:{:02}", total / 60, total % 60)
    }
}

pub struct SkyPlugin;

impl Plugin for SkyPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Sky>()
            .init_resource::<Daylight>()
            .add_plugins(MaterialPlugin::<CloudLayer> {
                prepass_enabled: false,
                shadows_enabled: false,
                ..default()
            })
            .add_systems(Startup, spawn_sky)
            .add_systems(PostUpdate, update_sky);
    }
}

#[derive(Asset, TypePath, AsBindGroup, Debug, Clone)]
struct CloudLayer {
    #[uniform(0)]
    weather: Vec4,
    #[texture(1, filterable = false)]
    panorama: Handle<Image>,
    /// XYZ is the world-space cloud glow centre, W the light pulse.
    #[uniform(2)]
    discharge: Vec4,
    /// XYZ is solar direction, W is night weight [0, 1].
    #[uniform(3)]
    celestial: Vec4,
    /// XYZ is moon direction, W is twilight weight [0, 1].
    #[uniform(4)]
    twilight: Vec4,
}

impl Material for CloudLayer {
    fn vertex_shader() -> ShaderRef {
        "sky.wgsl".into()
    }

    fn fragment_shader() -> ShaderRef {
        "sky.wgsl".into()
    }
}

fn spawn_sky(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<CloudLayer>>,
    sky: Res<Sky>,
    daylight: Res<Daylight>,
    assets: Res<AssetServer>,
) {
    // The shader casts a ray through each pixel of this clip-space quad.
    commands.spawn((
        Name::new("Alpine sky"),
        Mesh3d(meshes.add(Rectangle::new(2., 2.))),
        MeshMaterial3d(materials.add(CloudLayer {
            weather: sky.uniform(),
            panorama: assets.load("sky.hdr"),
            discharge: Vec4::ZERO,
            celestial: daylight.sun_dir().extend(daylight.night()),
            twilight: daylight.moon_dir().extend(daylight.twilight()),
        })),
        NoFrustumCulling,
        NotShadowCaster,
    ));
}

fn update_sky(
    sky: Res<Sky>,
    storm: Res<Storm>,
    daylight: Res<Daylight>,
    layer: Query<&MeshMaterial3d<CloudLayer>>,
    mut materials: ResMut<Assets<CloudLayer>>,
) {
    if !sky.is_changed() && !storm.is_changed() && !daylight.is_changed() {
        return;
    }
    let weather = sky.uniform();
    let discharge = if storm.enabled && storm.flash > 0. {
        (storm.origin + Vec3::Y * 248.).extend(storm.flash.clamp(0., 1.))
    } else {
        Vec4::ZERO
    };
    let celestial = daylight.sun_dir().extend(daylight.night());
    let twilight = daylight.moon_dir().extend(daylight.twilight());
    for handle in &layer {
        if materials.get(&handle.0).is_some_and(|m| {
            m.weather != weather
                || m.discharge != discharge
                || m.celestial != celestial
                || m.twilight != twilight
        }) {
            if let Some(m) = materials.get_mut(&handle.0) {
                m.weather = weather;
                m.discharge = discharge;
                m.celestial = celestial;
                m.twilight = twilight;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn canonical_day_and_night_cycles_behave_smoothly() {
        let mut d = Daylight::default();
        let canonical = Vec3::new(-0.81, 0.46, 0.61).normalize();
        assert!(d.sun_dir().distance(canonical) < 1e-4);
        assert_eq!(d.night(), 0.);
        assert_eq!(d.twilight(), 0.);

        d.set_preset(1, true); // Dusk
        assert!(d.twilight() > 0.5);
        assert!(d.sun_dir().is_normalized());

        d.set_preset(2, true); // Night
        assert!(d.night() > 0.85);
        assert!(d.light_dir().y > 0.15);

        d.set_preset(3, true); // Dawn
        assert!(d.twilight() > 0.35);
    }
}
