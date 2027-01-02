"""Các cảnh ở miệng hố của phim `icefall`: rơi xuống, hít mạnh, nước ngang cằm, thở chậm, quay lại, thử leo thẳng."""
import math

import beats
import belly_body as B
import bpy
import dive
import events
import icefall_air as A
import icefall_kit as K
import icefall_man as H
import moves
import places_kit as P
import real
import rig as R
from mathutils import Matrix, Vector

OUT = {"R": (-1, 0), "L": (1, 0)}


def lit(S, hour, face, key=(1.9, -2.4, 1.9), power=42, color=(1.0, 0.93, 0.84), haze=(20, 210), wet=True):
    """Đèn mềm một bên mặt, nước tối dần theo độ sâu, sương xa."""
    P.soft(key, face, power, color, 1.5)
    K.done(S, hour, haze, wet)
    real.mood(bpy.context.scene, Vector(face), world=0.8)


def floes(S, rows, *, rate=1.0, kick=None):
    """Mảnh băng vỡ nổi trong hố: rows = [(x, y, cỡ, xoay, seed)]; kick(khung) = nhân độ chòng chành."""
    for i, (x, y, size, yaw, seed) in enumerate(rows):
        ob = K.slab(f"floe{i}", (size, size * 0.72), seed, 0.085)

        def at(g, x=x, y=y, yaw=yaw, i=i):
            k = (1 + (kick(g) if kick else 0)) * rate
            return Matrix.Translation((x + 0.012 * math.sin(g * 0.05 + i), y, K.WATER + 0.020 + 0.005 * k * math.sin(g * 0.17 + 2 * i))) @ Matrix.Rotation(yaw + 0.05 * math.sin(g * 0.03 + i), 4, "Z") \
                @ Matrix.Rotation(0.07 * k * math.sin(g * 0.15 + 1.3 * i), 4, "X") @ Matrix.Rotation(0.06 * k * math.cos(g * 0.13 + i), 4, "Y")
        S.move(ob, at)


def hat(S, at, yaw=0.6):
    """Mũ len nổi nghiêng trên mặt nước. at(khung) = tâm vành mũ."""
    ob = K.beanie()
    S.move(ob, lambda g: Matrix.Translation(Vector(at(g))) @ Matrix.Rotation(yaw + 0.004 * g, 4, "Z") @ Matrix.Rotation(0.55 + 0.08 * math.sin(g * 0.13), 4, "X") @ Matrix.Translation((0, 0, -0.045)))


# ================================================================ C01: băng vỡ
def broke(S):
    f0, hit, yet = S.f("C01", 0), S.f("C01", "broke"), S.f("C01", 1)
    up = B.path([(f0 - 8, -0.26), (f0, -0.20), (f0 + 13, -0.045), (f0 + 27, -0.115), (f0 + 42, -0.095), (yet, -0.10)])
    slap = {"R": beats.stroke(f0 + 8, up=12, down=None, hard=0.7, wind=0.0), "L": beats.stroke(f0 + 13, up=14, down=None, hard=0.7, wind=0.0)}
    hands = {q: {"at": beats.reach((x * 0.42, -0.30, 0.26), (x * 0.28, -0.77 - 0.02 * x, 0.074), slap[q], arc=(x * 0.5, 0, 1), bulge=0.25)} for q, x in H.SIDES.items()}
    m = H.body(lambda g: Vector((0, -0.19, up(g) + 0.006 * math.sin(g * 0.16))), lambda g: 11 + 6 * beats.ring(g - f0 - 8, 1.2, 12), hands=hands, legs=H.flutter(0.16, 0.20), quake=0.8, gasp=(0.55, 3.4), look=lambda g: (0.35 * math.sin((g - f0) * 0.045), -3, 0.25))
    sp = events.happen(S, "splash", f0 - 2, (0.0, 0.02, K.WATER), 1.0)
    ck = events.happen(S, "crack", hit - 2, (0.34, -0.46, 0.0), 0.7)
    m = events.struck(m, sp, (0, 0.6, 1))
    H.hero(S, m, [(f0, moves.mood("panic"), 2), (S.f("C01", "but"), moves.mood("fear", 0.9), 12), (S.f("C01", "him"), moves.mood("effort", 0.7), 14)])
    S.track("man", lambda g: Vector((0, -0.2, 0.22)))
    if S.ghost:
        return
    wave = A.splash(S, sp, (0.30, 0.24), speed=3.0, n=1400)
    K.lake(S, "dawn", waves=(wave, events.ripples(ck, size=0.008)), calm=0.005)
    floes(S, [(0.47, 0.72, 0.40, 0.4, 2), (-0.44, 0.86, 0.34, 1.9, 5), (-0.52, 0.20, 0.22, 0.9, 7)], kick=lambda g: 3.5 * math.exp(-max(0, g - f0) / 26))
    hx = B.path([(f0 - 6, (0.10, 0.10, 0.62)), (f0 + 6, (0.26, 0.24, 0.60)), (f0 + 20, (0.42, 0.34, K.WATER + 0.03)), (yet, (0.50, 0.30, K.WATER + 0.03))])
    hat(S, hx)
    K.cracks(S, "crack_new", (0.30, -0.44), hit - 2, n=6, far=2.0, grow=10, wide=0.0045, arc=(-2.5, -0.5), seed=6)
    events.puff(S, "chips", ck, (0.80, 0.88, 0.92), n=260, r=(0.0006, 0.0045), wide=0.07, up=1.0, floor=0.0)
    H.wet(S)
    A.breath(S, A.panting(f0 + 16, yet, 16, 20), strength=0.42)
    A.veil(S, "C01", "out", "water")
    lit(S, "dawn", (0, -0.25, 0.28), (-1.9, -2.3, 1.5), 62, (1.0, 0.80, 0.66))


