"""Đầu người của ICT-FaceKit (MIT, USC Institute for Creative Technologies) ghép lên thân BodyParts3D (D-064).

Khuôn mặt, tai, miệng, mắt, răng là lưới quét người thật với 55 cử động cơ mặt; hộp sọ và cổ được kéo về đúng hộp sọ cũ nên tóc, mũ, cổ áo của mọi phim vẫn khớp.
`FACS` dịch kênh mặt của Actor sang tổ hợp cử động cơ. `look["face"]` = số bất kỳ → một khuôn mặt riêng (60 nét khác người), không ghi thì suy ra từ chính trang phục."""
import functools
import math
import os
import zlib

import bpy
import inner
import numpy as np
import rig as R
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "lib", "ictface", "face.npz")
K, MID = 0.0094, (3.61, 7.95)                                                      # cm của ICT → mét của mình; tâm mắt ICT (cao, sâu)
EYE = np.array((3.13 * K, -0.1535, 1.518))
SEAM, SEAM_N = np.array((0, -0.045, 1.400)), np.array((0, -0.52, 1)) / math.hypot(0.52, 1)   # mặt cổ áo (garments.NECK): đường nối nằm khuất dưới cổ áo
SKIN, SOCKET, EYEPIT, MOUTHIN, TEETH = (0, 11248), (11248, 13294), (13294, 14062), (14062, 17039), (17039, 21451)
BALL, LASH = {"L": (21451, 22221), "R": (23021, 23791)}, {"L": (25351, 26035), "R": (26035, 26719)}
BROW = {"R": (268, 493, 1914, 2044, 1401), "L": (3615, 4240, 4114, 2734, 2509)}
LIPS = (5708, 5695, 2081, 0, 4275, 6200, 6213, 6346, 6461, 5518, 5957, 5841)

FACS = {  # kênh của Actor → cử động cơ mặt; đuôi _ = cả hai bên
    "brow": {"browInnerUp_": 0.85, "browOuterUp_": 0.85, "eyeWide_": 0.25},
    "tilt": {"browInnerUp_": 1.0, "browDown_": 0.28},
    "knit": {"browDown_": 1.0},
    "skew": {"browOuterUp_L": 0.95, "browInnerUp_L": 0.45, "browDown_R": 0.55},
    "shut": {"eyeBlink_": 1.0},
    "squint": {"eyeSquint_": 0.85, "cheekSquint_": 0.55},
    "smile": {"mouthSmile_": 0.80, "cheekSquint_": 0.40, "mouthDimple_": 0.15},
    "sad": {"mouthFrown_": 0.90, "mouthShrugLower": 0.40},
    "grin": {"mouthStretch_": 0.40, "mouthUpperUp_": 0.55, "mouthLowerDown_": 0.65},
    "jaw": {"jawOpen": 0.80},
    "lift": {"noseSneer_": 0.85, "mouthUpperUp_": 0.20},
    "smirk": {"mouthSmile_L": 0.90, "mouthDimple_L": 0.45, "cheekSquint_L": 0.35},
    "sneer": {"noseSneer_R": 1.0, "mouthUpperUp_R": 0.65, "cheekSquint_R": 0.45},
    "wink": {"eyeBlink_L": 1.0, "cheekSquint_L": 0.7, "mouthSmile_L": 0.25},
    "wide": {"eyeWide_": 1.0},
    "puff": {"cheekPuff_": 0.9},
    "press": {"mouthPress_": 0.8, "mouthRollLower": 0.45, "mouthRollUpper": 0.40},
    "pucker": {"mouthPucker": 1.0},
    "funnel": {"mouthFunnel": 1.0},
    "chin": {"mouthShrugLower": 0.9, "mouthShrugUpper": 0.35},
    "stretch": {"mouthStretch_": 1.0},
    "jawx": {"jawLeft": 1.0},
}


