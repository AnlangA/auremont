//! Auremont • Blender scene, decoupled character pipeline, duo interactions, and multiplayer client.
pub mod ambience;
pub mod atlas;
pub mod audio;
pub mod boat;
pub mod casement;
pub mod character;
pub mod chase;
mod citadel_check;
pub mod gallery;
pub mod hoof;
pub mod horse;
pub mod hud;
pub mod interaction;
pub mod lanterns;
pub mod light;
pub mod lightning;
pub mod motion;
pub mod network;
pub mod pose;
pub mod ranger;
pub mod reel;
pub mod riding;
pub mod rowing;
pub mod saddle;
pub mod sky;
pub mod splash;
pub mod surface;
pub mod textures;
pub mod trail;
pub mod travel;
pub mod walk;
pub mod water;
pub mod weather;
pub mod window_light;

pub use auremont_proto::{CharacterRole, InteractionEndReason, InteractionKind, NetAction};

use bevy::{
    core_pipeline::tonemapping::Tonemapping,
    input::mouse::{AccumulatedMouseMotion, AccumulatedMouseScroll, MouseScrollUnit},
    pbr::{CascadeShadowConfigBuilder, DirectionalLightShadowMap},
    prelude::*,
    render::{
        camera::Exposure,
        primitives::Aabb,
        view::{
            screenshot::{save_to_disk, Screenshot},
            VisibilityRange,
        },
    },
    window::{CursorGrabMode, WindowResolution},
};
use serde::Deserialize;
use std::{f32::consts::FRAC_PI_2, path::PathBuf};
use walk::Town;
use weather::Climate;

#[derive(Deserialize, Resource)]
pub struct Layout {
    pub lights: Vec<[f32; 4]>,
    pub shelters: Vec<[f32; 5]>,
    #[serde(default)]
    windows: Vec<casement::WindowLeaf>,
}

pub const PLAN: f32 = 1.25;
pub type Stop = (&'static str, &'static str, f32, f32, f32, f32);
pub const STOPS: &[Stop] = &[
    ("王冠桥", "Crown Bridge", 0., -48., 0., 0.165),
    ("王城集市", "Old Market", 0., -20., 0., 0.18),
    ("王宫", "Royal Palace", 0., 16.5, 0., 0.14),
    ("湖畔村", "Abbey Vale", 0., -112., -1.12, 0.11),
    ("圣奥蕾莉亚礼拜堂", "Chapel", -15., -118., -FRAC_PI_2, 0.135),
    ("高地要塞", "High Citadel", 0., 110.2, 0., 0.18),
    ("东港", "East Harbour", 106., -5., FRAC_PI_2, 0.09),
    ("星辰学院", "Academy", -158., 9., 0., 0.23),
    ("艺术区", "Arts Quarter", -130., 124., -1.11, 0.08),
    ("骑士区", "Knights' Ward", 130., 124., -0.91, 0.175),
    ("葡萄园", "Vineyards", -98., -133.5, 3.10, 0.09),
    ("灯塔港", "Beacon Quay", 119., -133.5, 2.08, 0.18),
    ("陶匠村", "Potters' Vale", -264., -105., -1.24, 0.12),
    ("炼金学院", "Alchemists", -264., 113., -1.04, 0.25),
    ("琉璃工坊", "Glassworks", 264., -105., 1.55, 0.12),
    ("锦缎街", "Cloth Hall", 264., 113., -1.31, 0.17),
    ("鹿鸣林", "Stag Forest", -57., 253., -1.37, 0.08),
    ("夏宫", "Summer Court", 57., 253., 0.83, 0.22),
    ("梨园", "Pear Orchard", -412., -129., 0.82, 0.07),
    ("骑士庄园", "Templars", -412., 60., -0.84, 0.14),
    ("皇家橘园", "Orangery", -412., 249., -0.43, 0.13),
    ("蜂场", "Honey Hall", 412., -129., 0.82, 0.09),
    ("赛马场", "Grand Prix", 412., 60., 0.59, 0.13),
    ("雕塑园", "Sculptors", 412., 249., -0.75, 0.12),
    ("红杉林", "Redwoods", -240., 403., -1.81, 0.03),
    ("山林行宫", "Hunting Court", 240., 403., 1.1, 0.08),
    ("丰收原野", "Wheatland", -240., -316., 1.31, 0.08),
    ("商队营地", "Caravan", 240., -316., -1.73, 0.04),
    (
        "东桥码头",
        "East Pier",
        58.3675,
        -15.5,
        std::f32::consts::PI,
        -0.12,
    ),
    (
        "西桥码头",
        "West Pier",
        -58.3675,
        -15.5,
        std::f32::consts::PI,
        -0.12,
    ),
    ("东南码头", "SE Pier", 60.24, -90.5, 0., -0.12),
    ("西南码头", "SW Pier", -60.24, -90.5, 0., -0.12),
    ("南郊", "South Garden", 0., -508., 0., 0.10),
    ("花园街", "Garden Lane", 120., -508., -FRAC_PI_2, 0.10),
];

