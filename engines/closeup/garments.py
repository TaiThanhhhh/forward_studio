"""D-057 — cắt may cho tủ đồ (wardrobe.py): vải và nếp vải, thân áo, ống tay, ống quần, đường may, khoá, túi, nút.

Mọi món được dựng ở dáng may (tay dang, chân mở) từ các khối tròn trơn đo theo cỡ người rồi đưa về dáng đứng của khung xương."""
import contextlib
import hashlib
import math
import os

import bmesh
import bpy
import figure as F
import inner
import numpy as np
import rig as R
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

J = F.J
_HERE, _H = os.path.dirname(os.path.abspath(__file__)), hashlib.sha1()
for _n in ("garments.py", "hair_shoes.py", "suits.py", "wardrobe.py", "drape.py"):
    with open(os.path.join(_HERE, _n), "rb") as _fh:
        _H.update(_fh.read())
CODE = _H.hexdigest()[:10]                                # đọc một lần lúc nạp: file có bị sửa giữa chừng thì bản lưu vẫn đúng tên
SOLE_THICK = 0.022                                                                 # đế giày dày 2,2 cm: mang giày thì mọi độ cao cổ chân cộng thêm chừng này
VOX = 0.0085


# ================================================================ toán
def st(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def half(d, w=0.013):
    """Mảng màu nhấn: 0,5 đúng tại mép (d = 0). Dốc thoải cho lưới thưa, vải tự cắt mép gọn lại trong shader."""
    return np.clip(d / w + 0.5, 0, 1)


_P = np.random.RandomState(11).permutation(256)
_P = np.concatenate([_P, _P])
_G = np.array([(1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1), (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1)], float)


def noise(p):
    """Nhiễu Perlin cho cả mảng điểm, xấp xỉ −1..1."""
    p = np.asarray(p, float)
    i = np.floor(p).astype(int)
    f = p - i
    i &= 255
    u, out = f * f * f * (f * (f * 6 - 15) + 10), 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                g = _G[_P[_P[_P[i[:, 0] + a] + ((i[:, 1] + b) & 255)] + ((i[:, 2] + c) & 255)] % 12]
                w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
                out = out + w * (g * (f - (a, b, c))).sum(1)
    return out


def ridge(p):
    """Nếp gấp vải: sống nhọn, lưng tròn, 0..1."""
    return np.clip(1 - 2.6 * np.abs(noise(p)), 0, 1) ** 1.3


def interp(table, x, cols=None):
    t = np.array(table, float)
    out = np.stack([np.interp(x, t[:, 0], t[:, k]) for k in range(1, t.shape[1])], -1)
    return out if cols is None else out[..., cols]


# ================================================================ dáng người (đo từ da, đã nắn phẳng thành ma-nơ-canh trơn) và dáng may
#        z      nửa ngang  trước    sau
TRUNK = [(0.70, 0.158, -0.168, 0.020), (0.76, 0.166, -0.172, 0.026), (0.82, 0.166, -0.178, 0.038), (0.88, 0.160, -0.188, 0.028), (0.94, 0.151, -0.198, 0.008), (1.00, 0.146, -0.206, 0.004),
         (1.06, 0.151, -0.213, 0.010), (1.12, 0.155, -0.217, 0.022), (1.18, 0.154, -0.218, 0.034), (1.24, 0.153, -0.210, 0.043), (1.30, 0.152, -0.184, 0.040), (1.34, 0.150, -0.155, 0.031),
         (1.365, 0.130, -0.135, 0.019), (1.39, 0.088, -0.121, 0.003), (1.42, 0.064, -0.115, -0.010), (1.46, 0.060, -0.112, -0.014)]
#      dọc chi (1 = khuỷu / gối, 2 = cổ tay / cổ chân)  lệch ra ngoài, lệch sau, bán kính da
ARM = [(-0.12, 0.0, 0.004, 0.05), (0, 0.004, 0.004, 0.062), (0.25, 0.014, 0.0, 0.063), (0.5, 0.006, -0.003, 0.057), (0.75, 0.0, 0.004, 0.051), (1, -0.002, 0.0, 0.047), (1.25, 0.0, 0.006, 0.047), (1.5, 0.001, 0.005, 0.040),
       (1.75, 0.008, 0.009, 0.033), (2, 0.013, 0.008, 0.033), (2.2, 0.014, 0.008, 0.034)]
LEG = [(-0.2, 0, 0.0, 0.098), (0, 0, -0.005, 0.098), (0.25, 0.002, -0.020, 0.094), (0.5, 0.004, -0.014, 0.082), (0.75, 0.001, -0.012, 0.068), (1, -0.001, -0.002, 0.062), (1.25, 0.005, 0.016, 0.064),
       (1.5, 0.007, 0.014, 0.054), (1.75, 0.005, 0.004, 0.040), (2, 0.002, 0.001, 0.037), (2.2, 0.0, 0.0, 0.037)]
CHAIN = {"arm": ("sh", "el", "wr", "arm", "fore"), "leg": ("hip", "knee", "ankle", "thigh", "shin")}


def spread(arm=38, elbow=22, leg=11):
    """Dáng để may: tay dang, chân mở, nên ống tay và ống quần là những ống rời; may xong mới đưa về dáng đứng của khung xương."""
    M = {n: Matrix() for n, *_ in F.BONES}
    for q, s in (("R", -1), ("L", 1)):
        for (a, b, c, up, low), deg, bend, y in ((CHAIN["arm"], arm, elbow, -1), (CHAIN["leg"], leg, 0, 0)):
            a, b, c = (J[k + q] for k in (a, b, c))
            t, e = math.radians(deg), math.radians(bend)
            d1 = Vector((s * math.sin(t), 0, -math.cos(t)))
            d2 = Vector((d1.x * math.cos(e), y * math.sin(e), d1.z * math.cos(e)))
            M[up + q] = Matrix.Translation(a) @ (b - a).rotation_difference(d1).to_matrix().to_4x4() @ Matrix.Translation(-a)
            b2 = M[up + q] @ b
            M[low + q] = Matrix.Translation(b2) @ (c - b).rotation_difference(d2).to_matrix().to_4x4() @ Matrix.Translation(-b)
            M[("hand" if y else "foot") + q] = M[low + q]
    return M


POSE = spread()


def along(kind, q, u, pose=POSE):
    """Điểm trên trục chi, hướng chi và (lệch, bán kính da) tại u (0 gốc, 1 khớp giữa, 2 cổ tay / cổ chân), trong dáng may."""
    a, b, c, up, low = CHAIN[kind]
    s = -1 if q == "R" else 1
    k, bone = (u, up) if u <= 1 else (u - 1, low)
    p0, p1 = (J[a + q], J[b + q]) if u <= 1 else (J[b + q], J[c + q])
    lat, dy, r = interp(ARM if kind == "arm" else LEG, u)
    d = pose[bone + q].to_3x3() @ (p1 - p0).normalized()
    return pose[bone + q] @ (p0 + (p1 - p0) * k + Vector((s * lat, dy, 0))), d, float(r)


def hoop(at, d, ax, ay, n=36, power=2.0):
    """Một vòng tiết diện vuông góc với d; ax = nửa ngang (gần trục x), ay = nửa dày (trước–sau)."""
    d = Vector(d).normalized()
    f = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((0, 0, 1))                 # tiết diện của bàn chân: ay là chiều cao
    f = (f - d * f.dot(d)).normalized()
    side = d.cross(f)
    out = []
    for k in range(n):
        t = math.tau * k / n
        c, s = math.cos(t), math.sin(t)
        out.append(at + side * (ax * math.copysign(abs(c) ** (2 / power), c)) + f * (ay * math.copysign(abs(s) ** (2 / power), s)))
    return out


def loft(rings, cap=True):
    """Các vòng cùng số điểm → khối kín."""
    n, vs = len(rings[0]), [v for r in rings for v in r]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    if cap:
        fs += [tuple(reversed(range(n))), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return vs, fs


def tube_of(kind, q, table, pose=POSE, over=0.0, back=((0, 0.0),)):
    """Ống tay / ống quần: table = [(u, bán kính)] dọc chi; back = [(u, mét)] dồn phần vải thừa ra sau, để khi ngồi hay giơ tay vải nằm sát mặt trên."""
    us = np.linspace(table[0][0], table[-1][0], 26)
    rings = []
    for u in us:
        at, d, _r = along(kind, q, float(u), pose)
        r = float(np.interp(u, [t[0] for t in table], [t[1] for t in table]))
        at = at + pose[CHAIN[kind][3 if u <= 1 else 4] + q].to_3x3() @ Vector((0, float(np.interp(u, *zip(*back))), 0))
        rings.append(hoop(at, d, r, r * (1.06 if kind == "leg" else 1.0)))
    if over:
        at, d, _r = along(kind, q, float(us[-1]), pose)
        rings.append([v + d * over for v in rings[-1]])
    return loft(rings)


def trunk_of(ease, z0, z1, shape, power=2.4):
    """Khối thân: ease = [(z, nới)] mét; shape = hệ số dáng người theo z [(z, ngang, dày)]."""
    rings = []
    for z in np.linspace(z0, z1, 40):
        rings.append(hoop(*trunk_ring(z, ease, shape), power=power))
    return loft(rings)


def trunk_ring(z, ease, shape):
    a, yf, yb = interp(TRUNK, z)
    ka, kd = interp(shape, z)
    e = float(np.interp(z, [t[0] for t in ease], [t[1] for t in ease]))
    mid, half = (yf + yb) / 2, (yb - yf) / 2
    return Vector((0, mid, z)), Vector((0, 0, 1)), a * ka + e, half * kd + e


# ================================================================ lưới
class Sheet:
    """Một mảnh đồ đang may, ở dáng may (`x`), gồm mặt, trọng số xương và các thuộc tính vẽ đường may."""

    def __init__(self, x, faces, slot=0):
        self.x, self.faces, self.at = np.asarray(x, float).reshape(-1, 3), [tuple(f) for f in faces], {}
        self.slot, self.W, self.mats = [slot] * len(self.faces), None, []
        self._e = None

    def edges(self):
        if self._e is None or self._e[1] != len(self.faces):
            e = np.array([(f[i], f[(i + 1) % len(f)]) for f in self.faces for i in range(len(f))])
            e.sort(1)
            self._e = np.unique(e, axis=0), len(self.faces)
        return self._e[0]

    def lap(self, v, times=1, k=0.5, hold=None):
        """Làm mượt một trường trên lưới."""
        e, v = self.edges(), np.array(v, float)
        two = v.ndim == 2
        v = v if two else v[:, None]
        n = len(self.x)
        deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
        for _ in range(times):
            s = np.stack([np.bincount(e[:, 0], v[e[:, 1], c], n) + np.bincount(e[:, 1], v[e[:, 0], c], n) for c in range(v.shape[1])], 1) / deg
            new = v + (s - v) * k
            if hold is not None:
                new[hold] = v[hold]
            v = new
        return v if two else v[:, 0]

    def normals(self):
        no = np.zeros_like(self.x)
        for n in {len(f) for f in self.faces}:
            f = np.array([q for q in self.faces if len(q) == n])
            c = np.cross(self.x[f[:, 1]] - self.x[f[:, 0]], self.x[f[:, 2]] - self.x[f[:, 0]]) if n == 3 else np.cross(self.x[f[:, 2]] - self.x[f[:, 0]], self.x[f[:, 3]] - self.x[f[:, 1]])
            for k in range(n):
                for a in range(3):
                    no[:, a] += np.bincount(f[:, k], c[:, a], len(no))
        return no / np.maximum(np.linalg.norm(no, axis=1), 1e-9)[:, None]

    def bm(self):
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in self.x]
        for f, s in zip(self.faces, self.slot, strict=True):
            with contextlib.suppress(ValueError):
                bm.faces.new([vs[i] for i in f]).material_index = s
        bm.verts.index_update()
        return bm

    def take_bm(self, bm):
        bm.verts.index_update()
        self.x = np.array([v.co for v in bm.verts])
        self.faces, self.slot = [tuple(v.index for v in f.verts) for f in bm.faces], [f.material_index for f in bm.faces]
        self._e = None
        bm.free()
        return self

    def tree(self):
        return BVHTree.FromPolygons([tuple(v) for v in self.x], self.faces)

    def join(self, o, slot=0):
        """Gộp mảnh khác vào (khoá, túi, dây): cùng trọng số, khác vật liệu."""
        n = len(self.x)
        self.x = np.concatenate([self.x, o.x])
        self.faces += [tuple(i + n for i in f) for f in o.faces]
        self.slot += [slot + s for s in o.slot]
        self.W = np.concatenate([self.W, o.W])
        for k in {*self.at, *o.at}:
            self.at[k] = np.concatenate([self.at.get(k, np.ones(n)), o.at.get(k, np.ones(len(o.x)))])
        self._e = None
        return self


def fuse(parts, vox=VOX, smooth=14, k=0.5):
    """Nhiều khối kín chồng nhau → một mặt vải liền, lưới ô vuông đều, chỗ nối trơn."""
    vs, fs = [], []
    for v, f in parts:
        fs += [tuple(i + len(vs) for i in q) for q in f]
        vs += list(v)
    ob = R.mesh_from("fuse", vs, fs)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    ob.data.remesh_voxel_size = vox
    ob.data.use_remesh_preserve_volume = False
    bpy.ops.object.voxel_remesh()
    x = inner.co_of(ob)
    s = Sheet(x, [tuple(p.vertices) for p in ob.data.polygons])
    bpy.data.meshes.remove(ob.data)
    for _ in range(smooth):                                                        # Taubin: trơn mà không teo
        s.x = s.lap(s.x, 1, k)
        s.x = s.lap(s.x, 1, -k * 1.02)
    return s


def trim(s, hems, vox=VOX, fold=0.020, thick=0.0028):
    """Cắt theo các mặt phẳng hems = [(điểm, hướng bỏ đi, tầm)] rồi gấp mép vào trong: gấu có độ dày thật. Ghi `edge` = khoảng cách tới gấu gần nhất."""
    bm = s.bm()
    bm.normal_update()
    rims = []
    for at, d, reach in hems:
        at, d = Vector(at), Vector(d).normalized()

        def near(c, lim, at=at, d=d, reach=reach):
            t = (c - at).dot(d)
            return abs(t) < lim and (c - at - d * t).length < reach
        fs = [f for f in bm.faces if all(near(v.co, 0.045) for v in f.verts)]
        geom = list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=d, dist=vox * 0.22)
        dead = [f for f in bm.faces if (c := f.calc_center_median() - at).dot(d) > 0 and c.dot(d) < 0.5 and (c - d * c.dot(d)).length < reach]
        bmesh.ops.delete(bm, geom=dead, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        rim = [v for v in bm.verts if v.is_boundary and near(v.co, 0.012)]
        band = {v for v in rim} | {e.other_vert(v) for v in rim for e in v.link_edges}
        bmesh.ops.remove_doubles(bm, verts=list(band), dist=vox * 0.40)
        rim = [v for v in bm.verts if v.is_valid and v.is_boundary and near(v.co, 0.012)]
        for v in rim:
            v.co -= d * (v.co - at).dot(d)
        for k in range(24):
            new = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / max(1, sum(e.is_boundary for e in v.link_edges)) for v in rim}
            for v, c in new.items():
                v.co = v.co.lerp(c, 0.5 if k % 2 == 0 else -0.52)
        rims.append((at, d, reach))
    s.take_bm(bm)
    edge = np.ones(len(s.x))
    for at, d, reach in rims:
        c = s.x - np.array(at)
        t = c @ np.array(d)
        on = np.linalg.norm(c - t[:, None] * np.array(d), axis=1) < reach
        edge = np.where(on, np.minimum(edge, np.abs(t)), edge)
    s.at["edge"] = edge
    s.hems, s.fold = rims, (fold, thick)
    return s


