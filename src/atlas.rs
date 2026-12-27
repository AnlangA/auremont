//! North-up travel atlas. Street and bridge geometry is in Blender metres.
//! Doors and roof outlines come from the same manifest used by the walker.
use crate::{
    hud::{Language, MapFont},
    interaction::InteractionState,
    motion::{piers, Lake, World},
    surface::Surface,
    InteractionEndReason, Layout, Town, View, PLAN, STOPS,
};
use auremont_proto::CharacterRole;
use bevy::{
    asset::RenderAssetUsages,
    input::mouse::{AccumulatedMouseScroll, MouseScrollUnit},
    prelude::*,
    render::render_resource::{Extent3d, TextureDimension, TextureFormat},
    window::CursorGrabMode,
};

pub struct AtlasPlugin;

#[derive(Resource, Default)]
pub struct Atlas {
    pub open: bool,
}

#[derive(Resource)]
struct Artwork {
    plan: Handle<Image>,
    skiff: Handle<Image>,
    knight_pointer: Handle<Image>,
    princess_pointer: Handle<Image>,
}

#[derive(Resource)]
struct AtlasViewport {
    view: MapView,
    scale: f32,
}

impl Default for AtlasViewport {
    fn default() -> Self {
        Self {
            view: MapView::default(),
            scale: 1.0,
        }
    }
}

#[derive(Component)]
struct Overlay;

#[derive(Component)]
struct Choice {
    id: usize,
    on_map: bool,
}

#[derive(Component)]
struct HoverStatus;

#[derive(Component, Clone, Copy)]
struct LiveActorMarker {
    role: CharacterRole,
}

#[derive(Component, Clone, Copy)]
struct LiveActorLabel {
    role: CharacterRole,
}

#[derive(Component, Clone, Copy)]
struct LiveHorseMarker {
    role: CharacterRole,
}

#[derive(Component)]
struct LiveSkiff(usize);

impl Plugin for AtlasPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Atlas>()
            .init_resource::<AtlasViewport>()
            .add_systems(PostStartup, draw_plan)
            .add_systems(
                Update,
                (navigate, display, update_live_markers)
                    .chain()
                    .after(crate::controls)
                    .after(crate::interaction::step_interaction_state_machine),
            );
    }
}

// The artist's map stays in unscaled plan coordinates. The exported
// manifest and real-time player's position are in metres at scale PLAN.
// Leave room for the outer landings and their moored boats on all four edges.
const WEST: f32 = -520.;
const NORTH: f32 = 500.;
const W: usize = 2080;
const H: usize = 2224;
const PX: f32 = 2.;
const SHEET: Vec2 = Vec2::new(1048., 704.);
const MAP: Vec2 = Vec2::new(590., 590. * H as f32 / W as f32);
const ORIGIN: Vec2 = Vec2::new(18., 54.);
const MAP_SCALE: f32 = MAP.x * PX / W as f32;

#[derive(Default)]
struct MapView {
    level: f32,
    origin: Vec2,
    drag: Option<Vec2>,
}

impl MapView {
    fn zoom(&self) -> f32 {
        2.0_f32.powf(self.level)
    }
    fn project(&self, x: f32, y: f32) -> Vec2 {
        ORIGIN + (Vec2::new(x - WEST, NORTH - y) * MAP_SCALE - self.origin) * self.zoom()
    }
    fn unproject(&self, local: Vec2) -> Vec2 {
        let map_pt = (self.origin + local / self.zoom()) / MAP_SCALE;
        Vec2::new(WEST + map_pt.x, NORTH - map_pt.y)
    }
    fn destination(&self, local: Vec2) -> Vec2 {
        let position = self.unproject(local) * PLAN;
        // The ladder signs and boat icons straddle the waterline at low zoom.
        // Land on the planks just behind the ladder when aiming for a sign.
        let radius = 4.5 * PLAN / (MAP_SCALE * self.zoom());
        piers()
            .find_map(|(end, out)| (end.distance(position) <= radius).then_some(end - out * 1.5))
            .unwrap_or(position)
    }
    fn contains(p: Vec2) -> bool {
        let local = p - ORIGIN;
        local.cmpge(Vec2::splat(12.)).all() && local.cmple(MAP - Vec2::splat(12.)).all()
    }
    fn update(&mut self, pos: Option<Vec2>, held: bool, scroll: f32) -> bool {
        let prev = (self.level, self.origin);
        if let Some(local) = pos.filter(|p| p.cmpge(Vec2::ZERO).all() && p.cmple(MAP).all()) {
            if scroll != 0. {
                let anchor = self.origin + local / self.zoom();
                self.level = (self.level + scroll).clamp(0., 2.);
                self.origin = anchor - local / self.zoom();
            }
            if held {
                if let Some(old) = self.drag {
                    self.origin += (old - local) / self.zoom();
                }
                self.drag = Some(local);
            } else {
                self.drag = None
            }
        } else {
            self.drag = None
        }
        self.origin = self.origin.clamp(Vec2::ZERO, MAP * (1. - 1. / self.zoom()));
        prev != (self.level, self.origin)
    }
}

