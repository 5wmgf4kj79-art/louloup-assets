import bpy, math, json, sys, os
from mathutils import Vector

W = os.environ.get('L3D', '/home/claude/loulou3d')
BLEND = os.path.join(W, 'loulou.blend')
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
FPS = sc.render.fps
NF = sc.frame_end + 1
BEAT = 60 / 152.0
rig = bpy.data.objects['rig']
PB = rig.pose.bones
for pb in PB:
    pb.rotation_mode = 'XYZ'

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ss(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)

def win(t, a, b, c, d):
    """0 -> 1 between a..b, 1 -> 0 between c..d"""
    return ss(a, b, t) * (1 - ss(c, d, t))

def pulse(t, t0, width=0.18):
    x = (t - t0) / width
    return math.exp(-x * x * 4) if -1.5 < x < 1.5 else 0.0

# ------------------------------------------------------------------ travel path
P0 = Vector((0.55, 2.3))
P1 = Vector((0.0, 0.0))
T_STOP = 2.62
speeds = []
for f in range(NF):
    u = f / FPS / T_STOP
    speeds.append(1.0 if u < 0.72 else (0.5 + 0.5 * math.cos(math.pi * clamp((u - 0.72) / 0.28))) if u < 1 else 0.0)
tot = sum(speeds)
cum = [0.0]
for v in speeds[:-1]:
    cum.append(cum[-1] + v)
def travel(f):
    return cum[f] / tot

# ------------------------------------------------------------------ poses
CH = {}  # (bone, idx) -> list of values per frame

def arm(P, side, flex, abd, bend, twist=0.0):
    s = 1 if side == 'L' else -1
    P[('upperarm.' + side, 0)] = flex
    P[('upperarm.' + side, 1)] = twist * s
    P[('upperarm.' + side, 2)] = -abd * s
    P[('forearm.' + side, 0)] = bend

def base_pose(t):
    P = {}
    br = 0.02 * math.sin(2 * math.pi * t / (BEAT * 4))
    arm(P, 'L', 0.05, 0.08 + br, -0.2)
    arm(P, 'R', 0.05, 0.08 + br, -0.2)
    return P

def walk_pose(t, amp):
    P = base_pose(t)
    ph = math.pi * t / BEAT + math.pi / 2
    sw = math.sin(ph)
    arm(P, 'L', 0.45 * amp * sw, 0.12, -0.35 - 0.15 * amp * max(0, -sw))
    arm(P, 'R', -0.45 * amp * sw, 0.12, -0.35 - 0.15 * amp * max(0, sw))
    P[('spine', 1)] = -0.10 * amp * sw
    P[('hips', 1)] = 0.12 * amp * sw
    P[('spine', 2)] = 0.04 * amp * math.cos(ph)
    P[('spine', 0)] = 0.06 * amp
    P[('head', 0)] = -0.06 * amp + 0.03 * amp * math.cos(2 * ph)
    return P

def open_pose(t):
    P = {}
    k = t - 2.64
    wob = 0.08 * math.exp(-k * 5) * math.sin(k * 22)
    arm(P, 'L', -0.3, 1.3 + wob, -0.45)
    arm(P, 'R', -0.3, 1.3 + wob, -0.45)
    P[('spine', 0)] = -0.12
    P[('head', 2)] = 0.12 + 0.05 * math.sin(2 * math.pi * t / BEAT)
    P[('head', 0)] = -0.05
    return P

def mask_pose(t):
    P = {}
    arm(P, 'L', -0.75, 2.35, -0.25)
    arm(P, 'R', -0.75, 2.35, -0.25)
    P[('head', 0)] = 0.06 + 0.04 * math.sin(2 * math.pi * t / BEAT)
    P[('spine', 0)] = 0.04
    return P

COUNTS = (4.98, 5.28, 5.72)
def count_pose(t):
    P = {}
    pu = sum(pulse(t, c, 0.22) for c in COUNTS)
    arm(P, 'R', -0.45 - 0.15 * pu, 2.3 + 0.25 * pu, -0.5 + 0.35 * pu)
    arm(P, 'L', 0.0, 0.35, -0.9)
    P[('head', 0)] = 0.14 * pu - 0.04
    P[('head', 2)] = -0.08
    P[('spine', 2)] = -0.05
    return P

