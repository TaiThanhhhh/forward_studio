"""D-057 — đồ nghề của phim gains: cuốn tạ theo hàm co cơ, xung thần kinh trong vật liệu, cánh tay kính, phòng tập có người."""
import math

import bpy
import figure as F
import inner
import inside
import moves
import moves_core as MC
import numpy as np
import places
import props as Q
import rig as R
import tunnel
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
from props import Kit, col

FPS, TAU = 30, math.tau
J = F.J
TESS = {"build": "woman", "hairdo": "ponytail", "hair": "#4a2a16", "skin": "#d9a27c", "top": "tee:#8d9196", "bottom": "leggings:#20262e", "shoes": "runners:#e8e4dc:#e0592a"}
OLD_KG, NEW_KG = 4, 9
HOT, COLD = (1.0, 0.36, 0.06), (0.035, 0.22, 1.0)


# ================================================================ thời gian, hình học
def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def along(rows):
    """Đường qua các mốc (khung, giá trị), êm ở mỗi mốc."""
    def fn(f):
        if f <= rows[0][0]:
            return rows[0][1]
        for (a, x), (b, y) in zip(rows, rows[1:]):
            if f <= b:
                return x + (y - x) * st((f - a) / max(1e-6, b - a))
        return rows[-1][1]
    return fn


def mood(name, k=1.0, **more):
    """Nét mặt của bộ kit, chặn ở mức người thật (gắng sức vẫn hé miệng, mắt vẫn nhìn thấy được)."""
    m = moves.mood(name, k)
    m.update(grin=min(0.75, m["grin"]), lift=min(0.65, m["lift"]), jaw=min(0.55, m["jaw"]), squint=min(0.26, m["squint"]), skew=max(-0.45, min(0.45, m["skew"])))
    return {**m, **more}


def turn(x=0.0, y=0.0, z=0.0):
    return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")


# ================================================================ cuốn tạ
def lifter(amount, *, q="R", heavy=0.5, shake=None, at=(0, 0, 0), yaw=0.0, size=0.94, look=(0, -3.5, 1.35), other=None, seed=5, pose="STAND"):
    """Đứng cuốn tạ một tay theo amount(f) 0..1. shake(f) = độ run (độ góc). m.bell(f) = Matrix của tạ, m.sleeve(f) = điểm mép tay áo phía ngoài."""
    sole = moves.SHOE if hasattr(moves, "SHOE") else MC.SHOE
    base = {**MC.bases(sole)[pose], "look": look}
    x = -1 if q == "R" else 1
    oq = "L" if q == "R" else "R"

    def chest(f, e):
        lean = heavy * e
        return {"pel": (-x * 0.012 * heavy, -0.022 - 0.012 * lean, MC.STAND_Z + sole - 0.002 - 0.005 * lean), "pelr": (-1.6 * lean, x * 1.4 * heavy * (0.4 + 0.6 * e), 0.8 * e), "sp": (-3.0 * lean, 0, 0), "ch": (-2.4 * lean, x * 2.2 * lean, -1.2 * e)}

    def state(f):
        e, t = amount(f), f / FPS
        tr = (shake(f) if shake else 0.0) * (0.6 * math.sin(t * 61) + 0.4 * math.sin(t * 43 + 1))
        s = chest(f, e)
        c = MC.trunk(s)[2]
        s |= MC.arm_fk(c, q, flex=MC.lerp(-2, 15, max(0, e) ** 1.5), abd=10 + 0.25 * tr, elbow=MC.lerp(16, 132, e) + tr, inward=MC.lerp(6, 13, e), pro=MC.lerp(-62, -92, st(e * 2)), wrist=MC.lerp(2, 12, e) + 0.6 * tr)
        s |= MC.arm_fk(c, oq, flex=2, abd=9 + 3 * heavy * e, elbow=17, inward=12, pro=22, wrist=6)
        s[f"curl{q}"], s[f"curl{oq}"] = 0.95, 0.36
        return s
    m = MC._act(base, state, at, yaw, size)
    put, fast = m.put, m.state

    def bell(f):
        s = fast(f)
        d, p = Vector(s[f"had{q}"]).normalized(), Vector(s[f"hap{q}"]).normalized()
        a = d.cross(p).normalized()
        return put @ Matrix.Translation(Vector(s[f"ha{q}"]) + d * 0.088 + p * 0.030) @ Matrix((a, d, a.cross(d))).transposed().to_4x4()

    def spot(f, down=0.155, out=0.070, front=0.025):
        e = amount(f)
        c3 = MC.trunk(chest(f, e))[2]
        up = c3.to_3x3() @ MC.rot(0, 0, -x * 10) @ MC.rot(-MC.lerp(-2, 15, max(0, e) ** 1.5))
        return put @ (c3 @ J[f"sh{q}"] + up @ Vector((x * out, -front, -down)))
    m.bell, m.spot, m.sleeve = bell, spot, lambda f: spot(f)
    return m.plus(moves.idle("seated", seed, arms=False, look=False))


