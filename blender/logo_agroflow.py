"""Logo animado AGROFLOW™ en 3D (16:9, ~6 s).

Uso:
    python3 blender/logo_agroflow.py                 # escena + vídeo MP4 final
    python3 blender/logo_agroflow.py --frames 1,60   # solo fotogramas de prueba (PNG)
    python3 blender/logo_agroflow.py --preview       # vídeo rápido a baja calidad
Dentro de Blender: blender --background --python blender/logo_agroflow.py -- [opciones]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE_TITULO = os.path.join(AQUI, "fonts", "LibreBaskerville-Bold.ttf")
FUENTE_TEXTO = os.path.join(AQUI, "fonts", "Inter-SemiBold.ttf")
SALIDA = os.path.join(AQUI, "salida")

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in args
FRAMES = None
if "--frames" in args:
    FRAMES = [int(f) for f in args[args.index("--frames") + 1].split(",")]

FPS = 24
FIN = 150  # 6,25 s

# Colores de la marca (src/index.css)
CREAM = "#F9F8F4"
AGRO_950 = "#131A0F"
AGRO_900 = "#222C1A"
AGRO_700 = "#3E4E2C"
AGRO_400 = "#7C9761"
AGRO_300 = "#A2B88B"
HARVEST_400 = "#998778"


def lin(hexcolor):
    """Hex sRGB -> RGBA lineal."""
    h = hexcolor.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def material(nombre, color, rough=0.35, metal=0.0, emision=0.0):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = lin(color)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emision:
        bsdf.inputs["Emission Color"].default_value = lin(color)
        bsdf.inputs["Emission Strength"].default_value = emision
    mat.diffuse_color = lin(color)
    return mat


def material_fundido(nombre, color, f0, f1, rough=0.4):
    """Material que aparece de transparente a opaco entre los fotogramas f0 y f1."""
    mat = material(nombre, color, rough)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    out = nodes["Material Output"]
    bsdf = nodes["Principled BSDF"]
    transp = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(transp.outputs[0], mix.inputs[1])
    links.new(bsdf.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs["Surface"])
    fac = mix.inputs["Fac"]
    fac.default_value = 0.0
    fac.keyframe_insert("default_value", frame=f0)
    fac.default_value = 1.0
    fac.keyframe_insert("default_value", frame=f1)
    return mat


def texto(cuerpo, fuente, tam, extrude, mat, bevel=0.0):
    curva = bpy.data.curves.new(cuerpo, "FONT")
    curva.body = cuerpo
    curva.font = bpy.data.fonts.load(fuente, check_existing=True)
    curva.size = tam
    curva.extrude = extrude
    curva.bevel_depth = bevel
    curva.bevel_resolution = 2
    curva.align_x = "LEFT"
    curva.align_y = "BOTTOM_BASELINE"
    obj = bpy.data.objects.new(cuerpo, curva)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def ancho(obj):
    bpy.context.view_layer.update()
    xs = [(obj.matrix_world @ Vector(c)).x for c in obj.bound_box]
    return max(xs) - min(xs), min(xs)


def suavizar(obj, interp="BACK", easing="EASE_OUT"):
    """Aplica interpolación con rebote suave a todas las claves del objeto."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    curvas = []
    if hasattr(ad.action, "fcurves"):
        curvas = list(ad.action.fcurves)
    else:  # Blender 4.4+/5.x: acciones por capas
        for capa in ad.action.layers:
            for tira in capa.strips:
                for bolsa in tira.channelbags:
                    curvas.extend(bolsa.fcurves)
    for fc in curvas:
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            kp.easing = easing
            if interp == "BACK":
                kp.back = 1.2


# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FIN

m_crema = material("Crema", CREAM, rough=0.25)
m_verde = material("Verde AGRO-400", AGRO_400, rough=0.3)
m_badge = material("Oliva AGRO-700", AGRO_700, rough=0.35)
m_suelo = material("Suelo AGRO-950", AGRO_950, rough=0.22)
m_linea = material("Linea", AGRO_300, rough=0.3, emision=2.0)
m_lema = material_fundido("Lema", AGRO_300, 96, 112)
m_tm = material("TM", AGRO_400, rough=0.3)

# Suelo reflectante oscuro
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
suelo = bpy.context.active_object
suelo.name = "Suelo"
suelo.data.materials.append(m_suelo)

