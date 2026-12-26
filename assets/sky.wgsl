#import bevy_pbr::mesh_view_bindings::{view, globals}

@group(2) @binding(0) var<uniform> weather: vec4<f32>;
@group(2) @binding(1) var panorama: texture_2d<f32>;
@group(2) @binding(2) var<uniform> discharge: vec4<f32>;
@group(2) @binding(3) var<uniform> celestial: vec4<f32>;
@group(2) @binding(4) var<uniform> twilight_info: vec4<f32>;

// Sample the original 4K radiance panorama without requiring float32-filterable support.
fn sample_sky(d: vec3<f32>, glow: f32) -> vec3<f32> {
    let horizontal = max(0.00001, length(d.xz));
    let drift = globals.time * 0.00049 * (1.0 - smoothstep(0.25, 0.93, glow));
    let u = fract(atan2(d.z, d.x) * 0.15915494 + 0.19769 + drift);
    let v = 0.5 - atan2(2.43 * d.y, horizontal) * 0.31830989;
    let dim = vec2<i32>(textureDimensions(panorama));
    var p = vec2(u, v) * vec2<f32>(dim) - 0.5;
    // The panorama repeats in longitude and clamps at the poles.
    p.y = clamp(p.y, 0.0, f32(dim.y - 1));
    let c = vec2<i32>(floor(p));
    let x0 = select(c.x, dim.x - 1, c.x < 0);
    let x1 = select(c.x + 1, 0, c.x + 1 >= dim.x);
    let y1 = min(c.y + 1, dim.y - 1);
    let f = fract(p);
    let ab = mix(textureLoad(panorama, vec2(x0, c.y), 0), textureLoad(panorama, vec2(x1, c.y), 0), f.x);
    let cd = mix(textureLoad(panorama, vec2(x0, y1), 0), textureLoad(panorama, vec2(x1, y1), 0), f.x);
    let daylight = min(mix(ab, cd, f.y).rgb, vec3(12.0));
    return daylight * vec3(1.73, 1.95, 2.24);
}

struct SkyRay {
    @builtin(position) position: vec4<f32>,
    @location(0) direction: vec3<f32>,
}

@vertex
fn vertex(@location(0) pos: vec3<f32>) -> SkyRay {
    let eye = view.view_from_clip * vec4(pos.xy, 1.0, 1.0);
    let ray = view.world_from_view * vec4(eye.xyz, 0.0);
    // Bevy uses reverse Z, with the infinitely distant sky at depth zero.
    return SkyRay(vec4(pos.xy, 0.0, 1.0), ray.xyz);
}

fn lattice(p: vec2<f32>) -> f32 {
    var h = fract(p.xyx * vec3(0.1031, 0.0973, 0.1099));
    h += dot(h, h.yzx + 33.33);
    return fract((h.x + h.y) * h.z);
}

fn hash3(p: vec3<f32>) -> f32 {
    var q = fract(p * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.x + q.y) * q.z);
}

fn noise(p: vec2<f32>) -> f32 {
    let cell = floor(p);
    let v = fract(p);
    let t = v * v * (3.0 - 2.0 * v);
    let a = mix(lattice(cell), lattice(cell + vec2(1.0, 0.0)), t.x);
    let b = mix(lattice(cell + vec2(0.0, 1.0)), lattice(cell + vec2(1.0, 1.0)), t.x);
    return mix(a, b, t.y);
}

// Rotate successive octaves so the square lattice leaves no preferred axis.
fn finer(p: vec2<f32>) -> vec2<f32> {
    return vec2(1.66 * p.x + 1.23 * p.y, 1.66 * p.y - 1.23 * p.x) + vec2(4.1, 7.3);
}

fn body(p: vec2<f32>) -> f32 {
    let q = finer(p);
    return 0.520 * noise(p) + 0.256 * noise(q) + 0.128 * noise(finer(q));
}

fn edge(p: vec2<f32>) -> f32 {
    let q = finer(finer(finer(p)));
    return 0.056 * noise(q) + 0.027 * noise(finer(q)) + 0.013 * noise(finer(finer(q)));
}

// Crisp twinkling alpine starfield on a 3D spherical grid.
fn starfield(d: vec3<f32>) -> vec3<f32> {
    let grid = d * 195.0;
    let cell = floor(grid);
    let local = fract(grid) - 0.5;
    let seed = hash3(cell);
    if seed < 0.962 {
        return vec3(0.0);
    }
    let jitter = vec3(hash3(cell + 17.1), hash3(cell + 41.3), hash3(cell + 73.7)) - 0.5;
    let dist = length(local - jitter * 0.55);
    let core = exp(-dist * dist * 165.0);
    let twinkle = 0.72 + 0.28 * sin(globals.time * (1.8 + seed * 5.0) + seed * 120.0);
    let mag = smoothstep(0.962, 1.0, seed);
    let tint = mix(vec3(0.75, 0.86, 1.15), vec3(1.12, 0.95, 0.78), fract(seed * 91.7));
    return tint * core * twinkle * (0.45 + 2.8 * mag * mag);
}

