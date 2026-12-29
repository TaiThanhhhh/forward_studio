"""D-057 — đồ nghề của phim throwing: Kayla và quả tạ, đường bay tính từ số thật, vệt sáng, đất cỏ bắn lên, phấn trên cổ."""
import bisect
import math
from functools import lru_cache, wraps

import bpy
import figure as F
import inner
import inside
import moves
import numpy as np
import places
import props as Q
import rig as R
from act import FACE
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from places_kit import grass
from props import Kit, col

FPS, TAU, GRAV = 30.0, math.tau, 9.81
UP = Vector((0, 0, 1))
WARM, COOL, CHALK = (1.0, 0.50, 0.10), (0.35, 0.72, 1.0), (0.88, 0.90, 0.86)
KAYLA = {"build": "woman", "skin": "#c48a62", "hair": "#1b0f09", "hairdo": "ponytail", "top": "tee:#1f5fb4", "bottom": "shorts:#141f36", "shoes": "sneakers:#e6e2d8:#1f5fb4", "socks": "#e8e6e0"}
MATES = [{"build": "teen", "skin": "#d8a583", "hair": "#6b4526", "hairdo": "bun", "top": "tee:#1f5fb4", "bottom": "leggings:#15181f", "shoes": "runners:#d8d6d0:#c8502a"},
         {"build": "man", "skin": "#6b4028", "hair": "#120c08", "hairdo": "buzz", "top": "tee:#1f5fb4", "bottom": "shorts:#141f36", "shoes": "runners:#c9c9c4:#1f5fb4"},
         {"build": "woman", "skin": "#c8906a", "hair": "#2a1a10", "hairdo": "bob", "top": "tee:#1f5fb4", "bottom": "joggers:#22252c", "shoes": "runners:#ece7dc"}]
COACH = {"build": "man", "age": "old", "skin": "#c08a66", "hair": "#b9b4aa", "hairdo": "short", "top": "halfzip:#8a2a22", "bottom": "joggers:#1c1f26", "shoes": "runners:#d8d6d0", "hat": "cap:#8a2a22"}


# ================================================================ số thật
def speed(deg, top=9.3, best=38.0, loss=2.9):
    """Tốc độ rời tay theo góc: càng dốc càng chậm. loss (m/s mỗi radian): 1.7 = nhóm đẩy tạ hàng đầu, 2.9 = Kayla."""
    return top - loss * math.radians(deg - best)


def reach(v, deg, h, floor=0.0, g=GRAV):
    """(tầm xa, thời gian bay) của vật ném từ cao h."""
    s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
    t = (v * s + math.sqrt((v * s) ** 2 + 2 * g * (h - floor))) / g
    return v * c * t, t


def arc(p0, v, deg, n=90, way=(0, -1, 0), floor=0.0):
    """Các điểm của đường bay thật từ p0 tới mặt đất, chia đều theo thời gian."""
    p0, way = Vector(p0), Vector(way).normalized()
    _x, t1 = reach(v, deg, p0.z, floor)
    a = math.radians(deg)
    return [p0 + way * v * math.cos(a) * t + UP * (v * math.sin(a) * t - GRAV * t * t / 2) for t in np.linspace(0, t1, n)]


# ================================================================ thời gian, nét mặt
def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(g, a, b):
    return st((g - a) / (b - a)) if b != a else float(g >= a)


def lerp(a, b, u):
    return a + (b - a) * u


def along(rows):
    """Đường qua các mốc (khung, giá trị), êm ở mỗi mốc."""
    fs = [r[0] for r in rows]

    def fn(g):
        i = bisect.bisect_right(fs, g)
        if i == 0 or i == len(rows):
            return rows[0 if i == 0 else -1][1]
        (a, x), (b, y) = rows[i - 1], rows[i]
        return x + (y - x) * st((g - a) / (b - a))
    return fn


def clocked(rows):
    """Đồng hồ chuyển động: rows = [(khung phim, tốc độ)]; hàm trả về khung chuyển động, bằng khung phim ở mốc đầu."""
    fs = np.arange(rows[0][0], rows[-1][0] + 400, 0.25)
    v = np.interp(fs, [r[0] for r in rows], [r[1] for r in rows])
    s = rows[0][0] + np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * 0.25)])
    return lambda g: float(np.interp(g, fs, s)) if g >= fs[0] else fs[0] + (g - fs[0]) * rows[0][1]


def retime(m, clock):
    """Cùng động tác, chạy theo đồng hồ khác (quay chậm, đứng hình)."""
    out = moves.Move(m["base"], {k: (lambda g, fn=fn: fn(clock(g))) for k, fn in m["drive"].items()}, lambda g: m["root"](clock(g)))
    out.__dict__.update(m.__dict__)
    if hasattr(m, "ball"):
        out.ball = lambda g: m.ball(clock(g))
    out.clock = clock
    return out


def mood(name, k=1.0, **more):
    return moves.mood(name, k, **more)


def turn(x=0.0, y=0.0, z=0.0):
    return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")


