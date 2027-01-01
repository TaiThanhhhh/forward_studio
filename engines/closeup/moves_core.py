"""D-057 — nền của thư viện chuyển động: toán, tư thế gốc, Move, nối động tác, lớp thở và đổi chân trụ, cử chỉ, cầm đồ, đứng. Đạo diễn dùng qua `import moves` (bảng lệnh ở moves.py)."""
import math
from functools import lru_cache

import act
import arms
import figure as F
import numpy as np
from bl_math import smoothstep
from mathutils import Euler, Matrix, Vector

J, HIP, SOLE, FPS, G = act.J, F.HIP, act.SOLE, 30.0, 9.81
SHOE = 0.022                                                                       # đế giày dày thêm 2,2 cm
L1, L2 = (J["kneeR"] - J["hipR"]).length, (J["ankleR"] - J["kneeR"]).length
A1, A2 = (J["elR"] - J["shR"]).length, (J["wrR"] - J["elR"]).length
LEG, ARM, ZUP = L1 + L2, A1 + A2, Vector((0, 0, 1))
STAND_Z = SOLE + 0.9935 * LEG                                                      # hông khi đứng: gối chùng rất nhẹ như người thật
ARMS = tuple(f"{c}{q}" for c in ("ha", "had", "hap", "elb", "curl", "on", "pol") for q in "RL")
LEGS = tuple(f"{c}{q}" for c in ("ft", "ftr", "toe", "mtp", "splay") for q in "RL")
TORSO = ("pel", "pelr", "sp", "ch")


# ---------------------------------------------------------------- toán nhỏ
st = lambda x: smoothstep(0.0, 1.0, x)                                             # 0 → 1 êm hai đầu (hàm sẵn của Blender)
st5 = act.ease                                                                     # 0 → 1, gia tốc bằng 0 ở hai đầu, đúng nhịp tay chân người


def lerp(a, b, u):
    return a + (b - a) * u


def hermite(a, b, ma, mb, u):
    """Đi từ a tới b, khớp cả vận tốc hai đầu (ma, mb tính theo cả quãng)."""
    u2, u3 = u * u, u * u * u
    return a * (2 * u3 - 3 * u2 + 1) + ma * (u3 - 2 * u2 + u) + b * (3 * u2 - 2 * u3) + mb * (u3 - u2)


def hill(u, c=0.5, n=4.0):
    """Gò 0 → 1 → 0, đỉnh tại c."""
    if u <= 0 or u >= 1:
        return 0.0
    return (u / c) ** (c * n) * ((1 - u) / (1 - c)) ** ((1 - c) * n)


def wob(t, seed=0.0):
    """Dao động chậm không đều −1..1: người thật không lặp y nguyên."""
    return 0.5 * math.sin(t * 1.9 + seed * 7.1) + 0.3 * math.sin(t * 3.1 + seed * 3.7 + 1) + 0.2 * math.sin(t * 0.83 + seed * 5.3)


def rot(p, y=0.0, r=0.0):
    """Cúi (+ ra trước), quay (+ sang trái), nghiêng (+ sang trái), độ."""
    return Euler((math.radians(p), math.radians(r), math.radians(y)), "XYZ").to_matrix()


def euler(m):
    """Ngược của rot()."""
    e = m.to_euler("XYZ")
    return math.degrees(e.x), math.degrees(e.z), math.degrees(e.y)


def place(at=(0, 0, 0), yaw=0.0, size=1.0):
    """Chỗ đứng: at (x, y, z mặt đất), yaw độ (0 = quay mặt về −y, + sang trái)."""
    at = (*at, 0.0)[:3]
    return Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(size, 4)


def pchip(ts, vs, t):
    """Đường qua mốc, không vọt, nghỉ ở hai đầu và ở mốc đổi chiều. vs = mảng (n, k)."""
    n = len(ts)
    if t <= ts[0] or n == 1:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = int(np.searchsorted(ts, t, side="right")) - 1

    def slope(j):
        if j <= 0 or j >= n - 1:
            return np.zeros_like(vs[0])
        h0, h1 = ts[j] - ts[j - 1], ts[j + 1] - ts[j]
        d0, d1 = (vs[j] - vs[j - 1]) / h0, (vs[j + 1] - vs[j]) / h1
        same = d0 * d1 > 1e-12
        w0, w1 = 2 * h1 + h0, h1 + 2 * h0
        return np.where(same, (w0 + w1) / np.where(same, w0 / np.where(same, d0, 1) + w1 / np.where(same, d1, 1), 1), 0.0)
    h = ts[i + 1] - ts[i]
    return hermite(vs[i], vs[i + 1], slope(i) * h, slope(i + 1) * h, (t - ts[i]) / h)


# ---------------------------------------------------------------- thân người
def trunk(s):
    """Ba khối hông, bụng, ngực của một tư thế (cùng công thức với act.Actor.solve, không tính nhịp thở)."""
    p3 = rot(*s["pelr"])
    p = Matrix.Translation(Vector(s["pel"])) @ p3.to_4x4() @ Matrix.Translation(-HIP)
    s3 = p3 @ rot(*s["sp"])
    w = Matrix.Translation(p @ J["waist"]) @ s3.to_4x4() @ Matrix.Translation(-J["waist"])
    c = Matrix.Translation(w @ J["chest"]) @ (s3 @ rot(*s["ch"])).to_4x4() @ Matrix.Translation(-J["chest"])
    return p, w, c


def arm_fk(c, q, flex=2.0, abd=9.0, elbow=15.0, inward=16.0, pro=22.0, wrist=6.0):
    """Tay theo góc khớp, tính từ ngực `c`: flex = đưa ra trước, abd = dang ngang, elbow = gập khuỷu, inward = cẳng tay hướng vào giữa, pro = sấp bàn tay, wrist = gập cổ tay (độ)."""
    x, c3 = (-1 if q == "R" else 1), c.to_3x3()
    up = c3 @ rot(0, 0, -x * abd) @ rot(-flex)
    fore = up @ rot(0, -x * inward) @ rot(-max(13.5, elbow))
    u, w = up @ -ZUP, fore @ -ZUP
    sh = c @ act.girdle(q, c3.inverted() @ u, math.sqrt(max(0.0, 2 + 2 * u.dot(w))) / 2) @ J[f"sh{q}"]
    el = sh + u * A1
    wr = el + w * A2
    out = el - (sh + wr) / 2
    return {f"ha{q}": wr, f"had{q}": fore @ rot(-wrist) @ -ZUP, f"hap{q}": fore @ rot(0, -x * pro) @ Vector((-x, 0, 0)), f"pol{q}": c3.inverted() @ out.normalized(), f"elb{q}": 15.0, f"on{q}": 0.0}


def fold(c, q, wrist, down=(0, 0, -1), out=0.35):
    """Khuỷu tay chúc theo hướng `down` (thế giới của người) và xoè ra ngoài `out`: dùng khi bàn tay bám vật."""
    x = -1 if q == "R" else 1
    return c.to_3x3().inverted() @ (Vector(down).normalized() + c.to_3x3() @ Vector((x * out, 0, 0)))


def grip(point, had, hap, q="R", reach=0.088, palm=0.030):
    """Vị trí cổ tay để vật tròn (thanh đòn, cán, dây) nằm lọt trong lòng bàn tay tại `point`."""
    return Vector(point) - Vector(had).normalized() * reach - Vector(hap).normalized() * palm


# ---------------------------------------------------------------- bàn chân lăn trên đất
BALL = {"R": Vector((-0.036, -0.125, -0.060)), "L": Vector((0.036, -0.125, -0.060))}      # khớp gốc ngón, tính từ cổ chân
HEEL, HEEL_R = Vector((0, 0.042, -0.050)), 0.028                                          # tâm và bán kính gót
SOLES = {"R": [Vector((0, 0.055, 0)), Vector((-0.010, -0.128, 0)), Vector((-0.070, -0.095, 0))], "L": [Vector((0, 0.055, 0)), Vector((0.010, -0.128, 0)), Vector((0.070, -0.095, 0))]}
TIP = {"R": Vector((-0.062, -0.178, 0)), "L": Vector((0.062, -0.178, 0))}


