from __future__ import annotations

from pathlib import Path
from typing import Any

import wgpu

import graphics_math as gm
from camera3d import Camera3D
from pipeline import Pipeline
from sampler import Sampler
from scene import Scene
from shader import Shader
from texdepth import TexDepth
from textureset import TextureSet


class ShadowMappingPCF:
  """Directional-depth shadow pass plus a PCF Phong pass.

  The point-like main light is represented by an orthographic light
  camera. This choice keeps the implementation simple and makes its
  shadow frustum cover the complete table scene.
  """

  SHADOW_SIZE = 2048

  def __init__(self, device: wgpu.GPUDevice, cena: Any, target_format: str) -> None:
    self.device = device
    self.cena = cena
    repo_root = Path(__file__).resolve().parents[2]
    shaders = repo_root / "src" / "shaders" / "sombras"

    self.enabled = True
    self.pcf_kernel = 3
    self.shadow_bias = 0.0015

    self.depth_shader = Shader(device, str(shaders / "shadow_depth.wgsl"), space="world")
    self.depth_shader.set_vertex_buffers([
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "coord"}]},
    ])
    self.depth_pipeline = Pipeline(
      self.depth_shader,
      target_format=None,
      primitive={"cull_mode": "back", "front_face": "ccw"},
      depth_stencil={
        "format": "depth32float",
        "depth_write_enabled": True,
        "depth_compare": wgpu.CompareFunction.less,
        "depth_bias": -2,
        "depth_bias_slope_scale": -2.0,
      },
    )
    self.depth_scene = cena._build_scene(self.depth_pipeline)

    self.shadow_map = TexDepth(
      device,
      "shadow_map",
      self.SHADOW_SIZE,
      self.SHADOW_SIZE,
    )
    self.shadow_sampler = Sampler(
      device,
      "shadow_sampler",
      address_mode_u="clamp-to-edge",
      address_mode_v="clamp-to-edge",
      mag_filter="linear",
      min_filter="linear",
      mipmap_filter="linear",
      compare="less-equal",
    )
    self.shadow_textures = TextureSet([self.shadow_map, self.shadow_sampler])

    self.main_shader = Shader(
      device,
      str(shaders / "lit_shadow.wgsl"),
      light=cena.lights,
      space="world",
    )
    self.main_shader.set_vertex_buffers([
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "coord"}]},
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "normal"}]},
    ])

    for material in (
      cena.floor_material,
      cena.wood_material,
      cena.large_cube_material,
      cena.small_cube_material,
      cena.sphere_material,
    ):
      self.main_shader.add_material(material)
    self.main_shader.add_texture_set(self.shadow_textures)

    self.pipeline_msaa_off = Pipeline(
      self.main_shader,
      target_format,
      primitive={"cull_mode": "back"},
      multisample={"count": 1, "mask": 0xFFFFFFFF, "alpha_to_coverage_enabled": False},
    )
    self.pipeline_msaa_on = Pipeline(
      self.main_shader,
      target_format,
      primitive={"cull_mode": "back"},
      multisample={"count": 4, "mask": 0xFFFFFFFF, "alpha_to_coverage_enabled": False},
    )

    self.shadow_scene_msaa_off = self._build_shadow_scene(self.pipeline_msaa_off)
    self.shadow_scene_msaa_on = self._build_shadow_scene(self.pipeline_msaa_on)

    self.light_camera = Camera3D(4.5, 7.0, 4.5)
    self.light_camera.set_center(0.0, 2.2, 0.0)
    self.light_camera.set_ortho(True)
    self.light_camera.set_z_planes(0.1, 100.0)
    self.light_camera.fovy = 90
    self.light_camera.set_angle(90)

  def _build_shadow_scene(self, pipeline: Pipeline) -> Scene:
    scene = self.cena._build_scene(pipeline)
    scene.root.apps.insert(0, self.shadow_textures)
    return scene

  def get_scene(self, msaa_enabled: bool) -> Scene:
    return self.shadow_scene_msaa_on if msaa_enabled else self.shadow_scene_msaa_off

  def set_enabled(self, enabled: bool) -> None:
    self.enabled = enabled

  def toggle_enabled(self) -> bool:
    self.enabled = not self.enabled
    return self.enabled

  def set_pcf_kernel(self, kernel: int) -> None:
    if kernel not in (1, 3, 5):
      raise ValueError("PCF kernel must be 1, 3 or 5")
    self.pcf_kernel = kernel

  def _update_light_camera(self) -> None:
    position = self.cena.lights.position1
    self.light_camera.set_eye(position[0], position[1], position[2])
    self.light_camera.set_center(0.0, 2.2, 0.0)

  def render_depth(self) -> None:
    if not self.enabled:
      return

    self._update_light_camera()
    size = (self.SHADOW_SIZE, self.SHADOW_SIZE)
    encoder = self.device.create_command_encoder()
    render_pass = encoder.begin_render_pass(
      color_attachments=[],
      depth_stencil_attachment={
        "view": self.shadow_map.view,
        "depth_clear_value": 1.0,
        "depth_load_op": "clear",
        "depth_store_op": "store",
      },
    )
    from state import State
    st = State(self.light_camera, self.device, render_pass, size)
    self.depth_scene.render(st)
    for shd in st.get_matrix_shaders():
      shd.flush_matrices()
    render_pass.end()
    self.device.queue.submit([encoder.finish()])

  def update_main_shader(self) -> None:
    self._update_light_camera()
    view = self.light_camera.get_view_matrix()
    proj = self.light_camera.get_proj_matrix(
      (self.SHADOW_SIZE, self.SHADOW_SIZE)
    )
    light_matrix = proj @ view
    self.main_shader.set_value("shadow_matrix", light_matrix)
    self.main_shader.set_value("shadow_enabled", 1 if self.enabled else 0)
    self.main_shader.set_value("pcf_kernel", self.pcf_kernel)
    self.main_shader.set_value("shadow_bias", self.shadow_bias)
