"""3D demo (Blender/Cycles) for the Fern-style channel: a jewelry store smash, about 36 s.
Figures: three.js Xbot (Mixamo mannequin, walk/run/idle clips) in a clay material. Floor/wood: Poly Haven (CC0) textures.
python heist2.py still 120,230 out/s 40   |   python heist2.py render f0 f1 outdir [percent]"""
import bpy, bmesh, math, random, sys, os, json, urllib.request
from mathutils import Vector, Matrix
import addon_utils
addon_utils.enable('cycles', default_set=True)

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, 'assets')
FPS = 24; END = 864; R = random.Random(4)
HIT = 452   # the hammer meets the glass

def get(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(url, headers={'User-Agent': 'untold-studio'})
        open(path, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
    return path

def polyhaven(asset, maps=('Diffuse', 'Rough', 'nor_gl'), res='2k'):
    try:
        info = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{asset}', headers={'User-Agent': 'untold-studio'}), timeout=60).read())
        out = {}
        for m in maps:
            u = info[m][res]['jpg']['url']; out[m] = get(u, os.path.join(ASSETS, f'{asset}_{m}.jpg'))
        return out
    except Exception as e:
        print('polyhaven', asset, e); return None

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = END
    return sc

def mat(name, col, rough=0.5, metal=0.0, trans=0.0, ior=1.45, emit=None, sss=0.0, tex=None, scale=1.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.05
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.1, 0.05, 0.03)
    if emit: b.inputs['Emission Color'].default_value = (*emit[:3], 1); b.inputs['Emission Strength'].default_value = emit[3]
    if tex:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        for key, inp in (('Diffuse', 'Base Color'), ('Rough', 'Roughness')):
            if key in tex:
                t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex[key]); t.projection = 'BOX'; t.projection_blend = 0.2
                if key != 'Diffuse': t.image.colorspace_settings.name = 'Non-Color'
                nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs[inp])
        if 'nor_gl' in tex:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex['nor_gl']); t.image.colorspace_settings.name = 'Non-Color'; t.projection = 'BOX'
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6
            nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