def hem(s):
    """Gấp mép (làm sau cùng, khi nếp vải đã xong): vách dày rồi quay vào trong ống."""
    fold, thick = s.fold
    no, n0 = s.normals(), len(s.x)
    use = {}
    for f in s.faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            k = (min(a, b), max(a, b))
            use[k] = None if k in use else (a, b)
    rim = [e for e in use.values() if e]
    ids = sorted({i for e in rim for i in e})
    if not ids:
        return s
    back = np.zeros((n0, 3))
    for at, d, reach in s.hems:
        c = s.x - np.array(at)
        t = c @ np.array(d)
        on = (np.abs(t) < 0.02) & (np.linalg.norm(c - t[:, None] * np.array(d), axis=1) < reach)
        back[on] = -np.array(d)
    new, at = {}, n0
    x, W, slot = [s.x], [s.W], list(s.slot)
    for k, (inn, up) in enumerate(((0.35, -0.0011), (1.0, 0.0), (1.25, 0.35), (1.35, 1.0))):
        x.append(s.x[ids] - no[ids] * thick * inn + back[ids] * (fold * up if up > 0 else up))
        W.append(s.W[ids])
        new[k] = {i: at + j for j, i in enumerate(ids)}
        at += len(ids)
    prev = {i: i for i in ids}
    for k in range(4):
        for a, b in rim:
            s.faces.append((prev[b], prev[a], new[k][a], new[k][b]))
            slot.append(0)
        prev = new[k]
    for q, v in s.at.items():
        s.at[q] = np.concatenate([v] + [v[ids]] * 4)
    s.x, s.W, s.slot = np.concatenate(x), np.concatenate(W), slot
    s._e = None
    return s


# ================================================================ trọng số, nếp vải
BONE = [n for n, *_ in F.BONES] + ["t20R", "t20L"]
IX = {n: i for i, n in enumerate(BONE)}