impl Layout {
    pub fn covered(&self, p: Vec2, height: f32) -> bool {
        Self::covered_by(&self.shelters, p, height)
    }

    fn covered_by(shelters: &[[f32; 5]], p: Vec2, height: f32) -> bool {
        shelters.iter().any(|&[x, y, w, d, a]| {
            let top = if (108.0 * PLAN..170. * PLAN).contains(&y) && x.abs() < 57. * PLAN {
                87.
            } else if w > 10. {
                23.
            } else {
                8.2
            };
            if height > top {
                return false;
            }
            let diff = p - Vec2::new(x, y);
            if diff.length_squared() > (w * w + d * d) * 0.25 {
                return false;
            }
            let v = Vec2::from_angle(-a).rotate(diff).abs();
            v.x <= w * 0.5 && v.y <= d * 0.5
        })
    }
}

#[derive(Component)]
pub struct Mill;

#[derive(Component)]
pub struct Hinge {
    pub index: usize,
    pub sign: f32,
}

#[derive(Resource)]
pub struct View {
    pub travel_failed: f32,
    pub boats: boat::Fleet,
    pub window_target: Option<usize>,
    pub mounted: bool,
    pub horse_pos: Vec2,
    pub horse_heading: f32,
    pub horse_hint: f32,
    pub third: bool,
    pub zoom: f32,
    pub auto_walk: bool,
    pub waypoint: Option<Vec2>,
    pub capture_toast: f32,
    pub capture_label: String,
    pub motion: motion::Motion,
    pub aerial: bool,
    pub yaw: f32,
    pub pitch: f32,
    pub radius: f32,
    pub target: Vec3,
    pub pos: Vec2,
    pub heading: f32,
    pub tilt: f32,
    pub blocked: f32,
    pub hidden: bool,
    pub ready: bool,
}

impl Default for View {
    fn default() -> Self {
        Self {
            aerial: true,
            travel_failed: 0.,
            boats: default(),
            window_target: None,
            mounted: false,
            horse_pos: Vec2::new(2.03, -49.) * PLAN,
            horse_heading: 0.,
            horse_hint: 0.,
            third: true,
            zoom: 1.0,
            auto_walk: false,
            waypoint: None,
            capture_toast: 0.,
            capture_label: String::new(),
            motion: motion::Motion::default(),
            yaw: 0.296,
            pitch: 0.103,
            radius: 249.,
            target: Vec3::new(0., 32., -37.),
            pos: Vec2::new(0., -48.) * PLAN,
            heading: 0.,
            tilt: 0.115,
            blocked: 0.,
            hidden: false,
            ready: false,
        }
    }
}

impl View {
    pub fn direction(&self) -> Vec2 {
        Vec2::new(self.heading.sin(), self.heading.cos())
    }
    pub fn near_door(&self, town: &Town) -> Option<usize> {
        if (self.motion.feet - ground(self.pos)).abs() >= 1.2 {
            return None;
        }
        town.near(self.pos, self.direction())
    }
    pub fn jump(&mut self, id: usize) {
        let (_, _, x, y, heading, tilt) = STOPS[id];
        let pos = Vec2::new(x, y) * PLAN;
        self.arrive(pos, motion::Motion::at(pos, heading), tilt);
    }
    fn arrive(&mut self, pos: Vec2, motion: motion::Motion, tilt: f32) {
        self.travel_failed = 0.;
        self.boats.leave();
        self.window_target = None;
        self.aerial = false;
        self.mounted = false;
        self.auto_walk = false;
        self.horse_hint = 0.;
        self.pos = pos;
        self.heading = motion.facing;
        self.motion = motion;
        self.tilt = tilt;
        self.blocked = 0.;
    }
}

