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
};

@group(2) @binding(0)
var<uniform> global: Global;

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
  var color = global.light_ambient * material.base_color;

  if (global.light1_enabled != 0) {
    color = color + phong(input.world_position, input.world_normal, global.light_position.xyz);
  }
  if (global.light2_enabled != 0) {
    color = color + phong(input.world_position, input.world_normal, global.light2_position.xyz);
  }

  color = pow(max(color, vec3<f32>(0.0)), vec3<f32>(1.0 / 2.2));
  return vec4<f32>(color, material.opacity);
}