def limb_at(x, kind, q, pose=POSE):
    """(t1, t2, góc quanh chi, khoảng cách trục): mét dọc đoạn trên tính từ gốc, mét dọc đoạn dưới tính từ khớp giữa."""
    a, b, c, up, low = CHAIN[kind]
    A0, B0 = np.array(pose[up + q] @ J[a + q]), np.array(pose[up + q] @ J[b + q])
    C0 = np.array(pose[low + q] @ J[c + q])
    d1, d2 = B0 - A0, C0 - B0
    d1, d2 = d1 / np.linalg.norm(d1), d2 / np.linalg.norm(d2)
    t1, t2 = (x - A0) @ d1, (x - B0) @ d2
    low_ = t2 > 0
    off = np.where(low_[:, None], x - B0 - t2[:, None] * d2, x - A0 - t1[:, None] * d1)
    f = np.array([0, 1.0, 0])
    side = np.cross(d1, f)
    return t1, t2, np.arctan2(off @ f, off @ side), np.linalg.norm(off, axis=1)


def weigh(s, soft=40, skirt=None, shape=None, ease=None, vox=VOX):
    """Trọng số xương: chia theo trục chi rồi khuếch tán trên mặt vải cho mềm ở nách, đũng, khuỷu, gối."""
    x, W = s.x, np.zeros((len(s.x), len(BONE)))
    z = x[:, 2]
    left = np.ones(len(x))
    for n, at, w in (("pelvis", 0.93, 0.05), ("spine", 1.10, 0.08)):
        on = st((z - at + w) / (2 * w))
        W[:, IX[n]] = left * (1 - on)
        left = left * on
    W[:, IX["chest"]] = left
    a = interp(TRUNK, z)[:, 0] * interp(shape or MAN, z)[:, 0] + (np.interp(z, [t[0] for t in ease], [t[1] for t in ease]) if ease else 0.01)
    arm_mask = np.zeros(len(x))
    for q, sg in (("R", -1), ("L", 1)):
        t1, t2, _th, _d = limb_at(x, "arm", q)
        on = st((x[:, 0] * sg - a - 0.004) / 0.030) * st((t1 + 0.02) / 0.04) * (z > 0.8)
        fore = st((t2 + 0.03) / 0.06)
        W *= (1 - on)[:, None]
        W[:, IX["arm" + q]] += on * (1 - fore)
        W[:, IX["fore" + q]] += on * fore
        arm_mask = np.maximum(arm_mask, on)
        t1, t2, _th, _d = limb_at(x, "leg", q)
        if skirt is None:
            on = st((t1 + 0.055) / 0.14) * (x[:, 0] * sg >= 0) * (z < 0.95)
            shin = st((t2 + 0.045) / 0.09)
        else:                                                                      # váy, vạt áo: một ống chung, mỗi đùi kéo nửa của mình
            on = skirt * st((0.86 - z) / 0.22) * st((x[:, 0] * sg + 0.07) / 0.14)
            shin = np.zeros(len(x))
        W *= (1 - on * (1 - arm_mask))[:, None]
        W[:, IX["thigh" + q]] += on * (1 - shin) * (1 - arm_mask)
        W[:, IX["shin" + q]] += on * shin * (1 - arm_mask)
    W /= np.maximum(W.sum(1), 1e-6)[:, None]
    s.W = s.lap(W, int(soft * (VOX / vox) ** 2) + 1, 0.5)
    s.arm = arm_mask
    return s


def to_rest(x, W, pose=POSE):
    """Đưa điểm từ dáng may về dáng đứng của khung xương: nghịch đảo đúng phép xoay kép (preserve volume) mà Blender dùng."""
    q0, q1 = [], []
    for b in BONE:
        m = pose.get(b) or pose.get("foot" + b[-1])
        q, t = m.to_quaternion(), m.to_translation()
        q = -q if q.w < 0 else q
        d = Quaternion((0, *t)) @ q
        q0.append(tuple(q))
        q1.append(tuple(0.5 * v for v in d))
    a, b = W @ np.array(q0), W @ np.array(q1)
    n = np.linalg.norm(a, axis=1)[:, None]
    a, b = a / n, b / n
    w, v, dw, dv = a[:, :1], a[:, 1:], b[:, :1], b[:, 1:]
    t = 2 * (w * dv - dw * v + np.cross(v, dv))
    p = x - t
    c = 2 * np.cross(-v, p)
    return p + w * c + np.cross(-v, c)


def rumple(s, amount=1.0, vox=VOX, seed=0.0, torso=1.0, limbs=1.0, cuff=0.6):
    """Nếp vải thật trên lưới: chùng ở khuỷu, gối, dồn ở cổ tay, cổ chân; thân áo rủ từ vai và nách xuống gấu."""
    x, no = s.x, s.normals()
    d = np.zeros(len(x))
    edge = s.at.get("edge", np.ones(len(x)))
    z, arm = x[:, 2], s.arm
    leg = np.clip(sum(s.W[:, IX[n + q]] for n in ("thigh", "shin") for q in "RL"), 0, 1)
    body = np.clip(1 - arm - leg, 0, 1)
    drape = ridge(np.c_[x[:, 0] * 8 + seed, x[:, 1] * 7, z * 2.6 + np.abs(x[:, 0]) * 3.0]) * 0.0055 + ridge(np.c_[x[:, 0] * 4.5, x[:, 1] * 4.5 + seed, z * 11 + np.abs(x[:, 0]) * 10]) * 0.0035 * st((1.12 - z) / 0.12)
    d += torso * body * drape * (0.45 + 0.55 * st((1.28 - z) / 0.25))
    for q in "RL":
        for kind, mask, on in (("arm", arm, x[:, 0] * (-1 if q == "R" else 1) > 0), ("leg", leg, x[:, 0] * (-1 if q == "R" else 1) > 0)):
            t1, t2, th, _r = limb_at(x, kind, q)
            m = mask * on
            if m.max() < 0.1:
                continue
            u, bend = np.where(t2 > 0, t2, -np.maximum(0, -t2)), np.exp(-(t2 / 0.075) ** 2)
            inn = 0.55 + 0.45 * (-np.sin(th) if kind == "arm" else np.sin(th))      # mặt gập: trước khuỷu, sau gối
            ring = ridge(np.c_[np.cos(th) * 0.9 + seed, np.sin(th) * 0.9, u * 17 + 0.8 * np.sin(th + seed)])
            long = ridge(np.c_[np.cos(th) * 1.8, np.sin(th) * 1.8 + seed, u * 4.5 + 0.5 * np.cos(th)])
            stack = cuff * np.exp(-((edge - 0.05) / 0.05) ** 2)
            d += limbs * m * (ring * (0.0060 * bend * inn + 0.0065 * stack + 0.0014) + long * 0.0035 * (1 - 0.5 * bend))
    d *= st((edge - 0.004) / 0.018) * amount                                       # mép may giữ phẳng
    d = s.lap(d, 1, 0.4)
    s.x = x + no * (d - d.mean() * 0.4)[:, None]
    return s


def sheet_of(tube, bone):
    """Mảnh cứng gắn trọn vào một xương."""
    s = Sheet(*tube)
    s.W = np.zeros((len(s.x), len(BONE)))
    s.W[:, IX[bone]] = 1
    return s


def ride(s, base):
    """Phụ kiện may trên vải: mượn trọng số của điểm vải gần nhất."""
    t = KDTree(len(base.x))
    for i, v in enumerate(base.x):
        t.insert(v, i)
    t.balance()
    s.W = base.W[[t.find(v)[1] for v in s.x]]
    return s


def shoulders(x, top_, faces):
    """Dáng đứng: cầu vai áo ôm vai, không phồng như tay bồng."""
    for sg, q in ((-1, "R"), (1, "L")):
        d = x - np.array(J[f"sh{q}"])
        r = np.linalg.norm(d, axis=1)
        out = (d @ np.array((sg * 0.62, 0, 0.785))) / np.maximum(r, 1e-6)
        w = st((out - 0.15) / 0.45) * st((0.135 - r) / 0.03)
        soft = top_ + (r - top_) * 0.22
        x = x + d * (w * np.where(r > top_, soft / np.maximum(r, 1e-6) - 1, 0))[:, None]
    e = np.concatenate([np.c_[f, np.roll(f, -1, 1)].reshape(-1, 2, len(f[0])).transpose(0, 2, 1).reshape(-1, 2) for f in _by_size(faces)])
    n = np.maximum(np.bincount(e.ravel(), minlength=len(x)), 1)[:, None]
    w = (st((x[:, 2] - 1.225) / 0.05) * np.exp(-(np.clip(np.abs(np.abs(x[:, 0]) - 0.150) - 0.020, 0, 1) / 0.026) ** 2))[:, None]
    lab = F.islands(e, len(x))
    w = w * (lab == np.bincount(lab).argmax())[:, None]                            # chỉ thân áo: dây đai, cổ, nút giữ nguyên khối
    for _ in range(26):                                                            # đường vai liền một dốc từ cổ xuống tay: không lõm ở đường tra tay, không phồng ở chỏm vai
        m = np.zeros_like(x)
        for a, b in ((0, 1), (1, 0)):
            for c in range(3):
                m[:, c] += np.bincount(e[:, a], x[e[:, b], c], len(x))
        x = x + (m / n - x) * 0.5 * w
    return x


