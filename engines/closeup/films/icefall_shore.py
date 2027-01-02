"""Trên bờ của phim `icefall`: chó kéo dây sủa (C03), đèn pin trong đêm (C19), nhà gỗ ấm (C20), mặt hồ liền lại (C21)."""
import math

import beats
import belly_water as W
import blanket
import body_kit as BK
import bpy
import gains_mind as GM
import habit_beast as HB
import habit_home as HH
import icefall_air as A
import icefall_beasts as Z
import icefall_kit as K
import icefall_man as H
import moves
import numpy as np
import places_kit as P
import props as Q
import props_sport
import real
import rig as R
from icefall_lake import floes, lit
from mathutils import Matrix, Vector

DOG, POST = Vector((-0.95, 10.35, 0.0)), Vector((-0.55, 12.35, 0.0))


def ground(x, y):
    return float(K.drift(np.array([x]), np.array([y]))[0])


def tied(S, barks, f0):
    """Con chó bị cột dây vào gốc cây, kéo căng về phía hố. Trả về con chó (S.ghost: chưa dựng lưới)."""
    at = Vector((DOG.x, DOG.y, max(0.0, ground(DOG.x, DOG.y)) - 0.004))
    b = Z.dog(S, at, 6.0, Z.tug(barks, f0), watch=lambda g: (0.0, 0.3, 0.2), wag=5.0, calm=2.5)
    if S.ghost:
        return b
    HB.dog_face(b, 0.0)
    hook = Z.collar(S, b)
    top = Vector((POST.x, POST.y, ground(POST.x, POST.y)))
    P.imported("tree_stump_01", 0.85, tuple(top - Vector((0, 0, 0.06))), 0.6)
    tie = top + Vector((-0.02, -0.17, 0.27))

    def leash(g):
        a = b.at("neck", g) @ hook
        return [a.lerp(tie, t) + Vector((0, 0, -0.10 * t * (1 - t) * (1 + 0.5 * math.sin(g * 1.3)))) for t in np.linspace(0, 1, 14)]
    props_sport.rope(S, leash, r=0.0075, color=(0.50, 0.045, 0.030), name="leash")
    loop = Q.Kit().tube([tuple(tie + Vector((0.20 * math.cos(a) * 1.0, 0.17 + 0.20 * math.sin(a), 0.01 * math.sin(3 * a)))) for a in np.linspace(0, math.tau, 24)], 0.0085, Q.fabric("leash_loop", (0.50, 0.045, 0.030), 500))
    loop.ob("leash_loop")
    nose = lambda g: b.at("head", g) @ Vector((0, -0.57, 0.645))  # noqa: E731
    import tongue_kit as T  # noqa: PLC0415
    T.breath(S, nose, (0.02, -0.42, 0.10), [q + 2 for q in barks], dur=30, strength=0.55, size=(0.020, 0.11), name="steam_dog")
    return b


# ================================================================ C03
def shore(S):
    f0, die = S.f("C03", 0), S.f("C03", "die")
    barks = [f0 + 12, f0 + 24, f0 + 48, f0 + 60, die, die + 13, die + 37, die + 50]
    tied(S, barks, f0)
    m = H.hang(quake=0.7, gasp=(0.5, 3.0), look=(0.1, -4, 0.3))
    H.hero(S, m, [(f0 - 4, moves.mood("fear"), 2)])
    S.track("hole", lambda _g: Vector((0, 0.2, 0.1)))
    if S.ghost:
        return
    A.veil(S, "C03", "in", "breath", (0, -1))
    K.lake(S, "day", clear=0.34)
    floes(S, [(0.47, 0.72, 0.38, 0.4, 2), (-0.44, 0.90, 0.32, 1.9, 5)])
    H.wet(S)
    lit(S, "day", tuple(DOG + Vector((0, -0.4, 0.65))), (1.4, 8.3, 1.7), 46)


