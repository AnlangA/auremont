#import bevy_pbr::{
    forward_io::VertexOutput,
    mesh_view_bindings::{view, globals, fog, view_transmission_texture, view_transmission_sampler},
    pbr_functions::apply_fog,
    shadows::fetch_directional_shadow,
}
#ifdef DEPTH_PREPASS
#import bevy_pbr::prepass_utils::prepass_depth
#endif

@group(2) @binding(0) var<uniform> weather: vec4<f32>;
@group(2) @binding(1) var<uniform> strike: vec4<f32>;
@group(2) @binding(2) var<uniform> celestial: vec4<f32>;
@group(2) @binding(3) var<uniform> glint_tint: vec4<f32>;

fn pool_hash(p: vec2<f32>) -> f32 {
    var v = fract(p.xyx * vec3(0.1031, 0.11369, 0.13787));
    v += dot(v, v.yzx + 19.19);
    return fract((v.x + v.y) * v.z);
}

// Return height and both analytic derivatives of a smooth wave packet.
fn swell(p: vec2<f32>) -> vec3<f32> {
    let cell = floor(p);
    let f = fract(p);
    let s = f * f * (3.0 - 2.0 * f);
    let ds = 6.0 * f * (1.0 - f);
    let a = pool_hash(cell);
    let b = pool_hash(cell + vec2(1.0, 0.0));
    let c = pool_hash(cell + vec2(0.0, 1.0));
    let d = pool_hash(cell + 1.0);
    let k = a - b - c + d;
    return vec3(
        a + (b - a) * s.x + (c - a) * s.y + k * s.x * s.y,
        ds.x * (b - a + k * s.y),
        ds.y * (c - a + k * s.x),
    );
}

// A short-lived ring from each drop. Keep the support inside its tile so
// adjoining samples do not need to search nine neighbouring cells.
fn rain_ring(p: vec2<f32>, t: f32) -> vec2<f32> {
    let id = floor(p);
    let phase = pool_hash(id);
    let age = fract(phase + t * (1.25 + phase * 0.91));
    let center = vec2(phase, pool_hash(id + 13.7)) * 0.26 + 0.37;
    let delta = fract(p) - center;
    let r = length(delta);
    let offset = r - 0.325 * age;
    let envelope = exp(-235.0 * offset * offset) * smoothstep(0.0, 0.09, age)
        * (1.0 - age) * (1.0 - smoothstep(0.32, 0.37, r));
    return delta / max(0.012, r) * sin(offset * 94.0) * envelope;
}

#ifdef DEPTH_PREPASS
// Reverse-Z, infinite far perspective. March in homogeneous clip coordinates.
// Close to the shoreline the first few steps are deliberately very short.
fn trace_lake(origin: vec3<f32>, ray: vec3<f32>, environment: vec3<f32>) -> vec3<f32> {
    let start = view.clip_from_world * vec4(origin, 1.0);
    let step = view.clip_from_world * vec4(ray, 0.0);
    var last = 0.0;
    var t = 0.32;
    // The next step lands past the 175 m reflection fade limit.
    for (var i = 0; i < 17; i++) {
        let clip = start + step * t;
        if clip.w <= 0.0 { break; }
        let uv = clip.xy / clip.w * vec2(0.5, -0.5) + 0.5;
        if any(uv < vec2(0.0)) || any(uv >= vec2(1.0)) { break; }
        let pos = view.viewport.xy + uv * view.viewport.zw;
        let depth = prepass_depth(vec4(pos, 0.0, 1.0), 0u);
        if depth * clip.w > clip.z {
            var low = last;
            var high = t;
            var hit_uv = uv;
            var gap = clip.w - clip.z / depth;
            for (var j = 0; j < 5; j++) {
                let mid = 0.5 * (low + high);
                let test = start + step * mid;
                let coord = test.xy / test.w * vec2(0.5, -0.5) + 0.5;
                let sample_pos = view.viewport.xy + coord * view.viewport.zw;
                let scene = prepass_depth(vec4(sample_pos, 0.0, 1.0), 0u);
                if scene * test.w > test.z {
                    gap = test.w - test.z / scene;
                    high = mid;
                    hit_uv = coord;
                } else {
                    low = mid;
                }
            }
            let edge = min(hit_uv, 1.0 - hit_uv);
            let visibility = smoothstep(0.0, 0.045, min(edge.x, edge.y))
                * (1.0 - smoothstep(0.35, 2.4 + 0.045 * t, gap))
                * (1.0 - smoothstep(78.0, 175.0, t));
            // Gather across a small filter footprint to calm fine masonry highlights.
            let offset = vec2(0.74, 0.21) / view.viewport.zw;
            let lit = textureSampleLevel(view_transmission_texture, view_transmission_sampler, hit_uv + offset, 0.0).rgb;
            let dark = textureSampleLevel(view_transmission_texture, view_transmission_sampler, hit_uv - offset, 0.0).rgb;
            let sample_color = (lit + dark) * 0.5;
            return mix(environment, min(sample_color, vec3(5.2)), visibility);
        }
        last = t;
        t = t * 1.355 + 0.28;
    }
    return environment;
}
#endif

