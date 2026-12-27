#import bevy_pbr::{
    forward_io::{VertexOutput, FragmentOutput},
    mesh_functions::get_world_from_local,
    pbr_fragment::pbr_input_from_standard_material,
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
}

@group(2) @binding(100) var<uniform> evening: vec4<f32>;

// Each leaded light uses a distinct vertex colour. The iron backing, stone
// mullions, gilt and oak belong to the same mesh but should remain opaque.
fn glass_transmission(c: vec3<f32>) -> f32 {
    let blue = c.b > c.r * 1.32 && c.g > c.r && c.r < 0.09;
    let amber = c.r > 0.27 && c.g > c.r * 0.49 && c.g < c.r * 0.71
             && c.b > c.r * 0.23 && c.b < c.r * 0.43;
    let flame = c.r > 0.96 && c.g > 0.4 && c.b < 0.1;
    if amber || flame { return 0.50 + c.r * 0.58; }
    if blue { return 0.42 + min(c.g * 2.7, 0.48); }
    return 0.0;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) front: bool) -> FragmentOutput {
    var surface = pbr_input_from_standard_material(in, front);
    let transmit = glass_transmission(surface.material.base_color.rgb);
    if evening.x > 0.0 && transmit > 0.0 {
        // The hinge location is stable across opening, batching and camera
        // movement. It gives each room a repeatable light schedule and tint.
        let hinge = get_world_from_local(in.instance_index)[3].xyz;
        let seed = dot(floor(hinge * 4.0), vec3(0.1031, 0.11369, 0.13787));
        let room = fract(seed);
        let warm = fract(seed * 1.763);
        let on = smoothstep(0.03 + room * 0.65, 0.31 + room * 0.65, evening.x);
        let occupied = 1.0 - smoothstep(evening.y - 0.08, evening.y + 0.08, room);
        let lamp = mix(vec3(1.0, 0.29, 0.065), vec3(1.0, 0.57, 0.21), warm);
        let height = in.world_position.y - hinge.y;
        let falloff = 1.0 / (1.0 + 0.38 * pow(abs(height - 0.71), 2.0));
        let power = transmit * on * occupied * (1.35 + 2.2 * warm) * (0.38 + 0.62 * falloff);
        surface.material.emissive = vec4(lamp * power, 0.0);
    }

    var out: FragmentOutput;
    out.color = main_pass_post_lighting_processing(surface, apply_pbr_lighting(surface));
    return out;
}
