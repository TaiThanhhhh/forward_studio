"""Phòng tắm hơi nước của phim `mouse`: chuột trên mép bồn, người bước ra còn nhỏ nước (nửa ký nước trên cân), chuột ướt lê khỏi vũng. C13–C15.

Sàn z = 0, bồn men trắng dọc theo x, tâm (0, 0,55). Khung hình chỉ thấy chân và bàn tay của người tắm."""
import math

import belly_pool as BP
import belly_water as W
import bpy
import clips_pov as V
import moves
import mouse_kit as M
import numpy as np
import places_kit as P
import props as Q
from mathutils import Matrix, Vector
from moves import mood
from props import Kit, col, grain

CY, TOP, LEVEL = 0.55, 0.600, 0.535
A, B = 0.80, 0.365                                                                 # nửa dài, nửa rộng tính tới giữa mép
BATHER = {"build": "woman", "skin": "#b98260", "hair": "#24160e", "hairdo": "bun", "top": "tee:#8fa7a6", "bottom": "shorts:#24454d", "shoes": "bare"}


def _oval(a, b, n=120, p=2.7):
    t = np.linspace(0, math.tau, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    return np.stack([a * np.sign(c) * np.abs(c) ** (2 / p), b * np.sign(s) * np.abs(s) ** (2 / p)], 1)


def tub():
    """Bồn men sứ đứng riêng, mép cuộn rộng, bốn chân đồng."""
    enamel, brass = col("enamel", (0.80, 0.80, 0.77), rough=0.10, coat=1.0), col("old_brass", (0.58, 0.38, 0.13), rough=0.24, metal=1.0)
    rows = [(0.62, 0.55, 0.115), (0.80, 0.78, 0.130), (0.885, 0.88, 0.20), (0.945, 0.915, 0.36), (0.985, 0.955, 0.52), (1.000, 0.975, 0.565)]
    ring = lambda ka, kb, z: [(x, y + CY, z) for x, y in _oval(A * ka, B * kb)]  # noqa: E731
    pts = [ring(*r) for r in rows]
    for q in np.linspace(math.pi * 1.15, -math.pi * 0.12, 13):                     # mép cuộn: nửa ống dẹt rộng 5,6 cm, đỉnh gần phẳng
        d, z = 0.030 * math.cos(q), 0.022 * math.sin(q) if math.sin(q) < 0 else 0.022 * math.sin(q) ** 0.45
        pts.append([(x, y + CY, TOP - 0.022 + z) for x, y in _oval(A - d, B - d)])
    for ka, kb, z in ((0.945, 0.885, 0.52), (0.92, 0.85, 0.36), (0.85, 0.79, 0.24), (0.74, 0.66, 0.175), (0.55, 0.45, 0.155), (0.02, 0.02, 0.150)):
        pts.append(ring(ka, kb, z))
    k = Kit().grid(pts, enamel, wrap=True)
    for s in (-1, 1):
        for t in (-1, 1):
            k.tube([(s * 0.54, CY + t * 0.20, 0.15), (s * 0.60, CY + t * 0.25, 0.11), (s * 0.61, CY + t * 0.27, 0.05), (s * 0.63, CY + t * 0.29, 0.018)], 0.026, brass, n=14, res=5, radii=[1.4, 1.0, 0.7, 1.25])
    x = 0.62                                                                       # vòi đồng cổ ngỗng phía cuối bồn
    k.tube([(A + 0.09, CY, 0.0), (A + 0.09, CY, 0.72), (A + 0.06, CY, 0.83), (A - 0.05, CY, 0.86), (x, CY, 0.82), (x, CY, 0.775)], 0.013, brass, n=16, res=8)
    k.lathe([(0.030, 0), (0.030, 0.018), (0.016, 0.03)], brass, (A + 0.09, CY, 0), n=28).lathe([(0.017, 0), (0.017, 0.012)], brass, (x, CY, 0.768), n=20)
    for s in (-1, 1):
        k.tube([(A + 0.09, CY, 0.70), (A + 0.09, CY + s * 0.06, 0.70)], 0.010, brass, n=12)
        for a in range(4):
            q = a * math.pi / 2 + 0.4
            k.tube([(A + 0.09, CY + s * 0.075, 0.70), (A + 0.09 + 0.030 * math.cos(q), CY + s * 0.075, 0.70 + 0.030 * math.sin(q))], 0.0055, brass, n=8).ball((A + 0.09 + 0.030 * math.cos(q), CY + s * 0.075, 0.70 + 0.030 * math.sin(q)), 0.0085, brass, 12)
    k.ob("tub")


def towel(name, at, w, drop, color, yaw=0.0, seed=3):
    """Khăn bông vắt qua thanh: vải dày, nếp rủ mềm, sợi bông thật."""
    n, m = 90, 120
    u, v = np.linspace(-0.5, 0.5, n), np.linspace(-1, 1, m)
    U, T = np.meshgrid(u, v)
    r = 0.017
    s = np.abs(T) * drop * np.where(T < 0, 1.0, 0.80)
    th = np.minimum(s / r, math.pi / 2)
    down = np.maximum(0, s - r * math.pi / 2)
    fold = (0.013 * np.sin(U * 17 + seed) + 0.008 * np.sin(U * 31 + 2 * seed)) * M.s1(down, 0, 0.22)
    y = np.sign(T) * r * np.sin(th) + np.where(T < 0, -1, 1) * (np.maximum(fold, -0.009) + 0.004 * M.s1(down, 0, 0.1))
    co = np.stack([U * w * (1 - 0.05 * M.s1(down, 0, 0.3)), y, -r * (1 - np.cos(th)) - down], -1).reshape(-1, 3)
    cloth = Q.fabric(f"terry_{name}", color, 520)
    ob = P.put(name, P.quads(name, co, W.grid_faces(m, n), cloth), None, at, (0, 0, yaw))
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.005
    return ob


def bathroom(S, *, h=None, water=True, steam=0.055, exposure=-0.10):
    """Phòng tắm cổ: gạch men trắng xanh, sàn gạch nhỏ, cửa kính mờ đầy nắng sớm, hơi nước."""
    P.begin(S, far=60.0, exposure=exposure)
    S.sky((0.86, 0.90, 0.92), 0.55)
    fl = P.tiles("hex_floor", (0.62, 0.61, 0.57), (0.20, 0.20, 0.19), (0.052, 0.052), 0.22, 0.5)
    wl = P.tiles("wall_glaze", (0.30, 0.46, 0.43), (0.62, 0.62, 0.58), (0.15, 0.075), 0.14, 0.5, turn=(math.pi / 2, 0, 0))
    sd = P.tiles("side_glaze", (0.30, 0.46, 0.43), (0.62, 0.62, 0.58), (0.15, 0.075), 0.14, 0.5, turn=(math.pi / 2, 0, math.pi / 2))
    up, wood = P.plaster("bath_plaster", (0.62, 0.58, 0.50)), grain("bath_sill", (0.52, 0.50, 0.45), (0.64, 0.62, 0.56), scale=8, bump=0.05, dist=0.001, rough=0.45, coat=0.2)
    P.plane("floor", -2.2, 2.2, -3.2, 1.7, fl)
    k, y1 = Kit(), 1.62
    k.box((4.4, 0.10, 1.25), (0, y1 + 0.05, 0.625), wl).box((4.4, 0.05, 0.035), (0, y1 - 0.004, 1.262), col("dado", (0.10, 0.22, 0.20), rough=0.14, coat=1.0), 0.008)
    wx, ww = -0.55, 0.62                                                           # cửa sổ kính mờ
    k.box((2.2 + wx - ww, 0.10, 1.6), (-2.2 + (2.2 + wx - ww) / 2, y1 + 0.05, 2.05), up).box((2.2 - wx - ww, 0.10, 1.6), (2.2 - (2.2 - wx - ww) / 2, y1 + 0.05, 2.05), up).box((2 * ww, 0.10, 0.35), (wx, y1 + 0.05, 2.675), up)
    k.box((2 * ww + 0.10, 0.16, 0.04), (wx, y1 - 0.01, 1.30), wood, 0.008)
    for x in (wx - ww, wx, wx + ww):
        k.box((0.055, 0.07, 1.25), (x, y1 + 0.03, 1.90), wood, 0.006)
    for z in (1.32, 1.90, 2.48):
        k.box((2 * ww, 0.07, 0.05), (wx, y1 + 0.03, z), wood, 0.006)
    for s in (-1, 1):
        k.box((0.10, 4.9, 1.25), (s * 2.25, -0.75, 0.625), sd).box((0.10, 4.9, 1.6), (s * 2.25, -0.75, 2.05), up)
    k.box((4.6, 4.9, 0.05), (0, -0.75, 2.86), up).box((4.4, 0.10, 2.85), (0, -3.2, 1.42), up)
    k.box((2 * ww, 0.01, 1.2), (wx, y1 + 0.085, 1.90), col("frosted", (1.0, 0.93, 0.80), glow=3.2))
    k.ob("bath_shell")
    tub()
    if water:
        wat = W.surface(S, "bath_water", (0.42, 0.80, 0.80), ripple=0.006, scale=5.0, rate=0.2)
        xs, ys = np.linspace(-A, A, 150), np.linspace(CY - B, CY + B, 76)
        inside = lambda x, y: (np.abs(x) / (A * 0.935)) ** 2.7 + (np.abs(y - CY) / (B * 0.872)) ** 2.7 < 1.03  # noqa: E731
        if h:
            W.pond(S, "bath", xs, ys, h, wat, keep=inside)
        else:
            W.calm_water(P.field("bath", xs, ys, np.full((len(ys), len(xs)), LEVEL), wat, inside))
    rail = col("rail_brass", (0.58, 0.38, 0.13), rough=0.24, metal=1.0)
    Kit().tube([(0.45, y1 - 0.09, 1.46), (1.25, y1 - 0.09, 1.46)], 0.009, rail, n=12).tube([(0.45, y1 - 0.09, 1.46), (0.45, y1, 1.46)], 0.009, rail, n=12).tube([(1.25, y1 - 0.09, 1.46), (1.25, y1, 1.46)], 0.009, rail, n=12).ob("rail")
    towel("towel", (0.84, y1 - 0.09, 1.470), 0.52, 0.55, (0.60, 0.22, 0.12))
    P.imported("potted_plant_04", 0.42, (-1.0, y1 - 0.09, 1.32), 0.4)
    P.imported("modern_wooden_cabinet", 1.05, (1.55, y1 - 0.30, 0.0), 0.0)
    P.imported("jug_01", 0.27, (1.45, y1 - 0.30, _top("modern_wooden_cabinet", 1.05)), 0.5)
    P.soft((wx, y1 - 0.12, 1.95), (0.1, 0.0, 0.4), 62, (1.0, 0.90, 0.74), 1.1, 1.1).visible_glossy = True
    P.soft((1.3, -1.9, 2.2), (0, 0.2, 0.5), 34, (0.88, 0.94, 1.0), 1.2)
    if steam:
        V.air((4.2, 3.6, 2.6), (0, -0.1, 1.35), steam, (1.0, 0.97, 0.92), 0.35)


def _top(name, size):
    """Cao độ mặt trên của một đồ quét đã đặt."""
    import rig as R  # noqa: PLC0415
    ob = P.imported(name, size)
    lo, hi = R.bounds([ob])
    bpy.data.objects.remove(ob)
    return float(hi.z)


# ================================================================ C13: chuột trên mép bồn, nhìn xuống mặt nước
RIM = CY - B


def rim(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    at, look = Vector((0.0, RIM + 0.004, 0)), f("comes")
    crown = lambda _x, y: TOP + 0.0003 - 0.30 * max(0.0, abs(y - RIM) - 0.016) ** 1.35  # noqa: E731
    lean = M.path([(f(0.0) - 2, 0.15), (f("tiny"), 0.30), (look, 1.0), (f(1.0) + 3, 1.0)])

    def pose(g):
        k = lean(g)
        p = {"root": M.root((at.x, at.y + 0.0045 * k, TOP - 0.0008), math.pi, 1.0, pitch=0.16 * k), "paw": M.standing(at, math.pi, crown), "hd": (0.10 + 0.42 * k, 0.22 * math.sin(g * 0.05) * (1 - k), 0.10 * math.sin(g * 0.043) * k),
             "tail": lambda i: (-0.30 if i == 0 else -0.11, 0.05 * math.sin(g * 0.08 - i * 0.6)), "ear": 0.10 + 0.06 * math.sin(g * 0.21), "pel": (-0.06 * k, 0, 0)}
        return M.sniff(p, g, 0.55)
    S.track("mouse", lambda _g: Vector((0, RIM + 0.006, TOP + 0.018)))
    S.track("mirror", lambda _g: Vector((0, RIM + 0.10, LEVEL)))
    if S.ghost:
        return
    bathroom(S)
    M.beast(S, "mouse", pose)
    P.soft((0.30, 0.95, 0.95), (0, RIM, TOP), 3.4, (1.0, 0.90, 0.76), 0.35).visible_glossy = True


# ================================================================ C14: bước khỏi bồn, một pound nước
BOWL = Vector((-0.40, -0.52, 0.0))
SEAT = 0.46


def _dial(S, at, value):
    """Cân lò xo để bàn: mặt tròn có số 0–5 pound, kim đỏ, đĩa phẳng trên đỉnh."""
    body, face, ink, hot, pan = col("scale_green", (0.10, 0.23, 0.20), rough=0.28, coat=0.7), col("scale_face", (0.84, 0.83, 0.77), rough=0.45), col("scale_ink", (0.015, 0.016, 0.018)), col("scale_hand", (0.72, 0.03, 0.02), rough=0.35), col("scale_pan", (0.62, 0.63, 0.64), rough=0.18, metal=1.0)
    x, y, z = at
    k = Kit()
    prof = [(-0.105, 0.0), (0.105, 0.0), (0.098, 0.030), (0.088, 0.185), (0.060, 0.215), (-0.060, 0.215), (-0.088, 0.185), (-0.098, 0.030)]
    k.grid([[(x + a, y + s, z + b) for a, b in prof] for s in (-0.062, -0.052, 0.060, 0.068)], body, True, wrap=True)
    k.add([(x + a * 0.96, y - 0.0625, z + b * 0.985 + 0.002) for a, b in prof], [tuple(range(8))], body, False)
    k.lathe([(0.014, 0), (0.014, 0.030)], pan, (x, y, z + 0.212), n=20).lathe([(0, 0.0), (0.095, 0.0), (0.100, 0.004), (0.100, 0.007), (0.094, 0.005), (0, 0.005)], pan, (x, y, z + 0.242), n=56)
    c, r = Vector((x, y - 0.066, z + 0.112)), 0.074
    mx = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X")
    k.lathe([(0, -0.004), (r + 0.007, -0.004), (r + 0.009, 0.004), (r + 0.004, 0.009), (r, 0.004)], pan, n=64, mx=mx).lathe([(r, 0.0030), (0, 0.0030)], face, n=60, mx=mx)
    ang = lambda v: math.pi / 2 - v / 5 * math.tau  # noqa: E731
    for i in range(80):                                                            # mỗi vạch 1 ounce
        big, mid = i % 16 == 0, i % 8 == 0
        ln = 0.012 if big else 0.008 if mid else 0.0045
        k.box((ln, 0.0018 if big else 0.0008, 0.0004), (0, 0, 0), ink, mx=mx @ Matrix.Rotation(ang(i / 16), 4, "Z") @ Matrix.Translation((r - 0.003 - ln / 2, 0, 0.0034)))
    k.ob("kitchen_scale")
    for i in range(5):
        a = ang(i)
        BP.lettering(str(i), ink, (c.x + 0.050 * math.cos(a), c.y - 0.0036, c.z + 0.050 * math.sin(a)), 0.021)
    BP.lettering("POUNDS", ink, (c.x, c.y - 0.0036, c.z - 0.024), 0.0085)
    hand = Kit().add([(-0.016, -0.0022, 0), (-0.016, 0.0022, 0), (0.060, 0.0006, 0), (0.060, -0.0006, 0)], [(0, 3, 2, 1)], hot, False).lathe([(0.006, 0), (0.006, 0.0025), (0, 0.003)], pan, n=20).ob("scale_hand")
    S.move(hand, lambda g: mx @ Matrix.Translation((0, 0, 0.0060)) @ Matrix.Rotation(ang(value(g)), 4, "Z"))
    return z + 0.249


def stepout(S):
    """Hai chân ướt bước trên sàn, rồi nước vắt từ khăn nhỏ xuống chậu trên cân: đúng một pound."""
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    a, over = f(0.0), f("carry")
    m = moves.walk(0.62, frm=(0.62, -0.02), to=(-0.02, -0.16), start=a - 20, stop=f("bath") + 16, sole=0.0)
    top = SEAT + 0.249 + 0.105
    fist = M.path([(f("and") - 8, 0.0), (over, 1.0), (f(1.0) + 4, 1.0)])
    hold = Vector((BOWL.x + 0.02, BOWL.y + 0.01, top + 0.15))
    m = m.but("L", **moves.hand_on(lambda g: hold + Vector((0, 0, 0.004 * math.sin(g * 0.7))), "L", had=(-0.80, -0.35, -0.45), hap=(0.10, 0.62, -0.78), root=m["root"], curl=0.95, w=fist, out=0.3))   # tay trái: phía ống kính và cái cân
    m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ (hold + Vector((0, 0, -0.1)))))
    S.person("bather", look=BATHER, keys=[(a, mood("relief", 0.6), 0)], **m)
    S.track("feet", lambda g: (S.joint("bather", "ballR", g) + S.joint("bather", "ballL", g)) / 2)
    S.track("scale", lambda _g: BOWL + Vector((0, 0, SEAT + 0.24)))
    S.track("fist", lambda _g: hold.copy())
    if S.ghost:
        return
    bathroom(S, steam=0.045)
    for ma in bpy.data.materials:                                                  # vải thấm nước: sẫm lại, chỉ hơi bóng
        if ma.name.startswith("bather:") and ma.use_nodes and any(q in ma.name for q in ("tee", "short", "jersey", "top", "bottom")):
            for p in (q for q in ma.node_tree.nodes if q.type == "BSDF_PRINCIPLED"):
                p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.10, 0.40
    P.imported("wooden_crate_01", 0.60, (BOWL.x, BOWL.y, 0), 0.12)
    seat = _top("wooden_crate_01", 0.60)
    fill = M.path([(over, 0.42), (f("one"), 0.985), (f("pound"), 1.0), (f(1.0) + 4, 1.0)])
    pan = _dial(S, (BOWL.x, BOWL.y, seat), lambda g: fill(g) + 0.006 * math.sin(g * 1.9) * (over < g < f("pound")))
    n, m_ = 64, 80                                                                 # khăn mặt vắt trong nắm tay: hai đầu xoắn, rủ xuống, nước chảy ở mép
    u, a_ = np.linspace(0, 1, m_), np.linspace(0, math.tau, n, endpoint=False)
    U, A_ = np.meshgrid(u, a_, indexing="ij")
    wide_ = np.interp(U, (0, 0.10, 0.28, 0.42, 0.75, 1.0), (0.004, 0.030, 0.017, 0.019, 0.034, 0.030))
    R_ = wide_ * (1 + 0.24 * np.sin(5 * A_ + 7 * U) + 0.12 * np.sin(11 * A_ - 5 * U + 1))
    co = np.stack([R_ * np.cos(A_ + 2.2 * U) + 0.010 * np.sin(4 * U), 0.75 * R_ * np.sin(A_ + 2.2 * U), 0.045 - 0.135 * U + 0.006 * np.sin(3 * A_) * M.s1(U, 0.8, 1)], -1).reshape(-1, 3)
    rag = P.put("washcloth", P.quads("washcloth", co, W.grid_faces(m_, n, True), Q.fabric("terry_rag", (0.050, 0.150, 0.270), 700)))
    S.move(rag, lambda g: Matrix.Translation(S.joint("bather", "handL", g)) @ Matrix.Rotation(0.10 * math.sin(g * 0.7), 4, "Z"))
    glassy = Q.clear_glass("bowl_glass", (0.92, 0.97, 0.96))                       # tô thuỷ tinh: thấy nước bên trong
    Kit().lathe([(0, 0.0), (0.040, 0.0), (0.066, 0.018), (0.082, 0.050), (0.088, 0.082), (0.0905, 0.083), (0.0905, 0.080), (0.085, 0.050), (0.068, 0.020), (0.040, 0.004), (0, 0.004)], glassy, (BOWL.x, BOWL.y, pan), n=64).ob("bowl")
    wat, wide = W.surface(S, "bowl_water", (0.84, 0.95, 0.97), ripple=0.05, scale=26, rate=1.2), 0.081
    lv = pan + 0.046
    drops = [over + 4 + 5.5 * i for i in range(16)]

    def h(X, Y, g):
        r = np.hypot(X - BOWL.x, Y - BOWL.y)
        out = np.full_like(r, lv - 0.004 * (1 - fill(g)) * 5)
        for d in drops:
            if g > d:
                out = out + W.ring(r, (g - d) / 30, speed=0.32, size=0.0022, wave=0.022, front=0.014, fade=0.35)
        return out
    xs, ys = np.linspace(-wide, wide, 70) + BOWL.x, np.linspace(-wide, wide, 70) + BOWL.y
    W.pond(S, "bowl_top", xs, ys, h, wat, keep=lambda x, y: np.hypot(x - BOWL.x, y - BOWL.y) < 0.0815)
    t0, z0 = np.array(drops), hold.z - 0.092                                       # giọt rơi từ nắm tay xuống tô
    T = math.sqrt(2 * (z0 - lv) / 9.81) * 30

    def fall(g):
        u = np.clip((g - (t0 - T)) / T, 0, 1.0)
        z = z0 - (z0 - lv) * u * u
        on = (g > t0 - T - 5) & (g < t0)
        return np.stack([np.full(len(t0), BOWL.x + 0.004), np.full(len(t0), BOWL.y), z], 1), 0.0030 * on * M.s1(g - (t0 - T - 5), 0, 5), np.stack([0 * u, 0 * u, -1.1 * u], 1)
    W.beads(S, "bowl_drops", fall, W.drop_mat(), 3)
    drip = np.random.default_rng(6)                                                # nước nhỏ từ cẳng chân xuống sàn
    n = 60
    s0, off = drip.uniform(a - 8, f(1.0), n), drip.uniform(-1, 1, (n, 3))

    def legs(g):
        p = np.zeros((n, 3))
        r = np.zeros(n)
        for i in range(n):
            u = (g - s0[i]) / 30
            if 0 <= u < 0.24:
                j = S.joint("bather", "ankleR" if i % 2 else "ankleL", s0[i])
                p[i] = (j.x + 0.035 * off[i, 0], j.y + 0.035 * off[i, 1], max(0.002, j.z + 0.12 + 0.09 * off[i, 2] - 4.905 * u * u))
                r[i] = 0.0021 * (p[i, 2] > 0.003)
        return p, r
    W.beads(S, "leg_drops", legs, W.drop_mat("leg_water"), 3)
    P.soft((0.35, -1.15, 1.05), BOWL + Vector((0, 0, 0.6)), 7, (1.0, 0.92, 0.80), 0.5).visible_glossy = True


