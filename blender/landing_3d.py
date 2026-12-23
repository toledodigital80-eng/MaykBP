"""La landing de AGROFLOW™ en un portátil y un móvil, en un plató crema con luz de tarde (16:9, 12 s).

Antes: node blender/capturar_landing.cjs  (genera blender/texturas/*.png)
    python3 blender/landing_3d.py                  # escena .blend + fotogramas finales
    python3 blender/landing_3d.py --frames 1,288   # fotogramas de prueba
    python3 blender/landing_3d.py --preview        # media resolución
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *  # noqa: E402,F403

random.seed(4)
FIN = 288
CAB = 73  # alto en px CSS de la cabecera fija de la web

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, FIN

m_alu = material("Aluminio", "#B9BDB4", rough=0.36, metal=1.0)
m_alu2 = material("Aluminio trackpad", "#AEB2A9", rough=0.28, metal=1.0)
m_negro = material("Cristal negro", "#060705", rough=0.12)
m_pozo = material("Pozo teclado", "#2A2C28", rough=0.6, metal=0.5)
m_tecla = material("Teclas", "#121311", rough=0.5)
m_letra = material("Serigrafia", "#C9CEC2", rough=0.6, emision=0.15)
m_goma = material("Goma", "#0C0D0B", rough=0.8)
m_plato = material("Estuco crema", "#EFE9DC", rough=0.9)
m_movil = material("Titanio oliva", "#5A6648", rough=0.32, metal=1.0)
m_verde = material("Verde marca", AGRO_900, rough=0.45)
m_oliva = material("Oliva marca", "#5F7A45", rough=0.45)

# Textura muy sutil del estuco
nt = m_plato.node_tree
rui, bmp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
geo = nt.nodes.new("ShaderNodeNewGeometry")
rui.inputs["Scale"].default_value, rui.inputs["Detail"].default_value = 3.5, 6
bmp.inputs["Strength"].default_value, bmp.inputs["Distance"].default_value = 0.25, 0.03
nt.links.new(geo.outputs["Position"], rui.inputs["Vector"])
nt.links.new(rui.outputs[0], bmp.inputs["Height"])
nt.links.new(bmp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])

# --- Plató: suelo que se curva hacia la pared ------------------------------------
PARED, R = 4.2, 0.7
perfil = [(-14, 0), (PARED - R, 0)]
perfil += [(PARED - R + R*math.sin(a), R - R*math.cos(a)) for a in [math.pi/2*i/14 for i in range(1, 15)]]
perfil += [(PARED, 14)]
v = [(x, y, z) for y, z in perfil for x in (-20, 20)]
me = bpy.data.meshes.new("Plato")
me.from_pydata(v, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(perfil) - 1)])
me.shade_smooth()
me.materials.append(m_plato)
enlazar("Plato", me)


def pieza(o, padre, loc, rot=(0, 0, 0)):
    o.location, o.rotation_euler, o.parent = loc, [math.radians(a) for a in rot], padre
    return o


# --- Pantallas ------------------------------------------------------------------
def mat_imagen(nombre, archivo, visible=None, total=None, claves=None):
    """Emisión con una captura; si es más alta que la pantalla, `claves` anima el scroll en px CSS."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX, archivo), check_existing=True)
    tex.interpolation, tex.extension = "Cubic", "EXTEND"
    em, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    brillo = nt.nodes.new("ShaderNodeBsdfGlossy")
    brillo.inputs["Roughness"].default_value = 0.08
    mez, fr = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeFresnel")
    fr.inputs[0].default_value = 1.25
    nt.links.new(tex.outputs[0], em.inputs[0])
    nt.links.new(fr.outputs[0], mez.inputs[0])
    nt.links.new(em.outputs[0], mez.inputs[1])
    nt.links.new(brillo.outputs[0], mez.inputs[2])
    nt.links.new(mez.outputs[0], out.inputs[0])
    if claves:
        uv, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
        nt.links.new(uv.outputs["UV"], mp.inputs[0])
        nt.links.new(mp.outputs[0], tex.inputs[0])
        mp.inputs["Scale"].default_value = (1, visible / total, 1)
        loc = mp.inputs["Location"]
        for f, px in claves:
            loc.default_value = (0, 1 - (px + visible) / total, 0)
            loc.keyframe_insert("default_value", frame=f)
        suavizar(nt, "CUBIC")
    return m, em


def encender(em, f0, f1, fuerza):
    s = em.inputs["Strength"]
    s.default_value = 0
    s.keyframe_insert("default_value", frame=f0)
    s.default_value = fuerza
    s.keyframe_insert("default_value", frame=f1)


