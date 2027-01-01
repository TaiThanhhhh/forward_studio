"""Phòng thí nghiệm nước và lớp da bụng của phim `belly`: hai chiếc cân, ống trụ mũi lò xo thả xuống bể kính, da bị ép cả mảng. C08, C10, C12–C14.

Mặt bàn z = 0,78. Người nghiên cứu đứng sau bàn, quay mặt về −y."""
import math

import belly_body as B
import belly_pool as BP
import belly_water as W
import body_kit as BK
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
import tug_parts as T
from mathutils import Matrix, Vector
from moves import mood
from props import col, Kit

DESK = 0.78
SCI = {"build": "woman", "skin": "#cf9c7c", "hair": "#2f221b", "hairdo": "bun", "suit": "lab", "bottom": "trousers:#2a2f38", "shoes": "sneakers:#d8dce2", "gloves": "#3b7fb8", "glasses": "#1c1f24"}
MAN = {"build": "man", "skin": "#8a5a3c", "hair": "#120d0a", "hairdo": "short", "suit": "lab", "bottom": "trousers:#3a3f48", "shoes": "sneakers:#2a2d33"}


def desk(S, wide=2.2, y=(0.0, 0.85)):
    """Phòng thí nghiệm hiện đại với bàn inox ở giữa."""
    places.sport_lab(S, treadmill=None, plates=False, people=False)
    st, blk = Q.grain("steel_top", (0.42, 0.43, 0.44), (0.54, 0.55, 0.56), scale=3, axis=(0.1, 14, 1), bump=0.05, dist=0.0005, rough=0.28, metal=0.9), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    k = Kit().box((wide, y[1] - y[0], 0.045), (0, sum(y) / 2, DESK - 0.0225), st, 0.006)
    for x in (-wide / 2 + 0.06, wide / 2 - 0.06):
        for yy in (y[0] + 0.06, y[1] - 0.06):
            k.box((0.05, 0.05, DESK - 0.05), (x, yy, (DESK - 0.05) / 2), blk, 0.004)
    k.box((wide - 0.15, y[1] - y[0] - 0.12, 0.02), (0, sum(y) / 2, 0.24), st, 0.004)
    k.ob("desk")


# ================================================================ C08: cùng một hộp, không khí và nước
def scale(k, x, y, name):
    """Cân điện tử phòng thí nghiệm: thân trắng, đĩa inox, màn hình đen nghiêng phía trước."""
    body, steel, scr = col("scale_body", (0.66, 0.67, 0.67), rough=0.38, coat=0.2), col("pan_steel", (0.62, 0.63, 0.64), rough=0.18, metal=1.0), col("scale_screen", (0.004, 0.006, 0.008), rough=0.08, coat=1.0)
    k.box((0.215, 0.26, 0.050), (x, y + 0.02, DESK + 0.031), body, 0.014)
    k.add([(x - 0.105, y - 0.110, DESK + 0.010), (x + 0.105, y - 0.110, DESK + 0.010), (x + 0.105, y - 0.150, DESK + 0.010), (x - 0.105, y - 0.150, DESK + 0.010), (x - 0.105, y - 0.095, DESK + 0.058), (x + 0.105, y - 0.095, DESK + 0.058), (x + 0.105, y - 0.150, DESK + 0.016), (x - 0.105, y - 0.150, DESK + 0.016)],
          [(4, 5, 6, 7), (7, 6, 2, 3), (4, 7, 3, 0), (5, 1, 2, 6)], body, False)
    k.lathe([(0.030, 0), (0.030, 0.012), (0.082, 0.014), (0.084, 0.019), (0.080, 0.022), (0, 0.021)], steel, (x, y + 0.035, DESK + 0.056), n=48)
    for s in (-1, 1):
        for t in (-1, 1):
            k.lathe([(0.012, 0), (0.012, 0.007)], scr, (x + s * 0.085, y + 0.02 + t * 0.10, DESK), n=12)
    lay = Matrix.Translation((x, y - 0.1235, DESK + 0.0385)) @ Matrix.Rotation(math.radians(-49), 4, "X")      # ô LCD đen lõm, viền xám: chữ sáng mới đọc được
    k.box((0.186, 0.0010, 0.046), (0, 0.0002, 0), col("scale_rim", (0.20, 0.21, 0.22), rough=0.45), 0.0004, mx=lay).box((0.178, 0.0012, 0.040), (0, -0.0001, 0), scr, 0.0004, mx=lay)
    del name
    return scr


