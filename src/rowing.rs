//! The hull, oars and rower share one stroke phase, including when coasting.
use crate::{
    boat,
    character::{play_logical_anim_with_speed, CharacterManifest, CharacterRuntime, LogicalAnim},
    interaction::ActorControllerState,
};
use bevy::prelude::*;
use std::f32::consts::PI;

pub(crate) fn seated(actor: &ActorControllerState, manifest: &CharacterManifest) -> Transform {
    // The clip has the same hip height above the bench as above the saddle.
    // The rower faces aft while the controller's heading points to the bow.
    let mut seat = boat::seat(actor.pos, actor.facing);
    seat.translation.y += manifest.mount_seat_offset_y;
    seat.rotate_local_y(PI);
    seat
}

pub(crate) fn sync_stroke(
    runtime: &mut CharacterRuntime,
    phase: f32,
    players: &mut Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
) {
    play_logical_anim_with_speed(runtime, LogicalAnim::Row, 0.0, 0.0, players);
    let (Some(entity), Some(&node)) = (
        runtime.player_entity,
        runtime.anim_nodes.get(&LogicalAnim::Row),
    ) else {
        return;
    };
    // A replacement model without a rowing clip can hold its fallback pose.
    if runtime.anim_nodes.get(&LogicalAnim::Mount) == Some(&node) {
        return;
    }
    if let Ok((mut player, _)) = players.get_mut(entity) {
        if let Some(stroke) = player.animation_mut(node) {
            let start = runtime.row_start_secs;
            let period = runtime.clip_duration_secs(LogicalAnim::Row) - start;
            stroke.set_seek_time(start + phase.rem_euclid(1.0) * period);
        }
    }
}
