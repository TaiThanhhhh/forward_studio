"""Phim bóng gôn, các cảnh trong ống gió: khói thật quanh bóng (smoke_kit), bản đồ áp suất, giá đo lực nâng và lực cản."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import smoke_kit as K
import tug_parts as P
from golf_kit import MAYA_LAB, MAYA_SZ, dimpled_ball, mixf, ramp_ab, smooth_ball, soft_light, turn_m
from mathutils import Matrix, Vector

Z = 1.32
GLASS = (2.30, -1.28, 0.0)                                                         # chỗ Maya đứng sau kính, giữa hai cột
BOX = (-3.6, 5.2, -3.4, 3.4)


def _lines(n=46, top=3.3):
    return np.linspace(-top, top, n)


def _tunnel(S, *, velvet=True, sting=False):
    """Buồng thử: bỏ vệt gió vẽ và cần đỡ có sẵn; velvet = tấm nền đen nhám sau bóng để khói nổi lên (ống khói thật đều có)."""
    places.wind_tunnel(S, kind="model", wind=20.0)
    for ob in bpy.data.objects:
        n = ob.name.split("/")[-1]
        if n.startswith("streak") or (n == "sting" and not sting):
            ob.hide_render = True
    if velvet:
        k, blk, edge = Q.Kit(), Q.col("velvet", (0.0035, 0.0040, 0.0050), rough=1.0), Q.col("velvet_rail", (0.16, 0.17, 0.18), rough=0.35, metal=0.9)
        side = -1 if velvet == "far" else 1                                       # "far": nhìn từ phía Maya, nền nằm bên kia bóng
        k.box((0.03, 7.0, 2.86), (side * 1.52, 0.35, 1.50), blk)
        for z in (0.06, 2.94):
            k.box((0.05, 7.1, 0.03), (side * 1.50, 0.35, z), edge, 0.004)
        k.ob("velvet")
        S.exposure = (S.exposure or 0.0) - 0.10


def _lights(z=Z):
    soft_light((-1.15, -1.5, z + 0.75), (0.0, 0.0, z), 26.0, (1.0, 0.96, 0.90), 0.9)
    soft_light((-0.9, 1.5, z - 0.5), (0.0, 0.0, z), 7.0, (0.42, 0.66, 1.0), 0.9)


def _maya(S, *, look=(0.0, 0.0, Z), face="curious", keys=(), lean=None):
    m = moves.stand("curious", seed=3, at=GLASS, yaw=-119.0, size=MAYA_SZ, face=face)
    m = m.but(base={"look": m.own(look)})
    if lean is not None:
        add = lambda q: (lambda g: (1.0, tuple(v * lean(g) for v in q)))  # noqa: E731
        m = m.plus({"+sp": add((-5, 0, 0)), "+ch": add((-7, 0, 0))})
    S.person("maya", look=MAYA_LAB, size=MAYA_SZ, seed=3, keys=keys, **m)


def _follow(S, ob, fn):
    S.move(ob, lambda g: Matrix.Translation(fn(g)))


def _sting(S, r, at, *, mast=1.05, load=True, name="sting_arm"):
    """Cần đo: thanh thép nằm ngang cắm vào lưng bóng, trượt trong ống cân lực gắn trên cột dẹt."""
    st, dk = Q.col("arm_steel", (0.56, 0.57, 0.59), rough=0.24, metal=1.0), Q.col("arm_dark", (0.055, 0.060, 0.068), rough=0.4, metal=0.7)
    bar = Q.Kit().tube([(0, r * 0.92, 0), (0, mast + 0.05, 0)], 0.008, st, n=16).lathe([(0, 0), (0.020, 0.006), (0.020, 0.030), (0.010, 0.045), (0, 0.045)], st, (0, r * 0.96, 0), "Y", 24).ob(f"{name}_bar")
    _follow(S, bar, at)
    g0 = at(S.film[0])
    k = Q.Kit()
    k.lathe([(0, -0.10), (0.026, -0.10), (0.030, -0.09), (0.030, 0.09), (0.026, 0.10), (0, 0.10)], dk, (0, mast - 0.02, g0.z), "Y", 32)
    k.box((0.020, 0.10, g0.z), (0, mast, g0.z / 2), st, 0.009)
    if load:
        k.lathe([(0.0305, -0.012), (0.033, -0.010), (0.033, 0.010), (0.0305, 0.012)], Q.col("arm_band", (0.80, 0.20, 0.03), rough=0.3), (0, mast - 0.05, g0.z), "Y", 32)
    k.ob(f"{name}_mast")


def _readout(S, at, values, step, *, h=0.10, name="cd"):
    """Bảng số trên nền đen, quay về máy (−x). values = các chuỗi số, step(g) = đang hiện số thứ mấy."""
    face = Matrix.Translation(at) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    k = Q.Kit()
    wide = h * 2.35
    k.box((wide, 0.012, h * 1.75), (0, 0.010, 0), Q.col("cd_face", (0.006, 0.008, 0.010), rough=0.3, coat=0.6), 0.006)
    k.box((wide + 0.016, 0.016, h * 1.75 + 0.016), (0, 0.020, 0), Q.col("cd_frame", (0.30, 0.31, 0.32), rough=0.3, metal=0.9), 0.008)
    k.ob(f"{name}_case").matrix_world = face
    led = Q.col("cd_led", (0.45, 1.0, 0.62), glow=2.6)
    for i, t in enumerate(values):
        ob = P.digits(t, led, (0, 0, 0), h, f"{name}_{i}")
        S.move(ob, lambda g, i=i: face @ Matrix.Translation((-h * 0.92, 0, -h * 0.5)) @ Matrix.Scale(1.0 if step(g) == i else 0.0001, 4), scale=True)


# ================================================================ C05: bóng quay ngược trên trục, khói bị bẻ xuống, bóng nâng lên
def _spinner(S, r, at, turn, *, smooth=False, name="spin"):
    """Bóng gắn đầu trục mô tơ; hộp mô tơ trượt trên ray đứng sau tấm nền."""
    b = smooth_ball(r, color=(0.90, 0.90, 0.89), name=f"{name}_ball", subdiv=6) if smooth else dimpled_ball(r, name=f"{name}_ball", subdiv=7, depth=0.036)
    S.move(b, lambda g: Matrix.Translation(at(g)) @ turn_m(turn(g), 0.0, 0.0) @ Matrix.Rotation(0.5, 4, "Z"))
    st, dk = Q.col("arm_steel", (0.56, 0.57, 0.59), rough=0.24, metal=1.0), Q.col("arm_dark", (0.055, 0.060, 0.068), rough=0.4, metal=0.7)
    k = Q.Kit().tube([(r * 0.95, 0, 0), (1.28, 0, 0)], 0.011, st, n=18).lathe([(0, 1.20), (0.055, 1.20), (0.060, 1.21), (0.060, 1.36), (0, 1.36)], dk, axis="X", n=36)
    k.box((0.05, 0.16, 0.16), (1.38, 0, 0), dk, 0.012)
    _follow(S, k.ob(f"{name}_motor"), at)
    k = Q.Kit()
    for y in (-0.05, 0.05):
        k.tube([(1.44, y, 0.4), (1.44, y, 2.7)], 0.009, st, n=12)
    k.ob(f"{name}_rail")


def c05spin(S):
    f_bs, f_from, f1 = S.f("C05", "backspin"), S.f("C05", "from"), S.f("C05", 1)
    r = 0.20
    at = lambda g: Vector((0.0, 0.0, Z - 0.10 + 0.24 * ramp_ab(g, f_from - 20, f1 - 4)))  # noqa: E731
    S.track("lift_ball", at)
    if S.ghost:
        return
    _tunnel(S)
    _spinner(S, r, at, lambda g: -(g - f_bs) * 0.26, name="lift")
    sh = K.sheet(S, "c05_smoke", K.Flow(wide=0.60, sep=0.45, churn=0.55, skin=0.25, lift=0.52), r, lines=_lines(40, 2.9), box=(-3.0, 4.2, -3.2, 3.0), heat=1.0, x=-0.02)
    _follow(S, sh, at)
    _lights()


# ================================================================ C06: giá đo lực nâng có thang 0 / 50 / 100
LOW, SPAN, R6 = 1.10, 0.42, 0.155


def _lift_rig(S, at, smooth, turn, flow, name):
    _tunnel(S)
    _spinner(S, R6, at, turn, smooth=smooth, name=name)
    sh = K.sheet(S, f"{name}_smoke", flow, R6, lines=_lines(40, 2.9), box=(-3.4, 4.8, -3.2, 3.0), heat=1.0, x=-0.02)
    _follow(S, sh, at)
    k, white, dim, red = Q.Kit(), Q.col("rule_mark", (0.90, 0.90, 0.88), glow=0.55), Q.col("rule_body", (0.040, 0.044, 0.050), rough=0.5), Q.col("rule_hand", (1.0, 0.24, 0.05), glow=1.4)
    x, y = 0.34, -0.40                                                             # thước đứng ở phía đầu gió
    k.box((0.012, 0.115, SPAN + 0.16), (x, y, LOW + SPAN / 2), dim, 0.004)
    for i in range(21):
        w = 0.052 if i % 10 == 0 else 0.034 if i % 5 == 0 else 0.020
        k.box((0.003, w, 0.0034 if i % 5 else 0.0055), (x - 0.008, y + 0.050 - w / 2, LOW + SPAN * i / 20), white)
    k.ob(f"{name}_rule")
    for t, u in (("0", 0.0), ("50", 0.5), ("100", 1.0)):
        ob = P.digits(t, white, (0, 0, 0), 0.030, f"{name}_n{t}")
        ob.matrix_world = Matrix.Translation((x - 0.008, y - 0.062, LOW + SPAN * u - 0.015)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    hand = Q.Kit().add([(x - 0.012, y + 0.056, 0), (x - 0.012, y + 0.112, 0.020), (x - 0.012, y + 0.112, -0.020)], [(0, 1, 2)], red, False).ob(f"{name}_hand")
    S.move(hand, lambda g: Matrix.Translation((0, 0, at(g).z)))
    _lights(LOW + SPAN / 2)


def _bob(g):
    return 0.0035 * math.sin(g * 0.31) + 0.002 * math.sin(g * 0.77)


def c06spin(S):
    """Bóng trơn, chỉ có xoáy: lên được nửa thang."""
    f0, f_half = S.f("C06", 0), S.f("C06", "half")
    at = lambda g: Vector((0.0, 0.0, LOW + SPAN * 0.5 * ramp_ab(g, f0 + 4, f_half + 8) + _bob(g)))  # noqa: E731
    S.track("rig", lambda _g: Vector((0.0, 0.0, LOW + SPAN * 0.5)))
    if S.ghost:
        return
    _lift_rig(S, at, True, lambda g: -(g - f0) * 0.26, K.Flow(wide=1.05, sep=0.0, churn=0.9, lift=0.28), "half")


def c06full(S):
    """Cùng tốc độ xoáy, bóng có vết lõm: lên hết thang."""
    f_give = S.f("C06", "give")
    at = lambda g: Vector((0.0, 0.0, LOW + SPAN * (0.5 + 0.5 * ramp_ab(g, f_give + 2, f_give + 20)) + _bob(g)))  # noqa: E731
    S.track("rig", lambda _g: Vector((0.0, 0.0, LOW + SPAN * 0.62)))
    if S.ghost:
        return
    _lift_rig(S, at, False, lambda g: -(g - f_give) * 0.26, K.Flow(wide=0.55, sep=0.5, churn=0.55, skin=0.3, lift=0.55), "full")


# ================================================================ cận cảnh lớp khí sát mặt bóng
def _close(S, name, flow, r, smooth, spin=0.0):
    ball = Vector((0.0, 0.0, Z))
    S.track("top", lambda _g: ball + Vector((0.0, 0.0, r)))
    S.track("ball", lambda _g: ball)
    if S.ghost:
        return
    _tunnel(S)
    b = smooth_ball(r, color=(0.62, 0.62, 0.61), name=f"{name}_ball", subdiv=6, rough=0.14) if smooth else dimpled_ball(r, color=(0.62, 0.62, 0.61), name=f"{name}_ball", subdiv=7, depth=0.036)
    f0 = S.film[0]
    S.move(b, lambda g: Matrix.Translation(ball) @ turn_m(-(g - f0) * spin, 0, 0) @ Matrix.Rotation(0.4, 4, "Z"))
    sh = K.sheet(S, f"{name}_smoke", flow, r, lines=K.skin_lines(n=9, far=9, top=1.7), box=(-1.7, 2.3, 0.10, 2.2), px=330, gain=0.75, x=-r * 0.20)
    sh.location = ball
    _sting(S, r, lambda _g: ball, name=f"{name}_arm")
    _lights()


def c06macro(S):
    _close(S, "c06m", K.Flow(**{**K.DIMPLED, "skin": 0.5}), 0.26, False, 0.02)


def c07skin(S):
    _close(S, "c07s", K.Flow(**{**K.DIMPLED, "skin": 0.12}), 0.26, False)


def c08(S):
    _close(S, "c08", K.Flow(wide=1.12, sep=0.15, churn=0.4), 0.26, True)


def c12(S):
    _close(S, "c12", K.Flow(**{**K.DIMPLED, "skin": 0.62}), 0.26, False)


# ================================================================ C07: nhìn qua vai Maya vào buồng thử
def c07(S):
    f0, f_hide = S.f("C07", 0), S.f("C07", "hides")
    _maya(S, keys=[(f0, {**moves.mood("curious")}, 6), (f_hide + 6, {**moves.mood("surprise", 0.5)}, 8)])
    ball = Vector((0.0, 0.0, Z))
    S.track("ball", lambda _g: ball)
    if S.ghost:
        return
    _tunnel(S, velvet="far")
    r = 0.20
    b = dimpled_ball(r, name="c07_ball", subdiv=6, depth=0.036)
    b.location = ball
    sh = K.sheet(S, "c07_smoke", K.Flow(**K.DIMPLED), r, lines=_lines(), box=BOX, px=110, x=0.02)
    sh.location = ball
    _sting(S, r, lambda _g: ball)
    _lights()
    soft_light((1.5, -2.4, 2.3), (2.3, -1.3, 1.4), 16.0, (1.0, 0.86, 0.72), 0.8)


# ================================================================ nhìn ngang: bóng và cả vệt khói sau lưng
def _profile(S, name, flow, smooth, r=0.165, **kw):
    ball = Vector((0.0, 0.0, Z))
    S.track("ball", lambda _g: ball)
    if S.ghost:
        return
    _tunnel(S)
    b = smooth_ball(r, color=(0.84, 0.84, 0.83), name=f"{name}_ball", subdiv=6) if smooth else dimpled_ball(r, name=f"{name}_ball", subdiv=6, depth=0.036)
    b.location = ball
    sh = K.sheet(S, f"{name}_smoke", flow, r, lines=_lines(), box=BOX, px=115, x=-0.015, **kw)
    sh.location = ball
    _sting(S, r, lambda _g: ball, name=f"{name}_arm")
    _lights()


def c08side(S):
    _profile(S, "c08b", K.Flow(wide=1.12, sep=0.15, churn=0.4), True)


def c09(S):
    _profile(S, "c09", K.Flow(**K.SMOOTH), True)


def c12side(S):
    _profile(S, "c12b", K.Flow(**K.DIMPLED), False)


# ================================================================ C10: vùng xoáy là vùng áp suất thấp, bóng bị kéo lùi
def c10(S):
    f_low, f_drag, f1 = S.f("C10", "low"), S.f("C10", "drags"), S.f("C10", 1)
    r = 0.165
    at = lambda g: Vector((0.0, 0.17 * ramp_ab(g, f_drag - 4, f1 - 14) + 0.002 * math.sin(g * 0.9), Z))  # noqa: E731
    S.track("ball", lambda _g: Vector((0.0, 0.0, Z)))
    if S.ghost:
        return
    _tunnel(S)
    b = smooth_ball(r, color=(0.84, 0.84, 0.83), name="c10_ball", subdiv=6)
    _follow(S, b, at)
    fl = K.Flow(**K.SMOOTH)
    sh = K.sheet(S, "c10_smoke", fl, r, lines=_lines(), box=BOX, px=115, x=-0.015, alpha=0.75)
    _follow(S, sh, at)
    cp, al = K.pressure(S, "c10_cp", fl, r)
    _follow(S, cp, at)
    S.value(al, "default_value", lambda g: 0.62 * ramp_ab(g, f_low - 14, f_low + 8))
    _sting(S, r, at, name="c10_arm")
    st = Q.col("mark_post", (0.86, 0.86, 0.84), glow=0.5)                          # vạch mốc chỗ bóng đứng lúc đầu
    k = Q.Kit()
    for i in range(9):
        k.box((0.004, 0.0035, 0.030 if i % 4 else 0.055), (-0.03, -r + 0.03 * i, Z - r - 0.085), st)
    k.ob("c10_marks")
    _lights()


# ================================================================ C14: trên bóng trơn, dưới bóng lõm; số đo là hệ số cản thật (0.50 và 0.25)
def c14(S):
    f_get, f_sh, f_dr = S.f("C14", 0), S.f("C14", "shrinks"), S.f("C14", "drops")
    r, zt, zb = 0.150, 1.70, 0.98
    drop = lambda g: ramp_ab(g, f_sh - 6, f_dr + 12)  # noqa: E731
    top, bot = (lambda _g: Vector((0.0, 0.06, zt))), (lambda g: Vector((0.0, 0.06 * (1 - drop(g)), zb)))
    S.track("both", lambda _g: Vector((0.0, 0.0, (zt + zb) / 2)))
    if S.ghost:
        return
    _tunnel(S)
    a, b = smooth_ball(r, color=(0.84, 0.84, 0.83), name="c14_smooth", subdiv=6), dimpled_ball(r, name="c14_dimpled", subdiv=6, depth=0.036)
    _follow(S, a, top)
    _follow(S, b, bot)
    box, ln = (-3.6, 5.4, -2.35, 2.35), _lines(32, 2.2)
    _follow(S, K.sheet(S, "c14_top", K.Flow(**K.SMOOTH), r, lines=ln, box=box, px=115, x=-0.015), top)
    _follow(S, K.sheet(S, "c14_bot", K.Flow(**{**K.SMOOTH, "seed": 9}), r, lines=ln, box=box, px=115, x=-0.015, to=(K.Flow(**K.DIMPLED), f_get + 14, f_sh + 12)), bot)
    _sting(S, r, top, name="c14_a")
    _sting(S, r, bot, name="c14_b")
    _readout(S, (0.42, -0.30, zt - 0.36), ["0.50"], lambda _g: 0, h=0.075, name="cd_top")
    vals = [f"{v:.2f}" for v in np.linspace(0.50, 0.25, 11)]
    _readout(S, (0.42, -0.30, zb - 0.36), vals, lambda g: round(10 * drop(g)), h=0.075, name="cd_bot")
    _lights((zt + zb) / 2)


def c14maya(S):
    f_dr = S.f("C14", "drops")
    _maya(S, look=(0.0, 0.0, 1.36), face="focus", lean=lambda g: 0.45 * ramp_ab(g, f_dr + 2, f_dr + 14),
          keys=[(f_dr + 2, {**moves.mood("surprise", 1.0)}, 6), (f_dr + 22, {**moves.mood("joy", 0.95), "brow": 0.6}, 8)])
    if S.ghost:
        return
    _tunnel(S, velvet=False)
    soft_light((1.45, -2.5, 2.1), (2.3, -1.28, 1.45), 20.0, (1.0, 0.88, 0.76), 0.9)
    soft_light((1.3, -0.3, 1.3), (2.3, -1.28, 1.45), 6.0, (0.55, 0.78, 1.0), 0.8)
    _ = mixf
