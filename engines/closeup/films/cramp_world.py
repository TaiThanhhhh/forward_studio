"""Các sân khấu thế giới (`coal_mine` C03, `triathlon_beach` C04–C06)."""
import math

import moves
import numpy as np
import places
import props as Q
from arms_kit import calm
from cramp_kit import (
    IRON_A,
    IRON_B,
    MINER_LOOK,
    blood_tube,
    floor_scale,
    ramp01,
    shovel,
    tin_cup,
    tube_rack,
)
from mathutils import Euler, Matrix, Vector


def _build_coal_mine(S):
    places.begin(S, far=120.0, exposure=0.25)
    S.sky((0.008, 0.007, 0.006), 0.5)
    k = Q.Kit()
    coal = Q.grain("coal_rock", (0.018, 0.017, 0.016), (0.055, 0.052, 0.048), scale=6, bump=0.75, dist=0.04, rough=0.88)
    timber = Q.grain("mine_timber", (0.11, 0.072, 0.042), (0.20, 0.135, 0.080), scale=10, bump=0.45, dist=0.012, rough=0.82)
    rail_m = Q.col("mine_rail", (0.22, 0.21, 0.20), rough=0.48, metal=0.92)
    floor_m = Q.grain("mine_floor", (0.028, 0.025, 0.022), (0.070, 0.062, 0.054), scale=8, bump=0.6, dist=0.025, rough=0.9)

    # Low rugged tunnel arching along Y (-8 to +18)
    ys = np.linspace(-8.0, 18.0, 26)
    angs = np.linspace(-0.08, math.pi + 0.08, 16)
    rn = np.random.default_rng(1920)
    grid = []
    for y in ys:
        row = []
        for a in angs:
            rad = 2.05 + 0.18 * rn.uniform(-1, 1)
            row.append((rad * math.cos(a), y, max(-0.04, 1.95 * math.sin(a) + 0.12 * rn.uniform(-1, 1))))
        grid.append(row)
    k.grid(grid, coal)
    k.box((5.2, 26.0, 0.16), (0.0, 5.0, -0.08), floor_m)
    # Timber support arches & ceiling crossbeams
    for y in np.arange(-5.0, 17.0, 2.6):
        k.box((0.18, 0.18, 2.05), (-1.75, y, 1.02), timber, 0.02)
        k.box((0.18, 0.18, 2.05), (1.75, y, 1.02), timber, 0.02)
        k.box((3.72, 0.20, 0.18), (0.0, y, 2.05), timber, 0.02)
    # Steel minecart rails & wooden ties
    for sx in (-0.38, 0.38):
        k.box((0.055, 25.0, 0.06), (sx + 1.05, 5.0, 0.03), rail_m, 0.006)
    for y in np.arange(-6.0, 17.0, 0.65):
        k.box((1.05, 0.11, 0.04), (1.05, y, 0.02), timber)
    k.ob("coal_tunnel")

    # Squeaking coal cart rolling slowly in background
    kc = Q.Kit()
    cart_m = Q.col("cart_iron", (0.10, 0.095, 0.090), rough=0.58, metal=0.82)
    wheel_m = Q.col("cart_wheel", (0.16, 0.155, 0.15), rough=0.45, metal=0.90)
    kc.box((0.84, 1.38, 0.62), (0, 0, 0.52), cart_m, 0.02)
    kc.box((0.76, 1.28, 0.14), (0, 0, 0.86), coal, 0.03)
    for sx in (-0.38, 0.38):
        for sy in (-0.42, 0.42):
            kc.lathe([(0, -0.04), (0.18, -0.04), (0.18, 0.04), (0, 0.04)], wheel_m, (sx, sy, 0.20), axis="X", n=20)
    cart_ob = kc.ob("coal_cart")
    S.move(cart_ob, lambda g: Matrix.Translation((1.05, -2.5 + 0.012 * (g - S.film[0]), 0.05)))

    # Warm cap-lamp beams + drifting coal dust motes
    lamp_col = (1.0, 0.68, 0.32)
    places.soft((0.0, 1.4, 1.55), (0.0, 0.0, 0.95), 95, lamp_col, 0.8)
    places.soft((-0.9, -1.6, 1.65), (0.0, 0.2, 0.90), 140, (1.0, 0.72, 0.38), 1.4)
    places.soft((0.85, 0.35, 1.35), (0.0, 0.0, 0.88), 55, (0.55, 0.62, 0.78), 1.2)
    places.dust(S, (3.2, 5.2, 2.0), 210, (0.015, 0.01, 0.02), (0.0, 0.2, 1.0), 0.0030, (1.0, 0.80, 0.50), 1.6)


