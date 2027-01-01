"""Bên trong cùi chỏ của phim `elbow`: xương, cơ thật (BodyParts3D) phóng 10 lần, dây thần kinh trụ nằm trong rãnh sau mỏm trong. C03, C04, C06.

1 đơn vị cảnh = 10 cm. Máy nhìn từ phía sau trong khuỷu tay: mỏm xương trong ở bên trái dây, mỏm khuỷu ở bên phải."""
import math

import anatomy as A
import body_kit as BK
import bpy
import figure as F
import inner
import numpy as np
import props as Q
import rig as R
import tunnel as T
from elbow_kit import ramp
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

TAU = math.tau
C = np.array([-0.1870, -0.0560, 1.0430])                                           # rãnh dây thần kinh trụ
OUT = np.array([0.62, 0.78, 0.0]) / math.hypot(0.62, 0.78)                          # hướng ra phía máy
TURN = np.stack([np.cross(-OUT, (0, 0, 1)), -OUT, (0.0, 0.0, 1.0)])                  # hàng = trục x, y, z của cảnh
K10 = 10.0
MED, LAT = np.array([-0.1777, -0.0684, 1.0485]), np.array([-0.2408, -0.0612, 1.0540])
HINGE, AXIS = np.array([-0.2060, -0.0735, 1.0440]), (MED - LAT) / np.linalg.norm(MED - LAT)
R_N = 0.0024                                                                       # bán kính dây (m)
#        điểm trên đường dây (m, dáng đứng gốc) và phần đi theo cẳng tay
WAY = [((-0.1850, -0.0790, 1.150), 0), ((-0.1835, -0.0750, 1.125), 0), ((-0.1822, -0.0690, 1.100), 0), ((-0.1815, -0.0645, 1.080), 0), ((-0.1818, -0.0600, 1.062), 0), ((-0.1845, -0.0555, 1.050), 0), ((-0.1868, -0.0540, 1.042), 0.12),
       ((-0.1885, -0.0550, 1.034), 0.55), ((-0.1898, -0.0580, 1.026), 1), ((-0.1935, -0.0640, 1.014), 1), ((-0.1990, -0.0730, 1.000), 1), ((-0.2070, -0.0830, 0.980), 1), ((-0.2130, -0.0900, 0.955), 1), ((-0.2160, -0.0960, 0.930), 1)]