fn image(width: usize, height: usize, pixels: Vec<u8>) -> Image {
    Image::new(
        Extent3d {
            width: width as u32,
            height: height as u32,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        pixels,
        TextureFormat::Rgba8UnormSrgb,
        RenderAssetUsages::default(),
    )
}

// A pointed bow and a transverse bench keep a moored skiff distinct from a pier.
fn skiff_symbol() -> Image {
    let mut pixels = vec![0; 32 * 32 * 4];
    for (i, rgba) in pixels.chunks_exact_mut(4).enumerate() {
        let x = ((i % 32) as f32 - 15.5).abs();
        let y = (i / 32) as f32;
        let half = (0.75 * y).min(9.).min(23. - 0.56 * y);
        if x <= half + 1.5 && y < 31. {
            let color = if x > half || y > 28. {
                [10, 36, 58, 255]
            } else if x > half - 3. || (15. ..19.).contains(&y) || y > 25. {
                [255, 239, 180, 255]
            } else {
                [131, 69, 51, 255]
            };
            rgba.copy_from_slice(&color);
        }
    }
    image(32, 32, pixels)
}

type Rgb = [u8; 3];

// Draw the plan once, in lieu of hundreds of separate UI entities.
struct Chart(Vec<u8>);
impl Chart {
    fn paint(&mut self, center: Vec2, radius: f32, mut sample: impl FnMut(Vec2) -> Option<Rgb>) {
        self.paint_box(center, Vec2::splat(radius), &mut sample);
    }
    fn paint_box(&mut self, center: Vec2, half: Vec2, mut sample: impl FnMut(Vec2) -> Option<Rgb>) {
        let p = Vec2::new(center.x - WEST, NORTH - center.y) * PX;
        let r = half * PX;
        for j in (p.y - r.y).max(0.) as usize..((p.y + r.y).ceil() as usize).min(H) {
            for i in (p.x - r.x).max(0.) as usize..((p.x + r.x).ceil() as usize).min(W) {
                let delta = Vec2::new(i as f32 - p.x, p.y - j as f32) / PX;
                if let Some(col) = sample(delta) {
                    let k = (j * W + i) * 4;
                    self.0[k..k + 3].copy_from_slice(&col);
                }
            }
        }
    }
    fn block(&mut self, x: f32, y: f32, w: f32, d: f32, angle: f32, tone: Rgb, edge: Rgb) {
        let half = Vec2::new(w, d) * 0.5;
        let axis = Vec2::from_angle(-angle);
        // Limit rasterization to the rotated footprint even for long thin roads.
        let bounds = axis.abs() * half.x + axis.perp().abs() * half.y + Vec2::splat(0.4);
        self.paint_box(Vec2::new(x, y), bounds, |p| {
            let q = (half - axis.rotate(p).abs()).min_element();
            if q < 0. {
                None
            } else if q < 0.68 {
                Some(edge)
            } else {
                Some(tone)
            }
        });
    }
    fn circle(&mut self, x: f32, y: f32, r: f32, tone: Rgb) {
        self.paint(Vec2::new(x, y), r + 0.4, |p| {
            (p.length_squared() <= r * r).then_some(tone)
        });
    }
}

fn draw_plan(
    mut commands: Commands,
    mut images: ResMut<Assets<Image>>,
    town: Res<Town>,
    layout: Res<Layout>,
    lake: Res<Lake>,
) {
    let mut chart = Chart(vec![255; W * H * 4]);
    let mut seed = 11u32;
    // Offset coastlines, park textures and a 25-metre survey grid.
    let islands = [
        (0., 4., 42., 38.),
        (0., -113., 45., 38.),
        (0., 138.5, 57., 30.5),
        (136., -29., 51., 88.),
        (130., 124., 56., 44.),
        (122., -152.5, 53., 24.5),
        (264., 4., 46., 164.),
        (0., 253., 228., 51.),
        (0., -508., 180., 66.),
    ];
    for j in 0..H {
        let y = NORTH - j as f32 / PX;
        for i in 0..W {
            let x = i as f32 / PX + WEST;
            // The outer counties form a connected ring. Evaluate the sea and
            // inland lake edges separately to avoid coastlines through the corners.
            let margin = Vec2::new(x.abs() - 480., (y - 27.).abs() - 435.);
            let inner = Vec2::new(x.abs() - 344., (y - 60.).abs() - 284.);
            let mut coast = (margin.max(Vec2::ZERO).length() + margin.max_element().min(0.))
                .max(-(inner.max(Vec2::ZERO).length() + inner.max_element().min(0.)));
            for &(u, v, a, b) in &islands {
                let q = Vec2::new((x.abs() - u).abs() - a, (y - v).abs() - b);
                let mut sd = q.max(Vec2::ZERO).length() + q.max_element().min(0.);
                if u == 136. && x > 145. {
                    sd = sd.max((x - 151.).min(14. - (y + 54.).abs()));
                }
                if sd < 0. {
                    coast = sd;
                    break;
                }
                if sd < coast {
                    coast = sd;
                }
            }
            let color: Rgb = if (-221. ..-151.).contains(&y)
                && x.abs() < 98.
                && !lake.contains(Vec2::new(x, y) * PLAN)
            {
                [71, 99, 69]
            } else if coast > 0. {
                if (coast - 3.5).abs() < 0.26 || (coast - 6.).abs() < 0.21 {
                    [58, 106, 118]
                } else if coast < 2.6 {
                    [52, 98, 111]
                } else if coast < 10. {
                    [29, 70, 84]
                } else {
                    [19, 52, 68]
                }
            } else if coast > -1. {
                [234, 203, 145]
            } else if coast > -2.2 {
                [116, 103, 72]
            } else if y > 344. || y < -224. || x.abs() > 344. {
                let field = if y > 344. || y < -224. {
                    ((x + 480.) / 120.).floor() as i32 + if y > 344. { 1 } else { 0 }
                } else {
                    ((y + 224.) / 94.5).floor() as i32 + if x > 0. { 1 } else { 0 }
                };
                if field % 2 == 0 {
                    [140, 151, 102]
                } else {
                    [161, 162, 110]
                }
            } else if y > 202. || x.abs() > 218. {
                // Soft duotone district shading separates outer provinces.
                if (y > 202. && x < 0.) || (x.abs() > 218. && y < -51.) {
                    [153, 155, 103]
                } else if y > 202. && x > 114. || x.abs() > 218. && y > 58. {
                    [192, 150, 104]
                } else {
                    [183, 172, 130]
                }
            } else if x.abs() < 45. && y < -70. || x < -140. && y < -60. || y < -128. {
                [120, 134, 91]
            } else {
                [193, 170, 125]
            };
            seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
            let grain =
                ((seed >> 27) as i16) - 16 + if i % 50 == 0 || j % 50 == 4 { 12 } else { 0 };
            let offset = (i + j * W) * 4;
            for (k, c) in color.into_iter().enumerate() {
                chart.0[offset + k] = (c as i16 + grain).clamp(0, 255) as u8;
            }
        }
    }
    let path = [228, 207, 161];
    let brim = [146, 124, 86];
    for (x, y, w, d) in [
        (0., -73., 7., 148.),
        (0., 58., 8., 110.),
        (0., -5., 364., 6.6),
        (0., -101., 356., 6.6),
        (0., -118., 39., 6.),
        (-98., -69., 6., 128.),
        (119., -117., 7., 32.),
        (94., -52., 5., 86.),
        (141., -52., 5., 86.),
        (-146., -34., 6., 56.),
        (0., 208., 445., 5.2),
        (0., 298., 445., 5.2),
        (0., 253., 5., 90.),
    ] {
        chart.block(x, y, w, d, 0., path, brim);
    }
    for side in [-1., 1.] {
        for (x, y, w, d) in [
            (130., 122., 7., 177.),
            (171., 253., 6., 90.),
            (57., 253., 6., 90.),
            (114., 253., 5., 90.),
            (222., 253., 5., 90.),
            (264., 4., 6., 316.),
            (306., 4., 4., 316.),
            (222., 4., 4., 316.),
            (264., 162., 87., 5.),
            (264., 58., 87., 5.),
            (264., -51., 87., 5.),
            (264., -154., 87., 5.),
            (202., 124., 43., 7.2),
            (198., -132., 50., 7.2),
            (130., 124., 103., 6.),
            (130., 84., 103., 5.),
            (122., -170., 95., 5.),
            (122., -133., 95., 4.),
        ] {
            chart.block(x * side, y, w, d, 0., path, brim);
        }
        for x in [42., -42.] {
            chart.circle(x, 4. + side * 38., 3.9, brim);
            chart.circle(x, 4. + side * 38., 2.9, [72, 88, 89]);
        }
    }
    // Twelve garden plots beyond the south shore. House footprints are
    // stamped from the exported roofs after the orchard and lane underlay.
    for (row, y) in [-475., -541.].into_iter().enumerate() {
        for (col, x) in [-150., -90., -30., 30., 90., 150.].into_iter().enumerate() {
            let lawn = if (row + col) % 2 == 0 {
                [130, 150, 97]
            } else {
                [152, 159, 106]
            };
            chart.block(x, y, 51., 53., 0., lawn, [100, 116, 76]);
            for side in [-1., 1.] {
                for step in -2..=2 {
                    chart.circle(x + step as f32 * 10., y + side * 24., 2.6, [63, 97, 65]);
                }
            }
        }
    }
    for x in [-120., -60., 0., 60., 120.] {
        chart.block(x, -508., 7., 124., 0., path, brim);
    }
    for y in [-446., -508., -570.] {
        chart.block(0., y, 352., 7., 0., path, brim);
    }
    chart.block(0., -425., 7.2, 34., 0., path, brim);
    for y in [-408., -442.] {
        for x in [-3.6, 3.6] {
            chart.circle(x, y, 2.2, brim);
            chart.circle(x, y, 1.5, path);
        }
    }
    // Fir belts on the forest districts. The outer avenues must remain
    // visible, so leave the centre lines of all ten counties uninterrupted.
    let mut state = 631u32;
    let mut noise = || {
        state = state.wrapping_mul(1664525).wrapping_add(1013904223);
        ((state >> 16) as f32 / 65535.) * 2. - 1.
    };
    let mut copse = |cx: f32, cy: f32, w: f32, h: f32, count: usize| {
        for _ in 0..count {
            let x = cx + w * noise();
            let y = cy + h * noise();
            let r = 3.25 + 1.15 * noise();
            let dark = if noise() < 0.25 {
                [39, 79, 57]
            } else {
                [60, 91, 58]
            };
            let pale = if noise() < 0.7 {
                [92, 125, 76]
            } else {
                [144, 138, 74]
            };
            chart.circle(x + 0.6, y - 0.9, r, dark);
            chart.circle(x, y, r * 0.76, pale);
        }
    };
    for side in [-1., 1.] {
        for y in [-129., 60., 249.] {
            for a in [-1., 1.] {
                for b in [-1., 1.] {
                    copse(412. * side + a * 54., y + b * 48., 3.1, 33., 24);
                    copse(412. * side + a * 29., y + b * 82., 19., 3., 13);
                }
            }
        }
        for (y, edge) in [(-316., 79.), (403., 48.)] {
            for sy in [-1., 1.] {
                for x in [59., 174., 305., 419.] {
                    copse(side * x, y + sy * edge, 43., 2.4, 28);
                }
                for x in [13., 467.] {
                    copse(side * x, y + sy * edge * 0.55, 4., edge * 0.33, 13);
                }
            }
        }
    }
    for side in [-1., 1.] {
        for x in [-445., -310., -65., 50., 185., 295., 426.] {
            copse(x, 403. + side * 28., 32., 10., 48);
        }
        for x in [-465., -385., -302., -206., -104.] {
            copse(x, -316. + side * 41., 2., 26., 23);
        }
    }
    // Show the abbey remains, lists, public gardens and fountains, which lack roofs.
    let green = [86, 110, 69];
    let pool = [68, 136, 148];
    // County landmarks, including the orchard canal, racetrack and the
    // Alpine fishing lakes, have no roof polygons in the collision data.
    for &(x, y, a, b) in &[
        (95., 427., 32., 12.),
        (173., 433., 20., 10.),
        (415., 374., 26., 11.),
        (392., 427., 15., 8.),
    ] {
        chart.paint_box(Vec2::new(x, y), Vec2::new(a, b), |p| {
            let d = (p / Vec2::new(a, b)).length_squared();
            if d > 1. {
                None
            } else if d > 0.72 {
                Some(path)
            } else {
                Some(pool)
            }
        });
    }
    chart.paint_box(Vec2::new(375.1, 106.), Vec2::new(19., 37.), |p| {
        let d = Vec2::new(p.x, (p.y.abs() - 18.).max(0.)).length();
        if d > 18.5 {
            None
        } else if d > 17.6 || (d - 12.).abs() < 0.5 {
            Some(path)
        } else if d > 12. {
            Some([167, 95, 50])
        } else {
            Some(green)
        }
    });
    for s in [-1., 1.] {
        for x in [-425., -344., -274., -176., -60.] {
            for j in 0..6 {
                let wheat = if j % 2 == 0 {
                    [201, 161, 74]
                } else {
                    [187, 138, 61]
                };
                chart.block(
                    x,
                    -316. + s * (17. + j as f32 * 9.2),
                    47.,
                    8.2,
                    0.,
                    wheat,
                    brim,
                );
            }
        }
        for i in 0..6 {
            for j in 0..8 {
                let x = -412. + s * 32. + (i as f32 - 2.5) * 7.;
                let y = -129. - s * (14. + j as f32 * 8.);
                chart.circle(x, y, 2.4, green);
            }
        }
        for v in [-1., 1.] {
            chart.block(-380. + s * 12.5, 188.5 + v * 9., 12., 13., 0., pool, path);
        }
    }
    chart.block(-381., -80., 50., 18., 0., pool, brim);
    for x in [-396.5, -367.5] {
        chart.block(x, -80., 4.5, 21., 0., path, brim);
    }
    for x in [365., 379., 393.] {
        for y in [-173., -161., -149.] {
            chart.block(x, y, 8., 7., 0., [198, 153, 45], brim);
        }
    }
    // The six approaches across the outer moat. Beyond them the long
    // boulevards link the crossroads of all ten counties.
    for side in [-1., 1.] {
        for (x, y, w, h) in [
            (327., 60., 48., 7.2),
            (122., -243., 7., 146.),
            (130., 350.5, 7., 105.),
            (412., 27., 7., 866.),
            (240., 403., 7., 115.),
            (240., -316., 7., 181.),
        ] {
            chart.block(x * side, y, w, h, 0., path, brim);
        }
        for y in [-129., 60., 249.] {
            chart.block(412. * side, y, 136., 7., 0., path, brim);
        }
    }
    for y in [-316., 403.] {
        chart.block(0., y, 950., 7., 0., path, brim);
    }
    chart.block(-102., 102., 38., 25., 0., green, brim);
    chart.block(-102., 102., 27., 25., 0., path, brim);
    chart.block(-102., 102., 7., 14., 0., pool, brim);
    chart.block(102., 102., 39., 12., 0., path, brim);
    chart.block(102., 102., 36., 1., 0., brim, brim);
    for side in [-1., 1.] {
        for j in 0..5 {
            chart.circle(-102. + side * 12., 94. + j as f32 * 4., 1.4, brim);
            chart.circle(-120. + side * 5., -87. + j as f32 * 15., 2.1, green);
            chart.circle(113., -69. + j as f32 * 8., 2.2, green);
        }
        for i in [-1., 1.] {
            for r in 0..4 {
                chart.block(
                    -148. + side * 12.,
                    -76. + i * 10.5 + (r as f32 - 1.5) * 3.5,
                    17.,
                    2.1,
                    0.,
                    green,
                    green,
                );
            }
        }
        chart.block(-121., 28.6 + side * 12.4, 6.8, 17., 0., pool, brim);
        for j in 0..6 {
            chart.circle(-121. + side * 9., 9. + j as f32 * 8., 2.2, green);
        }
        for j in 0..5 {
            chart.circle(side * 32., -144. + j as f32 * 14., 3.2, green);
        }
    }
    for (x, y, r) in [
        (-148., -76., 5.),
        (-148., -33., 7.),
        (0., -2.45, 5.),
        (30., -117., 5.),
    ] {
        chart.circle(x, y, r, brim);
        chart.circle(x, y, r - 0.9, path);
        chart.circle(x, y, r - 1.8, pool);
    }
    // Rows of pollards along the outer quays, flanking the streets.
    for side in [-1., 1.] {
        for j in 0..25 {
            let y = -148. + j as f32 * 12.5;
            if [-51., 58., 124., -132.].iter().any(|&v| (y - v).abs() < 7.) {
                continue;
            }
            for x in [226., 302.] {
                chart.circle(x * side + 0.5, y - 0.6, 2., brim);
                chart.circle(x * side, y, 1.8, green);
            }
        }
        for j in 1..19 {
            let x = j as f32 * 11.5;
            if (x - 130.).abs() < 6. || (x % 57.).min(57. - x % 57.) < 6. {
                continue;
            }
            for y in [213., 293.] {
                chart.circle(x * side, y, 1.85, green);
            }
        }
        // Two carved spillways below the high fortress.
        for j in 0..4 {
            chart.block(
                side * 31.,
                86. + j as f32 * 6.,
                9. + j as f32 * 1.4,
                6.4,
                0.,
                pool,
                [115, 176, 182],
            );
        }
    }
    // Bridge abutments stay legible when zoomed out.
    for side in [-1., 1.] {
        for &(x, y, span, vertical) in &[
            (130., 185., 34., true),
            (202., 124., 32., false),
            (196.5, -132., 43., false),
        ] {
            for u in [-1., 1.] {
                for v in [-1., 1.] {
                    let (dx, dy) = if vertical {
                        (3.6 * u, v * span * 0.5)
                    } else {
                        (u * span * 0.5, 3.6 * v)
                    };
                    chart.circle(x * side + dx, y + dy, 1.95, [92, 77, 50]);
                    chart.circle(x * side + dx, y + dy, 1.28, [252, 222, 158]);
                }
            }
        }
    }
    // Follow the actual switchbacks so the marked path remains useful at 4×.
    let ridge: Vec<[f32; 3]> =
        serde_json::from_str(include_str!("../art/ridge.json")).expect("Ridge landings");
    for pair in ridge.windows(2) {
        let [x, y, _] = pair[0];
        let [u, v, _] = pair[1];
        let length = (u - x).hypot(v - y);
        chart.block(
            (x + u) * 0.5,
            (y + v) * 0.5,
            length + 2.,
            3.5,
            (v - y).atan2(u - x),
            path,
            brim,
        );
    }
    if let Some(&[x, y, _]) = ridge.iter().max_by(|a, b| a[2].total_cmp(&b[2])) {
        chart.circle(x, y, 6., [70, 59, 36]);
        chart.circle(x, y, 4.6, [255, 216, 119]);
        chart.circle(x, y, 2., [133, 68, 42]);
    }
    for (end, out) in piers() {
        let tip = end / PLAN;
        let center = tip - out * 4.25;
        chart.block(
            center.x,
            center.y,
            8.5,
            5.,
            out.to_angle(),
            [168, 119, 68],
            path,
        );
        chart.circle(tip.x, tip.y, 4., [12, 64, 78]);
        chart.circle(tip.x, tip.y, 2.9, [123, 236, 224]);
    }
    // Orientation landmarks without roofs in the marching provinces.
    for side in [-1., 1.] {
        chart.block(42., 253. + 16. * side, 12., 20., 0., pool, path);
        for y in [219., 237., 255.] {
            let x = 79. + 9.7 * side;
            chart.block(x, y, 11., 12., 0., green, path);
            chart.circle(x, y, 2., path);
        }
        for y in [-134., -80.] {
            chart.block(286. + 13. * side, y, 5., 20., 0., green, path);
        }
        chart.block(-286. + 10.5 * side, -73., 12., 19., 0., green, brim);
        for x in [-295., -277., -251., -233.] {
            chart.block(x, -118. + 6. * side, 7., 2., 0., green, green);
        }
        for k in 0..4 {
            chart.block(
                -149. + side * 6.,
                265. + k as f32 * 5.,
                8.,
                4.,
                0.,
                green,
                brim,
            );
        }
    }
    for (x, y) in [(-249., -80.), (-235., -75.), (-232., -89.)] {
        chart.circle(x, y, 4., [121, 74, 51]);
        chart.circle(x, y, 2.3, [61, 65, 73]);
    }
    chart.circle(286., -134., 6., path);
    chart.circle(286., -134., 5., pool);
    chart.block(79., 239., 5., 58., 0., path, brim);
    chart.block(-57., 234., 82., 4.6, 0., path, brim);
    for k in 0..4 {
        let x = -46. + 7. * k as f32;
        chart.block(x, 254., 3.4, 22., 0., path, brim);
        chart.circle(x, 265., 1.8, [152, 59, 33]);
    }
    for (x, y) in [
        (-93., 289.),
        (-77., 293.),
        (-90., 257.),
        (-63., 275.),
        (-47., 288.),
        (-34., 292.),
        (-23., 276.),
        (-42., 272.),
        (-19., 255.),
        (-23., 222.),
    ] {
        for (a, b) in [(0., 0.), (3., -3.), (-3., -2.), (0., -5.)] {
            chart.circle(x + a, y + b, 2.3, [51, 92, 64]);
            chart.circle(x + a + 0.3, y + b + 0.4, 1.5, green);
        }
    }
    // Aqueduct, shipways and the military drill circle are open-air landmarks.
    chart.block(-264., 26., 73., 3.5, 0., path, brim);
    for i in 0..9 {
        chart.block(-300. + 9. * i as f32, 26., 3.2, 6.1, 0., brim, [83, 75, 67]);
    }
    chart.circle(-285., -6., 12., brim);
    chart.circle(-285., -6., 10., path);
    chart.circle(-285., -6., 6., green);
    for side in [-1., 1.] {
        chart.block(-242. + 10.54 * side, -11.83, 5.56, 25.76, 0., pool, path);
        chart.block(-264. + 21.76, -31.5, 36., 3.4, 0., path, brim);
        chart.block(264. + 22. * side, 37., 32., 16., 0., green, brim);
        chart.block(148.5 + side * 8., 230., 6., 14., 0., [105, 70, 46], brim);
    }
    chart.block(241.5, 1., 30.5, 15.5, 0., brim, path);
    chart.paint_box(Vec2::new(241.5, 1.), Vec2::new(14., 6.), |p| {
        ((p / Vec2::new(13.4, 5.)).length_squared() < 1.).then_some(if p.x.rem_euclid(3.) > 2. {
            [202, 152, 87]
        } else {
            [105, 70, 46]
        })
    });
    chart.circle(193., 240., 11.3, brim);
    chart.circle(193., 240., 10.1, path);
    chart.circle(193., 240., 4.3, brim);
    chart.circle(193., 240., 3.2, path);
    // Shelter extents are stored in the scaled runtime's metres, but their
    // angle is unchanged from the architectural plans.
    let mut roofs = layout.shelters.clone();
    for area in &mut roofs {
        for value in &mut area[..4] {
            *value /= PLAN;
        }
    }
    roofs.sort_by(|a, b| (b[2] * b[3]).total_cmp(&(a[2] * a[3])));
    for &[x, y, w, d, angle] in &roofs {
        let tile = if w * d > 160. {
            [100, 87, 76]
        } else if x.abs() > 194. || y > 188. {
            [131, 69, 51]
        } else {
            [150, 87, 53]
        };
        chart.block(x + 0.65, y - 0.88, w, d, angle, brim, brim);
        chart.block(x, y, w, d, angle, tile, [85, 62, 45]);
        if w * d > 150. {
            chart.block(x, y, 0.6 * w, 0.6 * d, angle, [82, 90, 91], path);
        }
    }
    // Render the castle towers at their own elevations over the roof plan.
    for side in [-1., 1.] {
        for &(x, y, r) in &[
            (21., 22., 3.8),
            (21., 33., 3.8),
            (7., 20.6, 3.3),
            (7., 33.9, 3.3),
        ] {
            chart.circle(side * x, y, r, path);
            chart.circle(side * x, y, r - 0.9, [43, 66, 83]);
        }
        for i in 0..6 {
            let y = 115. + i as f32 * 9.2;
            chart.block(side * 34., y, 18., 3.8, 0., [75, 74, 68], brim);
            chart.circle(side * 43., y, 2.4, brim);
        }
    }
    chart.block(0., 138., 34., 48., 0., [60, 80, 97], brim);
    chart.block(0., 137., 68., 13., 0., [60, 80, 97], brim);
    for &(x, y, r) in &[
        (0., 137., 10.),
        (-12., 119., 5.),
        (12., 119., 5.),
        (-158., 32., 8.),
    ] {
        chart.circle(x, y, r, path);
        chart.circle(x, y, r - 1., [47, 77, 81]);
        chart.circle(x, y, r * 0.4, [120, 154, 143]);
    }
    for door in &town.doors {
        chart.circle(door.x / PLAN, door.y / PLAN, 2.55, [65, 43, 25]);
        chart.circle(door.x / PLAN, door.y / PLAN, 1.7, [255, 216, 119]);
    }
    // Survey bar measured in real scene metres, east of the southern quay.
    let segment = 50. / PLAN;
    for i in 0..4 {
        chart.block(
            340. + (i as f32 - 1.5) * segment,
            -493.,
            segment,
            4.,
            0.,
            if i % 2 == 0 { path } else { [37, 75, 89] },
            path,
        );
    }
    // Compass rose in the north-west lake.
    chart.paint(Vec2::new(-276., 253.), 45., |p| {
        let p = p / 2.8;
        let a = p.abs();
        let l = p.length();
        let tip = a.max_element() + a.min_element() * 4.;
        if tip < 15. || (a.x - a.y).abs() * 5. + a.x + a.y < 13. {
            Some(if p.x * p.y > 0. {
                [246, 220, 158]
            } else {
                [177, 143, 93]
            })
        } else if (l - 9.).abs() < 0.36 || (l - 10.7).abs() < 0.22 {
            Some([194, 165, 105])
        } else {
            None
        }
    });
    let make_pointer = |fill: [u8; 4], edge: [u8; 4]| {
        let mut arrow = vec![0; 80 * 80 * 4];
        for j in 0..80 {
            for i in 0..80 {
                let p = Vec2::new(i as f32 - 40., j as f32 - 40.);
                let inner = (p.y + 30. - p.x.abs() * 2.25).min(11. + p.x.abs() * 0.62 - p.y);
                let col = if inner > 0. {
                    fill
                } else if inner > -8. {
                    edge
                } else {
                    [0, 0, 0, 0]
                };
                let k = (j * 80 + i) * 4;
                arrow[k..k + 4].copy_from_slice(&col);
            }
        }
        image(80, 80, arrow)
    };
    commands.insert_resource(Artwork {
        plan: images.add(image(W, H, chart.0)),
        skiff: images.add(skiff_symbol()),
        knight_pointer: images.add(make_pointer([78, 232, 255, 255], [10, 36, 58, 255])),
        princess_pointer: images.add(make_pointer([255, 134, 190, 255], [76, 18, 46, 255])),
    });
}

const GOLD: Color = Color::srgb(0.95, 0.80, 0.53);
const PAPER: Color = Color::srgb(0.985, 0.938, 0.816);
const INK: Color = Color::srgb(0.05, 0.099, 0.126);
const PIER: Color = Color::srgb(0.48, 0.92, 0.88);
const PIERS: std::ops::Range<usize> = 28..32;
const ROW_TOP: f32 = 91.;
const ROW_PITCH: f32 = 31.;
const ROW_HEIGHT: f32 = 28.;

fn pin_position(origin: Vec2, occupied: &[Vec2]) -> Option<Vec2> {
    for step in 0..=18 {
        for i in 0..16 {
            let theta = i as f32 * std::f32::consts::TAU / 16.;
            let candidate = origin + Vec2::from_angle(theta) * (step as f32 * 3.4);
            if MapView::contains(candidate)
                && occupied
                    .iter()
                    .all(|old| (candidate - *old).abs().max_element() >= 25.)
            {
                return Some(candidate);
            }
        }
    }
    None
}

fn fill(pin: bool, hovered: bool, pier: bool) -> Color {
    if pier {
        return match (pin, hovered) {
            (true, false) => Color::srgb(0.035, 0.29, 0.33),
            (true, true) => Color::srgb(0.025, 0.47, 0.53),
            (false, true) => Color::srgb(0.065, 0.32, 0.36),
            (false, false) => Color::srgb(0.043, 0.20, 0.24),
        };
    }
    match (pin, hovered) {
        (true, false) => Color::srgb(0.42, 0.127, 0.098),
        (true, true) => Color::srgb(0.81, 0.308, 0.122),
        (false, true) => Color::srgb(0.26, 0.223, 0.166),
        (false, false) => Color::srgb(0.084, 0.151, 0.187),
    }
}

fn map_hint(view: &View, chinese: bool) -> &'static str {
    if view.travel_failed > 0. {
        return if chinese {
            "这里没有安全落脚点，请选择附近的空地"
        } else {
            "No safe landing here. Choose a nearby open spot."
        };
    }
    let p = view.pos / PLAN;
    if !MapView::contains(MapView::default().project(p.x, p.y)) {
        return if chinese {
            "你在地图范围外，Shift + 单击选择返回地点"
        } else {
            "Outside the atlas   ·   Shift + click to travel back"
        };
    }
    if chinese {
        "滚轮缩放   ·   拖动平移   ·   单击设标   ·   Shift + 单击传送"
    } else {
        "Scroll to zoom   ·   Drag to pan   ·   Click to pin   ·   Shift + click to travel"
    }
}