def _film(x, y, a, b, seed, h=0.0013, n=90, m=16):
    """Vũng nước mỏng: mép cong của sức căng bề mặt, bờ méo tự nhiên. Trả về (toạ độ, mặt)."""
    th = np.linspace(0, math.tau, n, endpoint=False)
    rr = np.append(np.linspace(0, 0.86, m - 7), 1 - 0.14 * (1 - np.linspace(0, 1, 8)[1:]) ** 2)
    k = 1 + 0.18 * np.sin(2 * th + seed) + 0.10 * np.sin(3 * th + 2.1 * seed) + 0.05 * np.sin(7 * th + 0.7 * seed)
    X, Y = np.outer(rr, a * k * np.cos(th)) + x, np.outer(rr, b * k * np.sin(th)) + y
    Z = np.outer(h * np.sqrt(np.maximum(0, 1 - np.maximum(0, (rr - 0.80) / 0.20) ** 2)), np.ones(n)) + 0.0004
    return np.stack([X, Y, Z], -1).reshape(-1, 3), W.grid_faces(m, n, True)


# ================================================================ C15: chuột ướt sũng lê khỏi vũng nước
def wet(S):
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    dist = M.path([(f(0.0) - 6, 0.0), (f("carries"), 0.050), (f("own"), 0.088), (f(1.0) + 5, 0.125)])
    line = lambda s: (0.055 - 0.90 * s, -0.40 - 0.42 * s)  # noqa: E731
    lift = lambda _x, _y: 0.0006  # noqa: E731
    walk = M.walker(line, dist, ground=lift, stride=0.036, duty=0.74)

    def pose(g):
        p = walk(g)
        sag = 0.0024 + 0.0008 * math.sin(g * 0.5)
        return {**p, "root": Matrix.Translation((0, 0, -sag)) @ p["root"], "hd": (p["hd"][0] + 0.30 + 0.05 * math.sin(g * 0.3), p["hd"][1], p["hd"][2]), "ear": 0.75, "tail": lambda i: (-0.12 if i == 0 else -0.012, 0.05 * math.sin(i * 0.9 + 1) + p["tail"](i)[1] * 0.4)}
    S.track("mouse", lambda g: pose(g)["root"] @ Vector((0, -0.004, 0.015)))
    if S.ghost:
        return
    bathroom(S, steam=0.05)
    M.beast(S, "mouse", pose, style="wet", hairs=52000)
    mat = W.surface(S, "puddle_film", (0.92, 0.97, 0.97), ripple=0.03, scale=60, rate=1.4)
    W.calm_water(P.put("puddle", P.quads("puddle", *_film(0.085, -0.375, 0.115, 0.075, 3, 0.0016), mat)))
    rnd = np.random.default_rng(8)                                                 # vệt nước nhỏ để lại phía sau
    for i in range(16):
        g = f(0.0) + (f(1.0) - f(0.0)) * i / 16
        x, y = line(dist(g) - 0.02)
        q = P.put(f"spot{i}", P.quads(f"spot{i}", *_film(x + rnd.uniform(-0.012, 0.012), y + rnd.uniform(-0.012, 0.012), rnd.uniform(0.003, 0.008), rnd.uniform(0.003, 0.007), i, 0.0008, 40), mat))
        W.calm_water(q)
        S.value(q, "hide_render", lambda t, g=g: t < g + 2)
    n = 34
    t0, off = rnd.uniform(f(0.0) - 6, f(1.0), n), rnd.uniform(-1, 1, (n, 2))
    where = [pose(t)["root"] @ Vector((0.011 * a, 0.004 + 0.022 * b, 0.0075)) for t, (a, b) in zip(t0, off, strict=True)]

    def fall(g):
        p, r = np.zeros((n, 3)), np.zeros(n)
        for i, w in enumerate(where):
            u = (g - t0[i]) / 30
            if -0.12 < u < 0.10:
                z = w.z - 4.905 * max(0.0, u) ** 2 * 0.35
                p[i], r[i] = (w.x, w.y, z), 0.0011 * M.st(u, -0.12, 0.0) * (z > 0.0008)
        return p, r
    W.beads(S, "belly_drops", fall, W.drop_mat(), 3)
    P.soft((-0.30, -0.95, 0.45), (0, -0.42, 0.02), 4.2, (1.0, 0.90, 0.78), 0.35).visible_glossy = True
    P.soft((0.45, 0.02, 0.35), (0, -0.42, 0.02), 3.0, (0.80, 0.92, 1.0), 0.30).visible_glossy = True


STAGES = {"rim": rim, "stepout": stepout, "wet": wet}