def _by_size(faces):
    out = {}
    for f in faces:
        out.setdefault(len(f), []).append(f)
    return [np.array(v) for v in out.values()]


def emit(name, s, mats, pose=POSE, sub=1, ease=8, arm_value=None, keep_volume=True, cap=None):
    """Mảnh đã may → vật Blender ở dáng đứng, có nhóm xương; khung xương gắn lúc mặc."""
    rest = to_rest(s.x, s.W, pose) if pose else s.x
    rest = shoulders(rest, cap, s.faces) if cap else rest
    ob = R.mesh_from(name, rest, s.faces)
    for m in mats:
        ob.data.materials.append(m)
    ob.data.polygons.foreach_set("material_index", s.slot)
    F.tag(ob)
    for k, v in s.at.items():
        inner.write(ob, k, v)
    inner.write(ob, "arm", np.full(len(s.x), arm_value) if arm_value is not None else s.arm if len(getattr(s, "arm", ())) == len(s.x) else s.W[:, [IX[n + q] for n in ("arm", "fore", "hand") for q in "RL"]].sum(1))
    for i, n in enumerate(BONE):
        w = s.W[:, i]
        on = np.nonzero(w > 0.004)[0]
        if len(on):
            g, lev = ob.vertex_groups.new(name=n), np.round(w[on] * 100).astype(int)
            for v in np.unique(lev):
                g.add([int(k) for k in on[lev == v]], max(0.005, v / 100), "REPLACE")
    if len({n for n in range(len(BONE)) if s.W[:, n].max() > 0.004}) > 1:
        m = ob.modifiers.new("arm", "ARMATURE")
        m.use_deform_preserve_volume = keep_volume
        if ease:
            m = ob.modifiers.new("ease", "CORRECTIVE_SMOOTH")
            m.iterations, m.factor = ease, 0.5
    else:
        ob.modifiers.new("arm", "ARMATURE")
    if sub:
        R.subdivide(ob, sub)
    return ob


# ================================================================ vải
def fabric(name, color, kind="jersey", accent=None):
    """Vải theo loại: jersey (thun), fleece (nỉ), denim, shell (dù gió), twill (kaki), knit (len), suit (vải phi hành). Vân bám theo người (`rest`)."""
    rough, weave, wd, sheen, crease = {"jersey": (0.86, 1100, 0.25, 0.30, 0.42), "fleece": (0.95, 620, 0.42, 0.55, 0.34), "denim": (0.82, 1500, 0.42, 0.15, 0.50), "shell": (0.62, 900, 0.12, 0.10, 0.50),
                                       "twill": (0.80, 1300, 0.30, 0.18, 0.40), "knit": (0.92, 420, 0.60, 0.55, 0.20), "suit": (0.72, 900, 0.30, 0.10, 0.65), "stretch": (0.60, 1500, 0.12, 0.25, 0.12),
                                       "wool": (0.95, 380, 0.85, 0.70, 0.16), "down": (0.52, 900, 0.08, 0.10, 0.45), "rib": (0.92, 900, 0.30, 0.45, 0.05), "poplin": (0.78, 1900, 0.10, 0.08, 0.50), "mesh": (0.75, 900, 0.20, 0.15, 0.02)}[kind]
    m = R.solid(name, color, rough=rough)
    nt = m.node_tree
    p, link = nt.nodes["Principled BSDF"], nt.links.new
    p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = sheen, 0.45, 0.28

    def op(k, a, b=None, c=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = k, clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]

    def attr(k):
        n = nt.nodes.new("ShaderNodeAttribute")
        n.attribute_name = k
        return n.outputs["Fac"]

    def band(x, half):
        return op("SUBTRACT", 1.0, op("DIVIDE", op("ABSOLUTE", x), half), clamp=True)
    rest = R._coords(nt, kind="rest")
    fine = R._noise(nt, R._coords(nt, (1, 1, 0.45) if kind in ("denim", "twill") else (1, 1, 1), "rest"), weave, 2, 0.6)
    big, soft = R._noise(nt, rest, 9, 2, 0.45), R._noise(nt, rest, 60, 3, 0.6)
    # nếp nhỏ: sống nhọn
    cr = op("MULTIPLY", op("ABSOLUTE", op("SUBTRACT", R._noise(nt, R._coords(nt, (1.0, 1.0, 0.55), "rest"), 13, 3, 0.5), 0.5)), -5.0)
    edge, sa, sb = attr("edge"), attr("sa"), attr("sb")
    seam = op("MAXIMUM", band(sa, 0.0022), band(sb, 0.0022))
    stitch = op("MAXIMUM", band(op("SUBTRACT", edge, 0.017), 0.0011), op("MAXIMUM", band(op("SUBTRACT", op("ABSOLUTE", sa), 0.0055), 0.0010), band(op("SUBTRACT", op("ABSOLUTE", sb), 0.0055), 0.0010)))
    line = op("MAXIMUM", seam, op("MULTIPLY", stitch, 0.55))
    h = op("ADD", op("MULTIPLY", fine, wd), op("ADD", op("MULTIPLY", cr, crease * 2.2), op("MULTIPLY", line, -2.6)))
    if kind == "rib":
        gr = op("SINE", op("MULTIPLY", attr("turn"), math.tau))
        h = op("ADD", h, op("MULTIPLY", gr, 0.75))
    if kind == "mesh":                                                             # lưới dệt của giày chạy: ô tròn li ti so le
        cell = nt.nodes.new("ShaderNodeTexVoronoi")
        cell.inputs["Scale"].default_value, cell.inputs["Randomness"].default_value = 380, 0.15
        link(rest, cell.inputs["Vector"])
        hole = op("SUBTRACT", 1.0, op("MULTIPLY", cell.outputs["Distance"], 1.9), clamp=True)
        h = op("SUBTRACT", h, op("MULTIPLY", hole, 0.9))
    if kind == "wool":                                                             # mũi len đan hình chữ V xếp cột
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        link(rest, sep.inputs[0])
        vee = op("ABSOLUTE", op("SINE", op("MULTIPLY", sep.outputs[0], 420.0)))
        h = op("ADD", h, op("MULTIPLY", op("ABSOLUTE", op("SINE", op("ADD", op("MULTIPLY", sep.outputs[2], 560.0), op("MULTIPLY", vee, 1.4)))), 1.1))
    R._bump(nt, p, h, 0.42, 0.0024)
    tone = op("ADD", op("MULTIPLY", op("SUBTRACT", big, 0.5), 0.35), op("MULTIPLY", op("SUBTRACT", soft, 0.5), 0.22))
    if kind in ("denim", "knit", "twill", "wool"):
        tone = op("ADD", tone, op("MULTIPLY", op("SUBTRACT", fine, 0.5), 1.1 if kind == "denim" else 0.6))
    if kind == "denim":
        tone = op("ADD", tone, op("MULTIPLY", attr("fade"), 0.75))
    val = op("ADD", 1.0, op("ADD", tone, op("MULTIPLY", line, -0.38)))
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Color"].default_value = (*color, 1)
    link(val, hsv.inputs["Value"])
    col = hsv.outputs[0]
    if accent:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        link(op("MULTIPLY", stitch, 0.85) if kind == "denim" else op("ADD", op("MULTIPLY", op("SUBTRACT", attr("mark"), 0.5), 7.0), 0.5, clamp=True), mix.inputs[0])
        link(col, mix.inputs[6])
        mix.inputs[7].default_value = (*accent, 1)
        col = mix.outputs[2]
        m["mark"] = mix.name
    link(col, p.inputs["Base Color"])
    m["dye"] = hsv.name
    return m


def dye(m, color):
    """Đổi màu vải (`m` do fabric tạo)."""
    m.node_tree.nodes[m["dye"]].inputs["Color"].default_value = (*color, 1)


# ================================================================ các món đồ
MAN = [(0.5, 1, 1), (1.5, 1, 1)]
WOMAN = [(0.70, 1.0, 1.0), (0.82, 1.02, 1.0), (0.92, 0.97, 0.94), (1.02, 0.86, 0.86), (1.12, 0.90, 0.95), (1.24, 0.95, 0.94), (1.32, 0.99, 0.94), (1.39, 0.96, 0.94), (1.5, 0.94, 0.94)]
SHAPE = {"man": MAN, "woman": WOMAN, "teen": [(0.7, 0.92, 0.9), (1.02, 0.88, 0.86), (1.3, 0.92, 0.9), (1.5, 0.96, 0.96)], "kid": [(0.7, 0.98, 1.0), (1.02, 1.0, 1.0), (1.3, 0.90, 0.92), (1.5, 0.96, 0.96)]}
NECK, NECK_N = Vector((0, -0.045, 1.400)), Vector((0, -0.52, 1)).normalized()

def _slack(low, mid, chest, high, hem=None):
    """Độ nới của thân áo: gấu, eo, ngực, vai (mét)."""
    return [(0.45, low), (0.80, low if hem is None else hem), (0.86, low), (0.98, mid), (1.12, chest), (1.25, high), (1.38, high * 0.6), (1.45, high * 0.6)]


