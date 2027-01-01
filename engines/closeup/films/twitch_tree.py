"""Phim `twitch`: tổ tiên ngủ trên cây (C11, C12). Rừng đêm có trăng, một cành lớn cách đất 14 m; người vượn có lông thật, mặt quay đi."""
import math

import bpy
import moves
import numpy as np
import places_kit as P
import props as Q
import twitch_kit as T
from mathutils import kdtree, Matrix, Vector
from moves import mood
from places_kit import grain, imported
from props import Kit

APE = {"build": "man", "skin": "#3a281e", "hair": "#1a100a", "hairdo": "long", "top": "tee:#2a1a10", "bottom": "shorts:#2a1a10", "shoes": "bare"}
UP = 0.0                                                                           # mặt trên của cành ở z = 0; đất ở z = −14


def rnd_unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]


def _mesh_of(ob):
    me = ob.data
    me.calc_loop_triangles()
    co, no, tri = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32)
    me.vertices.foreach_get("co", co)
    me.vertices.foreach_get("normal", no)
    me.loop_triangles.foreach_get("vertices", tri)
    return co.reshape(-1, 3).astype(float), no.reshape(-1, 3).astype(float), tri.reshape(-1, 3)


def pelt(ob, n, length, width, *, want=None, seed=3, tint=(0.105, 0.052, 0.024)):
    """Lông dày mọc trên một lưới có xương, đi theo đúng xương của lưới đó: mỗi sợi mượn trọng số của đỉnh gần nhất."""
    import habit_beast as HB  # noqa: PLC0415
    rnd = np.random.default_rng(seed)
    co, no, tri = _mesh_of(ob)
    if want is not None:
        tri = tri[want(co[tri].mean(1))]
    a, b, c = (co[tri[:, i]] for i in range(3))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    pick = rnd.choice(len(tri), n, p=area / area.sum())
    u, v = rnd.random(n), rnd.random(n)
    flip = u + v > 1
    u, v = np.where(flip, 1 - u, u)[:, None], np.where(flip, 1 - v, v)[:, None]
    x = a[pick] * (1 - u - v) + b[pick] * u + c[pick] * v
    nr = rnd_unit(no[tri[pick, 0]] * (1 - u - v) + no[tri[pick, 1]] * u + no[tri[pick, 2]] * v)
    fl = np.tile((0.0, 0.12, -1.0), (n, 1))
    fl = rnd_unit(fl - nr * (fl * nr).sum(1, keepdims=True))
    side = np.cross(nr, fl)
    d = rnd_unit(fl + nr * 0.62 + side * rnd.normal(0, 0.24, n)[:, None])
    ln = (length * rnd.uniform(0.55, 1.3, n))[:, None]
    q = rnd.uniform(-0.9, 0.9, n)[:, None]
    w = (side * np.cos(q) + np.cross(d, side) * np.sin(q)) * (width * rnd.uniform(0.7, 1.2, n))[:, None]
    w = w * np.where((np.cross(w, d) * nr).sum(1) < 0, -1.0, 1.0)[:, None]        # sợi nào cũng ngửa mặt ra ngoài, nếu không lông thành đen bóng
    mid = x + d * ln * 0.5
    tip = mid + rnd_unit(d - nr * 0.25 + np.array([0, 0, -0.25])) * ln * 0.5
    pts = np.stack([x - nr * 0.002 - w, x - nr * 0.002 + w, mid + w * 0.8, mid - w * 0.8, tip], 1).reshape(-1, 3)
    i = np.arange(n) * 5
    me = bpy.data.meshes.new(f"{ob.name}_pelt")
    me.vertices.add(n * 5)
    me.vertices.foreach_set("co", pts.astype(np.float32).ravel())
    me.loops.add(n * 7)
    me.loops.foreach_set("vertex_index", np.stack([i, i + 1, i + 2, i + 3, i + 3, i + 2, i + 4], 1).ravel())
    me.polygons.add(n * 2)
    me.polygons.foreach_set("loop_start", np.stack([i // 5 * 7, i // 5 * 7 + 4], 1).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(n * 2, bool))
    me.update(calc_edges=True)
    c5 = np.repeat((np.array(tint) * rnd.uniform(0.6, 1.5, n)[:, None])[:, None], 5, 1) * np.array([0.5, 0.5, 0.95, 0.95, 1.5])[None, :, None]
    me.attributes.new("fur", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c5.reshape(-1, 3), np.ones(n * 5)].astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(np.repeat(nr * 0.85 + d * 0.15, 5, 0).tolist())
    me.materials.append(HB.furry("ape_fur", 0.60))
    out = Q.put(f"{ob.name}_pelt", me)
    kd = kdtree.KDTree(len(co))
    for j, p in enumerate(co):
        kd.insert(p, j)
    kd.balance()
    near = [kd.find(p)[1] for p in x]
    names = [g.name for g in ob.vertex_groups]
    rows = {k: {} for k in range(len(names))}
    vs = ob.data.vertices
    for j, k in enumerate(near):
        for g in vs[k].groups:
            if g.weight > 0.02:
                rows[g.group].setdefault(round(g.weight * 20) / 20 or 0.05, []).append(j)
    for k, sets in rows.items():
        vg = out.vertex_groups.new(name=names[k])
        for wt, js in sets.items():
            vg.add((np.asarray(js)[:, None] * 5 + np.arange(5)).ravel().tolist(), wt, "REPLACE")
    src = next(m for m in ob.modifiers if m.type == "ARMATURE")
    m = out.modifiers.new("arm", "ARMATURE")
    m.object, m.use_deform_preserve_volume = src.object, src.use_deform_preserve_volume
    out.parent, out.matrix_parent_inverse, out.matrix_basis = ob.parent, ob.matrix_parent_inverse.copy(), ob.matrix_basis.copy()
    return out


def coat(who):
    """Phủ lông lên người: lông dài ở lưng, vai, tay; ngắn ở cẳng chân; mặt, lòng bàn tay, bàn chân để trần."""
    done = []
    for ob in [q for q in bpy.data.objects if f"{who}:" in q.name and q.type == "MESH" and any(m.type == "ARMATURE" for m in q.modifiers) and q.vertex_groups]:
        nm = ob.name.split(":")[-1]
        lo = np.array([v[:] for v in ob.bound_box])
        big = float(np.prod(np.ptp(lo, 0) + 0.02))
        done.append((nm, len(ob.data.vertices), round(big, 4)))
        if nm.startswith(("skin", "body")):
            bare = lambda c: ~((c[:, 2] > 1.44) & (c[:, 1] < 0.02)) & (c[:, 2] > 0.075) & ~((np.abs(c[:, 0]) > 0.16) & (c[:, 2] < 0.80) & (c[:, 2] > 0.55))  # noqa: E731
            pelt(ob, 90000, 0.058, 0.0010, want=bare, seed=5)
        elif nm.startswith(("tee", "top", "shorts", "bottom")):
            pelt(ob, 90000, 0.075, 0.0011, seed=7)
        for q in ob.material_slots if nm.startswith(("tee", "top", "shorts", "bottom")) else ():      # vải bên dưới chỉ là da tối, không được bóng
            bs = next((x for x in q.material.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            for key in ("Specular IOR Level", "Sheen Weight", "Coat Weight") if bs else ():
                for ln in list(bs.inputs[key].links):
                    q.material.node_tree.links.remove(ln)
                bs.inputs[key].default_value = 0.0
    open("scratch/review/long.txt", "w", encoding="utf-8").write(repr(done))


def _forest(S, moon=1.0):
    """Tán rừng ban đêm: thân cây lớn, cành chính, cây quanh, đất rừng sâu phía dưới, sương xanh."""
    P.begin(S, far=500.0, exposure=1.10)
    P.dome(S, sun=(-35, 24), stops=[(0.0, (0.030, 0.050, 0.095)), (0.25, (0.012, 0.024, 0.060)), (1.0, (0.004, 0.009, 0.028))], air=(0.05, 0.09, 0.16), sunny=(0.12, 0.17, 0.26), stars=0.9)
    trunk = imported("dead_tree_trunk_02", 11.0, (2.35, 0.25, -3.6), 0.4, lay=(0, 90))
    trunk.scale = (3.0, 3.0, 2.8)
    bough = imported("dead_tree_trunk_02", 4.05, (0.0, 0.0, -0.40), 0.0)
    bough.scale = (1.35, 0.62, 0.52)
    for i, (at, yaw, tip, k) in enumerate((((-0.3, -0.52, 0.52), 0.06, -5, 0.17), ((-3.2, 0.9, 0.6), 2.4, -28, 0.30), ((-1.2, 1.9, 1.9), 0.5, 12, 0.34), ((-0.6, -0.5, 3.3), -0.4, -10, 0.36))):   # cành con, cũng là gỗ quét thật
        q = imported("dead_tree_trunk_02", None, (0, 0, 0), 0.0)
        q.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "Y") @ Matrix.Diagonal((0.95, k * 0.62, k * 0.62, 1)) @ Matrix.Translation((0, 0, -0.5))
        q.name = f"twig{i}"
    rnd = np.random.RandomState(6)
    P.trees(S, "crown", [(-8.6, 5.6, -6.0, 1.1), (-1.8, 9.4, -5.6, 1.2), (6.4, 7.6, -5.0, 1.2), (-9.6, -4.6, -6.8, 1.0)], "oak", "summer", 2, 0.35, 17000)   # tán lá kề bên, có cành đỡ lá
    around = [(q * math.cos(w), q * math.sin(w), -14.0, rnd.uniform(1.5, 2.1)) for q, w in ((9, 0.6), (11, 1.5), (10, 2.4), (13, 3.2), (11, 4.0), (12, 5.0), (10, 5.7), (17, 0.1), (18, 1.1), (17, 2.0), (18, 2.9), (17, 3.7), (18, 4.6), (18, 5.4))]
    P.trees(S, "wood", around, "oak", "summer", 2, 0.25, 15000)
    P.leafy()
    ground = grain("night_ground", (0.012, 0.014, 0.008), (0.045, 0.045, 0.026), scale=2.2, bump=1.0, dist=0.06, rough=0.95)
    P.plane("ground", -60, 60, -60, 60, ground, -14.0)
    for i, (x, y, s) in enumerate(((-2.2, -1.6, 2.6), (1.6, -3.0, 2.2), (-4.5, 2.2, 3.0))):
        imported("root_cluster_01" if i == 1 else "boulder_01", s, (x, y, -14.1), i * 1.7)
    P.haze(S, 14.0, 70.0)
    P.sunlight((-35, 40), 4.6 * moon, (0.62, 0.76, 1.0), 0.8)                       # trăng
    P.soft((-3.6, -3.2, 2.2), (0, 0, 0.1), 400 * moon, (0.48, 0.66, 1.0), 1.8)
    P.soft((0.9, 2.1, 1.7), (0, 0, 0.2), 90 * moon, (0.40, 0.60, 1.0), 1.4)
    P.dust(S, (6, 5, 4), 90, (0.02, 0.01, 0.015), (0, 0, 0.4), 0.0030, (0.55, 0.72, 1.0), 0.8)


HIP = Vector((0.10, 0.0, 0.086))


def _ape(S, slip, grab, a):
    """Nằm ngửa dọc cành, đầu về −x và ngoảnh đi; tay phải trượt khỏi cành ở `slip` rồi chộp cành con ở `grab` (None = chưa chộp)."""
    base = T.supine("side")
    base |= {"ftR": (-0.115, 0.05, 0.16), "ftrR": (30, 8, 0), "ftL": (0.10, -0.24, 0.30), "ftrL": (10, -4, 0), "look": (1.5, -1.6, 2.6)}
    root = T.lying(lambda g: HIP + Vector((0, -0.10 * roll(g), -0.02 * roll(g))), 90, lambda g: -17 * roll(g))
    roll = lambda g: T.st((g - slip) / 16) - (0.75 * T.st((g - grab) / 9) if grab else 0.0)  # noqa: E731    # thân nghiêng dần rồi được kéo lại
    m = moves.Move(base, {}, root).plus(T.breath(0.9))
    rest, hang, rail = Vector((0.20, -0.245, 0.085)), Vector((0.10, -0.66, -0.42)), Vector((-0.42, -0.488, 0.548))

    def point(g):
        s = T.st((g - slip) / 11)
        p = rest.lerp(hang, s) + Vector((0, 0.02 * math.sin(g * 0.25), 0.015 * math.sin(g * 0.31))) * s
        if grab:
            u = T.st((g - grab) / 5)
            p = p.lerp(rail, u) + Vector((0, -0.16, 0.0)) * math.sin(math.pi * u)
        return p
    shut = lambda g: 0.62 - 0.40 * T.st((g - slip) / 8) + (0.52 * T.st((g - grab - 3) / 4) if grab else 0.0)  # noqa: E731
    local = lambda g, v: root(g).to_3x3().inverted() @ Vector(v)  # noqa: E731    # hướng ngoài đời → hướng trong hệ của người
    up = lambda g: T.st((g - grab) / 5) if grab else 0.0  # noqa: E731
    m = m.but("R", **moves.hand_on(point, "R", had=lambda g: local(g, Vector((0.20, -0.80, -0.56)).lerp(Vector((0.0, -0.30, 0.95)), up(g))), hap=lambda g: local(g, Vector((0.0, 0.56, -0.83)).lerp(Vector((0.0, 0.95, 0.30)), up(g))), root=root, body=m.pose, curl=shut, down=(-0.4, 0.5, -0.4)))
    keys = [(a - 30, mood("relief", 0.0, shut=1.2, jaw=0.05), 0)]
    if grab:
        keys.append((grab - 2, mood("panic", 0.9), 4))
    S.person("ape", look=APE, keys=keys, **m)
    S.track("hand", lambda g: S.joint("ape", "wristR", g))
    S.track("body", lambda g: S.joint("ape", "chest", g))


def sleep(S):
    """C11: ngủ trên cành, bàn tay trượt dần khỏi vỏ cây."""
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    _ape(S, f("slept") + 4, None, f(0.0))
    if S.ghost:
        return
    _forest(S)
    coat("ape")


def snatch(S):
    """C12: tay chộp cành con trong tích tắc, vỏ cây và lá rơi xuống khoảng tối."""
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    g0 = f("grab") - 3
    _ape(S, f(0.0) - 6, g0, f(0.0))
    if S.ghost:
        return
    _forest(S)
    coat("ape")
    rnd = np.random.RandomState(9)
    leaf, chip = P._leafmat("night_leaf", (0.010, 0.030, 0.008), (0.045, 0.090, 0.022)), grain("night_bark", (0.045, 0.030, 0.020), (0.20, 0.145, 0.098), scale=9, axis=(1, 1, 1), bump=0.9, dist=0.012, rough=0.92)
    for i in range(34):
        if i % 3:
            ob = Kit().grid([[(u * 0.026 * math.sin(math.pi * min(1, max(0.04, v))) ** 0.8, 0.09 * v - 0.045, 0.010 * abs(u)) for u in (-1, 0, 1)] for v in np.linspace(0, 1, 6)], leaf).ob(f"loose{i}")
        else:
            ob = Kit().box(tuple(rnd.uniform(0.006, 0.030, 3)), (0, 0, 0), chip, 0.002).ob(f"loose{i}")
        p0 = Vector((-0.42 + rnd.uniform(-0.45, 0.45), -0.53 + rnd.uniform(-0.08, 0.08), 0.50 + rnd.uniform(-0.05, 0.10)))
        v0, ax, sp, vt = Vector((rnd.normal(0, 0.35), rnd.normal(-0.1, 0.35), rnd.uniform(0.0, 0.9))), Vector(rnd.normal(size=3)).normalized(), rnd.uniform(2, 9), 1.5 if i % 3 else 7.0

        def fly(g, p0=p0, v0=v0, ax=ax, sp=sp, vt=vt, i=i):
            t = max(0.0, (g - g0 - 3) / 30)
            z = -vt * (t - vt / 9.8 * (1 - math.exp(-9.8 * t / vt)))               # rơi có sức cản: lá chậm, vỏ cây nhanh
            return Matrix.Translation(p0 + Vector((v0.x * t + (0.05 * math.sin(6 * t + i) if i % 3 else 0), v0.y * t, v0.z * t * math.exp(-2 * t) + z))) @ Matrix.Rotation(sp * t, 4, ax)
        S.move(ob, fly)


STAGES = {"branch": sleep, "snatch": snatch}