# ================================================================ C19
def night(S):
    f0, some, hear = S.f("C19", 0), S.f("C19", "someone"), S.f("C19", "hear")
    barks = [f0 + 8, f0 + 20, f0 + 42, f0 + 54, some - 4, some + 10, hear + 8]
    tied(S, barks, f0)
    stop = hear + 12
    zg = lambda x, y: max(0.0, ground(x, y)) + 0.030  # noqa: E731
    m = moves.run(2.9, path=[(5.4, 12.7), (2.6, 12.0), (0.55, 11.15)], start=None, stop=stop, at_f=f0 - 6, seed=5, effort=0.35)
    base_root = m["root"]
    m = m.ride(lambda g: Matrix.Translation((0, 0, zg(*base_root(g).translation.xy))))
    aim = lambda g: Vector((DOG.x, DOG.y - 0.2, 0.5)).lerp(Vector((0.1, 1.4, 0.1)), beats.ease((g - hear + 4) / 18))  # noqa: E731
    root = m["root"]
    hold = lambda g: root(g) @ Vector((-0.34, -0.48, 1.16 + 0.02 * math.sin(g * 0.6)))  # noqa: E731
    way = lambda g: (root(g).to_3x3().inverted() @ (aim(g) - hold(g))).normalized()  # noqa: E731
    m = m.but("R", look=lambda g: (1.0, tuple(root(g).inverted() @ (aim(g) + Vector((0, 0, 0.3))))), **moves.hand_on(hold, "R", had=lambda g: way(g) * 0.35 + Vector((0.3, -0.8, 0)), hap=(0.9, -0.1, -0.3), root=root, body=m.pose, curl=0.95, out=1.45))
    strap = lambda g: root(g) @ Vector((0.32, -0.24, 1.06 + 0.03 * math.sin(g * 0.45)))  # noqa: E731
    m = m.but("L", **moves.hand_on(strap, "L", had=(-0.3, -0.8, 0.2), hap=(-0.8, -0.2, -0.2), root=root, body=m.pose, curl=0.5, out=1.35))
    look = {"build": "woman", "skin": "#8d5a3b", "hair": "#1a110c", "hairdo": "ponytail", "top": "puffer:#2f6a63", "bottom": "jeans:#23262e", "shoes": "boots:#4a3524", "hat": "beanie:#e6ddca", "gloves": "#20262b"}
    S.person("mara", look=look, seed=5, keys=[(f0, moves.mood("worry", 0.9, jaw=0.2), 2), (hear, moves.mood("fear", 0.8, jaw=0.5), 8)], **m)
    S.track("mara", lambda g: root(g) @ Vector((0, 0, 1.45)))
    S.track("torch", hold)
    if S.ghost:
        return
    A.veil(S, "C19", "in", "frost")
    A.veil(S, "C19", "out", "ember")
    K.lake(S, "night")
    P.snow(S, (8, 6, 5), 620, 0.6, (0, 10.5, 2.2), 0.0055, 2)
    _torch(S, hold, aim)
    _coil(S)
    P.soft((-2.6, 7.6, 2.4), (-0.6, 10.3, 0.6), 30, (0.50, 0.64, 1.0), 2.2)
    K.done(S, "night", (12, 90))
    real.mood(bpy.context.scene, Vector((DOG.x, DOG.y - 0.3, 0.6)), world=0.8)


