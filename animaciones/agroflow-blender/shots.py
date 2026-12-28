"""Planos y render.  python shots.py A 1 144 --res 720 --spp 48 --out frames
   A atardecer · B noche · C1 pliegue · C2 vuelo · D mañana      (24 fps)"""
import argparse, math, os, sys, time
ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("start", type=int); ap.add_argument("end", type=int); ap.add_argument("--step", type=int, default=1)
ap.add_argument("--res", type=int, default=720); ap.add_argument("--spp", type=int, default=48); ap.add_argument("--out", default="out/frames"); ap.add_argument("--save"); a = ap.parse_args()
import bpy, numpy as np
from mathutils import Vector, Quaternion, Euler
from world import *
import world as W, quote_tex
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
LEN = {"A": 144, "B": 120, "C1": 60, "C2": 90, "D": 90}
S = bpy.context.scene
for o in list(D.objects): D.objects.remove(o)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True); tex = os.path.join(HERE, "out", f"presupuesto_{os.getpid()}.png"); quote_tex.make(tex)
materials(tex); terrain(); T = grove(); r = np.random.default_rng(3)
sh = a.shot; N = LEN[sh]
clamp = lambda x, lo=0., hi=1.: max(lo, min(hi, x))
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(clamp(x)); seg = lambda t, p, q: clamp((t - p) / (q - p)); eo = lambda x: 1 - (1 - clamp(x)) ** 3
mixv = lambda p, q, k: Vector(p).lerp(Vector(q), k)
def bez(P, k): P = [Vector(p) for p in P]; u = 1 - k; return P[0] * u ** 3 + P[1] * 3 * u * u * k + P[2] * 3 * u * k * k + P[3] * k ** 3
hz = lambda x, y: float(height(x, y))
def key(o, f, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        if isinstance(rot, Quaternion):
            if o.get("q"): rot.make_compatible(Quaternion(o["q"]))
            o["q"] = list(rot); o.rotation_quaternion = rot; o.keyframe_insert("rotation_quaternion", frame=f)
        else: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
def kval(owner, prop, v, f): setattr(owner, prop, v); owner.keyframe_insert(prop, frame=f)
cam = obj("cam", D.cameras.new("cam"), "mundo"); S.camera = cam; cam.rotation_mode = "QUATERNION"; cd = cam.data; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.clip_end = 6000; cd.dof.use_dof = True
def shoot(f, p, look, lens, focus, fstop=4, roll=0):
    q = (Vector(look) - Vector(p)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll); key(cam, f, p, q); kval(cd, "lens", lens, f); kval(cd.dof, "focus_distance", focus, f); cd.dof.aperture_fstop = fstop
FR = range(-1, N + 2); t_ = lambda f: (f - 1) / FPS
hand = lambda t, k=.02: Vector((math.sin(t * 1.3) + .5 * math.sin(t * 2.9 + 1), math.sin(t * 1.1 + 2), math.sin(t * 1.7 + 4) + .4 * math.sin(t * 3.3))) * k
matas = [tuft(s, h=h) for s, h in ((31, .34), (32, .5), (33, .26))]; pied = stones(); W.EMIT["lampara"].default_value = 0
def planeq(d, bank=0): d = Vector(d).normalized(); return d.to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), bank)
def tumble(i, t, w): ax = Vector(r2[i][:3]).normalized(); return Quaternion(ax, t * w + r2[i][3] * 6) @ Quaternion((0, 0, 1), t * w * .4)
r2 = np.random.default_rng(17).normal(size=(80, 4))

if sh in "AD":
    e, SH, li = cortijo(); inroad = lambda x, y: abs(x) < 9 and y > -4.5
    scatter("mata", 0, -18, 16, 15, 1500, matas, "hierbas", .5, 1.3, inroad); scatter("piedra", 0, -18, 15, 15, 420, pied, "hierbas", .3, 1.6, inroad)
