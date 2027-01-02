"""Chuyện trong lòng cát của phim `quicksand`: chồng cam xếp lỏng, hạt cát thật có nước ở giữa, mặt cắt bãi cát có đôi chân mắc kẹt.

Cam và hạt cát đổ bằng `tumble`: mô phỏng va chạm cầu mềm, nên hạt nào cũng lăn, tựa, kẹt đúng luật rơi."""
import math
from functools import lru_cache

import beats
import belly_water as BW
import body_kit as BK
import bpy
import events
import joins
import moves
import numpy as np
import penguin_street as PSt
import places_kit as P
import props as Q
import quicksand_kit as K
import real
import rig as R
from mathutils import Matrix, Vector
from props import col, Kit


@lru_cache(8)
def tumble(kind, n_frames=100):
    """(khung, hạt, 3): chồng xếp lỏng kiểu ô vuông bị một cú dậm làm đổ. kind = "orange" (có bốn vách thùng thấp) | "grain" (trong nước, rơi chậm)."""
    rnd = np.random.default_rng(7)
    r, (nx, ny, nz), half, wall, g, drag = (0.038, (7, 4, 5), (0.30, 0.18), 0.10, 9.8, 0.4) if kind == "orange" else (0.10, (9, 6, 7), (1.16, 0.80), 9.0, 3.4, 5.0)
    d = 2 * r * 1.004
    p = np.array([((i - (nx - 1) / 2) * d, (j - (ny - 1) / 2) * d, r + k * d) for k in range(nz) for j in range(ny) for i in range(nx) if kind == "grain" or (i >= k * 0.5 - 0.1 and i <= nx - 1 - k * 0.5 + 0.1)])
    if kind == "grain":                                                            # cát thật không xếp hàng: mỗi hạt lệch một chút, từng lớp xô ngang
        p[:, :2] *= 1.07
        p += rnd.uniform(-1, 1, p.shape) * np.array([0.030, 0.030, 0.014])
        p[:, 0] += 0.05 * np.sin(p[:, 2] / d * 2.1)
        p[:, 2] = np.maximum(p[:, 2], r)
    v, out, dt, sub = np.zeros_like(p), [p.copy()], 1 / 2400, 80
    v[:, :2] = rnd.normal(0, 0.10 if kind == "orange" else 0.05, (len(p), 2)) + (0.16 if kind == "orange" else 0.10) * p[:, 2:3] / p[:, 2].max() * np.array([[1.0, -0.8]])
    stiff, damp = 9000.0, 26.0
    for _f in range(n_frames):
        ii, jj = np.nonzero(np.triu(((p[:, None] - p[None]) ** 2).sum(-1) < (2 * r * 1.35) ** 2, 1))     # chỉ tính các cặp đang ở gần nhau
        for _s in range(sub):
            dv = p[ii] - p[jj]
            ln = np.sqrt((dv ** 2).sum(-1)) + 1e-9
            lap, u, rel = np.clip(2 * r - ln, 0, None), dv / ln[:, None], v[ii] - v[jj]
            vn, on = (rel * u).sum(-1), lap > 0
            push = (stiff * lap - damp * vn * on)[:, None] * u - 4.0 * (rel - vn[:, None] * u) * on[:, None]
            a = np.stack([np.bincount(ii, push[:, c], len(p)) - np.bincount(jj, push[:, c], len(p)) for c in range(3)], 1)
            a[:, 2] -= g
            bed = np.where((np.abs(p[:, 0]) > 0.36) | (np.abs(p[:, 1]) > 0.23), -0.45, 0.0) if kind == "orange" else 0.0   # văng khỏi thùng thì rơi tới nền chợ
            low = np.where(p[:, 2] > bed - r, np.clip(r + bed - p[:, 2], 0, None), 0)
            a[:, 2] += stiff * low - damp * v[:, 2] * (low > 0)
            a[:, :2] -= 5.0 * v[:, :2] * (low > 0)[:, None]
            for c in (0, 1):
                over = np.clip(np.abs(p[:, c]) + r - half[c], 0, None) * (p[:, 2] < wall + r)
                over = np.where(np.abs(p[:, c]) < half[c] + 0.2 * r, over, 0)
                a[:, c] -= np.sign(p[:, c]) * stiff * over + damp * v[:, c] * (over > 0)
            v += (a - drag * v) * dt
            p = p + v * dt
        out.append(p.copy())
    return np.array(out)


