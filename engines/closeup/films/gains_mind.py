"""D-057 — phim gains, nửa sau: xe hơi (động cơ và bàn ga), dãy người tập một bên, và phòng yên tĩnh nơi người ta chỉ tưởng tượng mình đang nâng tạ."""
import math

import bmesh
import bpy
import figure as F
import gains_kit as GK
import inner
import inside
import moves
import moves_core as MC
import numpy as np
import places
import props as Q
import rig as R
import wardrobe
from gains_kit import FPS, TAU, along, arm_nerve, bell, key_light, lifter, mood, st, turn
from gains_life import dial, grip_at, lab, needle
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from props import Kit, col, grain

J = F.J


# ================================================================ C10: động cơ vẫn thế, chỉ mới tìm ra bàn ga
def hood_glass(names, box, fn):
    """Vật liệu của xe trong vùng nắp ca-pô tan thành vỏ kính theo fn(g) 0..1. box = (y đầu, y cuối, z dưới, nửa bề ngang)."""
    def cut(m, S):
        nt = m.node_tree
        n = inside.Nodes(nt)
        out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
        old = out.inputs["Surface"].links[0].from_socket
        geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        x, y, z = sep.outputs
        v = nt.nodes.new("ShaderNodeValue")
        S.value(v.outputs[0], "default_value", fn)
        on = n.op("MULTIPLY", n.step(y, box[0], box[0] + 0.05), n.op("SUBTRACT", 1.0, n.step(y, box[1] - 0.05, box[1])))
        on = n.op("MULTIPLY", on, n.op("MULTIPLY", n.step(z, box[2], box[2] + 0.05), n.op("SUBTRACT", 1.0, n.step(n.op("ABSOLUTE", x), box[3] - 0.05, box[3]))))
        tr, em, shell, mix, lw = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
        lw.inputs[0].default_value = 0.4
        em.inputs[0].default_value, em.inputs[1].default_value = (0.55, 0.75, 1.0, 1), 0.45
        nt.links.new(n.op("POWER", lw.outputs["Facing"], 2.2), shell.inputs[0])
        nt.links.new(tr.outputs[0], shell.inputs[1])
        nt.links.new(em.outputs[0], shell.inputs[2])
        nt.links.new(n.op("MULTIPLY", on, v.outputs[0]), mix.inputs[0])
        nt.links.new(old, mix.inputs[1])
        nt.links.new(shell.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return cut


def engine(S, at, rpm):
    """Động cơ bốn xi-lanh nhỏ: thân nhôm, nắp máy, cổ hút, dây đai và quạt quay theo rpm(g) vòng/giây."""
    root = Q.empty("engine", at)
    alu, blk, red, st_ = grain("cast_alu", (0.30, 0.30, 0.31), (0.50, 0.50, 0.50), scale=60, bump=0.5, dist=0.001, rough=0.45, metal=0.8), col("eng_black", (0.03, 0.03, 0.033), rough=0.5), col("eng_red", (0.50, 0.05, 0.03), rough=0.4, coat=0.4), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0)
    k = Kit()
    k.box((0.46, 0.24, 0.26), (0, 0, 0.13), alu, 0.02).box((0.44, 0.20, 0.08), (0, 0, 0.30), alu, 0.015).box((0.42, 0.16, 0.05), (0, 0, 0.36), red, 0.016)
    for i in range(4):
        x = -0.15 + 0.10 * i
        k.lathe([(0, 0.05), (0.016, 0.05), (0.020, 0.0)], blk, (x, 0, 0.385), n=16).tube([(x, 0, 0.43), (x + 0.02, -0.06, 0.45), (0.19, -0.10, 0.42)], 0.006, blk, n=7, res=5)
        k.tube([(x, 0.10, 0.28), (x, 0.17, 0.30), (x, 0.20, 0.24)], 0.021, alu, n=14, res=5).box((0.012, 0.250, 0.20), (x + 0.05, 0, 0.12), alu, 0.003)
    k.tube([(-0.20, 0.20, 0.24), (0.20, 0.20, 0.24)], 0.034, blk, n=18).lathe([(0, 0.0), (0.075, 0.0), (0.085, 0.02), (0.085, 0.07), (0, 0.075)], blk, (0.33, 0.12, 0.26), n=30).tube([(0.20, 0.20, 0.24), (0.28, 0.18, 0.28), (0.33, 0.12, 0.30)], 0.026, blk, n=14, res=5)
    k.box((0.17, 0.13, 0.15), (-0.40, 0.10, 0.12), blk, 0.012).lathe([(0, 0), (0.045, 0), (0.045, 0.012), (0, 0.012)], col("cap_yellow", (0.70, 0.50, 0.02), rough=0.4), (-0.10, 0, 0.386), n=20)
    k.ob("engine_block", root)
    for i, (y, z, r, q) in enumerate(((0.0, 0.09, 0.065, 1.0), (0.05, 0.28, 0.045, 1.45), (-0.09, 0.22, 0.036, 1.8))):
        w = Kit().lathe([(0, -0.018), (r * 0.5, -0.018), (r * 0.6, -0.008), (r * 0.94, -0.010), (r, -0.014), (r, 0.014), (0, 0.014)], st_, axis="X", n=32)
        for j in range(3):
            w.lathe([(0, -0.020), (r * 0.14, -0.020), (r * 0.14, 0)], blk, (0, r * 0.72 * math.cos(j * 2.1), r * 0.72 * math.sin(j * 2.1)), "X", 12)
        ob = w.ob(f"pulley{i}", root)
        S.move(ob, lambda g, y=y, z=z, q=q: Matrix.Translation((-0.262, y, z)) @ turn(rpm.turns(g) * TAU * q, 0, 0))
    b = Kit()
    pts = [(-0.262, 0.0 + 0.066 * math.cos(t), 0.09 + 0.066 * math.sin(t)) for t in np.linspace(math.pi * 1.05, TAU * 0.98, 12)] + [(-0.262, 0.05 + 0.046 * math.cos(t), 0.28 + 0.046 * math.sin(t)) for t in np.linspace(-0.1, 2.2, 8)] + [(-0.262, -0.09 + 0.037 * math.cos(t), 0.22 + 0.037 * math.sin(t)) for t in np.linspace(1.8, 3.3, 7)]
    b.tube([*pts, pts[0]], 0.006, blk, n=6)
    b.ob("belt", root)
    return root


def spinner(rate):
    """rate(g) vòng/giây → đối tượng có .turns(g) = số vòng đã quay (cộng dồn theo khung phim)."""
    memo = {}

    def turns(g):
        g = int(round(g))
        if g not in memo:
            a = max((q for q in memo if q < g), default=None)
            if a is None:
                memo[g] = 0.0
            else:
                memo[g] = memo[a] + sum(rate(q) / FPS for q in range(a, g))
        return memo[g]
    rate.turns = turns
    return rate


