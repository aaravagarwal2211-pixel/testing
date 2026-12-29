"""Realistic pictures with Blender (Cycles).   blender's python: render.py jobs.json
jobs.json: {"npz": [from scene.py, ...], "threads": n, "jobs": [{"out", "w", "h", "spp", "az", "el", "centre", "dist", "lens", "roll", "fill" (more light from the camera), "inner" (light inside the helmet), "move": {part: 4 x 4}, "hide": [start of the name or =name, ...], "only": [the same], "paint": {start of the name: [r, g, b, alpha]}}]}
The weave is a picture of 2 x 2 carbon twill laid over the shell: the print itself is plain plastic."""
import bpy, json, math, mathutils, numpy as np, sys, time
def reset(spp, threads):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 0; c.transparent_max_bounces = 32; c.use_adaptive_sampling = True; c.adaptive_threshold = .025; c.caustics_reflective = False
    if threads: s.render.threads_mode = 'FIXED'; s.render.threads = threads
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.use_persistent_data = True; s.render.film_transparent = True; return s
def twill(n=640):
    """one repeat (4 x 4 tows) of 2 x 2 twill: brightness and height"""
    g = (np.arange(n) + .5) / n * 4; u, v = np.meshgrid(g, g); i, j = np.floor(u), np.floor(v); top = ((i - j) % 4) < 2; r = np.random.default_rng(3); fib = lambda x: np.interp(x * 24 % 96, np.arange(97), np.r_[(q := r.random(96)), q[0]]); t = np.where(top, (v - i + 1) % 4, (u - j - 2) % 4); x = np.where(top, u % 1, v % 1)
    h = np.sqrt(np.clip(1 - (2 * x - 1) ** 2 * .9, 0, 1)) * (1 - (t - 1) ** 2 * .38); c = np.where(top, .125, .062) * (.80 + .40 * np.where(top, fib(u), fib(v))) * (.45 + .55 * h); return c, h
def picture(name, a):
    n = a.shape[0]; im = bpy.data.images.new(name, n, n, float_buffer=True, is_data=True); q = np.ones((n, n, 4), np.float32); q[..., :3] = a[..., None]; im.pixels.foreach_set(q.ravel()); im.pack(); return im
def material(name, col, rough, metal=0.0, coat=0.0, bump=0.0, scale=1.0, dist=.3, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .17; b.inputs['Specular IOR Level'].default_value = spec
    if bump:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 3; q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = dist; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], t.inputs['Vector']); L.new(t.outputs[0], q.inputs['Height']); L.new(q.outputs['Normal'], b.inputs['Normal'])
    return m
def carbon(tow=1.6):
    m = material('shell', (.05, .05, .05), .52, .24, .22); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; c, h = twill(); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = [1 / (4 * tow)] * 3; L.new(tc.outputs['Object'], mp.inputs['Vector']); T = []
    for n, a in (('colour', c), ('height', h)): t = N.new('ShaderNodeTexImage'); t.image = picture(n, a); t.projection = 'BOX'; t.projection_blend = .22; L.new(mp.outputs['Vector'], t.inputs['Vector']); T.append(t)
    q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .35; q.inputs['Distance'].default_value = .14; L.new(T[1].outputs['Color'], q.inputs['Height']); L.new(q.outputs['Normal'], b.inputs['Normal']); L.new(T[0].outputs['Color'], b.inputs['Base Color']); return m
def fabric(name, thread, hole, pitch, bump=.5):
    """padding: a fabric with fine round holes in a honeycomb pattern"""
    n = 448; g = (np.arange(n) + .5) / n; u, v = np.meshgrid(g * 7, g * 8); d = np.full((n, n), 9.0)
    for j in range(-1, 10):
        for i in range(-1, 9): d = np.minimum(d, np.hypot(u - i - .5 * (j % 2), (v - j) * .875))
    h = np.clip((d - .27) / .14, 0, 1); h = h * h * (3 - 2 * h); m = material(name, thread, 1.0, spec=.1); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = [1 / (7 * pitch)] * 3; L.new(tc.outputs['Object'], mp.inputs['Vector'])
    t = N.new('ShaderNodeTexImage'); t.image = picture(name, h); t.projection = 'BOX'; t.projection_blend = .3; L.new(mp.outputs['Vector'], t.inputs['Vector']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*hole, 1); x.inputs[7].default_value = (*thread, 1); L.new(t.outputs['Color'], x.inputs[0]); L.new(x.outputs[2], b.inputs['Base Color'])
    q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .3; L.new(t.outputs['Color'], q.inputs['Height']); L.new(q.outputs['Normal'], b.inputs['Normal']); return m
def materials(plain=False):
    return [carbon() if not plain else material('shell', (.085, .088, .092), .42, 0, .25), material('inside', (.036, .036, .039), .9, bump=.5, scale=1.6, dist=.35, spec=.2), material('black', (.014, .014, .016), .48, bump=.06, scale=2.5), material('silver', (.62, .63, .65), .26, 1.0), material('red', (.52, .012, .010), .38, 0, .3), material('rubber', (.007, .007, .008), .62, spec=.35),
            fabric('light', (.38, .385, .392), (.24, .243, .25), 1.6, .25), fabric('pad', (.125, .127, .140), (.016, .016, .018), 2.3), material('axle', (.02, .02, .022), .35, .6), material('detail', (.022, .023, .025), .46, 0, .15), material('trim', (.098, .100, .104), .55, spec=.35)]
