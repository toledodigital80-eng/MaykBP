"""Plano de la oficina (E1): python e1.py foto [i...] | serie [parte/total]"""
import sys, os, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy; from mathutils import Vector; import oficina as O
OUT = os.environ.get('SALIDA', HERE + '/out'); ESC = float(os.environ.get('ESC', '1')); SPP = int(os.environ.get('SPP', '0'))
bpy.ops.wm.read_factory_settings(use_empty=True); est = O.oficina(); S = bpy.context.scene; c = S.cycles; S.render.engine = 'CYCLES'; c.device = 'CPU'; c.use_denoising = True; c.max_bounces = 4; c.use_light_tree = False; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .75
ca = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', ca); S.collection.objects.link(cam); S.camera = cam; ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.clip_start = .02
def pon(k):
    p = Vector((.05, -1.04, .56)).lerp(Vector((.035, -.93, .50)), k); q = Vector((.018, .02, .085)); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); ca.lens = 41; ca.dof.use_dof = True; ca.dof.focus_distance = (Vector((0, -.10, .03)) - p).length; ca.dof.aperture_fstop = 3.4
N = 135; DIAS = 3; modo = sys.argv[1]; os.makedirs(OUT + '/e1', exist_ok=True)
if modo == 'foto': L = [int(x) for x in sys.argv[2:]] or [22, 95]
else: a, b = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0/1').split('/')); L = range(a, N, b)
for i in L:
    f = f'{OUT}/foto_e1_{i:03d}.png' if modo == 'foto' else f'{OUT}/e1/{i:04d}.png'
    if modo != 'foto' and os.path.exists(f): continue
    k = i / (N - 1); pon(k); est(min(k * 1.12, 1), k * (DIAS - .40) + .05); S.render.resolution_x, S.render.resolution_y = int(864 * ESC) // 2 * 2, int(1536 * ESC) // 2 * 2; c.samples = SPP or 24; S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print(i, round(time.time() - t, 1), flush=True)