def parking(S):
    """Bãi đỗ sau phòng tập lúc chập tối: tường gạch, dãy cửa sổ sáng đèn, cột đèn, người chạy bộ trên vỉa hè."""
    places.begin(S, far=500.0, exposure=0.42)
    places.dome(S, sun=(-38, 3), nishita=0.075, air=(0.44, 0.40, 0.52), clouds=0.5, lit=(1.5, 0.75, 0.55), shade=(0.30, 0.30, 0.42), stars=0.0)
    places.plane("lot", -40, 40, -30, 7.2, places.asphalt_mat("lot", wet=0.35))
    k, white, curb = Kit(), col("line_white", (0.62, 0.61, 0.57), rough=0.7), grain("curb", (0.24, 0.235, 0.22), (0.40, 0.39, 0.37), scale=8, bump=0.3, dist=0.003, rough=0.9)
    for i in range(-3, 5):
        k.box((0.11, 4.8, 0.004), (-1.45 + 2.9 * i, 0.2, 0.002), white)
    k.box((60, 0.16, 0.14), (0, 4.4, 0.07), curb, 0.02).box((60, 2.3, 0.12), (0, 5.6, 0.06), curb, 0.0)
    brick, frame, lit = places.tiles("gym_out", (0.19, 0.105, 0.075), (0.11, 0.09, 0.08), (0.24, 0.075), 0.8, turn=(math.pi / 2, 0, 0)), col("win_black", (0.02, 0.021, 0.023), rough=0.4), col("win_warm", (1.0, 0.72, 0.42), rough=0.5, glow=2.0)
    k.box((26, 0.4, 0.75), (0, 7.2, 0.375), brick).box((26, 0.4, 2.4), (0, 7.2, 4.3), brick).box((26, 0.5, 0.14), (0, 7.15, 5.55), curb, 0.02)
    for i in range(-4, 5):
        x = 2.9 * i
        k.box((0.45, 0.4, 2.4), (x + 1.45, 7.2, 1.95), brick).box((2.45, 0.02, 2.35), (x, 7.55, 1.95), lit)
        for q in (-1.2, 0, 1.2):
            k.box((0.05, 0.10, 2.4), (x + q, 7.08, 1.95), frame, 0.004)
        k.box((2.45, 0.10, 0.05), (x, 7.08, 2.55), frame, 0.004)
    k.ob("gym_outside")
    for i in range(3):
        d = R.area((-2.9 + 2.9 * i, 6.7, 2.2), (-2.9 + 2.9 * i, 3.0, 0.3), 60, (1.0, 0.70, 0.42), 2.2, size_y=1.8)
        d.visible_camera = False
    Q.put("lamp", places.lamppost(4.4, True, "park")).location = (-3.4, 4.9, 0.12)
    Q.car_far("blue", "suv", name="park1").location = (4.35, 0.5, 0)
    walk = Q.empty("pavement", (0, 0, 0.12))
    for i, (y, x0, v, sh) in enumerate(((5.3, -3.6, 2.5, (0.62, 0.20, 0.06)), (5.9, -2.6, 2.45, (0.06, 0.26, 0.34)))):
        o = Q.bystander(S, lambda g, x0=x0, v=v, y=y: (x0 + v * (g - S.f("C10", 0)) / FPS, y, 90, v * g / FPS), "run", shirt=sh, pants=(0.02, 0.022, 0.03), seed=4 + i, name=f"jogger{i}")
        o.parent = walk
    places.trees(S, "lot_trees", [(-7.5, 6.0, 0, 0.8), (8.5, 6.0, 0, 0.9)], "oak", variants=1, leaves=9000)


def c10(S):
    """Xe nhỏ của Tess trong bãi: nắp ca-pô hoá kính, vẫn động cơ bé tí ấy."""
    f0, big = S.f("C10", 0), S.f("C10", "bigger")
    S.track("engine", lambda _g: Vector((0.0, -1.42, 0.70)))
    if S.ghost:
        return
    parking(S)
    Q.car("red", "hatch", 0, name="tess_car")
    cut = hood_glass(None, (-1.98, -0.92, 0.60, 0.74), along([(f0 + 3, 0.0), (big - 2, 1.0)]))
    for ob in [o for o in bpy.data.objects if o.name.startswith("tess_car") and o.type == "MESH"]:
        for q in ob.material_slots:                                                 # xe gắn sơn theo VẬT (link OBJECT), không theo lưới
            m = q.material
            if m and m.use_nodes and not any(w in m.name for w in ("lamp", "light", "glow", "tyre", "rubber", "rim")):
                m2 = m.copy()
                q.link = "OBJECT"
                q.material = m2
                cut(m2, S)
    rpm = spinner(lambda g: 2.6)
    e = engine(S, (0, 0, 0), rpm)
    e.rotation_mode = "XYZ"
    S.move(e, lambda g: Matrix.Translation((0.02 + 0.0012 * math.sin(g * 2.4), -1.42, 0.42 + 0.0014 * math.sin(g * 3.1))) @ Matrix.Scale(0.98, 4))
    bay = Kit().box((1.34, 0.98, 0.02), (0, -1.42, 0.36), col("bay", (0.035, 0.036, 0.04), rough=0.6)).box((1.34, 0.02, 0.36), (0, -0.92, 0.54), col("bay", (0.035, 0.036, 0.04), rough=0.6))
    bay.ob("engine_bay")
    R.area((-0.5, -1.9, 1.7), (0, -1.42, 0.6), 18, (1.0, 0.82, 0.62), 0.5).visible_camera = False
    R.area((-2.6, -4.2, 2.6), (0, -1.0, 0.7), 150, (1.0, 0.72, 0.50), 2.4).visible_camera = False
    R.area((2.8, -2.0, 2.0), (0, -1.0, 0.8), 60, (0.46, 0.60, 1.0), 1.6).visible_camera = False