def quick(fn):
    """Lò xo của mỗi người chỉ chạy tới hết đoạn đang dựng; nét mặt và hướng nhìn khoá tay thắng nét mặt đi kèm động tác."""
    @wraps(fn)
    def run(S, **kw):
        total, person = S.total, S.person

        def one(*a, **k):
            said = {c for _f, row, _d in k.get("keys", ()) for c in row}
            k["drive"] = {c: v for c, v in (k.get("drive") or {}).items() if c.lstrip("+") not in said or c.lstrip("+") not in (*FACE, "look")}
            S.total = min(total, S.film[-1] + 60)
            try:
                return person(*a, **k)
            finally:
                S.total = total
        S.person = one
        return fn(S, **kw)
    return run


# ================================================================ người
def meshes(who, *words):
    return [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "MESH" and (not words or any(w in o.name for w in words))]


def chalk(who, spots=((-0.075, -0.075, 1.385, 0.050), (-0.285, -0.165, 0.68, 0.075)), k=0.62):
    """Phấn bám trên da: spots = (x, y, z, bán kính) ở dáng đứng gốc (cổ bên phải, các ngón tay phải)."""
    m = bpy.data.materials.get(f"{who}:skin")
    if not m:
        return
    nt = m.node_tree
    n, p = inside.Nodes(nt), next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    rest = nt.nodes.new("ShaderNodeAttribute")
    rest.attribute_name = "rest"
    near = None
    for x, y, z, r in spots:
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        d.inputs[1].default_value = (x, y, z)
        nt.links.new(rest.outputs["Vector"], d.inputs[0])
        q = n.op("SUBTRACT", 1.0, n.step(d.outputs["Value"], r * 0.45, r * 1.15))
        near = q if near is None else n.op("MAXIMUM", near, q)
    dusty = n.step(R._noise(nt, rest.outputs["Vector"], 95, 5, 0.65), 0.38, 0.62)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(n.op("MULTIPLY", n.op("MULTIPLY", near, dusty), k), mix.inputs[0])
    old = p.inputs["Base Color"]
    if old.links:
        nt.links.new(old.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = old.default_value
    mix.inputs[7].default_value = (0.80, 0.79, 0.76, 1)
    nt.links.new(mix.outputs[2], old)


def headband(who, color=(0.85, 0.84, 0.80), wide=0.024):
    """Băng đô thể thao ôm sát đường chân tóc: dò mặt ngoài của đầu ở dáng đứng gốc rồi nới ra bằng bề dày tóc."""
    skin = bpy.data.objects.get(f"{who}:skin_w") or next(o for o in meshes(who, "skin") if len(o.data.vertices) > 3000)
    tree = BVHTree.FromPolygons([v.co for v in skin.data.vertices], [tuple(p.vertices) for p in skin.data.polygons])
    mid, rows = Vector((0, -0.075, 1.581)), []
    for a in np.linspace(0, TAU, 72):
        d = Vector((math.cos(a), math.sin(a), 0))
        row = []
        for u in np.linspace(-0.5, 0.5, 5):
            c = mid + UP * (wide * u + 0.026 * -d.y)
            hit = tree.ray_cast(c + d * 0.3, -d)[0] or c + d * 0.08
            row.append(hit + d * (0.0085 + 0.0022 * (1 - 4 * u * u)))
        rows.append(row)
    ob = Kit().grid(rows, Q.fabric(f"band{color}", color, 1200)).ob(f"{who}:headband")
    return F.bind(ob, bpy.data.objects[f"{who}:rig"], lambda _c: {"head": 1.0})


def braid(S, who, rest="front", n=15, step=0.030, color="#1b0f09", tie=(0.60, 0.17, 0.02)):
    """Bím tóc thay đuôi tóc: chuỗi hạt có quán tính (Verlet), rủ qua vai trái ("front") hay sau lưng ("back"), văng theo người khi xoay."""
    for ob in [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "CURVES" and len(o.data.points) > 100000]:   # gom đuôi tóc tĩnh về chỗ buộc
        pts = np.empty(len(ob.data.points) * 3, np.float32)
        ob.data.points.foreach_get("position", pts)
        k = ob.data.curves[0].points_length
        pts = pts.reshape(-1, k, 3)
        pts[:, -11:] = pts[:, -12:-11] + (pts[:, -11:] - pts[:, -12:-11]) * 0.03
        ob.data.points.foreach_set("position", pts.ravel())
    root = np.array((0, 0.050, 1.572))
    path = {"front": [root, (0.045, 0.068, 1.52), (0.085, 0.030, 1.44), (0.105, -0.060, 1.385), (0.105, -0.150, 1.31), (0.100, -0.175, 1.16)], "back": [root, (0, 0.085, 1.52), (0, 0.095, 1.40), (0, 0.10, 1.13)]}[rest]
    path = np.array(path, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    X = np.stack([np.interp(np.arange(n) * step, far, path[:, i]) for i in range(3)], 1)
    g0, g1, sub = int(S.film[0]) - 24, int(S.film[-1]) + 1, 6
    mats = {b: {g: np.array(S.bone(who, b, g)) for g in range(g0, g1 + 1)} for b in ("head", "chest")}
    at = lambda m, p: m[:3, :3] @ np.asarray(p, float) + m[:3, 3]
    balls = (("head", (0, -0.075, 1.545), 0.092), ("head", (0, -0.055, 1.46), 0.070), ("chest", (0, -0.045, 1.40), 0.066), ("chest", (0.075, -0.055, 1.325), 0.082), ("chest", (0.150, -0.060, 1.300), 0.072), ("chest", (-0.075, -0.055, 1.325), 0.082),
             ("chest", (0.075, -0.075, 1.225), 0.108), ("chest", (-0.075, -0.075, 1.225), 0.108), ("chest", (0.06, -0.06, 1.10), 0.105), ("chest", (-0.06, -0.06, 1.10), 0.105))
    P = np.stack([at(mats["chest"][g0], x) for x in X])
    P[0] = at(mats["head"][g0], root)
    old, out = P.copy(), {}
    for g in range(g0, g1 + 1):
        for s in range(sub):
            u = (s + 1) / sub
            a, b = (mats[q] for q in ("head", "chest"))
            now = {q: m[max(g0, g - 1)] * (1 - u) + m[g] * u for q, m in (("head", a), ("chest", b))}
            new = P + (P - old) * 0.985
            new[1:, 2] -= GRAV * (1 / FPS / sub) ** 2
            new[1:] += (np.stack([at(now["chest"], x) for x in X[1:]]) - new[1:]) * 0.010   # nếp tóc quen nằm trước vai
            old, P = P, new
            cs = [(at(now[q], c), r) for q, c, r in balls]
            for _ in range(8):
                P[0] = at(now["head"], root)
                d = P[1:] - P[:-1]
                ln = np.linalg.norm(d, axis=1, keepdims=True)
                fix = d * (1 - step / np.maximum(ln, 1e-6)) * 0.5
                P[:-1] += fix
                P[1:] -= fix
                P[0] = at(now["head"], root)
                for c, r in cs:
                    d = P[1:] - c
                    ln = np.linalg.norm(d, axis=1, keepdims=True)
                    hit = ln[:, 0] < r + 0.012
                    P[1:][hit] = c + d[hit] / ln[hit] * (r + 0.012)
                    old[1:][hit] = old[1:][hit] * 0.75 + P[1:][hit] * 0.25          # vải áo giữ tóc lại
        out[g] = P.copy()
    hair = Q.mat(f"braid{color}", lambda q: R.solid(q, R.hexlin(color), rough=0.40, noise=0.35, scale=190))
    knot = Kit()
    for s in (-1, 1):
        t = Matrix.Translation((s * 0.0085, 0, 0)) @ Matrix.Rotation(math.radians(s * 34), 4, "Y")
        knot.lathe([(0.0, -0.024), (0.0065, -0.017), (0.0098, -0.004), (0.0098, 0.006), (0.0065, 0.017), (0.0, 0.024)], hair, n=14, mx=t @ Matrix.Diagonal((1, 1.05, 1, 1)))
    me = knot.mesh(f"{who}_knot")
    tuft = Kit()
    rnd = R.rng(3)
    for _ in range(26):
        a, r_ = rnd.uniform(0, TAU), rnd.uniform(0, 0.007)
        tuft.tube([(math.cos(a) * r_ * q, math.sin(a) * r_ * q, z) for q, z in ((0.5, 0.0), (1.5, 0.028), (0.9, 0.062))], 0.0022, hair, n=5, radii=[1, 1, 0.15])
    tuft.lathe([(0.0090, -0.004), (0.0115, 0.001), (0.0115, 0.008), (0.0090, 0.013)], col("braid_tie", tie, rough=0.7), n=16)
    for i in range(n):
        last = i == n - 1
        ob = Q.put(f"{who}_braid{i}", tuft.mesh(f"{who}_tuft") if last else me)

        def put(g, i=i, last=last):
            p = out[min(max(int(round(g)), g0), g1)]
            d = Vector(p[i] - p[i - 1]) if last else Vector(p[i + 1] - p[i])
            y = Vector(np.array(S.bone(who, "chest", g))[:3, :3] @ np.array((0, 1.0, 0))) if rest == "front" else Vector(np.array(S.bone(who, "head", g))[:3, :3] @ np.array((0, 1.0, 0)))
            z = d.normalized()
            x = y.cross(z).normalized()
            y = z.cross(x)
            k = (1.12 - 0.36 * i / n) * (0.75 if i == 0 else 1.0)
            c = Vector(p[i])
            return Matrix(((x.x * k, y.x * k, z.x * k, c.x), (x.y * k, y.y * k, z.y * k, c.y), (x.z * k, y.z * k, z.z * k, c.z), (0, 0, 0, 1)))
        S.move(ob, put, scale=True)


def striped(who, color=(0.80, 0.80, 0.76)):
    """Áo đội: hai sọc sáng vắt chéo trước ngực, vẽ thẳng vào vật liệu vải theo toạ độ dáng đứng gốc (không chữ, không số)."""
    for m in {m for o in meshes(who) for m in o.data.materials if m and "tee" in m.name}:
        nt = m.node_tree
        n, p = inside.Nodes(nt), next((x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if not p:
            continue
        a, sp = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeSeparateXYZ")
        a.attribute_name = "rest"
        nt.links.new(a.outputs["Vector"], sp.inputs[0])
        d = n.op("ADD", sp.outputs[2], n.op("MULTIPLY", sp.outputs[0], 0.42))
        on = None
        for lo, hi in ((1.196, 1.232), (1.176, 1.184)):
            q = n.op("MULTIPLY", n.op("GREATER_THAN", d, lo), n.op("LESS_THAN", d, hi))
            on = q if on is None else n.op("ADD", on, q)
        mix, old = nt.nodes.new("ShaderNodeMix"), p.inputs["Base Color"]
        mix.data_type = "RGBA"
        nt.links.new(on, mix.inputs[0])
        if old.links:
            nt.links.new(old.links[0].from_socket, mix.inputs[6])
        else:
            mix.inputs[6].default_value = old.default_value
        mix.inputs[7].default_value = (*color, 1)
        nt.links.new(mix.outputs[2], old)


def kayla(S, m, keys=(), look=None, name="kay", hair="front", **kw):
    man = S.person(name, look={**KAYLA, **(look or {})}, keys=keys, **m, **kw)
    if not S.ghost:
        chalk(name)
        headband(name)
        striped(name)
        if hair:
            braid(S, name, hair)
    return man


# ================================================================ dáng tự viết, ôm tạ ở cổ, cơ sáng lên, mũi tên lực
def one(d):
    return {k: float(v[0]) if len(v) == 1 else tuple(v) for k, v in d.items()}


def act_move(rows, right=((0, {}),), left=((0, {}),), *, start=None, steps=(), at=(0, 0, 0), yaw=0.0, size=1.0, look=(0, -4, 1.5), face=None, seed=4, alive="relaxed", arms_alive=False):
    """Động tác theo mốc: rows = [(khung, {pel (x, y, cao hông chân trần), pelr, sp, ch})]; right/left = [(khung, góc khớp của moves.arm_fk + curl)]; steps = bước lẻ của moves.feet."""
    sole = moves.SHOE
    body, step = moves.through(rows), moves.feet(steps, start or {"R": (-0.115, 0.0, 5), "L": (0.115, 0.0, -5)}, sole)
    arm = {q: moves.through([(f, {**moves.ARM0, "curl": 0.35, **p}) for f, p in rs]) for q, rs in (("R", right), ("L", left))}

    def state(f):
        s = {"pel": (0, -0.02, 0.888), "pelr": (0, 0, 0), "sp": (0, 0, 0), "ch": (0, 0, 0), "splayR": 6.0, "splayL": 6.0, **one(body(f)), **step(f), "toeR": 0.0, "toeL": 0.0}
        x, y, z = s["pel"]
        s["pel"] = (x, y, z + sole)
        moves.reach_z(s, sole, legs=step.planted(f))
        moves.tether(s)
        c = moves.trunk(s)[2]
        for q in "RL":
            a = one(arm[q](f))
            s[f"curl{q}"] = a.pop("curl")
            s |= moves.arm_fk(c, q, **a)
        return s
    fast, put = lru_cache(None)(state), moves.place(at, yaw, size)
    base = {**moves.STAND, **{k: v for k, v in fast(float(rows[0][0])).items() if k in moves.STAND}, "look": look, **(mood(face) if face else {})}
    m = moves.Move(base, moves.drives(fast, list(fast(float(rows[0][0])))), lambda _f: put, put=put, state=fast)
    return m.plus(moves.idle(alive, seed, arms=arms_alive, shift=False, look=False))


def tuck(m, w=lambda _f: 1.0, low=(-0.26, -0.32, 1.02), arch=0.10, had=(-0.25, -1.0, 0.0), hap=(0.0, 0.0, 1.0)):
    """Tay phải cầm tạ: w(khung) 0 = giữ ở `low` với hướng bàn tay had, lòng tay hap; 1 = tì dưới hàm. Trả về Move có .ball(khung)."""
    pose, put = lru_cache(None)(m.pose), m["root"]
    from moves_core import _shot_hand  # noqa: PLC0415 — cách nắm tạ ở cổ của moves.shot_put

    @lru_cache(None)
    def hold(f):
        s, u = pose(f), min(1.0, max(0.0, w(f)))
        g, neck = _shot_hand(s)
        lift = Vector(had), Vector(hap)
        d, p = moves.wrist_turn(*lift, g["hadR"], g["hapR"], u)
        b = Vector(low).lerp(neck, u) + Vector((-0.7, -0.7, 0)) * arch * math.sin(math.pi * u)
        d, p = Vector(d).normalized(), Vector(p).normalized()
        return {"haR": b - d * 0.075 - p * 0.062, "hadR": d, "hapR": p, "polR": Vector((-0.5, 0.6, -0.8)).lerp(Vector(g["polR"]), u), "curlR": 0.32, "onR": 0.0}, b
    out = m.but("R", **{k: (lambda f, k=k: (1.0, hold(f)[0][k])) for k in ("haR", "hadR", "hapR", "polR", "curlR", "onR")})
    out.ball = lambda f: put(f) @ hold(f)[1]
    return out


def fire(S, who, groups, power=1.5, color=(1.0, 0.26, 0.035)):
    """Bó cơ sáng lên khi làm việc: groups = [((từ trong tên cơ, …), bên "R" | "L" | "RL", hàm(khung) 0..1)]. Sáng chạy theo thớ, gân thì tối."""
    vals = {}
    for part, text in (("arm", inner.ARM), ("trunk", inner.TRUNK), ("leg", inner.LEG)):
        for q in "RL":
            ob = bpy.data.objects.get(f"{who}:flesh_{part}{q}")
            if not ob:
                continue
            tone = np.empty(len(ob.data.vertices), np.float32)
            ob.data.attributes["tone"].data.foreach_get("value", tone)
            rows = inner.names(text, "right" if q == "R" else "left")
            for i, (words, sides, _fn) in enumerate(groups):
                on = np.zeros(len(tone), np.float32)
                for k, name in enumerate(rows):
                    if q in sides and any(w in name for w in words):
                        on[np.abs(tone - (k * 0.618) % 1.0) < 1e-3] = 1.0
                inner.write(ob, f"g{i}", on)
            m = ob.data.materials[0]
            if m.name in vals:
                continue
            vals[m.name] = True
            nt = m.node_tree
            n, p = inside.Nodes(nt), nt.nodes["Principled BSDF"]
            total = None
            for i, (_w, _s, fn) in enumerate(groups):
                a, v = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeValue")
                a.attribute_name = f"g{i}"
                S.value(v.outputs[0], "default_value", fn)
                e = n.op("MULTIPLY", a.outputs["Fac"], v.outputs[0])
                total = e if total is None else n.op("ADD", total, e)
            fib, ten = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeAttribute")
            fib.attribute_name, ten.attribute_name = "fib", "ten"
            thread = n.op("ADD", 0.30, n.op("MULTIPLY", n.step(R._noise(nt, fib.outputs["Vector"], 210, 3, 0.55), 0.36, 0.66), 1.3))
            belly = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", ten.outputs["Fac"], 0.92))
            p.inputs["Emission Color"].default_value = (*color, 1)
            nt.links.new(n.op("MULTIPLY", n.op("MULTIPLY", total, n.op("MULTIPLY", thread, belly)), power), p.inputs["Emission Strength"])


def arrow(S, name, base, way, length, r=0.045, color=WARM, power=2.6):
    """Mũi tên lực đặc, mềm sáng: base(khung) = gốc, way = hướng, length(khung) = mét."""
    m, _v = light_mat(name, color, power)
    nt = m.node_tree
    n, lw, mix = inside.Nodes(nt), nt.nodes.new("ShaderNodeLayerWeight"), next(x for x in nt.nodes if x.type == "MIX_SHADER")
    lw.inputs[0].default_value = 0.5
    nt.links.new(n.op("ADD", 0.45, n.op("MULTIPLY", lw.outputs["Facing"], 0.55)), mix.inputs[0])
    head, rot3 = r * 3.4, UP.rotation_difference(Vector(way)).to_matrix().to_4x4()
    a = Kit().tube([(0, 0, 0), (0, 0, 1)], r, m, n=28).ob(f"{name}_shaft")
    b = Kit().lathe([(0, 0), (r * 2.2, 0), (r * 2.1, r * 0.25), (0, head)], m, n=32).ob(f"{name}_head")
    d = Vector(way).normalized()
    for ob in (a, b):
        ob.visible_shadow = False
    S.move(a, lambda g: Matrix.Translation(base(g)) @ rot3 @ Matrix.Diagonal((1, 1, max(1e-4, length(g) - head), 1)) if length(g) > 0.02 else Matrix.Scale(1e-4, 4), scale=True)
    S.move(b, lambda g: Matrix.Translation(Vector(base(g)) + d * max(0.0, length(g) - head)) @ rot3 @ Matrix.Scale(min(1.0, max(1e-4, length(g) / head)), 4), scale=True)


def lens(S, at, r, rows, show=("bone", "muscle"), k=1.0):
    """Khoá xray: rows = [(khung phim, 0..1)]."""
    return {"at": list(at), "r": r, "amount": [(round(f - S.start), v) for f, v in rows], "show": list(show), "glass": k}


def face_light(at, look, power=12, size=0.8, color=(1.0, 0.88, 0.76)):
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


# ================================================================ quả tạ, vệt sáng, đất
def iron(S, fn, name="iron", worn=True):
    """Quả tạ sắt đi theo fn(khung) → Vector | Matrix, có vết xước và vòng sáng nhẹ để đọc được độ tròn."""
    b = Q.shot(name)
    if worn:
        k, m = Kit(), col("scuff", (0.20, 0.19, 0.175), rough=0.33, metal=0.9)
        rnd = R.rng(4)
        for _ in range(16):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
            t = d.orthogonal().normalized()
            t = (Matrix.Rotation(rnd.uniform(0, 6.28), 3, d) @ t) * rnd.uniform(0.006, 0.016)
            k.tube([(d * 0.0603 + t * u).normalized() * 0.06055 for u in (-1, -0.4, 0.4, 1)], 0.0009, m, n=4, radii=[0.2, 1, 1, 0.2])
        k.ob(f"{name}_scuffs", b.root)
    S.move(b.root, fn)
    return b


def light_mat(name, color, power, reveal=None, *, tail=None, fade=None, dash=0):
    """Vệt sáng hiện dần theo thuộc tính u: reveal(khung) = đầu vệt 0..1, tail(khung) = đuôi, fade(khung) = độ rõ. Trả về (vật liệu, hàm gắn keyframe)."""
    m = bpy.data.materials.new(Q.tagged(name))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    n = inside.Nodes(nt)
    out, mix, tr, em, at = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAttribute"))
    em.inputs[0].default_value, em.inputs[1].default_value, at.attribute_name = (*color, 1), power, "u"
    u, on, vals = at.outputs["Fac"], None, {}
    for key, fn in (("head", reveal), ("tail", tail), ("fade", fade)):
        if fn is None:
            continue
        v = nt.nodes.new("ShaderNodeValue")
        vals[key] = (v.outputs[0], fn)
        q = v.outputs[0] if key == "fade" else n.op("LESS_THAN", u, v.outputs[0]) if key == "head" else n.step(n.op("SUBTRACT", u, v.outputs[0]), 0.0, 0.10)
        on = q if on is None else n.op("MULTIPLY", on, q)
    if dash:
        q = n.op("LESS_THAN", n.op("FRACT", n.op("MULTIPLY", u, float(dash))), 0.58)
        on = q if on is None else n.op("MULTIPLY", on, q)
    if on is None:
        mix.inputs[0].default_value = 1.0
    else:
        nt.links.new(on, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m, vals


def trace(S, name, pts, color=WARM, power=5.0, r=0.012, reveal=None, tail=None, fade=None, dash=0, taper=False, n=8, thin=0.0):
    """Ống sáng mảnh dọc các điểm; u = 0 ở điểm đầu, 1 ở điểm cuối (theo thứ tự điểm, tức theo thời gian bay)."""
    m, vals = light_mat(name, color, power, reveal, tail=tail, fade=fade, dash=dash)
    k = len(pts)
    wide = [(0.25 + 0.75 * (i / (k - 1)) if taper else 1.0) * (1 - (1 - thin) * st((i / (k - 1) - 0.86) / 0.12) if thin else 1.0) for i in range(k)]   # thin: đoạn cuối mảnh đi để soi gần
    ob = Kit().tube(pts, r, m, n=n, radii=wide).ob(name)
    at = ob.data.attributes.new("u", "FLOAT", "POINT")
    at.data.foreach_set("value", np.repeat(np.linspace(0, 1, k), n).astype(np.float32))
    ob.visible_shadow = False
    for sock, fn in vals.values():
        S.value(sock, "default_value", fn)
    return ob


def streak(S, name, fn, f0, span=5.0, color=WARM, power=4.0, r=0.030, until=None, steps=26):
    """Vệt sáng ngắn sau vật đang bay: nối các chỗ của nó trong `span` khung vừa qua (vật càng nhanh vệt càng dài). fn(khung) → Vector."""
    m, _v = light_mat(name, color, power)
    nt = m.node_tree
    at = next(x for x in nt.nodes if x.type == "ATTRIBUTE")
    n, mix = inside.Nodes(nt), next(x for x in nt.nodes if x.type == "MIX_SHADER")
    nt.links.new(n.op("MULTIPLY", n.op("POWER", at.outputs["Fac"], 1.6), 0.62), mix.inputs[0])
    k = 10
    ob = Kit().tube([(0, 0, i / (steps - 1)) for i in range(steps)], r, m, n=k, radii=[0.10 + 0.90 * (i / (steps - 1)) ** 0.8 for i in range(steps)]).ob(name)
    at = ob.data.attributes.new("u", "FLOAT", "POINT")
    at.data.foreach_set("value", np.repeat(np.linspace(0, 1, steps), k).astype(np.float32))
    ob.visible_shadow = False

    def put(g):
        a, b = max(f0, g - span), max(f0, g)
        if b - a < 0.05 or (until and g > until + span):
            return Matrix.Translation(fn(g)) @ Matrix.Scale(1e-4, 4)
        p, q = Vector(fn(a)), Vector(fn(min(b, until) if until else b))
        d = q - p
        if d.length < 1e-3:
            return Matrix.Translation(q) @ Matrix.Scale(1e-4, 4)
        return Matrix.Translation(p) @ UP.rotation_difference(d).to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))
    return S.move(ob, put, scale=True)


def sod(S, at, hit, *, n=46, seed=3, r=0.085, kick=1.0, clock=None, lawn=True):
    """Quả tạ rơi chết xuống cỏ ở khung `hit`: vết lõm có gờ đất, cục đất và cọng cỏ bắn lên theo g rồi nằm lại, cụm bụi mềm."""
    clock, at = clock or (lambda g: g), Vector(at)
    rnd = R.rng(seed)
    soil = Q.grain("soil", (0.045, 0.028, 0.016), (0.15, 0.095, 0.055), scale=60, bump=0.9, dist=0.006, rough=0.95)
    k = Kit()
    ring = [[(at.x + q * math.cos(a) * (1 + 0.10 * math.sin(3 * a + 1)), at.y + q * math.sin(a) * (1 + 0.10 * math.sin(2 * a)), z + (0.006 * math.sin(7 * a) + 0.004 * math.sin(11 * a + 1)) * (q > 0.07) * (q < 0.13))
             for q, z in ((0.001, 0.004), (0.052, 0.005), (0.074, 0.017), (0.096, 0.026), (0.122, 0.012), (0.150, 0.001))] for a in np.linspace(0, TAU, 40)]
    k.grid(ring, soil)
    d = k.ob(f"dent{seed}")
    S.move(d, lambda g: Matrix.Translation((0, 0, 0)) if clock(g) >= hit else Matrix.Translation((0, 0, -0.2)))
    bits = [Kit().ball((0, 0, 0), 1.0, soil, 8, (1.0, 0.8, 0.6)).mesh(f"clod{seed}"), Kit().box((0.25, 0.10, 3.2), (0, 0, 0), col("blade_cut", (0.10, 0.20, 0.035), rough=0.8), 0).mesh(f"blade{seed}")]
    for i in range(n):
        a, out = rnd.uniform(0, TAU), rnd.uniform(0.35, 1.7) * kick
        p0, v = at + Vector((math.cos(a), math.sin(a), 0)) * 0.05, Vector((math.cos(a) * out, math.sin(a) * out - 0.45 * kick, rnd.uniform(0.9, 2.9) * kick))
        size, w, ax = rnd.uniform(0.004, 0.013), rnd.uniform(-14, 14), Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3)).normalized()
        t1 = 2 * v.z / GRAV
        ob = Q.put(f"bit{seed}_{i}", bits[(i % 3 == 0) if lawn else 0])

        def put(g, p0=p0, v=v, size=size, w=w, ax=ax, t1=t1):
            t = (clock(g) - hit) / FPS
            if t <= 0:
                return Matrix.Translation((at.x, at.y, -0.3)) @ Matrix.Scale(1e-4, 4)
            t = min(t, t1)
            return Matrix.Translation(p0 + v * t + UP * (0.006 - GRAV * t * t / 2)) @ Matrix.Rotation(w * t, 4, ax) @ Matrix.Scale(size, 4)
        S.move(ob, put, scale=True)
    dust(S, [(hit + i * 0.4, at + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0.03)), Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.8, 0.3), rnd.uniform(0.2, 0.9))) * kick, r * rnd.uniform(0.9, 1.8)) for i in range(6)], clock, name=f"dust{seed}", color=(0.34, 0.25, 0.17))