def cube(S, name, at, full):
    """Hộp nhựa trong cạnh 10 cm: đúng một lít."""
    e, w = 0.050, 0.0025
    pane, rim = Q.clear_glass("acrylic", (0.93, 0.96, 0.96)), col("acrylic_edge", (0.62, 0.78, 0.80), rough=0.1, alpha=0.55, coat=0.6)
    k = Kit()
    for s in (-1, 1):
        k.box((w, 2 * e, 2 * e), (s * e, 0, e), pane).box((2 * e, w, 2 * e), (0, s * e, e), pane)
        for t in (-1, 1):
            k.box((0.0035, 0.0035, 2 * e), (s * e, t * e, e), rim).box((2 * e, 0.0035, 0.0035), (0, s * e, e + t * e), rim).box((0.0035, 2 * e, 0.0035), (s * e, 0, e + t * e), rim)
    k.box((2 * e, 2 * e, w), (0, 0, 0.001), pane)
    root = Q.empty(name)
    k.ob(f"{name}_box", root)
    if full:
        i = e - 0.003
        wat = W.surface(S, "cube_water", (0.72, 0.93, 0.98), ripple=0.0)
        n = 26
        gx = np.linspace(-i, i, n)

        def body(g):
            slosh = full(g)
            X, Y = np.meshgrid(gx, gx)
            top = 0.094 + slosh * (X * 0.9 + 0.12 * np.sin(X * 90 + g * 0.6) * e) + 0.4 * abs(slosh) * 0.004 * np.cos(Y * 120 + g)
            rows = [np.stack([X, Y, top], -1).reshape(-1, 3)]
            for ax, s in ((0, -1), (0, 1), (1, -1), (1, 1)):
                edge = top[:, 0 if s < 0 else -1] if ax == 0 else top[0 if s < 0 else -1]
                z = np.stack([np.full(n, 0.004), edge])
                p = np.empty((2, n, 3))
                p[..., ax], p[..., 1 - ax], p[..., 2] = s * i, gx, z
                rows.append(p.reshape(-1, 3))
            rows.append(np.array([(-i, -i, 0.004), (i, -i, 0.004), (-i, i, 0.004), (i, i, 0.004)]))
            return np.concatenate(rows)
        faces, base = [W.grid_faces(n, n)], n * n
        for ax, s in ((0, -1), (0, 1), (1, -1), (1, 1)):
            q = W.grid_faces(2, n) + base
            faces.append(q[:, ::-1] if (s > 0) == (ax == 0) else q)
            base += 2 * n
        faces.append(np.array([(base, base + 2, base + 3, base + 1)]))
        W.calm_water(W.morph(S, f"{name}_water", body, np.concatenate(faces), wat)).parent = root
    root.location = at
    return root


def readout(S, x, y, rows, m):
    """Số trên màn hình nghiêng: rows = [(từ khung, tới khung, chữ)]."""
    lay = Matrix.Translation((x, y - 0.1235, DESK + 0.0385)) @ Matrix.Rotation(math.radians(-49), 4, "X")
    for i, (a, b, t) in enumerate(rows):
        h = 0.030
        wide = sum(0.62 if c != "." else 0.25 for c in t) * h
        d = T.digits(t, m, (0, 0, 0), h, f"read{x:.1f}_{i}")
        S.move(d, lambda g, a=a, b=b, wide=wide, h=h: lay @ Matrix.Translation((0.052 - wide, -0.0008, -h / 2)) @ Matrix.Scale(1.0 if a <= g < b else 1e-4, 4), scale=True)
    lab = BP.lettering("g", m, (0, 0, 0), 0.026)
    lab.matrix_world = lay @ Matrix.Translation((0.078, -0.0012, -0.002)) @ Matrix.Rotation(math.pi / 2, 4, "X")


def c08(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    land = f("almost")
    xa, xw, y = -0.17, 0.17, 0.20
    pan = DESK + 0.078
    z = B.path([(f(0.0) - 3, pan + 0.24), (f("water"), pan + 0.20), (land - 4, pan + 0.012), (land, pan), (f(1.0) + 3, pan)])
    away = B.path([(land + 5, 0.0), (land + 24, 1.0), (f(1.0) + 3, 1.0)])
    at = lambda g: Vector((xw, y + 0.035, z(g)))  # noqa: E731
    m = moves.stand("curious", seed=4, at=(0.10, 0.655, 0), yaw=0, size=0.94, arms=False)
    m = m.but("arms", "look")
    for q, x in (("R", -1), ("L", 1)):                                             # hai bàn tay kẹp hai bên hộp, đặt xuống rồi rút về
        m = m.but(q, **moves.hand_on(lambda g, x=x: at(g) + Vector((x * (0.072 + 0.10 * away(g)), 0.02 + 0.10 * away(g), 0.055 + 0.13 * away(g))), q, had=(-x * 0.10, -0.98, -0.12), hap=(-x * 0.99, 0.05, 0.05), root=m["root"], body=m.pose, curl=0.10, out=0.7))
    m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ (at(g) + Vector((-0.10 * away(g), -0.16, 0.0)))))
    S.person("sci", look=SCI, size=0.94, keys=[(f(0.0), mood("focus", 0.6), 0), (land + 8, mood("surprise", 0.7), 6)], **m)
    S.track("cube", at)
    S.track("pair", lambda _g: Vector((0, y - 0.02, DESK + 0.08)))
    if S.ghost:
        return
    desk(S, y=(0.0, 0.36))
    k = Kit()
    scale(k, xa, y, "a")
    scale(k, xw, y, "w")
    k.ob("scales")
    led = col("scale_led", (0.45, 0.95, 1.0), glow=1.6)
    readout(S, xa, y, [(-1e6, 1e6, "1.3")], led)
    readout(S, xw, y, [(-1e6, land, "0.0"), (land, land + 2, "412"), (land + 2, land + 4, "868"), (land + 4, land + 7, "1083"), (land + 7, land + 10, "986"), (land + 10, 1e6, "1000")], led)
    cube(S, "air_cube", (xa, y + 0.035, pan), None)
    wob = lambda g: 0.0 if g < land else 0.16 * math.exp(-(g - land) / 26) * math.cos((g - land) * 0.42)  # noqa: E731
    S.move(cube(S, "water_cube", (0, 0, 0), lambda g: wob(g) + 0.03 * math.sin(g * 0.3) * (g < land)), at)
    P.soft((-0.9, -1.2, 1.7), (0, y, 0.85), 16, (1.0, 0.95, 0.88), 0.9)
    P.soft((0.9, -0.8, 1.9), (0.1, 0.55, 1.4), 22, (1.0, 0.92, 0.82), 1.0).visible_glossy = True