def c10ped(S):
    """Siêu cận hốc chân: giày của Tess trước giờ chỉ tì hờ, giờ nhấn bàn ga xuống sàn."""
    gas, ped = S.f("C10", "gas"), S.f("C10", "pedal")
    press = lambda f: 0.10 * st((f - gas + 14) / 8) * (1 - st((f - gas + 4) / 5)) + st((f - gas - 1) / 13)
    m = moves.driver([], at=(0, 0, 0.25), size=0.94)
    foot = lambda f: (1.0, (17 * press(f), 0, 0))
    m = m.plus({"+ftrR": foot, "+ftR": lambda f: (1.0, (0, -0.012 * press(f), -0.004 * press(f)))})
    S.person("tess", look={**GK.TESS, "socks": "#c9c6bd"}, size=0.94, **m, keys=[(-5, mood("curious", 0.6), 1), (ped, mood("joy", 0.8), 8)])
    S.track("shoe", lambda g: S.bone("tess", "footR", g) @ J["ballR"])
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.15)
    S.sky((0.10, 0.09, 0.12), 0.5)
    ball = S.bone("tess", "footR", gas - 20) @ J["ballR"]

    def sole(g):                                                                    # khung bàn đạp dưới đế giày: z = gót → mũi, −y = mặt cao su áp vào đế
        b = S.bone("tess", "footR", g)
        r = b.to_3x3().normalized()
        z, y = (r @ Vector((0, -1, 0))).normalized(), (r @ Vector((0, 0, -1))).normalized()
        at = b @ Vector((J["ballR"].x, J["ballR"].y + 0.015, F.LO - MC.SHOE))
        return Matrix.Translation(at + y * (0.0152 + 0.004 * (1 - press(g))) - z * 0.052 + y.cross(z) * 0.010) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()
    k, carpet, mat_, plas = Kit(), grain("car_carpet", (0.050, 0.050, 0.054), (0.13, 0.13, 0.135), scale=420, bump=1.1, dist=0.004, rough=0.95), grain("car_mat", (0.030, 0.030, 0.032), (0.070, 0.070, 0.074), scale=30, bump=0.5, dist=0.003, rough=0.75), col("dash_plastic", (0.075, 0.077, 0.082), rough=0.5, noise=0.3, scale=500)
    k.box((1.6, 1.5, 0.02), (0, -0.35, -0.011), carpet).box((0.50, 0.55, 0.012), (0.02, -0.42, 0.004), mat_, 0.006)
    for i in range(9):
        k.box((0.40, 0.010, 0.006), (0.02, -0.62 + 0.05 * i, 0.012), mat_, 0.002)
    y1 = ball.y - 0.190
    k.box((1.6, 0.02, 0.70), (0, y1 - 0.11, 0.26), carpet, 0, (0.42, 0, 0)).box((1.6, 0.50, 0.03), (0, y1 + 0.16, 0.60), plas, 0.01, (0.10, 0, 0)).box((0.05, 1.1, 0.44), (0.44, -0.55, 0.22), plas, 0.02)
    k.box((0.012, 0.80, 0.014), (0.412, -0.50, 0.30), col("door_light", (1.0, 0.62, 0.30), rough=0.5, glow=3.0), 0.004).box((0.05, 0.60, 0.04), (0.405, -0.50, 0.10), col("trim_alu", (0.50, 0.50, 0.51), rough=0.3, metal=1.0), 0.008)
    k.ob("footwell")
    rub, alu = col("pedal_rubber", (0.022, 0.022, 0.024), rough=0.7), grain("pedal_alu", (0.46, 0.46, 0.47), (0.70, 0.70, 0.70), scale=200, axis=(1, 0.05, 1), bump=0.15, dist=0.0004, rough=0.32, metal=1.0)

    def plate(w, h, name, rows):
        q = Kit().box((w, 0.007, h), (0, 0, h / 2), alu, 0.003).box((w * 0.80, 0.010, h * 0.92), (0, -0.0045, h / 2), rub, 0.004)
        for i in range(rows):
            for j in (-1, 0, 1):
                q.lathe([(0, 0.0), (0.0052, 0.0), (0.0052, -0.0045), (0.0038, -0.006), (0, -0.006)], alu, (j * w * 0.24, -0.0092, h * (0.10 + 0.80 * i / (rows - 1))), "Y", 14)
        q.box((0.016, 0.012, 0.22), (0, 0.045, h + 0.060), alu, 0.003, (-0.55, 0, 0))
        return q.ob(name)
    hinge = Vector((ball.x, ball.y + 0.045, 0.020))

    def gas_mx(g):
        return Matrix.Translation(hinge) @ turn(math.radians(40 + 14 * press(g)), 0, 0) @ turn(0, 0, math.pi)

    S.move(plate(0.082, 0.205, "gas_pedal", 8), gas_mx)
    plate(0.100, 0.075, "brake_pedal", 4).matrix_basis = Matrix.Translation((ball.x + 0.125, ball.y - 0.105, 0.125)) @ turn(math.radians(40), 0, 0) @ turn(0, 0, math.pi)
    R.area((ball.x - 0.42, ball.y + 0.42, 0.52), tuple(ball), 5, (1.0, 0.80, 0.60), 0.35).visible_camera = False
    R.area((ball.x + 0.30, ball.y + 0.05, 0.52), tuple(ball), 3, (1.0, 0.62, 0.34), 0.5).visible_camera = False
    dash = R.area((ball.x - 0.05, ball.y - 0.02, 0.55), (ball.x, ball.y, 0), 6, (0.50, 0.72, 1.0), 0.4)
    dash.visible_camera = False
    S.value(dash.data, "energy", lambda g: 1.5 + 4.5 * press(g))                         # đồng hồ sáng lên theo ga