def crouch_pose(t, depth=1.0):
    P = {}
    arm(P, 'L', 0.75 * depth, 0.25, -0.3)
    arm(P, 'R', 0.75 * depth, 0.25, -0.3)
    P[('spine', 0)] = 0.28 * depth
    P[('head', 0)] = -0.18 * depth
    for s in 'LR':
        P[('thigh.' + s, 0)] = -0.75 * depth
        P[('shin.' + s, 0)] = 1.35 * depth
        P[('foot.' + s, 0)] = -0.6 * depth
    P[('hips', 'loc')] = -0.075 * depth
    return P

def dive_pose(t):
    P = {}
    arm(P, 'L', -0.4, 2.2, -0.12)
    arm(P, 'R', -0.4, 2.2, -0.12)
    P[('spine', 0)] = -0.12
    P[('head', 0)] = -0.2
    for s in 'LR':
        P[('thigh.' + s, 0)] = 0.18
        P[('shin.' + s, 0)] = 0.35
        P[('foot.' + s, 0)] = 0.45
    return P

def land_pose(t):
    P = crouch_pose(t, 0.55)
    arm(P, 'L', -0.3, 1.0, -0.4)
    arm(P, 'R', -0.3, 1.0, -0.4)
    return P

def dance_pose(t):
    P = {}
    b = (t - 7.12) / BEAT
    side = math.sin(math.pi * b)
    up = 0.5 + 0.5 * math.cos(math.pi * b)
    arm(P, 'L', -0.4 - 0.8 * max(0, side), 0.55, -0.9)
    arm(P, 'R', -0.4 - 0.8 * max(0, -side), 0.55, -0.9)
    P[('spine', 2)] = 0.07 * side
    P[('head', 2)] = -0.12 * side
    bounce = abs(math.cos(math.pi * b))
    for s in 'LR':
        P[('thigh.' + s, 0)] = -0.18 * (1 - bounce)
        P[('shin.' + s, 0)] = 0.36 * (1 - bounce)
        P[('foot.' + s, 0)] = -0.18 * (1 - bounce)
    P[('hips', 'loc')] = -0.02 * (1 - bounce)
    return P

def swim_keys(p):
    # (flex, abd, bend) along the breaststroke cycle
    K = [(0.0, (-1.55, 0.12, -0.15)), (0.45, (-0.95, 1.25, -0.55)), (0.72, (-0.7, 0.2, -1.9)), (1.0, (-1.55, 0.12, -0.15))]
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= p <= b:
            u = ss(0, 1, (p - a) / (b - a))
            return tuple(x + (y - x) * u for x, y in zip(va, vb))
    return K[0][1]

def swim_pose(t):
    P = {}
    p = ((t - 8.04) / (2 * BEAT)) % 1.0
    fl, ab, be = swim_keys(p)
    arm(P, 'L', fl, ab, be)
    arm(P, 'R', fl, ab, be)
    P[('spine', 2)] = 0.07 * math.sin(2 * math.pi * p)
    P[('spine', 0)] = 0.08
    P[('head', 2)] = -0.08 * math.sin(2 * math.pi * p)
    P[('head', 0)] = -0.06
    bounce = abs(math.cos(math.pi * (t - 8.04) / BEAT))
    for s in 'LR':
        P[('thigh.' + s, 0)] = -0.15 * (1 - bounce)
        P[('shin.' + s, 0)] = 0.3 * (1 - bounce)
        P[('foot.' + s, 0)] = -0.15 * (1 - bounce)
    P[('hips', 'loc')] = -0.018 * (1 - bounce)
    return P