def _torch(S, hold, aim):
    """Đèn pin cầm tay: thân nhôm, chụp sáng, chùm sáng thật quét theo `aim`."""
    k, body = Q.Kit(), Q.col("torch_body", (0.02, 0.02, 0.022), metal=0.6, rough=0.35)
    k.lathe([(0, -0.085), (0.015, -0.085), (0.016, 0.05), (0.024, 0.075), (0.025, 0.100), (0.022, 0.100)], body, n=28)
    k.lathe([(0.0215, 0.098), (0, 0.098)], Q.col("torch_lens", (1.0, 0.93, 0.78), glow=26.0), n=28)
    ob = k.ob("torch")
    turn = lambda g: (aim(g) - Vector(hold(g))).to_track_quat("Z", "Y").to_matrix().to_4x4()  # noqa: E731
    S.move(ob, lambda g: Matrix.Translation(hold(g)) @ turn(g))
    li = bpy.data.lights.new("torch_beam", "SPOT")
    li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = 620, (1.0, 0.88, 0.68), math.radians(30), 0.55, 0.02
    beam = bpy.data.objects.new("torch_beam", li)
    bpy.context.scene.collection.objects.link(beam)
    S.move(beam, lambda g: Matrix.Translation(Vector(hold(g)) + (aim(g) - Vector(hold(g))).normalized() * 0.12) @ turn(g) @ Matrix.Rotation(math.pi, 4, "X"))


def _coil(S, who="mara"):
    """Cuộn dây cứu đeo chéo vai."""
    k, hemp = Q.Kit(), Q.grain("rescue_rope", (0.50, 0.16, 0.02), (0.90, 0.38, 0.06), scale=260, bump=0.9, dist=0.002, rough=0.7)
    for i in range(7):
        r = 1 + 0.018 * (i - 3)
        k.tube([((0.225 * r * math.cos(t) + 0.010 * (i % 3)), -0.055 + (0.165 + 0.006 * (i % 2)) * math.sin(t) * (1.0 if math.sin(t) < 0 else 0.92), 1.215 - 0.265 * r * math.cos(t) + 0.006 * math.sin(3 * t + i)) for t in np.linspace(0, math.tau, 40)], 0.0065, hemp, n=10)
    S.move(k.ob("rescue_coil"), lambda g: S.bone(who, "chest", g), scale=True)


