"""Đồ nghề dùng chung cho phim `treadmill` (Why Is Running on a Treadmill Easier?, D-057)."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
import tug_parts as P
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree
from props import Kit, col, empty, grain, mat, put

FPS = 30.0
TAU = math.tau

# ---------------------------------------------------------------- characters
SAM = {
    "build": "man",
    "skin": "#d2a07e",
    "hair": "#251a14",
    "hairdo": "short",
    "top": "tee:#2b6e82",
    "bottom": "shorts:#1d2129",
    "shoes": "runners:#f0f3f7:#2b6e82",
    "socks": "#eceef2",
    "watch": True,
}

PRIYA_OUT = {
    "build": "woman",
    "skin": "#9c6a4a",
    "hair": "#1c1310",
    "hairdo": "ponytail",
    "top": "jacket:#d95d39",
    "bottom": "leggings:#1e222a",
    "shoes": "runners:#edf0f5:#d95d39",
    "socks": "#e8eaee",
}

PRIYA_IN = {
    "build": "woman",
    "skin": "#9c6a4a",
    "hair": "#1c1310",
    "hairdo": "ponytail",
    "top": "tee:#d95d39",
    "bottom": "leggings:#1e222a",
    "shoes": "runners:#edf0f5:#d95d39",
    "socks": "#e8eaee",
}

NEIGHBOR = {
    "build": "woman",
    "skin": "#c89674",
    "hair": "#4a3222",
    "hairdo": "bun",
    "top": "longsleeve:#5a7052",
    "bottom": "leggings:#23262e",
    "shoes": "runners:#dfe3e8:#5a7052",
}

TUNNEL_RUNNER = {
    "build": "man",
    "skin": "#b58462",
    "hair": "#1e1612",
    "hairdo": "buzz",
    "top": "tee:#38506b",
    "bottom": "shorts:#1a1e26",
    "shoes": "runners:#eef1f5:#e07a2f",
}

RESEARCHER = {
    "build": "woman",
    "skin": "#cf9c7c",
    "hair": "#2f221b",
    "hairdo": "bun",
    "suit": "lab",
    "bottom": "trousers:#2a2f38",
    "shoes": "sneakers:#d8dce2",
    "glasses": True,
}

PACER = {
    "build": "man",
    "skin": "#7e5236",
    "hair": "#171210",
    "hairdo": "buzz",
    "top": "tee:#1b2028",
    "bottom": "shorts:#141820",
    "shoes": "runners:#1e222a:#f0542d",
    "socks": "#1b2028",
}

LEAD_RUNNER = {
    "build": "man",
    "skin": "#6b4228",
    "hair": "#14100e",
    "hairdo": "buzz",
    "top": "tee:#f0f2f5",
    "bottom": "shorts:#dfe3e8",
    "shoes": "runners:#f5f7fa:#e84f2a",
    "socks": "#f0f2f5",
}

CYC_LEFT = {
    "build": "man",
    "skin": "#c99674",
    "hair": "#2b1d14",
    "hairdo": "short",
    "top": "tee:#a83c32",
    "bottom": "shorts:#1c2028",
    "shoes": "runners:#e8ecf0:#a83c32",
}

CYC_RIGHT = {
    "build": "man",
    "skin": "#b6805c",
    "hair": "#1c1512",
    "hairdo": "short",
    "top": "tee:#2d6f85",
    "bottom": "shorts:#1c2028",
    "shoes": "runners:#e8ecf0:#2d6f85",
}

EXTRA_ROAD = {
    "build": "man",
    "skin": "#c28c68",
    "hair": "#362820",
    "hairdo": "short",
    "top": "jacket:#4d5c6c",
    "bottom": "trousers:#2c313a",
    "shoes": "boots:#35281e",
    "scarf": "#c94c38",
}


# ---------------------------------------------------------------- helpers
def clamp01(x):
    return max(0.0, min(1.0, float(x)))


def mix_v(a, b, t):
    return a.lerp(b, clamp01(t))


def ramp(f, f0, f1):
    """Smooth 0→1 step using moves.st5 (avoids banned def smooth/ease)."""
    if f1 <= f0:
        return 1.0 if f >= f1 else 0.0
    return moves.st5(clamp01((f - f0) / (f1 - f0)))


def _alpha_mat(name, color, strength=1.0, rough=0.45):
    def make(n):
        m, nt, p = R._nodes(n)
        p.inputs["Base Color"].default_value = (*color[:3], 1.0)
        p.inputs["Roughness"].default_value = rough
        p.inputs["Emission Color"].default_value = (*color[:3], 1.0)
        p.inputs["Emission Strength"].default_value = strength
        val = nt.nodes.new("ShaderNodeValue")
        val.name = "alpha"
        val.outputs[0].default_value = 0.25
        nt.links.new(val.outputs[0], p.inputs["Alpha"])
        return m
    return mat(name, make)


def _set_alpha(m, S, fn):
    node = m.node_tree.nodes.get("alpha")
    if node:
        S.value(node.outputs[0], "default_value", fn)


def _glow_mat(name, color, strength=2.5, rough=0.25):
    return col(name, color, rough=rough, glow=strength)


# ---------------------------------------------------------------- custom gym-window world
def gym_window(S, *, time="morning", window_side="E", people_bg=True, mirror=True, warm_boost=1.0):
    """Second-floor modern gym with large panoramic window overlooking a windy winter avenue.

    Inside floor z=0, hero treadmill typically at (0, 0, 0) facing -y (yaw=0) or angled.
    Exterior avenue lies at x > 3.6 (window wall at x = 3.25) running along Y, floor z = 0.0
    so Priya runs smoothly at x ≈ 4.65 right beyond the crystal-clear window glass!
    """
    places.begin(S, far=320.0, exposure=0.26)
    places.dome(
        S,
        sun=(72, 16),
        nishita=0.095,
        air=(0.66, 0.72, 0.82),
        sunny=(1.85, 1.48, 1.06),
        clouds=0.52,
        lit=(1.2, 1.05, 0.92),
    )

    k = Kit()
    wal = places.plaster("gw_wall", (0.145, 0.148, 0.156))
    wal_light = places.plaster("gw_wall_l", (0.30, 0.295, 0.288))
    rub = grain("gw_rubber", (0.018, 0.018, 0.020), (0.048, 0.048, 0.052), scale=10, bump=0.22, dist=0.002, rough=0.70)
    ceil = col("gw_ceil", (0.042, 0.044, 0.048), rough=0.82)
    blk = col("gw_black", (0.020, 0.021, 0.024), rough=0.40, metal=0.4)
    al = col("gw_alu", (0.46, 0.47, 0.48), rough=0.26, metal=1.0)
    oak = places.oak("gw_oak", (0.36, 0.25, 0.15), (0.54, 0.41, 0.26), "Y", 0.5)
    accent = col("gw_accent", (0.72, 0.26, 0.08), rough=0.45)

    # Interior shell: x in [-4.0, 3.25], y in [-5.8, 5.2], h = 3.45
    x0, x1, y0, y1, h = -4.0, 3.25, -5.8, 5.2, 3.45
    k.box((x1 - x0 + 0.3, y1 - y0 + 0.3, 0.10), ((x0 + x1) / 2, (y0 + y1) / 2, -0.05), rub)
    k.box((x1 - x0 + 0.3, y1 - y0 + 0.3, 0.12), ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.06), ceil)
    # West, North, South walls
    k.box((0.18, y1 - y0, h), (x0 - 0.09, (y0 + y1) / 2, h / 2), wal)
    k.box((x1 - x0, 0.18, h), ((x0 + x1) / 2, y1 + 0.09, h / 2), wal_light)
    k.box((x1 - x0, 0.18, h), ((x0 + x1) / 2, y0 - 0.09, h / 2), wal)

    # Floor rubber seam lines
    for x in np.arange(-3.0, 3.0, 1.0):
        k.box((0.004, y1 - y0, 0.001), (x, (y0 + y1) / 2, 0.0005), blk)
    for y in np.arange(-5.0, 5.0, 1.0):
        k.box((x1 - x0, 0.004, 0.001), ((x0 + x1) / 2, y, 0.0005), blk)

    # East panoramic window wall at x = 3.25 (clear glass so Priya outside reads crisply!)
    k.box((0.18, y1 - y0, 0.28), (x1, (y0 + y1) / 2, 0.14), blk)
    k.box((0.18, y1 - y0, 0.36), (x1, (y0 + y1) / 2, h - 0.18), blk)
    for my in (-5.6, -2.8, 0.0, 2.8, 5.0):
        k.box((0.10, 0.075, h - 0.54), (x1, my, 0.28 + (h - 0.54) / 2), blk, 0.008)
    k.box((0.05, y1 - y0, 0.045), (x1, (y0 + y1) / 2, 2.98), blk, 0.004)
    # Single flat clear glass pane (use clear_glass, NEVER Q.glass!)
    k.add(
        [(x1, y0 + 0.1, 0.28), (x1, y1 - 0.1, 0.28), (x1, y1 - 0.1, h - 0.36), (x1, y0 + 0.1, h - 0.36)],
        [(0, 1, 2, 3)],
        Q.clear_glass("gw_pane", (0.90, 0.96, 0.98)),
        False,
    )

    # Mirrors on West wall (optional)
    if mirror:
        for i in range(4):
            k.box((0.015, 1.80, 2.20), (x0 + 0.015, -3.0 + 1.84 * i, 1.32), col("gw_mirror", (0.84, 0.87, 0.88), rough=0.018, metal=1.0), 0.003)

    # Warm oak slat feature panel + dumbbell rack along North back wall
    for i in range(18):
        k.box((0.06, 0.04, 2.55), (-3.5 + 0.18 * i, y1 - 0.02, 1.32), oak, 0.004)
    for sx in (-1.2, 1.2):
        k.box((0.06, 0.48, 0.05), (sx - 0.2, y1 - 0.62, 0.025), blk, 0.008)
        k.box((0.06, 0.07, 1.05), (sx - 0.2, y1 - 0.50, 0.52), blk, 0.008, (0.16, 0, 0))
    for lv, (z, y, kg) in enumerate(((0.90, y1 - 0.52, 6), (0.58, y1 - 0.60, 12))):
        k.box((2.50, 0.06, 0.045), (-0.2, y, z - 0.04), blk, 0.006, (0.28, 0, 0))
        me = Q._dumbbell_mesh(kg)
        cnt = 9 if lv == 0 else 7
        for i in range(cnt):
            p = Vector((-1.32 + 2.24 * i / max(1, cnt - 1), y, z + 0.03 + 0.014 * kg ** 0.5))
            put(f"gw_db{lv}_{i}", me, None, p, (0.28, 0, math.pi / 2))

    # Ceiling LED linear bars & HVAC duct
    led_w = col("gw_led_w", (1.0, 0.88, 0.72), glow=8.5)
    led_c = col("gw_led_c", (0.55, 0.78, 1.0), glow=6.5)
    for x, m_ in ((-2.1, led_w), (0.1, led_w), (2.0, led_c)):
        k.box((0.06, 8.6, 0.028), (x, -0.3, h - 0.24), m_)
        k.box((0.09, 8.64, 0.024), (x, -0.3, h - 0.215), blk)
    k.tube([(-3.2, y0, h - 0.14), (-3.2, y1, h - 0.14)], 0.13, col("gw_duct", (0.12, 0.125, 0.135), rough=0.45, metal=0.5), n=16)

    # Subtle foreground/midground props: kettlebells, yoga mat, towel hook
    yoga = col("gw_yoga", (0.08, 0.24, 0.25), rough=0.86)
    k.box((0.62, 1.72, 0.010), (-2.35, 1.35, 0.005), yoga, 0.003, (0, 0, 0.06))
    k.box((0.62, 1.72, 0.010), (-2.35, -0.85, 0.005), col("gw_yoga2", (0.34, 0.18, 0.14), rough=0.86), 0.003, (0, 0, -0.05))
    k.ball((2.45, 2.95, 0.105), 0.105, accent, 18, (1, 1, 0.90))
    k.tube([(2.38, 2.95, 0.16), (2.37, 2.95, 0.27), (2.45, 2.95, 0.295), (2.53, 2.95, 0.27), (2.52, 2.95, 0.16)], 0.016, blk, res=4)
    # Plant pot near north corner
    k.lathe([(0, 0), (0.16, 0), (0.20, 0.38), (0.18, 0.40), (0, 0.40)], col("gw_pot", (0.28, 0.26, 0.24), rough=0.6), (2.65, 4.35, 0), n=20)
    for i in range(9):
        a = i * TAU / 9
        k.box((0.09, 0.34, 0.012), (2.65 + 0.14 * math.cos(a), 4.35 + 0.14 * math.sin(a), 0.68 + 0.12 * (i % 3)), col("gw_leaf", (0.09, 0.24, 0.11), rough=0.55), 0.003, (0.35, 0, a))
    # Subtle window sill handrail bar for safety (modern thin steel)
    k.tube([(x1 - 0.12, y0 + 0.1, 0.92), (x1 - 0.12, y1 - 0.1, 0.92)], 0.014, al, n=10)
    k.ob("gw_interior")

    # ---------------- EXTERIOR WINDY WINTER AVENUE (x > 3.25) ----------------
    ke = Kit()
    pave = places.tiles("gw_pave", (0.34, 0.335, 0.325), (0.15, 0.15, 0.145), (0.60, 0.40), 0.68, 0.4)
    road = places.asphalt_mat("gw_road", wet=0.18)
    curb_mat = grain("gw_curb", (0.28, 0.275, 0.265), (0.42, 0.41, 0.39), scale=8, bump=0.25, rough=0.72)
    ke.box((2.95, 160, 0.12), (4.78, 25, -0.06), pave)  # pavement right outside window
    ke.box((0.16, 160, 0.16), (6.26, 25, -0.075), curb_mat, 0.01)
    ke.box((10.0, 160, 0.12), (11.3, 25, -0.18), road)
    for i in range(30):
        ke.box((0.12, 2.2, 0.005), (11.2, -30 + 5.2 * i, -0.118), col("gw_line", (0.66, 0.65, 0.60), rough=0.5))
    ke.box((4.0, 160, 0.12), (18.2, 25, -0.06), pave)
    ke.ob("gw_exterior")

    # Opposite buildings & winter bare trees
    for i in range(7):
        st_, c_ = (("brick", (0.34, 0.19, 0.13)), ("flat", (0.46, 0.42, 0.36)), ("glass", (0.14, 0.17, 0.20)), ("brick", (0.40, 0.28, 0.20)))[i % 4]
        put(f"gw_opp{i}", places.tower(80 + i % 4, 5, 5 + (i % 3) * 2, 11, 0.12, c_, st_, 3.0, shop=True), None, (19.6, -24 + 15.2 * i, 0), (0, 0, -math.pi / 2))
    places.trees(S, "gw_trees", [(6.0, -4.5 + 9.2 * i, 0, 0.78) for i in range(8)] + [(16.6, -2.0 + 9.8 * i, 0, 0.78) for i in range(8)], "oak", "bare", variants=2)
    places.skyline("gw_sky", y=135, n=10, width=160, lit=0.06, tall=(10, 28), x=14.0, deep=55)

    # Lighting: cool crisp winter exterior + warm soft gym key so faces always read cleanly
    places.sunlight((74, 18), 4.8, (1.0, 0.89, 0.76), 1.0)
    places.soft((-1.6, -3.4, 2.35), (0.3, 0.0, 1.25), 95 * warm_boost, (1.0, 0.86, 0.70), 1.6)
    places.soft((2.6, -2.6, 2.1), (0.2, 0.0, 1.2), 68, (0.76, 0.88, 1.0), 1.8)
    R.area((0.1, 0.2, h - 0.30), (0.1, 0.2, 0.0), 65 * warm_boost, (1.0, 0.88, 0.72), 3.0, size_y=4.8).visible_camera = False
    places.soft((4.8, -3.8, 2.2), (4.65, 0.2, 1.25), 88, (0.94, 0.96, 1.0), 2.0)

    if people_bg:
        Q.bystander(S, lambda g: (-2.45, 2.75, 165, 0), "stand", shirt=(0.38, 0.42, 0.48), pants=(0.04, 0.045, 0.06), seed=14, name="gw_bg_man")

    places.haze(S)
    return {"window_x": x1, "priya_x": 4.75, "floor_h": h}


# ---------------------------------------------------------------- custom props
def gym_fan(S, name="gym_fan", at=(-0.95, -1.25, 0.0), yaw=0.0, spin_fn=None, head_yaw_fn=None, blade_r=0.28):
    """Modern matte-black standing gym floor fan with oscillating head and spinning blades."""
    root = empty(name, at)
    root.rotation_quaternion = Euler((0, 0, math.radians(yaw))).to_quaternion()
    blk = col(f"{name}_blk", (0.024, 0.026, 0.030), rough=0.38, metal=0.4)
    al = col(f"{name}_al", (0.48, 0.50, 0.52), rough=0.25, metal=1.0)
    accent = col(f"{name}_acc", (0.14, 0.55, 0.72), rough=0.35, glow=0.4)

    kb = Kit()
    kb.lathe([(0, 0), (0.24, 0), (0.24, 0.025), (0.18, 0.045), (0, 0.05)], blk, n=32)
    kb.tube([(0, 0, 0.04), (0, 0, 1.02)], 0.022, blk, n=14)
    kb.tube([(0, 0, 0.65), (0, 0, 0.96)], 0.017, al, n=12)
    kb.box((0.06, 0.09, 0.08), (0, 0, 0.78), blk, 0.01)
    kb.ob(f"{name}_base", root)

    head = empty(f"{name}_head", (0, 0, 1.04), root)
    kh = Kit()
    # Shroud & motor housing pointing toward +y (at runner at origin if fan sits at -y)
    kh.lathe([(0, -0.14), (0.08, -0.13), (0.095, -0.02), (0, -0.02)], blk, axis="Y", n=24)
    for z in (blade_r + 0.02, blade_r + 0.04):
        kh.lathe([(z - 0.008, -0.05), (z, -0.05), (z, 0.08), (z - 0.008, 0.08), (z - 0.008, -0.05)], al if z > blade_r + 0.03 else blk, axis="Y", n=40)
    # Protective grill spokes
    for i in range(12):
        a = i * TAU / 12
        kh.tube([(0.03 * math.cos(a), 0.085, 0.03 * math.sin(a)), ((blade_r + 0.02) * math.cos(a), 0.085, (blade_r + 0.02) * math.sin(a))], 0.003, al, n=5)
    for rr in (0.10, 0.18, 0.25):
        kh.tube([(rr * math.cos(a), 0.085, rr * math.sin(a)) for a in np.linspace(0, TAU, 29)], 0.0025, al, n=4)
    kh.lathe([(0.04, 0.082), (0.04, 0.092), (0, 0.092)], accent, axis="Y", n=20)
    kh.ob(f"{name}_cage", head)

    # Spinning blades
    kbl = Kit()
    kbl.lathe([(0, -0.02), (0.048, -0.02), (0.045, 0.03), (0, 0.03)], blk, axis="Y", n=20)
    for i in range(5):
        a = i * TAU / 5
        rows = [
            [(e * (0.045 + 0.028 * u) * math.cos(0.65 - 0.35 * u), e * (0.045 + 0.028 * u) * math.sin(0.65 - 0.35 * u), 0.04 + (blade_r - 0.05) * u) for e in (-1, 0, 1)]
            for u in np.linspace(0, 1, 6)
        ]
        kbl.grid(rows, col(f"{name}_blade", (0.10, 0.12, 0.15), rough=0.30, metal=0.4), mx=Matrix.Rotation(a, 4, "Y"))
    blades = kbl.ob(f"{name}_blades", head)
    blades.location = (0, 0.01, 0)

    if head_yaw_fn is not None:
        S.move(head, lambda g: Matrix.Translation((0, 0, 1.04)) @ Matrix.Rotation(math.radians(head_yaw_fn(g)), 4, "Z"))
    if spin_fn is not None:
        Q.roll(S, blades, spin_fn, (0, 0.01, 0), "Y")
    return {"root": root, "head": head, "blades": blades}


def mist_ribbons(S, name, *, count=18, color=(0.82, 0.92, 1.0), glow=0.85, alpha=0.11,
                 length=2.4, width=0.008, speed=2.6, origin=(0, 0, 1.15), spread=(1.2, 1.4),
                 part_x=0.0, alpha_fn=None, seed=7):
    """Vệt gió: sợi rất mảnh, vút tắt ở hai đầu, chạy thẳng theo +y, chỉ thoáng thấy."""
    rn = np.random.default_rng(seed)
    m = _alpha_mat(f"mist_{name}", color, strength=glow, rough=0.4)
    if alpha_fn is not None:
        _set_alpha(m, S, lambda g: 2.2 * alpha_fn(g))
    else:
        m.node_tree.nodes["alpha"].outputs[0].default_value = 2.2 * alpha
    obs, (ox, oy, oz), (sx, sz) = [], origin, spread
    us = np.linspace(0, 1, 14)
    for i in range(count):
        rx, rz, ph, ln = float(rn.uniform(-sx, sx)), float(rn.uniform(-sz * 0.5, sz * 0.5)), float(rn.uniform(0, 4.8)), length * float(rn.uniform(0.10, 0.34))
        a, b = rn.uniform(-0.012, 0.012, 2)
        ob = Kit().tube([(rx + a * math.sin(2.4 * u), (u - 0.5) * ln, rz + b * math.sin(3.0 * u)) for u in us], width * 0.20, m, n=5, radii=[0.05 + math.sin(math.pi * u) for u in us]).ob(f"{name}_{i}")
        ob.visible_shadow = False
        v0 = speed * float(rn.uniform(0.85, 1.2))
        S.move(ob, lambda g, p=ph, v=v0: Vector((ox, oy + (((g / FPS) * v + p) % 4.8) - 2.4, oz)))
        obs.append(ob)
    return obs


def blowing_leaves(S, name, *, window_x=3.25, count=14, at_y=0.0, gust_fn=None, seed=9):
    """Leaves and a fluttering paper cup slapping against the cold window glass."""
    rn = np.random.default_rng(seed)
    leaf_cols = ((0.55, 0.24, 0.08), (0.64, 0.42, 0.12), (0.42, 0.18, 0.07))
    obs = []
    for i in range(count):
        k = Kit()
        c_ = leaf_cols[i % len(leaf_cols)]
        rows = []
        for u in np.linspace(0, 1, 9):                                             # phiến lá nhọn đầu, gập theo gân giữa, có cuống
            wd = 0.030 * math.sin(math.pi * min(1.0, u ** 0.62)) + 0.0004
            rows.append([(-0.045 + 0.085 * u, x_ * wd, 0.30 * abs(x_) * wd + 0.010 * math.sin(3 * u)) for x_ in np.linspace(-1, 1, 7)])
        lm = col(f"{name}_lc{i % 3}", c_, rough=0.6)
        k.grid(rows, lm).tube([(-0.045, 0, 0), (-0.068, 0.002, 0.004)], 0.0012, lm, n=5)
        ob = k.ob(f"{name}_leaf{i}")
        y0 = float(rn.uniform(at_y - 1.5, at_y + 1.5))
        z0 = float(rn.uniform(0.65, 2.05))
        dx = float(rn.uniform(0.06, 0.65))
        spd = float(rn.uniform(2.8, 4.4))
        ph = float(rn.uniform(0.0, 5.0))
        def loc(g, y0=y0, z0=z0, dx=dx, spd=spd, ph=ph, i=i):
            t = g / FPS
            slap = gust_fn(g) if gust_fn else 1.0
            x = window_x + 0.05 + dx * (1.0 - 0.85 * slap) + 0.04 * math.sin(t * 7.0 + i)
            y = y0 + (((t * spd + ph) % 4.0) - 2.0) * (1.0 - 0.65 * slap)
            z = z0 + 0.14 * math.sin(t * 4.5 + ph)
            rot = Euler((0.6 * math.sin(t * 6 + i), 1.35 + 0.3 * math.cos(t * 5 + i), t * 2.5 + i)).to_matrix().to_4x4()
            return Matrix.Translation((x, y, z)) @ rot
        S.move(ob, loc)
        obs.append(ob)
    cup = Q.paper_cup(name=f"{name}_cup")
    def cup_loc(g):
        t = g / FPS
        slap = gust_fn(g) if gust_fn else 1.0
        x = window_x + 0.10 + 0.50 * (1.0 - 0.90 * slap)
        y = at_y + 0.32 + 0.25 * math.sin(t * 2.1)
        z = 1.24 + 0.12 * math.cos(t * 3.0)
        return Matrix.Translation((x, y, z)) @ Euler((0.5, -1.2, 0.8 + t * 1.4)).to_matrix().to_4x4()
    S.move(cup.root, cup_loc)
    return obs + [cup.root]


def coin_prop(name="coin", at=(0.45, -0.82, 0.002)):
    """Dropped brass coin beside treadmill foot for 1% tilt scale reference."""
    brass = col(f"{name}_mat", (0.78, 0.60, 0.24), rough=0.22, metal=1.0)
    k = Kit().lathe([(0, 0), (0.014, 0), (0.014, 0.003), (0, 0.003)], brass, n=28)
    return k.ob(name, None, at)


def sweat_beads(S, name, who, *, count=46, seed=5, run=5, wet=0.0):
    """Mồ hôi thật: giọt nước trong, dẹt, ép sát da mặt (bắn tia vào lưới da lúc đứng gốc), dày ở trán và môi trên; vài giọt chảy xuống để lại vệt ướt."""
    head, trees = who, []
    for ob in [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "MESH"]:
        v = [q.co for q in ob.data.vertices]
        fs = [tuple(q.vertices) for q in ob.data.polygons if 1.40 < v[q.vertices[0]].z < 1.68 and v[q.vertices[0]].y < -0.02]
        if fs and "bone" not in ob.name and "flesh" not in ob.name:
            trees.append(BVHTree.FromPolygons(v, fs))
            for m in {q.material for q in ob.material_slots if wet and q.material and "skin" in q.material.name}:   # da ướt bóng: thứ làm người xem thấy "đẫm mồ hôi" trước cả giọt nước
                for p in [q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"]:
                    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = wet, 0.16

    def skin(x, z):
        hit = [h for h in (t.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)), 0.62) for t in trees) if h[0]]
        return min(hit, key=lambda h: h[0].y) if hit else None
    rn, water = np.random.default_rng(seed), col(f"{name}_water", (0.93, 0.88, 0.85), rough=0.01, coat=1.0)
    eye = float(moves.J["eyes"][2]) if "eyes" in moves.J else 1.545
    nt = water.node_tree                                                           # giọt nước nhỏ trên da: thấy da xuyên qua, đốm sáng phía đèn, lưỡi liềm sáng phía đối diện; thuỷ tinh thật thì ánh sáng không lọt tới da, giọt đen như vảy
    clear, lit, add, geo = (nt.nodes.new(f"ShaderNode{q}") for q in ("BsdfTransparent", "Emission", "AddShader", "NewGeometry"))

    def facing(way, lo, hi, a, b):
        dot, ramp_ = nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeMapRange")
        dot.operation, dot.inputs[1].default_value, ramp_.interpolation_type = "DOT_PRODUCT", Vector(way).normalized(), "SMOOTHSTEP"
        for k, x in enumerate((lo, hi, a, b)):
            ramp_.inputs[k + 1].default_value = x
        nt.links.new(geo.outputs["Normal"], dot.inputs[0])
        nt.links.new(dot.outputs["Value"], ramp_.inputs[0])
        return ramp_.outputs[0]
    glow = nt.nodes.new("ShaderNodeMath")
    nt.links.new(facing((-0.42, -0.78, 0.46), 0.955, 0.985, 0.0, 3.2), glow.inputs[0])
    nt.links.new(facing((0.40, -0.40, -0.82), 0.70, 0.97, 0.0, 0.30), glow.inputs[1])
    nt.links.new(facing((-0.42, -0.45, 0.80), 0.55, 1.0, 1.0, 0.80), clear.inputs["Color"])
    lit.inputs["Color"].default_value = (1.0, 0.95, 0.90, 1)
    for a, b in ((glow.outputs[0], lit.inputs["Strength"]), (clear.outputs[0], add.inputs[0]), (lit.outputs[0], add.inputs[1]), (add.outputs[0], next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL").inputs[0])):
        nt.links.new(a, b)
    done = 0
    while done < count:
        u = rn.uniform()
        if u < 0.62:                                                               # trán, thái dương
            x, z = rn.uniform(-0.050, 0.050), eye + rn.uniform(0.022, 0.043)
        elif u < 0.80:                                                             # môi trên, cằm
            x, z = rn.uniform(-0.022, 0.022), eye - rn.uniform(0.048, 0.056)
        else:                                                                      # gò má, cạnh cổ
            x, z = rn.choice((-1, 1)) * rn.uniform(0.036, 0.056), eye - rn.uniform(0.020, 0.070)
        done += 1
        rr, slide = 0.0014 + 0.0019 * rn.uniform() ** 2, done <= run
        if slide:
            x, z, rr = float(rn.uniform(-0.046, 0.046)), eye + 0.042, 0.0029
        ob = R.ball((0, 0, 0), rr, water, 14)
        ob.name, ob.visible_shadow = f"{name}_{done}", False
        t0, v = rn.uniform(0, 2.0), rn.uniform(0.010, 0.022)

        def loc(g, x=float(x), z=float(z), slide=slide, t0=t0, v=v):
            q = z - (v * max(0.0, (g - S.film[0]) / FPS - t0 * 0.6) if slide else 0.0)
            h = skin(x, q)
            if h is None:
                return Matrix.Scale(0.0001, 4)
            n = h[1] if h[1].y < 0 else -h[1]
            m3 = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
            return S.bone(head, "head", g) @ Matrix.Translation(h[0]) @ m3 @ Matrix.Diagonal((1.0, 1.45 if slide else 1.0, 0.60, 1.0))
        S.move(ob, loc, scale=True)


def board(S, name, rows, at, yaw=0.0, *, w=0.62):
    """Bảng số trong phòng thí nghiệm. rows = [(màu, [chuỗi số], step(g), [vạch đang sáng](g) hoặc None)]."""
    face = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    h = 0.20 * len(rows) + 0.08
    k = Kit().box((w, 0.03, h), (0, 0.018, 0), col("brd_face", (0.010, 0.012, 0.015), rough=0.25, coat=0.6), 0.012)
    k.box((w + 0.025, 0.03, h + 0.025), (0, 0.024, 0), col("brd_edge", (0.30, 0.31, 0.32), rough=0.3, metal=0.9), 0.014)
    k.ob(f"{name}_case").matrix_world = face
    for j, (c, texts, step, bars) in enumerate(rows):
        z, led = h / 2 - 0.14 - 0.20 * j, col(f"{name}_led{j}", c, glow=2.4)
        for i, t in enumerate(texts):
            ob = P.digits(t, led, (0, 0, 0), 0.115, f"{name}_{j}_{i}")
            wide = len(t) * 0.115 * 0.76
            S.move(ob, lambda g, i=i, z=z, wide=wide, step=step, bars=bars: face @ Matrix.Translation((-wide / 2 if bars is None else -w / 2 + 0.05, -0.002, z - 0.055)) @ Matrix.Scale(1.0 if step(g) == i else 0.0001, 4), scale=True)
        if bars is not None:
            for i in range(4):
                ob = Kit().box((0.070, 0.004, 0.115), (0, 0, 0), led, 0.006).ob(f"{name}_bar{j}{i}")
                S.move(ob, lambda g, i=i, z=z, bars=bars: face @ Matrix.Translation((-w / 2 + 0.23 + 0.092 * i, -0.002, z)) @ Matrix.Scale(1.0 if i < bars(g) else 0.0001, 4), scale=True)


def spin_bike(S, name="spin_bike", at=(0, 0, 0), yaw=0.0, accent=(0.85, 0.25, 0.12), pedal_fn=None):
    """Modern indoor stationary exercise bike with glowing flywheel and handle screen."""
    root = empty(name, at)
    root.rotation_quaternion = Euler((0, 0, math.radians(yaw))).to_quaternion()
    blk = col(f"{name}_blk", (0.025, 0.027, 0.032), rough=0.35, metal=0.5)
    al = col(f"{name}_al", (0.50, 0.52, 0.54), rough=0.24, metal=1.0)
    acc = col(f"{name}_acc", accent, rough=0.30, coat=0.6)
    k = Kit()
    # Base stabilizers
    k.box((0.52, 0.07, 0.045), (0, -0.52, 0.022), blk, 0.01).box((0.52, 0.07, 0.045), (0, 0.44, 0.022), blk, 0.01)
    k.box((0.08, 1.02, 0.055), (0, -0.04, 0.045), blk, 0.01)
    # Frame posts
    k.tube([(0, 0.02, 0.07), (0, 0.14, 0.88)], 0.030, blk, n=12)
    k.tube([(0, -0.05, 0.28), (0, -0.44, 0.96)], 0.030, blk, n=12)
    k.tube([(0, -0.02, 0.26), (0, -0.42, 0.34)], 0.026, acc, n=10)
    # Saddle
    k.box((0.15, 0.26, 0.055), (0, 0.15, 0.92), blk, 0.022)
    # Handlebars & small tablet console
    k.tube([(-0.22, -0.40, 1.02), (0, -0.45, 0.99), (0.22, -0.40, 1.02)], 0.018, blk, n=10)
    k.box((0.26, 0.018, 0.17), (0, -0.46, 1.13), blk, 0.008, (-0.35, 0, 0))
    k.box((0.23, 0.004, 0.14), (0, -0.45, 1.13), col(f"{name}_scr", (0.12, 0.42, 0.56), glow=1.4), 0.0, (-0.35, 0, 0))
    k.ob(f"{name}_body", root)

    # Spinning flywheel at front (-y)
    kw = Kit()
    kw.lathe([(0.16, -0.025), (0.23, -0.025), (0.23, 0.025), (0.16, 0.025), (0.16, -0.025)], al, axis="X", n=40)
    kw.lathe([(0, -0.028), (0.16, -0.028), (0.16, 0.028), (0, 0.028)], acc, axis="X", n=32)
    fw = kw.ob(f"{name}_flywheel", root, (0, -0.42, 0.36))
    if pedal_fn is not None:
        Q.roll(S, fw, lambda g: pedal_fn(g) * 2.4, (0, -0.42, 0.36), "X")
    return {"root": root, "flywheel": fw}


