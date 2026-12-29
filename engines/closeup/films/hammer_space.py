"""D-057 — phim "búa và lông vũ", Mặt Trăng 1971 và ti vi năm ấy, vệ tinh hai kim loại, trạm vũ trụ (C01–C03, C10, C11, C19)."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from hammer_inside import ball_mesh
from hammer_kit import FPS, HAFT, TAU, st, swarm, tool, turn
from mathutils import Matrix, Vector
from moves_core import _pose
from props import Kit, col, grain

GM = 1.62
SUIT = {"suit": "astronaut", "visor": "down"}


def moon_hammer(p0, t):
    """Búa rơi trong chân không: giữ nguyên hướng, không lật."""
    return Matrix.Translation(Vector(p0 or (-0.19, -0.47, 1.46)) - Vector((0, 0, 0.5 * GM * t * t))) @ turn(0.10, 0.12, 0.25) @ HAFT


def moon_feather(p0, t):
    """Lông vũ rơi trong chân không: thẳng băng, không chao."""
    return Matrix.Translation(Vector(p0 or (0.17, -0.50, 1.47)) - Vector((0, 0, 0.5 * GM * t * t))) @ turn(0.32, 0.10, math.pi - 0.45)


def moon(S):
    """Thả búa và lông vũ, 1971: ba lần cùng một cú rơi (cận lông vũ, nhìn từ đất lên, toàn cảnh), rồi chạm bụi cùng lúc. Cuối phim: tay vừa buông, nối thẳng vào khung đầu tiên."""
    like, wide, hit, rest = S.f("C01", "like"), S.f("C02", 0), S.f("C03", "hit") if S.film[0] > S.f("C01", 1) + 1 else 1e6, 0.050
    height = 1.465 - rest
    secs = math.sqrt(2 * height / GM)
    let = hit - secs * FPS                                                         # thả ở "both", chạm ở "hit": đúng 1,32 giây

    again = S.film[0] > hit + 600                                                  # khung cuối phim (e = −1) đi liền trước khung 0
    end = S.f("C22", 1) if again else 0

    def t(g):
        if again:
            return max(0.0, (g - end + 1) / FPS)
        if g < like:
            return (g + 2) / FPS
        if g < wide:
            return secs - (wide - 2 - g) / FPS
        return max(0.0, (g - let) / FPS)
    m = moves.blend(moves.drop(-3, z=1.475, gap=0.205, reach=0.40, g=GM, face=None), moves.drop(let, z=1.475, gap=0.205, reach=0.40, g=GM, face=None), wide - 0.8, wide - 0.2)
    if again:
        m = moves.drop(end - 2, z=1.475, gap=0.205, reach=0.40, g=GM, face=None)
    S.person("hero", look=SUIT, **m)
    held = lambda fn, g: fn(None, min(secs, t(g)))  # noqa: E731
    S.track("feather", lambda g: held(moon_feather, g).translation)
    S.track("hammer", lambda g: held(moon_hammer, g).translation)
    S.track("pair", lambda g: (held(moon_feather, g).translation + held(moon_hammer, g).translation) / 2)
    n = moves.stand("curious", seed=4, at=(2.9, 11.4, 0), yaw=150, look=(-0.6, -2.0, 0.9)).plus({"+haR": lambda g: (1.0, (0, -0.16, 0.22 + 0.10 * math.sin(g / FPS * 2.0))), "+ch": lambda g: (1.0, (12 + 4 * math.sin(g / FPS * 1.4), 0, 0))})
    if S.film[0] >= wide - 2 and S.film[0] < hit - 12:
        S.person("pal", look=SUIT, **n)
    if S.ghost:
        return
    out = places.moon(S)
    for who in S.people:                                                           # lót tối trong mũ: nhìn từ dưới lên cũng không bao giờ thấy mặt
        for ob in [q for q in bpy.data.objects if q.type == "MESH" and q.name.startswith(f"{who}:") and not q.name.split(":")[1].startswith(("astro", "suit", "shoe"))]:
            ob.hide_render = True
        liner = Q.put(f"liner_{who}", ball_mesh(0.157, col("helmet_dark", (0.010, 0.010, 0.013), rough=0.22), 40), None)
        S.move(liner, lambda g, who=who: S.bone(who, "chest", g) @ Matrix.Translation((0, -0.080, 1.548)))
    S.move(tool().root, lambda g: held(moon_hammer, g) if t(g) < secs else Matrix.Translation(moon_hammer(None, secs).translation - Vector((0, 0, 0.012 * st((g - hit) / 3)))) @ moon_hammer(None, 0).to_3x3().to_4x4())
    S.move(Q.feather().root, lambda g: held(moon_feather, g) if t(g) < secs else Matrix.Translation(moon_feather(None, secs).translation - Vector((0, 0, 0.022 * st((g - hit) / 6)))) @ moon_feather(None, 0).to_quaternion().slerp(turn(0.05, 0.02, math.pi - 0.45).to_quaternion(), st((g - hit) / 7)).to_matrix().to_4x4())
    rnd, rows = np.random.RandomState(3), []
    for c, count, k in (((-0.19, -0.47), 420, 1.0), ((0.17, -0.50), 70, 0.35)):    # bụi bay theo cung sạch rồi rơi thẳng xuống, không thành mây
        a, v, up = rnd.uniform(0, TAU, count), rnd.uniform(0.10, 0.62, count) * k, rnd.uniform(0.15, 1.05, count) * k
        r0 = rnd.uniform(0.02, 0.10, count)
        rows.append(np.stack([c[0] + r0 * np.cos(a) * 1.5, c[1] + r0 * np.sin(a), v * np.cos(a), v * np.sin(a), up], 1))
    d = np.concatenate(rows)

    def dust(g):
        s = np.clip((g - hit) / FPS, 0, 2 * d[:, 4] / GM) if g >= wide else np.zeros(len(d))
        z = d[:, 4] * s - 0.5 * GM * s * s
        return np.stack([d[:, 0] + d[:, 2] * s, d[:, 1] + d[:, 3] * s, out.z(0, -0.5) + z - 0.004, np.full(len(d), 1.0 if hit <= g < hit + 600 and g >= wide else 0.0)], 1)
    swarm(S, "grains", dust, len(d), col("grain", (0.30, 0.29, 0.27), rough=1.0), 0.0042)
    places.soft((1.8, -2.6, 0.9), (0, -0.3, 1.2), 26, (0.72, 0.80, 1.0), 1.6)


def den(S):
    """Phòng khách năm 1971, tắt đèn: cậu bé Walt mặc đồ ngủ ngồi sát ti vi, há miệng."""
    base = _pose((0, 0.0, 0.135), (-6, 0, 0), (14, 0, 0), (9, 0, 0), feet={"R": (0.10, -0.30, -70, 0), "L": (-0.10, -0.38, 70, 0)}, splay=(66, 66), look=(0, -1.2, 0.95), sole=0.0)
    m = moves.stand("curious", seed=3, at=(0, 0, 0), yaw=0, size=0.68, pose={**base, "onR": 1.0, "onL": 1.0}, look=base["look"], sole=0.0)
    S.person("boy", look={"build": "kid", "hairdo": "short", "hair": "#4a2f1c", "skin": "#e0b090", "top": "longsleeve:#6f8fb0:#e6e0d2", "bottom": "joggers:#6f8fb0", "shoes": "socks:#d8d4c8"}, keys=[(0, moves.mood("curious", 0.9), 0), (S.f("C03", "same") + 7, moves.mood("surprise", 1.0, jaw=0.75), 8)], **m)
    if S.ghost:
        return
    S.sky((0.008, 0.008, 0.012), 1.0)
    S.exposure, S.far = 1.15, 40.0
    walnut, trim, dark = grain("walnut_71", (0.075, 0.032, 0.014), (0.21, 0.105, 0.050), scale=5, axis=(0.5, 6, 6), bump=0.2, dist=0.001, rough=0.35, coat=0.4), col("tv_brass", (0.55, 0.42, 0.20), rough=0.3, metal=1.0), col("tv_black", (0.012, 0.012, 0.013), rough=0.5)
    k, ty = Kit(), -0.98
    k.box((0.98, 0.44, 0.60), (0.06, ty - 0.22, 0.52), walnut, 0.018).box((0.62, 0.03, 0.50), (-0.09, ty + 0.002, 0.53), trim, 0.03).box((0.59, 0.034, 0.47), (-0.09, ty + 0.004, 0.53), dark, 0.03)
    k.box((0.21, 0.02, 0.50), (0.41, ty + 0.004, 0.53), dark, 0.01)
    for z, r in ((0.68, 0.045), (0.55, 0.045), (0.44, 0.018), (0.38, 0.018)):
        k.lathe([(r, 0), (r, 0.018), (r * 0.82, 0.030), (0, 0.030)], trim, mx=Matrix.Translation((0.41, ty + 0.012, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X"), n=36)
    for i in range(9):
        k.box((0.16, 0.012, 0.006), (0.41, ty + 0.014, 0.295 + 0.010 * i), trim, 0.001)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(0.06 + sx * 0.42, ty - 0.22 + sy * 0.15, 0.23), (0.06 + sx * 0.46, ty - 0.22 + sy * 0.18, 0.0)], 0.014, walnut, n=12, radii=[1.3, 0.7])
        k.tube([(0.06, ty - 0.24, 0.83), (0.06 + sx * 0.34, ty - 0.30, 1.32)], 0.0035, col("rabbit_ear", (0.7, 0.7, 0.7), rough=0.2, metal=1.0), n=8)
    k.lathe([(0.07, 0), (0.06, 0.02), (0.02, 0.03), (0, 0.03)], dark, (0.06, ty - 0.24, 0.82), n=28)
    k.ob("tv_set")
    m2, nt, p = R._nodes("crt")                                                    # hình trong ti vi: đất xám, trời đen, bóng người trắng, hai chấm đang rơi; nhiễu hạt và dòng quét
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = (0.01, 0.01, 0.012, 1), 0.15, 1.0
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.75, 0.86, 1.0, 1), 1.0
    co, noise, val, wave, vc = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexWhiteNoise", "ShaderNodeValue", "ShaderNodeTexWave", "ShaderNodeVertexColor"))
    noise.noise_dimensions, vc.layer_name = "4D", "pic"
    snap = nt.nodes.new("ShaderNodeVectorMath")
    snap.operation, snap.inputs[1].default_value = "SNAP", (0.004, 0.004, 0.004)
    wave.bands_direction, wave.inputs["Scale"].default_value = "Z", 28.0
    mix, mul, sep = (nt.nodes.new("ShaderNodeMath") for _ in range(3))
    mix.operation, mul.operation, sep.operation = "MULTIPLY_ADD", "MULTIPLY", "MULTIPLY_ADD"
    nt.links.new(co.outputs["Object"], snap.inputs[0])
    nt.links.new(snap.outputs[0], noise.inputs["Vector"])
    nt.links.new(val.outputs[0], noise.inputs["W"])
    nt.links.new(co.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(noise.outputs["Value"], mix.inputs[0])
    mix.inputs[1].default_value = 0.22
    nt.links.new(vc.outputs["Color"], mix.inputs[2])
    nt.links.new(wave.outputs["Fac"], sep.inputs[0])
    sep.inputs[1].default_value, sep.inputs[2].default_value = 0.45, 0.60
    nt.links.new(mix.outputs[0], mul.inputs[0])
    nt.links.new(sep.outputs[0], mul.inputs[1])
    gain = nt.nodes.new("ShaderNodeMath")
    gain.operation, gain.inputs[1].default_value = "MULTIPLY", 3.4
    nt.links.new(mul.outputs[0], gain.inputs[0])
    nt.links.new(gain.outputs[0], p.inputs["Emission Strength"])
    S.value(val.outputs[0], "default_value", lambda g: float(int(g)) * 1.37)
    nx, nz = 150, 116
    xs, zs = np.linspace(-0.275, 0.275, nx), np.linspace(-0.215, 0.215, nz)
    X, Z = np.meshgrid(xs, zs)
    pic = np.where(Z < -0.075 + 0.012 * np.sin(X * 22), 0.30 + 0.10 * np.sin(X * 60 + Z * 90) * np.sin(X * 31), 0.012)
    blob = lambda x, z, a, b: ((X - x) / a) ** 2 + ((Z - z) / b) ** 2 < 1  # noqa: E731
    for q in ((-0.045, 0.085, 0.034, 0.038), (-0.045, 0.015, 0.050, 0.055), (-0.080, -0.060, 0.022, 0.060), (-0.012, -0.060, 0.022, 0.060), (0.020, 0.035, 0.050, 0.017), (0.055, 0.045, 0.020, 0.012), (0.085, -0.095, 0.016, 0.006), (0.120, -0.098, 0.013, 0.004)):
        pic = np.where(blob(*q), 0.85, pic)
    pic = np.where(blob(-0.040, 0.088, 0.018, 0.020), 0.12, pic)
    screen = Kit().grid([[(x, 0.030 * (1 - (x / 0.30) ** 2) * (1 - (z / 0.24) ** 2), z) for x in xs] for z in zs], m2).ob("crt")
    lay = screen.data.color_attributes.new("pic", "FLOAT_COLOR", "POINT")
    lay.data.foreach_set("color", np.stack([pic.ravel()] * 3 + [np.ones(nx * nz)], 1).astype(np.float32).ravel())
    screen.location = (-0.09, ty + 0.006, 0.53)
    rug, wallp = places.linen("shag", (0.30, 0.115, 0.035)), grain("wallpaper_71", (0.12, 0.075, 0.030), (0.26, 0.17, 0.075), scale=6, axis=(5, 1, 0.8), rough=0.85)
    room = Kit().box((5, 5, 0.04), (0, 0, -0.045), grain("den_floor", (0.05, 0.026, 0.013), (0.13, 0.07, 0.035), scale=5, axis=(1, 8, 1), rough=0.5)).box((2.4, 1.9, 0.03), (0, 0.05, -0.017), rug, 0.01)
    room.box((5, 0.08, 2.7), (0, -1.75, 1.35), wallp).box((0.08, 5, 2.7), (-2.2, 0, 1.35), wallp).box((0.08, 5, 2.7), (2.2, 0, 1.35), wallp).box((5, 0.08, 2.7), (0, 2.3, 1.35), wallp)
    room.box((1.9, 0.80, 0.42), (0.1, 1.75, 0.23), places.linen("sofa_71", (0.21, 0.13, 0.035)), 0.08).box((1.9, 0.24, 0.80), (0.1, 2.08, 0.48), places.linen("sofa_71", (0.21, 0.13, 0.035)), 0.08)
    room.lathe([(0.10, 0), (0.11, 0.02), (0.02, 0.04), (0.02, 1.25), (0, 1.25)], trim, (-1.55, 1.75, 0), n=28).lathe([(0.21, 1.18), (0.13, 1.48), (0.128, 1.48), (0.205, 1.18)], col("shade_71", (0.85, 0.42, 0.10), glow=0.9), (-1.55, 1.75, 0), n=36)
    room.ob("den")
    glow_ = R.area((-0.09, ty + 0.10, 0.53), (0, 0.2, 0.62), 11, (0.62, 0.78, 1.0), 0.55, size_y=0.42)
    glow_.visible_camera = False
    S.value(glow_.data, "energy", lambda g: 11 * (1 + 0.10 * math.sin(g * 2.1) + 0.07 * math.sin(g * 3.7 + 1)))
    R.area((-1.5, 1.6, 1.4), (0, 0.4, 0.6), 9, (1.0, 0.55, 0.22), 0.35).visible_camera = False


def foil(name, color, rough=0.28):
    """Màng cách nhiệt nhăn, phản chiếu lốm đốm."""
    m, nt, p = R._nodes(name)
    p.inputs["Base Color"].default_value, p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = (*color, 1), 1.0, rough
    R._bump(nt, p, R._noise(nt, R._coords(nt), 16, 5, 0.7), 0.9, 0.012)
    return m


def cylinders(S, drift):
    """Hai ống trụ rỗng lồng nhau, không chạm gì: ngoài titan xám, trong bạch kim sáng, trong buồng mạ vàng khoét cửa."""
    ti = grain("titanium", (0.19, 0.195, 0.205), (0.33, 0.335, 0.35), scale=60, axis=(0.15, 6, 6), bump=0.10, dist=0.0002, rough=0.30, metal=1.0)
    pt, au = R.solid("platinum", (0.84, 0.82, 0.78), rough=0.10, metal=1.0), R.solid("gold_cage", (0.80, 0.47, 0.13), rough=0.22, metal=1.0, noise=0.05, scale=200)
    k = lambda ro, ri, ln, m, e=0.0010: Kit().lathe([(ri + e, -ln / 2), (ro - e, -ln / 2), (ro, -ln / 2 + e), (ro, ln / 2 - e), (ro - e, ln / 2), (ri + e, ln / 2), (ri, ln / 2 - e), (ri, -ln / 2 + e), (ri + e, -ln / 2)], m, axis="X", n=120)  # noqa: E731
    outer, inner = k(0.0320, 0.0235, 0.066, ti).ob("titanium"), k(0.0185, 0.0125, 0.050, pt).ob("platinum")
    S.move(outer, lambda g: drift(g))
    S.move(inner, lambda g: drift(g))
    cage = Kit()
    for x in (-0.050, -0.0375, 0.0375, 0.050):                                     # vòng điện cực mạ vàng, hở ra để nhìn thấy khe
        cage.lathe([(0.0385, -0.0035), (0.0470, -0.0035), (0.0470, 0.0035), (0.0385, 0.0035), (0.0385, -0.0035)], au, axis="X", n=96, at=(x, 0, 0))
    for i in range(8):
        a = TAU * i / 8 + 0.2
        cage.tube([(-0.056, 0.0445 * math.cos(a), 0.0445 * math.sin(a)), (0.056, 0.0445 * math.cos(a), 0.0445 * math.sin(a))], 0.0018, au, n=10)
        for x in (-0.0565, 0.0565):
            cage.lathe([(0.0032, -0.001), (0.0032, 0.001), (0, 0.001)], au, at=(x, 0.0445 * math.cos(a), 0.0445 * math.sin(a)), axis="X", n=6)
    cage.ob("gold_cage")
    return outer, inner


def sat_body(glass=0.0):
    """Vệ tinh cỡ cái máy giặt: hộp bọc màng vàng, hai cánh pin xanh, ống phụt khí lạnh, ăng ten."""
    au, blk, wht, cell, st_ = foil("mli_gold", (0.78, 0.42, 0.10)), foil("mli_black", (0.03, 0.03, 0.034), 0.45), col("sat_white", (0.62, 0.62, 0.60), rough=0.45), places.tiles("solar_cell", (0.010, 0.022, 0.085), (0.30, 0.31, 0.33), (0.16, 0.08), 0.12, 0.0), col("sat_steel", (0.55, 0.55, 0.56), rough=0.25, metal=1.0)
    k = Kit().box((1.0, 1.0, 1.25), (0, 0, 0), au, 0.03)
    k.box((1.02, 0.42, 0.50), (0, 0.10, 0.12), blk, 0.02).box((0.50, 1.02, 0.42), (-0.10, 0, -0.30), wht, 0.015).box((0.72, 0.72, 0.05), (0, 0, 0.65), wht, 0.01)
    for i in range(6):
        k.box((0.60, 0.010, 0.035), (0.10, -0.512, 0.28 + 0.055 * i), st_, 0.003)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box((0.13, 0.13, 0.13), (sx * 0.44, -0.44, sz * 0.52), wht, 0.012)
            for d in (0, 1):
                k.lathe([(0.012, 0), (0.030, 0.055), (0.026, 0.055), (0.010, 0.004)], st_, mx=Matrix.Translation((sx * (0.44 + 0.065 * (1 - d)), -0.44 - 0.065 * d, sz * 0.52)) @ (Matrix.Rotation(sx * math.pi / 2, 4, "Y") if not d else Matrix.Rotation(math.pi / 2, 4, "X")), n=20)
        k.tube([(sx * 0.5, 0, 0.10), (sx * 0.78, 0, 0.10)], 0.022, st_, n=12)
        for p in range(2):
            x = sx * (1.16 + 0.80 * p)
            k.box((0.76, 0.028, 1.02), (x, 0, 0.10), cell, 0.004).box((0.78, 0.018, 0.03), (x, 0, 0.62), st_, 0.003).box((0.78, 0.018, 0.03), (x, 0, -0.42), st_, 0.003)
    k.tube([(0.30, 0.25, 0.66), (0.30, 0.25, 1.10)], 0.010, st_, n=8).lathe([(0.0, 0.0), (0.09, 0.02), (0.15, 0.07), (0.145, 0.072), (0.08, 0.026)], wht, (-0.22, 0.15, 0.70), n=36)
    return k


def sat(S):
    """Vệ tinh nhỏ lướt trên phía đêm của Trái Đất, đèn thành phố bên dưới."""
    if S.ghost:
        return
    places.orbit(S, sun=(-78, 9), night=1.6)
    zero = S.f("C10", 0)
    body = sat_body().ob("satellite")
    S.move(body, lambda g: Matrix.Translation((0.0, 0, 0.0)) @ turn(0.10, 0.05 + 0.0012 * (g - zero), 0.55 + 0.0020 * (g - zero)))
    R.area((-3.5, -4.0, 1.5), (0, 0, 0), 190, (1.0, 0.90, 0.76), 1.6).visible_camera = False


def cage(S):
    """Trong lòng vệ tinh, vách đã thành kính: hai kim loại lơ lửng, Trái Đất đêm rồi ngày rồi đêm trôi bên dưới."""
    if S.ghost:
        return
    places.orbit(S, sun=(-70, 20), night=1.2, spin=0.05)
    a, b, S.near, S.hand = S.f("C10", "for"), S.f("C11", 1), 0.002, 0.12
    drift = lambda g: Matrix.Translation((0.0006 * math.sin(g / FPS * 0.8), 0.0004 * math.sin(g / FPS * 0.6 + 1), 0.0005 * math.sin(g / FPS * 0.7 + 2)))  # noqa: E731
    cylinders(S, drift)
    sun = bpy.data.objects["sun"]
    S.move(sun, lambda g: Matrix.Rotation(TAU * 1.25 * (g - a) / (b - a) if g > a else 0.0, 4, "X") @ (Vector((-0.75, -0.45, 0.48)).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()))
    k, wall = Kit(), foil("inner_gold", (0.62, 0.34, 0.09), 0.36)
    k.grid([[(0.24 * math.cos(t), 0.24 * math.sin(t) + 0.02, z) for t in [math.pi * (0.04 + 0.44 * i / 24) for i in range(25)]] for z in (-0.16, 0.16)], wall)
    for x, z, r in ((0.17, 0.10, 0.012), (0.13, -0.11, 0.016), (0.20, 0.0, 0.010)):
        k.tube([(x, 0.18, z - 0.1), (x + 0.01, 0.17, z), (x - 0.01, 0.18, z + 0.1)], r * 0.4, col("cage_cable", (0.35, 0.07, 0.02), rough=0.5), res=4)
    k.lathe([(0.205, -0.003), (0.235, -0.003), (0.235, 0.003), (0.205, 0.003), (0.205, -0.003)], R.solid("ring_alu", (0.6, 0.6, 0.6), rough=0.3, metal=1.0), at=(0, 0, -0.13), n=120)
    k.ob("housing")
    for at, c, p, z in (((-0.35, -0.42, 0.40), (1.0, 0.86, 0.66), 3.2, 0.25), ((0.35, -0.30, 0.25), (0.55, 0.75, 1.0), 1.6, 0.20), ((-0.30, 0.10, 0.0), (1.0, 0.95, 0.88), 0.22, 0.08)):
        R.area(at, (0, 0, 0), p, c, z).visible_camera = False
    blade = R.area((0.12, 0.0, 0.0), (0, 0, 0), 0.55, (0.80, 0.92, 1.0), 0.056, "DISK")   # ánh sáng phía sau, lọt qua khe thành một vòng mảnh
    blade.data.cycles.cast_shadow = True


def control(S):
    """Phòng điều khiển, khuya: ba người mệt nhoài nhìn một đường phẳng lì trên màn hình; rồi một người tung bút, ôm bạn."""
    f0 = S.f("C11", "trillionth") + 13
    a = moves.stand("tired", seed=3, at=(-0.24, 0, 0), yaw=180, size=0.95, look=(0, -1.6, 1.5))
    b = moves.stand("tired", seed=5, at=(0.36, 0.06, 0), yaw=172, look=(0, -1.6, 1.5))
    a = moves.gesture(a, "hug", f0 + 16, 60, up=10)
    up = lambda g: moves.st5((g - f0 + 6) / 9) * (1 - moves.st5((g - f0 - 9) / 8))  # noqa: E731
    twist = lambda g: moves.st5((g - f0 - 8) / 14)  # noqa: E731
    a = a.plus({"+ch": lambda g: (1.0, (0, -34 * twist(g), 0)), "+pelr": lambda g: (1.0, (0, -16 * twist(g), 0)), "+haR": lambda g: (1.0, (0.02 * up(g), -0.16 * up(g), 0.72 * up(g)))})
    b = b.plus({"+ch": lambda g: (1.0, (0, 26 * twist(g - 3), 0))})
    S.person("ana", look={"build": "woman", "hairdo": "bun", "hair": "#2a1a12", "skin": "#b98260", "top": "sweater:#8a4b33", "bottom": "slim:#2e3138"}, keys=[(f0 - 3, moves.mood("surprise", 0.9), 6), (f0 + 6, {**moves.mood("joy", 1.0), "look": (-1.4, -0.7, 1.5)}, 9)], **a)
    S.person("bo", look={"build": "man", "hairdo": "short", "hair": "#3b2a1c", "top": "shirt_rolled:#9fb2bf", "bottom": "trousers:#33353a"}, keys=[(f0 + 2, {**moves.mood("joy", 0.9), "look": (1.3, -0.8, 1.45)}, 10)], **b)
    S.person("cy", look={"build": "man", "hairdo": "curly", "hair": "#1a120e", "skin": "#8a5a3c", "top": "polo:#33424f", "bottom": "trousers:#2b2b2e"}, extra=True, **moves.stand("tired", seed=9, at=(-0.95, 0.25, 0), yaw=196))
    S.track("hand", lambda g: S.joint("ana", "handR", g))
    if S.ghost:
        return
    S.sky((0.006, 0.008, 0.012), 1.0)
    S.exposure, S.far = 0.3, 60.0
    dark, wal, desk, line, grid = col("ctl_dark", (0.018, 0.020, 0.024), rough=0.4), col("ctl_wall", (0.10, 0.115, 0.13), rough=0.85), col("ctl_desk", (0.24, 0.225, 0.20), rough=0.5), col("flat_line", (0.45, 1.0, 0.70), glow=7.0), col("ctl_grid", (0.03, 0.12, 0.13), glow=0.5)
    k = Kit().box((7, 0.1, 3.4), (0, 2.05, 1.7), wal).box((7, 6, 0.05), (0, -0.5, -0.025), col("ctl_floor", (0.07, 0.075, 0.08), rough=0.7)).box((3.05, 0.06, 1.42), (0, 1.94, 1.92), dark, 0.015).box((2.95, 0.012, 1.32), (0, 1.902, 1.92), col("big_screen", (0.006, 0.030, 0.042), glow=0.6))
    for i in range(12):
        k.box((0.003, 0.003, 1.28), (-1.36 + 0.247 * i, 1.892, 1.92), grid)
    for i in range(6):
        k.box((2.9, 0.003, 0.003), (0, 1.892, 1.42 + 0.20 * i), grid)
    k.tube([(-1.44 + 0.02 * i, 1.886, 2.02 + 0.0016 * math.sin(i * 2.3) + 0.0012 * math.sin(i * 5.1)) for i in range(145)], 0.0085, line, n=6)   # đường phẳng lì
    k.box((3.4, 0.75, 0.04), (0, 1.30, 0.76), desk, 0.01)
    for s in (-1, 1):
        k.box((0.05, 0.6, 0.74), (s * 1.6, 1.3, 0.37), dark, 0.01)
    for x, c in ((-1.05, (0.10, 0.40, 0.75)), (-0.2, (0.10, 0.55, 0.40)), (0.75, (0.65, 0.40, 0.12))):
        k.box((0.60, 0.03, 0.36), (x, 1.45, 1.06), dark, 0.01).box((0.57, 0.006, 0.33), (x, 1.432, 1.06), col(f"mon{x}", c, glow=0.7)).box((0.06, 0.06, 0.14), (x, 1.47, 0.84), dark, 0.01).box((0.42, 0.14, 0.015), (x, 1.12, 0.79), dark, 0.004)
        for q in range(5):
            k.box((0.46 - 0.07 * (q % 3), 0.003, 0.009), (x - 0.02 * (q % 3), 1.427, 1.17 - 0.052 * q), col("ctl_text", (0.75, 0.95, 1.0), glow=1.8))
    for x, y in ((0.28, 1.12), (-0.62, 1.18), (1.22, 1.15)):                       # cốc cà phê giấy, sổ
        k.lathe([(0.027, 0), (0.038, 0.10), (0.036, 0.10), (0.026, 0.004), (0, 0.004)], col("cup_paper", (0.60, 0.56, 0.48), rough=0.8), (x, y, 0.782), n=28)
    k.ob("control")
    pen = Kit().tube([(0, 0, -0.07), (0, 0, 0.07)], 0.0045, col("pen_red", (0.75, 0.05, 0.03), rough=0.3), n=10).ob("pen")
    free = moves.ballistic(S.joint("ana", "handR", f0 + 2), (0.12, 0.25, 3.1), f0=f0 + 2, floor=0.8)
    S.move(pen, lambda g: Matrix.Translation(S.joint("ana", "handR", g) if g < f0 + 2 else free(g)) @ turn(0.5 + max(0, g - f0 - 2) * 0.42, 0.3, 0))
    R.area((0, 1.6, 1.95), (0, -0.4, 1.4), 60, (0.45, 0.85, 1.0), 2.4, size_y=1.1).visible_camera = False
    R.area((-1.8, -1.8, 2.7), (0, 0, 1.4), 60, (1.0, 0.78, 0.52), 0.9).visible_camera = False
    R.area((2.2, -0.6, 2.4), (0.2, 0, 1.4), 34, (1.0, 0.72, 0.45), 0.7).visible_camera = False


CREW = {"build": "woman", "hairdo": "long", "hair": "#5a3520", "skin": "#c98f68", "top": "polo:#27405a", "bottom": "trousers:#8a7f68", "shoes": "socks:#d9d6cf"}


def afloat(seed=1):
    """Người trôi không trọng lượng: gối hơi gập, tay nổi trước ngực."""
    return {**moves.bases(0.0)["ELEVATOR_FLOAT"], "pelr": (6, 0, 0)}


def cabin(S):
    """Trong trạm: phi hành gia áo polo, đi tất, trôi quay lưng về máy, tóc xoè; bút và cờ lê lững lờ; bạn cùng tổ gõ máy phía sau."""
    zero = S.f("C19", 0)
    sway = lambda g: (g - zero) / FPS  # noqa: E731
    put = lambda g: Matrix.Translation((0.05 + 0.030 * sway(g), 0.25, -1.02 + 0.05 * sway(g))) @ turn(0.0, 0.16 + 0.05 * sway(g), math.radians(196) + 0.10 * sway(g))  # noqa: E731
    m = moves.stand("relaxed", seed=2, pose=afloat())
    m["root"] = put
    m = m.plus({"+haR": lambda g: (1.0, (-0.05 * math.sin(sway(g) * 1.3), -0.08, 0.16 + 0.04 * math.sin(sway(g) * 1.1))), "+haL": lambda g: (1.0, (0.05, -0.05, 0.10 + 0.05 * math.sin(sway(g) * 0.9 + 1)))})
    S.person("cass", look=CREW, keys=[(zero, {"look": (0.6, -1.6, 1.3)}, 0)], **m)
    n = moves.stand("relaxed", seed=7, pose=afloat())
    n["root"] = lambda g: Matrix.Translation((-0.32, 3.15, -1.0)) @ turn(0.0, -0.22, math.radians(262))
    n = n.plus({"+haR": lambda g: (1.0, (0.10, -0.12, 0.10 + 0.012 * math.sin(g * 1.3))), "+haL": lambda g: (1.0, (-0.10, -0.12, 0.10 + 0.012 * math.sin(g * 1.7 + 1)))})
    S.person("dov", look={"build": "man", "hairdo": "buzz", "hair": "#2a2018", "skin": "#8a5a3c", "top": "tee:#7a2f26", "bottom": "shorts:#3a3d42", "shoes": "socks"}, extra=True, **n)
    S.track("pen", lambda g: Vector((0.42 - 0.02 * sway(g), -0.42, 0.32 + 0.03 * sway(g))))
    if S.ghost:
        return
    places.station(S)
    float_things(S, lambda g: S.tracks["pen"](g), lambda g: Vector((-0.40 + 0.03 * sway(g), -0.30, -0.12 - 0.02 * sway(g))), 1.0)
    places.soft((-0.8, -1.5, 0.7), (0.05, 0.3, 0.3), 16, (1.0, 0.93, 0.84), 0.7)


def float_things(S, pen_at, wrench_at, size):
    """Bút và cờ lê quay chậm giữa khoang."""
    pen = Kit().tube([(0, 0, -0.066), (0, 0, 0.060)], 0.0048, col("space_pen", (0.62, 0.63, 0.66), rough=0.16, metal=1.0), n=16).lathe([(0.0052, -0.02), (0.0058, -0.012), (0.0052, -0.004)], col("pen_ring", (0.70, 0.42, 0.10), rough=0.2, metal=1.0), n=16).tube([(0.0058, 0, 0.055), (0.0088, 0, 0.052), (0.0085, 0, 0.018)], 0.0011, col("space_pen", (0.62, 0.63, 0.66), rough=0.16, metal=1.0), n=6).ob("space_pen")
    steel, k = col("wrench_steel", (0.56, 0.57, 0.58), rough=0.22, metal=1.0, noise=0.08, scale=200), Kit()
    k.box((0.017, 0.0055, 0.13), (0, 0, 0), steel, 0.0024)
    k.lathe([(0.011, -0.004), (0.0185, -0.004), (0.0195, 0.0), (0.0185, 0.004), (0.011, 0.004), (0.011, -0.004)], steel, mx=Matrix.Translation((0, 0, 0.080)) @ Matrix.Rotation(math.pi / 2, 4, "X"), n=36)
    for s in (-1, 1):
        k.tube([(s * 0.004, 0, -0.064), (s * 0.015, 0, -0.073), (s * 0.016, 0, -0.088), (s * 0.010, 0, -0.098)], 0.0048, steel, n=10, res=4)
    wrench = k.ob("wrench")
    S.move(pen, lambda g: Matrix.Translation(pen_at(g)) @ turn(0.7 + g * 0.017, 0.5 + g * 0.022, 0.2) @ Matrix.Scale(size, 4), scale=True)
    S.move(wrench, lambda g: Matrix.Translation(wrench_at(g)) @ turn(0.3 + g * 0.012, -0.6 + g * 0.019, 0.4) @ Matrix.Scale(size, 4), scale=True)


def path(S):
    """Không theo tỉ lệ: con tàu vỏ kính, người, bút và cờ lê cùng chạy trên một đường cong quanh Trái Đất, mỗi thứ một mũi tên kéo bằng nhau."""
    zero, bent = S.f("C19", "they"), S.f("C19", "are")
    r, orb = 10.0, 13.4
    ang = lambda g: -0.62 + 0.0052 * (g - zero)  # noqa: E731
    centre = Vector((0, 0, 0))

    def ship(g):
        a = ang(g)
        up = Vector((math.sin(a), 0, math.cos(a)))
        go = Vector((math.cos(a), 0, -math.sin(a)))
        return Matrix.Translation(centre + up * orb) @ Matrix((go, Vector((0, 1, 0)), up)).transposed().to_4x4()
    put = lambda g: ship(g) @ Matrix.Translation((0.12, 0.0, -0.62)) @ turn(0.10, 0.25 + 0.002 * (g - zero), 0.35 + 0.004 * (g - zero)) @ Matrix.Scale(0.62, 4)  # noqa: E731
    m = moves.stand("relaxed", seed=2, pose=afloat())
    m["root"] = put
    m = m.plus({"+haR": lambda g: (1.0, (-0.06, -0.05, 0.22)), "+haL": lambda g: (1.0, (0.08, -0.03, 0.18))})
    S.person("cass", look=CREW, **m)
    S.track("ship", lambda g: ship(g).translation)
    if S.ghost:
        return
    S.near, S.far, S.exposure = 0.02, 3000.0, 0.25
    places.dome(S, sun=(0, 5), stops=[(0.0, (0, 0, 0)), (1.0, (0, 0, 0))], air=(0, 0, 0), sunny=(0, 0, 0), stars=1.4)
    S.sun_dir = (-70, 24)
    earth = places._globe(S, r, (0, 0, 0), 0.02, 1.0, fine=9.0)
    for slot in [q for ob in (earth, *earth.children) for q in ob.material_slots]:
        for q in [n for n in slot.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]:
            q.inputs["Specular IOR Level"].default_value = q.inputs["Coat Weight"].default_value = 0.0          # nhìn từ xa: biển không có đốm nắng trắng
    places.sunlight((-70, 24), 6.5, (1.0, 0.96, 0.90), 0.5)
    hull, rib, cell = R.ghost("glass_hull", (0.55, 0.80, 1.0), 0.75, 2.4), col("hull_rib", (0.62, 0.65, 0.68), rough=0.3, metal=0.8), places.tiles("solar_cell", (0.05, 0.035, 0.012), (0.42, 0.30, 0.12), (0.16, 0.08), 0.16, 0.0)
    k = Kit().lathe([(0.30, -1.35), (0.74, -1.15), (0.78, -1.0), (0.78, 1.0), (0.74, 1.15), (0.30, 1.35)], hull, axis="X", n=64)
    for x in (-1.0, -0.33, 0.33, 1.0):
        k.tube([(x, 0.785 * math.cos(t), 0.785 * math.sin(t)) for t in [TAU * i / 48 for i in range(49)]], 0.016, rib, n=8)
    for i in range(6):
        t = TAU * i / 6
        k.tube([(-1.0, 0.785 * math.cos(t), 0.785 * math.sin(t)), (1.0, 0.785 * math.cos(t), 0.785 * math.sin(t))], 0.008, rib, n=6)
    for s in (-1, 1):
        k.lathe([(0.30, 0), (0.30, 0.12), (0.22, 0.14), (0, 0.14)], rib, mx=Matrix.Translation((s * 1.33, 0, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y"), n=36)
        k.tube([(0, s * 0.78, 0), (0, s * 1.15, 0)], 0.035, rib, n=10)
        for p in range(3):
            k.box((0.80, 0.62, 0.02), (0, s * (1.50 + 0.66 * p), 0), cell, 0.003)
    S.move(k.ob("ship"), ship)
    float_things(S, lambda g: ship(g) @ Vector((-0.55, -0.15, 0.20)), lambda g: ship(g) @ Vector((0.72, -0.10, 0.12)), 2.1)
    trail = col("orbit_line", (0.35, 0.78, 1.0), glow=2.6)
    ring = Kit().tube([(orb * math.sin(a), 0, orb * math.cos(a)) for a in [-1.15 + 2.9 * i / 160 for i in range(161)]], 0.022, trail, n=6).ob("orbit_line")
    ring.visible_shadow = False
    on = lambda g: st((g - bent - 2) / 10)  # noqa: E731
    mat_ = col("pull_arrow", (1.0, 0.50, 0.12), glow=5.0)
    line = Kit().tube([(0, 0, 0), (0, 0, -0.62)], 0.017, mat_, n=10).lathe([(0, -0.78), (0.060, -0.62), (0, -0.62)], mat_, n=20).mesh("pull_arrow")
    for i, p in enumerate(((0.10, 0, -0.42), (-0.55, -0.15, 0.10), (0.72, -0.10, 0.0), (-1.15, 0, -0.75), (1.15, 0, -0.75))):
        ob = Q.put(f"arrow{i}", line)
        ob.visible_shadow = False
        S.move(ob, lambda g, p=p: ship(g) @ Matrix.Translation(p) @ Matrix.Scale(max(0.001, on(g)), 4), scale=True)