fn navigate(
    keys: Res<ButtonInput<KeyCode>>,
    lang: Res<Language>,
    mut atlas: ResMut<Atlas>,
    mut view: ResMut<View>,
    interaction: Option<ResMut<InteractionState>>,
    mut buttons: Query<(
        &Interaction,
        &Choice,
        &mut BackgroundColor,
        &mut BorderColor,
    )>,
    mut status: Query<&mut Text, With<HoverStatus>>,
    mut window: Single<&mut Window>,
) {
    if keys.just_pressed(KeyCode::KeyM) && view.ready {
        atlas.open = !atlas.open;
    }
    if !atlas.open {
        return;
    }
    window.cursor_options.visible = true;
    window.cursor_options.grab_mode = CursorGrabMode::None;
    if keys.just_pressed(KeyCode::Escape) {
        atlas.open = false;
        return;
    }
    let mut marked = None;
    for (state, choice, _, _) in &buttons {
        match state {
            Interaction::Pressed => {
                view.jump(choice.id);
                if let Some(mut state) = interaction {
                    state.cancel_local(InteractionEndReason::Cancelled);
                }
                atlas.open = false;
                return;
            }
            Interaction::Hovered => marked = Some(choice.id),
            _ => (),
        }
    }
    for (_, choice, mut bg, mut border) in &mut buttons {
        let hot = marked == Some(choice.id);
        let pier = PIERS.contains(&choice.id);
        bg.0 = fill(choice.on_map, hot, pier);
        border.0 = if hot {
            PAPER
        } else if pier {
            PIER
        } else if choice.on_map {
            GOLD
        } else {
            Color::NONE
        };
    }
    let hint = if let Some(id) = marked {
        let (cn, en, x, y, _, _) = STOPS[id];
        let meters = view.pos.distance(Vec2::new(x, y) * PLAN).round() as i32;
        if lang.0 {
            format!("{cn}   ·   直线距离 {meters} 米   ·   点击传送")
        } else {
            format!("{en}   ·   {meters} m away   ·   Click to travel")
        }
    } else {
        map_hint(&view, lang.0).into()
    };
    for mut text in &mut status {
        if text.0 != hint {
            text.0 = hint.clone();
        }
    }
}