# ================================================================ C17: bên nghỉ cũng khoẻ lên
def aglow(S, who, spots, r, fn, power=1.5, color=(1.0, 0.40, 0.10)):
    """Người nền: một chi hửng sáng từ bên trong, bám theo dáng (toạ độ lưới = dáng đứng gốc)."""
    pts = [J[a] if isinstance(a, str) else Vector(a) for a in spots]
    for ob in [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "MESH"]:
        co = inner.co_of(ob)
        d = np.full(len(co), 9.0)
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a), np.array(b)
            t = np.clip((co - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(co - a - t[:, None] * (b - a), axis=1))
        side = np.sign(pts[0].x)
        inner.write(ob, "aglow", np.clip(1 - d / r, 0, 1) * (co[:, 0] * side > 0.02))
        for i, m in enumerate(ob.data.materials):
            if not m or not m.use_nodes:
                continue
            m = m.copy()
            ob.data.materials[i] = m
            p = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if not p:
                continue
            n = inside.Nodes(m.node_tree)
            v = m.node_tree.nodes.new("ShaderNodeValue")
            S.value(v.outputs[0], "default_value", fn)
            p.inputs["Emission Color"].default_value = (*color, 1)
            n.links.new(n.op("MULTIPLY", n.op("POWER", GK.fac(n, "aglow"), 1.4), n.op("MULTIPLY", v.outputs[0], power)), p.inputs["Emission Strength"])


ROW = (
    {"build": "woman", "skin": "#e0b08c", "hair": "#8d8a86", "hairdo": "bob", "top": "tee:#2f6f73", "bottom": "leggings:#23262d", "shoes": "runners:#d9d5cb"},
    {"build": "man", "skin": "#6b4028", "hair": "#120c08", "hairdo": "short", "top": "tee:#c06a3a", "bottom": "shorts:#22262e", "shoes": "runners:#dcdcd6"},
    {"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "ponytail", "top": "tee:#c9b24a", "bottom": "leggings:#2b3038", "shoes": "runners:#e8e4dc"},
    {"build": "man", "skin": "#d8a583", "hair": "#b0aca6", "hairdo": "short", "top": "tee:#5b6fa8", "bottom": "joggers:#2b3038", "shoes": "sneakers:#d9d5cb"},
    {"build": "man", "skin": "#b98260", "hair": "#20140e", "hairdo": "curly", "top": "tee:#7a9a5a", "bottom": "shorts:#1e2430", "shoes": "runners:#dcdcd6"},
)


def c17(S):
    """Dãy người mọi lứa tuổi, mỗi người chỉ tập tay phải; tay trái buông yên mà hửng sáng từ bên trong."""
    f0, rest = S.f("C17", 0), S.f("C17", "resting")
    ms = []
    for i, look in enumerate(ROW):
        e = lambda f, i=i: 0.5 - 0.5 * math.cos((f - f0) / 42 * TAU + 1.3 * i)
        m = lifter(e, heavy=0.5, at=(0.55 - 0.42 * i, -0.75 + 0.95 * i, 0), yaw=8, size=0.95 if look["build"] == "woman" else 1.0, seed=3 + i)
        if i == 0:                                                                  # người gần máy nhất dựng đủ mặt, tay
            S.person("v0", look=look, **m, size=0.95, keys=[(-5, {**mood("focus"), "look": (0, -3, 1.4)}, 1), (rest, {**mood("curious", 0.8), "look": (0.35, -0.5, 0.9)}, 9)])
        else:
            S.person(f"v{i}", look=look, extra=True, size=0.95 if look["build"] == "woman" else 1.0, **m)
        ms.append(m)
    S.track("hand0", lambda g: ms[0].world("haL", g))
    S.track("hand1", lambda g: ms[1].world("haL", g))
    if S.ghost:
        return
    places.gym(S, time="day", people=False, mirror="W")
    glow = lambda f: st((f - rest + 10) / 16) * (0.8 + 0.2 * math.sin(f / 6))
    for i, m in enumerate(ms):
        bell(S, m, (3, 7, 5, 4, 8)[i], f"bell{i}", who=f"v{i}", q="R")
        aglow(S, f"v{i}", ("elL", "wrL", "haL"), 0.085, glow, 1.0, (1.0, 0.20, 0.03))
    key_light((-1.1, -3.0, 2.0), (0.3, -0.4, 1.1), 60, size=1.2)


def c17grip(S):
    """Bàn tay nghỉ bóp lực kế; kim vượt qua vạch cũ một quãng ngắn."""
    tw = S.f("C17", "twelve")
    seat, at = 0.45, (0.0, 0.0, 0.0)
    pose = moves.seat_pose(seat, look=(0.2, -0.6, 0.8))
    m = moves.stand("seated", seed=5, at=at, size=0.95, pose=pose)
    sq = along([(S.f("C17", "about") - 4, 0.0), (tw + 6, 0.93), (tw + 16, 1.0), (S.f("C17", 1) + 4, 0.97)])
    hold = Vector((0.20, -0.40, 0.79))
    m = m.but("L", **moves.hand_on(lambda f: hold + Vector((0, 0, 0.0015 * math.sin(f * 2.2) * sq(f))), "L", had=(-0.30, -0.93, 0.20), hap=(-0.90, 0.22, -0.10), root=m["root"], body=m.pose, curl=lambda f: 0.74 + 0.16 * sq(f), out=0.6))
    S.person("v0", look=ROW[0], size=0.95, **m, keys=[(-5, {**mood("strain", 0.5), "look": (0.15, -0.50, 0.75)}, 1), (tw + 8, {**mood("surprise", 0.7, smile=0.4), "look": (0.18, -0.55, 0.78)}, 8)])
    S.track("gauge", lambda g: hold + Vector((-0.012, -0.030, 0.085)))
    for i, x in enumerate((0.85, 1.55)):
        S.person(f"b{i}", look=ROW[1 + 2 * i], extra=True, **lifter(lambda f, i=i: 0.5 - 0.5 * math.cos(f / 42 * TAU + i), at=(x - 0.7, 1.7 + 0.5 * i, 0), size=1.0))
    if S.ghost:
        return
    places.gym(S, time="day", people=False)
    GK.wood_bench((0, 0.03, 0), 0)
    k, body, st_, m_face, mk = Kit(), col("dyn_grey", (0.30, 0.31, 0.33), rough=0.38, metal=0.7), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0), col("dial_face", (0.80, 0.79, 0.74), rough=0.5), col("dial_mark", (0.02, 0.02, 0.022), rough=0.6)
    base = lambda g: grip_at(S, "v0", "L", g)
    face0 = Vector((-0.22, -1.0, 0.32)).normalized()
    up = base(tw).to_3x3().col[0]
    up = up if up.z > 0 else -up
    y = -face0
    z = (up - y * up.dot(y)).normalized()
    fr = Matrix((y.cross(z), y, z)).transposed().to_4x4()                            # khung lực kế: z dọc hai càng, −y là mặt đồng hồ
    frame = lambda g: Matrix.Translation(base(g).translation) @ fr
    k.box((0.020, 0.026, 0.125), (-0.022, 0, 0.010), body, 0.008).box((0.075, 0.024, 0.016), (0, 0, -0.055), body, 0.005).box((0.075, 0.024, 0.016), (0, 0, 0.072), body, 0.005)
    dial(k, Matrix.Translation((0, 0.004, 0.120)), 0.040, m_face, mk)
    ob = k.ob("dynamometer")
    S.move(ob, frame)
    lever = Kit().box((0.018, 0.024, 0.112), (0, 0, 0), st_, 0.008).ob("lever")
    S.move(lever, lambda g: frame(g) @ Matrix.Translation((0.026 - 0.006 * sq(g), 0, 0.008)))
    dm = lambda g: frame(g) @ Matrix.Translation((0, 0.004, 0.120))
    needle(S, dm, 0.040, lambda _g: 0.60, (0.30, 0.31, 0.33), "old", -0.092, w=0.020)
    needle(S, dm, 0.040, lambda g: 0.06 + 0.61 * sq(g) + 0.004 * math.sin(g * 1.9) * sq(g), (0.80, 0.05, 0.02), "new", -0.115)
    key_light((-0.55, -1.25, 1.35), (0.1, -0.35, 0.85), 12, size=0.4)


# ================================================================ C18–C20: phòng yên tĩnh
SAM = {"build": "man", "age": "old", "skin": "#d3a184", "hair": "#b9b5ae", "hairdo": "short", "beard": "beard", "top": "sweater:#7c3f34", "bottom": "trousers:#3b4148", "shoes": "sneakers:#6b5a48"}
SEAT = 0.44


def armchair(name="armchair", color=(0.16, 0.21, 0.22), at=(0, 0, 0), yaw=0.0):
    """Ghế bành vải: đệm ngồi, lưng tựa cong, hai tay vịn dày có gối nhỏ, chân gỗ. Gốc trên sàn, dưới hông người ngồi."""
    k, m, pil, leg = Kit(), places.linen(f"chair_{name}", color), places.linen("pillow_oat", (0.52, 0.47, 0.38)), places.oak("chair_leg", (0.20, 0.12, 0.06), (0.36, 0.23, 0.13), "Z", 0.45)
    k.box((0.60, 0.62, 0.17), (0, -0.05, SEAT - 0.100), m, 0.055).box((0.92, 0.72, 0.14), (0, 0.02, 0.265), m, 0.04)
    k.box((0.66, 0.19, 0.70), (0, 0.315, 0.735), m, 0.080, (-0.17, 0, 0)).box((0.52, 0.09, 0.42), (0, 0.205, 0.720), pil, 0.042, (-0.17, 0, 0))
    for s in (-1, 1):
        k.box((0.165, 0.70, 0.36), (s * 0.385, 0.0, 0.415), m, 0.065).box((0.150, 0.46, 0.055), (s * 0.385, -0.11, 0.612), pil, 0.026)
        for y in (-0.27, 0.28):
            k.tube([(s * 0.37, y, 0.21), (s * 0.40, y * 1.08, 0.0)], 0.019, leg, n=12, radii=[1, 0.65])
    ob = k.ob(name)
    ob.location, ob.rotation_euler = at, (0, 0, math.radians(yaw))
    sub = ob.modifiers.new("soft", "SUBSURF")                                       # hộp vát thành đệm tròn
    sub.levels = sub.render_levels = 2
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    bm = bmesh.new()                                                                # mặt vát của Kit.box không cùng chiều: chia nhỏ sẽ nhăn nếu không xoay lại
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def resting(at, yaw=0.0, seed=3, size=1.0, but=()):
    """Ngồi ngả trong ghế bành, hai tay nằm trên gối của tay vịn."""
    pose = moves.seat_pose(SEAT, look=(0, -3, 1.0))
    m = moves.stand("seated", seed=seed, at=at, yaw=yaw, size=size, pose=pose, look=(0, -3, 1.0))
    root = m["root"]
    for q, x in (("R", -1), ("L", 1)):
        if q in but:
            continue
        m = m.but(q, **moves.hand_on(lambda f, x=x: root(f) @ Vector((x * 0.372, -0.300, 0.672)), q, had=(-x * 0.06, -0.99, -0.06), hap=(0, 0.05, -1), root=root, body=m.pose, curl=0.22, out=0.8))
    return m


def cap(who, name="cap"):
    """Mũ đo điện não: lưới vải mỏng ôm đầu, các nút điện cực, bó dây rủ ra sau gáy."""
    k, cloth, dot, wire = Kit(), Q.fabric("cap_net", (0.62, 0.66, 0.70), 420), col("electrode", (0.05, 0.30, 0.36), rough=0.35, coat=0.5), col("cap_wire", (0.16, 0.17, 0.18), rough=0.5)
    c, trees = Vector((0, -0.066, 1.532)), []
    for ob in [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "MESH" and not o.name.startswith((f"{who}:bone", f"{who}:flesh"))]:
        co = [tuple(p) for p in inner.co_of(ob)]
        fs = [tuple(p.vertices) for p in ob.data.polygons if co[p.vertices[0]][2] > 1.42]
        if fs:
            trees.append(BVHTree.FromPolygons(co, fs))

    def far(d):
        """Ngoài cùng của tóc và da theo hướng d (tính từ tâm sọ): mũ phải trùm lên tóc, không chìm vào tóc."""
        hits = [(h - c).length for t in trees for h in [t.ray_cast(c + d * 0.4, -d, 0.4)[0]] if h is not None]
        return min(0.150, max([0.085, *hits]))
    ring = {}

    def on(a, b, k_=1.0):
        key = (round(a % TAU, 3), round(b, 3))
        d = Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)))
        if key not in ring:
            ring[key] = sum(far((d + Vector(q) * 0.16).normalized()) for q in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) / 7 + 0.0045
        return c + d * ring[key] * k_
    rows = []
    for b in np.linspace(0.02, math.pi / 2, 16):
        rows.append([tuple(on(a, max(0.0, b - 0.0) + 0.34 * max(0.0, -math.sin(a)) * (1 - b / (math.pi / 2)), 1.0)) for a in np.linspace(0, TAU, 49)])
    k.grid(rows, cloth)
    back = Vector((0, 0.075, 1.44))
    for i, b in enumerate((0.42, 0.75, 1.10, 1.45)):
        cnt = (9, 8, 6, 1)[i]
        for j in range(cnt):
            a = TAU * (j + 0.5 * (i % 2)) / cnt
            b2 = b + 0.30 * max(0.0, -math.sin(a)) * (1 - b / (math.pi / 2))
            p, up = on(a, b2, 1.0), on(a, b2, 1.10) - on(a, b2, 1.0)
            mx = Matrix.Translation(p) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4()
            k.lathe([(0.0098, -0.002), (0.0098, 0.0045), (0.0065, 0.0065), (0, 0.0065)], dot, n=16, mx=mx)
            top = p + up.normalized() * 0.009
            k.tube([top, (top + back) / 2 + (top - c) * 0.32 + Vector((0, 0.03, 0.01)), back + Vector((0.004 * math.cos(j), 0.0, 0.004 * math.sin(j)))], 0.0011, wire, n=5, res=6)
    k.tube([back, back + Vector((0.01, 0.055, -0.07)), back + Vector((0.03, 0.075, -0.22))], 0.0065, wire, n=10, res=6)
    ob = k.ob(f"{who}_{name}")
    return GK.wear(who, ob)


