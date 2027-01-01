"""Trong ổ bụng: C05 (bị ghế đẩy lên, lớp dưới bẹp), C12 (dạ dày nhấc lên, nước trong dạ dày thành khối), C13 (gan bám cơ hoành, ruột trôi), C14 (dây thần kinh), C19 (rơi trở lại).

Cơ quan lấy từ BodyParts3D (người thật quét lát), 1 đơn vị sân khấu = 10 cm. Trước mặt là −y, z lên trên. Tải g(khung): 1 = ngồi yên, 0 = không trọng lượng, 2,5 = đáy dốc."""
import math

import anatomy as A
import belly_water as W
import body_kit as BK
import bpy
import coaster_kit as T
import numpy as np
import places_kit as P
import props as Q
import rig as R
from coaster_kit import path
from mathutils import Matrix, Vector
from props import Kit

U = 10.0                                                                           # mét → đơn vị sân khấu
MID = np.array((0.0, -0.10, 1.10))                                                 # giữa bụng trong hệ BodyParts3D
WET = {"stomach": ((0.46, 0.150, 0.110), (0.80, 0.42, 0.33), 3.0), "gut": ((0.50, 0.175, 0.140), (0.86, 0.50, 0.41), 5.0), "colon": ((0.42, 0.165, 0.110), (0.74, 0.44, 0.32), 4.0),
       "liver": ((0.150, 0.022, 0.016), (0.330, 0.070, 0.045), 2.2), "wall": ((0.20, 0.030, 0.024), (0.50, 0.135, 0.100), 2.0), "fat": ((0.60, 0.36, 0.13), (0.88, 0.64, 0.30), 5.0),
       "web": ((0.62, 0.30, 0.20), (0.90, 0.60, 0.44), 3.0), "food": ((0.40, 0.21, 0.08), (0.70, 0.46, 0.22), 6.0)}


def tissue(name, **kw):
    d, li, sc = WET[name]
    return R.flesh(Q.tagged(name), d, li, **{"scale": sc, "bump": 0.30, "dist": 0.016, "rough": 0.27, "wet": 0.85, "sss": 0.65, "sss_scale": 0.10, "radius": (1.0, 0.30, 0.18), **kw})


