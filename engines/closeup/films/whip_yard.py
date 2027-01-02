"""Sân trại của phim `whip`: người, mũ cao bồi, đất bụi, hàng rào gỗ chẻ, chuồng đỏ, ngựa, chim đậu rào."""
import math

import beats
import bpy
import mouse_wild
import moves
import numpy as np
import places_kit as P
import props as Q
import whip_kit as W
from mathutils import Matrix, Vector
from props import Kit, col, grain

COW = {"build": "man", "skin": "#c08a63", "hair": "#2a1a10", "hairdo": "short", "beard": True, "top": "shirt_rolled:#c3b08c", "bottom": "jeans:#2b3a52", "belt": True, "shoes": "boots:#5a3820", "face": 2}
GIRL = {"build": "kid", "skin": "#d9a37f", "hair": "#6a3d1e", "hairdo": "ponytail", "top": "shirt_rolled:#2f7f7a", "bottom": "jeans:#31435c", "shoes": "boots:#6b4427"}
KID = 0.72
NOON, DUSK = (-58, 38), (-48, 10)
RAILS = (0.40, 0.74, 1.05)                                                         # mặt trên của ba thanh rào


def hat(S, who, color=(0.20, 0.135, 0.080), size=1.0, name="hat"):
    """Mũ cao bồi nỉ: chóp lõm giữa, hai má bóp vào, vành cong lên hai bên. Dựng ở toạ độ dáng gốc rồi gắn vào đầu."""
    k, felt, band = Kit(), grain("felt_hat", tuple(c * 0.72 for c in color), color, scale=420, bump=0.35, dist=0.0006, rough=0.95), col("hat_band", (0.030, 0.016, 0.010), rough=0.5)
    c0, n = Vector((0, -0.078, 1.588)), 72
    a = np.linspace(0, math.tau, n, endpoint=False)
    ring = lambda rx, ry, z, dip=0.0: [(c0.x + rx * math.cos(t), c0.y + ry * math.sin(t), c0.z + z + dip * abs(math.cos(t)) ** 2.2 + (0.022 * max(0.0, -math.sin(t)) ** 3 * (-1) if dip else 0)) for t in a]  # noqa: E731
    brim = []
    for u in np.linspace(1, 0, 12):                                                # mặt trên của vành, từ mép vào
        brim.append(ring(0.096 + 0.088 * u, 0.116 + 0.088 * u, 0.004 + 0.002 * u, 0.060 * u ** 1.6))
    wall = [ring(0.0955, 0.1155, 0.010), ring(0.0935, 0.1135, 0.040), ring(0.088, 0.110, 0.080)]
    for z, kx, ky in ((0.104, 0.90, 0.95), (0.117, 0.80, 0.88), (0.119, 0.66, 0.77), (0.108, 0.48, 0.60), (0.094, 0.28, 0.42), (0.088, 0.02, 0.10)):
        row = []
        for t in a:
            pinch = 1 - 0.16 * max(0.0, -math.sin(t)) ** 2 * abs(math.cos(t)) * 2
            row.append((c0.x + 0.088 * kx * math.cos(t) * pinch, c0.y + 0.110 * ky * math.sin(t), c0.z + z + 0.010 * math.sin(t) * 0.6))
        wall.append(row)
    under = [[(x, y, z - 0.0035) for x, y, z in r] for r in reversed(brim)]
    k.grid([*under, *brim, *wall], felt, wrap=True)
    k.grid([ring(0.0965, 0.1165, 0.008), ring(0.0980, 0.1180, 0.011), ring(0.0970, 0.1168, 0.026), ring(0.0945, 0.1145, 0.030)], band, wrap=True)
    ob = k.ob(f"{name}_{who}")
    mid = Matrix.Translation(c0) @ Matrix.Rotation(-0.10, 4, "X") @ Matrix.Scale(size, 4) @ Matrix.Translation(-c0)
    S.move(ob, lambda g: S.bone(who, "head", g) @ mid, scale=True)
    return ob