pub fn asset_dir() -> PathBuf {
    let exe = std::env::current_exe().unwrap();
    let mut paths = vec![
        exe.parent().unwrap().join("assets"),
        exe.parent().unwrap().join("../Resources/assets"),
        std::env::current_dir().unwrap().join("assets"),
    ];
    paths.extend(exe.ancestors().take(5).map(|dir| dir.join("assets")));
    if let Some(manifest_dir) = option_env!("CARGO_MANIFEST_DIR") {
        paths.push(PathBuf::from(manifest_dir).join("assets"));
    }
    paths
        .into_iter()
        .find(|dir| dir.join("auremont.glb").is_file() && dir.join("town.json").is_file())
        .expect("Missing assets/auremont.glb and assets/town.json. Run art/build.py in Blender.")
}

pub fn run() {
    let dir = asset_dir();
    let data = std::fs::read_to_string(dir.join("town.json")).unwrap();
    let mut layout: Layout = serde_json::from_str(&data).unwrap();
    let windows = casement::Windows::new(std::mem::take(&mut layout.windows));
    let gallery = std::env::args().any(|arg| arg == "--gallery");
    let char_gallery = std::env::args().any(|arg| arg == "--character-gallery");
    let film = std::env::args().any(|arg| arg == "--reel");
    let legacy_ranger = std::env::args().any(|arg| arg == "--legacy-ranger");

    let net_cfg = network::NetworkConfig::from_env_and_args();
    let start_ground = net_cfg.server_addr.is_some() || char_gallery;

    let catalog = character::CharacterCatalog::load(&dir)
        .expect("Failed to load character registry/manifests");
    let mount_catalog = character::MountCatalog::load_optional(&dir)
        .expect("Failed to load mount registry/manifest");

    let mut app = App::new();
    // Register external AssetSource readers BEFORE DefaultPlugins!
    catalog.register_external_sources(&mut app);
    if let Some(ref mc) = mount_catalog {
        mc.register_external_sources(&mut app);
        app.insert_resource(mc.clone());
    }

    let mut initial_view = View::default();
    if start_ground {
        initial_view.aerial = false;
        initial_view.third = true;
    }

    app.insert_resource(motion::Lake(
        std::fs::read(dir.join("lake.bin")).expect("Missing lake.bin"),
    ))
    .insert_resource(layout)
    .insert_resource(windows)
    .insert_resource(Town::new(&data))
    .insert_resource(catalog)
    .insert_resource(net_cfg)
    .insert_resource(ranger::LegacyRangerMode {
        enabled: legacy_ranger || gallery || film,
    })
    .init_resource::<Climate>()
    .insert_resource(initial_view)
    .insert_resource(DirectionalLightShadowMap { size: 3072 })
    .insert_resource(ClearColor(Color::srgb(0.18, 0.29, 0.35)))
    .add_plugins(
        DefaultPlugins
            .set(AssetPlugin {
                file_path: dir.to_string_lossy().to_string(),
                ..default()
            })
            .set(WindowPlugin {
                primary_window: Some(Window {
                    title: "Auremont   •   奥雷蒙特湖畔王城".into(),
                    resolution: {
                        let base = WindowResolution::new(
                            if film {
                                1440.
                            } else if gallery || char_gallery {
                                1480.
                            } else {
                                1280.
                            },
                            if film {
                                810.
                            } else if gallery || char_gallery {
                                925.
                            } else {
                                800.
                            },
                        );
                        if film || gallery || char_gallery {
                            base.with_scale_factor_override(1.)
                        } else {
                            base
                        }
                    },
                    ..default()
                }),
                ..default()
            }),
    )
    .add_plugins((
        sky::SkyPlugin,
        water::WaterPlugin,
        atlas::AtlasPlugin,
        lanterns::LanternPlugin,
        surface::SurfacePlugin,
        lightning::LightningPlugin,
        splash::SplashPlugin,
        trail::TrailPlugin,
        ranger::RangerPlugin,
        horse::HorsePlugin,
        ambience::AmbiencePlugin,
        audio::SoundPlugin,
        character::CharacterPlugin,
        interaction::InteractionPlugin,
        network::NetworkPlugin,
    ))
    .add_plugins((
        character::MountPlugin,
        boat::BoatPlugin,
        window_light::WindowLightPlugin,
    ))
    .add_systems(
        Update,
        (textures::filter_maps, light::filter_sky, mill_sails),
    )
    .add_systems(PostUpdate, configure_scene_visibility)
    .add_systems(Startup, (setup, weather::setup, hud::setup))
    .add_systems(
        Update,
        (
            bind_hinges,
            controls,
            casement::animate,
            animate,
            cull_interior_lights,
            weather::weather,
            weather::wet_stone,
            weather::fall,
            hud::refresh,
        )
            .chain(),
    );
    if film || char_gallery {
        app.insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(
            std::time::Duration::from_secs_f64(1. / 30.),
        ));
    }
    if film {
        std::fs::create_dir_all("target/reel").unwrap();
        app.init_resource::<reel::Reel>()
            .add_systems(Update, reel::drive.after(controls).before(animate))
            .add_systems(Last, reel::capture);
    }
    if film || gallery || char_gallery {
        let mut daylight = sky::Daylight::default();
        daylight.set_preset(sky::DAY, true);
        daylight.cycle = false;
        app.insert_resource(daylight);
        app.insert_resource(audio::Mix {
            muted: true,
            volume: 0.55,
        });
    }
    if gallery {
        app.insert_resource(gallery::Tour)
            .add_systems(Last, gallery::capture);
    }
    if char_gallery {
        app.insert_resource(gallery::CharacterTour)
            .add_systems(Last, gallery::capture_characters);
    }
    app.run();
}