def matte():
    """Đèn studio không soi bóng thành ô trắng trên kính cửa sổ."""
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        ob.visible_glossy = ob.visible_transmission = False


def quiet(S, weather="rain"):
    lab(S, 2004)
    rug = places.linen("rug_quiet", (0.40, 0.36, 0.30))
    Kit().box((3.2, 2.4, 0.016), (0, -0.25, 0.008), rug, 0.006).ob("rug")
    armchair("chair_sam", (0.13, 0.20, 0.215))
    if weather == "rain":
        places.rain(S, box=(5, 2.4, 5), n=700, center=(0, 3.9, 2.0), wind=0.25)
        drops(S)


def drops(S, seed=5):
    """Giọt mưa bám rồi chạy ngoằn ngoèo trên kính."""
    m, rnd = Q.glass("drop_glass", (0.90, 0.95, 1.0), 1.33), R.rng(seed)
    R.dots("drops", [(np.array([rnd.uniform(-1.5, 1.3), 2.285, rnd.uniform(1.0, 2.4)]), rnd.uniform(0.002, 0.0055)) for _ in range(260)], m, seg=1)
    for i in range(16):
        x, z0, v, t0 = rnd.uniform(-1.45, 1.25), rnd.uniform(1.5, 2.6), rnd.uniform(0.10, 0.32), rnd.uniform(0, 200)
        ob = Kit().tube([(0, 0, 0), (0.002, 0, 0.03), (-0.001, 0, 0.075)], 0.0045, m, n=8, radii=[1.0, 0.6, 0.15], res=3).ob(f"run{i}")
        S.move(ob, lambda g, x=x, z0=z0, v=v, t0=t0: Vector((x + 0.012 * math.sin((g + t0) / 11), 2.282, 0.98 + (z0 - 0.98 - v * (g + t0) / FPS) % 1.45)))