def bell(S, m, kg, name="bell", who="tess", q="R"):
    d = Q.dumbbell(kg, name)

    def at(g):
        bm = S.bone(who, f"hand{q}", g)
        r = bm.to_3x3().normalized()
        hd = (r @ (J[f"ha{q}"] - J[f"wr{q}"])).normalized()
        hp = r @ Vector((0, -1, 0))
        hp = (hp - hd * hp.dot(hd)).normalized()
        ax = hd.cross(hp).normalized()
        wr = bm @ J[f"wr{q}"]
        return Matrix.Translation(wr + hd * 0.088 + hp * 0.030) @ Matrix((ax, hd, ax.cross(hd))).transposed().to_4x4()

    S.move(d.root, at)
    return d


# ================================================================ xung thần kinh trong vật liệu
def clock(S, n):
    """Giây của phim, làm một nút số trong vật liệu."""
    v = n.nt.nodes.new("ShaderNodeValue")
    S.value(v.outputs[0], "default_value", lambda g: g / FPS)
    return v.outputs[0]


def train(n, x, spikes, wide=0.10, tail=4.0, hold=False):
    """Tổng các xung: x = giây tại chỗ đó (đồng hồ trừ thời gian xung đi tới). spikes = [(giây, độ mạnh)]."""
    total = 0.0
    for i in range(0, len(spikes), 9):
        part = sorted(spikes[i:i + 9])
        a, b = part[0][0] - 1.0, part[-1][0] + 2.0
        ramp = n.nt.nodes.new("ShaderNodeValToRGB")
        cr, stops = ramp.color_ramp, [(0.0, 0.0)]
        for t, k in part:
            stops += [(t - wide * 0.5, 0.0), (t, k)] if hold else [(t - wide * 0.5, 0.0), (t, k), (t + wide * 0.6, k * 0.40), (t + wide * tail, 0.0)]
        rows = [(0.0, 0.0)]
        for p, v in sorted(stops[1:]):                                             # xung sau bắt đầu khi đuôi xung trước còn: giữ thứ tự, không chồng mốc
            rows.append((max(rows[-1][0] + 1e-4, (p - a) / (b - a)), v))
        rows = rows[-32:]
        while len(cr.elements) < len(rows):
            cr.elements.new(0.5)
        for e, (p, v) in zip(cr.elements, rows, strict=True):
            e.position, e.color = min(1.0, p), (v, v, v, 1)
        n.links.new(n.op("DIVIDE", n.op("SUBTRACT", x, a), b - a), ramp.inputs[0])
        total = n.op("ADD", total, ramp.outputs[0])
    return total


def fac(n, name):
    a = n.nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = name
    return a.outputs["Fac"]


def glows(S, m, spikes, *, attr="u", speed=1.0, power=30.0, idle=0.05, color=HOT, wide=0.10, tail=4.0, grain_=False, hold=False):
    """Cho vật liệu m sáng theo chuỗi xung chạy dọc thuộc tính `attr` (mét) với tốc độ `speed` (m/giây của phim)."""
    n, p = inside.Nodes(m.node_tree), m.node_tree.nodes["Principled BSDF"]
    lit = train(n, n.op("SUBTRACT", clock(S, n), n.op("DIVIDE", fac(n, attr), speed)), spikes, wide, tail, hold) if spikes else 0.0
    e = n.op("ADD", n.op("MULTIPLY", lit, power), idle)
    if grain_:                                                                      # sáng theo từng thớ, không bệt
        a = n.nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "fib"
        e = n.op("MULTIPLY", e, n.op("ADD", 0.10, n.op("MULTIPLY", n.step(R._noise(n.nt, a.outputs["Vector"], 110, 4, 0.6), 0.42, 0.62), 1.7)))
    p.inputs["Emission Color"].default_value = (*color, 1)
    n.links.new(e, p.inputs["Emission Strength"])
    return m


# ================================================================ cánh tay kính
def glass(q="R", amount=((0, 1.0),), r=0.115, at=None, show=("bone", "muscle"), k=1.0):
    return {"at": at or [f"sh{q}", f"el{q}", f"wr{q}"], "r": r, "amount": [(int(a), b) for a, b in amount], "show": list(show), "glass": k}