def dust(S, spots, clock=None, *, name="puff", color=(0.5, 0.45, 0.38), k=0.5, life=1.1, grow=1.0):
    """spots = [(khung bốc lên, chỗ, vận tốc m/s, bán kính cuối)]: cụm bụi mềm bung nhanh, chậm lại, tan."""
    clock = clock or (lambda g: g)

    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        q = inside.Nodes(nt)
        out, mix, tr, df, lw, info, tc = (nt.nodes.new(t) for t in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeLayerWeight", "ShaderNodeObjectInfo", "ShaderNodeTexCoord"))
        lw.inputs[0].default_value, df.inputs[0].default_value = 0.5, (*color, 1)
        core = q.op("POWER", q.op("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.7)
        puffy = q.step(R._noise(nt, tc.outputs["Object"], 2.6, 4, 0.62), 0.34, 0.70)
        nt.links.new(q.op("MULTIPLY", q.op("MULTIPLY", core, puffy), q.op("MULTIPLY", info.outputs["Alpha"], k)), mix.inputs[0])
        for a, b in ((tr.outputs[0], mix.inputs[1]), (df.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
            nt.links.new(a, b)
        return m
    mat = Q.mat(f"{name}_mat", make)
    for i, (f0, p, v, r) in enumerate(spots):
        me = Kit().ball((0, 0, 0), 1.0, mat, 24).mesh(f"{name}{i}")
        ob = Q.put(f"{name}{i}", me)
        ob.visible_shadow = False
        spin = Matrix.Rotation(i * 1.7, 4, "Z") @ Matrix.Rotation(i * 0.9, 4, "X")

        def put(g, f0=f0, p=p, v=v, r=r, spin=spin):
            t = (clock(g) - f0) / FPS
            if t <= 0 or t > life:
                return Matrix.Translation(p) @ Matrix.Scale(1e-4, 4)
            q = 1 - math.exp(-t * 5.0)
            return Matrix.Translation(Vector(p) + Vector(v) * (q / 5.0) + UP * 0.10 * t * grow) @ spin @ Matrix.Scale(r * (0.22 + 0.78 * q) * grow, 4)

        def clear(g, f0=f0):
            u = (clock(g) - f0) / FPS / life
            return (u / 0.1) if 0 < u < 0.1 else ((1 - u) / 0.9) ** 1.6 if 0.1 <= u < 1 else 0.0
        S.move(ob, put, scale=True)
        S.value(ob, "color", clear, 3)


def flag(S, at, color=(0.75, 0.14, 0.03), h=0.55, name="flag"):
    """Cờ nhỏ cắm trên cỏ, vải lay theo gió."""
    k = Kit().tube([(0, 0, -0.02), (0, 0, h)], 0.0045, col("flag_pole", (0.72, 0.71, 0.68), rough=0.35), n=8).ball((0, 0, h), 0.007, col("flag_pole", (0.72, 0.71, 0.68)), 10)
    root = k.ob(f"{name}_pole")
    root.location = at
    cloth = Kit().grid([[(0.004 + 0.20 * u, 0, h - 0.015 - 0.14 * v) for v in np.linspace(0, 1, 9)] for u in np.linspace(0, 1, 16)], Q.fabric(f"flagcloth{color}", color, 900)).ob(f"{name}_cloth", root)
    for i, (sz, amp, rate) in enumerate(((0.055, 0.030, 1.9), (0.030, 0.012, 3.1))):
        w = cloth.modifiers.new(f"w{i}", "WAVE")
        w.use_x, w.use_y, w.use_normal, w.height, w.width, w.narrowness, w.speed, w.time_offset = True, False, True, amp, sz * 1.6, 9.0, rate * 0.0025, -4000 - S.start * 0
    return root


def lawn(S, name, x0, x1, y0, y1, center, density=170, falloff=3.0, h=0.040):
    grass(S, name, (x0, x1, y0, y1), density, h, None, falloff=falloff, center=center, colors=((0.030, 0.080, 0.014), (0.105, 0.185, 0.035)), wind=2, seed=int(abs(y0) * 7) % 90 + 2)


def school(S, time="day", people=True, mates=True, skip=()):
    """Sân trường: vài khán giả, đồng đội giãn cơ, huấn luyện viên. Người dựng trước, nên gọi crew() trước `if S.ghost`."""
    got = places.stadium(S, time=time, people=people, full=0.16)
    rnd = R.rng(6)
    places.trees(S, "far_end", [(-104 + 8 * i, -122 + rnd.uniform(-7, 5), 0, rnd.uniform(1.1, 1.8)) for i in range(27)], "oak", variants=2, wind=0)
    for i, (x, bays, floors) in enumerate(((-34, 10, 3), (4, 7, 4), (36, 9, 3))):
        b = places.tower(seed=i + 3, bays=bays, floors=floors, depth=12, lit=0.1, wall=((0.42, 0.22, 0.15), (0.55, 0.50, 0.43), (0.42, 0.22, 0.15))[i])
        Q.put(f"school{i}", b, None, (x, -146, 0), (0, 0, math.pi))
    places.haze(S, 40, 520)
    return got


def crew(S, skip=(), shift=(0, 0)):
    """Đồng đội quanh vòng ném: người giãn vai, người xem, huấn luyện viên khoanh tay."""
    dx, dy = shift
    rows = {"stretch": (MATES[0], moves.extras_cycle("squat", 0.3, at=(-3.6 + dx, 4.6 + dy, 0), yaw=30, size=0.93)),
            "watch": (MATES[1], moves.extras_cycle("stand", 0.1, at=(3.0 + dx, 3.6 + dy, 0), yaw=-28)),
            "coach": (COACH, moves.extras_cycle("watch", 0.55, at=(-2.35 + dx, 2.1 + dy, 0), yaw=38)),
            "bob": (MATES[2], moves.extras_cycle("stand", 0.7, at=(3.75 + dx, 4.3 + dy, 0), yaw=-40, size=0.95))}
    for name, (look, m) in rows.items():
        if name not in skip:
            S.person(name, look=look, extra=True, **m)


__all__ = ["act_move", "arrow", "fire", "lens", "tuck", "along", "arc", "chalk", "CHALK", "clocked", "COACH", "col", "COOL", "crew", "dust", "FACE", "face_light", "flag", "FPS", "GRAV", "iron", "KAYLA", "kayla", "Kit", "lawn", "lerp", "light_mat", "MATES", "Matrix", "meshes", "mood",
           "quick", "ramp", "reach", "retime", "school", "sod", "speed", "st", "streak", "TAU", "trace", "turn", "UP", "Vector", "WARM"]