# ================================================================ C04: cú hít không cưỡng được, rồi vào ngực
def gasp(S):
    f0, hit, end = S.f("C04", 0), S.f("C04", "gasp"), S.f("C05", 0)
    z = B.path([(f0 - 6, -0.14), (f0 + 4, -0.15), (hit - 4, -0.105), (hit + 4, -0.055), (hit + 22, -0.075), (end, -0.075)])
    gulp = lambda g: beats.ease((g - hit + 8) / 10) * (1 - 0.55 * beats.ease((g - hit - 10) / 16))  # noqa: E731
    m = H.hang(bob=lambda g: z(g) + 0.10, y=-0.16, z=-0.10, arch=lambda g: 9 * gulp(g), quake=0.7, gasp=(0.62, 2.4), look=lambda g: (0.05, -3, 0.25 + 0.5 * gulp(g)))
    sp = events.happen(S, "splash", f0 + 1, (0.0, 0.06, K.WATER), 0.7)
    m = events.struck(m, sp, (0, 0.3, 1))
    look = {"xray": {"at": ["neck", "chest"], "r": 0.17, "glass": 1.2, "from": "neck", "amount": [(end - S.start + d, k) for d, k in ((-400, 0), (-34, 0), (-12, 1), (20, 1))], "show": ["bone", "lungs"]}}
    H.hero(S, m, [(f0, moves.mood("wince", 0.9), 2), (hit - 6, moves.mood("panic", 1.0, jaw=1.0), 5), (hit + 20, moves.mood("fear", 1.0, jaw=0.45), 10)], look=look)
    nor_raw = lambda g: (S.bone("man", "chest", g).to_3x3() @ Vector((0.05, -1, 0.10))).normalized()  # noqa: E731
    door_raw = lambda g: S.bone("man", "chest", g) @ Vector((0.0, -0.165, 1.335))  # noqa: E731
    still = {}
    pin = lambda k, fn: still.setdefault(k, fn(end))  # noqa: E731
    nor = lambda _g: pin("nor", nor_raw)  # noqa: E731
    door = lambda _g: pin("door", door_raw)  # noqa: E731
    S.track("door", door)
    S.track("face", lambda _g: pin("face", lambda f: S.joint("man", "head", f) + Vector((0.0, -0.02, -0.06))))
    go, start = end - 30, Vector((0.14, -1.02, 0.30))
    last = dive.into(door, nor, start, go, end)
    S.track("dive", lambda g: Vector((0.26, -1.10, 0.34)).lerp(start, beats.ease((g - f0) / max(1, go - f0))) if g < go else last(g))
    if S.ghost:
        return
    S.near = 0.002
    wave = A.splash(S, sp, (0.27, 0.22), speed=2.0, n=900)
    K.lake(S, "day", waves=(wave,))
    dive.torch(S, S.tracks["dive"], door, go + 4, end)
    H.wet(S)
    icy(S)
    A.breath(S, [hit + 12, hit + 24, hit + 34], strength=0.38)
    lit(S, "day", (0, -0.25, 0.30), (1.8, -2.2, 1.5))


