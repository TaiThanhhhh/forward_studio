"""D-057 — phụ kiện (thắt lưng, cà vạt, đồng hồ, khăn, râu, ba lô, găng, tất) và đồ liền thân (phi hành gia 1971, nhảy dù) cho tủ đồ (wardrobe.py)."""
import math

import bmesh
import bpy
import figure as F
import inner
import numpy as np
import rig as R
from garments import (
    CHAIN,
    HORN,
    METAL,
    NECK,
    NECK_N,
    SHAPE,
    STAND,
    TOP,
    TRUNK,
    VOX,
    J,
    Sheet,
    _arm,
    _slack,
    along,
    cast,
    collar,
    cord,
    emit,
    fabric,
    firm,
    fuse,
    half,
    hem,
    hoop,
    interp,
    limb_at,
    loft,
    make_top,
    noise,
    patch,
    ride,
    ridge,
    rumple,
    smooth_path,
    solid,
    strap,
    trim,
    trunk_of,
    trunk_ring,
    tube_of,
    weigh,
    zipper,
)
from hair_shoes import glassy, mirror, roots, rubber, shell, shoe, strands, unit
from mathutils import Matrix, Vector


# ================================================================ thắt lưng, cà vạt, đồng hồ, khăn, râu, ba lô
def over(s, pts, off, n=40, tree=None):
    """Đường nằm sát mặt vải: các mốc chỉ cần gần đúng. → (điểm, pháp tuyến)."""
    tree, out = tree or s.tree(), []
    p = smooth_path(pts, n)
    for _ in range(2):
        hit = [tree.find_nearest(Vector(q)) for q in p]
        p = np.array([h[0] + h[1] * off for h in hit])
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    out = np.array([h[1] for h in hit])
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return p, out


def box(at, half, d=(0, 0, 1), power=7.0, soft=0.12, n=36, rows=10):
    """Hộp bo góc: half = (nửa ngang, nửa dày, nửa dài theo d)."""
    rings = []
    for t in np.linspace(-1, 1, rows):
        k = (1 - max(0, (abs(t) - (1 - soft)) / soft) ** 2 * 0.22)
        rings.append(hoop(Vector(at) + Vector(d) * half[2] * float(np.sign(t) * abs(t) ** 0.7), d, half[0] * k, half[1] * k, n, power))
    return loft(rings)


def make_belt(build_):
    shape, ease = SHAPE[build_], [(0.7, 0.0135), (1.0, 0.0125)]
    at, d, a, b = trunk_ring(0.889, ease, shape)
    p = hoop(at, d, a, b, 72, 2.2)
    s = firm(Sheet(*strap(p, [q - at for q in p], 0.032, 0.0036, closed=True), 0), "pelvis")
    f = Vector((0, at.y - b - 0.003, 0.889))
    s.join(firm(Sheet(*cord([f + Vector((x, 0, z)) for x, z in ((-0.020, -0.018), (0.020, -0.018), (0.020, 0.018), (-0.020, 0.018))], 0.0026, 8, closed=True), 1), "pelvis"))
    s.join(firm(Sheet(*cord([f + Vector((0.018, -0.002, 0)), f + Vector((-0.021, -0.003, 0))], 0.0018), 1), "pelvis"))
    s.arm = np.zeros(len(s.x))
    return [emit("belt", s, [R.solid("belt", (0.035, 0.020, 0.012), rough=0.42, coat=0.2, noise=0.2, scale=300), solid(METAL)], sub=1, ease=0)]


def make_tie(top_, build_):
    base, _m = make_top(top_, build_, VOX, False)
    p, no = over(base, [(0, -0.135, 1.372), (0, -0.17, 1.32), (0, -0.23, 1.20), (0, -0.23, 1.08), (0, -0.22, 0.955)], 0.0050, 44)
    n = len(p)
    w = [0.030 + 0.045 * (i / n) ** 0.9 if i < n - 4 else (n - 1 - i) * 0.020 + 0.004 for i in range(n)]
    s = ride(Sheet(*strap(p, no, w, 0.0035)), base)
    k, kn = Vector(p[0]), Vector(no[0])
    d = Vector(p[4] - p[0]).normalized()
    knot = loft([hoop(k + kn * 0.004 + d * t, d, a, a * 0.55, 16, 3) for t, a in ((-0.018, 0.012), (-0.016, 0.0165), (0.004, 0.0150), (0.018, 0.0115), (0.021, 0.008))])
    s.join(ride(Sheet(*knot), base))
    s.arm = np.zeros(len(s.x))
    return [emit("tie", s, [fabric("tie", (0.10, 0.02, 0.03), "stretch")], sub=1, ease=2)]