@fragment
fn fragment(ray: SkyRay) -> @location(0) vec4<f32> {
    let d = normalize(ray.direction);
    let sun = normalize(celestial.xyz);
    let moon = normalize(twilight_info.xyz);
    let night = celestial.w;
    let twilight = twilight_info.w;
    let glow = max(0.0, dot(d, sun));
    let moon_glow = max(0.0, dot(d, moon));
    let cover = weather.x;
    let rain = smoothstep(0.20, 1.0, weather.y);
    let thunder = smoothstep(0.75, 1.0, weather.y);
    let snow = weather.z;
    let haze = smoothstep(0.22, 0.70, cover);

    // Scene-linear HDR intensities before the Tony McMapface display transform.
    var horizon = mix(vec3(1.24, 2.61, 2.92), vec3(1.28, 1.52, 1.65), haze);
    horizon = mix(horizon, vec3(0.23, 0.34, 0.48), rain);
    horizon = mix(horizon, vec3(0.20, 0.30, 0.45), thunder);
    horizon = mix(horizon, vec3(1.44, 1.73, 2.01), snow);

    // Warm golden-rose sunset/sunrise horizon belt and deep moonlit horizon.
    let warm_horizon = mix(vec3(1.95, 0.96, 0.48), vec3(0.85, 0.56, 0.50), haze);
    horizon = mix(horizon, warm_horizon, twilight * (1.0 - rain * 0.65) * 0.86);
    let night_horizon = vec3(0.045, 0.085, 0.165);
    horizon = mix(horizon, night_horizon, night);

    if d.y < 0.0 {
        return vec4(horizon, 1.0);
    }
    let blue = mix(vec3(0.18, 0.81, 1.47), vec3(0.027, 0.29, 0.88), smoothstep(0.08, 0.8, d.y));
    let grey = mix(vec3(0.36, 0.54, 0.76), vec3(0.05, 0.09, 0.16), rain);
    var sky = mix(blue, grey, haze);

    // Dawn / dusk atmospheric gradient: deep sapphire zenith into glowing coral-amber horizon.
    let dusk_zenith = vec3(0.06, 0.13, 0.34);
    let dusk_mid = mix(vec3(1.38, 0.52, 0.34), vec3(0.45, 0.34, 0.46), smoothstep(0.0, 0.38, d.y));
    let dusk_sky = mix(dusk_mid, dusk_zenith, smoothstep(0.08, 0.65, d.y));
    sky = mix(sky, dusk_sky, twilight * (1.0 - rain * 0.6) * 0.85);

    // Night zenith: deep alpine indigo.
    let night_sky = mix(vec3(0.032, 0.062, 0.135), vec3(0.008, 0.017, 0.048), smoothstep(0.04, 0.75, d.y));
    sky = mix(sky, night_sky, night);

    // Solar disc & Mie scattering halo (attenuated when below horizon or overcast).
    let sun_vis = (1.0 - haze) * smoothstep(-0.08, 0.06, sun.y);
    let sun_tint = mix(vec3(1.0, 0.76, 0.44), vec3(1.55, 0.62, 0.22), twilight);
    sky += sun_vis * sun_tint * (
        1.9 * pow(glow, 8.0)
        + 4.5 * pow(glow, 140.0)
        + 18.0 * smoothstep(0.99982, 0.99992, glow)
    );
    // Broad solar horizon glow band during golden hour / dawn.
    let band_glow = exp(-d.y * 5.2) * pow(glow, 2.2) * twilight * (1.0 - rain * 0.7);
    sky += vec3(1.85, 0.82, 0.32) * band_glow * 1.25;

    // Moon disc, silver lunar corona, and alpine starfield at night.
    if night > 0.02 {
        let clear_night = night * (1.0 - haze * 0.75) * (1.0 - rain * 0.85);
        let moon_disc = smoothstep(0.99945, 0.99962, moon_glow);
        let moon_halo = 0.24 * pow(moon_glow, 18.0) + 1.15 * pow(moon_glow, 220.0);
        sky += clear_night * vec3(0.74, 0.84, 1.05) * (moon_halo + 5.8 * moon_disc);
        // Subtle alpine Milky Way glow + twinkling crisp stars.
        let latitude = dot(d, normalize(vec3(0.42, -0.35, 0.84))) * 4.2;
        let mw_band = exp(-latitude * latitude);
        sky += clear_night * smoothstep(0.05, 0.26, d.y) * (
            starfield(d) * 2.15 + vec3(0.022, 0.032, 0.058) * mw_band
        );
    }

    // Project two moving cloud decks. Curvature compresses the distant layer
    // without the aliasing produced by a flat plane right at the horizon.
    let uv = d.xz / sqrt(d.y * d.y + 0.027);
    let wind = globals.time * vec2(0.027, -0.010);
    if haze < 1.0 {
        let veil = body(uv * vec2(1.55, 5.4) - wind * 0.47 + 12.6);
        let veil_col = mix(
            mix(vec3(1.9, 2.45, 3.0), vec3(2.3, 1.35, 0.88), twilight),
            vec3(0.11, 0.16, 0.26),
            night,
        );
        sky = mix(sky, veil_col, 0.34 * (1.0 - haze) * smoothstep(0.46, 0.74, veil));
    }

    let p = uv * 1.85 - wind + vec2(5.8, 2.6);
    let base = body(p);
    let cloud = base + edge(p - 0.18 * wind);
    let density = smoothstep(0.66 - 0.48 * cover, 0.76 - 0.48 * cover, cloud);

    // Estimate light arriving through the bank along the active light direction + silver lining.
    let active_dir = select(sun, moon, night > 0.65);
    let towards_sun = body(p + active_dir.xz * 0.23);
    let facing = saturate(0.48 + 3.1 * (base - towards_sun) - 1.3 * (base - 0.5));
    let silver = pow(max(0.0, dot(d, active_dir)), 10.0) * (1.0 - density * 0.55);

    var pearly = mix(vec3(0.62, 0.92, 1.44), vec3(4.5, 4.26, 3.72), facing);
    pearly += vec3(1.1, 0.85, 0.55) * silver * 0.85;
    let dusk_cloud = mix(vec3(0.32, 0.24, 0.38), vec3(2.85, 1.28, 0.62), facing)
        + vec3(2.2, 0.92, 0.38) * silver;
    pearly = mix(pearly, dusk_cloud, twilight * 0.9);
    let night_cloud = mix(vec3(0.022, 0.036, 0.068), vec3(0.11, 0.16, 0.24), facing)
        + vec3(0.25, 0.34, 0.52) * silver * 0.65;
    pearly = mix(pearly, night_cloud, night);

    let heavy = mix(vec3(0.08, 0.12, 0.19), vec3(0.31, 0.39, 0.48), facing) * mix(1.0, 0.22, night);
    let mist = mix(vec3(0.56, 0.72, 0.89), vec3(1.87, 2.10, 2.27), facing) * mix(1.0, 0.14, night);
    let vapour = mix(pearly, mix(mist, heavy, rain), haze);
    sky = mix(sky, vapour, density);

    // Blend photographed Alpine HDR clouds strongest in daytime, gracefully giving way
    // to the dynamic twilight & starry night dome after sunset.
    let photo = sample_sky(d, glow);
    let luma = dot(photo, vec3(0.2126, 0.7152, 0.0722));
    let cloud_light = vec3(0.63, 0.72, 0.86) * min(luma, 2.0) * (1.0 - 0.74 * rain);
    let photo_weight = (0.91 - 0.42 * haze) * (1.0 - twilight * 0.68) * (1.0 - night * 0.96);
    sky = mix(sky, mix(photo, cloud_light, haze), photo_weight);

    // Turbulent layers beneath the main deck during thunderstorms.
    if thunder > 0.0 {
        let low = body(p * 1.47 - wind * 1.21 + vec2(2.2, 1.1));
        let bank = smoothstep(0.28, 0.69, 0.60 * cloud + 0.40 * low);
        let shadow = mix(vec3(0.080, 0.143, 0.229), vec3(0.020, 0.030, 0.065), bank)
            * mix(1.0, 0.35, night);
        sky = mix(sky, 0.36 * sky + shadow, thunder);
    }

    // Project lightning glow into the cloud-to-ground channel's direction.
    if discharge.w > 0.0 {
        let to_head = discharge.xyz - view.world_position;
        let distance_to_head = max(1.0, length(to_head));
        let deviation = d - to_head / distance_to_head;
        let delta = dot(deviation, deviation);
        let spread = clamp(255.0 / distance_to_head, 0.72, 1.45);
        let hot = exp(-delta * 76.0 / spread);
        let cloud_scatter = exp(-delta * 4.7 / spread);
        let translucency = 1.0 - smoothstep(0.29, 0.78, cloud);
        let corona = vec3(0.59, 0.69, 1.0) * hot * (1.6 + 1.4 * translucency);
        let wash = vec3(0.34, 0.47, 0.96) * cloud_scatter * (0.35 + 1.05 * translucency);
        sky += (corona + wash) * discharge.w;
    }

    let elevation = 1.0 - exp(-d.y * mix(9.0, 4.0, haze));
    return vec4(mix(horizon, sky, elevation), 1.0);
}
