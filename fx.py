"""impact-fx: hit effects for Blender where every frame is calculated from its number. No simulation, no cache.

  setup(color)                              materials and a flash lamp
  Crystals(center, hit)                     ice breaks out of the ground and melts back
  Ring(center, hit)                         shockwave on the ground
  Sparks(center, hit)                       small pieces that fly up and fall
  Bolt(top, bottom, start, end)             lightning that flickers
  Flash(center, hit)                        short light on everything around
Call effect.update(f) for every effect, then render frame f.
"""
import bpy, math
from mathutils import Vector
M = {}
def rnd(i): x = math.sin(i * 127.1 + 3.7) * 43758.5453; return x - math.floor(x)
def key(f, *k):                                    # flowing value between (frame, value) keys: slows down only where the direction changes
    if f <= k[0][0]: return k[0][1]
    if f >= k[-1][0]: return k[-1][1]
    i = next(j for j in range(1, len(k)) if f <= k[j][0]); sl = lambda j: (k[j][1] - k[j - 1][1]) / (k[j][0] - k[j - 1][0])
    def tg(j):
        if j in (0, len(k) - 1): return 0
        a, b = sl(j), sl(j + 1); h, g = k[j][0] - k[j - 1][0], k[j + 1][0] - k[j][0]; return 0 if a * b <= 0 else 3 * (h + g) / ((2 * g + h) / a + (g + 2 * h) / b)
    (x0, y0), (x1, y1) = k[i - 1], k[i]; h = x1 - x0; q = (f - x0) / h
    return (1 + 2 * q) * (1 - q) ** 2 * y0 + q * (1 - q) ** 2 * h * tg(i - 1) + q * q * (3 - 2 * q) * y1 + q * q * (q - 1) * h * tg(i)
def glow(name, rgb, strength, rough=.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; q = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED').inputs
    q['Base Color'].default_value = (*rgb, 1); q['Roughness'].default_value = rough; q['Emission Color'].default_value = (*rgb, 1); q['Emission Strength'].default_value = strength; M[name] = m
def setup(color=(.10, .42, 1.0)):
    glow('crystal', color, .45, .12); glow('core', tuple(.10 + .90 * c for c in color), 3.2); glow('spark', tuple(.15 + .85 * c for c in color), 1.6); M['color'] = color
def link(name, me, m):
    me.materials.append(M[m]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def show(o, on): o.hide_render = o.hide_viewport = not on
def path_mesh(P, r, n=6):                          # round line through points
    V, F = [], []
    for j, p in enumerate(P):
        d = (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); V += [p + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]
    me = bpy.data.meshes.new('Line'); me.from_pydata(V, [], F); return me

class Crystals:
    def __init__(s, center, hit, count=26, radius=1.4, height=.7, life=55, seed=0):
        s.c, s.hit, s.life, s.items = Vector(center), hit, life, []
        for i in range(count):
            q = i / max(1, count - 1); a = 2 * math.pi * rnd(i + seed); r = .10 + radius * q; h = height * (1 - .5 * q) * (.6 + .6 * rnd(i + seed + 40)); w = h * .15
            V = [Vector((w * math.cos(k * math.pi / 3), w * math.sin(k * math.pi / 3), z)) * (1 if z < h * .5 else .8) for z in (0, h * .72) for k in range(6)] + [Vector((w * .2, 0, h))]
            me = bpy.data.meshes.new('Crystal'); me.from_pydata(V, [], [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)] + [(6 + k, 6 + (k + 1) % 6, 12) for k in range(6)])
            o = link('Crystal', me, 'crystal'); o.location = s.c + Vector((r * math.cos(a), r * math.sin(a), -.02)); lean = .55 * q + .25 * (rnd(i + seed + 80) - .5); o.rotation_euler = (-lean * math.sin(a), lean * math.cos(a), i); s.items.append((o, q, rnd(i + seed + 120)))
    def update(s, f):
        for o, q, z in s.items:
            g = s.hit + 9 * q; k = key(f, (g, 0), (g + 4, 1.1), (g + 8, 1), (s.hit + s.life * (.75 + .1 * z), 1), (s.hit + s.life * (.95 + .1 * z), 0)); show(o, k > .01); o.scale = (max(k, .01),) * 3
class Ring:
    def __init__(s, center, hit, radius=2.6, waves=3, thick=.014):
        s.hit, s.radius, s.items = hit, radius, []
        for i in range(waves):
            P = [Vector((math.cos(2 * math.pi * k / 96), math.sin(2 * math.pi * k / 96), 0)) for k in range(97)]; o = link('Wave', path_mesh(P, thick * (1 - .25 * i)), 'core'); o.location = Vector(center) + Vector((0, 0, .03)); s.items.append(o)
    def update(s, f):
        for i, o in enumerate(s.items): q = (f - s.hit - 3 * i) / 18; show(o, 0 <= q < 1); q = min(max(q, 0), 1); k = .15 + s.radius * (1 - (1 - q) ** 2.2); o.scale = (k, k, max(.05, 1 - q))
class Sparks:
    def __init__(s, center, hit, count=60, power=2.4, life=34, seed=300):
        s.c, s.hit, s.items = Vector(center), hit, []
        for i in range(count):
            r = .010 + .018 * rnd(i + seed); me = bpy.data.meshes.new('Spark'); me.from_pydata([(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)], [], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
            a = 2 * math.pi * rnd(i + seed + 70); v = power * (.3 + .7 * rnd(i + seed + 140)); s.items.append((link('Spark', me, 'spark'), Vector((.55 * v * math.cos(a), .55 * v * math.sin(a), v * (.7 + .6 * rnd(i + seed + 210)))), life * (.5 + .5 * rnd(i + seed + 280))))
    def update(s, f):
        for o, v, life in s.items:
            t = (f - s.hit) / 30; q = (f - s.hit) / life; show(o, 0 <= q < 1); p = s.c + v * t + Vector((0, 0, -2.9 * t * t)); p.z = max(p.z, .01); o.location = p; k = max(.01, 1 - q * q) if q > 0 else 1; o.scale = (k,) * 3; o.rotation_euler = (t * 9, t * 7, 0)
class Bolt:
    def __init__(s, top, bottom, start, end, shapes=5, thick=.018, seed=500):
        s.start, s.end, s.items = start, end, []; a, b = Vector(top), Vector(bottom); L = (b - a).length
        for i in range(shapes):
            P = [a.lerp(b, k / 9) + (Vector((rnd(i * 31 + k + seed) - .5, rnd(i * 37 + k + seed) - .5, 0)) * L * .16 if 0 < k < 9 else Vector()) for k in range(10)]; s.items.append(link('Bolt', path_mesh(P, thick), 'core'))
    def update(s, f):
        on = s.start <= f < s.end and rnd(int(f / 1.5) + 33) > .2
        for i, o in enumerate(s.items): show(o, on and i == int(f / 1.5) % len(s.items))
class Flash:
    def __init__(s, center, hit, energy=260, fade=9):
        d = bpy.data.lights.new('Flash', 'POINT'); d.color = tuple(.3 + .7 * c for c in M['color']); d.shadow_soft_size = .3; s.o = bpy.data.objects.new('Flash', d); bpy.context.scene.collection.objects.link(s.o); s.o.location = Vector(center) + Vector((0, 0, .6)); s.hit, s.e, s.fade = hit, energy, fade
    def update(s, f): s.o.data.energy = s.e * math.exp(-(f - s.hit) / s.fade) if f >= s.hit else 0