"""Hội chợ có tháp nhảy của phim `belly`: tháp giàn giáo 37 foot, bể phao trẻ con nước sâu một foot, khán giả đứng vòng quanh. C01, C02, C15–C19.

Gốc = tâm bể, đất z = 0, mặt nước z = 0,305 (đúng một foot). Anh nhảy quay mặt về −y, rơi thẳng giữa bể."""
import math

import belly_body as B
import belly_water as W
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
import tug_parts as T
from mathutils import Matrix, Vector
from moves import mood
from props import col, Kit

FT = 0.3048
WATER, RIM, RAD = FT, 0.42, 1.55
TOP = 37 * FT                                                                      # mặt sàn tháp cao 37 foot
EDGE = 2.80                                                                        # mép sàn tháp (y)
FLIGHT = math.sqrt(2 * (TOP + 0.93 - WATER - 0.10) / W.G)                          # giây từ lúc rời sàn tới lúc bụng chạm nước
V0 = W.G * FLIGHT


def where(t):
    """Hông của anh nhảy sau t giây rời sàn."""
    y0 = EDGE - 0.42                                                                 # người đã đổ 26°, hông vượt mép sàn
    return Vector((0, y0 * (1 - t / FLIGHT), TOP + 0.93 - W.G / 2 * max(0.0, t) ** 2))


def lay(t):
    """Góc thân: nghiêng khỏi mép rồi nằm phẳng dần."""
    return 26 + 64 * B.st(t / 0.62)


# ================================================================ dựng cảnh
def pool(S, *, cut=None, h=None, floor=True, foam=0.0, clock=None, res=0.035):
    """Bể phao ba vòng hơi. cut = x của mặt cắt (chỉ còn phần x < cut, nước có mặt kính phẳng). h(X, Y, khung) = mặt nước."""
    skins = [col("pool_aqua", (0.03, 0.36, 0.52), rough=0.24, coat=0.5), col("pool_white", (0.70, 0.71, 0.69), rough=0.24, coat=0.5), col("pool_coral", (0.72, 0.13, 0.06), rough=0.24, coat=0.5)]
    k = Kit()
    a0 = 0.0 if cut is None else math.acos(max(-1.0, min(1.0, cut / RAD)))
    a = np.linspace(a0, math.tau - a0, 121)
    for i, m in enumerate(skins):
        k.tube([(RAD * math.cos(q), RAD * math.sin(q), 0.072 + 0.139 * i) for q in a], 0.078, m, n=20)
        for q in a[2:-2:4]:                                                        # mép hàn của vòng hơi
            k.tube([(RAD * math.cos(q) + 0.0795 * math.cos(q) * math.cos(b), RAD * math.sin(q) + 0.0795 * math.sin(q) * math.cos(b), 0.072 + 0.139 * i + 0.0795 * math.sin(b)) for b in np.linspace(-1.1, 1.1, 7)], 0.0022, m, n=4)
    k.ob("pool_rings")
    liner = Q.mat("pool_liner", lambda n: _liner(n))
    r = RAD - 0.055
    if floor:
        rows = [[(min(cut if cut is not None else 9, rr * math.cos(q)), rr * math.sin(q), 0.014) for q in np.linspace(0, math.tau, 97)] for rr in np.linspace(0, r, 14)]
        rows.append([(min(cut if cut is not None else 9, (r + 0.01) * math.cos(q)), (r + 0.01) * math.sin(q), 0.20) for q in np.linspace(0, math.tau, 97)])
        Kit().grid(rows, liner).ob("pool_floor")
        W.caustic(S, liner, 1.0, 4.2, 0.8, clock=clock)
    mat = W.surface(S, "pool_water", (0.80, 0.96, 0.98), ripple=0.32, scale=6.0, clock=clock, foam=foam)
    xs, ys = np.arange(-r, (cut if cut is not None else r) + 1e-6, res), np.arange(-r, r + 1e-6, res)
    if cut is not None:
        xs = np.append(xs[xs < cut - 0.01], cut)
    flat = h or (lambda X, Y, g: WATER + 0 * X)
    top = W.pond(S, "pool_top", xs, ys, lambda X, Y, g: flat(X, Y, g), mat, keep=lambda x, y: np.hypot(x, y) < r + 0.02, attrs={"foam": lambda X, Y: 0 * X} if foam else None)
    if cut is not None:                                                            # mặt cắt phẳng của khối nước
        yy = np.linspace(-math.sqrt(r * r - cut * cut), math.sqrt(r * r - cut * cut), 160)
        zz = np.linspace(0, 1, 10)[:, None]

        def face(g):
            hh = np.asarray(flat(np.full_like(yy, cut), yy, g), float)
            z = 0.016 + (hh - 0.016)[None] * zz
            return np.stack([np.full_like(z, cut), np.broadcast_to(yy, z.shape), z], -1).reshape(-1, 3)
        W.calm_water(W.morph(S, "pool_face", face, W.grid_faces(10, 160), W.surface(S, "pool_pane", (0.80, 0.96, 0.98), ripple=0.0, clock=clock)))
    return top


