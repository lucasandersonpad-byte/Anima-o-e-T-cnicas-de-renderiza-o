from __future__ import annotations

from pathlib import Path
from typing import Any

import wgpu

import graphics_math as gm
from camera3d import Camera3D
from cube import Cube
from light import Light
from node import Node
from phongmaterial import PhongMaterial
from pipeline import Pipeline
from pointlight import PointLight
from scene import Scene
from shader import Shader
from sphere import Sphere
from transform import Transform


class BaseSceneLights(Light):
  """Two point lights, one attached to the base shader and toggled in place."""

  def __init__(self) -> None:
    super().__init__(
      space="world",
      light_diffuse=gm.vec3(0.8, 0.8, 0.8),
      light_specular=gm.vec3(1.0, 1.0, 1.0),
    )
    self.position1 = gm.vec4(4.5, 7.0, 4.5, 1.0)
    self.position2 = gm.vec4(-4.0, 4.5, 2.0, 1.0)
    self.enabled1 = True
    self.enabled2 = True

  def set_main_position(self, x: float, y: float, z: float) -> None:
    self.position1 = gm.vec4(x, y, z, 1.0)

  def move_main(self, dx: float, dy: float, dz: float) -> None:
    self.position1 = gm.vec4(
      self.position1[0] + dx,
      self.position1[1] + dy,
      self.position1[2] + dz,
      1.0,
    )

  def toggle_main(self) -> bool:
    self.enabled1 = not self.enabled1
    return self.enabled1

  def toggle_secondary(self) -> bool:
    self.enabled2 = not self.enabled2
    return self.enabled2

  def map(self, matrix: gm.Mat4) -> dict[str, Any]:
    del matrix
    return {
      "light_position": self.position1,
      "light1_enabled": 1 if self.enabled1 else 0,
      "light2_position": self.position2,
      "light2_enabled": 1 if self.enabled2 else 0,
    }


def transformed(scale_xyz: tuple[float, float, float],
                translate_xyz: tuple[float, float, float]) -> Transform:
  trf = Transform()
  trf.translate(*translate_xyz)
  trf.scale(*scale_xyz)
  return trf


