//! North-up travel atlas. Street and bridge geometry is in Blender metres.
//! Doors and roof outlines come from the same manifest used by the walker.
use crate::{
    hud::{Language, MapFont},
    Layout, Town, View, PLAN, STOPS,
};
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
    pointer: Handle<Image>,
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

impl Plugin for AtlasPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Atlas>()
            .add_systems(PostStartup, draw_plan)
            .add_systems(Update, (navigate, display).chain().after(crate::controls));
    }
}

// The artist's map stays in unscaled plan coordinates. The exported
// manifest and real-time player's position are in metres at scale PLAN.
const WEST: f32 = -500.;
const NORTH: f32 = 477.;
const W: usize = 2000;
const H: usize = 2140;
const PX: f32 = 2.;
const SHEET: Vec2 = Vec2::new(1048., 704.);
const MAP: Vec2 = Vec2::new(590., 590. * H as f32 / W as f32);
const ORIGIN: Vec2 = Vec2::new(18., 54.);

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
        ORIGIN + (Vec2::new(x - WEST, NORTH - y) * (MAP.x / 1000.) - self.origin) * self.zoom()
    }
    fn unproject(&self, local: Vec2) -> Vec2 {
        let map_pt = self.origin + local / self.zoom();
        Vec2::new(
            WEST + map_pt.x * (1000. / MAP.x),
            NORTH - map_pt.y * (1000. / MAP.x),
        )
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
            let lake = Vec2::new(x.abs() - 344., (y - 60.).abs() - 284.);
            let mut coast = (margin.max(Vec2::ZERO).length() + margin.max_element().min(0.))
                .max(-(lake.max(Vec2::ZERO).length() + lake.max_element().min(0.)));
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
            let color: Rgb = if coast > 0. {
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
    // Timber piers extend away from the two viaducts, with brass ladder
    // rails at the deep ends. Draw them at their physical coordinates.
    for side in [-1., 1.] {
        for &(x, y, dir) in &[(58.3675, -17., -1.), (60.24, -89., 1.)] {
            chart.block(side * x, y - dir * 4.5, 5., 9., 0., [168, 119, 68], path);
            for dx in [-1.6, 1.6] {
                chart.circle(side * x + dx, y, 1.45, [108, 228, 220]);
            }
        }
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
    // Survey bar measured in real scene metres, between the southern bridges.
    let segment = 50. / PLAN;
    for i in 0..4 {
        chart.block(
            (i as f32 - 1.5) * segment,
            -188.,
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
    let mut arrow = vec![0; 80 * 80 * 4];
    for j in 0..80 {
        for i in 0..80 {
            let p = Vec2::new(i as f32 - 40., j as f32 - 40.);
            let inner = (p.y + 30. - p.x.abs() * 2.25).min(11. + p.x.abs() * 0.62 - p.y);
            let col = if inner > 0. {
                [78, 255, 248, 255]
            } else if inner > -8. {
                [8, 39, 49, 255]
            } else {
                [0, 0, 0, 0]
            };
            let k = (j * 80 + i) * 4;
            arrow[k..k + 4].copy_from_slice(&col);
        }
    }
    commands.insert_resource(Artwork {
        plan: images.add(image(W, H, chart.0)),
        pointer: images.add(image(80, 80, arrow)),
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

fn navigate(
    keys: Res<ButtonInput<KeyCode>>,
    lang: Res<Language>,
    mut atlas: ResMut<Atlas>,
    mut view: ResMut<View>,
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
    for (interaction, choice, _, _) in &buttons {
        match interaction {
            Interaction::Pressed => {
                view.jump(choice.id);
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
    } else if lang.0 {
        "滚轮缩放   ·   拖动平移   ·   单击空白设导航标".into()
    } else {
        "Scroll zoom   ·   Drag pan   ·   Click map to pin".into()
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
    dragged: bool,
}

#[allow(clippy::too_many_arguments)]
fn display(
    mut commands: Commands,
    atlas: Res<Atlas>,
    art: Res<Artwork>,
    lang: Res<Language>,
    font: Res<MapFont>,
    window: Single<&Window>,
    mut view: ResMut<View>,
    interaction: Option<Res<crate::interaction::InteractionState>>,
    overlay: Query<Entity, With<Overlay>>,
    buttons_q: Query<&Interaction, With<Choice>>,
    mut last_size: Local<Vec2>,
    mut last_pin: Local<Option<Vec2>>,
    mut viewport: Local<MapView>,
    mut press: Local<PinPress>,
    buttons: Res<ButtonInput<MouseButton>>,
    wheel: Res<AccumulatedMouseScroll>,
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
            press.down_local = cursor;
            press.dragged = false;
        }
        if buttons.pressed(MouseButton::Left) {
            if let (Some(start), Some(now)) = (press.down_local, cursor) {
                if start.distance(now) > 5. {
                    press.dragged = true;
                }
            }
        }
        if buttons.just_released(MouseButton::Left) {
            if !press.dragged {
                if let Some(local) = cursor {
                    let plan = viewport.unproject(local);
                    if view
                        .waypoint
                        .is_some_and(|old| old.distance(plan) < 18. / viewport.zoom())
                    {
                        view.waypoint = None;
                    } else {
                        view.waypoint = Some(plan);
                    }
                }
            }
            press.down_local = None;
            press.dragged = false;
        }
    } else if !buttons.pressed(MouseButton::Left) {
        press.down_local = None;
        press.dragged = false;
    }

    let panning = buttons.pressed(MouseButton::Right)
        || (buttons.pressed(MouseButton::Left) && !on_button && press.dragged);
    let moved = atlas.open && viewport.update(cursor, panning, scroll);
    let pin_changed = *last_pin != view.waypoint;
    if !overlay.is_empty() {
        if atlas.open && *last_size == screen && !moved && !pin_changed {
            return;
        }
        for id in &overlay {
            commands.entity(id).despawn_recursive();
        }
    }
    if !atlas.open {
        *viewport = MapView::default();
        *press = PinPress::default();
        return;
    }
    *last_size = screen;
    *last_pin = view.waypoint;
    let project = |x, y| viewport.project(x, y);
    let top_left = viewport.origin * (W as f32 / MAP.x);
    let region = Rect::from_corners(
        top_left,
        top_left + Vec2::new(W as f32, H as f32) / viewport.zoom(),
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
                    Text::new(local(
                        "滚轮缩放   ·   拖动平移   ·   单击空白设导航标",
                        "Scroll zoom   ·   Drag pan   ·   Click map to pin",
                    )),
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
                let n = project(-276., 307.);
                let scale = project(0., -206.);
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
                if let Some(inter) = interaction.as_deref() {
                    for (role, fill_col, border_col) in [
                        (
                            auremont_proto::CharacterRole::Knight,
                            Color::srgb(0.68, 0.36, 0.20),
                            GOLD,
                        ),
                        (
                            auremont_proto::CharacterRole::Princess,
                            Color::srgb(0.95, 0.72, 0.80),
                            PAPER,
                        ),
                    ] {
                        let actor = inter.actor(role);
                        let is_mounted = if role == inter.local_role {
                            view.mounted
                        } else {
                            actor.mounted
                        };
                        if !is_mounted {
                            let hpos = if role == inter.local_role {
                                view.horse_pos
                            } else {
                                actor.horse_pos
                            };
                            let horse = project(hpos.x / PLAN, hpos.y / PLAN);
                            if MapView::contains(horse) {
                                s.spawn((
                                    Node {
                                        border: UiRect::all(px(1.5)),
                                        ..at(horse.x - 7., horse.y - 7., 14., 14.)
                                    },
                                    BackgroundColor(fill_col),
                                    BorderColor(border_col),
                                    Transform::from_rotation(Quat::from_rotation_z(
                                        std::f32::consts::FRAC_PI_4,
                                    )),
                                    bevy::ui::FocusPolicy::Pass,
                                ));
                            }
                        }
                    }
                } else if !view.mounted {
                    let horse = project(view.horse_pos.x / PLAN, view.horse_pos.y / PLAN);
                    if MapView::contains(horse) {
                        s.spawn((
                            Node {
                                border: UiRect::all(px(1.5)),
                                ..at(horse.x - 7., horse.y - 7., 14., 14.)
                            },
                            BackgroundColor(Color::srgb(0.68, 0.36, 0.20)),
                            BorderColor(GOLD),
                            Transform::from_rotation(Quat::from_rotation_z(
                                std::f32::consts::FRAC_PI_4,
                            )),
                            bevy::ui::FocusPolicy::Pass,
                        ));
                    }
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
                if MapView::contains(player) {
                    s.spawn((
                        at(player.x - 13., player.y - 13., 26., 26.),
                        ImageNode::new(art.pointer.clone()),
                        Transform::from_rotation(Quat::from_rotation_z(view.heading)),
                    ));
                }
                s.spawn((
                    at(628., 625., 401., 1.),
                    BackgroundColor(Color::srgb(0.47, 0.381, 0.25)),
                ));
                s.spawn((
                    at(628., 645., 23., 23.),
                    ImageNode::new(art.pointer.clone()),
                ));
                let here = if view.aerial {
                    local("步行起点", "Walk start")
                } else {
                    local("当前位置", "You are here")
                };
                s.spawn(label(657., 643., 104., 27.))
                    .with_child(text(here, 14., PAPER));
                s.spawn((
                    at(760., 651., 11., 11.),
                    BackgroundColor(GOLD),
                    BorderColor(Color::srgb(0.3, 0.19, 0.085)),
                    BorderRadius::MAX,
                ));
                s.spawn(label(779., 643., 124., 27.)).with_child(text(
                    local("可开关的门", "Doors"),
                    14.,
                    PAPER,
                ));
                s.spawn((
                    at(899., 649., 15., 15.),
                    BackgroundColor(fill(true, false, true)),
                    BorderColor(PIER),
                    BorderRadius::MAX,
                ));
                s.spawn(label(922., 643., 106., 27.)).with_child(text(
                    local("游泳码头", "Swim pier"),
                    14.,
                    PIER,
                ));
            });
        });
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
        let pointer = Vec2::new(327., 244.);
        let anchor = Vec2::new(
            WEST + pointer.x * 1000. / MAP.x,
            NORTH - pointer.y * 1000. / MAP.x,
        );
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
}