def make_watch():
    """Đồng hồ thông minh ở cổ tay trái."""
    at, d, _r = along("arm", "L", 1.93, REST)
    p = hoop(at, d, 0.0345, 0.0285, 40)
    s = firm(Sheet(*strap(p, [q - at for q in p], 0.021, 0.0024, closed=True)), "foreL")
    up = (Vector((0, 1, 0)) - d * d.y).normalized()
    c = at + up * 0.0300
    s.join(firm(Sheet(*loft([hoop(c + up * h, up, a, a * 1.16, 32, 4.5) for h, a in ((-0.002, 0.0145), (0.0, 0.0175), (0.006, 0.0180), (0.0085, 0.0165))]), 1), "foreL"))
    s.join(firm(Sheet(*loft([hoop(c + up * h, up, a, a * 1.16, 32, 4.5) for h, a in ((0.0080, 0.0160), (0.0092, 0.0155), (0.0096, 0.0140))]), 2), "foreL"))
    return [emit("watch", s, [R.solid("watch", (0.02, 0.022, 0.026), rough=0.55), solid(METAL), R.solid("screen", (0.004, 0.005, 0.007), rough=0.05, coat=1)], pose=None, sub=0)]


def make_scarf():
    rings = []
    for i in range(97):
        t = i / 96 * math.tau * 2
        c = np.array((math.sin(t) * 0.083, -0.060 - math.cos(t) * 0.084, 1.392 + 0.020 * i / 96 + 0.010 * math.sin(t * 1.5) - 0.012 * math.cos(t)))
        rings.append(hoop(Vector(c), (math.cos(t), math.sin(t), 0.05), 0.019, 0.027, 14, 2.4))
    q = fuse([loft(rings), loft([hoop(Vector(v), (0.05, -0.25, -1), 0.040, 0.011, 14, 3) for v in smooth_path([(0.028, -0.150, 1.385), (0.040, -0.222, 1.320), (0.048, -0.262, 1.220), (0.050, -0.275, 1.110)], 14)])], 0.0065, 4)
    q.x += q.normals() * (ridge(q.x * (18, 18, 34)) * 0.004)[:, None]
    q.arm = np.zeros(len(q.x))
    return [emit("scarf", firm(q, "chest"), [fabric("scarf", (0.35, 0.05, 0.04), "wool")], sub=1, ease=0)]


def make_beard(kind):
    """Râu từng sợi trên vùng cằm, má: beard | stubble | moustache."""
    rnd, skin = np.random.RandomState(8), F.take(F.body(), lambda n: n == "skin_w")["skin_w"]

    def want(c, _n):
        x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        lip = (z > 1.4635) & (z < 1.4775) & (x < 0.027) & (y < -0.165)
        if kind == "moustache":
            return lip
        jaw = (z < 1.4635 + np.clip((x - 0.028) * 0.9, 0, 0.055)) & (z > 1.405) & (y < -0.075) & ~((x < 0.028) & (np.abs(z - F.MOUTH) < 0.0105))
        return lip | (jaw & (z > 1.405 + np.clip((y + 0.15) * 0.25, 0, 0.03)))
    p, n = roots(skin, {"beard": 9000, "stubble": 9000, "moustache": 1500}[kind], rnd, want)
    ln = {"beard": 0.015, "stubble": 0.0022, "moustache": 0.009}[kind] * rnd.uniform(0.6, 1.1, len(p))
    side = np.where(p[:, 0] > 0, 1.0, -1.0) * (p[:, 2] > 1.462)
    d, P = unit(n * 0.55 + np.c_[side * 0.8, 0 * side, np.full(len(p), -0.9)] + rnd.normal(0, 0.16, p.shape)), []
    for t in np.linspace(0, 1, 5):
        P.append(p - n * 0.0006 + (d * t + np.array((0, 0, -0.25)) * t * t) * ln[:, None])
    return [strands(np.stack(P, 1), 0.00009, F.hair_mat(), name="hair_beard", taper=0.5)]