def arm_nerve(S, who, q, spikes, *, speed=0.9, power=9.0, r=0.0022, head=False, idle=0.25, wide=0.03):
    """Dây thần kinh của tay: từ cổ qua vai, nằm sát rãnh giữa cơ nhị đầu và tam đầu, chẻ nhánh ôm vào hai nhóm cơ, xuống bàn tay. `u` = mét đường dây tính từ cổ."""
    arm, flesh = bpy.data.objects[f"{who}:rig"], bpy.data.objects[f"{who}:flesh_arm{q}"]
    x = -1 if q == "R" else 1
    m = tunnel._fiber_mat(f"{who}_nerve{q}", (0.62, 0.40, 0.15), (0.98, 0.80, 0.46), grain=900, bump=0.2, wet=0.6, sss=0.002)
    glows(S, m, spikes, speed=speed, power=power, idle=idle, wide=wide, tail=3.0)
    grp, co, tree = heads(flesh, q), inner.co_of(flesh), KDTree(len(flesh.data.vertices))
    for v in flesh.data.vertices:
        tree.insert(v.co, v.index)
    tree.balance()

    def on(k, z, ang):
        """Điểm trên mặt nhóm cơ k (1 nhị đầu, 2 tam đầu) ở cao độ z; ang: 0 = phía ngoài tay, 90 = phía trước, −90 = phía sau."""
        c = co[(grp == k) & (np.abs(co[:, 2] - z) < 0.012)]
        mid = c.mean(0)
        way = np.array([x * math.cos(math.radians(ang)), -math.sin(math.radians(ang)), 0.0])
        return mid + way * (np.percentile((c - mid) @ way, 96) + 0.001)

    def hug(p):
        """Áp đường dây lên mặt cơ gần nhất rồi làm mượt."""
        out = []
        for c in p:
            v = flesh.data.vertices[tree.find(Vector(c))[1]]
            k = st((abs(c[0]) - 0.15) / 0.03)
            out.append(np.array(c) * (1 - k) + np.array(v.co + v.normal * r * 0.7) * k)
        out = np.array(out)
        for _ in range(5):
            out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
        return out
    s = np.array([x, 1, 1])
    root = [np.array(c) * s for c in ((0.004, -0.040, 1.410), (0.050, -0.050, 1.398), (0.100, -0.066, 1.372), (0.150, -0.085, 1.335))]
    main = [*root, on(1, 1.255, 25), on(1, 1.205, 12), on(1, 1.155, 4), on(1, 1.105, 8), *[np.array(c) * s for c in ((0.232, -0.090, 1.035), (0.250, -0.110, 0.965), (0.258, -0.130, 0.890), (0.258, -0.146, 0.820))]]
    lines = [(main, r)] + [([main[i], on(1, z, a), on(1, z - 0.035, a + 22)], r * 0.6) for i, z, a in ((4, 1.215, 45), (5, 1.175, 50), (6, 1.130, 48), (5, 1.165, 78))]
    back = [main[4], on(2, 1.215, 5), on(2, 1.165, -18), on(2, 1.115, -28)]
    lines += [(back, r * 0.85), ([back[1], on(2, 1.180, -48), on(2, 1.145, -66)], r * 0.6), ([back[2], on(2, 1.125, -55), on(2, 1.095, -70)], r * 0.6)]
    obs, dist = [], {}
    for i, (cps, rad) in enumerate(lines):
        c = hug(curve(np.array(cps)))
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        u0 = dist.get(tuple(cps[0]), 0.0)
        for cp in cps:
            dist.setdefault(tuple(cp), u0 + float(far[np.linalg.norm(c - np.array(cp), axis=1).argmin()]))
        obs.append(tunnel.pipe(f"n{i}", c, (lambda uu, a, rad=rad: rad * (1 - 0.35 * uu)), m, ring=10, u0=u0, u1=u0 + far[-1]))
    if head:                                                                        # tuỷ sống: xung xuất phát từ não đi xuống tới gốc cổ (u âm)
        c = curve(np.array([(0, -0.062, 1.475), (0, -0.050, 1.440), (0, -0.040, 1.410), (0, -0.014, 1.30), (0, -0.014, 1.16), (0, -0.030, 1.02)]))
        obs.append(tunnel.pipe("cord", c, r * 2.0, m, ring=12, u0=-0.075, u1=0.39))
    ob = inner.join(obs, f"{who}_nerve{q}")
    near = follow(flesh)

    def w(c):
        k = st((abs(c.x) - 0.10) / 0.05)
        if abs(c.x) < 0.07 and c.z > 1.42:
            return {"neck": 1.0} if c.z < 1.46 else {"head": 1.0}
        if k <= 0:
            return {"chest": 1.0} if c.z > 1.08 else {"spine": 1.0}
        a = near(c)
        return {**{b: v * k for b, v in a.items()}, "chest": a.get("chest", 0) * k + 1 - k}
    F.bind(ob, arm, w)
    return ob