def rolled(path, f0, i, g, r, seed=0.0):
    """Vị trí và góc lăn của vật i ở khung g."""
    t = min(max(g - f0, 0.0), len(path) - 1.001)
    k = int(t)
    p = path[k][i] * (1 - t + k) + path[k + 1][i] * (t - k)
    d = Vector(p - path[0][i])
    turn = Matrix.Rotation(math.hypot(d.x, d.y) / r, 4, Vector((-d.y, d.x, 1e-6)))
    return Matrix.Translation(Vector(p)) @ turn @ Matrix.Rotation(seed, 4, Vector((0.3, 0.5, 0.8)).normalized())


# ================================================================ C06, C07: sạp cam, rồi chồng cam đổ
def stall(S):
    a, step, soup = S.f("C07", 0), S.f("C07", "step"), S.f("C07", "falls")
    hit = step + 4
    S.track("stack", lambda _g: Vector((0, 0, 0.62)))
    S.track("gap", lambda _g: Vector((0.0382, -0.118, 0.45 + 0.0763 * 3)))
    foot = beats.stroke(hit, up=11, hold=200, down=10, wind=0.18)
    S.track("foot", lambda g: Vector((-0.62, -0.10, 0.05 + 0.30 * (1 - min(1.0, foot(g))))))
    m = moves.stand("relaxed", seed=5, at=(-0.66, 0.02, 0.0), yaw=52, look=(0, -1, 0.5))
    S.person("buyer", look={"build": "man", "skin": "#8a5a3c", "hair": "#17110d", "hairdo": "short", "top": "overshirt:#55603f", "bottom": "jeans:#2f3f55", "shoes": "boots:#3a2a1e"}, seed=5, keys=[(S.f("C06", 0), moves.mood("curious", 0.6), 4)], extra=False, **_stamp(m, foot))
    for i, (x, y, yaw, top, kind) in enumerate(((1.9, 3.6, 30, "sweater:#8a3b2c", "woman"), (-1.5, 4.4, -60, "jacket:#33485c", "man"), (0.5, 5.6, 75, "overshirt:#a98a4c", "woman"))):
        S.person(f"shopper{i}", look={"build": kind, "hair": "#2a1a10", "skin": ("#d8a583", "#6b4028", "#b98260")[i], "top": top, "bottom": "jeans:#2c3a55"}, extra=True, **moves.stand("waiting", at=(x, y, 0), yaw=yaw, seed=30 + i))
    if S.ghost:
        return
    P.begin(S, far=300.0, exposure=0.16)
    P.dome(S, sun=(-50, 32), nishita=0.09, air=(0.72, 0.76, 0.82), sunny=(1.7, 1.45, 1.15), clouds=0.4)
    P.plane("market_floor", -14, 14, -10, 14, P.tiles("market_slabs", (0.30, 0.28, 0.25), (0.13, 0.125, 0.115), (0.60, 0.40), 0.7, 0.5))
    wood, dark = P.planks("crate_wood", (0.30, 0.19, 0.10), (0.50, 0.35, 0.20), 0.07, 0.9), P.planks("crate_dark", (0.16, 0.10, 0.055), (0.28, 0.185, 0.11), 0.09, 1.2)
    k = Kit().box((0.66, 0.42, 0.020), (0, 0, 0.44), wood, 0.003)
    for s in (-1, 1):
        k.box((0.66, 0.014, 0.085), (0, s * 0.197, 0.492), wood, 0.003).box((0.014, 0.40, 0.085), (s * 0.317, 0, 0.492), wood, 0.003)
    k.box((0.72, 0.46, 0.43), (0, 0, 0.215), dark, 0.006)
    for i, (x, y) in enumerate(((1.05, 0.25), (1.95, 0.35), (-1.25, 0.75), (-2.15, 0.85), (0.2, 2.5), (1.5, 2.6))):
        k.box((0.72, 0.52, 0.44), (x, y, 0.22), dark, 0.006, (0, 0, 0.1 * (i % 3 - 1))).box((0.68, 0.48, 0.10), (x, y, 0.49), wood, 0.004, (0, 0, 0.1 * (i % 3 - 1)))
    awn = Q.fabric("awning", (0.10, 0.24, 0.20), 90)
    k.grid([[(x, 1.5 + 1.7 * v, 2.55 - 0.45 * (1 - v) + 0.02 * math.sin(x * 5)) for x in np.linspace(0.4, 3.4, 40)] for v in np.linspace(0, 1, 6)], awn)
    for x in (0.5, 3.3):
        k.tube([(x, 1.55, 0), (x, 1.55, 2.15)], 0.022, col("steel", (0.50, 0.50, 0.505), rough=0.3, metal=1.0), n=10)
    k.ob("market")
    for i, (x, c, st) in enumerate(((0.0, (0.36, 0.22, 0.16), "flat"), (15.5, (0.44, 0.40, 0.33), "flat"))):        # dãy phố sau chợ
        Q.put(f"market_side{i}", P.tower(70 + i, 5, 2, 9, 0.12, c, st, 3.0, shop=True), None, (x, 13.0, 0), (0, 0, 0))
    path, base = tumble("orange"), Vector((0, 0, 0.45))
    one = PSt.orange("orange_one")
    for i in range(path.shape[1]):
        o = Q.put(f"orange_s{i}", one.data)
        S.move(o, lambda g, i=i: Matrix.Translation(base) @ rolled(path, hit, i, g, 0.038, i * 1.7))
    one.hide_render = True
    rnd = np.random.default_rng(3)
    lemon = Kit().ball((0, 0, 0), 0.030, Q.grain("lemon_peel", (0.72, 0.52, 0.03), (0.86, 0.66, 0.07), scale=90, bump=0.4, dist=0.001, rough=0.4, coat=0.2), 22, (1.28, 1, 1)).ob("lemon")
    apple = Kit().lathe([(0, 0.006), (0.018, 0), (0.036, 0.028), (0.034, 0.055), (0.014, 0.068), (0, 0.060)], Q.grain("apple_skin", (0.36, 0.035, 0.02), (0.55, 0.16, 0.05), scale=14, axis=(4, 4, 1), rough=0.28, coat=0.4), n=26).ob("apple")
    for nm, ob, spots in (("lemons", lemon, ((1.05, 0.25), (-2.15, 0.85), (1.5, 2.6))), ("apples", apple, ((1.95, 0.35), (-1.25, 0.75), (0.2, 2.5)))):
        P.scatter(nm, ob, [(x + rnd.uniform(-0.29, 0.29), y + rnd.uniform(-0.19, 0.19), 0.55 + rnd.uniform(0, 0.035), rnd.uniform(0, 6), 1.0) for x, y in spots for _ in range(70)])
    ev = events.happen(S, "step", hit, Vector((-0.58, -0.12, 0.02)), 0.8)
    events.puff(S, "market_dust", ev, (0.30, 0.27, 0.23), n=200, r=(0.0001, 0.0008), wide=0.10, up=0.5, floor=0.0)
    P.haze(S, 10, 120)
    P.sunlight((-50, 32), 3.4, (1.0, 0.88, 0.72), 0.6)
    P.soft((-0.9, -1.8, 1.7), (0, 0, 0.6), 64, (1.0, 0.92, 0.82), 1.2)
    del a, soup
    ob = PSt.orange("join_orange_in", 0.046)
    ob.data.materials.clear()
    ob.data.materials.append(K.amber_orange("join_orange", expo=S.exposure))
    joins.sweep(S, ob, "C06", "in", span=4)                      # hạt cát vàng thành quả cam
    real.mood(bpy.context.scene, Vector((0.0, 0.9, 1.5)), world=0.8)


