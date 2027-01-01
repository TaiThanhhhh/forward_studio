"""Giếng mỏ của phim `mouse`: chuột rơi giữa giếng gỗ, khói ôm quanh thân, chạm lớp đất mùn, bàn tay ấn thử đất, cửa hầm sau mưa. C01, C02, C11, C12, C19.

Giếng vuông lọt lòng 2 m, trục z. Cảnh rơi: chuột đứng yên ở gốc, cả giếng trôi lên. Cảnh đáy: mặt đất z ≈ 0."""
import math

import belly_water as W
import bpy
import moves
import mouse_kit as M
import numpy as np
import places_kit as P
import props as Q
import rig as R
import smoke_kit as SK
from mathutils import Matrix, Vector
from moves import mood
from moves_core import _pose, pchip
from props import Kit, col, grain

HALF, STEP = 1.0, 1.5
MINER = {"build": "man", "skin": "#a8714c", "hair": "#1b120c", "hairdo": "short", "beard": "stubble", "top": "longsleeve:#6b7a80", "bottom": "jeans:#2c3440", "shoes": "boots:#3a2a1c"}


# ================================================================ gỗ, đá, đèn
def woods():
    old = grain("mine_timber", (0.040, 0.026, 0.016), (0.170, 0.110, 0.064), scale=5, axis=(9, 9, 0.7), bump=0.9, dist=0.006, rough=0.82)
    beam = grain("mine_beam", (0.048, 0.031, 0.019), (0.190, 0.125, 0.074), scale=5, axis=(0.8, 9, 9), bump=0.9, dist=0.006, rough=0.80)
    cross = grain("mine_cross", (0.048, 0.031, 0.019), (0.190, 0.125, 0.074), scale=5, axis=(9, 0.8, 9), bump=0.9, dist=0.006, rough=0.80)
    rock = grain("mine_rock", (0.026, 0.024, 0.023), (0.115, 0.104, 0.094), scale=2.2, bump=1.0, dist=0.05, rough=0.88)
    iron = grain("mine_iron", (0.035, 0.022, 0.016), (0.15, 0.075, 0.040), scale=30, bump=0.4, dist=0.001, rough=0.62, metal=0.7)
    return old, beam, cross, rock, iron


def _module(i):
    """Một khoang giếng cao 1,5 m: khung bốn dầm, ván chèn đứng hở khe, vách đá phía sau, thang gỗ, ống nước."""
    old, beam, cross, rock, iron = woods()
    rnd, k = R.rng(40 + i), Kit()
    a = HALF + 0.17
    for s in (-1, 1):
        k.box((2 * a, 0.17, 0.19), (0, s * (HALF + 0.085), 0.095), beam, 0.016).box((0.17, 2 * a, 0.17), (s * (HALF + 0.085), 0, 0.10), cross, 0.016)
        for t in (-1, 1):
            k.box((0.15, 0.15, STEP - 0.18), (s * (HALF + 0.07), t * (HALF + 0.07), 0.19 + (STEP - 0.18) / 2), old, 0.014)
            k.lathe([(0.016, 0), (0.016, 0.012), (0.010, 0.016), (0, 0.016)], iron, (s * 0.72, t * HALF, 0.10), "Y", 6, mx=Matrix.Translation((0, 0, 0)) if t < 0 else None)
    for side in range(4):
        mx, x = Matrix.Rotation(side * math.pi / 2, 4, "Z"), -HALF
        while x < HALF:
            w = rnd.uniform(0.11, 0.21)
            if rnd.random() > 0.10:
                k.box((w - rnd.uniform(0.008, 0.028), 0.035, STEP + 0.02), (x + w / 2, HALF + 0.115 + rnd.uniform(-0.012, 0.014), STEP / 2), old, 0.005, (0, rnd.uniform(-0.010, 0.010), 0), mx=mx)
            x += w
        k.grid([[(u, HALF + 0.24 + 0.05 * math.sin(u * 7 + v * 4 + i + side), v) for u in np.linspace(-1.3, 1.3, 14)] for v in np.linspace(0, STEP, 8)], rock, mx=mx)
    for s in (-1, 1):                                                              # thang: hai thanh dọc, bậc tròn
        k.box((0.050, 0.075, STEP), (0.42 + s * 0.20, HALF - 0.09, STEP / 2), old, 0.008)
    for j in range(5):
        k.tube([(0.20, HALF - 0.09, 0.15 + 0.30 * j), (0.64, HALF - 0.09, 0.15 + 0.30 * j)], 0.017, beam, n=9)
    k.tube([(-0.80, HALF - 0.06, 0), (-0.80, HALF - 0.06, STEP)], 0.034, iron, n=14).lathe([(0.052, 0), (0.052, 0.05)], iron, (-0.80, HALF - 0.06, 0.70), n=14)
    return k.ob(f"shaft_mod{i}")


