"""Đồ nghề dùng chung cho phim `cramp` (Why Do Muscles Cramp?)."""
import math

import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector

MARCUS = {
    "build": "man",
    "skin": "#a87250",
    "hair": "#1f1510",
    "hairdo": "short",
    "top": "tee:#d95b26",
    "bottom": "leggings:#1b1d22",
    "shoes": "runners:#e6e9ed:#d95b26",
    "hat": "cap:#232830",
}

MARCUS_LAB = {
    "build": "man",
    "skin": "#a87250",
    "hair": "#1f1510",
    "hairdo": "short",
    "top": "tee:#3f586c",
    "bottom": "shorts:#25282e",
    "shoes": "bare",
}

HELPER_W = {
    "build": "woman",
    "skin": "#c89270",
    "hair": "#2b1912",
    "hairdo": "ponytail",
    "top": "longsleeve:#227a7e",
    "bottom": "leggings:#20232a",
    "shoes": "runners:#dde1e5:#227a7e",
}

VOL_B = {
    "build": "man",
    "skin": "#8d5b3e",
    "hair": "#16110e",
    "hairdo": "buzz",
    "top": "tee:#646a72",
    "bottom": "shorts:#2a2e35",
    "shoes": "bare",
}

IRON_A = {
    "build": "man",
    "skin": "#b67e5a",
    "hair": "#221610",
    "hairdo": "short",
    "top": "tee:#c2442c",
    "bottom": "shorts:#1a1e24",
    "shoes": "runners:#e2e5ea:#c2442c",
}

IRON_B = {
    "build": "man",
    "skin": "#d6a484",
    "hair": "#3b281a",
    "hairdo": "short",
    "top": "tee:#266992",
    "bottom": "shorts:#1e2228",
    "shoes": "runners:#dde0e4:#266992",
}

MINER_LOOK = {
    "build": "man",
    "skin": "#6b4a36",
    "hair": "#161210",
    "hairdo": "short",
    "top": "shirt_rolled:#686258",
    "bottom": "trousers:#2d2a25",
    "shoes": "boots:#2d2218",
    "hat": "hardhat:#2b2824",
}

LAB_TECH = {
    "build": "woman",
    "skin": "#b98664",
    "hair": "#1b1410",
    "hairdo": "bun",
    "suit": "lab",
    "gloves": "#58a8c4",
}

BANANA_LOOK = {
    "build": "man",
    "skin": "#c5906e",
    "hair": "#231912",
    "hairdo": "short",
    "top": "hoodie:#e5b91a",
    "bottom": "joggers:#d4a514",
    "shoes": "runners:#e5e3da:#d4a514",
    "hat": "beanie:#e5b91a",
}

RUNNER_PALETTES = (
    ("tee:#2e5a88", "shorts:#1e2228", "#c8906e"),
    ("tee:#527a58", "shorts:#252930", "#8d5b3e"),
    ("longsleeve:#9c3846", "leggings:#20232a", "#d6a484"),
    ("tee:#c4962c", "shorts:#22262e", "#6b4028"),
    ("longsleeve:#4c4f5a", "leggings:#1e2026", "#b67e5a"),
)


def ramp01(x):
    u = max(0.0, min(1.0, float(x)))
    return u * u * (3.0 - 2.0 * u)


def pulse_wave(x, width=1.0):
    u = (x / max(1e-4, width))
    if abs(u) > 1.0:
        return 0.0
    c = 0.5 * (1.0 + math.cos(math.pi * u))
    return c * c