def tread(q, p, flat, sole=SHOE, w=None):
    """Cổ chân lệch bao nhiêu so với lúc đặt bằng khi bàn chân nghiêng `p` độ (+ = nhón gót, lăn trên khớp ngón; − = chạm gót). flat = hướng bàn chân đặt bằng."""
    m, b = flat @ rot(p), BALL[q]
    ball = flat @ b - m @ b
    th = math.radians(max(0.0, -p))
    heel = flat @ (HEEL + Vector((0, (HEEL_R + sole) * th, 0))) - m @ HEEL
    return ball.lerp(heel, (0.0 if p > 0 else 1.0) if w is None else w), m


def lowest(q, ank, m, mtp=0.0, sole=SHOE):
    """Các điểm thấp nhất của đế: gót, đệm trước, đầu ngón (đã gập)."""
    d = Vector((0, 0, -SOLE - sole))
    pts = [ank + m @ (v + d) for v in SOLES[q]]
    b = BALL[q]
    return [*pts, ank + m @ (b + rot(-mtp) @ (TIP[q] + d - b))]


def plant(q, x, y, yaw=0.0, p=0.0, sole=SHOE, z=0.0):
    """Bàn chân đặt trên sàn tại (x, y) cổ chân, xoay mũi `yaw` (+ sang trái), nhón gót `p` độ (hoặc âm = vểnh mũi). Trả về ft, ftr, mtp."""
    flat = rot(0, yaw)
    off, m = tread(q, p, flat, sole)
    return {f"ft{q}": Vector((x, y, z + SOLE + sole)) + off, f"ftr{q}": euler(m), f"mtp{q}": max(0.0, p)}


# ---------------------------------------------------------------- kết quả của mọi hàm
class Move(dict):
    """dict(base, drive, root) để ghi `S.person("hero", look=…, keys=[…], **m)`; thứ khác (đường đi của vật, khung thả tay…) là thuộc tính m.xxx."""

    def __init__(self, base, drive, root=None, **info):
        super().__init__(base=base, drive=drive, root=root or (lambda _f: Matrix()))
        self.__dict__.update(info)

    def but(self, *channels, base=None, **drive):
        """Bản sao bỏ bớt kênh (để `keys` hoặc hàm khác điều khiển): m.but("R") = thả tay phải, m.but("arms"), m.but("haL", look=fn)."""
        gone = {c for k in channels for c in (ARMS if k == "arms" else LEGS if k == "legs" else [a for a in ARMS if a[-1] == k] if k in ("R", "L") else [k])}
        out = Move({**self["base"], **(base or {})}, {k: v for k, v in self["drive"].items() if k not in gone} | drive, self["root"])
        out.__dict__.update(self.__dict__)
        return out

    def own(self, point, f=0):
        """Điểm thế giới → hệ của người, để ghi `look`: "look": m.own((1.2, 4.0, 1.3)). Quên đổi hệ thì đầu vẹo hẳn sang bên."""
        return tuple(self["root"](f).inverted() @ Vector(point))

    def plus(self, *layers):
        """Chồng thêm lớp cộng: m.plus(idle("tired", 3)). Hai lớp cùng kênh thì cộng lại."""
        out = Move(self["base"], self["drive"], self["root"])
        out.__dict__.update(self.__dict__)
        for lay in layers:
            for k, fn in lay.items():
                old = out["drive"].get(k)
                out["drive"] = {**out["drive"], k: fn if old is None else _sum(old, fn)}
        return out

    def ride(self, fn):
        """Đặt cả người lên một vật đang chuyển động (thang máy, xe, máy bay): fn(khung) → Matrix của vật."""
        root = self["root"]
        out = self.but()
        out["root"] = lambda f: fn(f) @ root(f)
        return out

    def slow(self, k, at=0):
        """Quay chậm: từ khung `at` mọi chuyển động (cả băng chạy) chỉ đi k phần tốc độ thật. Cận mặt người chạy: k ~0.4 thì hết rung, mặt nét."""
        t = lambda f: at + (f - at) * k  # noqa: E731
        out, root = self.but(), self["root"]
        out["drive"] = {n: (lambda f, fn=fn: fn(t(f))) for n, fn in self["drive"].items()}
        out["root"] = lambda f: root(t(f))
        for n in ("belt", "dist"):
            fn = getattr(self, n, None)
            if callable(fn):
                setattr(out, n, lambda f, fn=fn: fn(t(f)))
        if callable(getattr(self, "steps", None)):
            out.steps = lambda a, b: [(at + (f - at) / k, q) for f, q in self.steps(t(a), t(b))]
        return out

    def pose(self, f):
        """Tư thế đầy đủ ở khung f (không tính keys của đạo diễn)."""
        s = dict(self["base"])
        for k, fn in self["drive"].items():
            if k[0] == "+":
                continue
            w, x = fn(f)
            v, old = act.flat(x), act.flat(s[k]) if k in s else None
            s[k] = v if old is None or w >= 1 else [a * (1 - w) + b * w for a, b in zip(old, v, strict=True)]
        for k, fn in self["drive"].items():
            if k[0] == "+" and k[1:] in s:
                w, x = fn(f)
                s[k[1:]] = [a + w * b for a, b in zip(act.flat(s[k[1:]]), act.flat(x), strict=True)]
        return s

    def world(self, joint, f):
        """Vị trí thế giới của cổ tay/cổ chân: joint = "haR", "ftL", "pel"."""
        return self["root"](f) @ Vector(self.pose(f)[joint])


def _sum(a, b):
    def fn(f):
        (wa, xa), (wb, xb) = a(f), b(f)
        return 1.0, [wa * p + wb * q for p, q in zip(act.flat(xa), act.flat(xb), strict=True)]
    return fn


def drives(state, names):
    """state(f) → dict mọi kênh; đổi thành bảng drive."""
    return {k: (lambda f, k=k: (1.0, state(f)[k])) for k in names}


def full(base, state, names=None):
    names = names or [k for k in state(0) if k in base or k[:-1] in ("pol", "mtp")]
    return drives(state, names)


def through(rows, lag=None):
    """Tư thế theo mốc: rows = [(khung, {kênh: giá trị})]; mỗi kênh đi êm qua các mốc của riêng nó, không vọt. lag = {kênh: trễ mấy khung} cho tay, bàn tay theo sau thân."""
    lag, tr = lag or {}, {}
    for f, pose in rows:
        for k, v in pose.items():
            tr.setdefault(k, []).append((f, act.flat(v)))
    tr = {k: (np.array([r[0] for r in v], float), np.array([r[1] for r in v], float)) for k, v in tr.items()}
    return lambda f: {k: pchip(ts, vs, f - lag.get(k, lag.get(k[:-1], 0))) for k, (ts, vs) in tr.items()}


