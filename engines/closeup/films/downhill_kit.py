"""D-057 — đồ nghề của phim downhill: dốc núi tính được cả khi chưa dựng đồ, chạy xuống dốc (gót chạm trước, gối gập dần dưới tải), sỏi và bụi bay theo dốc, cơ đùi sáng lên lúc phanh."""
import bisect
import math
from functools import lru_cache

import bpy
import inner
import inside
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from moves_core import ARMS, arm_fk, trunk
from places_kit import fbm
from props import Kit

FPS, TAU, GRAV = 30.0, math.tau, 9.81
HOT = (1.0, 0.26, 0.035)
STEEP = 0.27                                                                       # dốc 15°: nhìn ra dốc ngay trong khung dọc
SUN = (-126, 38)                                                                   # nắng từ phía thị trấn (−y), bên phải Ben: mặt anh sáng, bụi ngược nắng khi máy ở sau

BEN = {"build": "man", "skin": "#c98f68", "hair": "#2a1a10", "hairdo": "short", "beard": "stubble", "top": "tee:#b5281c", "bottom": "shorts:#1f2a36", "shoes": "runners:#ece7dc:#ff6a1a", "socks": "#efece6",
       "hat": "cap_back:#213b57", "watch": "#1a1b1d"}
RUTH = {"build": "woman", "age": "old", "skin": "#c68f6c", "hair": "#cfccc6", "hairdo": "ponytail", "top": "halfzip:#2a7078", "bottom": "leggings:#1d2026", "shoes": "runners:#2f8f93:#f3f1ea", "watch": "#e7e3da"}


def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(g, a, b):
    return st((g - a) / (b - a)) if b != a else float(g >= a)


def bump(u, c=0.4, n=2.0):
    """Gò 0 → 1 → 0 trên đoạn 0..1, đỉnh ở c."""
    if not 0 < u < 1:
        return 0.0
    a = c * n / (1 - c)
    return (u / c) ** a * ((1 - u) / (1 - c)) ** n if 0 < c < 1 else 0.0


def along(rows):
    """Đường qua các mốc (khung, giá trị), êm ở mỗi mốc."""
    def fn(g):
        i = bisect.bisect_right([r[0] for r in rows], g)
        if i == 0 or i == len(rows):
            return rows[0 if i == 0 else -1][1]
        (a, x), (b, y) = rows[i - 1], rows[i]
        return x + (y - x) * st((g - a) / (b - a))
    return fn


def clocked(rows):
    """Đồng hồ chuyển động: rows = [(khung phim, tốc độ)] (1 = thời gian thật, 0.15 = quay chậm, −1 = chạy ngược); hàm trả về khung chuyển động, bắt đầu từ 0."""
    fs = np.arange(rows[0][0], rows[-1][0] + 400, 0.25)
    v = np.interp(fs, [r[0] for r in rows], [r[1] for r in rows])
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * 0.25)])
    return lambda g: float(np.interp(g, fs, s)) if g >= fs[0] else (g - fs[0]) * rows[0][1]