def st(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def spin(p, deg):
    """Gập khuỷu: quay các điểm quanh trục khuỷu (deg: một số hoặc từng điểm)."""
    v, a = p - HINGE, np.radians(np.broadcast_to(deg, len(p)))[:, None]
    k = AXIS
    return HINGE + v * np.cos(a) + np.cross(k, v) * np.sin(a) + k * (v @ k)[:, None] * (1 - np.cos(a))


SIGN = 1.0 if spin(np.array([[-0.23, -0.10, 0.86]]), 60)[0][1] < -0.10 else -1.0     # dương = cẳng tay gập ra trước


def flexed(p, deg, w):
    return spin(p, SIGN * deg * w)


def scene(p):
    """Toạ độ giải phẫu (m) → cảnh."""
    return (np.asarray(p, float) - C) @ TURN.T * K10


def curve(p, n=150, passes=8):
    p = np.asarray(p, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    x = np.linspace(0, d[-1], n)
    c = np.stack([np.interp(x, d, p[:, j]) for j in range(3)], -1)
    for _ in range(passes):
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    return c


def frames(c):
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.cross(t, (0.0, -1.0, 0.0))
    side /= np.linalg.norm(side, axis=1)[:, None]
    return t, side, np.cross(side, t)


def strand(c, ang, off, rad, ring):
    """Ống nhỏ chạy cùng dây chính: lệch khỏi tim dây một đoạn off theo góc ang (từng điểm một)."""
    _t, s, u = frames(c)
    n = len(c)
    ang, off, rad = (np.broadcast_to(q, n)[:, None] for q in (ang, off, rad))
    mid = c + (s * np.cos(ang) + u * np.sin(ang)) * off
    b = np.linspace(0, TAU, ring, endpoint=False)
    return (mid[:, None] + (s[:, None] * np.cos(b)[None, :, None] + u[:, None] * np.sin(b)[None, :, None]) * rad[..., None]).reshape(-1, 3)


def mesh(name, co, n, ring, mat, tone=0.5):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(ring), indexing="ij")
    f = np.stack([i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j], -1).reshape(-1, 4)
    ob = R.mesh_from(Q.tagged(name), [tuple(q) for q in co], [tuple(int(x) for x in q) for q in f], mat)
    u = np.repeat(np.linspace(0, 1, n), ring)
    b = np.tile(np.linspace(0, TAU, ring, endpoint=False), n)
    inner.write(ob, "u", u)
    inner.write(ob, "fib", np.stack([u * 0.10, np.cos(b) * 0.006, np.sin(b) * 0.006 + tone * 0.3], -1), "FLOAT_VECTOR")
    inner.write(ob, "tone", np.full(len(co), tone))
    inner.write(ob, "ten", np.zeros(len(co)))
    return ob


def morph(S, ob, cos, levels, val):
    """Lưới đi qua các dáng cos[i] tại levels[i] khi val(khung) thay đổi."""
    if len(levels) < 2:
        return ob
    ob.shape_key_add(name="Basis")
    for i in range(1, len(levels)):
        k = ob.shape_key_add(name=f"l{i}")
        k.data.foreach_set("co", np.asarray(cos[i], np.float32).ravel())

        def hat(g, i=i):
            x = float(np.interp(val(g), levels, range(len(levels))))
            return max(0.0, 1 - abs(x - i))
        S.value(k, "value", hat)
    return ob


# ================================================================ vật liệu
def bone_mat(name="ivory"):
    return R.flesh(Q.tagged(name), (0.60, 0.46, 0.31), (0.90, 0.80, 0.62), scale=9, bump=0.38, dist=0.006, rough=0.42, wet=0.45, sss=0.4, sss_scale=0.05, radius=(1.0, 0.7, 0.45))


def sheath_mat(name="epineurium", alpha=0.10):
    """Vỏ mỏng trong mờ: nhìn thấy các bó sợi bên dưới, mép bóng ướt."""
    m = R.flesh(Q.tagged(name), (0.78, 0.62, 0.42), (0.98, 0.90, 0.72), scale=26, bump=0.30, dist=0.0022, rough=0.22, wet=0.9, sss=0.2, sss_scale=0.01)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.30
    nt.links.new(BK.math_(nt, "ADD", alpha, BK.math_(nt, "MULTIPLY", lw.outputs["Facing"], 0.55), clamp=True), p.inputs["Alpha"])
    return m


def bundle_mat(name="fascicle", **kw):
    return BK.nerve_mat(kw.pop("S", None), name, base=((0.66, 0.47, 0.24), (0.99, 0.88, 0.62)), **kw)


def fat_mat(name="fat_y"):
    return R.flesh(Q.tagged(name), (0.66, 0.36, 0.075), (0.97, 0.72, 0.26), scale=22, bump=0.14, dist=0.003, sss_scale=0.035, wet=0.8, rough=0.24, radius=(1, 0.6, 0.2))


# ================================================================ dây thần kinh
def cord(S, cos, levels, val, *, r=R_N * K10, beat=None, amp=6.0, seed=4, idle=0.0):
    """Dây to như sợi mì: tám bó sợi xoắn nhẹ, vỏ mờ, mạch nuôi ngoằn ngoèo bám ngoài. cos[i] = đường tim dây (cảnh) ở mức levels[i]."""
    rnd, n = np.random.RandomState(seed), len(cos[0])
    u = np.linspace(0, 1, n)
    nm = BK.nerve_mat(S, f"bundle{seed}", base=((0.64, 0.45, 0.23), (0.99, 0.88, 0.62)), beat=beat, amp=amp, idle=idle, tail=26.0)
    obs = []
    spots = [(0.0, 0.0, 0.30)] + [(TAU * i / 7 + rnd.uniform(-0.12, 0.12), 0.60, rnd.uniform(0.235, 0.285)) for i in range(7)]
    for i, (a, o, w) in enumerate(spots):
        ang = a + 1.4 * u + 0.10 * np.sin(9 * u + i)
        rad = r * w * (1 + 0.05 * np.sin(31 * u + 2 * i))
        ob = mesh(f"fasc{i}", strand(cos[0], ang, r * o, rad, 14), n, 14, nm, tone=rnd.rand())
        obs.append(morph(S, ob, [strand(c, ang, r * o, rad, 14) for c in cos], levels, val))
    g = T.bumps(R.rng(seed), 0.05)
    ring = 40
    b = np.linspace(0, TAU, ring, endpoint=False)[None]
    wall = r * g(u[:, None], b) * (0.975 + 0.05 * np.abs(np.sin(3.5 * (b - 1.4 * u[:, None]))) ** 0.8)

    def skin_of(c):
        _t, s, v = frames(c)
        return (c[:, None] + s[:, None] * (np.cos(b) * wall)[..., None] + v[:, None] * (np.sin(b) * wall)[..., None]).reshape(-1, 3)
    ob = mesh("sheath", skin_of(cos[0]), n, ring, sheath_mat(f"epineurium{seed}"))
    obs.append(morph(S, ob, [skin_of(c) for c in cos], levels, val))
    red, blue = inner.vessel_mat(Q.tagged("vasa_a"), (0.40, 0.012, 0.010), (0.70, 0.05, 0.035)), inner.vessel_mat(Q.tagged("vasa_v"), (0.12, 0.03, 0.10), (0.27, 0.07, 0.17))
    rows = [(red, 0.9, 0.060, 1.0), (red, 2.35, 0.042, 1.0), (blue, 1.60, 0.070, 1.0)]
    for k in range(22):                                                             # nhánh ngắn vòng quanh dây
        rows.append((red if k % 3 else blue, rnd.uniform(0.2, 2.9), rnd.uniform(0.018, 0.034), -1.0))
    for k, (m, a0, w, ln) in enumerate(rows):
        if ln > 0:
            ang, rad = a0 + 0.34 * np.sin(17 * u + 1.7 * k) + 0.20 * np.sin(39 * u + k), r * w * (1 + 0.12 * np.sin(23 * u))
            keep = slice(0, n)
        else:
            i0, m_ = rnd.randint(4, n - 30), rnd.randint(9, 24)
            keep = slice(i0, i0 + m_)
            z = np.linspace(0, 1, n)[keep]
            z = (z - z[0]) / (z[-1] - z[0])
            ang = np.zeros(n)
            ang[keep] = a0 + rnd.choice((-1, 1)) * (1.3 * z + 0.20 * np.sin(8 * z + k))
            rad = np.full(n, r * w)
            rad[keep] = r * w * (1 - 0.65 * z)
        fn = lambda c, ang=ang, rad=rad, keep=keep: strand(c, ang, r * 1.03, rad, 8).reshape(n, 8, 3)[keep].reshape(-1, 3)  # noqa: E731
        first = fn(cos[0])
        obs.append(morph(S, mesh(f"vasa{k}", first, len(first) // 8, 8, m), [fn(c) for c in cos], levels, val))
    return obs


# ================================================================ khuỷu tay
FORE = "humeral head of right flexor carpi ulnaris|ulnar head of right flexor carpi ulnaris|right flexor digitorum profundus|right anconeus|right extensor carpi ulnaris|right palmaris longus|right flexor carpi radialis|right flexor digitorum superficialis|humeral head of right pronator teres|right extensor digitorum|right supinator|right brachioradialis"
UP = "medial head of right triceps brachii|long head of right triceps brachii|right brachialis"


def _bones(deg):
    """BVH xương ở góc gập deg (m, dáng gốc)."""
    out = []
    for ob, w in _bones.src:
        co = flexed(inner.co_of(ob), deg, w)
        out.append(BVHTree.FromPolygons([Vector(v) for v in co], [tuple(p.vertices) for p in ob.data.polygons]))
    return out


def _path(deg, trees):
    p = flexed(np.array([q for q, _w in WAY]), deg, np.array([w for _q, w in WAY]))
    c = curve(p)
    for _ in range(4):                                                              # nằm sát xương, không xuyên xương
        for t in trees:
            for i, q in enumerate(c):
                h, nrm, _k, _d = t.find_nearest(Vector(q), 0.02)
                if h:
                    away = (Vector(q) - h).dot(nrm)
                    if away < R_N * 1.04:
                        c[i] = np.array(h + nrm * R_N * 1.05)
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    return c


def _hem(ob, trees, root=False):
    """Đầu cơ bám xương: vuốt mép lưới răng cưa thành đường cong rồi ép mép ấy áp vào mặt xương, không còn như giấy xé."""
    co = inner.co_of(ob).copy()
    near = [[] for _ in co]
    for e in ob.data.edges:
        i, j = e.vertices
        near[i].append(j)
        near[j].append(i)
    gap = np.min([[abs((Vector(q) - h[0]).dot(h[1])) if (h := t.find_nearest(Vector(q), 0.012))[0] else 0.012 for q in co] for t in trees], axis=0)
    soft = np.clip((0.0035 - gap) / 0.0025, 0, 1)                           # chỉ vùng sát mặt xương
    for _ in range(14):
        mean = np.array([co[n].mean(0) if n else co[i] for i, n in enumerate(near)])
        co += (mean - co) * (0.6 * soft)[:, None]
    if root:                                                                        # gân gốc: đầu trên thon lại, cắm vào mỏm xương
        top = co[:, 2].max()
        for i in np.nonzero(co[:, 2] > top - 0.016)[0]:
            h = trees[0].find_nearest(Vector(co[i]), 0.03)
            if h[0]:
                co[i] += (np.array(h[0] - h[1] * 0.0035) - co[i]) * st((co[i, 2] - top + 0.016) / 0.013)
    ob.data.vertices.foreach_set("co", co.ravel())
    ob.data.update()
    return co


def elbow(S, deg, levels, *, beat=None, amp=6.0, mus=True, fat=True, seed=4):
    """deg(khung) = góc gập thêm so với dáng buông. Trả về hàm(khung, u) → điểm trên dây (cảnh)."""
    bone = bone_mat()
    raw = []
    for names, w in ((["right humerus"], 0.0), (["right ulna", "right radius"], 1.0)):
        ob = A.weld(A.load(names, bone, name=Q.tagged(names[0].split()[-1])), 0.0002)
        R.subdivide(ob, 2)
        raw.append((ob, w))
    _bones.src = raw
    trees = {d: _bones(d) for d in levels}
    rest = _bones(0.0)
    cos = [scene(_path(d, trees[d])) for d in levels]
    for ob, w in raw:
        co = inner.co_of(ob)
        rows = [scene(flexed(co, d, w)) for d in levels]
        ob.data.vertices.foreach_set("co", rows[0].ravel())
        ob.data.update()
        if w:
            morph(S, ob, rows, levels, deg)
    if mus:
        mat = inner.muscle_mat()
        mat.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.03
        for q in mat.node_tree.nodes:
            if q.type == "BUMP":
                q.inputs["Distance"].default_value = 0.010
        for text, up in ((FORE, False), (UP, True)):
            for i, nm in enumerate(text.split("|")):
                if nm not in A._table():
                    continue
                ob = inner.pack(Q.tagged(f"mus_{'u' if up else 'f'}{i}"), [nm], mat, 14000)
                co = _hem(ob, rest, not up and any(q in nm for q in ("humeral", "palmaris", "carpi radialis", "superficialis")))
                w = (0.92 * st((1.086 - co[:, 2]) / 0.044) if "triceps" in nm else st((1.048 - co[:, 2]) / 0.026)) if up else np.ones(len(co)) if any(q in nm for q in ("ulnar head", "anconeus", "profundus", "supinator", "extensor carpi ulnaris")) else 1 - st((co[:, 2] - 1.022) / 0.030)
                rows = [scene(flexed(co, d, w)) for d in levels]
                ob.data.vertices.foreach_set("co", rows[0].ravel())
                ob.data.update()
                morph(S, ob, rows, levels, deg)
    cord(S, cos, levels, deg, beat=beat, amp=amp, seed=seed)

    def at(g, u):
        x = float(np.interp(deg(g), levels, range(len(levels))))
        i = min(int(x), len(levels) - 1)
        j = min(i + 1, len(levels) - 1)
        c = cos[i] + (cos[j] - cos[i]) * (x - i)
        k = u * (len(c) - 1)
        a = int(min(k, len(c) - 2))
        return Vector(c[a] + (c[a + 1] - c[a]) * (k - a))
    return at


def light(key=60, rim=46, look=(0, 0, 0), warm=(1.0, 0.86, 0.72), cool=(0.46, 0.66, 1.0)):
    for at, p, c, s in (((-1.5, -1.7, 1.3), key, warm, 0.8), ((1.7, 0.2, 1.1), rim, cool, 0.7), ((0.9, -1.6, -1.2), key * 0.16, (1.0, 0.55, 0.40), 1.0)):
        R.area(tuple(Vector(at) + Vector(look)), look, p, c, s).visible_camera = False


def pads(S, paths, *, seed=3, voxel=0.013, y0=-0.9, lift=0.006):
    """Mỡ thật: thuỳ vàng dính liền thành dải, nằm áp lên mặt cơ. paths = [([(x, z), …], bề rộng, số thuỳ, cỡ thuỳ)]."""
    rnd, k = np.random.RandomState(seed), Q.Kit()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    hit = [BVHTree.FromObject(o, dg) for o in bpy.data.objects if o.type == "MESH" and ("mus_" in o.name or "bed" in o.name) and "lobules" not in o.name]
    done = 0
    for line, wide, n, size in paths:
        c = curve(np.array([(x, 0.0, z) for x, z in line]), 60, 6)
        for _i in range(n):
            q = c[rnd.randint(0, 60)]
            x, z = q[0] + rnd.normal(0, wide), q[2] + rnd.normal(0, wide)
            ys = [h[0].y for t in hit if (h := t.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0))))[0]]
            if not ys or min(ys) > 0.45:
                continue
            rr = size * rnd.uniform(0.65, 1.25)
            k.ball((x, min(ys) - lift + rr * rnd.uniform(-0.1, 0.45), z), rr, None, 14, (rnd.uniform(0.85, 1.3), rnd.uniform(0.6, 0.85), rnd.uniform(0.85, 1.4)))
            done += 1
    if done:
        BK.blend("lobules", k, fat_mat(), voxel, 3)


def tissue(S, at, *, seed=3, webs=26, behind=True, fat=True):
    """Mô quanh dây: dải mỡ thuỳ ở hai mép, màng liên kết mảnh ôm dây, nền cơ phía sau."""
    rnd = R.rng(seed)
    if behind:
        BK.bed(S, y=0.70, z=(-2.6, 2.6), wide=1.9, n=9, seed=8, fat=0, webs=0)
    if fat:
        pads(S, [([(-0.42, 0.95), (-0.40, 0.45), (-0.33, 0.16)], 0.045, 150, 0.036), ([(-0.26, -0.30), (-0.32, -0.62), (-0.36, -1.10)], 0.040, 130, 0.034), ([(0.27, -0.22), (0.36, -0.50), (0.34, -0.95)], 0.045, 150, 0.036), ([(0.50, 0.70), (0.52, 0.20), (0.56, -0.2)], 0.040, 120, 0.034)], seed=seed)
    web = T._fiber_mat(Q.tagged("web"), (0.55, 0.40, 0.32), (0.92, 0.80, 0.70), grain=300, bump=0.2, wet=0.8, sss=0.006)
    obs = []
    for i in range(webs):                                                           # sợi mảnh, chùng, bám từ dây xuống mặt cơ và xương ngay cạnh
        c = np.array(at(S.film[0], rnd.uniform(0.25, 0.85)))
        a = c + np.array([rnd.uniform(-0.015, 0.015), 0.012, 0])
        b = c + np.array([rnd.choice((-1, 1)) * rnd.uniform(0.04, 0.10), rnd.uniform(0.03, 0.07), rnd.uniform(-0.10, 0.10)])
        q = np.linspace(0, 1, 20)[:, None]
        w = np.array([rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1)]) * 0.020
        obs.append(T.pipe(f"web{i}", a + (b - a) * q + w * np.sin(math.pi * q) + 0.004 * np.sin(9 * q + i), rnd.uniform(0.0006, 0.0013), web, ring=6))
    if obs:
        inner.join(obs, Q.tagged("webs"))


