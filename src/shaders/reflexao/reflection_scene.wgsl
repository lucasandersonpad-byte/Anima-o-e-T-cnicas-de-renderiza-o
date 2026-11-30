struct Matrix {
  vertex: mat4x4<f32>,
};

@group(0) @binding(0)
var<storage, read> matrices: array<Matrix>;

struct Global {
  projection: mat4x4<f32>,
  clip_plane: vec4<f32>,
};

@group(1) @binding(0)
var<uniform> global: Global;

struct VertexOutput {
  @builtin(position) position: vec4<f32>,
  @location(0) world_position: vec3<f32>,
};

@vertex
fn vs_main(
  @location(0) coord: vec3<f32>,
  @location(1) normal: vec3<f32>,
  @builtin(instance_index) instance_index: u32,
) -> VertexOutput {
  let world_position = matrices[instance_index].vertex * vec4<f32>(coord, 1.0);
  var output: VertexOutput;
  output.world_position = world_position.xyz;
  output.position = global.projection * world_position;
  return output;
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let plane_distance = dot(input.world_position, global.clip_plane.xyz) + global.clip_plane.w;
  if (plane_distance < 0.0) {
    discard;
  }
  return vec4<f32>(0.72, 0.72, 0.68, 1.0);
}
