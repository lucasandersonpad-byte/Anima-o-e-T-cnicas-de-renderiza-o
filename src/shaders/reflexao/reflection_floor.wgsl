struct Matrix {
  vertex: mat4x4<f32>,
  normal: mat4x4<f32>,
};

@group(0) @binding(0)
var<storage, read> matrix: array<Matrix>;

struct Material {
  base_color: vec3<f32>,
  opacity: f32,
  specular_color: vec3<f32>,
  shininess: f32,
};

@group(1) @binding(0)
var<uniform> material: Material;

struct Global {
  projection: mat4x4<f32>,
  camera_position: vec4<f32>,
  light_position: vec4<f32>,
  reflection_factor: f32,
  blur_radius: i32,
  reflection_width: f32,
  reflection_height: f32,
  viewport_width: f32,
  viewport_height: f32,
};

@group(2) @binding(0)
var<uniform> global: Global;

@group(3) @binding(0)
var reflection_map: texture_2d<f32>;

@group(3) @binding(1)
var reflection_sampler: sampler;

struct VertexOutput {
  @builtin(position) position: vec4<f32>,
  @location(0) world_position: vec3<f32>,
  @location(1) world_normal: vec3<f32>,
};

@vertex
fn vs_main(
  @location(0) coord: vec3<f32>,
  @location(1) normal: vec3<f32>,
  @builtin(instance_index) instance_index: u32,
) -> VertexOutput {
  let transforms = matrix[instance_index];
  let world_position = transforms.vertex * vec4<f32>(coord, 1.0);
  var output: VertexOutput;
  output.world_position = world_position.xyz;
  output.world_normal = normalize((transforms.normal * vec4<f32>(normal, 0.0)).xyz);
  output.position = global.projection * world_position;
  return output;
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let normal = normalize(input.world_normal);
  let to_light = global.light_position.xyz - input.world_position;
  let light_direction = normalize(to_light);
  let view_direction = normalize(global.camera_position.xyz - input.world_position);
  let diffuse = max(dot(normal, light_direction), 0.0);
  let half_vector = normalize(light_direction + view_direction);
  let specular = pow(max(dot(normal, half_vector), 0.0), material.shininess);
  let floor_lit = material.base_color * (0.28 + 0.72 * diffuse) +
                  material.specular_color * specular;

  let screen_uv = input.position.xy / vec2<f32>(global.viewport_width, global.viewport_height);
  var reflected = textureSample(reflection_map, reflection_sampler, screen_uv).rgb;

  if (global.blur_radius > 0) {
    var sum = vec3<f32>(0.0);
    var count = 0.0;
    let texel = 1.0 / vec2<f32>(global.reflection_width, global.reflection_height);
    for (var y = -2; y <= 2; y = y + 1) {
      for (var x = -2; x <= 2; x = x + 1) {
        let offset = vec2<f32>(f32(x), f32(y)) * texel *
                     f32(global.blur_radius);
        sum = sum + textureSample(reflection_map, reflection_sampler, screen_uv + offset).rgb;
        count = count + 1.0;
      }
    }
    reflected = sum / count;
  }

  let final_color = mix(floor_lit, reflected, global.reflection_factor);
  return vec4<f32>(final_color, material.opacity);
}