def _arm(*rs, end=1.95):
    """Ống tay: bán kính ở giữa bắp tay, khuỷu, giữa cẳng, cổ tay."""
    a, b, c, d = rs
    return [(-0.12, a - 0.028), (0.0, a - 0.013), (0.22, a - 0.004), (0.55, a - 0.003), (1, b), (1.5, c), (1.80, d + 0.004), (end, d)]


# thân: nới theo z; tay: [(u, bán kính)]; hem z; loại vải; rib = bo gấu, bo tay bằng len dệt gân (mét)
TOP = {
    "tee": dict(ease=_slack(0.040, 0.034, 0.019, 0.009), hem=0.815, arm=[(-0.12, 0.036), (0.0, 0.050), (0.22, 0.0605), (0.45, 0.0630), (0.80, 0.0660)], cloth="jersey", cuff=0.15),
    "longsleeve": dict(ease=_slack(0.032, 0.025, 0.014, 0.007), hem=0.825, arm=_arm(0.067, 0.056, 0.050, 0.041), cloth="jersey", cuff=0.8),
    "halfzip": dict(ease=_slack(0.028, 0.020, 0.012, 0.007), hem=0.820, arm=_arm(0.066, 0.055, 0.048, 0.040), cloth="stretch", cuff=0.7),
    "sweater": dict(ease=_slack(0.040, 0.040, 0.026, 0.014, 0.024), hem=0.820, arm=_arm(0.075, 0.066, 0.060, 0.042), cloth="wool", cuff=1.0, rib=0.055),
    "hoodie": dict(ease=_slack(0.044, 0.044, 0.030, 0.016, 0.026), hem=0.815, arm=_arm(0.078, 0.069, 0.062, 0.042), cloth="fleece", cuff=1.1, rib=0.055),
    "jacket": dict(ease=_slack(0.044, 0.042, 0.032, 0.019, 0.028), hem=0.810, arm=_arm(0.078, 0.068, 0.060, 0.044, end=1.98), cloth="shell", cuff=0.9, rib=0.045),
    "puffer": dict(ease=_slack(0.062, 0.062, 0.052, 0.036, 0.044), hem=0.815, arm=_arm(0.094, 0.086, 0.078, 0.054, end=1.96), cloth="down", cuff=0.2),
    "overshirt": dict(ease=_slack(0.048, 0.044, 0.030, 0.017), hem=0.785, arm=_arm(0.075, 0.066, 0.058, 0.048), cloth="twill", cuff=0.6),
    "shirt": dict(ease=[(0.45, 0.005), (0.80, 0.003), (0.905, 0.006), (0.94, 0.018), (1.0, 0.028), (1.12, 0.020), (1.25, 0.010), (1.38, 0.006), (1.45, 0.006)], hem=0.872, arm=_arm(0.068, 0.058, 0.051, 0.042), cloth="poplin", cuff=0.8),
    "shirt_rolled": dict(ease=[(0.45, 0.005), (0.80, 0.003), (0.905, 0.006), (0.94, 0.018), (1.0, 0.028), (1.12, 0.020), (1.25, 0.010), (1.38, 0.006), (1.45, 0.006)], hem=0.872, arm=[(-0.12, 0.035), (0.0, 0.050), (0.22, 0.067), (0.55, 0.068), (0.90, 0.062), (1.10, 0.060)], cloth="poplin", cuff=0.5),
    "parka": dict(ease=_slack(0.060, 0.058, 0.046, 0.028), hem=0.700, arm=_arm(0.089, 0.081, 0.073, 0.057, end=1.98), cloth="twill", cuff=0.7, skirt=0.45),
    "raincoat": dict(ease=[(0.45, 0.086), (0.7, 0.066), (0.85, 0.054), (1.0, 0.048), (1.1, 0.042), (1.25, 0.026), (1.38, 0.017), (1.45, 0.017)], hem=0.600, arm=_arm(0.084, 0.075, 0.068, 0.060, end=1.98), cloth="shell", cuff=0.5, skirt=0.7),
    "tank_covered": dict(ease=_slack(0.034, 0.028, 0.016, 0.007), hem=0.820, arm=[(-0.12, 0.035), (0.0, 0.049), (0.22, 0.0595), (0.40, 0.0615)], cloth="jersey", cuff=0.0),
    "polo": dict(ease=_slack(0.032, 0.027, 0.015, 0.008), hem=0.820, arm=[(-0.12, 0.035), (0.0, 0.049), (0.22, 0.0600), (0.78, 0.0625)], cloth="twill", cuff=0.1),
    "blazer": dict(ease=[(0.45, 0.058), (0.7, 0.045), (0.85, 0.038), (1.0, 0.026), (1.1, 0.024), (1.25, 0.018), (1.38, 0.012), (1.45, 0.012)], hem=0.742, arm=_arm(0.074, 0.065, 0.057, 0.047), cloth="twill", cuff=0.4),
    "coat": dict(ease=[(0.45, 0.088), (0.7, 0.064), (0.85, 0.050), (1.0, 0.042), (1.1, 0.036), (1.25, 0.023), (1.38, 0.015), (1.45, 0.015)], hem=0.52, arm=_arm(0.080, 0.071, 0.063, 0.057, end=1.98), cloth="twill", cuff=0.5, skirt=0.85),
    "dress_skate": dict(ease=[(0.45, 0.22), (0.60, 0.17), (0.74, 0.095), (0.84, 0.040), (0.92, 0.014), (1.02, 0.010), (1.25, 0.007), (1.38, 0.004), (1.45, 0.005)], hem=0.655, arm=_arm(0.065, 0.051, 0.044, 0.037), cloth="stretch", cuff=0.3, skirt=0.6),
}
BOTTOM = {
    "shorts": dict(ease=[(0.7, 0.022), (0.88, 0.010), (0.95, 0.008)], leg=[(-0.12, 0.098), (0.1, 0.104), (0.35, 0.096), (0.70, 0.088)], cloth="shell", cuff=0.1),
    "trousers": dict(ease=[(0.7, 0.020), (0.88, 0.009), (0.95, 0.007)], leg=[(-0.12, 0.098), (0.1, 0.105), (0.5, 0.096), (1, 0.083), (1.5, 0.075), (1.93, 0.070)], cloth="twill", cuff=0.8),
    "slim": dict(ease=[(0.7, 0.016), (0.88, 0.008), (0.95, 0.006)], leg=[(-0.12, 0.098), (0.1, 0.102), (0.5, 0.090), (1, 0.074), (1.5, 0.066), (1.92, 0.059)], cloth="twill", cuff=1.0),
    "joggers": dict(ease=[(0.7, 0.024), (0.88, 0.011), (0.95, 0.007)], leg=[(-0.12, 0.098), (0.1, 0.107), (0.5, 0.099), (1, 0.082), (1.5, 0.069), (1.72, 0.061), (1.84, 0.049), (1.90, 0.046)], cloth="fleece", cuff=1.2, rib=0.055),
    "jeans": dict(ease=[(0.7, 0.016), (0.88, 0.008), (0.95, 0.006)], leg=[(-0.12, 0.098), (0.1, 0.102), (0.5, 0.092), (1, 0.077), (1.5, 0.071), (1.93, 0.066)], cloth="denim", cuff=1.0),
    "leggings": dict(ease=[(0.7, 0.008), (0.88, 0.006), (0.95, 0.006)], leg=[(-0.12, 0.096), (0.1, 0.100), (0.5, 0.086), (1, 0.066), (1.25, 0.068), (1.5, 0.059), (1.75, 0.047), (1.90, 0.043)], cloth="stretch", cuff=0.15),
}
WAIST = 0.905


SNUG = {"tee": 0.005, "longsleeve": 0.005, "tank_covered": 0.005, "sweater": 0.005, "blazer": 0.018, "shirt": 0.020, "shirt_rolled": 0.020, "polo": 0.018, "overshirt": 0.014, "coat": 0.010, "halfzip": 0.016, "jacket": 0.010, "dress_skate": 0.014}   # áo có cổ: đường tra cổ cao và ôm hơn áo thun