if sh == "A":
    sd = Vector((-.80, .52, .21)); drift = sky("#40568E", "#E0A283", "#FFC981", "#FFCB80", (-.62, .8, .06), 1.25, ("#FFB98C", "#76608F", .62), seed=2.4, strength=.95)
    sun(Vector((-.88, -.36, .27)), "#FFB27A", 4.8, 1.0); set_haze(.0020, "#E3A890", .8)
    kval(W.EMIT["lampara"], "default_value", 1.5, 1)
    for tr, x, y, s in ((0, -7.2, -15.5, 1.25), (1, 8.8, -12.5, 1.15)):
        for m in T[tr]: obj("marco", m, "olivar", (x, y, hz(x, y)), (0, 0, x), (s,) * 3)
    slam = 2.0; NP = 34; PP = [paper(f"p{i}", "papeles", r.uniform(.8, 1.6), i) for i in range(NP)]
    for o in PP: o.color = (1, 1, 1, .28)
    path = []
    for i in range(NP):
        q = r.random(6); p0 = WIN + Vector(((q[0] - .5) * .6, .6, .35 + q[1] * .7)); far = q[2]
        end = (-9 + 13 * q[3], -11 - 16 * far, .3 + 5.5 * q[4]) if i % 3 else (-12 + 5 * q[3], -8 - 6 * far, 6 + 3 * q[4])
        path.append(((p0, p0 + Vector((-.4 + q[5] * .5, -3.4, .9 + q[4])), (-3 + 5 * q[0], -8 - 4 * far, 5.5 + 2.6 * q[1]), end), slam + .12 + 2.4 * (i / NP) ** 1.15, 2.5 + 1.1 * q[5], 4 + 3.5 * q[1]))
    for f in FR:
        t = t_(f); k = ease(t / 6)
        p = mixv((-4.6, -24.5, 1.5), (-3.2, -18.5, 2.1), k) + hand(t, .015); shoot(f, p, mixv((-.2, -2, 4.6), (.2, -3, 3.6), k), 34, 18 - 3 * k, 3.2)
        tr = .06 * math.sin(t * 34) * seg(t, 1.3, 1.95) * (t < slam); op = clamp((t - slam) / .22); bounce = .28 * math.exp(-(t - slam - .22) * 4) * abs(math.sin((t - slam - .22) * 9)) if t > slam + .22 else 0
        for sdv in (1, -1): key(SH["P", sdv], f, rot=(0, 0, -sdv * (tr + .03 + 2.75 * (op ** 1.6) - bounce)))
        glow = .5 + 1.0 * ease(seg(t, .8, 1.5)) + .12 * math.sin(t * 7); kval(W.EMIT["lampara"], "default_value", .8 * glow, f); kval(li, "energy", 60 * glow, f); kval(drift.outputs[0], "default_value", t * .012, f)
        for i, o in enumerate(PP):
            P, t0, dur, w = path[i]; q = (t - t0) / dur; q = 0 if q < 0 else q; g = 1 - math.exp(-1.7 * q); g = g / (1 - math.exp(-1.7)); 
            pos = bez(P, min(g, 1)) + (Vector(P[3]) - Vector(P[2])) * max(0, g - 1) * 2 + Vector((math.sin(t * w * .7 + i), math.cos(t * w * .5 + i), math.sin(t * w * .6 + 2 * i))) * .22 * min(1, 3 * q)
            pos.z = max(pos.z, hz(pos.x, pos.y) + .15); key(o, f, pos, tumble(i, t, w)); 