def _crates(at, w=0.46, d=0.42):
    """Hai thùng gỗ đóng nan chồng lên nhau; mặt thùng trên cao đúng at.z, ly thiếc đặt trên đó."""
    wood = [Q.grain(f"crate_{i}", (0.085 + 0.02 * i, 0.055 + 0.013 * i, 0.032 + 0.007 * i), (0.17 + 0.03 * i, 0.115 + 0.02 * i, 0.068 + 0.012 * i), scale=9, axis=(0.3, 0.3, 3) if i == 3 else (0.4, 3, 3), bump=0.5, dist=0.004, rough=0.86) for i in range(4)]
    nail, k, h = Q.col("crate_nail", (0.10, 0.09, 0.08), rough=0.5, metal=0.8), Q.Kit(), at.z / 2
    for lv in range(2):
        z0, dx = lv * h, 0.018 * (1 - lv)
        x, y = at.x + dx, at.y - dx
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box((0.045, 0.045, h - 0.02), (x + sx * (w / 2 - 0.035), y + sy * (d / 2 - 0.035), z0 + h / 2), wood[3], 0.004)
        for j in range(4):
            z = z0 + 0.058 + j * (h - 0.02) / 4
            for sy in (-1, 1):
                k.box((w, 0.016, (h - 0.02) / 4 - 0.010), (x, y + sy * (d / 2 - 0.006), z), wood[(j + lv) % 3], 0.003)
                for sx in (-1, 1):
                    k.ball((x + sx * (w / 2 - 0.035), y + sy * (d / 2 + 0.003), z), 0.0045, nail, 8, (1, 0.5, 1))
            for sx in (-1, 1):
                k.box((0.016, d - 0.03, (h - 0.02) / 4 - 0.010), (x + sx * (w / 2 - 0.006), y, z), wood[(j + lv + 1) % 3], 0.003)
        for j in range(4):
            k.box((w + 0.012, d / 4 - 0.005, 0.018), (x, y - d / 2 + d / 8 + j * d / 4, z0 + h - 0.009), wood[j % 3], 0.003)
    return k.ob("mine_crate")


