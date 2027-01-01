"""Phim `mosquito` — các cảnh trên mặt da (1 đơn vị = 1 mm)."""
import math

import bpy
import clips_pov as V
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from mosquito_kit import BITE, aimed, base, bug, chitin, cord, ground, lerp, me, planet, st

BX, BY = BITE


def _lane(cx, wide):
    return lambda x, y: np.abs(x - cx(y)) < wide


def fly(S):
    """Bay thấp trên "hành tinh" lúc bình minh. Cuối phim (C16) bay tới đúng chỗ và đúng tốc độ của khung đầu (C01)."""
    a, b, end = S.f("C01", 0), S.f("C16", 0), S.f("C16", 1) + 1
    speed = 0.30
    cx = lambda y: 2.6 * np.sin((y + 14) / 11)

    def at(g):
        y = -13.0 + speed * (g - a if g < b else g - end)                          # hai đoạn nối thành một đường bay: hết phim là về khung đầu
        lift = 0.0 if g < b else 5.0 * (1 - st(g, b, b + 60))
        x = float(cx(y))
        return Vector((x, y, float(base(np.array(x), np.array(y))) + 3.5 + lift + 0.25 * math.sin(y * 0.6)))
    S.track("fly", at)
    S.track("ahead", lambda g: (lambda p: Vector((float(cx(p.y + 9)), p.y + 9, p.z + 0.4)))(at(g)))
    if S.ghost:
        return
    planet(S, lane=_lane(cx, 2.3), hairs=2100, exposure=0.10)
    me(S, lambda g: 0.0 if g < b else 0.55 * st(g, S.f("C16", "landed") - 14, S.f("C16", "landed") + 4) * (1 - st(g, end - 12, end)))


def land(S):
    """Hạ cánh xuống giữa rừng lông: chân vươn ra, chạm da, nhìn xuống chỗ sắp đốt."""
    a, hit = S.f("C03", 0), S.f("C03", "your")

    def at(g):
        u = st(g, a - 6, hit + 2)
        x, y = lerp(-3.2, 0.0, u), lerp(1.5, 10.4, u)
        dip = 0.28 * math.exp(-(g - hit) / 5.0) * math.sin((g - hit) * 0.75) if g > hit else 0.0
        return Vector((x, y, ground(x, y) + lerp(8.5, 2.15, u) - dip))
    S.track("eye", at)
    S.track("spot", lambda _g: Vector((BX, BY, ground(BX, BY))))
    if S.ghost:
        return
    planet(S, seed=11, lane=lambda x, y: (np.abs(x + 3.2 * (1 - np.clip((y - 1.5) / 8.9, 0, 1))) < 1.7) & (y < 17), sweat=80)
    me(S, lambda g: st(g, a, hit))


def _wide(name, high=1.0):
    """Mảnh da mịn quanh chỗ đốt: lưới dày để vết lõm và mép rách rõ ở cỡ phần mười mm."""
    xs = np.linspace(-1.3, 1.3, 230)
    X, Y = np.meshgrid(xs, xs)
    r = np.hypot(X, Y)
    z = base(X + BX, Y + BY) + 0.055 + 0.050 * (P.fbm(X * 7, Y * 7, 6, 5) - 0.5) - 0.12 * np.clip(r - 0.9, 0, 1) ** 1.2
    ob = P.field(name, xs + BX, xs + BY, z, V._skin())
    pit = z - high * (0.085 * np.exp(-(r / 0.16) ** 2) + 0.06 * np.exp(-(r / 0.035) ** 2)) + high * 0.018 * np.exp(-((r - 0.10) / 0.035) ** 2)
    ob.shape_key_add(name="Basis")
    key = ob.shape_key_add(name="pit")
    key.data.foreach_set("co", np.stack([X + BX, Y + BY, pit], -1).astype(np.float32).ravel())
    key.value = 0.0
    return key


def _lancet(name, mat, *, wide=0.011, length=0.60, teeth=0, thick=0.35):
    """Lưỡi kim dẹt nhọn đầu; teeth = số răng cưa ở mép ngoài gần mũi. Gốc ở trên (z = length), mũi ở z = 0."""
    n = 700 if teeth else 60
    z = np.linspace(0, 1, n) ** 1.6 * length
    body = wide * np.clip(z / (wide * 7), 0.02, 1) ** 0.7
    saw_ = 0 * z
    if teeth:
        zone = wide * 1.55 * teeth
        ph = (z / zone * teeth) % 1.0
        saw_ = np.where((z < zone) & (z > wide * 0.8), wide * 1.25 * (1 - ph) ** 1.1, 0.0)
    out, inn, th = body + saw_, -body, body * thick
    co = np.stack([np.stack([out, 0 * z, z], 1), np.stack([body * 0.5, th, z], 1), np.stack([inn, 0 * z, z], 1), np.stack([body * 0.5, -th, z], 1)], 1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(4), indexing="ij"))
    f = np.stack([i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4], 1)
    return P.put(name, P.quads(name, co, f, mat, smooth=False))