def top(kind, build="man", vox=VOX):
    k, shape = TOP[kind], SHAPE[build]
    thin = {"man": 1.0, "woman": 0.92, "teen": 0.92, "kid": 0.94}[build]
    arm = [(u, r * thin) for u, r in k["arm"]]
    end = arm[-1][0]
    parts = [trunk_of(k["ease"], k["hem"] - 0.060, 1.45, shape)]
    neck = NECK + Vector((0, 0, SNUG.get(kind, 0.0)))
    hems = [(neck, NECK_N, 0.125), ((0, -0.07, k["hem"]), (0, 0, -1), 0.6)]
    for q in "RL":
        parts.append(tube_of("arm", q, [*arm, (end + 0.22, arm[-1][1])], back=((0.1, 0.0), (0.4, 0.006)) if end < 1 else ((0, 0.0),)))
        at, d, _r = along("arm", q, end)
        hems.append((at, d, 0.13))
    s = fuse(parts, vox, 12)
    s.neck = neck
    trim(s, hems, vox, thick=0.0026 if k["cloth"] in ("jersey", "stretch") else 0.0042)
    weigh(s, 40, skirt=k.get("skirt"), shape=shape, ease=k["ease"], vox=vox)
    mids = interp(TRUNK, s.x[:, 2])
    s.at["sa"] = np.where(s.arm < 0.3, s.x[:, 1] - (mids[:, 1] + mids[:, 2]) / 2, 1.0)
    s.at["sb"] = np.where(s.arm < 0.9, _armhole(s), 1.0)
    if k["cloth"] == "down":
        quilt(s)
    rumple(s, {"stretch": 0.40, "fleece": 1.25, "shell": 1.15, "down": 0.35, "wool": 1.15}.get(k["cloth"], 1.0), vox, cuff=k["cuff"])
    turns(s, k.get("rib"))
    if kind == "dress_skate":                                                      # váy xoè thành múi mềm
        th = np.arctan2(s.x[:, 0], -(s.x[:, 1] + 0.07))
        wave = np.sin(th * 13 + 1.2 * np.sin(th * 3)) * 0.020 * st((0.86 - s.x[:, 2]) / 0.20)
        s.x += s.normals() * wave[:, None]
    return s, k


def quilt(s):
    """Áo phao: từng múi bông phồng, đường chần lõm."""
    x, z = s.x, s.x[:, 2]
    c = np.where(s.arm < 0.5, z / 0.062, 0)
    for q, sg in (("R", -1), ("L", 1)):
        t1, t2, _th, _d = limb_at(x, "arm", q)
        c = np.where((s.arm >= 0.5) & (x[:, 0] * sg > 0), np.where(t2 > 0, t2 + 0.273, t1) / 0.060, c)
    f = np.abs(np.sin(c * math.pi))
    s.x = x + s.normals() * ((f ** 0.6 - 0.62) * 0.012 * st((s.at["edge"] - 0.004) / 0.02) * (np.abs(x[:, 0]) > 0.0))[:, None]
    s.x += s.normals() * (noise(x * (30, 30, 14)) * 0.0045 * f)[:, None]


def turns(s, rib):
    """Bo len dệt gân: thuộc tính `turn` đếm số gân quanh cổ tay, cổ chân, gấu; bề mặt ô bo thuộc vật liệu 1."""
    if not rib:
        return
    x, turn = s.x, np.arctan2(s.x[:, 0], s.x[:, 1] + 0.08) / math.tau * 150
    for q, sg in (("R", -1), ("L", 1)):
        for kind, n in (("arm", 46), ("leg", 52)):
            t1, _t2, th, _d = limb_at(x, kind, q)
            on = (x[:, 0] * sg > 0) & ((s.arm > 0.5) if kind == "arm" else (s.arm < 0.5) & (x[:, 2] < 0.6))
            turn = np.where(on & (t1 > 0), th / math.tau * n, turn)
    s.at["turn"] = turn
    low = (s.at["edge"] < rib) & (np.abs(x[:, 2] - 1.38) > 0.09)
    s.slot = [1 if all(low[i] for i in f) else 0 for f in s.faces]
    s.x = x - s.normals() * (0.0030 * st((rib + 0.004 - s.at["edge"]) / 0.012) * (np.abs(x[:, 2] - 1.38) > 0.09))[:, None]


def _armhole(s):
    """Khoảng cách có dấu tới đường tra tay áo (vòng nách)."""
    out = np.ones(len(s.x))
    for q, sg in (("R", -1), ("L", 1)):
        t1, _t2, _th, _d = limb_at(s.x, "arm", q)
        on = (s.x[:, 0] * sg > 0.138) & (s.x[:, 2] > 1.17)
        out = np.where(on, t1 - 0.012, out)
    return out


def bottom(kind, build="man", vox=VOX):
    k, shape = BOTTOM[kind], SHAPE[build]
    thin = {"man": 1.0, "woman": 0.97, "teen": 0.92, "kid": 0.95}[build]
    leg = [(u, r * thin) for u, r in k["leg"]]
    end = leg[-1][0]
    parts, hems = [trunk_of(k["ease"], 0.715, WAIST + 0.03, shape, power=2.2)], [((0, -0.07, WAIST), (0, 0, 1), 0.4)]
    for q in "RL":
        parts.append(tube_of("leg", q, [*leg, (end + 0.16, leg[-1][1])], back=((0.1, 0.0), (0.4, 0.011), (0.7, 0.015)) if end < 1 else ((0, 0.0),)))
        at, d, _r = along("leg", q, end)
        hems.append((at, d, 0.16))
    s = fuse(parts, vox, 16)
    trim(s, hems, vox, thick=0.0026)
    weigh(s, 60, shape=shape, ease=k["ease"], vox=vox)
    sa, fade = np.ones(len(s.x)), np.zeros(len(s.x))
    for q, sg in (("R", -1), ("L", 1)):
        t1, t2, th, d = limb_at(s.x, "leg", q)
        on = s.x[:, 0] * sg >= 0
        sa = np.where(on, d * np.sin(th - 0.12), sa)
        fade = np.where(on, np.clip(-np.sin(th), 0, 1) * (np.exp(-((t2 + 0.20) / 0.13) ** 2) + 0.6 * np.exp(-(t2 / 0.08) ** 2)), fade)
    s.at["sa"], s.at["fade"] = sa, fade
    s.at["sb"] = np.where(s.x[:, 2] > 0.70, s.x[:, 0], 1.0)
    rumple(s, {"stretch": 0.30, "denim": 1.15, "fleece": 1.2}.get(k["cloth"], 1.0), vox, seed=3.0, cuff=k["cuff"], torso=0.35)
    turns(s, k.get("rib"))
    return s, k


# ================================================================ dải, dây, mảnh đắp
def cord(pts, r, n=6, closed=False):
    """Dây tròn qua các điểm → (đỉnh, mặt). r là số hoặc danh sách theo điểm."""
    p = [Vector(v) for v in pts]
    rs = r if isinstance(r, (list, tuple, np.ndarray)) else [r] * len(p)
    rings, nor = [], None
    for i, c in enumerate(p):
        d = (p[(i + 1) % len(p)] - p[i - 1]) if closed else (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])
        d.normalize()
        nor = (nor - d * nor.dot(d)).normalized() if nor else d.orthogonal().normalized()
        side = d.cross(nor)
        rings.append([c + (nor * math.cos(t) + side * math.sin(t)) * rs[i] for t in (math.tau * k / n for k in range(n))])
    if closed:
        rings.append(rings[0])
    return loft(rings, cap=not closed)


def strap(pts, ups, wide, thick, closed=False):
    """Dải dẹt (quai, viền, khoá kéo): ups = pháp tuyến mặt ngoài tại từng điểm."""
    p, rings = [Vector(v) for v in pts], []
    ws = wide if isinstance(wide, (list, tuple, np.ndarray)) else [wide] * len(p)
    for i, c in enumerate(p):
        d = ((p[(i + 1) % len(p)] - p[i - 1]) if closed else (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])).normalized()
        up = Vector(ups[i])
        up = (up - d * up.dot(d)).normalized()
        side = d.cross(up)
        w, t = ws[i] / 2, thick / 2
        rings.append([c + side * (w * a) + up * (t * b) for a, b in ((-1, -0.5), (-0.8, 1), (0, 1.15), (0.8, 1), (1, -0.5), (0.8, -1), (-0.8, -1))])
    if closed:
        rings.append(rings[0])
    return loft(rings, cap=not closed)


def smooth_path(pts, n=40, closed=False):
    """Đường cong Catmull-Rom qua các mốc."""
    p = [np.array(v, float) for v in pts]
    m = len(p) if closed else len(p) - 1
    out = []
    for i in range(m):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2)) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)])
        for t in np.linspace(0, 1, max(2, n // m), endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    return np.array(out if closed else [*out, p[-1]])


def cast(tree, pts, d, back=0.3, off=0.0):
    """Chiếu điểm lên mặt vải theo hướng d (từ xa `back` mét) → [(điểm, pháp tuyến)]."""
    out, d = [], Vector(d).normalized()
    for p in pts:
        hit, no, _i, _d = tree.ray_cast(Vector(p) - d * back, d)
        if hit is None:
            hit, no, _i, _d = tree.find_nearest(Vector(p))
        no = -no if no.dot(d) > 0 else no
        out.append((hit + no * off, no))
    return out


def patch(s, sides, back=False, off=0.0035, soft=0.012, slot=0):
    """Túi, miếng đắp: cắt bản sao mặt vải theo đa giác lồi (x, z) nhìn từ trước hoặc sau rồi nhấc lên `off`; mép ôm xuống vải."""
    bm = s.bm()
    bm.normal_update()
    want = 1 if back else -1
    lo, hi = np.min(sides, 0) - 0.04, np.max(sides, 0) + 0.04
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y * want < 0.05 or not (lo[0] < (c := f.calc_center_median()).x < hi[0] and lo[1] < c.z < hi[1])], context="FACES")
    mid = np.mean(sides, 0)
    for a, b in zip(sides, sides[1:] + sides[:1], strict=True):
        n = Vector((b[1] - a[1], 0, a[0] - b[0])).normalized()
        if n.dot(Vector((mid[0] - a[0], 0, mid[1] - a[1]))) > 0:
            n = -n
        at = Vector((a[0], 0, a[1]))
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=at, plane_no=n, dist=0.001)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - at).dot(n) > 0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    o = Sheet([], [])
    o.take_bm(bm)
    no, gap = o.normals(), np.full(len(o.x), 1.0)
    for a, b in zip(sides, sides[1:] + sides[:1], strict=True):
        e = np.array([b[0] - a[0], b[1] - a[1]])
        e /= np.linalg.norm(e)
        gap = np.minimum(gap, np.abs((o.x[:, 0] - a[0]) * e[1] - (o.x[:, 2] - a[1]) * e[0]))
    o.x = o.x + no * (0.0012 + off * st(gap / soft))[:, None]
    ride(o, s)
    o.slot, o.at = [slot] * len(o.faces), {"edge": np.where(gap < 0.03, gap + 0.012, 1.0)}
    return o