# ================================================================ bể thả
TANK = (0.86, 0.36, 0.44)                                                          # rộng, sâu, cao (m)
LEVEL = DESK + 0.335
RAD = 0.052
CY = 0.40


def glass_tank(S, h, clock=None):
    """Bể kính khung nhôm; h(X, Y, khung) = cao độ mặt nước."""
    w, d, t = TANK[0] / 2, TANK[1] / 2, TANK[2]
    al, pane = col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0), Q.clear_glass("tank_glass", (0.95, 0.98, 0.98))
    k = Kit()
    for s in (-1, 1):
        k.box((0.006, 2 * d, t), (s * w, CY, DESK + t / 2), pane).box((2 * w, 0.006, t), (0, CY + s * d, DESK + t / 2), pane)
        for q in (-1, 1):
            k.box((0.016, 0.016, t), (s * w, CY + q * d, DESK + t / 2), al, 0.002)
        for z in (0.008, t):
            k.box((2 * w + 0.016, 0.016, 0.016), (0, CY + s * d, DESK + z), al, 0.002).box((0.016, 2 * d, 0.016), (s * w, CY, DESK + z), al, 0.002)
    k.box((2 * w, 2 * d, 0.006), (0, CY, DESK + 0.004), col("tank_floor", (0.10, 0.16, 0.19), rough=0.3))
    for i in range(1, 14):                                                         # vạch đo trên cạnh kính
        k.box((0.022 if i % 2 == 0 else 0.012, 0.0008, 0.0014), (-w + 0.022, CY - d - 0.0036, DESK + 0.03 * i), col("tick_white", (0.8, 0.8, 0.78)))
    k.ob("tank")
    i, j = w - 0.004, d - 0.004
    mat = W.surface(S, "tank_water", (0.80, 0.96, 0.99), ripple=0.05, scale=9, clock=clock)
    xs, ys = np.arange(-i, i + 1e-6, 0.0055), np.linspace(CY - j, CY + j, 62)
    xs = np.append(xs[xs < i - 0.002], i)
    W.pond(S, "tank_top", xs, ys, h, mat)
    zz = np.linspace(0, 1, 3)[:, None]

    def front(g):
        top = np.asarray(h(xs, np.full_like(xs, ys[0]), g), float)
        z = DESK + 0.008 + (top - DESK - 0.008)[None] * zz
        return np.stack([np.broadcast_to(xs, z.shape), np.full_like(z, ys[0]), z], -1).reshape(-1, 3)
    W.calm_water(W.morph(S, "tank_front", front, W.grid_faces(3, len(xs))[:, ::-1], mat))


