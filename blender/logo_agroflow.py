"""Logo animado AGROFLOW™: el nombre brota de un campo de cultivo al amanecer (16:9, 8 s).

    python3 blender/logo_agroflow.py                  # escena .blend + fotogramas finales
    python3 blender/logo_agroflow.py --frames 1,190   # fotogramas de prueba
    python3 blender/logo_agroflow.py --preview        # media resolución
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *  # noqa: E402,F403

random.seed(7)
FIN = 192
SURCO = 0.62  # separación entre surcos

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, FIN


def altura(x, y):
    """Relieve del terreno: caballones paralelos a Y, más suaves donde se apoya el logo."""
    z = 0.085 * math.cos(2 * math.pi * x / SURCO)
    if -4.6 < y < 2.0 and abs(x) < 6:
        z *= 0.35
    return z + 0.03 * noise.noise((x * 1.7, y * 1.7, 0))


# --- Terreno -----------------------------------------------------------------
xs = np.arange(-45, 45, 0.0775)
ys = np.concatenate([np.arange(-34, 4, 0.12), np.arange(4, 95, 0.8)])
nx, ny = len(xs), len(ys)
verts = [(x, y, altura(x, y)) for y in ys for x in xs]
caras = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
me = bpy.data.meshes.new("Tierra")
me.from_pydata(verts, [], caras)
me.shade_smooth()
m_tierra = material("Tierra", "#4A3423", rough=0.95)
nt = m_tierra.node_tree
bsdf = nt.nodes["Principled BSDF"]
geo = nt.nodes.new("ShaderNodeNewGeometry")
rui = nt.nodes.new("ShaderNodeTexNoise")
rui.inputs["Scale"].default_value, rui.inputs["Detail"].default_value = 9, 8
rui.inputs["Roughness"].default_value = 0.7
nt.links.new(geo.outputs["Position"], rui.inputs["Vector"])
rampa = nt.nodes.new("ShaderNodeValToRGB")
rampa.color_ramp.elements[0].position, rampa.color_ramp.elements[0].color = 0.3, lin("#2A1C12")
rampa.color_ramp.elements[1].position, rampa.color_ramp.elements[1].color = 0.72, lin("#6B4C33")
nt.links.new(rui.outputs[0], rampa.inputs[0])
nt.links.new(rampa.outputs[0], bsdf.inputs["Base Color"])
bump = nt.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.9, 0.05
nt.links.new(rui.outputs[0], bump.inputs["Height"])
nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
me.materials.append(m_tierra)
enlazar("Tierra", me)

# --- Plántulas: 4 variantes repartidas con Geometry Nodes ----------------------
m_hoja = material("Hoja", "#3F6429", rough=0.45)
nt = m_hoja.node_tree
trans = nt.nodes.new("ShaderNodeBsdfTranslucent")
trans.inputs[0].default_value = lin("#86A83C")
mez = nt.nodes.new("ShaderNodeMixShader")
mez.inputs[0].default_value = 0.35
nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mez.inputs[1])
nt.links.new(trans.outputs[0], mez.inputs[2])
nt.links.new(mez.outputs[0], nt.nodes["Material Output"].inputs["Surface"])

col_plantas = bpy.data.collections.new("Plantulas")
for k in range(4):
    v, c = [], []
    n = 7 + k
    for h in range(n):
        ang = h * 2.4 + random.uniform(-0.3, 0.3)
        lar = random.uniform(0.75, 1.1)
        sube = random.uniform(0.55, 1.15)
        anc = random.uniform(0.09, 0.14)
        b0 = len(v)
        T = 6
        for t in range(T + 1):
            u = t / T
            r = lar * 0.5 * u
            z = sube * (u - 0.42 * u * u * lar)
            w = anc * math.sin(math.pi * (0.12 + 0.88 * u)) ** 0.8 if t < T else 0.004
            for s in (-1, 0, 1):  # nervio central hundido
                v.append((r*math.cos(ang) - s*w*math.sin(ang), r*math.sin(ang) + s*w*math.cos(ang),
                          z + (0.03 if s else 0)))
        for t in range(T):
            for s in range(2):
                a = b0 + t*3 + s
                c.append((a, a+1, a+4, a+3))
    pm = bpy.data.meshes.new(f"Plantula{k}")
    pm.from_pydata(v, [], c)
    pm.shade_smooth()
    pm.materials.append(m_hoja)
    col_plantas.objects.link(bpy.data.objects.new(f"Plantula{k}", pm))

pts, nace, esc, giro, var = [], [], [], [], []
for i in range(-70, 71):
    x0 = i * SURCO
    y = -33.0
    while y < 75:
        y += random.uniform(0.17, 0.27) * (1 if y < 25 else 1.7)
        if abs(x0) > 4.5 + (y + 33) * 0.52:
            continue
        e = random.uniform(0.30, 0.44)
        # Bancal despejado para el logo, con plantas pequeñas en el borde
        dx, dy = abs(x0) - 5.6, max(-4.3 - y, y - 1.5)
        d = max(dx, dy)
        if d < 0:
            continue
        x = x0 + random.uniform(-0.05, 0.05)
        pts.append((x, y, altura(x, y) - 0.01))
        nace.append(2 + (y + 33) * 2.0 * (1 if y < 5 else 0.55) + (0 if y < 5 else 4) + random.uniform(-5, 5))
        esc.append(e * min(1, 0.55 + d * 0.35))
        giro.append(random.uniform(0, 6.28))
        var.append(random.randrange(4))
print("Plantas:", len(pts))
pm = bpy.data.meshes.new("Siembra")
pm.from_pydata(pts, [], [])
for n_, t_, d_ in (("nace", "FLOAT", nace), ("esc", "FLOAT", esc), ("giro", "FLOAT", giro), ("var", "INT", var)):
    pm.attributes.new(n_, t_, "POINT").data.foreach_set("value", d_)
siembra = enlazar("Siembra", pm)

gn = bpy.data.node_groups.new("Cultivo", "GeometryNodeTree")
gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N, L = gn.nodes, gn.links


def attr(nombre, tipo="FLOAT"):
    a = N.new("GeometryNodeInputNamedAttribute")
    a.data_type = tipo
    a.inputs["Name"].default_value = nombre
    return a.outputs["Attribute"]


def mate(op, a, b):
    m = N.new("ShaderNodeMath")
    m.operation = op
    for s, val in zip(m.inputs, (a, b)):
        if isinstance(val, (int, float)):
            s.default_value = val
        else:
            L.new(val, s)
    return m.outputs[0]


ent, sal = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
cuadro = N.new("GeometryNodeInputSceneTime").outputs["Frame"]
crece = N.new("ShaderNodeMapRange")
crece.interpolation_type = "SMOOTHERSTEP"
crece.inputs["From Max"].default_value = 26
L.new(mate("SUBTRACT", cuadro, attr("nace")), crece.inputs["Value"])
escala = mate("MULTIPLY", attr("esc"), crece.outputs["Result"])
viento = mate("MULTIPLY", N.new("ShaderNodeMath").outputs[0], 0)
pos = N.new("ShaderNodeSeparateXYZ")
L.new(N.new("GeometryNodeInputPosition").outputs[0], pos.inputs[0])
fase = mate("ADD", mate("MULTIPLY", cuadro, 0.09), mate("MULTIPLY", pos.outputs["X"], 0.8))
viento = mate("MULTIPLY", mate("SINE", mate("ADD", fase, mate("MULTIPLY", pos.outputs["Y"], 0.35)), 0), 0.09)
rot = N.new("ShaderNodeCombineXYZ")
L.new(viento, rot.inputs["X"])
L.new(attr("giro"), rot.inputs["Z"])
info = N.new("GeometryNodeCollectionInfo")
info.inputs["Collection"].default_value = col_plantas
info.inputs["Separate Children"].default_value = True
info.inputs["Reset Children"].default_value = True
inst = N.new("GeometryNodeInstanceOnPoints")
L.new(ent.outputs[0], inst.inputs["Points"])
L.new(info.outputs[0], inst.inputs["Instance"])
inst.inputs["Pick Instance"].default_value = True
L.new(attr("var", "INT"), inst.inputs["Instance Index"])
L.new(rot.outputs[0], inst.inputs["Rotation"])
L.new(escala, inst.inputs["Scale"])
L.new(inst.outputs[0], sal.inputs[0])
siembra.modifiers.new("Cultivo", "NODES").node_group = gn

# --- Colinas en la bruma -------------------------------------------------------
for k, (dist, alto, color) in enumerate(((100, 7, "#4E5A3C"), (140, 13, "#76775A"), (190, 21, "#A08A6C"))):
    v, c = [], []
    for i in range(161):
        x = (i - 80) * dist / 55
        h = alto * (0.45 + 0.75 * noise.noise((x / dist * 2.6 + k * 9.3, k * 4.1, 0.5)))
        v += [(x, dist, -4), (x, dist, max(h, 0.6))]
        if i:
            c.append((2*i-2, 2*i, 2*i+1, 2*i-1))
    m = bpy.data.materials.new(f"Colina{k}")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    em, ou = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    em.inputs[0].default_value, em.inputs[1].default_value = lin(color), 0.8
    m.node_tree.links.new(em.outputs[0], ou.inputs[0])
    # Bruma: el pie de cada colina se funde con la luz del horizonte
    g, sz = m.node_tree.nodes.new("ShaderNodeNewGeometry"), m.node_tree.nodes.new("ShaderNodeSeparateXYZ")
    rp = m.node_tree.nodes.new("ShaderNodeValToRGB")
    mr = m.node_tree.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = alto * 1.1
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = lin("#DDB27C"), lin(color)
    m.node_tree.links.new(g.outputs["Position"], sz.inputs[0])
    m.node_tree.links.new(sz.outputs["Z"], mr.inputs[0])
    m.node_tree.links.new(mr.outputs[0], rp.inputs[0])
    m.node_tree.links.new(rp.outputs[0], em.inputs[0])
    hm = bpy.data.meshes.new(f"Colina{k}")
    hm.from_pydata(v, [], c)
    hm.materials.append(m)
    enlazar(f"Colina{k}", hm)

# --- Logo ----------------------------------------------------------------------
m_crema = material("Crema", CREAM, rough=0.3, coat=0.4)
m_flow = material("Verde FLOW", "#BFE07F", rough=0.3, coat=0.4)
m_badge = material("Oliva", AGRO_900, rough=0.28, coat=0.7)
TAM, SUELO = 1.42, 0.05
letras, x = [], 0.0
for i, ch in enumerate("AGROFLOW"):
    o = texto(ch, FUENTE_TITULO, TAM, m_crema if i < 4 else m_flow, extrude=0.13, bevel=0.018)
    bpy.context.view_layer.update()
    xx = [p[0] for p in o.bound_box]
    o.location.x = x - min(xx)
    x += max(xx) - min(xx) + (0.05 if ch != "F" else 0.03)
    letras.append(o)
CAP = max(p[1] for p in letras[0].bound_box)
INS, HUECO = 1.16, 0.38
total = INS + HUECO + x + 0.42
x_badge = -total / 2 + INS / 2
for o in letras:
    o.location.x += -total / 2 + INS + HUECO
fin_x = -total / 2 + INS + HUECO + x
tm = texto("™", FUENTE_TITULO, 0.42, m_flow, extrude=0.04, bevel=0.006)
bpy.context.view_layer.update()
tm.location = (fin_x + 0.03, 0, SUELO + CAP - max(p[1] for p in tm.bound_box))

badge = rect_redondeado("Insignia", INS, INS, 0.26, m_badge, extrude=0.17, bevel=0.035)
badge.rotation_euler.x = math.radians(90)
af = texto("AF", FUENTE_TEXTO, 0.66, m_crema, extrude=0.03, bevel=0.006)
bpy.context.view_layer.update()
bb = af.bound_box
af.rotation_euler = (0, 0, 0)
af.location = (-(min(p[0] for p in bb) + max(p[0] for p in bb)) / 2,
               -(min(p[1] for p in bb) + max(p[1] for p in bb)) / 2, 0.19)
af.parent = badge

lema = texto("INGENIERÍA COMERCIAL PARA EMPRESAS AGRÍCOLAS", FUENTE_TEXTO, 0.25, m_crema,
             extrude=0.018, bevel=0.003, align="CENTER", espacio=1.16)

# --- Animación: insignia y letras brotan de la tierra ----------------------------
brotes = [(badge, 66, x_badge, SUELO + INS / 2, INS)] + \
         [(o, 74 + i * 5, o.location.x, SUELO, 1.2) for i, o in enumerate(letras)]
for o, f0, ox, oz, h in brotes:
    clave(o, f0, location=(ox, 0, oz - h - 0.25))
    clave(o, f0 + 24, location=(ox, 0, oz))
    suavizar(o, "BACK", "EASE_OUT", 1.3)
clave(tm, 126, scale=(0, 0, 0))
clave(tm, 138, scale=(1, 1, 1))
suavizar(tm, "BACK", "EASE_OUT", 1.6)
clave(lema, 122, location=(0, -2.7, -0.42))
clave(lema, 146, location=(0, -2.7, 0.07))
suavizar(lema, "CUBIC", "EASE_OUT")

# Terrones que saltan al brotar cada pieza (parábola)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(0, 0, -5))
terron = bpy.context.active_object
for vv in terron.data.vertices:
    vv.co *= 0.8 + 0.45 * random.random()
terron.data.materials.append(m_tierra)
for o, f0, ox, oz, h in brotes:
    ancho = 0.55 if o is not badge else 0.5
    cx = ox + (0.45 if o is not badge else 0)
    for _ in range(16):
        t = enlazar("Terron", terron.data)
        r = random.uniform(0.012, 0.045)
        t.scale = (r, r, r)
        p = Vector((cx + random.uniform(-ancho, ancho), random.uniform(-0.3, 0.1), 0))
        vel = Vector((random.uniform(-0.9, 0.9), random.uniform(-1.5, -0.2), random.uniform(1.2, 3.2)))
        t0 = f0 + random.uniform(1, 7)
        T = 2 * vel.z / 9.8
        clave(t, t0 - 1, location=p - Vector((0, 0, 0.3)))
        for k in range(9):
            s = T * k / 8
            q = p + vel * s
            q.z = vel.z * s - 4.9 * s * s
            clave(t, t0 + s * 24, location=q)
        clave(t, t0 + T * 24 + 1, location=(q.x, q.y, altura(q.x, q.y) + r * 0.4))
        suavizar(t, "LINEAR")

# Polen a contraluz
m_polen = material("Polen", "#FFE2A8", emision=3)
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.007, location=(0, 0, -5))
polen = bpy.context.active_object
polen.data.materials.append(m_polen)
for _ in range(70):
    p = enlazar("Polen", polen.data)
    a = Vector((random.uniform(-7, 7), random.uniform(-26, 3), random.uniform(0.4, 3.4)))
    clave(p, 1, location=a)
    clave(p, FIN, location=a + Vector((random.uniform(0.4, 1.6), random.uniform(-0.6, 0.6), random.uniform(-0.2, 0.7))))
    suavizar(p, "LINEAR")

# --- Cámara: vuelo bajo entre surcos que se eleva hasta el plano del logo ----------
obj = enlazar("Objetivo", None)
foco = enlazar("Foco", None)
cd = bpy.data.cameras.new("Camara")
cam = enlazar("Camara", cd)
scene.camera = cam
seguir(cam, obj)
cd.lens = 42
cd.dof.use_dof, cd.dof.focus_object, cd.dof.aperture_fstop = True, foco, 1.1
clave(cam, 1, location=(-0.31, -31, 0.62))
clave(cam, 118, location=(0, -13.6, 2.35))
clave(cam, FIN, location=(0, -12.9, 2.3))
clave(obj, 1, location=(0.6, -20, 0.55))
clave(obj, 118, location=(0, 0, 0.98))
clave(obj, FIN, location=(0, 0, 0.95))
clave(foco, 1, location=(0, -28.3, 0.4))
clave(foco, 70, location=(0, -12, 0.4))
clave(foco, 104, location=(0, -0.4, 0.5))
for o in (cam, obj, foco):
    suavizar(o)

# --- Luz de amanecer -----------------------------------------------------------
DIR_SOL = Vector((-0.31, 1, 0.10)).normalized()
sd = bpy.data.lights.new("Sol", "SUN")
sd.color, sd.angle = lin("#FFC27A")[:3], math.radians(1.5)
sol = enlazar("Sol", sd)
sol.rotation_euler = Vector(DIR_SOL + Vector((0, 0, 0.12))).to_track_quat("Z", "Y").to_euler()
sd.energy = 2.0
sd.keyframe_insert("energy", frame=1)
sd.energy = 5.5
sd.keyframe_insert("energy", frame=120)
suavizar(sd)
luz_logo = bpy.data.collections.new("Luz solo para el logo")
for o in [badge, af, tm, lema, *letras]:
    luz_logo.objects.link(o)
clave_logo = luz_area("Clave del logo", (-5, -12, 5), 1500, "#FFF3DF", 4, foco)
clave_logo.light_linking.receiver_collection = luz_logo
luz_area("Principal", (-7, -11, 6), 900, "#FFE9CC", 5, foco)
luz_area("Relleno", (8, -9, 3.5), 350, "#DCE8D8", 6, foco)

w = bpy.data.worlds.new("Amanecer")
w.use_nodes = True
scene.world = w
nt = w.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
cielo = nt.nodes.new("ShaderNodeValToRGB")
cr = cielo.color_ramp
cr.elements[0].position, cr.elements[0].color = 0.0, lin("#FFB45E")
cr.elements[1].position, cr.elements[1].color = 0.9, lin("#3F7391")
for p_, c_ in ((0.09, "#FFD08A"), (0.22, "#CFD6B4"), (0.45, "#7FAAB0")):
    cr.elements.new(p_).color = lin(c_)
nt.links.new(sep.outputs["Z"], cielo.inputs[0])
dot = nt.nodes.new("ShaderNodeVectorMath")
dot.operation = "DOT_PRODUCT"
dot.inputs[1].default_value = DIR_SOL
nt.links.new(tc.outputs["Generated"], dot.inputs[0])


def halo(exp, fuerza, color, previo):
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    mx.inputs[1].default_value = 0
    nt.links.new(dot.outputs["Value"], mx.inputs[0])
    nt.links.new(mx.outputs[0], pw.inputs[0])
    pw.inputs[1].default_value = exp
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs[0].default_value = [c * fuerza for c in lin(color)[:3]]
    nt.links.new(pw.outputs[0], sc.inputs["Scale"])
    ad = nt.nodes.new("ShaderNodeVectorMath")
    nt.links.new(previo, ad.inputs[0])
    nt.links.new(sc.outputs[0], ad.inputs[1])
    return ad.outputs[0]


col = halo(60, 0.9, "#FFC27A", cielo.outputs[0])
col = halo(2500, 9, "#FFE3B0", col)
nt.links.new(col, bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.55
bg.inputs["Strength"].keyframe_insert("default_value", frame=1)
bg.inputs["Strength"].default_value = 0.9
bg.inputs["Strength"].keyframe_insert("default_value", frame=120)

scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.35
renderizar(scene, "logo_agroflow", 16, "AgX", "AgX - Medium High Contrast", rebotes=1)