pub fn setup(
    mut commands: Commands,
    assets: Res<AssetServer>,
    layout: Res<Layout>,
    mut images: ResMut<Assets<Image>>,
) {
    let mut film = bevy::render::view::ColorGrading::default();
    film.global.post_saturation = 0.99;
    film.shadows.contrast = 1.02;
    film.midtones.contrast = 1.07;
    film.highlights.saturation = 0.96;
    commands.spawn((
        film,
        Camera3d::default(),
        Camera {
            hdr: true,
            ..default()
        },
        Exposure { ev100: 12. },
        light::probe(&mut images),
        bevy::core_pipeline::bloom::Bloom {
            intensity: 0.048,
            low_frequency_boost: 0.34,
            ..bevy::core_pipeline::bloom::Bloom::NATURAL
        },
        Tonemapping::TonyMcMapface,
        Msaa::Off,
        bevy::pbr::ScreenSpaceAmbientOcclusion {
            quality_level: bevy::pbr::ScreenSpaceAmbientOcclusionQualityLevel::High,
            constant_object_thickness: 0.38,
        },
        bevy::core_pipeline::smaa::Smaa {
            preset: bevy::core_pipeline::smaa::SmaaPreset::Ultra,
        },
        bevy::core_pipeline::contrast_adaptive_sharpening::ContrastAdaptiveSharpening {
            sharpening_strength: 0.19,
            ..default()
        },
        Projection::Perspective(PerspectiveProjection {
            near: 0.045,
            far: 3800.,
            ..default()
        }),
        DistanceFog::default(),
        Transform::default(),
    ));
    commands.spawn((
        DirectionalLight {
            illuminance: 26000.,
            shadows_enabled: true,
            shadow_depth_bias: 0.013,
            shadow_normal_bias: 1.05,
            ..default()
        },
        Transform::from_xyz(-81., 46., 61.).looking_at(Vec3::ZERO, Vec3::Y),
        CascadeShadowConfigBuilder {
            num_cascades: 4,
            minimum_distance: 0.1,
            first_cascade_far_bound: 17.,
            maximum_distance: 430.,
            overlap_proportion: 0.23,
        }
        .build(),
    ));
    // Locally warm pools of light beneath the vaulted ceilings (distance-culled by camera).
    for &[x, y, z, power] in &layout.lights {
        let range = if power > 600. { 16. } else { 6.5 };
        let intensity = power * 1210.;
        commands.spawn((
            InteriorLight { intensity },
            PointLight {
                color: Color::srgb(1., 0.775, 0.56),
                intensity,
                range,
                radius: 0.25,
                ..default()
            },
            Transform::from_xyz(x, z, -y),
            Visibility::Hidden,
        ));
    }
    commands.spawn(SceneRoot(
        assets.load(GltfAssetLabel::Scene(0).from_asset("auremont.glb")),
    ));
}

#[derive(Component)]
struct InteriorLight {
    intensity: f32,
}