def rail_mat():
    return grain("split_cedar", (0.115, 0.085, 0.062), (0.34, 0.275, 0.215), scale=5, axis=(0.5, 9, 9), bump=0.9, dist=0.006, rough=0.88)


def fence(x0=-9.8, x1=9.8, y=3.1, step=2.8, name="rails"):
    """Rào gỗ chẻ ba thanh: cọc lệch, thanh hơi võng, nứt dọc thớ."""
    k, m, rnd = Kit(), rail_mat(), np.random.default_rng(4)
    post = grain("split_post", (0.10, 0.075, 0.055), (0.30, 0.24, 0.185), scale=5, axis=(9, 9, 0.5), bump=0.9, dist=0.006, rough=0.9)
    xs = np.arange(x0, x1 + 0.01, step)
    for x in xs:
        t = rnd.normal(0, 0.012, 2)
        k.tube([(x, y, -0.1), (x + t[0], y + t[1], 0.6), (x + 2 * t[0], y + 2 * t[1], 1.24)], 0.075, post, n=7, radii=[1.06, 1.0, 0.92], res=3)
    for i, x in enumerate(xs[:-1]):
        for j, z in enumerate(RAILS):
            s = rnd.normal(0, 0.008, 4)
            r = 0.045 if j < 2 else 0.050
            k.tube([(x - 0.10, y + 0.02 * (-1) ** i, z - r), (x + step * 0.5, y + s[1], z - r + s[2] * 0.5), (x + step + 0.10, y + 0.02 * (-1) ** i, z - r)], r, m, n=7, radii=[0.72, 1.0, 0.78], res=6)
    return k.ob(name)


def barn(at=(-7.5, 25, 0), yaw=0.45):
    """Chuồng gỗ đỏ, viền trắng, cửa lùa chữ X, mái tôn."""
    k, red, white = Kit(), grain("barn_red", (0.17, 0.028, 0.020), (0.30, 0.060, 0.040), scale=3, axis=(8, 8, 0.4), bump=0.5, dist=0.010, rough=0.85), col("barn_trim", (0.62, 0.60, 0.55), rough=0.6)
    roof = grain("barn_tin", (0.11, 0.105, 0.10), (0.24, 0.21, 0.19), scale=2, axis=(8, 0.3, 0.3), bump=0.4, dist=0.02, rough=0.55, metal=0.4)
    k.box((8, 11, 4.4), (0, 0, 2.2), red).add([(-4, -5.5, 4.4), (4, -5.5, 4.4), (0, -5.5, 7.4), (-4, 5.5, 4.4), (4, 5.5, 4.4), (0, 5.5, 7.4)], [(0, 1, 2), (4, 3, 5)], red, False)
    for s in (-1, 1):
        k.box((5.4, 12, 0.12), (s * 2.2, 0, 5.85), roof, 0, (0, s * 0.644, 0)).box((0.16, 0.1, 4.4), (s * 3.9, -5.55, 2.2), white).tube([(s * 1.35, -5.62, 0.1), (0, -5.62, 1.55), (s * 1.35, -5.62, 3.0)], 0.055, white, n=4)
    k.box((2.9, 0.1, 3.2), (0, -5.52, 1.6), white).box((2.7, 0.12, 3.0), (0, -5.535, 1.55), red).box((0.9, 0.1, 0.9), (0, -5.56, 5.4), white).box((0.7, 0.12, 0.7), (0, -5.57, 5.4), col("loft_dark", (0.02, 0.015, 0.012), rough=0.9))
    ob = k.ob("barn", None, at)
    ob.rotation_euler = (0, 0, yaw)
    return ob


def dirt(name="yard_dirt"):
    return grain(name, (0.215, 0.135, 0.078), (0.43, 0.300, 0.185), scale=7, bump=0.9, dist=0.012, rough=0.97)