def lobes(x, z, size=0.055, seed=2, deep=0.024):
    """Mặt lớp mỡ: từng thuỳ phồng, ngăn nhau bằng rãnh (ô Voronoi)."""
    rnd = np.random.RandomState(seed)
    gx, gz = np.arange(x.min() - size, x.max() + size * 2, size), np.arange(z.min() - size, z.max() + size * 2, size)
    px, pz = np.meshgrid(gx, gz, indexing="ij")
    pts = np.stack([(px + rnd.uniform(-0.42, 0.42, px.shape) * size).ravel(), (pz + rnd.uniform(-0.42, 0.42, px.shape) * size).ravel()], 1)
    t = KDTree(len(pts))
    for i, q in enumerate(pts):
        t.insert((q[0], q[1], 0), i)
    t.balance()
    out = np.empty(x.size)
    for i, (a, b) in enumerate(zip(x.ravel(), z.ravel(), strict=True)):
        near = t.find_n((a, b, 0), 2)
        out[i] = min(1.0, (near[1][2] - near[0][2]) / (0.42 * size))
    return (-deep * np.sqrt(np.clip(out, 0, 1))).reshape(x.shape)


def skin_door(S, open_, *, tone="#c08a64", y0=-0.42):
    """Da cùi chỏ phía trước máy; open_(khung) = bán kính ô cửa mở ra trong da, sau da là lớp mỡ mỏng mở chậm hơn một nhịp."""
    n, m = 170, 200
    x, z = np.meshgrid(np.linspace(-1.5, 1.5, n), np.linspace(-1.9, 1.9, m), indexing="ij")
    rnd = np.random.RandomState(5)
    y = y0 + 0.20 * x ** 2 + 0.05 * z ** 2
    for _ in range(26):                                                             # nếp da ngang ở cùi chỏ
        z0, a, k, w = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.12, 0.12), rnd.uniform(1.5, 4), rnd.uniform(0.010, 0.022)
        d = z - z0 - a * x - 0.03 * np.sin(k * x + rnd.uniform(0, 6))
        y += rnd.uniform(0.004, 0.011) * np.exp(-(d / w) ** 2) * np.exp(-(x / rnd.uniform(0.5, 1.2)) ** 2)
    skin, fat = F.skin_mat(R.hexlin(tone)), fat_mat("fat_under")
    for name, mat, dy, lag, edge in (("door_skin", skin, 0.0, 0.0, 0.022), ("door_fat", fat, 0.034, 0.085, 0.0)):
        yy = y + dy + (lobes(x, z) if dy else 0)
        ob = Q.Kit().grid(np.stack([x, yy, z], -1), mat).ob(Q.tagged(name))
        co = inner.co_of(ob)
        inner.write(ob, "rest", co / K10 + np.array([0.30, 0.0, 0.9]), "FLOAT_VECTOR")
        inner.write(ob, "door", np.hypot(co[:, 0], co[:, 2] * 0.92) * (1 + 0.035 * np.sin(3 * np.arctan2(co[:, 2], co[:, 0]) + 1) + 0.012 * np.sin(13 * np.arctan2(co[:, 2], co[:, 0]))) + 0.008 * np.sin(41 * co[:, 0]) * np.sin(37 * co[:, 2]))
        nt, p = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
        rad = BK.value(S, nt, lambda g, lag=lag: max(-0.05, open_(g) - lag * min(1.0, open_(g) * 2)))
        gap = BK.math_(nt, "SUBTRACT", BK.attr(nt, "door"), rad)
        nt.links.new(BK.math_(nt, "GREATER_THAN", gap, 0.0), p.inputs["Alpha"])
        if edge:                                                                    # mép da mở: hồng ẩm
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            nt.links.new(BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "DIVIDE", gap, edge), clamp=True), mix.inputs[0])
            nt.links.new(p.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
            mix.inputs[7].default_value = (0.74, 0.34, 0.25, 1)
            nt.links.new(mix.outputs[2], p.inputs["Base Color"])


# ================================================================ C03: lao qua da
def dive(S):
    f = S.f("C03", 0.0)
    S.track("nerve", lambda _g: Vector((0.0, -0.02, 0.0)))
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.0052, 0.0050), exposure=0.15)
    at = elbow(S, lambda _g: 14.0, [14.0], seed=4)
    tissue(S, at, webs=0)
    skin_door(S, lambda g: -0.05 + 1.35 * min(1.0, max(0.0, (g - f - 3) / 86)) ** 0.95)            # mở đều tay, không phồng nhanh rồi khựng
    light(58, 44)
    lamp = R.area((-0.55, -0.30, 0.55), (0.05, 0.0, -0.05), 5.0, (1.0, 0.86, 0.72), 0.35)      # đèn trong ô cửa: vừa mở đã thấy dây
    lamp.visible_camera = False
    S.value(lamp.data, "energy", lambda g: 0.4 + 6.0 * ramp(g, f + 6, f + 20))
    R.area((-0.9, -2.6, 1.0), (0, -0.4, 0), 26, (1.0, 0.92, 0.84), 1.0).visible_camera = False      # đèn soi mặt da


