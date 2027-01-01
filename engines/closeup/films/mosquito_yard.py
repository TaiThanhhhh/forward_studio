"""Phim `mosquito` — cỡ người thật (mét): sân sau lúc nắng cuối ngày, người ngồi ghế và cánh tay của họ."""
import math

import bpy
import moves
import places
import props as Q
import rig as R
import world
from mathutils import Matrix, Vector
from mosquito_kit import me, st
from places_in import oak

KAI = {"build": "man", "skin": "#c08a66", "hair": "#20140e", "hairdo": "short", "top": "tee:#2f6f73", "bottom": "shorts:#c9b48c", "shoes": "sneakers"}
SEAT = 0.44
SUN = (52, 17)


def _arm(S, g, u=0.52, side="R"):
    """Mặt trên cẳng tay tại phần u từ khuỷu tới cổ tay."""
    J = moves.J
    m = S.bone("kai", f"fore{side}", g)
    e, w = m @ Vector(J[f"el{side}"]), m @ Vector(J[f"wr{side}"])
    return e.lerp(w, u) + Vector((0, 0, 0.036)), (w - e).normalized()


def _kai(S, keys=(), extra=None, look=(-0.6, -3.0, 1.25)):
    sit = moves.seat_pose(SEAT, lean=2, look=look)
    m = moves.stand("seated", seed=5, pose=sit, face="relief", arms=False)
    if extra:
        m = extra(m)
    S.person("kai", look=KAI, seed=5, keys=keys, **m)
    S.track("arm", lambda g: _arm(S, g)[0])
    S.track("wrist", lambda g: _arm(S, g, 0.95)[0])
    return m


def _chair(S):
    """Ghế gỗ ngoài vườn, lưng nan, có cốc nước chanh trên bàn thấp bên cạnh."""
    wood, k = oak("chair_wood", (0.30, 0.17, 0.085), (0.50, 0.32, 0.17), "Y", 0.5), Q.Kit()
    for i in range(5):
        k.box((0.56, 0.095, 0.026), (0, 0.24 - 0.115 * i, SEAT - 0.016), wood, 0.006)
    for x in (-0.27, 0.27):
        k.box((0.05, 0.05, SEAT - 0.03), (x, -0.24, (SEAT - 0.03) / 2), wood, 0.006).box((0.05, 0.05, 1.02), (x, 0.31, 0.51), wood, 0.006, (-0.10, 0, 0))
    for i in range(4):
        k.box((0.52, 0.022, 0.075), (0, 0.315 + 0.012 * i, 0.60 + 0.115 * i), wood, 0.006, (-0.10, 0, 0))
    k.box((0.44, 0.44, 0.03), (0.74, -0.02, 0.46), wood, 0.008).box((0.05, 0.05, 0.46), (0.74, -0.02, 0.23), wood, 0.004).box((0.34, 0.34, 0.03), (0.74, -0.02, 0.016), wood, 0.006)
    k.ob("garden_chair")
    glass, juice = Q.col("glass", (0.95, 0.97, 0.98), rough=0.03, trans=1.0, ior=1.45), Q.col("lemonade", (0.95, 0.80, 0.30), rough=0.1, alpha=0.75)
    Q.Kit().lathe([(0.030, 0.0), (0.038, 0.13), (0.035, 0.13), (0.028, 0.006), (0, 0.006)], glass, (0.70, -0.06, 0.476), n=32).lathe([(0.0, 0.0), (0.027, 0.0), (0.033, 0.095), (0.0, 0.095)], juice, (0.70, -0.06, 0.484), n=28).ob("drink")


def _yard(S, exposure=0.55):
    places.backyard(S, sun=SUN, porch=True, laundry=True, stuff=True)
    S.exposure = exposure
    _chair(S)
    places.soft((-1.9, -2.6, 1.9), (0, -0.1, 0.9), 34, (1.0, 0.86, 0.70), 2.2)     # nắng dội từ tường nhà, đỡ phía mặt đang khuất


def reveal(S):
    """Giật lùi từ mặt da ra cỡ người: "hành tinh" chính là cánh tay của người đang ngồi nghỉ."""
    _kai(S, keys=[(S.f("C01", "arm"), moves.mood("relief", 0.8), 10)])
    if S.ghost:
        return
    _yard(S)
    S.near = 0.004


def approach(S):
    """Mắt muỗi trong cỡ người: chân và râu của mình ở rìa khung, lao về phía cánh tay."""
    _kai(S)
    if S.ghost:
        return
    _yard(S)
    S.near = 0.0008
    me(S, lambda g: 0.25 * st(g, S.f("C02", "dinner") - 10, S.f("C02", 1)), scale=0.001, hair=300)