# --- Portátil --------------------------------------------------------------------
W, D, H = 3.3, 2.28, 0.085
lap = enlazar("Portatil", None)
pieza(rect_redondeado("Base", W, D, 0.16, m_alu, extrude=H/2, bevel=0.018), lap, (0, 0, H/2 + 0.03))
SUP = H + 0.03
for sx in (-1, 1):
    for sy in (-1, 1):
        pieza(rect_redondeado("Pata", 0.24, 0.1, 0.05, m_goma, extrude=0.02), lap, (sx*1.3, sy*0.9, 0.02))
KW, KH = 2.86, 1.04
pieza(rect_redondeado("Pozo", KW + 0.05, KH + 0.05, 0.05, m_pozo), lap, (0, 0.42, SUP + 0.001))
pieza(rect_redondeado("Trackpad borde", 1.234, 0.754, 0.055, m_pozo), lap, (0, -0.64, SUP + 0.001))
pieza(rect_redondeado("Trackpad", 1.22, 0.74, 0.05, m_alu2), lap, (0, -0.64, SUP + 0.002))
muesca = pieza(rect_redondeado("Muesca", 0.5, 0.05, 0.024, m_pozo), lap, (0, -D/2 + 0.026, SUP + 0.001))

# Teclado real en español: cada tecla es una pieza con su letra
filas = [
    [("esc", 1.5)] + [(f"F{i}", 1) for i in range(1, 13)] + [("", 1)],
    [(c, 1) for c in "º1234567890'¡"] + [("⌫", 1.5)],
    [("tab", 1.5)] + [(c, 1) for c in "QWERTYUIOP`+"] + [("", 1)],
    [("mayús", 1.75)] + [(c, 1) for c in "ASDFGHJKLÑ´"] + [("intro", 1.75)],
    [("⇧", 1.25)] + [(c, 1) for c in "<ZXCVBNM,.-"] + [("⇧", 2.25)],
    [("fn", 1), ("ctrl", 1), ("alt", 1), ("cmd", 1.25), (" ", 5), ("cmd", 1.25), ("alt", 1), ("", 1), ("", 1), ("", 1)],
]
tapas_mesh = {}
alto_f = KH / len(filas)
for j, fila in enumerate(filas):
    u = KW / sum(a for _, a in fila)
    x = -KW / 2
    for c, a in fila:
        w = a * u
        k = (round(w, 4),)
        if k not in tapas_mesh:
            tapas_mesh[k] = rect_redondeado("Tecla", w - 0.03, alto_f - 0.03, 0.028, m_tecla,
                                            extrude=0.013, bevel=0.005, seg=4)
            o = tapas_mesh[k]
        else:
            o = enlazar("Tecla", tapas_mesh[k].data)
        cx, cy = x + w / 2, 0.42 + KH / 2 - (j + 0.5) * alto_f
        pieza(o, lap, (cx, cy, SUP + 0.012))
        if c.strip() and c not in "⌫⇧":
            t = texto(c, FUENTE_TEXTO, 0.06 if len(c) == 1 else 0.036, m_letra, align="CENTER")
            t.data.align_y = "CENTER"
            pieza(t, lap, (cx, cy, SUP + 0.0262))
        x += w

# Tapa y pantalla: 16:10, con cámara y marco fino
bis = enlazar("Bisagra", None)
bis.parent, bis.location = lap, (0, D/2 - 0.05, SUP + 0.015)
PH = 2.17
SW = W - 0.13
SH = SW * 10 / 16
cil = rect_redondeado("Eje", 2.5, 0.075, 0.037, m_goma, extrude=0.03, bevel=0.01)
pieza(cil, lap, (0, D/2 - 0.05, SUP + 0.005))
# Con la bisagra a 0° la tapa está vertical, mirando a -Y
pieza(rect_redondeado("Tapa", W, PH, 0.16, m_alu, extrude=0.024, bevel=0.012), bis, (0, 0.026, PH/2 + 0.01), (90, 0, 0))
pieza(rect_redondeado("Marco", W - 0.025, PH - 0.025, 0.15, m_negro), bis, (0, 0.0012, PH/2 + 0.01), (90, 0, 0))
zc = PH - 0.05 - SH / 2
VIS = 900
m_web, em_web = mat_imagen("Web escritorio", "landing_escritorio.png", VIS, 5000,
                           [(1, 0), (92, 0), (120, 1040), (150, 1040), (182, 3560), (216, 3560), (250, 0), (FIN, 0)])
