"""La landing de AGROFLOW™ en 3D: portátil y móvil mostrando la web mientras hace scroll.

Antes: node blender/capturar_landing.cjs  (genera blender/texturas/*.png)
Uso:
    python3 blender/landing_3d.py                 # escena + fotogramas finales
    python3 blender/landing_3d.py --frames 1,96   # fotogramas de prueba (PNG)
    python3 blender/landing_3d.py --preview       # versión rápida a baja calidad
"""
import math
import os
import sys

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(AQUI, "texturas")
FUENTE_TITULO = os.path.join(AQUI, "fonts", "LibreBaskerville-Bold.ttf")
FUENTE_TEXTO = os.path.join(AQUI, "fonts", "Inter-SemiBold.ttf")
SALIDA = os.path.join(AQUI, "salida")

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in args
FRAMES = None
if "--frames" in args:
    FRAMES = [int(f) for f in args[args.index("--frames") + 1].split(",")]

FPS = 24
FIN = 240  # 10 s

CREAM = "#F9F8F4"
INK = "#1A1C18"
AGRO_950 = "#131A0F"
AGRO_900 = "#222C1A"
AGRO_700 = "#3E4E2C"
AGRO_400 = "#7C9761"
AGRO_200 = "#C5D4B4"
AGRO_100 = "#E3EAD9"


def lin(hexcolor):
    h = hexcolor.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def material(nombre, color, rough=0.4, metal=0.0, coat=0.0):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    mat.diffuse_color = lin(color)
    return mat


def curvas_de(id_animado):
    ad = id_animado.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, "fcurves"):
        return list(ad.action.fcurves)
    res = []
    for capa in ad.action.layers:
        for tira in capa.strips:
            for bolsa in tira.channelbags:
                res.extend(bolsa.fcurves)
    return res


def suavizar(id_animado, interp="SINE", easing="EASE_IN_OUT"):
    for fc in curvas_de(id_animado):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            kp.easing = easing


def material_pantalla(nombre, imagen, ancho_px, alto_visible_px, claves_scroll, brillo=1.1):
    """Pantalla emisiva que muestra una ventana de una captura alta y la desplaza (scroll).

    claves_scroll: lista de (fotograma, fracción 0..1 del recorrido de scroll).
    """
    img = bpy.data.images.load(imagen, check_existing=True)
    alto_total = img.size[1]
    r = alto_visible_px / alto_total  # fracción de la imagen visible a la vez

    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    tex.interpolation = "Cubic"
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Strength"].default_value = brillo
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(uv.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], emis.inputs["Color"])
    nt.links.new(emis.outputs[0], out.inputs["Surface"])

    mapping.inputs["Scale"].default_value = (1, r, 1)
    loc = mapping.inputs["Location"]
    for f, frac in claves_scroll:
        loc.default_value = (0, (1 - r) * (1 - frac), 0)
        loc.keyframe_insert("default_value", frame=f)
    suavizar(mat.node_tree)
    return mat


