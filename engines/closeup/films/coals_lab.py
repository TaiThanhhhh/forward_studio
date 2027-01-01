"""Phòng thí nghiệm của phim `coals`: nhà vật lý dùng kẹp gắp cục than đỏ khỏi khay lò, nghiêng đầu ngắm. C04.

Bàn thép ở gốc, mặt bàn cao 0,90; người đứng sau bàn quay mặt về −y."""
import math

import bpy
import coals_kit as K
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from moves import mood
from places_kit import grain, imported
from props import col, Kit

TOP = 0.90
TRAY = Vector((-0.17, -0.02, TOP))


def tongs(name="tongs"):
    """Kẹp than thép dài 36 cm: hai càng bắt chéo ở chốt, mỏ có răng. Gốc = giữa hai mỏ, cán hướng +y. Trả về (gốc, càng trái, càng phải)."""
    root, st = Q.empty(name), grain("tong_steel", (0.075, 0.072, 0.070), (0.26, 0.255, 0.25), scale=30, bump=0.25, dist=0.0006, rough=0.42)
    legs = []
    for s in (-1, 1):
        k = Kit().tube([(0.0165 * s, 0, 0), (0.021 * s, 0.035, 0), (0.013 * s, 0.085, 0), (0, 0.120, 0.0022 * s), (-0.016 * s, 0.170, 0.002 * s), (-0.027 * s, 0.26, 0), (-0.030 * s, 0.335, 0)], 0.0042, st, n=12, res=6)
        k.box((0.005, 0.024, 0.013), (0.0165 * s, 0.004, 0), st, 0.0012)
        k.tube([(-0.030 * s + 0.017 * math.cos(t), 0.352 + 0.018 * math.sin(t), 0) for t in np.linspace(0, math.tau, 25)], 0.0036, st, n=10)
        legs.append(k.ob(f"{name}_leg{'L' if s < 0 else 'R'}", root))
    Kit().lathe([(0, -0.0075), (0.0062, -0.0075), (0.0062, 0.0075), (0, 0.0075)], col("tong_pin", (0.40, 0.39, 0.37), rough=0.3, metal=1.0), n=24, mx=Matrix.Translation((0, 0.120, 0))).ob(f"{name}_pin", root)
    return root, *legs


def coal(S, name, size, seed, hot, at=None, fine=22):
    v, f = K.lump(seed, fine)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(q * size) for q in v], [], f.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(ember(name, hot, size))
    return Q.put(name, me, None, at or (0, 0, 0))


