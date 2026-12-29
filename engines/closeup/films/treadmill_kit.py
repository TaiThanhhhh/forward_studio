"""Đồ nghề dùng chung cho phim `treadmill` (Why Is Running on a Treadmill Easier?, D-057)."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector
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
    """Thin luminous airflow ribbons — NEVER white dot snow! Moves along +y by default."""
    rn = np.random.default_rng(seed)
    m = _alpha_mat(f"mist_{name}", color, strength=glow, rough=0.4)
    if alpha_fn is not None:
        _set_alpha(m, S, alpha_fn)
    else:
        m.node_tree.nodes["alpha"].outputs[0].default_value = alpha
    obs = []
    ox, oy, oz = origin
    sx, sz = spread
    for i in range(count):
        rx = float(rn.uniform(-sx, sx))
        if part_x > 0 and abs(rx) < 0.08:
            rx = 0.08 if rx >= 0 else -0.08
        rz = float(rn.uniform(-sz * 0.5, sz * 0.5))
        phase = float(rn.uniform(0.0, 4.8))
        pts = []
        for s in range(10):
            u = s / 9.0
            y = (u - 0.5) * length
            curve = part_x * math.exp(-((y * 1.4) ** 2)) * (1.0 if rx >= 0 else -1.0) / (0.35 + abs(rx))
            pts.append((rx + curve, y, rz + 0.03 * math.sin(u * TAU + i)))
        ob = R.tube(f"{name}_{i}", pts, width * float(rn.uniform(0.65, 1.35)), m, res=4, bevel=3)
        ob.location = (ox, oy, oz)
        S.move(
            ob,
            lambda g, p=phase, ox=ox, oy=oy, oz=oz: Vector(
                (ox, oy + (((g / FPS) * speed + p) % 4.8) - 2.4, oz)
            ),
        )
        obs.append(ob)
    return obs


def bow_wave_arcs(S, name, *, at=(0, -0.35, 1.15), color=(0.76, 0.90, 1.0), glow=1.1, alpha=0.16,
                  alpha_fn=None, spread=0.52, count=6, width=0.007, pulse_speed=3.5):
    """Curved translucent air-parting ribbons bowing smoothly left/right around a runner's chest."""
    m = _alpha_mat(f"bow_{name}", color, strength=glow, rough=0.35)
    if alpha_fn is not None:
        _set_alpha(m, S, alpha_fn)
    else:
        m.node_tree.nodes["alpha"].outputs[0].default_value = alpha
    obs = []
    ax, ay, az = at
    for i in range(count):
        zf = (i - (count - 1) / 2.0) * 0.14
        for side in (-1, 1):
            pts = [
                (side * (0.04 + 0.05 * s), -0.36 + 0.22 * s, zf)
                if s < 2
                else (side * (0.14 + spread * ((s - 1) / 6.0) ** 0.78), -0.14 + 0.28 * (s - 1), zf + 0.03 * math.sin(s + i))
                for s in range(8)
            ]
            ob = R.tube(f"{name}_{i}_{'R' if side < 0 else 'L'}", pts, width, m, res=5, bevel=3)
            ob.location = (ax, ay, az)
            if pulse_speed > 0:
                S.move(
                    ob,
                    lambda g, i=i, ax=ax, ay=ay, az=az: Vector(
                        (ax, ay + 0.12 * math.sin(g / FPS * pulse_speed + i * 0.6), az)
                    ),
                )
            obs.append(ob)
    return obs


def packed_mist_balls(S, name, *, count_fn, origin=(0, -0.35, 1.18), color=(0.76, 0.90, 1.0), glow=1.8):
    """Luminous packed mist spheres launched into runner's chest in wind tunnel (1x vs 4x cost!)."""
    m = _alpha_mat(f"pball_{name}", color, strength=glow, rough=0.2)
    m.node_tree.nodes["alpha"].outputs[0].default_value = 0.22
    balls = []
    ox, oy, oz = origin
    for i in range(4):
        ob = R.ball((ox, oy - 1.5, oz), 0.072, m, 20)
        def loc(g, i=i):
            active = i < int(round(count_fn(g)))
            if not active:
                return Matrix.Translation((ox, oy, -5.0)) @ Matrix.Scale(0.01, 4)
            u = ((g / FPS) * 1.45 + i * 0.25) % 1.0
            y = oy - 1.65 + 1.55 * u
            spread_x = (i - 1.5) * 0.14 if count_fn(g) > 1.5 else 0.0
            spread_z = ((i % 2) - 0.5) * 0.13 if count_fn(g) > 1.5 else 0.0
            sc = 0.72 + 0.48 * math.sin(u * math.pi)
            return Matrix.Translation((ox + spread_x, y, oz + spread_z)) @ Matrix.Scale(sc, 4)
        S.move(ob, loc, scale=True)
        balls.append(ob)
    return balls


