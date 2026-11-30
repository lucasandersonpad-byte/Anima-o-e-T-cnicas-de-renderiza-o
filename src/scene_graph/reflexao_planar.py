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
from textureset import TextureSet


class ReflexaoPlanar:
  """Planar reflection into a color texture, followed by a box blur in the floor shader."""

  PLANE_HEIGHT = 0.1
  REFLECTION_WIDTH = 512
  REFLECTION_HEIGHT = 384

  def __init__(self, device: wgpu.GPUDevice, cena: Any, target_format: str) -> None:
    self.device = device
    self.cena = cena
    self.enabled = False
    self.blur_radius = 1
    self.reflection_factor = 0.40

    repo_root = Path(__file__).resolve().parents[2]
    shaders = repo_root / "src" / "shaders" / "reflexao"

    self.reflection_texture = device.create_texture(
      size=(self.REFLECTION_WIDTH, self.REFLECTION_HEIGHT, 1),
      format=target_format,
      usage=wgpu.TextureUsage.RENDER_ATTACHMENT | wgpu.TextureUsage.TEXTURE_BINDING,
      sample_count=1,
    )
    self.reflection_view = self.reflection_texture.create_view()
    self.reflection_depth = device.create_texture(
      size=(self.REFLECTION_WIDTH, self.REFLECTION_HEIGHT, 1),
      format="depth24plus",
      usage=wgpu.TextureUsage.RENDER_ATTACHMENT,
      sample_count=1,
    )
    self.reflection_depth_view = self.reflection_depth.create_view()

    self.reflection_sampler = Sampler(
      device,
      "reflection_sampler",
      address_mode_u="clamp-to-edge",
      address_mode_v="clamp-to-edge",
      mag_filter="linear",
      min_filter="linear",
      mipmap_filter="linear",
    )
    self.reflection_textures = TextureSet([
      _TextureView("reflection_map", self.reflection_view),
      self.reflection_sampler,
    ])

    self.reflection_shader = Shader(
      device,
      str(shaders / "reflection_scene.wgsl"),
      space="world",
    )
    self.reflection_shader.set_vertex_buffers([
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "coord"}]},
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "normal"}]},
    ])
    for material in (
      cena.wood_material,
      cena.large_cube_material,
      cena.small_cube_material,
      cena.sphere_material,
    ):
      self.reflection_shader.add_material(material)
    self.reflection_pipeline = Pipeline(
      self.reflection_shader,
      target_format,
      primitive={"cull_mode": "none"},
      depth_stencil={"depth_compare": wgpu.CompareFunction.less},
    )
    self.reflection_shader.set_value(
      "clip_plane",
      gm.vec4(0.0, 1.0, 0.0, -self.PLANE_HEIGHT),
    )
    self.reflection_scene = cena.build_table_scene(self.reflection_pipeline)

    self.floor_shader = Shader(
      device,
      str(shaders / "reflection_floor.wgsl"),
      space="world",
    )
    self.floor_shader.set_vertex_buffers([
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "coord"}]},
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "normal"}]},
    ])
    self.floor_shader.add_material(cena.floor_material)
    self.floor_shader.add_texture_set(self.reflection_textures)

    self.floor_pipeline_msaa_off = Pipeline(
      self.floor_shader,
      target_format,
      primitive={"cull_mode": "back"},
      multisample={"count": 1, "mask": 0xFFFFFFFF, "alpha_to_coverage_enabled": False},
    )
    self.floor_pipeline_msaa_on = Pipeline(
      self.floor_shader,
      target_format,
      primitive={"cull_mode": "back"},
      multisample={"count": 4, "mask": 0xFFFFFFFF, "alpha_to_coverage_enabled": False},
    )

    self.mirror_camera = Camera3D(7.5, 6.5, 8.5)
    self.mirror_camera.set_center(0.0, 2.2, 0.0)
    self.mirror_camera.set_up_dir(0.0, -1.0, 0.0)

  def toggle(self) -> bool:
    self.enabled = not self.enabled
    return self.enabled

  def set_enabled(self, enabled: bool) -> None:
    self.enabled = enabled

  def increase_blur(self) -> None:
    self.blur_radius = min(4, self.blur_radius + 1)

  def decrease_blur(self) -> None:
    self.blur_radius = max(0, self.blur_radius - 1)

  def increase_factor(self) -> None:
    self.reflection_factor = min(0.8, self.reflection_factor + 0.05)

  def decrease_factor(self) -> None:
    self.reflection_factor = max(0.0, self.reflection_factor - 0.05)

  def _update_mirror_camera(self) -> None:
    real_eye = self.cena.camera.get_eye()
    real_center = self.cena.camera.get_center()
    mirrored_eye_y = 2.0 * self.PLANE_HEIGHT - real_eye[1]
    mirrored_center_y = 2.0 * self.PLANE_HEIGHT - real_center[1]
    self.mirror_camera.set_eye(real_eye[0], mirrored_eye_y, real_eye[2])
    self.mirror_camera.set_center(real_center[0], mirrored_center_y, real_center[2])
    self.mirror_camera.fovy = self.cena.camera.get_angle()

  def render_reflection(self) -> None:
    if not self.enabled:
      return
    self._update_mirror_camera()
    self.reflection_shader.set_value(
      "light_position",
      self.cena.lights.position1,
    )

    encoder = self.device.create_command_encoder()
    render_pass = encoder.begin_render_pass(
      color_attachments=[{
        "view": self.reflection_view,
        "clear_value": (0.55, 0.65, 0.75, 1.0),
        "load_op": "clear",
        "store_op": "store",
      }],
      depth_stencil_attachment={
        "view": self.reflection_depth_view,
        "depth_clear_value": 1.0,
        "depth_load_op": "clear",
        "depth_store_op": "store",
      },
    )
    from state import State
    size = (self.REFLECTION_WIDTH, self.REFLECTION_HEIGHT)
    st = State(self.mirror_camera, self.device, render_pass, size)
    self.reflection_scene.render(st)
    for shd in st.get_matrix_shaders():
      shd.flush_matrices()
    render_pass.end()
    self.device.queue.submit([encoder.finish()])

  def apply_to_scene(self, scene: Scene, msaa_enabled: bool) -> Scene:
    floor = scene.root.nodes[0]
    if not self.enabled:
      floor.pipeline = None
      floor.apps = [self.cena.floor_material]
      return scene
    floor.pipeline = self.floor_pipeline_msaa_on if msaa_enabled else self.floor_pipeline_msaa_off
    floor.apps = [self.cena.floor_material, self.reflection_textures]
    return scene

  def update_floor_shader(self, canvas_size: tuple[int, int] = (800, 600)) -> None:
    self.floor_shader.set_value(
      "camera_position",
      gm.vec4(
        self.cena.camera.get_eye()[0],
        self.cena.camera.get_eye()[1],
        self.cena.camera.get_eye()[2],
        1.0,
      ),
    )
    position = self.cena.lights.position1
    self.floor_shader.set_value("light_position", position)
    self.floor_shader.set_value(
      "light1_enabled",
      1 if self.cena.lights.enabled1 else 0,
    )
    self.floor_shader.set_value(
      "light2_enabled",
      1 if self.cena.lights.enabled2 else 0,
    )
    self.floor_shader.set_value("light2_position", self.cena.lights.position2)
    self.floor_shader.set_value("reflection_factor", self.reflection_factor)
    self.floor_shader.set_value("blur_radius", self.blur_radius)
    self.floor_shader.set_value("reflection_width", float(self.REFLECTION_WIDTH))
    self.floor_shader.set_value("reflection_height", float(self.REFLECTION_HEIGHT))
    self.floor_shader.set_value("viewport_width", float(canvas_size[0]))
    self.floor_shader.set_value("viewport_height", float(canvas_size[1]))


class _TextureView:
  """Minimal named texture resource holder for Shader reflection validation."""

  def __init__(self, varname: str, resource: wgpu.GPUTextureView) -> None:
    self.varname = varname
    self.resource = resource