def curve(p, n=12):
    """Catmull–Rom dày điểm qua các mốc."""
    p = np.asarray(p, float)
    q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=i == len(q) - 3):
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def follow(ob):
    """Trọng số xương của điểm gần nhất trên một lưới đã gắn xương."""
    t, names = KDTree(len(ob.data.vertices)), {g.index: g.name for g in ob.vertex_groups}
    for v in ob.data.vertices:
        t.insert(v.co, v.index)
    t.balance()

    def fn(co):
        i = t.find(co)[1]
        w = {names[g.group]: g.weight for g in ob.data.vertices[i].groups if g.weight > 0.01}
        k = sum(w.values()) or 1.0
        return {b: v / k for b, v in w.items()}
    return fn


def heads(ob, q, part="arm"):
    """Nhóm của từng đỉnh cơ: 1 = gập khuỷu (nhị đầu, cánh tay) hoặc duỗi gối (tứ đầu), 2 = nhóm kéo ngược (tam đầu, gân kheo), 0 = cơ khác."""
    tone = np.empty(len(ob.data.vertices), np.float32)
    ob.data.attributes["tone"].data.foreach_get("value", tone)
    grp = np.zeros(len(tone))
    for k, name in enumerate(inner.names(inner.ARM if part == "arm" else inner.LEG, "right" if q == "R" else "left")):
        one = ("biceps brachii" in name or name.endswith(" brachialis")) if part == "arm" else ("vastus" in name or "rectus femoris" in name)
        two = "triceps" in name if part == "arm" else ("biceps femoris" in name or "semi" in name)
        grp[np.abs(tone - (k * 0.618) % 1.0) < 1e-3] = 1 if one else 2 if two else 0
    return grp


def muscles(S, who, q, *, part="arm", bic=None, tri=None, bulge=None, power=1.15, cold=COLD):
    """Tô sáng nhóm gập (nhị đầu, cánh tay) màu cam và nhóm duỗi (tam đầu) màu xanh; bulge(f) = bụng cơ nhị đầu dồn lại khi co. bic, tri = hàm(khung) 0..1."""
    ob = bpy.data.objects[f"{who}:flesh_{part}{q}"]
    grp, co = heads(ob, q, part), inner.co_of(ob)
    inner.write(ob, "bic", (grp == 1) * 1.0)
    inner.write(ob, "tri", (grp == 2) * 1.0)
    m = ob.data.materials[0]
    n, p = inside.Nodes(m.node_tree), m.node_tree.nodes["Principled BSDF"]
    vals = []
    for fn in (bic, tri):
        v = m.node_tree.nodes.new("ShaderNodeValue")
        S.value(v.outputs[0], "default_value", fn or (lambda _g: 0.0))
        vals.append(v.outputs[0])
    a = m.node_tree.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "fib"
    thread = n.op("ADD", 0.30, n.op("MULTIPLY", n.step(R._noise(m.node_tree, a.outputs["Vector"], 210, 3, 0.55), 0.36, 0.66), 1.3))
    belly = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", fac(n, "ten"), 0.92))
    e = [n.op("MULTIPLY", n.op("MULTIPLY", fac(n, g), v), n.op("MULTIPLY", thread, belly)) for g, v in zip(("bic", "tri"), vals, strict=True)]
    mix = m.node_tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    n.links.new(fac(n, "tri"), mix.inputs[0])
    mix.inputs[6].default_value, mix.inputs[7].default_value = (*HOT, 1), (*cold, 1)
    n.links.new(mix.outputs[2], p.inputs["Emission Color"])
    n.links.new(n.op("MULTIPLY", n.op("ADD", *e), power), p.inputs["Emission Strength"])
    if bulge:
        on = grp == 1
        z = co[on, 2]
        mid = np.stack([np.interp(z, zs, [co[on][np.abs(z - q_) < 0.02, i].mean() for q_ in zs]) for zs in [np.linspace(z.min() + 0.01, z.max() - 0.01, 14)] for i in (0, 1)], 1)
        u = (z - z.min()) / np.ptp(z)
        k = 0.24 * np.exp(-((u - 0.52) / 0.24) ** 2) - 0.06 * np.exp(-((u - 0.12) / 0.12) ** 2)
        new = co.copy()
        new[on, :2] = mid + (co[on, :2] - mid) * (1 + k)[:, None]
        new[on, 2] += 0.012 * np.exp(-((u - 0.35) / 0.25) ** 2)
        if not ob.data.shape_keys:
            ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="flex")
        key.data.foreach_set("co", new.ravel())
        S.value(key, "value", bulge)
    return ob


