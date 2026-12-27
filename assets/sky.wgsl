#import bevy_pbr::mesh_view_bindings::{view, globals}

@group(2) @binding(0) var<uniform> weather: vec4<f32>;
@group(2) @binding(1) var panorama: texture_2d<f32>;
@group(2) @binding(2) var<uniform> discharge: vec4<f32>;
@group(2) @binding(3) var<uniform> celestial: vec4<f32>;
@group(2) @binding(4) var<uniform> twilight_info: vec4<f32>;

// Manually filter RGBE radiance on devices lacking float32 texture filtering.
// Longitude wraps across the panorama seam. Latitude clamps at the poles.
fn radiance(uv: vec2<f32>) -> vec3<f32> {
    let dim = vec2<i32>(textureDimensions(panorama));
    var p = vec2(fract(uv.x), uv.y) * vec2<f32>(dim) - 0.5;
    p.y = clamp(p.y, 0.0, f32(dim.y - 1));
    let c = vec2<i32>(floor(p));
    let x0 = select(c.x, dim.x - 1, c.x < 0);
    let x1 = select(c.x + 1, 0, c.x + 1 >= dim.x);
    let y1 = min(c.y + 1, dim.y - 1);
    let f = fract(p);
    let ab = mix(textureLoad(panorama, vec2(x0, c.y), 0), textureLoad(panorama, vec2(x1, c.y), 0), f.x);
    let cd = mix(textureLoad(panorama, vec2(x0, y1), 0), textureLoad(panorama, vec2(x1, y1), 0), f.x);
    return mix(ab, cd, f.y).rgb;
}