elif sh == "B":
    x0 = float(road(6)); sky("#0B1230", "#1B2A55", "#3A4A78", "#5C6C9C", (.25, 1, .3), .5, ("#5A6690", "#1A2444", .5), 1.0, .42, 5.1); sun(Vector((.45, .55, .62)), "#A9BEFF", 1.15, .8); set_haze(.0045, "#2A3966", .42)
    lu = Vector((.13, 1, .30)).normalized() * 900; me = D.meshes.new("luna"); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=19); bm.to_mesh(me); bm.free(); W.HAZE["luna"][0].outputs[0].default_value = 0; me.materials.append(M["luna"]); obj("luna", me, "mundo", lu + Vector((x0, 0, 0)))
    v = van(); gy = lambda y: hz(float(road(y)), y)
    grid(np.linspace(x0 - 7, x0 + 8, 330), np.linspace(-3.2, 12, 330), M["suelo"], "suelo_cerca", "mundo", .05)
    off = lambda x, y: abs(abs(x - float(road(y))) - .95) < .4
    scatter("mata", x0, 8, 9, 11, 1100, matas, "hierbas", .4, 1.1, lambda x, y: abs(x - float(road(y))) < 1.9); scatter("piedra", x0, 5, 6, 8, 520, pied, "hierbas", .2, 1.0)
    land = [(-.62, 1.55), (.55, 1.25), (-1.35, 3.0), (.2, 3.1), (1.35, 2.6), (-.45, 4.6), (1.0, 4.9), (-1.9, 5.8), (.1, 7.2), (1.9, 7.4), (-1.0, 8.6)]
    PP = [paper(f"p{i}", "papeles", .55, 50 + i) for i in range(len(land))]
    for f in FR:
        t = t_(f); k = ease(t / 5); p = Vector((x0 + .15, -2.1 + .5 * k, .95 + .1 * k + hz(x0, -2))) + hand(t, .008); shoot(f, p, (x0 + .15, 9, 1.75 + hz(x0, 9)), 27, 4.0 + 5 * ease(seg(t, 1.6, 3)), 3.5)
        y = 11 + 1.2 * t + 55 * (seg(t, .5, 6.0)) ** 1.7; X = float(road(y)); dx = float(road(y + 1) - road(y)); key(v, f, (X, y, gy(y) + .02 * math.sin(t * 17)), (.006 * math.sin(t * 13), .012 * math.sin(t * 9), -math.atan(dx)))
        for i, o in enumerate(PP):
            lx, ly = land[i]; lx += x0; gz = hz(lx, ly) + .075; tl = .15 + .16 * i; q = seg(t, tl - 1.6, tl); h = (1 - q) * 3.2; sw = (1 - q) ** .6
            pos = Vector((lx + .55 * sw * math.sin(t * 4 + i), ly + .4 * sw * math.cos(t * 3 + i), gz + h)); rot = Euler((.75 * sw * math.sin(t * 5 + i) + .04, .75 * sw * math.cos(t * 4.2 + i) + .05 * r2[i][1], r2[i][3] + sw * 1.5)).to_quaternion()
            key(o, f, pos, rot); g = ease(seg(t, 2.0 + .14 * i, 3.0 + .14 * i)); kval(o, "color", (1 - .62 * g, 1 - .60 * g, 1 - .52 * g, .02), f)