# ================================================================ dốc núi
class Slope:
    """Mặt đất của places.mountain_trail(slope=…), tính lại bằng đúng công thức đó để đặt chân cả khi chưa dựng đồ."""

    def __init__(self, slope=STEEP):
        self.slope = slope

    def way(self, y):
        y = np.asarray(y, float)
        return 1.5 * np.sin(y * 0.075) * np.clip((abs(y) - 3) / 14, 0, 1)

    def zs(self, x, y, rough=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = x - self.way(y)
        side = np.clip((abs(d) - 0.85) / 5, 0, None)
        h = self.slope * y + 1.1 * np.sin(y * 0.045) * np.clip(abs(y) / 30, 0, 1)
        h = h + np.where(d > 0, 1.25 * side ** 1.15, -1.55 * side ** 1.1) + (fbm(x * 0.16, y * 0.16, 4, 5) - 0.5) * 2.0 * np.clip(side, 0, 1) - 0.05 * np.exp(-(d / 0.55) ** 2)
        return h + ((fbm(x * 2.2, y * 2.2, 6, 4) - 0.5) * 0.075 + (fbm(x * 11, y * 11, 7, 2) - 0.5) * 0.018 if rough else 0)

    def z(self, x, y):
        return float(self.zs(np.array([x]), np.array([y]))[0])


class Flat(Slope):
    """Mặt phẳng nghiêng trơn (băng chạy, nền bóng mờ)."""

    def way(self, y):
        return np.asarray(y, float) * 0

    def zs(self, x, y, rough=True):
        return self.slope * np.asarray(y, float) + np.asarray(x, float) * 0


def runner(land, *, y0, f0, clock=None, speed=3.3, cadence=164, dx=0.0, back=9.0, sink=0.050, wide=26.0, elbow=68.0, effort=0.0, gait="run", y1=-14.0, seed=2, look=(0, -7, 0.4), arms="wings", strike=None):
    """Chạy xuống dốc theo −y: tới y0 đúng khung chuyển động f0. back = độ ngả lưng thêm; sink = gối gập thêm (m) sau mỗi lần chạm đất: đùi trước dài ra dưới tải. strike = (khung chuyển động, chân) phải chạm đất.

    clock(g) = khung phim → khung chuyển động (quay chậm, chạy ngược, đứng hình). m.hits(a, b) = [(khung chuyển động, chân, điểm chạm)]; m.load(q)(g) = 0..1 đùi q đang phanh; m.at(g) = điểm đất dưới người."""
    clock, top = clock or (lambda g: g), y0 + 8.0
    ys = np.arange(top, y1 - 0.01, -0.25)
    xs = land.way(ys) + dx
    dist = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
    soft = np.mean([land.zs(xs, ys + d) for d in np.linspace(-0.45, 0.45, 9)], 0)
    path = [(float(x), float(y), float(z + land.slope * s)) for x, y, z, s in zip(xs, ys, soft, dist, strict=True)]
    s0 = float(np.interp(-y0, -ys, dist))
    fn = moves.run if gait == "run" else moves.walk
    build = lambda add: fn(speed, path=path, slope=-land.slope, at_f=f0 - s0 / speed * FPS + add, cadence=cadence, arms="hold" if arms == "wings" else "free", seed=seed, look=look, effort=effort)
    m = build(0.0)
    if strike:                                                                     # (khung chuyển động, chân): dời nhịp để đúng chân đó chạm đất đúng lúc
        near = min((f - strike[0] for f, q in m.steps(strike[0] - 40, strike[0] + 40) if q == strike[1]), key=abs)
        m = build(-near)
    g_, T = m.gait, m.gait.T

    @lru_cache(None)
    def fix(k):
        """Đất thật dưới bàn chân thứ k lệch bao nhiêu so với đường trơn."""
        x, w, *_r = g_.spot(k)
        p, yaw = g_.line.at(x), g_.line.yaw(x)
        side = -w if g_.side(k) == "R" else w
        c = Vector((p.x + side * math.cos(yaw), p.y + side * math.sin(yaw), 0))
        d = Vector((math.sin(yaw), -math.cos(yaw), 0))
        zs = [land.z(round((c + d * a).x, 4), round((c + d * a).y, 4)) + land.slope * a for a in (-0.05, 0.05, 0.13)]
        return c + Vector((0, 0, sum(zs) / 3)), sum(zs) / 3 - p.z

    def lift(q):
        def f_(f):
            t = f / FPS
            k, on = g_.on_ground(q, t)
            a = fix(k)[1]
            if not on:
                a += (fix(k + 2)[1] - a) * st((t - g_.off_at(k)) / g_.swing_t)
            return 1.0, (0.0, 0.0, a + 0.003)
        return f_

    def give(f):
        t = f / FPS
        k = math.floor((t - g_.zero()) / T + 1e-9) - 1
        return bump((t - g_.land(k)) / (2.35 * g_.duty * T), 0.42, 2.2)
    m = m.plus({"+pel": lambda f: (1.0, (0, 0.035, -sink * give(f))), "+pelr": lambda f: (1.0, (-back - 2.0 * give(f), 0, 0)), "+sp": lambda f: (1.0, (3.5 * give(f), 0, 0)), "+ch": lambda f: (1.0, (2.0 * give(f), 0, 0)),
                "+ftR": lift("R"), "+ftL": lift("L")})
    if arms == "wings":
        body = m

        @lru_cache(None)
        def wing(f):
            c, ph, t, out = trunk(body.pose(f))[2], g_.turn(f / FPS), f / FPS, {}
            for q, s in (("R", -1), ("L", 1)):
                w = s * math.cos(ph - 0.35)
                out |= arm_fk(c, q, flex=2 + 24 * w, abd=wide + 5 * math.sin(ph + 1.2 * s) + 5 * math.sin(t * 2.3 + 2 * s), elbow=elbow + 13 * s * math.cos(ph - 0.9), inward=2 + 8 * w, pro=62, wrist=-4 + 12 * math.cos(ph - 1.6))
                out[f"curl{q}"] = 0.22 + 0.10 * math.sin(t * 3 + s)
            return out
        m = m.but(**{k: (lambda f, k=k: (1.0, wing(f)[k])) for k in ARMS if not k.startswith("on")})
    out = moves.Move(m["base"], {k: (lambda g, fn=fn: fn(clock(g))) for k, fn in m["drive"].items()}, lambda g: m["root"](clock(g)))
    out.__dict__.update(m.__dict__)
    out.clock, out.raw, out.land = clock, m, land

    def hits(a, b):
        got = []
        for k in range(math.floor((a / FPS - g_.zero()) / T) - 1, math.ceil((b / FPS - g_.zero()) / T) + 1):
            f = g_.land(k) * FPS
            if a <= f <= b:
                got.append((f, g_.side(k), fix(k)[0]))
        return got

    def load(q):
        def f_(g):
            t = clock(g) / FPS
            k = g_.index(q, t)
            return bump((t - g_.land(k)) / (2.0 * g_.duty * T * 1.15), 0.34, 1.5)
        return f_

    def ground(g):
        p = m["root"](clock(g)).translation
        return Vector((p.x, p.y, p.z))
    out.hits, out.load, out.at = hits, load, ground
    return out


def when(clock, tau, a, b):
    """Khung phim đầu tiên (a..b) mà đồng hồ chuyển động tới tau."""
    fs = np.arange(a, b + 0.1, 0.25)
    v = np.array([clock(f) for f in fs])
    i = int(np.argmin(np.abs(v - tau)))
    return float(fs[i])


# ================================================================ sỏi, bụi
def puff_mat(name="puff", color=(0.52, 0.37, 0.23), k=0.55):
    """Cụm bụi mềm: đặc ở giữa, tan ở mép; độ đậm lấy từ alpha của từng vật."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        q = inside.Nodes(nt)
        out, mix, tr, df = (nt.nodes.new(t) for t in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse"))
        tl, add = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
        lw, info = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeObjectInfo")
        lw.inputs[0].default_value = 0.5
        df.inputs[0].default_value = tl.inputs[0].default_value = (*color, 1)
        add.inputs[0].default_value = 0.5
        core = q.op("POWER", q.op("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.7)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        cloud = q.step(R._noise(nt, tc.outputs["Object"], 2.6, 4, 0.62), 0.34, 0.70)
        nt.links.new(q.op("MULTIPLY", q.op("MULTIPLY", core, cloud), q.op("MULTIPLY", info.outputs["Alpha"], k)), mix.inputs[0])
        nt.links.new(df.outputs[0], add.inputs[1])
        nt.links.new(tl.outputs[0], add.inputs[2])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(add.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        return m
    return Q.mat(name, make)


def _blob(n):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1)
    ob = bpy.context.object
    ob.data.name = n
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    d = ob.data
    bpy.data.objects.remove(ob)
    return d


def cloud(S, spots, clock, *, name="dust", mat=None, grow=1.0, life=1.1, alpha=1.0):
    """spots = [(khung chuyển động lúc bốc lên, chỗ, vận tốc m/s, bán kính cuối)]. Bụi bung nhanh, chậm lại vì không khí, rồi tan."""
    m = mat or puff_mat()
    for i, (f0, p, v, r) in enumerate(spots):
        data = _blob(f"{name}{i}")
        data.materials.append(m)
        ob = Q.put(f"{name}{i}", data)
        ob.visible_shadow = False
        spin = Matrix.Rotation(i * 1.7, 4, "Z") @ Matrix.Rotation(i * 0.9, 4, "X")

        def at(g, f0=f0, p=p, v=v, r=r, spin=spin):
            t = (clock(g) - f0) / FPS
            if t <= 0 or t > life:
                return Matrix.Translation(p) @ Matrix.Scale(1e-4, 4)
            k = 1 - math.exp(-t * 5.0)
            return Matrix.Translation(p + v * (k / 5.0) + Vector((0, 0, 0.10 * t * grow))) @ spin @ Matrix.Scale(r * (0.22 + 0.78 * k) * grow, 4)
        S.move(ob, at, scale=True)
        S.value(ob, "color", lambda g, f0=f0: alpha * bump((clock(g) - f0) / FPS / life, 0.10, 1.6), 3)


def spray(S, m, a, b, *, chips=9, puffs=4, seed=3, kick=1.0, r=0.17, zoom=1.0):
    """Sỏi và bụi của mọi lần chạm đất trong khoảng khung chuyển động a..b: bắn về phía dưới dốc, rơi theo g rồi lăn thêm một đoạn."""
    rnd, land = R.rng(seed), m.land
    stones = [Q.shared(f"chip{i}", lambda n, i=i: _chip(n, i)) for i in range(3)]
    spots, n = [], 0
    for f, _q, p in m.hits(a - 40, b):
        for _ in range(puffs):
            spots.append((f + rnd.uniform(0, 1.5), p + Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.16, 0.06), 0.03)), Vector((rnd.uniform(-0.7, 0.7), rnd.uniform(-1.9, -0.2), rnd.uniform(0.15, 0.7))) * kick, r * rnd.uniform(0.6, 1.2)))
        for _ in range(chips):
            p0 = p + Vector((rnd.uniform(-0.09, 0.09), rnd.uniform(-0.17, 0.05), 0))
            p0.z = land.z(round(p0.x, 3), round(p0.y, 3)) + 0.004
            v = Vector((rnd.uniform(-0.75, 0.75), rnd.uniform(-2.4, -0.5), rnd.uniform(0.5, 1.9))) * kick
            size = rnd.uniform(0.0035, 0.0095) * zoom
            ob = Q.put(f"chipob{n}", stones[n % 3])
            n += 1
            S.move(ob, hop(land, p0, v, f + rnd.uniform(-0.3, 0.6), m.clock, size, rnd.uniform(-14, 14)), scale=True)
    cloud(S, spots, m.clock)


def hop(land, p0, v, f0, clock, size, spin):
    """Một viên sỏi: nằm yên, bị hất lên, rơi, nảy một cái, lăn chậm dần xuống dốc."""
    zg = lambda x, y: land.z(round(x, 2), round(y, 2)) + size * 0.4
    path, p, q = [p0.copy()], p0.copy(), v.copy()
    for _ in range(200):
        q.z -= GRAV / 120
        p = p + q / 120
        g = zg(p.x, p.y)
        if p.z < g:
            p.z = g
            q = Vector((q.x * 0.55, q.y * 0.62, -q.z * 0.28 if q.z < -0.7 else 0.0))
        path.append(p.copy())

    def fn(g):
        t = (clock(g) - f0) / FPS * 120
        i = min(len(path) - 1.001, max(0.0, t))
        a = int(i)
        turn = min(i, 90.0) / 120 * spin
        return Matrix.Translation(path[a].lerp(path[a + 1], i - a)) @ Matrix.Rotation(turn, 4, Vector((1, 0.4, 0.2))) @ Matrix.Scale(size, 4)
    return fn


def _chip(name, i):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    ob = bpy.context.object
    co = np.array([tuple(v.co) for v in ob.data.vertices])
    w = 0.65 + 0.7 * fbm(co[:, 0] * 1.6 + 5 * i, co[:, 1] * 1.6 + co[:, 2] * 2.1, 60 + i, 3)
    ob.data.vertices.foreach_set("co", (co * w[:, None] * (1.0, 0.8, 0.7)).reshape(-1))
    ob.data.materials.append(Q.grain("chipstone", (0.16, 0.115, 0.075), (0.38, 0.30, 0.21), scale=3, bump=0.5, dist=0.1, rough=0.9))
    d = ob.data
    d.name = name
    bpy.data.objects.remove(ob)
    return d


# ================================================================ người
def trail(S, land, people=True, sun=SUN, **kw):
    """Đường mòn với đúng dốc của `land`, thêm bước chân sỏi đá sát đường."""
    return places.mountain_trail(S, sun=sun, slope=land.slope, people=people, **kw)


def fill(S, m, at=(0.9, -2.4, 1.7), power=34, color=(1.0, 0.86, 0.70), size=1.3, name="fill"):
    """Tấm hắt mềm chạy theo người: mặt luôn đọc được trên điện thoại."""
    ob = R.area(at, (0, 0, 1.4), power, color, size)
    ob.visible_camera = ob.visible_glossy = False
    d = Vector(at)
    look = (Vector((0, 0, 1.45)) - d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    S.move(ob, lambda g: Matrix.Translation(m.at(g) + d) @ look)
    return ob


def parts(who, *words):
    return [ob for ob in bpy.data.objects if ob.type == "MESH" and ob.name.startswith(f"{who}:") and any(w in ob.name.split(":", 1)[1] for w in words)]


def group(ob, name, fn):
    vg, w = ob.vertex_groups.new(name=name), np.clip(fn(inner.co_of(ob)), 0, 1)
    for i in np.nonzero(w > 0.01)[0]:
        vg.add([int(i)], float(w[i]), "REPLACE")
    return vg


def keyed(S, ob, name, new, fn):
    """Khoá hình cộng thêm: new = toạ độ đỉnh mới, fn(khung) = mức."""
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name=name)
    k.data.foreach_set("co", np.asarray(new, np.float32).ravel())
    k.slider_min, k.slider_max = -2.0, 2.0
    S.value(k, "value", fn)


def cloth(S, who, m, k=1.0):
    """Áo rộng và ống quần đùi nảy theo nhịp chạy: gấu áo hất lên khi người rơi xuống, đập lại khi chạm đất, lưng áo no gió."""
    g_ = m.gait
    beat = lambda g, lag: math.cos(2 * (g_.turn(m.clock(g) / FPS)) - lag)
    for ob in parts(who, "shirt", "tee", "top"):
        co = inner.co_of(ob)
        hem, back, new = np.clip((1.16 - co[:, 2]) / 0.26, 0, 1) ** 1.4, np.clip((co[:, 1] - 0.02) / 0.10, 0, 1), co.copy()
        new[:, 2] += 0.026 * k * hem
        new[:, 1] += 0.030 * k * hem * back - 0.012 * k * hem * (1 - back)
        keyed(S, ob, "bounce", new, lambda g: 0.55 * beat(g, 2.2) + 0.25 * math.sin(m.clock(g) * 0.9))
        air = co.copy()
        n = np.sin(co[:, 2] * 34 + co[:, 0] * 9)
        air[:, 1] += 0.012 * k * n * np.clip((1.36 - co[:, 2]) / 0.3, 0, 1) * (0.3 + back)
        keyed(S, ob, "ripple", air, lambda g: math.sin(m.clock(g) * 0.75))
    for ob in parts(who, "short"):                                                 # ống quần rộng hơn đùi một ngón tay, phất trước sau, không bao giờ lún vào da
        co = inner.co_of(ob)
        w, out = np.clip((0.76 - co[:, 2]) / 0.16, 0, 1), np.stack([co[:, 0] - 0.10 * np.sign(co[:, 0]), co[:, 1] + 0.01], 1)
        out /= np.maximum(1e-6, np.linalg.norm(out, axis=1))[:, None]
        new = co.copy()
        new[:, :2] += 0.013 * w[:, None] * out
        keyed(S, ob, "roomy", new, lambda _g: 1.0)
        new = co.copy()
        new[:, 1] += 0.010 * k * w
        new[:, 2] += 0.006 * k * w
        keyed(S, ob, "flap", new, lambda g: 0.7 * beat(g, 1.4))


def squash(S, who, m, k=1.0):
    """Đế xốp bẹp xuống dưới tải, phình ra hai bên, rồi bật lại."""
    for q in "RL":
        for ob in parts(who, f"shoe{q}", f"runner{q}", f"shoes{q}") or parts(who, "shoe", "runner"):
            co = inner.co_of(ob)
            on = (co[:, 0] < 0) if q == "R" else (co[:, 0] > 0)
            lo = co[on, 2].min() if on.any() else 0.0
            w = np.clip((0.042 - (co[:, 2] - lo)) / 0.042, 0, 1) * on
            new, cx = co.copy(), co[on, 0].mean() if on.any() else 0.0
            new[:, 2] += 0.012 * k * np.clip((co[:, 2] - lo) / 0.03, 0, 1) * -1.0 * on
            new[:, 0] += (co[:, 0] - cx) * 0.13 * k * np.sin(np.clip(w, 0, 1) * math.pi)
            keyed(S, ob, f"foam{q}", new, m.load(q))


def shake(S, who, m, *, part=("skin",), z=(0.62, 0.33), amp=0.0075, hz=11.0, damp=7.5):
    """Bắp thịt rung sau mỗi cú chạm: lắc ngang tắt dần (thời gian chuyển động nên quay chậm vẫn thấy sóng)."""
    top, bot = max(z), min(z)
    g_ = m.gait
    for ob in parts(who, *part):
        co = inner.co_of(ob)
        w = np.clip(np.sin(np.clip((co[:, 2] - bot) / (top - bot), 0, 1) * math.pi), 0, 1)
        for q, s in (("R", -1), ("L", 1)):
            on, new = w * ((co[:, 0] * s) > 0), co.copy()
            new[:, 0] += amp * on * np.cos(co[:, 2] * 40)
            new[:, 1] += amp * 0.8 * on
            new[:, 2] -= amp * 0.9 * on

            def fn(g, q=q):
                t = m.clock(g) / FPS
                u = t - g_.land(g_.index(q, t))
                return math.exp(-damp * u) * math.sin(TAU * hz * u) * 1.4 if u > 0 else 0.0
            keyed(S, ob, f"wobble{q}", new, fn)


# ================================================================ cơ đùi trước
def quads(ob, q):
    """1 = cơ tứ đầu (bốn cơ trước đùi), 0 = cơ khác."""
    tone = np.empty(len(ob.data.vertices), np.float32)
    ob.data.attributes["tone"].data.foreach_get("value", tone)
    grp = np.zeros(len(tone))
    for k, name in enumerate(inner.names(inner.LEG, "right" if q == "R" else "left")):
        if "vastus" in name or "rectus femoris" in name:
            grp[np.abs(tone - (k * 0.618) % 1.0) < 1e-3] = 1
    return grp


def glow(S, who, q, level, power=1.3, idle=0.05):
    """Bốn cơ trước đùi sáng cam theo level(g) 0..1; thớ cơ hiện rõ vì sáng mạnh yếu xen nhau."""
    ob = bpy.data.objects[f"{who}:flesh_leg{q}"]
    inner.write(ob, "quad", quads(ob, q))
    m = ob.data.materials[0]
    nt = m.node_tree
    if "quadlevel" + q in nt.nodes:
        return ob
    n, p = inside.Nodes(nt), nt.nodes["Principled BSDF"]
    v = nt.nodes.new("ShaderNodeValue")
    v.name = "quadlevel" + q
    S.value(v.outputs[0], "default_value", lambda g: idle + (1 - idle) * level(g))
    a, b, t = (nt.nodes.new("ShaderNodeAttribute") for _ in range(3))
    a.attribute_name, b.attribute_name, t.attribute_name = "quad", "fib", "ten"
    thread = n.op("ADD", 0.34, n.op("MULTIPLY", n.step(R._noise(nt, b.outputs["Vector"], 210, 3, 0.55), 0.36, 0.66), 1.25))
    belly = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", t.outputs["Fac"], 0.92))
    p.inputs["Emission Color"].default_value = (1.0, 0.13, 0.025, 1)                # cơ ghì ửng đỏ ấm, vẫn thấy rõ thớ thật
    power *= 0.42
    nt.links.new(n.op("MULTIPLY", n.op("MULTIPLY", n.op("MULTIPLY", a.outputs["Fac"], v.outputs[0]), n.op("MULTIPLY", thread, belly)), power), p.inputs["Emission Strength"])
    return ob


def window(S, q="R", a=None, b=None, r=0.120, low=False, soft=3):
    """xray: cửa sổ kính từ trên gối tới giữa đùi (low=True: cổ chân tới trên gối), mở trong khoảng khung phim a..b."""
    s = -1 if q == "R" else 1
    lo, hi = min(S.frames), max(S.frames)
    f0, f1 = (lo - 9 if a is None else round(a) - S.start), (hi + 9 if b is None else round(b) - S.start)
    at = [f"ankle{q}", f"knee{q}", (0.084 * s, -0.09, 0.52)] if low else [(0.090 * s, -0.110, 0.655), (0.087 * s, -0.110, 0.56), (0.082 * s, -0.100, 0.455)]   # gối ở 0,385; mặt trước đùi ở y = −0,15
    return {"at": at, "r": r, "amount": [(f0 - soft, 0.0), (f0, 1.0), (f1, 1.0), (f1 + soft, 0.0)], "show": ["bone", "muscle"], "glass": 0.9, "side": q}


def warm(at, look, power=12, color=(1.0, 0.87, 0.74), size=0.45):
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


def ghostly(who, color=(0.62, 0.80, 1.0), strength=1.1, power=1.6):
    """Biến cả người thành bóng mờ nhạt (bước chân trên đất phẳng để so sánh)."""
    m = R.ghost(Q.tagged(f"{who}_ghost"), color, strength, power)
    for ob in [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type in ("MESH", "CURVES")]:
        if any(w in ob.name for w in ("hair", "brow", "lash", "beard")):
            ob.hide_render = True
            continue
        ob.data.materials.clear()
        ob.data.materials.append(m)
        ob.visible_shadow = False
    return m


__all__ = ["along", "BEN", "bump", "clocked", "cloth", "cloud", "fill", "Flat", "FPS", "ghostly", "glow", "GRAV", "group", "hop", "HOT", "Kit", "keyed", "parts", "puff_mat", "ramp", "runner", "RUTH", "shake", "Slope", "spray", "squash",
           "st", "STEEP", "SUN", "TAU", "trail", "warm", "when", "window"]
