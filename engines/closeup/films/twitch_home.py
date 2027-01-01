"""Phim `twitch`: phòng ngủ và cái giếng phòng ngủ không đáy (C01, C02, C09, C10, C14, C15)."""
import math

import blanket
import bpy
import moves
import numpy as np
import places
import places_in as PI
import places_kit as P
import props as Q
import rig as R
import twitch_kit as T
from mathutils import Matrix, Vector
from moves import mood
from props import col, Kit

BX, BY, BZ, BW, BD = T.BED
HIP = (BX + 0.02, 1.05, BZ)
SLEEP = dict(shut=1.2)
PIL = (BX + 0.02, 1.87, BZ)


def _asleep(k=0.5):
    return mood("relief", 0.0, **SLEEP, jaw=0.10 * k)


def _night(S, **kw):
    r = places.bedroom(S, "night", made=False)
    T.pillow("pillow_a", PIL, 0.05, **kw)
    T.pillow("pillow_b", (BX - 0.56, 1.98, BZ), 0.25, dent=0.0, size=(0.60, 0.42, 0.17))
    return r


# ================================================================ C02: chân đá, mắt mở, vẫn trên giường
def kick(S):
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    k0 = f("kicks") - 2
    wake = k0 + 5
    m = moves.Move(T.supine("up"), {}, T.lying(HIP)).plus(T.breath(0.8), T.kick(k0, 0.55))
    look = lambda g: (T.ease(g, wake + 8, wake + 26), (0.55, -1.6, 2.35))  # noqa: E731
    m = m.but("look", look=look)
    S.person("noa", look=T.NOA, keys=[(k0 - 40, _asleep(), 0), (wake, mood("panic", 0.75), 4), (f("still"), mood("surprise", 0.65), 12), (f("bed"), mood("doubt", 0.8), 12)], **m)
    S.track("foot", lambda g: S.joint("noa", "ankleR", g))
    if S.ghost:
        return
    _night(S)
    a, b = T.duvet()
    blanket.cover(S, "noa", S.f("C02", 0) - 3, S.f("C02", 1.0) + 4, a, bed=T.BED, at=(BX, 0.62), size=(2.05, 1.40), under=b)
    P.soft((0.3, -0.6, 2.1), (BX, 1.2, 0.6), 16, (0.62, 0.74, 1.0), 1.4)


# ================================================================ C14: thở chậm lại, tim dịu xuống
def calm(S):
    """Nằm ngửa, một tay đặt trên bụng, thở ra dài, mắt khép dần."""
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    a, slow = f(0.0), f("slow")
    b = lambda g: 0.5 - 0.5 * math.cos(math.tau * (g - a - 12) / 30 / 3.4)  # noqa: E731
    m = moves.Move(T.supine("chest"), {}, T.lying(HIP)).plus({"+ch": lambda g: (1.0, (-4.6 * b(g), 0, 0)), "+sp": lambda g: (1.0, (2.6 * b(g), 0, 0)), "+haL": lambda g: (1.0, (0, -0.076 - 0.016 * b(g), 0))})
    S.person("noa", look=T.NOA, keys=[(a - 30, mood("doubt", 0.45), 0), (f("harmless"), mood("relief", 0.9, jaw=0.12), 14), (slow - 2, mood("joy", 0.30, shut=0.75), 16), (slow + 14, _asleep(0.6), 14)], **m)
    S.track("face", lambda g: S.joint("noa", "head", g))
    S.track("chest", lambda g: S.joint("noa", "chest", g))
    if S.ghost:
        return
    _night(S)
    x, y = T.duvet()
    blanket.cover(S, "noa", a - 3, f(1.0) + 4, x, bed=T.BED, at=(BX, 0.60), size=(2.05, 1.50), under=y)
    P.soft((0.3, -0.6, 2.1), (BX, 1.2, 0.6), 16, (0.62, 0.74, 1.0), 1.4)


def runner(name, left=False):
    """Một chiếc giày chạy thật (đúng đôi nhân vật vẫn mang): thân lưới, đế xốp, dây buộc. Gốc: giữa đế, sát đất; mũi về −y."""
    import garments as G  # noqa: PLC0415
    from hair_shoes import shoe  # noqa: PLC0415
    from tug_parts import LO, SOLE  # noqa: PLC0415
    s, mats = shoe("runners", 0.0040)
    ob = G.emit(f"{name}_skin", s, mats, pose=None, ease=0, keep_volume=False)
    ob.modifiers.remove(ob.modifiers["arm"])
    root = Q.empty(name)
    ob.parent, ob.location = root, Vector((0.090, 0.125, -(LO - SOLE)))
    if left:
        root.scale = (-1, 1, 1)
    return root


