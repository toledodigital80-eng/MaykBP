"""Plano de la oficina (E1): python e1.py foto [i...] | serie [inicio/paso] [fin]"""
import sys, os, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy; from mathutils import Vector; import oficina as O
OUT = os.environ.get('SALIDA', HERE + '/out'); ESC = float(os.environ.get('ESC', '1')); SPP = int(os.environ.get('SPP', '0'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; est = O.oficina(); S = bpy.context.scene; c = S.cycles; S.render.engine = 'CYCLES'; c.device = 'CPU'; c.use_denoising = True; c.max_bounces = 4; c.use_light_tree = False; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .75
ca = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', ca); S.collection.objects.link(cam); S.camera = cam; ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.clip_start = .02
def pon(k):
    p = Vector((.05, -1.04, .56)).lerp(Vector((.035, -.93, .50)), k); q = Vector((.018, .02, .085)); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); ca.lens = 41; ca.dof.use_dof = True; ca.dof.focus_distance = (Vector((0, -.10, .03)) - p).length; ca.dof.aperture_fstop = 3.4
def reloj():
    """Rectángulo del encuadre que ocupa el reloj, con margen."""
    from bpy_extras.object_utils import world_to_camera_view as v; bpy.context.view_layer.update(); q = [v(S, cam, est.agujas[0].parent.matrix_world @ Vector((x, y, z))) for x in (-.085, .085) for y in (-.03, .04) for z in (-.09, .105)]; return max(min(p.x for p in q) - .02, 0), min(max(p.x for p in q) + .02, 1), max(min(p.y for p in q) - .012, 0), min(max(p.y for p in q) + .012, 1)
N = 135; DIAS = 3; modo = sys.argv[1]; os.makedirs(OUT + '/e1', exist_ok=True)
if modo == 'foto': L = [int(x) for x in sys.argv[2:]] or [22, 95]
else: a, b = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0/1').split('/')); L = range(a, int(sys.argv[3]) if len(sys.argv) > 3 else N, b)
for i in L:
    f = f'{OUT}/foto_e1_{i:03d}.png' if modo == 'foto' else f'{OUT}/e1/{i:04d}.png'
    if modo != 'foto' and os.path.exists(f): continue
    k = i / (N - 1); pon(k); dia = lambda j: j / (N - 1) * (DIAS - .40) + .05; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5
    for g, j in ((0, i - 1), (2, i + 1)):      # las agujas giran deprisa: desenfoque real para que no parpadeen
        est(k, dia(j)); [h.keyframe_insert('rotation_euler', frame=g) for h in est.agujas]
    est(min(k * 1.12, 1), dia(i)); S.frame_set(1); S.render.film_transparent = False; S.render.image_settings.color_mode = 'RGBA'; S.render.resolution_x, S.render.resolution_y = int(864 * ESC) // 2 * 2, int(1536 * ESC) // 2 * 2; c.samples = SPP or 18; caja = reloj() if modo != 'foto' and i % 2 and i < N - 1 else None; S.render.use_border = bool(caja)
    if caja: S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = caja
    S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print(i, round(time.time() - t, 1), flush=True)
