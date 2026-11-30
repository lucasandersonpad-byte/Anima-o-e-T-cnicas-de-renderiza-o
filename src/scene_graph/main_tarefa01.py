from __future__ import annotations

import time
from typing import Any

import wgpu
from rendercanvas.glfw import RenderCanvas, loop

from cena_base import CenaBase
from multisampling import MultisampleRenderer
from shadow_mapping_pcf import ShadowMappingPCF
from reflexao_planar import ReflexaoPlanar
from reflexao_ambiente import ReflexaoAmbiente


canvas: RenderCanvas
device: wgpu.GPUDevice
context: Any
cena: CenaBase
renderer: MultisampleRenderer
shadow_mapping: ShadowMappingPCF
planar_reflection: ReflexaoPlanar
environment_reflection: ReflexaoAmbiente

msaa_enabled = True
msaa_sample_count = 4
last_t = 0.0
fps_last_t = 0.0
fps_frames = 0
frame_time_accumulator = 0.0


def draw() -> None:
  global last_t, fps_last_t, fps_frames
  now = time.perf_counter()
  dt = now - last_t
  last_t = now
  global frame_time_accumulator
  frame_time_accumulator = dt

  target_texture = context.get_current_texture()
  shadow_mapping.render_depth()
  shadow_mapping.update_main_shader()
  if shadow_mapping.enabled:
    scene = shadow_mapping.get_scene(msaa_enabled)
  else:
    scene = cena.get_scene(msaa_enabled)
  planar_reflection.render_reflection()
  scene = planar_reflection.apply_to_scene(scene, msaa_enabled)
  planar_reflection.update_floor_shader((target_texture.width, target_texture.height))
  environment_reflection.update_shader()
  scene = environment_reflection.apply_to_scene(scene, msaa_enabled)
  renderer.render(target_texture, scene, cena.get_camera())

  fps_frames += 1
  elapsed = now - fps_last_t
  if elapsed >= 1.0:
    fps = fps_frames / elapsed
    msaa = f"{msaa_sample_count}x" if msaa_enabled else "desligado (1x)"
    shadow = "ligadas" if shadow_mapping.enabled else "desligadas"
    reflection = "ligada" if planar_reflection.enabled else "desligada"
    environment = "ligada" if environment_reflection.enabled else "desligada"
    title = (
      f"Tarefa 01/02/03/04 | MSAA: {msaa} | Sombras: {shadow} "
      f"| PCF: {shadow_mapping.pcf_kernel}x{shadow_mapping.pcf_kernel} "
      f"| Reflexão: {reflection} | Blur: {planar_reflection.blur_radius} "
      f"| Ambiente: {environment} | Env fator: {environment_reflection.factor:.2f} "
      f"| Fator: {planar_reflection.reflection_factor:.2f} "
      f"| Frame: {frame_time_accumulator * 1000.0:.1f} ms | FPS: {fps:.1f}"
    )
    if hasattr(canvas, "set_title"):
      canvas.set_title(title)
    print(title)
    fps_last_t = now
    fps_frames = 0


def on_key(event: Any) -> None:
  global msaa_enabled
  key = str(event.get("key", "")).lower()

  if key == "q":
    canvas.close()
  elif key == "m":
    msaa_enabled = not msaa_enabled
    renderer.set_sample_count(4 if msaa_enabled else 1)
    print("MSAA ligado" if msaa_enabled else "MSAA desligado")
  elif key == "l":
    enabled = cena.lights.toggle_main()
    print("Luz principal ligada" if enabled else "Luz principal desligada")
  elif key == "n":
    enabled = cena.lights.toggle_secondary()
    print("Luz secundária ligada" if enabled else "Luz secundária desligada")
  elif key == "s":
    enabled = shadow_mapping.toggle_enabled()
    print("Sombras ligadas" if enabled else "Sombras desligadas")
  elif key == "1":
    shadow_mapping.set_pcf_kernel(1)
    print("PCF 1x1")
  elif key == "2":
    shadow_mapping.set_pcf_kernel(3)
    print("PCF 3x3")
  elif key == "3":
    shadow_mapping.set_pcf_kernel(5)
    print("PCF 5x5")
  elif key == "r":
    enabled = planar_reflection.toggle()
    print("Reflexão planar ligada" if enabled else "Reflexão planar desligada")
  elif key in ("[", "b"):
    planar_reflection.decrease_blur()
    print("Blur:", planar_reflection.blur_radius)
  elif key in ("]", "v"):
    planar_reflection.increase_blur()
    print("Blur:", planar_reflection.blur_radius)
  elif key == ",":
    planar_reflection.decrease_factor()
    print("Fator da reflexão:", planar_reflection.reflection_factor)
  elif key == ".":
    planar_reflection.increase_factor()
    print("Fator da reflexão:", planar_reflection.reflection_factor)
  elif key == "e":
    enabled = environment_reflection.toggle()
    print("Reflexão de ambiente ligada" if enabled else "Reflexão de ambiente desligada")
  elif key == "-":
    environment_reflection.decrease_factor()
    print("Fator ambiente:", environment_reflection.factor)
  elif key in ("+", "=", "plus"):
    environment_reflection.increase_factor()
    print("Fator ambiente:", environment_reflection.factor)
  elif key == "arrowleft":
    cena.lights.move_main(-0.25, 0.0, 0.0)
  elif key == "arrowright":
    cena.lights.move_main(0.25, 0.0, 0.0)
  elif key == "arrowup":
    cena.lights.move_main(0.0, 0.0, -0.25)
  elif key == "arrowdown":
    cena.lights.move_main(0.0, 0.0, 0.25)
  elif key == "pageup":
    cena.lights.move_main(0.0, 0.25, 0.0)
  elif key == "pagedown":
    cena.lights.move_main(0.0, -0.25, 0.0)


def main() -> None:
  global canvas, device, context, renderer, cena, shadow_mapping, planar_reflection, environment_reflection, last_t, fps_last_t

  canvas = RenderCanvas(
    size=(800, 600),
    title="Tarefa 01 - Cena base",
    update_mode="continuous",
    max_fps=60,
  )
  adapter = wgpu.gpu.request_adapter_sync()
  device = adapter.request_device_sync()
  context = canvas.get_context("wgpu")
  target_format = context.get_preferred_format(device.adapter)
  context.configure(device=device, format=target_format)

  cena = CenaBase(device, target_format)
  cena.attach_camera(canvas)
  shadow_mapping = ShadowMappingPCF(device, cena, target_format)
  planar_reflection = ReflexaoPlanar(device, cena, target_format)
  environment_reflection = ReflexaoAmbiente(
    device,
    cena,
    target_format,
    shadow_mapping,
  )

  renderer = MultisampleRenderer(
    device,
    target_format,
    sample_count=4,
    clear_value=(0.55, 0.65, 0.75, 1.0),
  )

  canvas.add_event_handler(on_key, "key_down")
  last_t = time.perf_counter()
  fps_last_t = last_t
  canvas.request_draw(draw)
  loop.run()


if __name__ == "__main__":
  main()
