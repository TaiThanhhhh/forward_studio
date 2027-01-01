"""Đường đi của dây thần kinh trụ trong phim `elbow`: từ cổ xuống bàn tay (C05), vỏ não cảm giác (C10), đầu ngón út (C11), ngón áp út chia đôi (C12)."""
import math

import anatomy as A
import body_kit as BK
import figure as F
import inner
import numpy as np
import props as Q
import rig as R
import tunnel as T
from elbow_inside import bone_mat, cord, curve
from elbow_kit import ramp
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

TAU = math.tau


def part(name, items, mat, place, limit=None, sub=0, test=None):
    """Nạp mảnh giải phẫu, gọt nhẹ, đổi sang toạ độ cảnh bằng place(co)."""
    have = [n for n in items if n in A._table()]
    if not have:
        return None
    ob = A.weld(A.load(have, mat, name=Q.tagged(name)), 0.0002)
    if test:
        A.keep(ob, test)
    if limit:
        inner.light(ob, limit)
    if sub:
        R.subdivide(ob, sub)
    ob.data.vertices.foreach_set("co", place(inner.co_of(ob)).ravel())
    ob.data.update()
    return ob


# ================================================================ C05: từ cổ tới bàn tay
O5 = np.array([-0.160, -0.080, 1.060])
NERVE = [(-0.020, -0.050, 1.372), (-0.036, -0.066, 1.366), (-0.056, -0.086, 1.352), (-0.079, -0.098, 1.337), (-0.101, -0.090, 1.327), (-0.126, -0.090, 1.312), (-0.137, -0.085, 1.296), (-0.146, -0.079, 1.266), (-0.155, -0.075, 1.229), (-0.170, -0.072, 1.196),
         (-0.178, -0.074, 1.165), (-0.184, -0.078, 1.130), (-0.1835, -0.0735, 1.112), (-0.1822, -0.0690, 1.098), (-0.1815, -0.0645, 1.080), (-0.1818, -0.0600, 1.062), (-0.1845, -0.0555, 1.050), (-0.1868, -0.0540, 1.042), (-0.1885, -0.0550, 1.034), (-0.1898, -0.0590, 1.025),
         (-0.1960, -0.0690, 1.010), (-0.2070, -0.0800, 0.995), (-0.2105, -0.0920, 0.962), (-0.2160, -0.0980, 0.930), (-0.2185, -0.1050, 0.898), (-0.2265, -0.1130, 0.863), (-0.2310, -0.1275, 0.830), (-0.2355, -0.1330, 0.800), (-0.2385, -0.1420, 0.775), (-0.2385, -0.1485, 0.750), (-0.2350, -0.1560, 0.725), (-0.2275, -0.1760, 0.685)]


def s5(p):
    return (np.asarray(p, float) - O5) * 10


