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
  clip_plane: vec4<f32>,
  camera_position: vec4<f32>,
  light_position: vec4<f32>,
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

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let plane_distance = dot(input.world_position, global.clip_plane.xyz) + global.clip_plane.w;
  if (plane_distance < 0.0) {
    discard;
  }
  let normal = normalize(input.world_normal);
  let light_direction = normalize(global.light_position.xyz - input.world_position);
  let view_direction = normalize(global.camera_position.xyz - input.world_position);
  let half_vector = normalize(light_direction + view_direction);
  let diffuse = max(dot(normal, light_direction), 0.0);
  let specular = pow(max(dot(normal, half_vector), 0.0), material.shininess);
  let color = material.base_color * (0.25 + 0.75 * diffuse) +
              material.specular_color * specular;
  return vec4<f32>(color, material.opacity);
}