def blowing_leaves(S, name, *, window_x=3.25, count=14, at_y=0.0, gust_fn=None, seed=9):
    """Leaves and a fluttering paper cup slapping against the cold window glass."""
    rn = np.random.default_rng(seed)
    leaf_cols = ((0.55, 0.24, 0.08), (0.64, 0.42, 0.12), (0.42, 0.18, 0.07))
    obs = []
    for i in range(count):
        k = Kit()
        c_ = leaf_cols[i % len(leaf_cols)]
        k.grid([[(-0.04 + 0.08 * u, 0.025 * math.sin(u * math.pi) * v, 0.004 * math.sin(u * math.pi)) for v in (-1, 0, 1)] for u in np.linspace(0, 1, 5)], col(f"{name}_lc{i % 3}", c_, rough=0.6))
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


def sweat_beads(S, name, head_fn, *, drop_f=None, count=8, dry=False):
    """Glistening sweat droplets seated tight on forehead/chin + optional evaporation wisps."""
    m = col(f"{name}_water", (0.62, 0.74, 0.84), rough=0.05, coat=1.0, glow=0.08)
    offsets = [
        (-0.036, -0.024, 0.056), (0.028, -0.026, 0.060), (-0.010, -0.028, 0.048),
        (0.044, -0.018, 0.038), (-0.046, -0.018, 0.028), (0.016, -0.027, 0.054),
        (-0.024, -0.026, 0.042), (0.004, -0.029, 0.062),
    ]
    obs = []
    for i in range(min(count, len(offsets))):
        ox, oy, oz = offsets[i]
        ob = R.ball((0, 0, 0), 0.0028, m, 12)
        def loc(g, ox=ox, oy=oy, oz=oz, i=i):
            p = head_fn(g)
            t = g / FPS
            slide = 0.014 * ((t * 0.6 + i * 0.2) % 1.0) if not dry else 0.0
            sc = 1.0 if not dry else max(0.25, 1.0 - 0.7 * ((t * 0.9 + i * 0.3) % 1.0))
            return Matrix.Translation(p + Vector((ox, oy, oz - slide))) @ Matrix.Scale(sc, 4)
        S.move(ob, loc, scale=True)
        obs.append(ob)
    if drop_f is not None:
        drop = R.ball((0, 0, 0), 0.0055, m, 14)
        def dloc(g):
            p = head_fn(g)
            dt = (g - drop_f) / FPS
            if dt < 0:
                return Matrix.Translation(p + Vector((0.0, -0.03, -0.088))) @ Matrix.Scale(0.9, 4)
            z = p.z - 0.088 - 4.9 * dt * dt
            if z < 0.85:
                return Matrix.Translation((0, 0, -5)) @ Matrix.Scale(0.01, 4)
            return Matrix.Translation((p.x, p.y - 0.04, z)) @ Matrix.Scale(1.1, 4)
        S.move(drop, dloc, scale=True)
        obs.append(drop)
    if dry:
        p0 = head_fn(S.film[0])
        mist_ribbons(S, f"{name}_evap", count=10, color=(0.86, 0.95, 1.0), glow=0.75, alpha=0.11,
                     length=0.55, width=0.004, speed=1.9, origin=(p0.x, p0.y, p0.z + 0.04), spread=(0.14, 0.12), seed=19)
    return obs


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


def glowing_heart_orb(S, name, chest_fn, bpm_fn, *, color=(1.0, 0.22, 0.16), scale=0.072):
    """Soft glowing pulsing heart indicator seen through translucent shirt window in heat lab."""
    m = _glow_mat(f"heart_{name}", color, strength=5.0, rough=0.2)
    ob = R.ball((0, 0, 0), scale, m, 24)
    def loc(g):
        t = g / FPS
        ph = t * (bpm_fn(g) / 60.0) * TAU
        beat = 1.0 + 0.28 * max(0.0, math.sin(ph)) ** 4 + 0.12 * max(0.0, math.sin(ph - 0.8)) ** 6
        return Matrix.Translation(chest_fn(g) + Vector((0.0, -0.148, 0.02))) @ Matrix.Scale(beat, 4)
    S.move(ob, loc, scale=True)
    return ob
