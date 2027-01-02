"""Trong phòng của phim `whip`: phòng tối năm 1927 (C11), nhà khoa học đo tấm ảnh (C12), hai nhà toán học trước bảng phấn (C13)."""
import math

import beats
import belly_water as BW
import bpy
import hammer_kit as H
import joins
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import real
import rig as R
import whip_kit as W
import whip_mirror as M
from body_kit import value
from mathutils import Matrix, Vector
from props import Kit, col, grain

MAX = {"build": "man", "skin": "#d2a07c", "hair": "#4a3626", "hairdo": "short", "top": "shirt_rolled:#cfc8b6", "tie": "#3a2320", "bottom": "trousers:#35302b", "shoes": "boots:#1f1712", "glasses": "#1c1410", "face": 7}
ANA = {"build": "woman", "skin": "#c68f6a", "hair": "#2a1a12", "hairdo": "bun", "top": "shirt_rolled:#d9d4c6", "bottom": "trousers:#3a4150", "shoes": "boots:#2a1c14", "glasses": "#2a1a10", "face": 12}
PIC = (0.300, 0.225)                                                               # tấm ảnh: ngang, cao (m)


# ================================================================ tấm ảnh 1927
def picture(S):
    """Ảnh bóng roi: lấy đúng khung sóng đã tính ở C10, thêm bóng roi, hạt phim, viền tối, vết xước. → (bpy image, hàm điểm khí → (u, v))."""
    im, c, xs, zs = M.waves(S)
    _a, _near, wall, _bang = M.times(S)
    shot = int(wall) + 9
    i0, i1 = np.searchsorted(xs, 0.05), np.searchsorted(xs, 0.05 + 0.56)
    j0, j1 = np.searchsorted(zs, 1.04), np.searchsorted(zs, 1.04 + 0.42)
    v = im[shot][j0:j1, i0:i1]
    X, Z = np.meshgrid(xs[i0:i1], zs[j0:j1])
    line = M.line_of(S)
    p = line.at(wall)[0][::2]
    r = np.maximum(line.r[::2], 0.0022)
    dark = np.full(X.shape, 9.0)
    for q, rr in zip(p, r, strict=True):
        if X.min() - 0.02 < q[0] < X.max() + 0.02:
            dark = np.minimum(dark, np.hypot(X - q[0], Z - q[2]) - rr)
    up = lambda a: np.kron(a, np.ones((2, 2)))  # noqa: E731
    v, dark = up(v), up(dark)
    for _ in range(2):
        v = (v + np.roll(v, 1, 0) + np.roll(v, 1, 1) + np.roll(np.roll(v, 1, 0), 1, 1)) / 4
        dark = (dark + np.roll(dark, 1, 0) + np.roll(dark, 1, 1) + np.roll(np.roll(dark, 1, 0), 1, 1)) / 4
    h, w = v.shape
    rnd = np.random.default_rng(27)
    yy, xx = np.meshgrid(np.linspace(-1, 1, h), np.linspace(-1, 1, w), indexing="ij")
    g = 0.56 + 0.34 * v + rnd.normal(0, 0.030, (h, w)) + 0.05 * (P.fbm(xx * 2, yy * 2, 3, 4) - 0.5) - 0.20 * np.clip(np.hypot(xx, yy) - 0.55, 0, 1) ** 1.5
    g = g * np.clip(dark / 0.0016 + 0.4, 0.07, 1)
    for _ in range(9):                                                             # xước dài, bụi trên kính
        x0, a = rnd.uniform(-1, 1), rnd.uniform(-0.15, 0.15)
        g += 0.16 * (np.abs(xx - x0 - a * yy) < 0.0016) * (np.abs(yy - rnd.uniform(-1, 1)) < rnd.uniform(0.1, 0.5))
    g = np.clip(g, 0.02, 0.96)
    rgb = np.stack([g ** 1.0, g ** 1.06 * 0.965, g ** 1.18 * 0.875, np.ones_like(g)], -1)
    img = bpy.data.images.get("whip_photo") or bpy.data.images.new("whip_photo", w, h)
    img.pixels.foreach_set(rgb.astype(np.float32).ravel())
    img.pack()
    return img, lambda x, z: ((x - X.min()) / (X.max() - X.min()), (z - Z.min()) / (Z.max() - Z.min())), line, wall


