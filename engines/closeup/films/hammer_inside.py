"""D-057 — phim "búa và lông vũ", chui vào trong: nguyên tử thép, móc của lông vũ, lớp khí dưới mặt búa, hai mũi tên bằng nhau, bóng mờ (C07, C08, C13–C16)."""
import math

import bpy
import moves
import places
import props as Q
import rig as R
from hammer_kit import (
    FPS,
    HAFT,
    NORA,
    QUILL,
    TAU,
    G,
    belt,
    bend,
    clone,
    drop_hammer,
    evening,
    fist,
    flatten,
    flutter,
    st,
    streams,
    threads,
    tool,
    turn,
)
from mathutils import Matrix, Vector
from props import Kit, col, grain


def atom_mat(name, body, core, fog, near=6.0, far=30.0, glow=0.55):
    """Quả cầu men mờ có lõi sáng ấm, xa dần tan vào màu nền (chiều sâu vô tận)."""
    m = R.solid(name, body, rough=0.30, coat=0.6)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lw, em, add, cam_, rng, bg, mix = (nt.nodes.new(k) for k in ("ShaderNodeLayerWeight", "ShaderNodeEmission", "ShaderNodeAddShader", "ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeEmission", "ShaderNodeMixShader"))
    ramp = R._ramp(nt, lw.outputs["Facing"], [(0.0, tuple(c * glow for c in core)), (0.55, tuple(c * glow * 0.10 for c in core)), (0.90, (0, 0, 0))])
    nt.links.new(ramp, em.inputs[0])
    nt.links.new(p.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(cam_.outputs["View Distance"], rng.inputs["Value"])
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = near, far
    bg.inputs[0].default_value = (*fog, 1)
    nt.links.new(rng.outputs[0], mix.inputs[0])
    nt.links.new(add.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def ball_mesh(r, m, seg=48):
    ob = R.ball((0, 0, 0), r, m, seg=seg)
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


def tremble(g, i, k=0.014):
    t = g / FPS
    return Vector((math.sin(t * (15 + i) + i), math.sin(t * (17 - i) + 2 * i), math.sin(t * (16 + 0.7 * i) + 4 * i))) * k


FOG = (0.022, 0.016, 0.018)


def deep(S):
    S.sky(FOG, 1.0)
    S.far, S.near, S.exposure, S.hand = 200.0, 0.01, 0.35, 2.0


def atoms(S):
    """Trong đầu búa: những hàng nguyên tử đều tăm tắp, rung nhẹ, chạy hút mắt về mọi phía như khán đài."""
    if S.ghost:
        return
    deep(S)
    mesh, a = ball_mesh(0.41, atom_mat("iron", (0.115, 0.15, 0.21), (1.0, 0.42, 0.12), FOG, 7, 44, 0.06), 40), math.sqrt(2)
    rnd, groups = R.rng(5), [[] for _ in range(7)]
    for i in range(-9, 11):                                                       # quả cam xếp chặt trong chợ: hàng dọc theo y, mỗi quả chạm mười hai quả quanh nó
        for k in range(-15, 16):
            for j in range(-4, 46):
                for h in (0, 0.5):
                    p = Vector((a * (i + h), j + h, k + h))
                    if (p.x - 0.5) ** 2 / 9.0 + p.z ** 2 / 20.0 > 1:                # một khe nhỏ trong thép cho máy bay qua, hai bên là vách nguyên tử
                        groups[rnd.randrange(7)].append(p)
    for i, spots in enumerate(groups):
        clone(S, f"atoms{i}", spots, mesh, lambda g, i=i: tremble(g, i, 0.020))
    ride = lambda g: Vector((0.53, -2.0 + 0.055 * (g - S.f("C07", "a")), 0.0))  # noqa: E731
    lamp = R.area((0, 0, 0), (0, 1, 0), 260, (0.86, 0.92, 1.0), 1.6)
    S.move(lamp, lambda g: Matrix.Translation(ride(g) + Vector((-0.1, -0.6, 0.35))) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for x, z, c, k in ((1.6, 3.6, (0.50, 0.70, 1.0), 900), (-0.8, -3.6, (1.0, 0.45, 0.16), 260)):
        R.area((x, 15, z), (0.5, 15, 0), k, c, 2.2).visible_camera = False


def pulls(S):
    """Mỗi nguyên tử một sợi kéo của riêng nó; tất cả chìm xuống cùng nhịp. Một nguyên tử của lông vũ (màu kem) đi cạnh, đúng bằng nhịp ấy."""
    own, more, go = S.f("C08", "own"), S.f("C08", "and"), S.f("C08", "has")
    s = lambda g: 0.5 * 0.62 * (max(0.0, g - go) / FPS) ** 2  # noqa: E731 — mọi quả cùng gia tốc, từ đứng yên
    one, light = Vector((0, 0, 0)), Vector((2.05, -0.2, 0.0))
    S.track("one", lambda g: one - Vector((0, 0, s(g))))
    S.track("both", lambda g: (one + light) / 2 - Vector((0, 0, s(g))))
    if S.ghost:
        return
    deep(S)
    iron = ball_mesh(0.36, atom_mat("iron", (0.13, 0.165, 0.225), (1.0, 0.46, 0.16), FOG, 9, 26, 0.25))
    cream = ball_mesh(0.30, atom_mat("keratin", (0.62, 0.52, 0.38), (1.0, 0.80, 0.52), FOG, 9, 26, 0.6))
    hero = ball_mesh(0.36, atom_mat("hero_iron", (0.30, 0.33, 0.38), (1.0, 0.55, 0.20), FOG, 9, 26, 0.55))
    groups, rnd, front = [[] for _ in range(6)], R.rng(7), []
    for j in range(7):                                                             # khối thép: mặt trước ở y = 0, lùi dần vào trong
        for i in range(-9, 2):
            for k in range(-7, 7):
                p = Vector((1.02 * i + 0.51 * ((k + j) % 2), 0.92 * j, 0.95 * k))
                if p.length > 0.01 and p.x < 0.75:
                    groups[rnd.randrange(6)].append(p)
                    if j == 0 and abs(p.x + 1) < 3.4 and abs(k) < 4:
                        front.append(p)
    for i, spots in enumerate(groups):
        clone(S, f"block{i}", spots, iron, lambda g, i=i: tremble(g, i) - Vector((0, 0, s(g))))
    S.move(Q.put("hero", hero), lambda g: one + tremble(g, 2, 0.008) - Vector((0, 0, s(g))))
    barb = []                                                                      # lông vũ: chuỗi xoắn của ít nguyên tử, thưa, nhẹ
    for q in range(3):
        for i in range(26):
            t = i * 0.52 + q * TAU / 3
            barb.append(light + Vector((0.95 + 0.78 * math.cos(t) + rnd.uniform(-0.05, 0.05), 0.9 + 0.78 * math.sin(t), 0.44 * (i - 13))))
    clone(S, "strand", barb, cream, lambda g: tremble(g, 1) - Vector((0, 0, s(g))))
    S.move(Q.put("light_one", cream), lambda g: light + tremble(g, 4, 0.008) - Vector((0, 0, s(g))))
    k1, k2 = (lambda g: st((g - own) / 12)), (lambda g: st((g - more) / 14))
    under = lambda p: (lambda g: p - Vector((0, 0.05, 0.34 + s(g))))  # noqa: E731
    threads(S, "one", [under(one)], lambda g: 0.95, k1, r=0.022, power=10, tip=0.15)
    threads(S, "all", [under(p) for p in front], lambda g: 0.50, k2, r=0.015, power=5, tip=0.10)
    threads(S, "light", [under(light)], lambda g: 0.95, k2, r=0.022, power=10, tip=0.15)
    R.dots("still", [((rnd.uniform(-6, 7), rnd.uniform(-2.2, 0.0), rnd.uniform(-7, 4)), rnd.uniform(0.008, 0.02)) for _ in range(260)], col("still_mote", (1.0, 0.8, 0.6), glow=1.6))   # bụi đứng yên: thấy rõ cả đám đang chìm
    for at, c, k, z in (((-3.5, -5.5, 5), (0.90, 0.94, 1.0), 950, 3), ((6, -3, 3.5), (0.55, 0.72, 1.0), 700, 2.5), ((1, 2.5, -7), (1.0, 0.46, 0.18), 380, 4)):
        R.area(at, (0.5, 0, 0), k, c, z).visible_camera = False


def unzip(ob, front, k=0.42):
    """Dời cả nhánh sang bên theo x: chỗ chưa khép (x > mép khoá) hở dần ra. front = hàm(khung) → x của mép khoá; trả về nút để ghi khoá."""
    ng = bpy.data.node_groups.new(f"zip_{ob.name}", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    i, o, sp, pos, sep, val, sub, mx, mul, comb = (ng.nodes.new(t) for t in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeSetPosition", "GeometryNodeInputPosition", "ShaderNodeSeparateXYZ", "ShaderNodeValue", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeCombineXYZ"))
    sub.operation, mx.operation, mul.operation = "SUBTRACT", "SMOOTH_MAX", "MULTIPLY"
    mx.inputs[1].default_value, mx.inputs[2].default_value, mul.inputs[1].default_value = 0.0, 1.2, -k
    for a, b in ((i.outputs[0], sp.inputs[0]), (pos.outputs[0], sep.inputs[0]), (sep.outputs[0], sub.inputs[0]), (val.outputs[0], sub.inputs[1]), (sub.outputs[0], mx.inputs[0]), (mx.outputs[0], mul.inputs[0]), (mul.outputs[0], comb.inputs[1]), (comb.outputs[0], sp.inputs["Offset"]), (sp.outputs[0], o.inputs[0])):
        ng.links.new(a, b)
    ob.modifiers.new("zip", "NODES").node_group = ng
    return val.outputs[0]


def vane(S):
    """Phiến lông vũ phóng to: hàng nhánh song song, giữa chúng là hàng móc cong móc vào nhánh kế bên như khoá kéo; mép khoá chạy tới đâu các móc khép tới đó."""
    a = S.f("C13", 0)
    front = lambda g: -7.5 + 0.135 * (g - a)  # noqa: E731
    S.track("zip", lambda g: Vector((front(g), 0.4, 0.3)))
    if S.ghost:
        return
    places.begin(S, far=600.0, exposure=-0.35)
    places.dome(S, sun=(40, 30), nishita=0.12, air=(0.62, 0.72, 0.80), sunny=(2.2, 1.6, 1.0), clouds=0.5)
    S.near, S.hand = 0.05, 1.2
    vein = R.flesh("ramus", (0.70, 0.60, 0.46), (0.93, 0.86, 0.74), scale=1.2, bump=0.35, dist=0.05, sss=0.5, sss_scale=0.5, wet=0.15, rough=0.42, radius=(1, 0.8, 0.6))
    hair = R.flesh("barbule", (0.72, 0.64, 0.52), (0.96, 0.91, 0.82), scale=2.5, bump=0.2, dist=0.03, sss=0.6, sss_scale=0.3, wet=0.1, rough=0.45, radius=(1, 0.8, 0.6))
    k, n = Kit(), 58
    xs = [-29 + i for i in range(n + 1)]
    k.tube([(x, 0, 0.05 * math.sin(x * 0.4)) for x in xs], 0.20, vein, n=12, radii=[1.0 + 0.10 * math.sin(x * 2.1) for x in xs])
    k.tube([(x, 0, -0.26) for x in xs], 0.13, vein, n=8)
    rnd = R.rng(6)
    for i in range(200):
        x, j = -29 + 0.29 * i, rnd.uniform(-0.03, 0.03)
        k.tube([(x, -0.12, 0.02), (x + 0.30, -0.42, 0.05 + j), (x + 0.62, -0.78, 0.01), (x + 0.92, -1.10, -0.05)], 0.050, hair, n=5, radii=[1.0, 1.0, 0.8, 0.45], res=2)              # sợi trơn, nằm dưới
        k.tube([(x, 0.12, 0.10), (x + 0.32, 0.42, 0.20 + j), (x + 0.60, 0.74, 0.19), (x + 0.78, 0.97, 0.10), (x + 0.84, 1.05, -0.04), (x + 0.79, 1.02, -0.15), (x + 0.71, 0.95, -0.17)], 0.050, hair, n=6, radii=[1.1, 1.1, 1.0, 0.85, 0.7, 0.55, 0.25], res=3)   # sợi có móc, quặp xuống sợi trơn của nhánh kế
    barb, vals = k.mesh("barb"), []
    for q in range(-13, 15):
        ob = Q.put(f"barb{q}", barb, None, (0.6 * math.sin(q * 1.7), q * 1.0, -0.010 * q * q))
        if q < 0:
            vals.append(unzip(ob, front))
    for v in vals:
        S.value(v, "default_value", front)
    grass_ = Kit().box((900, 900, 1), (0, 0, -170), grain("far_grass", (0.03, 0.075, 0.012), (0.16, 0.24, 0.05), scale=0.03, rough=0.9))
    grass_.ob("far_grass")
    places.sunlight((62, 20), 4.6, (1.0, 0.76, 0.48), 1.2)
    R.area((-22, -26, 26), (0, 0, 0), 26000, (0.80, 0.90, 1.0), 24).visible_camera = False
    R.area((10, 12, -30), (0, 0, 0), 30000, (1.0, 0.90, 0.62), 26).visible_camera = False


def again(S):
    """Nora thả lần nữa, cả cảnh chậm lại; rồi máy chui xuống dưới mặt búa: không khí rẽ thành từng sợi hai bên, nhưng búa cứ đi xuyên qua."""
    f0, dive, slow = S.f("C14", "the"), S.f("C14", "fall"), 3.0
    m = moves.drop(f0, z=1.22, gap=0.22, reach=0.42, size=0.95, g=G / slow ** 2, face="focus")
    S.person("nora", look=NORA, keys=[(S.f("C14", 0), moves.mood("focus", 0.7), 0), (dive - 6, moves.mood("curious", 0.8), 8)], **m)
    a = drop_hammer(S, "nora", f0, 0.045, g=G / slow ** 2)
    start, still = fist(S, "nora", "L", f0) @ QUILL, a(f0 + 0.001)
    fea = flutter(start, f0, 0.075, v=0.72, swing=0.17, slow=slow)
    n = S.f("C14", 1) - dive
    real = lambda g: 0.17 + 0.335 * (g - dive) / n  # noqa: E731 — giây thật của cú rơi: 0,17 → 0,505 s trong 2,5 s phim
    fallen = lambda g: 0.5 * G * real(g) ** 2  # noqa: E731
    ham = lambda g: a(g) if g < dive else Matrix.Translation(still.translation - Vector((0, 0, fallen(g)))) @ still.to_3x3().to_4x4()  # noqa: E731
    head = Vector((-0.079, 0, 0.21))
    S.track("pair", lambda g: (ham(g).translation + fea(g).translation) / 2 if g > f0 else Vector((0, start.translation.y, start.translation.z)))
    S.track("steel", lambda g: ham(g) @ head)
    if S.ghost:
        return
    evening(S, sun=(112, 23), face=((0.5, -2.0, 0.8), (0, 0, 1.4)))
    belt(S, "nora")
    S.move(tool().root, ham)
    S.move(Q.feather().root, lambda g: fist(S, "nora", "L", g) @ QUILL if g <= f0 else fea(g))
    late = lambda g: st((g - dive + 1) / 2)  # noqa: E731
    streams(S, "air", lambda g: S.tracks["steel"](g) + Vector((0, 0, 0.030)), lambda g: fallen(max(g, dive)), 0.034, wide=2.6, spokes=12, front=(0.9, -0.42), w=0.00055, power=late)


def plume(S):
    """Lông vũ vừa rời tay vài phân mà sức đẩy của không khí đã bằng sức kéo của nó: hai mũi tên dài bằng nhau."""
    zero, same, slow = S.f("C15", 0), S.f("C15", "matches"), 17.0
    m = moves.drop(zero - 40, z=1.22, gap=0.22, reach=0.42, size=0.95, face="curious")
    S.person("nora", look=NORA, keys=[(zero, {"look": (0.15, -0.5, 1.0), **moves.mood("curious", 0.9)}, 0)], **m)
    hand = m.p0["L"]
    down = lambda g: 0.075 + 0.72 * (g - zero) / FPS / slow  # noqa: E731
    lean = lambda g: 0.30 * math.sin((g - zero) / FPS * 0.9 + 0.5)  # noqa: E731
    at = lambda g: Matrix.Translation(Vector(hand) + Vector((-0.09 + 0.030 * math.sin((g - zero) / FPS * 0.9), -0.01, -down(g)))) @ turn(0.10, lean(g), math.pi - 0.10)  # noqa: E731
    S.track("feather", lambda g: at(g).translation)
    if S.ghost:
        return
    evening(S, sun=(112, 23), face=((0.5, -2.0, 0.8), (0, 0, 1.4)))
    belt(S, "nora")
    f = Q.feather(length=0.24)
    bend(S, f.body, lambda g: 8 + 34 * st((g - zero) / (same - zero)))
    S.move(f.root, at)
    streams(S, "air", lambda g: at(g).translation, lambda g: down(g) * 1.6, 0.026, wide=2.6, rows=5, spokes=16, squash=(3.6, 1, 1, 1), front=(0.3, -0.9), w=0.0006, k=0.9)
    grow = lambda g: 0.10 + 0.90 * st((g - S.f("C15", "push")) / (same - S.f("C15", "push")))  # noqa: E731
    pulse = lambda g: 1 + 0.10 * math.exp(-max(0.0, g - same) / 7) * math.sin(max(0.0, g - same) * 0.7)  # noqa: E731
    threads(S, "weight", [lambda g: at(g).translation + Vector((0, -0.016, -0.004))], lambda g: 0.062 * pulse(g), lambda g: st((g - zero - 30) / 10), r=0.0022, power=9, tip=0.016)
    threads(S, "lift", [lambda g: at(g).translation + Vector((0, -0.016, 0.010))], lambda g: 0.062 * pulse(g), lambda g: grow(g) * st((g - S.f("C15", "push")) / 5), color=(0.25, 0.62, 1.0), r=0.0022, power=9, down=1, tip=0.016)


def phantom(name, body, color, alpha):
    """Bóng mờ của một vật ở một khoảnh khắc: cùng lưới, chất trong."""
    me = body.data.copy()
    me.materials.clear()
    m = Q.mats_get(name) or R.solid(name, color, rough=0.9, glow=0.35, alpha=alpha)
    me.materials.append(m)
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    ob = Q.put(name, me)
    ob.visible_shadow = False
    return ob


def strobe(S):
    """Cả cú rơi nhìn ngang trước hàng rào: bóng mờ của lông vũ cách đều nhau, của búa cách xa dần."""
    zero, cut, s1, s2 = S.f("C16", 0), S.f("C16", "while"), 1.28, 2.3
    put = moves.place((0.62, 4.75, 0), -90, 0.95)
    one = moves.drop(zero - 5, z=1.28, gap=0.24, reach=0.44, at=(0.62, 4.75, 0), yaw=-90, size=0.95, g=G / s1 ** 2, face="curious")
    two = moves.drop(cut + 3, z=1.28, gap=0.24, reach=0.44, at=(0.62, 4.75, 0), yaw=-90, size=0.95, g=G / s2 ** 2, face="curious")
    m = moves.blend(one, two, cut - 0.6, cut - 0.1)
    S.person("nora", look=NORA, keys=[(cut + 14, moves.mood("curious", 1.0, smile=0.35), 12)], **m)
    first = Matrix.Translation(Vector(one.p0["L"]) + Vector((0, 0, 0))) @ turn(0, 0, math.pi / 2 + 0.25) @ QUILL
    fa = flutter(first, zero - 5, 0.075, v=0.74, swing=0.16, slow=s1, side=(1, 0.05))
    ham = drop_hammer(S, "nora", cut + 3, 0.045, g=G / s2 ** 2)
    start = fist(S, "nora", "L", cut + 3) @ QUILL
    fb = flutter(start, cut + 3, 0.075, v=0.74, swing=0.16, slow=s2, side=(1, 0.05))
    fea = lambda g: fa(g) if g < cut else fist(S, "nora", "L", g) @ QUILL if g <= cut + 3 else fb(g)  # noqa: E731
    S.track("feather", lambda g: fea(g).translation)
    S.track("hammer", lambda g: ham(max(g, cut)).translation)
    if S.ghost:
        return
    evening(S, sun=(112, 23), face=((-1.6, 3.2, 1.0), (0.4, 4.7, 1.45)), power=26)
    belt(S, "nora")
    fo, ho = Q.feather(), tool()
    S.move(fo.root, fea)
    S.move(ho.root, lambda g: ham(g) if g >= cut else Matrix.Translation(put @ Vector((-0.3, -0.42, 0.045))) @ turn(0, 0, 0.6) @ HAFT)
    flatten(S, (ham(ham.hit).translation.x, ham(ham.hit).translation.y, 0.012), ham.hit)
    for i in range(1, 9):                                                          # cứ 0,2 giây thật để lại một bóng
        g0 = zero - 5 + 0.20 * i * FPS * s1
        ob = phantom("feather_ghost", fo.body, (0.75, 0.88, 1.0), 0.34)
        ob.matrix_world = fa(g0)
        S.value(ob, "hide_render", lambda g, g0=g0: not (g0 + 2 < g < cut))
    for i in range(0, 8):                                                          # cứ 0,065 giây thật
        g0 = cut + 3 + 0.066 * i * FPS * s2
        ob = phantom("hammer_ghost", ho.body, (1.0, 0.72, 0.42), 0.30)
        ob.matrix_world = ham(g0)
        S.value(ob, "hide_render", lambda g, g0=g0: not g > g0 + 1.5)