m_cab, em_cab = mat_imagen("Web cabecera", "landing_escritorio_cabecera.png")
pieza(rect_redondeado("Pantalla", SW, SH, 0.07, m_web), bis, (0, 0.0002, zc), (90, 0, 0))


def cabecera(nombre, sw, sh, visible, mat, radio, seg=10):
    """Franja superior con las dos esquinas de arriba redondeadas, a juego con la pantalla."""
    h = sh * CAB / visible
    pts = [(-sw/2, -h/2), (sw/2, -h/2)]
    for cx, a0 in ((sw/2 - radio, 0), (-sw/2 + radio, 90)):
        pts += [(cx + radio*math.cos(math.radians(a0 + 90*i/seg)),
                 h/2 - radio + radio*math.sin(math.radians(a0 + 90*i/seg))) for i in range(seg + 1)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))])
    uv = me.uv_layers.new()
    for l in me.loops:
        x, y = pts[l.vertex_index]
        uv.data[l.index].uv = (x/sw + 0.5, y/h + 0.5)
    me.materials.append(mat)
    return enlazar(nombre, me), h


o, h = cabecera("Cabecera", SW, SH, VIS, m_cab, 0.07)
pieza(o, bis, (0, -0.0008, zc + SH/2 - h/2), (90, 0, 0))
bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.011, fill_type="NGON")
pieza(bpy.context.active_object, bis, (0, -0.0006, PH - 0.018), (90, 0, 0)).data.materials.append(m_pozo)
# La tapa se abre al empezar y la pantalla se enciende
clave(bis, 1, rotation_euler=(math.radians(62), 0, 0))
clave(bis, 44, rotation_euler=(math.radians(-17), 0, 0))
suavizar(bis, "CUBIC")
for em in (em_web, em_cab):
    encender(em, 18, 36, 1.0)

# --- Móvil ------------------------------------------------------------------------
MW, MH = 0.80, 1.655
mov = enlazar("Movil", None)
pieza(rect_redondeado("Chasis", MW, MH, 0.13, m_movil, extrude=0.042, bevel=0.016), mov, (0, 0, MH/2), (90, 0, 0))
pieza(rect_redondeado("Cristal", MW - 0.022, MH - 0.022, 0.12, m_negro), mov, (0, -0.0425, MH/2), (90, 0, 0))
for z, l in ((1.18, 0.2), (0.93, 0.13)):
    pieza(rect_redondeado("Boton", 0.026, l, 0.012, m_movil, extrude=0.008, bevel=0.003), mov, (MW/2, 0, z), (90, 0, 90))
MSW, MSH = MW - 0.062, MH - 0.062
BARRA = 50  # barra de estado (hora, isla)
mvis = 390 * MSH / MSW - BARRA
m_wm, em_wm = mat_imagen("Web movil", "landing_movil.png", mvis, 3600,
                         [(1, 0), (178, 0), (206, 1920), (222, 1920), (252, 0), (FIN, 0)])
m_cm, em_cm = mat_imagen("Web movil cabecera", "landing_movil_cabecera.png")
px = MSW / 390
fondo_px = material("Barra estado", "#FFFFFF", emision=0.0)
fb = fondo_px.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0, 0, 0, 1)
fb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
fb.inputs["Emission Strength"].default_value = 1.0
top = MH/2 + MSH/2
pieza(rect_redondeado("Pantalla movil fondo", MSW, MSH, 0.1, fondo_px), mov, (0, -0.0432, MH/2), (90, 0, 0))


def con_esquinas_abajo(nombre, sw, sh, radio, mat, seg=10):
    pts = [(sw/2, sh/2), (-sw/2, sh/2)]
    for cx, a0 in ((-sw/2 + radio, 180), (sw/2 - radio, 270)):
        pts += [(cx + radio*math.cos(math.radians(a0 + 90*i/seg)),
                 -sh/2 + radio + radio*math.sin(math.radians(a0 + 90*i/seg))) for i in range(seg + 1)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))])
    uv = me.uv_layers.new()
    for l in me.loops:
        x, y = pts[l.vertex_index]
        uv.data[l.index].uv = (x/sw + 0.5, y/sh + 0.5)
    me.materials.append(mat)
    return enlazar(nombre, me)