def shoulder_straps(s, off, wide, thick, slot, low=(0.120, 1.02)):
    """Hai quai vòng qua vai, xuống ngực, luồn dưới nách ra lưng."""
    tree = s.tree()
    for q in (-1, 1):
        p, no = over(s, [(q * 0.070, 0.05, 1.30), (q * 0.074, 0.02, 1.365), (q * 0.080, -0.055, 1.40), (q * 0.085, -0.135, 1.36), (q * 0.098, -0.205, 1.27), (q * 0.122, -0.205, 1.16), (q * 0.160, -0.120, 1.065), (q * low[0], 0.02, low[1])], off, 50, tree)
        s.join(ride(Sheet(*strap(p, no, wide, thick), slot), s))
        i = 26
        s.join(ride(Sheet(*box(p[i] + no[i] * thick, (wide * 0.62, 0.004, 0.013), power=5), slot + 1), s))


def make_backpack(top_, build_):
    base, _m = make_top(top_, build_, VOX, False)
    n = len(base.faces)
    shoulder_straps(base, 0.007, 0.052, 0.010, 1)
    s = _only(base, n)
    back = float(interp(TRUNK, 1.18)[2]) + dict(TOP[top_]["ease"])[1.12]
    body = fuse([box((0, back + 0.078, 1.185), (0.142, 0.072, 0.215), power=4.5, soft=0.30), box((0, back + 0.150, 1.115), (0.112, 0.030, 0.115), power=4.5, soft=0.35)], 0.0085, 6)
    body.x += body.normals() * (noise(body.x * (9, 9, 14)) * 0.004)[:, None]
    body.at = {"edge": np.ones(len(body.x)), "sa": np.where(body.x[:, 1] > back + 0.06, body.x[:, 2] - 1.31, 1.0), "sb": np.abs(body.x[:, 1] - back - 0.09)}
    s.join(firm(body, "chest"))
    s.join(firm(Sheet(*cord(smooth_path([(-0.030, back + 0.05, 1.395), (-0.020, back + 0.055, 1.430), (0.020, back + 0.055, 1.430), (0.030, back + 0.05, 1.395)], 14), 0.0055, 8), 1), "chest"))
    s.arm = np.zeros(len(s.x))
    return [emit("backpack", s, [fabric("backpack", (0.05, 0.08, 0.10), "twill"), solid(("webbing", (0.02, 0.02, 0.022), {"rough": 0.8})), solid(HORN)], sub=1, ease=4)]


def _only(s, first):
    """Chỉ giữ các mặt thêm vào sau mặt thứ `first`."""
    f, slot = s.faces[first:], s.slot[first:]
    ids = np.array(sorted({i for q in f for i in q}))
    to = {int(i): k for k, i in enumerate(ids)}
    o = Sheet(s.x[ids], [tuple(to[i] for i in q) for q in f])
    o.slot, o.W, o.at = list(slot), s.W[ids], {}
    return o


# ================================================================ đồ liền thân: phi hành gia, nhảy dù
def overall(ease, arm, leg, name, cloth, build_, color, accent=None, cuff=0.8, amount=1.0, mark=None):
    shape, vox = SHAPE[build_], 0.0095
    parts, hems = [trunk_of(ease, 0.715, 1.45, shape)], [(NECK, NECK_N, 0.14)]
    for q in "RL":
        for kind, t in (("arm", arm), ("leg", leg)):
            parts.append(tube_of(kind, q, [*t, (t[-1][0] + 0.18, t[-1][1])]))
            at, d, _r = along(kind, q, t[-1][0])
            hems.append((at, d, 0.14 if kind == "arm" else 0.17))
    s = trim(fuse(parts, vox, 12), hems, vox, thick=0.004)
    weigh(s, 45, shape=shape, ease=ease, vox=vox)
    if mark:
        s.at["mark"] = mark(s)
    s.at["sb"] = np.where(s.x[:, 2] > 0.75, s.x[:, 0], 1.0)
    rumple(s, amount, vox, seed=5.0, cuff=cuff)
    n = len(s.x)
    hem(s)
    s.arm = np.concatenate([s.arm, np.zeros(len(s.x) - n)])
    return s, [fabric(name, color, cloth, accent=accent)]