def slap(S):
    """Nằm trên cánh tay nhìn lên: bàn tay kia giáng xuống che hết trời."""
    go, hit = S.f("C11", 0) - 30, S.f("C11", "dark") + 13
    m0 = moves.stand("seated", seed=5, pose=moves.seat_pose(SEAT, lean=2, look=(-0.25, -0.35, 0.66)), face="doubt", arms=False)
    arm, _d = _rest(S, m0, go)
    rest, wind = Vector(moves.act.flat(m0.pose(go)["haL"])) + Vector((0, -0.06, 0)), Vector((0.10, -0.42, 1.42))

    def palm(g):
        if g < go + 16:
            return rest.lerp(wind, st(g, go, go + 16))
        return wind.lerp(arm + Vector((0, 0, 0.012)), min(1.0, (g - go - 16) / (hit - go - 16)) ** 2.1)
    m1 = m0.but("L", **moves.hand_on(palm, "L", had=(-0.80, -0.55, 0.0), hap=(-0.05, -0.05, -1), root=m0["root"], w=lambda g: st(g, go, go + 8), curl=0.10, body=m0.pose, out=0.5))
    S.person("kai", look=KAI, seed=5, keys=[(go + 6, moves.mood("strain", 0.7), 8)], **m1)
    S.track("arm", lambda _g: arm)
    S.track("palm", lambda g: S.joint("kai", "handL", g))
    if S.ghost:
        return
    _yard(S, 0.30)
    S.near = 0.002


def _rest(S, m, g, u=0.52):
    """Chỗ của cẳng tay phải khi chưa ai động vào: tính một lần từ tư thế gốc, để bàn tay kia có đích mà vung tới."""
    S.people["kai"] = world.Pose(None, m["base"], [], S.total, seed=5, drive=m["drive"], root=m["root"])
    out = _arm(S, g, u)
    del S.people["kai"]
    S.solved.clear()
    return out


def scratch(S):
    """Cỡ người: tay kia gãi lấy gãi để cái nốt đỏ, mặt nhăn."""
    a = S.f("C15", 0)
    m0 = moves.stand("seated", seed=5, pose=moves.seat_pose(SEAT, lean=5, look=(-0.25, -0.35, 0.66)), face="doubt", arms=False)
    def skin(q, d):                                                                # mặt da phía trên cẳng tay đang chúc xuống: đi theo pháp tuyến, không đi thẳng đứng
        v = Vector((-0.38, -0.20, 1))                                           # hơi nghiêng ra phía máy cho thấy nốt đỏ
        up = (v - d * d.dot(v)).normalized()
        return q - Vector((0, 0, 0.036)) + up * 0.037

    p, d = _rest(S, m0, a, 0.62)
    p = skin(p, d)
    tip = lambda g: p + d * (0.022 * math.sin((g - a) * 0.95)) + Vector((-0.004, -0.012, 0.030))                # tâm lòng bàn tay; đầu ngón chạm nốt đốt
    m1 = m0.but("L", **moves.hand_on(tip, "L", had=(-0.80, -0.22, -0.56), hap=(-0.55, 0.08, -0.83), root=m0["root"], curl=0.42, body=m0.pose, out=0.5))
    S.person("kai", look=KAI, seed=5, keys=[(a - 5, moves.mood("strain", 0.65), 4), (S.f("C15", "spit"), moves.mood("doubt", 0.9), 10)], **m1)
    S.track("arm", lambda _g: p)
    if S.ghost:
        return
    _yard(S)
    welt = R.flesh(Q.tagged("welt"), (0.62, 0.10, 0.07), (0.86, 0.27, 0.19), wet=0.2, rough=0.42, sss=0.7, sss_scale=0.004, scale=300, bump=0.3, dist=0.0004)
    S.move(R.ball((0, 0, 0), 1.0, welt, 40), lambda g: Matrix.Translation(skin(*_arm(S, g, 0.62))) @ Matrix.Diagonal((0.013, 0.013, 0.0055, 1)), scale=True)


def heat(S):
    """Mắt nhiệt: cả vườn xanh lạnh, da người cháy sáng như đèn."""
    _kai(S)
    if S.ghost:
        return
    places.backyard(S, sun=SUN, porch=True, laundry=False, stuff=False)
    _chair(S)
    S.sky((0.004, 0.006, 0.050), 1.0)
    S.exposure = 0.0

    def glow(name, stops, power):
        m = bpy.data.materials.new(Q.tagged(name))
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, em, face = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeLayerWeight")
        face.inputs["Blend"].default_value = 0.45
        nz = R._noise(nt, R._coords(nt), 5, 4, 0.6)
        add = nt.nodes.new("ShaderNodeMath")
        add.operation, add.inputs[1].default_value = "MULTIPLY_ADD", 0.22
        nt.links.new(nz, add.inputs[0])
        nt.links.new(face.outputs["Facing"], add.inputs[2])
        nt.links.new(R._ramp(nt, add.outputs[0], stops), em.inputs[0])
        em.inputs[1].default_value = power
        nt.links.new(em.outputs[0], out.inputs[0])
        return m
    hot = glow("hot", [(0.10, (1.0, 0.93, 0.62)), (0.38, (1.0, 0.56, 0.06)), (0.66, (0.90, 0.10, 0.03)), (0.95, (0.30, 0.01, 0.16))], 1.9)
    warm = glow("warm", [(0.10, (0.80, 0.10, 0.10)), (0.55, (0.42, 0.02, 0.22)), (0.95, (0.12, 0.01, 0.22))], 0.85)
    cold = glow("cold", [(0.10, (0.012, 0.050, 0.23)), (0.55, (0.008, 0.022, 0.13)), (0.95, (0.012, 0.10, 0.26))], 0.75)
    for ob in list(bpy.data.objects):
        if ob.type == "LIGHT":
            ob.hide_render = True
        kai = ob.name.startswith("kai:")
        for q in ob.material_slots:
            if q.material:
                n = q.material.name.lower()
                q.material = hot if kai and any(w in n for w in ("skin", "nail", "lip", "ear")) else warm if kai else cold