# ================================================================ phòng tập
def wear(who, ob, bone="head"):
    """Gắn cứng một vật dựng theo toạ độ dáng đứng gốc vào xương của người đã dựng (kính, mũ, miếng dán)."""
    return F.bind(ob, bpy.data.objects[f"{who}:rig"], lambda _c: {bone: 1.0})


def key_light(at, look, power=12, color=(1.0, 0.87, 0.74), size=0.45):
    """Đèn mềm hắt lên mặt để đọc được nét mặt trên điện thoại."""
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


def lifters_behind(S, skip=False):
    """Hậu cảnh sống: một anh gánh tạ, một chị đứng cổ vũ, một bác lau thảm."""
    if skip:
        return
    m = moves.lift("squat", -40, 6, down=34, up=26, rest=14, effort=0.5, at=(1.45, 2.05, 0), yaw=-28)
    S.person("marcus", look={"build": "man", "skin": "#6b4028", "hair": "#120c08", "hairdo": "buzz", "top": "tee:#1c3a4e", "bottom": "shorts:#17181b", "shoes": "runners:#c9c9c4"}, extra=True, **m)
    S.person("ivy", look={"build": "woman", "skin": "#c8906a", "hair": "#1a100a", "hairdo": "bun", "top": "tee:#7a2f28", "bottom": "leggings:#15171c", "shoes": "runners:#d8d6d0"}, extra=True, **moves.extras_cycle("clap", 0.2, at=(0.62, 2.55, 0), yaw=52, size=0.95))
    if S.ghost:
        return
    b = Q.barbell((15, 10), "marcus_bar")
    S.move(b.root, m.bar)


def gym(S, behind=True, **kw):
    lifters_behind(S, not behind)
    if S.ghost:
        return None
    g = places.gym(S, **kw)
    for i in range(11):                                                             # giá tạ xếp từ nhẹ tới nặng, không chồng nhau
        bpy.data.objects[f"db0_{i}"].data = Q._dumbbell_mesh((1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)[i])
    return g


def baggy(S, who, q, pull, amp=0.040):
    """Tay áo bị hai ngón tay véo kéo ra: phần vải quanh điểm véo phồng theo pull(f)."""
    x = -1 if q == "R" else 1
    at = np.array([x * 0.215, -0.145, 1.155])
    for ob in [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "MESH" and any(m and "tee" in m.name for m in o.data.materials)]:
        co = inner.co_of(ob)
        d = np.linalg.norm((co - at) * np.array([0.8, 1, 0.9]), axis=1)
        new = co + np.exp(-(d / 0.040) ** 2)[:, None] * np.array([x * amp, -0.35 * amp, -0.2 * amp])
        if not ob.data.shape_keys:
            ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="pinch")
        key.data.foreach_set("co", new.ravel())
        S.value(key, "value", pull)


def tess(S, m, keys, *, look=None, name="tess"):
    return S.person(name, look={**TESS, **(look or {})}, keys=keys, size=0.94, **m)


def cooler(at=(-0.2, -0.5, 1.9), power=9):
    """Đèn viền nhỏ để cơ trong vỏ kính nổi khối."""
    R.area(at, (-0.2, 0, 1.1), power, (0.75, 0.86, 1.0), 0.5).visible_camera = False


def wood_bench(at, yaw=0.0):
    k, oak = Kit(), places.oak("bench_oak")
    for i in range(3):
        k.box((1.15, 0.105, 0.032), (0, -0.112 + 0.112 * i, 0.424), oak, 0.006)
    for s in (-1, 1):
        k.box((0.05, 0.33, 0.035), (s * 0.46, 0, 0.39), col("powder_black", (0.020, 0.021, 0.023), rough=0.42), 0.005)
        for q in (-1, 1):
            k.box((0.045, 0.045, 0.375), (s * 0.46, q * 0.14, 0.19), col("powder_black", (0.020, 0.021, 0.023), rough=0.42), 0.005)
    ob = k.ob("wood_bench")
    ob.location, ob.rotation_euler = at, (0, 0, math.radians(yaw))
    return ob