def _mouth(S, fan, down, slide, peel):
    """Sáu mũi kim và vỏ vòi. fan 0..1 = xoè, down(g) = mm đã cắm, slide(g) = nhịp cưa -1..1, peel 0..1 = vỏ gập ra sau."""
    z0 = ground(BX, BY) + 0.055
    amber = R.flesh(Q.tagged("amber"), (0.36, 0.13, 0.035), (0.78, 0.40, 0.13), wet=0.8, rough=0.22, sss=0.5, sss_scale=0.02, scale=60, bump=0.08, dist=0.001)
    steel = R.flesh(Q.tagged("blade"), (0.52, 0.25, 0.09), (0.90, 0.58, 0.26), wet=1.0, rough=0.16, sss=0.35, sss_scale=0.01, scale=80, bump=0.05, dist=0.001)
    green = R.solid(Q.tagged("spitneedle"), (0.10, 0.62, 0.55), rough=0.2, coat=1.0, glow=0.35)
    rows = [("labrum", _lancet("labrum", amber, wide=0.021, thick=0.95), (0.0, 0.0), 0.0, 0), ("spit", _lancet("spit", green, wide=0.012, thick=0.9), (0.34, 0.40), 0.6, 0)]
    for s in (-1, 1):
        rows.append((f"saw{s}", _lancet(f"saw{s}", steel, wide=0.016, teeth=9), (0.95 * s, -0.30), 0.0 if s > 0 else math.pi, s))
        rows.append((f"hold{s}", _lancet(f"hold{s}", amber, wide=0.011), (0.52 * s, 0.12 if s > 0 else 0.42), 0.0 if s > 0 else math.pi, 0))
    for name, ob, (dx, dy), roll, s in rows:
        near = Vector((0.030 * dx, 0.030 * dy, 0))

        def put(g, dx=dx, dy=dy, roll=roll, s=s, near=near):
            k = fan(g)
            tip = Vector((BX, BY, z0 - down(g))) + near + Vector((dx * 0.155, dy * 0.13, abs(dx) * 0.035)) * k + Vector((0, 0, 0.040 * s * slide(g)))
            top = Vector((BX, BY + 0.02, z0 + 0.62 - down(g))) + near * 0.8 + Vector((0, 0, 0.040 * s * slide(g)))
            return aimed(tip, top - tip) @ Matrix.Rotation(roll, 4, "Z")
        S.move(ob, put)
        if name == "saw1":
            S.track("teeth", lambda g, put=put: put(g) @ Vector((0.0, 0, 0.06)))
    dark = chitin()[0]

    def sheath(g):
        k = peel(g)
        t = np.linspace(0, 1, 26)
        low = z0 + 0.03 - 0.4 * down(g)
        bow = np.sin(np.clip(t, 0, 1) * math.pi) * 0.23 * k
        return np.stack([BX + 0.05 * k * np.sin(t * 3), BY + 0.035 + bow + 0.05 * k * t, z0 + 0.72 - down(g) + (low + 0.02 - z0 - 0.72 + down(g)) * t], 1)
    cord(S, "sheath", sheath, 0.050, dark, taper=0.55)


def mouth(S):
    """Vỏ vòi gập ra sau, lộ ra không phải một mà sáu mũi kim, rồi xoè như bàn tay."""
    a, one, six = S.f("C05", 0), S.f("C05", "one"), S.f("C05", "six")
    S.track("tips", lambda _g: Vector((BX, BY, ground(BX, BY) + 0.20)))
    S.track("teeth", lambda _g: Vector((BX, BY, ground(BX, BY) + 0.20)))
    if S.ghost:
        return
    planet(S, seed=21, hairs=1500, sweat=90, motes=True, exposure=-0.25)
    S.unit, S.near = 0.6, 0.01
    _wide("near_skin")
    _mouth(S, lambda g: st(g, six - 9, six + 9), lambda g: -0.115 - 0.02 * math.sin(g * 0.05), lambda _g: 0.0, lambda g: st(g, a + 4, one + 4))
    R.area((BX - 0.5, BY - 1.1, ground(BX, BY) + 0.9), (BX, BY, ground(BX, BY) + 0.2), 0.055, (1.0, 0.86, 0.70), 0.5).visible_camera = False