def ball_part(c, r, az, el, n=48, m=30, hole=None, lean=0.0):
    """Mảnh cầu: az, el = khoảng góc (độ), 0 = phía trước; lean = ngả lên (độ)."""
    vs, full = [], az[1] - az[0] >= 360
    cols = n if full else n + 1
    turn = Matrix.Rotation(math.radians(-lean), 3, "X")
    for i in range(m + 1):
        e = math.radians(el[0] + (el[1] - el[0]) * i / m)
        for j in range(cols):
            a = math.radians(az[0] + (az[1] - az[0]) * j / n)
            vs.append(np.array(Vector(c) + turn @ Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * r))
    fs = []
    for i in range(m):
        for j in range(n):
            if hole and hole(az[0] + (az[1] - az[0]) * (j + 0.5) / n, el[0] + (el[1] - el[0]) * (i + 0.5) / m):
                continue
            k = (j + 1) % n if full else j + 1
            fs.append((i * cols + j, i * cols + k, (i + 1) * cols + k, (i + 1) * cols + j))
    return np.array(vs), fs


def make_astronaut(build_, visor):
    """Bộ đồ đi trên Mặt Trăng kiểu 1971: áo liền nhiều lớp, khớp xếp nếp, ba lô duy trì sự sống, hộp điều khiển, ống dẫn, mũ cầu trong suốt và kính vàng."""
    white, C = (0.72, 0.71, 0.68), (0, -0.080, 1.548)
    leg = [(-0.12, 0.112), (0.1, 0.126), (0.5, 0.118), (0.85, 0.104), (1, 0.106), (1.15, 0.101), (1.5, 0.094), (1.86, 0.080)]
    s, mats = overall([(0.7, 0.036), (0.85, 0.040), (0.98, 0.050), (1.12, 0.052), (1.25, 0.042), (1.38, 0.036), (1.45, 0.040)], [(-0.12, 0.055), (0.0, 0.074), (0.22, 0.088), (0.7, 0.084), (1, 0.078), (1.3, 0.078), (1.7, 0.066), (1.90, 0.054)], leg, "suit", "suit", build_, white, cuff=0.7, amount=1.9)
    d = np.zeros(len(s.x))
    for q, sg in (("R", -1), ("L", 1)):                                            # khớp cao su xếp vòng ở khuỷu và gối
        for kind, lim in (("arm", s.x[:, 2] > 0.8), ("leg", s.x[:, 2] < 0.7)):
            _t1, t2, _th, _d = limb_at(s.x, kind, q)
            on = (s.x[:, 0] * sg > 0.05) & lim
            d += on * np.exp(-(t2 / 0.062) ** 4) * np.abs(np.sin(t2 / 0.0215 * math.pi)) * 0.0075
    s.x += s.normals() * (d - 0.002)[:, None]
    mats += [solid(METAL), rubber("suit_grey", (0.16, 0.165, 0.17)), R.solid("hose_red", (0.45, 0.03, 0.02), rough=0.4), R.solid("hose_blue", (0.03, 0.10, 0.42), rough=0.4)]
    for q, sg in (("R", -1), ("L", 1)):
        at, dr, _r = along("arm", q, 1.885)
        ring = hoop(at, dr, 0.056, 0.056, 40)
        s.join(ride(Sheet(*strap(ring, [v - at for v in ring], 0.020, 0.008, closed=True), 1), s))
        yb = 0.085
        path_ = smooth_path([(sg * 0.055, -0.272, 1.135), (sg * 0.085, -0.300, 1.120), (sg * 0.165, -0.255, 1.075), (sg * 0.222, -0.120, 1.050), (sg * 0.212, 0.02, 1.060), (sg * 0.170, yb + 0.03, 1.080)], 40)
        s.join(firm(Sheet(*cord(path_, [0.0125 + 0.0012 * (i % 2) for i in range(len(path_))], 10), 2), "chest"))
        for z, slot in ((1.135, 4 if sg < 0 else 3), (1.215, 3 if sg < 0 else 4)):
            f = cast(s.tree(), [(sg * 0.055, -0.1, z)], (0, 1, 0))[0][0]
            s.join(firm(Sheet(*loft([hoop(f + Vector((0, -h, 0)), (0, -1, 0), a, a, 20) for h, a in ((-0.01, 0.020), (0.010, 0.020), (0.012, 0.015), (0.026, 0.015), (0.027, 0.001))]), slot), "chest"))
    s.join(firm(Sheet(*loft([hoop(Vector((0, y, z)), (0, 0, 1), r, r2, 40) for z, y, r, r2 in ((1.330, -0.062, 0.128, 0.105), (1.368, -0.064, 0.118, 0.112), (1.395, -0.066, 0.119, 0.119), (1.412, -0.066, 0.117, 0.117))], cap=False)), "chest"))
    ring = [Vector((math.sin(a) * 0.122, -0.066 - math.cos(a) * 0.122, 1.412)) for a in np.linspace(0, math.tau, 56, endpoint=False)]
    s.join(firm(Sheet(*strap(ring, [v - Vector((0, -0.066, 1.412)) for v in ring], 0.034, 0.012, closed=True), 1), "chest"))
    pack = fuse([box((0, 0.145, 1.165), (0.215, 0.098, 0.285), power=8, soft=0.10), box((0, 0.166, 1.505), (0.195, 0.066, 0.062), power=8, soft=0.25)], 0.0115, 4)
    pack.x += pack.normals() * (noise(pack.x * 14) * 0.0045 + ridge(pack.x * (5, 5, 8)) * 0.003)[:, None]
    pack.at = {"edge": np.ones(len(pack.x)), "sa": pack.x[:, 2] - 1.37, "sb": np.where(pack.x[:, 1] > 0.2, np.abs(pack.x[:, 0]) - 0.15, 1.0)}
    s.join(firm(pack, "chest"))
    s.join(firm(Sheet(*box((0, -0.318, 1.180), (0.070, 0.038, 0.050), power=8), 2), "chest"))      # hộp điều khiển trước ngực
    for x in (-0.045, -0.015, 0.015, 0.045):
        s.join(firm(Sheet(*loft([hoop(Vector((x, -0.352 - h, 1.205)), (0, -1, 0), a, a, 14) for h, a in ((0, 0.009), (0.010, 0.008), (0.011, 0.001))]), 1), "chest"))
    tree = s.tree()
    for q in (-1, 1):
        p, no = over(s, [(q * 0.110, 0.09, 1.36), (q * 0.105, 0.0, 1.415), (q * 0.102, -0.10, 1.40), (q * 0.095, -0.215, 1.31), (q * 0.075, -0.265, 1.215)], 0.006, 36, tree)
        s.join(ride(Sheet(*strap(p, no, 0.040, 0.007), 2), s))
    s.arm = np.concatenate([s.arm, np.zeros(len(s.x) - len(s.arm))])
    out = [emit("suit", s, mats, ease=8)]
    b, bm_ = shoe("moon", trim_=False)
    out += [emit("shoeR", b, bm_, pose=None, ease=0, keep_volume=False), emit("shoeL", mirror(b), bm_, pose=None, ease=0, keep_volume=False)]
    out.append(from_skin("astro_gloves", lambda x, a: (a > 0.5) & _past_wrist(x, -0.055), 0.0062, [fabric("suit_glove", (0.60, 0.60, 0.59), "suit")], 8, cuts=[wrist_cut(q, -0.030) for q in "RL"]))
    if visor == "off":                                                             # đã tháo mũ
        return out
    window = lambda a, e: abs(a) < 66 - 8 * max(0, abs(e) - 30) / 8 and -36 < e < 40  # noqa: E731
    v, f = ball_part(C, 0.176, (-180, 180), (-54, 90), 72, 36, hole=window)
    sh = shell(v, f, 0.007)
    sh.at = {"edge": np.ones(len(sh.x))}
    helm = firm(sh, "chest")
    rim = [Vector(C) + Vector((math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e)))) * 0.177
           for a, e in (*[(x, 41) for x in np.linspace(-58, 58, 16)], *[(66, y) for y in np.linspace(30, -28, 10)], *[(x, -37) for x in np.linspace(58, -58, 16)], *[(-66, y) for y in np.linspace(-28, 30, 10)])]
    helm.join(firm(Sheet(*cord(rim, 0.0055, 8, closed=True), 1), "chest"))
    gold = ball_part(C, 0.1735 if visor != "up" else 0.1805, (-70, 70), (-40, 44), 40, 26, lean=0 if visor != "up" else 66)
    if visor != "none":
        helm.join(firm(Sheet(*gold, 2), "chest"))
    helm.join(firm(Sheet(*ball_part(C, 0.163, (-180, 180), (-58, 90), 56, 30), 3), "chest"))
    out.append(emit("astro_helmet", helm, [fabric("suit_helmet", white, "suit"), solid(METAL), R.solid("goldvisor", (1.0, 0.58, 0.16), rough=0.035, metal=1.0), glassy()], pose=None, sub=0))
    return out