def run(S):
    f0, f1 = S.f("C05", "starts") + 2, S.f("C05", "hand") + 5
    line = curve(s5(NERVE), 420, 10)
    along = lambda g: ramp(g, f0 + 6, f1) * 0.985  # noqa: E731

    def at(u):
        k = min(max(u, 0.0), 1.0) * (len(line) - 1)
        a = int(min(k, len(line) - 2))
        return Vector(line[a] + (line[a + 1] - line[a]) * (k - a))
    S.track("pulse", lambda g: at(along(g)))
    S.track("ahead", lambda g: at(min(1.0, along(g) + 0.05)))
    if S.ghost:
        return
    BK.dark(S, (0.011, 0.009, 0.014), exposure=0.15)
    bone = bone_mat()
    part("spine", ["cervical vertebral column", "thoracic vertebral column"], bone, s5, 120000, test=lambda c: 1.20 < c.z < 1.50)
    part("ribs", ["rib cage"], bone, s5, 120000, test=lambda c: c.z > 1.12)
    part("girdle", ["right clavicle", "right scapula", "left clavicle"], bone, s5, 60000)
    part("long", ["right humerus", "right ulna", "right radius"], bone, s5, sub=1)
    part("hand", ["right hand"], bone, s5, sub=1)
    part("carpus", ["carpal bone"], bone, s5, sub=1, test=lambda c: c.x < 0)
    mus = inner.muscle_mat()
    for q in mus.node_tree.nodes:
        if q.type == "BUMP":
            q.inputs["Distance"].default_value = 0.010
    mus.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.03
    for i, nm in enumerate(("medial head of right triceps brachii", "long head of right triceps brachii", "right brachialis", "right coracobrachialis", "right subscapularis", "right scalenus medius", "right scalenus posterior",
                            "humeral head of right flexor carpi ulnaris", "ulnar head of right flexor carpi ulnaris", "right flexor digitorum profundus", "right supinator", "right extensor carpi ulnaris", "right pronator quadratus", "right teres major")):
        if nm in A._table():
            ob = inner.pack(Q.tagged(f"mus{i}"), [nm], mus, 15000)
            ob.data.vertices.foreach_set("co", s5(inner.co_of(ob)).ravel())
            ob.data.update()
    cut = int(np.argmin(np.abs(line[:, 2] - s5((0, 0, 0.768))[2])))
    cord(S, [line[:cut]], [0.0], lambda _g: 0.0, r=0.030, beat=lambda g: min(0.985, along(g) * 420 / cut + 0.012), amp=lambda g: 9.0 * ramp(g, f0, f0 + 3) * (1 - ramp(g, f1 - 3, f1 + 5)), seed=7)
    near = BK.nerve_mat(S, "sisters", base=((0.42, 0.29, 0.18), (0.66, 0.52, 0.36)))
    for i, (z, y) in enumerate(((1.432, -0.052), (1.418, -0.054), (1.402, -0.052), (1.387, -0.050))):       # các rễ khác của đám rối cánh tay
        root = [(-0.018, y, z), (-0.034, y - 0.018, z - 0.012), (-0.056, -0.088 + 0.004 * i, 1.366 - 0.002 * i), (-0.082, -0.104 + 0.003 * i, 1.345 - 0.001 * i), (-0.108, -0.098 + 0.004 * i, 1.332), (-0.133, -0.100 + 0.004 * i, 1.318)]
        tail = ([(-0.152, -0.104, 1.285), (-0.166, -0.103, 1.235), (-0.182, -0.100, 1.165), (-0.190, -0.100, 1.085), (-0.202, -0.110, 1.030), (-0.222, -0.116, 0.960), (-0.240, -0.120, 0.880), (-0.250, -0.140, 0.800)] if i == 0 else
                [(-0.158, -0.080, 1.285), (-0.182, -0.050, 1.230), (-0.205, -0.045, 1.180)] if i == 1 else [(-0.150, -0.095, 1.290), (-0.168, -0.095, 1.240)])
        BK.cable(Q.tagged(f"root{i}"), s5(curve(root + tail, 80, 6)), 0.015, near, u0=0, u1=0, n=200)
    fing = BK.nerve_mat(S, "twigs", beat=lambda g: 0.97 * ramp(g, f1 - 7, f1 + 5), amp=lambda g: 8.0 * ramp(g, f1 - 7, f1 - 5), tail=6.0)
    fork = line[cut - 1] / 10 + O5
    for i, way in enumerate(([(-0.2405, -0.1540, 0.722), (-0.2425, -0.1640, 0.700), (-0.2465, -0.1860, 0.674)], [(-0.2360, -0.1500, 0.735), (-0.2320, -0.1610, 0.708), (-0.2250, -0.1765, 0.683)], [(-0.2300, -0.1480, 0.735), (-0.2230, -0.1600, 0.705), (-0.2190, -0.1740, 0.685)])):
        c = s5(curve([fork, *way], 60, 4))
        ob = T.pipe(Q.tagged(f"twig{i}"), c, lambda u, _a: 0.0165 * (1 - 0.55 * u), fing, ring=20, u0=0.0, u1=1.0)
        ob.name = Q.tagged(f"twig{i}")
    # thân người rất mờ: chỉ thấy viền da, để biết đang ở đâu trên cơ thể
    glass = R.solid(Q.tagged("glass_skin"), (0.62, 0.42, 0.34), rough=0.5)
    nt, p = glass.node_tree, glass.node_tree.nodes["Principled BSDF"]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.35
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "POWER", lw.outputs["Facing"], 3.4), 0.34), p.inputs["Alpha"])
    sk = A.outer(A.keep(A.load("skin", glass, name=Q.tagged("glass_skin")), lambda c: 0.55 < c.z < 1.62 and c.x < (0.12 if c.z > 1.30 else float(np.interp(c.z, [0.55, 0.9, 1.1, 1.30], [-0.19, -0.185, -0.160, -0.150])))))
    sk.data.vertices.foreach_set("co", s5(inner.co_of(sk)).ravel())
    sk.data.update()
    sk.visible_shadow = False
    from mathutils import Matrix  # noqa: PLC0415
    for d, pw, c, s in (((1.5, -2.6, 1.6), 150, (1.0, 0.88, 0.76), 1.2), ((-2.4, -0.4, 1.6), 120, (0.46, 0.64, 1.0), 1.0), ((1.8, 0.6, -0.8), 40, (1.0, 0.55, 0.40), 1.0)):
        ob = R.area(d, (0, 0, 0), pw, c, s)
        ob.visible_camera = False
        q = (-Vector(d)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.move(ob, lambda g, d=d, q=q: Matrix.Translation(at(along(g)) + Vector(d)) @ q)


# ================================================================ C10: vỏ não cảm giác
O10 = np.array([0.030, -0.055, 1.585])


def s10(p):
    return (np.asarray(p, float) - O10) * 30


def cortex(S):
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    at = {}
    hand, elb = Vector(s10((0.0500, -0.052, 1.606))), Vector(s10((0.0290, -0.046, 1.618)))
    S.track("hand", lambda _g: at.get("hand", hand))
    S.track("elbow", lambda _g: at.get("elbow", elb))
    S.track("both", lambda _g: (at.get("hand", hand) + at.get("elbow", elb)) / 2)
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.010, 0.020), exposure=0.1)
    m = R.flesh(Q.tagged("cortex"), (0.50, 0.24, 0.20), (0.86, 0.60, 0.52), scale=9, bump=0.30, dist=0.012, rough=0.30, wet=0.75, sss=0.6, sss_scale=0.10, radius=(1, 0.42, 0.28))
    ob = A.weld(A.load(["left cerebral hemisphere", "right cerebral hemisphere"], m, name=Q.tagged("cortex")), 0.0002)
    A.keep(ob, lambda c: c.z > 1.50)
    inner.light(ob, 420000)
    raw = inner.co_of(ob)
    strip = inner.co_of(A.load("left postcentral gyrus", m, name=Q.tagged("strip")))
    import bpy  # noqa: PLC0415
    bpy.data.objects.remove(bpy.data.objects[Q.tagged("strip")])
    t = KDTree(len(strip))
    for i, q in enumerate(strip):
        t.insert(q, i)
    t.balance()
    near = np.array([t.find(q)[2] if q[0] > -0.005 and q[2] > 1.54 else 1.0 for q in raw])
    co = s10(raw)
    ob.data.vertices.foreach_set("co", co.ravel())
    ob.data.update()
    tree = BVHTree.FromPolygons([Vector(v) for v in co], [tuple(p.vertices) for p in ob.data.polygons])
    top = strip[strip[:, 2] > np.interp(strip[:, 0], [0, 0.03, 0.05, 0.07], [1.60, 1.60, 1.585, 1.56])]
    for k, x in (("hand", 0.0480), ("elbow", 0.0270)):                                # điểm trên đỉnh hồi sau trung tâm: khuỷu ở trong, bàn tay ở ngoài
        near_x = top[np.abs(top[:, 0] - x) < 0.003]
        c = near_x[np.argmax(near_x[:, 2])] if len(near_x) else np.array([x, -0.05, 1.61])
        h = tree.ray_cast(Vector(s10(c)) + Vector((0.4, 0, 3)), Vector((-0.13, 0, -1)))
        at[k] = h[0] or Vector(s10(c))
        print("CORTEX", k, tuple(round(v, 3) for v in at[k]), len(near_x))
    d = {k: np.linalg.norm(co - np.array(at[k]), axis=1) for k in at}
    for k, w in (("hand", 0.34), ("elbow", 0.24)):
        inner.write(ob, k, np.exp(-(d[k] / w) ** 2) * np.clip(1 - near / 0.0016, 0, 1))
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    noise = nt.nodes.new("ShaderNodeTexNoise")                                      # từng cụm nhỏ sáng tối lệch nhịp: hoạt động thần kinh, không phải một đốm đèn
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 7.0, 5.0
    nt.links.new(BK.value(S, nt, lambda g: g * 0.055), noise.inputs["W"])
    nt.links.new(R._coords(nt), noise.inputs["Vector"])
    cells = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", noise.outputs["Fac"], 0.40, clamp=True), 5.0)
    beat = lambda g: ramp(g, f("gets") - 6, f("address")) * (0.80 + 0.20 * math.sin(g * 0.55))  # noqa: E731
    a = BK.math_(nt, "MULTIPLY", BK.attr(nt, "hand"), BK.value(S, nt, lambda g: 3.4 * beat(g)))
    b = BK.math_(nt, "MULTIPLY", BK.attr(nt, "elbow"), BK.value(S, nt, lambda g: 0.16 * beat(g)))
    p.inputs["Emission Color"].default_value = (1.0, 0.22, 0.03, 1)
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "ADD", a, b), cells), p.inputs["Emission Strength"])
    red, blue = inner.vessel_mat(Q.tagged("pial_a"), (0.36, 0.010, 0.008), (0.64, 0.05, 0.035)), inner.vessel_mat(Q.tagged("pial_v"), (0.12, 0.02, 0.06), (0.30, 0.07, 0.13))
    for i, (st, go) in enumerate((((0.080, -0.075, 1.565), (0.030, -0.075, 1.615)), ((0.082, -0.020, 1.560), (0.030, -0.015, 1.612)), ((0.078, -0.110, 1.560), (0.030, -0.125, 1.600)), ((0.006, -0.040, 1.625), (0.045, -0.030, 1.61)), ((0.080, 0.010, 1.555), (0.035, 0.030, 1.59)), ((0.006, -0.095, 1.62), (0.045, -0.095, 1.60)))):
        rows = BK.tree_on(ob, s10(st), s10(go), seed=20 + i, twigs=3, step=0.075, lift=0.006, thick=0.030 if i % 2 else 0.022, u0=0.0)
        if rows:
            BK.nerves(f"pial{i}", rows, blue if i % 2 else red, tips=False, ring=10)
    for q, pw, c, s in (((3.4, -3.0, 3.4), 135, (1.0, 0.88, 0.78), 1.6), ((-2.6, 2.6, 2.6), 230, (0.44, 0.58, 1.0), 1.4), ((4.2, 1.8, 0.4), 90, (1.0, 0.60, 0.45), 1.2)):
        R.area(q, (0.4, 0, 0.6), pw, c, s).visible_camera = False