def saw(S):
    """Hai lưỡi có răng trượt so le, cưa qua mặt da."""
    a, go = S.f("C06", 0), S.f("C06", "they")
    z0 = ground(BX, BY) + 0.055
    S.track("teeth", lambda g: Vector((BX + 0.03, BY, z0 + 0.115 - 0.13 * st(g, go - 4, go + 5))))
    S.track("cut", lambda _g: Vector((BX, BY, z0 + 0.03)))
    if S.ghost:
        return
    planet(S, seed=21, hairs=1500, sweat=90, exposure=-0.25)
    S.unit, S.near = 0.6, 0.004
    key = _wide("near_skin")
    S.value(key, "value", lambda g: st(g, go - 2, go + 14))
    beat = lambda g: math.sin((min(g, go - 4) - a) * 0.30 + max(0, g - go + 4) * 0.62) * (0.45 + 0.55 * st(g, go - 4, go + 8))
    deep = lambda g: -0.055 + 0.075 * st(g, go - 4, go + 5) + 0.11 * st(g, go + 6, S.f("C06", 1) + 10)
    _mouth(S, lambda g: 0.62 * (1 - st(g, go - 6, go + 3)), deep, beat, lambda _g: 1.0)
    R.area((BX - 0.4, BY - 0.9, z0 + 0.6), (BX, BY, z0 + 0.1), 0.045, (1.0, 0.88, 0.74), 0.4).visible_camera = False
    flake = R.solid(Q.tagged("flake"), (0.86, 0.62, 0.48), rough=0.6)
    rnd = R.rng(5)
    for q in range(16):                                                            # vụn da nhỏ bật ra theo nhịp cưa
        ob = R.ball((0, 0, 0), 0.006 * rnd.uniform(0.6, 1.5), flake, 8)
        ob.scale[2] *= 0.35
        w, t0, v = rnd.uniform(0, 6.28), go + 4 + q * 3.1, rnd.uniform(0.004, 0.010)

        def hop(g, w=w, t0=t0, v=v):
            t = max(0.0, g - t0)
            up = max(0.0, 0.012 * t - 0.0011 * t * t)
            r = 0.05 + v * min(t, 11)
            return Matrix.Translation((BX + r * math.cos(w), BY + r * math.sin(w), z0 + up - (0.05 if t <= 0 else 0.0))) @ Matrix.Rotation(t * 0.5, 4, "X") @ Matrix.Diagonal((1, 1, 0.4, 1))
        S.move(ob, hop)


def bug_drink(S):
    """Nhìn từ ngoài: con muỗi cắm vòi, bụng phồng đỏ dần tới gần gấp đôi cân nặng."""
    a, end = S.f("C09", "till"), S.f("C09", "weight")
    z = ground(BX, BY - 1.7)
    S.track("belly", lambda g: Vector((BX, BY - 1.7 - 1.7, z + 1.35)))
    S.track("bug", lambda g: Vector((BX, BY - 1.7, z + 1.6)))
    if S.ghost:
        return
    planet(S, seed=31, hairs=1500, lane=lambda x, y: (np.hypot(x - BX, y - BY + 2.5) < 4.2) | ((x > 0) & (x < 13) & (np.abs(y - 11 + x * 0.35) < 2.6)), sweat=50, exposure=-0.20)
    full = lambda g: 0.10 + 0.90 * st(g, a - 6, end + 4)
    bug(S, full=full, flap=lambda _g: 0.0, root=lambda g: Matrix.Translation((BX, BY - 1.7, z + 0.04 * math.sin(g * 0.35))) @ Matrix.Rotation(math.radians(-1.5 * math.sin(g * 0.22)), 4, "X"))


def takeoff(S):
    """Mắt mình: chân rời mặt da rất nhẹ, bay lùi lên khỏi rừng lông."""
    a, end = S.f("C10", 0), S.f("C10", "they")

    def at(g):
        u = st(g, a + 2, end + 26)
        x, y = lerp(0.0, 2.4, u), lerp(10.6, 4.5, u)
        return Vector((x, y, ground(x, y) + 2.1 + 9.5 * u))
    S.track("eye", at)
    S.track("spot", lambda g: Vector((BX, BY - 1.5 * st(g, a, end), ground(BX, BY))))
    if S.ghost:
        return
    planet(S, seed=11, hole=True, lane=lambda x, y: (np.abs(x - 1.2) < 2.3) & (y < 17), sweat=80)
    me(S, lambda g: 1.0 - st(g, a + 3, a + 18))