fn cull_interior_lights(
    camera: Single<&Transform, With<Camera3d>>,
    mut lights: Query<
        (&InteriorLight, &Transform, &mut PointLight, &mut Visibility),
        Without<Camera3d>,
    >,
    mut last_cam: Local<Option<Vec3>>,
) {
    let cam_pos = camera.translation;
    if last_cam.is_some_and(|prev| prev.distance_squared(cam_pos) < 0.25 * 0.25) {
        return;
    }
    *last_cam = Some(cam_pos);
    for (source, tr, mut light, mut vis) in &mut lights {
        let cutoff = light.range + 46.0;
        let distance_sq = tr.translation.distance_squared(cam_pos);
        let next = if distance_sq < cutoff * cutoff {
            // Ease out the glow visible through open windows before culling.
            let t = ((cutoff - distance_sq.sqrt()) / 16.).min(1.);
            let intensity = source.intensity * (t * t * (3. - 2. * t));
            if light.intensity != intensity {
                light.intensity = intensity;
            }
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != next {
            *vis = next;
        }
    }
}

fn configure_scene_visibility(
    mut commands: Commands,
    added: Query<
        (
            Entity,
            &Mesh3d,
            &bevy::gltf::GltfMaterialName,
            &Parent,
            &Aabb,
            &MeshMaterial3d<StandardMaterial>,
        ),
        Added<Mesh3d>,
    >,
    names: Query<&Name>,
    materials: Res<Assets<StandardMaterial>>,
) {
    for (entity, mesh, label, parent, bounds, material) in &added {
        let name = label.0.as_str();
        let backdrop = names.get(parent.get()).is_ok_and(|s| {
            s.starts_with("Alps |")
                || s.starts_with("Boundary")
                || s.starts_with("Lake |")
                || s.starts_with("Skerry")
                || s.starts_with("Falls")
        });
        if matches!(name, "glow" | "water") || backdrop {
            commands.entity(entity).insert(bevy::pbr::NotShadowCaster);
            continue;
        }
        // Small ornaments are separate draws even when only a few pixels wide.
        // Keep the building shell, window panes, doors and cutout canopies intact.
        let ornament = matches!(
            name,
            "gold" | "iron" | "moss" | "leaf" | "autumn" | "flower"
        ) || (name.starts_with('#')
            && materials
                .get(material.id())
                .is_some_and(|m| m.alpha_mode == AlphaMode::Opaque));
        if !ornament
            || !mesh
                .0
                .path()
                .is_some_and(|p| p.path() == std::path::Path::new("auremont.glb"))
        {
            continue;
        }
        let diameter = bounds.half_extents.length() * 2.;
        let cutoff = match diameter {
            d if d < 1. => 140.,
            d if d < 4. => 230.,
            d if d < 12. => 330.,
            d if d < 25. => 500.,
            _ => continue,
        };
        // Static batches have vertices in world coordinates and share an origin.
        commands.entity(entity).insert(VisibilityRange {
            use_aabb: true,
            ..VisibilityRange::abrupt(0., cutoff)
        });
    }
}

pub fn bind_hinges(
    mut commands: Commands,
    town: Res<Town>,
    mut view: ResMut<View>,
    named: Query<(Entity, &Name), (Added<Name>, Without<Mesh3d>)>,
    mut count: Local<usize>,
    mut windows: ResMut<casement::Windows>,
    surface: Res<surface::Surface>,
) {
    for (entity, name) in &named {
        if let Some(key) = name.strip_prefix("Window_") {
            windows.bind(key, entity);
            continue;
        }
        if name.as_str() == "Mill rotor" {
            commands.entity(entity).insert(Mill);
            continue;
        }
        let Some(spec) = name.strip_prefix("Door_") else {
            continue;
        };
        let (key, side) = spec.rsplit_once('_').expect("Hinge side");
        let index = town
            .doors
            .iter()
            .position(|door| door.key == key)
            .expect("Door missing in layout");
        let d = &town.doors[index];
        debug_assert!((ground(Vec2::new(d.x, d.y)) - d.z).abs() < 0.1);
        commands.entity(entity).insert(Hinge {
            index,
            sign: if side == "L" { 1. } else { -1. },
        });
        *count += 1;
    }
    if !view.ready
        && surface.ready
        && *count
            == town
                .doors
                .iter()
                .map(|d| 1 + usize::from(d.double))
                .sum::<usize>()
    {
        view.ready = true;
        info!(
            "Loaded {} interactive entrances, {} door leaves and {} windows",
            town.doors.len(),
            *count,
            windows.len()
        );
    }
}

#[derive(bevy::ecs::system::SystemParam)]
pub struct ControlContext<'w> {
    windows: ResMut<'w, casement::Windows>,
    filming: Option<Res<'w, reel::Reel>>,
    gallery: Option<Res<'w, gallery::Tour>>,
    char_gallery: Option<Res<'w, gallery::CharacterTour>>,
    network: Option<Res<'w, network::NetworkState>>,
    interaction: Option<ResMut<'w, interaction::InteractionState>>,
    surfaces: Res<'w, surface::Surface>,
    lake: Res<'w, motion::Lake>,
}