# ================================================================ C11, C12: đầu ngón tay
OH = np.array([-0.2365, -0.170, 0.695])


def sh(p):
    """Phóng 30 lần và xoay ngửa: ngón tay chỉ lên trên, lòng bàn tay quay về máy, ngón út bên trái."""
    q = (np.asarray(p, float) - OH) * 30
    return np.stack([-q[..., 0], q[..., 1], -q[..., 2]], -1)


def fingers(S, which, *, half=False, beat=None, amp=6.0, seed=3, alpha=0.30):
    """Ngón tay thật (da, xương đốt) với các dây thần kinh ngón: which = {"little": (dây trong, dây ngoài), …}, True = dây trụ (có xung)."""
    rnd = np.random.RandomState(seed)
    skin = F.skin_mat(R.hexlin("#c08a64"))
    nt, p = skin.node_tree, skin.node_tree.nodes["Principled BSDF"]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.42
    nt.links.new(BK.math_(nt, "ADD", alpha, BK.math_(nt, "MULTIPLY", lw.outputs["Facing"], 0.62), clamp=True), p.inputs["Alpha"])
    sk = A.outer(A.weld(A.keep(A.load("skin", skin, name=Q.tagged("skin_hand")), lambda c: c.x < -0.195 and 0.60 < c.z < 0.80), 0.0002))
    R.subdivide(sk, 2)
    raw = inner.co_of(sk)
    inner.write(sk, "rest", raw, "FLOAT_VECTOR")
    bone = bone_mat("phalanx")
    ends = {}
    axes = {}
    for q in ("little", "ring", "middle", "index"):
        co = []
        for k in ("proximal", "middle", "distal"):
            nm = f"{k} phalanx of right {q} finger"
            ob = part(f"{q}_{k}", [nm], bone, sh, sub=2)
            if ob:
                co.append(inner.co_of(ob))
        co = np.concatenate(co)
        zs = np.linspace(co[:, 2].min(), co[:, 2].max(), 24)
        mid = np.array([[*co[np.abs(co[:, 2] - z) < 0.09].mean(0)[:2], z] for z in zs])
        axes[q] = mid
        ends[q] = mid[-1]
    out = {}
    skco = sh(raw)
    tree = BVHTree.FromPolygons([Vector(v) for v in skco], [tuple(x.vertices) for x in sk.data.polygons])
    live = BK.nerve_mat(S, "digital_live", beat=beat, amp=amp, tail=9.0, idle=0.22)
    calm = BK.nerve_mat(S, "digital_calm", base=((0.52, 0.40, 0.27), (0.84, 0.74, 0.56)))
    prints(sk, skco, axes, nt)
    sk.data.vertices.foreach_set("co", skco.ravel())
    sk.data.update()
    for q, sides in which.items():
        mid = axes[q]
        for j, ulnar in enumerate(sides):
            s = -1 if j == 0 else 1                                                 # j = 0: phía ngón út (bên trái trong cảnh)
            way = [mid[k] + np.array([s * (0.175 - 0.05 * (k / 23) ** 3), -0.13 - 0.03 * k / 23, 0]) for k in range(0, 22)]
            way = [way[0] + np.array([s * -0.10, 0.02, -0.75]), *way]
            c = curve(way, 90, 8)
            for _k in range(3):                                                     # dây nằm hẳn trong ngón, cách da ít nhất 1,3 mm
                for i in range(90):
                    h, nrm, _i, _d = tree.find_nearest(Vector(c[i]))
                    if h and (Vector(c[i]) - h).dot(nrm) > -0.040:
                        c[i] = np.array(h - nrm * 0.042)
                c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
            mat = live if ulnar else calm
            BK.cable(Q.tagged(f"dig_{q}{j}"), c[::-1], 0.019, mat, u0=0.42, u1=1.0, n=140)
            out[(q, j)] = c
            rows = []
            for b in range(46 if ulnar else 26):                                   # nhánh con toả ra tới sát da, đầu mút có nút cảm biến nhỏ
                k = int(rnd.triangular(20, 86, 89))
                a = Vector(c[k])
                tip = (k - 20) / 70
                aim = Vector((s * rnd.uniform(-0.15 if b % 3 else -0.4, 0.9), rnd.uniform(-1.1, -0.1), rnd.uniform(-0.1, 1.0 + tip))).normalized()
                pts, d = [a], (aim + Vector((0, 0, 0.8))).normalized()
                for _i in range(rnd.randint(7, 15)):
                    d = (d + aim * 0.22 + Vector(rnd.normal(0, 0.13, 3))).normalized()
                    pts.append(pts[-1] + d * 0.030)
                rows.append((pts, 0.0085 * rnd.uniform(0.7, 1.2), 0.42, 0))
                e = pts[len(pts) // 2]
                for _j in range(rnd.randint(1, 3)):
                    dd, qq = (d + Vector(rnd.normal(0, 0.7, 3))).normalized(), [e]
                    for _i in range(rnd.randint(4, 8)):
                        dd = (dd + Vector(rnd.normal(0, 0.16, 3))).normalized()
                        qq.append(qq[-1] + dd * 0.026)
                    rows.append((qq, 0.005, 0.20, 1))
            for row in rows:                                                        # nhánh nào chạm da thì dừng ngay dưới da
                pts, stop = row[0], len(row[0])
                for i, v in enumerate(pts):
                    h, nrm, _k, _d = tree.find_nearest(v)
                    if h and (v - h).dot(nrm) > -0.016:
                        stop = i
                        break
                del pts[stop:]
            rows = [w for w in rows if len(w[0]) > 3]
            BK.nerves(f"ends_{q}{j}", rows, mat)
    if half:                                                                        # nửa ngón phía dây trụ ửng hồng nhẹ, ranh giới chạy dọc giữa ngón
        near = np.stack([np.hypot(skco[:, 0] - np.interp(skco[:, 2], m[:, 2], m[:, 0]), skco[:, 1] - np.interp(skco[:, 2], m[:, 2], m[:, 1])) for m in axes.values()], 1)
        own = np.array(list(axes))[near.argmin(1)]
        sel = own == "ring"
        zs = np.linspace(axes["ring"][0, 2] + 0.25, skco[sel, 2].max() - 0.03, 26)           # đường giữa tính trên chính lớp da, không theo xương (ngón hơi nghiêng)
        cx = np.array([(lambda q: (q.min() + q.max()) / 2)(skco[sel & (np.abs(skco[:, 2] - z) < 0.05), 0]) for z in zs])
        cx = np.convolve(np.pad(cx, 3, "edge"), np.ones(7) / 7, "valid")
        line = np.interp(skco[:, 2], zs, cx)
        inner.write(sk, "half", np.where(sel, np.clip((line - skco[:, 0]) / 0.016 + 0.5, 0, 1), own == "little"))
        x = nt.nodes.new("ShaderNodeMix")
        x.data_type = "RGBA"
        nt.links.new(BK.math_(nt, "MULTIPLY", BK.attr(nt, "half"), BK.value(S, nt, half)), x.inputs[0])
        nt.links.new(p.inputs["Base Color"].links[0].from_socket, x.inputs[6])
        x.inputs[7].default_value = (0.86, 0.27, 0.10, 1)
        p.inputs["Emission Color"].default_value = (1.0, 0.20, 0.04, 1)
        nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", BK.attr(nt, "half"), BK.value(S, nt, half)), 0.16), p.inputs["Emission Strength"])
        nt.links.new(x.outputs[2], p.inputs["Base Color"])
    return axes, out


def prints(sk, co, axes, nt):
    """Vân tay thật cỡ 0,5 mm: vòng xoáy ở đầu ngón, vân ngang ở các đốt dưới."""
    best, field = np.full(len(co), 1e9), np.zeros(len(co))
    for mid in axes.values():
        x0, y0 = np.interp(co[:, 2], mid[:, 2], mid[:, 0]), np.interp(co[:, 2], mid[:, 2], mid[:, 1])
        d = np.hypot(co[:, 0] - x0, co[:, 1] - y0) + 3 * np.clip(co[:, 2] - mid[-1, 2] - 0.3, 0, None)
        c = mid[-1] + np.array([0.02, 0, -0.10])
        x, z = co[:, 0] - c[0], co[:, 2] - c[2]
        whorl = np.sqrt((1.35 * x) ** 2 + (0.80 * z) ** 2 + 0.0004) + 0.02 * np.sin(5 * np.arctan2(z, x) + 6 * np.hypot(x, z))
        low = 0.28 + 0.8 * np.clip(-z - 0.33, 0, None) - 0.5 * x ** 2
        k = np.clip((-z - 0.30) / 0.12, 0, 1)
        hit = d < best
        best = np.where(hit, d, best)
        field = np.where(hit, whorl * (1 - k) + low * k, field)
    inner.write(sk, "ridge", field)
    palm = np.empty(len(co) * 3)
    sk.data.vertices.foreach_get("normal", palm)
    inner.write(sk, "palmar", np.clip(-palm.reshape(-1, 3)[:, 1] * 2.2 - 0.2, 0, 1))
    p = nt.nodes["Principled BSDF"]
    wave = BK.math_(nt, "SINE", BK.math_(nt, "MULTIPLY", BK.attr(nt, "ridge"), TAU / 0.0165))
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Distance"].default_value = 0.0015
    nt.links.new(BK.math_(nt, "MULTIPLY", wave, BK.attr(nt, "palmar")), b.inputs["Height"])
    if p.inputs["Normal"].links:
        nt.links.new(p.inputs["Normal"].links[0].from_socket, b.inputs["Normal"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.36


def tip(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    pos = {}
    S.track("tip", lambda _g: pos.get("tip", Vector((-0.33, -0.25, 0.75))))
    S.track("mid", lambda _g: pos.get("mid", Vector((-0.33, -0.1, 0.1))))
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.013, 0.012), exposure=0.4)
    ax, _o = fingers(S, {"little": (True, True), "ring": (True, False)}, beat=lambda g: max(0.0, (g - f(0.0)) / 24), amp=lambda g: 2.2 * ramp(g, f(0.0), f("normally")))
    pos["tip"], pos["mid"] = Vector(ax["little"][-1]), Vector(ax["little"][10])
    print("TIP", ax["little"][-1], ax["ring"][-1], ax["little"][0])
    glow()


def glow():
    for q, pw, c, s in (((-2.2, -2.8, 2.2), 150, (1.0, 0.88, 0.76), 1.2), ((2.6, 0.9, 1.6), 190, (0.50, 0.66, 1.0), 1.0), ((-0.6, 2.4, 0.6), 130, (1.0, 0.42, 0.26), 1.4)):
        R.area(q, (0, 0, 0.3), pw, c, s).visible_camera = False


def ring(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    pos = {}
    S.track("ring", lambda _g: pos.get("ring", Vector((0.2, -0.2, 0.4))))
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.013, 0.012), exposure=0.4)
    ax, _o = fingers(S, {"little": (True, True), "ring": (True, False), "middle": (False, False)}, half=lambda g: 0.90 * ramp(g, f("serves") - 4, f("half") + 4),
                     beat=lambda g: max(0.0, (g - f("because") + 10) / 22), amp=lambda g: 2.4 * ramp(g, f("because"), f("nerve")))
    pos["ring"] = Vector(ax["ring"][15])
    print("RING", ax["ring"][-1], ax["ring"][0], ax["middle"][-1])
    glow()


STAGES = {"run": run, "cortex": cortex, "tip": tip, "ring": ring}
