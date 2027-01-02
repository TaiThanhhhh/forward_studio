"""D-057 — phim "búa và lông vũ", đồ dùng chung: nhân vật, búa và lông vũ trong tay, rơi, sợi lực, hạt không khí, đèn sân chiều."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
import wardrobe
from mathutils import Matrix, Vector
from props import Kit, col, grain

J = wardrobe.J
FPS, G, TAU = 30, 9.81, math.tau
NORA = {"build": "woman", "hairdo": "ponytail", "hair": "#6b3d1f", "skin": "#dba986", "top": "shirt_rolled:#4a6a8c", "belt": False, "bottom": "jeans:#26303c", "shoes": "boots:#7a4f2b"}
WALT = {"build": "man", "age": "old", "hairdo": "short", "hair": "#a9a6a0", "beard": True, "skin": "#d3a184", "top": "overshirt:#7d3326", "bottom": "trousers:#4a4536", "shoes": "boots:#4d3423", "watch": True}
HERE = moves.place((0, 0, 0), 0, 0.95)


def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def turn(x=0.0, y=0.0, z=0.0):
    return (Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X"))


def fist(S, who, q, g):
    """Khung của nắm tay: gốc = tâm vật đang cầm, x = phía ngón cái, z = mu bàn tay, y = z × x (dọc bàn tay)."""
    m = S.bone(who, f"hand{q}", g).to_3x3()
    d, p = (m @ (J[f"ha{q}"] - J[f"wr{q}"])).normalized(), m @ wardrobe.F.FRONT
    p = (p - d * p.dot(d)).normalized()
    t = d.cross(p) * (1 if q == "R" else -1)
    at = S.bone(who, f"hand{q}", g) @ J[f"wr{q}"] + d * 0.092 + p * 0.034
    return Matrix.Translation(at) @ Matrix((t, (-p).cross(t), -p)).transposed().to_4x4()


HAFT = Matrix(((0, 0, 1), (0, -1, 0), (1, 0, 0))).to_4x4()                          # búa trong nắm tay: đầu búa phía ngón cái, mặt búa phía lòng bàn tay
QUILL = Matrix.Translation((0.085, 0.012, -0.012))                                  # lông vũ kẹp ở cuống, phiến lông chìa về phía ngón cái


def drop_hammer(S, who, f0, floor, g=G, q="R", local=HAFT, spin=0.0):
    """Ma trận của búa: đang cầm rồi rơi tự do, dừng ở `floor`."""
    p0 = fist(S, who, q, f0) @ local
    fall = moves.fall(p0.translation, f0, g, None, floor)
    n = math.sqrt(2 * max(0.01, p0.translation.z - floor) / g)
    up = 0.13 * g * n                                                              # nảy một cái nhỏ: cỏ ăn gần hết đà
    air = 2 * up / g

    def fn(f):
        if f <= f0:
            return fist(S, who, q, f) @ local
        t = (f - f0) / FPS
        at, u = fall(f), min(1.0, t / n)
        a = max(0.0, t - n)
        hop = up * a - 0.5 * g * a * a if a < air else 0.0
        rock = 0.10 * math.exp(-a * 7) * math.sin(a * 26) if a > 0 else 0.0
        return Matrix.Translation((at.x, at.y, at.z + max(0.0, hop))) @ turn(spin * u + rock, rock * 0.7) @ p0.to_3x3().to_4x4()
    fn.hit = f0 + n * FPS
    return fn


def tool():
    """Búa của bố: thép đã dùng lâu, đầy vết xước dài và chấm mòn."""
    ham = Q.hammer()
    worn = grain("worn_steel", (0.10, 0.098, 0.095), (0.52, 0.51, 0.49), scale=90, axis=(1.0, 1.0, 14), bump=0.45, dist=0.0006, rough=0.30, metal=1.0)
    for slot in ham.body.material_slots:
        if slot.material and "steel" in slot.material.name:
            slot.link, slot.material = "OBJECT", worn
    return ham


def flutter(p0, f0, floor, rest=None, v=0.78, swing=0.15, beat=1.05, slow=1.0, side=(1, 0.25), turn0=None):
    """Lông vũ trong không khí: gần như đạt ngay tốc độ giới hạn, chao như chiếc thuyền nhỏ, nghiêng theo hướng đang trượt. p0 = Matrix lúc rời tay."""
    a, at = p0.to_3x3().to_4x4() if isinstance(p0, Matrix) else turn(), p0.translation if isinstance(p0, Matrix) else Vector(p0)
    tau, drift = v / G, Vector((side[0], side[1], 0)).normalized()
    high = at.z - floor
    end = high / v + tau

    def fn(f):
        t = max(0.0, (f - f0) / FPS / slow)
        k = min(t, end)
        env = st(k / 0.55) * (1 - 0.0 * k)
        ph = TAU * k / beat
        lat = swing * env * math.sin(ph)
        tilt = -0.62 * env * math.cos(ph) * (1 - st((k - end + 0.22) / 0.22))
        z = at.z - v * (k - tau * (1 - math.exp(-k / tau))) + 0.030 * env * (math.cos(2 * ph) - 1) * (1 - st((k - end + 0.3) / 0.3))
        yaw = 0.35 * env * math.sin(ph * 0.5 + 0.4)
        ax = Vector((-drift.y, drift.x, 0))
        return Matrix.Translation((at.x + drift.x * lat, at.y + drift.y * lat, max(floor, z))) @ Matrix.Rotation(tilt, 4, ax) @ turn(0.10 * env * math.sin(ph * 1.7), 0, yaw) @ a
    fn.end = f0 + end * FPS * slow
    return fn


def belt(S, who):
    """Thắt lưng thợ mộc bằng da, hai túi, bút chì, thước dây."""
    lea, dark, met = grain("belt_leather", (0.16, 0.075, 0.030), (0.30, 0.155, 0.070), scale=60, bump=0.35, dist=0.0008, rough=0.55), col("belt_dark", (0.055, 0.028, 0.014), rough=0.6), col("belt_metal", (0.62, 0.58, 0.48), rough=0.25, metal=1.0)
    k, c, a, b = Kit(), Vector((0, -0.092, 0.875)), 0.199, 0.158
    ring = [[(c.x + (a + r) * math.cos(t), c.y + (b + r) * math.sin(t), c.z + z) for t in [TAU * i / 60 for i in range(61)]] for r, z in ((0, -0.021), (0.004, -0.020), (0.004, 0.020), (0, 0.021))]
    k.grid(ring, lea).box((0.056, 0.008, 0.052), (0, c.y - b - 0.006, c.z), met, 0.004)
    for s, w in ((-1, 0.13), (1, 0.15)):
        mx = Matrix.Translation((s * (a - 0.006), c.y - 0.01, c.z - 0.085)) @ Matrix.Rotation(s * math.pi / 2, 4, "Z")
        k.box((w, 0.052, 0.165), (0, -0.022, 0), lea, 0.012, mx=mx).box((w * 0.72, 0.034, 0.10), (0, -0.056, -0.028), dark, 0.010, mx=mx).box((w * 1.02, 0.056, 0.012), (0, -0.022, 0.080), dark, 0.003, mx=mx)
        k.tube([(w * 0.25, -0.02, 0.04), (w * 0.27, -0.022, 0.150)], 0.0042, col("pencil", (0.75, 0.36, 0.03), rough=0.4), n=6, mx=mx)
    k.box((0.030, 0.062, 0.062), (0.12, c.y - b + 0.012, c.z - 0.03), col("tape_yellow", (0.72, 0.45, 0.02), rough=0.35), 0.010, (0, 0, -0.55))
    ob = k.ob(f"{who}_belt")
    S.move(ob, lambda g: S.bone(who, "pelvis", g))
    return ob


def crate(at, yaw=0.0, name="crate"):
    """Thùng gỗ đựng hoa quả, nan hở, đầu đinh."""
    wood, iron, k = grain("crate_wood", (0.20, 0.115, 0.055), (0.42, 0.27, 0.14), scale=7, axis=(0.6, 6, 6), bump=0.4, dist=0.002, rough=0.8), col("crate_nail", (0.12, 0.11, 0.10), rough=0.5, metal=0.8), Kit()
    for s in range(3):
        for q in (-1, 1):
            k.box((0.50, 0.014, 0.105), (0, q * 0.185, 0.075 + 0.130 * s), wood, 0.003).box((0.014, 0.37, 0.105), (q * 0.243, 0, 0.075 + 0.130 * s), wood, 0.003)
            for e in (-1, 1):
                k.lathe([(0.0035, 0.0), (0.003, 0.0015), (0, 0.0018)], iron, mx=Matrix.Translation((e * 0.225, q * 0.192, 0.095 + 0.13 * s)) @ Matrix.Rotation(-q * math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi if q > 0 else 0, 4, "X"), n=8)
    for ex in (-1, 1):
        for ey in (-1, 1):
            k.box((0.03, 0.03, 0.39), (ex * 0.222, ey * 0.164, 0.205), wood, 0.003)
    for i in range(4):
        k.box((0.51, 0.088, 0.014), (0, -0.142 + 0.0945 * i, 0.407), wood, 0.003)
    ob = k.ob(name)
    ob.location, ob.rotation_euler = at, (0, 0, yaw)
    return ob


def walt_sits(S, at, yaw, keys=(), look=(0, 0, 1.2), mug=True, act=None):
    """Walt ngồi trên thùng gỗ, hai cốc cà phê: một cốc trong tay phải, một cốc để cạnh chân."""
    m = moves.stand("seated", seed=5, at=at, yaw=yaw, pose=moves.seat_pose(0.42, look=(0, -2, 1.3)))
    put = moves.place(at, yaw)
    inv = put.inverted()
    if mug:
        hold = put @ Vector((-0.13, -0.40, 0.66))
        m = m.but("R", **moves.hand_on(lambda g: hold + Vector((0, 0, 0.010 * math.sin(g / FPS * 1.3))), "R", had=(0.55, -0.80, 0.05), hap=(0.80, 0.55, 0.0), root=m["root"], body=m.pose, curl=0.62))
    m = act(m) if act else m
    S.person("walt", look=WALT, keys=[(0, {"look": tuple(inv @ Vector(look)), **moves.mood("calm", smile=0.3)}, 0), *[(f, {k: (tuple(inv @ Vector(v)) if k == "look" else v) for k, v in kv.items()}, n) for f, kv, n in keys]], **m)
    if S.ghost:
        return
    crate(at, math.radians(yaw), "walt_crate")
    if mug:
        cup = Q.cup(color=(0.70, 0.66, 0.58), hot=False, name="mug_a")
        S.move(cup.root, lambda g: Matrix.Translation(fist(S, "walt", "R", g).translation - Vector((0, 0, 0.045))) @ turn(0, 0, 1.0))
        two = Q.cup(S, color=(0.10, 0.20, 0.26), name="mug_b")
        two.root.location = put @ Vector((0.36, -0.26, 0.05))
        Kit().lathe([(0, 0), (0.09, 0), (0.09, 0.045), (0.085, 0.05), (0, 0.05)], grain("stump", (0.2, 0.12, 0.06), (0.42, 0.28, 0.16), scale=20, bump=0.4), at=tuple(put @ Vector((0.36, -0.26, 0.0))), n=20).ob("mug_base")


def dent(at, r=0.10):
    """Vết lõm búa để lại: đất ẩm, cỏ rạp quanh mép."""
    rnd, soil, k = R.rng(3), grain("soil", (0.030, 0.018, 0.010), (0.085, 0.052, 0.030), scale=40, bump=0.9, dist=0.006, rough=0.95), Kit()
    k.grid([[(r * u * 1.5 * math.cos(t), r * u * math.sin(t), 0.013 + 0.013 * math.exp(-((u - 0.95) / 0.16) ** 2) - 0.020 * max(0, 1 - u * u) + 0.004 * math.sin(t * 7 + u * 9)) for t in [TAU * i / 40 for i in range(41)]] for u in [j / 12 * 1.25 for j in range(13)]], soil)
    ob = k.ob("dent")
    ob.location = at
    R.dots("crumbs", [((at[0] + rnd.uniform(-0.2, 0.2), at[1] + rnd.uniform(-0.15, 0.15), at[2] + rnd.uniform(0.01, 0.035)), rnd.uniform(0.002, 0.006)) for _ in range(46)], soil)
    return ob


def threads(S, name, tops, length, grow, color=(1.0, 0.50, 0.12), power=7.0, r=0.0022, down=-1, tip=0.0):
    """Sợi sáng của lực: tops = [hàm(khung) → điểm đầu]; length, grow = hàm(khung) → mét, 0..1. Xung sáng chạy dọc sợi theo chiều lực kéo. tip > 0: có mũi tên ở cuối."""
    m = R.solid(f"pull_{name}", (0, 0, 0), rough=1.0)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    co, sep, mul, val, add, sin, lift, amp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeValue", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", 26.0
    add.operation, sin.operation, lift.operation = "ADD", "SINE", "MULTIPLY_ADD"
    lift.inputs[1].default_value, lift.inputs[2].default_value = 0.42, 0.62
    amp.operation, amp.inputs[1].default_value = "MULTIPLY", power
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs[2], mul.inputs[0])
    for a, b in ((mul.outputs[0], add.inputs[0]), (val.outputs[0], add.inputs[1]), (add.outputs[0], sin.inputs[0]), (sin.outputs[0], lift.inputs[0]), (lift.outputs[0], amp.inputs[0]), (amp.outputs[0], p.inputs["Emission Strength"])):
        nt.links.new(a, b)
    p.inputs["Emission Color"].default_value = (*color, 1)
    val.name = "flow"
    S.value(val.outputs[0], "default_value", lambda g: -down * g / FPS * 9.0)
    line = Kit().tube([(0, 0, 0), (0, 0, down)], r, m, n=8).mesh(f"thread_{name}")
    head = Kit().lathe([(0, 0), (tip * 0.42, 0), (0, tip)] if down > 0 else [(0, -tip), (tip * 0.42, 0), (0, 0)], m, n=20).mesh(f"tip_{name}") if tip else None
    for i, top in enumerate(tops):
        k = lambda g: max(1e-4, length(g) * grow(g))  # noqa: E731
        ob = Q.put(f"thread_{name}{i}", line)
        ob.visible_shadow = False
        S.move(ob, lambda g, top=top, k=k: Matrix.Translation(top(g)) @ Matrix.Diagonal((1, 1, k(g), 1)), scale=True)
        if head:
            e = Q.put(f"tip_{name}{i}", head)
            e.visible_shadow = False
            S.move(e, lambda g, top=top, k=k: Matrix.Translation(Vector(top(g)) + Vector((0, 0, down * k(g)))) @ Matrix.Scale(max(1e-3, min(1.0, grow(g) * 1.5)), 4), scale=True)
    return m


def swarm(S, name, fn, n, m, r=0.002, long=1.0):
    """Hạt li ti bay theo hàm tuỳ ý: fn(khung) → mảng (n, 3) hoặc (n, 4) với cột cuối = cỡ 0..1. Vị trí từng khung nằm trong một dãy khoá hình nên nhoè chuyển động đúng thật."""
    rnd = R.rng(n + len(name))
    base = [(np.array(e) * (1, 1, long)) for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    size = np.array([rnd.uniform(0.5, 1.35) * r for _ in range(n)])
    local = (np.array(base)[None] * size[:, None, None])
    faces = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]

    def cube(g):
        q = np.asarray(fn(g), float)
        return (q[:, None, :3] + local * (q[:, None, 3:] if q.shape[1] > 3 else 1.0)).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in cube(S.film[0])], [], [tuple(i * 6 + q for q in f) for i in range(n) for f in faces])
    me.materials.append(m)
    ob = Q.put(name, me)
    ob.visible_shadow = False
    ob.shape_key_add(name="base")
    for g, f in zip(S.film, S.frames, strict=True):
        key = ob.shape_key_add(name=f"f{f}", from_mix=False)
        key.data.foreach_set("co", cube(g).astype(np.float32).ravel())
        for at, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            key.value = v
            key.keyframe_insert("value", frame=at)
    R.frame_keys(me.shape_keys, S.frames)
    return ob


def clone(S, name, spots, mesh, wiggle=None):
    """Hàng chục nghìn bản sao của một lưới, gần như không tốn bộ nhớ: mỗi đỉnh của vật cha là một bản sao. wiggle = hàm(khung) → Vector cho cả nhóm."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in spots], [], [])
    dad, kid = Q.put(name, me), Q.put(f"{name}_one", mesh)
    kid.parent, dad.instance_type = dad, "VERTS"
    if wiggle:
        S.move(dad, wiggle)
    return dad