def icy(S, who="man"):
    """Giọt nước đọng trên lông mày, má, cằm và chảy chậm."""
    import belly_water as W  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    skin = next(o for o in bpy.data.objects if o.type == "MESH" and f"{who}:skin" in o.name)
    rnd = np.random.default_rng(4)
    a = np.array([v.co for v in skin.data.vertices])
    rest_ = np.zeros(len(a) * 3)
    skin.data.attributes["rest"].data.foreach_get("vector", rest_)
    rest_ = rest_.reshape(-1, 3)
    ok = np.nonzero((rest_[:, 2] > 1.37) & (rest_[:, 1] < -0.085) & (np.abs(rest_[:, 0]) < 0.052))[0]
    brow = ok[(rest_[ok, 2] > 1.533) & (rest_[ok, 2] < 1.550)]
    pick = np.concatenate([rnd.choice(ok, 22), rnd.choice(brow if len(brow) else ok, 38)])
    p0, r = rest_[pick], rnd.uniform(0.0006, 0.0017, 60)

    def fn(g):
        m = S.bone(who, "head", g)
        r3, t = np.array(m.to_3x3()), np.array(m.translation)
        return p0 @ r3.T + t, r
    W.beads(S, "water_beads", fn, R.solid("face_drops", (0.80, 0.90, 0.95), rough=0.10, coat=1.0, alpha=0.75), 2)


# ================================================================ C06: nước liếm cằm rồi môi
def chin(S):
    f0, und, end = S.f("C06", 0), S.f("C06", "under"), S.f("C07", 0)
    z = B.path([(f0 - 8, -0.300), (f0 + 16, -0.320), (und - 4, -0.415), (und + 16, -0.385), (S.f("C06", "lake"), -0.420), (end + 6, -0.41)])
    tip = B.path([(f0 - 8, 0.05), (und - 12, 0.10), (und + 10, 1.0), (end, 1.1)])
    row = lambda g, x: (x * (0.46 + 0.05 * math.sin(g * 0.16)), 0.18 + 0.09 * math.cos(g * 0.16 + x), -0.085 + 0.025 * math.sin(g * 0.32 + x))  # noqa: E731
    hands = {q: {"at": (lambda g, x=x: row(g, x)), "had": (x * 0.9, -0.4, 0.05), "out": 0.9, "down": (x * 0.6, 0.5, -0.5)} for q, x in H.SIDES.items()}
    m = H.body(lambda g: Vector((0.01 * math.sin(g * 0.06), 0.42, z(g))), 6.0, hands=hands, legs=H.flutter(0.17, 0.16), look=lambda g: (0.02, -2.4, 0.06 + 1.6 * tip(g)), quake=0.6, gasp=(0.5, 2.0))
    H.hero(S, m, [(f0, moves.mood("fear", 0.9, jaw=0.25), 2), (und - 8, moves.mood("fear", 1.0, press=0.7, jaw=0.0), 8), (und + 18, moves.mood("panic", 0.9, jaw=0.55), 8)])
    S.track("lips", lambda g: S.bone("man", "head", g) @ Vector((0, -0.12, 1.43)))
    if S.ghost:
        return
    roll = lambda X, Y, g: 0.017 * _np().sin(Y * 7.5 + g * 0.17) + 0.009 * _np().sin(X * 9 - Y * 5 + g * 0.23) + 0.012 * _np().exp(-((Y - 0.9 + (g - und + 20) * 0.02) / 0.10) ** 2)  # noqa: E731
    K.lake(S, "day", waves=(roll,), calm=0.006)
    floes(S, [(0.52, 0.80, 0.34, 0.4, 2), (-0.50, 0.92, 0.30, 1.9, 5)], kick=lambda _g: 1.5)
    hat(S, lambda g: (-0.50, 0.52, K.WATER + 0.03 + 0.010 * math.sin(g * 0.17)))
    H.wet(S)
    icy(S)
    A.breath(S, A.panting(f0 + 4, end, 15, 17), to=(0.03, -0.34, 0.12), strength=0.30)
    A.veil(S, "C06", "out", "water")
    lit(S, "day", (0, 0.30, 0.10), (1.6, -1.9, 1.2))


