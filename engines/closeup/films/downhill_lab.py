"""D-057 — phim downhill, phòng thí nghiệm: băng chạy chúc đầu xuống với mũi tên lực phanh, và chuột trắng chạy xuống dốc trên băng nhỏ."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from downhill_kit import FPS, TAU, Kit, bump, clocked, cloth, ramp, shake, squash, st, warm
from mathutils import Matrix, Vector

TEST = math.tan(math.radians(9))                                                   # dốc thử thật trong nghiên cứu: 9 độ
TILT = math.radians(9)
LIFT = 0.235                                                                       # gầm máy được kê cao phía sau
RUNNER = {"build": "woman", "skin": "#8a5a3c", "hair": "#1a110b", "hairdo": "ponytail", "top": "tee:#2f8a78", "bottom": "leggings:#262b38", "shoes": "runners:#f1ebdc:#e0532b", "socks": "#efece6", "watch": "#1a1b1d"}


def belt_runner(strike, clock, speed=3.0, cadence=166, back=5.0, sink=0.045):
    """Chạy tại chỗ trên băng chúc xuống; strike = (khung chuyển động, chân) chạm băng. m.load(q), m.hit(q, g) như kit.runner."""
    z0 = LIFT + 0.185 / math.cos(TILT)
    build = lambda add: moves.treadmill(speed, slope=-TEST, cadence=cadence, frm=(0, 0, z0), at_f=add, look=(0, -5, 0.9), seed=6, effort=0.1)
    m = build(0.0)
    near = min((f - strike[0] for f, q in m.steps(strike[0] - 40, strike[0] + 40) if q == strike[1]), key=abs)
    m = build(-near)
    g_, T = m.gait, m.gait.T

    def give(f):
        t = f / FPS
        k = math.floor((t - g_.zero()) / T + 1e-9) - 1
        return bump((t - g_.land(k)) / (2.35 * g_.duty * T), 0.42, 2.2)
    m = m.plus({"+pel": lambda f: (1.0, (0, 0.02, -sink * give(f))), "+pelr": lambda f: (1.0, (-back - 2 * give(f), 0, 0)), "+sp": lambda f: (1.0, (3 * give(f), 0, 0))})
    out = moves.Move(m["base"], {k: (lambda g, fn=fn: fn(clock(g))) for k, fn in m["drive"].items()}, m["root"])
    out.__dict__.update(m.__dict__)
    out.clock = clock

    def load(q):
        def f_(g):
            t = clock(g) / FPS
            return bump((t - g_.land(g_.index(q, t))) / (2.3 * g_.duty * T), 0.34, 1.5)
        return f_
    out.load, out.dist2 = load, lambda g: m.belt(clock(g))
    return out


def arrow(name, color, power, r=0.0085):
    """Mũi tên ánh sáng dẹt, dọc +y, dài 1 đơn vị; kéo dài bằng cách dời đầu, không bóp méo đầu mũi. Trả về hàm set(S, ma trận(g), dài(g), mờ(g))."""
    m = R.solid(Q.tagged(name), color, rough=0.4, glow=power)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*color, 1)
    shaft = Kit().lathe([(0, 0.0), (r, 0.0), (r, 1.0), (0, 1.0)], m, axis="Y", n=20).ob(f"{name}_shaft")
    head = Kit().lathe([(0, 0.0), (r * 2.9, 0.0), (r * 2.9, 0.003), (0, 0.062)], m, axis="Y", n=28).ob(f"{name}_head")
    for ob in (shaft, head):
        ob.visible_shadow = False

    def play(S, at, size):
        S.move(shaft, lambda g: at(g) @ Matrix.Diagonal((1, max(1e-4, size(g) - 0.06), 1, 1)) @ Matrix.Scale(1.0 if size(g) > 0.07 else 1e-3, 4), scale=True)
        S.move(head, lambda g: at(g) @ Matrix.Translation((0, max(0.0, size(g) - 0.062), 0)) @ Matrix.Scale(min(1.0, size(g) / 0.08) if size(g) > 0.005 else 1e-3, 4), scale=True)
    return play


def c10(S):
    """Phòng chạy sáng: máy chạy kê dốc 9 độ. Gót chạm băng, lực phanh đẩy ngược lại: tên nhạt = chạy phẳng, tên cam = xuống dốc, dài gấp 1,73 lần."""
    a, br, far, end = S.f("C10", 0.0), S.f("C10", "braking"), S.f("C10", "seventy-three"), S.f("C10", 1.0)
    c1 = clocked([(a - 40, 1.0), (br - 1, 1.0), (br, 0.30), (br + 6, 0.17), (far + 90, 0.17)])
    hit = c1(br + 5)
    T2 = 2 * 60 / 166 * FPS                                                        # một chu kỳ chân phải, tính bằng khung
    c2 = clocked([(far, 0.75), (far + 6, 0.40), (end + 80, 0.40)])
    clock = lambda g: c1(g) if g < far else hit + 3 * T2 - 3.2 + c2(g)
    m = belt_runner((hit, "R"), clock)
    S.person("nia", look=RUNNER, size=1.0, keys=[(0, {**moves.mood("focus", 0.6, jaw=0.15), "look": (0, -5, 1.0)}, 0)], **m)
    kn = dict(moves.bases()["KNEEL"])
    kn |= {"pelr": (16, 0, 0), "sp": (12, 0, 0), "ch": (6, 0, 0), "look": (0.1, -1.1, 0.42), "onR": 1.0, "onL": 1.0, "atR": (-1, 0, 0.90, 0.095, 0.0), "atL": (-1, 0, 0.72, 0.105, 0.03)}
    S.person("doc", look={"build": "man", "skin": "#d8a583", "hair": "#4a3626", "hairdo": "curly", "glasses": True, "suit": "lab", "bottom": "trousers:#2b3038", "shoes": "sneakers:#e7e4dc"}, base=kn, at=(1.22, -0.42, 0), yaw=-90, drive=moves.idle("curious", 5, arms=False, shift=False, look=False),
             keys=[(0, moves.mood("curious", 0.8), 0), (br + 14, {"brow": 0.8, "jaw": 0.2}, 8)])
    foot = lambda g: S.bone("nia", "footR", g) @ Vector((-0.098, 0.03, 0.0))
    probe = min(np.arange(br, far + 8, 0.5), key=lambda g: abs(clock(g) - hit))
    spot = foot(int(round(probe)) + 1)
    top = lambda y: LIFT + 0.185 / math.cos(TILT) + TEST * y
    S.track("foot", lambda _g: Vector((spot.x, spot.y, top(spot.y))))
    if S.ghost:
        return
    places.sport_lab(S, "day", treadmill=None, plates=False)
    tm = Q.treadmill("tilted", (0, 0, LIFT - 0.0))
    tm.root.rotation_mode = "XYZ"
    tm.root.rotation_euler = (TILT, 0, 0)
    tm.run(S, m.dist2)
    k, al, dark = Kit(), Q.col("lift_alu", (0.45, 0.46, 0.47), rough=0.3, metal=1.0), Q.col("lift_dark", (0.03, 0.032, 0.036), rough=0.45, metal=0.3)
    for s in (-1, 1):                                                              # bệ nâng: chân cắt kéo, trụ thuỷ lực, đế cao su
        k.box((0.10, 1.95, 0.05), (s * 0.33, 0.0, 0.028), dark, 0.012)
        k.tube([(s * 0.33, 0.70, 0.05), (s * 0.33, 0.72, 0.34)], 0.026, al, n=16).tube([(s * 0.33, 0.70, 0.05), (s * 0.33, 0.71, 0.20)], 0.036, dark, n=16)
        k.tube([(s * 0.30, -0.62, 0.05), (s * 0.30, -0.62, 0.14)], 0.026, al, n=14)
    k.box((0.70, 0.07, 0.05), (0, 0.70, 0.06), dark, 0.01)
    k.ob("lifter")
    cloth(S, "nia", m, 0.8)
    squash(S, "nia", m, 1.3)
    shake(S, "nia", m, part=("leggings", "skin"), z=(0.80, 0.52), amp=0.0085)
    tilt = Matrix.Rotation(TILT, 4, "X")
    at = lambda dx, dz: (lambda _g: Matrix.Translation((spot.x + dx, spot.y + 0.10, top(spot.y + 0.10) + dz)) @ tilt)
    on = br + 6
    beat = lambda g: 1 + 0.025 * math.sin((g - on) * 0.5)
    level, steep = arrow("lvl", (0.50, 0.76, 1.0), 1.5, 0.0115), arrow("dwn", (1.0, 0.30, 0.04), 2.6, 0.0095)
    level(S, at(-0.095, 0.022), lambda g: 0.30 * ramp(g, on, on + 9))
    steep(S, at(-0.095, 0.022), lambda g: (0.30 * ramp(g, on + 4, on + 13) + 0.219 * ramp(g, S.f("C10", "jumped") + 2, far + 8)) * beat(g))
    warm((-1.5, -2.0, 1.9), (0, 0, 1.2), 26, (1.0, 0.90, 0.78), 1.0)


# ================================================================ C14: chuột trắng khoẻ mạnh chạy xuống dốc
SLOPE, DECK = math.radians(14), 1.02


def white(p):
    x, y, z = p.T
    pink = np.clip(((y - 0.088) / 0.008), 0, 1) + (z < 0.0085) * (np.abs(x) > 0.010) + (y < -0.1165)
    pink = np.clip(pink, 0, 1)[:, None]
    return np.array((0.80, 0.77, 0.72)) * (1 - pink) + np.array((0.74, 0.42, 0.37)) * pink


def rat(S, dist):
    """Chuột bạch 13 cm chạy nước kiệu tại chỗ; dist(g) = mét băng đã cuốn. Chân đang đứng trôi ngược đúng bằng băng."""
    from habit_beast import Beast  # noqa: PLC0415
    from habit_lab import RAT, REST  # noqa: PLC0415
    kind = {k: v for k, v in RAT.items() if k != "glass"} | {"color": white, "under": 0.9}
    stride = 0.088
    put = Matrix.Translation((0, 0, DECK)) @ Matrix.Rotation(SLOPE, 4, "X")

    def paw(g, y, ph):
        s = dist(g) / stride + ph
        u = s - math.floor(s)
        half = 0.55 * stride / 2
        if u < 0.55:
            return y - half + u * stride, 0.0
        w = st((u - 0.55) / 0.45)
        return y - half + 0.55 * stride * (1 - w), 0.013 * math.sin(math.pi * w)

    def pose(g):
        p, t = {k: list(v) for k, v in REST.items()}, g / FPS
        ph = dist(g) / stride * TAU
        for k, x, y, z, a in (("WR", -0.016, -0.046, 0.0065, 0.0), ("WL", 0.016, -0.046, 0.0065, 0.5), ("FR", -0.024, 0.040, 0.004, 0.5), ("FL", 0.024, 0.040, 0.004, 0.0)):
            yy, up = paw(g, y, a)
            p[k] = Vector((x, yy, z + up))
        p["H"][2] += 0.004 + 0.0022 * math.sin(2 * ph + 0.6)
        p["C"][2] += 0.005 - 0.0022 * math.sin(2 * ph)
        p["hr"], p["cr"] = [2.5 * math.sin(2 * ph), 3 * math.sin(ph), 0], [-2.5 * math.sin(2 * ph), -3 * math.sin(ph), 0]
        p["A"] = [0.0, p["A"][1] - 0.004, p["A"][2] + 0.007 + 0.0014 * math.sin(2 * ph + 1)]
        p["hd"] = [0.07 * math.sin(t * 2.6), -1, 0.02 + 0.05 * math.sin(t * 5)]
        p["tail"] = [16 + 3 * math.sin(ph), 5 + 4 * math.sin(ph - 0.8), 4 + 5 * math.sin(ph - 1.6)]
        p["wag"] = [7 * math.sin(ph / 2)]
        return p
    b = Beast(S, "rat", kind, pose, lambda _g: put)
    S.track("rat", lambda g: b.at("head", g) @ Vector((0, -0.080, 0.045)))
    return b


def rat_wear(b):
    """Mắt đỏ sẫm của chuột bạch, tai hồng cụp ra sau vì chạy, mũi, ria bay."""
    b.build()
    bead, pink, ear = Q.col("rat_eye", (0.11, 0.004, 0.006), rough=0.04, coat=1.0), Q.col("rat_nose", (0.74, 0.36, 0.31), rough=0.35, coat=0.4), R.flesh(Q.tagged("rat_ear"), (0.62, 0.30, 0.25), (0.86, 0.55, 0.47), scale=200, bump=0.1, dist=0.0002, sss_scale=0.004, wet=0.1)
    k = Kit()
    for x in (-1, 1):
        k.ball((x * 0.0119, -0.0940, 0.0492), 0.0036, bead, 20).ball((x * 0.0018, -0.1230, 0.0372), 0.0019, pink, 12)
    b.wear(k.ob("rat_eyes"))
    turn = lambda x, y, z: Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")
    for x in (-1, 1):
        g = [[Vector((math.sin(a) * math.cos(t) * 0.0098, 0.0060 * (1 - math.cos(a)), math.sin(a) * math.sin(t) * 0.0112 + 0.0085)) for t in np.linspace(0, TAU, 25)] for a in np.linspace(0, 1.35, 9)]
        at = Matrix.Translation((x * 0.0105, -0.0705, 0.0535)) @ turn(-0.35, x * 0.50, x * 0.95)
        b.wear(Kit().grid(g, ear).tube(g[-1], 0.0005, ear, n=6).ob(f"rat_ear{x}"), local=lambda g, x=x, at=at: at @ Matrix.Rotation(0.10 * math.sin(g * 1.1 + x), 4, "X"))
        k = Kit()
        for i in range(12):
            p = Vector((x * (0.0050 + 0.0006 * (i % 3)), -0.1120 + 0.0022 * (i % 4), 0.0375 - 0.0014 * (i // 4)))
            d = Vector((x * 1.0, 0.10 + 0.10 * i, 0.30 - 0.070 * i)).normalized()
            ln = 0.030 + 0.012 * ((i * 0.618) % 1)
            k.tube([p, p + d * ln * 0.5 + Vector((0, 0.001, 0.0008)), p + d * ln + Vector((0, 0.006, -0.002))], 0.00010, Q.col("rat_whisker", (0.86, 0.84, 0.80), rough=0.35), n=4, res=3, radii=[1, 0.7, 0.3])
        b.wear(k.ob(f"rat_whisk{x}"), local=lambda g, x=x: Matrix.Translation((x * 0.005, -0.112, 0.037)) @ Matrix.Rotation(x * 0.16 * math.sin(g * 1.9), 4, "Z") @ Matrix.Translation((-x * 0.005, 0.112, -0.037)))


def c14r(S):
    """Phòng nuôi sáng sủa: chuột bạch tung tăng chạy xuống băng dốc nhỏ có vách kính, tai cụp ra sau, ria bay."""
    a = S.f("C14", "rats")
    dist = lambda g: (g - a + 60) / FPS * 0.40
    b = rat(S, dist)
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.55)
    places.outside(S, "garden", "morning")
    wall, wht, st_, blk = places.plaster("rat_wall", (0.30, 0.42, 0.42)), Q.col("lab_white", (0.70, 0.70, 0.68), rough=0.35, coat=0.2), Q.col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), Q.col("matt_black", (0.016, 0.016, 0.017), rough=0.45)
    places.shell(S, -2.8, 2.6, -2.6, 2.6, 2.8, wall, places.tiles("lab_floor", (0.40, 0.40, 0.38), (0.30, 0.30, 0.29), (0.6, 0.6), 0.3, 0.0), windows=[("N", -2.0, 0.6, 1.0, 2.4, 3, 0)], sill=wht)
    k = Kit().box((3.0, 0.90, 0.035), (0.0, 0.10, 0.8825), wht, 0.006).box((2.9, 0.80, 0.60), (0.0, 0.10, 0.56), Q.col("lab_cab", (0.42, 0.44, 0.44), rough=0.4), 0.004)
    tilt = Matrix.Translation((0, 0, DECK)) @ Matrix.Rotation(SLOPE, 4, "X")
    clear = Q.clear_glass("rat_glass", (0.94, 0.97, 0.97)) if hasattr(Q, "clear_glass") else Q.glass("rat_glass", (0.94, 0.97, 0.97))
    k.box((0.150, 0.52, 0.020), (0, 0.02, -0.0165), blk, 0.006, mx=tilt)
    k.box((0.007, 0.53, 0.006), (-0.068, 0.02, 0.090), st_, 0.002, mx=tilt)           # chỉ vách sau có nẹp thép, vách trước để trong cho thấy mặt chuột
    for s in (-1, 1):
        k.box((0.016, 0.54, 0.034), (s * 0.077, 0.02, -0.010), st_, 0.004, mx=tilt).box((0.003, 0.52, 0.085), (s * 0.068, 0.02, 0.045), clear, 0.0005, mx=tilt)
        k.lathe([(0, -0.004), (0.010, -0.004), (0.011, 0.0), (0.010, 0.004), (0, 0.004)], st_, (s * 0.088, -0.215, -0.010), "X", 20, mx=tilt)
        k.box((0.018, 0.018, 0.21), (s * 0.077, 0.24, 0.985), st_, 0.002).box((0.018, 0.018, 0.075), (s * 0.077, -0.20, 0.932), st_, 0.002)
    k.lathe([(0, -0.064), (0.012, -0.064), (0.012, 0.064), (0, 0.064)], st_, (0, -0.245, -0.010), "X", 24, mx=tilt)
    k.box((0.16, 0.10, 0.075), (0.18, 0.20, 0.938), wht, 0.010).lathe([(0.017, 0), (0.017, 0.010), (0.014, 0.013), (0, 0.013)], blk, (0.16, 0.145, 0.945), "Y", 28)
    for i in range(5):                                                             # hộp đựng, ống nghiệm, cây nhỏ trên kệ sau
        k.lathe([(0, 0), (0.035, 0), (0.035, 0.12), (0.032, 0.12), (0.032, 0.004), (0, 0.004)], Q.glass("jar", (0.90, 0.95, 0.94)), (-0.55 - 0.11 * i, 0.40, 0.90), n=28).lathe([(0, 0.004), (0.031, 0.004), (0.031, 0.05 + 0.012 * (i % 3)), (0, 0.05 + 0.012 * (i % 3))], Q.col(f"jar{i % 3}", ((0.60, 0.38, 0.12), (0.10, 0.42, 0.40), (0.56, 0.20, 0.12))[i % 3], rough=0.3), (-0.55 - 0.11 * i, 0.40, 0.90), n=28)
    k.ob("rat_bench")

    def belt(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        nt.nodes["Mapping"].name = "belt"
        wave, tex = nt.nodes.new("ShaderNodeTexWave"), R._noise(nt, v, 420, 3, 0.7)
        wave.bands_direction, wave.inputs["Scale"].default_value = "Y", 6.0
        nt.links.new(v, wave.inputs[0])
        nt.links.new(R._ramp(nt, wave.outputs["Fac"], [(0.0, (0.030, 0.034, 0.036)), (0.86, (0.045, 0.050, 0.052)), (0.95, (0.30, 0.32, 0.31))]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.75
        R._bump(nt, p, tex, 0.6, 0.0006)
        return m
    bm = Q.mat("ratbelt", belt)
    strip = Kit().box((0.128, 0.50, 0.004), (0, 0.02, -0.0035), bm, 0.0005).ob("ratbelt")
    strip.matrix_world = tilt
    S.value(bm.node_tree.nodes["belt"].inputs["Location"], "default_value", lambda g: -(dist(g) % 10.0), 1)
    rat_wear(b)
    places.big_plant("ficus", (-1.2, 0.35, 0.90), 0.55, 11, 3, S=S)
    places.sunlight((-60, 32), 3.6, (1.0, 0.90, 0.76), 1.0)
    warm((-0.5, -0.9, 1.6), (0, 0, 1.04), 16, (1.0, 0.92, 0.82), 0.6)
    warm((0.7, 0.5, 1.5), (0, 0, 1.04), 5, (0.62, 0.80, 1.0), 0.4)


STAGES = {"c10": c10, "c14r": c14r}
del bpy
