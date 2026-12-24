"""Los planos del vídeo 2: cámara, luz y actuación. Uso: python planos.py <placa|capa|todo|foto> <plano> [t...]"""
import sys, os, time, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix, noise
from reparto import *; import finca as F, cielos, cv2
OUT = os.environ.get('SALIDA', os.path.join(HERE, 'out')); FPS = 15
ss = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(min(max((t - a) / (b - a), 0), 1))
lerp = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
wob = lambda t, s, f=.5: noise.noise((t * f, s * 7.3, 1.7))
blink = lambda t, *at: max([max(0, 1 - abs(t - a) / .10) for a in at] + [0])
#        ini   fin    alto  dist  az   ojos lente(no) alt  sol(elev,az) quién
CUTS = dict(
  A1=dict(t=(0, 2.5), H=2.75, d=6.5, az=8, f=.47, hc=1.35, sol=(13, 54), hz=(0.8, 0.66, 0.52), dof=0, st=.20, luz=1.7),
  A2=dict(t=(2.5, 4.6), H=.80, d=2.3, az=22, f=.535, hc=1.52, sol=(15, 54), hz=(0.8, 0.66, 0.52), dof=4.5, st=.20, luz=1.5),
  B1=dict(t=(4.6, 7.5), H=1.85, d=4.2, az=-14, f=.47, hc=1.35, sol=(26, 48), hz=(0.66, 0.74, 0.8), dof=9),
  B2=dict(t=(7.5, 10.6), H=1.22, d=3.2, az=24, f=.50, hc=1.45, sol=(30, 58), hz=(0.66, 0.74, 0.8), dof=6.5),
  B3=dict(t=(10.6, 13.0), H=.74, d=2.2, az=30, f=.535, hc=1.53, sol=(30, 58), hz=(0.66, 0.74, 0.8), dof=5),
  C1=dict(t=(13.0, 15.5), H=2.45, d=6, az=-10, f=.48, hc=1.3, sol=(20, 40), hz=(0.7, 0.74, 0.78), dof=0),
  C2=dict(t=(15.5, 16.8), H=1.0, d=2.8, az=-28, f=.50, hc=1.5, sol=(13, -55), hz=(0.74, 0.68, 0.62), dof=6),
  C3=dict(t=(16.8, 18.0), H=.68, d=2.1, az=14, f=.49, hc=1.52, sol=(12, -6), hz=(0.74, 0.68, 0.62), dof=4.5),
  D1=dict(t=(18.0, 20.2), H=2.5, d=7, az=0, f=.47, hc=1.35, sol=(28, -42), hz=(0.66, 0.74, 0.8), dof=9, sujeto=(0, 0)),
  D2=dict(t=(20.2, 21.3), H=.78, d=2.3, az=-18, f=.535, hc=1.52, sol=(28, -50), hz=(0.66, 0.74, 0.8), dof=5),
  MANOS=dict(t=(21.3, 22.5), H=.36, d=2, az=0, f=-1.10, hc=1.06, sol=(30, -30), hz=(.78, .76, .70), dof=0),
  D3=dict(t=(21.3, 22.5), H=2.05, d=4.6, az=0, f=.47, hc=1.35, sol=(30, -30), hz=(0.66, 0.74, 0.8), dof=9, sujeto=(.05, 0)),
  D4=dict(t=(22.5, 23.7), H=1.15, d=2.9, az=60, f=.505, hc=1.52, sol=(30, 5), hz=(0.66, 0.74, 0.8), dof=5.6, sujeto=(-.34, 0)),
  F=dict(t=(28.2, 36.1), H=2.9, d=5.5, az=180, f=.665, hc=1.35, sol=(6, 4), hz=(1.0, 0.6, 0.32), dof=0, st=.15, luz=1.15),
)
def base_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); W = F.finca(); S = bpy.context.scene; r = S.render
    r.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.use_denoising = True; c.max_bounces = 5; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4; r.use_persistent_data = True; c.caustics_reflective = c.caustics_refractive = False
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .55
    ca = bpy.data.cameras.new('c'); W['cam'] = bpy.data.objects.new('c', ca); S.collection.objects.link(W['cam']); S.camera = W['cam']; ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.clip_end = 3000; ca.clip_start = .05
    a = W["a"] = antonio(); c = W['c'] = comercial(); W['tel'], W['pant'], W['pb'], W['pnt'] = movil(); W['pb'].inputs['Emission Color'].default_value = (.55, .75, .60, 1)
    pant_tex(W); m, _, b = mat('mostaza', Roughness=.55); b.inputs['Base Color'].default_value = (.62, .33, .03, 1); W['carp'] = box('carpeta', (.235, .022, .32), m, .003); W['toma'], W['vol'], _ = F.toma((-.06, -.50))
    return W