# ================================================================ C04: lướt dọc dây
def glide(S):
    lv = [16.0]
    f, n = S.f("C04", 0.0), S.f("C04", 1.0) - S.f("C04", 0.0)
    line = scene(_rough(16.0))

    def ride(g, lead=0.0):
        k = (0.36 + 0.18 * min(1.0, max(0.0, (g - f) / n)) + lead) * (len(line) - 1)
        i = int(k)
        return Vector(line[i] + (line[i + 1] - line[i]) * (k - i))
    S.track("ride", lambda g: ride(g))
    S.track("ahead", lambda g: ride(g, 0.05))
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.0052, 0.0050), exposure=0.15)
    at = elbow(S, lambda _g: lv[0], lv, seed=4)
    tissue(S, at, webs=0)
    light(52, 50)
    lamp = R.area((0, 0, 0), (0, 1, 0), 2.6, (1.0, 0.90, 0.78), 0.18)               # đèn nhỏ đi cùng máy
    lamp.visible_camera = False
    S.move(lamp, lambda g: Matrix.Translation(ride(g) + Vector((-0.22, -0.34, 0.22))) @ (Vector((0.22, 0.34, -0.22)).to_track_quat("-Z", "Y").to_matrix().to_4x4()))


def _rough(deg):
    return curve(flexed(np.array([q for q, _w in WAY]), deg, np.array([w for _q, w in WAY])))


# ================================================================ C06: khuỷu gập, dây căng quanh mấu xương
def bend(S):
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    deg = lambda g: 6 + 66 * ramp(g, f("elbow") - 4, f("bump") + 4)  # noqa: E731
    S.track("bump", lambda _g: Vector((-0.10, 0.0, 0.02)))
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.0052, 0.0050), exposure=0.15)
    at = elbow(S, deg, [6, 20, 33, 46, 59, 72], seed=4)
    tissue(S, at, webs=0, fat=False, behind=False)
    light(60, 46)


STAGES = {"dive": dive, "glide": glide, "bend": bend}