def c03(S):
    """1920s coal mine: miners seen from behind/silhouette ONLY; salt grains into tin cup; miner straightens & grabs shovel."""
    f0, salty_f, cut_f = S.f("C03", 0), S.f("C03", "salty"), S.f("C03", "cut")
    # Miner faces -y (yaw=0), camera stays at +y looking -y => ONLY back/silhouette ever visible!
    stand_base = moves.bases(moves.SHOE)["STAND"]

    def miner_pose(f):
        pain_u = 1.0 - ramp01((f - cut_f - 4) / 22.0)
        return {
            "pel": Vector((0.0, 0.0, moves.STAND_Z - 0.14 * pain_u)),
            "pelr": (24.0 * pain_u, 0.0, 0.0),
            "sp": (20.0 * pain_u, 0.0, 0.0),
            "ch": (14.0 * pain_u, 0.0, 0.0),
            "ftR": Vector((-0.12, -0.05, moves.SOLE + moves.SHOE)),
            "ftrR": (0.0, 8.0, 0.0),
            "ftL": Vector((0.12, 0.05, moves.SOLE + moves.SHOE)),
            "ftrL": (0.0, -8.0, 0.0),
            "haR": Vector((-0.18, -0.26, 0.66 + 0.30 * (1 - pain_u))),
            "hadR": (0.10, -0.25, -0.95),
            "hapR": (0.95, 0.0, 0.0),
            "polR": (0.28, -0.82, -0.45),
            "curlR": 0.85,
            "onR": 0.0,
            "haL": Vector((0.16, -0.28, 0.92)),
            "hadL": (-0.15, -0.35, -0.92),
            "hapL": (-0.92, 0.0, 0.15),
            "polL": (-0.25, -0.85, -0.45),
            "curlL": 0.85,
            "onL": 0.0,
        }

    m_mv = moves.Move(stand_base, moves.drives(miner_pose, list(miner_pose(f0).keys())))
    S.person("miner", look=MINER_LOOK, seed=21, **m_mv)
    # Row of silhouette miners deeper down the tunnel, ALL facing -y
    for i, (mx, my) in enumerate(((-0.78, -1.8), (-0.42, -3.5), (0.35, -4.8))):
        mm = moves.stand("tired", seed=25 + i, at=(mx, my, 0.0), yaw=0.0)
        S.person(f"miner_bg{i}", extra=True, look=MINER_LOOK, seed=25 + i, **mm)

    # Track tin cup resting solidly on weathered mine crate in front of miner
    cup_world = Vector((-0.34, 0.56, 0.96))
    S.track("tincup", lambda _g: cup_world)
    S.track("miner_chest", calm(lambda g: S.joint("miner", "chest", g), 22))
    if S.ghost:
        return
    _build_coal_mine(S)
    _crates(cup_world)
    cup = tin_cup("miner_tincup", fill=0.72)
    S.move(cup, lambda g: Matrix.Translation(cup_world) @ Matrix.Rotation(0.05 * math.sin((g - f0) * 0.10), 4, "Z"))
    # Fine sparkling salt grains dropping into tin cup during "salty drinks"
    sg_mat = Q.col("mine_salt_grain", (0.96, 0.95, 0.90), rough=0.18)
    rnd = np.random.RandomState(3)
    for i in range(110):                                                           # muối hạt mịn rắc thành dòng, tan dần khi chạm nước
        w = rnd.uniform(0.0006, 0.0012)
        gr = Q.Kit().box((w, w, w), (0, 0, 0), sg_mat, 0).ob(f"salt_grain_{i}")
        ph, rx, ry = rnd.uniform(0, 1), rnd.normal(0, 0.006), rnd.normal(0, 0.006)

        def gp(g, ph=ph, rx=rx, ry=ry):
            t = ((g - salty_f) / 13.0 + ph) % 1.0
            return Matrix.Translation(cup_world + Vector((rx * (0.4 + t), ry * (0.4 + t), 0.26 - 0.185 * t * t))) @ Matrix.Rotation(9 * t + ph * 6, 4, "X")
        S.move(gr, gp)

    # Shovel blade resting solidly on tunnel floor z=0 beside miner until lifted
    shv = shovel("miner_shovel")
    def shv_pos(g):
        up = ramp01((g - cut_f - 10) / 16.0)
        rest = Matrix.Translation((-0.46, 0.08, 0.21)) @ Euler((0, math.radians(-10), 0), "XYZ").to_matrix().to_4x4()
        if up > 0.02:
            b = S.bone("miner", "handR", g) @ Matrix.Translation(moves.J["haR"]) @ Matrix.Translation((0.0, 0.0, -0.35))
            return rest.lerp(b, up)
        return rest
    S.move(shv, shv_pos)


def _beach_table_setup(S, y_tbl=0.0):
    k = Q.Kit()
    st = Q.col("ftbl_steel", (0.52, 0.54, 0.56), rough=0.35, metal=0.9)
    top = Q.col("ftbl_top", (0.86, 0.85, 0.82), rough=0.38)
    k.box((1.80, 0.72, 0.045), (0.0, y_tbl, 0.76), top, 0.012)
    for sx in (-0.80, 0.80):
        for sy in (-0.28, 0.28):
            k.tube([(sx, y_tbl + sy, 0.0), (sx, y_tbl + sy, 0.75)], 0.018, st, n=8)
    k.ob("beach_table")
    rk = tube_rack("beach_rack", n=8)
    rk.location = (-0.22, y_tbl - 0.05, 0.785)
    return rk