def make_skydive(build_, gear=True):
    """Áo liền nhảy dù, ba lô dù, dây đai ngực và đùi. gear=False: áo liền của phi hành đoàn trong tàu (khoá kéo, túi ngực, túi đùi)."""
    leg = [(-0.12, 0.098), (0.1, 0.108), (0.5, 0.098), (1, 0.083), (1.5, 0.072), (1.80, 0.060), (1.91, 0.053)]

    def mark(s):
        return np.minimum(half(0.029 - np.abs(s.x[:, 1] + 0.075)), half(1.17 - s.x[:, 2])) * (s.arm < 0.5)
    s, mats = overall(_slack(0.024, 0.022, 0.018, 0.010), _arm(0.069, 0.059, 0.051, 0.040), leg, "suit", "shell", build_, (0.02, 0.22, 0.24), accent=(0.03, 0.03, 0.035), mark=mark, amount=1.15)
    mats += [solid(("webbing", (0.02, 0.02, 0.022), {"rough": 0.8})), solid(METAL)]
    collar(s, [(o, u * 0.7) for o, u in STAND], 0)
    if not gear:
        zipper(s, 0.80, 1.345, 2)
        for x in (-1, 1):
            s.join(patch(s, [(x * 0.045, 1.130), (x * 0.130, 1.130), (x * 0.130, 1.215), (x * 0.045, 1.215)], off=0.0040, soft=0.004))
            s.join(patch(s, [(x * 0.060, 0.560), (x * 0.150, 0.560), (x * 0.150, 0.700), (x * 0.060, 0.700)], off=0.0050, soft=0.004))
        s.arm = np.concatenate([s.arm, np.zeros(len(s.x) - len(s.arm))])
        return [emit("suit", s, mats, ease=8, cap=0.071)]
    shoulder_straps(s, 0.005, 0.042, 0.0045, 1, low=(0.125, 0.98))
    tree = s.tree()
    p, no = over(s, [(-0.095, -0.21, 1.215), (0, -0.23, 1.212), (0.095, -0.21, 1.215)], 0.0055, 20, tree)
    s.join(ride(Sheet(*strap(p, no, 0.026, 0.004), 1), s))
    s.join(ride(Sheet(*box(p[10] + no[10] * 0.004, (0.020, 0.0035, 0.015), power=5), 2), s))
    for q, sg in (("R", -1), ("L", 1)):                                            # đai đùi và dây nối xuống hông
        at, d, _r = along("leg", q, 0.17)
        ring = hoop(at, (Vector(d) + Vector((sg * 0.35, 0, 0.0))).normalized(), 0.118, 0.122, 40)
        pr = [tree.find_nearest(v) for v in ring]
        s.join(ride(Sheet(*strap([h[0] + h[1] * 0.005 for h in pr], [h[1] for h in pr], 0.040, 0.005, closed=True), 1), s))
        p, no = over(s, [(sg * 0.122, -0.205, 1.16), (sg * 0.135, -0.180, 1.02), (sg * 0.135, -0.175, 0.90), (sg * 0.125, -0.180, 0.79)], 0.006, 30, tree)
        s.join(ride(Sheet(*strap(p, no, 0.040, 0.0045), 1), s))
    pack = fuse([box((0, 0.106, 1.185), (0.150, 0.066, 0.205), power=4.5, soft=0.32), box((0, 0.143, 1.285), (0.120, 0.045, 0.090), power=4, soft=0.4)], 0.0085, 6)
    pack.x += pack.normals() * (noise(pack.x * 12) * 0.003)[:, None]
    pack.at = {"edge": np.ones(len(pack.x)), "sa": pack.x[:, 2] - 1.195, "sb": np.where(pack.x[:, 1] > 0.13, pack.x[:, 0], 1.0), "mark": half(1.12 - pack.x[:, 2])}
    s.join(firm(pack, "chest"))
    s.arm = np.concatenate([s.arm, np.zeros(len(s.x) - len(s.arm))])
    return [emit("suit", s, mats, ease=8, cap=0.071)]