def box(name, size, loc, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    o.data.materials.append(m); return o

# ------------------------------------------------------------------ the store
def glass_case(k, x, y, m, lid=True):
    """thin glass panes (a solid block of glass would bend everything behind it)"""
    t = 0.008; w, d, h, z0 = 1.56, 0.76, 0.5, 0.94; parts = []
    for name, size, loc in (('f', (w, t, h), (x, y - d / 2, z0 + h / 2)), ('b', (w, t, h), (x, y + d / 2, z0 + h / 2)),
                            ('l', (t, d, h), (x - w / 2, y, z0 + h / 2)), ('r', (t, d, h), (x + w / 2, y, z0 + h / 2))) + ((('t', (w, d, t), (x, y, z0 + h)),) if lid else ()):
        parts.append(box(f'glass{k}{name}', size, loc, m))
    return parts

def store():
    marble = polyhaven('marble_01'); wood = polyhaven('dark_wooden_planks') or polyhaven('wood_table_001')
    M = dict(floor=mat('marble', (0.85, 0.83, 0.8), 0.1, tex=marble, scale=0.35, coat=0.6), wall=mat('wall', (0.13, 0.115, 0.105), 0.75),
             trim=mat('brass', (0.85, 0.62, 0.3), 0.22, 1.0), wood=mat('wood', (0.12, 0.07, 0.04), 0.35, tex=wood, scale=0.8, coat=0.5),
             velvet=mat('velvet', (0.025, 0.025, 0.03), 0.95), glass=mat('glass', (1, 1, 1), 0.0, 0, 1.0, 1.5),
             gold=mat('gold', (1.0, 0.76, 0.36), 0.12, 1.0), gem=mat('gem', (1, 1, 1), 0.0, 0, 1.0, 2.42), ceil=mat('ceil', (0.04, 0.04, 0.04), 0.8),
             street=mat('street', (0.9, 0.95, 1.0), 0.5, emit=(0.85, 0.9, 1.0, 6.0)), lamp=mat('lamp', (1, 0.9, 0.75), 0.5, emit=(1, 0.88, 0.7, 25)))
    box('floor', (14, 16, 0.1), (0, 0, -0.05), M['floor'])
    box('ceiling', (14, 16, 0.1), (0, 0, 3.6), M['ceil'])
    box('wall_back', (14, 0.2, 3.6), (0, 6, 1.8), M['wall']); box('wall_l', (0.2, 16, 3.6), (-5, 0, 1.8), M['wall']); box('wall_r', (0.2, 16, 3.6), (5, 0, 1.8), M['wall'])
    box('front_l', (3.6, 0.2, 3.6), (-3.2, -6, 1.8), M['wall']); box('front_r', (3.6, 0.2, 3.6), (3.2, -6, 1.8), M['wall']); box('front_t', (2.8, 0.2, 1.0), (0, -6, 3.1), M['wall'])
    box('street', (8, 0.1, 5), (0, -8.5, 2), M['street'])
    for x in (-4.88, 4.88):
        for y in range(-5, 6, 2):
            box(f'panel{x}{y}', (0.06, 1.7, 2.5), (x, y, 1.55), M['wood'], 0.01); box(f'ptrim{x}{y}', (0.07, 1.7, 0.03), (x, y, 2.82), M['trim'])
    for y in (-3, 0, 3):   # ceiling lamp strips
        box(f'lamp{y}', (6, 0.08, 0.03), (0, y, 3.54), M['lamp'])
    cases = []
    for k, (x, y) in enumerate(((-2.4, 1.2), (2.4, 1.2), (0, 3.8), (-2.4, -2.0), (2.4, -2.0))):
        box(f'case{k}', (1.6, 0.8, 0.9), (x, y, 0.45), M['wood'], 0.015)
        box(f'velvet{k}', (1.5, 0.7, 0.04), (x, y, 0.92), M['velvet'])
        box(f'trim{k}', (1.62, 0.82, 0.025), (x, y, 0.925), M['trim'])
        g = glass_case(k, x, y, M['glass'], lid=(k != 2))
        cases.append((k, x, y, g))
        if k == 2: continue
        for j in range(8):
            px = x - 0.62 + j * 0.177
            bpy.ops.mesh.primitive_torus_add(major_radius=0.032, minor_radius=0.007, location=(px, y + R.uniform(-0.18, 0.18), 0.975), rotation=(math.pi / 2.2, 0, R.uniform(0, 3)))
            bpy.context.object.data.materials.append(M['gold']); bpy.ops.object.shade_smooth()
            bpy.ops.mesh.primitive_ico_sphere_add(radius=0.012, subdivisions=1, location=(px, bpy.context.object.location.y, 1.012))
            bpy.context.object.data.materials.append(M['gem'])
    # the hero necklace on a velvet bust
    vel = mat('bust', (0.09, 0.085, 0.09), 0.85)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.03, location=(0, 3.85, 0.965)); bpy.context.object.data.materials.append(vel)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.2, location=(0, 3.85, 1.07)); bpy.context.object.data.materials.append(vel); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.19, location=(0, 3.85, 1.19)); b = bpy.context.object; b.scale = (1, 0.42, 0.36); b.data.materials.append(vel); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.048, depth=0.16, location=(0, 3.85, 1.32)); bpy.context.object.data.materials.append(vel); bpy.ops.object.shade_smooth()
    for j in range(45):   # a gold chain of stones, a big drop in the middle
        a = math.pi * (0.08 + 0.84 * j / 44); r = 0.105
        p = (r * math.cos(a), 3.85 - 0.082 - 0.012 * math.sin(a), 1.285 - 0.085 * math.sin(a))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.0085 + 0.004 * math.sin(a), subdivisions=2, location=p); bpy.context.object.data.materials.append(M['gem'])
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0095 + 0.004 * math.sin(a), minor_radius=0.0022, location=p, rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(M['gold'])
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.022, subdivisions=3, location=(0, 3.85 - 0.095, 1.17)); d = bpy.context.object; d.scale = (1, 0.7, 1.4); d.data.materials.append(M['gem'])
    bpy.ops.object.empty_add(location=(0, 3.76, 1.22)); nk = bpy.context.object; nk.name = 'necklace_focus'
    for k, x, y, g in cases:
        bpy.ops.object.light_add(type='SPOT', location=(x, y, 3.3)); l = bpy.context.object; l.data.energy = 350 if k != 2 else 600
        l.data.spot_size = 0.6; l.data.spot_blend = 0.4; l.data.color = (1, 0.88, 0.72); l.data.shadow_soft_size = 0.15
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 3.4)); l = bpy.context.object; l.data.energy = 220; l.data.size = 7; l.data.color = (0.85, 0.9, 1)
    bpy.ops.object.light_add(type='AREA', location=(0, -5.6, 2.2), rotation=(math.radians(-90), 0, 0)); l = bpy.context.object; l.data.energy = 300; l.data.size = 3; l.data.color = (0.8, 0.9, 1)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.008, 0.008, 0.01, 1)
    return M, cases, nk