def _stamp(m, foot):
    """Chân phải nhấc rồi dậm mạnh xuống cạnh thùng cam."""
    up = lambda g: max(0.0, 1 - foot(g))  # noqa: E731
    return m.plus({"+ftR": lambda g: (1.0, (0.0, -0.10 * up(g), 0.16 * up(g)))})


# ================================================================ giữa các hạt cát
TONES = (((0.34, 0.20, 0.085), (0.62, 0.42, 0.20)), ((0.46, 0.38, 0.27), (0.70, 0.62, 0.48)), ((0.16, 0.085, 0.045), (0.34, 0.20, 0.11)), ((0.30, 0.29, 0.26), (0.52, 0.51, 0.47)), ((0.40, 0.16, 0.06), (0.58, 0.30, 0.13)), ((0.38, 0.27, 0.14), (0.66, 0.50, 0.29)))


def quartz(name, r, seed):
    """Hạt cát thạch anh: khối đa diện đã mòn cạnh, mặt rỗ, mỗi hạt một màu (mật ong, khói, gỉ sắt)."""
    v, f = BW._ico(4)
    rnd = np.random.default_rng(seed)
    n = rnd.normal(size=(15, 3))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    cut = rnd.uniform(0.74, 0.96, 15)
    far = np.stack([cut[i] / np.maximum(v @ n[i], 0.05) for i in range(15)] + [np.full(len(v), 1.06)])
    rad = -np.log(np.exp(-far * 17).sum(0)) / 17                                    # mềm cạnh: giao của các mặt cắt, góc bo tròn
    rad = rad / rad.mean() * (1 + 0.05 * (P.fbm(v[:, 0] * 5 + seed, v[:, 1] * 5 + v[:, 2] * 4, seed + 9, 4) - 0.5))
    m = Q.grain(f"quartz_grain{seed % 6}", *TONES[seed % 6], scale=6.5, bump=0.9, dist=0.008, rough=0.34, coat=0.35)
    p = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Radius"].default_value, p.inputs["Subsurface Scale"].default_value = 0.30, (1.0, 0.6, 0.3), 0.05
    return P.put(name, P.quads(name, v * rad[:, None] * r * np.array([1.0, 0.95, 0.91]), f, m))