@functools.lru_cache(1)
def data():
    d = np.load(DATA)
    names = [str(n) for n in d["names"]]
    turn = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) * K  # noqa: E731
    v = turn(d["v"].astype(float)) + (0, EYE[1] + MID[1] * K, EYE[2] - MID[0] * K)
    keys = {}
    for k, mix in FACS.items():
        keys[k] = sum(w * d["expr"][names.index(n + q)] for n0, w in mix.items() for n, q in ([(n0, "L"), (n0, "R")] if n0.endswith("_") else [(n0, "")]))
    ex = lambda n: d["expr"][names.index(n)]  # noqa: E731
    keys["gx"], keys["gy"] = 0.95 * (ex("eyeLookOut_L") + ex("eyeLookIn_R")), 0.95 * (ex("eyeLookDown_L") + ex("eyeLookDown_R"))
    keys = {k: turn(e.astype(float)) for k, e in keys.items()}
    for a, b in BALL.values():                                                     # nhãn cầu xoay quanh tâm của nó
        c = v[a:b][v[a:b, 1] > v[a:b, 1].mean()].mean(0) * (1, 0, 1) + (0, EYE[1], 0)
        r = v[a:b] - c
        t = math.radians(36)
        keys["gx"][a:b] = r @ np.array(((math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1))) - r
        t = math.radians(30)
        keys["gy"][a:b] = r @ np.array(((1, 0, 0), (0, math.cos(t), math.sin(t)), (0, -math.sin(t), math.cos(t)))) - r
    return v, d["f"], keys, turn(d["iden"].astype(float))


def relax(edges, val, fixed, turns=900):
    """Trải giá trị đều trên lưới giữa các điểm cố định (Laplace)."""
    n, out = len(val), val.copy()
    deg = np.maximum(np.bincount(edges.ravel(), minlength=n), 1)[:, None]
    for _ in range(turns):
        s = np.zeros_like(out)
        np.add.at(s, edges[:, 0], out[edges[:, 1]])
        np.add.at(s, edges[:, 1], out[edges[:, 0]])
        out = np.where(fixed[:, None], val, s / deg)
    return out


def edges_of(f):
    last = np.where(f[:, 3] < 0, f[:, 0], f[:, 3])
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], np.stack([f[:, 2], last], 1), np.stack([last, f[:, 0]], 1)])
    return np.unique(np.sort(e[e[:, 0] != e[:, 1]], 1), axis=0)


