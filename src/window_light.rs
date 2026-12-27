//! One instanced glass material for all operable casements.
use crate::sky::Daylight;
use bevy::{
    gltf::GltfMaterialName,
    pbr::{ExtendedMaterial, MaterialExtension},
    prelude::*,
    render::render_resource::{AsBindGroup, ShaderRef},
};

pub struct WindowLightPlugin;

type Glazing = ExtendedMaterial<StandardMaterial, Lamplight>;

impl Plugin for WindowLightPlugin {
    fn build(&self, app: &mut App) {
        app.add_plugins(MaterialPlugin::<Glazing>::default())
            .add_systems(Update, light_windows.after(crate::weather::weather));
    }
}

#[derive(Asset, AsBindGroup, Reflect, Debug, Clone)]
struct Lamplight {
    #[uniform(100)]
    evening: Vec4,
}

impl MaterialExtension for Lamplight {
    fn fragment_shader() -> ShaderRef {
        "window_light.wgsl".into()
    }
}

fn light_windows(
    mut commands: Commands,
    added: Query<
        (Entity, &GltfMaterialName, &MeshMaterial3d<StandardMaterial>),
        Added<GltfMaterialName>,
    >,
    daylight: Res<Daylight>,
    materials: Res<Assets<StandardMaterial>>,
    mut glass: ResMut<Assets<Glazing>>,
    mut shared: Local<Option<Handle<Glazing>>>,
) {
    // At twilight the houses fill up. Some keep a light on past midnight.
    let dusk = ((0.23 - daylight.sun_dir().y) / 0.36).clamp(0., 1.);
    let occupied = 0.73 - daylight.midnight() * 0.49 - 0.13 * daylight.dawn();
    let evening = Vec4::new(dusk, occupied, 0., 0.);
    for (entity, label, original) in &added {
        if label.0 != "WindowGlass" {
            continue;
        }
        let Some(base) = materials.get(original.id()) else {
            continue;
        };
        let handle = shared.get_or_insert_with(|| {
            glass.add(Glazing {
                base: base.clone(),
                extension: Lamplight { evening },
            })
        });
        commands
            .entity(entity)
            .remove::<MeshMaterial3d<StandardMaterial>>()
            .insert(MeshMaterial3d(handle.clone()));
    }
    if let Some(handle) = shared.as_ref() {
        if glass
            .get(handle)
            .is_some_and(|m| m.extension.evening != evening)
        {
            glass.get_mut(handle).unwrap().extension.evening = evening;
        }
    }
}
