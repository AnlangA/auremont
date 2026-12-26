//! Local game mix. Audio device settings, including the system volume, are untouched.
use crate::{
    lightning::Storm,
    motion::{Action, Lake},
    surface::Surface,
    weather::Climate,
    Layout, Town, View,
};
use bevy::{
    audio::{SpatialScale, Volume},
    prelude::*,
    transform::TransformSystem,
};
use std::{collections::HashMap, f32::consts::TAU, fs};

pub struct SoundPlugin;

impl Plugin for SoundPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Mix>()
            .add_systems(Startup, setup)
            .add_systems(Update, adjust)
            // Camera, character, hinges and sky are all updated by this point.
            .add_systems(
                PostUpdate,
                (soundscape, effects)
                    .chain()
                    .before(TransformSystem::TransformPropagate),
            );
    }
}

#[derive(Resource)]
pub struct Mix {
    pub muted: bool,
    pub volume: f32,
}

impl Default for Mix {
    fn default() -> Self {
        Self {
            muted: false,
            volume: 0.55,
        }
    }
}

impl Mix {
    fn gain(&self) -> f32 {
        if self.muted {
            0.
        } else {
            self.volume
        }
    }
}

fn adjust(keys: Res<ButtonInput<KeyCode>>, mut mix: ResMut<Mix>) {
    if keys.just_pressed(KeyCode::KeyN) {
        mix.muted = !mix.muted;
        if !mix.muted && mix.volume == 0. {
            mix.volume = 0.05;
        }
    }
    let step = i32::from(keys.just_pressed(KeyCode::BracketRight))
        - i32::from(keys.just_pressed(KeyCode::BracketLeft));
    if step != 0 {
        mix.volume = ((mix.volume * 20.).round() + step as f32).clamp(0., 20.) / 20.;
        mix.muted = mix.volume == 0.;
    }
}

#[derive(Resource)]
struct Bank {
    samples: HashMap<&'static str, Handle<AudioSource>>,
}

// Probe the same lake mask the swimmer uses, in concentric rings, so river
// crossings and quays both hear lapping waves.
fn proximity(lake: &Lake, p: Vec2, height: f32) -> f32 {
    if height > 30. {
        return 0.;
    }
    let weight = if lake.contains(p) {
        1.
    } else {
        [2., 6., 12., 22., 32.]
            .into_iter()
            .find(|&r| {
                (0..12).any(|i| lake.contains(p + Vec2::from_angle(i as f32 * TAU / 12.) * r))
            })
            .map_or(0., |r| 1. - r / 36.)
    };
    weight * (1. - height.max(0.) / 30.)
}

/// A roof damps high frequencies. Filter an independent copy of the PCM16
/// recording once, then crossfade the two synchronous beds at doorways.
fn under_roof(mut wav: Vec<u8>) -> Vec<u8> {
    let channels = wav[22] as usize;
    let hz = u32::from_le_bytes(wav[24..28].try_into().unwrap()) as f32;
    let alpha = 1. - (-TAU * 950. / hz).exp();
    let mut state = [0.; 2];
    // Warm up from the tail so the filter also wraps at the loop boundary.
    let tail = wav.len().saturating_sub(channels * 512).max(44);
    for (i, x) in wav[tail..].as_chunks::<2>().0.iter().enumerate() {
        let s = &mut state[i % channels];
        *s += alpha * (i16::from_le_bytes(*x) as f32 - *s);
    }
    for (i, x) in wav[44..].as_chunks_mut::<2>().0.iter_mut().enumerate() {
        let s = &mut state[i % channels];
        *s += alpha * (i16::from_le_bytes(*x) as f32 - *s);
        *x = (*s as i16).to_le_bytes();
    }
    wav
}

#[derive(Component)]
struct Bed {
    index: usize,
    filtered: bool,
}

#[derive(Component)]
struct Shot(f32);

const CLIPS: [&str; 13] = [
    "valley", "rain", "lake", "open", "close", "stone", "wood", "grass", "rung", "stroke",
    "splash", "thunder", "hoof",
];

fn setup(mut commands: Commands, mut sources: ResMut<Assets<AudioSource>>) {
    let assets = crate::asset_dir();
    let mut samples = HashMap::new();
    for (index, name) in CLIPS.into_iter().enumerate() {
        let Ok(wav) = fs::read(assets.join("audio").join(format!("{name}.wav"))) else {
            warn!("Missing cue: {name}");
            continue;
        };
        if wav.len() <= 44
            || &wav[..4] != b"RIFF"
            || &wav[8..16] != b"WAVEfmt "
            || !(1..=2).contains(&wav[22])
            || wav[20] != 1
            || wav[34] != 16
            || &wav[36..40] != b"data"
        {
            warn!("Unexpected PCM format: {name}");
            continue;
        }
        let clip = sources.add(AudioSource {
            bytes: wav.clone().into(),
        });
        if index < 3 {
            let muffled = sources.add(AudioSource {
                bytes: under_roof(wav).into(),
            });
            for (filtered, handle) in [(false, clip.clone()), (true, muffled)] {
                commands.spawn((
                    Bed { index, filtered },
                    AudioPlayer::new(handle),
                    PlaybackSettings::LOOP.with_volume(Volume::ZERO),
                ));
            }
        }
        samples.insert(name, clip);
    }
    info!("Loaded {} environmental and action sounds", samples.len());
    commands.insert_resource(Bank { samples });
    commands.spawn((SpatialListener::new(0.52), Transform::default()));
}

