"""Phố đóng băng của phim `penguin`: cú trượt mở đầu (C01), chim cánh cụt đi ngang những quả cam lăn (C02)."""
import math

import beats
import bpy
import events
import joins
import moves
import numpy as np
import penguin_kit as K
import penguin_people as H
import places
import places_in as PI
import places_kit as P
import props as Q
import real
from mathutils import Matrix, Vector


def ice_mat(name="black_ice"):
    """Băng mỏng trên vỉa hè: trong, bóng loáng, vết rạn trắng bên trong."""
    m = Q.grain(name, (0.16, 0.20, 0.25), (0.46, 0.54, 0.62), scale=5, bump=0.10, dist=0.002, rough=0.07, coat=1.0)
    return m


def ice(name, cx, cy, rx, ry, seed=5, top=0.007):
    """Vũng băng mép loang lổ, dày vài milimét, phẳng lì ở giữa."""
    xs, ys = np.linspace(cx - rx * 1.3, cx + rx * 1.3, 130), np.linspace(cy - ry * 1.3, cy + ry * 1.3, 190)
    X, Y = np.meshgrid(xs, ys)
    r = np.hypot((X - cx) / rx, (Y - cy) / ry) + 0.45 * (P.fbm(X * 1.7, Y * 1.7, seed, 4) - 0.5)
    Z = top - 0.030 * np.clip(r - 0.86, 0, 1) ** 1.1 - 0.0006 * P.fbm(X * 6, Y * 6, seed + 1, 3)
    return P.field(name, xs, ys, Z, ice_mat())


def street(S, people=0):
    """Phố nhà gạch phủ tuyết sáng sớm: nắng lạnh xiên, vỉa hè đã xúc tuyết để lộ băng."""
    p = places.city_street(S, weather="snow", time="day", on="sidewalk", style="rowhouse", people=people, cars=True)
    P.sunlight((-38, 22), 3.2, (1.0, 0.86, 0.68), 0.8)
    return p


def orange_mat():
    return Q.grain("orange_peel", (0.62, 0.17, 0.010), (0.80, 0.27, 0.020), scale=90, bump=0.55, dist=0.0012, rough=0.38, coat=0.25)


def orange(name, r=0.038):
    k = Q.Kit().ball((0, 0, 0), r, orange_mat(), 30, (1, 1, 0.94))
    k.lathe([(0, 0), (0.004, 0), (0.0035, 0.003), (0, 0.0035)], Q.col("orange_stem", (0.10, 0.13, 0.03), rough=0.8), (0, 0, r * 0.93), n=10)
    return k.ob(name)


def tote(name="tote"):
    """Túi vải đi chợ mở miệng, hai quai."""
    k, c = Q.Kit(), Q.fabric("tote_cloth", (0.62, 0.55, 0.42), 500)
    rows = []
    for z, w, d in ((-0.56, 0.10, 0.045), (-0.55, 0.135, 0.070), (-0.44, 0.150, 0.082), (-0.30, 0.150, 0.075), (-0.22, 0.145, 0.060)):
        rows.append([(w * np.sign(np.cos(a)) * abs(np.cos(a)) ** 0.7, d * np.sin(a) + 0.006 * math.sin(5 * a + z * 30), z) for a in np.linspace(0, math.tau, 40, endpoint=False)])
    k.grid(rows, c, wrap=True)
    k.grid([[(x * 0.97, y * 0.95, z) for x, y, z in r] for r in reversed(rows)], c, wrap=True)
    for s in (-1, 1):
        k.tube([(-0.075, s * 0.060, -0.23), (-0.050, s * 0.030, -0.08), (0, s * 0.008, 0.0), (0.050, s * 0.030, -0.08), (0.075, s * 0.060, -0.23)], 0.009, c, n=8, res=6)
    return k.ob(name)