# ------------------------------------------------------------------ people: Xbot mannequins
CLIP = {}
def person(name, col, src):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=src)
    new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == 'ARMATURE'][0]; root = arm
    while root.parent: root = root.parent
    root.name = name
    clay = mat(name + '_clay', col, 0.55, sss=0.06); joint = mat(name + '_joint', tuple(c * 0.55 for c in col), 0.4)
    for o in new:
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(joint if 'joint' in o.name.lower() else clay)
    if not CLIP:
        for a in bpy.data.actions: CLIP[a.name.lower()] = a
        print('clips:', list(CLIP))
    return root, arm

def strip(arm, clip, f0, f1, speed=1.0, blendin=6):
    ad = arm.animation_data or arm.animation_data_create(); ad.action = None
    act = CLIP.get(clip) or next((v for k, v in CLIP.items() if clip in k), None)
    if act is None: print('missing clip', clip); return
    tr = ad.nla_tracks.new(); st = tr.strips.new(clip, int(f0), act)
    n = act.frame_range[1] - act.frame_range[0]
    st.scale = 1.0 / speed; st.repeat = max(1.0, (f1 - f0) / (n / speed)); st.blend_in = blendin
    try: st.extrapolation = 'HOLD_FORWARD'
    except Exception: pass
    return st

def move(obj, keys, rz=None):
    for f, (x, y) in keys:
        obj.location = (x, y, 0); obj.keyframe_insert('location', frame=f)
    if rz is not None:
        for f, r in rz: obj.rotation_euler = (math.pi / 2 if abs(obj.rotation_euler.x - math.pi / 2) < 0.01 else obj.rotation_euler.x, 0, r); obj.keyframe_insert('rotation_euler', frame=f)

def people(M):
    src = os.path.join(ASSETS, 'Xbot.glb')
    get('https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Xbot.glb', src)
    p1, a1 = person('robber1', (0.78, 0.75, 0.71), src); p2, a2 = person('robber2', (0.6, 0.58, 0.56), src)
    # walk in (1-170), stand at the hero case (170-600), run out (600-720)
    for p, a, x, yoff in ((p1, a1, -0.35, 0.0), (p2, a2, 0.45, -0.6)):
        strip(a, 'walk', 1, 175, 1.0); strip(a, 'idle', 170, 600, 1.0); strip(a, 'run', 600, 864, 1.0)
        move(p, [(1, (x, -7.4 + yoff)), (170, (x, 2.75 + yoff * 0.3)), (600, (x, 2.75 + yoff * 0.3)), (606, (x, 2.6 + yoff * 0.3)), (700, (x, -9.5))],
             [(1, math.pi), (598, math.pi), (604, 0.0), (864, 0.0)])
        for fc in curves_of(p):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    return (p1, a1), (p2, a2)

