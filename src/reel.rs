//! Scripted QA pass rendered by the same movement, lighting and camera systems.
use crate::{lightning, motion, surface, Camera3d, Climate, Town, View, PLAN};
use bevy::{
    prelude::*,
    render::view::screenshot::{save_to_disk, Screenshot},
};

#[derive(Resource, Default)]
pub struct Reel {
    frame: i32,
}

pub fn drive(
    mut state: ResMut<Reel>,
    mut view: ResMut<View>,
    mut town: ResMut<Town>,
    mut climate: ResMut<Climate>,
    surface: Res<surface::Surface>,
    lake: Res<motion::Lake>,
    mut storm: ResMut<lightning::Storm>,
    camera: Single<&Transform, With<Camera3d>>,
) {
    if !view.ready || !surface.ready {
        return;
    }
    let f = state.frame - 36;
    state.frame += 1;
    let v = &mut *view;
    v.hidden = true;
    climate.auto = false;
    let dt = 1. / 30.;
    let mut walk = 0.;
    let mut jumping = false;
    let mut rolling = false;
    let mut climbing = false;
    let mut fast = false;
    let mut heading = Vec2::Y;
    if f < 90 {
        let t = f.max(0) as f32 / 90.;
        v.yaw = 0.37 - 0.15 * t;
        v.radius = 257. - 24. * t;
        v.pitch = 0.128 - 0.054 * t;
    } else if f < 288 {
        let k = f - 90;
        if k == 0 {
            v.jump(0);
            v.pos.y = -52.4 * PLAN;
            v.tilt = 0.25;
        }
        fast = true;
        walk = if !(95..125).contains(&k) { 1. } else { 0. };
        rolling = k == 24;
        if k == 96 {
            let id = town.doors.iter().position(|d| d.key == "Gate").unwrap();
            info!(
                "Opening gate {:?} from {:?}",
                town.near(v.pos, heading),
                v.pos
            );
            assert_eq!(town.near(v.pos, heading), Some(id));
            assert!(town.toggle(id, v.pos));
        }
        if k >= 124 {
            v.tilt = (v.tilt + 0.003).min(0.4);
        }
    } else if f < 387 {
        let k = f - 288;
        if k == 0 {
            v.jump(1);
            v.pos = Vec2::new(-1.75, -19.4) * PLAN;
            v.tilt = 0.345;
        }
        jumping = k == 14;
        walk = if k < 74 { 1. } else { 0. };
        fast = true;
        v.heading = 0.075 + (k as f32 / 99.) * 0.185;
        v.tilt += 0.0019;
    } else if f < 498 {
        let k = f - 387;
        if k == 0 {
            v.jump(0);
            v.pos = Vec2::new(-6.90, -23.63) * PLAN;
            climate.set(2, true);
            v.tilt = 0.32;
        }
        heading = Vec2::NEG_X;
        climbing = k == 1;
        walk = if k > 3 && k < 83 { 1. } else { 0. };
        v.heading = -1.35 - 0.004 * k as f32;
        v.tilt = 0.32 - 0.0024 * k as f32;
    } else if f < 630 {
        let k = f - 498;
        if k == 0 {
            v.jump(28);
            v.pos.y = -12.6 * PLAN;
            v.tilt = 0.024;
            climate.set(0, true);
        }
        heading = Vec2::NEG_Y;
        fast = true;
        walk = 1.;
        jumping = k == 14;
        v.heading = std::f32::consts::PI - (k as f32 - 53.).max(0.) * 0.017;
    } else if f < 780 {
        let k = f - 630;
        if k == 0 {
            v.jump(32);
            v.pos = Vec2::new(0., -555.) * PLAN;
            v.tilt = 0.14;
            crate::riding::toggle(
                v,
                &motion::World {
                    surface: &surface,
                    lake: &lake,
                    town: &town,
                },
            );
            assert!(v.mounted);
        }
        v.heading = -0.81 + 1.52 * k as f32 / 150.;
        walk = 1.;
        fast = true;
        jumping = k == 61;
    } else {
        let k = f - 780;
        if k == 0 {
            v.aerial = true;
            v.yaw = 0.27;
            v.radius = 248.;
            v.pitch = 0.083;
            climate.set(4, true);
        }
        v.yaw += dt * 0.026;
        if k == 34 {
            storm.strike(camera.translation, *camera.forward());
        }
    }
    if !v.aerial {
        let cmd = motion::Input {
            axis: Vec2::Y * walk,
            wish: heading * walk,
            facing: heading,
            grip: climbing,
            jump: jumping,
            roll: rolling,
            run: fast,
            ..default()
        };
        let world = motion::World {
            surface: &surface,
            lake: &lake,
            town: &town,
        };
        if v.mounted {
            crate::riding::ride(v, &cmd, &world, dt);
        } else {
            v.motion.advance(&mut v.pos, &cmd, &world, dt);
        }
    }
    town.tick(dt, v.pos);
    if f % 15 == 0 {
        info!(
            "Reel {f} at {:?}, {:?}, z {:.2}",
            v.pos, v.motion.action, v.motion.feet
        );
    }
}

pub fn capture(mut commands: Commands, state: Res<Reel>, mut quit: EventWriter<AppExit>) {
    let f = state.frame - 37;
    if (0..900).contains(&f) {
        commands
            .spawn(Screenshot::primary_window())
            .observe(save_to_disk(format!("target/reel/{f:04}.png")));
    } else if f == 917 {
        quit.send(AppExit::Success);
    }
}