def spill(S, name, carry, f0, rate, n=6, seed=3, floor=0.045):
    """Cam văng khỏi túi (carry(khung) = chỗ trong túi): bay theo đường rơi thật, chạm băng nảy một lần rồi lăn."""
    rnd = np.random.default_rng(seed)
    for i in range(n):
        v = Vector((rnd.uniform(0.0, 1.3) if i % 3 else -1.5, rnd.uniform(-2.4, -1.5), rnd.uniform(1.0, 2.3)))
        off = Vector(rnd.uniform(-0.05, 0.05, 3).tolist())
        p0 = carry(f0) + off
        late, spin = 0.05 + 0.03 * i, rnd.uniform(5, 12)

        def at(g, v=v, p0=p0, late=late, spin=spin, off=off):
            if g <= f0:
                return Matrix.Translation(carry(g) + off)
            t = max(0.0, (g - f0) / 30 * rate - late)
            land = (v.z + math.sqrt(v.z ** 2 + 2 * 9.81 * max(0.0, p0.z - floor))) / 9.81
            if t < land:
                p = p0 + v * t - Vector((0, 0, 4.905 * t * t))
            else:
                u, up = t - land, 0.28 * (9.81 * land - v.z)
                hop = max(0.0, up * u - 4.905 * u * u)
                roll = (1 - math.exp(-1.1 * u)) / 1.1 * 0.7
                p = Vector((p0.x + v.x * (land + roll), p0.y + v.y * (land + roll), floor + hop))
            return Matrix.Translation(p) @ Matrix.Rotation(spin * t, 4, Vector((0.8, 0.5, 0.2)).normalized())
        S.move(orange(f"{name}{i}"), at)


# ================================================================ C01: bước dài, gót chạm băng, trượt
def slip_open(S):
    f0, go = S.f("C01", 0), S.f("C01", "but")
    w = moves.walk(1.30, frm=(0.15, 1.40, 0), to=(0.15, -6, 0), at_f=f0, seed=1)
    hit, q = H.heel(w, go)
    m = H.slip(w, hit, q, rate=0.40)
    foot = lambda g: Vector(m.world(f"ft{q}", g))  # noqa: E731
    S.track("her", lambda g: m.world("pel", g) + Vector((0, 0, 0.25)))
    S.track("boot", foot)
    S.track("land", lambda _g: foot(hit))                                          # máy ngắm chỗ gót chạm, không đuổi theo chiếc giày đang bay
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": (0.3, -6, 1.35), **moves.mood("calm")}, 6), (hit - 1, {"look": (0, -2.4, 0.3), **moves.mood("surprise", 1.0)}, 5), (hit + 16, {"look": (0, -2.0, 0.9), **moves.mood("panic", 0.9)}, 10)], **m)
    ev = events.happen(S, "step", hit, foot(hit) - Vector((0, 0, 0.06)), 0.8)
    if S.ghost:
        return
    street(S)
    ice("ice", 0.15, foot(hit).y - 0.7, 0.85, 1.7)
    bag = tote()
    hand = lambda g: S.bone("her", "handL", g) @ moves.act.J["haL"]  # noqa: E731
    S.move(bag, lambda g: Matrix.Translation(hand(g)) @ Matrix.Rotation(0.9 * moves.act.ease((g - hit) / 20), 4, "X"))
    spill(S, "orange", lambda g: hand(g) - Vector((0, 0, 0.42)), hit + 3, 0.40)
    events.puff(S, "frost", ev, (0.80, 0.85, 0.92), n=500, r=(0.0004, 0.0030), wide=0.05, up=1.2, rate=0.4 / 30, floor=0.008, push=(0, -1.4, 0.2))
    P.soft((1.6, -3.4, 2.0), (0.15, -0.8, 1.1), 60, (1.0, 0.93, 0.86), 1.8)
    joins.sweep(S, orange("join_orange_out", 0.046), "C01", "out")                      # quả cam lăn sát kính, mở ra cảnh sau
    real.mood(bpy.context.scene, Vector((0.15, -0.6, 1.35)))