def hammer(M):
    # head centre is the object origin; the handle runs down local -z to the (off-screen) hand
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.8, location=(0, 0, -0.4)); h = bpy.context.object
    h.data.materials.append(mat('handle', (0.16, 0.08, 0.04), 0.45)); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); hd = bpy.context.object; hd.scale = (0.13, 0.045, 0.045)
    hd.data.materials.append(mat('steel', (0.62, 0.62, 0.64), 0.22, 1.0))
    bpy.ops.object.select_all(action='DESELECT'); hd.select_set(True); h.select_set(True); bpy.context.view_layer.objects.active = h; bpy.ops.object.join()
    h.data.transform(Matrix.Translation((0, 0, -0.4))); h.location = (0, 0, 0)
    bev = h.modifiers.new('b', 'BEVEL'); bev.width = 0.004; bev.segments = 2; bev.limit_method = 'ANGLE'
    h.rotation_mode = 'QUATERNION'
    L = 0.73
    hit = Vector((0.36, 3.6, 1.52)); hand = hit + L * Vector((0.54, 0.15, 0.23)).normalized()
    us = {391: Vector((-0.2, 0.05, 1)), 440: Vector((-0.3, 0.0, 1)), HIT: (hit - hand), HIT + 30: (hit - hand) + Vector((0, 0, -0.03)), 560: Vector((-0.5, -0.1, 0.6))}
    us = {f: u.normalized() for f, u in us.items()}
    A = us[440].cross(us[HIT]).normalized()
    if us[HIT].cross(A).z > 0: A = -A
    for f in (391, 440, HIT, HIT + 30, 560):
        z = us[f]; x = z.cross(A).normalized(); y = z.cross(x)
        m = Matrix((x, y, z)).transposed()
        h.location = hand + L * z; h.rotation_quaternion = m.to_quaternion()
        h.keyframe_insert('location', frame=f); h.keyframe_insert('rotation_quaternion', frame=f)
    h.hide_render = True; h.keyframe_insert('hide_render', frame=390); h.hide_render = False; h.keyframe_insert('hide_render', frame=391)
    h.keyframe_insert('hide_render', frame=560); h.hide_render = True; h.keyframe_insert('hide_render', frame=561)
    return h

def shatter(M, case):
    k, x, y, g = case; gz = 1.44
    lid = box('lid', (1.56, 0.76, 0.008), (x, y, gz), M['glass'])
    lid.keyframe_insert('hide_render', frame=HIT - 1); lid.hide_render = True; lid.keyframe_insert('hide_render', frame=HIT)
    hx, hy = 0.36, 3.6
    for i in range(110):
        px, py = x + R.uniform(-0.76, 0.76), y + R.uniform(-0.36, 0.36)
        d = math.hypot(px - hx, py - hy); n = 3 if R.random() < 0.7 else 4; rr = R.uniform(0.012, 0.035) + 0.04 * min(1, d)
        bm = bmesh.new()
        vs = [bm.verts.new((math.cos(2 * math.pi * j / n + R.uniform(-0.3, 0.3)) * rr * R.uniform(0.6, 1.3), math.sin(2 * math.pi * j / n + R.uniform(-0.3, 0.3)) * rr * R.uniform(0.6, 1.3), 0)) for j in range(n)]
        bm.faces.new(vs); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.008)
        me = bpy.data.meshes.new(f'shard{i}'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f'shard{i}', me); bpy.context.collection.objects.link(o)
        o.data.materials.append(M['glass'])
        dx, dy = (px - hx) / (d + 0.05), (py - hy) / (d + 0.05); sp = R.uniform(0.4, 1.6) / (0.5 + d)
        v = Vector((dx * sp, dy * sp, R.uniform(0.3, 1.8) / (0.6 + d))); spin = Vector((R.uniform(-12, 12), R.uniform(-12, 12), R.uniform(-6, 6)))
        o.location = (px, py, gz); o.hide_render = True; o.keyframe_insert('hide_render', frame=HIT - 1); o.hide_render = False; o.keyframe_insert('hide_render', frame=HIT)
        for f in range(HIT, END + 1, 2):
            s = (f - HIT) / FPS; t = s * 0.15 if s < 3.2 else 0.48 + (s - 3.2) * 1.0   # 3 s of slow motion, then real time
            t = min(t, 1.5); z = gz + v.z * t - 4.9 * t * t
            z = max(0.004, z) if (px > x + 0.8 or px < x - 0.8 or py > y + 0.4 or py < y - 0.4 or z > 0.95) else max(0.95, z)
            o.location = (px + v.x * t, py + v.y * t, z); o.rotation_euler = tuple(c * min(t, 0.6) for c in spin)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    # a burst of light at impact
    bpy.ops.object.light_add(type='POINT', location=(hx, hy, gz + 0.05)); fl = bpy.context.object; fl.data.color = (0.8, 0.9, 1); fl.data.shadow_soft_size = 0.05
    for f, e in ((HIT - 1, 0), (HIT, 120), (HIT + 8, 0)): fl.data.energy = e; fl.data.keyframe_insert('energy', frame=f)