# ---------------------------------------------------------------- nét mặt
moods = {                                                                          # đầu ICT (D-064): cười thật có mắt cười, đau thật có mũi nhăn, sợ thật có mắt mở to
    "calm": {},
    "curious": {"brow": 0.45, "skew": 0.45, "wide": 0.25, "smirk": 0.15, "jaw": 0.05},
    "strain": {"knit": 0.95, "squint": 0.75, "grin": 0.70, "lift": 0.45, "tilt": 0.15, "stretch": 0.25},
    "surprise": {"brow": 0.95, "wide": 0.85, "jaw": 0.60, "funnel": 0.15},
    "relief": {"tilt": 0.30, "smile": 0.55, "shut": 0.35, "jaw": 0.10, "brow": 0.10, "funnel": 0.12},
    "joy": {"smile": 0.90, "squint": 0.40, "grin": 0.25, "brow": 0.15, "jaw": 0.12},
    "doubt": {"skew": 0.95, "sad": 0.30, "squint": 0.20, "press": 0.35, "jawx": 0.15},
    "pain": {"knit": 1.0, "tilt": 0.40, "squint": 0.90, "grin": 0.75, "lift": 0.75, "stretch": 0.40, "shut": 0.25},
    "focus": {"knit": 0.50, "squint": 0.35, "press": 0.40},
    "tired": {"tilt": 0.50, "shut": 0.40, "jaw": 0.18, "sad": 0.25},
    "fear": {"tilt": 0.90, "brow": 0.60, "wide": 1.0, "stretch": 0.65, "jaw": 0.30, "grin": 0.20},
    "sad": {"tilt": 0.95, "sad": 0.75, "chin": 0.45, "shut": 0.18},
    "laugh": {"smile": 1.0, "squint": 0.80, "grin": 0.45, "jaw": 0.50, "shut": 0.30, "brow": 0.20},
    "smirk": {"smirk": 0.90, "skew": 0.35, "squint": 0.15},
    "disgust": {"lift": 1.0, "sneer": 0.55, "knit": 0.55, "squint": 0.40, "sad": 0.35},
    "awe": {"brow": 0.70, "wide": 0.55, "jaw": 0.32, "smile": 0.15},
    "panic": {"tilt": 0.70, "brow": 0.80, "wide": 1.1, "jaw": 0.75, "stretch": 0.80, "grin": 0.35},
    "wince": {"knit": 0.75, "shut": 0.85, "squint": 0.70, "stretch": 0.60, "lift": 0.35, "grin": 0.30, "skew": 0.15},
    "worry": {"tilt": 0.80, "press": 0.45, "sad": 0.25, "wide": 0.15},
    "sleepy": {"shut": 0.62, "jaw": 0.10, "brow": 0.15},
    "think": {"skew": 0.40, "knit": 0.25, "pucker": 0.30, "jawx": 0.30, "squint": 0.15},
    "effort": {"knit": 0.70, "puff": 0.55, "press": 0.55, "squint": 0.55},
    "blow": {"puff": 0.35, "pucker": 0.85, "funnel": 0.25, "brow": 0.20},
    "proud": {"smile": 0.45, "press": 0.25, "chin": 0.20, "brow": 0.15, "shut": 0.10},
    "angry": {"knit": 1.0, "squint": 0.45, "press": 0.60, "lift": 0.35, "chin": 0.25},
}


def mood(name, k=1.0, **more):
    """Nét mặt đầy đủ (thứ không ghi về 0): mood("strain", 0.7) dùng thẳng trong keys."""
    return {**dict.fromkeys(act.FACE, 0.0), **{a: b * k for a, b in moods[name].items()}, **more}


# ---------------------------------------------------------------- tư thế gốc
def _hang(pose, **arms):
    """Thêm hai tay buông theo góc khớp (arms: tham số của arm_fk cho cả hai, hoặc R={…}, L={…})."""
    c, own = trunk(pose)[2], {q: arms.pop(q, {}) for q in "RL"}
    return {**pose, **arm_fk(c, "R", **{**arms, **own["R"]}), **arm_fk(c, "L", **{**arms, **own["L"]})}


def _pose(pel, pelr=(0, 0, 0), sp=(0, 0, 0), ch=(0, 0, 0), *, feet=None, look=(0, -4, 1.5), sole=SHOE, splay=(4, 4), curl=0.35, arms=None, **more):
    """Tư thế đầy đủ. pel = (x, y, cao hông tính từ SÀN khi đi chân trần); feet = {"R": (x, y, mũi chân, nhón), "L": …}."""
    s = {"pel": (pel[0], pel[1], pel[2] + sole), "pelr": pelr, "sp": sp, "ch": ch, "look": look, "headr": (0, 0, 0), "splayR": splay[0], "splayL": splay[1], "toeR": 0.0, "toeL": 0.0, "curlR": curl, "curlL": curl,
         "atR": (-1, 0, 0.66, 0.098, -0.012), "atL": (1, 0, 0.66, 0.098, 0.012)}
    for q in "RL":
        s |= plant(q, *(feet or {"R": (-0.095, 0.0, 8, 0), "L": (0.095, 0.0, -8, 0)})[q], sole=sole)
    s = _hang(s, **(arms or {}))
    return {**s, **more}


def bases(sole=SHOE):
    """Mọi tư thế gốc cho độ dày đế `sole` (0 = chân trần)."""
    p = lambda *a, **k: _pose(*a, sole=sole, **k)
    z = STAND_Z
    out = {
        "STAND": p((0, -0.02, z)),
        "STAND_RELAXED": p((-0.030, -0.018, z - 0.004), (0, -4, 3.2), (1.5, 2, -3.6), (3, 1, -1.0), feet={"R": (-0.085, 0.01, 6, 0), "L": (0.125, -0.055, -20, 0)}, splay=(3, 12),
                           arms={"R": {"flex": 0, "elbow": 14}, "L": {"flex": 5, "elbow": 22}}),
        "SQUAT": p((0, 0.215, 0.50), (24, 0, 0), (9, 0, 0), (3, 0, 0), feet={"R": (-0.16, 0, -9, 0), "L": (0.16, 0, 9, 0)}, splay=(24, 24), look=(0, -3.0, 1.0), arms={"flex": 84, "abd": 4, "elbow": 14, "inward": 10, "pro": 60}),
        "LUNGE": p((0, 0.02, 0.505), (4, 0, 0), (2, 0, 0), (1, 0, 0), feet={"R": (-0.09, -0.40, 8, 0), "L": (0.09, 0.58, -2, 52)}, splay=(3, 2), arms={"R": {"flex": -18, "elbow": 40}, "L": {"flex": 26, "elbow": 60}}),
        "CROUCH": p((0, 0.115, 0.585), (30, 0, 0), (13, 0, 0), (8, 0, 0), feet={"R": (-0.12, 0, 2, 0), "L": (0.12, 0, -2, 0)}, splay=(8, 8), look=(0, -3, 0.9), arms={"flex": -38, "abd": 12, "elbow": 22}),
        "KNEEL": p((0, 0.0, 0.515), (2, 0, 0), (2, 0, 0), (1, 0, 0), feet={"R": (-0.10, -0.42, 8, 0), "L": (0.10, 0.375, 0, 62)}, splay=(5, 3),
                   arms={"R": {"flex": 38, "elbow": 52, "inward": 5}, "L": {"flex": 6, "elbow": 25}}),
        "SKATE_WIDE": p((0.012, -0.006, z - 0.012), (0, 0, 0), (1, 0, 0), (0, 0, 0), feet={"R": (-0.24, -0.16, 30, 0), "L": (0.02, 0.0, -6, 0)}, splay=(28, 2),
                        arms={"abd": 82, "flex": 14, "elbow": 14, "inward": -40, "pro": 80}),
        "SKATE_TIGHT": p((0.012, -0.006, z - 0.010), (0, 0, 0), (1, 0, 0), (0, 0, 0), feet={"R": (-0.030, -0.075, 12, 0), "L": (0.022, 0.0, -6, 0)}, splay=(6, 2),
                         arms={"abd": 8, "flex": 34, "elbow": 128, "inward": 42, "pro": 60, "wrist": 0}),
        "SEATED_BIKE": p((0, 0.13, 0.94), (32, 0, 0), (12, 0, 0), (6, 0, 0), look=(0, -6, 1.2)),
    }
    s = out["SKATE_WIDE"]                                                          # chân tự do nhấc khỏi băng, mũi chân duỗi
    s |= {"ftR": (-0.16, -0.36, 0.235 + sole), "ftrR": euler(rot(38, 22, 0)), "mtpR": 0.0}
    s = out["SKATE_TIGHT"]
    s |= {"ftR": (-0.045, -0.115, 0.235 + sole), "ftrR": euler(rot(46, 18, 0)), "mtpR": 0.0}
    lean = _pose((0.0, 0.36, 0.60), (-24, 8, 0), (-5, 4, 0), (4, 4, 0), feet={"R": (-0.13, 0.06, 26, 0), "L": (0.10, -0.32, -4, 0)}, splay=(12, 5), sole=sole, look=(0, -5, 1.0), curl=0.95)
    out["LEAN"] = {**lean, **rope_hands(lean, 0.86 + sole)}
    out["TUCK"] = {**p((0, 0.0, 0.80), (24, 0, 0), (26, 0, 0), (22, 0, 0), look=(0, -1.6, 0.6), splay=(8, 8)), "ftR": (-0.09, -0.17, 0.62), "ftrR": (30, 8, 0), "ftL": (0.09, -0.17, 0.62), "ftrL": (30, -8, 0)}
    c = trunk(out["TUCK"])[2]
    for q, x in (("R", -1), ("L", 1)):                                             # hai tay ôm cẳng chân
        out["TUCK"] |= {f"ha{q}": (x * 0.10, -0.42, 0.86), f"had{q}": (-x * 0.75, -0.35, -0.55), f"hap{q}": (-x * 0.15, 0.9, -0.2), f"pol{q}": fold(c, q, None), f"curl{q}": 0.5}
    out["ELEVATOR_FLOAT"] = _hang({**p((0, 0.0, z + 0.02), (7, 0, 0), (5, 0, 0), (4, 0, 0), look=(0, -3, 1.3), splay=(14, 10)), "ftR": (-0.15, -0.02, 0.215 + sole), "ftrR": (32, 0, 0), "ftL": (0.13, 0.10, 0.255 + sole), "ftrL": (40, 0, 0),
                                   "toeR": 0.2, "toeL": 0.2, "curlR": 0.22, "curlL": 0.22}, R={"flex": 42, "abd": 34, "elbow": 42, "inward": 14, "pro": 60}, L={"flex": 28, "abd": 42, "elbow": 48, "inward": 10, "pro": 60})
    out["LIE"] = turned(_hang({**p((0, 0.0, z), (0, 0, 0), (0, 0, 0), (0, 0, 0), look=(0, -3, 1.7), feet={"R": (-0.115, 0, 8, 0), "L": (0.115, 0, -8, 0)}), "ftrR": (24, -4, 0), "ftrL": (24, 4, 0)}, abd=16, flex=-4, elbow=14, pro=40),
                        pitch=-90, pivot=(0, 0.0, z + sole), to=(0, 0, 0.115))
    out["FREEFALL_BELLY"] = turned(_belly(sole), pitch=84, pivot=(0, -0.05, 1.0), to=(0, 0, 1.0))
    out["FREEFALL_HEADDOWN"] = turned(_dive(sole), pitch=176, pivot=(0, -0.05, 1.0), to=(0, 0, 1.0))
    out["SHOTPUT_LOAD"] = _pose((-0.02, -0.02, 0.60), (38, 0, 0), (15, -6, 0), (10, -8, 0), feet={"R": (-0.02, -0.02, 6, 0), "L": (0.10, 0.52, -4, 40)}, splay=(8, 4), sole=sole, look=(0.2, -2.2, 0.2), curl=0.45,
                                arms={"L": {"flex": 52, "abd": 6, "elbow": 14, "inward": 0}})
    out["SHOTPUT_LOAD"] |= _shot_hand(out["SHOTPUT_LOAD"])[0]
    return out