class CenaBase:
  """Builds the table, floor and stacked objects for task 01."""

  def __init__(self, device: wgpu.GPUDevice, target_format: str) -> None:
    repo_root = Path(__file__).resolve().parents[2]
    shader_path = repo_root / "src" / "shaders" / "cena_base" / "lit.wgsl"

    self.lights = BaseSceneLights()
    self.shader = Shader(device, str(shader_path), light=self.lights, space="world")
    self.shader.set_vertex_buffers([
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "coord"}]},
      {"array_stride": 3 * 4, "step_mode": "vertex",
       "attributes": [{"format": "float32x3", "offset": 0, "var_name": "normal"}]},
    ])

    self.cube = Cube(device)
    self.sphere = Sphere(device)

    self.floor_material = PhongMaterial(0.62, 0.62, 0.58)
    self.floor_material.set_specular(0.15, 0.15, 0.15)
    self.floor_material.set_shininess(16.0)

    self.wood_material = PhongMaterial(0.48, 0.25, 0.09)
    self.wood_material.set_specular(0.42, 0.32, 0.20)
    self.wood_material.set_shininess(48.0)

    self.large_cube_material = PhongMaterial(0.10, 0.35, 0.75)
    self.large_cube_material.set_specular(0.75, 0.75, 0.75)
    self.large_cube_material.set_shininess(64.0)

    self.small_cube_material = PhongMaterial(0.78, 0.12, 0.12)
    self.small_cube_material.set_specular(0.90, 0.75, 0.75)
    self.small_cube_material.set_shininess(48.0)

    self.sphere_material = PhongMaterial(0.20, 0.78, 0.36)
    self.sphere_material.set_specular(1.0, 1.0, 1.0)
    self.sphere_material.set_shininess(96.0)

    for material in (
      self.floor_material,
      self.wood_material,
      self.large_cube_material,
      self.small_cube_material,
      self.sphere_material,
    ):
      self.shader.add_material(material)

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

    self.scene_msaa_off = self._build_scene(self.pipeline_msaa_off)
    self.scene_msaa_on = self._build_scene(self.pipeline_msaa_on)

    self.camera = Camera3D(7.5, 6.5, 8.5)
    self.camera.set_center(0.0, 2.2, 0.0)
    arcball = self.camera.create_arcball()
    self.arcball = arcball

  def get_scene(self, msaa_enabled: bool) -> Scene:
    return self.scene_msaa_on if msaa_enabled else self.scene_msaa_off

  def get_camera(self) -> Camera3D:
    return self.camera

  def attach_camera(self, canvas: Any) -> None:
    self.arcball.attach(canvas)

  def build_table_scene(self, pipeline: Pipeline) -> Scene:
    """Builds the table and stacked objects without the floor."""
    table = Node(trf=Transform())

    table_top = Node(
      trf=transformed((4.2, 0.35, 2.4), (0.0, 2.65, 0.0)),
      apps=[self.wood_material],
      shps=[self.cube],
    )
    table.add_node(table_top)

    leg_positions = (
      (-1.65, 0.0, -0.85),
      (1.65, 0.0, -0.85),
      (-1.65, 0.0, 0.85),
      (1.65, 0.0, 0.85),
    )
    for x, y, z in leg_positions:
      leg = Node(
        trf=transformed((0.22, 2.65, 0.22), (x, y, z)),
        apps=[self.wood_material],
        shps=[self.cube],
      )
      table.add_node(leg)

    large_cube = Node(
      trf=transformed((1.0, 1.0, 1.0), (0.0, 3.325, 0.0)),
      apps=[self.large_cube_material],
      shps=[self.cube],
    )
    small_cube = Node(
      trf=transformed((0.60, 0.60, 0.60), (0.0, 4.125, 0.0)),
      apps=[self.small_cube_material],
      shps=[self.cube],
    )
    sphere = Node(
      trf=transformed((0.35, 0.35, 0.35), (0.0, 4.775, 0.0)),
      apps=[self.sphere_material],
      shps=[self.sphere],
    )
    pile = Node(nodes=[large_cube, small_cube, sphere])
    table.add_node(pile)

    return Scene(Node(pipeline=pipeline, nodes=[table]))

  def _build_scene(self, pipeline: Pipeline) -> Scene:
    # The floor and the table are independent top-level objects. The table
    # root is the only node that needs to move to move the whole table.
    floor = Node(
      trf=transformed((12.0, 0.20, 12.0), (0.0, -0.10, 0.0)),
      apps=[self.floor_material],
      shps=[self.cube],
    )

    table = Node(trf=Transform())

    table_top = Node(
      trf=transformed((4.2, 0.35, 2.4), (0.0, 2.65, 0.0)),
      apps=[self.wood_material],
      shps=[self.cube],
    )
    table.add_node(table_top)

    leg_positions = (
      (-1.65, 0.0, -0.85),
      (1.65, 0.0, -0.85),
      (-1.65, 0.0, 0.85),
      (1.65, 0.0, 0.85),
    )
    for x, y, z in leg_positions:
      leg = Node(
        trf=transformed((0.22, 2.65, 0.22), (x, y, z)),
        apps=[self.wood_material],
        shps=[self.cube],
      )
      table.add_node(leg)

    # The pile sits on the table; each object starts at the previous object's top.
    # Table top top: 2.825; large cube center: 3.325.
    large_cube = Node(
      trf=transformed((1.0, 1.0, 1.0), (0.0, 3.325, 0.0)),
      apps=[self.large_cube_material],
      shps=[self.cube],
    )
    # Large cube top: 3.825; small cube center: 4.125.
    small_cube = Node(
      trf=transformed((0.60, 0.60, 0.60), (0.0, 4.125, 0.0)),
      apps=[self.small_cube_material],
      shps=[self.cube],
    )
    # Small cube top: 4.425; sphere center: 4.775.
    sphere = Node(
      trf=transformed((0.35, 0.35, 0.35), (0.0, 4.775, 0.0)),
      apps=[self.sphere_material],
      shps=[self.sphere],
    )

    pile = Node(nodes=[large_cube, small_cube, sphere])
    table.add_node(pile)

    root = Node(pipeline=pipeline, nodes=[floor, table])
    return Scene(root)