def _lantern(at, power, size=0.33, name="lantern", parent=None, yaw=0.0):
    """Đèn bão quét thật, ngọn lửa ấm bên trong."""
    ob = P.imported("Lantern_01", size, at, yaw, parent)
    fl = Kit().ball((0, 0, 0), size * 0.050, col("flame", (1.0, 0.50, 0.14), glow=22), 14, (0.8, 0.8, 2.0)).ob(f"{name}_flame", parent, (at[0], at[1], at[2] + size * 0.40))
    fl.visible_shadow = False
    if power:
        ld = bpy.data.lights.new(name, "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = power, (1.0, 0.60, 0.28), 0.03
        P.put(name, ld, parent, (at[0], at[1], at[2] + size * 0.40))
        ob.visible_shadow = False
    return ob


def well(S, speed, up=74, down=16, lamps=True):
    """Cả giếng trôi lên với quãng đường speed(khung) (m); miệng giếng là một đốm trời xa."""
    P.begin(S, far=400.0, exposure=0.55)
    S.sky((0.006, 0.008, 0.012), 1.0)
    rnd, kinds, z0 = R.rng(8), [_module(i) for i in range(3)], speed(S.film[0])
    rows = [[], [], []]
    for j in range(-down, up):
        rows[rnd.randrange(3)].append((0, 0, j * STEP - z0, 0.0, 1.0))
    for i, r in enumerate(rows):
        ob = P.scatter(f"well{i}", kinds[i], r, still=True)
        S.move(ob, lambda g: Vector((0, 0, speed(g))))
    top = Kit().lathe([(HALF * 1.0, 0), (0, 0)], col("day_dot", (0.80, 0.92, 1.0), glow=60), n=40).ob("day_dot", None, (0, 0, up * STEP - z0))
    S.move(top, lambda g: Vector((0, 0, up * STEP - z0 + speed(g))))
    if lamps:
        for j in range(5):
            e = Q.empty(f"lamp{j}")
            _lantern((-0.62 if j % 2 else -0.30, HALF - 0.16, 0), 0, 0.30, f"lamp{j}", e, 0.4 * j)
            k = Kit().tube([(0, HALF + 0.02, 0.335), (0, HALF - 0.16, 0.335), (0, HALF - 0.16, 0.30)], 0.006, Q.mats_get("mine_iron"), n=7)
            k.ob(f"hook{j}", e, (-0.62 if j % 2 else -0.30, 0, 0))
            S.move(e, lambda g, j=j: Vector((0, 0, -4.2 + 4.1 * j - z0 + speed(g) - 2.0)))


def motes(S, name, speed, n=420, box=(0.9, 0.9, 1.6), r=(0.00018, 0.00055), seed=3, clear=0.05):
    """Bụi gỗ nhỏ trôi ngược lên; chừa khoảng trống quanh trục máy quay."""
    rnd = np.random.default_rng(seed)
    p, rr = rnd.uniform(-0.5, 0.5, (n, 3)) * box, rnd.uniform(*r, n)
    near = np.hypot(p[:, 0], p[:, 1]) < clear
    p[near, :2] *= 4.0
    off = rnd.uniform(0, 6.28, n)

    def at(g):
        q = p.copy()
        q[:, 2] = (p[:, 2] + speed(g) * 0.92 + box[2] / 2) % box[2] - box[2] / 2
        q[:, 0] += 0.006 * np.sin(g * 0.11 + off)
        edge = np.minimum(1.0, (box[2] / 2 - np.abs(q[:, 2])) / 0.12)               # nhỏ dần rồi mới quấn vòng: không ai thấy chỗ nhảy
        return q, rr * np.clip(edge, 0, 1)
    return W.beads(S, name, at, col("mote", (0.60, 0.50, 0.38), rough=0.9, glow=0.35), 1)


# ================================================================ C01: nhìn lên chú chuột đang rơi
def falling(S, shot, speed, *, wave=0.0011, seed=0.0, roll=0.10):
    def pose(g):
        drift = Vector((0.0045 * math.sin(g * 0.071 + seed), 0.0040 * math.sin(g * 0.053 + 1 + seed), 0.0035 * math.sin(g * 0.09 + seed)))
        q = M.splayed(g, 1.0, seed)
        q["root"] = M.root(drift, 0.10 * math.sin(g * 0.031 + seed), 1.0, pitch=0.05 * math.sin(g * 0.083 + seed), roll=roll * math.sin(g * 0.060 + 0.8 + seed))
        return q
    S.track("mouse", lambda g: pose(g)["root"] @ Vector((0, 0.0, 0.012)))
    S.track("face", M.spot(pose, "head", (0, -0.028, 0.017)))
    del shot, speed
    return pose, wave


def shaft(S):
    speed = lambda g: 2.0 * g / 30  # noqa: E731
    pose, wave = falling(S, "C01", speed)
    if S.ghost:
        return
    well(S, speed)
    M.beast(S, "mouse", pose, style="fall", wave=wave)
    motes(S, "motes", speed)
    P.soft((0.30, -0.42, -0.24), (0, 0, 0.01), 3.0, (1.0, 0.74, 0.48), 0.26).visible_glossy = True
    P.soft((0.16, -0.38, 0.24), (0, 0, 0.01), 2.4, (1.0, 0.82, 0.62), 0.22).visible_glossy = True
    P.soft((-0.35, 0.18, 0.42), (0, 0, 0.01), 4.2, (0.55, 0.75, 1.0), 0.30)
    P.soft((0.20, 0.10, 0.55), (0, 0, 0.01), 1.2, (0.60, 0.80, 1.0), 0.20)
    P.soft((0.0, -0.5, -1.2), (0.0, 0.4, 2.2), 46, (1.0, 0.70, 0.42), 1.1)          # hắt lên vách: gần sáng, xa chìm vào tối
    for z, e in ((8, 30), (14, 60), (22, 110)):                                     # trời lạnh lọt xuống, càng lên cao càng sáng
        ld = bpy.data.lights.new("sky_leak", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = e, (0.55, 0.72, 1.0), 0.6
        P.put("sky_leak", ld, None, (0, 0, z))


# ================================================================ C11: khói bụi rẽ quanh thân, rơi đều
def drift(S):
    speed = lambda g: 0.62 * g / 30  # noqa: E731
    pose, wave = falling(S, "C11", speed, wave=0.0009, seed=2.0, roll=0.05)
    if S.ghost:
        return
    well(S, speed, lamps=False)
    M.beast(S, "mouse", pose, style="fall", wave=wave, seed=6)
    motes(S, "motes", speed, 260, seed=9)
    flow = SK.Flow(wide=1.35, sep=-0.05, churn=0.85, u=0.10)
    r = 0.040
    pane = SK.sheet(S, "dusty_air", flow, r, lines=SK.skin_lines(9, 7, 1.9), box=(-2.6, 4.4, -2.2, 2.2), px=150, power=0.62, alpha=0.50, soft=0.30)
    S.move(pane, lambda g: Matrix.Translation(pose(g)["root"] @ Vector((0, 0.004, 0.041))) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    P.soft((0.42, -0.30, -0.06), (0, 0, 0.01), 3.4, (1.0, 0.74, 0.46), 0.28).visible_glossy = True
    P.soft((-0.30, 0.20, 0.38), (0, 0, 0.01), 2.4, (0.55, 0.75, 1.0), 0.28)
    P.soft((0.9, -0.5, 0.2), (-0.9, 0.5, 0.2), 16, (0.60, 0.70, 1.0), 0.8)


# ================================================================ đáy giếng
def soil_z(x, y, high=0.016, seed=5):
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x, y)
    return high * (P.fbm(x * 7 + 3, y * 7 + 1, seed, 5) - 0.5) * (0.35 + M.s1(r, 0.05, 0.5)) + 0.0045 * (P.fbm(x * 46, y * 46, seed + 1, 3) - 0.5) + 0.05 * M.s1(r, 0.45, 1.3)


def humus():
    return grain("humus", (0.016, 0.010, 0.006), (0.105, 0.066, 0.038), scale=34, bump=1.0, dist=0.006, rough=0.96)


def ground(S, z, *, name="earth", span=1.4, fine=0.0045, core=0.32, mat=None, dents=(), keep=None):
    """Mặt đất lưới dày ở giữa. dents = [(hàm(x, y) → độ dời z, hàm(khung) → 0..1)]."""
    xs = P.spread(core, fine, span, 1.09)
    X, Y = np.meshgrid(xs, xs)
    base = np.asarray(z(X, Y), float)
    ob = P.field(name, xs, xs, base, mat or humus(), keep)
    if dents:
        ob.shape_key_add(name="base")
        for i, (fn, on) in enumerate(dents):
            key = ob.shape_key_add(name=f"dent{i}", from_mix=False)
            key.data.foreach_set("co", np.stack([X, Y, base + fn(X, Y)], -1).astype(np.float32).ravel())
            S.value(key, "value", on)
    return ob


def crumbs(name, z, n=1500, span=0.75, seed=3, r=(0.0006, 0.0036), keep=None):
    """Hòn đất vụn, sỏi nhỏ rải trên mặt, chìm một phần ba."""
    rnd = np.random.default_rng(seed)
    a, d = rnd.uniform(0, 6.28, n), span * rnd.random(n) ** 0.8
    x, y, q = d * np.cos(a), d * np.sin(a), r[0] + (r[1] - r[0]) * rnd.random(n) ** 3
    if keep is not None:
        ok = np.asarray(keep(x, y), bool)
        x, y, q = x[ok], y[ok], q[ok]
    h = np.asarray(z(x, y), float) + q * 0.35
    for i in range(3):
        def lump(nm, i=i):
            v, f = W._ico(3)
            v = v * (0.72 + 0.62 * P.fbm(v[:, 0] * 1.7 + 9 * i, v[:, 1] * 1.7 + v[:, 2] * 1.3, 11 + i, 4))[:, None] * (1.15, 0.95, 0.80)
            me = P.quads(nm, v, f, grain("clod", (0.022, 0.014, 0.009), (0.135, 0.088, 0.052), scale=1.4, bump=0.6, dist=0.05, rough=0.95))
            return me
        c, s = P.put(f"{name}_src{i}", Q.shared(f"{name}_lump{i}", lump)), np.arange(len(x)) % 3 == i
        P.scatter(f"{name}{i}", c, np.stack([x[s], y[s], h[s], rnd.uniform(0, 6.28, s.sum()), q[s], rnd.uniform(-0.6, 0.6, s.sum()), rnd.uniform(-0.6, 0.6, s.sum())], 1))


def puff(S, name, at, f0, *, r=(0.02, 0.16), dens=26.0, life=60, color=(0.62, 0.47, 0.33), rise=0.05, squash=0.55):
    """Đám bụi thật: khối sương có vân, nở ra, bay lên rồi tan."""
    m = bpy.data.materials.new(Q.tagged(name))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, vol, tc, val = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeVolumePrincipled", "ShaderNodeTexCoord", "ShaderNodeValue"))
    vol.inputs["Color"].default_value, vol.inputs["Anisotropy"].default_value = (*color, 1), 0.35
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    edge = P._m(nt, "SUBTRACT", 1.0, ln.outputs["Value"], clamp=True)
    n = R._noise(nt, tc.outputs["Object"], 2.6, 5, 0.62)
    body = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", P._m(nt, "ADD", n, P._m(nt, "MULTIPLY", edge, 0.55)), 0.62), 3.0, clamp=True)
    nt.links.new(P._m(nt, "MULTIPLY", body, val.outputs[0]), vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    age = lambda g: max(0.0, (g - f0) / life)  # noqa: E731
    S.value(val.outputs[0], "default_value", lambda g: 0.0 if g < f0 else dens * (1 - M.st(age(g), 0.05, 1.0)) * (r[0] / (r[0] + (r[1] - r[0]) * (1 - math.exp(-4 * age(g))))) ** 0.6)
    ob = Kit().ball((0, 0, 0), 1.0, m, 24).ob(name)

    def put(g):
        q = r[0] + (r[1] - r[0]) * (1 - math.exp(-4 * age(g)))
        return Matrix.Translation(Vector(at) + Vector((0, 0, rise * age(g) + q * squash * 0.45))) @ Matrix.Rotation(0.5 * age(g), 4, "Z") @ Matrix.Diagonal((q, q, q * squash, 1))
    S.move(ob, put, scale=True)
    ob.visible_shadow = False
    return ob


def spray(S, name, at, f0, z, *, n=260, speed=0.55, slow=0.30, seed=7, r=(0.0003, 0.0013)):
    """Vụn đất văng lên theo đường đạn rồi rơi xuống đất. slow = tốc độ quay chậm."""
    rnd = np.random.default_rng(seed)
    a, v, up = rnd.uniform(0, 6.28, n), speed * rnd.random(n) ** 0.7, rnd.uniform(0.25, 1.0, n) * speed * 1.15
    rr, o = rnd.uniform(*r, n), np.array(at) + np.stack([0.016 * np.cos(a), 0.024 * np.sin(a), 0 * a], 1)

    def fn(g):
        t = max(0.0, (g - f0) / 30 * slow)
        x, y = o[:, 0] + v * np.cos(a) * t, o[:, 1] + v * np.sin(a) * t
        h = o[:, 2] + up * t - 4.9 * t * t
        lo = np.asarray(z(x, y), float)
        back = (up + np.sqrt(np.maximum(0, up ** 2 + 4 * 4.9 * 0.002))) / 9.8       # rơi tới đất thì nằm lại
        tt = np.minimum(t, back)
        x, y = o[:, 0] + v * np.cos(a) * tt, o[:, 1] + v * np.sin(a) * tt
        h = np.where(t < back, h, np.asarray(z(x, y), float) + rr * 0.5)
        return np.stack([x, y, np.maximum(h, lo + rr * 0.4)], 1), rr * (g >= f0)
    return W.beads(S, name, fn, col("flying_soil", (0.070, 0.044, 0.026), rough=0.95), 2, True)


def pit(S, z, *, dents=(), exposure=0.75, bare=None):
    """Đáy giếng: đất mùn, chân vách gỗ, lò ngang tối phía sau, xẻng, đèn bão, thùng gỗ."""
    P.begin(S, far=120.0, exposure=exposure)
    S.sky((0.010, 0.014, 0.020), 1.0)
    ground(S, z, dents=dents)
    crumbs("crumb", z, 2200, keep=bare)
    rnd = np.random.default_rng(17)
    for i in range(34):                                                            # vụn vỏ cây, dăm gỗ mục trong đất
        a, d = rnd.uniform(0, 6.28), rnd.uniform(0.09, 0.75)
        x, y = d * math.cos(a), d * math.sin(a)
        if bare is not None and not bare(x, y):
            continue
        P.imported("bark_debris_01", rnd.uniform(0.012, 0.034), (x, y, float(z(x, y)) - 0.0012), rnd.uniform(0, 6.28), part=f"_{'abcd'[i % 4]}$")
    old, beam, cross, rock, _iron = woods()
    mods = [_module(i) for i in range(2)]
    for i, m in enumerate(mods):
        P.scatter(f"pit{i}", m, [(0, 0, j * STEP - 0.10, 0.0, 1.0) for j in range(9) if j % 2 == i and j])
    k, rnd = Kit(), R.rng(3)                                                       # khoang cuối: vách +y mở ra lò ngang
    for s in (-1, 1):
        k.box((0.17, 2.34, 0.17), (s * 1.085, 0, 1.30), cross, 0.016).box((0.16, 0.16, 1.7), (s * 1.02, 1.07, 0.70), old, 0.016)
        for j in range(12):
            k.box((0.035, 0.165, 1.75), (s * (1.115 + rnd.uniform(-0.01, 0.01)), -0.95 + 0.172 * j, 0.68), old, 0.006, (rnd.uniform(-0.01, 0.01), 0, 0))
        k.grid([[(s * (1.0 + 0.10 * math.sin(3 * y + 5 * v) + 0.1), y, v) for v in np.linspace(-0.1, 1.9, 9)] for y in np.linspace(1.1, 6.5, 20)], rock)
    k.box((2.34, 0.17, 0.19), (0, 1.085, 1.40), beam, 0.016)
    for j in range(12):
        k.box((0.165, 0.035, 1.75), (-0.95 + 0.172 * j, -1.115, 0.68), old, 0.006)
    k.grid([[(x, y, 1.75 + 0.10 * math.sin(4 * x + y)) for x in np.linspace(-1.2, 1.2, 9)] for y in np.linspace(1.1, 6.5, 16)], rock)
    k.grid([[(x, y, 0.045 + 0.02 * math.sin(5 * x + 3 * y)) for x in np.linspace(-1.2, 1.2, 9)] for y in np.linspace(1.2, 6.5, 16)], humus()).grid([[(x, 6.4, v) for v in (0, 2)] for x in (-1.3, 1.3)], rock)
    for y in (2.6, 4.1, 5.6):
        k.box((0.15, 0.15, 1.7), (-0.93, y, 0.85), old, 0.014).box((0.15, 0.15, 1.7), (0.93, y, 0.85), old, 0.014).box((2.1, 0.17, 0.17), (0, y, 1.68), beam, 0.014)
    k.ob("pit_walls")


def landing(S):
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    hit = f("deep") + 2
    up = hit + 11
    stand, go = up + 9, f("walk") + 3
    dent = lambda x, y: -0.0075 * np.exp(-((x / 0.026) ** 2 + ((y - 0.004) / 0.040) ** 2) ** 1.3) + 0.0030 * np.exp(-((np.hypot(x / 0.036, (y - 0.004) / 0.052) - 1) / 0.22) ** 2)  # noqa: E731
    low = lambda x, y: soil_z(x, y) + dent(np.asarray(x, float), np.asarray(y, float))  # noqa: E731
    gz = lambda x, y: float(low(x, y))  # noqa: E731
    floor = gz(0, 0.004)
    dist = M.path([(go, 0.0), (go + 16, 0.045), (go + 60, 0.42)])
    turn_ = lambda s: (0.16 * max(0.0, s) ** 1.4 * 1.6, -s)  # noqa: E731
    walk = M.walker(turn_, dist, ground=gz, stride=0.050)

    def pose(g):
        if g < up:
            h = (hit - g) * 0.034 if g < hit else 0.021 * math.sin(math.pi * (g - hit) / (up - hit)) - 0.0035 * math.exp(-(g - hit) / 1.5)
            k = 1.0 if g < hit else M.lerp(1.0, 0.55, M.st(g, hit + 1, up))
            q = M.splayed(g, k)
            q["root"] = M.root((0, 0, floor + h - 0.0035), 0.0, 1.0, pitch=0.10 * math.sin(math.pi * M.st(g, hit, up)), roll=0.05 * math.sin(g * 0.2) * (g < hit))
            if g < hit:
                return q
        p = M.shaken(M.sniff(walk(g), g, 0.7), g, stand + 1, go - stand + 2, 1.0)
        if g < up:
            return q
        crouch = -0.0035 * math.exp(-(g - up) / 5) * math.cos((g - up) * 0.5)
        p = {**p, "root": Matrix.Translation((0, 0, crouch)) @ p["root"]}
        return M.blend({**M.splayed(up, 0.55), "root": M.root((0, 0, floor - 0.0035))}, p, M.st(g, up, stand - 2)) if g < stand - 2 else p
    S.track("mouse", lambda g: pose(g)["root"] @ Vector((0, 0.0, 0.014)))
    S.track("rest", lambda _g: Vector((0, 0, floor + 0.015)))
    calm = lambda g: sum(dist(q) for q in range(int(g) - 9, int(g) + 10)) / 19  # noqa: E731
    S.track("trail", lambda g: Vector((*turn_(calm(g)), floor + 0.013)))
    if S.ghost:
        return
    pit(S, soil_z, dents=[(dent, lambda g: M.st(g, hit - 0.5, hit + 2))], bare=lambda x, y: (x / 0.036) ** 2 + ((y - 0.004) / 0.052) ** 2 > 1)
    M.beast(S, "mouse", pose, style="calm", wave=0.0)
    puff(S, "dust", (0, 0.004, floor), hit, r=(0.03, 0.17), dens=34, life=54)
    spray(S, "bits", (0, 0.004, floor + 0.002), hit, soil_z)
    for d, e, c in ((Vector((0.24, -0.20, 0.10)), 1.5, (1.0, 0.76, 0.50)), (Vector((-0.20, 0.22, 0.26)), 1.6, (0.60, 0.78, 1.0))):    # đèn đi theo con chuột lúc còn rơi
        key = P.soft((0, 0, 0), (0, 0, 1), e, c, 0.20)
        S.value(key.data, "energy", lambda g, e=e: e * (1 - M.st(g, hit - 4, hit + 6)))
        S.move(key, lambda g, d=d: Matrix.Translation(pose(min(g, hit))["root"].translation + d) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4())
    _lantern((-0.36, 0.40, float(soil_z(-0.36, 0.40)) - 0.004), 9, 0.32)
    P.imported("wooden_crate_01", 0.62, (0.52, 0.72, float(soil_z(0.52, 0.72)) - 0.01), -0.35)
    P.imported("rusted_spade_01", 1.05, (-0.74, 0.86, 0.02), 0.5, lay=(-14, 6))
    P.soft((0.32, -0.34, 0.30), (0, 0, 0.02), 1.5, (1.0, 0.78, 0.54), 0.24).visible_glossy = True
    P.soft((0.05, 0.10, 2.6), (0, 0, 0), 26, (0.58, 0.76, 1.0), 0.5)                 # chút trời lọt từ miệng giếng
    P.soft((0.3, 3.2, 1.2), (0, 1.2, 0.4), 14, (1.0, 0.62, 0.34), 0.6)


# ================================================================ C12: bàn tay ấn thử đất
def soil(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    down, deep, off = f("ground"), f("soft"), f("so")
    palm = Vector((-0.02, 0.02, 0))
    g0 = float(soil_z(palm.x, palm.y))
    depth = M.path([(f(0.0) - 3, 0.115), (f("catch"), 0.100), (down, 0.004), (down + 6, 0.0), (deep, -0.021), (deep + 10, -0.022), (off + 8, 0.050), (off + 24, 0.006), (f(1.0) + 3, 0.006)])
    slide = M.path([(off, 0.0), (off + 24, 1.0)])
    where = lambda g: Vector((palm.x + 0.175 * slide(g), palm.y + 0.075 * slide(g), g0 + 0.014 + depth(g)))  # noqa: E731
    m = moves.stand("curious", seed=5, at=(0.10, 0.43, 0.03), yaw=4, pose=_pose((0, 0.20, 0.31), (54, 0, 0), (20, 0, 0), (14, 0, 0), look=(0, -0.62, 0.02), splay=(16, 16)), arms=False)
    m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ (where(g) + Vector((0.02, -0.06, 0)))))
    m = m.but("R", **moves.hand_on(where, "R", had=(0.10, -0.99, -0.06), hap=(0.0, -0.05, -1.0), root=m["root"], curl=0.10, out=0.55))
    m = m.but("L", **moves.hand_on(lambda _g: Vector((0.36, 0.16, 0.36)), "L", had=(-0.3, -0.95, -0.1), hap=(0, 0.1, -1.0), root=m["root"], curl=0.45, out=0.5))
    S.person("man", look=MINER, keys=[(f(0.0), mood("focus", 0.6), 0), (off + 14, mood("joy", 0.5), 10)], **m)
    tip = lambda g: where(g) + Vector((0.012, -0.105, -0.010))  # noqa: E731
    come, stop, bolt = f("so") - 4, f("please") + 6, f("test") + 4
    start, near = Vector((0.47, -0.26, 0)), Vector((tip(stop + 8).x + 0.050, tip(stop + 8).y - 0.014, 0))
    d1 = (near - start).length

    def line(s):
        if s <= d1:
            q = start.lerp(near, s / d1) + Vector((0, -0.018 * math.sin(math.pi * max(0.0, s / d1)), 0))
            return q.x, q.y
        e = s - d1                                                                 # quay đầu rồi phóng đi
        a = min(e / 0.045, 1.0) * 2.5
        q = near + Vector((-0.018 * math.sin(a) * 0.4, -0.018 * (1 - math.cos(a)), 0))
        return q.x + max(0.0, e - 0.045) * 0.92, q.y - max(0.0, e - 0.045) * 0.38
    dist = M.path([(come, 0.0), (stop, d1), (bolt, d1), (bolt + 10, d1 + 0.055), (bolt + 30, d1 + 0.62)])
    press = lambda x, y: -0.0205 * np.exp(-(((x - palm.x) / 0.046) ** 2 + ((y - palm.y + 0.022) / 0.082) ** 2) ** 2.0) + 0.0055 * np.exp(-((np.hypot((x - palm.x) / 0.058, (y - palm.y + 0.022) / 0.098) - 1) / 0.16) ** 2)  # noqa: E731
    gz = lambda x, y: float(soil_z(x, y) + press(np.asarray(x, float), np.asarray(y, float)))  # noqa: E731
    walk = M.walker(line, dist, ground=gz, stride=0.056)
    pose = lambda g: M.sniff(walk(g), g, 1.3 * M.st(g, stop - 4, stop + 4) * (1 - M.st(g, bolt, bolt + 4)) + 0.3)  # noqa: E731
    S.track("mouse", lambda g: pose(g)["root"] @ Vector((0, -0.01, 0.014)))
    S.track("palm", where)
    if S.ghost:
        return
    pit(S, soil_z, dents=[(press, lambda g: 0.0 if g < down else min(1.0, max(0.0, -depth(g) / 0.022)) if g < deep + 4 else 1.0)], bare=lambda x, y: ((x - palm.x) / 0.058) ** 2 + ((y - palm.y + 0.022) / 0.098) ** 2 > 1)
    M.beast(S, "mouse", pose)
    _lantern((-0.40, 0.10, float(soil_z(-0.40, 0.10)) - 0.004), 7, 0.32)
    P.soft((0.40, -0.50, 0.40), (0.06, 0, 0.03), 3.2, (1.0, 0.90, 0.80), 0.35).visible_glossy = True
    P.soft((0.10, -0.1, 2.4), (0, 0, 0), 24, (0.58, 0.76, 1.0), 0.5)


# ================================================================ C19: cửa hầm sau mưa
POOLS = ((0.02, -0.34, 0.170, 0.115, 0.3), (-0.42, -0.62, 0.23, 0.15, -0.4), (0.44, -0.78, 0.21, 0.13, 0.5), (0.52, -0.16, 0.12, 0.08, 0.1), (-0.50, -0.06, 0.13, 0.09, 0.8), (0.05, -1.35, 0.42, 0.22, 0.2))
LEVEL = -0.006


def _pool(x, y):
    """1 ở lòng vũng, 0 ngoài bờ (bờ méo tự nhiên)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = np.zeros(np.broadcast(x, y).shape)
    wob = 0.30 * (P.fbm(x * 9 + 2, y * 9, 21, 3) - 0.5)
    for cx, cy, a, b, t in POOLS:
        u, v = (x - cx) * math.cos(t) + (y - cy) * math.sin(t), -(x - cx) * math.sin(t) + (y - cy) * math.cos(t)
        out = np.maximum(out, 1 - M.s1(np.hypot(u / a, v / b) + wob, 0.72, 1.22))
    return out


def yard_z(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 0.012 * (P.fbm(x * 5, y * 5, 14, 5) - 0.42) + 0.004 * (P.fbm(x * 38, y * 38, 15, 3) - 0.5) + 0.004 - 0.024 * _pool(x, y) + 0.10 * M.s1(np.abs(x), 1.2, 3.2)


def mouth(S):
    f = lambda w, n=1: S.f("C19", w, n)  # noqa: E731
    gz = lambda x, y: float(yard_z(x, y))  # noqa: E731
    pts = [(0.10, 0.10), (0.06, -0.06), (0.12, -0.17), (0.245, -0.28), (0.275, -0.42), (0.19, -0.54), (0.05, -0.62), (-0.05, -0.76), (-0.04, -0.95)]
    p = np.array(pts)
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    line = lambda s: tuple(np.asarray(pchip(seg, p, min(max(s, 0.0), seg[-1])), float))  # noqa: E731
    go = f("and") - 4
    dist = lambda g: 0.10 + 0.0068 * max(0.0, g - go) * M.st(g, go, go + 12) + 0.0  # noqa: E731
    walk = M.walker(line, dist, ground=gz, stride=0.050)
    pose = lambda g: M.shaken(M.sniff(walk(g), g, 0.8), g, f("shakes") - 2, f("dust") - f("shakes") + 6, 1.1)  # noqa: E731
    S.track("mouse", lambda g: pose(g)["root"] @ Vector((0, -0.005, 0.014)))
    if S.ghost:
        return
    P.begin(S, far=500.0, exposure=0.02)
    sun = (-160, 13)
    P.dome(S, sun=sun, nishita=0.10, air=(0.80, 0.66, 0.60), sunny=(2.6, 1.55, 0.85), clouds=0.55, lit=(1.7, 1.25, 0.95), shade=(0.42, 0.42, 0.50))
    P.sunlight(sun, 5.2, (1.0, 0.76, 0.50), 0.8)
    mud = grain("wet_mud", (0.022, 0.014, 0.009), (0.115, 0.074, 0.045), scale=16, bump=0.9, dist=0.006, rough=0.55, coat=0.12)
    ground(S, yard_z, name="yard", span=7.0, fine=0.006, core=0.62, mat=mud, keep=lambda x, y: y < 1.6)
    dry = lambda x, y: _pool(x, y) < 0.05  # noqa: E731
    crumbs("pebble", yard_z, 900, 1.5, 6, (0.0010, 0.0065), dry)
    wat = W.surface(S, "puddle", (0.80, 0.86, 0.88), ripple=0.05, scale=16, rate=0.5)
    n = 40
    for i, (x, y, a, b, _t) in enumerate(POOLS):
        r = max(a, b) * 1.35
        W.calm_water(P.field(f"puddle{i}", np.linspace(x - r, x + r, n), np.linspace(y - r, y + r, n), np.full((n, n), LEVEL), wat))
    P.grass(S, "tufts", (-3.4, 3.4, -4.5, 1.2), 210, 0.085, keep=lambda x, y: (np.abs(x) > 0.80 + 0.25 * np.sin(y * 3)) & (_pool(x, y) < 0.02), z=yard_z, falloff=5.0, center=(0, -0.5))
    old, beam, _cross, rock, iron = woods()
    k = Kit()                                                                      # khung cửa hầm, vách đất đá, đường ray gỗ
    for s in (-1, 1):
        k.box((0.24, 0.24, 1.95), (s * 0.82, 0.62, 0.95), old, 0.03, (0, s * 0.045, 0)).box((0.18, 0.18, 1.8), (s * 0.80, 1.7, 0.9), old, 0.02)
        k.grid([[(s * (0.95 + 0.06 * math.sin(4 * y + 6 * v)), y, v) for v in np.linspace(-0.05, 2.0, 9)] for y in np.linspace(0.7, 6.0, 20)], rock)
        k.box((0.055, 4.2, 0.045), (s * 0.30, 2.30, 0.030), iron, 0.006)
    k.box((2.25, 0.27, 0.26), (0, 0.62, 2.02), beam, 0.035)
    for j in range(7):
        k.box((0.95, 0.15, 0.05), (0, 0.45 + 0.55 * j, 0.004), beam, 0.012)
    k.grid([[(x, y, 1.95) for x in (-1.1, 1.1)] for y in (0.6, 6)], rock).grid([[(x, y, 0.0) for x in (-1.1, 1.1)] for y in (0.55, 6)], mud).grid([[(x, 6, v) for v in (0, 2)] for x in (-1.2, 1.2)], rock)
    k.ob("portal")
    xs, zs = np.linspace(-7, 7, 130), np.linspace(-0.3, 5.2, 60)                    # sườn đồi quanh cửa hầm
    X, Z = np.meshgrid(xs, zs)
    Y = 0.80 + 0.55 * np.maximum(Z, 0) + 0.55 * (P.fbm(X * 0.9, Z * 0.9, 31, 5) - 0.5) + 0.12 * (P.fbm(X * 5, Z * 5, 32, 4) - 0.5) - 0.12 * M.s1(np.abs(X), 1.2, 4)
    fc = W.grid_faces(len(zs), len(xs))
    co = np.stack([X, Y, Z], -1).reshape(-1, 3)
    c = co[fc].mean(1)
    P.put("bank", P.quads("bank", co, fc[~((np.abs(c[:, 0]) < 0.98) & (c[:, 2] < 2.06))][:, ::-1], grain("bank_earth", (0.030, 0.030, 0.014), (0.125, 0.105, 0.052), scale=6, bump=1.0, dist=0.05, rough=0.95)))
    P.imported("boulder_01", 0.85, (-1.45, 0.42, -0.10), 0.7)
    far = P.hills("far_hills", P.lawn_mat("hill_grass", (0.030, 0.045, 0.014), (0.090, 0.115, 0.036)), 60, 17, 420, 5, 0.012, 110, -2.0)
    far.rotation_euler = (0, 0, math.pi)
    P.trees(S, "wood", [(-9, -17, 0, 0.3, 0.9), (-14, -22, 0, 1.6, 1.0), (7.5, -19, 0, 2.2, 0.85), (13, -24, 0, 0.8, 1.05), (-4.5, -30, 0, 3.0, 1.0), (3.4, -33, 0, 1.1, 1.0)], "oak", "summer", 2, 0.25, 26000)
    P.plane("meadow", -60, 60, -70, -6.8, P.lawn_mat("yard_grass", (0.026, 0.042, 0.012), (0.085, 0.110, 0.034)), 0.0)
    P.imported("rusted_spade_01", 1.05, (1.02, 0.44, 0.0), -0.4, lay=(-16, -4))
    P.imported("wooden_bucket_01", 0.36, (-0.98, 0.18, float(yard_z(-0.98, 0.18)) - 0.004), 0.6)
    _lantern((1.22, 0.10, float(yard_z(1.22, 0.10)) - 0.004), 0, 0.32)
    M.beast(S, "mouse", pose)
    rnd = np.random.default_rng(4)                                                 # giọt còn đọng rơi từ dầm cửa xuống vũng nước
    t0, xx = rnd.uniform(0, 34, 9), rnd.uniform(-0.55, 0.55, 9)

    def drip(g):
        u = ((g + t0) % 34) / 30
        zz = 1.89 - 4.9 * np.maximum(0, u - 0.45) ** 2
        return np.stack([xx, np.full(9, 0.50), np.maximum(zz, 0.0)], 1), 0.0022 * (zz > 0.01) * M.s1(u, 0.0, 0.4)
    W.beads(S, "drips", drip, W.drop_mat(), 3)
    P.soft((-0.25, 0.42, 0.50), (0.1, -0.3, 0.02), 7.0, (1.0, 0.84, 0.66), 0.5)
    P.haze(S, 6, 160, 0.9)


STAGES = {"shaft": shaft, "drift": drift, "landing": landing, "soil": soil, "mouth": mouth}