def blend(t):
    base = base_pose(t)
    layers = []
    w_walk = 1 - ss(2.42, 2.70, t)
    amp = speeds[min(NF - 1, int(t * FPS))]
    layers.append((w_walk, walk_pose(t, amp)))
    layers.append((win(t, 2.60, 2.80, 3.62, 3.86), open_pose(t)))
    layers.append((win(t, 3.72, 3.98, 4.80, 5.00), mask_pose(t)))
    layers.append((win(t, 4.86, 5.02, 5.86, 6.0), count_pose(t)))
    layers.append((win(t, 5.86, 6.06, 6.10, 6.18), crouch_pose(t)))
    layers.append((win(t, 6.10, 6.24, 6.55, 6.68), dive_pose(t)))
    layers.append((win(t, 6.58, 6.66, 6.80, 7.00), land_pose(t)))
    layers.append((win(t, 6.88, 7.10, 7.92, 8.08), dance_pose(t)))
    layers.append((ss(7.95, 8.12, t), swim_pose(t)))
    keys = set(base)
    for _, P in layers:
        keys |= set(P)
    out = {}
    W = sum(w for w, _ in layers)
    for k in keys:
        b = base.get(k, 0.0)
        if W < 1e-6:
            out[k] = b
            continue
        acc = sum(w * P.get(k, b) for w, P in layers) / W
        out[k] = b + (acc - b) * min(1.0, W)
    return out

# ------------------------------------------------------------------ legs during walk (not springed)
def legs(t):
    P = {}
    amp = speeds[min(NF - 1, int(t * FPS))] * (1 - ss(2.42, 2.70, t))
    ph = math.pi * t / BEAT + math.pi / 2
    A = 0.42 * amp
    drop = 0.0
    for s, sg in (('L', 1), ('R', -1)):
        th = -A * math.sin(ph) * sg
        swing = max(0.0, math.cos(ph) * sg)  # moving forward
        kn = 0.08 * amp + 0.85 * amp * swing ** 1.5
        P[('thigh.' + s, 0)] = th
        P[('shin.' + s, 0)] = kn
        P[('foot.' + s, 0)] = -(th + kn) * 0.9
        drop = max(drop, 0.34 * (1 - math.cos(th)))
    P[('hips', 'loc')] = -drop - 0.012 * amp * abs(math.sin(ph))
    return P

# ------------------------------------------------------------------ compute channels
frames = range(NF)
targets = []
for f in frames:
    t = f / FPS
    P = blend(t)
    L = legs(t)
    for k, v in L.items():
        P[k] = P.get(k, 0.0) + v
    targets.append(P)
allk = set()
for P in targets:
    allk |= set(P)

def spring(vals, hz=3.2, zeta=0.55, sub=8):
    w = 2 * math.pi * hz
    x, v = vals[0], 0.0
    out = []
    dt = 1 / FPS / sub
    for tg in vals:
        for _ in range(sub):
            a = w * w * (tg - x) - 2 * zeta * w * v
            v += a * dt
            x += v * dt
        out.append(x)
    return out

series = {}
for k in allk:
    vals = [P.get(k, 0.0) for P in targets]
    b = k[0]
    if b.startswith(('upperarm', 'forearm', 'hand')):
        vals = spring(vals, 3.4, 0.5)
    elif b in ('spine', 'head'):
        vals = spring(vals, 2.8, 0.55)
    series[k] = vals

# secondary: ears, tail
for f in frames:
    t = f / FPS
    land = math.exp(-max(0, t - 6.62) * 6) * (t > 6.62)
    for s, sg in (('L', 1), ('R', -1)):
        series.setdefault(('ear.' + s, 0), [0] * NF)[f] = 0.06 * math.sin(2 * math.pi * t / BEAT) + 0.5 * land * math.sin((t - 6.62) * 25)
        series.setdefault(('ear.' + s, 2), [0] * NF)[f] = -sg * (0.05 * math.sin(2 * math.pi * t / (2 * BEAT) + 1) - 0.06)
    for i, b in enumerate(('tail1', 'tail2', 'tail3')):
        series.setdefault((b, 2), [0] * NF)[f] = 0.22 * math.sin(2 * math.pi * 1.6 * t - 0.9 * i)
        series.setdefault((b, 0), [0] * NF)[f] = 0.06 * math.sin(2 * math.pi * 0.8 * t - 0.7 * i)

# ------------------------------------------------------------------ write bone keys
for f in frames:
    for pb in PB:
        if pb.name == 'root':
            continue
        r = [series.get((pb.name, i), [0] * NF)[f] for i in range(3)]
        pb.rotation_euler = r
        pb.keyframe_insert('rotation_euler', frame=f)
    PB['hips'].location = (0, series.get(('hips', 'loc'), [0] * NF)[f], 0)
    PB['hips'].keyframe_insert('location', frame=f)

