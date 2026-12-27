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
@group(2) @binding(4) var<uniform> solar: vec4<f32>;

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
    let sun = solar.xyz;
    let dawn = smoothstep(-0.25, 0.25, sun.x);
    let midnight = solar.w;
    let wind = vec2(-0.62, 0.3) * clock;
    let scale = length(fwidth(q));

    // Rotate the opposing fronts so individual wavelengths have no shared grid.
    // The slopes are filtered before shading to avoid sparkling at grazing angles.
    let turn = mat2x2<f32>(vec2(0.8, 0.6), vec2(-0.6, 0.8));
    let band = swell(q * vec2(0.28, 0.69) + wind);
    let cross_band = swell(turn * q * vec2(0.72, 1.53) - wind.yx * 1.48 + band.x * 0.46);
    let ripple = swell(q * vec2(2.2, 4.45) + wind * 2.08 + cross_band.x * 0.62);
    let chop = swell(turn * q * vec2(6.3, 11.3) + wind * 3.0 + ripple.x * 0.45);
    let swell_slope = 0.047 * band.yz * vec2(0.55, 1.0)
        + 0.032 * (transpose(turn) * (cross_band.yz * vec2(0.62, 1.0)));
    var slope = swell_slope * (1.0 - smoothstep(0.48, 2.15, scale))
        + 0.029 * ripple.yz * (1.0 - smoothstep(0.07, 0.53, scale))
        + (0.016 + rain * 0.044) * (transpose(turn) * chop.yz) * (1.0 - smoothstep(0.026, 0.17, scale));
    slope *= 1.0 + 0.65 * rain;

    let dist_eye = distance(p, eye);
    let near = (1.0 - smoothstep(7.0, 32.0, dist_eye))
        * (1.0 - smoothstep(0.01, 0.07, scale));
    if near > 0.001 {
        let cap = swell(q.yx * vec2(12.0, 23.0) + wind * 5.2 + chop.x);
        slope += near * 0.014 * cap.zy;
        if rain > 0.001 {
            let impact = rain_ring(q * 1.8, globals.time)
                + transpose(turn) * rain_ring(turn * q * 2.24, globals.time + 5.2);
            slope += near * rain * impact * 0.17;
        }
    }

    let normal = normalize(vec3(slope.x, 1.0, slope.y));
    let reflected = reflect(-to_eye, normal);
    let facing = saturate(dot(to_eye, normal));
    let sunward = saturate(dot(reflected, sun));
    let depth = (view.view_from_world * vec4(p, 1.0)).z;
    let shade = fetch_directional_shadow(0u, vec4(p, 1.0), vec3(0.0, 1.0, 0.0), depth);
    let day = 1.0 - night;
    let clear_sun = smoothstep(-0.018, 0.18, sun.y) * (1.0 - overcast) * shade;
    let light = (0.42 + 0.58 * shade) * (1.0 - 0.55 * rain - 0.19 * overcast);

    // Blue-green scattering from suspended minerals beneath the surface.
    let basin = swell(q * 0.023).x;
    var body = mix(vec3(0.009, 0.084, 0.139), vec3(0.014, 0.217, 0.222), basin);
    body *= mix(vec3(1.0), mix(vec3(1.29, 0.55, 0.68), vec3(0.85, 0.85, 1.07), dawn), twilight);
    body *= light * mix(mix(0.14, 0.053, midnight), 1.0, day);
    var foam = 0.0;
#ifdef DEPTH_PREPASS
    // Refract toward submerged masonry, shallows and hulls. The second depth
    // test rejects displaced taps landing on geometry in front of the water.
    let scene_ndc = prepass_depth(mesh.position, 0u);
    let water_ndc = mesh.position.z;
    if dist_eye < 140.0 && scene_ndc > 0.0 && scene_ndc < water_ndc {
        let column = max(-depth, 0.1) * (water_ndc / scene_ndc - 1.0);
        let edge_vis = 1.0 - smoothstep(50.0, 140.0, dist_eye);
        if column < 8.0 {
            let through = refract(-to_eye, normal, 0.75188);
            let sample_point = p + through * min(1.3, column * 0.65);
            let clip = view.clip_from_world * vec4(sample_point, 1.0);
            let uv = clip.xy / max(clip.w, 0.001) * vec2(0.5, -0.5) + 0.5;
            let pos = view.viewport.xy + clamp(uv * view.viewport.zw, vec2(0.5), view.viewport.zw - 0.5);
            let refracted_z = prepass_depth(vec4(pos, 0.0, 1.0), 0u);
            let valid = refracted_z > 0.0 && refracted_z < water_ndc
                && abs(refracted_z - scene_ndc) < max(0.001 * water_ndc, 0.65 * (water_ndc - scene_ndc))
                && all(uv > vec2(0.0)) && all(uv < vec2(1.0));
            let sample_uv = select((mesh.position.xy - view.viewport.xy) / view.viewport.zw, uv, valid);
            let below = textureSampleLevel(view_transmission_texture, view_transmission_sampler, sample_uv, 0.0).rgb;
            let transmittance = exp(-column * vec3(1.28, 0.60, 0.48)) * edge_vis;
            let caustic = exp(-38.0 * abs(ripple.x + 0.46 * chop.x - 0.66));
            body = mix(body, min(below, vec3(3.0)), transmittance * 0.83);
            body += vec3(0.015, 0.12, 0.096) * clear_sun * transmittance.g * (0.75 + near * caustic);
            let lapping = saturate(0.54 * ripple.x + 0.58 * chop.x + 0.23 * band.x);
            foam = 0.48 * smoothstep(0.47, 0.91, lapping) * edge_vis
                * exp(-column * (9.0 - 4.0 * rain));
        }
    }