def ground_z(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    far = np.clip((np.hypot(x, y) - 14) / 60, 0, 1)
    return 0.030 * (P.fbm(x * 0.9, y * 0.9, 12, 4) - 0.62) + 0.012 * (P.fbm(x * 6, y * 6, 13, 3) - 0.6) + 2.4 * far * (P.fbm(x * 0.02, y * 0.02, 5, 3) - 0.4)


def yard(S, time="noon", *, fine=0.05, rail=3.1, look=(0, 0, 1.2), fill=70, tufts=True):
    """Sân trại: đất bụi có vết bánh xe, cỏ khô dọc rào, chuồng đỏ, hàng cây, đồi khô xa."""
    dusk = time == "dusk"
    P.begin(S, far=3000.0, exposure=0.45 if dusk else 0.50)
    sun = DUSK if dusk else NOON
    P.dome(S, sun=sun, nishita=0.10, air=(0.80, 0.54, 0.42) if dusk else (0.74, 0.76, 0.78), sunny=(3.0, 1.5, 0.62) if dusk else (1.8, 1.45, 1.1), clouds=0.40, lit=(1.8, 1.0, 0.66) if dusk else (1.25, 1.18, 1.08), shade=(0.54, 0.40, 0.46) if dusk else (0.58, 0.62, 0.68))
    P.sunlight(sun, 4.2 if dusk else 4.8, (1.0, 0.52, 0.25) if dusk else (1.0, 0.88, 0.70), 0.7)
    xs, ys = P.spread(5.0, fine, 420, 1.11), P.spread(6.0, fine, 420, 1.11)
    X, Y = np.meshgrid(xs, ys)
    P.field("yard", xs, ys, ground_z(X, Y), dirt())
    fence(y=rail)
    barn()
    straw = ((0.24, 0.165, 0.062), (0.52, 0.40, 0.19))
    if tufts:
        P.grass(S, "dry_grass", (-10, 10, rail - 0.35, rail + 9), 46, 0.17, lambda x, y: (np.abs(y - rail) < 0.30) | (y > rail + 0.5), straw, 9, (0, rail), lambda x, y: ground_z(x, y), wind=7)
    k, hay = Kit(), grain("hay", (0.30, 0.20, 0.07), (0.60, 0.44, 0.18), scale=26, axis=(1, 0.15, 1), bump=1.0, dist=0.03, rough=1.0)
    for i, (x, y, z, r) in enumerate(((3.9, 8.6, 0.25, 0.2), (4.9, 8.8, 0.25, -0.1), (4.4, 8.7, 0.75, 0.1), (-7.6, 11.0, 0.25, 0.5))):
        k.box((1.0, 0.5, 0.5), (x, y, z), hay, 0.05, (0, 0, r + 0.01 * i))
    k.ob("bales")
    rnd = np.random.default_rng(7)
    P.trees(S, "line", [(x, y, -0.1, float(rnd.uniform(0, 6)), float(rnd.uniform(0.9, 1.3))) for x, y in ((9, 52), (17, 60), (26, 55), (4, 66), (-4, 70), (36, 62), (46, 58), (-26, 72), (56, 70))], "oak", variants=2)
    hill = P.lawn_mat("dry_hill", (0.16, 0.115, 0.050), (0.34, 0.25, 0.115), 0.1)
    P.hills("hills", hill, y=420, height=70, width=2200, seed=8, scale=0.004, depth=300)
    P.haze(S, 22, 330 if not dusk else 240)
    P.soft((2.4, -4.2, 2.4), look, fill, (1.0, 0.90, 0.80) if not dusk else (1.0, 0.74, 0.55), 2.6)
    P.dust(S, (7, 6, 2.6), 200, (0.10, 0.02, 0.03), (0, 0.6, 1.2), 0.0018, (1.0, 0.82, 0.60), 0.8)


# ================================================================ người vung roi
def swing(m, line, path, fore, *, lean=1.0):
    """Tay phải vung roi theo `path` [(khung, điểm nắm trong hệ người)], cổ tay xoay theo cán; thân dồn lực: hông đi trước, ngực theo, rồi tay."""
    fs, ps = [q[0] for q in path], np.array([q[1] for q in path], float)
    way, aimed = [Q.pchip(fs, ps[:, i]) for i in range(3)], [Q.pchip([q[0] for q in fore], [q[1][i] for q in fore]) for i in range(3)]
    clip = lambda g, rows: min(max(g, rows[0]), rows[-1])  # noqa: E731
    near = lambda g: Vector([float(w(clip(g, fs))) for w in way])  # noqa: E731
    dirs = lambda g: Vector([float(w(clip(g, [q[0] for q in fore]))) for w in aimed])  # noqa: E731
    push = lambda g, n: (near(g + n).y - ps[:, 1].mean()) * lean  # noqa: E731       tay ra trước = số âm
    m = m.plus({"+pelr": lambda g: (1.0, (-4 * push(g, 5), 20 * push(g, 5), 0.0)), "+ch": lambda g: (1.0, (-9 * push(g, 2), 26 * push(g, 2), 0.0)), "+pel": lambda g: (1.0, (0.0, 0.10 * push(g, 6), -0.02 * abs(push(g, 4))))})
    had, hap = W.clasp(line, m["root"], dirs)                                     # nhịp tay: các mốc trong path đã có lấy đà; hông, ngực, tay đi lệch nhau 2–5 khung
    return m.but("R", **moves.hand_on(lambda g: m["root"](g) @ near(g), "R", had=had, hap=hap, root=m["root"], body=m.pose, curl=0.97, out=0.55))


def palm(S, who, q, g, size=1.0):
    """Tâm nắm tay; người nhỏ thì bàn tay cũng nhỏ theo."""
    import hammer_kit as H  # noqa: PLC0415
    at, wr = H.fist(S, who, q, g).translation, S.bone(who, f"hand{q}", g) @ H.J[f"wr{q}"]
    return wr + (at - wr) * size


def held(S, who, line, *, q="R", size=1.0):
    """Sau khi người đã dựng: roi bám đúng chỗ nắm tay thật."""
    line.hand = lambda g: palm(S, who, q, g, size)
    line.at.cache_clear()
    return line


# ================================================================ chim và ngựa
def birds(S, spots, go, *, seed=3, size=1.0, toward=(0.6, 0.35, 0.75)):
    """Bồ câu rừng đậu trên rào: giật mình, khuỵu chân rồi bật lên, vỗ cánh tản ra. go = khung giật mình (con sau trễ hơn con trước)."""
    rnd = np.random.default_rng(seed)
    body, wing, beak = grain("dove_body", (0.25, 0.21, 0.19), (0.50, 0.43, 0.38), scale=60, bump=0.3, dist=0.001, rough=0.85), grain("dove_wing", (0.15, 0.13, 0.125), (0.42, 0.37, 0.33), scale=30, axis=(1, 6, 1), bump=0.3, dist=0.001, rough=0.85), col("dove_beak", (0.05, 0.04, 0.04), rough=0.5)
    for i, (x, y, z, yaw) in enumerate(spots):
        k = Kit().lathe([(0.0, -0.155), (0.020, -0.145), (0.026, -0.125), (0.027, -0.108), (0.030, -0.090), (0.050, -0.045), (0.056, 0.0), (0.046, 0.055), (0.026, 0.100), (0.020, 0.13), (0.0, 0.135)], body, (0, 0, 0), "Y", 22)
        k.box((0.052, 0.13, 0.006), (0, 0.17, 0.004), wing, 0.002).tube([(0, -0.150, 0.0), (0, -0.172, -0.006)], 0.005, beak, n=6, radii=[1, 0.3])
        for s in (-1, 1):
            k.ball((s * 0.021, -0.132, 0.010), 0.0042, beak, 10)
        b = k.ob(f"dove{i}")
        t0, v = go + 1.5 * i + rnd.uniform(0, 3), Vector((toward[0] * (1 if x > 0.2 else -1) + rnd.normal(0, 0.25), toward[1] + rnd.normal(0, 0.25), toward[2] + rnd.uniform(0, 0.35)))
        turn_to, hz = math.atan2(v.x, -v.y), rnd.uniform(0.95, 1.2)

        def at(g, x=x, y=y, z=z, yaw=yaw, t0=t0, v=v, turn_to=turn_to, i=i):
            t = (g - t0) / 30
            if t <= 0:
                crouch = 0.018 * beats.ease((g - t0 + 4) / 4)
                return Matrix.Translation((x, y, z + 0.058 * size - crouch)) @ Matrix.Rotation(yaw + 0.25 * math.sin(g * 0.05 + 2 * i), 4, "Z") @ Matrix.Rotation(0.42, 4, "X") @ Matrix.Scale(size, 4)
            u = t + 0.0
            p = Vector((x, y, z + 0.058)) + v * (1.1 * u + 2.2 * u * u) + Vector((0, 0, 0.9 * u * math.exp(-2 * u)))
            e = beats.ease(t / 0.35)
            return Matrix.Translation(p) @ Matrix.Rotation(yaw + (turn_to - yaw) * e, 4, "Z") @ Matrix.Rotation(0.42 + 0.35 * e - 0.5 * beats.ease((t - 0.3) / 0.6), 4, "X") @ Matrix.Scale(size, 4)
        S.move(b, at, scale=True)
        for s in (-1, 1):
            w = Kit().grid([[(s * a, (-0.050 + 0.02 * a / 0.3) + c * (0.115 - 0.055 * (a / 0.30) ** 2), 0.006 * math.sin(math.pi * c)) for c in np.linspace(0, 1, 6)] for a in np.linspace(0.0, 0.30, 12)], wing).ob(f"dove{i}_wing{s}")
            w.modifiers.new("thick", "SOLIDIFY").thickness = 0.004

            def flap(g, at=at, s=s, t0=t0, hz=hz):
                t = (g - t0) / 30
                e = beats.ease((t + 0.02) / 0.10) if t > -0.02 else 0.0
                up = math.sin(t * math.tau * 6.0 * hz)
                fold = Matrix.Rotation(-s * 1.45 * (1 - e), 4, "Z") @ Matrix.Rotation(s * 0.9 * (1 - e), 4, "Y")
                return at(g) @ Matrix.Translation((s * 0.036, -0.030, 0.026)) @ Matrix.Rotation(-s * (0.25 + 0.95 * up) * e, 4, "Y") @ fold @ Matrix.Scale(1 - 0.35 * (1 - e), 4)
            S.move(w, flap, scale=True)


def steed(S, at, yaw, neck, *, shift=None, name="horse"):
    """Ngựa hồng đứng bên rào. neck(khung) → (cúi, quay, gật); shift(khung) = thân dời (giật mình lùi lại), chân nhấc theo."""
    base = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    off = shift or (lambda _g: Vector())

    def body(g):
        return base @ Matrix.Translation(off(g) + Vector((0, 0, 0.004 * math.sin(g * 0.09)))) @ Matrix.Rotation(0.006 * math.sin(g * 0.05), 4, "Y")

    def feet(g, q):
        s, fr = mouse_wild.FEET[q]
        x, y, z = mouse_wild.LEG[fr][4]
        late = off(g - (2 if fr else 5))
        lift = 0.05 * min(1.0, 30 * (off(g - 1) - off(g - 4)).length) * (1 if q in ("FR", "HL") else 0.5)
        return base @ Vector((s * x + late.x, y + late.y, z + lift)), 0.0
    return mouse_wild.horse(S, body, feet, neck, name)


_ = bpy