def tea_lady(S, path, start):
    """Nghiên cứu viên rón rén bưng trà đi ngang phía sau ghế."""
    w = moves.walk(0.62, frm=path[0], to=path[1], start=start)
    w = moves.carry(w, "cup", "R")
    S.person("hana", look={"build": "woman", "skin": "#d9b08c", "hair": "#15100d", "hairdo": "bun", "suit": "lab", "bottom": "trousers:#2c3340", "shoes": "sneakers:#e8e4dc"}, size=0.95, **w, keys=[(-5, {**mood("calm", smile=0.3), "look": (0.3, -3, 1.2)}, 1)])
    return w


def ghost_arm(S, m):
    """Cánh tay tưởng tượng: chỉ giữ phần tay phải của một bản sao, vật liệu phát sáng ở mép."""
    S.person("ghost", look={**{k: v for k, v in SAM.items() if k not in ("age", "beard")}}, extra=True, **m)
    if S.ghost:
        return
    g_ = R.ghost("ghost_arm", (0.45, 0.72, 1.0), 1.1, 1.8)
    for ob in [o for o in bpy.data.objects if o.name.startswith("ghost:") and o.type == "MESH"]:
        co = inner.co_of(ob)
        away = [np.linalg.norm(co - np.array(a) - np.clip((co - np.array(a)) @ np.array(b - a) / (b - a).length_squared, 0, 1)[:, None] * np.array(b - a), axis=1) for a, b in ((J["shR"], J["elR"]), (J["elR"], J["wrR"]), (J["wrR"], J["haR"] + (J["haR"] - J["wrR"]) * 0.8))]
        wardrobe.drop(ob, (np.min(away, axis=0) > 0.090) | (co[:, 0] > -0.135))
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = g_
    return g_


