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
    fn uniform(&self, daylight: &Daylight) -> Vec4 {
        Vec4::new(self.clouds, self.storm, self.snow, daylight.midnight())
    }
}

/// Real seconds for one in-game day. The low sun clears the surrounding
/// mountains later than the astronomical horizon.
pub const DAY_SECONDS: f32 = 240.;
pub const DAY: usize = 0;
pub const SUNSET: usize = 1;
pub const NIGHT: usize = 2;
pub const SUNRISE: usize = 3;
pub const AFTERGLOW: usize = 4;
pub const MIDNIGHT: usize = 5;
pub const TIME_PRESETS: [f32; 6] = [13.5, 17., 21., 7. + 1. / 6., 18.5, 0.];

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
        // Start just before the sun clears the mountain skyline.
        Self {
            hour: 6.25,
            target: 6.25,
            preset: SUNRISE,
            cycle: true,
        }
    }
}

impl Daylight {
    pub fn set_preset(&mut self, index: usize, instant: bool) {
        self.preset = index % TIME_PRESETS.len();
        self.target = TIME_PRESETS[self.preset];
        if instant {
            self.hour = self.target;
        }
    }

    pub fn next_preset(&mut self) {
        let next = match self.preset {
            SUNRISE => DAY,
            DAY => SUNSET,
            SUNSET => AFTERGLOW,
            AFTERGLOW => NIGHT,
            NIGHT => MIDNIGHT,
            _ => SUNRISE,
        };
        self.set_preset(next, false);
    }

    pub fn toggle_cycle(&mut self) {
        self.cycle = !self.cycle;
        self.target = self.hour;
        self.preset = self.nearest_preset();
    }

    pub fn advance(&mut self, dt: f32) {
        // Seek on the clock's shortest arc, then continue in the user's
        // previously selected running or paused mode.
        let delta = (self.target - self.hour + 12.).rem_euclid(24.) - 12.;
        if delta.abs() >= 0.002 {
            self.hour = (self.hour + delta * (1. - (-dt * 4.4).exp())).rem_euclid(24.);
            return;
        }
        self.hour = self.target;
        if self.cycle {
            self.hour = (self.hour + dt * (24. / DAY_SECONDS)).rem_euclid(24.);
            self.target = self.hour;
            self.preset = self.nearest_preset();
        }
    }

    fn nearest_preset(&self) -> usize {
        match self.hour {
            h if !(1.0..23.0).contains(&h) => MIDNIGHT,
            h if h < 5. => NIGHT,
            h if h < 8.3 => SUNRISE,
            h if h < 16. => DAY,
            h if h < 17.9 => SUNSET,
            h if h < 19.6 => AFTERGLOW,
            _ => NIGHT,
        }
    }

    /// East is +X, south is +Z. Ease the arc through the original afternoon
    /// direction without changing the azimuth at sunrise, sunset or midnight.
    pub fn sun_dir(&self) -> Vec3 {
        let canonical = Vec3::new(-0.81, 0.46, 0.61).normalize();
        let theta = (self.hour - 12.0) * (TAU / 24.0);
        let reference = (TIME_PRESETS[0] - 12.) * (TAU / 24.);
        let correction = canonical.z.atan2(canonical.x) - reference - TAU / 4.;
        let bias = 1. - smoothstep(0., 3.5, (self.hour - TIME_PRESETS[0]).abs());
        let az = theta + TAU / 4. + correction * bias;
        let height =
            0.02 + theta.cos() * (0.68 - bias * (0.68 - (canonical.y - 0.02) / reference.cos()));
        let horizontal = (1. - height * height).sqrt();
        Vec3::new(az.cos() * horizontal, height, az.sin() * horizontal)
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
        1. - smoothstep(-0.31, 0.045, self.sun_dir().y)
    }

    /// Twilight/golden-hour glow in [0, 1], peaking around sunrise and sunset.
    pub fn twilight(&self) -> f32 {
        let y = self.sun_dir().y;
        // Suspended clouds remain lit after the land is in shadow.
        smoothstep(-0.31, -0.055, y) * (1. - smoothstep(0.23, 0.40, y))
    }

    pub fn midnight(&self) -> f32 {
        1. - smoothstep(0., 4.5, self.hour.min(24. - self.hour))
    }

    /// Blend between the morning and evening palettes only in the unlit
    /// parts of the gradient, so there is no colour cut at noon.
    pub fn dawn(&self) -> f32 {
        smoothstep(-0.25, 0.25, self.sun_dir().x)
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
            ["白昼", "日落", "夜晚", "日出", "晚霞", "午夜"][idx]
        } else {
            ["Day", "Sunset", "Night", "Sunrise", "Afterglow", "Midnight"][idx]
        }
    }

    pub fn clock_label(&self) -> String {
        let total = (self.hour * 60.).round() as u32 % (24 * 60);
        format!("{:02}:{:02}", total / 60, total % 60)
    }
}

fn smoothstep(lo: f32, hi: f32, value: f32) -> f32 {
    let t = ((value - lo) / (hi - lo)).clamp(0., 1.);
    t * t * (3. - 2. * t)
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
            weather: sky.uniform(&daylight),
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
    let weather = sky.uniform(&daylight);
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
    fn running_clock_visits_afterglow_night_and_midnight_then_wraps() {
        let mut day = Daylight::default();
        let mut visited = vec![day.preset];
        for _ in 0..(DAY_SECONDS as usize * 10) {
            day.advance(0.1);
            if visited.last() != Some(&day.preset) {
                visited.push(day.preset);
            }
        }
        assert_eq!(
            visited,
            [SUNRISE, DAY, SUNSET, AFTERGLOW, NIGHT, MIDNIGHT, NIGHT, SUNRISE]
        );
        assert_eq!(day.clock_label(), "06:15");
        day.set_preset(AFTERGLOW, true);
        assert!(day.sun_dir().y < 0. && day.twilight() > 0.8 && day.night() < 0.5);
        day.set_preset(MIDNIGHT, true);
        assert_eq!(day.clock_label(), "00:00");
        assert_eq!(day.midnight(), 1.);
    }

    #[test]
    fn seeking_preserves_pause_and_running_modes() {
        let mut day = Daylight::default();
        day.toggle_cycle();
        day.next_preset();
        for _ in 0..40 {
            day.advance(0.1);
        }
        assert_eq!(day.hour, TIME_PRESETS[DAY]);
        day.toggle_cycle();
        day.set_preset(SUNSET, false);
        for _ in 0..40 {
            day.advance(0.1);
        }
        assert!(day.hour > TIME_PRESETS[SUNSET]);
    }

    #[test]
    fn sun_crosses_the_valley_without_reversing_or_jumping_at_midnight() {
        let mut day = Daylight::default();
        day.set_preset(SUNRISE, true);
        assert!(day.sun_dir().x > 0.9 && day.dawn() == 1.);
        day.set_preset(SUNSET, true);
        assert!(day.sun_dir().x < -0.9 && day.dawn() == 0.);
        day.hour = 0.;
        let mut last = day.sun_dir();
        for minute in 1..=1440 {
            day.hour = (minute % 1440) as f32 / 60.;
            let direction = day.sun_dir();
            assert!(direction.is_normalized() && direction.distance(last) < 0.015);
            assert!(last.xz().perp_dot(direction.xz()) > 0.);
            last = direction;
        }
    }

    #[test]
    fn canonical_day_and_night_cycles_behave_smoothly() {
        let mut d = Daylight::default();
        d.set_preset(DAY, true);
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