#[derive(Default)]
struct PinPress {
    down_local: Option<Vec2>,
    travel: bool,
    dragged: bool,
}

#[derive(Default)]
struct DisplayCache {
    size: Vec2,
    pin: Option<Vec2>,
    local_role: Option<CharacterRole>,
    press: PinPress,
}

#[allow(clippy::too_many_arguments)]
fn display(
    mut commands: Commands,
    mut atlas: ResMut<Atlas>,
    art: Res<Artwork>,
    lang: Res<Language>,
    font: Res<MapFont>,
    window: Single<&Window>,
    mut view: ResMut<View>,
    mut interaction: Option<ResMut<InteractionState>>,
    mut atlas_vp: ResMut<AtlasViewport>,
    overlay: Query<Entity, With<Overlay>>,
    buttons_q: Query<&Interaction, With<Choice>>,
    mut cache: Local<DisplayCache>,
    buttons: Res<ButtonInput<MouseButton>>,
    wheel: Res<AccumulatedMouseScroll>,
    keys: Res<ButtonInput<KeyCode>>,
    (town, surface, lake): (Res<Town>, Res<Surface>, Res<Lake>),
) {
    let screen = Vec2::new(window.width(), window.height());
    let k = ((screen - Vec2::splat(34.)) / SHEET)
        .min_element()
        .clamp(0.25, 1.36);
    let scroll = wheel.delta.y
        * if wheel.unit == MouseScrollUnit::Line {
            0.36
        } else {
            0.009
        };
    let cursor = window
        .cursor_position()
        .map(|p| (p - (screen - SHEET * k) * 0.5) / k - ORIGIN);
    let on_button = buttons_q
        .iter()
        .any(|i| matches!(i, Interaction::Hovered | Interaction::Pressed));
    let in_map = cursor.is_some_and(|p| p.cmpge(Vec2::ZERO).all() && p.cmple(MAP).all());

    if atlas.open && in_map && !on_button {
        if buttons.just_pressed(MouseButton::Left) {
            cache.press.down_local = cursor;
            cache.press.travel = keys.any_pressed([KeyCode::ShiftLeft, KeyCode::ShiftRight]);
            cache.press.dragged = false;
        }
        if let (Some(start), Some(now)) = (cache.press.down_local, cursor) {
            if start.distance(now) > 5. {
                cache.press.dragged = true;
            }
            if buttons.just_released(MouseButton::Left) && !cache.press.dragged {
                if cache.press.travel {
                    let world = World {
                        town: &town,
                        surface: &surface,
                        lake: &lake,
                    };
                    if crate::travel::place(&mut view, &world, atlas_vp.view.destination(now), None)
                    {
                        if let Some(state) = interaction.as_deref_mut() {
                            state.cancel_local(InteractionEndReason::Cancelled);
                        }
                        atlas.open = false;
                    }
                } else {
                    let plan = atlas_vp.view.unproject(now);
                    let clear = view
                        .waypoint
                        .is_some_and(|old| old.distance(plan) < 18. / atlas_vp.view.zoom());
                    view.waypoint = (!clear).then_some(plan);
                }
            }
        }
    }
    if !buttons.pressed(MouseButton::Left) {
        cache.press = PinPress::default();
    }

    let panning = buttons.pressed(MouseButton::Right)
        || (buttons.pressed(MouseButton::Left) && !on_button && cache.press.dragged);
    let moved = atlas.open && atlas_vp.view.update(cursor, panning, scroll);
    atlas_vp.scale = k;
    let current_role = interaction
        .as_deref()
        .map_or(CharacterRole::Knight, |i| i.local_role);
    let pin_changed = cache.pin != view.waypoint;
    let role_changed = cache.local_role != Some(current_role);
    if !overlay.is_empty() {
        if atlas.open && cache.size == screen && !moved && !pin_changed && !role_changed {
            return;
        }
        for id in &overlay {
            commands.entity(id).despawn_recursive();
        }
    }
    if !atlas.open {
        atlas_vp.view = MapView::default();
        cache.press = PinPress::default();
        return;
    }
    cache.size = screen;
    cache.pin = view.waypoint;
    cache.local_role = Some(current_role);
    let project = |x, y| atlas_vp.view.project(x, y);
    let top_left = atlas_vp.view.origin * (W as f32 / MAP.x);
    let region = Rect::from_corners(
        top_left,
        top_left + Vec2::new(W as f32, H as f32) / atlas_vp.view.zoom(),
    );
    let px = |n: f32| Val::Px(n * k);
    let at = |x: f32, y: f32, w: f32, h: f32| Node {
        position_type: PositionType::Absolute,
        left: px(x),
        top: px(y),
        width: px(w),
        height: px(h),
        align_items: AlignItems::Center,
        justify_content: JustifyContent::Center,
        ..default()
    };
    let text = |s: String, size: f32, color: Color| {
        (
            Text::new(s),
            TextFont {
                font: font.0.clone(),
                font_size: size * k,
                ..default()
            },
            TextColor(color),
        )
    };
    let local = |cn: &str, en: &str| if lang.0 { cn.to_owned() } else { en.to_owned() };
    commands
        .spawn((
            Overlay,
            GlobalZIndex(400),
            Node {
                width: Val::Percent(100.),
                height: Val::Percent(100.),
                position_type: PositionType::Absolute,
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                ..default()
            },
            BackgroundColor(Color::srgba(0.014, 0.026, 0.031, 0.78)),
        ))
        .with_children(|root| {
            root.spawn((
                Node {
                    width: px(SHEET.x),
                    height: px(SHEET.y),
                    border: UiRect::all(px(1.)),
                    ..default()
                },
                BackgroundColor(INK),
                BorderColor(GOLD),
            ))
            .with_children(|s| {
                let label = |x, y, w, h| Node {
                    justify_content: JustifyContent::Start,
                    ..at(x, y, w, h)
                };
                s.spawn(label(18., 6., 287., 42.)).with_child(text(
                    local("奥雷蒙特   /   王城地图", "AUREMONT    /    CITY ATLAS"),
                    20.,
                    GOLD,
                ));
                s.spawn(at(292., 8., 466., 38.)).with_child((
                    HoverStatus,
                    Text::new(map_hint(&view, lang.0)),
                    TextFont {
                        font: font.0.clone(),
                        font_size: 13.5 * k,
                        ..default()
                    },
                    TextColor(PAPER),
                ));
                s.spawn(at(785., 8., 244., 38.)).with_child(text(
                    local("M  或  Esc   关闭地图", "M  or  Esc     Close map"),
                    15.,
                    PAPER,
                ));
                s.spawn((
                    at(ORIGIN.x, ORIGIN.y, MAP.x, MAP.y),
                    ImageNode {
                        rect: Some(region),
                        ..ImageNode::new(art.plan.clone())
                    },
                ));
                for id in 0..view.boats.skiffs.len() {
                    s.spawn((
                        LiveSkiff(id),
                        at(0., 0., 14., 14.),
                        ImageNode::new(art.skiff.clone()),
                        Visibility::Hidden,
                        bevy::ui::FocusPolicy::Pass,
                    ));
                }
                let n = project(-276., 307.);
                let scale = project(340., -511.);
                if MapView::contains(scale) {
                    s.spawn(at(scale.x - 56., scale.y - 9., 112., 18.))
                        .with_child(text(local("200 米", "200 m"), 12., GOLD));
                }
                if MapView::contains(n) {
                    s.spawn(at(n.x - 10., n.y - 9., 20., 18.)).with_child(text(
                        "N".into(),
                        13.,
                        GOLD,
                    ));
                }
                let player = project(view.pos.x / PLAN, view.pos.y / PLAN);
                s.spawn(label(628., 50., 332., 35.)).with_child(text(
                    local("选择目的地", "Choose a destination"),
                    19.,
                    PAPER,
                ));
                let mut occupied = vec![player];
                for (id, &(cn, en, x, y, _, _)) in STOPS.iter().enumerate() {
                    let number = format!("{:02}", id + 1);
                    let pier = PIERS.contains(&id);
                    let accent = if pier { PIER } else { GOLD };
                    let origin = project(x, y);
                    if let Some(point) = MapView::contains(origin)
                        .then(|| pin_position(origin, &occupied))
                        .flatten()
                    {
                        occupied.push(point);
                        let shift = point - origin;
                        if shift.length() > 13. {
                            let mid = (origin + point) * 0.5;
                            s.spawn((
                                at(
                                    mid.x - shift.length() * 0.5,
                                    mid.y - 0.6,
                                    shift.length(),
                                    1.2,
                                ),
                                BackgroundColor(accent),
                                Transform::from_rotation(Quat::from_rotation_z(
                                    shift.y.atan2(shift.x),
                                )),
                                bevy::ui::FocusPolicy::Pass,
                            ));
                        }
                        let pin = Node {
                            border: UiRect::all(px(1.6)),
                            ..at(point.x - 11.5, point.y - 11.5, 23., 23.)
                        };
                        s.spawn((
                            pin,
                            Button,
                            Choice { id, on_map: true },
                            BorderRadius::MAX,
                            BorderColor(accent),
                            BackgroundColor(fill(true, false, pier)),
                        ))
                        .with_child(text(number.clone(), 12., PAPER));
                    }
                    let rows = STOPS.len().div_ceil(2);
                    let col = (id / rows) as f32;
                    let line = (id % rows) as f32;
                    let row = Node {
                        justify_content: JustifyContent::Start,
                        padding: UiRect::left(px(11.)),
                        column_gap: px(12.),
                        border: UiRect::left(px(2.)),
                        ..at(
                            628. + col * 205.,
                            ROW_TOP + line * ROW_PITCH,
                            196.,
                            ROW_HEIGHT,
                        )
                    };
                    s.spawn((
                        row,
                        Button,
                        Choice { id, on_map: false },
                        BackgroundColor(fill(false, false, pier)),
                        BorderColor(if pier { PIER } else { Color::NONE }),
                    ))
                    .with_children(|r| {
                        r.spawn(text(number, 14., accent));
                        r.spawn(text(local(cn, en), 15., PAPER));
                    });
                }
                // Persistent live horse markers (initialized immediately & updated every frame).
                for (role, fill_col, border_col) in [
                    (CharacterRole::Knight, Color::srgb(0.68, 0.36, 0.20), GOLD),
                    (
                        CharacterRole::Princess,
                        Color::srgb(0.95, 0.72, 0.80),
                        PAPER,
                    ),
                ] {
                    let (hx, hy, hvis) = live_role_pose(role, &view, interaction.as_deref())
                        .filter(|&(_, _, mounted, _)| !mounted)
                        .map(|(_, _, _, hp)| project(hp.x / PLAN, hp.y / PLAN))
                        .filter(|&pt| MapView::contains(pt))
                        .map_or((0., 0., Visibility::Hidden), |pt| {
                            (pt.x - 7., pt.y - 7., Visibility::Inherited)
                        });
                    s.spawn((
                        LiveHorseMarker { role },
                        Node {
                            border: UiRect::all(px(1.5)),
                            ..at(hx, hy, 14., 14.)
                        },
                        BackgroundColor(fill_col),
                        BorderColor(border_col),
                        Transform::from_rotation(Quat::from_rotation_z(
                            std::f32::consts::FRAC_PI_4,
                        )),
                        hvis,
                        bevy::ui::FocusPolicy::Pass,
                    ));
                }
                if let Some(pin) = view.waypoint {
                    let pt = project(pin.x, pin.y);
                    if MapView::contains(pt) {
                        s.spawn((
                            Node {
                                border: UiRect::all(px(2.)),
                                ..at(pt.x - 9., pt.y - 9., 18., 18.)
                            },
                            BackgroundColor(Color::srgb(0.95, 0.42, 0.16)),
                            BorderColor(PAPER),
                            BorderRadius::MAX,
                            bevy::ui::FocusPolicy::Pass,
                        ))
                        .with_child(text("★".into(), 11., PAPER));
                    }
                }
                // Persistent live character markers & labels for both Knight and Princess
                // (updated in real time every frame without rebuilding the map UI).
                for role in [CharacterRole::Knight, CharacterRole::Princess] {
                    let is_local = role == current_role;
                    let ptr_img = match role {
                        CharacterRole::Knight => art.knight_pointer.clone(),
                        CharacterRole::Princess => art.princess_pointer.clone(),
                    };
                    let badge_bg = match role {
                        CharacterRole::Knight => Color::srgba(0.05, 0.16, 0.24, 0.90),
                        CharacterRole::Princess => Color::srgba(0.28, 0.08, 0.18, 0.90),
                    };
                    let badge_border = if is_local {
                        GOLD
                    } else if role == CharacterRole::Princess {
                        Color::srgb(1.0, 0.62, 0.80)
                    } else {
                        Color::srgb(0.45, 0.88, 1.0)
                    };
                    let tag_text = match (role, lang.0, is_local) {
                        (CharacterRole::Knight, true, true) => "骑士·你",
                        (CharacterRole::Knight, true, false) => "骑士",
                        (CharacterRole::Knight, false, true) => "Knight (You)",
                        (CharacterRole::Knight, false, false) => "Knight",
                        (CharacterRole::Princess, true, true) => "公主·你",
                        (CharacterRole::Princess, true, false) => "公主",
                        (CharacterRole::Princess, false, true) => "Princess (You)",
                        (CharacterRole::Princess, false, false) => "Princess",
                    };
                    let marker_size = if is_local { 28. } else { 24. };
                    let half = marker_size * 0.5;
                    let (mx, my, mrot, mvis, lx, ly) =
                        live_role_pose(role, &view, interaction.as_deref())
                            .map(|(pos, facing, _, _)| {
                                (project(pos.x / PLAN, pos.y / PLAN), facing)
                            })
                            .filter(|&(pt, _)| MapView::contains(pt))
                            .map_or(
                                (0., 0., Quat::IDENTITY, Visibility::Hidden, 0., 0.),
                                |(pt, facing)| {
                                    (
                                        pt.x - half,
                                        pt.y - half,
                                        Quat::from_rotation_z(facing),
                                        Visibility::Inherited,
                                        pt.x - 36.,
                                        pt.y + 14.,
                                    )
                                },
                            );
                    s.spawn((
                        LiveActorMarker { role },
                        at(mx, my, marker_size, marker_size),
                        ImageNode::new(ptr_img),
                        Transform::from_rotation(mrot),
                        mvis,
                        bevy::ui::FocusPolicy::Pass,
                    ));
                    s.spawn((
                        LiveActorLabel { role },
                        Node {
                            border: UiRect::all(px(1.2)),
                            padding: UiRect::axes(px(5.), px(1.)),
                            ..at(lx, ly, 72., 18.)
                        },
                        BackgroundColor(badge_bg),
                        BorderColor(badge_border),
                        BorderRadius::all(px(5.)),
                        mvis,
                        bevy::ui::FocusPolicy::Pass,
                    ))
                    .with_child(text(tag_text.to_owned(), 10.5, PAPER));
                }
                s.spawn((
                    at(628., 625., 401., 1.),
                    BackgroundColor(Color::srgb(0.47, 0.381, 0.25)),
                ));
                s.spawn((
                    at(628., 646., 21., 21.),
                    ImageNode::new(art.knight_pointer.clone()),
                ));
                s.spawn(label(653., 643., 51., 27.)).with_child(text(
                    local("骑士", "Knight"),
                    13.5,
                    PAPER,
                ));
                s.spawn((
                    at(703., 646., 21., 21.),
                    ImageNode::new(art.princess_pointer.clone()),
                ));
                s.spawn(label(728., 643., 60., 27.)).with_child(text(
                    local("公主", "Princess"),
                    13.5,
                    PAPER,
                ));
                s.spawn((
                    at(792., 651., 11., 11.),
                    BackgroundColor(GOLD),
                    BorderColor(Color::srgb(0.3, 0.19, 0.085)),
                    BorderRadius::MAX,
                ));
                s.spawn(label(808., 643., 51., 27.)).with_child(text(
                    local("入口", "Doors"),
                    13.5,
                    PAPER,
                ));
                s.spawn((
                    at(865., 651., 11., 11.),
                    BackgroundColor(PIER),
                    BorderRadius::MAX,
                ));
                s.spawn(label(881., 643., 56., 27.)).with_child(text(
                    local("码头", "Piers"),
                    13.5,
                    PIER,
                ));
                s.spawn((at(936., 647., 19., 19.), ImageNode::new(art.skiff.clone())));
                s.spawn(label(960., 643., 66., 27.)).with_child(text(
                    local("划艇", "Skiffs"),
                    13.5,
                    PAPER,
                ));
            });
        });
}

