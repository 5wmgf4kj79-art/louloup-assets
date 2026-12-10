import bpy, bmesh, math, json, sys, os
from mathutils import Vector, Matrix, Euler

FPS = 24
NF = 240
W = os.environ.get('L3D', '/home/claude/loulou3d')
OUT_BLEND = os.path.join(W, 'loulou.blend')

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.6, sheen=0.0, coat=0.0, emis=0.0, sss=0.0, bump=0.0, var=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Roughness'].default_value = 0.35
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Subsurface Weight'].default_value = sss
    if sss:
        p.inputs['Subsurface Radius'].default_value = (0.03, 0.015, 0.01)
    if emis:
        p.inputs['Emission Color'].default_value = (*color, 1)
        p.inputs['Emission Strength'].default_value = emis
    if bump or var:
        tc = nt.nodes.new('ShaderNodeTexCoord')
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 260
        n.inputs['Detail'].default_value = 3
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1, 1, 3.5)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        b = nt.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.004
        nt.links.new(n.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    if var:
        n2 = nt.nodes.new('ShaderNodeTexNoise')
        n2.inputs['Scale'].default_value = 9
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.inputs['A'].default_value = (*color, 1)
        mix.inputs['B'].default_value = (*(c * (1 - var) for c in color), 1)
        nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
        nt.links.new(n2.outputs['Fac'], mix.inputs['Factor'])
        nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
    return m

M_FUR = mat('fur', (0.235, 0.205, 0.285), rough=0.75, sheen=0.7, sss=0.05, bump=0.35, var=0.25)
M_CREAM = mat('cream', (0.93, 0.78, 0.66), rough=0.7, sheen=0.6, sss=0.12, bump=0.3, var=0.1)
M_PINK = mat('pink', (0.85, 0.36, 0.33), rough=0.6, sheen=0.3, sss=0.2)
M_NOSE = mat('nose', (0.015, 0.014, 0.018), rough=0.22, coat=0.6)
M_WHITE = mat('eyewhite', (0.88, 0.88, 0.88), rough=0.12, coat=1.0, sss=0.05)
M_IRIS = mat('iris', (0.20, 0.055, 0.015), rough=0.15, coat=1.0)
M_PUPIL = mat('pupil', (0.005, 0.004, 0.004), rough=0.1, coat=1.0)
M_SHINE = mat('shine', (1, 1, 1), rough=0.1, emis=4.0)
M_INK = mat('ink', (0.02, 0.016, 0.02), rough=0.55)
M_MOUTH = mat('mouth', (0.16, 0.025, 0.03), rough=0.8)
M_TONGUE = mat('tongue', (0.85, 0.23, 0.26), rough=0.5, sss=0.2)

# ---------------------------------------------------------------- mesh helpers
def mk(name, bm, mats, loc=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.location = loc
    for m in (mats if isinstance(mats, list) else [mats]):
        me.materials.append(m)
    return o

def add_ell(bm, c, r, rot=(0, 0, 0), seg=40, mat_index=0, shape=None):
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=seg, v_segments=seg // 2, radius=1)
    if shape:
        for v in tmp.verts:
            v.co = shape(v.co)
    M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1))
    bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index
    me = bpy.data.meshes.new('_t')
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)

def ell(name, c, r, m, rot=(0, 0, 0), seg=40, shape=None):
    bm = bmesh.new()
    add_ell(bm, c, r, rot, seg, 0, shape)
    return mk(name, bm, m)

def add_cone(bm, base, direction, r, depth, flat=1.0, seg=20, mat_index=0, bend=0.0):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, segments=seg, radius1=r, radius2=0.0, depth=depth)
    for v in tmp.verts:
        z = v.co.z + depth / 2  # 0..depth
        v.co.z = z
        v.co.y *= flat
        v.co.y += bend * (z / depth) ** 2 * depth
    d = Vector(direction).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    M = Matrix.Translation(base) @ q.to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index
    me = bpy.data.meshes.new('_t')
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)