# --- Insignia "AF" (como el icono de la cabecera de la web) ---------------
bpy.ops.mesh.primitive_cube_add(size=1)
badge = bpy.context.active_object
badge.name = "Insignia"
badge.scale = (1.15, 0.35, 1.15)
bpy.ops.object.transform_apply(scale=True)
bev = badge.modifiers.new("Bevel", "BEVEL")
bev.width = 0.22
bev.segments = 8
badge.data.materials.append(m_badge)
bpy.ops.object.shade_smooth()

af = texto("AF", FUENTE_TEXTO, 0.95, 0.04, m_crema)
af.data.align_x = "CENTER"
af.data.align_y = "CENTER"
af.rotation_euler = (math.radians(90), 0, 0)
af.location = (0, -0.36, 0.0)
af.parent = badge

# --- Palabra AGROFLOW letra a letra ----------------------------------------
TAM = 1.35
letras = []
x = 0.0
for i, ch in enumerate("AGROFLOW"):
    obj = texto(ch, FUENTE_TITULO, TAM, 0.14, m_crema if i < 4 else m_verde, bevel=0.012)
    obj.rotation_euler = (math.radians(90), 0, 0)
    w, xmin = ancho(obj)
    obj.location.x = x - xmin
    x += w + 0.07
    letras.append(obj)
ancho_palabra = x - 0.07

tm = texto("™", FUENTE_TITULO, 0.45, 0.05, m_tm)
tm.rotation_euler = (math.radians(90), 0, 0)

# Composición centrada: insignia + hueco + palabra
HUECO = 0.55
BASE = 0.95  # altura de la línea base de las letras
total = 1.15 + HUECO + ancho_palabra + 0.45
x0 = -total / 2
badge_pos = Vector((x0 + 0.575, 0, 0.575 + BASE))
dx = x0 + 1.15 + HUECO
for obj in letras:
    obj.location.x += dx
    obj.location.z = BASE
tm.location = (dx + ancho_palabra + 0.06, 0, BASE + TAM * 0.56)

# Línea fina bajo la palabra y lema
bpy.ops.mesh.primitive_cube_add(size=1)
linea = bpy.context.active_object
linea.name = "Linea"
linea.data.materials.append(m_linea)
linea_cx = dx + ancho_palabra / 2
linea.location = (linea_cx, 0, BASE - 0.22)
linea.scale = (ancho_palabra, 0.02, 0.02)

lema = texto("INGENIERÍA COMERCIAL PARA EMPRESAS AGRÍCOLAS", FUENTE_TEXTO, 0.26, 0.0, m_lema)
lema.data.align_x = "CENTER"
lema.rotation_euler = (math.radians(90), 0, 0)
lema.location = (linea_cx, 0, BASE - 0.72)
lema.data.space_character = 1.25

# --- Animación -------------------------------------------------------------
# Insignia: cae girando desde arriba y se asienta (f1-36)
badge.location = badge_pos + Vector((0, 0, 4.0))
badge.rotation_euler = (0, 0, math.radians(-200))
badge.scale = (0.2, 0.2, 0.2)
for ruta in ("location", "rotation_euler", "scale"):
    badge.keyframe_insert(ruta, frame=1)
badge.location = badge_pos
badge.rotation_euler = (0, 0, 0)
badge.scale = (1, 1, 1)
for ruta in ("location", "rotation_euler", "scale"):
    badge.keyframe_insert(ruta, frame=36)
suavizar(badge, "BACK", "EASE_OUT")

# Letras: se levantan girando sobre su base, escalonadas (f22-80)
for i, obj in enumerate(letras):
    f0 = 22 + i * 4
    rot_final = obj.rotation_euler.copy()
    obj.rotation_euler = (math.radians(-10), 0, 0)  # tumbada hacia atrás
    obj.scale = (0, 0, 0)
    obj.keyframe_insert("rotation_euler", frame=f0)
    obj.keyframe_insert("scale", frame=f0)
    obj.rotation_euler = rot_final
    obj.scale = (1, 1, 1)
    obj.keyframe_insert("rotation_euler", frame=f0 + 18)
    obj.keyframe_insert("scale", frame=f0 + 12)
    suavizar(obj, "BACK", "EASE_OUT")

