struct Matrix {
  vertex: mat4x4<f32>,
};

@group(0) @binding(0)
var<storage, read> matrices: array<Matrix>;

struct Global {
  projection: mat4x4<f32>,
};

@group(1) @binding(0)
var<uniform> global: Global;

@vertex
fn vs_main(
  @location(0) coord: vec3<f32>,
  @builtin(instance_index) instance_index: u32,
) -> @builtin(position) vec4<f32> {
  let world_position = matrices[instance_index].vertex * vec4<f32>(coord, 1.0);
  return global.projection * world_position;
}