def slug(S, name, z, squeeze=None, spring=True):
    """Ống trụ thử: thân nhôm có vạch, cảm biến, mũi tròn; spring = mũi gắn lò xo. z(khung) = cao độ đầu mũi; squeeze(khung) = lò xo nén bao nhiêu mét."""
    al, nose, coil, blk = Q.grain("slug_alu", (0.50, 0.51, 0.52), (0.62, 0.63, 0.64), scale=8, axis=(0.2, 0.2, 9), bump=0.08, dist=0.0004, rough=0.24, metal=1.0), col("nose_orange", (0.86, 0.24, 0.03), rough=0.30, coat=0.4), col("spring_steel", (0.70, 0.71, 0.72), rough=0.16, metal=1.0), col("sensor_black", (0.02, 0.02, 0.022), rough=0.35)
    gap = 0.050 if spring else 0.0
    cap = Kit().lathe([(0, 0), (0.014, 0.0012), (0.028, 0.006), (0.041, 0.015), (0.049, 0.028), (RAD, 0.042), (RAD, 0.050), (0.048, 0.053), (0, 0.053)], nose, n=56)
    if spring:
        for s in (-1, 1):                                                          # hai chốt dẫn hướng
            cap.tube([(s * 0.034, 0, 0.05), (s * 0.034, 0, 0.115)], 0.0036, coil, n=10)
    S.move(cap.ob(f"{name}_nose"), z_at := (lambda g: Vector((0, 0, z(g)))))
    sq = squeeze or (lambda _g: 0.0)
    body = Kit().lathe([(0, 0), (0.046, 0), (RAD, 0.004), (RAD, 0.205), (0.047, 0.211), (0, 0.211)], al, n=56).lathe([(RAD + 0.0006, 0.060), (RAD + 0.0006, 0.066)], blk, n=56).lathe([(RAD + 0.0006, 0.140), (RAD + 0.0006, 0.146)], blk, n=56)
    body.lathe([(0.020, 0.211), (0.020, 0.235), (0.012, 0.240), (0, 0.240)], blk, n=24).tube([(0, 0, 0.24), (0.0, 0.04, 0.275), (0.0, 0.13, 0.30), (0.0, 0.185, 0.45), (0.01, 0.20, 0.95)], 0.0032, blk, n=7, res=8)
    for a in range(6):
        b = a * math.tau / 6 + 0.3
        body.lathe([(0.0042, -0.0006), (0.0042, 0.0014), (0.0022, 0.0016), (0, 0.0008)], blk, (0, 0, 0), n=10, mx=Matrix.Rotation(b, 4, "Z") @ Matrix.Translation((RAD, 0, 0.185)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    S.move(body.ob(f"{name}_body"), lambda g: Vector((0, 0, z(g) + 0.053 + gap - sq(g))))
    if spring:
        turns = 5.0
        u = np.linspace(0, 1, 170)
        c = Kit().tube([(0.026 * math.cos(math.tau * turns * q), 0.026 * math.sin(math.tau * turns * q), q) for q in u], 1.0, coil, n=10)
        v = np.array(c.v)
        ax = np.repeat(np.stack([0.026 * np.cos(math.tau * turns * u), 0.026 * np.sin(math.tau * turns * u), u], 1), 10, 0)
        tan = np.repeat(np.stack([-np.sin(math.tau * turns * u), np.cos(math.tau * turns * u), 0 * u], 1), 10, 0)
        th = np.tile(np.arange(10) / 10 * math.tau, 170)
        rad = np.repeat(np.stack([np.cos(math.tau * turns * u), np.sin(math.tau * turns * u), 0 * u], 1), 10, 0)
        del v, tan

        def wire(g):                                                               # dây lò xo giữ nguyên độ dày khi nén
            ln = gap - sq(g)
            p = ax * (1, 1, 0) + np.stack([0 * ax[:, 2], 0 * ax[:, 2], z(g) + 0.053 + ax[:, 2] * ln], 1)
            return p + 0.0034 * (np.cos(th)[:, None] * rad + np.sin(th)[:, None] * np.array([0, 0, 1.0]))
        W.morph(S, f"{name}_coil", wire, W.grid_faces(170, 10, True), coil, shadow=True)
    return z_at


def shifted(S, x, fn):
    """Dựng một ống trụ rồi dời nó sang x (mọi phần đều tính quanh trục z)."""
    import bpy  # noqa: PLC0415
    had = set(bpy.data.objects)
    fn()
    root = Q.empty(f"slot{x:.2f}", (x, CY, 0))
    for ob in set(bpy.data.objects) - had - {root}:
        ob.parent = root


def frame(k, xs, top=1.95):
    """Giàn thả: hai trụ nhôm, thanh ngang, nam châm điện giữ ống."""
    al, blk, red = col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0), col("frame_black", (0.022, 0.023, 0.025), rough=0.4), col("mag_red", (0.60, 0.05, 0.03), rough=0.4)
    for s in (-1, 1):
        k.box((0.040, 0.040, top - DESK), (s * 0.52, CY + 0.12, (top + DESK) / 2), al, 0.003).box((0.012, 0.004, top - DESK - 0.05), (s * 0.52, CY + 0.099, (top + DESK) / 2), blk)
    k.box((1.08, 0.040, 0.040), (0, CY + 0.12, top - 0.02), al, 0.003)
    for x in xs:
        k.box((0.060, 0.16, 0.030), (x, CY + 0.05, top - 0.055), al, 0.003).lathe([(0.030, 0), (0.030, 0.045), (0.022, 0.050)], red, (x, CY, top - 0.115), n=28)


def camera_rig(k, at, look):
    """Máy quay tốc độ cao trên chân, đèn LED tấm."""
    blk, glassy, al = col("frame_black", (0.022, 0.023, 0.025), rough=0.4), col("cam_glass", (0.02, 0.03, 0.06), rough=0.02, coat=1.0), col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0)
    d = (Vector(look) - Vector(at)).normalized()
    mx = Matrix.Translation(at) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4()
    k.box((0.11, 0.17, 0.12), (0, -0.03, 0), blk, 0.012, mx=mx).lathe([(0.046, 0), (0.046, 0.10), (0.052, 0.105), (0.052, 0.135), (0.042, 0.137)], blk, (0, 0.05, 0), "Y", 32, mx=mx @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, -0.10, 0))).lathe([(0.042, 0), (0, 0.006)], glassy, (0, 0.17, 0), "Y", 28, mx=mx)
    k.box((0.012, 0.006, 0.006), (0.035, -0.118, 0.045), col("rec_red", (1.0, 0.05, 0.03), glow=8), mx=mx)
    for a in range(3):
        b = a * math.tau / 3 + 0.4
        k.tube([(at[0], at[1], at[2] - 0.07), (at[0] + 0.33 * math.cos(b), at[1] + 0.33 * math.sin(b), 0.01)], 0.013, al, n=8)


def panel(k, at, look, w=0.42, h=0.42):
    lit, blk = col("led_panel", (0.95, 0.98, 1.0), glow=5.0), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    mx = Matrix.Translation(at) @ (Vector(look) - Vector(at)).normalized().to_track_quat("Y", "Z").to_matrix().to_4x4()
    k.box((w, 0.05, h), (0, 0, 0), blk, 0.01, mx=mx).box((w - 0.04, 0.004, h - 0.04), (0, 0.027, 0), lit, 0, mx=mx).tube([(at[0], at[1], at[2] - h / 2), (at[0], at[1], 0.0)], 0.014, blk, n=8)


def plunge(z, hit, squeeze=None):
    return z, hit, squeeze