# ================================================================ C13: bếp lúc nửa đêm
def kitchen(S):
    """Cà phê bốc khói, điện thoại sáng, đôi giày chạy ướt, đồng hồ quá mười hai giờ; người đứng dụi mắt."""
    import props_home as H  # noqa: PLC0415
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    a, late, lost = f(0.0), f("late"), f("lost")
    m = moves.stand("relaxed", seed=5, at=(0.86, -0.78, 0), yaw=90, sole=0.0, arms=False)
    m = moves.carry(m, "phone", "R")
    m = moves.gesture(m, "brow", lost - 8, 60, "L")
    S.person("noa", look=T.NOA, keys=[(a - 20, mood("worry", 0.7), 0), (f("stress"), mood("strain", 0.45), 8), (late, mood("doubt", 0.7), 10), (lost - 4, mood("tired", 0.9), 10)], **m)
    S.track("face", lambda g: S.joint("noa", "head", g))
    if S.ghost:
        return
    k = places.kitchen(S, "dawn", "spring")
    S.exposure -= 0.85                                                             # nửa đêm: da không được cháy trắng dưới đèn bếp
    top = k.top if hasattr(k, "top") else 0.90
    c = H.cup(S, (0.16, 0.24, 0.27))
    c.root.location = (1.40, -0.98, top)
    c.root.rotation_mode, c.root.rotation_euler = "XYZ", (0, 0, 0.7)
    H.cup(None, (0.55, 0.53, 0.49), hot=False, name="cup_old").root.location = (1.40, -0.60, top)
    ph = H.phone(True)
    S.move(ph.root, m.held)
    kit = Kit()
    for i, (x, y, r, tip) in enumerate(((0.25, -1.52, 0.5, 0), (0.47, -1.38, 0.05, 82))):   # một chiếc đứng, một chiếc đổ nghiêng
        s = runner(f"trainer{i}", bool(i))
        s.rotation_mode, s.rotation_euler, s.location = "XYZ", (0, math.radians(tip), r), (x, y, 0.046 if tip else 0.0)
    wet = Q.mat("wet_floor", lambda n: R.solid(n, (0.03, 0.022, 0.015), rough=0.02, coat=1.0, alpha=0.38))
    rnd = np.random.RandomState(3)
    for x, y, r in ((0.35, -1.46, 0.17), (0.12, -1.66, 0.07), (0.52, -1.22, 0.05), (0.60, -1.64, 0.06), (0.02, -1.36, 0.035)):
        w = rnd.uniform(0, 6)
        kit.grid([[(x + r * q * (1 + 0.16 * math.sin(3 * t + w) + 0.08 * math.sin(5 * t)) * math.cos(t), y + 0.8 * r * q * (1 + 0.16 * math.sin(3 * t + w)) * math.sin(t), 0.0012 + 0.0008 * (1 - q)) for t in np.linspace(0, math.tau, 40, endpoint=False)] for q in (0.02, 0.6, 0.93, 1.0)], wet, wrap=True)
    kit.ob("shoes_wet")
    P.soft((0.2, -2.6, 1.6), (0.5, -1.0, 0.7), 16, (0.55, 0.70, 1.0), 1.2)


# ================================================================ C08: tín hiệu tới chân, chân đá
def kick2(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    k0 = f("kick") - 2
    m = moves.Move(T.supine("up"), {}, T.lying(HIP)).plus(T.breath(0.8), T.kick(k0, 0.50, "L"))
    S.person("noa", look=T.NOA, keys=[(k0 - 40, _asleep(), 0), (k0 + 4, mood("strain", 0.4, shut=1.1), 4)], **m)
    S.track("foot", lambda g: S.joint("noa", "ankleL", g))
    if S.ghost:
        return
    _night(S)
    x, y = T.duvet()
    blanket.cover(S, "noa", f("and") - 3, f(1.0) + 4, x, bed=T.BED, at=(BX, 0.93), size=(2.05, 1.40), under=y)
    P.soft((0.3, -0.6, 2.1), (BX, 0.6, 0.6), 16, (0.62, 0.74, 1.0), 1.4)


STAGES = {"kick": kick, "kick2": kick2, "calm": calm, "kitchen": kitchen}
_ = (math, bpy, np, PI, Q, R, Matrix, Vector, col, Kit)
