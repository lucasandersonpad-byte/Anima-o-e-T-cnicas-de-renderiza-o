from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import wgpu

import graphics_math as gm
from pipeline import Pipeline
from sampler import Sampler
from shader import Shader
from textureset import TextureSet


def _generate_cube_faces(size: int) -> list[np.ndarray]:
  if size <= 0:
    raise ValueError(f"Cube map face size must be positive, got {size}")

  y = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None, None]
  sky_bottom = np.array([0.20, 0.48, 0.78], dtype=np.float32)
  sky_top = np.array([0.88, 0.94, 1.00], dtype=np.float32)
  base = sky_bottom[None, None, :] * (1.0 - y) + sky_top[None, None, :] * y
  base = np.broadcast_to(base, (size, size, 3))

  colors = (
    (1.0, 0.66, 0.44),
    (0.48, 0.72, 0.92),
    (0.86, 0.94, 1.00),
    (0.34, 0.43, 0.54),
    (0.62, 0.82, 1.00),
    (0.78, 0.56, 0.82),
  )
  faces = []
  for face_index, tint in enumerate(colors):
    face = base * 0.72 + np.array(tint, dtype=np.float32)[None, None, :] * 0.28
    if face_index in (0, 1, 4, 5):
      horizon = np.exp(-((y[:, 0, 0][:, None] - 0.58) / 0.12) ** 2)
      face = face * (1.0 - horizon[:, :, None] * 0.18)
      face = face + horizon[:, :, None] * np.array(
        [1.0, 0.82, 0.58], dtype=np.float32
      )[None, None, :] * 0.18
    rgb = np.clip(face * 255.0, 0, 255).astype(np.uint8)
    alpha = np.full((size, size, 1), 255, dtype=np.uint8)
    faces.append(np.ascontiguousarray(np.concatenate((rgb, alpha), axis=2)))
  return faces


class ProceduralCubeMap:
  """Six procedural faces representing a blue sky and warm horizon."""

  def __init__(self, device: wgpu.GPUDevice, varname: str, size: int = 128) -> None:
    self.varname = varname
    self.size = size
    self.texture = device.create_texture(
      size=(size, size, 6),
      dimension="2d",
      format="rgba8unorm-srgb",
      usage=wgpu.TextureUsage.TEXTURE_BINDING | wgpu.TextureUsage.COPY_DST,
    )

    for layer, rgba in enumerate(_generate_cube_faces(size)):
      device.queue.write_texture(
        {"texture": self.texture, "origin": (0, 0, layer)},
        rgba.tobytes(),
        {"bytes_per_row": size * 4, "rows_per_image": size},
        (size, size, 1),
      )

    self.view = self.texture.create_view(dimension="cube")

  @property
  def resource(self) -> wgpu.GPUTextureView:
    return self.view


class ReflexaoAmbiente:
  """Static environment cubemap for the sphere, with a configurable blend factor."""

  def __init__(self, device: wgpu.GPUDevice, cena: Any, target_format: str,
               shadow_mapping: Any) -> None:
    self.device = device
    self.cena = cena
    self.shadow_mapping = shadow_mapping
    self.enabled = True
    self.factor = 0.55

    repo_root = Path(__file__).resolve().parents[2]
    shader_path = repo_root / "src" / "shaders" / "reflexao_ambiente" / "env_reflection.wgsl"

    self.environment_map = ProceduralCubeMap(device, "environment_map")
    self.environment_sampler = Sampler(
      device,
      "environment_sampler",
      address_mode_u="clamp-to-edge",
      address_mode_v="clamp-to-edge",
      mag_filter="linear",
      min_filter="linear",
      mipmap_filter="linear",
    )
    self.env_textures = TextureSet([
      shadow_mapping.shadow_map,
      shadow_mapping.shadow_sampler,
      self.environment_map,
      self.environment_sampler,
    ])

    self.shader = Shader(device, str(shader_path), light=cena.lights, space="world")
    self.shader.set_vertex_buffers([
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "coord"}]},
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "normal"}]},
    ])
    self.shader.add_material(cena.sphere_material)
    self.shader.add_texture_set(self.env_textures)

    self.pipeline_msaa_off = Pipeline(
      self.shader,
      target_format,
      primitive={"cull_mode": "back"},
      multisample={"count": 1, "mask": 0xFFFFFFFF, "alpha_to_coverage_enabled": False},
    )
    self.pipeline_msaa_on = Pipeline(
      self.shader,
      target_format,
      primitive={"cull_mode": "back"},
      multisample={"count": 4, "mask": 0xFFFFFFFF, "alpha_to_coverage_enabled": False},
    )

  def toggle(self) -> bool:
    self.enabled = not self.enabled
    return self.enabled

  def increase_factor(self) -> None:
    self.factor = min(0.90, self.factor + 0.05)

  def decrease_factor(self) -> None:
    self.factor = max(0.0, self.factor - 0.05)

  def update_shader(self) -> None:
    view = self.shadow_mapping.light_camera.get_view_matrix()
    proj = self.shadow_mapping.light_camera.get_proj_matrix((2048, 2048))
    self.shader.set_value("shadow_matrix", proj @ view)
    self.shader.set_value(
      "shadow_enabled",
      1 if self.shadow_mapping.enabled else 0,
    )
    self.shader.set_value("pcf_kernel", self.shadow_mapping.pcf_kernel)
    self.shader.set_value("shadow_bias", self.shadow_mapping.shadow_bias)
    self.shader.set_value("environment_enabled", 1 if self.enabled else 0)
    self.shader.set_value("environment_factor", self.factor)

  def _find_sphere(self, node: Any) -> Any:
    for child in node.nodes:
      if child.shps and any(shape is self.cena.sphere for shape in child.shps):
        return child
      found = self._find_sphere(child)
      if found is not None:
        return found
    return None

  def apply_to_scene(self, scene: Any, msaa_enabled: bool) -> Any:
    pipeline = self.pipeline_msaa_on if msaa_enabled else self.pipeline_msaa_off
    sphere = self._find_sphere(scene.root)
    if sphere is not None:
      sphere.pipeline = pipeline
      sphere.apps = [self.cena.sphere_material, self.env_textures]
    return scene