def water_light(S):
    """Trong nước lẫn sét: xanh xám đục, sáng từ trên xuống."""
    S.sky((0.050, 0.082, 0.088), 1.0)
    S.far, S.exposure = 40.0, 0.25
    BK.lamp((-1.9, -1.0, 2.9), (0, 0, 0.6), 105, (1.0, 0.90, 0.74), 1.0)
    BK.lamp((2.2, 1.6, 2.2), (0, 0, 0.6), 110, (0.56, 0.84, 0.95), 1.2)
    BK.lamp((0.3, -2.6, 0.4), (0, 0, 0.6), 9, (0.90, 0.95, 1.0), 1.6)
    P.haze(S, 1.2, 5.5, 0.90)


def grains(S):
    a, hit, soup = S.f("C07", 0), S.f("C07", "whole"), S.f("C07", "soup")
    path, r = tumble("grain"), 0.10
    S.track("heart", lambda _g: Vector((0.0, -0.10, 0.60)))
    if S.ghost:
        return
    water_light(S)
    kinds = [quartz(f"grain_kind{i}", r * 1.03, i) for i in range(6)]
    for i in range(path.shape[1]):
        o = Q.put(f"grain_s{i}", kinds[i * 5 % 6].data)
        S.move(o, lambda g, i=i: rolled(path, hit, i, g, r, i * 2.3))
    for q in kinds:
        q.hide_render = True
    P.scatter("grain_bed", Q.put("grain_bed_one", kinds[0].data), [(x * 0.2 + 0.1 * (y % 2), y * 0.18, -0.10, x * 1.3 + y, 1.02) for x in range(-16, 17) for y in range(-7, 15)])
    jit = np.random.default_rng(12)
    for q in range(3):
        P.scatter(f"grain_far{q}", Q.put(f"grain_far_one{q}", kinds[(3, 0, 5)[q]].data), [(x * 0.215 + 0.07 * (z % 2) + jit.uniform(-0.03, 0.03), 1.00 + 0.19 * y + jit.uniform(-0.03, 0.03), 0.10 + 0.185 * z + jit.uniform(-0.02, 0.02), jit.uniform(0, 6), 1.0, jit.uniform(0, 6), jit.uniform(0, 6)) for x in range(-14, 15) for y in range(5) for z in range(10) if (x + 2 * y + z) % 3 == q])
    rnd = np.random.default_rng(6)
    n = 900
    c0, life = np.stack([rnd.uniform(-1.4, 1.4, n), rnd.uniform(-1.3, 0.9, n), rnd.uniform(0, 1.6, n)], 1), rnd.uniform(0, 1, n)

    def clay(g):                                                                   # vụn sét trôi lơ lửng; chồng đổ thì nước ùa lên cuốn theo
        t, k = (g - a) / 30, 1 - math.exp(-max(0.0, g - hit) / 16)
        z = (c0[:, 2] + 0.02 * t + 0.85 * k * (0.35 + life)) % 1.7
        return np.stack([c0[:, 0] + 0.05 * np.sin(t * 0.8 + life * 9) + 0.16 * k * np.sin(6 * z + life * 20), c0[:, 1] + 0.04 * np.cos(t * 0.7 + life * 7), z], 1), 0.0022 + 0.0042 * life ** 3
    BW.beads(S, "clay_drop", clay, col("clay_fleck", (0.46, 0.42, 0.36), rough=0.8), sub=1)
    ev = events.happen(S, "splash", soup, Vector((0.0, -0.3, 0.95)), 0.6)              # nước bật lên khi chồng hạt sụp: hạt sụp là mặt đáp, vụn sét bắn là chất đáp
    events.puff(S, "clay_drop_burst", ev, (0.40, 0.36, 0.30), n=260, r=(0.002, 0.007), wide=0.55, up=0.8)
    ev.done.add("surface")


