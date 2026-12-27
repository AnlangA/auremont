//! The fixed opening is the interaction target even when its sash has swung away.
use crate::{motion::Action, View};
use bevy::prelude::*;
use serde::Deserialize;
use std::{
    collections::{HashMap, HashSet},
    f32::consts::FRAC_PI_2,
};

#[derive(Deserialize)]
pub struct WindowLeaf {
    key: String,
    x: f32,
    y: f32,
    z: f32,
    w: f32,
    h: f32,
    a: f32,
    #[serde(default)]
    passage: bool,
    #[serde(skip)]
    entity: Option<Entity>,
    #[serde(default)]
    open: bool,
    #[serde(skip)]
    phase: f32,
}

#[derive(Resource, Default)]
pub struct Windows {
    panes: Vec<WindowLeaf>,
    moving: HashSet<usize>,
    nearby: HashMap<IVec2, Vec<usize>>,
}

const REACH: f32 = 4.8;

fn cell(pos: Vec2) -> IVec2 {
    (pos / 8.).floor().as_ivec2()
}

impl Windows {
    pub fn new(panes: Vec<WindowLeaf>) -> Self {
        let mut nearby = HashMap::<IVec2, Vec<usize>>::new();
        let mut moving = HashSet::new();
        for (i, pane) in panes.iter().enumerate() {
            if pane.open {
                moving.insert(i);
            }
            let center = Vec2::new(pane.x, pane.y);
            let radius = Vec2::splat(REACH + pane.w * 0.5);
            let lo = cell(center - radius);
            let hi = cell(center + radius);
            for x in lo.x..=hi.x {
                for y in lo.y..=hi.y {
                    nearby.entry(IVec2::new(x, y)).or_default().push(i);
                }
            }
        }
        Self {
            panes,
            nearby,
            moving,
        }
    }

    pub fn bind(&mut self, key: &str, entity: Entity) {
        let index: usize = key
            .strip_prefix('W')
            .unwrap()
            .parse()
            .expect("Window index");
        let pane = &mut self.panes[index];
        assert_eq!(pane.key, key, "Window missing in layout");
        pane.entity = Some(entity);
    }

    pub fn len(&self) -> usize {
        self.panes.len()
    }

    pub fn is_empty(&self) -> bool {
        self.panes.is_empty()
    }

    pub fn is_open(&self, index: usize) -> bool {
        self.panes[index].open
    }

    pub(crate) fn is_moving(&self) -> bool {
        !self.moving.is_empty()
    }

    pub fn is_passage(&self, index: usize) -> bool {
        self.panes[index].passage
    }

    pub(crate) fn threshold(&self, index: usize) -> (Vec2, Vec2, f32) {
        let pane = &self.panes[index];
        (
            Vec2::new(pane.x, pane.y),
            Vec2::from_angle(pane.a).perp(),
            pane.z,
        )
    }

    pub fn set_open(&mut self, index: usize, open: bool) {
        let Some(pane) = self.panes.get_mut(index) else {
            return;
        };
        if open == pane.open {
            return;
        }
        self.moving.insert(index);
        pane.open = open;
    }

    pub fn toggle_all(&mut self) {
        let open = self.panes.iter().any(|p| !p.open);
        for i in 0..self.len() {
            self.set_open(i, open);
        }
    }

    pub fn target(&self, view: &View, door: Option<&crate::walk::Door>) -> Option<usize> {
        if !matches!(
            view.motion.action,
            Action::Idle | Action::Walk | Action::Run
        ) {
            return None;
        }
        let direction = view.direction();
        let eye = view.motion.eye() + if view.mounted { 0.97 } else { 0. };
        // Compare horizontal bearing and elevation separately. This lets a player
        // on the street aim up at a clerestory, even above another sash.
        let score = |delta: Vec2, height: f32| {
            let distance = delta.length();
            let elevation = (height - eye).atan2(distance);
            let bearing = direction.dot(delta.normalize_or_zero());
            (1. - bearing) * 2. + (elevation - view.tilt).powi(2) + distance * 0.018
        };
        let door_score = door.map_or(f32::INFINITY, |d| {
            score(Vec2::new(d.x, d.y) - view.pos, eye) + view.tilt.powi(2) * 0.45
        });
        self.nearby
            .get(&cell(view.pos))?
            .iter()
            .filter_map(|&index| {
                let pane = &self.panes[index];
                let delta = Vec2::new(pane.x, pane.y) - view.pos;
                let across = Vec2::from_angle(pane.a);
                let half = pane.w * 0.5;
                let nearest = delta - across * delta.dot(across).clamp(-half, half);
                if nearest.length_squared() > REACH * REACH {
                    return None;
                }
                let mid = pane.z + pane.h * 0.5;
                let value = score(delta, mid);
                // At arm's length the head may be well above the middle of a low window.
                let reachable = eye >= pane.z - 0.45 && eye <= pane.z + pane.h + 0.45;
                let threshold: f32 = if reachable && nearest.length() < 1.5 {
                    1.65
                } else {
                    0.39
                };
                (value < threshold.min(door_score)).then_some((index, value))
            })
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(index, _)| index)
    }
}

