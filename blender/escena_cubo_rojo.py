"""Escena: cubo rojo sobre suelo gris, con luz y cámara que lo enfoca.

Uso dentro de Blender: abre la pestaña Scripting, carga este archivo y pulsa Run Script.
Uso por línea de comandos:
    blender --background --python blender/escena_cubo_rojo.py
"""
import os
import bpy

# Escena limpia
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(nombre, rgba, roughness=0.5):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = rgba  # color en la vista sólida
    return mat


# Suelo gris
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
suelo = bpy.context.active_object
suelo.name = "Suelo"
suelo.data.materials.append(material("Gris", (0.5, 0.5, 0.5, 1.0), 0.8))

# Cubo rojo apoyado en el suelo (lado 2 m, centro a z=1)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
cubo = bpy.context.active_object
cubo.name = "Cubo"
cubo.data.materials.append(material("Rojo", (0.8, 0.02, 0.02, 1.0), 0.4))

# Luz de área
bpy.ops.object.light_add(type="AREA", location=(4, -3, 6))
luz = bpy.context.active_object
luz.name = "Luz"
luz.data.energy = 1000
luz.data.size = 3

# Cámara
bpy.ops.object.camera_add(location=(7, -7, 5))
camara = bpy.context.active_object
camara.name = "Camara"
scene.camera = camara

# La luz y la cámara siguen al cubo con una restricción Track To
for obj in (luz, camara):
    c = obj.constraints.new("TRACK_TO")
    c.target = cubo
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

# Fondo del mundo suave
world = bpy.data.worlds.new("Mundo")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.05, 0.06, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
scene.world = world

# Render
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.device = "CPU"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720

carpeta = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(carpeta, "escena_cubo_rojo.blend"))
scene.render.filepath = os.path.join(carpeta, "render_cubo_rojo.png")
bpy.ops.render.render(write_still=True)
print("Escena guardada y renderizada en", carpeta)