def _liner(n):
    """Lớp nhựa đáy bể: xanh nhạt in chấm tròn, nếp nhăn mềm."""
    m, nt, p = R._nodes(n)
    v = R._coords(nt)
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 5.5
    nt.links.new(v, vo.inputs["Vector"])
    nt.links.new(R._ramp(nt, vo.outputs["Distance"], [(0.24, (0.62, 0.80, 0.84)), (0.27, (0.20, 0.58, 0.70))]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = 0.30, 0.3
    R._bump(nt, p, R._noise(nt, v, 5, 4, 0.55), 0.35, 0.02)
    return m


def scaffold():
    """Tháp giàn giáo thép: bốn chân, giằng chéo, thang leo phía sau, sàn ván, lan can; băng rôn quấn quanh."""
    st, wood, red = col("scaf_steel", (0.44, 0.45, 0.46), rough=0.34, metal=0.9), Q.grain("scaf_plank", (0.26, 0.17, 0.09), (0.46, 0.32, 0.19), scale=5, axis=(1, 9, 9), rough=0.75), col("scaf_red", (0.62, 0.05, 0.03), rough=0.45)
    k, w = Kit(), 0.72
    y0, y1 = EDGE + 0.05, EDGE + 1.50
    legs = [(-w, y0), (w, y0), (w, y1), (-w, y1)]
    for x, y in legs:
        k.tube([(x, y, 0), (x, y, TOP - 0.02)], 0.030, st, n=10).lathe([(0.10, 0), (0.10, 0.02), (0.035, 0.03), (0.035, 0.12)], st, (x, y, 0), n=14)
    lv = np.linspace(0.25, TOP - 0.12, 7)
    for i, z in enumerate(lv):
        for (xa, ya), (xb, yb) in zip(legs, legs[1:] + legs[:1], strict=True):
            k.tube([(xa, ya, z), (xb, yb, z)], 0.022, st, n=8)
            if i < 6:
                up = lv[i + 1]
                k.tube([(xa, ya, z), (xb, yb, up)] if i % 2 else [(xb, yb, z), (xa, ya, up)], 0.017, red if (i + int(xa > 0)) % 3 == 0 else st, n=8)
                k.ball((xa, ya, z), 0.045, st, 10)
    for s in (-0.20, 0.20):                                                        # thang
        k.tube([(s, y1 + 0.10, 0), (s, y1 + 0.10, TOP + 0.95)], 0.018, st, n=8)
    for z in np.arange(0.3, TOP + 0.9, 0.30):
        k.tube([(-0.20, y1 + 0.10, z), (0.20, y1 + 0.10, z)], 0.012, st, n=6)
    for i in range(6):                                                             # sàn ván, chìa ra khỏi giàn
        k.box((0.265, 1.66, 0.038), (-0.665 + 0.266 * i, EDGE + 0.80, TOP - 0.019), wood, 0.005, (0, 0, 0.004 * math.sin(i * 3)))
    for y in (EDGE + 0.18, y1 - 0.1):
        k.tube([(-0.80, y, TOP - 0.065), (0.80, y, TOP - 0.065)], 0.024, st, n=8)
    for s in (-1, 1):                                                              # lan can hai bên, phía trước để trống
        for z in (0.55, 1.05):
            k.tube([(s * 0.79, EDGE + 0.45, TOP + z), (s * 0.79, y1 + 0.08, TOP + z)], 0.018, st, n=8)
        for y in (EDGE + 0.45, EDGE + 1.0, y1 + 0.08):
            k.tube([(s * 0.79, y, TOP - 0.1), (s * 0.79, y, TOP + 1.05)], 0.018, st, n=8)
    k.box((0.02, 1.35, 0.62), (0.80, EDGE + 0.80, TOP - 0.45), red, 0.004).box((0.02, 1.35, 0.62), (-0.80, EDGE + 0.80, TOP - 0.45), red, 0.004)
    k.ob("tower")
    k = Kit()                                                                      # dây chằng, cờ đuôi nheo
    flags = [col(f"flag{i}", c, rough=0.7) for i, c in enumerate(((0.66, 0.06, 0.04), (0.85, 0.62, 0.05), (0.03, 0.30, 0.55), (0.72, 0.72, 0.68)))]
    for s in (-1, 1):
        for e in (-1, 1):
            a, b = Vector((s * w, y0 if e < 0 else y1, TOP - 1.2)), Vector((s * 8.5, EDGE + 0.7 + e * 7.5, 0.0))
            pts = [a.lerp(b, u) - Vector((0, 0, 0.55 * math.sin(math.pi * u))) for u in np.linspace(0, 1, 40)]
            k.tube(pts, 0.006, st, n=5)
            for i in range(1, 39):
                p, d = pts[i], (pts[i + 1] - pts[i - 1]).normalized()
                k.add([p - d * 0.09, p + d * 0.09, p - Vector((0, 0, 0.26))], [(0, 1, 2)], flags[(i + s) % 4], False)
    k.ob("bunting")


FANS = [
    {"build": "man", "skin": "#c89070", "hair": "#2a1c12", "top": "tee:#35608a", "bottom": "jeans:#2a3a52", "shoes": "sneakers"},
    {"build": "woman", "skin": "#e0b090", "hair": "#6b4426", "top": "tee:#d9674a", "bottom": "shorts:#ddd6c4", "shoes": "sneakers"},
    {"build": "man", "skin": "#8a5a3c", "hair": "#120d0a", "top": "polo:#e4ded0", "bottom": "shorts:#3d4a3a", "shoes": "sneakers", "hat": "cap:#b8372a"},
    {"build": "woman", "skin": "#a8714c", "hair": "#1a110c", "top": "shirt_rolled:#3f8f86", "bottom": "jeans:#33435c", "shoes": "sneakers", "hairdo": "ponytail"},
    {"build": "teen", "skin": "#d8a583", "hair": "#4a3020", "top": "hoodie:#7a5a96", "bottom": "jeans:#22304a", "shoes": "sneakers"},
    {"build": "kid", "skin": "#c98f6a", "hair": "#2b1a10", "top": "tee:#e6b730", "bottom": "shorts:#2f5fa0", "shoes": "sneakers"},
]


def fans(S, *, inner=4.4, n=150, cheer=None, gap=None, lookup=9.0, kinds=6):
    """Khán giả đứng vòng quanh sau dây rào: sáu người thật cử động, rải thành cả đám. cheer = khung mọi người vung tay reo."""
    import bpy  # noqa: PLC0415
    acts = ("stand", "phone", "watch", "clap", "stand", "cheer")
    kids = []
    for i in range(kinds):
        m = moves.extras_cycle(acts[i], 0.13 + 0.16 * i)
        if cheer is not None:
            m = moves.gesture(m.but("arms") if acts[i] in ("clap", "cheer", "phone") else m, "cheer" if i % 3 else "clap", cheer + 2 * i, 200, up=9)
            m = m.plus({"+pel": lambda g, i=i: (1.0, (0, 0, 0.0))})
            hop = lambda g, i=i: 0.13 * abs(math.sin((g - cheer) / 30 * 6.3 + i)) * B.ease(g, cheer + i, cheer + 8 + i)  # noqa: E731
            m = m.ride(lambda g, hop=hop: Matrix.Translation((0, 0, hop(g))))
        high = lookup if cheer is None else 0.9
        m = m.but("look", base={"look": (0.1 * (i - 2), -4.0, high), **mood("joy" if cheer is not None else ("surprise", "curious")[i % 2], 0.9)})
        S.person(f"fan{i}", look=FANS[i], extra=True, size={"kid": 0.68, "teen": 0.93, "woman": 0.94}.get(FANS[i]["build"], 1.0), **m)
        ob = next(o for o in bpy.data.objects if o.name.startswith(f"fan{i}:") and o.type == "MESH")
        kids.append(ob)
    rnd, rows = R.rng(21), [[] for _ in kids]
    for i in range(n):
        a = i * 2.39996
        r = inner + 0.35 + 5.2 * (i / n) ** 0.8 + rnd.uniform(-0.18, 0.18)
        x, y = r * math.cos(a), r * math.sin(a)
        if (abs(x) < 1.7 and y > 2.0) or (gap and gap(x, y)):
            continue
        j = 5 if (r < inner + 1.0 and i % 3 == 0) else rnd.randrange(5) if kinds > 5 else rnd.randrange(kinds)
        rows[j].append((x, y, 0.0, math.atan2(x, -y) + math.pi + rnd.uniform(-0.2, 0.2), rnd.uniform(0.95, 1.05)))   # quay mặt vào tâm bể
    for j, r in enumerate(rows):
        P.scatter(f"fans{j}", kids[j], r or [(-inner - 0.9, -1.5 + 0.7 * j, 0.0, -math.pi / 2, 1.0)])   # không có chỗ nào thì vẫn đặt một người, kẻo người mẫu đứng lạc giữa bể
    k, st = Kit(), col("post_steel", (0.40, 0.41, 0.42), rough=0.35, metal=0.9)    # cọc và dây rào
    rope = col("rope_red", (0.50, 0.04, 0.03), rough=0.7)
    ps = [(inner * math.cos(q), inner * math.sin(q)) for q in np.linspace(0, math.tau, 25)[:-1]]
    for i, (x, y) in enumerate(ps):
        if (abs(x) < 1.5 and y > 2) or (gap and gap(x, y)):
            continue
        k.lathe([(0.15, 0), (0.15, 0.02), (0.022, 0.04), (0.022, 0.98), (0.03, 1.0), (0, 1.03)], st, (x, y, 0), n=14)
        x2, y2 = ps[(i + 1) % 24]
        if not ((abs(x2) < 1.5 and y2 > 2) or (gap and gap(x2, y2))):
            k.tube([(x, y, 0.94), ((x + x2) / 2, (y + y2) / 2, 0.80), (x2, y2, 0.94)], 0.014, rope, n=6, res=6)
    k.ob("fence_rope")


def stalls():
    """Lều hội chợ sọc, xe bán đồ ăn ở xa."""
    k = Kit()
    c = [col("tent_red", (0.60, 0.07, 0.05), rough=0.7), col("tent_cream", (0.72, 0.68, 0.58), rough=0.7), col("tent_teal", (0.04, 0.30, 0.34), rough=0.7)]
    for i, (x, y, r) in enumerate(((-13, 15, 3.0), (-6, 19, 2.6), (7.5, 18, 3.0), (14, 13, 2.6), (-17, 4, 2.6), (17, 2, 3.0), (-14, -10, 2.6), (13, -12, 3.0), (3, -19, 2.8), (-6, -18, 2.6))):
        n = 16
        for j in range(n):
            a, b, m = math.tau * j / n, math.tau * (j + 1) / n, c[1] if j % 2 else c[(i % 2) * 2]
            p = lambda q, rr, z, x=x, y=y: (x + rr * math.cos(q), y + rr * math.sin(q), z)  # noqa: E731
            k.add([p(a, r, 2.3), p(b, r, 2.3), p(b, r * 0.45, 3.0), p(a, r * 0.45, 3.0)], [(0, 1, 2, 3)], m, False).add([p(a, r * 0.45, 3.0), p(b, r * 0.45, 3.0), (x, y, 4.2)], [(0, 1, 2)], m, False)
            k.add([p(a, r, 2.3), p(b, r, 2.3), p(b, r * 1.01, 1.95), p(a, r * 1.01, 1.95)], [(0, 1, 2, 3)], m, False)
            if j % 2:
                k.tube([p(a, r * 0.97, 0), p(a, r * 0.97, 2.3)], 0.03, c[1], n=6)
        k.box((r * 1.1, 0.6, 1.0), (x, y, 0.5), c[(i + 1) % 3], 0.02)
    k.ob("stalls")


def fair(S, *, crowd=True, cheer=None, grass=True, tower=True, gap=None, n=150, inner=4.4, mown=None):
    places.meadow(S, "day", fence=False, family=False, mown=lambda x, y: (np.hypot(x, y) < RAD + 0.04) | (mown(x, y) if mown else False))
    if tower:
        scaffold()
        P.imported("portable_generator", 0.82, (-2.35, 3.05, 0), 0.7)
        P.imported("flood_lights", 1.8, (2.30, 2.75, 0), -0.7, part="standing_double_a")
        P.imported("flood_lights", 1.8, (-2.95, 2.25, 0), 0.8, part="standing_double_b")
        P.imported("metal_tool_chest", 0.69, (-1.75, 3.45, 0), 0.4)
    stalls()
    if crowd:
        fans(S, cheer=cheer, gap=gap, n=n, inner=inner)


# ================================================================ C01: sau lưng anh trên mép tháp
def c01(S):
    f = lambda w, n=1: S.f("C01", w, n)  # noqa: E731
    go = f("purpose")
    a = B.arms(moves.bases(0.0)["STAND"], 0.10, -0.05, -1.0, had=(0.05, -0.1, -1), hap=(-1, 0, 0), bend=0.97, curl=0.3)
    b = B.flat(knee=0.0, arch=3)
    b |= {k: a[k] for k in ("ftR", "ftL", "ftrR", "ftrL", "pel", "pelr")} | {"look": (0, -2.0, 0.2)}
    a |= {"look": (0, -1.6, 0.0)}
    w = lambda g: B.ease(g, f("belly") - 6, f("on") + 4)  # noqa: E731
    lean = B.path([(f(0.0) - 2, 2.0), (f("about"), 4.0), (f("on"), 6.0), (go, 9.0), (f(1.0), 27.0), (f(1.0) + 4, 31.0)])
    toe = Vector((0, -0.10, 0.0))
    root = lambda g: Matrix.Translation(Vector((0, EDGE + 0.055, TOP)) + toe) @ B.tilt(lean(g)) @ Matrix.Translation(-toe)  # noqa: E731
    m = moves.Move(a, B.merge(a, b, w, 3), root).plus(B.buffet(0.35))
    m = m.plus({"+pel": lambda g: (1.0, (0.006 * math.sin(g / 17), 0, -0.018 * math.exp(-((g - go) / 9) ** 2)))})
    S.person("ace", look=B.ACE, **m)
    if S.ghost:
        return
    fair(S, n=190)
    pool(S)
    P.soft((2.2, 7.0, TOP + 3.0), (0, EDGE, TOP + 1.0), 60, (1.0, 0.92, 0.82), 2.0)


# ================================================================ đang rơi
def flyer(S, t, face=None):
    """Anh nhảy ở giây t(khung) sau khi rời sàn."""
    a, b = B.flat(knee=0.0, arch=3), B.flat()
    root = B.hung(lambda g: where(t(g)), lambda g: lay(t(g)))
    m = moves.Move(a, B.merge(a, b, lambda g: B.st(t(g) / 0.7)), root).plus(B.buffet(0.8))
    S.person("ace", look=B.ACE, **m)
    S.track("ace", lambda g: where(t(g)))
    return m


def c02(S):
    """Rời tháp: nhìn từ dưới đất lên, thấy hết chiều cao; rồi qua lưng anh nhìn xuống bể."""
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    t = W.slow([(f(0.0), 0.10), (f("up"), 0.52), (f("one"), 0.86)])
    flyer(S, t)
    if S.ghost:
        return
    fair(S, n=190)
    pool(S)
    ruler()


CUT = 0.42
FRONT = lambda x, y: (x > 0.0) & (abs(y) < 1.6 + 0.8 * abs(x))  # noqa: E731       # quạt trước mặt cắt bể: cỏ cắt sát


def ruler(y0=-0.30):
    """Thước gỗ dựng ngay mặt cắt bể, quay ra +x: nước tới đúng vạch 12 inch, phần ngập sơn đỏ."""
    import bpy  # noqa: PLC0415
    had = set(bpy.data.objects)
    wood, ink = Q.grain("ruler_wood", (0.55, 0.38, 0.17), (0.74, 0.55, 0.30), scale=20, axis=(9, 9, 1), rough=0.45, coat=0.3), col("ruler_ink", (0.03, 0.025, 0.02), rough=0.6)
    x, y = 0.0, 0.0
    k = Kit().box((0.11, 0.008, 0.46), (x, y, 0.245), wood, 0.002).box((0.108, 0.0004, 12 * 0.0254), (x, y - 0.0040, 0.015 + 6 * 0.0254), col("ruler_red", (0.70, 0.11, 0.05), rough=0.4, coat=0.3))
    for i in range(1, 73):
        z, ln = 0.015 + i * 0.0254 / 4, 0.026 if i % 4 == 0 else 0.014 if i % 2 == 0 else 0.008
        k.box((ln, 0.0006, 0.0012), (x - 0.055 + ln / 2, y - 0.0046, z), ink)
    k.ob("ruler")
    for n in range(1, 19):
        T.digits(str(n), ink, (x + 0.002, y - 0.0050, 0.015 + n * 0.0254 - 0.0085), 0.017, f"inch{n}")
    root = Q.empty("ruler_root", (CUT + 0.014, y0, 0))
    root.rotation_euler = (0, 0, math.pi / 2)
    for ob in set(bpy.data.objects) - had - {root}:
        ob.parent = root


def c02low(S):
    """Sát mặt nước: thước chỉ một foot, anh bé tí trên trời."""
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    t = W.slow([(f("one"), 0.62), (f(1.0), 0.98)])
    flyer(S, t)
    S.track("ruler", lambda _g: Vector((CUT, -0.30, 0.25)))
    if S.ghost:
        return
    fair(S, n=110, inner=6.4, gap=lambda x, y: x > 1.2, mown=FRONT)
    pool(S, cut=CUT, res=0.02)
    ruler()
    P.soft((3.2, -1.8, 1.8), (0.4, -0.2, 0.3), 22, (1.0, 0.95, 0.88), 1.0)


def c15(S):
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    t = W.slow([(f(0.0), 0.98), (f("strange"), 1.12), (f(1.0), 1.17)])
    flyer(S, t)
    if S.ghost:
        return
    fair(S, n=190)
    pool(S)


STAGES = {"tower": c01, "leap": c02, "ruler": c02low, "hover": c15}