# ™: aparece con un pequeño salto (f76-88)
tm.scale = (0, 0, 0)
tm.keyframe_insert("scale", frame=76)
tm.scale = (1, 1, 1)
tm.keyframe_insert("scale", frame=88)
suavizar(tm, "BACK", "EASE_OUT")

# Línea: crece desde el centro (f84-104)
linea.scale = (0.0, 0.0, 0.0)
linea.keyframe_insert("scale", frame=84)
linea.scale = (ancho_palabra, 0.02, 0.02)
linea.keyframe_insert("scale", frame=104)
suavizar(linea, "EXPO", "EASE_OUT")

# --- Cámara: travelling lateral que termina de frente ------------------------
objetivo = bpy.data.objects.new("Objetivo", None)
bpy.context.collection.objects.link(objetivo)
objetivo.location = (0, 0, 1.25)

cam_data = bpy.data.cameras.new("Camara")
cam_data.lens = 50
cam_data.dof.use_dof = True
cam_data.dof.focus_object = objetivo
cam_data.dof.aperture_fstop = 2.8
camara = bpy.data.objects.new("Camara", cam_data)
bpy.context.collection.objects.link(camara)
scene.camera = camara
tt = camara.constraints.new("TRACK_TO")
tt.target = objetivo
tt.track_axis = "TRACK_NEGATIVE_Z"
tt.up_axis = "UP_Y"

camara.location = (-8.0, -16.5, 1.4)
camara.keyframe_insert("location", frame=1)
camara.location = (0, -19.0, 2.4)
camara.keyframe_insert("location", frame=110)
camara.location = (0.4, -18.3, 2.45)
camara.keyframe_insert("location", frame=FIN)
suavizar(camara, "SINE", "EASE_IN_OUT")

# --- Luces -------------------------------------------------------------------
def luz(nombre, tipo, loc, energia, color="#FFFFFF", tam=2.0):
    d = bpy.data.lights.new(nombre, tipo)
    d.energy = energia
    d.color = lin(color)[:3]
    if tipo == "AREA":
        d.size = tam
    o = bpy.data.objects.new(nombre, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    c = o.constraints.new("TRACK_TO")
    c.target = objetivo
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return o


# Principal y relleno no se reflejan en el suelo (evita manchas de luz delante)
for _l in (luz("Principal", "AREA", (-4, -6, 6), 900, "#FFF6E8", 5),
           luz("Relleno", "AREA", (6, -5, 2), 250, "#E3EAD9", 6)):
    _l.visible_glossy = False
luz("Contra", "AREA", (0, 5, 5), 1100, "#A2B88B", 6).visible_glossy = False
# Barrido de brillo que cruza las letras al final
barrido = luz("Barrido", "SPOT", (-9, -4, 3), 0, "#FFFFFF")
barrido.data.spot_size = math.radians(25)
barrido.data.spot_blend = 0.6
barrido.data.energy = 0
barrido.data.keyframe_insert("energy", frame=96)
barrido.data.energy = 2500
barrido.data.keyframe_insert("energy", frame=108)
barrido.keyframe_insert("location", frame=96)
barrido.location = (9, -4, 3)
barrido.keyframe_insert("location", frame=136)
barrido.data.energy = 0
barrido.data.keyframe_insert("energy", frame=140)

# Mundo: verde muy oscuro de la marca (hero de la web)
world = bpy.data.worlds.new("Fondo")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = lin(AGRO_900)
bg.inputs["Strength"].default_value = 0.12
scene.world = world


# --- Render ------------------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12 if PREVIEW else 32
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 2
scene.cycles.diffuse_bounces = 2
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 50 if PREVIEW else 100

os.makedirs(SALIDA, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "logo_agroflow.blend"))

if FRAMES:
    scene.render.image_settings.file_format = "PNG"
    for f in FRAMES:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(SALIDA, f"logo_prueba_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
else:
    # Fotogramas PNG sueltos (se pueden reanudar); el MP4 se monta con ffmpeg
    carpeta = os.path.join(SALIDA, "logo_frames_preview" if PREVIEW else "logo_frames")
    os.makedirs(carpeta, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_overwrite = False
    scene.render.use_placeholder = True
    scene.render.filepath = os.path.join(carpeta, "f_")
    bpy.ops.render.render(animation=True)
print("Hecho:", SALIDA)