elif sh in ("C1", "C2"):
    sd = Vector((.55, .83, .10)); drift = sky("#6E86BE", "#E3A9A6", "#FFD592", "#FFE0A0", sd, 1.5, ("#FFD9B4", "#A892B8", .55), seed=7.7, strength=1.0); sun(Vector((.80, .34, .30)), "#FFC68E", 5.2, 1.0); set_haze(.0011 if sh == "C1" else .0014, "#E6B89E", .8)
    if sh == "C1":
        cx, cy = -3.0, 34.0
        while abs(cx - float(road(cy))) < 7: cx -= 2
        for o in list(D.collections["olivar"].objects):
            if abs(o.location.x - cx) < 2.6 and -3 < o.location.y - cy < 7: o.hide_render = True
        grid(np.linspace(cx - 6, cx + 6, 300), np.linspace(cy - 3, cy + 9, 300), M["suelo"], "suelo_cerca", "mundo", .05)
        scatter("mata", cx, cy + 5, 7, 7, 900, matas, "hierbas", .4, 1.0, lambda x, y: math.hypot(x - cx, (y - cy - 1.2) * .6) < 1.7 or y < cy); scatter("piedra", cx, cy + 2, 5, 5, 420, pied, "hierbas", .2, .9)
        pos0 = [(0, 1.5), (-1.0, 2.6), (.95, 2.9), (-.45, 4.3), (1.3, 5.0), (-1.7, 5.2)]; PP = [paper(f"p{i}", "papeles", .25, 70 + i, True) for i in range(6)]
        for f in FR:
            t = t_(f); k = ease(t / 2.5); g0 = hz(cx, cy); shoot(f, Vector((cx + .35 - .5 * k, cy - 1.6, g0 + .95 + .25 * k)) + hand(t, .008), mixv((cx, cy + 1.5, g0 + .35), (cx, cy + 3, g0 + 1.75), k), 30, 2.75, 2.8)
            for i, o in enumerate(PP):
                x, y = pos0[i]; d = .09 * i; lift = ease(seg(t, .3 + d, 1.35 + d)); fc = ease(seg(t, .85 + d, 1.25 + d)); fo = ease(seg(t, 1.15 + d, 1.6 + d)); go = seg(t, 1.75 + d, 2.8 + d) ** 2
                p = Vector((cx + x, cy + y + 9 * go, hz(cx + x, cy + y) + .08 + (1.05 + .12 * (i % 3)) * lift + 3.2 * go + .03 * math.sin(t * 5 + i) * lift))
                flat = Euler((.03, .04 * r2[i][0], r2[i][3] * .8)).to_quaternion(); up = Euler((.5 + .25 * go, .25 * math.sin(3 * t + i) * (1 - go), .25 * (r2[i][1]) * (1 - go))).to_quaternion(); key(o, f, p, flat.slerp(up, lift))
                kb = o.data.shape_keys.key_blocks; kval(kb["esquinas"], "value", fc * (1 - fo), f); kval(kb["avion"], "value", fo, f); c = .45 + .55 * ease(seg(t, 0, .8)); kval(o, "color", (c, c, min(1, c + .05 * (1 - c)), .16 * c), f)
    else:
        FL = fincas(); NP = 9; PP = [paper(f"p{i}", "papeles", 0.01, 90 + i, True) for i in range(NP)]; arr = [1.75, 2.25, 2.75]
        tg = []
        for (x, y, rz) in HOUSES: q = Quaternion((0, 0, 1), rz); tg.append(Vector((x, y, hz(x, y) - .1)) + q @ Vector((-1.7, -2.4, 1.7)))
        for o in PP: o.color = (1, 1, 1, .55); o.data.shape_keys.key_blocks["avion"].value = 1
        def ppos(i, t):
            h = i % 3; ta = arr[h] + .3 * (i // 3); s = Vector((-1.7 + 1.7 * h + .25 * r2[i][0], 54.5 - 2.2 * (i // 3) + r2[i][1] * .4, 14.5 - .5 * (h % 2) + .55 * (i // 3) + .15 * r2[i][2])); q = clamp((t + .35) / (ta + .35)); q = q ** 1.75
            e_ = tg[h]; return bez((s, s + Vector((0, 26, -.6)), e_ + Vector(((-1, .5, 1)[h] * 2, -22, 8)), e_), q), q
        for f in FR:
            t = t_(f); k = ease(t / 3.75); p = mixv((0, 45, 14.6), (1.0, 73, 11.0), t / 3.75) + hand(t, .05); shoot(f, p, mixv((0, 95, 7.5), (1.2, 128, 3.0), k), 32, 9 + 45 * ease(t / 2.0), 5.6, .04 * math.sin(t * 1.2))
            kval(drift.outputs[0], "default_value", t * .012, f)
            for i, o in enumerate(PP):
                p1, q = ppos(i, t); p2, _ = ppos(i, t + .05); d = p2 - p1; d = d if d.length > .01 else Vector((0, 1, -.2)); key(o, f, p1 if q < 1 else (0, 0, -50), planeq(d, .3 * math.sin(t * 2.4 + i)))
                sc = 1.9 + 1.2 * q; o.scale = (sc,) * 3
            for h in range(3): g = eo(seg(t, arr[h], arr[h] + .4)) * (1 + .25 * math.exp(-max(0, t - arr[h] - .1) * 5)); kval(W.EMIT[f"casa{h}"], "default_value", .02 + 1.7 * g, f); kval(FL[h], "energy", 170 * g, f)
elif sh == "D":
    drift = sky("#4E8AC4", "#A9CDE2", "#FCE8C4", "#FFE9B8", (-.7, .75, .3), .9, ("#FFFFFF", "#B9C6DA", .62), seed=2.4, strength=1.0); sun(Vector((-.66, -.62, .55)), "#FFE2B4", 5.2, .8); set_haze(.0016, "#CFE0E8", .95)
    for tr, x, y, s in ((0, -7.2, -15.5, 1.25), (1, 8.8, -12.5, 1.15)):
        for m in T[tr]: obj("marco", m, "olivar", (x, y, hz(x, y)), (0, 0, x), (s,) * 3)
    o = paper("p", "papeles", .01, 5, True); o.data.shape_keys.key_blocks["avion"].value = 1; o.scale = (1.0,) * 3; sill = WIN + Vector((-.06, -.06, .13)); W.EMIT["lampara"].default_value = .22; li.energy = 14
    for sdv in (1, -1): SH["P", sdv].rotation_euler.z = -sdv * 2.75
    o.color = (1, 1, 1, .1)
    path = ((-4.5, -12.0, 3.4), (-3.5, -8, 5.6), (WIN.x - 1.6, -5.2, 4.6), sill)
    for f in FR:
        t = t_(f); q = seg(t, -.15, 1.7); q = 1 - (1 - q) ** 1.7; p1 = bez(path, q); p2 = bez(path, min(1, q + .03)); d = (p2 - p1) if q < .97 else (Vector(sill) - Vector(path[2])); L = ease(seg(q, .8, 1)); d = Vector(d).normalized().lerp(Vector((.75, .65, 0)), L)
        w = math.exp(-max(0, t - 1.7) * 5) * math.sin((t - 1.7) * 22) * .08 if t > 1.7 else 0; key(o, f, p1 + Vector((0, 0, .0)), planeq(d, .5 * math.sin(t * 4) * (1 - L) + w))
        k = ease(seg(t, 1.5, 3.75)); p = mixv((-.8, -7.3, 4.75), (-3.2, -18.5, 2.1), k) + hand(t, .012); shoot(f, p, mixv((1.45, -3, 3.7), (.2, -3, 3.9), k), 34, (p - WIN).length, 2.8); kval(drift.outputs[0], "default_value", .072 + t * .012, f)

S.frame_start, S.frame_end = 1, N; S.render.fps = FPS; S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 1; c.transparent_max_bounces = 4
c.sample_clamp_indirect = 4; c.use_light_tree = False; c.caustics_reflective = c.caustics_refractive = False; S.render.use_persistent_data = True; S.render.use_motion_blur = os.environ.get("MB", "1") == "1"; S.render.motion_blur_shutter = .45
try: c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"
except Exception as x: print("SIN DENOISER", x)
for vt in ("AgX", "Filmic", "Standard"):
    try: S.view_settings.view_transform = vt; break
    except Exception as x: print("vista", vt, x)
for lk in ("AgX - Medium High Contrast", "Medium High Contrast"):
    try: S.view_settings.look = lk; break
    except Exception: pass
S.view_settings.exposure = {"A": .8, "B": 1.0, "C1": .9, "C2": .8, "D": .5}[sh]; print("vista:", S.view_settings.view_transform, S.view_settings.look)
S.render.resolution_x = a.res; S.render.resolution_y = a.res * 16 // 9; S.render.resolution_percentage = 100; S.render.image_settings.file_format = "PNG"
if a.save: D.images[os.path.basename(tex)].pack() if os.path.basename(tex) in D.images else None; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
for f in range(a.start, min(a.end, N) + 1, a.step):
    fn = os.path.join(os.path.abspath(a.out), f"{sh}_{f:04d}.png")
    if os.path.exists(fn): continue
    t0 = time.time(); S.frame_set(f); S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print(f"[{sh}] {f} {time.time() - t0:.1f}s", flush=True)
os.remove(tex)