#[allow(clippy::too_many_arguments)]
pub fn controls(
    mut commands: Commands,
    keys: Res<ButtonInput<KeyCode>>,
    buttons: Res<ButtonInput<MouseButton>>,
    mouse: Res<AccumulatedMouseMotion>,
    scroll: Res<AccumulatedMouseScroll>,
    time: Res<Time>,
    mut view: ResMut<View>,
    mut town: ResMut<Town>,
    mut daylight: ResMut<sky::Daylight>,
    mut window: Single<&mut Window>,
    atlas: Res<atlas::Atlas>,
    camera: Single<(&Camera, &GlobalTransform), With<Camera3d>>,
    mut ctx: ControlContext,
    mut shot_id: Local<u32>,
) {
    use KeyCode::*;
    view.travel_failed = (view.travel_failed - time.delta_secs()).max(0.);
    if ctx.gallery.is_some()
        || ctx.char_gallery.is_some()
        || ctx.filming.is_some()
        || atlas.open
        || keys.just_pressed(KeyM)
    {
        return;
    }
    let dt = time.delta_secs().min(0.068);
    let v = &mut *view;
    v.window_target = None;
    v.capture_toast = (v.capture_toast - dt).max(0.);
    if keys.just_pressed(KeyH) {
        v.hidden = !v.hidden;
    }
    if !v.ready {
        return;
    }
    if keys.just_pressed(KeyK) {
        *shot_id += 1;
        let _ = std::fs::create_dir_all("previews");
        let name = format!("previews/capture_{:03}.png", *shot_id);
        commands
            .spawn(Screenshot::primary_window())
            .observe(save_to_disk(name.clone()));
        v.capture_label = name;
        v.capture_toast = 2.4;
    }
    if keys.just_pressed(Tab) || keys.just_pressed(Enter) {
        v.aerial = !v.aerial;
        if v.aerial {
            v.auto_walk = false;
            v.target = motion::point(v.pos, (v.motion.feet + 8.).max(6.));
            v.pitch = v.pitch.max(0.42);
        }
    }
    if keys.just_pressed(KeyG) && v.aerial {
        v.aerial = false;
    }
    if keys.just_pressed(KeyV) {
        v.third = !v.third;
    }
    if keys.just_pressed(KeyJ) {
        v.jump(28);
        v.third = true;
    }
    let online_or_connecting = ctx
        .network
        .as_ref()
        .is_some_and(|n| n.is_active_or_connecting());
    if keys.just_pressed(KeyR) && !online_or_connecting {
        *v = View {
            ready: true,
            ..default()
        };
        *daylight = sky::Daylight::default();
        if let Some(ref mut inter) = ctx.interaction {
            if let Some(old_prop) = inter.prop_entity.take() {
                commands.entity(old_prop).despawn_recursive();
            }
            inter.reset_offline();
            let knight = *inter.actor(CharacterRole::Knight);
            v.horse_pos = knight.horse_pos;
            v.horse_heading = knight.horse_heading;
        }
    }
    for (n, key) in [
        Digit1, Digit2, Digit3, Digit4, Digit5, Digit6, Digit7, Digit8, Digit9, Digit0,
    ]
    .iter()
    .enumerate()
    {
        if keys.just_pressed(*key) {
            v.jump(n)
        }
    }
    let turn = |left, right| f32::from(keys.pressed(right)) - f32::from(keys.pressed(left));
    let mut drag = mouse.delta;
    if v.aerial || keys.just_pressed(Escape) || !window.focused {
        window.cursor_options.grab_mode = CursorGrabMode::None;
        window.cursor_options.visible = true;
    } else if buttons.just_pressed(MouseButton::Left) && window.focused {
        window.cursor_options.grab_mode = CursorGrabMode::Locked;
        window.cursor_options.visible = false;
        drag = Vec2::ZERO;
    }
    if window.cursor_options.visible
        && !buttons.pressed(MouseButton::Right)
        && !(v.aerial && buttons.pressed(MouseButton::Left))
    {
        drag = Vec2::ZERO;
    }
    let fast = keys.pressed(ShiftLeft) || keys.pressed(ShiftRight);
    let dx = turn(KeyA, KeyD);
    let mut dy = turn(KeyS, KeyW);
    let spin = turn(ArrowLeft, ArrowRight) * dt * 1.63;
    let elevation = turn(ArrowDown, ArrowUp) * dt * 1.37;
    let scroll_k = if scroll.unit == MouseScrollUnit::Line {
        0.092
    } else {
        0.003
    };
    if v.aerial {
        if fast && buttons.just_pressed(MouseButton::Left) {
            let (cam, transform) = *camera;
            if let Some(ray) = window
                .cursor_position()
                .and_then(|cursor| cam.viewport_to_world(transform, cursor).ok())
            {
                let world = motion::World {
                    town: &town,
                    surface: &ctx.surfaces,
                    lake: &ctx.lake,
                };
                if travel::from_ray(v, &world, ray) {
                    if let Some(interaction) = ctx.interaction.as_deref_mut() {
                        interaction.cancel_local(InteractionEndReason::Cancelled);
                    }
                }
            }
            return;
        }
        if keys.just_pressed(KeyE) && !online_or_connecting {
            ctx.windows.toggle_all();
        }
        v.yaw += spin - drag.x * 0.004;
        v.pitch = (v.pitch + elevation + drag.y * 0.0038).clamp(0.055, 1.5);
        v.radius = (v.radius * (-scroll.delta.y * scroll_k).exp()).clamp(21., 2030.);
        let right = Vec3::new(v.yaw.cos(), 0., -v.yaw.sin());
        let front = Vec3::Y.cross(right);
        v.target += (right * dx + front * dy) * dt * if fast { 107. } else { 32. };
        v.target = v
            .target
            .clamp(Vec3::new(-1727., 6., -1727.), Vec3::new(1727., 280., 1727.));
        if motion::wilderness(Vec2::new(v.target.x, -v.target.z)) {
            let height = ctx
                .surfaces
                .cast(v.target.with_y(320.), Vec3::NEG_Y, 325.)
                .map_or(6., |hit| (hit.point.y + 8.).max(6.));
            v.target.y += (height - v.target.y) * (1. - (-dt * 7.).exp());
        } else if v.target.y > 85. {
            v.target.y = 85.;
        }
    } else {
        if keys.just_pressed(KeyX) && v.boats.active.is_none() {
            v.auto_walk = !v.auto_walk;
        }
        if keys.pressed(KeyS) {
            v.auto_walk = false;
        }
        if v.auto_walk && dy == 0. {
            dy = 1.;
        }
        if v.third && scroll.delta.y.abs() > 0.0001 {
            v.zoom = (v.zoom * (-scroll.delta.y * scroll_k * 1.15).exp()).clamp(0.55, 1.95);
        }
        v.heading += spin + drag.x * 0.0024;
        v.tilt = (v.tilt + elevation - drag.y * 0.0024).clamp(-1.36, 1.39);
        let heading = v.direction();
        let wish = (heading * dy - heading.perp() * dx).normalize_or_zero();
        let input = motion::Input {
            wish,
            facing: heading,
            axis: Vec2::new(dx, dy),
            jump: keys.just_pressed(Space),
            grip: keys.just_pressed(KeyC),
            roll: keys.just_pressed(KeyQ),
            run: fast,
            free_orbit: v.third,
        };
        let world = motion::World {
            town: &town,
            surface: &ctx.surfaces,
            lake: &ctx.lake,
        };
        let boat_action = keys.just_pressed(KeyE) && boat::hint(v).is_some();
        if ctx.surfaces.ready {
            v.horse_hint = (v.horse_hint - dt).max(0.);
            if keys.just_pressed(KeyG) && v.boats.active.is_none() && !boat_action {
                riding::toggle(v, &world);
            }
            let boarded_or_left = boat_action && boat::toggle(v, &world);
            if v.boats.active.is_some() {
                boat::row(v, &input, &world, dt);
            } else if v.mounted {
                riding::ride(v, &input, &world, dt)
            } else if !boarded_or_left {
                let previous = v.pos;
                v.motion.advance(&mut v.pos, &input, &world, dt);
                boat::avoid_hulls(v, previous);
            }
        }
        if let Some(pin) = v.waypoint {
            if v.pos.distance(pin * PLAN) < 6. {
                v.waypoint = None;
            }
        }
        v.blocked = (v.blocked - dt).max(0.);
        if !boat_action && v.boats.active.is_none() && boat::hint(v).is_none() {
            let door = v.near_door(&town);
            v.window_target = ctx.windows.target(v, door.map(|i| &town.doors[i]));
            if !online_or_connecting && keys.just_pressed(KeyE) {
                if let Some(i) = v.window_target {
                    let open = !ctx.windows.is_open(i);
                    ctx.windows.set_open(i, open);
                } else if let Some(i) = door {
                    v.blocked = if town.toggle(i, v.pos) { 0. } else { 1.4 };
                }
            }
        }
    }
    town.tick(dt, v.pos);
}