# ================================================================ C02: chim cánh cụt lạch bạch ngang qua
def stroll(S):
    f0, see, past = S.f("C02", 0), S.f("C02", "penguin"), S.f("C02", 1.0)
    sit = H.sitting((0.75, 0.75, 0), 14)
    walk = K.waddle(lambda s: (1.35 - s, -0.62 - 0.10 * s), lambda g: 0.58 * (g - f0 + 8) / 30, ground=lambda _x, _y: 0.006)
    pose = lambda g: K.looking(walk(g), 0.0, 0.30 * moves.act.ease((g - see) / 14) * (1 - moves.act.ease((g - past + 22) / 16)))  # noqa: E731
    S.track("bird", lambda g: pose(g)["root"].to_translation() + Vector((0, 0, 0.33)))
    S.track("feet", lambda g: pose(g)["root"].to_translation() + Vector((0, 0, 0.06)))
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": (0.5, -2.2, 0.4), **moves.mood("wince", 0.7)}, 6), (see, {"look": sit.own((0.75, -0.8, 0.45)), **moves.mood("surprise", 0.9)}, 7), (past - 24, {"look": sit.own((0.0, -0.8, 0.50)), **moves.mood("awe", 1.0)}, 14)], **sit)
    ev = events.happen(S, "step", see, pose(see)["root"].to_translation(), 0.4)
    if S.ghost:
        return
    street(S)
    ice("ice", 0.4, -0.4, 1.2, 1.5)
    rnd = np.random.default_rng(8)
    for i, (x, y, vx) in enumerate(((0.10, -1.05, 0.25), (-0.42, -0.30, -0.10), (0.95, -0.95, 0.16), (-0.75, -1.00, 0.05), (0.35, 0.10, 0.0))):
        a = rnd.uniform(0, 6)
        S.move(orange(f"orange{i}"), lambda g, x=x, y=y, vx=vx, a=a: (lambda d: Matrix.Translation((x + d, y, 0.043)) @ Matrix.Rotation(d / 0.038, 4, "Y") @ Matrix.Rotation(a, 4, "X"))(vx * (1 - math.exp(-(g - f0) / 30)) * 1.0))
    bag = tote()
    bag.rotation_mode = "XYZ"
    bag.location, bag.rotation_euler = (-0.30, 0.55, 0.075), (math.radians(-82), 0, 0.9)
    K.bird(S, "bird", pose)
    events.puff(S, "frost", ev, (0.80, 0.85, 0.92), n=120, r=(0.0003, 0.0014), wide=0.04, up=0.25, floor=0.008)
    P.soft((0.4, -2.6, 1.0), (0.2, -0.3, 0.3), 26, (1.0, 0.92, 0.84), 1.4)
    joins.sweep(S, orange("join_orange_in", 0.046), "C02", "in")
    joins.sweep(S, K.lens_belly("join_belly_out"), "C02", "out", far=0.055, path=(0.135, 0.0), spin=0.25, tilt=(-1.57, 0, 0))      # bụng chim phủ trắng khung


# ================================================================ C06: cùng góc gót giày, mặt băng có lớp nước mỏng
def shoot(S):
    f0, rate = S.f("C06", 0), 0.14                                                # gót chạm ở "push", trượt rất chậm, văng hẳn ra ở "shoots"
    w, hit, q = H.timed(lambda s: moves.walk(1.25, frm=(0.10, 0.9, 0), to=(0.10, -6, 0), at_f=f0 + s, seed=3).slow(0.40, f0), S.f("C06", "push"), 0.40)
    m = H.slip(w, hit, q, rate=rate, far=1.15)
    at = Vector(m.world(f"ft{q}", hit)) + Vector((0, 0.05, 0))
    S.track("boot", lambda g: Vector(m.world(f"ft{q}", g)))
    S.track("land", lambda _g: at)
    S.track("her", lambda g: m.world("pel", g))
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": (0, -6, 1.3), **moves.mood("calm")}, 6), (hit + 6, {"look": (0, -2.2, 0.6), **moves.mood("panic")}, 8)], **m)
    ev = events.happen(S, "slip", hit, at - Vector((0, 0, 0.05)), 0.9)
    if S.ghost:
        return
    street(S)
    ice("ice", 0.10, at.y - 0.5, 0.95, 1.6)
    water = events.puff(S, "melt", ev, (0.62, 0.72, 0.80), n=420, r=(0.0006, 0.0042), wide=0.045, up=0.75, rate=rate / 30, floor=0.009, push=(0, -1.9, 0.15))
    water.data.materials[0] = Q.col("melt_drop", (0.70, 0.80, 0.88), rough=0.04, coat=1.0)
    k = Q.Kit()
    for j, off in enumerate((-0.021, -0.008, 0.006, 0.019)):                        # gót cày thành mấy vết xước mảnh trên băng
        k.tube([(at.x + off + 0.0016 * math.sin(v * 31 + j), at.y - 0.02 - (1.0 - 0.06 * j) * v, 0.0068) for v in np.linspace(0, 1, 40)], 0.0011, Q.col("scrape", (0.66, 0.74, 0.80), rough=0.6), n=5)
    long = k.ob("streak")
    S.move(long, lambda g: Matrix.Translation((0, at.y, 0)) @ Matrix.Diagonal((1, max(0.001, min(1.0, at.y - Vector(m.world(f"ft{q}", g)).y)), 1, 1)) @ Matrix.Translation((0, -at.y, 0)), scale=True)
    ev.done |= {"body", "witness"}                                                 # khung chỉ thấy giày: cả người nằm ngoài khung hình
    P.soft((0.9, at.y - 1.4, 0.7), tuple(at), 14, (1.0, 0.90, 0.78), 0.7)