def pant_tex(W):
    """Pantalla sin texto: conversación con el último mensaje sin respuesta."""
    import numpy as np; w, h = 180, 390; im = np.zeros((h, w, 4), 'f4'); im[..., 3] = 1; im[:] = (.86, .90, .84, 1); im[h - 46:, :] = (.05, .28, .18, 1)
    def r(x, y, a, b, c): im[h - y - b:h - y, x:x + a] = (*c, 1)
    for x, y, a, b, c in [(12, 62, 104, 34, (1, 1, 1)), (64, 106, 104, 46, (.72, .90, .66)), (12, 162, 92, 30, (1, 1, 1)), (76, 214, 92, 34, (.72, .90, .66)), (54, 262, 114, 34, (.72, .90, .66))]:
        r(x, y, a, b, c)
        for k in range(b // 14): r(x + 8, y + 8 + k * 12, a - 20 - k * 22, 5, (.35, .4, .38))
    i = bpy.data.images.new('pant', w, h); i.pixels.foreach_set(im.ravel()); i.pack(); n = W['pnt'].nodes.new('ShaderNodeTexImage'); n.image = i; W['pnt'].links.new(n.outputs[0], W['pb'].inputs['Emission Color']); W['pb'].inputs['Emission Strength'].default_value = 1.1

def vis(o, on):
    o.hide_render = not on
    for c in o.children_recursive: c.hide_render = not on
def camara(W, P, who):
    e = who.H['eye_l'].z; H, d = P['H'], P['d']; az = math.radians(P['az']); X, Y = P.get('sujeto', (0, 0)); cam = W['cam']; c = cam.data
    cam.location = (X + math.sin(az) * d, Y - math.cos(az) * d, P['hc']); cam.rotation_euler = (math.pi / 2, 0, az); c.lens = 36 * d / H; c.shift_y = (e - P['hc']) / H - .5 + P['f']; c.shift_x = P.get('sx', 0)
    c.dof.use_dof = bool(P['dof']); c.dof.focus_distance = d - .1; c.dof.aperture_fstop = P['dof'] or 8
def stand(p, sway=0, t=0, w=.115, drop=.012, yaw=0):
    """Postura de pie con peso y respiración."""
    br = math.sin(t * 1.9 + len(p.name)); p.solve(Matrix.Translation((sway, 0, -drop)))
    for sd, sg in (('l', 1), ('r', -1)): a = p.H['foot_' + sd]; p.foot(sd, (sg * w, a.y + (.03 if sg > 0 else -.02), a.z), 0, sg * 9)
    p.rot('spine_01', 1.0 + br * .3, 0, 0); p.rot('spine_03', -.8 + br * .7, 0, 0)
def tel_en(W, p, sd, along=.070, out=.017, up=(0, 0, 1), rise=.030):
    """Móvil sobre la palma con el lado largo hacia `up` (espacio del personaje); asoma `rise` por encima de los dedos."""
    D = p.D('hand_' + sd); H = p.H; f0 = (H['middle_01_' + sd] - H['hand_' + sd]).normalized(); s0 = H['index_01_' + sd] - H['pinky_01_' + sd]; p0 = f0.cross(s0).normalized(); p0 = -p0 if p0.z > 0 else p0
    R = D.to_3x3(); n = (R @ p0).normalized(); Z = Vector(up); Z = (Z - n * Z.dot(n)).normalized(); Y = -n; Xx = Y.cross(Z); M4 = Matrix((Xx, Y, Z)).transposed().to_4x4(); c = D @ H['hand_' + sd] + (R @ f0) * along + n * out + Z * rise
    W['tel'].matrix_world = p.world @ (Matrix.Translation(c) @ M4)
HOLD = (.75, .62, .66, .7, .75)
def mira_movil(W, p, k, t, tilt=0):
    """Móvil en la mano derecha: k=1 a la altura del pecho mirándolo; k=0 brazo abajo."""
    e = p.H['eye_l']; up = Vector((-.115, -.33, e.z - .37)); dn = Vector((-.30, -.02, p.H['hand_r'].z - .16)); pos = dn.lerp(up, k) + Vector((0, -.12 * math.sin(k * math.pi), 0)); f = Vector((.0, -.2, -1)).lerp(Vector((.80, -.22, .62)), k); q = Vector((1, .1, 0)).lerp(Vector((.10, .86, .50)), k)
    p.hand('r', pos, f, q, (-.5, .5, -1), HOLD); p.hand('l', (.29, -.03 + .006 * wob(t, 3), p.H['hand_l'].z - .165), (0, -.15, -1), (-1, .15, 0), (.4, .8, -.4), (.2, .28, .34, .4, .45))
def reposo(p, t, sds='lr', out=.29):
    for sd in sds: sg = 1 if sd == 'l' else -1; p.hand(sd, (sg * out, -.03 + .006 * wob(t, 3 + sg), p.H['hand_l'].z - .165), (0, -.15, -1), (-sg, .15, 0), (sg * .4, .8, -.4), (.2, .28, .34, .4, .45))
def cabeza(p, x=0, y=0, z=0): p.rot('neck_01', x * .4, y * .4, z * .4); p.rot('head', x * .6, y * .6, z * .6)

def actua(W, k, t):
    """Pose del plano k en el instante t (tiempo del vídeo)."""
    a, c = W['a'], W['c']; a.begin(); c.begin(); P = CUTS[k]; u = t - P['t'][0]; aw = cw = Matrix.Identity(4); A_ = C_ = False; tel = False; carp = None; m = lambda: None
    n = lambda s, amp, f=.5: wob(t, s, f) * amp
    if k in ('A1', 'A2'):
        A_ = tel = True; dn = ss(3.1, 3.9, t); stand(a, .01, t); sus = math.sin(ss(3.7, 4.6, t) * math.pi); a.rot('spine_03', -2.5 * sus, 0, 0)
        cabeza(a, 14 * (1 - dn) - 3 * dn + n(1, 2), n(2, 2), -4 * (1 - dn) + 16 * dn + n(3, 3)); a.look(-2 * (1 - dn) + 6 * dn, -20 * (1 - dn) + 1 * dn); a.face = dict(triste=.35 + .25 * dn, cenio=.45 * (1 - dn * .5), aprieta=.5 * sus, parpado=max(blink(t, 1.1, 3.15, 4.2), .12 + .25 * sus)); mira_movil(W, a, 1 - dn * .55, t)
    elif k == 'B1':
        A_ = True; stand(a, 0, t); gir = -28 * math.sin(ss(.2, 1.3, u) * math.pi * 1.0) + n(5, 2, 1); no = math.sin((u - 1.5) * 7.5) * 9 * ss(1.4, 1.7, u) * (1 - ss(2.5, 2.8, u)); a.rot('spine_01', 9, 0, 0); a.rot('spine_02', 6, 0, 0); a.rot('spine_03', 4, 0, gir * .12)
        cabeza(a, 3 - 9 * ss(1.3, 1.8, u), n(2, 2), no); a.look(0, -16); a.face = dict(cenio=.7, triste=.25, aprieta=.6 * (1 - ss(1.2, 1.6, u)), parpado=max(blink(t, 5.5, 6.4), .15)); W['vol'].rotation_euler = (0, 0, math.radians(gir))
        z = F.ground_h(-.06, -.5) + 1.03
        for sd, a0 in (('l', 20), ('r', 160)): g = math.radians(a0 + gir); sg = 1 if sd == 'l' else -1; q = Vector((-.06 + math.cos(g) * .115, -.5 + math.sin(g) * .115, z)); a.hand(sd, q + Vector((sg * .035, .085, .045)), (-sg * .35, -.9, -.30), (0, -.25, -1), (sg * 1, .3, -.55), (.7, .85, .85, .85, .85))
    elif k in ('B2', 'B3'):
        A_ = tel = True; stand(a, .012 * math.sin(t * 1.3), t); fel = ss(10.75, 11.4, t); hab = 1 - ss(10.2, 10.5, t); nod = math.sin((t - 11.1) * 9) * 6 * ss(11.05, 11.2, t) * (1 - ss(12.0, 12.2, t)); e = a.H['eye_l']
        cabeza(a, 1 + nod + n(1, 4, .8), 6 + n(2, 3), 8 + n(3, 9, .6)); a.look(6 + n(4, 14, .7), n(5, 6)); H = a.D('head')
        ear = H @ Vector((-.112, a.H['head'].y - .040, e.z - .125)); R = H.to_3x3(); a.hand('r', ear, R @ Vector((.10, .30, 1)), R @ Vector((1, .10, -.08)), (-.45, -.25, -1), (.5, .85, .9, .95, 1.0))
        g = hab * (.5 + .5 * math.sin(t * 4.1)) ; lz = a.H['hand_l'].z
        a.hand('l', (.27 - .06 * g, -.25 - .07 * g + n(8, .03, .9), lz + .07 + .09 * g), (-.62, -.62, .10 + .30 * g), (-.30, -.10, .95), (.8, .5, -.8), [(4 + 6 * x, 10 + 8 * x, 12) if i == 0 else (y0 * (1 - .45 * x), y1 * (1 - .3 * x), y2) for x in (g,) for i, (y0, y1, y2) in enumerate(((0, 0, 0), (10, 20, 9), (17, 25, 11), (23, 28, 13), (28, 30, 14)))])
        v = hab * max(0, math.sin(t * 13.5) * .6 + wob(t, 9, 7) * .9 + .25); a.face = dict(abre=min(v, 1) * .40, o=hab * max(0, wob(t, 10, 4)) * .55, e=hab * max(0, wob(t, 11, 5)) * .25, sonrisa=.40 * hab + .8 * fel, sorpresa=hab * (.16 + .30 * max(0, wob(t, 12, 1.2) * 2)), parpado=max(blink(t, 8.2, 9.6, 11.0, 12.3), .08)); a.rot('spine_03', 0, 0, n(13, 5))
    elif k == 'C1':
        A_ = tel = True; stand(a, 0, t); lv = [ss(.05, .35, u) * (1 - ss(.75, 1.0, u)), ss(1.15, 1.45, u) * (1 - ss(1.95, 2.25, u))]; K = sum(lv); sad = ss(0, 2.5, u); a.rot('spine_02', 5 * sad, 0, 0); a.rot('spine_03', 6 * sad, 0, 0)
        cabeza(a, 3 + 12 * K + 6 * sad, 0, 3 + n(3, 6, 1)); a.look(0, -12 * K); a.face = dict(triste=.3 + .6 * sad, cenio=.4 * K, parpado=.15); mira_movil(W, a, K, t)
    elif k in ('C2', 'C3'):
        A_ = tel = True; stand(a, 0, t); dn = ss(16.55, 17.15, t); a.rot('spine_02', 5, 0, 0); a.rot('spine_03', 6 + 3 * dn, 0, 0); no = math.sin((t - 17.0) * 6.2) * 6 * ss(16.95, 17.2, t) * (1 - ss(17.7, 18, t))
        cabeza(a, 5 - 6 * dn + n(1, 2), 2, -4 + no + n(3, 3)); a.look(-2 + 5 * dn, -20 + 9 * dn); a.face = dict(triste=.95, cenio=.25, aprieta=.35 * dn, parpado=max(blink(t, 16.1, 17.35), .22 + .1 * dn)); mira_movil(W, a, 1 - dn * .6, t)
    elif k == 'D1':
        C_ = True; v = 1.32; y = 3.3 - v * u; w = 2 * math.pi * .93; ph = u * w; bob = .012 * math.cos(2 * ph); c.solve(Matrix.Translation((.014 * math.sin(ph), 0, -.030 + bob)) @ Matrix.Rotation(math.radians(3.5), 4, 'X')); L = v / .93 / 4
        for sd, o in (('l', 0), ('r', math.pi)):
            q = (ph + o) % (2 * math.pi); r = c.H['foot_' + sd]; sg = 1 if sd == 'l' else -1; s = q / (2 * math.pi)
            if s < .6: x = s / .6; fy = -L * 1.2 + 2 * L * 1.2 * x; fz = .05 * max(0, (x - .72) / .28) ** 1.5; pt = -16 * max(0, 1 - x * 5) + 34 * max(0, (x - .72) / .28)
            else: x = (s - .6) / .4; e = x * x * (3 - 2 * x); fy = L * 1.2 - 2 * L * 1.2 * e; fz = .05 * (1 - x) + .11 * math.sin(x * math.pi); pt = 34 * (1 - x) ** 1.5 - 16 * x ** 2
            c.foot(sd, (sg * .075, r.y + fy, r.z + fz), pt, sg * 5)
        sw = math.cos(ph); c.rot('spine_01', 0, 0, 5 * sw); c.rot('spine_03', 0, 0, -9 * sw); cabeza(c, -2, 0, 4 * sw + n(3, 3)); c.look(0, -2)
        hz = c.H['hand_l'].z - .15; c.hand('r', (-.27, -.05 - .20 * sw, hz + .05 * abs(sw)), (0, -.3 - .2 * sw, -1), (1, .1, 0), (-.4, .9, -.3), (.2, .3, .35, .4, .45)); c.hand('l', (.215, -.17 + .02 * sw, hz + .19), (-.25, -.75, -.62), (-1, 0, .1), (.5, .9, -.5), (.3, .75, .75, .8, .8)); carp = 'l'
        c.face = dict(sonrisa=.55, parpado=blink(t, 18.9, 19.7)); cw = Matrix.Translation((.05, y, F.ground_h(.05, y)))
    elif k == 'D2':
        A_ = True; stand(a, 0, t); s = ss(.05, .3, u); f = ss(.55, .95, u); cabeza(a, 14 - 16 * s, 3 * f, -12 + 16 * s + n(3, 2)); a.look(4 * s, -8 + 8 * s); a.face = dict(sorpresa=.9 * s * (1 - f * .8), abre=.45 * s * (1 - f), sonrisa=.75 * f, triste=.7 * (1 - s), parpado=blink(t, 20.75)); reposo(a, t)
    elif k in ('D3', 'D4', 'MANOS'):
        A_ = C_ = True; gap = .43; aw = Matrix.Translation((-gap, 0, 0)) @ Matrix.Rotation(math.radians(90 - 14), 4, 'Z'); cw = Matrix.Translation((gap, 0, 0)) @ Matrix.Rotation(math.radians(-90 + 14), 4, 'Z')
        r = ss(-.1, .42, u) if k == 'D3' else 1; sh = math.sin((t - 21.75) * 11) * .028 * ss(21.75, 21.9, t) * (1 - .45 * ss(23.0, 23.6, t)); zc = 1.04 + sh
        for p, wm, sg in ((a, aw, 1), (c, cw, -1)):
            stand(p, 0, t); p.rot('spine_01', 5 * r, 0, 0); p.rot('spine_03', 3 * r, 0, 10 * r); I = (Matrix.Translation((0, 0, F.ground_h(wm.translation.x, wm.translation.y) - .004)) @ wm).inverted(); cen = Vector((0, -.055, zc + F.ground_h(0, 0))); d = Vector((sg, 0, 0)); palm = Vector((0, -sg, 0)) if False else (Vector((0, 0, 1)).cross(d) )
            g_ = AG; th = math.radians(g_['incl']); f_ = d * math.cos(th) - Vector((0, 0, math.sin(th))); goal = cen - f_ * g_['largo'] - palm * g_['sep'] + Vector((0, 0, g_['alto'])); st = Vector((-.27, -.05, p.H['hand_r'].z - .14)); g = I @ goal; R = I.to_3x3(); pos = st.lerp(g, r) + Vector((0, 0, .03 * math.sin(r * math.pi)))
            q = ss(.55, 1, r); suelta = (.2, .3, .35, .4, .45); cie = [tuple((1 - q) * suelta[i] * (75 if i else 35) + q * x for x in g_['dedos'][i]) for i in range(5)]
            p.hand('r', pos, Vector((0, -.2, -1)).lerp(R @ f_, r), Vector((1, 0, 0)).lerp(R @ palm, r), (-.6, .7, -1), cie)
        a.hand('l', (.29, -.03, a.H['hand_l'].z - .165), (0, -.15, -1), (-1, .15, 0), (.4, .8, -.4), (.2, .28, .34, .4, .45)); c.hand('l', (.215, -.17, c.H['hand_l'].z + .04), (-.25, -.75, -.62), (-1, 0, .1), (.5, .9, -.5), (.3, .75, .75, .8, .8)); carp = 'l'
        nod = math.sin((t - 22.4) * 8) * 4 * ss(22.4, 22.6, t) * (1 - ss(23.1, 23.3, t)); hb = max(0, math.sin(t * 12) * .5 + wob(t, 9, 6) * .8 + .1)
        cabeza(a, 1 + nod, 0, 10 + n(3, 4)); cabeza(c, 3, 0, 8 + n(4, 4)); a.look(2, 0); c.look(2, 0); a.face = dict(sonrisa=.95, parpado=max(blink(t, 22.1, 23.3), .1)); c.face = dict(sonrisa=.7, abre=hb * .45, parpado=blink(t, 21.9, 22.9))
    elif k == 'F':
        A_ = True; stand(a, .012 * math.sin(u * .55), t, w=.15); a.rot('spine_03', 1.2 * math.sin(u * 1.25), 0, 0); cabeza(a, -3 + n(1, 2, .3), 0, 6 * math.sin(u * .45) + n(3, 3, .3))
        for sd, sg in (('l', 1), ('r', -1)): a.hand(sd, (sg * .215, .035, a.H['pelvis'].z + .10), (-sg * .55, -.65, -.45), (-sg, .25, -.1), (sg * 1, .55, .0), (.3, .35, .4, .45, .5), .3)
    a.show(A_); c.show(C_)
    for p, on in ((a, A_), (c, C_)):
        for o in p.objs2: o.hide_render = not on
    if A_: x, y = aw.translation.x, aw.translation.y; pose_apply(a, Matrix.Translation((0, 0, F.ground_h(x, y) - .004)) @ aw)
    if C_ and k != 'D1': cw = Matrix.Translation((0, 0, F.ground_h(cw.translation.x, cw.translation.y) - .004)) @ cw
    if C_: pose_apply(c, cw)
    vis(W['tel'], tel); W['carp'].hide_render = carp is None; vis(W['toma'], k == 'B1')
    if tel:
        if k in ('B2', 'B3'): tel_en(W, a, 'r', .075, .017, a.D('head').to_3x3() @ Vector((0, .42, 1)), .012)
        else: tel_en(W, a, 'r', up=(.10, -.35, 1))
    if carp:
        D = c.D('hand_l'); f0 = (c.H['middle_01_l'] - c.H['hand_l']).normalized(); W['carp'].matrix_world = c.world @ (Matrix.Translation(D @ (c.H['hand_l'] + f0 * .075) + Vector((-.030, 0, .075))) @ Matrix.Rotation(math.radians(-90 + 8), 4, 'Z') @ Matrix.Rotation(math.radians(8), 4, 'Y'))
def luz(P, t=0):
    F.ON['otono'].outputs[0].default_value = P_.get('oto', 0)
    if P is not CUTS['C1']: return F.cielo(P['sol'][0], P['sol'][1], hz=P['hz'], strength=P.get('st', .12), hs=P.get('hs', .55), sun=P.get('luz', 1.0))
    # dos días completos en 2,5 s: el sol cruza, cae la noche y las hojas amarillean
    u = min(max((t - 13.0) / 2.5, 0), 1); F.ON['otono'].outputs[0].default_value = .5 * u; f = (u * 2 + .12) % 1; dia = f / .68
    if dia < 1: e = math.sin(dia * math.pi); w = 1 - e; F.cielo(5 + 45 * e, -75 + 150 * dia, hz=(.74 + .2 * w, .74 - .1 * w, .72 - .3 * w), strength=.05 + .07 * min(1, e * 2.5), hs=.12 + .43 * min(1, e * 2), sun=min(1, .15 + e * 2))
    else:
        n = math.sin((f - .68) / .32 * math.pi); F.cielo(38, 30, hz=(.10, .15, .30), strength=.022, hs=.08); so = F.ON['sol'].data; so.color = (.45, .62, 1); so.energy = .3 + .5 * n
P_ = dict(suelo=True); AG = dict(incl=32, largo=.068, sep=.019, alto=0, dedos=[(10, 14, 22), (16, 44, 34), (18, 48, 36), (20, 50, 38), (22, 50, 38)])
def entorno(W, modo):
    """placa: solo el paisaje. capa: solo personajes con recorte; el suelo recoge sus sombras."""
    capa = modo == 'capa'; S = bpy.context.scene; S.render.film_transparent = True; pis = capa and P_['suelo']
    for g in (W['suelo'], W['lejos']): g.is_shadow_catcher = pis; g.is_holdout = capa and not pis
    for o in W['arb'].objects: o.is_holdout = capa; o.visible_camera = not capa
    for o in W['det'].objects: o.is_holdout = capa; o.visible_camera = not capa or pis; o.hide_render = capa and not pis or o in W['caidas'] and not P_.get('oto')
    W['colinas'].is_holdout = capa; W['colinas'].hide_render = capa; [setattr(o, 'hide_render', True) for o in W['arb'].objects if P_['suelo'] and capa]; c = S.cycles; c.use_adaptive_sampling = True; c.adaptive_threshold = .08 if capa else .015; c.adaptive_min_samples = 8
def limpia(W, P):
    """Quita los árboles que se cruzan entre la cámara y el personaje."""
    cam = W['cam'].location; X, Y = P.get('sujeto', (0, 0)); d = Vector((X - cam.x, Y - cam.y)); L = d.length; d /= L
    for ix, iy, a, b in W['trees']:
        q = Vector((a.location.x - cam.x, a.location.y - cam.y)); s = q.dot(d); lat = (q - d * s).length; bad = -1.5 < s < L + 1.5 and lat < 2.1 + .1 * max(s, 0) or q.length < 2.4; a.hide_render = b.hide_render = bad
    # el sol llega al personaje: los árboles que lo taparían no dan sombra
    el, sa = (math.radians(x) for x in P['sol']); d = Vector((math.sin(sa), -math.cos(sa)))
    for ix, iy, a, b in W['trees']:
        q = Vector((a.location.x - X, a.location.y - Y)); s = q.dot(d); lat = (q - d * s).length; tapa = s > -1 and s * math.tan(el) < 5 and lat < 2.7; a.visible_shadow = b.visible_shadow = not tapa
def render(f, sz, spp): S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = sz; S.cycles.samples = spp; S.render.image_settings.color_mode = 'RGBA' if S.render.film_transparent else 'RGB'; S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print(os.path.basename(f), round(time.time() - t, 1), 's', flush=True)
def prepara(W, k): P = CUTS[k]; P_['suelo'] = k == 'D1'; P_['oto'] = .30 if k >= 'C2' else 0; camara(W, P, W['c'] if k == 'D1' else W['a']); luz(P); limpia(W, P); return P
if __name__ == '__main__':
    modo, ks, ts = sys.argv[1], sys.argv[2].split(','), [float(x) for x in sys.argv[3:]]; W = base_scene(); os.makedirs(OUT, exist_ok=True); esc = float(os.environ.get('ESC', '1')); sz = lambda b: (int(b * 9 * esc) // 2 * 2, int(b * 16 * esc) // 2 * 2); spp = int(os.environ.get('SPP', '0'))
    for k in ks:
        P = prepara(W, k)
        ojo = (W['c'] if k == 'D1' else W['a']).H['eye_l'].z
        if modo == 'foto':
            for t in ts or [sum(P['t']) / 2]: entorno(W, 'x'); luz(P, t); actua(W, k, t); f = f'{OUT}/foto_{k}_{t:.2f}.png'; render(f, sz(60), spp or 16); cv2.imwrite(f, cielos.pon(cv2.imread(f, cv2.IMREAD_UNCHANGED), k, P, ojo, t).astype("u1"))
        gente = W['a'].objs + W['c'].objs + W['a'].objs2 + W['c'].objs2 + [W['tel'], W['pant'], W['carp']]
        if modo in ('placa', 'todo'):
            entorno(W, 'placa'); limpia(W, P)
            for o in gente: o.visible_camera = False      # invisibles, pero dan sombra
            if k == 'C1':
                os.makedirs(f'{OUT}/placa_C1', exist_ok=True)
                for i in range(0, 39, 3):
                    f = f'{OUT}/placa_C1/{i:04d}.png'
                    if not os.path.exists(f): t = 13 + i / FPS; luz(P, t); actua(W, k, t); render(f, sz(80), 24)
            elif not os.path.exists(f'{OUT}/placa_{k}.png'):
                actua(W, k, sum(P['t']) / 2)
                if k == 'D1': [setattr(o, 'hide_render', True) for o in gente]
                render(f'{OUT}/placa_{k}.png', sz(120), spp or 64)
            for o in gente: o.visible_camera = True
        if modo in ('capa', 'todo'):
            limpia(W, P); entorno(W, 'capa'); paso = 2 if k == 'F' else 1; n = 60 if k == 'F' else round((P['t'][1] - P['t'][0]) * FPS) + 1; os.makedirs(f'{OUT}/capa_{k}', exist_ok=True)
            for i in range(n):
                f = f'{OUT}/capa_{k}/{i:04d}.png'; t = P['t'][0] + i * paso / FPS
                if not os.path.exists(f):
                    if k == 'C1': luz(P, t)
                    actua(W, k, t); render(f, sz(72), 12)