#[derive(Default)]
struct Ambience {
    interior: f32,
    levels: [f32; 3],
}

fn soundscape(
    time: Res<Time>,
    view: Res<View>,
    climate: Res<Climate>,
    layout: Res<Layout>,
    mix: Res<Mix>,
    lake: Res<Lake>,
    mut state: Local<Ambience>,
    beds: Query<(&Bed, &AudioSink)>,
    camera: Single<&Transform, With<Camera3d>>,
    mut ears: Single<&mut Transform, (With<SpatialListener>, Without<Camera3d>)>,
    shots: Query<(&Shot, Option<&AudioSink>, Option<&SpatialAudioSink>)>,
) {
    ears.rotation = camera.rotation;
    ears.translation = if view.aerial {
        camera.translation
    } else {
        Vec3::new(view.pos.x, view.motion.feet + 1.4, -view.pos.y)
    };
    let dt = time.delta_secs();
    let sheltered = !view.aerial && layout.covered(view.pos, view.motion.feet + 1.45);
    state.interior += (f32::from(sheltered) - state.interior) * (1. - (-dt * 4.8).exp());
    let shore = if view.aerial {
        0.23
    } else if view.motion.action == Action::Swim {
        1.35
    } else {
        proximity(&lake, view.pos, view.motion.feet)
    };
    let drizzle = climate.rain();
    let target = [
        (0.21 + 0.065 * climate.wind()) * (1. - drizzle * 0.85 - climate.snow() * 0.56),
        0.38 * drizzle,
        (0.26 + 0.055 * climate.wind()) * shore,
    ];
    for (cur, want) in state.levels.iter_mut().zip(target) {
        *cur += (want - *cur) * (1. - (-dt * 2.6).exp());
    }
    for (bed, sink) in &beds {
        let roof = if bed.filtered {
            state.interior * [0.22, 0.48, 0.30][bed.index]
        } else {
            1. - state.interior
        };
        sink.set_volume(mix.gain() * roof * state.levels[bed.index]);
    }
    // Live control also affects long tails and the spatial sinks already in flight.
    if mix.is_changed() {
        for (shot, normal, spatial) in &shots {
            if let Some(sink) = normal {
                sink.set_volume(shot.0 * mix.gain())
            }
            if let Some(sink) = spatial {
                sink.set_volume(shot.0 * mix.gain())
            }
        }
    }
}

#[derive(Default)]
struct Sequence {
    doors: Vec<bool>,
    action: Option<Action>,
    mounted: bool,
    blade_wet: bool,
    phase: f32,
    last: Vec2,
    seed: u32,
    delay: Option<(f32, f32)>,
    strike: u64,
    cooldown: f32,
}