# ================================================================ C07: ngả ra sau, bạn chụp được khuỷu tay
def caught(S):
    f0, grab = S.f("C07", 0), S.f("C07", "because")
    w = moves.walk(1.25, frm=(0, 0.35, 0), to=(0, -6, 0), at_f=f0, seed=3)
    hit, q = H.heel(w, f0 + 5, 14)
    rate = 0.34 * 30 / max(20.0, grab - hit)
    m = H.slip(w, hit, q, rate=rate, catch=0.36, tame="L")
    pal = moves.walk(1.15, frm=(0.80, 0.52, 0), to=(0.80, -6, 0), at_f=f0, seed=9).slow(0.45, f0)
    late = m["root"](hit).translation.y + 0.06 - pal["root"](grab - 27).translation.y       # tới ngang cô gái đúng lúc chụp tay
    pal = pal.ride(lambda _g: Matrix.Translation((0, late, 0)))
    still = Matrix.Translation((0.15, 0, 0)) @ pal["root"](grab - 27)               # bước dạt ra một chút: đứng sát quá thì tay không có chỗ, chui vào áo mình
    her = lambda g: Vector(m.world("pel", g)) + Vector((0, 0, 0.35))  # noqa: E731
    from moves_core import _pose  # noqa: PLC0415
    brace = moves.Move(_pose((-0.10, 0.03, 0.80), (13, -30, 0), (8, -10, 0), (6, -12, 0), feet={"R": (-0.17, -0.20, 34, 0), "L": (0.14, 0.18, 12, 0)}, look=(-0.8, -0.6, 0.9)), {}, lambda _g: still)
    pal = moves.chain(pal, (grab - 40, brace, 26))
    S.track("her", lambda g: m.world("pel", g) + Vector((0, 0, 0.25)))
    S.track("boot", lambda g: Vector(m.world(f"ft{q}", g)))
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": (0, -3, 1.0), **moves.mood("surprise")}, 4), (hit + 14, {"look": (0, -2.0, 1.1), **moves.mood("panic")}, 12), (grab + 6, {"look": (0.9, -0.6, 1.5), **moves.mood("relief", 0.9)}, 12)], **m)
    elbow = lambda g: S.bone("her", "foreL", g) @ (moves.act.J["elL"] * 0.72 + moves.act.J["wrL"] * 0.28)  # noqa: E731
    for k, off, late in (("R", Vector((0.03, -0.01, -0.06)), 0), ("L", Vector((0.05, 0.02, 0.055)), 4)):
        go = beats.stroke(grab + late, up=20, hold=6, down=None, wind=0.0, hard=0.5)          # lao tay chụp: hai tay lệch nhau vài khung, đi theo đường cong
        u = lambda g, go=go: min(1.0, max(0.0, go(g)))  # noqa: E731
        pal = pal.but(**moves.hand_on(lambda g, off=off, u=u, k=k: elbow(g) + off + Vector((0.0, -0.12 if k == "R" else -0.46, 0.05)) * math.sin(math.pi * u(g)), k, had=(-0.90, -0.40, 0.05), hap=(0, 0, 1) if k == "R" else (0, 0, -1), root=pal["root"], body=pal.pose, curl=0.62, w=u))
    S.track("grab", elbow)
    S.person("pal", look=H.PAL, seed=9, keys=[(f0, {"look": (-0.1, -4, 1.3), **moves.mood("calm")}, 4), (grab - 34, {"look": pal.own(her(grab - 30), grab - 30), **moves.mood("surprise", 0.9)}, 9), (grab, {"look": pal.own(her(grab), grab), **moves.mood("effort", 0.8)}, 8)], **pal)
    ev = events.happen(S, "slip", hit, Vector(m.world(f"ft{q}", hit)), 0.7)
    if S.ghost:
        return
    street(S)
    ice("ice", 0.2, -0.9, 1.25, 1.9)
    events.puff(S, "frost", ev, (0.80, 0.85, 0.92), n=360, r=(0.0004, 0.0030), wide=0.05, up=0.9, rate=rate / 30, floor=0.008, push=(0, -1.4, 0.2))
    ev.done |= {"body", "witness"}                                                 # thân đổ, bạn phản ứng bằng động tác riêng
    P.soft((1.4, -3.2, 1.9), (0.2, 0, 1.0), 50, (1.0, 0.92, 0.84), 1.6)
    joins.sweep(S, K.lens_glove("join_glove_out"), "C07", "out", far=0.056, path=(0.16, -0.02), spin=0.5)
    real.mood(bpy.context.scene, Vector((0.1, -0.8, 1.3)))