def neck_loop(s, n=72):
    """Đường viền cổ áo sau khi cắt: n điểm theo góc, bắt đầu từ chính giữa phía trước, đi về bên trái cơ thể."""
    NECK = getattr(s, "neck", globals()["NECK"])                                    # noqa: N806
    c = s.x[(np.abs((s.x - np.array(NECK)) @ np.array(NECK_N)) < 0.003) & (np.linalg.norm(s.x[:, :2] - np.array(NECK)[:2], axis=1) < 0.125)]
    mid = c.mean(0)
    th, r = np.arctan2(c[:, 0] - mid[0], -(c[:, 1] - mid[1])), np.linalg.norm(c[:, :2] - mid[:2], axis=1)
    want, order = np.linspace(0, math.tau, n, endpoint=False), np.argsort(th)
    rr = np.interp((want + math.pi) % math.tau - math.pi, th[order], r[order], period=math.tau)
    for _ in range(8):
        rr = (np.roll(rr, 1) + 2 * rr + np.roll(rr, -1)) / 4
    x, y = mid[0] + np.sin(want) * rr, mid[1] - np.cos(want) * rr
    z = NECK.z - (x * NECK_N.x + (y - NECK.y) * NECK_N.y) / NECK_N.z
    return np.c_[x, y, z], np.c_[np.sin(want), -np.cos(want), 0 * want]