def turned(pose, pitch=0.0, yaw=0.0, roll=0.0, pivot=(0, 0, 0), to=None):
    """Xoay cả tư thế quanh `pivot` rồi đặt pivot vào `to` (nằm, sấp, lộn đầu). Tay chân, hướng nhìn đi theo."""
    m = rot(pitch, yaw, roll)
    put = Matrix.Translation(Vector(to if to is not None else pivot)) @ m.to_4x4() @ Matrix.Translation(-Vector(pivot))
    out = dict(pose)
    for k in ("pel", "look", "ftR", "ftL", "haR", "haL"):
        out[k] = put @ Vector(pose[k])
    for k in ("hadR", "hadL", "hapR", "hapL"):
        out[k] = m @ Vector(pose[k])
    for k in ("pelr", "ftrR", "ftrL"):
        out[k] = euler(m @ rot(*pose[k]))
    return out


def _belly(sole=SHOE):
    """Nằm sấp trong gió, viết ở hệ đứng thẳng: ưỡn hông, tay chân bị gió đẩy ra sau lưng, gối gập."""
    s = _pose((0, -0.02, STAND_Z), (-8, 0, 0), (-9, 0, 0), (-10, 0, 0), sole=sole, look=(0, -1.2, 4.0), splay=(22, 22), curl=0.12)
    s |= {"ftR": (-0.27, 0.40, 0.52), "ftrR": (78, 14, 0), "ftL": (0.27, 0.40, 0.52), "ftrL": (78, -14, 0)}
    return _hang(s, abd=88, flex=-14, elbow=84, inward=178, pro=-70, wrist=-6)


def _dive(sole=SHOE):
    """Cắm đầu, viết ở hệ đứng thẳng: người duỗi thẳng, tay ép sát hông, chân hơi mở để giữ hướng."""
    s = _pose((0, -0.02, STAND_Z), (-2, 0, 0), (-1, 0, 0), (0, 0, 0), sole=sole, look=(0, -3.0, 3.2), splay=(6, 6), curl=0.2)
    s |= {"ftR": (-0.16, 0.10, 0.10), "ftrR": (42, 6, 0), "ftL": (0.16, 0.10, 0.10), "ftrL": (42, -6, 0)}
    return _hang(s, abd=20, flex=-20, elbow=10, pro=60)


def rope_hands(s, z, x=0.0, y=None, gap=0.34):
    """Hai tay nắm một sợi dây chạy dọc trục y ở độ cao z, tay trái phía trước."""
    c, out = trunk(s)[2], {}
    chest = c @ Vector((0, -0.12, 1.2))
    y = chest.y - 0.36 if y is None else y
    for q, dy, dx in (("L", 0.0, 0.0), ("R", gap, 0.0)):
        had, hap = Vector((-0.92 if q == "L" else 0.92, -0.30, -0.15)), Vector((-0.2 if q == "L" else 0.2, 0.45, -0.85 if q == "R" else 0.6))
        hap = (hap - had * hap.dot(had) / had.length_squared).normalized()
        w = grip((x + dx, y + dy, z), had, hap, q)
        out |= {f"ha{q}": w, f"had{q}": had, f"hap{q}": hap, f"pol{q}": fold(c, q, w, (0, 0.5, -1), 0.5), f"curl{q}": 0.95, f"on{q}": 0.0}
    return out


# ---------------------------------------------------------------- động tác
SHOT = Vector((-0.118, -0.115, 1.405))                                             # quả tạ tì dưới hàm bên phải, toạ độ của ngực


def _shot_hand(s):
    """Tay phải giữ quả tạ áp cổ, khuỷu nhấc ngang."""
    c = trunk(s)[2]
    c3, at = c.to_3x3(), c @ SHOT
    had, hap = c3 @ Vector((0.30, -0.35, 0.89)), c3 @ Vector((0.80, -0.35, -0.42))
    return {"haR": at - had.normalized() * 0.075 - hap.normalized() * 0.062, "hadR": had, "hapR": hap, "polR": Vector((-1.0, 0.25, -0.35)), "curlR": 0.32, "onR": 0.0}, at


def _act(base, state, at=(0, 0, 0), yaw=0.0, size=1.0, names=None, root=None, **info):
    """Đóng gói một động tác: state(khung) → dict kênh. root(khung) = đoạn dời thêm trong hệ của người."""
    put, fast = place(at, yaw, size), lru_cache(None)(state)
    names = names or [k for k in fast(0.0)]
    m = Move({**base, **{k: v for k, v in fast(0.0).items() if k in base}}, drives(fast, names), (lambda f: put @ root(f)) if root else (lambda _f: put), state=fast, put=put, **info)
    return m


def wrist_turn(d0, p0, d1, p1, u):
    """Bàn tay xoay từ (hướng, lòng bàn tay) này sang kia theo đường ngắn nhất, không lật."""
    if u <= 0 or u >= 1:
        return (Vector(d1), Vector(p1)) if u else (Vector(d0), Vector(p0))
    a, b = (F._frame(Vector(d).normalized(), Vector(p)).to_quaternion() for d, p in ((d0, p0), (d1, p1)))
    m = a.slerp(b, u).to_matrix()
    k = F._frame(-ZUP, F.FRONT).transposed()
    return m @ k @ -ZUP, m @ k @ F.FRONT


def tether(s, k=0.990):
    """Chân đang ở trên không: bàn chân không bao giờ xa hông hơn chiều dài chân."""
    p = trunk(s)[0]
    for q in "RL":
        h, a = p @ J[f"hip{q}"], Vector(s[f"ft{q}"])
        if (a - h).length > k * LEG:
            s[f"ft{q}"] = h + (a - h).normalized() * k * LEG
    return s