def catmull(pts, n):
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    segs = len(pts) - 1
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1)
        t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

def tube(name, pts, radii, mats, n=40, seg=20, cap=True, mat_fn=None):
    """Smooth tube along a Catmull-Rom path. radii: function of s in [0,1]. Returns (obj, ring_s list)."""
    C = catmull(pts, n)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (C[i] - C[i - 1]).length)
    S = [l / L[-1] for l in L]
    bm = bmesh.new()
    T = [(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(ref).normalized()
    rings = []
    vs_s = []
    for i in range(n):
        if i > 0:
            N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        r = radii(S[i])
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring.append(bm.verts.new(C[i] + (N * math.cos(a) + B * math.sin(a)) * max(r, 0.0005)))
            vs_s.append(S[i])
        rings.append(ring)
    for i in range(n - 1):
        for j in range(seg):
            f = bm.faces.new((rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]))
            if mat_fn:
                f.material_index = mat_fn((S[i] + S[i + 1]) / 2)
    if cap:
        for idx, sgn in ((0, -1), (n - 1, 1)):
            c = bm.verts.new(C[idx] + T[idx] * sgn * radii(S[idx]) * 0.6)
            vs_s.append(S[idx])
            for j in range(seg):
                a, b = rings[idx][j], rings[idx][(j + 1) % seg]
                f = bm.faces.new((a, b, c) if sgn > 0 else (b, a, c))
                if mat_fn:
                    f.material_index = mat_fn(S[idx])
    o = mk(name, bm, mats)
    return o, vs_s

def subsurf(o, lv=1):
    m = o.modifiers.new('sub', 'SUBSURF')
    m.levels = lv
    m.render_levels = lv
    return m

# ---------------------------------------------------------------- body
HC = Vector((0, 0, 0.99))   # head centre
HR = Vector((0.25, 0.22, 0.22))

def head_shape(co):
    co = co.copy()
    if co.z < 0:
        co.x *= 1 + 0.10 * (-co.z)  # fuller cheeks
    co.y *= 1 - 0.06 * max(0, co.z)
    return co

def head_y(x, z):
    """front surface y of the head at (x,z) (approx)."""
    zn = (z - HC.z) / HR.z
    xn = x / HR.x
    v = 1 - xn * xn - zn * zn
    return -HR.y * math.sqrt(max(v, 0)) * (1 - 0.06 * max(0, zn))

parts = {}  # object -> bone (rigid binding)

head = ell('head', HC, HR, M_FUR, seg=56, shape=head_shape)
parts[head] = 'head'
face = ell('face_patch', (0, -0.11, 0.90), (0.20, 0.13, 0.10), M_CREAM, seg=48)
parts[face] = 'head'
muz = ell('muzzle', (0, -0.20, 0.92), (0.11, 0.09, 0.075), M_CREAM, seg=48)
parts[muz] = 'head'
nose = ell('nose', (0, -0.287, 0.955), (0.046, 0.032, 0.03), M_NOSE, rot=(-0.25, 0, 0), seg=32)
parts[nose] = 'head'

def muz_y(x, z):
    v = 1 - (x / 0.11) ** 2 - ((z - 0.92) / 0.075) ** 2
    return -0.20 - 0.09 * math.sqrt(max(v, 0))

# smile + philtrum
sm_pts = []
for x, z in ((-0.078, 0.918), (-0.064, 0.904), (-0.035, 0.893), (0, 0.889), (0.035, 0.893), (0.064, 0.904), (0.078, 0.918)):
    sm_pts.append((x, muz_y(x, z) - 0.004, z))
smile, _ = tube('smile', sm_pts, lambda s: 0.0058 * (0.45 + 0.55 * math.sin(math.pi * s)), M_INK, n=40, seg=10)
parts[smile] = 'head'
ph_pts = [(0, muz_y(0, 0.928) - 0.003, 0.928), (0, muz_y(0, 0.908) - 0.004, 0.908), (0, muz_y(0, 0.89) - 0.004, 0.890)]
phil, _ = tube('philtrum', ph_pts, lambda s: 0.005, M_INK, n=8, seg=10)
parts[phil] = 'head'

# mouth (cavity + tongue), pivot at the smile centre, opens along the muzzle surface
MOUTH_PIV = Vector((0, muz_y(0, 0.889) + 0.006, 0.889))
bm = bmesh.new()
RZ = 0.028
add_ell(bm, (0, 0, -RZ), (0.047, 0.012, RZ), seg=32, mat_index=0)
add_ell(bm, (0, -0.005, -1.45 * RZ), (0.030, 0.011, 0.45 * RZ), seg=24, mat_index=1)
mouth = mk('mouth', bm, [M_MOUTH, M_TONGUE], loc=MOUTH_PIV)
mouth.rotation_euler = (0.76, 0, 0)
mouth.scale = (1, 1, 0.02)
parts[mouth] = 'head'

# eyes (one object each, pivot at centre => blink = scale z)
eyes = {}
for side, sx in (('L', 1), ('R', -1)):
    c = Vector((0.086 * sx, -0.168, 1.022))
    bm = bmesh.new()
    add_ell(bm, (0, 0, 0), (0.068, 0.042, 0.082), seg=40, mat_index=0)
    ix = -0.011 * sx
    add_ell(bm, (ix, -0.0335, -0.004), (0.043, 0.012, 0.050), seg=32, mat_index=1)
    add_ell(bm, (ix, -0.0405, -0.006), (0.025, 0.009, 0.030), seg=24, mat_index=2)
    add_ell(bm, (ix + 0.014, -0.049, 0.016), (0.0115, 0.004, 0.0115), seg=16, mat_index=3)
    add_ell(bm, (ix - 0.012, -0.0475, -0.02), (0.0055, 0.003, 0.0055), seg=12, mat_index=3)
    e = mk('eye_' + side, bm, [M_WHITE, M_IRIS, M_PUPIL, M_SHINE], loc=c)
    e.rotation_euler = (0, 0, 0.16 * sx)
    eyes[side] = e
    parts[e] = 'head'

# eyebrows
brows = {}
for side, sx in (('L', 1), ('R', -1)):
    pts = []
    for x, z in ((0.035, 1.118), (0.07, 1.136), (0.11, 1.137), (0.145, 1.118)):
        pts.append((x * sx, head_y(x, z) - 0.008, z))
    b, _ = tube('brow_' + side, pts, lambda s: 0.0135 * (0.55 + 0.45 * math.sin(math.pi * min(1, s * 1.15))), M_INK, n=24, seg=12)
    brows[side] = b
    parts[b] = 'head'

# head tufts (fringe on top) + cheek fluff
bm = bmesh.new()
for x, d, r, dep in ((-0.06, (-0.45, -0.6, 1), 0.06, 0.10), (0.0, (0.05, -0.75, 1), 0.065, 0.115),
                     (0.06, (0.5, -0.55, 1), 0.058, 0.095), (-0.02, (-0.2, 0.3, 1), 0.05, 0.08), (0.035, (0.3, 0.3, 1), 0.05, 0.075)):
    z = 1.165
    y = head_y(x, z) * 0.55
    add_cone(bm, (x, y, z), d, r, dep, flat=0.5, bend=-0.35, seg=24)
for sx in (1, -1):
    for z, d, r, dep in ((0.975, (1, -0.15, 0.2), 0.06, 0.085), (1.035, (1, 0.0, 0.5), 0.05, 0.07)):
        add_cone(bm, (0.2 * sx, -0.02, z), (d[0] * sx, d[1], d[2]), r, dep, flat=0.5, seg=24)
tufts = mk('tufts', bm, M_FUR)
parts[tufts] = 'head'
bm = bmesh.new()
for sx in (1, -1):
    for z, d, r, dep in ((0.905, (1, -0.35, -0.25), 0.06, 0.09), (0.86, (0.8, -0.4, -0.7), 0.05, 0.08)):
        add_cone(bm, (0.165 * sx, -0.08, z), (d[0] * sx, d[1], d[2]), r, dep, flat=0.5, seg=24)
# chest fluff
for x, d in ((-0.06, (-0.3, -0.4, -1)), (0.0, (0, -0.45, -1)), (0.06, (0.3, -0.4, -1)), (-0.03, (-0.1, -0.6, -1)), (0.03, (0.1, -0.6, -1))):
    add_cone(bm, (x, -0.13, 0.80), d, 0.05, 0.12, flat=0.6)
cheeks = mk('cheek_fluff', bm, M_CREAM)
parts[cheeks] = 'head'

# ears
ears = {}
for side, sx in (('L', 1), ('R', -1)):
    bm = bmesh.new()
    base = Vector((0.13 * sx, 0.03, 1.15))
    d = Vector((0.36 * sx, 0.12, 1))
    add_cone(bm, base, d, 0.096, 0.24, flat=0.42, seg=24, mat_index=0)
    add_cone(bm, base + Vector((0.004 * sx, -0.033, 0.025)), d, 0.062, 0.165, flat=0.25, seg=24, mat_index=1)
    add_cone(bm, base + Vector((0.0, -0.045, 0.0)), (0.1 * sx, -0.3, 1), 0.03, 0.08, flat=0.5, mat_index=2)
    e = mk('ear_' + side, bm, [M_FUR, M_PINK, M_CREAM])
    ears[side] = e
    parts[e] = 'ear.' + side

# torso
def torso_shape(co):
    co = co.copy()
    k = 1 + 0.13 * (-co.z)
    co.x *= k
    co.y *= k
    return co
torso = ell('torso', (0, 0, 0.565), (0.18, 0.15, 0.235), M_FUR, seg=48, shape=torso_shape)
parts[torso] = 'spine'
belly = ell('belly', (0, -0.075, 0.55), (0.125, 0.09, 0.19), M_CREAM, seg=48)
parts[belly] = 'spine'

# hands & feet
hands = {}
feet = {}
for side, sx in (('L', 1), ('R', -1)):
    bm = bmesh.new()
    hc = Vector((0.29 * sx, -0.005, 0.385))
    add_ell(bm, hc, (0.058, 0.052, 0.062), seg=32)
    for k, (dy, dz) in enumerate(((-0.03, -0.05), (0.0, -0.058), (0.03, -0.05))):
        add_ell(bm, hc + Vector((0.004 * sx, dy, dz)), (0.024, 0.022, 0.026), seg=20)
    add_ell(bm, hc + Vector((-0.03 * sx, -0.04, 0.005)), (0.022, 0.02, 0.03), rot=(0.4, 0, 0), seg=20)
    hands[side] = mk('hand_' + side, bm, M_CREAM)
    parts[hands[side]] = 'hand.' + side
    bm = bmesh.new()
    fc = Vector((0.12 * sx, -0.045, 0.052))
    add_ell(bm, fc, (0.085, 0.13, 0.06), seg=36)
    for dx in (-0.035, 0.0, 0.035):
        add_ell(bm, fc + Vector((dx * sx, -0.105, -0.008)), (0.03, 0.035, 0.035), seg=20)
    feet[side] = mk('foot_' + side, bm, M_CREAM)
    parts[feet[side]] = 'foot.' + side

# ---------------------------------------------------------------- armature
arm_data = bpy.data.armatures.new('rig')
rig = bpy.data.objects.new('rig', arm_data)
col.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
EB = arm_data.edit_bones
def bone(name, h, t, parent=None, roll_vec=(0, 1, 0), deform=True):
    b = EB.new(name)
    b.head = h
    b.tail = t
    b.align_roll(Vector(roll_vec))
    if parent:
        b.parent = EB[parent]
        b.use_connect = False
    b.use_deform = deform
    return b
UP = (0, -1, 0)
bone('root', (0, 0, 0), (0, 0, 0.2), roll_vec=UP, deform=False)
bone('hips', (0, 0, 0.40), (0, 0, 0.56), 'root', UP)
bone('spine', (0, 0, 0.56), (0, 0, 0.78), 'hips', UP)
bone('head', (0, 0, 0.80), (0, 0, 1.05), 'spine', UP)
ARM = {}
for side, sx in (('L', 1), ('R', -1)):
    bone('ear.' + side, (0.13 * sx, 0.03, 1.15), (0.20 * sx, 0.055, 1.36), 'head', UP)
    sh, el, wr, ht = (0.16 * sx, 0, 0.73), (0.218 * sx, 0, 0.575), (0.272 * sx, 0, 0.43), (0.292 * sx, 0, 0.35)
    ARM[side] = (sh, el, wr)
    bone('upperarm.' + side, sh, el, 'spine')
    bone('forearm.' + side, el, wr, 'upperarm.' + side)
    bone('hand.' + side, wr, ht, 'forearm.' + side)
    bone('thigh.' + side, (0.10 * sx, 0, 0.44), (0.11 * sx, 0, 0.265), 'hips')
    bone('shin.' + side, (0.11 * sx, 0, 0.265), (0.12 * sx, 0, 0.09), 'thigh.' + side)
    bone('foot.' + side, (0.12 * sx, 0, 0.09), (0.12 * sx, -0.06, 0.0), 'shin.' + side)
TAIL = [(0, 0.12, 0.40), (-0.17, 0.23, 0.36), (-0.29, 0.20, 0.47), (-0.31, 0.11, 0.62)]
bone('tail1', TAIL[0], TAIL[1], 'hips', (0, 0, 1))
bone('tail2', TAIL[1], TAIL[2], 'tail1', (0, 0, 1))
bone('tail3', TAIL[2], TAIL[3], 'tail2', (0, 0, 1))
bpy.ops.object.mode_set(mode='OBJECT')

def bind(o, weights):
    """weights: list per vertex of {bone: w} or a single bone name."""
    o.parent = rig
    if isinstance(weights, str):
        vg = o.vertex_groups.new(name=weights)
        vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    else:
        groups = {}
        for i, wd in enumerate(weights):
            for b, w in wd.items():
                if w <= 0:
                    continue
                if b not in groups:
                    groups[b] = o.vertex_groups.new(name=b)
                groups[b].add([i], w, 'REPLACE')
    md = o.modifiers.new('arm', 'ARMATURE')
    md.object = rig
    # armature before subsurf
    while o.modifiers.find('arm') > 0:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_move_up(modifier='arm')

def sstep(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

for o, b in parts.items():
    bind(o, b)

# limbs (smooth tubes, skinned)
for side, sx in (('L', 1), ('R', -1)):
    sh, el, wr = ARM[side]
    shp = (sh[0] - 0.02 * sx, 0, sh[2] + 0.01)
    o, S = tube('arm_' + side, [shp, sh, el, wr, (0.282 * sx, 0, 0.40)], lambda s: 0.062 - 0.014 * s, M_FUR, n=36, seg=20)
    le = 0.5  # elbow at the middle control point
    W = []
    for s in S:
        f = sstep(le - 0.07, le + 0.07, s)
        W.append({'upperarm.' + side: 1 - f, 'forearm.' + side: f})
    bind(o, W)
    subsurf(o)
    o, S = tube('leg_' + side, [(0.095 * sx, 0, 0.50), (0.10 * sx, 0, 0.44), (0.11 * sx, 0, 0.265), (0.12 * sx, 0, 0.09), (0.12 * sx, -0.01, 0.06)],
                lambda s: 0.088 - 0.018 * s, M_FUR, n=36, seg=20)
    W = []
    for s in S:
        f = sstep(0.47, 0.6, s)
        W.append({'thigh.' + side: 1 - f, 'shin.' + side: f})
    bind(o, W)
    subsurf(o)

# tail
tpts = [(0, 0.10, 0.41)] + TAIL[:3] + [(-0.31, 0.13, 0.58), (-0.29, 0.07, 0.67)]
def tail_r(s):
    return 0.035 + 0.085 * math.sin(math.pi * min(1, s * 1.05)) ** 0.8 if s < 0.97 else 0.01
o, S = tube('tail', tpts, tail_r, [M_FUR, M_CREAM], n=48, seg=22, mat_fn=lambda s: 1 if s > 0.74 else 0)
W = []
for s in S:
    a = sstep(0.18, 0.32, s)
    b = sstep(0.5, 0.64, s)
    W.append({'tail1': 1 - a, 'tail2': a * (1 - b), 'tail3': b})
bind(o, W)
subsurf(o)
# fluffy tip
bm = bmesh.new()
tip = Vector((-0.29, 0.075, 0.655))
for d in ((0.1, -0.2, 1), (-0.5, -0.2, 0.9), (0.5, 0.1, 0.9), (-0.2, 0.5, 0.9)):
    add_cone(bm, tip, d, 0.045, 0.09, flat=0.7, seg=16)
tt = mk('tail_tip', bm, M_CREAM)
bind(tt, 'tail3')

# ---------------------------------------------------------------- shadow catcher
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=12)
floor = mk('floor', bm, M_CREAM, smooth=False)
floor.is_shadow_catcher = True

# ---------------------------------------------------------------- lights & world
def light(name, kind, loc, rot, color, power, size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.color = color
    ld.energy = power
    if kind == 'AREA':
        ld.size = size
        ld.shape = 'DISK'
    if kind == 'SUN':
        ld.angle = math.radians(size)
    o = bpy.data.objects.new(name, ld)
    col.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o

def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

sun = light('sun', 'SUN', (0, 0, 5), (math.radians(28), math.radians(-12), 0), (0.82, 0.94, 1.0), 3.2, 6)
fill = light('fill', 'AREA', (-1.5, -4.5, 1.6), (0, 0, 0), (0.78, 0.88, 1.0), 380, 4)
aim(fill, (0, 0, 0.7))
rim = light('rim', 'AREA', (1.6, 2.6, 2.6), (0, 0, 0), (0.45, 0.9, 1.0), 650, 2.5)
aim(rim, (0, 0, 0.8))
rim2 = light('rim2', 'AREA', (-1.8, 2.2, 1.8), (0, 0, 0), (0.6, 0.6, 1.0), 380, 2.0)
aim(rim2, (0, 0, 0.8))
bounce = light('bounce', 'AREA', (0, -1.2, -0.3), (0, 0, 0), (1.0, 0.86, 0.62), 70, 2.5)
aim(bounce, (0, 0, 0.9))
for l in (fill, rim, rim2, bounce):
    l.parent = None

world = bpy.data.worlds.new('w')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.13, 0.26, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
sc.world = world

# ---------------------------------------------------------------- camera
cd = bpy.data.cameras.new('cam')
cd.lens = 35
cd.sensor_width = 36
cd.shift_y = 0.10
cam = bpy.data.objects.new('cam', cd)
col.objects.link(cam)
cam.rotation_euler = (math.radians(90), 0, 0)
cam.location = (0, -3.7, 0.5)
sc.camera = cam

# ---------------------------------------------------------------- render settings
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 24
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.render.film_transparent = True
sc.render.use_persistent_data = True
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.fps = FPS
sc.frame_start = 0
sc.frame_end = NF - 1
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
try:
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -1.1
except Exception as e:
    print('look', e)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print('BUILD OK', len(bpy.data.objects))