# ================================================================ C20
def _flames(S, at, w=0.50, h=0.52):
    """Lửa củi: nhiều lớp lưỡi lửa mỏng cuộn lên, rách ở ngọn."""
    for i in range(6):
        m, nt, out = W._new(f"flame{i}")
        tr, em, mx, tc = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeTexCoord"))
        k = lambda op, *a, nt=nt, **kw: P._m(nt, op, *a, **kw)  # noqa: E731
        sep, com = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        x, z = k("DIVIDE", sep.outputs["X"], w / 2), k("DIVIDE", sep.outputs["Z"], h)
        t = BK.value(S, nt, lambda g, i=i: g / 30 * (1.35 + 0.1 * i) + 7.3 * i)
        nt.links.new(k("MULTIPLY", x, 1.5), com.inputs[0])
        nt.links.new(k("SUBTRACT", k("MULTIPLY", z, 1.35), t), com.inputs[2])
        com.inputs[1].default_value = i * 3.1
        n = R._noise(nt, com.outputs[0], 2.1, 4, 0.55)
        f = k("ADD", k("SUBTRACT", k("SUBTRACT", 0.92, k("MULTIPLY", z, 1.15)), k("MULTIPLY", k("ABSOLUTE", x), k("MULTIPLY_ADD", z, 0.7, 0.55))), k("MULTIPLY", k("SUBTRACT", n, 0.5), 2.6))
        nt.links.new(R._ramp(nt, f, [(0.0, (0.55, 0.035, 0.002)), (0.35, (1.0, 0.20, 0.012)), (0.95, (1.0, 0.62, 0.16))]), em.inputs[0])
        nt.links.new(k("MULTIPLY", k("MULTIPLY", f, 1.0, clamp=True), 6.0), em.inputs[1])
        nt.links.new(k("MULTIPLY", f, 2.4, clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        ob = Q.Kit().grid([[(-w / 2, 0, 0), (w / 2, 0, 0)], [(-w / 2, 0, h), (w / 2, 0, h)]], m).ob(f"flame{i}")
        ob.matrix_world = Matrix.Translation(Vector(at) + Vector((0.05 * math.sin(i * 2.2), 0.045 * (i - 2.5), 0))) @ Matrix.Rotation(0.28 * math.sin(i * 1.7), 4, "Z")
        ob.visible_shadow = False


def _hearth(S, x, y):
    """Lò sưởi đá: tường đá hộc, miệng lò sẫm, khúc củi đang cháy, kệ gỗ."""
    stone = Q.grain("hearth_stone", (0.13, 0.115, 0.10), (0.36, 0.33, 0.29), scale=5, bump=1.0, dist=0.02, rough=0.9)
    dark, rnd, k = Q.col("soot", (0.012, 0.010, 0.009), rough=0.95), np.random.default_rng(3), Q.Kit()
    z = 0.0
    while z < 2.6:                                                                 # từng hàng đá hộc, chừa miệng lò
        hgt = rnd.uniform(0.15, 0.23)
        u = -0.95
        while u < 0.95:
            wid = min(rnd.uniform(0.20, 0.40), 0.97 - u)
            mid = u + wid / 2
            if not (abs(mid) < 0.42 + wid * 0.3 and z < 0.68):
                k.box((wid - 0.014, 0.34 + rnd.uniform(-0.02, 0.03), hgt - 0.014), (x + mid, y - 0.06 + rnd.uniform(-0.012, 0.012), z + hgt / 2), stone, 0.026)
            u += wid
        z += hgt
    k.box((1.9, 0.10, 2.6), (x, y + 0.08, 1.3), dark, 0.0).box((1.10, 0.05, 0.02), (x, y - 0.02, 0.012), dark, 0.0)
    k.box((2.1, 0.58, 0.07), (x, y - 0.34, 0.035), stone, 0.02)
    k.box((2.05, 0.30, 0.085), (x, y - 0.27, 1.36), P.planks("mantel", (0.15, 0.085, 0.045), (0.30, 0.19, 0.11), width=2, axis="X"), 0.012)
    k.ob("hearth")
    bark, glow = Q.grain("log_bark", (0.03, 0.018, 0.012), (0.12, 0.075, 0.05), scale=30, axis=(0.2, 1, 1), bump=1, dist=0.01, rough=0.95), Q.col("ember_bits", (1.0, 0.22, 0.03), glow=5.0)
    logs = Q.Kit()
    for a, r, h, yaw in ((-0.02, 0.052, 0.13, 0.10), (0.03, 0.046, 0.14, -0.16), (0.0, 0.050, 0.215, 0.35)):
        d = Vector((math.cos(yaw), math.sin(yaw) * 0.6, 0.04))
        c = Vector((x, y - 0.14 + a * 2, h))
        logs.tube([tuple(c - d * 0.25), tuple(c), tuple(c + d * 0.25)], r, bark, n=18)
    for _i in range(46):
        logs.ball((x + rnd.normal(0, 0.13), y - 0.14 + rnd.normal(0, 0.045), 0.085 + rnd.uniform(0, 0.03)), rnd.uniform(0.008, 0.020), glow, 8)
    logs.ob("logs")
    _flames(S, (x, y - 0.15, 0.10))


def cabin(S):
    f0, hour, end = S.f("C20", 0), S.f("C20", "hour"), S.f("C21", 0)
    at, yaw = (0.0, 0.0, 0.0), 14.0
    m = GM.resting(at, yaw, seed=6, but=("R", "L"))
    root = m["root"]
    cup = lambda g: root(g) @ Vector((-0.02, -0.335, 0.865 + 0.008 * math.sin(g * 0.09)))  # noqa: E731
    for q, x in H.SIDES.items():
        m = m.but(q, **moves.hand_on(lambda g, x=x: cup(g) + root(g).to_3x3() @ Vector((x * 0.047, 0.002, 0.045)), q, had=(-x * 0.35, -0.75, 0.25), hap=(-x * 0.95, -0.25, 0.0), root=root, body=m.pose, curl=0.55, out=0.5))
    fire = Vector((1.55, 1.05, 0.35))
    eye = lambda g: Vector((-0.1, -1.6, 0.42)).lerp(fire + Vector((-0.5, -1.0, 0.2)), beats.ease((g - f0 - 26) / 26))  # noqa: E731
    m = m.but(look=lambda g: (1.0, tuple(root(g).inverted() @ eye(g))))
    m = beats.alive(m, at=f0)
    S.person("man", look={**H.MAN, "top": "sweater:#a9471f", "bottom": "joggers:#3b4048", "shoes": "socks:#d8cfba", "gloves": None, "change": "đã được cứu về nhà, thay đồ khô"}, seed=3, keys=[(f0 - 4, moves.mood("relief", 0.7), 2), (hour, moves.mood("calm", smile=0.25, shut=0.25), 14)], **m)
    doze = {**HB.LIE, "A": (0.03, -0.395, 0.165), "hd": (0.10, -1, -0.10)}
    d = Z.dog(S, (-0.14, -0.74, 0.0), 78.0, [(f0 - 20, doze), (end + 20, doze)], watch=None, wag=3.0)
    S.track("man", lambda g: S.joint("man", "head", g))
    S.track("cup", lambda g: cup(g) + Vector((0, 0, 0.09)))
    S.track("feet", lambda g: (S.joint("man", "ballR", g) + S.joint("man", "ballL", g)) / 2)
    S.track("clock", lambda _g: Vector((-0.42, 1.10, 1.92)))
    if S.ghost:
        return
    A.veil(S, "C20", "in", "ember")
    A.veil(S, "C20", "out", "mist")
    HB.dog_face(d, 0.1)
    S.sky((0.010, 0.014, 0.030), 0.6)
    S.far, S.exposure = 60.0, 0.28
    log = P.planks("cabin_log", (0.20, 0.115, 0.060), (0.42, 0.26, 0.15), width=0.19, length=3.2, rough=0.6, axis="X")
    P.plane("floor", -4, 4, -4, 1.2, P.planks("cabin_floor", (0.16, 0.095, 0.050), (0.34, 0.21, 0.12), width=0.15, rough=0.45), 0.0)
    wall = Q.Kit()
    for j in range(15):                                                            # tường khúc gỗ tròn
        for x0, x1 in ((-4, 0.58), (2.52, 4)):
            wall.tube([(x0, 1.24, 0.09 + 0.18 * j), (x1, 1.24, 0.09 + 0.18 * j)], 0.096, log, n=16)
        wall.tube([(-3.1, 1.3, 0.09 + 0.18 * j), (-3.1, -4, 0.09 + 0.18 * j)], 0.096, log, n=16)
    wall.ob("log_wall")
    _hearth(S, 1.55, 1.20)
    _window()
    HH.rug(S, (0.1, -0.55), 1.9, 1.35)
    GM.armchair(at=at, yaw=yaw, color=(0.10, 0.17, 0.155))
    P.imported("wall_clock", 0.34, (-0.42, 1.115, 1.75), 0.0)
    P.imported("Lantern_01", 0.30, (0.95, 0.88, 1.40), 0.5)
    P.imported("throw_pillows_01", 0.5, (-2.3, 0.75, 0.0), 0.4)
    plaid = Q.fabric("plaid", (0.30, 0.055, 0.045), 240)
    blanket.cover(S, "man", int(f0) - 3, int(end) + 4, plaid, bed=(0, -0.10, 0.44, 0.95, 0.60), at=(0.03, -0.36), size=(1.25, 1.15), n=(56, 52), drop=0.60)
    mug = HH.mug(S, lambda _g: 0.85, "mug", (0.16, 0.30, 0.30))
    S.move(mug, lambda g: Matrix.Translation(cup(g)) @ Matrix.Rotation(math.radians(yaw + 150), 4, "Z"))
    Q.steam(S, (0, 0, 0.095), 0.34, 0.040, strength=0.55, parent=mug)
    glow = P.soft((1.55, 0.55, 0.45), (0, -0.3, 0.8), 60, (1.0, 0.46, 0.16), 0.55)
    S.value(glow.data, "energy", lambda g: 60 * (1 + 0.16 * math.sin(g * 0.9) + 0.10 * math.sin(g * 2.3 + 1)))
    P.soft((-2.4, -2.2, 2.1), (0, 0, 0.9), 16, (0.62, 0.72, 1.0), 1.4)
    P.soft((0.95, 0.70, 1.62), (0, -0.2, 0.9), 7, (1.0, 0.66, 0.34), 0.12)
    real.mood(bpy.context.scene, Vector((0, -0.2, 1.25)), key=1.1, fill=0.45)


def _window():
    """Cửa sổ nhỏ: ngoài trời đêm tuyết xanh."""
    k, pine = Q.Kit(), P.planks("frame_wood", (0.22, 0.13, 0.07), (0.40, 0.26, 0.15), width=2, axis="X")
    x, z, w, h = -1.65, 1.55, 0.78, 0.86
    k.box((w, 0.02, h), (x, 1.14, z), Q.mat("night_pane", lambda q: R.solid(q, (0.035, 0.070, 0.165), rough=0.08, glow=0.55, noise=0.5, scale=4)), 0.0)
    for dx in (-w / 2, 0, w / 2):
        k.box((0.055 if dx else 0.03, 0.06, h + 0.06), (x + dx, 1.115, z), pine, 0.006)
    for dz in (-h / 2, 0, h / 2):
        k.box((w + 0.08, 0.06, 0.055 if dz else 0.03), (x, 1.113, z + dz), pine, 0.006)
    k.ob("cabin_window")
    drift = Q.Kit().tube([(x - 0.33, 1.118, z - h / 2 + 0.045), (x, 1.118, z - h / 2 + 0.060), (x + 0.33, 1.118, z - h / 2 + 0.040)], 0.030, Q.col("fir_snow", (0.80, 0.85, 0.92), rough=0.9), n=12, radii=[0.5, 1, 0.6])
    drift.ob("sill_snow")


# ================================================================ C21: sáng hôm sau, mặt băng phẳng như chưa có gì
def morning(S):
    f0, again = S.f("C21", 0), S.f("C21", "again")
    m = moves.walk(0.62, frm=(0.0, 9.4, 0.0), to=(0.0, 0.6, 0.0), at_f=f0 - 10, seed=8, look=(0.3, -4, 0.9))
    base_root = m["root"]
    m = m.ride(lambda g: Matrix.Translation((0, 0, max(0.0, ground(*base_root(g).translation.xy)) + 0.015)))
    look = {"build": "man", "skin": "#b9805c", "hair": "#2a1a10", "hairdo": "short", "top": "parka:#2b4a72", "bottom": "jeans:#2a2c33", "shoes": "boots:#2d2620", "hat": "beanie:#d8cfba", "gloves": "#1f2226", "scarf": "#b5402a"}
    S.person("next", look=look, seed=8, keys=[(f0, moves.mood("calm"), 2)], **m)
    S.track("next", lambda g: S.joint("next", "chest", g))
    S.track("spot", lambda _g: Vector((0, 0.36, 0)))
    if S.ghost:
        return
    A.veil(S, "C21", "in", "mist")
    K.lake(S, "dawn", hole=False, prints=[q for q in K.steps() if q[1] > 1.5])
    K.cracks(S, "healed_crack", (0.0, 0.36), f0 - 400, n=9, far=1.0, grow=8, wide=0.0030, seed=21, z=0.0035)
    K.cracks(S, "crack_new", (0.05, 0.50), again - 4, n=8, far=2.4, grow=12, wide=0.0055, seed=14, z=0.004)
    P.soft((-1.8, 1.8, 1.8), (0, 5.0, 1.3), 60, (1.0, 0.76, 0.60), 1.5)
    K.done(S, "dawn", (14, 120), wet=False)
    real.mood(bpy.context.scene, Vector((0, 4.4, 1.5)), world=0.8)


STAGES = {"shore": shore, "night": night, "cabin": cabin, "morning": morning}