def settle(t, hz=1.7, damp=0.28):
    """Dư âm sau khi dừng: lắc rồi tắt (t giây sau khi dừng)."""
    return math.exp(-t / damp) * math.sin(math.tau * hz * t) if t > 0 else 0.0


def ballistic(p0, v0, g=G, f0=0.0, floor=None):
    """Quỹ đạo tự do: hàm(khung) → Vector; trước f0 đứng ở p0; floor = độ cao dừng lại."""
    p0, v0 = Vector(p0), Vector(v0)
    end = None
    if floor is not None and g > 0:
        end = (v0.z + math.sqrt(max(0.0, v0.z ** 2 + 2 * g * (p0.z - floor)))) / g

    def fn(f):
        t = max(0.0, (f - f0) / FPS)
        t = min(t, end) if end is not None else t
        return p0 + v0 * t + Vector((0, 0, -g * t * t / 2))
    fn.end = f0 + end * FPS if end is not None else None
    return fn


def fall(p0, f0, g=G, terminal=None, floor=None):
    """Rơi từ yên: terminal = tốc độ giới hạn (m/s) do sức cản không khí (lông chim ~1, búa ~70); None = chân không."""
    p0 = Vector(p0)

    def fn(f):
        t = max(0.0, (f - f0) / FPS)
        d = g * t * t / 2 if not terminal else terminal ** 2 / g * math.log(math.cosh(min(300.0, g * t / terminal)))
        return p0 - Vector((0, 0, d if floor is None else min(d, p0.z - floor)))
    return fn


def hand_on(point, side="R", *, had=(0, -1, 0), hap=(0, 0, -1), root=None, w=None, curl=0.9, down=(0, 0, -1), out=0.4, body=None, hold=True):
    """Buộc một bàn tay vào điểm đang chuyển động. point = hàm(khung) → điểm THẾ GIỚI (tâm vật trong lòng bàn tay; hold=False: đúng cổ tay).
    root = m["root"] của người. had (hướng bàn tay), hap (hướng lòng bàn tay) tính trong hệ của người, hằng số hoặc hàm(khung). w = hàm(khung) → 0..1. body = m.pose để khuỷu tay chúc đúng `down`."""
    fd, fp = (v if callable(v) else (lambda _f, v=v: v) for v in (had, hap))
    wt = w or (lambda _f: 1.0)

    def wrist(f):
        p = Vector(point(f))
        p = root(f).inverted() @ p if root else p
        return grip(p, fd(f), fp(f), side) if hold else p
    out_ = {f"ha{side}": lambda f: (wt(f), wrist(f)), f"had{side}": lambda f: (wt(f), Vector(fd(f)).normalized()), f"hap{side}": lambda f: (wt(f), Vector(fp(f)).normalized()),
            f"curl{side}": lambda f: (wt(f), curl(f) if callable(curl) else curl), f"on{side}": lambda f: (wt(f), 0.0)}
    if body:
        out_[f"pol{side}"] = lambda f: (wt(f), fold(trunk(body(f))[2], side, None, down, out))
    return out_


def blend(a, b, f0, f1):
    """Chuyển từ động tác a sang b trong khoảng f0..f1 (chân có thể trượt nếu hai bên đặt chân khác chỗ: khi đó nên cho b bắt đầu tại a.end)."""
    def w(f):
        return st5((f - f0) / max(1e-6, f1 - f0))

    pa, pb = lru_cache(None)(a.pose), lru_cache(None)(b.pose)

    def chan(k):
        def fn(f):
            u = w(f)
            x, y = (pa(f).get(k) if u < 1 else None), (pb(f).get(k) if u > 0 else None)
            if x is None or y is None:
                return (1.0, x if y is None else y)
            return 1.0, [p + (q - p) * u for p, q in zip(act.flat(x), act.flat(y), strict=True)]
        return fn

    def root(f):
        u = w(f)
        if u <= 0 or u >= 1:
            return (b if u else a)["root"](f)
        (la, qa, sa), (lb, qb, sb) = a["root"](f).decompose(), b["root"](f).decompose()
        return Matrix.LocRotScale(la.lerp(lb, u), qa.slerp(qb, u), sa.lerp(sb, u))
    def hand(k):
        def fn(f):
            x, y, q = pa(f), pb(f), k[-1]
            return 1.0, wrist_turn(x[f"had{q}"], x[f"hap{q}"], y[f"had{q}"], y[f"hap{q}"], w(f))[k[:3] == "hap"]
        return fn
    names = {k for m in (a, b) for k in m["drive"] if k[0] != "+"} | {k for k in b["base"] if k in a["base"] and act.flat(a["base"][k]) != act.flat(b["base"][k])}
    names = {k for k in names if k[:-1] != "pol" or (k in a["drive"] and k in b["drive"])}
    drv = {k: hand(k) if k[:3] in ("had", "hap") else chan(k) for k in names}
    for m, on in ((a, lambda f: 1 - w(f)), (b, w)):
        for k, fn in m["drive"].items():
            if k[0] == "+" and k not in drv:
                drv[k] = (lambda f, fn=fn, on=on: (fn(f)[0] * on(f), fn(f)[1]))
    return Move(a["base"], drv, root)


def chain(*rows):
    """Nối nhiều động tác: chain(walk_move, (120, jump_move), (200, stand_move, 14)) = từ khung 120 chuyển sang jump_move trong 8 khung (mặc định)…"""
    out = rows[0]
    for f, m, *n in rows[1:]:
        out = blend(out, m, f, f + (n[0] if n else 8))
    return out


# ---------------------------------------------------------------- bàn chân bước lẻ (xoay người, lấy đà, loạng choạng)
def feet(rows, start, sole=SHOE):
    """Bàn chân đứng yên trừ lúc bước. start = {"R": (x, y, mũi), "L": …}; rows = [(khung nhấc, khung đặt, "R"|"L", x, y, mũi[, độ cao nhấc[, nhón lúc đặt]])]. Trả về hàm(khung) → ft, ftr, mtp."""
    per = {q: sorted(r for r in rows if r[2] == q) for q in "RL"}

    def fn(f):
        out = {}
        for q in "RL":
            x, y, a = start[q]
            pose = plant(q, x, y, a, 0.0, sole)
            for f0, f1, _q, x1, y1, a1, *more in per[q]:
                high, tip = (more[0] if more else 0.07), (more[1] if len(more) > 1 else -8.0)
                if f < f0 - 5:
                    break
                n = min(5.0, f1 - f0)
                if f < f0:                                                         # nhón gót trước khi nhấc
                    pose = plant(q, x, y, a, 34 * ((f - f0 + 5) / 5) ** 1.7 * min(1.0, high / 0.05), sole)
                elif f < f1:
                    u = (f - f0) / (f1 - f0)
                    p0 = 34 * min(1.0, high / 0.05)
                    p = lerp(p0 * (1 - st(u / 0.6)), tip, st((u - 0.45) / 0.55))
                    s, flat = st5(u), rot(0, lerp(a, a1, st5(u)))
                    off, m = tread(q, p, flat, sole, st(u))
                    a_, bent = Vector((lerp(x, x1, s), lerp(y, y1, s), SOLE + sole + high * hill(u, 0.45, 2.4))) + off, p0 * (1 - st(u / 0.3))
                    a_.z += max(0.0, 0.006 * hill(u, 0.5, 2) - min(v.z for v in lowest(q, a_, m, bent, sole)))   # mũi chân không quẹt sàn
                    pose = {f"ft{q}": a_, f"ftr{q}": euler(m), f"mtp{q}": bent}
                else:
                    pose = plant(q, x1, y1, a1, tip * (1 - st((f - f1) / n)), sole)
                x, y, a = (x1, y1, a1) if f >= f1 else (x, y, a)
                if f < f1:
                    break
            out |= pose
        return out
    fn.planted = lambda f: [q for q in "RL" if not any(a < f < b for a, b, *_r in per[q])]
    return fn


def reach_z(s, sole=SHOE, k=0.9945, legs="RL"):
    """Hạ hông vừa đủ để không chân trụ nào (legs) bị kéo quá dài."""
    p, low = trunk(s)[0], 9.0
    for q in legs:
        h, a = p @ J[f"hip{q}"], Vector(s[f"ft{q}"])
        low = min(low, a.z - h.z + math.sqrt(max(0.02, (k * LEG) ** 2 - (a.x - h.x) ** 2 - (a.y - h.y) ** 2)))
    if low < 0:
        x, y, z = s["pel"]
        s["pel"] = (x, y, z + low)
    return s