# ------------------------------------------------------------------ root motion + jump
for f in frames:
    t = f / FPS
    u = travel(f)
    p = P0 + (P1 - P0) * u
    d = (P1 - P0).normalized()
    yaw_walk = math.atan2(-d.x, d.y) if False else -math.asin(clamp(-d.x, -1, 1))
    yaw = yaw_walk * (1 - ss(2.0, 2.75, t))
    z = 0.0
    if 6.14 <= t <= 6.64:
        k = (t - 6.14) / 0.5
        z = 0.34 * 4 * k * (1 - k)
    rig.location = (p.x, p.y, z)
    rig.rotation_euler = (0, 0, yaw)
    rig.keyframe_insert('location', frame=f)
    rig.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ face: lip sync, blinks, brows
SYL = [(1.50, 1.90, 'ou'), (1.94, 2.22, 'ou'), (2.24, 2.46, 'ou'), (2.48, 2.64, 'ou'),
       (2.66, 2.79, 'i'), (2.79, 2.94, 'i'), (2.95, 3.20, 'ou'), (3.21, 3.66, 'ou'),
       (3.70, 3.98, 'e'), (4.00, 4.60, 'o'), (4.62, 4.97, 'a'),
       (4.99, 5.27, 'a'), (5.29, 5.70, 'eu'), (5.73, 6.12, 'in'),
       (6.15, 6.44, 'o'), (6.46, 7.10, 'o'),
       (8.06, 8.70, 'a'), (8.74, 9.24, 'a'), (9.27, 9.40, 'a'), (9.41, 9.57, 'e'), (9.59, 9.85, 'ou'), (9.86, 10.4, 'ou')]
VIS = {'a': (1.0, 1.15), 'e': (0.62, 1.2), 'i': (0.38, 1.35), 'o': (0.85, 0.78), 'ou': (0.55, 0.62), 'eu': (0.5, 0.72), 'in': (0.62, 1.0)}
try:
    env = json.load(open(os.path.join(W, 'audio.json')))['env']
except Exception:
    env = [0.5] * NF
op, wd = [], []
for f in frames:
    t = f / FPS
    o_, w_ = 0.0, 1.0
    for a, b, v in SYL:
        if a - 0.05 <= t <= b + 0.02:
            rise = clamp((t - a + 0.05) / 0.07)
            fall = clamp((b + 0.02 - t) / 0.09)
            amt = rise * (0.35 + 0.65 * fall)
            vo, vw = VIS[v]
            mod = 0.85 + 0.3 * clamp(env[min(f, len(env) - 1)], 0, 1.3)
            if amt * vo * mod > o_:
                o_, w_ = amt * vo * mod, vw
    op.append(o_)
    wd.append(w_)
op = spring(op, 9, 0.75)
wd = spring(wd, 7, 0.8)
mouth = bpy.data.objects['mouth']
for f in frames:
    mouth.scale = (0.9 * wd[f] + 0.1, 1.0, max(0.02, op[f] * 1.05))
    mouth.keyframe_insert('scale', frame=f)

BLINKS = (1.05, 3.93, 7.4, 9.25)
eyes = [bpy.data.objects['eye_L'], bpy.data.objects['eye_R']]
brows = [bpy.data.objects['brow_L'], bpy.data.objects['brow_R']]
for f in frames:
    t = f / FPS
    bl = max([pulse(t, b, 0.14) for b in BLINKS] + [0])
    for e in eyes:
        e.scale = (1, 1, max(0.08, 1 - 0.95 * bl))
        e.keyframe_insert('scale', frame=f)
    raise_ = 0.013 * win(t, 2.55, 2.75, 3.6, 3.9) + 0.016 * win(t, 6.05, 6.2, 6.6, 6.9) + 0.006 * win(t, 7.9, 8.1, 20, 21) + 0.005 * win(t, 1.3, 1.5, 2.5, 2.6)
    for b in brows:
        b.location = (0, 0, raise_)
        b.keyframe_insert('location', frame=f)

# ------------------------------------------------------------------ camera
cam = sc.camera
for f in frames:
    t = f / FPS
    u = ss(0, 10, t)
    cam.location = (0.06 * (1 - u), -3.85 + 0.45 * u, 0.5)
    cam.keyframe_insert('location', frame=f)

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print('ANIM OK')
