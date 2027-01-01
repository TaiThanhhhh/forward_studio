"""Con vật dựng liền khối cho phim: hươu cao cổ (đốm lưới, cổ uốn theo từng đốt, mạch máu nhìn xuyên da) và chó ngủ có lông thật.

Đơn vị mét, mặt hướng −y (hươu) hoặc −x (chó), chân ở z = 0."""
import math

import anatomy as A
import body_kit as BK
import bpy
import clips_pov as V
import inner
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector


def _fused(name, balls, tubes, mat, voxel, soft):
    k = Q.Kit()
    for at, r, sc in balls:
        k.ball(at, r, None, 28, sc)
    for pts, r, radii in tubes:
        k.tube(pts, r, None, n=22, res=8, radii=radii)
    return BK.blend(name, k, mat, voxel, soft)


def bend(S, ob, joints, angle, parent=None):
    """Uốn lưới theo chuỗi đốt nằm trong mặt phẳng y–z. angle(khung, i) = góc gập thêm của đốt i (radian, dương = cúi về −y)."""
    n = len(joints) - 1
    j = [Vector(q) for q in joints]
    arm = bpy.data.objects.new(Q.tagged(f"{ob.name}_rig"), bpy.data.armatures.new(Q.tagged(f"{ob.name}_rig")))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    last = None
    for i in range(n):
        b = arm.data.edit_bones.new(f"b{i}")
        b.head, b.tail, b.parent = j[i], j[i + 1], last
        b.align_roll(Vector((1, 0, 0)).cross((j[i + 1] - j[i]).normalized()))
        last = b
    bpy.ops.object.mode_set(mode="OBJECT")
    co = inner.co_of(ob)
    p = np.array([tuple(q) for q in j])
    t, best = np.zeros(len(co)), np.full(len(co), 1e9)
    for i in range(n):
        d = p[i + 1] - p[i]
        u = ((co - p[i]) @ d) / (d @ d)
        q = np.clip(u, 0, 1)
        far = np.linalg.norm(co - p[i] - q[:, None] * d, axis=1)
        hit = far < best
        t[hit], best[hit] = (i + q)[hit], far[hit]
    for i in range(n):
        w = np.clip(1 - np.abs(t - i - 0.5), 0, 1)
        w[(t < 0.5) & (i == 0) | (t > n - 0.5) & (i == n - 1)] = 1.0
        g = ob.vertex_groups.new(name=f"b{i}")
        for q in np.nonzero(w > 0.002)[0]:
            g.add([int(q)], float(w[q]), "REPLACE")
    ob.modifiers.new("rig", "ARMATURE").object = arm
    for i in range(n):
        pb = arm.pose.bones[f"b{i}"]
        pb.rotation_mode = "XYZ"
        for g, f in zip(S.film, S.frames, strict=True):
            pb.rotation_euler[0] = angle(g, i)
            pb.keyframe_insert("rotation_euler", index=0, frame=f)
    if parent:
        arm.parent = ob.parent = parent
    return arm


