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
  light_ambient: vec3<f32>,
  light1_enabled: i32,
  light_diffuse: vec3<f32>,
  light_position: vec4<f32>,
  light_specular: vec3<f32>,
  light2_enabled: i32,
  light2_position: vec4<f32>,
  shadow_matrix: mat4x4<f32>,
  shadow_enabled: i32,
  pcf_kernel: i32,
  shadow_bias: f32,
  environment_enabled: i32,
  environment_factor: f32,
};

@group(2) @binding(0)
var<uniform> global: Global;

@group(3) @binding(0)
var shadow_map: texture_depth_2d;

@group(3) @binding(1)
var shadow_sampler: sampler_comparison;

@group(3) @binding(2)
var environment_map: texture_cube<f32>;

@group(3) @binding(3)
var environment_sampler: sampler;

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

fn shadow_factor(world_position: vec3<f32>) -> f32 {
  if (global.shadow_enabled == 0) {
    return 1.0;
  }

  let shadow_position = global.shadow_matrix * vec4<f32>(world_position, 1.0);
  let ndc = shadow_position.xyz / shadow_position.w;
  let uv = ndc.xy * vec2<f32>(0.5, -0.5) + vec2<f32>(0.5, 0.5);
  let depth = ndc.z - global.shadow_bias;

  if (ndc.z < 0.0 || ndc.z > 1.0 ||
      uv.x < 0.0 || uv.x > 1.0 ||
      uv.y < 0.0 || uv.y > 1.0) {
    return 1.0;
  }

  let texel = 1.0 / vec2<f32>(textureDimensions(shadow_map));
  if (global.pcf_kernel <= 1) {
    return textureSampleCompare(shadow_map, shadow_sampler, uv, depth);
  }

  var sum = 0.0;
  var count = 0.0;
  if (global.pcf_kernel >= 5) {
    for (var y = -2; y <= 2; y = y + 1) {
      for (var x = -2; x <= 2; x = x + 1) {
        let offset = vec2<f32>(f32(x), f32(y)) * texel;
        sum = sum + textureSampleCompare(shadow_map, shadow_sampler, uv + offset, depth);
        count = count + 1.0;
      }
    }
  } else {
    for (var y = -1; y <= 1; y = y + 1) {
      for (var x = -1; x <= 1; x = x + 1) {
        let offset = vec2<f32>(f32(x), f32(y)) * texel;
        sum = sum + textureSampleCompare(shadow_map, shadow_sampler, uv + offset, depth);
        count = count + 1.0;
      }
    }
  }
  return sum / count;
}

fn phong(
  world_position: vec3<f32>,
  world_normal: vec3<f32>,
  light_position: vec3<f32>,
) -> vec3<f32> {
  let normal = normalize(world_normal);
  let to_light = light_position - world_position;
  let distance = length(to_light);
  let light_direction = normalize(to_light);
  let view_direction = normalize(global.camera_position.xyz - world_position);
  let half_vector = normalize(light_direction + view_direction);
  let attenuation = 1.0 / (1.0 + 0.08 * distance + 0.012 * distance * distance);
  let diffuse = max(dot(normal, light_direction), 0.0);
  let specular = pow(max(dot(normal, half_vector), 0.0), material.shininess);
  return attenuation * (
    global.light_diffuse * material.base_color * diffuse +
    global.light_specular * material.specular_color * specular
  );
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  var lit = global.light_ambient * material.base_color;
  let shadow = shadow_factor(input.world_position);

  if (global.light1_enabled != 0) {
    lit = lit + shadow * phong(input.world_position, input.world_normal, global.light_position.xyz);
  }
  if (global.light2_enabled != 0) {
    lit = lit + 0.35 * phong(input.world_position, input.world_normal, global.light2_position.xyz);
  }

  var final_color = lit;
  if (global.environment_enabled != 0) {
    let view_direction = normalize(global.camera_position.xyz - input.world_position);
    let normal = normalize(input.world_normal);
    let reflected_direction = reflect(-view_direction, normal);
    let environment_color = textureSample(
      environment_map,
      environment_sampler,
      reflected_direction,
    ).rgb;
    final_color = mix(lit, environment_color, global.environment_factor);
  }

  final_color = pow(max(final_color, vec3<f32>(0.0)), vec3<f32>(1.0 / 2.2));
  return vec4<f32>(final_color, material.opacity);
}