def collar(s, profile, slot, gap=0.0, point=0.0, hug=None):
    """Cổ áo quét quanh đường viền cổ: profile = [(ra ngoài, lên)] mét, thứ tự đi vòng kín. gap = góc hở phía trước (rad). point = độ dài thêm của hai mũi lá cổ phía trước; lá cổ luôn nằm trên mặt áo. hug: chân cổ ngả vào, cách da cổ chừng ấy mét."""
    p, out = neck_loop(s)
    n = len(p)
    ks = sorted((k if k <= n // 2 else k - n for k in range(n) if min(k, n - k) / n * math.tau >= gap / 2), key=lambda k: k % n)
    lean = np.zeros(n)
    if hug is not None:                                                            # khoảng từ đường tra cổ tới da cổ, theo từng hướng
        c = np.array((0, -0.061))
        d = out[:, :2]
        skin_ = c + d / np.sqrt((d[:, 0] / 0.0650) ** 2 + (d[:, 1] / 0.0545) ** 2)[:, None]
        lean = np.clip(((p[:, :2] - skin_) * d).sum(1) - hug, 0, 0.030)
    tall = max(u for _o, u in profile)
    rings = [[Vector(p[k] + out[k] * (o - lean[k] * min(1.0, max(0.0, u / tall))) + np.array((0, 0, 1)) * u) for o, u in profile] for k in ks]
    o = Sheet(*(loft([*rings, rings[0]], cap=False) if gap == 0 else loft(rings)), slot)
    if point:
        far = np.array([min(k % n, n - k % n) / n * math.tau for k in [*ks, *ks[:0]]])
        leaf = np.clip((np.array([q[0] for q in profile]) - 0.001) / 0.010, 0, 1)
        k = (st((0.95 - far) / 0.75)[:, None] * leaf).ravel()
        o.x += np.c_[0 * k, -0.35 * k, -0.95 * k] * point
        tree = s.tree()
        for i in np.nonzero(np.tile(leaf, len(ks)) > 0.05)[0]:
            h, no, _i, _d = tree.find_nearest(Vector(o.x[i]))
            deep_ = 0.0016 + 0.0012 * (i % len(profile) in (5, 6)) - (Vector(o.x[i]) - h).dot(no)
            if 0 < deep_ < 0.03:
                o.x[i] += np.array(no) * deep_
    o.at = {"edge": np.ones(len(o.x)), "turn": np.repeat(np.arange(len(o.x) // len(profile)) * 1.6, len(profile))}
    return s.join(firm(o, "chest"))


def firm(s, bone):
    s.W = np.zeros((len(s.x), len(BONE)))
    s.W[:, IX[bone]] = 1
    return s


def zipper(s, z0, z1, slot):
    """Khoá kéo giữa ngực: băng vải, dải răng kim loại, con trượt có tay kéo."""
    p = np.array([h for h, _n in cast(s.tree(), [(0, -0.1, z) for z in np.linspace(z0, z1, 60)], (0, 1, 0), off=0.0010)])
    for _ in range(40):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    ups = [(0, -1, 0.0)] * len(p)
    s.join(ride(Sheet(*strap(p, ups, 0.022, 0.0026), slot), s))
    s.join(ride(Sheet(*strap(p + np.array((0, -0.0014, 0)), ups, 0.0055, 0.0026), slot + 1), s))
    top_ = p[-1] + np.array((0, -0.004, -0.012))
    for rows, dy in ((((-0.012, 0.002, 0.003), (-0.010, 0.0046, 0.003), (0.004, 0.0052, 0.003), (0.007, 0.003, 0.003)), 0), (((-0.034, 0.0015, 0.001), (-0.032, 0.0030, 0.001), (-0.010, 0.0024, 0.001)), -0.003)):
        s.join(ride(Sheet(*loft([hoop(Vector(top_ + np.array((0, dy, dz))), (0, 0, 1), w, h, 10, 3) for dz, w, h in rows]), slot + 1), s))


def button(at, no, r=0.0058, slot=1):
    d = Vector(no).normalized()
    return Sheet(*loft([hoop(Vector(at) + d * h, d, w, w, 14) for h, w in ((0, r * 0.9), (0.0012, r), (0.0022, r), (0.0026, r * 0.82), (0.0018, r * 0.6), (0.0018, r * 0.1))]), slot)


METAL = ("metal", (0.55, 0.54, 0.52), {"rough": 0.28, "metal": 1.0})
LACE = ("lacing", (0.75, 0.74, 0.70), {"rough": 0.8})
HORN = ("button", (0.14, 0.11, 0.09), {"rough": 0.3, "coat": 0.5})


def solid(spec):
    n, c, kw = spec
    return R.solid(n, c, **kw)


def strings(s, z0, z1, slot, xs=(-0.032, 0.030), r=0.0025):
    """Dây rút buông xuống, đầu bọc nhựa."""
    for x in xs:
        hit = cast(s.tree(), [(x * (1 + 0.15 * i / 13) + 0.003 * math.sin(i * 0.9), -0.1, z) for i, z in enumerate(np.linspace(z0, z1 + x * 0.3, 14))], (0, 1, 0), off=r * 1.7)
        s.join(ride(Sheet(*cord([h for h, _ in hit], [r] * 12 + [r * 1.4] * 2), slot), s))


STAND = [(0.004, -0.008), (0.0065, 0.010), (0.0045, 0.040), (0.001, 0.052), (-0.004, 0.049), (-0.0025, 0.020), (-0.004, -0.006)]
CREW = [(0.0040, -0.007), (0.0045, 0.002), (0.0012, 0.0090), (-0.0028, 0.0115), (-0.0055, 0.0090), (-0.0040, 0.0), (-0.0020, -0.010)]
SHIRT = [(-0.0020, -0.008), (-0.0055, 0.013), (-0.0072, 0.0245), (-0.0050, 0.0285), (0.0002, 0.0265), (0.0060, 0.0100), (0.0125, -0.0085), (0.0108, -0.0098), (0.0040, 0.0070), (-0.0025, 0.0180)]     # cổ sơ mi: chân cổ ôm cổ, lá cổ gập sát
FOLD = [(-0.003, -0.008), (-0.002, 0.018), (0.003, 0.027), (0.012, 0.024), (0.026, 0.002), (0.037, -0.020), (0.0345, -0.022), (0.021, 0.0), (0.008, 0.012), (0.001, 0.0)]


def make_top(kind, build, vox=VOX, trim_=True):
    """Áo hoàn chỉnh: thân + chi tiết (cổ, mũ trùm, khoá, túi, nút)."""
    s, k = top(kind, build, vox)
    arm0, base = s.arm, (0.05, 0.16, 0.22)
    mats = [fabric(kind, base, k["cloth"], accent=(0.72, 0.74, 0.76) if kind == "blazer" else None), fabric(f"{kind}_rib", base, "rib"), solid(LACE if kind == "hoodie" else METAL if kind in ("jacket", "halfzip", "puffer", "parka") else HORN), fabric(f"{kind}_tape", (0.02, 0.02, 0.022), "twill"), solid(METAL)]
    if kind == "blazer":                                                           # áo vét: khoảng chữ V lộ sơ mi, ve áo gập hai bên
        z, x = s.x[:, 2], np.abs(s.x[:, 0])
        s.at["mark"] = np.minimum(half((z - 1.095) * 0.21 - x), (s.x[:, 1] < -0.10) * 1.0) * (s.arm < 0.5)
    hem(s)
    s.arm = np.concatenate([arm0, s.W[len(arm0):, [IX[n + q] for n in ("arm", "fore") for q in "RL"]].sum(1)])
    if kind in ("tee", "longsleeve", "tank_covered", "sweater"):
        collar(s, [(o * 1.3, u * 1.8) for o, u in CREW] if kind == "sweater" else [(o, u * 1.25) for o, u in CREW], 1, hug=0.0095)     # bo cổ ôm sát cổ, không hở khoảng đen
    if kind == "dress_skate":
        collar(s, [(o * 0.8, u * 1.7) for o, u in CREW], 0)
    if kind in ("parka", "raincoat"):
        hood(s)
    if kind == "hoodie":
        s.join(patch(s, [(-0.115, 0.880), (0.115, 0.880), (0.115, 0.935), (0.068, 1.035), (-0.068, 1.035), (-0.115, 0.935)], off=0.007))
        hood(s)
        if trim_:
            strings(s, 1.335, 1.205, 2)
    if kind in ("jacket", "puffer", "halfzip"):
        puff = 1.6 if kind == "puffer" else 1.0
        collar(s, [(o * puff, u * (1.1 if puff > 1 else 0.9)) for o, u in STAND], 0, gap=0.10)
        if trim_:
            zipper(s, 1.165 if kind == "halfzip" else 0.822, 1.352, 3)
    if kind == "parka" and trim_:
        zipper(s, 0.715, 1.345, 3)
        for x in (-1, 1):
            for z0, z1, off in ((0.775, 0.900, 0.006), (0.885, 0.925, 0.010)):
                s.join(patch(s, [(x * 0.052, z0), (x * 0.158, z0), (x * 0.158, z1), (x * 0.052, z1)], off=off, soft=0.005))
        strings(s, 1.325, 1.215, 2)
    if kind == "shirt_rolled":                                                     # tay áo xắn hai vòng
        for q in "RL":
            for u0, u1, r in ((0.90, 1.105, 0.0655), (0.985, 1.112, 0.0685)):
                rings = [hoop(*along("arm", q, u)[:2], r + k, r + k, 32) for u, k in ((u0, -0.004), (u0 + 0.01, 0.0), (u1 - 0.02, 0.0012), (u1, -0.0015), (u1 - 0.01, -0.006))]
                s.join(ride(Sheet(*loft(rings, cap=False)), s))
    if kind in ("jacket", "puffer") and trim_:
        for x in (-1, 1):
            s.join(patch(s, [(x * 0.060, 0.90), (x * 0.076, 0.895), (x * 0.115, 1.02), (x * 0.099, 1.025)], off=0.0045, soft=0.006))
    if kind == "polo":
        s.join(patch(s, [(-0.015, 1.215), (0.015, 1.215), (0.015, 1.385), (-0.015, 1.385)], off=0.0022, soft=0.003))
        collar(s, SHIRT, 0, gap=0.24, point=0.014, hug=0.006)
        buttons(s, (1.345, 1.300, 1.250), 0.0, 0.0055)
    if kind == "blazer":
        n = len(s.x)
        for x in (-1, 1):
            s.join(patch(s, [(x * 0.004, 1.095), (x * 0.044, 1.170), (x * 0.092, 1.285), (x * 0.072, 1.305), (x * 0.086, 1.340), (x * 0.060, 1.375), (x * 0.052, 1.335)], off=0.0050, soft=0.003))
            s.join(patch(s, [(x * 0.070, 0.875), (x * 0.150, 0.885), (x * 0.150, 0.925), (x * 0.070, 0.915)], off=0.0040, soft=0.003))
        s.at["mark"][n:] = 0.0
        collar(s, SHIRT, 0, gap=0.16, point=0.020, hug=0.005)
        buttons(s, (1.065, 0.965), 0.006, 0.0080)
    if kind in ("coat", "overshirt", "shirt", "shirt_rolled", "raincoat"):
        low = {"coat": 0.535, "raincoat": 0.615, "overshirt": 0.800}.get(kind, 0.90)
        s.join(patch(s, [(-0.006, low), (0.030, low), (0.030, 1.33), (-0.006, 1.33)], off=0.0028, soft=0.003))
        for x in (-1, 1) if trim_ else ():
            if kind in ("coat", "raincoat"):
                s.join(patch(s, [(x * 0.055, 0.735), (x * 0.165, 0.735), (x * 0.165, 0.885), (x * 0.055, 0.885)], off=0.0040, soft=0.004))
            if kind == "overshirt" or (x > 0 and kind != "raincoat"):
                s.join(patch(s, [(x * 0.045, 1.110), (x * 0.0875, 1.098), (x * 0.130, 1.110), (x * 0.130, 1.215), (x * 0.045, 1.215)], off=0.0034, soft=0.004))
            if kind == "overshirt":
                s.join(patch(s, [(x * 0.042, 1.188), (x * 0.0875, 1.176), (x * 0.133, 1.188), (x * 0.133, 1.222), (x * 0.042, 1.222)], off=0.0070, soft=0.004))
        if kind != "raincoat":
            collar(s, [(o * 0.78, u * 0.90) for o, u in FOLD] if "shirt" not in kind or kind == "overshirt" else SHIRT, 0, gap=0.30 if "shirt" not in kind or kind == "overshirt" else 0.12, point=0.012 if "shirt" not in kind or kind == "overshirt" else 0.020, hug=0.005 if "shirt" in kind and kind != "overshirt" else None)
        buttons(s, np.linspace(1.30, low + (0.125 if low < 0.7 else 0.04), 6), 0.012, 0.0075 if low < 0.88 else 0.0052)
    s.arm = np.concatenate([s.arm, np.zeros(len(s.x) - len(s.arm))])
    return s, mats


def buttons(s, zs, x, r):
    for z in zs:
        h, no = cast(s.tree(), [(x, -0.1, z)], (0, 1, 0), off=0.0003)[0]
        s.join(ride(button(h, no, r, slot=2), s))


def hood(s):
    """Mũ trùm buông sau gáy: bao vải mềm vòng quanh cổ, dày dần ra sau lưng."""
    p, out = neck_loop(s, 48)
    rings = []
    for i in range(3, 46):
        b = float(st((min(i, 48 - i) / 48 * math.tau - 0.7) / 1.9))                                       # 0 ở trước cổ, 1 sau gáy
        w, h = 0.010 + 0.030 * b, 0.010 + 0.024 * b
        c = p[i] + out[i] * (0.004 + 0.036 * b) + np.array((0, 0.018 * b, 0.006 - 0.012 * b))
        ring = []
        for j in range(16):
            t = math.tau * j / 16
            v = c + out[i] * math.cos(t) * w * (1 + 0.35 * b * max(0, math.sin(t))) + np.array((0, 0, 1)) * math.sin(t) * h
            ring.append(Vector(v - np.array((0, 0, 0.055 * b * b * max(0, math.cos(t)) * max(0, -math.sin(t) * 0.8 + 0.5)))))
        rings.append(ring)
    q = fuse([loft(rings)], 0.0060, 5)
    q.x += q.normals() * (ridge(q.x * (16, 16, 20)) * 0.0055 + ridge(q.x * (34, 34, 30)) * 0.002)[:, None]
    s.join(firm(q, "chest"))


def make_bottom(kind, build, vox=VOX, trim_=True):
    s, k = bottom(kind, build, vox)
    base = (0.05, 0.055, 0.07)
    mats = [fabric(kind, base, k["cloth"], accent=(0.42, 0.22, 0.06) if kind == "jeans" else None), fabric(f"{kind}_rib", base, "rib"), solid(LACE)]
    hem(s)
    if kind in ("jeans", "trousers", "slim") and trim_:
        for x in (-1, 1):
            s.join(patch(s, [(x * 0.040, 0.845), (x * 0.125, 0.845), (x * 0.122, 0.775), (x * 0.083, 0.752), (x * 0.044, 0.775)], back=True, off=0.0028, soft=0.004))
    if kind in ("shorts", "joggers") and trim_:
        strings(s, 0.880, 0.770, 2, xs=(-0.012, 0.014), r=0.0021)
    s.arm = np.zeros(len(s.x))
    return s, mats