def paper(name, img, size, mat_kw=None, *, show=None, S=None, blank=(0.42, 0.40, 0.36), rough=0.28, coat=0.4, curl=0.002):
    """Mặt ảnh: lưới phẳng mang ảnh. show(khung) 0..1 = ảnh hiện dần trong thuốc (loang từ vài chỗ, không hiện đều)."""
    n = 30
    x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    z = curl * (4 * (x - 0.5) ** 2 + 2 * (y - 0.5) ** 2)
    m, nt, p = R._nodes(Q.tagged(f"{name}_face"))
    at, t = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexImage")
    at.attribute_name, t.image = "uvw", img
    nt.links.new(at.outputs["Vector"], t.inputs["Vector"])
    c = t.outputs[0]
    if show:
        patch = R._noise(nt, at.outputs["Vector"], 2.6, 3, 0.55)
        k = P._m(nt, "ADD", P._m(nt, "MULTIPLY", value(S, nt, show), 2.0), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", patch, 1.0), 1.0), clamp=True)
        c = P._mix(nt, k, blank, c)
    nt.links.new(c, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = rough, coat, 0.08
    ob = P.put(name, P.quads(name, np.stack([(x - 0.5) * size[0], (y - 0.5) * size[1], z], -1).reshape(-1, 3), BW.grid_faces(n, n), m))
    ob.data.attributes.new("uvw", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([x, y, 0 * x], -1).astype(np.float32).ravel())
    return ob


# ================================================================ C11: phòng tối 1927
TRAY = Vector((0.0, -0.22, 0.905))


def darkroom(S):
    f0, flash, year = S.f("C11", 0), S.f("C11", "photos"), S.f("C11", "twentyseven")
    img, _uv, _line, _wall = picture(S)
    rock = lambda g: 0.045 * math.sin((g - f0) * 0.105)  # noqa: E731               nghiêng khay cho thuốc chảy đều
    tilt = lambda g: Matrix.Translation(TRAY) @ Matrix.Rotation(rock(g), 4, "Y")  # noqa: E731
    rim = lambda g, s: tilt(g) @ Vector((s * 0.215, 0.02, 0.040))  # noqa: E731
    base = moves.stand("curious", seed=5, at=(0.0, 0.33, 0), yaw=0, arms=True).plus({"+ch": lambda g: (1.0, (14, 0.0, 0.0)), "+sp": lambda g: (1.0, (9.0, 0.0, 0.0))})
    m = base
    for q, s in (("R", -1), ("L", 1)):
        reach = beats.reach(lambda g, s=s: rim(g, s) + Vector((s * 0.05, 0.10, 0.10)), lambda g, s=s: rim(g, s), beats.stroke(f0 + 2, up=10, hold=400, down=None), bulge=0.2)
        m = m.but(q, **moves.hand_on(reach, q, had=(-s * 0.35, -0.80, -0.40), hap=(-s * 0.80, 0.25, -0.50), root=m["root"], body=base.pose, curl=0.52, out=0.8))
    S.track("tray", lambda _g: TRAY)
    S.track("gap", lambda _g: Vector((-0.62, 0.42, 1.22)))
    plate = TRAY + Vector((0, 0, 0.016))
    S.person("max", look=MAX, seed=5, keys=[(f0, {"look": m.own((-0.5, 0.0, 1.15)), **moves.mood("focus", 0.8)}, 6), (flash + 1, {"look": m.own((-0.5, 0.0, 1.15)), **moves.mood("wince", 0.9)}, 3), (flash + 14, {"look": m.own(plate), **moves.mood("focus", 0.9)}, 8), (year - 6, {"look": m.own(plate), **moves.mood("awe", 1.0)}, 12)], **m)
    if S.ghost:
        return
    P.begin(S, far=60.0, exposure=0.35)
    S.sky((0.055, 0.012, 0.008), 0.35)
    wood, steel, brass = grain("dark_bench", (0.060, 0.032, 0.018), (0.165, 0.092, 0.050), scale=3.4, axis=(0.6, 9, 9), bump=0.4, dist=0.002, rough=0.55, coat=0.1), col("enamel_rim", (0.05, 0.07, 0.12), rough=0.25, coat=0.6), col("gap_brass", (0.62, 0.43, 0.17), rough=0.22, metal=1.0)
    k = Kit().box((2.3, 0.85, 0.05), (0, -0.05, TRAY.z - 0.043), wood, 0.008)
    for s in (-1, 1):
        k.box((0.08, 0.7, TRAY.z - 0.06), (s * 1.05, -0.05, (TRAY.z - 0.06) / 2), wood, 0.006)
    k.box((5, 0.1, 3), (0, 1.35, 1.5), grain("dark_wall", (0.040, 0.030, 0.028), (0.085, 0.066, 0.060), scale=2, axis=(6, 6, 0.4), bump=0.2, dist=0.003, rough=0.85)).box((5, 4, 0.1), (0, 0, -0.05), wood)
    for i in range(3):                                                             # giá chai thuốc ảnh, tấm kính phơi
        k.box((1.5, 0.2, 0.025), (0.55, 1.20, 1.15 + 0.38 * i), wood, 0.004)
    for i in range(11):
        h, x = 0.14 + 0.07 * (i * 5 % 4) / 3, -0.08 + 0.135 * (i % 9) + 0.07 * (i > 8)
        k.lathe([(0, 0), (0.040, 0), (0.042, 0.004), (0.042, h * 0.62), (0.016, h * 0.80), (0.015, h * 0.94), (0.020, h * 0.95), (0.020, h), (0, h)], Q.glass(f"reagent{i % 2}", ((0.20, 0.09, 0.03), (0.12, 0.20, 0.16))[i % 2]), (x, 1.20, 1.163 + 0.38 * (i % 2)), n=24)
        k.box((0.045, 0.002, 0.04), (x, 1.156, 1.163 + 0.38 * (i % 2) + h * 0.3), col("bottle_label", (0.62, 0.56, 0.42), rough=0.9))
    g0 = S.tracks["gap"](0)                                                        # đèn chớp tia lửa: đế gỗ, hai trụ đồng, hai bi, chai Leyden
    k.box((0.34, 0.16, 0.035), (g0.x, g0.y, TRAY.z), wood, 0.008).box((0.5, 0.4, 0.026), (g0.x, g0.y, TRAY.z - 0.030), wood, 0.006)
    for s in (-1, 1):
        k.lathe([(0, 0), (0.022, 0), (0.020, 0.012), (0.0085, 0.022), (0.0085, 0.24), (0.014, 0.25), (0.014, 0.33), (0.0, 0.335)], brass, (g0.x + s * 0.105, g0.y, TRAY.z + 0.017), n=28)
        k.tube([(g0.x + s * 0.17, g0.y, g0.z), (g0.x + s * 0.020, g0.y, g0.z)], 0.0045, brass, n=12).ball((g0.x + s * 0.020, g0.y, g0.z), 0.0125, brass, 28).ball((g0.x + s * 0.178, g0.y, g0.z), 0.014, col("ebonite", (0.012, 0.011, 0.012), rough=0.25, coat=0.5), 20)
    for s in (-1, 1):
        k.lathe([(0, 0), (0.045, 0), (0.046, 0.003), (0.046, 0.12), (0.0455, 0.121)], col("leyden_foil", (0.55, 0.54, 0.52), rough=0.35, metal=1.0), (g0.x + s * 0.13, g0.y + 0.17, TRAY.z - 0.015), n=30).lathe([(0.0455, 0.121), (0.0455, 0.20), (0.030, 0.215), (0.030, 0.23), (0, 0.23)], Q.glass("leyden_glass", (0.35, 0.42, 0.40)), (g0.x + s * 0.13, g0.y + 0.17, TRAY.z - 0.015), n=30)
        k.tube([(g0.x + s * 0.13, g0.y + 0.17, TRAY.z + 0.20), (g0.x + s * 0.13, g0.y + 0.17, TRAY.z + 0.28), (g0.x + s * 0.12, g0.y + 0.06, TRAY.z + 0.33), (g0.x + s * 0.105, g0.y, TRAY.z + 0.345)], 0.003, brass, n=8, res=6)
    k.ob("darkroom_kit")
    tr = Kit()                                                                     # khay men trắng viền xanh
    white = col("enamel", (0.74, 0.73, 0.69), rough=0.22, coat=0.6)
    out, inn = (0.215, 0.165), (0.190, 0.140)
    loop = lambda a, b, z: [(a * np.sign(math.cos(t)) * abs(math.cos(t)) ** 0.22, b * np.sign(math.sin(t)) * abs(math.sin(t)) ** 0.22, z) for t in np.linspace(0, math.tau, 72, endpoint=False)]  # noqa: E731
    tr.grid([loop(0.002, 0.002, 0.004), loop(inn[0] - 0.01, inn[1] - 0.01, 0.004), loop(inn[0], inn[1], 0.010), loop(out[0] - 0.012, out[1] - 0.012, 0.040)], white, wrap=True)
    tr.grid([loop(out[0] - 0.012, out[1] - 0.012, 0.040), loop(out[0], out[1], 0.042), loop(out[0], out[1], 0.037), loop(inn[0] + 0.004, inn[1] + 0.004, 0.001), loop(0.002, 0.002, 0.0)], steel, wrap=True)
    S.move(tr.ob("developer_tray"), lambda g: tilt(g))
    face = paper("glass_plate", img, PIC, show=lambda g: 0.02 + 1.05 * beats.ease((g - flash - 20) / (year - flash - 18)), S=S, blank=(0.50, 0.46, 0.40), rough=0.12, coat=0.8, curl=0.0)
    S.move(face, lambda g: tilt(g) @ Matrix.Translation((0, 0, 0.0125)))
    fluid(S, tilt, rock, f0)
    spark(S, g0, flash)
    red = P.soft((0.95, -0.55, 2.0), TRAY, 30, (1.0, 0.17, 0.045), 0.35)             # đèn an toàn đỏ, và khe cửa hắt sáng lạnh rất yếu
    lamp = Kit().lathe([(0, 0.10), (0.03, 0.10), (0.06, 0.06), (0.085, 0.0), (0.080, 0.0), (0, 0.004)], col("safelight_hood", (0.03, 0.03, 0.03), rough=0.4), (0.62, 0.55, 1.86), n=32).ball((0.62, 0.55, 1.865), 0.045, col("safelight", (1.0, 0.10, 0.02), glow=14.0), 24)
    lamp.ob("safelight_lamp")
    R.area((0.62, 0.50, 1.83), (0.1, -0.1, 1.0), 14, (1.0, 0.16, 0.04), 0.14)
    P.soft((-1.5, -1.6, 2.0), (0, 0, 1.1), 9, (1.0, 0.45, 0.28), 0.9)
    plate_lamp = P.soft((0.05, -0.30, 1.95), plate, 7, (1.0, 0.62, 0.45), 0.5)
    S.value(plate_lamp.data, "energy", lambda g: 2.0 + 11.0 * beats.ease((g - flash - 24) / 50))
    joins.sweep(S, M.curtain("join_curtain_in"), "C11", "in", way=(1, 0), far=0.07)
    real.mood(bpy.context.scene, Vector((0, 0.05, 1.50)))
    _ = red


def fluid(S, tilt, rock, f0):
    """Thuốc hiện ảnh sóng sánh theo khay: mặt thoáng trong suốt, gợn lăn qua lại."""
    nx, ny = 70, 46
    X, Y = np.meshgrid(np.linspace(-0.186, 0.186, nx), np.linspace(-0.136, 0.136, ny))

    def co(g):
        t = g - f0
        z = 0.0205 - X * math.tan(rock(g)) * 0.85 + 0.0009 * np.sin(X * 46 - t * 0.33) + 0.0005 * np.sin(X * 31 + Y * 40 + t * 0.27)
        m = np.array(tilt(g))
        p = np.stack([X, Y, np.clip(z, 0.014, 0.034)], -1).reshape(-1, 3)
        return p @ m[:3, :3].T + m[:3, 3]
    BW.morph(S, "developer_water", co, BW.grid_faces(ny, nx), Q.clear_glass("developer_fluid", (0.97, 0.93, 0.84)))


def spark(S, at, f):
    """Tia lửa giữa hai bi đồng: vài nhánh gãy khúc sáng xanh trắng trong ba khung, rồi tắt hẳn."""
    rnd = np.random.default_rng(3)
    k = Kit()
    hot = col("spark_core", (0.70, 0.80, 1.0), glow=130.0)
    for j in range(3):
        xs = np.linspace(-0.0085, 0.0085, 9)
        k.tube([(float(x), float(rnd.normal(0, 0.0011) * (1 - (x / 0.0085) ** 2)), float(rnd.normal(0, 0.0016) * (1 - (x / 0.0085) ** 2)) + 0.0006 * j) for x in xs], 0.00045 - 0.0001 * j, hot, n=5)
    ob = k.ob("spark_arc")
    S.move(ob, lambda g: Matrix.Translation(at) @ Matrix.Scale(1.0 if f - 0.5 <= g <= f + 2.5 else 1e-4, 4), scale=True)
    li = bpy.data.lights.new("spark_flash", "POINT")
    li.color, li.shadow_soft_size = (0.72, 0.84, 1.0), 0.02
    P.put("spark_flash", li, None, at + Vector((0, -0.03, 0.0)))
    S.value(li, "energy", lambda g: 0.0 if g < f - 0.5 else 42.0 * math.exp(-(g - f) / 2.4))


# ================================================================ C12: đo tấm ảnh
DESK = Vector((1.02, -0.20, 0.7965))


def measure(S):
    f0, twice, ring0 = S.f("C12", 0), S.f("C12", "twice"), S.f("C12", "already")
    img, uv, line, wall = picture(S)
    turn = Matrix.Translation(DESK + Vector((0, 0, 0.004))) @ Matrix.Rotation(-0.06, 4, "Z")
    tip = line.at(wall)[0][-1]
    u, v = uv(tip[0] + 0.004, tip[2])
    spot = turn @ Vector(((u - 0.5) * PIC[0], (v - 0.5) * PIC[1], 0.0012))
    a = np.linspace(0, 1, 90)
    th = 2.2 - a * math.tau * 1.07
    circ = [spot + Vector(((0.022 + 0.0016 * math.sin(3 * t)) * math.cos(t), (0.0165 + 0.0012 * math.sin(2 * t + 1)) * math.sin(t), 0.0003)) for t in th]
    done = S.f("C12", "of") - 6
    draw = lambda g: beats.ease((g - ring0) / (done - ring0))  # noqa: E731
    nib = lambda g: circ[int(round(draw(g) * 89))] + Vector((0.010, 0.012, 0.030)) * (1 - beats.ease((g - ring0 + 9) / 9)) + Vector((0.03, 0.05, 0.05)) * beats.ease((g - done - 3) / 12)  # noqa: E731
    rule0, rule1 = DESK + Vector((-0.03, -0.075, 0.0)), DESK + Vector((0.012, -0.018, 0.0))
    slide = beats.reach(rule0, rule1, beats.stroke(S.f("C12", "crack"), up=16, hold=400, down=None), arc=(0, 0, 1), bulge=0.05)
    ruler = lambda g: Matrix.Translation(Vector(slide(g)) + Vector((0, 0, 0.0075))) @ Matrix.Rotation(0.02, 4, "Z")  # noqa: E731
    base = moves.stand("curious", seed=6, at=(1.02, 0.44, 0), yaw=0, arms=True).plus({"+ch": lambda g: (1.0, (17, -3.0, 0.0)), "+sp": lambda g: (1.0, (13.0, 0.0, 0.0)), "+pelr": lambda g: (1.0, (7.0, 0.0, 0.0))})
    grab = Vector((-0.052, 0.062, 0.052))                                          # tay so với ngòi bút
    m = base.but("R", **moves.hand_on(lambda g: nib(g) + grab, "R", had=(0.42, -0.78, -0.46), hap=(0.72, 0.20, -0.66), root=base["root"], body=base.pose, curl=0.62, out=0.7))
    m = m.but("L", **moves.hand_on(lambda g: ruler(g) @ Vector((0.118, 0.010, 0.020)), "L", had=(-0.30, -0.93, -0.18), hap=(0.05, 0.12, -1.0), root=base["root"], body=base.pose, curl=0.24, out=0.8))
    S.track("photo", lambda _g: DESK)
    S.track("spot", lambda _g: spot)
    S.person("ana", look=ANA, seed=6, size=0.96, keys=[(f0, {"look": m.own(DESK), **moves.mood("focus", 0.8)}, 6), (S.f("C12", "crack") + 10, {"look": m.own(DESK + Vector((0.06, 0, 0))), **moves.mood("think", 0.9)}, 10), (S.f("C12", "already"), {"look": m.own(spot), **moves.mood("doubt", 1.0)}, 9), (twice + 8, {"look": m.own(spot), **moves.mood("surprise", 0.7)}, 8)], **{**m})
    if S.ghost:
        return
    places.patent_office(S)
    clear_desk()
    photo = paper("old_photo", img, PIC, rough=0.30, coat=0.35, curl=0.0022)
    photo.matrix_world = turn
    mount = Kit().box((PIC[0] + 0.030, PIC[1] + 0.030, 0.0016), (0, 0, -0.0016), col("photo_mount", (0.66, 0.60, 0.46), rough=0.9, noise=0.15, scale=60), 0.0005).ob("photo_mount")
    mount.matrix_world = turn
    S.move(scale_rule(), ruler)
    W.marks(S, "pencil_ring", circ, draw, 0.00085, grain("pencil_red", (0.45, 0.035, 0.020), (0.70, 0.085, 0.045), scale=900, bump=0.4, dist=0.0002, rough=0.8))
    pen, hand = pencil((0.55, 0.05, 0.03)), lambda g: H.fist(S, "ana", "R", g).translation

    def hold(g):
        d = (hand(g) + Vector((0.010, 0.012, 0.040)) - nib(g)).normalized()
        return Matrix.Translation(nib(g)) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()
    S.move(pen, hold)
    P.soft((0.2, -1.5, 1.9), DESK, 14, (1.0, 0.92, 0.80), 0.7)
    real.mood(bpy.context.scene, Vector((1.02, 0.15, 1.45)))


def clear_desk():
    """Dọn chỗ giữa bàn cho tấm ảnh: giấy tờ sẵn có của phòng nằm trong một lưới lớn nên phủ một tấm thấm mực lên trên."""
    Kit().box((0.80, 0.52, 0.015), (DESK.x, DESK.y, DESK.z - 0.0080), grain("blotter", (0.030, 0.060, 0.048), (0.060, 0.105, 0.085), scale=90, bump=0.25, dist=0.0006, rough=0.95), 0.004).ob("blotter")


def scale_rule():
    """Thước gỗ 26 cm có vạch."""
    k, w, ink = Kit(), grain("box_wood", (0.52, 0.36, 0.16), (0.74, 0.56, 0.30), scale=7, axis=(0.4, 9, 9), bump=0.1, dist=0.0003, rough=0.4, coat=0.3), col("rule_ink", (0.02, 0.018, 0.016), rough=0.8)
    k.box((0.262, 0.030, 0.0030), (0, 0, 0), w, 0.0007)
    for i in range(105):
        h = 0.010 if i % 20 == 0 else 0.0075 if i % 10 == 0 else 0.0045
        k.box((0.00032, h, 0.0002), (-0.130 + 0.0025 * i, 0.015 - h / 2, 0.00160), ink)
    return k.ob("wooden_rule")


def pencil(color):
    """Bút chì dài 16 cm, ngòi ở gốc, thân theo +x."""
    k = Kit().tube([(0.0, 0, 0), (0.005, 0, 0)], 0.0011, col("graphite", color, rough=0.5), n=10, radii=[0.25, 1.0])
    k.tube([(0.005, 0, 0), (0.021, 0, 0)], 0.0037, col("pencil_wood", (0.60, 0.42, 0.24), rough=0.7), n=6, radii=[0.30, 1.0]).tube([(0.021, 0, 0), (0.150, 0, 0)], 0.0038, col("pencil_paint", (0.42, 0.045, 0.030), rough=0.25, coat=0.6), n=6).tube([(0.150, 0, 0), (0.160, 0, 0)], 0.0039, col("pencil_ferrule", (0.58, 0.45, 0.20), rough=0.3, metal=1.0), n=14)
    return k.ob("red_pencil")


STAGES = {"darkroom": darkroom, "measure": measure}