REST = {n: Matrix() for n, *_ in F.BONES}
L1 = {k: ((J[b + "R"] - J[a + "R"]).length, (J[c + "R"] - J[b + "R"]).length) for k, (a, b, c, _u, _l) in CHAIN.items()}


def drop(ob, gone):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(gone)[0]], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def from_skin(name, test, off, mats, smooth=2, cuts=(), sink=None):
    """Găng tay, tất: chép vùng da rồi nới đều, giữ nguyên trọng số từng ngón."""
    ob = F.take(F.body(), lambda n: n == "skin_w")["skin_w"]
    ob.shape_key_clear()
    ob.modifiers.remove(ob.modifiers["fold"])
    x = inner.co_of(ob)
    arm = np.empty(len(x), np.float32)
    ob.data.attributes["arm"].data.foreach_get("value", arm)
    drop(ob, ~test(x, arm))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for at, no, sg in cuts:                                                        # mép thẳng
        side = lambda v: (v.co - Vector(at)).dot(Vector(no))  # noqa: B023, E731
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if min(map(side, f.verts)) < 0 < max(map(side, f.verts))])
        fs = [f for f in bm.faces if not sg or f.calc_center_median().x * sg > 0]
        bmesh.ops.bisect_plane(bm, geom=list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs, plane_co=at, plane_no=no, dist=1e-5)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (not sg or f.calc_center_median().x * sg > 0) and (f.calc_center_median() - Vector(at)).dot(Vector(no)) > 0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    s = Sheet(inner.co_of(ob), [tuple(p.vertices) for p in ob.data.polygons])
    was = s.x
    s.x = s.lap(s.x, smooth, 0.4) + s.normals() * (off if sink is None else (off - sink(was))[:, None])
    for at, no, sg in cuts:                                                        # điểm trên mép ở lại đúng mặt cắt
        no = np.array(Vector(no).normalized())
        on = (np.abs((was - np.array(at)) @ no) < 1e-4) & ((was[:, 0] * sg >= 0) | (not sg))
        s.x[on] -= ((s.x[on] - np.array(at)) @ no)[:, None] * no
    ob.data.vertices.foreach_set("co", s.x.ravel())
    ob.name = name
    ob.data.materials.clear()
    for m in mats:
        ob.data.materials.append(m)
    for k in ("edge", "sa", "sb"):
        inner.write(ob, k, np.ones(len(s.x)))
    inner.write(ob, "rest", s.x, "FLOAT_VECTOR")
    m = ob.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.0016, 1.0
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_to_index(modifier="thick", index=0)
    bpy.ops.object.modifier_apply(modifier="thick")
    return ob


def wrist_cut(q, at):
    d = (J[f"wr{q}"] - J[f"el{q}"]).normalized()
    return (J[f"wr{q}"] + d * at, -d, -1 if q == "R" else 1)


def _past_wrist(x, at):
    out = np.zeros(len(x), bool)
    for q, sg in (("R", -1), ("L", 1)):
        _t1, t2, _th, _d = limb_at(x, "arm", q, REST)
        out |= (x[:, 0] * sg > 0) & (t2 > L1["arm"][1] + at)
    return out