# ---------------------------------------------------------------- lớp đời thường: thở, đổi chân trụ, nhìn quanh
def _hash(i, k=0.0):
    return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0


def _events(seed, lo, hi, n=80):
    """Mốc thời gian thưa không đều (giây)."""
    t, out = -hi * _hash(seed, 9), []
    for i in range(n):
        out.append(t)
        t += lerp(lo, hi, _hash(i + seed * 17.3, 1))
    return out


def _steps(times, value, dur):
    """Bậc êm giữa các giá trị value(i): giữ, rồi chuyển nhanh trong `dur` giây."""
    def fn(t):
        i = max(0, sum(1 for x in times if x <= t) - 1)
        u = st5((t - times[i]) / dur)
        a, b = value(i - 1), value(i)
        return [p + (q - p) * u for p, q in zip(a, b, strict=True)]
    return fn


IDLE = {  # thở (nhịp/phút, độ sâu), đổi chân trụ (giây, biên), nhìn quanh (giây, góc ngang m, dọc m), vai, gật
    "relaxed": {"breath": (15, 1.0), "shift": (4.0, 8.0, 1.0), "look": (2.4, 5.5, 0.55, 0.25), "slump": 0.0},
    "waiting": {"breath": (16, 1.0), "shift": (2.2, 4.6, 1.25), "look": (1.2, 3.2, 1.5, 0.35), "slump": 2.0},
    "tired": {"breath": (34, 3.4), "shift": (3.0, 6.0, 0.9), "look": (3.0, 6.0, 0.35, 0.5), "slump": 8.0},
    "cold": {"breath": (22, 1.4), "shift": (1.1, 2.4, 0.8), "look": (2.0, 4.5, 0.6, 0.3), "slump": 5.0},
    "curious": {"breath": (16, 1.0), "shift": (3.0, 6.0, 1.0), "look": (0.9, 2.4, 1.0, 0.7), "slump": -1.0},
    "seated": {"breath": (14, 1.1), "shift": (5.0, 9.0, 0.25), "look": (1.8, 4.5, 0.8, 0.3), "slump": 1.0},
    "lying": {"breath": (13, 1.6), "shift": (60, 90, 0.0), "look": (3.0, 7.0, 0.5, 0.3), "slump": 0.0},
}


def idle(kind="relaxed", seed=1, *, arms=True, shift=True, look=True, k=1.0, w=None):
    """Lớp cộng cho mọi tư thế: thở, đổi chân trụ, liếc trước rồi đầu mới quay theo, vi chỉnh. Dùng m.plus(idle("waiting", 4)) hoặc drive={**m["drive"], **idle(…)}.
    kind: relaxed | waiting | tired | cold | curious | seated | lying. arms=False khi tay đang bám vật; shift=False khi đang bước. w = hàm(khung) → 0..1 để bật tắt."""
    o, on = IDLE[kind], w or (lambda _f: 1.0)
    (bpm, deep), (s0, s1, amp), (l0, l1, wide, tall) = o["breath"], o["shift"], o["look"]
    lean = _steps(_events(seed, s0, s1), lambda i: [(1 if i % 2 else -1) * lerp(0.45, 1.0, _hash(i, seed)) if s0 < 50 else 0.0, _hash(i, seed + 3) - 0.5], 0.95)
    where, at = _events(seed + 5, l0, l1), lambda i: [(_hash(i, seed + 1) - 0.5) * 2 * wide * (1 if i % 3 else 0.0), 0.0, (_hash(i, seed + 2) - 0.62) * 2 * tall * (1 if i % 3 else 0.0)]
    eyes, head = _steps(where, at, 0.12), _steps([t + 0.10 for t in where], at, 0.55)
    phase = _hash(seed, 4) * 60 / bpm

    def breath(t):                                                                 # hít nhanh hơn thở ra, có nghỉ
        u = ((t + phase) * bpm / 60) % 1.0
        return st(u / 0.38) - st((u - 0.40) / (0.42 if deep < 2 else 0.55))

    @lru_cache(None)
    def st_(f):
        t, e = f / FPS, on(f) * k
        b, (side, twist) = breath(t), lean(t)
        side, n = side * amp * (1 if shift else 0), wob(t, seed)
        shake = 0.0
        if kind == "cold":
            shake = math.sin(t * math.tau * 9.3) * (0.4 + 0.6 * max(0.0, math.sin(t * 1.7 + seed)))
        ey, hd = eyes(t), head(t)
        out = {"+pel": (0.027 * side + 0.004 * n + 0.0012 * shake, 0.005 * wob(t * 0.8, seed + 2), -0.0075 * abs(side) - 0.002 - 0.0006 * abs(shake)), "+pelr": (0.5 * n, 2.5 * twist * amp * (1 if shift else 0), -3.4 * side),
               "+sp": (0.35 * o["slump"] - 0.9 * deep * b * 0.5, -1.2 * twist * amp, 2.3 * side), "+ch": (0.65 * o["slump"] - 1.5 * deep * b + 0.5 * shake, 1.5 * wob(t * 0.6, seed + 4), 1.6 * side + 0.4 * n),
               "+headr": (0.35 * o["slump"] + 0.9 * deep * b * 0.6 + 0.8 * n, 1.2 * wob(t * 0.7, seed + 1), 2.4 * wob(t * 0.5, seed + 6) + (5 * twist if kind == "curious" else 0))}
        if look:
            out |= {"+look": hd, "+eyes": [p - q for p, q in zip(ey, hd, strict=True)]}
        if arms:
            for q, x in (("R", -1), ("L", 1)):                                     # tay buông đi theo vai, trễ hơn thân, ngón tay cựa quậy
                late = lean(t - 0.16)[0] * amp * (1 if shift else 0)
                out[f"+ha{q}"] = (0.020 * late + 0.004 * wob(t, seed + 9 * x) + 0.0015 * shake, 0.010 * wob(t * 0.7, seed + 3 * x) - 0.004 * deep * b, 0.0035 * deep * b)
                out[f"+curl{q}"] = 0.10 * wob(t * 0.9, seed + 5 * x) + 0.10 * hill((t * 0.31 + _hash(seed, x)) % 1.0 / 0.16, 0.5, 3)
        if deep > 2:
            out |= {"+jaw": 0.10 + 0.22 * b, "+brow": 0.12 * b, "+tilt": 0.25}
        return {n_: (e, v) for n_, v in out.items()}
    names = list(st_(0.0))
    return {n_: (lambda f, n_=n_: st_(f)[n_]) for n_ in names}


