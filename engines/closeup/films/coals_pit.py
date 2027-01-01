"""Hố than ban đêm của phim `coals`: người đi chân trần qua thảm than, đám đông năm 1935 cầm đèn bão đứng quanh. C01, C03, C11, C13, C14, C17, C18, C20."""
import math

import bpy
import coals_kit as K
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from moves import mood
from places_kit import grain, imported
from props import col, Kit

PX, PY = 0.62, 2.15                                                                # nửa ngang, nửa dọc của hố: dài 4,3 m = 14 foot
FOLK = [
    {"build": "man", "skin": "#c99a7c", "hair": "#2a1c12", "top": "blazer:#2f2c2a", "bottom": "trousers:#35322e", "shoes": "boots:#2a1c12", "hat": "flatcap:#4d473c"},
    {"build": "woman", "skin": "#deb092", "hair": "#4b2f1c", "top": "sweater:#6d5236", "bottom": "trousers:#3a3f4a", "shoes": "boots:#33241a", "hairdo": "bun"},
    {"build": "man", "skin": "#b98563", "hair": "#3a322b", "top": "sweater:#4b5a4e", "bottom": "trousers:#2b2a2c", "shoes": "boots:#2a1c12", "hat": "flatcap:#33302c"},
    {"build": "woman", "skin": "#8f6046", "hair": "#17100c", "top": "overshirt:#7a3f33", "bottom": "jeans:#2c3340", "shoes": "boots:#33241a", "hairdo": "long"},
    {"build": "man", "skin": "#d6a789", "hair": "#4a3f36", "top": "blazer:#4a4036", "bottom": "trousers:#3d382f", "shoes": "boots:#241810", "glasses": True, "hat": "flatcap:#5a5146"},
]