def load(npz, mats):
    f = np.load(npz); out = {}
    for k in sorted({q.split('|')[0] for q in f.files}):
        v, t, n, mt = [f[k + '|' + c] for c in 'vtnm']; me = bpy.data.meshes.new(k); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(t) * 3); me.loops.foreach_set('vertex_index', t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, len(t) * 3, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', mt.astype(np.int32)); me.update(calc_edges=True)
        a = me.attributes.new('custom_normal', 'FLOAT_VECTOR', 'CORNER'); a.data.foreach_set('vector', n.ravel()); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(o); out[k] = o
    return out
def paint(O, table, made={}):
    """plain colours for the explaining pictures; alpha below 1 lets the mechanism shine through"""
    for k, o in O.items():
        c = [(len(p), v) for p, v in table.items() if k.startswith(p)]; v = tuple(max(c)[1]) if c else None
        if v and v not in made:
            m = made[v] = material('paint%d' % len(made), v[:3], .5, 0, .1); a = v[3] if len(v) > 3 else 1
            if a < 1:
                N, L = m.node_tree.nodes, m.node_tree.links; mix, t, b, lw = N.new('ShaderNodeMixShader'), N.new('ShaderNodeBsdfTransparent'), N['Principled BSDF'], N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; mt = N.new('ShaderNodeMath'); mt.operation = 'MULTIPLY_ADD'; mt.inputs[1].default_value = .55; mt.inputs[2].default_value = a; mt.use_clamp = True; L.new(lw.outputs['Facing'], mt.inputs[0]); L.new(mt.outputs[0], mix.inputs[0]); L.new(t.outputs[0], mix.inputs[1]); L.new(b.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], N['Material Output'].inputs['Surface'])
        for q in o.material_slots: q.link = 'OBJECT' if v else 'DATA'; q.material = made[v] if v else q.material
def light(loc, to, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (mathutils.Vector(to) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def way(az, el): a, e = math.radians(az), math.radians(el); return mathutils.Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
def studio(az, bg):
    """soft light from all sides and big lamps that follow the camera; the background stays transparent"""
    s = bpy.context.scene; W = s.world or bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); mix = N.new('ShaderNodeMixShader'); a, b = N.new('ShaderNodeBackground'), N.new('ShaderNodeBackground'); lp = N.new('ShaderNodeLightPath'); a.inputs[0].default_value = (.80, .83, .88, 1); a.inputs[1].default_value = .58; b.inputs[0].default_value = (bg, bg, bg, 1); b.inputs[1].default_value = 1.0; L.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); L.new(a.outputs[0], mix.inputs[1]); L.new(b.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], o.inputs[0])
    [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type == 'LIGHT']; c = (0, 0, 40)
    for da, el, d, size, p in ((-48, 56, 1100, 560, 1.15e7), (62, 26, 1200, 700, .46e7), (0, 84, 1100, 620, .62e7), (150, 35, 1200, 600, .7e7), (-120, 8, 1200, 500, .36e7), (8, -28, 1300, 800, .30e7), (4, 2, 1300, 420, .16e7)): light(way(az + da, el) * d, c, size, p)
def camera(az, el, centre, dist, lens, roll=0.0):
    [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type == 'CAMERA']; d = way(az, el); c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 1e5; c.clip_start = 1; o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = mathutils.Vector(centre) + d * dist; o.rotation_euler = ((-d).to_track_quat('-Z', 'Y') @ mathutils.Quaternion((0, 0, 1), -math.radians(roll))).to_euler(); bpy.context.scene.camera = o
def named(k, names): return any(k == q[1:] if q[0] == '=' else k.startswith(q) for q in names)          # '=Vent': only this part; 'Vent': all names that start like this
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); t0 = time.time(); s = reset(48, J.get('threads', 0)); O = {}; M_ = materials(J.get('plain', False)); [O.update(load(q, M_)) for q in J['npz']]; print('loaded %.0f s' % (time.time() - t0), flush=True)
    for j in J['jobs']:
        paint(O, j.get('paint', {}))
        t1 = time.time(); mv, only, hide = j.get('move', {}), j.get('only', []), j.get('hide', [])
        for k, o in O.items(): o.matrix_world = mathutils.Matrix(mv[k]) if k in mv else mathutils.Matrix.Identity(4); o.hide_render = bool((only and not named(k, only)) or named(k, hide))
        studio(j['az'] + j.get('turn', 0), j.get('bg', 1.0)); camera(j['az'], j['el'], j.get('centre', (0, 0, 40)), j.get('dist', 1500), j.get('lens', 95), j.get('roll', 0))
        if j.get('fill'): c = mathutils.Vector(j['centre']); light(c + way(j['az'] + 10, j['el'] - 14) * j['dist'] * .9, c, j['dist'] * .22, j['fill'] * 1e6 * (j['dist'] / 1000) ** 2)          # a lamp beside the camera
        if j.get('inner'): l = light((0, -38, -46), (0, 62, 70), 110, j['inner'] * 1e5); l.visible_camera = False; l.visible_glossy = False          # a small lamp in the neck opening that lights only the inside
        s.render.resolution_x, s.render.resolution_y = j['w'], j['h']; s.cycles.samples = j.get('spp', 48); s.render.filepath = j['out']; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print(j['out'], '%.0f s' % (time.time() - t1), flush=True)