fn cloud_panorama(d: vec3<f32>) -> vec3<f32> {
    let u = fract(atan2(d.z, d.x) * 0.15915494 + 0.19769 + globals.time * 0.00027);
    let v = 0.5 - atan2(2.0 * d.y, max(0.00001, length(d.xz))) * 0.31830989;
    var light = radiance(vec2(u, v));
    // Replace the photographed solar disc and corona with neighbouring sky.
    // The moving directional light supplies the sun throughout the day.
    let distance_to_disc = length(vec2(u - 0.5951, (v - 0.234) * 0.5));
    if distance_to_disc < 0.06 {
        let adjacent = radiance(vec2(u + 0.118, v));
        light = mix(adjacent, light, smoothstep(0.025, 0.06, distance_to_disc));
    }
    return min(light, vec3(3.0)) * vec3(1.65, 1.88, 2.13);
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
    let dawn = smoothstep(-0.25, 0.25, sun.x);
    let glow = max(0.0, dot(d, sun));
    let moon_glow = max(0.0, dot(d, moon));
    let cover = weather.x;
    let rain = smoothstep(0.20, 1.0, weather.y);
    let thunder = smoothstep(0.75, 1.0, weather.y);
    let snow = weather.z;
    let haze = smoothstep(0.22, 0.70, cover);

    let midnight = weather.w;
    let clear = 1.0 - haze;
    let sunward = smoothstep(0.02, 0.97, glow);
    // Vary the colour of the scattering with air mass and azimuth. Clouds
    // stay illuminated after the sun itself goes below the horizon.
    let embers = 1.0 - smoothstep(-0.15, 0.10, sun.y);
    let sunset = mix(vec3(2.56, 0.86, 0.38), vec3(2.42, 1.56, 0.99), dawn);
    let low_horizon = mix(sunset, vec3(1.82, 0.36, 0.12), embers);
    let night_horizon = mix(vec3(0.045, 0.077, 0.161), vec3(0.013, 0.024, 0.058), midnight);
    var horizon = mix(vec3(1.32, 2.02, 2.5), vec3(1.18, 1.55, 1.93), haze);
    horizon = mix(horizon, vec3(0.23, 0.34, 0.48), rain);
    horizon = mix(horizon, vec3(0.20, 0.30, 0.45), thunder);
    horizon = mix(horizon, vec3(1.44, 1.73, 2.01), snow);
    horizon = mix(horizon, low_horizon * (0.75 + 0.48 * sunward), twilight * (1.0 - rain * 0.72));
    horizon = mix(horizon, night_horizon, night);
    if d.y < 0.0 {
        return vec4(horizon, 1.0);
    }

    let photo = cloud_panorama(d);
    let luminance = dot(photo, vec3(0.2126, 0.7152, 0.0722));
    // Preserve the continuous radiance variations in the cloud banks while
    // relighting the air between them for dawn, dusk and night.
    let cloudiness = smoothstep(0.24, 0.65, photo.r / max(photo.b, 0.001));
    let height = smoothstep(0.0, 0.57, d.y);
    let day_air = mix(vec3(0.59, 1.07, 1.73), vec3(0.086, 0.29, 0.77), height);
    let high_air = mix(vec3(0.044, 0.10, 0.26), vec3(0.094, 0.28, 0.60), dawn);
    let low_air = mix(vec3(0.64, 0.51, 0.65), low_horizon, 0.24 + 0.76 * sunward);
    let twilight_air = mix(low_air, high_air, 1.0 - exp(-d.y * (3.4 + 1.4 * embers)));
    let warm = mix(vec3(1.85, 0.59, 0.20), vec3(1.73, 1.13, 0.64), dawn);
    let rim = warm * (0.24 + 0.76 * sunward) * (1.4 - height);
    let shadow = mix(vec3(0.19, 0.101, 0.155), vec3(0.25, 0.29, 0.42), dawn);
    let twilight_cloud = shadow + rim * luminance * 0.78;
    let dusk = mix(twilight_air, twilight_cloud, cloudiness * 0.84)
        * (1.0 - embers * (0.53 - 0.28 * sunward));
    var sky = mix(day_air, photo, 0.86);
    sky = mix(sky, dusk, twilight);
    let night_air = mix(night_horizon, vec3(0.004, 0.010, 0.034), height);
    let night_cloud = vec3(0.028, 0.041, 0.074) * luminance * (1.0 - 0.66 * midnight);
    sky = mix(sky, night_air + night_cloud, night);
    let overcast = mix(vec3(0.50, 0.63, 0.76), vec3(0.058, 0.083, 0.13), rain);
    sky = mix(sky, overcast * (0.58 + 0.42 * luminance) * (1.0 - 0.86 * night), haze);

    if night > 0.001 {
        let moonlight = clear * night * (1.0 - 0.69 * midnight);
        let moon_distance = length(d - moon);
        let disc = 1.0 - smoothstep(0.010, 0.012, moon_distance);
        let moon_halo = 0.080 * pow(moon_glow, 18.0) + 0.42 * pow(moon_glow, 260.0);
        sky += moonlight * vec3(0.74, 0.84, 1.05) * (moon_halo + 5.8 * disc);
        let latitude = dot(d, normalize(vec3(0.42, -0.35, 0.84))) * 4.2;
        let milky_way = exp(-latitude * latitude) * vec3(0.013, 0.018, 0.033);
        let stars = starfield(d) * (1.44 + 0.89 * midnight) + milky_way;
        sky += clear * night * smoothstep(0.05, 0.26, d.y) * stars * (1.0 - cloudiness * 0.89);
    }

    // Soft secondary banks moving independently of the radiance panorama.
    let uv = d.xz / sqrt(d.y * d.y + 0.027);
    let wind = globals.time * vec2(0.017, -0.007);
    let p = uv * 1.84 - wind + vec2(5.8, 2.6);
    let base = body(p);
    let cloud = base + edge(p - 0.18 * wind);
    let density = smoothstep(0.72 - 0.49 * cover, 0.94 - 0.49 * cover, cloud);
    let active_dir = mix(sun, moon, night);
    let towards_sun = body(p + active_dir.xz * 0.23);
    let facing = saturate(0.52 + 3.1 * (base - towards_sun) - 1.1 * (base - 0.5));
    let silver = pow(max(0.0, dot(d, active_dir)), 12.0) * (1.0 - density * 0.55);
    var vapour = mix(vec3(0.53, 0.83, 1.16), vec3(3.68, 3.58, 3.33), facing);
    vapour = mix(vapour, shadow + rim * (0.27 + 1.65 * facing), twilight);
    vapour += mix(vec3(0.81, 0.78, 0.72), warm, twilight) * silver;
    vapour = mix(vapour, night_air + vec3(0.06, 0.085, 0.137) * facing, night);
    let mist = mix(vec3(0.54, 0.61, 0.70), vec3(1.85, 2.04, 2.25), facing);
    let storm = mix(vec3(0.076, 0.104, 0.145), vec3(0.32, 0.39, 0.47), facing);
    vapour = mix(vapour, mix(mist, storm, rain) * (1.0 - 0.83 * night), haze);
    sky = mix(sky, vapour, density * (0.38 + 0.62 * haze));

    // Directional scattering remains visible between the mountain peaks.
    let sun_vis = clear * smoothstep(-0.038, 0.075, sun.y);
    let sun_distance = length(d - sun);
    let disc_radius = mix(0.0068, 0.013, twilight);
    let sun_disc = 1.0 - smoothstep(disc_radius - 0.0011, disc_radius + 0.0011, sun_distance);
    let sun_tint = mix(vec3(1.0, 0.90, 0.76), warm, twilight);
    let transmittance = (1.0 - 0.47 * density) * (1.0 - 0.49 * cloudiness);
    let halo = 0.84 * pow(glow, 10.0) + 1.37 * pow(glow, 94.0) + 3.3 * pow(glow, 1050.0);
    sky += sun_tint * sun_vis * transmittance * (halo + 21.0 * sun_disc);
    let afterglow = twilight * exp(-d.y * (3.9 + 3.4 * embers)) * pow(glow, 3.2);
    sky += mix(warm, vec3(2.1, 0.37, 0.072), embers) * afterglow * (1.0 - night) * clear;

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

    let elevation = 1.0 - exp(-d.y * mix(10.0, 4.0, haze));
    return vec4(mix(horizon, sky, elevation), 1.0);
}
