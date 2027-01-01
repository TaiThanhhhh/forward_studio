"""Vật liệu theo sân khấu, bộ dựng lưới Kit và các hàm đặt vật cho đồ vật, nơi chốn (D-057). Dùng qua `props`."""
import math

import bpy
import numpy as np
import rig as R
from mathutils import Euler, Matrix, Vector

TAG = "set"                                                                        # mỗi sân khấu giữ vật liệu riêng: sương của nơi này không dính sang nơi khác


def tag(name):
    global TAG
    TAG = name


# ---------------------------------------------------------------- vật liệu dùng chung
def tagged(name):
    """Tên riêng của sân khấu hiện tại, ví dụ "03|wood"."""
    return f"{TAG}|{name}"


def mat(name, make):
    """Vật liệu có sẵn thì dùng lại, chưa có thì make(tên)."""
    full = tagged(name)
    return bpy.data.materials.get(full) or make(full)


def mats_get(name):
    return bpy.data.materials.get(f"{TAG}|{name}")


def col(name, color, **kw):
    m = mat(name, lambda n: R.solid(n, color, **kw))
    if kw.get("glow"):
        m.cycles.emission_sampling = "NONE"                                        # hạt sáng nhỏ không làm nguồn đèn: hết nhiễu, vẽ nhanh
    return m


