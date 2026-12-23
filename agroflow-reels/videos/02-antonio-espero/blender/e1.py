"""Plano de la oficina (E1): python e1.py foto|serie"""
import sys, os, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy; from mathutils import Vector; import oficina as O
bpy.ops.wm.read_factory_settings(use_empty=True); est = O.oficina(); S = bpy.context.scene; c = S.cycles; S.render.engine = 'CYCLES'; c.device = 'CPU'; c.use_denoising = True; c.max_bounces = 6; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .7
ca = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', ca); S.collection.objects.link(cam); S.camera = cam; ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.clip_start = .02
def pon(k):
    p = Vector((.06, -1.22, .78)).lerp(Vector((.045, -1.06, .69)), k); q = Vector((.03, .05, .13)); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); ca.lens = 42; ca.dof.use_dof = True; ca.dof.focus_distance = (Vector((0, -.02, .05)) - p).length; ca.dof.aperture_fstop = 5
N = 68; os.makedirs(HERE + '/out/e1', exist_ok=True); modo = sys.argv[1]
for i in ([12, 50] if modo == 'foto' else range(N)):
    f = f'{HERE}/out/e1_{i}.png' if modo == 'foto' else f'{HERE}/out/e1/{i:04d}.png'
    if modo != 'foto' and os.path.exists(f): continue
    k = i / (N - 1); pon(k); d = k * 3; est(min(k * 1.15, 1), d % 1 if k < 1 else 1); S.render.resolution_x, S.render.resolution_y = (324, 576) if modo == 'foto' else (720, 1280); c.samples = 16 if modo == 'foto' else 40; S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print(i, round(time.time() - t, 1), flush=True)