pub fn ground(p: Vec2) -> f32 {
    let p = p / PLAN;
    if p.x.abs() > 58. || p.y > 170. {
        0.
    } else if p.y >= 74. {
        4.5 + 20.5 * ((p.y - 74.) / 34.).min(1.)
    } else if p.y >= 16. {
        4.5
    } else if p.x.abs() < 5.15 {
        ((p.y - 3.) * (4.5 / 13.)).max(0.)
    } else {
        0.
    }
}

#[derive(Default)]
pub struct CameraSwoop {
    prev_aerial: Option<bool>,
    prev_role: Option<CharacterRole>,
    from_tr: Transform,
    from_fov: f32,
    t: f32,
}

#[allow(clippy::too_many_arguments)]
pub fn animate(
    view: Res<View>,
    town: Res<Town>,
    mut hinges: Query<(&Hinge, &mut Transform), Without<Camera3d>>,
    mut cam: Single<(&mut Transform, &mut Projection), With<Camera3d>>,
    window: Single<&Window>,
    surfaces: Res<surface::Surface>,
    filming: Option<Res<reel::Reel>>,
    gallery: Option<Res<gallery::Tour>>,
    char_gallery: Option<Res<gallery::CharacterTour>>,
    interaction: Option<Res<interaction::InteractionState>>,
    mut rig: Local<chase::Rig>,
    mut swoop: Local<CameraSwoop>,
    time: Res<Time>,
) {
    for (hinge, mut tr) in &mut hinges {
        let d = &town.doors[hinge.index];
        tr.rotation = Quat::from_rotation_y(d.a + hinge.sign * d.amount * FRAC_PI_2);
    }
    let v = &*view;
    let (tr, projection) = &mut *cam;
    let Projection::Perspective(proj) = &mut **projection else {
        return;
    };
    let dt = time.delta_secs();
    let scripted = filming.is_some() || gallery.is_some() || char_gallery.is_some();

    let (target_tr, target_fov) = if v.aerial {
        rig.reset();
        let aspect = window.width() / window.height().max(1.);
        let fov = (2. * (0.516 / aspect).atan()).max(0.64);
        let offset = Vec3::new(
            v.yaw.sin() * v.pitch.cos(),
            v.pitch.sin(),
            v.yaw.cos() * v.pitch.cos(),
        );
        (
            Transform::from_translation(v.target + offset * v.radius).looking_at(v.target, Vec3::Y),
            fov,
        )
    } else if v.third {
        let cam_tr = chase::camera(v, &surfaces, &mut rig, dt);
        (cam_tr, rig.fov())
    } else {
        rig.reset();
        (
            Transform::from_xyz(
                v.pos.x,
                if v.boats.active.is_some() {
                    v.motion.feet + 1.35
                } else {
                    v.motion.eye() + if v.mounted { 0.97 } else { 0. }
                },
                -v.pos.y,
            )
            .with_rotation(Quat::from_rotation_y(-v.heading) * Quat::from_rotation_x(v.tilt)),
            1.198,
        )
    };

    let current_role = interaction.as_ref().map(|i| i.local_role);
    if scripted || !v.ready {
        swoop.prev_aerial = Some(v.aerial);
        swoop.prev_role = current_role;
        swoop.t = 1.;
        **tr = target_tr;
        proj.fov = target_fov;
        return;
    }

    let role_changed = matches!((swoop.prev_role, current_role), (Some(a), Some(b)) if a != b);
    if let Some(prev) = swoop.prev_aerial {
        if prev != v.aerial || role_changed {
            swoop.from_tr = **tr;
            swoop.from_fov = proj.fov;
            swoop.t = 0.;
        }
    } else {
        swoop.t = 1.;
    }
    swoop.prev_aerial = Some(v.aerial);
    swoop.prev_role = current_role;

    if swoop.t < 1. {
        swoop.t = (swoop.t + dt / 0.52).min(1.);
        let s = swoop.t * swoop.t * (3. - 2. * swoop.t);
        **tr = Transform {
            translation: swoop.from_tr.translation.lerp(target_tr.translation, s),
            rotation: swoop.from_tr.rotation.slerp(target_tr.rotation, s),
            scale: Vec3::ONE,
        };
        proj.fov = swoop.from_fov + (target_fov - swoop.from_fov) * s;
    } else {
        **tr = target_tr;
        proj.fov = target_fov;
    }
}

pub fn mill_sails(
    time: Res<Time>,
    sky: Res<sky::Sky>,
    mut sails: Query<&mut Transform, With<Mill>>,
) {
    for mut tr in &mut sails {
        tr.rotate_local_z(-time.delta_secs() * (0.34 + sky.storm * 0.23));
    }
}
