"""Dưới mặt băng của phim `icefall`: ủng buông trong nước (C02), đạp chân tới khi nằm ngang (C12), đế ủng nhìn từ dưới lên (C15)."""
import math

import beats
import belly_water as W
import events
import icefall_air as A
import icefall_kit as K
import icefall_man as H
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from icefall_edge import BITE
from mathutils import Vector


def _lid_mat(S, name="under_ice", clear=0.0):
    """Mặt dưới của băng khi trời sáng ở trên: lục nhạt phát sáng, vết rạn, bọt khí bẹp, mảng tuyết phủ thì sẫm."""
    def make(n):
        m, nt, p = R._nodes(n)
        v, k = R._coords(nt), (lambda op, *a, **kw: P._m(nt, op, *a, **kw))
        snow = k("MULTIPLY", k("SUBTRACT", R._noise(nt, v, 0.55, 5, 0.55), 0.46 + 0.5 * clear), 6.0, clamp=True)
        warp = nt.nodes.new("ShaderNodeVectorMath")
        warp.operation = "MULTIPLY_ADD"
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.6
        nt.links.new(v, nz.inputs["Vector"])
        nt.links.new(nz.outputs["Color"], warp.inputs[0])
        warp.inputs[1].default_value = (0.9, 0.9, 0)
        nt.links.new(v, warp.inputs[2])
        line = None
        for sc, wide in ((0.6, 0.0050), (2.0, 0.0055)):
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", sc
            nt.links.new(warp.outputs[0], vo.inputs["Vector"])
            a = k("SUBTRACT", 1.0, k("DIVIDE", vo.outputs["Distance"], wide * sc), clamp=True)
            line = a if line is None else k("MAXIMUM", line, a)
        bub = nt.nodes.new("ShaderNodeTexVoronoi")
        bub.inputs["Scale"].default_value = 9
        nt.links.new(v, bub.inputs["Vector"])
        air = k("MULTIPLY", k("LESS_THAN", bub.outputs["Distance"], 0.20), k("MULTIPLY", k("SUBTRACT", R._noise(nt, v, 1.1, 3, 0.5), 0.52), 9, clamp=True))
        c = P._mix(nt, R._noise(nt, v, 3.0, 5, 0.6), (0.020, 0.120, 0.130), (0.085, 0.290, 0.285))
        c = P._mix(nt, k("MULTIPLY", snow, 0.78), c, (0.008, 0.038, 0.050))
        c = P._mix(nt, k("MAXIMUM", line, k("MULTIPLY", air, 0.7)), c, (0.62, 0.88, 0.86))
        nt.links.new(c, p.inputs["Base Color"])
        nt.links.new(c, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 0.55
        p.inputs["Roughness"].default_value = 0.22
        R._bump(nt, p, R._noise(nt, v, 2.4, 4, 0.5), 0.5, 0.05)
        m.cycles.emission_sampling = "NONE"
        return m
    return Q.mat(name, make)


def ceiling(S, *, bite=0.0, hole=True, clear=0.0, size=26.0):
    """Trần băng nhìn từ dưới, thành hố dày, và mặt nước trong hố (cửa sổ trời)."""
    K._measure(bite)
    mat = _lid_mat(S, clear=clear)
    if not hole:
        P.plane("under_lid_ice", -size, size, -size, size, mat, -K.THICK)
        return
    n = 420
    p, o = K.rim(n)
    ring = lambda d, z: np.concatenate([p + o * d, np.full((n, 1), float(z))], 1)  # noqa: E731
    rows = [ring(d, -K.THICK - 0.012 * (i % 2)) for i, d in enumerate((-0.01, 0.06, 0.2, 0.5, 1.0, 2.0, 4.0, 9.0, size))]
    P.put("under_lid_ice", P.quads("under_lid_ice", np.concatenate(rows), W.grid_faces(len(rows), n, True), mat))
    u = np.arange(n) / n
    wall = [ring(0.0, z) - np.column_stack([o * (0.045 * P.fbm(u * 40, u * 0 + j, 8, 3))[:, None], np.zeros(n)]) for j, z in enumerate(np.linspace(0.0, -K.THICK, 6))]
    cut = Q.mat("under_cut", lambda q: R.solid(q, (0.30, 0.62, 0.62), rough=0.15, glow=0.9))
    P.put("ice_wall", P.quads("ice_wall", np.concatenate(wall), W.grid_faces(len(wall), n, True), cut, smooth=False))
    s = W.surface(S, "hole_water", (0.90, 0.99, 1.0), ripple=0.30, scale=4.0)
    a = np.arange(-1.06, 1.07, 0.05)
    lid = P.field("hole_water", a, np.arange(-0.62, 1.66, 0.05), np.zeros((46, len(a))) + K.WATER, s, keep=lambda x, y: K.beyond(x, y) < 0.05)
    W.calm_water(lid)


def finish(S, who=("man",), **kw):
    """Vệt nắng lay trên quần áo, rồi nước đục dần theo khoảng cách."""
    import bpy  # noqa: PLC0415
    for m in bpy.data.materials:
        if any(m.name.startswith(f"{w}:") or f"/{w}:" in m.name for w in who) and not any(k in m.name for k in ("eye", "sclera", "lash")):
            W.caustic(S, m, 0.45, 5.5)
    W.murk(S, **{"near": (0.022, 0.135, 0.155), "deep": (0.002, 0.020, 0.032), "depth": 3.0, "start": 0.35, "top": 0.94, **kw})


def water(S, hour=(0.55, 0.85, 0.92), power=150, face=(0, 0, -0.6)):
    P.begin(S, far=60.0, exposure=0.25)
    S.sky((0.004, 0.030, 0.042), 1.0)
    P.plane("sky_disc", -7, 7, -7, 7, Q.mat("sky_disc", lambda n: R.solid(n, (0.60, 0.82, 0.92), rough=1.0, glow=2.4)), 2.2)      # trời nhìn qua miệng hố; quanh đó nước tối
    P.soft((0.1, 0.5, 0.9), (0.0, 0.2, -1.5), power, hour, 1.1)
    P.soft((-1.7, -2.3, -0.5), face, 30, (0.42, 0.80, 0.84), 1.6)


def bubbles(S, name, f0, f1, at, n=260, r=(0.002, 0.012), wide=0.14):
    rnd = np.random.default_rng(len(name))

    def seeds(u):
        g = f0 + (f1 - f0) * u
        p = Vector(at(g))
        return (p.x + rnd.normal(0, wide), p.y + rnd.normal(0, wide), p.z + rnd.normal(0, wide * 0.8)), g / 30
    W.fizz(S, f"bubble_{name}", seeds, lambda g: g / 30, W.bubble_mat(f"bubbles_{name}"), n=n, r=r, rise=0.45, spread=0.05, swirl=0.05, life=1.5)


# ================================================================ C02
def boots(S):
    f0, end = S.f("C02", 0), S.f("C03", 0)
    m = H.hang(legs=H.flutter(lambda g: 0.19 - 0.07 * beats.ease((g - f0) / 80), 0.19, bend=0.16), look=(0, -4, 0.3), quake=0.4)
    H.hero(S, m, [(f0 - 4, moves.mood("fear", 0.9), 2)])
    S.track("feet", lambda g: (S.joint("man", "ankleR", g) + S.joint("man", "ankleL", g)) / 2)
    if S.ghost:
        return
    A.veil(S, "C02", "in", "water")
    A.veil(S, "C02", "out", "breath", (0, -1))
    water(S)
    ceiling(S)
    bubbles(S, "boots", f0 - 24, end, lambda g: S.joint("man", "ankleR" if int(g) % 2 else "ankleL", g), 1500, (0.002, 0.016))
    bubbles(S, "coat", f0 - 30, f0 + 20, lambda g: S.joint("man", "belly", g), 900, (0.002, 0.020), 0.18)
    W.rays(S, 7, 0.9, 3.2, y=(-0.2, 1.1), strength=0.045)
    W.beads(S, "haze_drops", _snowfall(9), Q.col("lake_dust", (0.5, 0.75, 0.75), rough=0.8, glow=0.2), 1)
    finish(S)


def _snowfall(seed, n=500):
    """Hạt lơ lửng trong nước hồ, trôi rất chậm."""
    rnd = np.random.default_rng(seed)
    p, r = rnd.uniform((-2.6, -3.2, -3.2), (2.6, 2.6, -0.25), (n, 3)), rnd.uniform(0.0006, 0.0026, n)
    return lambda g: (p + np.stack([0.03 * np.sin(g * 0.02 + p[:, 1] * 3), 0.02 * np.cos(g * 0.017 + p[:, 0] * 4), 0 * r], 1), r)


# ================================================================ C12: đạp chân tới khi nằm ngang
def kick(S):
    f0, legs_, flat_, end = S.f("C12", 0), S.f("C12", "legs"), S.f("C12", "lying"), S.f("C13", 0)
    lift = lambda g: beats.ease((g - f0 - 4) / (flat_ + 8 - f0))  # noqa: E731
    pitch = lambda g: 12 + 68 * lift(g)  # noqa: E731
    at = lambda g: Vector((0, -0.25 - 0.02 * lift(g), -0.13 + 0.035 * lift(g) + 0.008 * math.sin(g * 0.62)))  # noqa: E731
    amp = lambda g: 0.10 + 0.14 * beats.ease((g - f0 - 4) / 14) - 0.05 * beats.ease((g - flat_) / 30)  # noqa: E731
    m = H.body(at, pitch, turned=True, hands=H.rest(0.66, 0.27, -0.16, out=0.8), legs=H.flutter(amp, 0.62, back=lambda g: 0.06 + 0.03 * lift(g), bend=lambda g: 0.13 - 0.05 * lift(g), point=lambda g: 44 + 18 * lift(g)),
               look=lambda g: (0, -3, 0.10 + 0.25 * lift(g)), quake=0.3, arch=lambda g: 12 * lift(g))
    H.hero(S, m, [(f0 - 4, moves.mood("effort", 1.0), 2), (legs_, moves.mood("strain", 0.9), 8)])
    S.track("hips", lambda g: S.joint("man", "belly", g))
    S.track("feet", lambda g: (S.joint("man", "ankleR", g) + S.joint("man", "ankleL", g)) / 2)
    sp = events.happen(S, "splash", flat_ - 4, lambda g: Vector((0, max(-0.45, S.joint("man", "ankleR", g).y), K.WATER)), 0.8)
    if S.ghost:
        return
    A.veil(S, "C12", "out", "water", (0, -1))
    water(S, face=(0, 0.6, -0.6))
    ceiling(S, bite=BITE)
    bubbles(S, "kick", f0 - 6, end, lambda g: S.joint("man", "ankleR" if int(g) % 2 else "ankleL", g), 2200, (0.002, 0.015), 0.11)
    plunge = lambda g: Vector((0, max(-0.42, S.joint("man", "ankleR", sp.f).y), K.WATER - 0.10))  # noqa: E731
    bubbles(S, "foam", sp.f, end, plunge, 1500, (0.002, 0.020), 0.17)               # chân đập mặt nước: bọt trắng cuốn xuống
    sp.done |= {"matter", "surface"}
    W.rays(S, 7, 0.9, 3.2, y=(-0.2, 1.1), strength=0.045)
    W.beads(S, "haze_drops", _snowfall(4), Q.col("lake_dust", (0.5, 0.75, 0.75), rough=0.8, glow=0.2), 1)
    finish(S)


# ================================================================ C15: đứng thì nứt, nằm rộng ra thì thôi
def _clear_ice(S):
    """Tấm băng trong suốt: nhìn xuyên lên thấy người ở trên, còn bọt và rạn bên trong."""
    m, nt, out = W._new("clear_glass_ice")
    tr, gl, em, a, b, fr = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeFresnel"))
    tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, fr.inputs["IOR"].default_value = (0.66, 0.90, 0.90, 1), 0.06, 1.15
    v, k = R._coords(nt), (lambda op, *q, **kw: P._m(nt, op, *q, **kw))
    frost = k("MULTIPLY", k("SUBTRACT", R._noise(nt, v, 3.2, 7, 0.65), 0.50), 1.7, clamp=True)
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 22
    nt.links.new(v, vo.inputs["Vector"])
    air = k("MULTIPLY", k("LESS_THAN", vo.outputs["Distance"], 0.22), k("MULTIPLY", k("SUBTRACT", R._noise(nt, v, 1.7, 3, 0.5), 0.50), 8, clamp=True))
    em.inputs[0].default_value, em.inputs[1].default_value = (0.46, 0.80, 0.80, 1), 0.85
    nt.links.new(k("MAXIMUM", k("MULTIPLY", frost, 0.55), k("MULTIPLY", air, 0.6)), b.inputs[0])
    nt.links.new(fr.outputs[0], a.inputs[0])
    nt.links.new(tr.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    nt.links.new(a.outputs[0], b.inputs[1])
    nt.links.new(em.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    ob = P.plane("clear_glass_ice", -9, 9, -9, 9, m, -0.02)
    ob.visible_shadow = False


def _overhead(S):
    """Trời sáng trên đầu và ánh sáng lọt xuống."""
    P.begin(S, far=200.0, exposure=0.15)
    P.dome(S, sun=(-48, 34), nishita=0.10, air=(0.60, 0.78, 0.86), sunny=(1.2, 1.2, 1.1), clouds=0.3)
    P.soft((1.4, -1.6, 2.6), (0, 0, 0.2), 60, (1.0, 0.95, 0.88), 1.2)
    P.soft((-0.6, 0.6, -1.6), (0, 0, 0.2), 30, (0.50, 0.86, 0.88), 1.5)


def soles(S):
    """Một người đứng dậy: hai đế ủng, vết nứt toả từ chỗ đặt chân."""
    f0, wt = S.f("C15", 0), S.f("C15", "weight")
    m = moves.stand("tired", seed=4, look=(0.3, -3, 0.9), at=(0, 0, 0.0))
    rock = lambda g: beats.ease((g - f0) / 18)  # noqa: E731
    m = m.plus({"+pel": lambda g: (1.0, (0.03 * math.sin((g - f0) * 0.11), 0, 0.0)), "+ch": lambda g: (1.0, (8 * (1 - rock(g)), 0, 3 * math.sin(g * 0.11)))})
    H.hero(S, m, [(f0 - 4, moves.mood("worry"), 2)])
    S.track("soles", lambda g: (S.joint("man", "ballR", g) + S.joint("man", "ballL", g)) / 2 * 1.0)
    if S.ghost:
        return
    A.veil(S, "C15", "in", "ice")
    _overhead(S)
    _clear_ice(S)
    for i, (who, late, seed) in enumerate((("ballR", 4, 5), ("ballL", 10, 11), ("ballR", 26, 17), ("ballL", 34, 23))):
        p = S.joint("man", who, f0)
        K.cracks(S, f"crack{i}", (p.x, p.y), min(f0 + late, wt + 12), n=7, far=0.75 + 0.35 * (i // 2), grow=10, wide=0.0034, seed=seed, z=-0.026, down=True, mat=Q.col("crack_lit", (0.80, 0.95, 0.97), rough=0.5, glow=0.6))
    import bpy  # noqa: PLC0415
    import real  # noqa: PLC0415
    W.murk(S, near=(0.10, 0.40, 0.42), deep=(0.006, 0.05, 0.07), depth=22.0, start=1.0)
    real.mood(bpy.context.scene, Vector((0, 0, 1.5)), world=0.8)


def spread(S):
    """Cả người nằm trải trên băng trong: sức nặng chia ra, vết nứt đứng yên."""
    f0, wt = S.f("C15", 0), S.f("C15", "weight")
    hands = {q: {"at": (x * 0.52, -0.58 + 0.06 * x, 0.050), "had": (x * 0.35, -0.9, 0), "down": (x, 0.2, 0.0), "out": 0.9, "curl": 0.06} for q, x in H.SIDES.items()}
    m = H.body(lambda g: Vector((0, 0, 0.145 + 0.004 * math.sin(g * 0.2))), 88.5, hands=hands, legs=H.still((-0.30, 0.055, 0.14), (0.33, 0.05, 0.16), 74), look=(1.2, -1.1, 0.04), quake=0.25, arch=2, gasp=(0.2, 0.6))
    H.hero(S, m, [(f0 - 4, moves.mood("effort", 0.6), 2), (wt + 20, moves.mood("relief", 0.5), 12)])
    S.track("body", lambda _g: Vector((0, 0.35, 0)))
    if S.ghost:
        return
    A.veil(S, "C15", "out", "ice", (0, -1))
    _overhead(S)
    _clear_ice(S)
    lit_ = Q.col("crack_lit", (0.80, 0.95, 0.97), rough=0.5, glow=0.6)
    for i, (x, y, sd) in enumerate(((-0.12, 0.62, 5), (0.20, 0.70, 11))):
        K.cracks(S, f"old{i}", (x, y), f0 - 200, n=7, far=0.8, grow=10, wide=0.0036, seed=sd, z=-0.026, down=True, mat=lit_)
    W.murk(S, near=(0.10, 0.40, 0.42), deep=(0.006, 0.05, 0.07), depth=26.0, start=2.0)
    import bpy  # noqa: PLC0415
    import real  # noqa: PLC0415
    real.mood(bpy.context.scene, Vector((0.1, -0.35, 0.15)), world=0.8)


STAGES = {"boots": boots, "kick": kick, "soles": soles, "spread": spread}