def caja_redondeada(nombre, dims, radio, segs, mat, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width = radio
    m.segments = segs
    m.limit_method = "ANGLE"
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def plano(nombre, ancho, alto, mat, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = (ancho, alto, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o


# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, FIN

m_alu = material("Aluminio", "#C9CCC6", rough=0.32, metal=1.0)
m_alu_osc = material("Aluminio oscuro", "#3A3D38", rough=0.5, metal=0.6)
m_negro = material("Marco negro", "#0B0C0A", rough=0.25, coat=0.6)
m_tecla = material("Teclas", "#1E201C", rough=0.6)
m_fondo = material("Fondo crema", CREAM, rough=0.9)
m_movil = material("Movil", AGRO_900, rough=0.3, metal=0.3, coat=0.8)

# Ciclorama (suelo que se curva hacia la pared) en crema
bpy.ops.mesh.primitive_plane_add(size=1)
cyc = bpy.context.active_object
cyc.name = "Ciclorama"
cyc.scale = (60, 30, 1)
cyc.location = (0, 8, 0)
bpy.ops.object.transform_apply(location=True, scale=True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for v in cyc.data.vertices:
    v.select = v.co.y > 10
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={"value": (0, 0, 25)})
bpy.ops.object.mode_set(mode="OBJECT")
bev = cyc.modifiers.new("Curva", "BEVEL")
bev.width = 6
bev.segments = 16
cyc.data.materials.append(m_fondo)
bpy.ops.object.shade_smooth()

# --- Portátil ----------------------------------------------------------------
LAP_W, LAP_D = 3.3, 2.25
base = caja_redondeada("Portatil base", (LAP_W, LAP_D, 0.09), 0.05, 4, m_alu, (0, 0, 0.045))
teclado = plano("Teclado", LAP_W * 0.86, LAP_D * 0.42, m_tecla, (0, 0.28, 0.0905))
trackpad = plano("Trackpad", 1.1, 0.62, m_alu_osc, (0, -0.68, 0.0905))

bisagra = bpy.data.objects.new("Bisagra", None)
bpy.context.collection.objects.link(bisagra)
bisagra.location = (0, LAP_D / 2 - 0.03, 0.09)

PANT_W, PANT_H = LAP_W, LAP_W * 0.66
tapa = caja_redondeada("Tapa", (PANT_W, 0.05, PANT_H), 0.05, 4, m_alu, (0, 0.025, PANT_H / 2))
marco = plano("Marco", PANT_W - 0.04, PANT_H - 0.04, m_negro, (0, -0.002, PANT_H / 2))
marco.rotation_euler.x = math.radians(90)

# Zona de la web en la pantalla: 16:10 como un portátil real
DISP_W = PANT_W - 0.22
DISP_H = DISP_W * 10 / 16
alto_visible_esc = 1440 * DISP_H / DISP_W
m_web = material_pantalla(
    "Web escritorio", os.path.join(TEX, "landing_escritorio.png"), 1440, alto_visible_esc,
    [(1, 0.0), (40, 0.0), (120, 0.335), (150, 0.335), (215, 0.0), (FIN, 0.0)],
)
pantalla = plano("Pantalla", DISP_W, DISP_H, m_web, (0, -0.004, PANT_H / 2 + 0.05))
pantalla.rotation_euler.x = math.radians(90)
for o in (tapa, marco, pantalla):
    o.parent = bisagra
bisagra.rotation_euler.x = math.radians(-14)  # tapa abierta ~104°

# --- Móvil -------------------------------------------------------------------
MOV_W, MOV_H = 0.78, 0.78 * 844 / 390 + 0.12
movil_piv = bpy.data.objects.new("Movil", None)
bpy.context.collection.objects.link(movil_piv)
cuerpo = caja_redondeada("Movil cuerpo", (MOV_W, 0.07, MOV_H), 0.1, 8, m_movil, (0, 0, MOV_H / 2))
cristal = plano("Movil cristal", MOV_W - 0.04, MOV_H - 0.04, m_negro, (0, -0.036, MOV_H / 2))
cristal.rotation_euler.x = math.radians(90)
SCR_W = MOV_W - 0.08
SCR_H = SCR_W * 844 / 390
m_web_movil = material_pantalla(
    "Web movil", os.path.join(TEX, "landing_movil.png"), 780, 780 * 844 / 390,
    [(1, 0.0), (60, 0.0), (140, 0.12), (165, 0.12), (225, 0.0), (FIN, 0.0)],
)
pant_movil = plano("Movil pantalla", SCR_W, SCR_H, m_web_movil, (0, -0.0375, MOV_H / 2))
pant_movil.rotation_euler.x = math.radians(90)
for o in (cuerpo, cristal, pant_movil):
    o.parent = movil_piv
# Móvil de pie, apoyado ligeramente hacia atrás, a la derecha del portátil
movil_piv.location = (2.55, -0.55, 0)
movil_piv.rotation_euler = (math.radians(-12), 0, math.radians(-22))

# --- Texto final -------------------------------------------------------------
def texto(cuerpo_txt, fuente, tam, extrude, mat):
    c = bpy.data.curves.new(cuerpo_txt, "FONT")
    c.body = cuerpo_txt
    c.font = bpy.data.fonts.load(fuente, check_existing=True)
    c.size = tam
    c.extrude = extrude
    c.align_x = "CENTER"
    o = bpy.data.objects.new(cuerpo_txt, c)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


# --- Cámara ------------------------------------------------------------------
objetivo = bpy.data.objects.new("Objetivo", None)
bpy.context.collection.objects.link(objetivo)
cam_d = bpy.data.cameras.new("Camara")
cam_d.lens = 45
cam_d.dof.use_dof = True
cam_d.dof.focus_object = objetivo
cam_d.dof.aperture_fstop = 4.0
camara = bpy.data.objects.new("Camara", cam_d)
bpy.context.collection.objects.link(camara)
scene.camera = camara
tt = camara.constraints.new("TRACK_TO")
tt.target = objetivo
tt.track_axis = "TRACK_NEGATIVE_Z"
tt.up_axis = "UP_Y"

# Plano 1 (f1-110): cerca de la pantalla, ligeramente desde la izquierda
# Plano 2 (f110-240): se abre en arco hasta ver portátil y móvil juntos
puntos = [
    (1,   (-1.6, -3.4, 1.75), (-0.1, 0.9, 1.15)),
    (110, (-0.6, -4.2, 1.85), (0.1, 0.8, 1.05)),
    (200, (3.4, -7.6, 3.2), (0.75, 0.3, 0.85)),
    (FIN, (3.6, -7.9, 3.3), (0.75, 0.3, 0.85)),
]
for f, cam_loc, obj_loc in puntos:
    camara.location = cam_loc
    camara.keyframe_insert("location", frame=f)
    objetivo.location = obj_loc
    objetivo.keyframe_insert("location", frame=f)
suavizar(camara)
suavizar(objetivo)

# --- Luces -------------------------------------------------------------------
def luz(nombre, loc, energia, color, tam):
    d = bpy.data.lights.new(nombre, "AREA")
    d.energy = energia
    d.color = lin(color)[:3]
    d.size = tam
    o = bpy.data.objects.new(nombre, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    c = o.constraints.new("TRACK_TO")
    c.target = base
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return o


luz("Principal", (-5, -5, 7), 1600, "#FFF4E6", 6)
luz("Relleno", (6, -4, 3), 500, AGRO_100, 6)
luz("Contra", (1, 6, 6), 900, "#FFFFFF", 5)

world = bpy.data.worlds.new("Fondo")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = lin(AGRO_100)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
scene.world = world

# --- Render ------------------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12 if PREVIEW else 20
scene.cycles.adaptive_threshold = 0.03
scene.render.use_persistent_data = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Base Contrast"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 50 if PREVIEW else 100

os.makedirs(SALIDA, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "landing_3d.blend"))

scene.render.image_settings.file_format = "PNG"
if FRAMES:
    for f in FRAMES:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(SALIDA, f"landing_prueba_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
else:
    carpeta = os.path.join(SALIDA, "landing_frames_preview" if PREVIEW else "landing_frames")
    os.makedirs(carpeta, exist_ok=True)
    scene.render.use_overwrite = False
    scene.render.use_placeholder = True
    scene.render.filepath = os.path.join(carpeta, "f_")
    bpy.ops.render.render(animation=True)
print("Hecho:", SALIDA)
