"""Plano de la oficina (E1): python e1.py foto [i...] | serie [inicio/paso] [fin] | rayos [i...]  (rayos = solo la luz del sol en el aire, que componer.py suma encima)"""
import sys, os, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy; from mathutils import Vector; import oficina as O
OUT = os.environ.get('SALIDA', HERE + '/out'); ESC = float(os.environ.get('ESC', '1')); SPP = int(os.environ.get('SPP', '0'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; est = O.oficina(); S = bpy.context.scene; c = S.cycles; S.render.engine = 'CYCLES'; c.device = 'CPU'; c.use_denoising = True; c.max_bounces = 4; c.use_light_tree = False; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .75
ca = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', ca); S.collection.objects.link(cam); S.camera = cam; ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.clip_start = .02
def pon(k):
    p = Vector((.05, -1.04, .56)).lerp(Vector((.035, -.93, .50)), k); q = Vector((.018, .02, .085)); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); ca.lens = 41; ca.dof.use_dof = True; ca.dof.focus_distance = (Vector((0, -.10, .03)) - p).length; ca.dof.aperture_fstop = 3.4
def aire():
    """Todo negro y sin más luz que el sol: solo se ve el aire que ilumina al colarse por la persiana."""
    ne = bpy.data.materials.new('negro'); ne.use_nodes = True; nt = ne.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (0, 0, 0, 1); nt.links.new(d.outputs[0], o.inputs[0])
    for ob in bpy.data.objects:
        if ob.type in ('MESH', 'CURVE', 'FONT'): ob.data.materials.clear(); ob.data.materials.append(ne)
        if ob.type == 'LIGHT' and ob.data.type != 'SUN': ob.hide_render = True
    ai = bpy.data.materials.new('aire'); ai.use_nodes = True; nt = ai.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = .22; v.inputs['Anisotropy'].default_value = .35; nt.links.new(v.outputs[0], o.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-.25, .12, .95)); bpy.context.object.scale = (3.1, 2.8, 1.89); bpy.context.object.data.materials.append(ai)
    c.max_bounces = 1; c.volume_bounces = 0; c.samples = SPP or 32; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0; S.render.image_settings.color_mode = 'RGB'; S.render.image_settings.color_depth = '16'; S.render.resolution_x, S.render.resolution_y = 432, 768
N = 135; DIAS = 3; modo = sys.argv[1]; os.makedirs(OUT + ('/rayos' if modo == 'rayos' else '/e1'), exist_ok=True); dia = lambda j: j / (N - 1) * (DIAS - .40) + .05
if modo == 'rayos':
    aire(); RUMBO = .21, .10      # el sol de los rayos va diez veces más lento: a su velocidad real, el rayado de la persiana avanza un tercio de su paso por fotograma y titila
    for i in [int(x) for x in sys.argv[2:]] or range(N):
        f = f'{OUT}/rayos/{i:04d}.png'; k = i / (N - 1)
        if os.path.exists(f): continue
        pon(k); est(min(k * 1.12, 1), dia(i), RUMBO); S.world.node_tree.nodes['Background'].inputs[1].default_value = 0; S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print(f'rayos {i}', round(time.time() - t, 1), flush=True)
    sys.exit()
if modo == 'foto': L = [int(x) for x in sys.argv[2:]] or [22, 95]
else: a, b = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0/1').split('/')); L = range(a, int(sys.argv[3]) if len(sys.argv) > 3 else N, b)
for i in L:
    f = f'{OUT}/foto_e1_{i:03d}.png' if modo == 'foto' else f'{OUT}/e1/{i:04d}.png'
    if modo != 'foto' and os.path.exists(f): continue
    k = i / (N - 1); pon(k); S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5
    for g, j in ((0, i - 1), (2, i + 1)):      # las agujas giran deprisa: desenfoque real para que no parpadeen
        est(k, dia(j)); [h.keyframe_insert('rotation_euler', frame=g) for h in est.agujas]
    est(min(k * 1.12, 1), dia(i)); S.frame_set(1); S.render.film_transparent = False; S.render.image_settings.color_mode = 'RGBA'; S.render.resolution_x, S.render.resolution_y = int(864 * ESC) // 2 * 2, int(1536 * ESC) // 2 * 2; c.samples = SPP or 18
    S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print(i, round(time.time() - t, 1), flush=True)