def hide_mat(name, see=None, S=None):
    """Da hươu cao cổ mạng lưới: mảng nâu gạch viền kem, nhạt dần xuống ống chân. see(khung) 0..1 = da mờ đi quanh mạch máu (thuộc tính `win`)."""
    m, nt, p = R._nodes(Q.tagged(name))
    v = R._coords(nt, kind="rest")
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "ADD"
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 5.0
    nt.links.new(v, n.inputs["Vector"])
    k = nt.nodes.new("ShaderNodeVectorMath")
    k.operation = "SCALE"
    k.inputs["Scale"].default_value = 0.10
    nt.links.new(n.outputs["Color"], k.inputs[0])
    nt.links.new(v, warp.inputs[0])
    nt.links.new(k.outputs[0], warp.inputs[1])
    vo, tint = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    for q in (vo, tint):
        q.inputs["Scale"].default_value = 4.6
        q.inputs["Randomness"].default_value = 0.82
        nt.links.new(warp.outputs[0], q.inputs["Vector"])
    edge = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", vo.outputs["Distance"], 0.045), 30.0, clamp=True)
    spot = BK.math_(nt, "MULTIPLY", edge, BK.attr(nt, "spots"))
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tint.outputs["Color"], sep.inputs[0])
    hair = R._noise(nt, R._coords(nt, (1, 1, 0.25), "rest"), 150, 4, 0.6)
    brown = R._ramp(nt, BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", sep.outputs[0], 0.5), BK.math_(nt, "MULTIPLY", hair, 0.5)), [(0.2, (0.150, 0.052, 0.018)), (0.8, (0.36, 0.145, 0.050))])
    cream = R._ramp(nt, hair, [(0.3, (0.56, 0.40, 0.22)), (0.7, (0.80, 0.64, 0.42))])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(spot, mix.inputs[0])
    nt.links.new(cream, mix.inputs[6])
    nt.links.new(brown, mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Sheen Weight"].default_value = 0.72, 0.25
    R._bump(nt, p, hair, 0.35, 0.006)
    if see:
        nt.links.new(BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "MULTIPLY", BK.attr(nt, "win"), BK.value(S, nt, see), clamp=True)), p.inputs["Alpha"])
    return m


NECK = [(0, -0.62, 2.62), (0, -0.92, 3.10), (0, -1.16, 3.55), (0, -1.36, 4.00), (0, -1.52, 4.42), (0, -1.66, 4.76)]
FEET = {"fl": (-0.20, -0.66), "fr": (0.20, -0.66), "bl": (-0.19, 0.80), "br": (0.19, 0.80)}


def muzzle(amount):
    """Chỗ của mõm (toạ độ của hươu) khi cổ cúi `amount`: cộng dồn góc từng đốt."""
    p, a, out = Vector(NECK[0]), 0.0, None
    for i, give in enumerate(GIVE):
        a += amount * give
        d = Vector(NECK[i + 1]) - Vector(NECK[i])
        p = p + Matrix.Rotation(a, 3, "X") @ d
    out = p + Matrix.Rotation(a, 3, "X") @ (Vector((0, -2.24, 4.50)) - Vector(NECK[-1]))
    return dip(amount) @ out


def dip(amount):
    """Cúi uống: thân chúi quanh hai hông sau để vai hạ xuống, bù cho hai chân trước dạng rộng."""
    hip = Vector((0, FEET["bl"][1], 2.10))
    return Matrix.Translation(hip) @ Matrix.Rotation(0.150 * amount, 4, "X") @ Matrix.Translation(-hip)


GIVE = (1.80, 0.40, 0.05, -0.05, -0.75)                                             # mỗi đốt cổ gập bao nhiêu khi cúi hẳn