@fragment
fn fragment(mesh: VertexOutput) -> @location(0) vec4<f32> {
    let p = mesh.world_position.xyz;
    let q = p.xz;
    let eye = view.world_position;
    let to_eye = normalize(eye - p);
    let overcast = smoothstep(0.22, 0.77, weather.x);
    let rain = smoothstep(0.28, 1.0, weather.y) * (1.0 - weather.z);
    let clock = weather.w;
    let night = celestial.w;
    let twilight = glint_tint.w;
    let wind = vec2(-0.62, 0.3) * clock;
    let scale = length(fwidth(q));

    let band = swell(q * vec2(0.31, 0.73) + wind);
    let cross_band = swell(q.yx * vec2(1.46, 0.63) + wind.yx * 1.75 + band.x * 0.56);
    let ripple = swell(q * vec2(2.0, 4.15) + wind * 2.2 + cross_band.x * 0.57);
    let chop = swell(q * vec2(6.3, 10.7) + wind * 3.0 + ripple.x * 0.4);
    var slope = 0.042 * band.yz * vec2(0.59, 1.0)
        + 0.032 * cross_band.zy * vec2(0.67, 1.0)
        + 0.032 * ripple.yz * (1.0 - smoothstep(0.12, 0.88, scale))
        + (0.024 + rain * 0.045) * chop.yz * (1.0 - smoothstep(0.05, 0.27, scale));
    slope *= (1.0 + 0.65 * rain);

    // Capillary waves and seabed caustics within visual detail range.
    let dist_eye = distance(p, eye);
    let near = (1.0 - smoothstep(6.0, 28.0, dist_eye))
        * (1.0 - smoothstep(0.007, 0.065, scale));
    var caustic = 0.0;
    if near > 0.001 {
        let axes = mat2x2<f32>(vec2(0.80, 0.60), vec2(-0.60, 0.80));
        let cap = swell((axes * q) * vec2(11.0, 21.0) + wind * 5.2 + chop.x);
        slope += near * 0.013 * (transpose(axes) * cap.yz);
        if rain > 0.001 {
            let impact = rain_ring(q * 1.8, globals.time)
                + transpose(axes) * rain_ring(axes * q * 2.24, globals.time + 5.2);
            slope += near * rain * impact * 0.17;
        }
        let through = refract(-to_eye, normalize(vec3(slope.x, 1.0, slope.y)), 0.7519);
        let at_bed = q - 1.3 * through.xz / min(through.y, -0.1);
        let u = swell(at_bed * 1.65 + wind * 0.61 + band.x);
        let v = swell((axes * at_bed) * 2.13 - wind * 0.84 + u.x * 0.53);
        let crest = abs(vec2(u.x, v.x) - vec2(0.45, 0.53));
        let lace = 1.0 - smoothstep(vec2(0.0), vec2(0.087), crest);
        caustic = near * (0.41 * (lace.x + lace.y) + lace.x * lace.y);
    }

    let normal = normalize(vec3(slope.x, 1.0, slope.y));
    let reflected = reflect(-to_eye, normal);
    let sun = normalize(celestial.xyz);
    let facing = saturate(dot(to_eye, normal));
    let glancing = pow(1.0 - facing, 4.0);
    let glint = max(dot(reflected, sun), 0.0);
    let depth = (view.view_from_world * vec4(p, 1.0)).z;
    let shade = fetch_directional_shadow(0u, vec4(p, 1.0), vec3(0.0, 1.0, 0.0), depth);

    let striation = swell(q * 0.033).x;
    var bed = mix(vec3(0.012, 0.104, 0.135), vec3(0.019, 0.272, 0.265), striation);

    // Depth-based translucent alpine shallows & gentle shoreline foam lace.
    var shore_foam = 0.0;
    var shallow_tint = vec3(0.0);
#ifdef DEPTH_PREPASS
    let scene_ndc = prepass_depth(mesh.position, 0u);
    let water_ndc = mesh.position.z;
    if dist_eye < 140.0 && scene_ndc > 0.0 && scene_ndc < water_ndc {
        let view_dist = max(-depth, 0.1);
        let water_column = view_dist * (water_ndc / scene_ndc - 1.0);
        let shallow = exp(-water_column * 0.72) * (1.0 - smoothstep(28.0, 140.0, dist_eye));
        shallow_tint = vec3(0.025, 0.17, 0.15) * shallow * (0.45 + 0.55 * shade);
        let edge_wave = swell(q * 2.4 + wind * 1.15).x;
        let foam_band = (1.0 - smoothstep(0.02, 0.34 + 0.14 * edge_wave, water_column))
            * smoothstep(0.28, 0.72, edge_wave + 0.28 * ripple.x);
        shore_foam = foam_band * (1.0 - smoothstep(18.0, 110.0, dist_eye));
    }
#endif

    bed += shallow_tint;
    let day_light = mix(1.0, 0.22, night);
    let body = vec3(0.98, 0.9, 0.96) * bed * (0.42 + 0.58 * shade)
        * (1.0 - 0.68 * rain) * (1.0 - 0.2 * overcast) * day_light;

    var clear = mix(vec3(0.75, 1.41, 1.68), vec3(0.062, 0.36, 0.72), saturate(reflected.y * 1.45));
    let dusk_mirror = mix(vec3(1.25, 0.64, 0.42), vec3(0.14, 0.16, 0.32), saturate(reflected.y * 1.6));
    clear = mix(clear, dusk_mirror, twilight * 0.82);
    let night_mirror = mix(vec3(0.045, 0.08, 0.15), vec3(0.012, 0.025, 0.06), saturate(reflected.y * 1.5));
    clear = mix(clear, night_mirror, night);

    let cloudy = mix(vec3(0.92, 1.12, 1.29), vec3(0.13, 0.20, 0.32), rain) * mix(1.0, 0.16, night);
    var mirror = mix(clear, cloudy, overcast);
    let mountain = smoothstep(0.055, 0.27, reflected.y + swell(reflected.xz * 11.0).x * 0.092);
    mirror *= mix(vec3(0.26, 0.38, 0.41), vec3(1.0), mountain);
#ifdef DEPTH_PREPASS
    // Keep accurate hull and shoreline reflections close to the viewer. Distant
    // water smoothly switches to the sky reflection without a per-pixel ray march.
    let reflection_range = mix(320.0, 145.0, rain);
    let detail = 1.0 - smoothstep(0.62 * reflection_range, reflection_range, dist_eye);
    if detail > 0.0 {
        let softened = normalize(vec3(slope.x * 0.45, 1.0, slope.y * 0.56));
        let hit = trace_lake(p, reflect(-to_eye, softened), mirror);
        mirror = mix(mirror, hit, detail);
    }
#endif
    let fresnel = 0.085 + glancing * 0.65 + (1.0 - facing) * 0.102;
    var color = mix(body, mirror * vec3(0.74, 0.91, 0.99), fresnel);

    // Sunlit shallow caustics + delicate lapping shoreline foam.
    color += vec3(0.045, 0.17, 0.145) * caustic * shade * (1.0 - overcast) * facing * facing * day_light;
    let foam_col = mix(
        mix(vec3(0.78, 0.92, 0.96), vec3(0.95, 0.72, 0.54), twilight * 0.7),
        vec3(0.18, 0.26, 0.38),
        night,
    ) * (0.45 + 0.55 * shade);
    color = mix(color, foam_col, shore_foam * 0.56);

    // Broaden sub-pixel sun glints while preserving their integrated brightness.
    let spec_scale = mix(1.0, 0.42, night);
    let sharpness = mix(1700.0, 160.0, smoothstep(0.04, 0.4, scale));
    color += (1.0 - overcast) * shade * glint_tint.rgb * spec_scale * (
        0.21 * pow(glint, 18.0) + 1.15 * pow(glint, 165.0)
        + 22.0 * (sharpness / 1700.0) * pow(glint, sharpness)
    );

    // Lightning column reflection on disturbed water.
    if strike.w > 0.0 {
        let delta = strike.xz - q;
        let range = max(0.01, length(delta));
        let ray_length = max(0.001, length(reflected.xz));
        let alignment = saturate(dot(reflected.xz / ray_length, delta / range));
        let elevation = reflected.y * range / ray_length;
        let channel = smoothstep(-4.0, 14.0, elevation) * (1.0 - smoothstep(190.0, 300.0, elevation));
        let streak = (2.15 * pow(alignment, 1024.0) + 0.48 * pow(alignment, 64.0)) * channel;
        let pulse = strike.w * (0.07 + streak) / (1.0 + 0.000009 * range * range);
        color += vec3(0.57, 0.76, 1.22) * pulse;
    }
    return apply_fog(fog, vec4(color, 1.0), p, eye);
}