def c18(S):
    """Mắt nhắm, tay nằm yên trên gối; chỉ cánh tay tưởng tượng nhấc quả tạ nặng lên rồi hạ xuống."""
    f0, im, li = S.f("C18", 0), S.f("C18", "only"), S.f("C18", "imagined")
    m = resting((0, 0, 0))
    S.person("sam", look=SAM, **m, keys=[(-5, {**mood("calm", shut=1.0), "headr": (-4, 0, 0)}, 1), (im - 2, {**mood("focus", 0.9, shut=1.0, knit=0.85, sad=0.2), "headr": (2, 0, 0)}, 12), (li + 8, {**mood("strain", 0.9, shut=1.0, knit=1.0, squint=0.9), "headr": (4, 0, 2)}, 10)])
    e = along([(li - 4, 0.0), (li + 26, 1.0), (li + 38, 0.97), (li + 70, 0.1)])
    root, rest = m["root"], m.pose(f0)
    c = MC.trunk(rest)[2]
    keep = {k: Vector(rest[k]) for k in ("haR", "hadR", "hapR")}

    def arm(f):
        x = max(0.0, e(f))
        up = MC.arm_fk(c, "R", flex=16 + 10 * x, abd=MC.lerp(16, 34, x), elbow=MC.lerp(78, 122, x) + 0.9 * math.sin(f * 1.9) * x * (1 - 0.5 * x), inward=4, pro=-92, wrist=10)
        t = st(x / 0.22)
        return {k: keep[k].lerp(Vector(up[k]), t) if k in keep else up[k] for k in up}
    g = m.but("R", **{k: (lambda f, k=k: (1.0, arm(f)[k])) for k in arm(f0)}, curlR=lambda _f: (1.0, 0.95))
    ghost_arm(S, g)
    ladies = tea_lady(S, ((-1.6, 1.05), (1.9, 1.05)), f0 - 34)
    for i, x in enumerate((-1.25, 1.28)):                                           # hai người nữa cùng đang tưởng tượng
        S.person(f"sit{i}", look=({"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "bun", "top": "sweater:#4b6ea8", "bottom": "joggers:#2b3038", "shoes": "socks"}, {"build": "man", "skin": "#e0b08c", "hair": "#3a2616", "hairdo": "short", "top": "sweater:#6f7f52", "bottom": "jeans:#2a3342", "shoes": "sneakers:#d9d5cb"})[i], extra=True, **resting((x, 0.62, 0), yaw=-18 * (1 if x > 0 else -1), seed=9 + i))
    S.track("ghost", lambda f: root(f) @ arm(f)["haR"])
    if S.ghost:
        return
    quiet(S)
    cap("sam")
    for i, x in enumerate((-1.25, 1.28)):
        armchair(f"chair_{i}", ((0.30, 0.17, 0.10), (0.16, 0.18, 0.13))[i], (x, 0.62, 0), -18 * (1 if x > 0 else -1))
        cap(f"sit{i}", f"cap{i}")
    cup = Q.cup(S, color=(0.62, 0.58, 0.50))
    S.move(cup.root, ladies.held)
    d = Q.dumbbell(16, "ghost_bell")
    for ob in [o for o in bpy.data.objects if o.name.startswith("ghost_bell") and o.type == "MESH"]:
        ob.data = ob.data.copy()
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = bpy.data.materials["ghost_arm"]
    S.move(d.root, lambda f: grip_at(S, "ghost", "R", f))
    shown = [o for o in bpy.data.objects if o.name.startswith(("ghost:", "ghost_bell")) and o.type == "MESH"]
    for f, frame in zip(S.film, S.frames, strict=True):                             # chỉ hiện khi ông bắt đầu tưởng tượng
        for ob in shown:
            ob.hide_render = f < li - 5
            ob.keyframe_insert("hide_render", frame=frame)
    glow = next(x for x in bpy.data.materials["ghost_arm"].node_tree.nodes if x.type == "EMISSION")
    S.value(glow.inputs[1], "default_value", lambda f: 0.35 + 1.0 * st((f - li + 5) / 9))
    key_light((-0.5, -1.5, 1.7), (0, 0, 1.15), 17, size=0.6)
    matte()


def c19(S):
    """Mưa, tuyết rồi hoa rơi ngoài cửa sổ; ông thử kéo: kim vượt vạch cũ, mắt mở to, cô nghiên cứu cúi xem kim có kẹt không."""
    f0, arms, thir, end = S.f("C19", 0), S.f("C19", "their"), S.f("C19", "thirteen"), S.f("C19", 1)
    pull = along([(arms - 4, 0.0), (thir + 4, 0.90), (thir + 22, 1.0), (end + 5, 0.98)])
    m = resting((0, 0, 0), but=("R",))
    root = m["root"]
    wrist = lambda f: root(f) @ Vector((-0.300, -0.375, 0.810 + 0.010 * pull(f) + 0.0015 * math.sin(f * 2.1) * pull(f)))
    m = m.but("R", **moves.hand_on(wrist, "R", had=(0.05, -0.86, 0.50), hap=(0.10, 0.50, 0.86), root=root, body=m.pose, curl=lambda f: 0.55 + 0.43 * pull(f), out=0.35))
    m = m.plus({"+ch": lambda f: (1.0, (-2.5 * pull(f), 0, 0))})
    S.person("sam", look=SAM, **m, keys=[(-5, {**mood("focus", 0.6, shut=1.0), "headr": (2, 0, 0)}, 1), (arms, {**mood("strain", 0.9, shut=1.0), "headr": (4, 0, 0)}, 8), (thir + 20, {**mood("curious", 0.8, shut=0.15, brow=0.7), "look": (0.62, -0.75, 0.98)}, 8), (thir + 32, {**mood("surprise", 0.9), "look": (0.62, -0.75, 1.0)}, 6), (end - 8, {**mood("joy", 0.7, brow=0.7), "look": (0.75, -0.5, 1.25)}, 7)])
    n = moves.stand("curious", seed=6, at=(1.10, -0.84, 0), yaw=-108, size=0.95, look=(0.0, -2.0, 1.0)).plus({"+sp": lambda f: (1.0, (9 + 11 * st((f - thir - 14) / 14), 0, 0)), "+ch": lambda f: (1.0, (6 + 8 * st((f - thir - 14) / 14), 0, 0)), "+pel": lambda _f: (1.0, (0, 0.05, 0))})
    S.person("hana", look={"build": "woman", "skin": "#d9b08c", "hair": "#15100d", "hairdo": "bun", "suit": "lab", "bottom": "trousers:#2c3340", "shoes": "sneakers:#e8e4dc"}, size=0.95, **n, keys=[(-5, {**mood("calm")}, 1), (thir + 18, {**mood("doubt", 0.6, brow=0.8, skew=0.0)}, 8)])
    spot = Vector((0.56, -0.62, 1.00))
    S.track("dial", lambda _g: spot)
    S.track("glass", lambda _g: Vector((-0.1, 2.25, 1.70)))
    if S.ghost:
        return
    quiet(S, "seasons")
    win = lambda a, b: (lambda g: st((g - a) / 5) * (1 - st((g - b) / 5)))
    seasons(S, f0, win)
    face0 = (Vector((0.05, -2.2, 1.12)) - spot).normalized()
    fr = Matrix.Translation(spot) @ (-face0).to_track_quat("Y", "Z").to_matrix().to_4x4()
    k, body, m_face, mk, st_ = Kit(), col("case_cream", (0.60, 0.555, 0.44), rough=0.42), col("dial_face", (0.80, 0.79, 0.74), rough=0.5), col("dial_mark", (0.02, 0.02, 0.022), rough=0.6), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0)
    dial(k, fr, 0.105, m_face, mk, 31)
    k.box((0.25, 0.10, 0.25), (0, 0.055, 0), body, 0.03, mx=fr)
    a = math.radians(-120 + 240 * 0.62)                                             # vạch bút chì của lần đo trước
    k.box((0.0022, 0.0005, 0.030), (0.080 * math.sin(a), -0.0100, 0.080 * math.cos(a)), col("pencil_mark", (0.10, 0.16, 0.42), rough=0.7), 0, (0, a, 0), mx=fr)
    k.tube([(spot.x, spot.y + 0.05, spot.z - 0.12), (spot.x, spot.y + 0.05, 0.03)], 0.016, st_, n=16).lathe([(0, 0.0), (0.17, 0.0), (0.17, 0.014), (0.03, 0.030), (0, 0.030)], st_, (spot.x, spot.y + 0.05, 0.0), n=40)
    k.tube([(spot.x - 0.06, spot.y + 0.06, spot.z - 0.10), (0.20, -0.62, 0.55), (-0.18, -0.60, 0.12), (-0.30, -0.47, 0.06)], 0.0045, col("cap_wire", (0.16, 0.17, 0.18), rough=0.5), n=8, res=10)
    k.box((0.42, 0.42, 0.020), (-0.30, -0.42, 0.027), st_, 0.004).lathe([(0, 0), (0.034, 0), (0.034, 0.09), (0.010, 0.11), (0, 0.11)], st_, (-0.30, -0.40, 0.036), n=24)
    k.ob("load_cell")
    needle(S, lambda _g: fr, 0.105, lambda g: 0.03 + 0.67 * pull(g) + 0.0035 * math.sin(g * 1.7) * pull(g), (0.80, 0.05, 0.02), "force")
    strap = Kit().lathe([(0.040, -0.030), (0.046, -0.026), (0.047, 0.026), (0.040, 0.030)], Q.fabric("cuff", (0.05, 0.10, 0.20), 300), n=36).ob("cuff")
    S.move(strap, lambda g: S.bone("sam", "foreR", g) @ Matrix.Translation(J["elR"].lerp(J["wrR"], 0.90)) @ (J["wrR"] - J["elR"]).to_track_quat("Z", "Y").to_matrix().to_4x4())
    cab = Kit().tube([(0, 0, 0), (0, 0, 1)], 0.0035, st_, n=8).ob("cable")
    foot = Vector((-0.30, -0.40, 0.145))

    def taut(g):
        a_ = S.bone("sam", "foreR", g) @ J["elR"].lerp(J["wrR"], 0.90) - Vector((0, 0, 0.040))
        return Matrix.Translation(foot) @ (a_ - foot).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (a_ - foot).length, 1))
    S.move(cab, taut, scale=True)
    cap("sam")
    key_light((-0.4, -1.7, 1.7), (0.1, 0, 1.1), 22, size=0.7)
    key_light((0.30, -1.35, 1.45), tuple(spot), 5, size=0.3)
    matte()