def pool_h(xs, z, sec):
    """Mặt nước quanh các ống trụ đang cắm xuống: xs = tâm; z(khung, i) = đầu mũi; sec(khung, i) = giây từ lúc chạm."""
    def h(X, Y, g):
        out = LEVEL + 0 * X
        for i, x in enumerate(xs):
            r, s = np.hypot(X - x, Y - CY), sec(g, i)
            if s <= 0:
                continue
            deep = max(0.0, LEVEL - z(g, i))
            hole = RAD * min(1.0, math.sqrt(max(0.0, deep) / 0.045)) + 0.004 + 0.030 * W.s1(deep, 0.03, 0.20)
            out += 0.030 * np.exp(-((r - hole - 0.016) / 0.016) ** 2) * W.s1(s, 0, 0.02) + W.ring(np.maximum(0, r - hole), s, speed=0.55, size=0.012, wave=0.10, front=0.05, fade=1.0)
            low = LEVEL - np.minimum(deep, 0.30) - 0.003
            out = out + (low - out) * W.s1(hole - r, -0.004, 0.012)
        return out
    return h


def dip(S, i, x, hit, z, t, *, speed=2.6, n=520, seed=3, mats=None):
    """Tấm nước và giọt bắn quanh một ống trụ."""
    rim, out = W.oval(x, CY, RAD + 0.008, RAD + 0.008, LEVEL + 0.004, 96, 2.0)
    _o, at, _f = W.crown(S, f"ring{i}", rim, out, t, mats[0], speed=speed, rise=0.95, life=0.045, ages=20, ragged=0.26, seed=seed, z0=LEVEL - 0.02)
    W.shower(S, f"ring_drops{i}", at, rim, out, t, mats[1], n, life=0.045, r=(0.0012, 0.0055), spread=0.22, seed=seed + 5, z0=LEVEL)
    del hit, z


def c12(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    go, nose, hit = f("dropped"), f("springy"), f("into") + 6
    top = 1.95 - 0.115 - 0.24 - 0.211 - 0.103 + 0.24
    z = B.path([(f(0.0) - 3, top), (go, top), (nose, top - 0.035), (f("nose") + 5, top - 0.085), (hit, LEVEL), (hit + 10, LEVEL - 0.10), (hit + 24, LEVEL - 0.175), (f(1.0) + 6, LEVEL - 0.20)])
    t = W.slow([(go, -0.4), (hit, 0.0), (hit + 26, 0.24)])
    m = moves.stand("curious", seed=6, at=(-1.05, 0.75, 0), yaw=48, size=0.94)
    m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ Vector((0, CY, z(g) + 0.1))))
    S.person("sci", look=SCI, size=0.94, keys=[(f(0.0), mood("focus", 0.7), 0), (hit + 3, mood("surprise", 0.8), 6)], **m)
    m2 = moves.stand("relaxed", seed=9, at=(1.35, 1.35, 0), yaw=-40)
    S.person("man", look=MAN, extra=True, **m2.but("look", look=lambda g: (1.0, m2["root"](g).inverted() @ Vector((0, CY, z(g) + 0.1)))))
    S.track("nose", lambda g: Vector((0, CY, z(g) + 0.06)))
    if S.ghost:
        return
    desk(S, 1.5)
    k = Kit()
    frame(k, (0.0,))
    camera_rig(k, (1.02, -0.25, 1.12), (0, CY, 1.05))
    panel(k, (-0.95, -0.10, 1.30), (0, CY, 1.05))
    k.ob("bench_rig")
    sq = lambda g: 0.022 * math.sin(min(1.0, max(0.0, t(g)) / 0.05) * math.pi) * (t(g) > 0)  # noqa: E731
    shifted(S, 0.0, lambda: slug(S, "soft", z, sq))
    glass_tank(S, pool_h((0.0,), lambda g, _i: z(g), lambda g, _i: t(g)))
    dip(S, 0, 0.0, hit, z, t, mats=(W.spray_mat(), W.drop_mat()))
    lab_light()


def lab_light():
    P.soft((-0.8, -0.9, 1.6), (0, CY, 1.05), 20, (1.0, 0.95, 0.88), 0.8)
    P.soft((0.9, 0.9, 1.9), (0, CY, 1.1), 24, (0.80, 0.92, 1.0), 0.8).visible_glossy = True


# ================================================================ C13: hai ống trụ, hai đồng hồ lực
def gauge(S, x, z0, peak, value, name):
    """Đồng hồ kim tròn có số 0–10; vạch đỏ ở lại chỗ cao nhất."""
    case, face, ink, hot, mark = col("gauge_case", (0.10, 0.105, 0.11), rough=0.3, metal=0.7), col("gauge_face", (0.82, 0.82, 0.79), rough=0.5), col("gauge_ink", (0.015, 0.016, 0.018)), col("gauge_hand", (0.80, 0.05, 0.02), rough=0.35), col("gauge_peak", (0.95, 0.45, 0.02), glow=0.5)
    y, r = CY + 0.075, 0.108
    mx = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(math.pi / 2, 4, "X")     # mặt đồng hồ quay về −y
    k = Kit().lathe([(0, -0.03), (r + 0.008, -0.03), (r + 0.014, -0.02), (r + 0.014, 0.008), (r + 0.006, 0.013), (r, 0.006)], case, n=72, mx=mx).lathe([(r, 0.004), (0, 0.004)], face, n=64, mx=mx)
    ang = lambda u: math.radians(220 - 260 * u)  # noqa: E731
    for i in range(51):
        a, big = ang(i / 50), i % 5 == 0
        k.box((0.017 if big else 0.009, 0.0026 if big else 0.0012, 0.0006), (0, 0, 0), ink, mx=mx @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r - 0.013 if big else r - 0.009, 0, 0.0048)))
    k.ob(f"{name}_case")
    for i in range(0, 11, 2):
        a = ang(i / 10)
        BP.lettering(str(i), ink, (x + 0.070 * math.cos(a), y - 0.0052, z0 + 0.070 * math.sin(a)), 0.024)
    hand = Kit().add([(-0.022, -0.0032, 0), (-0.022, 0.0032, 0), (0.086, 0.0008, 0), (0.086, -0.0008, 0)], [(0, 3, 2, 1)], hot, False).lathe([(0.010, 0), (0.010, 0.004), (0, 0.005)], case, n=24).ob(f"{name}_hand")
    S.move(hand, lambda g: mx @ Matrix.Translation((0, 0, 0.0085)) @ Matrix.Rotation(ang(value(g)), 4, "Z"))
    top = Kit().add([(0.082, -0.005, 0), (0.098, 0.0, 0), (0.082, 0.005, 0)], [(0, 1, 2)], mark, False).ob(f"{name}_peak")
    S.move(top, lambda g: mx @ Matrix.Translation((0, 0, 0.0065)) @ Matrix.Rotation(ang(peak(g)), 4, "Z"))