def giraffe(S, at=(0, 0, 0), yaw=0.0, *, neck=None, walk=None, see=None, beat=None, splay=0.0, name="giraffe", up=None, side=0, drink=False):
    """Hươu cao cổ trưởng thành cao ~4.9 m. neck(khung) 0 = ngẩng … 1 = cúi uống nước; walk(khung) = quãng đường đã đi (m); see(khung) + beat(khung): lộ tim, động mạch cổ; up(khung): dịch được da ống chân đẩy lên."""
    root = Q.empty(Q.tagged(name))
    go = lambda g: Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Translation((0, -(walk(g) if walk else 0.0), 0))   # noqa: E731
    S.move(root, (lambda g: go(g) @ dip(neck(g))) if drink else go)
    skin = hide_mat(f"{name}_hide", see, S)
    dark, horn = R.solid(Q.tagged(f"{name}_dark"), (0.035, 0.022, 0.016), rough=0.55, noise=0.4, scale=60), R.solid(Q.tagged(f"{name}_hoof"), (0.060, 0.045, 0.036), rough=0.45, coat=0.2, noise=0.6, scale=40)
    body = _fused(f"{name}_body", [((0, -0.52, 2.38), 0.50, (0.74, 1.05, 1.12)), ((0, 0.02, 2.30), 0.50, (0.86, 1.35, 0.92)), ((0, 0.62, 2.32), 0.44, (0.78, 1.10, 0.98)), ((0, -0.42, 2.80), 0.24, (0.55, 1.5, 0.9)),
                                   *[((s * 0.20, -0.56, 2.05), 0.22, (0.75, 1.05, 1.7)) for s in (-1, 1)], *[((s * 0.21, 0.72, 2.08), 0.26, (0.72, 1.15, 1.6)) for s in (-1, 1)]],
                  [([(0, -0.40, 2.58), (0, 0.10, 2.62), (0, 0.72, 2.52)], 0.22, [1, 1, 0.9])], skin, 0.035, 14)
    legs = {}
    for q, (x, y) in FEET.items():
        s, fore = (-1 if x < 0 else 1), q[0] == "f"
        if fore:
            pts, rad = [(x, y, 2.12), (x * 0.98, y + 0.01, 1.62), (x * 0.95, y - 0.02, 1.14), (x * 0.95, y + 0.01, 0.66), (x * 0.95, y + 0.01, 0.24), (x * 0.95, y - 0.05, 0.10)], [1.75, 1.15, 1.05, 0.60, 0.72, 0.80]
            joint = [((x * 0.95, y - 0.04, 1.13), 0.098, (0.92, 0.95, 1.35))]
        else:
            pts, rad = [(x, y - 0.05, 2.12), (x * 1.05, y - 0.12, 1.66), (x * 0.98, y + 0.12, 1.12), (x * 0.95, y + 0.08, 0.66), (x * 0.95, y + 0.05, 0.24), (x * 0.95, y - 0.02, 0.10)], [2.0, 1.45, 0.98, 0.60, 0.72, 0.80]
            joint = [((x * 0.98, y + 0.15, 1.13), 0.085, (0.80, 1.05, 1.5))]
        hip = Q.empty(Q.tagged(f"{name}_hip_{q}"), (x, y, 2.10), root)
        leg = _fused(f"{name}_leg_{q}", [*joint, ((x * 0.95, (y if fore else y + 0.05), 0.235), 0.078, (1, 1.05, 1))], [(pts, 0.098, rad)], skin, 0.018, 8)
        leg.data.transform(Matrix.Translation((-x, -y, -2.10)))
        leg.parent = hip
        hoof = Q.Kit()
        for c in (-1, 1):                                                          # móng chẻ đôi
            hoof.tube([(c * 0.036, -0.03, 0.125), (c * 0.042, -0.065, 0.065), (c * 0.046, -0.105, 0.0)], 0.046, horn, n=16, radii=[0.85, 1.05, 1.22])
        ho = hoof.ob(Q.tagged(f"{name}_hoof_{q}"), hip)
        ho.data.transform(Matrix.Translation((x * 0.95 - x, (0.0 if fore else 0.02), -2.10)))
        legs[q] = (hip, leg)
        ph = {"fl": 0.0, "bl": 0.55, "fr": math.pi, "br": math.pi + 0.55}[q]       # hươu cao cổ đi hai chân cùng bên
        base = Matrix.Translation((x, y, 2.10)) @ Matrix.Rotation(s * splay * (1.0 if fore else 0.2), 4, "Y")
        if walk:
            S.move(hip, lambda g, ph=ph, base=base: base @ Matrix.Rotation(0.27 * math.sin(walk(g) / 0.62 * math.pi + ph), 4, "X"))
        elif drink:                                                                # chân trước dạng 26 độ, móng vẫn đứng nguyên trên đất
            S.move(hip, lambda g, x=x, y=y, s=s, fore=fore: Matrix.Translation((x, y, 2.10)) @ Matrix.Rotation(-0.150 * neck(g), 4, "X") @ Matrix.Rotation(-s * (0.46 if fore else 0.06) * neck(g), 4, "Y"))
        else:
            hip.matrix_local = base
    neck_ = _fused(f"{name}_neck", [((0, -0.60, 2.56), 0.36, (0.72, 0.95, 1.1)), ((0, -1.69, 4.80), 0.150, (0.80, 1.10, 0.92)), ((0, -1.60, 4.86), 0.10, (1.0, 1.0, 0.9)), ((0, -2.20, 4.50), 0.088, (0.92, 1.05, 0.88))],
                   [(NECK, 0.20, [1.75, 1.32, 1.08, 0.92, 0.80, 0.70]), ([(0, -1.70, 4.78), (0, -1.92, 4.66), (0, -2.18, 4.52)], 0.115, [1.0, 0.80, 0.72])], skin, 0.020, 10)
    k = Q.Kit()
    for s in (-1, 1):                                                              # sừng, mắt, tai, lỗ mũi
        k.tube([(s * 0.060, -1.62, 4.90), (s * 0.068, -1.57, 5.02), (s * 0.070, -1.55, 5.12)], 0.026, skin, n=14, res=4, radii=[1.1, 0.8, 0.95])
        k.ball((s * 0.070, -1.55, 5.13), 0.032, dark, 16, (1, 1, 0.8))
        k.ball((s * 0.108, -1.80, 4.81), 0.030, R.solid(Q.tagged(f"{name}_eye{s}"), (0.012, 0.008, 0.006), rough=0.06, coat=1.0), 20, (0.6, 1, 0.9))
        k.tube([(s * 0.10, -1.79, 4.838), (s * 0.128, -1.80, 4.842), (s * 0.122, -1.83, 4.83)], 0.010, dark, n=8, res=4)
        ear = [[(s * (0.10 + 0.21 * u), -1.58 + 0.03 * v * math.sin(math.pi * min(1, u * 1.05)) * 2 - 0.02 * (1 - v * v), 4.86 + 0.02 * u + 0.055 * v * math.sin(math.pi * (0.12 + 0.88 * u)) ** 0.8) for v in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 12)]
        k.grid(ear, skin)
        k.ball((s * 0.042, -2.275, 4.525), 0.013, dark, 12, (0.8, 0.6, 1.4))
    k.tube([(-0.055, -2.26, 4.455), (0, -2.285, 4.447), (0.055, -2.26, 4.455)], 0.006, dark, n=8, res=5)
    bits = k.ob(Q.tagged(f"{name}_face"))
    ma, rnd = [], np.random.RandomState(3)                                         # bờm đứng nâu đỏ dọc gáy
    back = np.array([[0, y + 0.20 - 0.02 * i, z + 0.10] for i, (_x, y, z) in enumerate(NECK)])
    for _ in range(2600):
        u = rnd.uniform(0, len(back) - 1.001)
        i, w = int(u), u % 1
        p = back[i] * (1 - w) + back[i + 1] * w + np.array([rnd.normal(0, 0.012), -0.07 * (1 - i / 9), -0.02])
        d = np.array([rnd.normal(0, 0.12), 0.86, 0.50 + rnd.normal(0, 0.12)])
        ma.append(p[None] + d[None] * np.linspace(0, rnd.uniform(0.10, 0.17), 4)[:, None])
    ma = np.array(ma)                                                              # lưới thật để uốn theo cổ
    a3 = np.array([[math.cos(q), 0, math.sin(q)] for q in (0.5, 2.6, 4.7)]) * 0.0042
    co = (ma[:, :, None] + a3[None, None] * np.linspace(1, 0.15, 4)[None, :, None, None]).reshape(-1, 3)
    f = [(q * 12 + i * 3 + j, q * 12 + i * 3 + (j + 1) % 3, q * 12 + i * 3 + 3 + (j + 1) % 3, q * 12 + i * 3 + 3 + j) for q in range(len(ma)) for i in range(3) for j in range(3)]
    mane = BK.mesh(Q.tagged(f"{name}_mane"), co, f, R.solid(Q.tagged(f"{name}_manehair"), (0.20, 0.075, 0.028), rough=0.7))
    parts = [neck_, bits, mane]
    amount = neck or (lambda _g: 0.0)
    for ob in parts:
        bend(S, ob, NECK, lambda g, i: amount(g) * GIVE[i] + 0.012 * math.sin(g / 30 * 0.9 + i * 0.5), root)
    tail = Q.Kit().tube([(0, 0.98, 2.52), (0, 1.10, 2.20), (0, 1.12, 1.72), (0, 1.13, 1.45)], 0.045, skin, n=12, res=6, radii=[1.2, 0.7, 0.45, 0.4])
    tail.tube([(0, 1.13, 1.48), (0, 1.15, 1.25), (0, 1.13, 0.98)], 0.052, dark, n=12, res=6, radii=[0.4, 1.0, 0.2])
    t_ob = tail.ob(Q.tagged(f"{name}_tail"), root)
    body.parent = root
    # đường đi của mạch máu: tim trong ngực, động mạch lên cổ
    line = np.array([(0.05, -0.50, 2.45), (0.05, -0.72, 2.72), *[(0.03, y - 0.03, z) for _x, y, z in NECK[1:]]])
    for ob in (body, neck_, bits, t_ob, *[q[1] for q in legs.values()]):
        co = inner.co_of(ob)
        if ob in [q[1] for q in legs.values()]:
            hip = next(h for h, o in legs.values() if o is ob)
            q = next(k_ for k_, o in legs.items() if o[1] is ob)
            co = co + np.array([*FEET[q], 2.10])
            del hip
        inner.write(ob, "rest", co, "FLOAT_VECTOR")
        fade = BK.sm(co[:, 2], 0.55, 1.05) * BK.sm(co[:, 1], -2.10, -1.90)         # tất trắng ở ống chân, mõm nhạt
        inner.write(ob, "spots", fade)
        d = np.min([np.linalg.norm(co - line[i] - np.clip(((co - line[i]) @ (line[i + 1] - line[i])) / ((line[i + 1] - line[i]) @ (line[i + 1] - line[i])), 0, 1)[:, None] * (line[i + 1] - line[i]), axis=1) for i in range(len(line) - 1)], axis=0)
        near = np.linalg.norm((co - np.array([0, -0.50, 2.38])) / np.array([1, 1.0, 1.05]), axis=1)
        w = np.maximum(1 - BK.sm(d, 0.17, 0.27), 1 - BK.sm(near, 0.42, 0.58))
        if up:
            w = (1 - BK.sm(np.abs(co[:, 2] - 0.66), 0.24, 0.34)) * (co[:, 1] < 0) * BK.sm(0.19 * np.sign(co[:, 0]) - co[:, 0], -0.006, 0.016)   # xẻ nửa phía máy, da phía sau còn nguyên như máng
        elif side:                                                                 # chỉ mở cửa sổ ở phía máy quay, phía bên kia vẫn kín
            w = w * BK.sm(co[:, 0] * side, -0.02, 0.05)
        inner.write(ob, "win", 0.93 * w)
    out = {"root": root, "go": go, "legs": legs}
    if see and beat:
        flow = R.flesh(Q.tagged(f"{name}_flow"), (0.52, 0.014, 0.010), (0.84, 0.060, 0.035), scale=20, bump=0.15, dist=0.004, wet=0.8, rough=0.28, sss_scale=0.03)
        nt, p = flow.node_tree, flow.node_tree.nodes["Principled BSDF"]
        ph = BK.math_(nt, "FRACT", BK.math_(nt, "SUBTRACT", BK.value(S, nt, beat), BK.math_(nt, "MULTIPLY", BK.attr(nt, "u"), 1.3)))
        nt.links.new(BK.math_(nt, "ADD", 0.25, BK.math_(nt, "MULTIPLY", BK.math_(nt, "POWER", BK.math_(nt, "SUBTRACT", 1.0, ph), 6.0), 3.2)), p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (1.0, 0.05, 0.02, 1)
        x = np.linspace(0, len(line) - 1, 90)
        art = BK.T.pipe(Q.tagged(f"{name}_artery"), np.stack([np.interp(x, np.arange(len(line)), line[:, i]) for i in range(3)], -1), 0.046, flow, ring=20)
        bend(S, art, NECK, lambda g, i: amount(g) * GIVE[i] + 0.012 * math.sin(g / 30 * 0.9 + i * 0.5), root)
        h, _pl = BK.heart(S, lambda g: BK.beats(beat(g), 0)[0], lambda g: BK.beats(beat(g), 0)[1], size=4.4, name=f"{name}_heart")
        h.parent = root
        h.matrix_parent_inverse = Matrix()
        h.matrix_local = Matrix.Translation((0, -0.50, 2.34)) @ Matrix.Rotation(-0.5, 4, "Z") @ Matrix.Scale(4.4, 4)
    if up:                                                                         # ống chân: xương, gân, mạch máu dưới lớp da căng
        bone = R.flesh(Q.tagged("shinbone"), (0.62, 0.52, 0.38), (0.90, 0.82, 0.66), scale=16, bump=0.3, dist=0.004, rough=0.5, wet=0.4, sss_scale=0.03)
        red = R.flesh(Q.tagged("shinart"), (0.50, 0.015, 0.012), (0.80, 0.06, 0.04), scale=30, bump=0.15, wet=0.8, rough=0.3, sss_scale=0.01)
        blue = R.flesh(Q.tagged("shinvein"), (0.05, 0.05, 0.16), (0.15, 0.14, 0.34), scale=30, bump=0.15, wet=0.8, rough=0.3, sss_scale=0.01)
        gold = R.flesh(Q.tagged("tendon"), (0.62, 0.48, 0.36), (0.93, 0.84, 0.72), fiber=(0, 0, 1), scale=60, bump=0.4, dist=0.001, rough=0.35, wet=0.7, sss_scale=0.01)
        lymph = R.solid(Q.tagged("lymph"), (0.95, 0.74, 0.34), rough=0.06, trans=0.55, coat=1.0, glow=0.22)
        for q in ("fl", "fr"):
            x, y = FEET[q]
            c = Q.Kit().tube([(x * 0.95, y, 1.12), (x * 0.95, y + 0.01, 0.66), (x * 0.95, y + 0.01, 0.24)], 0.030, bone, n=16, res=8, radii=[1.35, 0.85, 1.25])
            zz = np.linspace(1.10, 0.24, 26)
            for off, dy, m, r, w_ in ((-0.036, -0.012, red, 0.0070, 1.0), (-0.030, 0.022, blue, 0.0095, 2.2), (-0.040, 0.004, blue, 0.0048, 3.9), (-0.024, -0.034, gold, 0.0060, 0.4), (-0.034, 0.036, gold, 0.0085, 1.3)):
                c.tube([(x * 0.95 + off + 0.003 * math.sin(11 * z + w_), y + dy + 0.006 * math.sin(8 * z + 2 * w_), z) for z in zz], r, m, n=12, res=3)
            for z in (0.92, 0.74, 0.55, 0.38):                                     # nhánh nối ngang
                c.tube([(x * 0.95 - 0.036, y - 0.012, z), (x * 0.95 - 0.043, y + 0.002, z + 0.025), (x * 0.95 - 0.040, y + 0.016, z + 0.055)], 0.0032, red if z in (0.92, 0.55) else blue, n=8, res=5)
            c.ob(Q.tagged(f"{name}_shin_{q}"), legs[q][0]).data.transform(Matrix.Translation((-x, -y, -2.10)))
            for i in range(48):
                a = i * 2.4
                ob = R.ball((0, 0, 0), 0.0022 + 0.0014 * ((i * 0.618) % 1), lymph, 14)
                ob.parent = legs[q][0]

                def rise(g, i=i, a=a, x=x):
                    u = (i / 48 + up(g) + 0.013 * math.sin(i * 5.1)) % 1.0
                    k_ = BK.s1(u, 0, 0.1) * (1 - BK.s1(u, 0.9, 1.0))
                    return Matrix.Translation((x * 0.95 - x - 0.046, 0.002 + 0.030 * math.sin(a), 0.30 + 0.66 * u - 2.10)) @ Matrix.Diagonal((max(1e-4, k_), max(1e-4, k_), max(1e-4, 1.8 * k_), 1))
                S.move(ob, rise, scale=True)
    return out


def dog(S, at=(0, 0, 0), yaw=0.0, name="dog", scale=1.0):
    """Chó vàng nằm ngủ gác cằm lên hai chân trước, đầu hướng −x: khung xương rõ, tai rủ, lông mượt, thở đều."""
    root = Q.empty(Q.tagged(name))
    put = Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(scale, 4)
    S.move(root, lambda g: put @ Matrix.Diagonal((1, 1 + 0.016 * math.sin(g / 30 * 1.9), 1 + 0.022 * math.sin(g / 30 * 1.9), 1)), scale=True)
    coat = R.flesh(Q.tagged(f"{name}_coat"), (0.26, 0.145, 0.060), (0.50, 0.32, 0.15), scale=30, bump=0.3, dist=0.002, rough=0.85, wet=0.0, sss=0.0)
    black = R.solid(Q.tagged(f"{name}_nose"), (0.020, 0.016, 0.014), rough=0.30, coat=0.5, noise=0.6, scale=260)
    balls = [((0.02, 0, 0.135), 0.118, (1.25, 0.98, 1.02)), ((0.20, 0.01, 0.130), 0.112, (1.2, 1.0, 1.0)), ((-0.10, 0, 0.145), 0.105, (1.0, 0.95, 1.08)),
             *[((0.215, s * 0.090, 0.095), 0.088, (1.25, 0.62, 1.0)) for s in (-1, 1)], ((-0.355, 0, 0.128), 0.064, (1.12, 0.98, 0.92)), ((-0.340, 0, 0.150), 0.045, (1.1, 1.05, 0.7)),
             *[((-0.375, s * 0.038, 0.108), 0.034, (1.2, 0.8, 0.9)) for s in (-1, 1)]]
    tubes = [([(-0.12, 0, 0.165), (-0.22, 0, 0.172), (-0.33, 0, 0.138)], 0.070, [1.25, 1.0, 0.82]), ([(-0.385, 0, 0.118), (-0.435, 0, 0.100), (-0.482, 0, 0.092)], 0.040, [1.05, 0.88, 0.76]),
             ([(0.30, 0.02, 0.085), (0.40, 0.09, 0.040), (0.37, 0.20, 0.028), (0.24, 0.25, 0.024)], 0.026, [1.1, 0.95, 0.8, 0.5])]
    for s in (-1, 1):
        tubes += [([(-0.10, s * 0.082, 0.105), (-0.16, s * 0.085, 0.040), (-0.30, s * 0.062, 0.026), (-0.44, s * 0.050, 0.023)], 0.030, [1.4, 1.1, 0.85, 0.95]),
                  ([(0.24, s * 0.120, 0.045), (0.10, s * 0.150, 0.026), (0.00, s * 0.150, 0.022)], 0.027, [1.3, 0.95, 0.95])]
    body = _fused(f"{name}_body", balls, tubes, coat, 0.0075, 7)
    co = inner.co_of(body)
    k, tip, paw = Q.Kit(), co[(np.abs(co[:, 1]) < 0.015) & (co[:, 2] > 0.075)][:, 0].min() + 0.500, co[co[:, 2] < 0.045][:, 0].min() + 0.476   # mặt lưới sau khi làm mịn ngắn hơn khung
    for s in (-1, 1):                                                              # tai rủ hình tam giác bo tròn
        k.grid([[(-0.335 + 0.040 * v * (1 - 0.55 * u) - 0.020 * u, s * (0.052 + 0.030 * math.sin(math.pi * 0.62 * u) + 0.010 * u), 0.168 - 0.092 * u + 0.006 * (1 - v * v)) for v in np.linspace(-1, 1, 11)] for u in np.linspace(0, 1, 13)], coat)
        k.tube([(-0.402, s * 0.030, 0.138), (-0.392, s * 0.043, 0.133), (-0.376, s * 0.049, 0.137)], 0.0028, black, n=8, res=5)
        for c in (-0.018, -0.006, 0.006, 0.018):                                   # móng vuốt
            k.ball((-0.472 + paw, s * 0.050 + c, 0.013), 0.0055, black, 10, (1.6, 0.8, 0.8))
        k.ball((-0.514 + tip, s * 0.0075, 0.104), 0.0045, R.solid(Q.tagged(f"{name}_hole{s}"), (0.004, 0.003, 0.003), rough=0.6), 10)
    k.ball((-0.505 + tip, 0, 0.106), 0.0185, black, 24, (0.75, 1.0, 0.78))
    k.tube([(-0.502 + tip, 0, 0.092), (-0.500 + tip, 0, 0.080), (-0.470 + tip, 0.026, 0.074), (-0.425, 0.036, 0.080)], 0.0020, black, n=6, res=5)
    k.tube([(-0.500 + tip, 0, 0.080), (-0.470 + tip, -0.026, 0.074), (-0.425, -0.036, 0.080)], 0.0020, black, n=6, res=5)
    bits = k.ob(Q.tagged(f"{name}_bits"))
    fur = V.hair_mat(Q.tagged(f"{name}_fur"), (0.56, 0.36, 0.165), 0.42)
    pale = V.hair_mat(Q.tagged(f"{name}_pale"), (0.80, 0.62, 0.38), 0.42)
    free = lambda p, _n: (p[:, 0] > -0.425) & ~((p[:, 0] < -0.36) & (np.abs(p[:, 1]) > 0.022) & (np.abs(p[:, 2] - 0.136) < 0.010))   # noqa: E731  chừa mõm và mí mắt
    obs = [body, bits]
    obs.append(V.fur(body, 30000, 0.022, 0.00030, fur, along=(1, 0, -0.45), lift=0.26, droop=0.35, groups=2400, pull=0.55, want=lambda p, n: free(p, n) & (p[:, 0] > -0.30)))
    obs.append(V.fur(body, 9000, 0.009, 0.00026, fur, along=(1, 0, 0.15), lift=0.22, droop=0.1, seed=3, want=lambda p, n: free(p, n) & (p[:, 0] <= -0.29)))
    obs.append(V.fur(body, 7000, 0.026, 0.00030, pale, along=(1, 0, -0.6), lift=0.28, droop=0.4, groups=600, seed=5, want=lambda p, n: free(p, n) & (p[:, 0] > -0.30) & (n[:, 2] < -0.05)))
    obs.append(V.fur(body, 3000, 0.0045, 0.00024, pale, along=(1, 0, 0.2), lift=0.2, droop=0.0, seed=6, want=lambda p, _n: (p[:, 0] < -0.42) & (p[:, 2] > 0.05)))
    obs.append(V.fur(bits, 4200, 0.012, 0.00028, fur, along=(0.1, 0, -1), lift=0.2, droop=0.2, seed=8, want=lambda p, _n: (p[:, 0] > -0.385) & (np.abs(p[:, 1]) > 0.050)))
    for ob in obs:
        ob.parent = root
    return root


__all__ = ["A", "bend", "dog", "giraffe"]