def seasons(S, f0, win):
    """Mười hai tuần trôi ngoài kính: mưa → tuyết → cánh hoa; ánh trời đổi theo."""
    a, b = f0 + 15, f0 + 30
    sets = []
    had = set(bpy.data.objects)
    places.rain(S, box=(5, 2.4, 5), n=600, center=(0, 3.9, 2.0), wind=0.25)
    sets.append((set(bpy.data.objects) - had, win(-1e6, a)))
    had = set(bpy.data.objects)
    places.snow(S, box=(4.5, 2.6, 4.5), n=1100, speed=0.9, center=(0, 3.9, 2.0), r=0.010)
    sets.append((set(bpy.data.objects) - had, win(a, b)))
    had = set(bpy.data.objects)
    petal = R.solid("petal", (0.86, 0.46, 0.54), rough=0.6, glow=0.25)
    places.stream(S, "petals", petal, (4.5, 2.6, 4.5), 520, (0.55, 0.0, -0.75), r=0.017, wobble=0.10, seed=8, center=(0, 3.9, 2.0))
    k, bark = Kit(), grain("cherry", (0.07, 0.040, 0.030), (0.17, 0.10, 0.075), scale=30, bump=0.8, dist=0.004, rough=0.85)
    rnd, tips = R.rng(12), []
    for i in range(7):                                                              # cành đào nở hoa sát cửa
        p, q = Vector((-1.9 + 0.25 * i, 3.25, 2.75 - 0.05 * i)), Vector((-0.9 + 0.42 * i, 3.0 + 0.2 * (i % 3), 2.05 - 0.10 * (i % 4)))
        k.tube([p, (p + q) / 2 + Vector((0, 0, 0.12)), q], 0.017, bark, n=8, radii=[1, 0.6, 0.25], res=5)
        tips += [p.lerp(q, rnd.uniform(0.25, 1.0)) + Vector((rnd.gauss(0, 0.07), rnd.gauss(0, 0.07), 0.06 + rnd.gauss(0, 0.06))) for _ in range(60)]
    k.ob("branch")
    R.dots("blossom", [(np.array(p), rnd.uniform(0.016, 0.032)) for p in tips], petal, seg=1)
    sets.append((set(bpy.data.objects) - had, win(b, 1e6)))
    for obs, on in sets:
        for ob in obs:
            was = None
            for g, f in zip(S.film, S.frames, strict=True):
                off = on(g) < 0.5
                if off != was:
                    ob.hide_render = off
                    ob.keyframe_insert("hide_render", frame=f)
                    was = off
    li = R.area((-0.1, 2.15, 1.75), (0, 0, 0.9), 60, (1.0, 0.92, 0.84), 2.7, size_y=1.4)
    li.visible_camera = li.visible_glossy = False
    S.value(li.data, "energy", lambda g: 10 + 70 * win(a, 1e6)(g) + 40 * win(b, 1e6)(g))


def c20(S):
    """Người hoá kính: chỉ não, tuỷ sống và dây thần kinh của tay sáng; mệnh lệnh chạy từ não xuống đầu ngón tay trong khi cánh tay vẫn nằm yên."""
    so, br, ner = S.f("C20", "so"), S.f("C20", "from"), S.f("C20", "nerves")
    m = resting((0, 0, 0))
    a, b = S.l("C20", "thing"), S.l("C20", "gain")
    S.person("sam", look={**SAM, "xray": {"at": ["haL", "wrL", "elL", "shL", "chest", "waist", "hipL", "hipR", "waist", "chest", "neck", "head", "neck", "shR", "elR", "wrR", "haR"], "r": 0.255, "amount": [(a, 0.0), (b, 1.0), (S.l("C20", 1) + 3, 1.0)], "show": ["brain", "muscle", "bone"], "glass": 0.95,
                                         "brain": [(b - 4, 0.0), (S.l("C20", "came"), 0.5), (S.l("C20", "brain"), 2.6), (S.l("C20", 1), 1.6)]}}, **m,
             keys=[(-5, {**mood("calm", smile=0.25, shut=1.0), "headr": (-3, 0, 0)}, 1), (so, {**mood("focus", 0.5, shut=1.0), "headr": (0, 0, 0)}, 9), (ner + 10, {**mood("relief", 0.7, shut=1.0), "headr": (-3, 0, 0)}, 10)])
    S.person("sit1", look={"build": "man", "skin": "#e0b08c", "hair": "#3a2616", "hairdo": "short", "top": "sweater:#6f7f52", "bottom": "jeans:#2a3342", "shoes": "sneakers:#d9d5cb"}, extra=True, **resting((1.28, 0.62, 0), yaw=-18, seed=10))
    S.track("arm", lambda g: S.bone("sam", "foreR", g) @ J["elR"].lerp(J["wrR"], 0.5))
    S.track("hand", lambda g: S.bone("sam", "handR", g) @ J["haR"])
    S.track("brain", lambda g: S.bone("sam", "head", g) @ Vector((0, -0.075, 1.555)))
    if S.ghost:
        return
    quiet(S)
    armchair("chair_1", (0.16, 0.18, 0.13), (1.28, 0.62, 0), -18)
    cap("sit1", "cap1")
    net = cap("sam")
    for g, f in zip(S.film, S.frames, strict=True):                                 # tới lúc người hoá kính thì cất mũ (đúng chỗ cắt góc máy)
        net.hide_render = g >= so
        net.keyframe_insert("hide_render", frame=f)
    arm_nerve(S, "sam", "R", [((br - 6) / FPS + 0.19 * i, 1.0) for i in range(9)], speed=0.85, power=11, r=0.0036, head=True, idle=0.5, wide=0.035)
    for ob in [o for o in bpy.data.objects if o.name.startswith("sam:flesh_") and o.type == "MESH"]:
        bpy.data.objects.remove(ob)
    key_light((-0.6, -1.6, 1.7), (0, 0, 1.15), 15, size=0.6)
    R.area((-1.2, 0.55, 1.6), (-0.1, 0, 1.0), 14, (0.55, 0.72, 1.0), 0.6).visible_camera = False
    matte()