def bend(S, ob, fn, axis="Y"):
    """Uốn cong phiến lông theo hàm(khung) → độ."""
    m = ob.modifiers.new("bulge", "SIMPLE_DEFORM")
    m.deform_method, m.deform_axis = "BEND", axis
    S.value(m, "angle", lambda g: math.radians(fn(g)))


def flow_lines(r, lo, hi, wide, lanes, steps=260):
    """Đường dòng thế quanh khối cầu bán kính r, khí đi lên từ z = lo tới hi: mỗi đường một mảng (khoảng cách tới trục, z), bước đều theo thời gian."""
    curves = []
    for i in range(lanes):
        b = wide * r * math.sqrt((i + 0.5) / lanes)
        x, z, dt, rows = b, lo, (hi - lo) / steps, []
        for _ in range(steps * 3):
            rows.append((x, z))
            d2 = x * x + z * z
            d5 = max(d2, (0.98 * r) ** 2) ** 2.5
            u, w = -1.5 * r ** 3 * x * z / d5, 1 - r ** 3 * (z * z - 0.5 * x * x) / d5
            x, z = x + u * dt, z + max(0.03, w) * dt
            if x * x + z * z < (1.02 * r) ** 2:
                q = 1.02 * r / math.hypot(x, z)
                x, z = x * q, z * q
        curves.append(np.array(rows))
    return curves