#endif

    // The environment fills in beyond the edge of screen-space reflections.
    // Preserve residual light on the western horizon after the sun has set.
    let high = smoothstep(0.0, 0.62, reflected.y);
    let daylight = mix(vec3(1.32, 2.02, 2.50), vec3(0.17, 0.43, 0.88), sqrt(high));
    let ember = mix(vec3(1.82, 0.36, 0.12), vec3(3.2, 0.89, 0.23), smoothstep(-0.11, 0.15, sun.y));
    let pale = vec3(2.80, 1.60, 0.80);
    let horizon = mix(vec3(0.29, 0.31, 0.49), mix(ember, pale, dawn), pow(sunward, 3.2));
    let dusk = mix(horizon, mix(vec3(0.085, 0.11, 0.24), vec3(0.22, 0.36, 0.68), dawn), high);
    let night_horizon = mix(vec3(0.045, 0.077, 0.161), vec3(0.013, 0.024, 0.058), midnight);
    let moonlit = mix(night_horizon, vec3(0.004, 0.010, 0.034), high);
    let clear = mix(mix(daylight, dusk, twilight), moonlit, night);
    let cloud = mix(vec3(0.84, 1.02, 1.25), vec3(0.12, 0.18, 0.30), rain) * mix(0.08, 1.0, day);
    var mirror = mix(clear, cloud, overcast);
    let mountain = smoothstep(0.07, 0.24, reflected.y + 0.076 * swell(reflected.xz * 10.0).x);
    mirror *= mix(vec3(0.19, 0.27, 0.32), vec3(1.0), mountain);
#ifdef DEPTH_PREPASS
    // Project the reflected direction to infinity to pick up the current
    // HDR sky, cloud cover and alpenglow above the reflected silhouette.
    let sky_clip = view.clip_from_world * vec4(reflected, 0.0);
    let sky_uv = sky_clip.xy / max(0.001, sky_clip.w) * vec2(0.5, -0.5) + 0.5;
    if sky_clip.w > 0.0 && all(sky_uv > vec2(0.0)) && all(sky_uv < vec2(1.0)) {
        let sky_pos = view.viewport.xy + sky_uv * view.viewport.zw;
        if prepass_depth(vec4(sky_pos, 0.0, 1.0), 0u) == 0.0 {
            let sky = textureSampleLevel(view_transmission_texture, view_transmission_sampler, sky_uv, 0.0).rgb;
            let edge = min(sky_uv, 1.0 - sky_uv);
            mirror = mix(mirror, min(sky, vec3(4.0)), smoothstep(0.0, 0.09, min(edge.x, edge.y)));
        }
    }
    let reflection_range = mix(320.0, 145.0, rain);
    let detail = 1.0 - smoothstep(0.62 * reflection_range, reflection_range, dist_eye);
    if detail > 0.0 {
        let softened = normalize(vec3(slope.x * 0.58, 1.0, slope.y * 0.68));
        mirror = mix(mirror, trace_lake(p, reflect(-to_eye, softened), mirror), detail);
    }
#endif
    // Schlick approximation with R0 for the air / water interface.
    let fresnel = 0.0204 + 0.9796 * pow(1.0 - facing, 5.0);
    var color = mix(body, mirror * vec3(0.89, 0.96, 0.99), fresnel);
    let foam_tint = mix(vec3(0.76, 0.90, 1.0), glint_tint.rgb, twilight * 0.52);
    color = mix(color, foam_tint * light * mix(0.10, 1.0, day), foam);

    // Broaden subpixel glints while preserving their integrated brightness.
    let sky_light = saturate(dot(reflected, celestial.xyz));
    let roughness = smoothstep(0.014, 0.42, scale);
    let power = mix(2200.0, 160.0, roughness);
    let spark = pow(sunward, power) * (power / 2200.0);
    let path = dot(-to_eye.xz, vec2(-sun.z, sun.x));
    let height_error = to_eye.y - sun.y;
    let sheen = exp(-path * path * 166.0 - height_error * height_error * 17.0);
    let reflection = 0.36 * pow(sunward, 32.0) + 1.5 * pow(sunward, 175.0) + 20.0 * spark
        + twilight * sheen * sunward * (0.68 + 1.9 * ripple.x);
    let moon = night * (0.15 * pow(sky_light, 110.0) + 2.4 * pow(sky_light, power) * (power / 2200.0));
    color += glint_tint.rgb * (clear_sun * reflection + moon * shade * (1.0 - overcast));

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