pieza(con_esquinas_abajo("Pantalla movil", MSW, mvis*px, 0.1, m_wm), mov, (0, -0.0438, top - BARRA*px - mvis*px/2), (90, 0, 0))
o, h = cabecera("Cabecera movil", MSW, mvis*px, mvis, m_cm, 0.001)
pieza(o, mov, (0, -0.0444, top - BARRA*px - h/2), (90, 0, 0))
pieza(rect_redondeado("Isla", 0.2, 0.052, 0.026, m_negro), mov, (0, -0.0444, top - 0.05), (90, 0, 0))
m_tinta = material("Tinta", "#1A1C18", rough=0.6)
hora = texto("9:41", FUENTE_TEXTO, 0.042, m_tinta, align="CENTER")
pieza(hora, mov, (-MSW/2 + 0.125, -0.0444, top - 0.064), (90, 0, 0))
pieza(rect_redondeado("Bateria", 0.05, 0.023, 0.007, m_tinta), mov, (MSW/2 - 0.125, -0.0444, top - 0.05), (90, 0, 0))
for em in (em_wm, em_cm):
    em.inputs["Strength"].default_value = 1.0
# Atril en cuña donde se apoya el móvil
atril = enlazar("Atril", None)
atril.location, atril.rotation_euler.z = (2.42, -0.35, 0), math.radians(-20)
pieza(rect_redondeado("Peana", 0.98, 0.5, 0.12, m_verde, extrude=0.05, bevel=0.015), atril, (0, 0.05, 0.05))
mov.parent = atril
ang = math.radians(-13)
clave(mov, 150, location=(0, -0.05, 3.6), rotation_euler=(ang, 0, math.radians(150)))
clave(mov, 184, location=(0, -0.05, 0.095), rotation_euler=(ang, 0, 0))
suavizar(mov, "CUBIC", "EASE_OUT")

# --- Marca en la pared ---------------------------------------------------------------
x = 0.0
marca = enlazar("Marca", None)
for i, ch in enumerate("AGROFLOW"):
    o = texto(ch, FUENTE_TITULO, 0.95, m_verde if i < 4 else m_oliva, extrude=0.05, bevel=0.008)
    bpy.context.view_layer.update()
    xx = [p[0] for p in o.bound_box]
    pieza(o, marca, (x - min(xx), 0, 0), (90, 0, 0))
    x += max(xx) - min(xx) + 0.035
o = texto("™", FUENTE_TITULO, 0.28, m_oliva, extrude=0.02)
pieza(o, marca, (x, 0, 0.5), (90, 0, 0))
url = texto("www.agroflowes.com", FUENTE_TEXTO, 0.2, m_verde, extrude=0.02, espacio=1.12)
pieza(url, marca, (0.03, 0, -0.42), (90, 0, 0))
marca.location = (0.75 - x/2, PARED - 0.06, 3.02)

# --- Maceta con olivo joven ------------------------------------------------------------
m_barro = material("Barro", "#B4633F", rough=0.85)
m_hoja = material("Hoja olivo", "#6C8250", rough=0.5)
m_rama = material("Rama", "#6B5540", rough=0.9)
per = [(0.0, 0), (0.30, 0), (0.40, 0.62), (0.45, 0.62), (0.46, 0.76), (0.40, 0.76), (0.38, 0.66), (0, 0.66)]
S = 40
v = [(r*math.cos(2*math.pi*s/S), r*math.sin(2*math.pi*s/S), z) for r, z in per for s in range(S)]
f = [(i*S+s, i*S+(s+1) % S, (i+1)*S+(s+1) % S, (i+1)*S+s) for i in range(len(per)-1) for s in range(S)]
me = bpy.data.meshes.new("Maceta")
me.from_pydata(v, [], f)
me.materials.append(m_barro)
maceta = enlazar("Maceta", me)
maceta.location = (-2.7, 1.3, 0)
hv, hf = [], []


def hoja(p, d, l):
    d = d.normalized()
    lado = d.cross(Vector((0, 0, 1)) + Vector([random.uniform(-.6, .6) for _ in range(3)])).normalized()
    b = len(hv)
    for u, w in ((0, 0.0), (0.3, 0.8), (0.65, 0.9), (1, 0.0)):
        c = p + d*l*u - Vector((0, 0, 0.05*u*u))
        hv.extend([tuple(c - lado*w*l*0.13), tuple(c + lado*w*l*0.13)])
    for i in range(3):
        hf.append((b+2*i, b+2*i+1, b+2*i+3, b+2*i+2))


rc = bpy.data.curves.new("Ramas", "CURVE")
rc.dimensions, rc.bevel_depth = "3D", 0.014


