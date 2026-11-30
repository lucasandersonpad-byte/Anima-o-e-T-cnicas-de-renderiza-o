from __future__ import annotations

from typing import Any

import wgpu

if False:
  from camera import Camera
  from scene import Scene


class MultisampleRenderer:
  """Renders a scene with configurable MSAA and depth buffering.

  WebGPU uses an MSAA render texture plus resolve_target to present the
  resolved image to the swap-chain texture. The depth texture has the
  same sample count as the MSAA color texture.
  """

  def __init__(self, device: wgpu.GPUDevice, target_format: str,
               sample_count: int = 4, clear_value: tuple[float, float, float, float] = (0.55, 0.65, 0.75, 1.0),
               depth_format: str = "depth24plus") -> None:
    if sample_count not in (1, 4):
      raise ValueError("WebGPU MSAA sample_count must be 1 or 4")
    self.device = device
    self.target_format = target_format
    self.sample_count = sample_count
    self.clear_value = clear_value
    self.depth_format = depth_format
    self._msaa_texture: wgpu.GPUTexture | None = None
    self._msaa_view: wgpu.GPUTextureView | None = None
    self._depth_texture: wgpu.GPUTexture | None = None
    self._depth_view: wgpu.GPUTextureView | None = None

  def set_sample_count(self, sample_count: int) -> None:
    if sample_count not in (1, 4):
      raise ValueError("WebGPU MSAA sample_count must be 1 or 4")
    if sample_count == self.sample_count:
      return
    self.sample_count = sample_count
    if self._msaa_texture is not None:
      self._msaa_texture.destroy()
      self._msaa_texture = None
      self._msaa_view = None
    if self._depth_texture is not None:
      self._depth_texture.destroy()
      self._depth_texture = None
      self._depth_view = None

  def _ensure_attachments(self, size: tuple[int, int]) -> None:
    if self.sample_count == 4:
      if (self._msaa_texture is None or
          (self._msaa_texture.width, self._msaa_texture.height) != size):
        if self._msaa_texture is not None:
          self._msaa_texture.destroy()
        self._msaa_texture = self.device.create_texture(
          size=(size[0], size[1], 1),
          format=self.target_format,
          usage=wgpu.TextureUsage.RENDER_ATTACHMENT,
          sample_count=4,
        )
        self._msaa_view = self._msaa_texture.create_view()
    elif self._msaa_texture is not None:
      self._msaa_texture.destroy()
      self._msaa_texture = None
      self._msaa_view = None

    if (self._depth_texture is None or
        (self._depth_texture.width, self._depth_texture.height) != size or
        getattr(self._depth_texture, "sample_count", 1) != self.sample_count):
      if self._depth_texture is not None:
        self._depth_texture.destroy()
      self._depth_texture = self.device.create_texture(
        size=(size[0], size[1], 1),
        format=self.depth_format,
        usage=wgpu.TextureUsage.RENDER_ATTACHMENT,
        sample_count=self.sample_count,
      )
      self._depth_view = self._depth_texture.create_view()

  def render(self, target_texture: wgpu.GPUTexture, scene: Any, camera: Any) -> None:
    size = (target_texture.width, target_texture.height)
    self._ensure_attachments(size)

    encoder = self.device.create_command_encoder()
    if self.sample_count == 4:
      color_attachment = {
        "view": self._msaa_view,
        "resolve_target": target_texture.create_view(),
        "clear_value": self.clear_value,
        "load_op": "clear",
        "store_op": "store",
      }
    else:
      color_attachment = {
        "view": target_texture.create_view(),
        "clear_value": self.clear_value,
        "load_op": "clear",
        "store_op": "store",
      }

    render_pass = encoder.begin_render_pass(
      color_attachments=[color_attachment],
      depth_stencil_attachment={
        "view": self._depth_view,
        "depth_clear_value": 1.0,
        "depth_load_op": "clear",
        "depth_store_op": "store",
      },
    )
    from state import State
    st = State(camera, self.device, render_pass, size)
    scene.render(st)
    for shd in st.get_matrix_shaders():
      shd.flush_matrices()
    render_pass.end()
    self.device.queue.submit([encoder.finish()])