def veined(m, name, color=(0.30, 0.012, 0.018), scale=2.6, amt=0.55):
    """Mạch máu nhỏ chạy ngoằn ngoèo dưới lớp thanh mạc."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    v = R._coords(nt)
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "ADD"
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale * 1.3, 4
    nt.links.new(v, n.inputs["Vector"])
    nt.links.new(v, warp.inputs[0])
    nt.links.new(n.outputs["Color"], warp.inputs[1])
    amount = None
    for k, wide in ((1.0, 0.016), (2.7, 0.022)):
        t = nt.nodes.new("ShaderNodeTexVoronoi")
        t.feature, t.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", scale * k * 0.55
        nt.links.new(warp.outputs[0], t.inputs["Vector"])
        a = BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "DIVIDE", t.outputs["Distance"], wide), clamp=True)
        amount = a if amount is None else BK.math_(nt, "MAXIMUM", amount, BK.math_(nt, "MULTIPLY", a, 0.6))
    mx, old = nt.nodes.new("ShaderNodeMix"), p.inputs["Base Color"].links[0].from_socket
    mx.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "MULTIPLY", amount, amt), mx.inputs[0])
    nt.links.new(old, mx.inputs[6])
    mx.inputs[7].default_value = (*color, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def organ(names, mat, name, *, smooth=2, split=False):
    """Nạp cơ quan, đưa về giữa sân khấu, làm mịn vết lát quét."""
    obs = A.load(names, mat, join=not split, name=None if split else name)
    out = obs if split else [obs]
    for i, ob in enumerate(out):
        A.weld(ob, 0.0003, True)
        ob.name = Q.tagged(f"{name}{i if split else ''}")
        ob.data.transform(Matrix.Scale(U, 4) @ Matrix.Translation(-Vector(MID)))
        if smooth:
            m = ob.modifiers.new("smooth", "SMOOTH")
            m.factor, m.iterations = 0.5, smooth * 4
            with bpy.context.temp_override(object=ob, active_object=ob):
                bpy.ops.object.modifier_apply(modifier="smooth")
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        s = ob.modifiers.new("fine", "SUBSURF")
        s.levels = s.render_levels = 1
    return out if split else out[0]


def co_of(ob):
    a = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(float)


def st(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Belly:
    """Ổ bụng thật. load(khung) = số G. Mỗi cơ quan một độ lỏng: gan gần như không nhúc nhích, dạ dày và ruột trôi."""

    def __init__(self, S, load, *, cut=False, web=True, front=True):
        self.S, self.load = S, load
        BK.dark(S, (0.030, 0.007, 0.006), exposure=0.10)
        self.gut = organ("small intestine", veined(tissue("gut"), "gut"), "gut", split=True)
        self.colon = organ(["ascending colon", "transverse colon", "descending colon"], veined(tissue("colon"), "colon", amt=0.35), "colon")
        self.stomach = organ("stomach", veined(tissue("stomach"), "stomach", scale=1.6), "stomach", smooth=3)
        self.liver = organ("liver", tissue("liver", bump=0.16, rough=0.20), "liver", smooth=3)
        md = self.liver.modifiers.new("vox", "REMESH")                             # bản quét chia gan thành tám khối: hàn lại cho mất khe
        md.mode, md.voxel_size, md.use_smooth_shade = "VOXEL", 0.030, True
        so = self.liver.modifiers.new("soft", "SMOOTH")
        so.factor, so.iterations = 0.5, 22
        self.liver.modifiers.move(1, 0), self.liver.modifiers.move(2, 1)
        with bpy.context.temp_override(object=self.liver, active_object=self.liver):
            bpy.ops.object.modifier_apply(modifier="vox")
            bpy.ops.object.modifier_apply(modifier="soft")
        self.dome = organ("diaphragm", tissue("wall", scale=6.0), "diaphragm", smooth=2)
        A.keep(self.dome, lambda q: q.y > -0.10 + 0.55 * max(0.0, 0.5 - q.z) or q.z > 0.70)   # mở phía trước: vòm cơ hoành ở sau và trên gan
        self.pipe = organ("esophagus", tissue("stomach"), "esophagus")
        if web:
            self.web = organ("mesentery of small intestine", veined(tissue("web", sss=0.9), "web", scale=3.4, amt=0.75), "mesentery")
            self.sac = organ("transverse mesocolon", veined(tissue("web", sss=0.9), "sac", scale=3.0, amt=0.6), "mesocolon")
        self.low = float(min(co_of(o)[:, 2].min() for o in self.gut))
        s = co_of(self.stomach)
        self.top = s[s[:, 2].argmax()]
        self._room()
        self._float()

    def _float(self):
        low = self.low
        free = lambda g: 1 - self.load(g)  # noqa: E731                              1 = không trọng lượng, −1.5 = 2,5 G
        lag = lambda k: (lambda g: free(g - k))  # noqa: E731
        rnd = np.random.RandomState(4)
        for i, ob in enumerate(self.gut):                                          # từng khúc ruột trôi một nhịp, khúc dưới bẹp nhiều hơn
            c = co_of(ob)
            h = np.clip((c[:, 2] - low) / 2.6, 0, 1)
            mid = c.mean(0)
            up = c.copy()
            up[:, 2] = mid[2] + (c[:, 2] - mid[2]) * 1.10 + 0.20 + 0.24 * h
            up[:, 0] += 0.05 * rnd.normal() + 0.03 * np.sin(c[:, 2] * 3 + i)
            up[:, 1] = mid[1] + (c[:, 1] - mid[1]) * 0.97 - 0.05 * rnd.rand()
            down = c.copy()
            down[:, 2] = low + (c[:, 2] - low) * (0.90 + 0.02 * h)
            down[:, :2] = c[:, :2] + (c[:, :2] - mid[:2]) * 0.085 * (1 - 0.6 * h[:, None])
            self._keys(ob, up, down, lag(1.5 * rnd.rand() * 3))
        c = co_of(self.colon)
        h = st((c[:, 2] - low) / 2.4)
        up, down = c.copy(), c.copy()
        up[:, 2] += 0.10 + 0.20 * h * (np.abs(c[:, 0]) < 0.9)
        down[:, 2] -= 0.13 * h
        self._keys(self.colon, up, down, lag(3))
        c = co_of(self.stomach)
        self.neck = np.array(self.top)
        d = st(np.linalg.norm(c - self.top, axis=1) / 1.5)                         # treo ở thực quản, càng xa càng lỏng
        up, down, mid = c.copy(), c.copy(), c.mean(0)
        up[:, 2] += 0.50 * d
        up[:, 1] -= 0.16 * d
        up[:, :2] = mid[:2] + (up[:, :2] - mid[:2]) * (1 + 0.035 * d[:, None])
        down[:, 2] -= 0.17 * d
        down[:, 0] += 0.05 * d * np.sign(c[:, 0] - mid[0])
        self.rise = lambda g: 0.50 * max(0.0, free(g)) - 0.17 * max(0.0, -free(g))
        self._keys(self.stomach, up, down, free)
        c = co_of(self.liver)
        up, down = c.copy(), c.copy()
        up[:, 2] += 0.030
        down[:, 2] -= 0.030
        self._keys(self.liver, up, down, free)
        if hasattr(self, "web"):
            for ob, k in ((self.web, 0.30), (self.sac, 0.22)):                      # mạc treo: gốc dính lưng, mép ngoài theo ruột
                c = co_of(ob)
                far = st((c[:, 1].max() - c[:, 1]) / max(0.4, np.ptp(c[:, 1])))
                up, down = c.copy(), c.copy()
                up[:, 2] += (k + 0.10) * far
                down[:, 2] -= 0.4 * k * far
                self._keys(ob, up, down, lag(2))

    def _keys(self, ob, up, down, free):
        t = lambda g: 0.05 * math.sin(g * 0.075 + hash(ob.name) % 7)  # noqa: E731    còn thở, còn lắc nhẹ
        BK.shape(self.S, ob, "up", up, lambda g: max(0.0, free(g)) * (1 + 0.7 * t(g)) + 0.02 + 0.02 * math.sin(g * 0.06))
        k = BK.shape(self.S, ob, "down", down, lambda g: 0.0)
        k.slider_max = 3.0
        self.S.value(k, "value", lambda g: max(0.0, -free(g)))

    def _room(self):
        """Thành bụng phía sau và hai bên, mỡ, nền ướt: không có khoảng đen trống."""
        wall = tissue("wall", scale=1.6, bump=0.55, dist=0.05, rough=0.46, wet=0.30)
        u, v = np.linspace(-2.35, 2.35, 120), np.linspace(-4.2, 3.6, 120)
        A_, V = np.meshgrid(u, v, indexing="ij")
        r = 1.0 + 0.05 * (P.fbm(A_ * 2.2 + 4, V * 1.4, 3, 5) - 0.5) + 0.035 * np.sin(A_ * 9 + 0.6 * V)
        rib = 0.05 * np.exp(-((np.mod(V + 0.35 * np.abs(A_), 0.62) - 0.31) / 0.11) ** 2) * st((V - 0.2) / 0.5)   # sườn hằn sau phúc mạc
        co = np.stack([1.75 * (r - rib) * np.sin(A_) * (1 - 0.10 * st((V - 0.4) / 2)), 0.10 + 1.20 * (r - rib) * np.cos(A_), V], -1)
        P.put("belly_wall", P.quads("belly_wall", co.reshape(-1, 3), W.grid_faces(120, 120), wall))


def lights(k=1.0, at=(0, -0.2, 0.2)):
    BK.lamp((-2.6, -4.6, 2.8), at, 330 * k, (1.0, 0.88, 0.78), 1.6).visible_glossy = True
    BK.lamp((3.0, -3.0, 0.4), at, 170 * k, (1.0, 0.62, 0.48), 1.4)
    BK.lamp((0.4, 0.6, 3.2), at, 90 * k, (1.0, 0.50, 0.38), 1.6)
    BK.lamp((1.2, -4.4, -2.4), at, 60 * k, (0.78, 0.72, 1.0), 1.4)


def track_stomach(S, b):
    c = Vector(co_of(b.stomach).mean(0))
    S.track("stomach", lambda g: c + Vector((0, 0, 0.7 * b.rise(g))))


# ================================================================ C05: bị đẩy từ dưới lên
def squeezed(S):
    f = lambda w, n=1: S.f("C05", w, n)  # noqa: E731
    S.track("stomach", lambda g: Vector((0.55, -0.2, 0.9)))
    if S.ghost:
        return
    load = path([(f(0) - 8, 0.72), (f("push"), 0.85), (f("squeezes"), 1.75), (f("everything"), 1.35), (f("bottom"), 1.55), (f(1.0) + 4, 1.45)])
    Belly(S, load)
    lights()


# ================================================================ C12, C13: trôi
def floating(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    S.track("stomach", lambda g: Vector((0.55, -0.2, 0.9)))
    if S.ghost:
        return
    load = path([(f(0) - 8, 1.0), (f("feel"), 1.0), (f("stomach"), 0.55), (f("starting"), 0.12), (f("float"), 0.0), (f(1.0) + 4, -0.04)])
    Belly(S, load)
    lights()


def loose(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    if S.ghost:
        return
    load = path([(f(0) - 8, 0.9), (f("hangs"), 0.55), (f("loosely"), 0.0), (f("most"), 0.35), (f("organs"), -0.05), (f(1.0) + 4, 0.0)])
    Belly(S, load)
    lights()


# ================================================================ C12b: lòng dạ dày
def inside(S):
    """Dạ dày cắt mở: nước và bánh mì đang nằm dưới đáy thì gom thành khối, nhấc lên giữa lòng."""
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    S.track("pool", lambda _g: Vector((0.534, -0.287, -0.005)))                    # giữa lòng dạ dày, đo từ lưới thật; phải khai trước lượt chỉ dựng dáng
    if S.ghost:
        return
    a, b = f("starting") - 2, f(1.0)
    around = Belly(S, lambda _g: 0.35)                                            # bụng thật quanh dạ dày, bỏ dạ dày nguyên và gan che trước
    for ob in (around.stomach, around.liver):
        ob.hide_render = True
    skin = organ("stomach", tissue("stomach"), "stomach_cut", smooth=3)
    c = co_of(skin)
    mid = c.mean(0)
    lining = tissue("stomach", scale=2.0, bump=0.4)
    nt = lining.node_tree                                                          # nếp gấp niêm mạc chạy dọc
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value, wv.inputs["Detail"].default_value, wv.inputs["Detail Scale"].default_value = 1.5, 7.0, 3.0, 1.4
    wv.bands_direction = "X"
    nt.links.new(R._coords(nt), wv.inputs["Vector"])
    p = nt.nodes["Principled BSDF"]
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.085
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    if p.inputs["Normal"].is_linked:
        nt.links.new(p.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs[0], p.inputs["Normal"])
    rim = tissue("web", scale=8)
    n_ = np.empty(len(skin.data.vertices) * 3, np.float32)
    skin.data.vertices.foreach_get("normal", n_)
    n_ = n_.reshape(-1, 3)
    faces = [tuple(q.vertices) for q in skin.data.polygons]
    ob = R.mesh_from("stomach_lining", (c - 0.075 * n_).tolist(), [q[::-1] for q in faces], lining)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    with bpy.context.temp_override(active_object=skin, object=skin, selected_objects=[skin, ob], selected_editable_objects=[skin, ob]):
        bpy.ops.object.join()
    front = Vector((mid[0], mid[1] - 0.06, mid[2]))
    BK.slice_(skin, front, (0.10, -1, 0.05), rim)
    up = lambda g: T.ease(g, a, b + 4)  # noqa: E731
    base = Vector((mid[0] + 0.19, mid[1] + 0.13, mid[2] - 0.17))
    nu, nv = 60, 120
    th, ph = np.meshgrid(np.linspace(0.001, math.pi - 0.001, nu), np.linspace(0, math.tau, nv, endpoint=False), indexing="ij")
    d = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1)

    def blob(g):
        k, t = up(g), (g - a) / 30
        w = 0.055 * k * (np.sin(3 * ph + 2.6 * t) * np.sin(th) ** 3 + 0.9 * np.cos(2 * th + 3.1 * t) + 0.5 * np.sin(4 * ph - 2.0 * t + 1) * np.sin(th) ** 4)
        r = 0.205 * (1 + w)
        q = d * r[..., None]
        flat = 1 - k
        q = q * np.array((1 + 0.42 * flat, 1 - 0.05 * flat, 1 - 0.52 * flat)) + np.array((0, 0, 0))
        q[..., 2] = np.where(q[..., 2] > 0, q[..., 2] * (1 - 0.55 * flat), q[..., 2])
        return (q + np.array(base) + np.array((0.02 * math.sin(t * 2), 0, 0.24 * k))).reshape(-1, 3)
    water = W.surface(S, "gastric", (0.93, 0.86, 0.58), rough=0.02, ripple=0.10, scale=2.0, rate=0.5)
    W.morph(S, "gastric", blob, W.grid_faces(nu, nv, True), water, shadow=False)
    crumb = tissue("food", rough=0.6, wet=0.5)
    rnd = np.random.RandomState(3)
    k0 = [(rnd.uniform(-0.17, 0.17), rnd.uniform(-0.08, 0.08), rnd.uniform(-0.03, 0.02), rnd.uniform(0.018, 0.042)) for _ in range(12)]
    for i, (x, y, z, r) in enumerate(k0):
        kt = Kit()
        for _ in range(5):
            kt.ball((rnd.normal(0, 0.5) * r, rnd.normal(0, 0.5) * r, rnd.normal(0, 0.35) * r), r * rnd.uniform(0.5, 0.85), crumb, 12, (1, 0.9, 0.7))
        bit = BK.blend(f"bite{i}", kt, crumb, voxel=0.007, soft=4)
        e = rnd.uniform(-0.16, 0.16), rnd.uniform(0.05, 0.38), rnd.uniform(-0.3, 0.3)
        S.move(bit, lambda g, x=x, y=y, z=z, e=e, i=i: Matrix.Translation(base + Vector((x * (1 - 0.3 * up(g)) + e[0] * 0.55 * up(g), y - 0.12 * up(g), z - 0.05 + e[1] * up(g)))) @ Matrix.Rotation(1.5 * up(g) + i, 4, (0.4, 0.7, 0.2)))
    at = np.stack([rnd.uniform(-0.20, 0.20, 26), rnd.uniform(-0.08, 0.10, 26), rnd.uniform(0.0, 0.42, 26)], 1) + np.array(base)
    size = rnd.uniform(0.006, 0.020, 26)
    W.beads(S, "gastric_drops", lambda g: (at + np.array((0, 0, 0.03 * (g - a) / 30)), size * T.ease(g, a + 4, a + 26) + 1e-6), W.drop_mat("gastric_drop"), sub=3)
    lights(0.55, tuple(mid))


# ================================================================ C14: dây thần kinh trên thành dạ dày
def nerve(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    S.track("stomach", lambda g: Vector((0.55, -0.3, 0.9)))
    S.track("vagus", lambda _g: Vector((0.043, 0.198, 1.587)))                     # giữa đoạn dây chạy dọc thực quản
    if S.ghost:
        return
    load = path([(f(0) - 8, 0.35), (f("feel"), 0.10), (f("shift"), -0.10), (f("call"), 0.0), (f(1.0) + 4, 0.0)])
    b = Belly(S, load)
    beat = lambda g: max(0.0, (g - f("feel")) / 30 * 1.7)  # noqa: E731
    amp = lambda g: 3.6 * T.ease(g, f("feel") - 4, f("feel") + 8)  # noqa: E731
    twig = BK.nerve_mat(S, "gastric_nerve", (1.0, 0.56, 0.14), beat=beat, amp=amp, spread=0.9, tail=7.0)
    trunk = BK.nerve_mat(S, "vagus", (1.0, 0.56, 0.14), beat=beat, amp=amp, spread=0.9, tail=7.0)
    c = co_of(b.stomach)
    top = Vector(b.top)
    near = c[(c[:, 1] < np.percentile(c[:, 1], 45))]
    mid = Vector(near.mean(0))
    start = top.lerp(mid, 0.22) + Vector((0, -0.45, 0))
    rows = BK.tree_on(b.stomach, start, mid + Vector((0.05, 0, -0.25)), seed=9, twigs=9, step=0.075, lift=0.008, thick=0.019, u0=0.45)
    tree = BK.nerves("gastric_tree", rows, twig, tips=True)
    c2 = co_of(tree)
    d = st(np.linalg.norm(c2 - b.top, axis=1) / 1.5)
    up = c2.copy()
    up[:, 2] += 0.50 * d
    up[:, 1] -= 0.16 * d + 0.01
    BK.shape(S, tree, "up", up, lambda g: max(0.0, 1 - load(g)) + 0.02)
    e = co_of(b.pipe)
    zs = np.linspace(top.z - 0.05, e[:, 2].max(), 12)
    way = [tuple(start + Vector((0, -0.02, 0.0)))]
    for z in zs:
        q = e[np.abs(e[:, 2] - z) < 0.12]
        if len(q):
            way.append((q[:, 0].mean() + 0.05, q[:, 1].min() - 0.035, z))
    BK.cable("vagus", way, 0.036, trunk, u0=0.45, u1=1.0, strands=5)
    lights()


# ================================================================ C19: tất cả rơi xuống
def land(S):
    f = lambda w, n=1: S.f("C19", w, n)  # noqa: E731
    if S.ghost:
        return
    hit = f("shoves")
    base = path([(f("the") - 8, 0.0), (hit - 6, 0.0), (hit + 4, 1.4), (f("back") + 4, 2.3), (f("lands"), 2.6), (f(1.0) + 4, 2.4)])
    load = lambda g: base(g) + 0.55 * math.exp(-max(0, g - hit) / 14) * math.sin((g - hit) * 0.42) * (g > hit)  # noqa: E731
    Belly(S, load)
    lights()


STAGES = {"squeezed": squeezed, "floating": floating, "loose": loose, "inside": inside, "nerve": nerve, "land": land}