def grain(name, dark, light, *, scale=14, axis=(1, 1, 1), bump=0.4, dist=0.004, rough=0.7, coat=0.0, metal=0.0, kind="Object"):
    """Bề mặt loang hai màu có sần: nhựa đường, bê tông, đất, gỗ, vải."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt, axis, kind)
        a, b = R._noise(nt, v, scale, 6, 0.62), R._noise(nt, v, scale * 0.11, 3, 0.55)
        mix = nt.nodes.new("ShaderNodeMath")
        mix.operation, mix.inputs[1].default_value = "MULTIPLY_ADD", 0.55
        half = nt.nodes.new("ShaderNodeMath")
        half.operation, half.inputs[1].default_value = "MULTIPLY", 0.45
        nt.links.new(a, mix.inputs[0])
        nt.links.new(b, half.inputs[0])
        nt.links.new(half.outputs[0], mix.inputs[2])
        nt.links.new(R._ramp(nt, mix.outputs[0], [(0.38, dark), (0.62, light)]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Metallic"].default_value = rough, coat, metal
        if bump:
            R._bump(nt, p, a, bump, dist)
        return m
    return mat(name, make)


def fabric(name, color, scale=600):
    return mat(name, lambda n: R.solid(n, color, rough=0.9, noise=0.25, scale=scale))


def glass(name="glass", tint=(0.22, 0.25, 0.26), ior=1.5):
    """Kính mỏng rẻ: nhìn xuyên có màu + phản chiếu theo góc, không khúc xạ."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, tr, gl, fr = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel"))
        tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, fr.inputs[0].default_value = (*tint, 1), 0.02, ior
        nt.links.new(fr.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(gl.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        return m
    return mat(name, make)


def clear_glass(name="clear_glass", tint=(0.88, 0.91, 0.90)):
    """Kính trong cho tấm phẳng, nghiêng (kính chắn gió, cửa kính lớn, vách kính): hai mặt phản chiếu như nhau. `glass` phản xạ toàn phần khi nhìn từ mặt sau nên kính nghiêng thành tấm gương."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, tr, gl, lw, pw, ma = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMath"))
        tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, lw.inputs[0].default_value = (*tint, 1), 0.02, 0.5
        pw.operation, pw.inputs[1].default_value = "POWER", 5.0
        ma.operation, ma.inputs[1].default_value, ma.inputs[2].default_value = "MULTIPLY_ADD", 0.45, 0.03
        for a, b in ((lw.outputs["Facing"], pw.inputs[0]), (pw.outputs[0], ma.inputs[0]), (ma.outputs[0], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (gl.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
            nt.links.new(a, b)
        return m
    return mat(name, make)


def glow(m):
    """Ổ cắm độ sáng của một vật liệu, để S.value(glow(m), "default_value", fn)."""
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


# ---------------------------------------------------------------- dựng lưới nhanh: gom nhiều khối vào MỘT lưới
def pchip(xs, ys):
    """Đường trơn qua các mốc, không vọt quá mốc."""
    x, y = np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(q):
        q = np.clip(q, x[0], x[-1])
        i = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2)
        t = (q - x[i]) / h[i]
        return y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)
    return f


SOFT = False   # True: cạnh hộp bo tròn thật (D-068), chỉ phim có `REAL` bật; phim cũ giữ nguyên lưới


def round_box(half, b, n):
    """Hộp bo tròn: (đỉnh, mặt, pháp tuyến). n = số nhịp trên mỗi nửa cung 45°. Mặt phẳng vẫn phẳng, cạnh chuyển sáng mềm."""
    half = np.asarray(half, float)
    v, f, nr = [], [], []
    for a in range(3):
        u, w = (a + 1) % 3, (a + 2) % 3
        off = b * np.tan(np.arange(n + 1) * math.pi / 4 / n)
        gu, gw = (np.concatenate([-(half[q] - b) - off[::-1], half[q] - b + off]) for q in (u, w))
        for s in (-1, 1):
            p = np.zeros((len(gu), len(gw), 3))
            p[..., a], p[..., u], p[..., w] = s * half[a], gu[:, None], gw[None, :]
            core = np.clip(p, -(half - b), half - b)
            d = p - core
            d /= np.linalg.norm(d, axis=2, keepdims=True)
            k, c = len(v), len(gw)
            v += list((core + b * d).reshape(-1, 3))
            nr += list(d.reshape(-1, 3))
            q = [(k + i * c + j, k + (i + 1) * c + j, k + (i + 1) * c + j + 1, k + i * c + j + 1) for i in range(len(gu) - 1) for j in range(c - 1)]
            f += q if s > 0 else [t[::-1] for t in q]
    return v, f, nr


class Kit:
    def __init__(self):
        self.v, self.f, self.m, self.s, self.mats = [], [], [], [], []
        self.n = {}                                                                          # đỉnh → pháp tuyến đặt sẵn (hộp bo tròn)

    def slot(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, v, f, m, smooth=True, mx=None):
        n = len(self.v)
        self.v += [tuple(mx @ Vector(p)) for p in v] if mx else [tuple(map(float, p)) for p in v]
        self.f += [tuple(int(i) + n for i in q) for q in f]
        ms = m if isinstance(m, list) else [m] * len(f)
        self.m += [self.slot(q) for q in ms]
        self.s += [smooth] * len(f)
        return self

    def keep(self, me, n, mx=None):
        """Chép pháp tuyến hộp bo tròn của lưới có sẵn `me`, đỉnh đầu nằm ở số `n`."""
        if "soft_n" in me.attributes:
            turn = (mx or Matrix.Identity(4)).to_3x3().inverted_safe().transposed()
            self.n.update({n + i: tuple((turn @ q.vector).normalized()) for i, q in enumerate(me.attributes["soft_n"].data) if q.vector.length > 0.5})

    def box(self, size, at, m, bevel=0.0, rot=(0, 0, 0), mx=None):
        x, y, z = (s / 2 for s in size)
        b = min(bevel, x * 0.98, y * 0.98, z * 0.98)
        t = Matrix.Translation(Vector(at)) @ Euler(rot if isinstance(rot, (tuple, list)) else (0, 0, rot)).to_matrix().to_4x4()
        t = mx @ t if mx else t
        if b <= 0:
            v = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
            return self.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False, t)
        if SOFT:
            v, f, nr = round_box((x, y, z), b, 1 if b < 0.006 else 2 if b < 0.025 else 3)
            turn, k = t.to_3x3().inverted_safe().transposed(), len(self.v)
            self.n.update({k + i: tuple((turn @ Vector(q)).normalized()) for i, q in enumerate(nr)})
            return self.add(v, f, m, True, t)
        v, at_ = [], {}
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    for a, p in (("x", (i * x, j * (y - b), k * (z - b))), ("y", (i * (x - b), j * y, k * (z - b))), ("z", (i * (x - b), j * (y - b), k * z))):
                        at_[(i, j, k, a)] = len(v)
                        v.append(p)
        f = []
        for s in (-1, 1):
            f += [[at_[(s, j, k, "x")] for j, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [at_[(i, s, k, "y")] for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [at_[(i, j, s, "z")] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]
            for r in (-1, 1):
                f += [[at_[(s, r, -1, "x")], at_[(s, r, 1, "x")], at_[(s, r, 1, "y")], at_[(s, r, -1, "y")]], [at_[(s, -1, r, "x")], at_[(s, 1, r, "x")], at_[(s, 1, r, "z")], at_[(s, -1, r, "z")]],
                      [at_[(-1, s, r, "y")], at_[(1, s, r, "y")], at_[(1, s, r, "z")], at_[(-1, s, r, "z")]]]
                f += [[at_[(s, r, k, a)] for a in "xyz"] for k in (-1, 1)]
        return self.add(v, f, m, False, t)

    def lathe(self, prof, m, at=(0, 0, 0), axis="Z", n=32, mx=None, smooth=True):
        """prof = [(bán kính, dọc trục)] hoặc [(bán kính, dọc trục, vật liệu của đoạn sau)]."""
        turn = {"X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(-math.pi / 2, 4, "X"), "Z": Matrix.Identity(4)}[axis]
        t = Matrix.Translation(Vector(at)) @ turn
        a = np.arange(n) * math.tau / n
        v = [(p[0] * c, p[0] * s, p[1]) for p in prof for c, s in zip(np.cos(a), np.sin(a))]
        f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
        ms = [(prof[i][2] if len(prof[i]) > 2 else m) for i in range(len(prof) - 1) for _k in range(n)]
        return self.add(v, f, ms, smooth, mx @ t if mx else t)

    def tube(self, pts, r, m, n=8, radii=None, res=1, mx=None, close=False):
        """Ống qua các điểm. res > 1: làm mềm đường (Catmull–Rom)."""
        p = np.array([tuple(q) for q in pts], float)
        rs = np.array(radii if radii is not None else [1.0] * len(p), float) * r
        if res > 1 and len(p) > 2:
            e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
            q, w = [], []
            for i in range(len(p) - 1):
                for u in np.arange(res) / res:
                    a, b, c, d = e[i:i + 4]
                    q.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
                    w.append(rs[i] * (1 - u) + rs[i + 1] * u)
            p, rs = np.vstack([*q, p[-1]]), np.append(w, rs[-1])
        k, v = len(p), []
        t = np.gradient(p, axis=0) if k > 2 else np.array([p[1] - p[0]] * 2)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        up = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0])
        ang = np.arange(n) * math.tau / n
        for i in range(k):
            up = up - t[i] * up.dot(t[i])
            up /= max(np.linalg.norm(up), 1e-9)
            side = np.cross(t[i], up)
            v += list(p[i] + rs[i] * (np.cos(ang)[:, None] * up + np.sin(ang)[:, None] * side))
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
        return self.add(v, f if close else [*f, tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))], m, True, mx)

    def ball(self, at, r, m, seg=16, scale=(1, 1, 1), mx=None):
        h = max(4, seg // 2)
        prof = [(math.sin(math.pi * i / h) * 1.0, -math.cos(math.pi * i / h)) for i in range(h + 1)]
        t = Matrix.Translation(Vector(at)) @ Matrix.Diagonal((r * scale[0], r * scale[1], r * scale[2], 1))
        return self.lathe(prof, m, n=seg, mx=mx @ t if mx else t)

    def grid(self, pts, m, smooth=True, mx=None, wrap=False):
        """pts[i][j] = điểm; m = vật liệu hoặc hàm(tâm ô, i, j) → vật liệu | None (bỏ ô)."""
        a = np.asarray(pts, float)
        r, c = a.shape[:2]
        v, f, ms = a.reshape(-1, 3), [], []
        for i in range(r - 1):
            for j in range(c if wrap else c - 1):
                q = (i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j)
                w = m(v[list(q)].mean(0), i, j) if callable(m) else m
                if w is not None:
                    f.append(q)
                    ms.append(w)
        return self.add(v, f, ms, smooth, mx)

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", self.s)
        me.update()
        if self.n:
            soft = np.zeros((len(self.v), 3), np.float32)
            soft[list(self.n)] = list(self.n.values())
            me.attributes.new("soft_n", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", soft.ravel())   # `fuse` đọc lại khi gộp
            who, now = np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 3, np.float32)
            me.loops.foreach_get("vertex_index", who)
            me.corner_normals.foreach_get("vector", now)
            mine = soft[who]
            me.normals_split_custom_set(np.where(np.any(mine, axis=1, keepdims=True), mine, now.reshape(-1, 3)).tolist())
        return me

    def ob(self, name, parent=None, at=(0, 0, 0)):
        return put(name, self.mesh(name), parent, at)


def put(name, data, parent=None, at=(0, 0, 0), rot=None):
    ob = bpy.data.objects.new(name, data)
    ob.location = at
    if rot is not None:
        ob.rotation_euler = rot
    bpy.context.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name, at=(0, 0, 0), parent=None):
    ob = put(name, None, parent, at)
    ob.rotation_mode = "QUATERNION"
    return ob


def shared(name, make):
    """Lưới có sẵn thì dùng lại (22 chiếc xe chung một thân)."""
    full = tagged(name)
    return bpy.data.meshes.get(full) or make(full)


def fuse(root, name, mx=None):
    """Gộp mọi lưới, ống con của `root` thành một lưới duy nhất (đồ mượn từ clips_* có hàng trăm mảnh). mx = đổi cỡ, đổi gốc."""
    bpy.context.view_layer.update()
    dg, kit = bpy.context.evaluated_depsgraph_get(), Kit()
    kids = [o for o in root.children_recursive if o.type in ("MESH", "CURVE", "FONT")] + ([root] if root.type == "MESH" else [])
    inv = root.matrix_world.inverted()
    for o in kids:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        m = (mx or Matrix.Identity(4)) @ inv @ o.matrix_world
        ms = [q.material for q in o.material_slots] or [col("plain", (0.5, 0.5, 0.5))]
        n = len(kit.v)
        kit.v += [tuple(m @ q.co) for q in me.vertices]
        kit.keep(me, n, m)
        kit.f += [tuple(i + n for i in q.vertices) for q in me.polygons]
        kit.m += [kit.slot(ms[min(q.material_index, len(ms) - 1)]) for q in me.polygons]
        kit.s += [q.use_smooth for q in me.polygons]
        e.to_mesh_clear()
    me = kit.mesh(f"{TAG}|{name}")
    for o in [*root.children_recursive, root]:
        bpy.data.objects.remove(o)
    return me


def _sq(v, e):
    return math.copysign(abs(v) ** (2 / e), v)