def st(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def part(name, v, f, a, b, mat, keep=None):
    """Một mảnh lưới từ khoảng điểm a:b, mang thuộc tính `ict` (số thứ tự điểm gốc) để về sau gắn nét mặt và nét riêng."""
    ids = np.arange(a, b)
    ok = np.zeros(len(v), bool)
    ok[ids] = True if keep is None else keep[ids]
    g = [[int(i) for i in q if i >= 0] for q in f if all(ok[i] for i in q if i >= 0)]
    used = np.unique([i for q in g for i in q])
    at = np.zeros(len(v), int)
    at[used] = np.arange(len(used))
    ob = R.mesh_from(name, v[used].tolist(), [tuple(at[i] for i in q) for q in g], mat)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    inner.write(ob, "ict", used + 1.0)                                             # +1: điểm của thân (không thuộc đầu ICT) đọc ra 0
    return ob, used


def head(skin):
    """Kéo sọ và cổ ICT về lớp da cũ, cắt đầu cũ, trả về (vật da mặt, điểm sau khi kéo, mức giữ nét riêng 0..1)."""
    v, f, _k, _i = data()
    v = v.copy()
    a, b = SKIN
    fs = f[(f[:, 0] < b) & (f.max(1) < b)]
    old = BVHTree.FromPolygons([w.co for w in skin.data.vertices], [p.vertices for p in skin.data.polygons])
    p, n = v[a:b], b - a
    fixed, want, keep = np.zeros(n, bool), np.zeros((n, 3)), np.zeros((n, 1))
    core = np.arange(6706)[p[:6706, 2] < 1.548]
    fixed[core], keep[core] = True, 1.0
    for i in range(9409, n):                                                       # sọ, cổ theo đầu cũ; trán trên, tai và má trôi theo hàng xóm
        hit = old.find_nearest(Vector(p[i]))[0]
        want[i], fixed[i] = np.array(hit) - p[i], True
    e = edges_of(fs)
    move = relax(e, np.c_[want, keep], fixed)
    move = relax(e, move, np.arange(n) >= 9409, 40) * (1 - (1 - st((1.60 - p[:, 2]) / 0.02))[:, None]) + move * (1 - st((1.60 - p[:, 2]) / 0.02))[:, None]   # xoá nếp gãy ở ranh giới
    v[a:b] += move[:, :3]
    free = np.zeros(len(v))
    free[a:b], free[b:] = move[:, 3], 1.0
    d = (v - SEAM) @ SEAM_N
    ob, used = part("face", v, f, a, b, None, keep=d > -0.012)
    inner.write(ob, "free", free[used])
    return ob, v, free


def lips(v):
    """0..1: vùng môi đỏ, theo đường viền 12 điểm nhìn từ trước."""
    c = v[list(LIPS)][:, [0, 2]]
    t = np.arange(0, 12, 0.125)
    i, u = t.astype(int), (t % 1)[:, None]
    p0, p1, p2, p3 = (c[(i + k) % 12] for k in (-1, 0, 1, 2))
    line = 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
    q, nxt = v[:, [0, 2]], np.roll(line, -1, 0)
    inside, far = np.zeros(len(v), bool), np.full(len(v), 9.0)
    for a, b in zip(line, nxt, strict=True):
        cross = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
        inside ^= cross & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
        far = np.minimum(far, np.linalg.norm(q - a, axis=1))
    return st(0.5 + np.where(inside, far, -far) / 0.0016) * (v[:, 1] < -0.150)


def fringe(name, v, roots, mat, w=0.00016, sides=3):
    """Sợi lông thật (mày, mi): roots = [(các điểm dọc sợi, số thứ tự điểm ICT để đi theo)]."""
    vs, fs, ids = [], [], []
    for line, idx in roots:
        base, n = len(vs), len(line)
        for k, c in enumerate(line):
            d = Vector(line[min(k + 1, n - 1)] - line[max(k - 1, 0)]).normalized()
            x = d.orthogonal().normalized()
            y, r = d.cross(x), w * (1 - 0.88 * k / (n - 1))
            vs += [Vector(c) + (x * math.cos(h) + y * math.sin(h)) * r for h in np.arange(sides) * math.tau / sides]
            ids += [idx[k] if hasattr(idx, "__len__") else idx] * sides
        fs += [(base + k * sides + j, base + k * sides + (j + 1) % sides, base + (k + 1) * sides + (j + 1) % sides, base + (k + 1) * sides + j) for k in range(n - 1) for j in range(sides)]
    ob = R.mesh_from(name, vs, fs, mat)
    inner.write(ob, "ict", np.array(ids) + 1.0)
    return ob


def tree_of(v, ids):
    t = KDTree(len(ids))
    for i in ids:
        t.insert(Vector(v[i]), int(i))
    t.balance()
    return t


def brows(v, f):
    """Lông mày mọc trên da theo năm mốc cung mày, đầu mày dựng, đuôi mày xuôi."""
    rnd, roots, near = np.random.RandomState(4), [], tree_of(v, range(6706))
    a, b = SKIN
    fs = f[(f.max(1) < 9409)]
    on = BVHTree.FromPolygons(v[a:b].tolist(), [tuple(int(i) for i in q if i >= 0) for q in fs])
    for idx in BROW.values():
        c = v[list(idx)]
        c = c[np.argsort(np.abs(c[:, 0]))]
        for _ in range(560):
            u = rnd.uniform(0, 1) ** 0.9
            t = u * 4
            i = min(3, int(t))
            p = c[i] + (c[i + 1] - c[i]) * (t - i)
            half = 0.0046 * (1 - 0.72 * u ** 1.7) * (0.75 + 0.25 * min(1, u * 8))
            h = rnd.uniform(-1, 1)
            p = p + (0, 0, half * h - 0.0008)
            along = c[min(4, i + 1)] - c[i]
            d = Vector(along).normalized() + Vector((0, 0, 0.95 * (1 - u) ** 2 - 0.35 * h + rnd.uniform(-0.15, 0.15)))
            d.normalize()
            long, line = rnd.uniform(0.0050, 0.0082) * (1 - 0.30 * u), []
            for k in range(5):
                w = k / 4
                hit, no, _i, _d = on.find_nearest(Vector(p) + d * long * w)
                line.append(np.array(hit + no * (0.0001 + 0.0008 * math.sin(math.pi * min(1, w * 0.8)))))
            roots.append((line, near.find(Vector(line[0]))[1]))
    return fringe("brow", v, roots, R.solid("brow", (0.026, 0.015, 0.010), rough=0.6), 0.00012)


def lashes(v, f):
    """Mi: mọc từ mép mí, dài và cong ở mí trên, thưa ngắn ở mí dưới; đi theo dải mi của ICT nên nhắm mắt thì chúc xuống."""
    rnd, roots = np.random.RandomState(8), []
    for q, (a, b) in LASH.items():
        s, ids = (1 if q == "L" else -1), np.arange(a, b)
        p, c = v[ids], np.array((s * EYE[0], EYE[1], EYE[2]))
        t = tree_of(v, ids)
        for up, n in ((True, 95), (False, 48)):
            mine = p[(p[:, 2] > c[2] - 0.0005) == up]
            x = np.linspace(mine[:, 0].min() + 0.0012, mine[:, 0].max() - 0.0012, 24)
            root = []
            for x0 in x:                                                           # gốc mi = điểm sát mí nhất (lùi sâu nhất) ở mỗi bề ngang
                m = mine[np.abs(mine[:, 0] - x0) < 0.0022]
                m = m if len(m) else mine
                root.append(m[m[:, 1].argmax()])
            root = np.array(root)
            for _ in range(n):
                u = rnd.uniform(0, 23)
                i = min(22, int(u))
                o = root[i] + (root[i + 1] - root[i]) * (u - i)
                out = s * (o[0] - c[0]) / 0.014
                long = (0.0062 + 0.0022 * st((out + 0.4) / 1.2)) if up else 0.0034
                d = np.array((s * 0.55 * out + rnd.uniform(-0.12, 0.12), -1.0, 0.10 if up else -0.42))
                d /= np.linalg.norm(d)
                line = [o + d * long * w + np.array((0, 0, (0.62 if up else -0.10) * long * w * w)) for w in np.linspace(0, 1, 6)]
                roots.append((line, [t.find(Vector(g))[1] for g in line]))
    return fringe("lash", v, roots, R.solid("lashes", (0.012, 0.008, 0.006), rough=0.5), 0.00012)


def eye_mat():
    """Mắt: đồng tử, mống mắt có tia và viền sẫm, lòng trắng hơi hồng về phía khoé, lớp nước bóng."""
    m, nt, p = R._nodes("sclera")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "gaze"                                                     # (cos, sin, góc lệch khỏi trục nhìn / 90°)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(at.outputs["Vector"], sep.inputs[0])
    ring = R._ramp(nt, sep.outputs[2], [(0.0, (0.004, 0.004, 0.004)), (0.090, (0.004, 0.004, 0.004)), (0.104, (0.085, 0.040, 0.014)), (0.170, (0.045, 0.020, 0.007)), (0.225, (0.008, 0.005, 0.004)),
                                        (0.272, (0.50, 0.46, 0.43)), (0.42, (0.64, 0.58, 0.54)), (0.75, (0.58, 0.36, 0.31))])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 9.0, 3
    nt.links.new(at.outputs["Vector"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "OVERLAY"
    mix.inputs[0].default_value = 0.30
    nt.links.new(ring, mix.inputs[6])
    nt.links.new(n.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.35, 0.55, 0.03
    p.inputs["Specular IOR Level"].default_value = 0.25
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.25, 0.002
    return m


def organs(v, f):
    """Mắt, hốc mắt, khoang miệng, răng, lợi lưỡi, mày, mi: các vật rời đi theo xương đầu."""
    out = []
    for q, (a, b) in BALL.items():
        ob, used = part(f"sclera{q}", v, f, a, b, eye_mat() if not bpy.data.materials.get("sclera") else bpy.data.materials["sclera"])
        c = np.array(((1 if q == "L" else -1) * EYE[0], EYE[1], EYE[2]))
        d = v[used] - c
        ang = np.arccos(np.clip(-d[:, 1] / np.linalg.norm(d, axis=1), -1, 1)) / (math.pi / 2)
        phi = np.arctan2(d[:, 2], d[:, 0])
        at = ob.data.attributes.new("gaze", "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", np.stack([np.cos(phi), np.sin(phi), ang], 1).astype(np.float32).ravel())
        out.append(ob)
    mid = sum(EYEPIT) // 2
    pink = R.solid("socket", (0.44, 0.19, 0.15), rough=0.25, coat=0.9)
    out += [part("socketL", v, f, EYEPIT[0], mid, pink)[0], part("socketR", v, f, mid, EYEPIT[1], pink)[0]]
    out.append(part("cavity", v, f, *SOCKET, R.solid("cavity", (0.16, 0.035, 0.030), rough=0.35, coat=0.5))[0])
    out.append(part("gum", v, f, *MOUTHIN, R.solid("gum", (0.40, 0.115, 0.100), rough=0.34, coat=0.45, noise=0.25, scale=300))[0])
    out.append(part("tooth", v, f, *TEETH, R.solid("tooth", (0.66, 0.60, 0.50), rough=0.26, coat=0.35))[0])
    return [*out, brows(v, f), lashes(v, f)]


def ids_of(ob):
    at = ob.data.attributes.get("ict")
    if not at:
        return None
    out = np.empty(len(ob.data.vertices), np.float32)
    at.data.foreach_get("value", out)
    return np.rint(out).astype(int) - 1


def expression(ob, v=None):
    """Khoá hình theo kênh Actor cho một vật mang `ict`. Quanh đường nối cổ thì tắt dần để không hở."""
    ids, keys = ids_of(ob), data()[2]
    mine, c = ids >= 0, inner.co_of(ob)
    fade = np.where(mine, st(((c - SEAM) @ SEAM_N + 0.004) / 0.018), 0.0)[:, None]
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    for k, e in keys.items():
        d = e[np.maximum(ids, 0)] * fade
        if np.abs(d).max() < 2e-5:
            continue
        kb = ob.shape_key_add(name=k)
        kb.slider_min, kb.slider_max = -1.0, 1.8
        kb.data.foreach_set("co", (c + d).astype(np.float32).ravel())
    if ob.name.startswith(("skin", "lash")):                                       # mí đi vòng quanh nhãn cầu chứ không xuyên thẳng qua: bù ở nửa đường nhắm
        d = keys["shut"][np.maximum(ids, 0)] * fade
        way = np.linalg.norm(d, axis=1)
        up = np.clip(way / 0.0090, 0, 1) ** 2
        kb = ob.shape_key_add(name="half")
        kb.slider_min, kb.slider_max = 0.0, 1.0
        kb.data.foreach_set("co", (c + np.c_[0 * up, -0.0016 * up, 0 * up]).astype(np.float32).ravel())


def seed_of(look):
    if look.get("face") is not None:
        return zlib.crc32(str(look["face"]).encode())
    return zlib.crc32("|".join(str(look.get(k)) for k in ("build", "skin", "hair", "hairdo", "top", "bottom")).encode())


def person(obs, look, amount=0.65):
    """Nét riêng của từng người: cộng tổ hợp ngẫu nhiên (nhưng cố định theo look) của các kiểu mặt quét thật."""
    rnd = np.random.RandomState(seed_of(look) % 2 ** 32)
    w = np.clip(rnd.normal(0, 1, 60), -1.6, 1.6) * amount
    d = np.tensordot(w, data()[3], 1)
    for a, b in BALL.values():
        d[a:b] = d[a:b].mean(0)
    for ob in obs:
        ids = ids_of(ob) if ob.type == "MESH" else None
        if ids is None or (ids < 0).all():
            continue
        free = np.ones(len(ids), np.float32)
        if "free" in ob.data.attributes:
            ob.data.attributes["free"].data.foreach_get("value", free)
        off = d[np.maximum(ids, 0)] * (np.where(ids >= 0, free, 0.0)[:, None])
        for kb in ob.data.shape_keys.key_blocks if ob.data.shape_keys else ():
            c = np.empty(len(ids) * 3, np.float32)
            kb.data.foreach_get("co", c)
            kb.data.foreach_set("co", (c + off.ravel()).astype(np.float32))
        ob.data.vertices.foreach_set("co", (inner.co_of(ob) + off).ravel())
        ob.data.update()
    return obs