# ================================================================ mặt cắt bãi cát: đôi chân trong cát
def cut_sand(S, loose, depth):
    """Vách cát cắt đứng ngay sau đôi chân: loose(khung) = 1 thì cát quanh chân nhão sẫm đầy nước, 0 thì hạt đã ép chặt, nhạt và ráp."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        k = lambda op, *q, **kw: P._m(nt, op, *q, **kw)  # noqa: E731
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(v, sep.inputs[0])
        near = k("MULTIPLY_ADD", k("ADD", k("ABSOLUTE", sep.outputs["X"]), k("MULTIPLY", R._noise(nt, v, 5, 5, 0.6), 0.16)), -6.0, 2.5, clamp=True)
        foot = k("MULTIPLY_ADD", k("ADD", k("ADD", sep.outputs["Z"], BK.value(S, nt, depth)), k("MULTIPLY", R._noise(nt, v, 9, 4, 0.6), 0.10)), 9.0, 0.3, clamp=True)      # chỉ nhão tới gót chân
        soup = k("MULTIPLY", k("MULTIPLY", near, foot), BK.value(S, nt, loose))
        layer = R._noise(nt, R._coords(nt, (0.5, 1, 7.0)), 3.0, 6, 0.6)
        dry = R._ramp(nt, layer, [(0.30, (0.145, 0.108, 0.070)), (0.52, (0.270, 0.205, 0.135)), (0.72, (0.200, 0.150, 0.098))])
        fine = R._ramp(nt, R._noise(nt, v, 240, 3, 0.7), [(0.30, (0.55, 0.55, 0.55)), (0.72, (1.25, 1.22, 1.15))])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type, mul.inputs[0].default_value = "RGBA", "MULTIPLY", 1.0
        nt.links.new(P._mix(nt, soup, dry, (0.030, 0.028, 0.024)), mul.inputs[6])
        nt.links.new(fine, mul.inputs[7])
        nt.links.new(mul.outputs[2], p.inputs["Base Color"])
        nt.links.new(k("MULTIPLY_ADD", soup, -0.62, 0.80), p.inputs["Roughness"])
        R._bump(nt, p, R._noise(nt, v, 170, 5, 0.75), 0.7, 0.0035)
        return m
    xs, zs = P.spread(0.6, 0.02, 9, 1.12), np.concatenate([-np.geomspace(5, 1.35, 12), np.arange(-1.3, 0.001, 0.02)])
    X, Z = np.meshgrid(xs, zs)
    y = -0.030 + 0.016 * (P.fbm(X * 9, Z * 9, 5, 4) - 0.5) - 0.10 * np.clip(np.abs(X) - 0.20, 0, 0.5)
    f = [(j * len(xs) + i, j * len(xs) + i + 1, (j + 1) * len(xs) + i + 1, (j + 1) * len(xs) + i) for j in range(len(zs) - 1) for i in range(len(xs) - 1)]
    P.put("cut_sand_water", P.quads("cut_sand_water", np.stack([X, y, Z], -1).reshape(-1, 3), np.array(f), Q.mat("cut_sand", make)))

    def veil(n):                                                                   # màn cát mỏng phía trước: mờ đục ở xa chân, hé trong quanh chân
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        k = lambda op, *q, **kw: P._m(nt, op, *q, **kw)  # noqa: E731
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(v, sep.inputs[0])
        side = k("MULTIPLY_ADD", k("ADD", k("ABSOLUTE", sep.outputs["X"]), k("MULTIPLY", R._noise(nt, v, 7, 6, 0.7), 0.20)), 4.6, -0.95, clamp=True)
        fleck = k("MULTIPLY_ADD", R._noise(nt, v, 60, 4, 0.8), 2.6, -1.05, clamp=True)
        nt.links.new(k("MAXIMUM", k("MULTIPLY", side, 0.97), k("MULTIPLY", fleck, k("MULTIPLY_ADD", BK.value(S, nt, loose), -0.55, 0.60))), p.inputs["Alpha"])
        nt.links.new(R._ramp(nt, R._noise(nt, v, 200, 4, 0.7), [(0.3, (0.100, 0.075, 0.048)), (0.72, (0.265, 0.205, 0.135))]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.6
        R._bump(nt, p, R._noise(nt, v, 170, 5, 0.75), 0.7, 0.0035)
        return m
    y2 = -0.155 - 0.09 * np.clip((-Z - 0.55) / 0.3, 0, 1) + 0.014 * P.fbm(X * 6, Z * 6, 8, 3)
    top = np.stack([X, y2, Z - 0.004], -1).reshape(-1, 3)
    sheet = P.put("cut_haze", P.quads("cut_haze", top, np.array(f), Q.mat("cut_veil", veil)))
    sheet.visible_shadow = False


def swarm(S, name, loose, legs, n=6400, seed=5):
    """Hạt cát phóng to quanh chân: lỏng thì rời nhau, lơ lửng; chặt thì khít vào ống quần. legs(khung) = [(đỉnh, mũi)] trục từng cẳng chân."""
    rnd = np.random.default_rng(seed)
    side, h, ang = rnd.integers(0, 2, n), rnd.uniform(-1.0, 1.30, n), rnd.uniform(-0.15, math.pi + 0.15, n)
    rim = np.where(rnd.uniform(0, 1, n) < 0.5, rnd.normal(0.0, 0.34, n), math.pi - rnd.normal(0.0, 0.34, n))      # mặt cắt mở phía trước: hạt viền hai bên chân, chỉ lác đác đằng trước
    ang = np.where((rnd.uniform(0, 1, n) < 0.955) & (h < 1.06), rim, ang)
    lay = rnd.uniform(0, 1, n) ** 1.5
    big, ph = rnd.uniform(0.0036, 0.0082, n), rnd.uniform(0, 6.28, n)
    tone = rnd.integers(0, 3, n)

    def at(g):
        u, ax = loose(g), legs(g)
        top, tip = np.array([ax[0][0], ax[1][0]], float)[side], np.array([ax[0][1], ax[1][1]], float)[side]
        c = top + (tip - top) * h[:, None]
        rad = 0.064 + 0.020 * np.clip(1 - h, 0, 1.6) + lay * (0.045 + 0.320 * u) + 0.030 * u
        w = 0.010 * u
        return np.stack([c[:, 0] + rad * np.cos(ang) + w * np.sin(g * 0.13 + ph), c[:, 1] - rad * np.sin(ang) * 0.92 + w * np.cos(g * 0.11 + ph), c[:, 2] + w * np.sin(g * 0.09 + 2 * ph) - 0.02 * (1 - u)], 1) * np.array([1, 1, 1.0]) - np.array([0, 0, 1.0]) * np.clip(c[:, 2:3] + 0.012, 0, None)
    for t, c in enumerate(((0.150, 0.108, 0.064), (0.088, 0.062, 0.038), (0.225, 0.175, 0.115))):
        w = tone == t
        BW.beads(S, f"{name}_drop{t}", lambda g, w=w: (at(g)[w], big[w]), col(f"cut_grain{t}", c, rough=0.45, coat=0.3), sub=1)


BELOW = {"warm": ((1.0, 0.88, 0.72), (0.72, 0.86, 1.0), 34, 13), "cold": ((0.50, 0.72, 1.0), (1.0, 0.70, 0.46), 30, 9), "hard": ((1.0, 0.50, 0.28), (0.34, 0.50, 0.90), 30, 15), "teal": ((0.42, 0.95, 0.88), (1.0, 0.80, 0.55), 32, 12)}


def below(S, shot, depth, loose, *, turn=None, mood="strain", extra=None, tone="warm", hour="gold"):
    """Đôi chân nhìn qua mặt cắt. turn(khung) = độ xoay hông để chân ngọ nguậy."""
    a = S.f(shot, 0)
    m = K.stuck(depth, seed=6, lively=0.4)
    if turn:
        m = m.plus({"+pelr": lambda g: (1.0, (0, 0, turn(g)))})
    if extra:
        m = m.plus(extra)
    S.person("man", look=K.MAN, seed=3, keys=[(a, {"look": (0, -0.8, 0.9), **moves.mood(mood, 0.8)}, 4)], **m)
    S.track("shins", lambda g: Vector((0, 0, 0.34 - depth(g))))
    S.track("foot", lambda g: Vector((-0.10, -0.05, 0.10 - depth(g))))
    S.track("man", lambda g: Vector((0, 0, 1.32 - depth(g))))
    root = m["root"]

    def legs(g):
        return [(tuple(S.joint("man", f"knee{q}", g)), tuple(S.joint("man", f"ankle{q}", g))) for q in "RL"]
    if S.ghost:
        return None
    K.flats(S, cut=True, hour=hour)
    main, back, kp, bp = BELOW[tone]                                               # mỗi lần xuống dưới cát là một thế giới màu khác
    cut_sand(S, loose, depth)
    P.soft((-0.9, -2.2, 0.5), (0, 0, -0.5), kp, main, 1.1)
    P.soft((1.3, -1.8, -0.2), (0, 0, -0.55), bp, back, 1.0)
    K.face_light((0, 0, 0.45), 34)
    real.mood(bpy.context.scene, Vector((0, 0, 0.45)), world=0.8)
    return legs, root


def sinking(S):
    """C09: chân tụt xuống giữa cát nhão, chậm dần."""
    a, down, long = S.f("C09", 0), S.f("C09", "down"), S.f("C09", "long")
    depth = K.drops((a, 0.58, 1), (a + 1, 0.70, 26), (down, 0.86, 30), (down + 22, K.WAIST, 46))
    got = below(S, "C09", depth, lambda g: 1.0, mood="fear")
    if got:
        swarm(S, "cloud", lambda g: 1.0, got[0])
        K.dive(S, "C09", "in", 5)
    del long


def packing(S):
    """C14: nước dâng lên trên, hạt lắng xuống và khít lại quanh ống quần."""
    a, settle, packs = S.f("C14", 0), S.f("C14", "settles"), S.f("C14", "packs")
    loose = lambda g: 1 - 0.45 * beats.ease((g - settle + 6) / 26) - 0.55 * beats.ease((g - packs) / 14)  # noqa: E731
    jerk = beats.stroke(packs + 16, up=8, hold=8, down=9, wind=0.1)
    got = below(S, "C14", lambda g: K.WAIST - 0.045 * jerk(g), loose, mood="fear", tone="cold", extra={"+pelr": lambda g: (1.0, (7 * jerk(g), 0, 5 * jerk(g)))})
    if got:
        swarm(S, "pack", loose, got[0])
        K.dive(S, "C14", "in", 3)
        m = Q.clear_glass("squeezed_water", (0.80, 0.90, 0.90))
        ob = Kit().box((1.1, 0.06, 1.0), (0, 0.0, -0.5), m, 0.004).ob("squeezed_water")     # nước bị ép ra, nằm thành lớp trong ở trên
        S.move(ob, lambda g: Matrix.Translation((0, 0.02, 0.006)) @ Matrix.Diagonal((1, 1, max(0.004, 0.075 * (1 - loose(g))), 1)), scale=True)
        events.happen(S, "grab", packs, Vector((0, 0, -0.5)), 0.7).done.update(("body", "surface"))      # thân giật lên 4,5 cm (jerk), hạt khít lại (loose)
    del a


def held(S):
    """C15: bàn chân bị giữ chặt, dây buộc ở cổ giày căng cứng mà không nhúc nhích."""
    a, one, force = S.f("C15", 0), S.f("C15", "one"), S.f("C15", "force")
    heave = lambda g: beats.stroke(one + 4, up=12, hold=12, down=10)(g) + beats.stroke(force + 6, up=10, hold=60, down=14)(g)  # noqa: E731
    got = below(S, "C15", lambda g: K.WAIST - 0.016 * heave(g), lambda g: 0.0, tone="hard", hour="red", extra={"+pelr": lambda g: (1.0, (5 * heave(g), 0, 4 * heave(g)))})
    if got:
        swarm(S, "tight", lambda g: 0.0, got[0])
        events.happen(S, "grab", one + 4, Vector((0, 0, -0.6)), 0.7).skip("surface", "cát đã siết chặt, đứng yên chính là ý của câu").done.add("body")      # thân giằng (heave)
    del a


def wiggle(S):
    """C17: cẳng chân ngọ nguậy chậm, khe hở mở ra, nước rỉ xuống theo."""
    a, go, water, back = S.f("C17", 0), S.f("C17", "wiggle"), S.f("C17", "water"), S.f("C17", "trickle")
    w = lambda g: math.sin((g - go) * 0.20) * beats.ease((g - go + 6) / 14)  # noqa: E731
    loose = lambda g: 0.72 * beats.ease((g - go - 10) / max(40, back - go + 20))  # noqa: E731
    got = below(S, "C17", lambda g: K.WAIST - 0.02 - 0.02 * loose(g), loose, turn=lambda g: 7.5 * w(g), mood="focus", tone="teal", hour="violet")
    if not got:
        return
    swarm(S, "ease", loose, got[0])
    K.dive(S, "C17", "in", 4)
    joins.gust(S, "C17", "out", K.froth(S.exposure), seed=7, way=(0, 1), size=(0.003, 0.011))        # bọt khí dâng kín khung
    rnd = np.random.default_rng(8)
    n = 320
    side, t0, off, ang = rnd.integers(0, 2, n), rnd.uniform(go + 10, S.f("C17", 1.0), n), rnd.uniform(0.078, 0.105, n), rnd.uniform(0.2, math.pi - 0.2, n)

    def run(g):                                                                    # giọt nước len xuống dọc ống quần
        ax = got[0](g)
        k = np.clip((g - t0) / 34, 0, 1)
        top, tip = np.array([ax[0][0], ax[1][0]], float)[side], np.array([ax[0][1], ax[1][1]], float)[side]
        c = top + (tip - top) * (k * 1.25 - 0.35)[:, None]
        c[:, 2] = np.minimum(c[:, 2], 0.0)
        return np.stack([c[:, 0] + off * np.cos(ang), c[:, 1] - off * np.sin(ang), c[:, 2]], 1), np.where((k > 0) & (k < 1), 0.0048, 1e-5)
    BW.beads(S, "seep_drop", run, BW.drop_mat("seep_drops"), sub=2)
    del a, water


STAGES = {"stall": stall, "grains": grains, "sinking": sinking, "packing": packing, "held": held, "wiggle": wiggle}