def hits(hit):
    """Hai ống chạm nước cùng lúc. Trả về đồng hồ, mũi từng ống, độ nén lò xo, lực 0..1."""
    t = W.slow([(hit - 30, -0.10), (hit, 0.0), (hit + 40, 0.050), (hit + 85, 0.13)])
    z = lambda g, _i=0: LEVEL - (2.4 * t(g) if t(g) < 0 else 0.155 * (1 - math.exp(-t(g) / 0.060)))  # noqa: E731
    sq = lambda g: 0.0 if t(g) <= 0 else 0.028 * math.exp(-t(g) / 0.05) * (1 - math.cos(math.tau * min(3.0, t(g) / 0.034))) / 1.35  # noqa: E731
    hard = lambda s: 0.0 if s <= 0 else 0.60 * (s / 0.010) * math.exp(1 - s / 0.010)  # noqa: E731
    soft_ = lambda s: 0.0 if s <= 0 else 0.36 * (s / 0.010) * math.exp(1 - s / 0.010) + 0.78 * math.exp(-((s - 0.031) / 0.008) ** 2) + 0.20 * math.exp(-((s - 0.064) / 0.010) ** 2)  # noqa: E731
    return t, z, sq, (lambda g: hard(t(g))), (lambda g: soft_(t(g)))


def held(fn, a, g):
    return max(fn(q) for q in np.arange(a, max(a, g) + 0.5, 1.0))


def c13(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    hit = f("took") - 4
    t, z, sq, hard, soft_ = hits(hit)
    S.track("gauges", lambda _g: Vector((0, CY, 1.62)))
    if S.ghost:
        return
    desk(S, 1.5)
    k = Kit()
    frame(k, (-0.20, 0.20), 2.05)
    panel(k, (-1.05, -0.10, 1.40), (0, CY, 1.05))
    al = col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0)
    for x in (-0.20, 0.20):
        k.box((0.05, 0.02, 0.24), (x, CY + 0.105, 1.78), al, 0.003)
    k.ob("bench_rig")
    shifted(S, -0.20, lambda: slug(S, "hard", z, None, spring=False))
    shifted(S, 0.20, lambda: slug(S, "soft", z, sq))
    glass_tank(S, pool_h((-0.20, 0.20), z, lambda g, _i: t(g)))
    mats = (W.spray_mat(), W.drop_mat())
    dip(S, 0, -0.20, hit, z, t, speed=2.3, seed=3, mats=mats)
    dip(S, 1, 0.20, hit, z, t, speed=2.9, seed=11, mats=mats)
    a = S.film[0]
    a = min(a, hit - 2)
    ph, ps = {g: held(hard, a, g) for g in S.film}, {g: held(soft_, a, g) for g in S.film}
    gauge(S, -0.20, 1.72, lambda g: ph[g], lambda g: ph[g], "g_hard")
    gauge(S, 0.20, 1.72, lambda g: ps[g], lambda g: ps[g], "g_soft")
    lab_light()


