//! The lake is a single transmissive draw. Other pools keep their authored material.
use crate::{
    lightning::Storm,
    sky::{Daylight, Sky},
    weather::Climate,
};
use bevy::{
    gltf::GltfMaterialName,
    pbr::NotShadowCaster,
    prelude::*,
    render::render_resource::{AsBindGroup, ShaderRef},
};

pub struct WaterPlugin;

impl Plugin for WaterPlugin {
    fn build(&self, app: &mut App) {
        // The depth lookups need the geometry behind the water.
        app.add_plugins(MaterialPlugin::<Lake> {
            prepass_enabled: false,
            shadows_enabled: false,
            ..default()
        })
        .add_systems(PostUpdate, (bind_lake, animate_lake).chain());
    }
}

#[derive(Asset, TypePath, AsBindGroup, Debug, Clone)]
struct Lake {
    #[uniform(0)]
    weather: Vec4,
    #[uniform(1)]
    strike: Vec4,
    /// XYZ = active sun/moon light direction, W = night factor [0, 1].
    #[uniform(2)]
    celestial: Vec4,
    /// RGB = specular highlight tint, W = twilight factor [0, 1].
    #[uniform(3)]
    glint_tint: Vec4,
    /// XYZ = sun direction through dusk, W = midnight dark adaptation.
    #[uniform(4)]
    solar: Vec4,
}

impl Material for Lake {
    fn fragment_shader() -> ShaderRef {
        "lake.wgsl".into()
    }

    fn reads_view_transmission_texture(&self) -> bool {
        true
    }
}

fn weather(sky: &Sky, wave_time: f32) -> Vec4 {
    Vec4::new(sky.clouds, sky.storm, sky.snow, wave_time)
}

fn celestial_uniforms(daylight: &Daylight) -> (Vec4, Vec4, Vec4) {
    let night = daylight.night();
    let twilight = daylight.twilight();
    let dawn = daylight.dawn();
    let dir = daylight.light_dir();
    let day_tint = Vec3::new(1.0, 0.83, 0.55);
    let low_sun = Vec3::new(1.46, 0.57, 0.18).lerp(Vec3::new(1.52, 1.12, 0.64), dawn);
    let night_tint = Vec3::new(0.46, 0.60, 0.87) * (1.0 - 0.69 * daylight.midnight());
    let tint = day_tint.lerp(low_sun, twilight).lerp(night_tint, night);
    (
        dir.extend(night),
        tint.extend(twilight),
        daylight.sun_dir().extend(daylight.midnight()),
    )
}

fn bind_lake(
    mut commands: Commands,
    surfaces: Query<(Entity, &GltfMaterialName, &Parent), Added<GltfMaterialName>>,
    names: Query<&Name>,
    mut materials: ResMut<Assets<Lake>>,
    sky: Res<Sky>,
    daylight: Res<Daylight>,
) {
    let (celestial, glint_tint, solar) = celestial_uniforms(&daylight);
    for (entity, label, parent) in &surfaces {
        if label.0 == "water"
            && names
                .get(parent.get())
                .is_ok_and(|n| n.as_str() == "Lac des Aigles")
        {
            commands
                .entity(entity)
                .remove::<MeshMaterial3d<StandardMaterial>>()
                .insert((
                    NotShadowCaster,
                    MeshMaterial3d(materials.add(Lake {
                        weather: weather(&sky, 0.),
                        strike: Vec4::ZERO,
                        celestial,
                        glint_tint,
                        solar,
                    })),
                ));
            info!("Connected Lac des Aigles to the sky and reflection pass");
        }
    }
}

fn animate_lake(
    sky: Res<Sky>,
    daylight: Res<Daylight>,
    storm: Res<Storm>,
    climate: Res<Climate>,
    time: Res<Time>,
    mut wave_time: Local<f32>,
    handles: Query<&MeshMaterial3d<Lake>>,
    mut materials: ResMut<Assets<Lake>>,
) {
    // Integrating the speed keeps crests continuous when a squall passes.
    *wave_time += time.delta_secs() * (0.55 + climate.wind() * 0.86);
    let next = weather(&sky, *wave_time);
    let strike = storm
        .origin
        .extend(if storm.enabled { storm.flash } else { 0.0 });
    let (celestial, glint_tint, solar) = celestial_uniforms(&daylight);
    for handle in &handles {
        if let Some(m) = materials.get_mut(handle.id()) {
            m.weather = next;
            m.strike = strike;
            m.celestial = celestial;
            m.glint_tint = glint_tint;
            m.solar = solar;
        }
    }
}