def ground(S, light=1.0):
    """Đêm ngoài đồng cỏ: trời sao, rặng cây xa, đất cháy quanh hố, cỏ, đèn bão trên cọc."""
    P.begin(S, far=500.0, exposure=0.85)
    P.dome(S, sun=(140, 5), stops=[(0.0, (0.040, 0.036, 0.055)), (0.18, (0.014, 0.018, 0.042)), (1.0, (0.004, 0.006, 0.018))], air=(0.05, 0.05, 0.08), sunny=(0.10, 0.08, 0.09), stars=0.7)
    soil = grain("burnt_soil", (0.012, 0.010, 0.008), (0.060, 0.046, 0.034), scale=9, bump=1.0, dist=0.02, rough=0.95)
    P.plane("field", -60, 60, -60, 60, P.lawn_mat("night_lawn", (0.012, 0.022, 0.007), (0.040, 0.058, 0.018)), -0.105)
    xs, ys = np.linspace(-2.1, 2.1, 90), np.linspace(-3.9, 3.9, 160)

    def z(x, y):
        d = np.maximum(np.abs(x) - PX, np.abs(y) - PY)                               # âm = trong hố
        rim = 0.045 * np.exp(-((d - 0.09) / 0.07) ** 2)
        return np.where(d < 0.0, -0.10, np.where(d < 0.03, -0.10 + 0.09 * d / 0.03, -0.012)) + rim * (1 + 0.5 * np.sin(x * 23 + y * 17)) * (d > 0) + 0.010 * np.sin(x * 11 + 1) * np.sin(y * 9) * (d > 0) - 0.10 * K.st((d - 0.75) / 0.7)
    X, Y = np.meshgrid(xs, ys)
    Kit().grid(np.stack([X, Y, z(X, Y)], 2), soil).ob("pit_soil")
    P.grass(S, "field_grass", (-6, 6, -7, 7), 55, 0.10, lambda x, y: np.maximum(np.abs(x) - PX, np.abs(y) - PY) > 0.85, ((0.012, 0.030, 0.006), (0.050, 0.085, 0.018)), 6.0, z=lambda x, y: np.full_like(x, -0.10))
    rnd = np.random.RandomState(7)
    for i in range(26):                                                            # đá viền, cục than vãi
        a = rnd.uniform(-PY - 0.2, PY + 0.2)
        s = (-1) ** i
        imported("sand_rocks_small_01" if i % 5 else "bark_debris_01", rnd.uniform(0.10, 0.22), (s * (PX + rnd.uniform(0.14, 0.34)), a, -0.02), rnd.uniform(0, 6))
    P.trees(S, "far_trees", [(-9, 13, -0.1, 1.2), (-3.5, 16, -0.1, 1.4), (4.5, 14, -0.1, 1.25), (11, 11, -0.1, 1.2), (-13, 4, -0.1, 1.2), (14, 0, -0.1, 1.3), (-11, -9, -0.1, 1.2), (10, -12, -0.1, 1.3), (0, -17, -0.1, 1.3)], "oak", "summer", 2, 0.3, 9000)
    wood = grain("post_wood", (0.055, 0.036, 0.022), (0.17, 0.115, 0.070), scale=10, axis=(6, 6, 1), bump=0.7, dist=0.004, rough=0.85)
    k = Kit()
    for i, (x, y) in enumerate(((-1.75, 1.7), (1.80, -0.2), (-1.85, -2.1), (1.70, 2.6))):
        k.tube([(x, y, -0.15), (x + 0.01, y, 1.45)], 0.032, wood, n=10)
        k.tube([(x, y, 1.40), (x - 0.22 * (1 if x > 0 else -1), y, 1.44)], 0.012, wood, n=8)
        ln = imported("Lantern_01", 0.34, (x - 0.21 * (1 if x > 0 else -1), y, 1.08), i * 1.3)
        ln.name = f"lamp{i}"
        d = R.area((x - 0.21 * (1 if x > 0 else -1), y, 1.22), (0, y, 0.8), 9 * light, (1.0, 0.66, 0.34), 0.10)
        d.visible_camera = False
        d.data.shape = "DISK"
        S.value(d.data, "energy", lambda g, i=i: 9 * light * (1 + 0.06 * math.sin(g * 0.9 + i * 2) + 0.05 * math.sin(g * 0.37 + i)))
    k.ob("lamp_posts")
    P.soft((-3.0, -4.5, 4.2), (0, 0, 0.8), 60 * light, (0.50, 0.62, 1.0), 3.0)          # trăng
    P.hills("ridge", col("ridge_dark", (0.010, 0.014, 0.020), rough=1.0), y=46, height=5.5, width=220, seed=5, base=-0.6)
    P.haze(S, 9.0, 60.0)


def folk(S, *, n=46, act=None, look=(0, 0, 0.6), gap=None, tone="awe", near=1.45):
    """Đám đông hai bên hố: năm người thật cử động, rải thành hàng, ai cũng nhìn vào hố."""
    acts, kids = ("stand", "watch", "stand", "watch", "wait"), []
    for i, who in enumerate(FOLK):
        m = moves.extras_cycle(acts[i], 0.11 + 0.17 * i)
        if act is not None:
            m = moves.gesture(m.but("arms"), "cheer" if i % 2 else "clap", act + 2 * i, 220, up=10)
        m = m.but("look", base={"look": (0.15 * (i - 2), -2.2, look[2]), **mood(tone, 0.8)})
        S.person(f"folk{i}", look=who, extra=True, size=0.94 if who["build"] == "woman" else 1.0, **m)
        kids.append(next(o for o in bpy.data.objects if o.name.startswith(f"folk{i}:") and o.type == "MESH"))
    rnd, rows = R.rng(12), [[] for _ in kids]
    for i in range(n):
        side, row = (-1) ** i, i % 6 // 2
        x, y = side * (near + 0.62 * row + rnd.uniform(-0.12, 0.12)), -3.1 + 6.6 * ((i * 0.381966) % 1.0)
        if gap and gap(x, y):
            continue
        rows[(i * 7 + row) % 5].append((x, y, -0.10, math.atan2(x - look[0], -(y * 0.55 - look[1])) + math.pi + rnd.uniform(-0.2, 0.2), rnd.uniform(0.95, 1.05)))
    for j, r in enumerate(rows):
        P.scatter(f"folks{j}", kids[j], r or [(-6.0 - j, 6.0, -0.1, 0.0, 1.0)])


