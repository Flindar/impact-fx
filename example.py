# Lightning, then ice breaks out of the ground.
#   blender -b -P example.py -- 14,18,26,45       these frames
#   blender -b -P example.py                      all 80 frames
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from fx import *

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; setup()
HIT = 16
effects = [Bolt((.5, 0, 4.2), (0, 0, 0), 9, HIT + 2), Ring((0, 0, 0), HIT), Crystals((0, 0, 0), HIT), Sparks((0, 0, .05), HIT), Flash((0, 0, 0), HIT)]

bpy.ops.mesh.primitive_plane_add(size=60); glow('ground', (.05, .058, .075), 0, .7); bpy.context.object.data.materials.append(M['ground'])
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; next(k for k in w.node_tree.nodes if k.type == 'BACKGROUND').inputs[0].default_value = (.010, .015, .026, 1)
for loc, e, col in (((3.4, -4.2, 4), 420, (1, .82, .64)), ((-3, 3, 3.4), 600, (.45, .65, 1))):
    d = bpy.data.lights.new('Lamp', 'AREA'); d.energy = e; d.size = 2; d.color = col; o = bpy.data.objects.new('Lamp', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('Cam'); c.lens = 50; o = bpy.data.objects.new('Cam', c); sc.collection.objects.link(o); sc.camera = o; o.location = (0, -6.4, 2.6); o.rotation_euler = (Vector((0, 0, .75)) - o.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.resolution_x, sc.render.resolution_y = 806, 956; sc.view_settings.look = 'AgX - Punchy'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for f in ([int(x) for x in args[0].split(',')] if args else range(80)):
    for e in effects: e.update(f)
    sc.render.filepath = os.path.join(HERE, 'frames', f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('DONE')