# ================================================================ C14: lò xo nén rồi bật
def c14(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    hit = f("nose") - 2
    t = W.slow([(hit - 10, -0.010), (hit, 0.0), (f("bounced"), 0.017), (f("bounce"), 0.034), (f("slap"), 0.052), (f(1.0) + 3, 0.075)])
    z = lambda g, _i=0: LEVEL - (2.4 * t(g) if t(g) < 0 else 0.085 * (1 - math.exp(-t(g) / 0.030)))  # noqa: E731
    sq = lambda g: 0.0 if t(g) <= 0 else 0.030 * math.exp(-t(g) / 0.07) * (1 - math.cos(math.tau * t(g) / 0.034)) / 1.6  # noqa: E731
    S.track("nose", lambda g: Vector((0, CY, LEVEL + 0.045)))
    if S.ghost:
        return
    desk(S, 1.5)
    k = Kit()
    frame(k, (0.0,))
    panel(k, (-0.95, -0.10, 1.30), (0, CY, 1.05))
    k.ob("bench_rig")
    shifted(S, 0.0, lambda: slug(S, "soft", z, sq))
    glass_tank(S, pool_h((0.0,), z, lambda g, _i: t(g)))
    dip(S, 0, 0.0, hit, z, t, speed=2.5, n=900, mats=(W.spray_mat(), W.drop_mat()))
    lab_light()
    P.soft((0.35, -0.35, 1.25), (0, CY, LEVEL + 0.05), 3.5, (1.0, 0.95, 0.9), 0.25).visible_glossy = True


# ================================================================ C10: da bụng bị ép cùng một lúc
def c10(S):
    """Khối mô bụng cắt đứng (1 đơn vị ≈ 1 cm): mặt da úp xuống nước, trên nó là trung bì, mỡ, cơ."""
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    hit = f("slapped")
    S.track("skin", lambda _g: Vector((0, 0, 0.3)))
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.050, 0.075), 0.0)
    squash = lambda g: 0.0 if g < hit else 0.20 * math.exp(-(g - hit) / 34) * math.sin(min(math.pi / 2, (g - hit) / 5 * math.pi / 2)) + 0.05 * W.s1(g, hit, hit + 20)  # noqa: E731
    top = 1.3                                                                      # mốc nén ở giữa khối mỡ: mặt da lõm lên, lớp cơ võng xuống
    press = lambda g: Matrix.Translation((0, 0, top)) @ Matrix.Diagonal((1 + 0.10 * squash(g), 1, 1 - squash(g), 1)) @ Matrix.Translation((0, 0, -top))  # noqa: E731
    hold = []
    wide, back = 2.7, 1.6
    xs = np.linspace(-wide, wide, 260)
    lump = lambda x, y: 0.030 * np.sin(5.1 * x + 1.0) * np.cos(3.7 * y) + 0.020 * np.sin(11.3 * x + 2 * y) + 0.012 * np.sin(23 * x - 5 * y)  # noqa: E731
    skin = R.flesh(Q.tagged("epi"), (0.52, 0.27, 0.17), (0.74, 0.44, 0.31), scale=9, bump=0.30, dist=0.010, rough=0.40, wet=0.55, sss=0.5, sss_scale=0.05)
    derm = R.flesh(Q.tagged("dermis"), (0.60, 0.20, 0.16), (0.90, 0.50, 0.42), fiber=(1, 0, 0), scale=5, bump=0.45, dist=0.014, rough=0.36, wet=0.65, sss=0.6, sss_scale=0.06)
    fatm = R.flesh(Q.tagged("fat"), (0.72, 0.42, 0.10), (0.98, 0.74, 0.30), scale=7, bump=0.10, dist=0.01, rough=0.24, wet=0.85, sss=0.7, sss_scale=0.10, radius=(1, 0.6, 0.2))
    band = lambda z0, z1, n=7: np.array([[(x, 0.0, z0(x) + (z1(x) - z0(x)) * u) for x in xs] for u in np.linspace(0, 1, n)])  # noqa: E731
    out = lambda x: lump(x, 0.0)  # noqa: E731
    inn = lambda x: 0.13 + lump(x, 0.0) * 0.6 + 0.030 * np.sin(9 * x)  # noqa: E731
    deep = lambda x: 0.78 + 0.07 * np.sin(2.3 * x) + 0.03 * np.sin(7 * x)  # noqa: E731
    ys = np.linspace(0, back, 60)
    hold.append(Kit().grid(band(out, inn), skin).grid([[(x, y, float(lump(x, y))) for x in xs] for y in ys], skin).ob("epidermis"))
    hold.append(Kit().grid(band(inn, deep, 14) + np.array([0, 0.004, 0]), derm).ob("dermis"))
    rnd, lob = R.rng(5), []
    for i in range(13):                                                            # tiểu thuỳ mỡ xếp sát nhau
        for j in range(5):
            for q in range(2):
                x, z, r = -wide + 0.44 * i + 0.22 * (j % 2) + rnd.uniform(-0.05, 0.05), 1.00 + 0.36 * j + rnd.uniform(-0.05, 0.05), rnd.uniform(0.22, 0.28)
                lob.append(((x, 0.16 + 0.42 * q + rnd.uniform(-0.04, 0.05), z + 0.04 * math.sin(2.3 * x)), r))
    hold.append(R.dots("lobules", lob, fatm, seg=4))
    mus = R.flesh(Q.tagged("abs"), (0.26, 0.018, 0.016), (0.62, 0.12, 0.09), fiber=(1, 0, 0), scale=7, bump=0.5, dist=0.02, rough=0.34, wet=0.7, sss=0.4, sss_scale=0.05)
    hold.append(Kit().grid(band(lambda x: 2.62 + 0.06 * np.sin(2.1 * x + 1), lambda x: 4.6 + 0 * x, 24) + np.array([0, 0.02, 0]), mus).ob("abs"))
    web = R.flesh(Q.tagged("septa"), (0.66, 0.40, 0.34), (0.92, 0.72, 0.64), scale=30, bump=0.3, dist=0.004, wet=0.7, sss=0.4, sss_scale=0.02)
    hold.append(Kit().box((2 * wide, 0.05, 2.2), (0, 0.36, 1.75), web).ob("septa"))
    vess, vein = R.solid(Q.tagged("artery"), (0.60, 0.025, 0.020), rough=0.28, coat=0.6), R.solid(Q.tagged("vein"), (0.16, 0.06, 0.20), rough=0.28, coat=0.6)
    k = Kit()
    for i in range(12):                                                            # quai mao mạch trong nhú bì
        x = -2.5 + 0.45 * i + rnd.uniform(-0.06, 0.06)
        k.tube([(x - 0.05, -0.006, 0.62), (x - 0.045, -0.02, 0.36), (x, -0.03, 0.22), (x + 0.045, -0.02, 0.36), (x + 0.05, -0.006, 0.62)], 0.012, vess, n=8, res=6)
    for m, z, r in ((vess, 0.70, 0.034), (vein, 0.80, 0.044)):
        k.tube([(x, -0.004 - 0.012 * math.sin(3 * x), z + 0.05 * math.sin(2.1 * x + z * 9)) for x in np.linspace(-wide, wide, 60)], r, m, n=10)
    hold.append(k.ob("vessels"))
    flash = lambda g: 0.0 if g < hit else 9.0 * math.exp(-((g - f("same") + 2) / 16) ** 2) + 5.0 * W.s1(g, hit, hit + 5) * math.exp(-(g - hit) / 40)  # noqa: E731
    nm = BK.nerve_mat(S, "ends", beat=lambda g: 0.02 + max(0.0, g - hit) / 24, amp=flash, spread=0.9, tail=5.0)
    rows = []
    for i in range(11):                                                            # mỗi cụm: thân đi lên lớp mỡ, năm nhánh toả sát biểu bì
        x = -2.45 + 0.49 * i + rnd.uniform(-0.05, 0.05)
        root = Vector((x, -0.055, 0.60))
        for j in range(5):
            dx = (j - 2) * 0.095 + rnd.uniform(-0.015, 0.015)
            tip = Vector((x + dx, -0.040, 0.155 + rnd.uniform(-0.01, 0.03)))
            rows.append(([root, root + Vector((dx * 0.35, -0.012, -0.12)), root + Vector((dx * 0.85, -0.016, -0.24)), tip + Vector((0.01, 0, 0.09)), tip], 0.017, 0.45, 0))
        rows.append(([Vector((x + 0.12, -0.05, 1.10)), Vector((x + 0.05, -0.065, 0.90)), Vector((x + 0.01, -0.062, 0.74)), root], 0.030, 0.80, 0))
    hold.append(BK.nerves("ends", [r for r in rows if r[1] < 0.02], nm))
    hold.append(BK.nerves("stems", [r for r in rows if r[1] >= 0.02], nm, tips=False))
    trunk_, _c = BK.cable("trunk", [(x, -0.03, 1.13 + 0.05 * math.sin(1.7 * x)) for x in np.linspace(-wide, wide, 24)], 0.062, nm, u0=0.9, u1=1.4, n=140)
    hold.append(trunk_)
    for ob in hold:
        S.move(ob, press, scale=True)
    level = lambda g: -1.25 + 1.25 * W.s1(g, f(0.0) - 6, hit) ** 1.6 if g < hit else 0.0  # noqa: E731

    def h(X, Y, g):                                                                # nước dâng tới, áp phẳng cả mặt da cùng một lúc
        z = level(g) + (0.05 * np.sin(2.2 * X + g * 0.09) + 0.03 * np.sin(5 * X - g * 0.13 + 2 * Y)) * (1 - W.s1(g, hit - 14, hit))
        under = lump(X, Y) * (1 - squash(g)) + top * squash(g)
        return np.minimum(z + (top * squash(g) if g >= hit else 0) + (0.02 if g >= hit else 0), under - 0.004)
    W.pond(S, "slab", np.linspace(-5, 5, 220), np.linspace(-0.12, 4, 70), h, W.surface(S, "slab", (0.62, 0.92, 1.0), ripple=0.10, scale=1.4))
    face = np.linspace(-5, 5, 120)
    W.calm_water(W.morph(S, "slab_face", lambda g: np.stack([np.concatenate([face, face]), np.full(240, -0.12), np.concatenate([np.full(120, -4.0), np.asarray(h(face, np.full(120, -0.12), g))])], 1), W.grid_faces(2, 120)[:, ::-1], W.surface(S, "slab_pane", (0.62, 0.92, 1.0), ripple=0.0)))
    Kit().grid([[(x, 5.0, z) for x in (-9, 9)] for z in (-5, 0.0)], col("deep_blue", (0.010, 0.16, 0.24), glow=0.35)).ob("deep_blue")
    rn = np.random.RandomState(7)
    n = 700
    p0 = np.stack([rn.uniform(-2.8, 2.8, n), rn.uniform(-0.5, 1.0, n), 0 * rn.uniform(0, 1, n)], 1)
    v, size = rn.normal(0, 0.05, (n, 3)) * (1, 1, 0) + np.stack([0 * p0[:, 0], 0 * p0[:, 0], -rn.uniform(0.01, 0.07, n)], 1), rn.uniform(0, 1, n) ** 2.4 * 0.040 + 0.006

    def fizz(g):                                                                   # khí kẹt dưới da vỡ thành bọt
        s = max(0.0, g - hit)
        p = p0 + v * (12 * (1 - math.exp(-s / 12)))
        p[:, 2] += top * squash(g) - 0.03
        return p, size * float(W.s1(s, 0, 3))
    W.beads(S, "fizz", fizz, W.bubble_mat(), sub=3)
    for q in (BK.lamp((-2.6, -3.4, 2.8), (0, 0, 0.6), 190, (1.0, 0.90, 0.78), 1.6), BK.lamp((2.8, -2.4, 0.4), (0, 0, 0.4), 90, (0.62, 0.86, 1.0), 1.4), BK.lamp((0, 1.5, -2.6), (0, 0, 0), 120, (0.45, 0.85, 1.0), 2.4)):
        q.visible_transmission = q.visible_glossy = False                          # đèn không hiện thành ô trắng trong nước
    S.far, S.unit = 60.0, 1.0


STAGES = {"weigh": c08, "droplab": c12, "pair": c13, "spring": c14, "skin": c10}