# ================================================================ C10: đứng dậy phủi tuyết, thử một bước ngắn
def shrink(S):
    f0, small, less = S.f("C10", 0), S.f("C10", "step"), S.f("C10", "less")
    m = H.brush(H.shuffle(0.10, -0.42, small + 4, less + 12, step=0.13, x=0.0, sway=0.55), f0 + 2, small - 12)
    S.track("her", lambda g: m.world("pel", g))
    S.track("feet", lambda g: (Vector(m.world("ftR", g)) + Vector(m.world("ftL", g))) / 2)
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": m.own((0, -0.35, 0.5)), **moves.mood("wince", 0.5)}, 4), (small - 8, {"look": m.own((0, -0.9, 0.05)), **moves.mood("focus", 0.8)}, 10), (less - 6, {"look": m.own((0, -2.6, 0.6)), **moves.mood("smirk", 0.8)}, 14)], **m)
    if S.ghost:
        return
    street(S)
    ice("ice", 0.1, -0.5, 1.2, 1.7)
    for i in range(3):
        ev = events.happen(S, "step", f0 + 4 + 7 * i, m["root"](f0) @ Vector(((-0.14, 0.14, -0.12)[i], -0.04, 0.72)), 0.35)
        events.puff(S, f"dusting{i}", ev, (0.90, 0.93, 0.98), n=150, r=(0.0004, 0.0022), wide=0.06, up=0.35, floor=0.008, push=(0, -0.35, 0), seed=i)
    P.soft((1.3, -2.6, 1.3), (0, -0.2, 0.7), 34, (1.0, 0.92, 0.84), 1.4)
    joins.gust(S, "C10", "in", K.lens_snow(), seed=12)                                # bụi phấn thành bụi tuyết
    real.mood(bpy.context.scene, Vector((0.1, -0.2, 1.45)))


# ================================================================ C13: người và chim lạch bạch cạnh nhau, cùng nhịp
def copy(S):
    f0, f1, out = S.f("C13", 0), S.f("C13", 1.0), S.f("C13", "hands")
    span = f1 - f0 + 24
    m = H.shuffle(0.9, 0.9 - 0.19 * 11, f0 - 10, f0 - 10 + span, step=0.19, x=0.0, pockets=out - 4)
    beat = span / 11
    w = K.waddle(lambda s: (-0.56, 0.62 - s), lambda g: 0.23 * (g - f0 + 10) / (2 * beat), ground=lambda _x, _y: 0.006, start=0.25)
    S.track("her", lambda g: m.world("pel", g))
    S.track("feet", lambda g: (Vector(m.world("ftR", g)) + Vector(m.world("ftL", g))) / 2)
    S.track("bird", lambda g: w(g)["root"].to_translation() + Vector((0, 0, 0.34)))
    S.track("pair", lambda g: (Vector(m.world("pel", g)) + w(g)["root"].to_translation()) / 2)
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": m.own((-0.56, -0.9, 0.35)), **moves.mood("curious", 0.9)}, 6), (S.f("C13", "flat"), {"look": m.own((0, -2.2, 0.2)), **moves.mood("focus", 0.5)}, 12), (out, {"look": m.own((0, -4, 1.2)), **moves.mood("joy", 0.7)}, 14)], **m)
    if S.ghost:
        return
    street(S)
    ice("ice", -0.1, -0.6, 1.4, 2.6)
    K.bird(S, "bird", lambda g: K.looking(w(g), 0.0, 0.35 * math.sin(g * 0.045) ** 3))
    P.soft((0.9, -3.4, 1.4), (-0.2, -0.6, 0.6), 40, (1.0, 0.92, 0.84), 1.6)
    joins.sweep(S, K.lens_belly("join_back_out"), "C13", "out", far=0.055, path=(0.135, 0.0), spin=0.25, tilt=(-1.57, 0, 3.14))      # chú chim đi ngang che khung
    real.mood(bpy.context.scene, Vector((0.0, -0.9, 1.45)))