# ---------------------------------------------------------------- cử chỉ nhỏ bằng một tay, chồng lên động tác bất kỳ
def _touch(kind, q, c, d, u, t):
    """Đích của bàn tay cho một cử chỉ: (điểm lòng bàn tay trong hệ của người, hướng bàn tay, hướng lòng bàn tay, độ nắm, khuỷu xoè). c = ngực, d = đầu."""
    x, h3, c3 = (-1 if q == "R" else 1), d.to_3x3(), c.to_3x3()
    osc = math.sin(t * math.tau * 3.1)
    if kind == "wipe":                                                             # quệt mồ hôi trán bằng mu cổ tay: từ thái dương này sang bên kia
        return d @ Vector((x * lerp(0.075, -0.045, st(u)), -0.178 - 0.012 * math.sin(math.pi * u), 1.560)), h3 @ Vector((-x * 0.93, -0.25, 0.25)), h3 @ Vector((-x * 0.10, -0.90, -0.35)), 0.45, 0.9
    if kind == "scratch":                                                          # gãi gáy
        return d @ Vector((x * 0.066, 0.004 + 0.006 * osc, 1.500 + 0.010 * osc)), h3 @ Vector((-x * 0.55, 0.55, 0.62)), h3 @ Vector((-x * 0.75, -0.62, 0.1)), 0.55 + 0.12 * osc, 0.95
    if kind == "chin":
        return d @ Vector((x * 0.022, -0.196, 1.408 + 0.003 * osc)), h3 @ Vector((-x * 0.50, 0.10, 0.86)), h3 @ Vector((-x * 0.25, 0.95, 0.05)), 0.62, 0.25
    if kind == "face":                                                             # che miệng, vuốt mặt
        return d @ Vector((x * 0.010, -0.205, lerp(1.505, 1.450, u))), h3 @ Vector((-x * 0.45, 0.05, 0.89)), h3 @ Vector((-x * 0.10, 0.99, 0.0)), 0.18, 0.35
    if kind == "head":                                                             # ôm đầu (chóng mặt)
        return d @ Vector((x * 0.092, -0.105, 1.565)), h3 @ Vector((-x * 0.35, 0.25, 0.90)), h3 @ Vector((-x * 0.94, 0.30, -0.1)), 0.25, 0.8
    if kind == "brow":                                                             # che nắng
        return d @ Vector((x * 0.030, -0.215, 1.575)), h3 @ Vector((-x * 0.95, -0.22, 0.15)), h3 @ Vector((0.0, 0.30, -0.95)), 0.08, 0.85
    if kind == "watch":                                                            # xem đồng hồ
        return c @ Vector((x * 0.030, -0.380, 1.195)), c3 @ Vector((-x * 0.94, -0.22, 0.10)), c3 @ Vector((x * 0.10, 0.45, -0.88)), 0.5, 0.55
    if kind == "hip":
        return c @ Vector((x * 0.172, -0.095, 0.965)), Vector((-x * 0.35, -0.75, -0.50)), Vector((-x * 0.93, 0.25, -0.1)), 0.30, 1.3
    if kind == "rub":                                                              # xoa tay
        return c @ Vector((x * 0.022, -0.345 + 0.018 * osc * x, 1.150 + 0.022 * osc * x)), c3 @ Vector((-x * 0.10, -0.80, 0.60)), c3 @ Vector((-x * 0.98, 0.0, -0.1)), 0.15, 0.6
    if kind == "hug":                                                              # khoanh tay ôm người cho đỡ lạnh
        return c @ Vector((-x * 0.140, -0.262 - (0.045 if q == "L" else 0.0), 1.185 + 0.03 * x)), c3 @ Vector((-x * 0.93, 0.10, 0.28)), c3 @ Vector((-x * 0.12, 0.98, 0.05)), 0.35, 0.55
    if kind == "wave":
        return c @ Vector((x * (0.36 + 0.07 * osc), -0.300, 1.560)), c3 @ Vector((x * (0.10 + 0.32 * osc), -0.10, 0.98)), c3 @ Vector((0, -0.98, -0.1)), 0.05, 0.9
    if kind == "point":
        return c @ Vector((x * 0.12, -0.62, 1.330)), c3 @ Vector((-x * 0.05, -0.99, 0.03)), c3 @ Vector((-x * 0.55, 0.0, -0.83)), 0.30, 0.5
    if kind == "shrug":
        return c @ Vector((x * 0.330, -0.300, 1.120)), c3 @ Vector((x * 0.62, -0.78, 0.10)), c3 @ Vector((0.0, -0.15, 0.98)), 0.10, 0.3
    if kind == "flex":                                                             # khoe bắp tay
        return c @ Vector((x * (0.350 - 0.010 * osc), -0.060, 1.610)), c3 @ Vector((-x * 0.38, -0.10, 0.92)), c3 @ Vector((-x * 0.90, 0.15, -0.38)), 1.0, 2.6
    if kind == "eat":                                                              # đưa đồ ăn vào miệng
        return d @ Vector((x * 0.012, -0.200, 1.448)), h3 @ Vector((-x * 0.45, 0.30, 0.84)), h3 @ Vector((-x * 0.25, 0.92, -0.20)), 0.72, 0.30
    if kind == "cheer":                                                            # giơ hai tay reo
        return c @ Vector((x * (0.41 + 0.025 * osc), -0.110, 1.935 + 0.030 * math.sin(t * 9 + x))), c3 @ Vector((x * 0.30, -0.06, 0.95)), c3 @ Vector((0, -0.98, -0.1)), 0.85, 0.7
    if kind == "clap":
        return c @ Vector((x * (0.016 + 0.085 * abs(math.sin(t * 9.4))), -0.370, 1.240)), c3 @ Vector((-x * 0.10, -0.62, 0.78)), c3 @ Vector((-x * 0.98, 0.1, 0.1)), 0.12, 0.5
    if kind == "phone":                                                            # cầm điện thoại một tay, màn hình quay về mặt
        return c @ Vector((x * 0.115, -0.365, 1.210)), c3 @ Vector((-x * 0.85, -0.25, 0.45)), c3 @ Vector((-x * 0.12, 0.86, 0.50)), 0.24, 0.35
    if kind == "snap":                                                             # giơ điện thoại ngang mặt để chụp, máy đứng thẳng dù người đang cúi
        w3 = rot(0, math.degrees(math.atan2(c3[1][0], c3[0][0])))
        return c @ Vector((x * 0.105, -0.400, 1.400)), w3 @ Vector((-x * 0.88, -0.10, 0.42)), w3 @ Vector((-x * 0.06, 0.96, 0.26)), 0.08, 0.55
    if kind == "photo":                                                            # hai tay giơ máy chụp
        return c @ Vector((x * 0.066, -0.430, 1.445)), c3 @ Vector((-x * 0.42, -0.10, 0.90)), c3 @ Vector((-x * 0.55, 0.83, 0.0)), 0.60, 0.45
    if kind == "cup":
        return c @ Vector((x * 0.130, -0.330, 1.130)), Vector((-x * 0.28, -0.95, 0.0)), Vector((-x * 0.95, 0.28, 0.0)), 0.62, 0.35
    if kind == "umbrella":
        return c @ Vector((x * 0.115, -0.255, 1.215)), Vector((-x * 0.34, -0.94, 0.0)), Vector((-x * 0.94, 0.34, 0.0)), 1.0, 0.35
    if kind == "cover":                                                            # giơ hộp, túi che đầu
        return d @ Vector((x * 0.150, -0.120, 1.790)), h3 @ Vector((-x * 0.10, -0.30, 0.95)), h3 @ Vector((-x * 0.98, 0.0, 0.1)), 0.30, 1.0
    if kind == "box":                                                              # bê hộp trước bụng
        return c @ Vector((x * 0.140, -0.330, 1.045)), Vector((-x * 0.30, -0.95, 0.05)), Vector((-x * 0.62, 0.20, 0.76)), 0.28, 0.35
    if kind == "pocket":                                                           # đút túi quần
        return c @ Vector((x * 0.172, -0.055, 0.800)), Vector((-x * 0.10, -0.20, -0.97)), Vector((-x * 0.98, 0.10, 0.1)), 0.30, 0.30
    raise KeyError(f"không có cử chỉ '{kind}'")


GESTURES = ("wipe", "scratch", "chin", "face", "head", "brow", "watch", "hip", "rub", "hug", "wave", "point", "shrug", "flex", "eat", "cheer", "clap")
CARRY = ("phone", "snap", "photo", "cup", "umbrella", "cover", "box", "pocket")
TIED = ("rub", "clap", "photo", "cover", "box")                                       # hai tay cùng chạm một vật: phải tới cùng lúc
BOTH = ("rub", "hug", "shrug", "cheer", "clap", "photo", "cover", "box", "pocket")


