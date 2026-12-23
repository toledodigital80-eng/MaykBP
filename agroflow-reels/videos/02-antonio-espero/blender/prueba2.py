import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from mathutils import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from reparto import *; import finca as F
t = time.time(); W = F.finca(); print('finca', time.time() - t)
F.cielo(16, 40); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 32; S.cycles.use_denoising = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.cycles.max_bounces = 5; S.render.use_persistent_data = True
E, v, O = F.toma((.8, 0)); print([n for n in dir(S.world.node_tree.nodes['SKY']) if 'dens' in n or 'type' in n], S.world.node_tree.nodes['SKY'].sky_type)
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); S.collection.objects.link(cam); S.camera = cam; c.clip_end = 3000
def shoot(f, pos, look, lens, sz):
    cam.location = pos; cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; S.render.resolution_x, S.render.resolution_y = sz; S.render.filepath = os.path.abspath('out/' + f); t = time.time(); bpy.ops.render.render(write_still=True); print(f, round(time.time() - t, 1), 's', flush=True)
shoot('f1.png', (0, -7, 1.6), (0, 10, 2.4), 32, (540, 960))
F.cielo(4, 180, hz=(.95, .6, .35)); shoot('f2.png', (0, 5, 1.6), (0, -10, 2.4), 32, (540, 960))