pub fn animate(
    mut windows: ResMut<Windows>,
    mut transforms: Query<&mut Transform>,
    time: Res<Time>,
) {
    let step = time.delta_secs() / 0.55;
    let Windows { panes, moving, .. } = &mut *windows;
    moving.retain(|&index| {
        let pane = &mut panes[index];
        let Some(entity) = pane.entity else {
            return true;
        };
        let Ok(mut transform) = transforms.get_mut(entity) else {
            return false;
        };
        pane.phase = (pane.phase + if pane.open { step } else { -step }).clamp(0., 1.);
        let eased = pane.phase * pane.phase * (3. - 2. * pane.phase);
        transform.rotation = Quat::from_rotation_y(pane.a - FRAC_PI_2 * eased);
        pane.phase != f32::from(pane.open)
    });
}

#[cfg(test)]
mod tests {
    use super::*;

    fn stacked_windows() -> Windows {
        Windows::new(
            serde_json::from_str(
                r#"[
            {"key":"W0","x":0,"y":2,"z":1,"w":1,"h":1.5,"a":0},
            {"key":"W1","x":0,"y":2,"z":4,"w":1,"h":1.5,"a":0}
        ]"#,
            )
            .unwrap(),
        )
    }

    #[test]
    fn elevation_selects_storey_from_either_side_of_the_frame() {
        let mut windows = stacked_windows();
        let mut view = View {
            aerial: false,
            pos: Vec2::ZERO,
            ..default()
        };
        assert_eq!(windows.target(&view, None), Some(0));
        view.tilt = 1.;
        assert_eq!(windows.target(&view, None), Some(1));
        windows.set_open(1, true);
        view.pos = Vec2::Y * 4.;
        view.heading = std::f32::consts::PI;
        assert_eq!(windows.target(&view, None), Some(1));
        view.heading = 0.;
        assert_eq!(windows.target(&view, None), None);
        view.pos.y = -10.;
        assert_eq!(windows.target(&view, None), None);
    }

    #[test]
    fn sash_reverses_continuously_and_bulk_toggle_handles_mixed_state() {
        let mut app = App::new();
        let mut windows = stacked_windows();
        let entity = app.world_mut().spawn(Transform::IDENTITY).id();
        windows.bind("W0", entity);
        windows.set_open(0, true);
        let mut clock = Time::<()>::default();
        clock.advance_by(std::time::Duration::from_secs_f32(0.1375));
        app.insert_resource(clock)
            .insert_resource(windows)
            .add_systems(Update, animate);
        app.update();
        let first = app.world().get::<Transform>(entity).unwrap().rotation;
        assert!(first.y < 0.);
        app.update();
        app.world_mut().resource_mut::<Windows>().set_open(0, false);
        app.update();
        assert!(
            first.angle_between(app.world().get::<Transform>(entity).unwrap().rotation) < 0.001
        );
        app.update();
        assert_eq!(
            app.world().get::<Transform>(entity).unwrap().rotation,
            Quat::IDENTITY
        );
        let mut windows = app.world_mut().resource_mut::<Windows>();
        windows.set_open(1, true);
        windows.toggle_all();
        assert!(windows.is_open(0) && windows.is_open(1));
        windows.toggle_all();
        assert!(!windows.is_open(0) && !windows.is_open(1));
    }
}