# ================================================================ C14: từ cửa sổ ấm nhìn ra, cô gái lạch bạch lên thềm
KIDS = (({"build": "kid", "skin": "#8a5a3c", "hair": "#17110d", "hairdo": "curly", "top": "sweater:#d9a13b", "bottom": "joggers:#3b4454", "shoes": "socks"}, 0.66, -1.33), ({"build": "kid", "skin": "#d8a583", "hair": "#5a3a1e", "hairdo": "bob", "top": "sweater:#3f6f73", "bottom": "joggers:#6b3b3b", "shoes": "socks"}, 0.60, -1.00))
DOOR = -2.45


def home(S):
    f0, silly, warm = S.f("C14", 0), S.f("C14", "silly"), S.f("C14", "warm")
    m = moves.stairs(4, 0.18, 0.24, start=f0 - 4, cadence=max(50, 60 * 5 / ((warm + 12 - f0) / 30)), frm=(-1.05, DOOR, 0), yaw=-90, seed=4, look=(0, -3, 1.2))
    beat = (warm + 12 - f0) / 5
    flap = lambda g, sd: max(beats.stroke(f0 + beat * (i + 0.5) + 3 * sd, up=6, hold=1, down=9, wind=0.10)(g) for i in range(7))  # noqa: E731  — mỗi bước tay vẫy lên một nhịp, hai bên lệch nhau
    for k, sd in (("R", -1), ("L", 1)):                                            # tay vẫn chìa ra hai bên như cánh, thân ngả theo bước
        m = m.but(**moves.hand_on(lambda g, sd=sd, at=m["root"]: at(g) @ Vector((sd * (0.43 + 0.05 * flap(g, sd)), -0.06, 0.97 + 0.07 * flap(g, sd))), k, had=(sd * 0.8, -0.25, 0.1), hap=(0, -0.05, -1), root=m["root"], body=m.pose, curl=0.15, hold=False))
    m = m.plus({"+pelr": lambda g: (1.0, (0, 0, 5.5 * math.sin(math.pi * (g - f0) / beat)))})
    S.track("her", lambda g: m.world("pel", g) + Vector((0, 0, 0.25)))
    S.person("her", look=H.HER, seed=1, keys=[(f0, {"look": m.own((-2.0, DOOR, 0.3)), **moves.mood("focus", 0.6)}, 6), (silly, {"look": m.own((-2.55, -0.85, 1.4)), **moves.mood("joy", 0.9)}, 12)], **m)
    pane = DOOR + 1.55
    for i, (look, size, kx) in enumerate(KIDS):
        side = 1 if i == 0 else -1                                              # hai đứa quay sang nhau cười
        s = moves.stand(seed=20 + i, arms=False)
        s = s.ride(lambda g, kx=kx, i=i, size=size: Matrix.Translation((kx, pane + 0.27, 0.508 + 0.014 * abs(math.sin((g - silly) * 0.42 + i)) * moves.act.ease((g - silly) / 8))) @ Matrix.Scale(size, 4))
        for k, sd in (("R", -1), ("L", 1)):
            s = s.but(**moves.hand_on(lambda _g, kx=kx, sd=sd, size=size, i=i: Vector((kx + sd * 0.13, pane + 0.055, 0.50 + 1.22 * size + 0.02 * i)), k, had=(0, -0.12, 0.99), hap=(0, -1, 0), root=s["root"], curl=0.05, hold=False))
        S.person(f"kid{i}", look=look, seed=20 + i, keys=[(f0, {"look": s.own((-0.9, DOOR, 0.8)), **moves.mood("curious")}, 4), (silly - 4, {"look": s.own((kx + side * 1.0, pane + 0.15, 1.20)), **moves.mood("laugh", 1.0)}, 9), (warm, {"look": s.own((-1.4, DOOR, 1.0)), **moves.mood("joy")}, 12)], **s)
    if S.ghost:
        return
    street(S)
    wall, trim = P.plaster("den_wall", (0.42, 0.21, 0.13)), Q.col("den_trim", (0.78, 0.72, 0.62), rough=0.4)
    k = Q.Kit()
    mx = PI.wall(k, (1.4, pane - 0.14), (-4.6, pane - 0.14), 3.2, wall, [(2.30, 3.62, 1.02, 2.25)])
    PI.window(k, mx, (2.30, 3.62, 1.02, 2.25), trim, 2, 1)
    k.box((1.50, 0.11, 0.035), (-1.56, pane + 0.045, 1.00), trim, 0.008)
    for x in (2.3225, 2.96, 3.5975):                                               # mối nối khung: miếng ốp che chỗ hai thanh trùng mặt
        for z in (1.0425, 1.635, 2.2275):
            k.box((0.050, 0.082, 0.050), (x, 0.084, z), trim, 0.003, mx=mx)
    k.box((1.75, 0.50, 0.07), (-1.56, pane + 0.33, 0.465), trim, 0.01).box((1.70, 0.46, 0.43), (-1.56, pane + 0.33, 0.215), wall, 0.004)     # bệ ngồi cạnh cửa sổ cho bọn trẻ đứng
    k.box((1.66, 0.46, 0.05), (-1.56, pane + 0.33, 0.482), Q.fabric("den_pad", (0.34, 0.42, 0.40), 380), 0.02)
    for q in [q for q in bpy.data.objects if q.name.startswith("snow") and q.type == "MESH" and "shadow" not in q.name]:
        bpy.data.objects.remove(q)                                                  # tuyết chỉ rơi ngoài cửa sổ
    P.snow(S, (7, 7, 7), 620, center=(-1.0, pane - 4.3, 3), layers=1)
    red = Q.fabric("den_curtain", (0.45, 0.10, 0.07), 500)
    for a, b in ((-2.62, -2.20), (-0.92, -0.50)):
        k.grid([[(a + (b - a) * u, pane + 0.10 + 0.035 * math.sin(u * 5 * math.tau), z) for u in np.linspace(0, 1, 60)] for z in (2.42, 1.7, 0.6)], red)
    k.tube([(-2.75, pane + 0.10, 2.44), (-0.38, pane + 0.10, 2.44)], 0.013, Q.col("brass", (0.55, 0.36, 0.12), rough=0.25, metal=1.0))
    k.lathe([(0, 0), (0.030, 0), (0.040, 0.09), (0.038, 0.09), (0.034, 0.012)], Q.col("den_mug", (0.16, 0.34, 0.36), rough=0.3, coat=0.5), (-0.94, pane + 0.055, 1.018), n=24)
    k.ob("den")
    P.soft((-0.5, pane + 1.3, 2.0), (-1.4, pane, 1.3), 16, (1.0, 0.66, 0.36), 0.8)
    P.soft((-2.6, pane + 1.1, 1.3), (-1.4, pane, 1.2), 7, (1.0, 0.55, 0.28), 0.5)
    joins.sweep(S, K.lens_belly("join_back_in"), "C14", "in", far=0.055, path=(0.135, 0.0), spin=0.25, tilt=(-1.57, 0, 3.14))


# ================================================================ C14 (đoạn cuối): người khác sải bước tới đúng vũng băng, đúng góc máy mở đầu
def again(S):
    end = S.f("C14", 1.0)
    w = moves.walk(1.30, frm=(0.15, 1.40, 0), to=(0.15, -6, 0), at_f=end, seed=1)
    S.track("her", lambda g: w.world("pel", g) + Vector((0, 0, 0.25)))
    S.person("next", look=H.PAL, seed=1, keys=[(0, {"look": (0.3, -6, 1.35), **moves.mood("calm")}, 1)], **w)
    if S.ghost:
        return
    street(S)
    ice("ice", 0.15, -0.55, 0.85, 1.7)
    bag = tote()
    S.move(bag, lambda g: Matrix.Translation(S.bone("next", "handL", g) @ moves.act.J["haL"]))
    P.soft((1.6, -3.4, 2.0), (0.15, -0.8, 1.1), 60, (1.0, 0.93, 0.86), 1.8)


STAGES = {"slip_open": slip_open, "stroll": stroll, "shoot": shoot, "caught": caught, "shrink": shrink, "copy": copy, "home": home, "again": again}
__all__ = ["STAGES", "bpy"]
