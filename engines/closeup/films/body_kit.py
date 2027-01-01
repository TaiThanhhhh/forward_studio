"""Đồ nghề "bên trong cơ thể" dùng chung cho mọi phim: lòng mạch, hồng cầu, van tĩnh mạch, tim thật, động mạch cảnh, thân não, tiểu động mạch.

Hình khối lấy từ giải phẫu: lưới BodyParts3D cho tim, mạch vành, thân não; phần không có lưới (van, xoang cảnh, dây thần kinh) dựng theo hình dạng thật.
Mọi hàm nhận S (Stage); chuyển động là hàm của khung phim nên dựng lại khung nào cũng ra đúng hình đó."""
import math

import anatomy as A
import bmesh
import bpy
import inner
import numpy as np
import props as Q
import rig as R
import tunnel as T
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree

TAU = math.tau
FPS = 30.0


def sm(x, a=0.0, b=1.0):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def s1(x, a=0.0, b=1.0):
    return float(sm(x, a, b))


def math_(nt, op, a, b=None, c=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def attr(nt, name, out="Fac"):
    n = nt.nodes.new("ShaderNodeAttribute")
    n.attribute_name = name
    return n.outputs[out]


def value(S, nt, fn):
    """Nút số chạy theo khung phim."""
    n = nt.nodes.new("ShaderNodeValue")
    if callable(fn):
        S.value(n.outputs[0], "default_value", fn)
    else:
        n.outputs[0].default_value = fn
    return n.outputs[0]


def shape(S, ob, name, co, fn):
    """Thêm một dáng thứ hai cho lưới; fn(khung) → 0..1."""
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name=name)
    k.data.foreach_set("co", np.asarray(co, np.float32).ravel())
    S.value(k, "value", fn)
    return k


def grid_faces(n, m, wrap=True):
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing="ij"))
    return np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], 1).tolist()


def mesh(name, co, faces, mat):
    return R.mesh_from(name, np.asarray(co, float).reshape(-1, 3).tolist(), faces, mat)


def slice_(ob, at, away, mat=None):
    """Cắt lưới bằng một mặt phẳng, bỏ phía `away` chỉ tới, bịt mặt cắt đúng tiết diện thật (ống rỗng vẫn rỗng)."""
    at, away = Vector(at), Vector(away).normalized()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    cut = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-6, plane_co=at, plane_no=away, clear_outer=True)["geom_cut"]
    edges = [e for e in cut if isinstance(e, bmesh.types.BMEdge)]
    if mat is not None and len(edges) > 2:
        x = away.orthogonal().normalized()
        y = away.cross(x)
        vs = list({v for e in edges for v in e.verts})
        no = {v: i for i, v in enumerate(vs)}
        flat = [Vector(((v.co - at).dot(x), (v.co - at).dot(y))) for v in vs]
        seg = np.array([(*flat[no[e.verts[0]]], *flat[no[e.verts[1]]]) for e in edges])
        vo, _e, fo, *_ = delaunay_2d_cdt(flat, [(no[e.verts[0]], no[e.verts[1]]) for e in edges], [], 0, 1e-7)
        v3 = [bm.verts.new(at + x * q.x + y * q.y) for q in vo]
        ob.data.materials.append(mat)
        slot = len(ob.data.materials) - 1
        for f in fo:
            c = sum((vo[i] for i in f), Vector((0, 0))) / len(f)
            up = (seg[:, 1] > c.y) != (seg[:, 3] > c.y)
            hit = seg[:, 0] + (c.y - seg[:, 1]) / np.where(up, seg[:, 3] - seg[:, 1], 1) * (seg[:, 2] - seg[:, 0]) > c.x
            if int((up & hit).sum()) % 2:
                q = bm.faces.new([v3[i] for i in f])
                q.material_index, q.smooth = slot, False
                if q.normal.dot(away) < 0:
                    q.normal_flip()
        bmesh.ops.delete(bm, geom=[v for v in v3 if not v.link_faces], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def eye(S):
    """Vị trí máy quay ở khung phim g (góc nằm trong sân khấu này), để vật nhỏ tránh đâm vào ống kính."""
    cams = [c["keys"] for c in sorted(S.spec.get("cams") or [], key=lambda c: c["keys"][0]["f"]) if c["stage"] == S.name]
    cams = [k for k in cams if not any(isinstance(q["pos"][0], str) for q in k)]

    def fn(g):
        k = next((k for k in reversed(cams) if k[0]["f"] <= g + 0.5), cams[0] if cams else None)
        if not k:
            return None
        fs = [q["f"] for q in k]
        return Vector([np.interp(g, fs, [q["pos"][i] for q in k]) for i in range(3)])
    return fn


# ================================================================ vật liệu
def lumen_mat(name, dark, light, *, cell=26.0, bump=0.55, dist=0.006, wet=0.85, rough=0.30, sss_scale=0.03):
    """Mặt trong mạch máu: lát tế bào nội mô thuôn dọc dòng chảy, có nếp dọc và lớp ướt. Đọc `fib`."""
    m, nt, p = R._nodes(Q.tagged(name))
    v = attr(nt, "fib", "Vector")
    edge, tint = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeTexVoronoi")
    edge.feature = "DISTANCE_TO_EDGE"
    for n in (edge, tint):
        n.inputs["Scale"].default_value = cell
        nt.links.new(v, n.inputs["Vector"])
    body = math_(nt, "POWER", math_(nt, "MULTIPLY", edge.outputs["Distance"], 3.2, clamp=True), 0.55)
    broad = R._noise(nt, v, cell * 0.16, 4, 0.55)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tint.outputs["Color"], sep.inputs[0])
    tone = math_(nt, "ADD", math_(nt, "MULTIPLY", broad, 0.75), math_(nt, "ADD", math_(nt, "MULTIPLY", sep.outputs[0], 0.16), math_(nt, "MULTIPLY", body, 0.12)))
    nt.links.new(R._ramp(nt, tone, [(0.34, dark), (0.78, light)]), p.inputs["Base Color"])
    high = math_(nt, "ADD", body, math_(nt, "MULTIPLY", broad, 1.4))
    R._bump(nt, p, high, bump, dist)
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = rough, wet, 0.10
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.5, sss_scale
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.28, 0.16)
    return m