def police():
    for k, (col, ph) in enumerate((((1, 0.05, 0.05), 0), ((0.1, 0.2, 1), 1))):
        bpy.ops.object.light_add(type='AREA', location=(-1.5 + 3 * k, -7.2, 2.4), rotation=(math.radians(-90), 0, 0)); l = bpy.context.object
        l.data.size = 2.5; l.data.color = col
        for f in range(700, END + 1, 4):
            l.data.energy = 900 if ((f // 8 + ph) % 2 == 0) else 0; l.data.keyframe_insert('energy', frame=f)
        l.data.energy = 0; l.data.keyframe_insert('energy', frame=699)

def camera(sc, nk):
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    bpy.ops.object.empty_add(location=(0, 0, 1)); tgt = bpy.context.object; tgt.name = 'target'
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt
    shots = [  # (f0, f1, cam0, cam1, tgt0, tgt1, lens, fstop)
        (1, 170, (3.2, 4.8, 1.55), (2.4, 4.6, 1.5), (0.2, -5, 1.2), (0, 2.4, 1.2), 30, 4.0),          # from the back: they walk in
        (171, 290, (0.22, 3.12, 1.26), (-0.18, 3.16, 1.24), (0, 3.76, 1.22), (0, 3.76, 1.22), 70, 4.0),     # the necklace
        (291, 390, (1.6, 4.7, 0.9), (1.3, 4.6, 1.0), (-0.1, 2.8, 1.55), (-0.1, 2.8, 1.6), 38, 3.5),     # they stand there, low angle
        (391, 560, (1.05, 2.85, 1.85), (1.15, 2.8, 1.8), (0.05, 3.8, 1.3), (0.05, 3.8, 1.28), 40, 8.0),  # the smash, slow motion
        (561, 700, (3.9, -0.8, 3.0), (3.7, -2.6, 3.1), (0, 3.2, 0.7), (0, 1.0, 0.8), 26, 6.0),          # they run, glass everywhere
        (701, 864, (3.3, 5.0, 1.6), (3.0, 4.6, 1.55), (0, -6, 1.3), (0, -6, 1.3), 30, 5.0)]             # empty store, sirens
    for f0, f1, c0, c1, t0, t1, lens, fs in shots:
        for f, cp, tp in ((f0, c0, t0), (f1, c1, t1)):
            cam.location = cp; cam.keyframe_insert('location', frame=f); tgt.location = tp; tgt.keyframe_insert('location', frame=f)
            cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f); cam.data.dof.aperture_fstop = fs; cam.data.keyframe_insert('dof.aperture_fstop', frame=f)
    return cam

def curves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except Exception: return [c for l in ad.action.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]

def cuts():
    for idb in [o for o in bpy.data.objects if o.type in ('CAMERA', 'EMPTY') and o.name in ('Camera', 'target')] + [c for c in bpy.data.cameras]:
        for fc in curves_of(idb):
            for i, kp in enumerate(fc.keyframe_points):
                kp.interpolation = 'CONSTANT' if i % 2 == 1 else 'BEZIER'
                if i % 2 == 0: kp.easing = 'EASE_IN_OUT'

def build():
    sc = clean(); M, cases, nk = store()
    if not os.environ.get('NOPEOPLE'): people(M)
    hammer(M); shatter(M, [c for c in cases if c[0] == 2][0]); police(); camera(sc, nk); cuts()
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SAMPLES', 48)); sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 10; sc.cycles.glossy_bounces = 4; sc.cycles.caustics_refractive = False
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    return sc

if __name__ == '__main__':
    sc = build(); mode = sys.argv[1]
    if mode == 'still':
        sc.render.resolution_percentage = int(sys.argv[4]) if len(sys.argv) > 4 else 40
        for f in sys.argv[2].split(','):
            sc.frame_set(int(f)); sc.render.filepath = f'{sys.argv[3]}_{f}.png'; bpy.ops.render.render(write_still=True)
    elif mode == 'render':
        f0, f1, d = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; os.makedirs(d, exist_ok=True)
        sc.render.resolution_percentage = int(sys.argv[5]) if len(sys.argv) > 5 else 100
        sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
        sc.frame_start, sc.frame_end = f0, f1; sc.render.filepath = os.path.join(d, 'f_'); bpy.ops.render.render(animation=True)