fn effects(
    mut commands: Commands,
    time: Res<Time>,
    view: Res<View>,
    layout: Res<Layout>,
    town: Res<Town>,
    surface: Option<Res<Surface>>,
    storm: Res<Storm>,
    mix: Res<Mix>,
    bank: Res<Bank>,
    mut seq: Local<Sequence>,
    audible: Query<&AudioSink, With<Bed>>,
) {
    if !view.ready {
        return;
    }
    let dt = time.delta_secs();
    let mut seed = seq.seed;
    let mut play = |name: &str, gain: f32, rate: f32, at: Option<Vec3>| {
        if mix.gain() == 0. || audible.is_empty() {
            return;
        }
        let Some(clip) = bank.samples.get(name) else {
            return;
        };
        seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
        let variation = seed as f32 / u32::MAX as f32 - 0.5;
        let gain = gain * (1. + variation * 0.14);
        let settings = PlaybackSettings::DESPAWN
            .with_speed(rate * (1. + variation * 0.13))
            .with_volume(Volume::new(gain * mix.gain()));
        let mut entity = commands.spawn((Shot(gain), AudioPlayer::new(clip.clone())));
        if let Some(p) = at {
            entity.insert((
                Transform::from_translation(p),
                settings
                    .with_spatial(true)
                    .with_spatial_scale(SpatialScale::new(0.29)),
            ));
        } else {
            entity.insert(settings);
        }
    };
    // A distant strike reaches the ear later than the illumination.
    if seq.strike != storm.event {
        seq.strike = storm.event;
        seq.delay = Some((storm.distance / 343., storm.distance));
    }
    if let Some((remaining, distance)) = seq.delay {
        if remaining <= dt {
            let cover = if !view.aerial && layout.covered(view.pos, view.motion.feet + 1.5) {
                0.55
            } else {
                1.
            };
            play("thunder", 0.88 * cover / (1. + distance / 750.), 1., None);
            seq.delay = None;
        } else {
            seq.delay = Some((remaining - dt, distance))
        }
    }
    if seq.doors.len() != town.doors.len() {
        seq.doors = town.doors.iter().map(|d| d.open).collect();
    }
    for (d, open) in town.doors.iter().zip(&mut seq.doors) {
        if d.open != *open {
            *open = d.open;
            play(
                if d.open { "open" } else { "close" },
                0.72,
                if d.double { 0.82 } else { 1. },
                Some(Vec3::new(d.x, d.z + 1.28, -d.y)),
            );
        }
    }
    use Action::*;
    let m = &view.motion;
    let a = m.action;
    let prev = seq.action.unwrap_or(a);
    let phase = m.phase.rem_euclid(1.);
    // A cycle has two foot plants. Ignore motion caused by fast travel.
    let contacts = if view.mounted { 3. } else { 2. };
    let half = (phase * contacts).floor() != (seq.phase * contacts).floor();
    let changed = prev != a;
    if !view.aerial && seq.action.is_some() && seq.mounted != view.mounted {
        play("hoof", 0.52, if view.mounted { 1.06 } else { 0.88 }, None);
        play("wood", 0.24, if view.mounted { 1.15 } else { 0.92 }, None);
    }
    seq.mounted = view.mounted;
    let blade_wet = view
        .boats
        .active
        .is_some_and(|id| view.boats.skiffs[id].blade_tip(1.).y < crate::motion::WATER);
    if blade_wet && !seq.blade_wet && !view.aerial {
        play("stroke", 0.45, 0.9, None);
    }
    seq.blade_wet = blade_wet;
    seq.cooldown = (seq.cooldown - dt).max(0.);
    if !view.aerial && seq.action.is_some() && seq.last.distance(view.pos) < 4. {
        let foot = || {
            if view.mounted {
                return "hoof";
            }
            let pos = Vec3::new(view.pos.x, m.feet + 0.25, -view.pos.y);
            match surface
                .as_ref()
                .and_then(|s| s.cast(pos, Vec3::NEG_Y, 1.8))
                .map(|hit| hit.material)
            {
                Some(1) => "wood",
                Some(2) => "grass",
                _ => "stone",
            }
        };
        if a == Swim && changed {
            play("splash", 0.68, 1., None);
            seq.cooldown = 0.42;
        } else if matches!(prev, Fall | Jump) && matches!(a, Idle | Walk | Run | Roll) {
            play(foot(), 0.62, 0.79, None);
            seq.cooldown = 0.18;
        } else if a == Jump && changed {
            play(foot(), 0.27, 1.12, None);
        } else if a == Roll && changed {
            play("grass", 0.44, 0.75, None);
            play(foot(), 0.24, 0.77, None);
        } else if seq.cooldown == 0. && (half || changed) {
            match a {
                Walk | Run if m.speed > 0.20 => {
                    play(
                        foot(),
                        if a == Run { 0.48 } else { 0.36 },
                        if a == Run { 1.09 } else { 1. },
                        None,
                    );
                    seq.cooldown = 0.12;
                }
                Climb | Mantle => {
                    play("rung", 0.43, 1., None);
                    seq.cooldown = 0.19;
                }
                Swim if m.speed > 0.1 => {
                    play("stroke", 0.43, 1., None);
                    seq.cooldown = 0.31;
                }
                _ => {}
            }
        }
    }
    seq.action = if view.aerial { None } else { Some(a) };
    seq.phase = phase;
    seq.last = view.pos;
    seq.seed = seed;
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn controls_affect_the_game_mix() {
        let mut app = App::new();
        app.init_resource::<Mix>()
            .init_resource::<ButtonInput<KeyCode>>()
            .add_systems(Update, adjust);
        let mut press = |key| {
            let mut k = app.world_mut().resource_mut::<ButtonInput<KeyCode>>();
            k.reset_all();
            k.press(key);
            app.update();
            app.world().resource::<Mix>().gain()
        };
        assert_eq!(press(KeyCode::KeyN), 0.);
        assert_eq!(press(KeyCode::KeyN), 0.55);
        assert_eq!(press(KeyCode::BracketLeft), 0.50);
        for _ in 0..15 {
            press(KeyCode::BracketLeft);
        }
        assert_eq!(press(KeyCode::BracketLeft), 0.);
        for _ in 0..25 {
            press(KeyCode::BracketRight);
        }
        assert_eq!(press(KeyCode::BracketRight), 1.);
    }
    #[test]
    fn decode_cues_and_check_indoor_filter() {
        for name in CLIPS {
            let wav = fs::read(format!("assets/audio/{name}.wav")).unwrap();
            let clip = AudioSource {
                bytes: wav.clone().into(),
            };
            assert!(clip.decoder().any(|sample| sample != 0), "{name} is silent");
            let filtered = under_roof(wav.clone());
            assert_eq!(&filtered[..44], &wav[..44]);
            assert_eq!(filtered.len(), wav.len());
            assert_ne!(filtered, wav);
        }
    }
}