def _np():
    import numpy  # noqa: PLC0415
    return numpy


# ================================================================ C07 + C08: chỉ thở, rồi mở mắt nhìn quanh, vào cẳng tay
def calm(S):
    f0, f8, end = S.f("C07", 0), S.f("C08", 0), S.f("C09", 0)
    now = S.f("C08", "now")
    gaze = B.path([(f8 - 1, (0.05, -3, 0.10)), (f8 + 16, (0.10, -3, 0.45)), (f8 + 38, (-2.2, -2.0, 0.45)), (now + 4, (-2.6, -1.4, 0.4)), (now + 26, (-0.7, -1.4, 0.10)), (end, (-0.45, -1.1, 0.05))])
    slow = B.path([(f0, 0.50), (S.f("C07", "breathe"), 0.25), (f8, 0.13), (end, 0.13)])
    ph = [0.0]
    for g in range(int(S.film[0]) - 40, int(S.film[-1]) + 60):
        ph.append(ph[-1] + slow(max(f0, g)))
    base = int(S.film[0]) - 40
    lung = lambda g: math.sin(ph[max(0, min(len(ph) - 1, int(g) - base))])  # noqa: E731
    m = H.hang(bob=lambda g: 0.010 * lung(g), arch=lambda g: 3 + 3.2 * lung(g), quake=lambda g: 0.9 - 0.6 * beats.ease((g - f0) / 70), gasp=(0, 0), look=gaze)
    m = beats.alive(m, at=f8)
    look = {"xray": {"at": ["haR", "wrR", "elR"], "r": 0.10, "glass": 1.3, "from": "wrR", "amount": [(end - S.start + d, k) for d, k in ((-400, 0), (-38, 0), (-12, 1), (20, 1))], "show": ["bone", "muscle"]}}
    H.hero(S, m, [(f0, moves.mood("fear", 0.9, jaw=0.5), 2), (f0 + 18, moves.mood("focus", 0.5, shut=1.0, jaw=0.22, funnel=0.3), 12), (f8 - 2, moves.mood("relief", 0.5, shut=0.95, jaw=0.15), 10), (f8 + 12, moves.mood("calm", brow=0.25, wide=0.15, jaw=0.10), 10), (now, moves.mood("focus", 0.8), 10)], look=look)
    arm = lambda g, k: (S.bone("man", "foreR", g) @ moves.J["elR"]).lerp(S.bone("man", "foreR", g) @ moves.J["wrR"], k)  # noqa: E731
    nor = lambda _g: Vector((-0.25, -0.30, 1)).normalized()  # noqa: E731
    still = {}
    door = lambda _g: still.setdefault("door", arm(end, 0.42) + nor(end) * 0.062)  # noqa: E731
    S.track("door", door)
    go, a, b = end - 30, Vector((-0.85, -1.25, 0.52)), Vector((-0.62, -1.02, 0.44))
    last = dive.into(door, nor, b, go, end)
    S.track("dive", lambda g: a.lerp(b, beats.ease((g - now) / max(1, go - now))) if g < go else last(g))
    if S.ghost:
        return
    S.near = 0.002
    K.lake(S, "day")
    dive.torch(S, S.tracks["dive"], door, go + 4, end)
    floes(S, [(0.47, 0.72, 0.38, 0.4, 2), (-0.44, 0.90, 0.32, 1.9, 5)])
    hat(S, lambda g: (0.46, 0.30, K.WATER + 0.03 + 0.004 * math.sin(g * 0.17)))
    H.wet(S)
    icy(S)
    outs = [g for g in range(int(f0), int(end)) if lung(g - 1) >= lung(g - 2) and lung(g) < lung(g - 1)]      # thở ra ngay sau đỉnh hít vào
    A.breath(S, outs, dur=34, strength=0.34, to=(0.10, -0.55, 0.02), size=(0.018, 0.10))
    A.veil(S, "C07", "in", "water")
    lit(S, "day", (0, -0.25, 0.30), (1.8, -2.2, 1.6))


STAGES = {"broke": broke, "gasp": gasp, "chin": chin, "calm": calm}