def bug_off(S):
    """Nhìn từ ngoài: bụng nặng máu, cánh nhoè thành quạt, sáu chân nhấc lên không để lại dấu."""
    a, end = S.f("C10", "they"), S.f("C10", 1)
    z = ground(BX, BY - 1.7)

    def root(g):
        t = max(0.0, g - a - 5)
        return Matrix.Translation((BX + 0.0016 * t * t, BY - 1.7 - 0.0006 * t * t, z + 0.0034 * t ** 2)) @ Matrix.Rotation(math.radians(min(12.0, 0.45 * t)), 4, "X") @ Matrix.Rotation(math.radians(1.2 * math.sin(g * 0.9)), 4, "Y")
    S.track("bug", lambda g: root(g) @ Vector((0, -0.6, 1.5)))
    if S.ghost:
        return
    planet(S, seed=31, hole=True, hairs=1500, lane=lambda x, y: (np.hypot(x - BX, y - BY + 2.5) < 4.2) | ((x > 0) & (x < 13) & (np.abs(y - 11 + x * 0.35) < 2.6)), sweat=50, exposure=-0.20)
    bug(S, full=lambda _g: 1.0, flap=lambda _g: 1.0, root=root, tuck=lambda g: st(g, a + 4, end + 6))


def gone(S):
    """Bàn tay đã nhấc: nắng trở lại, một chiếc cánh rơi lả tả, còn lỗ kim nhỏ xíu."""
    a, dive = S.f("C12", 0), S.f("C12", "but")
    z = ground(BX, BY)
    S.track("hole", lambda _g: Vector((BX, BY, z)))
    S.track("eye", lambda g: Vector((BX + lerp(2.6, 0.05, st(g, a + 6, dive + 8)), BY - lerp(6.5, 0.35, st(g, a + 6, dive + 8)), z + lerp(4.2, 0.9, st(g, a + 6, dive + 8)))))
    if S.ghost:
        return
    planet(S, seed=11, hole=True, lane=lambda x, y: (np.abs(x - 1.5) < 2.4) & (y < 17), sweat=60)
    for li in [q for q in bpy.data.objects if q.type == "LIGHT" and q.data.type == "SUN" and q.data.energy > 2]:
        S.value(li.data, "energy", lambda g: 5.2 * (0.06 + 0.94 * st(g, a, a + 13)))
    film_, vein = R.solid(Q.tagged("wing"), (0.85, 0.80, 0.70), rough=0.12, alpha=0.32, coat=1.0), R.solid(Q.tagged("wingvein"), (0.10, 0.065, 0.04), rough=0.5)
    t = np.linspace(0, 1, 40)
    half = 0.40 * np.sin(math.pi * t ** 0.85) ** 0.6 + 0.02
    co = np.concatenate([np.stack([half * v, 1.6 - 3.2 * t, 0.10 * np.sin(5 * t)], 1) for v in np.linspace(-1, 1, 9)])
    i, j = (q.ravel() for q in np.meshgrid(np.arange(8), np.arange(39), indexing="ij"))
    wing = P.put("fallen", P.quads("fallen", co, np.stack([i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j], 1), film_))
    ribs = [R.tube(f"rib{v}", [(half[q] * v, 1.6 - 3.2 * t[q], 0.10 * math.sin(5 * t[q])) for q in range(0, 40, 3)], 0.014, vein, res=2, bevel=3) for v in (-1.0, -0.5, 0.0, 0.5, 1.0)]
    for r in ribs:
        r.parent = wing

    def drift(g):
        k = max(0.0, 1 - st(g, a - 8, a + 24))
        x, y = BX + 1.5 + 1.0 * k * math.sin(g * 0.30), BY + 1.4
        return Matrix.Translation((x, y, ground(x, y) + 0.25 + 4.2 * k)) @ Matrix.Rotation(0.9 + 0.7 * k * math.sin(g * 0.30), 4, "Z") @ Matrix.Rotation(0.12 + 0.6 * k * math.cos(g * 0.30), 4, "Y")
    S.move(wing, drift)


def hill(S):
    """Mặt đất phồng thành quả núi đỏ giữa rừng, lông ngả theo sườn."""
    a, up, itch = S.f("C14", 0), S.f("C14", "swells"), S.f("C14", "itch")
    grow = lambda g: 0.10 * st(g, a, up) + 0.90 * st(g, up - 5, S.f("C14", "and") + 14) + 0.035 * math.sin((g - itch) * 0.42) * st(g, itch - 14, itch)
    z = ground(BX, BY)
    S.track("top", lambda g: Vector((BX, BY, z + 4.2 * grow(g))))
    if S.ghost:
        return
    planet(S, seed=41, hill=grow, hole=True, hairs=1700, lane=lambda x, y: (np.abs(x - (y - 12) * 0.38 + 1.2) < 2.5) & (y < 12.5), sweat=50, exposure=-0.15)
