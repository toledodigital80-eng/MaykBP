import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from mathutils import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from reparto import *
S = bpy.context.scene; w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .62, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.5; l.angle = .03; l.color = (1, .85, .65); lo = bpy.data.objects.new('s', l); lo.rotation_euler = (math.radians(55), 0, math.radians(35)); S.collection.objects.link(lo)
S.render.engine = 'CYCLES'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.device = 'CPU'; S.view_settings.view_transform = 'AgX'
ps = [antonio(), comercial()]; bigote(ps[0], float(os.environ.get('DZ', '-.045')))
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); S.collection.objects.link(cam); S.camera = cam
def shoot(f, pos, look, lens, sz):
    cam.location = pos; cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; S.render.resolution_x, S.render.resolution_y = sz; S.render.filepath = os.path.abspath('out/' + f); t = time.time(); bpy.ops.render.render(write_still=True); print(f, round(time.time() - t, 1), 's', flush=True)
for i, p in enumerate(ps): p.begin(); p.solve(); pose_apply(p, Matrix.Translation((i * .9, 0, 0)))
hz = [p.H['eye_l'].z for p in ps]
shoot('t_full.png', (.45, -5, 1.2), (.45, 0, .95), 60, (420, 480))
for i in (0, 1): shoot(f't_face{i}.png', (i * .9 + .22, -.95, hz[i] + .02), (i * .9, 0, hz[i] - .02), 70, (420, 490))
for i, ex in enumerate([{'sonrisa': .9}, {'sonrisa': .8, 'abre': .3}]): ps[i].face = ex; pose_apply(ps[i], Matrix.Translation((i * .9, 0, 0)))
for i in (0, 1): shoot(f't_smile{i}.png', (i * .9 + .22, -.95, hz[i] + .02), (i * .9, 0, hz[i] - .02), 70, (420, 490))