def stepper(S, f0, *, speed=1.70, y0=1.05, cadence=120, to=-3.4, **kw):
    """Người đi qua than, quay mặt về −y; ở khung f0 đang ở y0. Trả về (động tác, danh sách dấu chân)."""
    return moves.walk(speed, frm=(0, y0), to=(0, to), cadence=cadence, at_f=f0, sole=K.SOLE, look=(0, -3.0, 0.25), arms="free", width=0.13, **kw)


def prints(S, m, who, a, b):
    """Dấu chân từ chính các bước của người: lúc chạm và chỗ gót thật."""
    out = []
    for f, side in m.steps(a, b):
        p = S.joint(who, f"ankle{side}", f + 4)
        if abs(p.y - 0.05) < PY + 0.1:
            out.append((f, (p.x, p.y - 0.050), 0.0, side))
    return out[:14]


# ================================================================ C01: bàn chân trần hạ xuống than đỏ
def step(S):
    f = lambda w, n=1: S.f("C01", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    m = stepper(S, a, speed=1.22, y0=1.75, cadence=112)
    S.person("bux", look=K.WALKER, keys=[(a - 30, mood("focus", 0.8), 0), (f("real"), mood("strain", 0.35), 10)], **m)
    ps = prints(S, m, "bux", a - 25, b + 5)
    S.track("foot", lambda g: S.joint("bux", "ankleR", g))
    if S.ghost:
        return
    ground(S)
    K.bed(S, (-PX, PX), (-PY, PY), prints=ps)
    K.fireglow(S, (-0.5, 0.5), (-2.0, 2.0), 75)
    folk(S, gap=lambda x, y: abs(x) < 1.0)
    for i, (g, at, _y, _s) in enumerate(ps):
        if a - 4 < g < b:
            K.sparks(S, g, (at[0], at[1], 0.01), 34, name=f"sp{i}_", seed=i + 3)
    K.drift(S, (1.1, 4.0, 1.6), 60)
    key_low()


def key_low():
    """Ánh lửa hắt từ phía ống kính để thấy rõ da chân trần."""
    P.soft((1.25, -1.5, 0.75), (0, 0.5, 0.10), 24, (1.0, 0.70, 0.44), 0.7)


def scene(S, ps, *, glow=75, gap=1.0, act=None, tone="awe", crowd=46, drift=60, spark=(), **kw):
    ground(S)
    K.bed(S, (-PX, PX), (-PY, PY), prints=ps, **kw)
    K.fireglow(S, (-0.5, 0.5), (-2.0, 2.0), glow)
    if crowd:
        folk(S, n=crowd, act=act, tone=tone, gap=lambda x, y: abs(x) < gap)
    for i, (g, at, _y, _s) in enumerate(ps):
        if spark and spark[0] < g < spark[1]:
            K.sparks(S, g, (at[0], at[1], 0.01), 34, name=f"sp{i}_", seed=i + 3)
    if drift:
        K.drift(S, (1.1, 4.0, 1.6), drift)


# ================================================================ C03: đám đông 1935, một người nhắm mắt nắm tay trước ngực
def crowd(S):
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    a, some = f(0.0), f("some")
    m = stepper(S, f("watched"), speed=1.35, y0=1.9)
    S.person("bux", look=K.WALKER, keys=[(a - 20, mood("focus", 0.8), 0)], **m)
    n = moves.stand("relaxed", seed=11, at=(-1.12, -0.55, -0.02), yaw=62, sole=0.028, arms=False)   # người tin vào ý chí: mắt nhắm, hai nắm tay ép trước ngực
    r = n["root"]
    for q, s in (("R", -1), ("L", 1)):
        n = n.but(q, **moves.hand_on(lambda _g, s=s: r(0) @ Vector((0.045 * s, -0.215, 1.30 + 0.035 * (s < 0))), q, had=(-0.62 * s, -0.30, 0.72), hap=(-0.70 * s, 0.45, -0.42), root=r, curl=1.0, down=(0.4 * s, 0.1, -0.9), out=0.35, body=n.pose))
    S.person("faith", look={**FOLK[0], "hat": None}, keys=[(a - 20, mood("awe", 0.7), 0), (some - 6, mood("focus", 0.7, shut=1.15), 10)], **n)
    w = moves.stand("curious", seed=4, at=(-1.22, 0.32, -0.02), yaw=75, sole=0.028)
    S.person("doc", look=K.DOC, keys=[(a - 20, mood("curious", 0.8), 0), (f("thirtyfive"), mood("doubt", 0.7), 10)], **w)
    S.track("face", lambda g: S.joint("faith", "head", g))
    ps = prints(S, m, "bux", a - 20, f(1.0) + 5)
    if S.ghost:
        return
    scene(S, ps, act=some - 4, tone="joy", gap=1.32, spark=(a, f(1.0)))
    P.soft((-0.35, -1.5, 1.9), (-1.12, -0.55, 1.45), 9, (1.0, 0.62, 0.34), 0.5)


# ================================================================ C11: chỗ vừa giẫm sẫm hẳn đi
def dims(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    a, land = f(0.0), f("lands")
    m = stepper(S, land, speed=1.15, y0=0.30, cadence=104)
    S.person("bux", look=K.WALKER, keys=[(a - 20, mood("focus", 0.8), 0)], **m)
    ps = prints(S, m, "bux", a - 40, f(1.0) + 5)
    S.track("print", lambda _g: Vector((*min(ps, key=lambda q: abs(q[0] - land))[1], 0.0)) if ps else Vector((0, 0, 0)))
    if S.ghost:
        return
    scene(S, ps, crowd=0, spark=(land - 9, land + 12), hold=75, soak=0.46)


# ================================================================ C13: nửa giây một bước, đồng hồ bấm giờ
def pace(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    a = f(0.0)
    m = stepper(S, a, speed=1.55, y0=1.85, cadence=120)
    S.person("bux", look=K.WALKER, keys=[(a - 20, mood("focus", 0.8), 0)], **m)
    n = moves.stand("curious", seed=6, at=(1.14, -0.95, -0.02), yaw=-78, sole=0.028, arms=False)
    r = n["root"]
    sw = lambda _g: r(0) @ Vector((0.02, -0.33, 1.24))  # noqa: E731
    n = n.but("R", **moves.hand_on(lambda g: sw(g) + Vector((0, 0, -0.047)), "R", had=(0.55, -0.55, 0.62), hap=(0.30, 0.80, 0.50), root=r, curl=0.85, down=(-0.4, 0.2, -0.9), out=0.3, body=n.pose))
    n = n.but("look", look=lambda g: (1.0, (0.1 + 0.5 * K.st((f("second") - g) / 12), -1.1, 1.0)))
    S.person("doc", look=K.DOC, keys=[(a - 20, mood("curious", 0.8), 0), (f("second"), mood("focus", 0.8), 8)], **n)
    S.track("watch", sw)
    ps = prints(S, m, "bux", a - 20, f(1.0) + 5)
    if S.ghost:
        return
    scene(S, ps, crowd=30, gap=1.4, spark=(a, f(1.0)))
    from props_sport import stopwatch  # noqa: PLC0415
    w = stopwatch(S, lambda g: max(0.0, (g - f("half")) / 30), name="sw_pit")
    root = getattr(w, "root", w)
    turn = (-Vector((0.25, 0.36, 0.22))).to_track_quat("Y", "Z").to_matrix().to_4x4()    # mặt số (−y) quay về mắt người bấm, cũng là phía ống kính
    S.move(root, lambda g: Matrix.Translation(sw(g)) @ turn)


# ================================================================ C14: nhìn từ trên, chuỗi dấu chân sẫm dài 14 foot
def above(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    a = f(0.0)
    m = stepper(S, a, speed=1.95, y0=1.75, cadence=118, to=-2.95)
    S.person("bux", look=K.WALKER, keys=[(a - 20, mood("focus", 0.8), 0), (f("touches"), mood("relief", 0.8, jaw=0.12), 12)], **m)
    ps = [(g, at, y, s) for g, at, y, s in prints(S, m, "bux", a - 14, f(1.0) + 5)]
    if S.ghost:
        return
    scene(S, ps, crowd=50, tone="joy", act=f("touches"), glow=90, spark=(a, f(1.0)), hold=130, soak=0.46)


# ================================================================ C17: đứng khựng giữa hố
def stall(S):
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    a, st_, up = f(0.0), f("walking"), f("catches")
    y0 = -0.35
    go = moves.walk(1.3, frm=(0, 1.6), to=(0, y0), cadence=112, stop=st_ - 4, sole=K.SOLE, look=(0, -3.0, 0.25), arms="free", width=0.14)
    end = go.end["at"]
    still = moves.stand("relaxed", seed=3, at=end, yaw=0, sole=K.SOLE)
    still = still.plus({"+pel": lambda g: (1.0, (0.012 * math.sin(g * 1.1), 0, 0.006 * math.sin(g * 2.3))), "+sp": lambda g: (1.0, (7 * K.st((g - up + 20) / 14), 0, 2.0 * math.sin(g * 1.7)))})
    m = moves.chain(go, (st_ - 2, still, 8)).but("look", look=lambda g: (K.st((g - st_) / 10), (0, -0.95, 0.30)))
    S.person("bux", look=K.WALKER, keys=[(a - 20, mood("focus", 0.8), 0), (st_ + 4, mood("worry", 0.8), 7), (f("heat"), mood("pain", 1.0), 8)], **m)
    n = moves.stand("relaxed", seed=8, at=(0.74, end[1] + 0.02, 0.03), yaw=-90, sole=0.028, arms=False)
    r = n["root"]
    el = lambda g: S.joint("bux", "handL", g)  # noqa: E731
    reach = lambda g: K.st((g - f("heat")) / 12)  # noqa: E731
    n = n.plus({"+sp": lambda g: (1.0, (16 * reach(g), 0, 0)), "+ch": lambda g: (1.0, (8 * reach(g), 0, 0))})
    n = n.but("R", **moves.hand_on(lambda g: Vector((0.36, end[1] - 0.16, 1.02)).lerp(el(g) + Vector((0.05, 0.03, 0.07)), reach(g)), "R", had=(0.1, -0.95, -0.2), hap=(0.55, -0.15, -0.75), root=r, curl=0.9, down=(-0.4, 0.2, -0.9), out=0.35, body=n.pose))
    S.person("pal", look=FOLK[2], keys=[(a - 20, mood("curious", 0.8), 0), (st_ + 8, mood("panic", 0.8), 6)], **n)
    S.track("feet", lambda _g: Vector((end[0], end[1] - 0.05, 0.05)))
    ps = prints(S, go, "bux", a - 20, st_ + 6)
    if S.ghost:
        return
    scene(S, ps, crowd=40, gap=1.35, tone="fear", spark=(a, f(1.0)))
    for i, s in enumerate((-1, 1)):
        K.smoke(S, f"heel{i}", (end[0] + 0.085 * s, end[1] + 0.05, 0.0), h=0.95, r=0.17, dens=2.6, on=lambda g: float(K.st((g - st_ - 6) / 26)))


# ================================================================ C18: chiếc đinh đỏ rực trong than
def nail_mesh():
    """Đinh rèn đời cũ: thân vuông vuốt nhọn, mũ dập bốn mặt."""
    hot = Q.mat("nail_hot", lambda n: R.solid(n, (1.0, 0.30, 0.045), rough=0.45, glow=9.0))
    k = Kit()
    k.grid([[(s * w, c * w, z) for s, c in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for z, w in ((0.0, 0.0006), (0.02, 0.0022), (0.075, 0.0034), (0.094, 0.0036), (0.0941, 0.0082), (0.0985, 0.0072), (0.1010, 0.0004))], hot, smooth=False, wrap=True)
    return k.ob("nail")


def nail(S):
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    a, show, grab = f(0.0), f("nail"), f("metal")
    N = Vector((0.10, -0.55, 0.0))
    drag = lambda g: K.st((g - a + 6) / 22) * 0.24 + 0.10 * K.st((g - f("brand")) / 26)  # noqa: E731
    head = lambda g: N + Vector((-0.09 + drag(g) * 1.35, -0.02, 0.030 + 0.05 * K.st((g - grab + 14) / 14)))  # noqa: E731
    grip = Vector((1.27, -0.33, 0.93))                                               # tay sau giữ cán cạnh hông phải; cào kéo về thì cán trượt ra sau lưng
    far = lambda g: grip + (head(g) - grip).normalized() * 0.03  # noqa: E731
    n = moves.stand("relaxed", seed=6, at=(1.42, -0.62, -0.02), yaw=-90, sole=0.028, arms=False)
    r = n["root"]
    for q, u in (("R", 0.0), ("L", 0.46)):
        n = n.but(q, **moves.hand_on(lambda g, u=u: grip + (head(g) - grip).normalized() * u, q, had=(0.15 if q == "R" else -0.15, -0.75, -0.55), hap=(0.55 if q == "R" else -0.55, 0.35, -0.65), root=r, curl=1.0, down=(-0.4 if q == "R" else 0.4, 0.3, -0.9), out=0.35, body=n.pose))
    n = n.plus({"+sp": lambda _g: (1.0, (14, 0, 0))}).but("look", look=lambda g: (1.0, (0.0, -1.25, 0.05)))
    S.person("doc", look=K.DOC, keys=[(a - 20, mood("focus", 0.7), 0), (show + 6, mood("surprise", 0.7), 8), (f("brand"), mood("worry", 0.8), 10)], **n)
    out = lambda g: K.st((g - grab - 12) / 40)  # noqa: E731
    nm = lambda g: Matrix.Translation(N + Vector((0.30 * out(g), -0.10 * out(g), 0.016 + 0.34 * out(g)))) @ Matrix.Rotation(0.5 + 0.5 * out(g), 4, "Z") @ Matrix.Rotation(math.radians(82 - 40 * out(g)), 4, "Y") @ Matrix.Translation((0, 0, -0.05))  # noqa: E731
    S.track("nail", lambda g: nm(g) @ Vector((0, 0, 0.05)))
    if S.ghost:
        return
    scene(S, (), crowd=30, gap=1.9, tone="curious", drift=50)
    K.sparks(S, a + 8, (N.x, N.y, 0.02), 50, name="rk", seed=9)
    K.sparks(S, grab + 12, (N.x, N.y, 0.02), 40, name="rg", seed=12)
    S.move(nail_mesh(), nm)
    iron = grain("rake_iron", (0.030, 0.026, 0.024), (0.13, 0.095, 0.075), scale=40, bump=0.4, dist=0.001, rough=0.65, metal=0.7)
    ash = grain("rake_ash", (0.17, 0.10, 0.055), (0.42, 0.29, 0.17), scale=12, axis=(8, 8, 1), bump=0.35, dist=0.001, rough=0.6)
    k = Kit().box((0.016, 0.34, 0.022), (0, 0, 0.034), iron, 0.004)
    for i in range(10):
        y = -0.155 + 0.31 * i / 9
        k.tube([(0, y, 0.034), (-0.004, y, 0.0), (-0.016, y, -0.045)], 0.0048, iron, n=8, radii=[1, 0.9, 0.35], res=3)
    k.tube([(0, 0, 0.034), (0.05, 0, 0.062), (0.10, 0, 0.10)], 0.011, iron, n=10, res=4)
    rake = k.ob("rake")
    S.move(rake, lambda g: Matrix.Translation(head(g)))
    pole = Kit().tube([(0, 0, 0), (0, 0, 1.45)], 0.0145, ash, n=14).ob("rake_pole")
    S.move(pole, lambda g: Matrix.Translation(head(g) + Vector((0.085, 0.007, 0.092))) @ (far(g) - head(g)).to_track_quat("Z", "Y").to_matrix().to_4x4())
    rnd = np.random.RandomState(5)                                                 # than bị cào dồn theo răng cào
    mat = bpy.data.materials["embers_mat"] if "embers_mat" in bpy.data.materials else next(m for m in bpy.data.materials if "embers_mat" in m.name)
    for i in range(26):
        v, fs = K.lump(200 + i % 6, 8)
        me = bpy.data.meshes.new(f"loose{i}")
        me.from_pydata([tuple(q) for q in v * rnd.uniform(0.016, 0.030)], [], fs.tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
        for key, w in (("heat", rnd.uniform(0.7, 1.2)), ("deep", 0.12)):
            me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.full(len(v), w, np.float32))
        me.materials.append(mat)
        ob = Q.put(f"loose{i}", me)
        p0, sp = Vector((N.x + rnd.uniform(-0.05, 0.06), N.y + rnd.uniform(-0.15, 0.15), 0.012 + rnd.uniform(0, 0.018))), rnd.uniform(-1.5, 1.5)
        S.move(ob, lambda g, p0=p0, sp=sp: Matrix.Translation(p0 + Vector((drag(g) * 1.35 * max(0.0, 1 - max(0.0, (p0.x - N.x + 0.05)) * 1.2), 0, 0.010 * math.sin(6 * drag(g) + sp)))) @ Matrix.Rotation(drag(g) * 7 + sp, 4, "Y") @ Matrix.Rotation(sp, 4, "Z"))
    steel = grain("tong_iron", (0.05, 0.045, 0.042), (0.17, 0.15, 0.14), scale=30, bump=0.3, dist=0.0008, rough=0.5, metal=0.9)
    for s in (-1, 1):                                                              # kẹp rèn dài, tay cầm ra ngoài khung; chỉ hiện từ khung cắt sang cận cảnh
        k = Kit().tube([(0, 0, 0), (0.05, 0, 0.012), (0.16, 0, 0.055), (0.62, 0, 0.42)], 0.0052, steel, n=10, radii=[0.9, 1, 1.05, 1.1], res=5)
        t = k.ob(f"tong{s}")
        S.move(t, lambda g, s=s: Matrix.Translation((nm(g) @ Vector((0, 0, 0.062))) + Vector((0, 0, -4.0 if g < grab else 0.0)) + Vector((0.55 * (1 - K.st((g - grab + 8) / 16)), -0.10 * (1 - K.st((g - grab + 8) / 16)), 0.42 * (1 - K.st((g - grab + 8) / 16))))) @ Matrix.Rotation(-0.55, 4, "Z") @ Matrix.Translation((0, s * (0.0085 + 0.022 * (1 - K.st((g - grab - 4) / 8))), 0)))


# ================================================================ C20: dấu chân cuối đỏ lại, khớp khung đầu
def last(S):
    f = lambda w, n=1: S.f("C20", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    m = stepper(S, b, speed=1.22, y0=1.75, cadence=112)                                         # khung cuối = khung đầu của C01: cùng chỗ, cùng dáng
    S.person("bux", look=K.WALKER, keys=[(a - 30, mood("focus", 0.8), 0)], **m)
    old = [(a - 52 + 15 * i, ((-1) ** i * 0.075, 0.75 - 0.62 * i), 0.0, "RL"[i % 2]) for i in range(5)]
    if S.ghost:
        return
    scene(S, [*prints(S, m, "bux", a, b + 4)[:6], *old], spark=(b - 30, b + 1), soak=0.40)
    key_low()


STAGES = {"step": step, "crowd": crowd, "dims": dims, "pace": pace, "above": above, "stall": stall, "nail": nail, "last": last}