fn live_role_pose(
    role: CharacterRole,
    view: &View,
    interaction: Option<&crate::interaction::InteractionState>,
) -> Option<(Vec2, f32, bool, Vec2)> {
    if let Some(inter) = interaction {
        let actor = inter.actor(role);
        if role == inter.local_role {
            let facing = if view.aerial {
                view.heading
            } else {
                view.motion.facing
            };
            Some((view.pos, facing, view.mounted, view.horse_pos))
        } else {
            Some((actor.pos, actor.facing, actor.mounted, actor.horse_pos))
        }
    } else if role == CharacterRole::Knight {
        let facing = if view.aerial {
            view.heading
        } else {
            view.motion.facing
        };
        Some((view.pos, facing, view.mounted, view.horse_pos))
    } else {
        None
    }
}

fn update_live_markers(
    atlas: Res<Atlas>,
    atlas_vp: Res<AtlasViewport>,
    view: Res<View>,
    interaction: Option<Res<crate::interaction::InteractionState>>,
    mut actors_q: Query<
        (&LiveActorMarker, &mut Node, &mut Transform, &mut Visibility),
        (Without<LiveActorLabel>, Without<LiveHorseMarker>),
    >,
    mut labels_q: Query<
        (&LiveActorLabel, &mut Node, &mut Visibility),
        (Without<LiveActorMarker>, Without<LiveHorseMarker>),
    >,
    mut horses_q: Query<
        (&LiveHorseMarker, &mut Node, &mut Visibility),
        (Without<LiveActorMarker>, Without<LiveActorLabel>),
    >,
    mut skiffs: Query<
        (&LiveSkiff, &mut Node, &mut Transform, &mut Visibility),
        (
            Without<LiveActorMarker>,
            Without<LiveActorLabel>,
            Without<LiveHorseMarker>,
        ),
    >,
) {
    if !atlas.open {
        return;
    }
    let k = atlas_vp.scale;
    for (id, mut node, mut transform, mut visibility) in &mut skiffs {
        let skiff = &view.boats.skiffs[id.0];
        let plan = skiff.pos / PLAN;
        let pt = atlas_vp.view.project(plan.x, plan.y);
        if MapView::contains(pt) {
            node.left = Val::Px((pt.x - 7.) * k);
            node.top = Val::Px((pt.y - 7.) * k);
            transform.rotation = Quat::from_rotation_z(skiff.facing);
            *visibility = Visibility::Inherited;
        } else {
            *visibility = Visibility::Hidden;
        }
    }
    let local_role = interaction
        .as_deref()
        .map_or(CharacterRole::Knight, |i| i.local_role);

    for (marker, mut node, mut transform, mut vis) in &mut actors_q {
        let Some((pos, facing, _, _)) = live_role_pose(marker.role, &view, interaction.as_deref())
        else {
            *vis = Visibility::Hidden;
            continue;
        };
        let pt = atlas_vp.view.project(pos.x / PLAN, pos.y / PLAN);
        if MapView::contains(pt) {
            let half = if marker.role == local_role { 14. } else { 12. };
            node.left = Val::Px((pt.x - half) * k);
            node.top = Val::Px((pt.y - half) * k);
            transform.rotation = Quat::from_rotation_z(facing);
            *vis = Visibility::Inherited;
        } else {
            *vis = Visibility::Hidden;
        }
    }

    for (label_m, mut node, mut vis) in &mut labels_q {
        // On the full atlas the nearby numbered stops share the label area.
        // The two marker colours are identified in the permanent legend.
        if atlas_vp.view.zoom() < 1.6 {
            *vis = Visibility::Hidden;
            continue;
        }
        let Some((pos, _, _, _)) = live_role_pose(label_m.role, &view, interaction.as_deref())
        else {
            *vis = Visibility::Hidden;
            continue;
        };
        let pt = atlas_vp.view.project(pos.x / PLAN, pos.y / PLAN);
        let top = if label_m.role == local_role {
            pt.y - 34.
        } else {
            pt.y + 16.
        };
        if MapView::contains(pt) && top >= ORIGIN.y && top + 18. <= ORIGIN.y + MAP.y {
            node.left = Val::Px((pt.x - 36.).clamp(ORIGIN.x, ORIGIN.x + MAP.x - 72.) * k);
            node.top = Val::Px(top * k);
            *vis = Visibility::Inherited;
        } else {
            *vis = Visibility::Hidden;
        }
    }

    for (horse_m, mut node, mut vis) in &mut horses_q {
        let Some((_, _, mounted, horse_pos)) =
            live_role_pose(horse_m.role, &view, interaction.as_deref())
        else {
            *vis = Visibility::Hidden;
            continue;
        };
        if mounted {
            *vis = Visibility::Hidden;
            continue;
        }
        let pt = atlas_vp
            .view
            .project(horse_pos.x / PLAN, horse_pos.y / PLAN);
        if MapView::contains(pt) {
            node.left = Val::Px((pt.x - 7.) * k);
            node.top = Val::Px((pt.y - 7.) * k);
            *vis = Visibility::Inherited;
        } else {
            *vis = Visibility::Hidden;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn waypoint_buttons_fit_and_do_not_overlap_the_player() {
        let rows = STOPS.len().div_ceil(2);
        assert!(ROW_TOP + (rows - 1) as f32 * ROW_PITCH + ROW_HEIGHT <= 625.);
        let map = MapView::default();
        for &(_, _, px, py, _, _) in STOPS {
            let mut occupied = vec![map.project(px, py)];
            for &(name, _, x, y, _, _) in STOPS {
                let point = pin_position(map.project(x, y), &occupied)
                    .unwrap_or_else(|| panic!("No space for {name}"));
                assert!(MapView::contains(point));
                occupied.push(point);
            }
        }
    }

    #[test]
    fn map_contains_all_waypoints_and_clamps_to_printed_bounds() {
        let mut view = MapView::default();
        for &(_, _, x, y, _, _) in STOPS {
            assert!(
                MapView::contains(view.project(x, y)),
                "Unmapped destination ({x},{y})"
            );
        }
        for (end, out) in piers() {
            let plan = end / PLAN;
            let marker = view.project(plan.x, plan.y);
            assert!(MapView::contains(marker), "Pier outside atlas at {plan:?}");
            let destination = view.destination(marker - ORIGIN);
            assert!(destination.distance(end - out * 1.5) < 0.001);
        }
        for skiff in View::default().boats.skiffs {
            let plan = skiff.pos / PLAN;
            assert!(
                MapView::contains(view.project(plan.x, plan.y)),
                "Skiff outside atlas at {plan:?}"
            );
        }
        let pointer = Vec2::new(327., 244.);
        let anchor = Vec2::new(WEST + pointer.x / MAP_SCALE, NORTH - pointer.y / MAP_SCALE);
        view.update(Some(pointer), false, 1.5);
        assert!(view.project(anchor.x, anchor.y).distance(ORIGIN + pointer) < 0.001);
        // Pan repeatedly beyond the lower right at full zoom.
        for _ in 0..4 {
            view.update(Some(MAP), false, 1.);
            view.update(Some(MAP), true, 0.);
            view.update(Some(Vec2::ZERO), true, 0.);
        }
        assert_eq!(view.zoom(), 4.);
        assert!(view.origin.distance(MAP * 0.75) < 0.001);
        view.update(Some(pointer), false, -4.);
        assert_eq!(view.zoom(), 1.);
        assert_eq!(view.origin, Vec2::ZERO);
        // Verify unproject round-trips cleanly across zoom & pan.
        view.update(Some(pointer), false, 1.25);
        let plan = view.unproject(pointer);
        assert!(view.project(plan.x, plan.y).distance(ORIGIN + pointer) < 0.01);
    }

    #[test]
    fn live_role_pose_tracks_local_and_partner_in_real_time() {
        let mut view = View {
            aerial: false,
            pos: Vec2::new(10.0, -25.0),
            mounted: true,
            ..Default::default()
        };
        view.motion.facing = 0.75;

        let mut inter = crate::interaction::InteractionState {
            local_role: CharacterRole::Knight,
            ..Default::default()
        };
        inter.actor_mut(CharacterRole::Princess).pos = Vec2::new(-40.0, 60.0);
        inter.actor_mut(CharacterRole::Princess).facing = -1.1;
        inter.actor_mut(CharacterRole::Princess).mounted = false;
        inter.actor_mut(CharacterRole::Princess).horse_pos = Vec2::new(-38.0, 58.0);

        let (kp, kf, km, _) =
            live_role_pose(CharacterRole::Knight, &view, Some(&inter)).expect("knight pose");
        assert_eq!(kp, Vec2::new(10.0, -25.0));
        assert!((kf - 0.75).abs() < 1e-5);
        assert!(km);

        let (pp, pf, pm, php) =
            live_role_pose(CharacterRole::Princess, &view, Some(&inter)).expect("princess pose");
        assert_eq!(pp, Vec2::new(-40.0, 60.0));
        assert!((pf - (-1.1)).abs() < 1e-5);
        assert!(!pm);
        assert_eq!(php, Vec2::new(-38.0, 58.0));
    }
}