def red_mat(name="rbc", color=(0.50, 0.012, 0.010), light=(0.80, 0.055, 0.030)):
    """Hồng cầu: đỏ đậm ở vành dày, sáng hơn ở lõm giữa, da mờ ướt."""
    return R.flesh(Q.tagged(name), color, light, scale=9, bump=0.10, dist=0.003, rough=0.30, wet=0.55, sss=0.55, sss_scale=0.02, radius=(1.0, 0.16, 0.08))


def myo_mat():
    """Cơ tim: thớ xoắn, mỡ vàng bám dọc rãnh mạch vành (thuộc tính `fat`), mặt cắt sẫm hơn."""
    m = R.flesh(Q.tagged("myo"), (0.20, 0.018, 0.014), (0.46, 0.070, 0.048), fiber=(0.6, 0.5, 1), scale=70, bump=0.40, dist=0.0015, rough=0.34, wet=0.62, sss=0.45, sss_scale=0.004)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    lump = R._noise(nt, R._coords(nt), 190, 3, 0.5)
    fac = math_(nt, "MULTIPLY", attr(nt, "fat"), math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", lump, 0.24), 2.6, clamp=True), clamp=True)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(fac, mix.inputs[0])
    nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (0.86, 0.56, 0.20, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m


def nerve_mat(S, name, hot=(1.0, 0.52, 0.12), *, beat=None, amp=6.0, idle=0.0, spread=1.0, tail=9.0, base=((0.62, 0.44, 0.22), (0.95, 0.82, 0.54))):
    """Dây thần kinh màu ngà; xung sáng chạy từ u = 0 tới u = 1. beat(khung) = số xung đã phát (tăng dần), amp(khung) = độ sáng."""
    m = R.flesh(Q.tagged(name), *base, scale=40, bump=0.25, dist=0.003, rough=0.34, wet=0.75, sss=0.5, sss_scale=0.010, radius=(1.0, 0.6, 0.3))
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    if beat:
        ph = math_(nt, "FRACT", math_(nt, "SUBTRACT", value(S, nt, beat), math_(nt, "MULTIPLY", attr(nt, "u"), spread)))
        front = math_(nt, "SUBTRACT", 1.0, ph)                                     # 1 = đầu xung vừa tới
        wave = math_(nt, "MULTIPLY", math_(nt, "POWER", front, tail), math_(nt, "SUBTRACT", 1.0, math_(nt, "POWER", front, 160.0)))
        nt.links.new(math_(nt, "ADD", math_(nt, "MULTIPLY", wave, value(S, nt, amp)), idle), p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (*hot, 1)
    return m


# ================================================================ lòng mạch và máu
def wall(name, pts, radius, mat, *, ring=72, stretch=0.34, seed=3, folds=0.0):
    """Thành mạch theo đường pts. radius(u, góc). Mặt trong lượn nhẹ tự nhiên; `fib` để lát tế bào nội mô."""
    g = T.bumps(R.rng(seed), 0.10, 7)
    rad = radius if callable(radius) else (lambda u, a: radius)
    full = lambda u, a: rad(u, a) * g(u, a) * (1 + folds * np.sin(9 * a + 2.5 * np.sin(5 * u)))   # noqa: E731
    ob = T.pipe(name, pts, full, mat, ring=ring)
    p = np.asarray(pts, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, a = np.linspace(0, 1, len(p))[:, None], np.linspace(0, TAU, ring, endpoint=False)[None]
    r = np.broadcast_to(full(u, a), (len(p), ring))
    inner.write(ob, "fib", np.stack([far[:, None] * stretch * np.ones((1, ring)), np.cos(a) * r, np.sin(a) * r], -1), "FLOAT_VECTOR")
    return ob


def rbc(name, mat, r=1.0, n=32):
    """Hồng cầu thật: đĩa lõm hai mặt, vành dày, giữa mỏng (tỉ lệ 7.5 : 2.4 : 1 µm)."""
    x = np.concatenate([np.linspace(0, 0.9, 12), [0.95, 0.985, 1.0]])
    z = 0.5 * np.sqrt(np.clip(1 - x ** 2, 0, 1)) * (0.26 + 2.0 * x ** 2 - 1.12 * x ** 4)   # công thức Evans–Fung
    prof = [(a, b) for a, b in zip(x, z, strict=True)] + [(a, -b) for a, b in zip(x[-2::-1], z[-2::-1], strict=True)]
    k = Q.Kit().lathe([(a * r, b * r) for a, b in prof], mat, n=n)
    return k.mesh(name)


def white(name, mat, r=1.0):
    """Bạch cầu: to hơn hồng cầu, mặt gai mềm."""
    ob = R.ball((0, 0, 0), r, mat, 48)
    bpy.context.view_layer.update()
    R.displace(ob, 0.30 * r, 0.75 * r, depth=5)
    ob.name = name
    return ob


def frames_of(pts):
    p = np.asarray(pts, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    ref = np.array([0.0, 0, 1]) if abs(t[:, 2]).max() < 0.9 else np.array([0.0, 1, 0])
    side = np.cross(t, ref)
    side /= np.linalg.norm(side, axis=1)[:, None]
    return p, far / far[-1], far[-1], side, np.cross(side, t)


def blood(S, pts, radius, travel, *, n=170, r=0.040, seed=5, name="blood", mat=None, fill=0.80, pale=3, narrow=None, keep=None, tumble=1.0, clear=0.20, lane=None):
    """Hồng cầu trôi trong lòng mạch: giữa dòng nhanh, sát thành chậm. travel(khung) = quãng đường (đơn vị cảnh) dòng giữa đã đi.

    narrow(khung) → hệ số thu hẹp lòng mạch; keep(khung) → 0..1 tỉ lệ số hồng cầu còn thấy (máu ít đi)."""
    rnd = np.random.RandomState(seed)
    p, us, length, side, up = frames_of(pts)
    rad = radius if callable(radius) else (lambda u: radius)
    me = rbc(Q.tagged(f"{name}_cell"), mat or red_mat(f"{name}_red"), 1.0)
    gold = (math.sqrt(5) - 1) / 2
    obs, lens = [], eye(S)
    near = lambda c, g: 1.0 if lens(g) is None else s1((Vector(c) - lens(g)).length, clear * 0.7, clear * 1.15)   # noqa: E731  hồng cầu không lao vào ống kính
    for i in range(n):
        q, a = math.sqrt((i + 0.5) / n) * fill, i * TAU * gold + rnd.uniform(-0.3, 0.3)
        u0, v = (i * gold * 1.7 + rnd.uniform(0, 0.02)) % 1.0, 1 - 0.72 * q ** 2
        ax, w, w0 = Vector(rnd.normal(size=3)).normalized(), rnd.uniform(0.5, 1.6) * tumble, rnd.uniform(0, TAU)
        size, rank = r * rnd.uniform(0.92, 1.06), rnd.uniform(0, 1)
        ob = Q.put(f"{name}_{i}", me)

        def move(g, q=q, a=a, u0=u0, v=v, ax=ax, w=w, w0=w0, size=size, rank=rank):
            d = travel(g)
            u = (u0 + d * v / length) % 1.0
            c = np.array([np.interp(u, us, p[:, j]) for j in range(3)])
            s_, t_ = (np.array([np.interp(u, us, f[:, j]) for j in range(3)]) for f in (side, up))
            b = a + 0.25 * math.sin(d * 1.3 + w0)
            tight = lane(c, g) if lane else 1.0                                    # van đang khép: hồng cầu phải len vào giữa hai lá
            k = rad(u) * q * (narrow(g) if narrow else 1.0) * tight
            vis = s1(u, 0.0, 0.03) * (1 - s1(u, 0.965, 0.995)) * s1(tight, 0.16, 0.42) * (1.0 if keep is None else 1 - s1(rank, keep(g) - 0.03, keep(g) + 0.03))
            pos = c + s_ * math.cos(b) * k + t_ * math.sin(b) * k
            return Matrix.Translation(pos) @ Matrix.Rotation(w0 + w * d * 1.6, 4, ax) @ Matrix.Scale(max(1e-4, size * vis * near(pos, g)), 4)
        S.move(ob, move, scale=True)
        obs.append(ob)
    if pale:
        wm = R.flesh(Q.tagged(f"{name}_white"), (0.66, 0.60, 0.55), (0.92, 0.88, 0.80), scale=12, bump=0.3, dist=0.004, rough=0.45, wet=0.4, sss_scale=0.02)
        for i in range(pale):
            ob = white(f"{name}_w{i}", wm, r * 1.55)
            q, a, u0 = rnd.uniform(0.45, 0.72), rnd.uniform(0, TAU), (i + rnd.uniform(0.2, 0.8)) / pale

            def roll(g, q=q, a=a, u0=u0):
                d = travel(g)
                u = (u0 + d * 0.45 / length) % 1.0
                c = np.array([np.interp(u, us, p[:, j]) for j in range(3)])
                s_, t_ = (np.array([np.interp(u, us, f[:, j]) for j in range(3)]) for f in (side, up))
                k = rad(u) * q * (narrow(g) if narrow else 1.0)
                vis = s1(u, 0.0, 0.03) * (1 - s1(u, 0.965, 0.995))
                pos = c + s_ * math.cos(a) * k + t_ * math.sin(a) * k
                return Matrix.Translation(pos) @ Matrix.Rotation(d * 2.0, 4, "X") @ Matrix.Scale(max(1e-4, vis * near(pos, g)), 4)
            S.move(ob, roll, scale=True)
            obs.append(ob)
    return obs


def valve(S, z, rad, open_fn, *, mat=None, name="valve", turn=0.0, height=None, at=(0, 0), front=None):
    """Van tĩnh mạch hai lá đúng hình thật: chân lá bám thành theo đường chữ U, mép tự do hướng về tim, sau lá là xoang phình.

    front = -0.06: bỏ nửa lá phía máy (y < 0) khi tĩnh mạch xẻ dọc. Dòng chảy đi lên +z. open_fn(khung) 1 = mở áp sát thành, 0 = hai mép chụm giữa lòng mạch, bụng lá đầy máu dội về."""
    h = height or rad * 1.55
    m = mat or R.flesh(Q.tagged(f"{name}_leaf"), (0.62, 0.36, 0.31), (0.93, 0.76, 0.66), scale=16, bump=0.22, dist=0.004, rough=0.28, wet=0.9, sss=0.75, sss_scale=0.05, radius=(1.0, 0.45, 0.30))
    n_t, n_s, out = 41, 25, []
    th, s = np.linspace(-1 if front is None else front, 1, n_t)[None], np.linspace(0, 1, n_s)[:, None]
    ang = th * math.pi / 2 * 0.995
    for sign in (-1, 1):
        foot_z = h * np.abs(th) ** 2.1

        def leaf(o, thick, th=th, ang=ang, foot_z=foot_z, sign=sign):
            """o: 0 khép … 1 mở; thick: mặt trong hay mặt ngoài của lá."""
            x0, y0 = np.cos(ang) * rad * 1.01, np.sin(ang) * rad * 1.01
            free = 0.030 * rad + np.cos(ang) * rad * (0.80 * o)
            top = h * (1.04 - 0.10 * (1 - th ** 2) * (1 - o) - 0.05 * (1 - th ** 2) * o)
            x = x0 + (free - x0) * (s ** (0.80 + 0.9 * o))
            sag = np.sin(math.pi * np.clip(s, 0, 1)) * (1 - th ** 2)
            z_ = foot_z + (top - foot_z) * s - 0.16 * h * sag * (1 - o)            # khép: bụng lá võng ngược dòng như chiếc túi
            x = x - 0.10 * rad * sag * (1 - o) + 0.03 * rad * np.sin(9 * th + 4 * s) * o * s
            y = y0 * (1 - 0.02 * s)
            return np.stack([sign * (x + thick * 0.022 * rad), y * np.ones_like(x), z + z_ * np.ones_like(x)], -1)

        def both(o, leaf=leaf):
            return np.concatenate([leaf(o, 0).reshape(-1, 3), leaf(o, 1).reshape(-1, 3)])
        f = grid_faces(n_s, n_t, False)
        k = n_s * n_t
        rim = [(k - n_t + j, k - n_t + j + 1, 2 * k - n_t + j + 1, 2 * k - n_t + j) for j in range(n_t - 1)]
        ob = mesh(Q.tagged(f"{name}{sign}"), both(0.0), [*f, *[(a + k, d + k, c + k, b + k) for a, b, c, d in f], *rim], m)
        rot = np.array(Matrix.Rotation(turn, 3, "Z"))
        ob.data.vertices.foreach_set("co", ((both(0.0) @ rot.T) + np.array([at[0], at[1], 0])).ravel())
        for q in (0.35, 0.7, 1.0):                                                 # ba dáng trung gian để lá đi theo đường cong chứ không trượt thẳng
            lo, hi = q - 0.35 if q < 1 else 0.7, {0.35: 0.7, 0.7: 1.0}.get(q)
            shape(S, ob, f"o{q}", (both(q) @ rot.T) + np.array([at[0], at[1], 0]), lambda g, q=q, lo=lo, hi=hi: max(0.0, min((open_fn(g) - lo) / (q - lo), 1.0 if hi is None else (hi - open_fn(g)) / (hi - q))))
        out.append(ob)
    return out


def split_vein(name, rad, z0, z1, mat, rim, out, *, thick=0.050, open_=0.10, n=160, ring=70, seed=4):
    """Tĩnh mạch xẻ dọc: bỏ nửa trước (−y) để thấy van, máu và bề dày thành. rad(z) = bán kính lòng mạch."""
    zs, g = np.linspace(z0, z1, n), T.bumps(R.rng(seed), 0.05, 6)
    a = np.linspace(-open_, math.pi + open_, ring)[None]
    r = np.array([rad(z) for z in zs])[:, None] * g(((zs - z0) / (z1 - z0))[:, None], a)
    lay = lambda q: np.stack([np.cos(a) * q, np.sin(a) * q, zs[:, None] + 0 * a], -1).reshape(-1, 3)   # noqa: E731
    f = grid_faces(n, ring, False)
    inner_ = mesh(Q.tagged(name), lay(r), f, mat)
    inner.write(inner_, "fib", lay(r)[:, [2, 0, 1]] * np.array([0.34, 1, 1]), "FLOAT_VECTOR")
    mesh(Q.tagged(f"{name}_out"), lay(r + thick), f, out)
    k = Q.Kit()
    for j in (0, ring - 1):                                                        # hai mép xẻ: ba lớp thành mạch
        side = [np.stack([np.cos(a[0, j]) * (r[:, j] + thick * q), np.sin(a[0, j]) * (r[:, j] + thick * q) - 0.012 * math.sin(math.pi * q), zs], -1) for q in np.linspace(0, 1, 6)]
        k.grid(np.stack(side, 1), rim)
    k.ob(Q.tagged(f"{name}_rim"))
    return inner_


# ================================================================ tim thật
HEART = Vector((0.022, -0.122, 1.226))                                             # tâm tim trong toạ độ cơ thể (mét)


def _heart_beat(co, kind):
    """Dáng co bóp: tâm thất vặn và siết quanh trục đáy – mỏm, tâm nhĩ bóp trước."""
    base, apex = np.array([-0.004, -0.004, 0.022]), np.array([0.040, -0.030, -0.046])
    ax = apex - base
    ln = np.linalg.norm(ax)
    ax /= ln
    t = (co - base) @ ax / ln
    on = base + np.outer(np.clip(t, -0.4, 1.1) * ln, ax)
    d = co - on
    if kind == "ven":
        w = sm(t, -0.05, 0.45)
        a = np.radians(13) * sm(t, 0.0, 1.0)
        cr = np.cross(np.broadcast_to(ax, d.shape), d)
        d2 = d * np.cos(a)[:, None] + cr * np.sin(a)[:, None]
        out = on + d2 * (1 - 0.17 * w)[:, None]
        return out - ax * (0.0075 * sm(t, 1.0, 0.0))[:, None] * -1 * (co[:, 2] < 0.040)[:, None]    # đáy tim kéo xuống mỏm
    w = sm(t, 0.12, -0.10) * sm(co[:, 2], 0.060, 0.045)
    return on + d * (1 - 0.13 * w)[:, None]


def heart(S, ven, atr=None, *, at=(0, 0, 0), size=4.0, rot=(0, 0, 0), cut=None, fill=None, name="heart"):
    """Quả tim người (BodyParts3D): cơ tim, mỡ rãnh vành, động mạch và tĩnh mạch vành, các mạch lớn.

    ven(khung) 0..1 tâm thất bóp; atr(khung) tâm nhĩ bóp; cut = y (mét, tính từ tâm tim) thì xẻ mặt trước lộ buồng tim, van và cơ nhú; fill(khung) 0..1 = lượng máu trong hai tâm thất."""
    root = Q.empty(Q.tagged(name))
    place = Matrix.Translation(Vector(at)) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Scale(size, 4)
    root.matrix_world = place
    mm, c, sss = myo_mat(), np.array(HEART), 0.004
    soft = {"scale": 150, "bump": 0.18, "dist": 0.0008, "sss_scale": sss}
    art = R.flesh(Q.tagged("cor_a"), (0.50, 0.020, 0.014), (0.78, 0.070, 0.045), wet=0.8, rough=0.28, **soft)
    ven_m = R.flesh(Q.tagged("cor_v"), (0.050, 0.040, 0.120), (0.14, 0.11, 0.27), wet=0.8, rough=0.28, **soft)
    big_a = R.flesh(Q.tagged("aorta"), (0.46, 0.085, 0.060), (0.74, 0.24, 0.17), wet=0.5, rough=0.40, **soft)
    big_v = R.flesh(Q.tagged("cava"), (0.070, 0.055, 0.150), (0.19, 0.15, 0.31), wet=0.5, rough=0.40, **soft)
    leaf = R.flesh(Q.tagged("cusp"), (0.70, 0.46, 0.38), (0.96, 0.82, 0.72), wet=0.9, rough=0.26, **soft)
    face = R.flesh(Q.tagged("cutface"), (0.26, 0.022, 0.018), (0.52, 0.095, 0.066), scale=170, bump=0.40, dist=0.0014, rough=0.30, wet=0.8, sss_scale=sss)

    def bring(names, mat, limit=40000, tag="x", cap=False, each=False):
        """Nạp, đưa về tâm tim, xẻ nếu cần (từng mảnh riêng để mặt cắt không lẫn nhau)."""
        have = [q for q in names if q in A._table()]
        if not have:
            return None
        obs = A.load(have, mat, join=False) if each else [A.load(have, mat)]
        for ob in obs:
            inner.light(A.weld(ob, 0.0002), limit)
            ob.data.vertices.foreach_set("co", (inner.co_of(ob) - c).ravel())
            ob.data.update()
            if cut is not None:
                slice_(ob, (0, cut, 0), (0, -1, 0), face if cap else None)
        obs = [ob for ob in obs if len(ob.data.vertices)]
        return inner.join(obs, Q.tagged(tag)) if obs else None
    walls = bring(["region of wall of heart"], mm, 60000, "walls", cap=True, each=True)
    ca = bring(A.names_like("coronary artery"), art, 40000, "coronary_a")
    cv = bring(["coronary sinus", "great cardiac vein", "middle cardiac vein", "small cardiac vein", "anterior cardiac vein"], ven_m, 12000, "coronary_v")
    pipes = [bring(["ascending aorta", "arch of aorta"], big_a, 9000, "aorta"), bring(["pulmonary trunk"], big_v, 9000, "pulm"), bring(["superior vena cava", "inferior vena cava"], big_v, 9000, "cava")]
    for ob in pipes:
        if ob:
            slice_(ob, (0, 0, -0.066), (0, 0, -1))
            slice_(ob, (0, 0, 0.082), (0, 0, 1))
            slice_(ob, (0, 0.045, 0), (0, 1, 0))
            ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.0016
    obs = [o for o in (walls, ca, cv, *pipes) if o]
    if cut is not None:
        obs += [o for o in (bring(["mitral valve", "tricuspid valve", "aortic valve", "pulmonary valve"], leaf, 20000, "cusps"),
                            bring(["papillary muscle of left ventricle", "papillary muscle of right ventricle"], mm, 20000, "papillary", cap=True, each=True)) if o]
    pts = np.concatenate([inner.co_of(o)[::3] for o in (ca, cv) if o])
    tree = KDTree(len(pts))
    for i, q in enumerate(pts):
        tree.insert(q, i)
    tree.balance()
    co = inner.co_of(walls)
    near = np.array([tree.find(q)[2] for q in co])
    band = co[:, 2] - 0.55 * co[:, 0]                                              # rãnh nhĩ thất: vành mỡ vòng quanh đáy tim
    fat = np.maximum((1 - sm(near, 0.0010, 0.0055)) * 0.62, sm(band, 0.004, 0.018) * (1 - sm(band, 0.018, 0.030)) * 0.55)
    inner.write(walls, "fat", np.clip(fat, 0, 1))
    if fill:
        for side, col_ in (("left", ((0.36, 0.006, 0.005), (0.62, 0.026, 0.016))), ("right", ((0.15, 0.005, 0.014), (0.30, 0.014, 0.026)))):
            bm = R.flesh(Q.tagged(f"pool_{side}"), *col_, scale=60, bump=0.05, dist=0.001, rough=0.10, wet=1.0, sss_scale=sss)
            pool = bring([f"cavity of {side} ventricle"], bm, 6000, f"pool_{side}")
            if cut is not None:
                slice_(pool, (0, cut + 0.0012, 0), (0, -1, 0), bm)
            if not len(pool.data.vertices):
                continue
            co = inner.co_of(pool)
            lo, hi = co[:, 2].min(), co[:, 2].max()
            for q in (0.5, 1.0):
                mid = co.copy()
                mid[:, 2] = np.minimum(mid[:, 2], lo + (hi - lo) * (1 - 0.88 * q))
                shape(S, pool, f"empty{q}", mid, lambda g, q=q: max(0.0, 1 - abs((1 - fill(g)) - q) / 0.5))
            pool.parent = root
    for ob in obs:
        co = inner.co_of(ob)
        shape(S, ob, "ven", _heart_beat(co, "ven"), ven)
        if atr:
            shape(S, ob, "atr", _heart_beat(co, "atr"), atr)
        ob.parent = root
    return root, place


def beats(t, bpm):
    """(tâm thất, tâm nhĩ) 0..1 tại nhịp thứ t (số nhịp đã đập, tính cả phần lẻ)."""
    p = t % 1.0
    v = s1(p, 0.16, 0.30) * (1 - s1(p, 0.44, 0.66))
    a = s1(p, 0.0, 0.09) * (1 - s1(p, 0.13, 0.24))
    return v, a


def count(bpm, g0=0.0):
    """Đếm nhịp tích luỹ khi nhịp tim đổi theo khung: count(bpm)(khung) = số nhịp đã đập."""
    cache = {}

    def fn(g):
        k = int(math.floor(g))
        if k not in cache:
            q = np.arange(int(g0), max(k + 2, int(g0) + 2))
            tot = np.concatenate([[0], np.cumsum([(bpm(x) if callable(bpm) else bpm) / 60 / FPS for x in q])])
            for x, y in zip(q, tot, strict=False):
                cache[int(x)] = y
            cache.setdefault(k, 0.0)
        nxt = cache.get(k + 1, cache[k])
        return cache[k] + (nxt - cache[k]) * (g - k)
    return fn


# ================================================================ khối liền: ngã ba mạch
def blend(name, kit, mat, voxel=0.014, soft=8):
    """Hàn các ống trong Kit thành một khối mạch liền, chỗ nối tròn như thật."""
    ob = kit.ob(Q.tagged(name))
    md = ob.modifiers.new("vox", "REMESH")
    md.mode, md.voxel_size, md.use_smooth_shade = "VOXEL", voxel, True
    sm_ = ob.modifiers.new("soft", "SMOOTH")
    sm_.factor, sm_.iterations = 0.5, soft
    bpy.context.view_layer.objects.active = ob
    for q in ("vox", "soft"):
        bpy.ops.object.modifier_apply(modifier=q)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


def tree_on(ob, start, goal, *, seed=4, twigs=26, step=0.022, lift=0.004, thick=0.011, u0=0.42, inside=None):
    """Nhánh thần kinh mọc loà xoà trên mặt `ob`: từ điểm vào `start` toả khắp vùng quanh `goal`. Trả về [(điểm, bán kính, u)]."""
    bm = BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
    rnd, out = R.rng(seed), []

    def grow(p, d, r, n, depth, u):
        pts = [p.copy()]
        for i in range(n):
            q, nrm, _i, _d = bm.find_nearest(p + d * step)
            if q is None:
                break
            d = (q - p)
            d = (d - nrm * d.dot(nrm)).normalized()
            d = (d + nrm.cross(d) * rnd.gauss(0, 0.30)).normalized()
            p = q + nrm * (lift + r * 0.3)
            if inside and not inside(p):
                break
            pts.append(p.copy())
            if depth < 3 and i > 1 and rnd.random() < (0.30, 0.24, 0.18)[depth]:
                grow(p.copy(), (d + nrm.cross(d) * rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.4)).normalized(), r * 0.62, int(n * 0.62), depth + 1, u * (1 - i / n))
        if len(pts) > 3:
            out.append((pts, r, u, depth))
    st, nrm, _i, _d = bm.find_nearest(Vector(start))
    for _k in range(twigs):
        aim = Vector(goal) - st + Vector((rnd.gauss(0, 0.10), rnd.gauss(0, 0.10), rnd.gauss(0, 0.09)))
        grow(st + nrm * lift, aim.normalized(), thick * rnd.uniform(0.6, 1.0), rnd.randint(9, 17), 0, u0)
    return out


def nerves(name, rows, mat, tips=True, ring=8):
    """Dựng các nhánh của tree_on thành ống thon dần; đầu mút có nút cảm biến nhỏ. u = 0 ở đầu mút."""
    obs = []
    for i, (pts, r, u, _d) in enumerate(rows):
        p = np.array([tuple(q) for q in pts])
        k = max(8, len(p) * 3)
        x = np.linspace(0, len(p) - 1, k)
        p = np.stack([np.interp(x, np.arange(len(p)), p[:, j]) for j in range(3)], -1)
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        knob = (lambda q, a, r=r: r * (1 - 0.72 * q) * (1 + 2.4 * np.exp(-((q - 0.96) / 0.030) ** 2))) if tips else (lambda q, a, r=r: r * (1 - 0.6 * q))
        ob = T.pipe(f"{name}{i}", p, knob, mat, ring=ring, u0=u, u1=0.0)
        obs.append(ob)
    return inner.join(obs, Q.tagged(name))


def cable(name, pts, r, mat, *, u0=0.4, u1=1.0, strands=7, seed=2, n=90, flare=0.0):
    """Thân dây thần kinh: nhiều bó sợi xoắn nhẹ trong một vỏ, có mạch nuôi chạy dọc."""
    p = np.asarray(pts, float)
    x = np.linspace(0, len(p) - 1, n)
    c = np.stack([np.interp(x, np.arange(len(p)), p[:, j]) for j in range(3)], -1)
    for _ in range(14):
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    g = T.bumps(R.rng(seed), 0.08)
    ob = T.pipe(name, c, lambda u, a: r * g(u, a) * (1 - flare * np.exp(-(u / 0.05) ** 2)) * (0.93 + 0.10 * np.abs(np.sin(strands / 2 * a + 3.0 * u)) ** 0.7), mat, ring=40, u0=u0, u1=u1)
    return ob, c


def bed(S, *, y=0.62, z=(-1.3, 1.6), wide=1.5, n=11, seed=6, vein_x=None, fat=26, webs=70):
    """Nền mô thật phía sau vật chính: bó cơ có thớ chạy dọc, mỡ vàng, sợi mô liên kết."""
    rnd = R.rng(seed)
    mus = inner.muscle_mat()
    bs = mus.node_tree.nodes["Principled BSDF"].inputs
    bs["Coat Weight"].default_value, bs["Roughness"].default_value = 0.12, 0.55     # nền lui về sau, không loá sọc trắng
    for q in mus.node_tree.nodes:
        if q.type == "MAP_RANGE":
            q.inputs[3].default_value, q.inputs[4].default_value = 0.34, 0.62
    zs = np.linspace(z[0], z[1], 90)
    for i in range(n):
        x, r = -wide + 2 * wide * i / (n - 1) + rnd.uniform(-0.04, 0.04), wide / n * rnd.uniform(1.05, 1.35)
        w = rnd.uniform(0, 6)
        T.pipe(Q.tagged(f"bed{i}"), np.stack([x + 0.05 * np.sin(1.2 * zs + w), y + r * 0.4 + 0.10 * abs(x) * -1 + 0.03 * np.cos(1.7 * zs + w), zs], -1), T._strands(rnd, r), mus, ring=64, squash=2.4, tone=rnd.random())
    yellow = R.flesh(Q.tagged("fat"), (0.62, 0.36, 0.09), (0.95, 0.70, 0.27), scale=22, bump=0.12, dist=0.003, sss_scale=0.03, wet=0.9, rough=0.22, radius=(1, 0.6, 0.2))
    spots = []
    for _ in range(fat):
        x, z0 = rnd.uniform(-wide, wide), rnd.uniform(*z)
        for _k in range(rnd.randint(6, 14)):
            spots.append(((x + rnd.gauss(0, 0.05), y - 0.10 * abs(x) - 0.02 + rnd.gauss(0, 0.03), z0 + rnd.gauss(0, 0.10)), rnd.uniform(0.018, 0.042)))
    if spots:
        R.dots(Q.tagged("fat"), spots, yellow, seg=3)
    web = T._fiber_mat(Q.tagged("web"), (0.55, 0.42, 0.34), (0.95, 0.85, 0.74), grain=300, bump=0.2, wet=0.8, sss=0.006)
    obs = []
    for i in range(webs):
        a = np.array([rnd.uniform(-wide, wide), y - 0.05, rnd.uniform(*z)])
        b = a + np.array([rnd.uniform(-0.5, 0.5), rnd.uniform(-0.10, 0.02), rnd.uniform(-0.4, 0.4)])
        s = np.linspace(0, 1, 14)[:, None]
        obs.append(T.pipe(f"web{i}", a + (b - a) * s + np.array([0, -0.12, 0]) * np.sin(math.pi * s) * rnd.random(), rnd.uniform(0.0010, 0.0032), web, ring=6))
    if obs:
        inner.join(obs, Q.tagged("webs"))
    return mus


def carotid(S, pulse, *, stretch=0.055, name="carotid", dark=(0.34, 0.030, 0.022), light=(0.66, 0.140, 0.095)):
    """Ngã ba động mạch cảnh với xoang cảnh phình ở gốc nhánh trong. pulse(khung) 0..1 = thành mạch bị máu căng."""
    k = Q.Kit()
    zs = np.linspace(-1.5, 0.06, 26)
    k.tube([(0.02 * math.sin(2.2 * z), 0.015 * math.cos(1.7 * z), z) for z in zs], 0.135, None, n=30)
    k.tube([(0, 0, 0.02), (-0.075, 0.015, 0.13), (-0.125, 0.03, 0.27), (-0.145, 0.05, 0.44), (-0.165, 0.075, 0.70), (-0.23, 0.10, 1.05), (-0.34, 0.12, 1.7)], 0.10, None, n=28, res=8, radii=[1.25, 1.50, 1.62, 1.28, 0.98, 0.92, 0.90])
    k.tube([(0, 0, 0.02), (0.085, -0.02, 0.15), (0.150, -0.035, 0.32), (0.20, -0.04, 0.55), (0.29, -0.02, 0.9), (0.46, 0.0, 1.6)], 0.088, None, n=26, res=8, radii=[1.3, 1.12, 1.0, 0.92, 0.84, 0.70])
    k.tube([(0.10, -0.03, 0.20), (0.20, -0.10, 0.17), (0.29, -0.13, 0.03), (0.33, -0.12, -0.25), (0.36, -0.10, -0.7)], 0.040, None, n=16, res=8, radii=[1.3, 1, 0.95, 0.85, 0.7])     # động mạch giáp trên
    k.tube([(0.17, -0.04, 0.46), (0.27, -0.09, 0.54), (0.40, -0.10, 0.60), (0.62, -0.05, 0.66)], 0.036, None, n=16, res=8, radii=[1.3, 1, 0.9, 0.8])                              # động mạch lưỡi
    m = R.flesh(Q.tagged(name), dark, light, scale=11, bump=0.55, dist=0.008, rough=0.40, wet=0.45, sss=0.35, sss_scale=0.02)
    ob = blend(name, k, m)
    co = inner.co_of(ob)
    nrm = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("normal", nrm)
    bulb = np.exp(-(np.linalg.norm((co - np.array([-0.11, 0.03, 0.24])) / np.array([1, 1, 1.5]), axis=1) / 0.26) ** 2)
    shape(S, ob, "pulse", co + nrm.reshape(-1, 3) * (stretch * (0.35 + 0.65 * bulb))[:, None], pulse)
    vv = R.flesh(Q.tagged("vasa"), (0.42, 0.012, 0.010), (0.70, 0.05, 0.035), scale=60, bump=0.1, sss_scale=0.01, wet=0.8)
    rows = tree_on(ob, (0.10, -0.12, -0.55), (0.0, -0.13, 0.05), seed=12, twigs=5, thick=0.0055, lift=0.002)
    rows += tree_on(ob, (-0.12, -0.05, -0.95), (-0.02, -0.13, -0.40), seed=13, twigs=5, thick=0.0050, lift=0.002)
    vasa = nerves("vasa", rows, vv, tips=False)
    return ob, [vasa]


def stem(S, alarm=None, *, size=8.5, at=(0, 0, 0), spot=(0, 0, 0), color=(1.0, 0.020, 0.008), turn=0.0, cere=True, spine=False):
    """Thân não người thật (hành não, cầu não, não giữa) và tiểu não. alarm(khung) 0..1: báo động lan ra từ `spot` (toạ độ cảnh)."""
    obs = []
    for nm, parts, dark, light in (("stem", ["brainstem"], (0.62, 0.40, 0.33), (0.90, 0.72, 0.62)), ("cere", ["cerebellum"] if cere else [], (0.50, 0.30, 0.26), (0.82, 0.60, 0.52))):
        if not parts:
            continue
        m = R.flesh(Q.tagged(nm), dark, light, scale=9, bump=0.28, dist=0.006, rough=0.34, wet=0.8, sss=0.6, sss_scale=0.05, radius=(1.0, 0.45, 0.32))
        ob = inner.light(A.weld(A.load(parts, m, name=Q.tagged(nm)), 0.0002), 60000)
        co = inner.co_of(ob) - np.array([0, -0.070, 1.486])
        rot = np.array(Matrix.Rotation(turn, 3, "Z"))
        co = co @ rot.T * size + np.array(at)
        ob.data.vertices.foreach_set("co", co.ravel())
        ob.data.update()
        if alarm:
            inner.write(ob, "hot", np.linalg.norm(co - np.array(spot), axis=1))
            nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
            v = value(S, nt, alarm)
            reach = math_(nt, "SUBTRACT", 1.0, math_(nt, "DIVIDE", attr(nt, "hot"), math_(nt, "ADD", math_(nt, "MULTIPLY", v, 0.62), 0.02)), clamp=True)
            vein = math_(nt, "MULTIPLY_ADD", R._noise(nt, R._coords(nt), 16, 5, 0.6), 1.5, -0.15)
            nt.links.new(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", math_(nt, "POWER", reach, 1.3), vein), math_(nt, "MULTIPLY", v, 2.6)), p.inputs["Emission Strength"])
            p.inputs["Emission Color"].default_value = (*color, 1)
        obs.append(ob)
    if spine:                                                                      # tuỷ sống chui trong cột sống cổ thật
        bone = R.flesh(Q.tagged("vertebra"), (0.60, 0.47, 0.34), (0.90, 0.80, 0.64), scale=14, bump=0.45, dist=0.006, rough=0.55, wet=0.25, sss=0.35, sss_scale=0.03)
        disc = R.flesh(Q.tagged("disc"), (0.52, 0.42, 0.40), (0.82, 0.76, 0.72), scale=14, bump=0.3, dist=0.005, rough=0.4, wet=0.6, sss_scale=0.03)
        for nm, parts, m in (("vertebrae", ["atlas", "axis", "third cervical vertebra", "fourth cervical vertebra", "fifth cervical vertebra"], bone), ("discs", ["intervertebral disk of third cervical vertebra", "intervertebral disk of fourth cervical vertebra"], disc)):
            ob = inner.light(A.weld(A.load(parts, m, name=Q.tagged(nm)), 0.0002), 60000)
            co = (inner.co_of(ob) - np.array([0, -0.070, 1.486])) @ np.array(Matrix.Rotation(turn, 3, "Z")).T * size + np.array(at)
            ob.data.vertices.foreach_set("co", co.ravel())
            ob.data.update()
            obs.append(ob)
    return obs


# ================================================================ tiểu động mạch siết lại
def arteriole(S, squeeze, *, at=(0, 0, 0), rot=None, r=0.30, length=2.6, name="arteriole"):
    """Tiểu động mạch cắt ngang, trục +y đi vào sâu: áo ngoài, vòng tế bào cơ trơn quấn quanh, lớp trong gấp nếp khi co. squeeze(khung) 0..1."""
    root = Q.empty(Q.tagged(name))
    root.matrix_world = Matrix.Translation(Vector(at)) @ (rot or Matrix())
    th = np.linspace(0, TAU, 180, endpoint=False)[None]
    ys = np.linspace(0.0, length, 60)[:, None]
    wob = T.bumps(R.rng(8), 0.05, 6)
    inn = lambda q: (r * (1 - 0.46 * q)) * wob(ys / length, th) * (1 + 0.115 * q * np.abs(np.sin(6.5 * th + 0.8 * np.sin(2.2 * ys))) - 0.075 * q)   # noqa: E731  lòng mạch, gấp nếp khi co

    def tube(rad, y0=0.0):
        return np.stack([np.cos(th) * rad, np.maximum(ys, 0) * (length - y0) / length + y0 + 0 * th, np.sin(th) * rad], -1).reshape(-1, 3)
    lum = lumen_mat("intima", (0.52, 0.060, 0.050), (0.90, 0.30, 0.22), cell=16, bump=0.5, dist=0.006)
    lam = R.flesh(Q.tagged("lamina"), (0.74, 0.50, 0.36), (0.97, 0.84, 0.66), scale=20, bump=0.15, dist=0.003, wet=0.9, rough=0.24, sss_scale=0.03, radius=(1, 0.5, 0.3))
    a = mesh(Q.tagged("intima"), tube(inn(0)), grid_faces(60, 180), lum)
    inner.write(a, "fib", tube(inn(0))[:, [1, 0, 2]] * np.array([0.34, 1, 1]), "FLOAT_VECTOR")
    shape(S, a, "sq", tube(inn(1)), squeeze)
    b = mesh(Q.tagged("lamina"), tube(inn(0) + 0.020), grid_faces(60, 180), lam)
    shape(S, b, "sq", tube(inn(1) + 0.026), squeeze)
    rim = np.concatenate([tube(inn(0))[:180], tube(inn(0) + 0.020)[:180]])
    rim1 = np.concatenate([tube(inn(1))[:180], tube(inn(1) + 0.026)[:180]])
    e = mesh(Q.tagged("rim"), rim, [(j, (j + 1) % 180, 180 + (j + 1) % 180, 180 + j) for j in range(180)], lam)
    shape(S, e, "sq", rim1, squeeze)
    # cơ trơn: từng tế bào hình thoi quấn vòng quanh, so le hai lớp
    mus = R.flesh(Q.tagged("smooth"), (0.40, 0.045, 0.035), (0.76, 0.18, 0.12), fiber=(1, 0, 0), scale=26, bump=0.40, dist=0.004, rough=0.34, wet=0.7, sss_scale=0.02, coords="Object")
    rnd, co0, co1, fc, m, k = np.random.RandomState(4), [], [], [], 26, 12
    for layer in range(2):
        for iy in range(int(length / 0.058)):
            for ia in range(4):
                y0, a0 = 0.05 + iy * 0.058 + 0.028 * layer + rnd.uniform(-0.006, 0.006), ia * TAU / 4 + iy * 0.83 + layer * 0.7
                s = np.linspace(-1, 1, m)[:, None]
                w = np.linspace(0, TAU, k, endpoint=False)[None]
                thick = np.clip(1 - np.abs(s) ** 2.2, 0.0, 1) ** 0.8
                n0 = len(co0) * m * k
                for q, bag in ((0.0, co0), (1.0, co1)):
                    span = 0.98 * (1 - 0.06 * q)
                    base = (r * (1 - 0.46 * q)) + 0.026 + 0.006 * q + (0.028 + 0.012 * q) * (1 + 1.7 * layer)
                    rr = base + np.sin(w) * thick * (0.024 + 0.013 * q)
                    an = a0 + s * span
                    bag.append(np.stack([np.cos(an) * rr, y0 + 0.02 * s + np.cos(w) * thick * 0.036, np.sin(an) * rr], -1).reshape(-1, 3))
                fc += [tuple(n0 + v for v in f) for f in grid_faces(m, k)]
    c = mesh(Q.tagged("media"), np.concatenate(co0), fc, mus)
    shape(S, c, "sq", np.concatenate(co1), squeeze)
    # áo ngoài: sợi collagen lùi vào sau để thấy cơ
    col_ = T._fiber_mat(Q.tagged("adv"), (0.50, 0.22, 0.18), (0.84, 0.56, 0.47), grain=60, bump=0.6, wet=0.6, sss=0.02)
    hug = np.clip(ys / length / 0.10, 0, 1) ** 0.6                                   # mép trước ôm sát cơ rồi mới dày lên: không hở như giẻ rách
    skin = lambda q: r * (1 - 0.46 * q) + (0.112 + 0.022 * q) + (0.036 + 0.004 * np.sin(5 * th + 6 * ys)) * hug   # noqa: E731
    d = mesh(Q.tagged("adventitia"), tube(skin(0), 0.95), grid_faces(60, 180), col_)
    inner.write(d, "fib", tube(skin(0), 0.95)[:, [1, 0, 2]] * np.array([0.08, 1, 1]), "FLOAT_VECTOR")
    shape(S, d, "sq", tube(skin(1), 0.95), squeeze)
    obs = [a, b, c, d, e]
    for i in range(34):                                                            # sợi thần kinh giao cảm và collagen bò trên mặt ngoài
        a0, w0, y0 = rnd.uniform(0, TAU), rnd.uniform(-0.5, 0.5), rnd.uniform(1.12, 1.6)
        s = np.linspace(0, 1, 26)
        ln = rnd.uniform(0.6, 1.3)
        an = a0 + w0 * s + 0.10 * np.sin(7 * s + a0)
        pts = [np.stack([np.cos(an) * q, y0 + ln * s, np.sin(an) * q], -1) for q in (r + 0.149, r * 0.54 + 0.171)]
        f = T.pipe(f"adv{i}", pts[0], 0.0035 + 0.004 * rnd.rand(), col_, ring=6)
        d0 = pts[1] - pts[0]
        shape(S, f, "sq", inner.co_of(f) + np.repeat(d0, 6, 0), squeeze)
        obs.append(f)
    for ob in obs:
        ob.parent = root
    return root


# ================================================================ đèn
def lamp(at, look, power, color=(1.0, 0.86, 0.72), size=0.8):
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


def dark(S, bg=(0.020, 0.006, 0.006), exposure=0.0, unit=1.0):
    S.sky(bg, 1.0)
    S.far, S.near, S.exposure, S.inside, S.unit = 80.0, 0.008, exposure, True, unit


def glow_end(at, look, power=10, size=0.7, color=(1.0, 0.30, 0.14)):
    """Quầng đỏ cuối lòng mạch: ánh sáng lọt qua mô."""
    return lamp(at, look, power, color, size)