def ember(name, hot, size):
    """Than đang cháy: khe nứt sáng cam, mặt phủ tro xám, cạnh còn đen."""
    m = bpy.data.materials.new(f"{name}_ember")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    co = R._coords(nt, (1 / size, 1 / size, 1 / size))
    a, b = R._noise(nt, co, 1.6, 5, 0.6), R._noise(nt, co, 14, 5, 0.65)
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature, v.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 2.6
    nt.links.new(co, v.inputs["Vector"])
    crack = P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", v.outputs[0], 7.0, clamp=True), clamp=True)
    t = P._m(nt, "MULTIPLY", P._m(nt, "ADD", P._m(nt, "MULTIPLY", crack, 0.75), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", a, 0.42), 2.6)), hot, clamp=True)
    nt.links.new(P._mix(nt, b, (0.030, 0.028, 0.027), (0.40, 0.385, 0.37)), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    nt.links.new(R._ramp(nt, t, [(0.0, (0, 0, 0)), (0.2, (0.18, 0.006, 0.001)), (0.5, (0.9, 0.085, 0.006)), (0.8, (1.0, 0.24, 0.022)), (1.0, (1.0, 0.44, 0.09))]), p.inputs["Emission Color"])
    nt.links.new(P._m(nt, "MULTIPLY", P._m(nt, "POWER", t, 1.4), P._m(nt, "ADD", 0.35, P._m(nt, "MULTIPLY", b, 1.5))), p.inputs["Emission Strength"])
    R._bump(nt, p, P._m(nt, "SUBTRACT", b, P._m(nt, "MULTIPLY", crack, 0.9)), 0.8, 0.003)
    return m


def lab(S):
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    a, up, nothing = f(0.0), f("studies") - 4, f("nothing")
    stand = Matrix.Translation((0.02, 0.545, 0.0))
    low, eye = TRAY + Vector((0.02, 0.02, 0.075)), Vector((-0.155, -0.015, 1.36))
    lift = lambda g: K.st((g - up) / 30)  # noqa: E731
    tip = lambda g: low.lerp(eye, lift(g)) + Vector((0.004 * math.sin(g * 0.07), 0.003 * math.sin(g * 0.09), 0.07 * math.sin(math.pi * lift(g)) * 0.4 + 0.003 * math.sin(g * 0.06)))  # noqa: E731
    turn = lambda g: 9 * math.sin((g - nothing) * 0.045) * K.st((g - nothing + 12) / 24)  # noqa: E731

    def frame(g):                                                                  # kẹp: mỏ ở cục than, cán chéo về phía tay phải người cầm (−x)
        u = lift(g)
        return Matrix.Translation(tip(g)) @ Matrix.Rotation(math.radians(24 + 14 * u + 0.5 * turn(g)), 4, "Z") @ Matrix.Rotation(math.radians(38 - 58 * u), 4, "X") @ Matrix.Rotation(math.radians(turn(g)), 4, "Y")
    m = moves.stand("relaxed", seed=5, at=(0.02, 0.545, 0), yaw=0, sole=0.028, arms=False)
    m = m.but("R", **moves.hand_on(lambda g: frame(g) @ Vector((0, 0.345, 0)), "R", had=(0.42, -0.86, 0.30), hap=(0.80, 0.30, -0.35), root=lambda _g: stand, curl=0.95, down=(-0.5, 0.2, -0.8), body=m.pose))
    m = m.but("L", **moves.hand_on(lambda _g: Vector((0.27, 0.18, TOP + 0.016)), "L", had=(-0.25, -0.96, -0.05), hap=(0, 0.05, -1), root=lambda _g: stand, curl=0.25, down=(0.6, 0.4, -0.5), body=m.pose))
    m = m.but("look", base={"look": (0, -1, 1.2)}, look=lambda g: (1.0, stand.inverted() @ tip(g)))
    m = m.plus({"+headr": lambda g: (1.0, (0, 9 * K.st((g - nothing + 10) / 22), 0))})
    S.person("phys", look=K.PHYS, keys=[(a - 20, mood("focus", 0.6), 0), (up + 22, mood("curious", 0.8), 10), (nothing, mood("smirk", 0.45), 12)], **m)
    S.track("coal", tip)
    S.track("face", lambda g: S.joint("phys", "head", g))
    if S.ghost:
        return
    places.sport_lab(S, "dim", None, bed=False, plates=False, people=False)
    steel = grain("bench_steel", (0.30, 0.30, 0.30), (0.46, 0.46, 0.455), scale=60, axis=(1, 12, 12), bump=0.06, dist=0.0004, rough=0.32)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    leg = col("bench_leg", (0.10, 0.105, 0.11), rough=0.45)
    k = Kit().box((1.70, 0.66, 0.035), (0, 0.0, TOP - 0.0175), steel, 0.004)
    for x in (-0.80, 0.80):
        for y in (-0.28, 0.28):
            k.box((0.045, 0.045, TOP - 0.035), (x, y, (TOP - 0.035) / 2), leg, 0.003)
    k.box((1.56, 0.03, 0.05), (0, 0.28, 0.24), leg, 0.003).ob("lab_table")
    brick = grain("fire_brick", (0.44, 0.33, 0.22), (0.66, 0.53, 0.38), scale=26, bump=0.8, dist=0.002, rough=0.92)
    k = Kit().box((0.40, 0.27, 0.028), TRAY + Vector((0, 0, 0.014)), brick, 0.003)      # khay gạch chịu lửa
    for sx, sy, dx, dy in ((0.40, 0.032, 0, 0.12), (0.40, 0.032, 0, -0.12), (0.032, 0.21, 0.184, 0), (0.032, 0.21, -0.184, 0)):
        k.box((sx, sy, 0.034), TRAY + Vector((dx, dy, 0.045)), brick, 0.003)
    k.ob("fire_tray")
    rnd = R.rng(4)
    for i in range(16):
        s = rnd.uniform(0.014, 0.021)
        x, y = TRAY.x + rnd.uniform(-0.13, 0.13), TRAY.y + rnd.uniform(-0.075, 0.075)
        if (x - low.x) ** 2 + (y - low.y) ** 2 < 0.0012:
            x += 0.05
        o = coal(S, f"tray_coal{i}", s, 20 + i, rnd.uniform(0.75, 1.15), (x, y, TOP + 0.028 + s * 0.75 + 0.016 * (i % 3 == 0)), 12)
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
    root, le, ri = tongs()
    S.move(root, frame)
    piece = coal(S, "held", 0.0175, 77, 1.2, fine=30)
    S.move(piece, lambda g: frame(g) @ Matrix.Rotation(0.5, 4, "Y") @ Matrix.Rotation(0.4, 4, "Z"))
    glow = R.area((0, 0, 0), (0, 0, 1), 0.35, (1.0, 0.36, 0.09), 0.05)
    glow.visible_camera = False
    S.move(glow, lambda g: Matrix.Translation(tip(g) + Vector((0.01, -0.03, 0.02))) @ Vector((0.25, 0.9, 0.4)).to_track_quat("-Z", "Y").to_matrix().to_4x4())
    pit = R.area(TRAY + Vector((0, 0, 0.07)), TRAY + Vector((0, 0.1, 1)), 1.4, (1.0, 0.36, 0.09), 0.22)
    pit.visible_camera = False
    imported("retro_multimeter", 0.17, (0.42, 0.06, TOP), -0.4)
    imported("office_notepads", 0.26, (0.36, -0.17, TOP), 0.3)
    imported("industrial_microscope", 0.42, (0.67, 0.10, TOP), 2.6)
    P.soft((-1.2, -1.5, 2.1), (0, 0.3, 1.3), 26, (1.0, 0.82, 0.62), 0.8)
    P.soft((1.5, 0.9, 2.1), (0, 0.4, 1.3), 24, (0.60, 0.74, 1.0), 0.8)


STAGES = {"lab": lab}