def streams(S, name, at, dist, r, *, wide=2.0, rows=6, spokes=14, squash=(1, 1, 1, 1), front=(0, -1), cull=0.35, w=0.0008, k=1.1, power=lambda _g: 1.0):
    """Không khí rẽ quanh vật rơi: những sợi mềm bán trong suốt, vệt sáng trôi ngược lên theo quãng đã rơi. squash = (ngang, sâu, dưới, trên); front = phía máy quay, để trống cho thấy vật."""
    kit, rnd, fr = Kit(), R.rng(12), Vector((*front, 0)).normalized()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, tr, em, co, sep, sub, wave, fac, amp = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ",
                                                                                "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
    run, on = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
    em.inputs[0].default_value, em.inputs[1].default_value = (0.74, 0.88, 1.0, 1), k
    sub.operation, wave.operation, fac.operation, amp.operation = "MULTIPLY_ADD", "SINE", "MULTIPLY_ADD", "MULTIPLY"
    sub.inputs[1].default_value, fac.inputs[1].default_value, fac.inputs[2].default_value = TAU / (1.9 * r), 0.20, 0.25
    for a, b in ((co.outputs["Object"], sep.inputs[0]), (sep.outputs["Z"], sub.inputs[0]), (run.outputs[0], sub.inputs[2]), (sub.outputs[0], wave.inputs[0]), (wave.outputs[0], fac.inputs[0]), (fac.outputs[0], amp.inputs[0]),
                 (on.outputs[0], amp.inputs[1]), (amp.outputs[0], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (em.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    S.value(run.outputs[0], "default_value", lambda g: -dist(g) * TAU / (1.9 * r))
    S.value(on.outputs[0], "default_value", power)
    for i, c in enumerate(flow_lines(r, -5 * r, 5 * r, wide, rows)):
        c = c[: (int(np.argmax(c[:, 1] > 5 * r)) or len(c))]
        pts = c[np.linspace(0, len(c) - 1, 34).astype(int)]
        for j in range(spokes):
            t = TAU * (j + 0.5 * (i % 2) + rnd.uniform(-0.2, 0.2)) / spokes
            if math.cos(t) * fr.x + math.sin(t) * fr.y > cull:
                continue
            kit.tube([(x * math.cos(t) * squash[0], x * math.sin(t) * squash[1], z * squash[2 if z < 0 else 3]) for x, z in pts], w, m, n=6, radii=[max(0.08, math.sin(math.pi * q / 33) ** 0.6) for q in range(34)])
    ob = kit.ob(name)
    ob.visible_shadow = False
    S.move(ob, lambda g: Matrix.Translation(at(g)))
    return ob


def around(n, r, span=(1.6, 1.4), wide=2.4, seed=5, long=1.0):
    """Hạt bụi chảy vòng quanh một vật rơi (hệ của vật, dòng khí đi lên): dòng thế quanh khối cầu bán kính r, phía sau rối nhẹ. Trả về fn(quãng đã rơi, khung) → (n, 4): vị trí, cỡ."""
    rnd = np.random.RandomState(seed)
    lo, hi, steps = -span[0] * r * 2, span[1] * r * 3, 260
    lanes = 40
    curves = flow_lines(r, lo, hi, wide, lanes, steps)
    dt, count = (hi - lo) / steps, steps * 3
    lane, turn_, phase = rnd.randint(0, lanes, n), rnd.uniform(0, TAU, n), rnd.uniform(0, 1, n)
    table = np.stack(curves)
    ends = np.array([np.argmax(c[:, 1] > hi) or count - 1 for c in curves])

    def fn(dist, g):
        T = ends[lane] * dt
        s = (phase * T + dist) % T
        i = np.minimum((s / dt), count - 2)
        j = i.astype(int)
        p = table[lane, j] + (table[lane, j + 1] - table[lane, j]) * (i - j)[:, None]
        wake = np.clip(p[:, 1] / (2 * r), 0, 1) * np.clip(1.6 - p[:, 0] / r, 0, 1)
        t = g / FPS
        x = p[:, 0] * np.cos(turn_) * long + wake * r * 0.5 * np.sin(t * 5 + phase * 40)
        y = p[:, 0] * np.sin(turn_) + wake * r * 0.5 * np.cos(t * 4 + phase * 60)
        u = s / T
        return np.stack([x, y, p[:, 1], np.clip(np.minimum(u, 1 - u) * 9, 0, 1)], 1)
    return fn


def mote_mat(name="mote", k=2.4):
    return col(name, (0.86, 0.93, 1.0), glow=k, rough=1.0)


def evening(S, sun=(64, 25), more=0.35, face=None, power=34):
    """Sân chiều muộn. face = (chỗ đèn, chỗ nhìn): hắt ấm lên mặt để thấy rõ mắt trên màn hình điện thoại, viền trời lạnh giữ nguyên."""
    out = places.backyard(S, sun=sun)
    S.exposure += more
    if face:
        places.soft(face[0], face[1], power, (1.0, 0.84, 0.66), 1.3)
    return out


def flatten(S, at, hit, n=70, r=0.20):
    """Cỏ rạp và đất văng quanh búa đúng lúc búa chạm."""
    rnd, blade, k = R.rng(21), grain("pressed_grass", (0.045, 0.085, 0.018), (0.15, 0.19, 0.05), scale=30, rough=0.8), Kit()
    for _ in range(n):
        a, d, ln = rnd.uniform(0, TAU), rnd.uniform(0.02, r * 0.55), rnd.uniform(0.05, 0.10)
        u, w = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * 0.0024
        p = u * d + Vector((0, 0, 0.012))
        k.add([p - w, p + w, p + u * ln * 0.5 + w + Vector((0, 0, 0.016)), p + u * ln * 0.5 - w + Vector((0, 0, 0.016)), p + u * ln + Vector((0, 0, 0.004))], [(0, 1, 2, 3), (3, 2, 4)], blade)
    S.move(k.ob("flattened"), lambda g: Matrix.Translation(at) @ Matrix.Diagonal((max(0.01, st((g - hit) / 3)),) * 2 + (max(0.01, st((g - hit) / 3)), 1)), scale=True)
    for i in range(22):
        a, up, out, f0 = rnd.uniform(0, TAU), rnd.uniform(0.6, 1.7), rnd.uniform(0.15, 0.6), hit - 0.5
        ob = R.dots(f"clod{i}", [((0, 0, 0), rnd.uniform(0.0025, 0.0065))], grain("clod", (0.03, 0.02, 0.01), (0.09, 0.055, 0.03), rough=0.95))
        S.move(ob, lambda g, a=a, up=up, out=out, f0=f0: (lambda t: Vector(at) + Vector((math.cos(a) * out * t, math.sin(a) * out * t, max(-0.01, up * t - 0.5 * G * t * t) if g > f0 else -0.1)))(min(2 * up / G, max(0.0, (g - f0) / FPS))))