def gesture(m, kind, f0, dur=36, side="R", *, up=None, back=None):
    """Chèn một cử chỉ tay vào động tác m từ khung f0: `up` khung đưa lên, giữ `dur` khung, `back` khung hạ xuống. rub, hug, shrug, cheer, clap dùng cả hai tay. kind: xem GESTURES. Trả về Move mới."""
    out, sides = m, "RL" if kind in BOTH and side != "one" else "R" if side == "one" else side
    pose = lru_cache(None)(m.pose)
    man = act.Actor.__new__(act.Actor)

    def head(f):
        s = pose(f)
        c = trunk(s)[2]
        D = {"chest": c}
        man.at = lambda k, _f: s[k]
        man._head(D, f, f / FPS)
        return c, D["head"]
    head = lru_cache(None)(head)

    def goal(q, lag):
        x, own = (-1 if q == "R" else 1), m["drive"].get(f"pol{q}")
        reach = {"wipe": (0.0, 0.028), "head": (0.105, 0.022), "scratch": (0.150, 0.012), "chin": (0.115, 0.020), "face": (0.110, 0.022), "brow": (0.090, 0.018), "watch": (0.0, 0.0), "flex": (0.0, 0.0),
                 "eat": (0.120, 0.015), "pocket": (0.050, 0.010)}.get(kind, (0.088, 0.030))

        @lru_cache(None)
        def start(f):
            s = pose(f)
            e = math.radians(float(act.flat(s.get(f"elb{q}", 15.0))[0]))
            p = Vector((x * math.sin(e), 0.55, -math.cos(e))).normalized()
            if own:
                w, v = own(f)
                p = p.lerp(Vector(act.flat(v)), w)
            return {**{k: act.flat(s[f"{k}{q}"]) for k in ("ha", "had", "hap", "curl")}, "pol": p}

        @lru_cache(None)
        def there(f):
            c, d = head(f)
            f1 = f0 + lag + (run[0].up if run else 14)
            u = min(1.0, max(0.0, (f - f1) / max(1, dur)))
            at, had, hap, curl, out_ = (kind if callable(kind) else lambda *a: _touch(kind, *a))(q, c, d, u, f / FPS)
            had, hap = Vector(had).normalized(), Vector(hap).normalized()
            return {"ha": grip(at, had, hap, q, *reach), "had": had, "hap": hap, "curl": curl, "pol": fold(c, q, None, (0, 0.9 if kind == "pocket" else 0.1, -1), out_)}
        run = []
        run.append(arms.swing(q, lambda f: head(f)[0], start, there, wrist_turn, f0, dur, up=up, back=back, lag=lag))

        @lru_cache(None)
        def fn(f):
            r = run[0](f)
            if r is None:
                return {**start(f), "w": 0.0}
            return {**r, "curl": lerp(start(f)["curl"][0], there(f)["curl"], r["u"]), "w": 1.0}
        return fn
    more = {}
    for i, q in enumerate(sides):
        g, own = goal(q, 2 * i if kind in BOTH and kind not in TIED else 0), m["drive"].get(f"pol{q}")
        for k in ("ha", "had", "hap", "curl"):
            src = m["drive"].get(f"{k}{q}")
            more[f"{k}{q}"] = lambda f, g=g, k=k, src=src: (1.0, g(f)[k]) if g(f)["w"] > 0 else (src(f) if src else (0.0, g(f)[k]))

        def pol(f, g=g, own=own):
            w, p = g(f)["w"], g(f)["pol"]
            if own is None:
                return (w, p) if w > 0 else (0.0, (0, 0, -1))
            a = Vector(own(f)[1])
            return 1.0, a if w <= 0 else a.normalized().lerp(p.normalized(), w)
        more[f"pol{q}"] = pol
        if kind == "shrug":                                                        # nhún vai: chính vai phải nhô lên, trước bàn tay một nhịp
            more[f"clv{q}"] = lambda f, g=g: (1.0, (17.0 * g(f + 3).get("u", 0.0), 3.0 * g(f + 3).get("u", 0.0)))
    return out.but(**more)


def carry(m, kind, side="R", *, f0=None, f1=None, up=13, back=13, look=None, tilt=10.0):
    """Cầm một vật suốt đoạn phim, chồng lên đi, đứng, ngồi: phone photo cup umbrella cover (giơ hộp che đầu) box (bê trước bụng) pocket (đút túi; side="one" = một tay).
    f0 = khung bắt đầu đưa lên (None = cầm sẵn), f1 = khung bắt đầu hạ (None = cầm mãi). m.held(f) = Matrix thế giới của vật, đúng gốc và hướng của props.phone / cup / umbrella; cover, box: tâm mặt đáy hộp rộng 0,30 m.
    look: phone và photo mặc định nhìn vào máy, thỉnh thoảng ngước lên (look=False để tự điều khiển)."""
    a = -1e7 if f0 is None else f0
    out = gesture(m, kind, a, (1e8 if f1 is None else f1 - a - up), side, up=up, back=back)
    arm = out.but()                                                                # bản chưa có hướng nhìn, để held không gọi lại chính nó
    q0, both = ("R" if side == "one" else side), kind in BOTH and side != "one"

    @lru_cache(None)
    def held(f):
        s, mid = arm.pose(f), []
        for q in ("RL" if both else q0):
            mid.append(Vector(s[f"ha{q}"]) + Vector(s[f"had{q}"]).normalized() * 0.09 + Vector(s[f"hap{q}"]).normalized() * 0.02)
        p, c3, x = sum(mid, Vector()) / len(mid), trunk(s)[2].to_3x3(), (-1 if q0 == "R" else 1)
        if kind in ("phone", "snap", "photo"):
            n = Vector(s[f"hap{q0}"]).normalized() if kind != "photo" else (c3 @ Vector((0, 1, 0.05))).normalized()
            z = Vector((0, 0, 1)) if kind == "snap" else c3 @ Vector((-x * 0.08, -0.45, 0.9)) if kind == "phone" else c3 @ Vector((1, 0, 0))
            y = -n
            z = (z - y * z.dot(y)).normalized()
            m3 = Matrix((y.cross(z), y, z)).transposed()
            return Matrix.Translation(p + n * (0.006 if kind == "photo" else 0.020)) @ m3.to_4x4()
        yaw = math.degrees(math.atan2(c3[1][0], c3[0][0]))
        lean = {"umbrella": tilt + 1.5 * wob(f / FPS, 3), "cup": 0.0}.get(kind, 0.0)
        return Matrix.Translation(p + Vector((0, 0, {"cup": -0.055, "cover": 0.0, "box": 0.012}.get(kind, 0.0)))) @ (rot(0, yaw) @ rot(lean)).to_4x4()
    out.held = lambda f: out["root"](f) @ held(f)
    if look is not False and kind in ("phone", "snap", "photo"):
        old = m["drive"].get("look")
        w = lru_cache(None)(lambda f: st5((f - a) / up) * (1 - (st5((f - f1) / back) if f1 is not None else 0.0)))

        def eye(f):                                                                # vài giây lại ngước lên nhìn đường
            t = f / FPS / 3.7
            u = w(f) * (1 - (0.0 if kind == "photo" else hill((t % 1.0 - 0.80) / 0.20, 0.5, 6) * (_hash(int(t), 2) > 0.35)))
            far = Vector(old(f)[1] if old else act.flat(m["base"]["look"]))
            return 1.0, far.lerp(held(f).translation, u)
        out["drive"] = {**out["drive"], "look": eye}
    return out


# ---------------------------------------------------------------- đứng, nhảy, nâng tạ
ARM0 = {"flex": 2.0, "abd": 9.0, "elbow": 15.0, "inward": 16.0, "pro": 22.0, "wrist": 6.0}
FEET0 = {"R": (-0.095, 0.0, 8, 0), "L": (0.095, 0.0, -8, 0)}


def _arms(rows, lag=2.0):
    """Tay theo góc khớp qua các mốc: rows = [(khung, {flex, abd, elbow, inward, pro, wrist})]; bàn tay trễ `lag` khung so với vai."""
    full_, last = [], dict(ARM0)
    for f, a in rows:
        last = {**last, **a}
        full_.append((f, last))
    return through(full_, {"elbow": lag * 0.6, "inward": lag * 0.6, "wrist": lag * 1.6, "pro": lag})


def _flat1(d):
    return {k: float(v[0]) if len(v) == 1 else tuple(v) for k, v in d.items()}


def stand(kind="relaxed", *, seed=1, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=None, face=None, arms=True, pose=None):
    """Đứng yên mà vẫn sống: thở, đổi chân trụ, nhìn quanh. kind như idle(). pose = tên hoặc dict tư thế gốc (mặc định STAND)."""
    look = look or (pose.get("look") if isinstance(pose, dict) else None) or (0, -4, 1.5)      # tư thế ngồi đã ghi hướng nhìn thì giữ
    base = {**(bases(sole)[pose] if isinstance(pose, str) else pose or bases(sole)["STAND"]), "look": look, **(mood(face) if face else {})}
    put = place(at, yaw, size)
    return Move(base, {}, lambda _f: put).plus(idle(kind, seed, arms=arms))