def c04(S):
    """Dawn triathlon beach: research table weighing/blood tubes -> wide crane over wetsuit crowd running into surf."""
    f0, _two_f = S.f("C04", 0), S.f("C04", "two")
    S.track("table4", lambda _g: Vector((-0.10, -0.15, 0.80)))
    # Researcher drawing sample behind table
    tech = moves.stand("relaxed", seed=31, at=(-0.22, 0.65, 0.0), yaw=0.0, face="focus", look=(0.15, -0.35, 1.15))
    S.person("tech", look={"build": "woman", "skin": "#b98664", "hair": "#1b1410", "hairdo": "bun", "suit": "lab", "gloves": "#58a8c4"}, seed=31, **tech)
    # Athlete stepping onto scale
    ath = moves.stand("relaxed", seed=32, at=(0.55, -0.95, 0.05), yaw=-18.0, face="calm", look=(-0.22, 0.65, 1.48))
    S.person("athlete_w", look=IRON_A, seed=32, **ath)
    # Mass of racers in wetsuits & swim caps running into the dawn surf
    for i in range(12):
        xx = -4.2 + (i % 6) * 1.65 + 0.35 * math.sin(i * 1.9)
        yy = 3.2 + (i // 6) * 1.85
        cap_c = ("#e04a26", "#f0c418", "#1ca6a0", "#e6e8ec")[i % 4]
        mv = moves.run(2.4 + 0.1 * (i % 3), frm=(xx, yy - 4.5), to=(xx, yy + 13.0), start=f0 - 10, seed=40 + i)
        S.person(f"swimmer{i}", extra=True, look={"build": "man" if i % 2 == 0 else "woman", "skin": "#9c6b4a", "top": "longsleeve:#14181e", "bottom": "leggings:#14181e", "shoes": "bare", "hat": f"beanie:{cap_c}"}, seed=40 + i, **mv)
    if S.ghost:
        return
    places.beach(S, time="dawn", weather="calm", crowd=True)
    _beach_table_setup(S, y_tbl=0.05)
    sc, _nd = floor_scale("scale_c04", dial=0.52)
    sc.location = (0.55, -0.95, 0.0)
    # Bike racks farther back so they stay clear of Cam 2 crane framing
    bk_col = Q.col("tri_bike", (0.14, 0.16, 0.18), rough=0.35, metal=0.8)
    kr = Q.Kit()
    for i in range(6):
        bx = -8.2 + 1.2 * i
        kr.tube([(bx, -7.2, 0.0), (bx, -7.2, 1.05)], 0.025, bk_col, n=8)
    kr.tube([(-8.5, -7.2, 1.05), (-1.9, -7.2, 1.05)], 0.028, bk_col, n=8)
    kr.ob("bike_rack_bar")
    places.haze(S)


def c05(S):
    """Post-race evening: symmetric two finishers on matching scales -> macro blood tubes against evening sun."""
    f0, _or_f = S.f("C05", 0), S.f("C05", "or")
    # Left: cramped finisher holding thigh; Right: relaxed finisher stretching shoulders
    a_base = moves.bases(moves.SHOE)["STAND"]

    def cramp_stand(f):
        return {
            "pel": Vector((0.0, 0.0, moves.STAND_Z - 0.075)),
            "pelr": (12.0, 0.0, -5.0),
            "sp": (10.0, 0.0, 0.0),
            "ch": (8.0, 0.0, 0.0),
            "ftR": Vector((-0.11, -0.05, moves.SOLE + moves.SHOE)),
            "ftrR": (0.0, 6.0, 0.0),
            "ftL": Vector((0.11, 0.02, moves.SOLE + moves.SHOE)),
            "ftrL": (0.0, -6.0, 0.0),
            "haR": Vector((-0.18, -0.26, 0.62)),
            "hadR": (0.12, -0.18, -0.96),
            "hapR": (0.95, 0.0, 0.0),
            "polR": (0.28, -0.82, -0.45),
            "curlR": 0.90,
            "onR": 0.0,
            "haL": Vector((0.02, -0.32, 0.68)),
            "hadL": (-0.25, -0.25, -0.92),
            "hapL": (-0.92, 0.0, 0.15),
            "polL": (-0.20, -0.85, -0.45),
            "curlL": 0.75,
            "onL": 0.0,
        }

    m_cramp = moves.Move(a_base, moves.drives(cramp_stand, list(cramp_stand(f0).keys())), root=lambda _g: Matrix.Translation((-0.68, 0.0, 0.05)))
    S.person("iron_a", look=IRON_A, seed=32, keys=[(f0, moves.mood("pain", 0.9), 6)], **m_cramp)

    m_relax = moves.stand("relaxed", seed=35, at=(0.68, 0.0, 0.05), yaw=0.0, face="relief", look=(0.0, -3.0, 1.45))
    m_relax = moves.gesture(m_relax, "shrug", f0 + 10, 42, up=10, back=12)
    S.person("iron_b", look=IRON_B, seed=35, **m_relax)

    tubes_pt = Vector((0.0, -0.42, 1.24))
    S.track("tubes5", lambda _g: tubes_pt)

    # Researcher behind holding BOTH blood tubes up against evening sun in gloved hands
    tech = moves.stand("relaxed", seed=31, at=(0.0, 0.20, 0.0), yaw=0.0, face="curious", look=(0.0, -0.42, 1.24))
    inv_t = tech["root"](f0).inverted()
    hR_t = moves.hand_on(lambda _g: inv_t @ (tubes_pt + Vector((-0.055, 0.0, 0.0))), "R", root=tech["root"], had=(0.0, -0.85, 0.35), hap=(0.95, 0.0, 0.0), curl=0.82, down=(0.2, -0.85, -0.45), out=0.45, body=tech.pose)
    hL_t = moves.hand_on(lambda _g: inv_t @ (tubes_pt + Vector((0.055, 0.0, 0.0))), "L", root=tech["root"], had=(0.0, -0.85, 0.35), hap=(-0.95, 0.0, 0.0), curl=0.82, down=(-0.2, -0.85, -0.45), out=0.45, body=tech.pose)
    tech = tech.but("arms", **hR_t, **hL_t)
    S.person("tech", look={"build": "woman", "skin": "#b98664", "hair": "#1b1410", "hairdo": "bun", "suit": "lab", "gloves": "#58a8c4"}, seed=31, **tech)
    if S.ghost:
        return
    places.beach(S, time="evening", weather="calm", crowd=True)
    # Two identical floor scales matching EXACTLY
    sc_a, nd_a = floor_scale("scale_a", dial=0.50)
    sc_b, nd_b = floor_scale("scale_b", dial=0.50)
    sc_a.location = (-0.68, 0.0, 0.0)
    sc_b.location = (0.68, 0.0, 0.0)
    S.value(nd_a, "location", lambda g: -0.04 + 0.04 * ramp01((g - f0 - 8) / 20.0), index=0)
    S.value(nd_b, "location", lambda g: 0.03 - 0.03 * ramp01((g - f0 - 8) / 20.0), index=0)

    # Twin blood tubes held upright vertically and locked to researcher's gloved hand positions
    ta = blood_tube("cmp_tube_a", (0.78, 0.24, 0.18), crystals=True)
    tb = blood_tube("cmp_tube_b", (0.14, 0.48, 0.78), crystals=True)
    S.move(ta, lambda g: Matrix.Translation((S.bone("tech", "handR", g) @ moves.J["haR"]) + Vector((0.0, -0.025, 0.015))))
    S.move(tb, lambda g: Matrix.Translation((S.bone("tech", "handL", g) @ moves.J["haL"]) + Vector((0.0, -0.025, 0.015))))
    places.soft((0.35, -1.75, 1.75), (0.0, -0.1, 1.35), 26, (1.0, 0.84, 0.66), 1.1)   # đèn trước mặt: đặt sau tay thì ống tay áo cháy thành vòng sáng
    places.haze(S)


def c06(S):
    """Daylight flashback along beach promenade: cramped athlete surges past relaxed runner & three others."""
    f0 = S.f("C06", 0)
    fast_mv = moves.run(4.15, frm=(-5.0, -0.35), to=(14.0, -0.35), start=f0 - 40, seed=32, face="strain", effort=0.95)
    S.person("fast", look=IRON_A, seed=32, **fast_mv)
    S.track("fast6", calm(lambda g: fast_mv["root"](g).translation, 22))
    S.track("fast_eyes", calm(lambda g: S.joint("fast", "eyes", g), 22))

    # Relaxed athlete and three other runners being left behind
    slow_list = [
        ("slow_b", IRON_B, -1.6, 0.55, 2.75, 35),
        ("slow_1", {"build": "man", "skin": "#8d5b3e", "top": "tee:#3b7a62", "bottom": "shorts:#22252a", "shoes": "runners"}, -3.2, 0.85, 2.65, 36),
        ("slow_2", {"build": "woman", "skin": "#d6a484", "top": "tee:#7a4068", "bottom": "shorts:#22252a", "shoes": "runners"}, -0.3, 0.92, 2.55, 37),
        ("slow_3", {"build": "man", "skin": "#6b4028", "top": "tee:#b88c28", "bottom": "shorts:#22252a", "shoes": "runners"}, 1.1, 0.75, 2.60, 38),
    ]
    for nm, lk, x0, y0, spd, sd in slow_list:
        mv = moves.run(spd, frm=(x0, y0), to=(x0 + spd * 2.5, y0), start=f0 - 40, seed=sd)
        S.person(nm, extra=True, look=lk, seed=sd, **mv)
    S.shutter = 0.18
    if S.ghost:
        return
    places.beach(S, time="day", weather="calm", promenade=True, crowd=False)
    # Force quick sunlight boost for crisp daytime energy
    places.haze(S)