def rama(p, d, l, g, nivel):
    n = 9
    sp = rc.splines.new("POLY")
    sp.points.add(n - 1)
    for i in range(n):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = g * (1 - 0.7*i/n)
        if nivel > 0 or i > 4:
            for s in (-1, 1):
                q = d.cross(Vector((0.3, 0.2, 1))).normalized()*s + d*0.7 + Vector((0, 0, random.uniform(-.3, .5)))
                hoja(p, q, random.uniform(0.2, 0.3))
        if nivel < 2 and i > 2 and i % 2 == nivel % 2:
            a = random.uniform(0, 6.28)
            rama(p.copy(), (d*0.8 + Vector((math.cos(a), math.sin(a), 0.25))*0.8).normalized(), l*0.55, g*0.55, nivel+1)
        d = (d + Vector([random.uniform(-.13, .13) for _ in range(3)]) + Vector((0, 0, 0.03))).normalized()
        p = p + d * l / n


rama(Vector((0, 0, 0.6)), Vector((0.05, 0, 1)), 1.75, 2.0, 0)
rama(Vector((0.05, 0.02, 0.65)), Vector((-0.25, -0.1, 1)).normalized(), 1.35, 1.5, 0)
rc.materials.append(m_rama)
hm = bpy.data.meshes.new("Hojas")
hm.from_pydata(hv, [], hf)
hm.shade_smooth()
hm.materials.append(m_hoja)
ram, hoj = enlazar("Ramas", rc), enlazar("Hojas", hm)
ram.parent = hoj.parent = maceta

# --- Sol de tarde a través de unas ramas (sombras en la pared) ---------------------------
objetivo = enlazar("Centro", None)
objetivo.location = (0.4, 0.6, 0.8)
sd = bpy.data.lights.new("Sol", "SUN")
sd.energy, sd.angle, sd.color = 3.2, math.radians(0.7), lin("#FFEBD2")[:3]
sol = enlazar("Sol", sd)
DS = Vector((-0.62, -0.55, 0.62)).normalized()
sol.rotation_euler = DS.to_track_quat("Z", "Y").to_euler()
follaje = enlazar("Follaje fuera de plano", None)
follaje.location = Vector((0.2, PARED, 2.6)) + DS * 6.0
for k in range(5):
    for datos in (rc, hm):
        o = enlazar("Follaje", datos)
        o.parent = follaje
        o.location = (-2.6 + k*1.35, random.uniform(-.6, .6), random.uniform(-2.2, -0.6)) if datos is rc else prev.location
        o.scale = (1.7,) * 3
        o.rotation_euler = (random.uniform(-.5, .5), random.uniform(0.5, 1.2), k*1.3) if datos is rc else prev.rotation_euler
        o.visible_camera = o.visible_glossy = o.visible_diffuse = False
        prev = o
clave(follaje, 1, rotation_euler=(0, 0, 0))
clave(follaje, 100, rotation_euler=(0.03, 0.035, 0.02))
clave(follaje, 200, rotation_euler=(-0.01, 0.0, -0.02))
clave(follaje, FIN, rotation_euler=(0.03, 0.03, 0.01))
suavizar(follaje)
luz_area("Relleno", (5, -6, 4), 260, "#EAF0E2", 6, objetivo)
luz_area("Borde", (-5, 1.5, 4.5), 130, "#FFFFFF", 2.5, objetivo)
w = bpy.data.worlds.new("Ambiente")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = lin("#DDE6E4")
w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
scene.world = w

# --- Cámara -----------------------------------------------------------------------------
obj, foco = enlazar("Objetivo", None), enlazar("Foco", None)
cd = bpy.data.cameras.new("Camara")
cam = enlazar("Camara", cd)
scene.camera = cam
seguir(cam, obj)
cd.lens = 50
cd.dof.use_dof, cd.dof.focus_object, cd.dof.aperture_fstop = True, foco, 2.0
for f, c, o, fo in (
    (1, (-3.4, -5.4, 2.1), (-0.1, 0.4, 0.75), (0, 0.6, 1.0)),
    (62, (-0.85, -3.75, 1.75), (0.0, 1.0, 1.24), (0, 1.3, 1.3)),
    (150, (0.45, -3.7, 1.7), (0.02, 1.0, 1.23), (0, 1.3, 1.3)),
    (206, (1.75, -10.6, 2.3), (0.35, 0.8, 1.46), (0.9, 0.7, 1.2)),
    (FIN, (1.4, -10.1, 2.25), (0.35, 0.8, 1.47), (0.9, 0.7, 1.2)),
):
    clave(cam, f, location=c)
    clave(obj, f, location=o)
    clave(foco, f, location=fo)
for o in (cam, obj, foco):
    suavizar(o)

renderizar(scene, "landing_3d", 16, "Khronos PBR Neutral")
