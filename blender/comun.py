"""Utilidades compartidas por las escenas de AGROFLOW™."""
import math
import os
import sys

import bpy

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE_TITULO = os.path.join(AQUI, "fonts", "LibreBaskerville-Bold.ttf")
FUENTE_TEXTO = os.path.join(AQUI, "fonts", "Inter-SemiBold.ttf")
SALIDA = os.path.join(AQUI, "salida")
TEX = os.path.join(AQUI, "texturas")

# Colores de la marca (src/index.css)
CREAM = "#F9F8F4"
AGRO_950, AGRO_900, AGRO_700 = "#131A0F", "#222C1A", "#3E4E2C"
AGRO_400, AGRO_300, AGRO_100 = "#7C9761", "#A2B88B", "#E3EAD9"


def lin(h):
    """Hex sRGB -> RGBA lineal."""
    h = h.lstrip("#")
    cs = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in cs], 1.0)


def material(nombre, color, rough=0.4, metal=0.0, coat=0.0, emision=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emision:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emision
    return m


def enlazar(nombre, datos):
    o = bpy.data.objects.new(nombre, datos)
    bpy.context.collection.objects.link(o)
    return o


def curvas_de(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, "fcurves"):
        return list(ad.action.fcurves)
    return [fc for c in ad.action.layers for t in c.strips for b in t.channelbags for fc in b.fcurves]


def suavizar(idb, interp="SINE", easing="EASE_IN_OUT", back=1.2):
    for fc in curvas_de(idb):
        for kp in fc.keyframe_points:
            kp.interpolation, kp.easing = interp, easing
            if interp == "BACK":
                kp.back = back


def clave(obj, f, **valores):
    """Fija propiedades y guarda su clave: clave(o, 10, location=(0,0,0))."""
    for ruta, v in valores.items():
        setattr(obj, ruta, v)
        obj.keyframe_insert(ruta, frame=f)


def seguir(o, objetivo):
    c = o.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = objetivo, "TRACK_NEGATIVE_Z", "UP_Y"


def texto(cuerpo, fuente, tam, mat, extrude=0.0, bevel=0.0, align="LEFT", espacio=1.0):
    """Texto 3D de pie, mirando hacia -Y."""
    c = bpy.data.curves.new(cuerpo, "FONT")
    c.body, c.font = cuerpo, bpy.data.fonts.load(fuente, check_existing=True)
    c.size, c.extrude, c.bevel_depth, c.bevel_resolution = tam, extrude, bevel, 3
    c.align_x, c.space_character = align, espacio
    o = enlazar(cuerpo, c)
    c.materials.append(mat)
    o.rotation_euler.x = math.radians(90)
    return o


def rect_redondeado(nombre, w, h, r, mat, extrude=0.0, bevel=0.0, seg=10):
    """Rectángulo de esquinas redondeadas en el plano XY local, centrado, con UV 0..1."""
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if extrude == 0:
        me = bpy.data.meshes.new(nombre)
        me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))])
        uv = me.uv_layers.new()
        for l in me.loops:
            x, y = pts[l.vertex_index]
            uv.data[l.index].uv = (x / w + 0.5, y / h + 0.5)
        me.materials.append(mat)
        return enlazar(nombre, me)
    c = bpy.data.curves.new(nombre, "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = extrude - bevel, bevel, 4, -bevel
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for p, (x, y) in zip(s.points, pts):
        p.co = (x, y, 0, 1)
    s.use_cyclic_u = True
    c.materials.append(mat)
    return enlazar(nombre, c)


def luz_area(nombre, loc, energia, color, tam, objetivo, **extra):
    d = bpy.data.lights.new(nombre, "AREA")
    d.energy, d.color, d.size = energia, lin(color)[:3], tam
    o = enlazar(nombre, d)
    o.location = loc
    seguir(o, objetivo)
    for k, v in extra.items():
        setattr(o, k, v)
    return o


def renderizar(scene, nombre, muestras, transform, look="None", rebotes=2):
    """Guarda el .blend y renderiza: --frames 1,60 (pruebas), --preview o la animación completa."""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    preview = "--preview" in a
    r, cy = scene.render, scene.cycles
    r.engine, cy.device = "CYCLES", "CPU"
    cy.samples, cy.adaptive_threshold, cy.use_denoising = muestras, 0.05, True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, rebotes, 2
    cy.transmission_bounces, cy.transparent_max_bounces = 2, 4
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4
    r.use_persistent_data = True
    scene.view_settings.view_transform = transform
    scene.view_settings.look = look
    r.resolution_x, r.resolution_y = 1920, 1080
    r.resolution_percentage = 50 if preview else 100
    r.image_settings.file_format = "PNG"
    os.makedirs(SALIDA, exist_ok=True)
    if "--frames" in a:
        for f in a[a.index("--frames") + 1].split(","):
            scene.frame_set(int(f))
            r.filepath = os.path.join(SALIDA, f"{nombre}_prueba_{int(f):03d}.png")
            bpy.ops.render.render(write_still=True)
        return
    if not preview:
        ruta = os.path.join(AQUI, f"{nombre}.blend")
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=ruta)
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()
    carpeta = os.path.join(SALIDA, f"{nombre}{'_preview' if preview else ''}_frames")
    os.makedirs(carpeta, exist_ok=True)
    if preview and "--paso" in a:
        scene.frame_step = int(a[a.index("--paso") + 1])
    # Se puede interrumpir y reanudar: los fotogramas ya hechos se saltan
    r.use_overwrite, r.use_placeholder = False, True
    r.filepath = os.path.join(carpeta, "f_")
    bpy.ops.render.render(animation=True)