def xform(pos=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
    rx, ry, rz = (math.radians(a) for a in rot_deg)
    return Matrix.Translation(Vector(pos)) @ Euler((rx, ry, rz), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(scale, 4)


def hold_on(S, who, bone, offset=(0, 0, 0), rot_deg=(0, 0, 0)):
    loc = Matrix.Translation(moves.J["haR" if bone.endswith("R") else "haL"]) @ xform(offset, rot_deg)
    return lambda g: S.bone(who, bone, g) @ loc


def lump(k, at, rad, mat, power=0.5, seg=14):
    rx, ry, rz = rad
    k.ball(at, 1.0, mat, seg, (rx, ry, rz))
    return k


def leg_xray(at_pts, amount_pairs, fire_pairs=(), color="#ff4a1a", r=0.11, fire_r=0.085, power=2.2):
    out = {
        "at": list(at_pts),
        "r": r,
        "amount": [(int(f), float(v)) for f, v in amount_pairs],
        "show": ["bone", "muscle", "nerve"],
        "glass": 0.72,
        "side": "R",
    }
    if fire_pairs:
        out["fire"] = {
            "at": list(at_pts),
            "r": fire_r,
            "amount": [(int(f), float(v)) for f, v in fire_pairs],
            "power": power,
            "color": color,
        }
    return out


def finish_arch(name="finish_arch", y=18.0, w=8.6, h=4.8):
    k = Q.Kit()
    navy = Q.col("arch_navy", (0.04, 0.14, 0.24), rough=0.45)
    orange = Q.col("arch_orange", (0.85, 0.28, 0.05), rough=0.40)
    metal = Q.col("arch_metal", (0.45, 0.46, 0.48), rough=0.35, metal=0.9)
    for sx in (-1, 1):
        px = sx * (w * 0.5)
        k.tube([(px, y, 0.0), (px, y, h - 0.6)], 0.34, navy, n=18)
        k.box((0.92, 0.92, 0.14), (px, y, 0.07), metal, 0.02)
        k.lathe([(0.345, 1.2), (0.345, 1.5), (0.345, 2.2), (0.345, 2.5)], orange, (px, y, 0.0), n=18)
    k.tube([(-w * 0.5, y, h - 0.6), (-w * 0.42, y, h), (w * 0.42, y, h), (w * 0.5, y, h - 0.6)], 0.38, orange, n=18)
    k.box((w - 0.8, 0.72, 0.62), (0.0, y, h), navy, 0.04)
    # Checkered ribbon stripes (no text!)
    white = Q.col("arch_white", (0.88, 0.87, 0.84), rough=0.55)
    for i in range(12):
        xx = -w * 0.40 + (w * 0.80) * i / 11.0
        k.box((0.28, 0.76, 0.22), (xx, y, h + (0.14 if i % 2 else -0.14)), white, 0.01)
    # Finish line tape strips across asphalt
    for i in range(16):
        k.box((0.46, 0.70, 0.004), (-w * 0.45 + i * 0.52, y - 0.1, 0.003), white if i % 2 else navy)
    return k.ob(name)


def drink_table(at=(-1.55, 0.55, 0.0), yaw=0.0, name="drink_table"):
    k = Q.Kit()
    st = Q.col("tbl_steel", (0.48, 0.49, 0.50), rough=0.35, metal=0.9)
    top = Q.col("tbl_cloth", (0.08, 0.28, 0.42), rough=0.72)
    root = Q.empty(name, at)
    root.rotation_mode, root.rotation_euler = "XYZ", (0, 0, math.radians(yaw))
    k.box((1.55, 0.68, 0.045), (0, 0, 0.76), top, 0.012)
    k.box((1.57, 0.70, 0.26), (0, 0, 0.62), top, 0.010)
    for sx in (-0.68, 0.68):
        for sy in (-0.28, 0.28):
            k.tube([(sx, sy, 0.0), (sx, sy, 0.75)], 0.018, st, n=8)
    k.ob(f"{name}_body", root)
    # Neat row of water paper cups on tabletop
    cup_w = Q.col("race_cup_w", (0.86, 0.85, 0.81), rough=0.52)
    cup_b = Q.col("race_cup_b", (0.14, 0.48, 0.72), rough=0.45)
    water = Q.col("race_water", (0.65, 0.82, 0.92), rough=0.05, alpha=0.65)
    for i in range(6):
        cx = -0.52 + 0.16 * i
        cy = 0.08 if i % 2 else -0.10
        k2 = Q.Kit()
        k2.lathe([(0, 0), (0.028, 0), (0.038, 0.095), (0.035, 0.095), (0.026, 0.008)], cup_w, n=18)
        k2.lathe([(0.032, 0.040), (0.035, 0.068)], cup_b, n=18)
        k2.lathe([(0, 0.072), (0.034, 0.072)], water, n=16)
        k2.ob(f"{name}_cup{i}", root, (cx, cy, 0.783))
    return root


def banana_prop(name="banana_fruit"):
    k = Q.Kit()
    yel = Q.col("banana_yel", (0.86, 0.68, 0.08), rough=0.42)
    tip = Q.col("banana_tip", (0.18, 0.12, 0.04), rough=0.75)
    pts = [(0.0, -0.02 + 0.032 * math.sin(a), -0.09 + 0.18 * (a / 2.2)) for a in np.linspace(0.0, 2.2, 11)]
    rads = [0.008, 0.015, 0.020, 0.022, 0.022, 0.021, 0.019, 0.017, 0.013, 0.008, 0.006]
    for i in range(len(pts) - 1):
        p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
        m = tip if i == 0 or i == len(pts) - 2 else yel
        k.tube([p0, p1], 0.5 * (rads[i] + rads[i + 1]), m, n=10)
    return k.ob(name)


def banana_shell(name="banana_shell"):
    k = Q.Kit()
    yel = Q.col("bsuit_yel", (0.90, 0.72, 0.06), rough=0.48)
    tip = Q.col("bsuit_tip", (0.20, 0.13, 0.04), rough=0.78)
    pts = []
    for t in np.linspace(-0.34, 0.58, 12):
        pts.append((0.0, 0.08 + 0.14 * (t - 0.10) ** 2, 1.15 + t))
    for i in range(len(pts) - 1):
        u = i / (len(pts) - 1)
        r = 0.04 + 0.20 * math.sin(math.pi * u) ** 0.7
        m = tip if i == 0 or i == len(pts) - 2 else yel
        k.tube([pts[i], pts[i + 1]], r, m, n=16)
    return k.ob(name)


def salt_bottle(name="salt_bottle"):
    k = Q.Kit()
    body = Q.clear_glass("salt_glass", (0.92, 0.95, 0.96))
    salt = Q.col("salt_fill", (0.94, 0.94, 0.92), rough=0.85)
    cap = Q.col("salt_cap", (0.68, 0.70, 0.72), rough=0.25, metal=0.9)
    k.lathe([(0, 0), (0.028, 0), (0.030, 0.012), (0.030, 0.082), (0.022, 0.100), (0.020, 0.112)], body, n=22)
    k.lathe([(0, 0.006), (0.026, 0.006), (0.026, 0.060), (0, 0.062)], salt, n=18)
    k.lathe([(0.022, 0.102), (0.024, 0.118), (0.018, 0.125), (0, 0.126)], cap, n=20)
    return k.ob(name)


def tin_cup(name="tin_cup", fill=0.68):
    k = Q.Kit()
    tin = Q.col("tin_metal", (0.52, 0.50, 0.47), rough=0.42, metal=0.85)
    rim = Q.col("tin_rim", (0.34, 0.32, 0.30), rough=0.45, metal=0.85)
    wat = Q.col("tin_water", (0.52, 0.72, 0.80), rough=0.04, alpha=0.58)
    k.lathe([(0, 0), (0.039, 0), (0.043, 0.086), (0.046, 0.090), (0.040, 0.090), (0.037, 0.007), (0, 0.007)], tin, n=28)
    k.lathe([(0.044, 0.086), (0.046, 0.092), (0.041, 0.092)], rim, n=24)
    k.tube([(0.042, 0, 0.072), (0.065, 0, 0.066), (0.067, 0, 0.032), (0.041, 0, 0.024)], 0.0055, tin, n=8)
    if fill > 0:
        k.lathe([(0, 0.008), (0.038, 0.008), (0.040, 0.008 + 0.074 * fill), (0, 0.008 + 0.074 * fill)], wat, n=22)
    return k.ob(name)


def shovel(name="miner_shovel"):
    k = Q.Kit()
    wood = Q.grain("shovel_wood", (0.20, 0.12, 0.06), (0.34, 0.22, 0.11), scale=12, bump=0.3, rough=0.72)
    iron = Q.col("shovel_iron", (0.14, 0.135, 0.13), rough=0.55, metal=0.88)
    k.tube([(0, 0, 0.0), (0, 0, 1.05)], 0.017, wood, n=12)
    k.tube([(-0.06, 0, 1.05), (0.06, 0, 1.05)], 0.014, wood, n=10)
    k.box((0.23, 0.014, 0.27), (0, -0.01, -0.10), iron, 0.004, (8, 0, 0))
    k.box((0.045, 0.032, 0.12), (0, 0, 0.03), iron, 0.005)
    return k.ob(name)


def blood_tube(name="blood_tube", cap_col=(0.55, 0.12, 0.42), crystals=True):
    k = Q.Kit()
    gls = Q.clear_glass("tube_glass", (0.94, 0.96, 0.97))
    bld = Q.col("blood_liq", (0.32, 0.018, 0.018), rough=0.08, coat=0.8)
    ser = Q.col("serum_liq", (0.78, 0.62, 0.22), rough=0.06, alpha=0.72)
    cap = Q.col(f"tcap_{name}", cap_col, rough=0.38)
    k.lathe([(0, -0.065), (0.009, -0.062), (0.011, -0.052), (0.011, 0.048), (0.013, 0.050)], gls, n=24)
    k.lathe([(0, -0.060), (0.0095, -0.058), (0.0098, -0.012), (0, -0.012)], bld, n=20)
    k.lathe([(0, -0.012), (0.0098, -0.012), (0.0098, 0.028), (0, 0.028)], ser, n=20)
    k.lathe([(0, 0.045), (0.013, 0.045), (0.014, 0.066), (0, 0.068)], cap, n=22)
    if crystals:
        salt = Q.col("tube_crys", (0.96, 0.97, 0.98), rough=0.15, glow=0.45)
        rn = R.rng(abs(hash(name)) % 9999 + 1)
        for _ in range(18):
            ang = rn.uniform(0, math.tau)
            rr = rn.uniform(0.001, 0.0075)
            zz = rn.uniform(-0.008, 0.024)
            k.box((0.0016, 0.0016, 0.0016), (rr * math.cos(ang), rr * math.sin(ang), zz), salt, 0.0002, (rn.uniform(0, 90), rn.uniform(0, 90), 0))
    return k.ob(name)


def tube_rack(name="tube_rack", n=8):
    k = Q.Kit()
    root = Q.empty(name)
    metal = Q.col("rack_alu", (0.58, 0.60, 0.62), rough=0.30, metal=0.92)
    k.box((0.28, 0.075, 0.012), (0, 0, 0.006), metal, 0.002)
    k.box((0.28, 0.075, 0.008), (0, 0, 0.068), metal, 0.002)
    for sx in (-0.132, 0.132):
        k.box((0.010, 0.072, 0.068), (sx, 0, 0.036), metal, 0.002)
    k.ob(f"{name}_frame", root)
    for i in range(n):
        xx = -0.105 + i * (0.210 / max(1, n - 1))
        t = blood_tube(f"{name}_t{i}", (0.52, 0.12, 0.42) if i % 2 else (0.14, 0.45, 0.72), crystals=True)
        t.parent, t.location = root, (xx, 0.0, 0.075)
    return root


def floor_scale(name="scale", dial=0.50):
    k = Q.Kit()
    root = Q.empty(name)
    body = Q.col("scale_body", (0.86, 0.87, 0.88), rough=0.22, coat=0.45)
    pad = Q.col("scale_pad", (0.12, 0.13, 0.15), rough=0.72)
    trim = Q.col("scale_trim", (0.48, 0.50, 0.52), rough=0.32, metal=0.9)
    needle = Q.col("scale_red", (0.82, 0.12, 0.08), rough=0.35)
    k.box((0.36, 0.36, 0.048), (0, 0, 0.024), body, 0.012)
    k.box((0.31, 0.28, 0.008), (0, 0.02, 0.050), pad, 0.004)
    k.box((0.18, 0.075, 0.010), (0, -0.12, 0.050), trim, 0.003)
    k.ob(f"{name}_base", root)
    # Indicator line / bar
    nd = Q.Kit().box((0.008, 0.050, 0.006), (0, 0, 0), needle, 0.001).ob(f"{name}_needle", root, (0.0 + (dial - 0.5) * 0.10, -0.12, 0.056))
    return root, nd


def pickle_jar(name="pickle_jar"):
    k = Q.Kit()
    root = Q.empty(name)
    gls = Q.clear_glass("pjar_glass", (0.90, 0.96, 0.90))
    brine = Q.col("pjar_brine", (0.42, 0.56, 0.18), rough=0.06, alpha=0.52, glow=0.12)
    lid = Q.col("pjar_lid", (0.68, 0.56, 0.18), rough=0.32, metal=0.88)
    pk = Q.col("pickle_green", (0.18, 0.30, 0.07), rough=0.55)
    k.lathe([(0, 0), (0.068, 0), (0.074, 0.02), (0.074, 0.19), (0.060, 0.22), (0.058, 0.235)], gls, n=28)
    k.lathe([(0, 0.008), (0.068, 0.008), (0.068, 0.185), (0, 0.185)], brine, n=24)
    k.lathe([(0, 0.228), (0.063, 0.228), (0.063, 0.248), (0, 0.250)], lid, n=28)
    for i, (ox, oy, oz, tilt) in enumerate(((-0.024, -0.015, 0.095, 16), (0.025, 0.012, 0.102, -14), (0.0, -0.022, 0.118, 8), (-0.012, 0.028, 0.088, -22))):
        k.tube([(ox, oy, oz - 0.065), (ox + 0.006 * math.sin(tilt), oy, oz + 0.062)], 0.020, pk, n=12)
        for j in range(5):
            k.ball((ox + 0.018 * math.cos(i + j * 1.4), oy + 0.018 * math.sin(i + j * 1.4), oz - 0.04 + 0.02 * j), 0.005, pk, 6)
    k.ob(f"{name}_body", root)
    return root


def juice_cup(name="juice_cup", cloudy_green=True):
    k = Q.Kit()
    gls = Q.clear_glass("jcup_glass", (0.94, 0.96, 0.95))
    liq = Q.col("jcup_green" if cloudy_green else "jcup_water", (0.50, 0.68, 0.18) if cloudy_green else (0.72, 0.86, 0.95), rough=0.08, alpha=0.72 if cloudy_green else 0.45, glow=0.14 if cloudy_green else 0.0)
    k.lathe([(0, 0), (0.024, 0), (0.030, 0.068), (0.027, 0.068), (0.022, 0.006), (0, 0.006)], gls, n=24)
    k.lathe([(0, 0.008), (0.022, 0.008), (0.027, 0.052), (0, 0.052)], liq, n=20)
    return k.ob(name)


def stim_box(name="stim_box"):
    k = Q.Kit()
    root = Q.empty(name)
    body = Q.col("stim_body", (0.80, 0.82, 0.84), rough=0.32)
    face = Q.col("stim_face", (0.08, 0.10, 0.12), rough=0.25)
    led = Q.col("stim_led", (0.20, 0.92, 0.50), glow=6.0)
    knob_m = Q.col("stim_knob", (0.18, 0.20, 0.24), rough=0.38, metal=0.5)
    k.box((0.26, 0.18, 0.12), (0, 0, 0.06), body, 0.012)
    k.box((0.22, 0.012, 0.08), (0, -0.090, 0.065), face, 0.004)
    k.box((0.08, 0.004, 0.028), (-0.05, -0.096, 0.075), led, 0.001)
    k.ob(f"{name}_body", root)
    knob = Q.Kit().lathe([(0, 0), (0.020, 0), (0.020, 0.018), (0.016, 0.022), (0, 0.022)], knob_m, axis="Y", n=24).box((0.003, 0.004, 0.015), (0, -0.022, 0.007), led).ob(f"{name}_knob", root, (0.06, -0.092, 0.065))
    return root, knob


def race_runners(S, specs, seed_base=30):
    """Background runners moving along race_street (+y -> -y or -y -> +y). Each spec: (name, x, y0, speed, idx)."""
    for i, (nm, x, y0, spd, pi) in enumerate(specs):
        top, bot, skin = RUNNER_PALETTES[pi % len(RUNNER_PALETTES)]
        mv = moves.run(spd, frm=(x, y0), to=(x, y0 + spd * 8.0), start=S.film[0] - 90, seed=seed_base + i)
        S.person(nm, extra=True, look={"build": "man" if i % 2 == 0 else "woman", "skin": skin, "hair": "#1f1612", "top": top, "bottom": bot, "shoes": "runners"}, seed=seed_base + i, **mv)
