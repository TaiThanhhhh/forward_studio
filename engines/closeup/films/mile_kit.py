"""Đồ nghề dùng chung cho phim `mile` (Why Is the First Mile the Hardest?)."""
import math

import numpy as np
import places
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector

FPS = 30.0
TAU = math.tau

# ---------------------------------------------------------------- characters
NINA = {
    "build": "woman",
    "skin": "#cf9c7c",
    "hair": "#281a14",
    "hairdo": "ponytail",
    "top": "tee:#d64f38",
    "bottom": "shorts:#1d2129",
    "shoes": "runners:#f0f3f7:#ff5a36",
    "socks": "#eceef2",
    "watch": True,
}

OLDER_WOMAN = {
    "build": "woman",
    "skin": "#c89678",
    "age": "old",
    "hair": "#b8bcc4",
    "hairdo": "ponytail",
    "top": "tee:#2d7a78",
    "bottom": "leggings:#23262e",
    "shoes": "runners:#dce0e6:#2d7a78",
    "watch": True,
}

BAKER = {
    "build": "man",
    "skin": "#c99572",
    "hair": "#3b2a1d",
    "hairdo": "short",
    "top": "shirt_rolled:#efe9dc",
    "bottom": "trousers:#343840",
    "shoes": "sneakers:#2c2f36",
    "hat": "cap:#f0ece2",
}

DOG_WALKER = {
    "build": "man",
    "skin": "#b88260",
    "hair": "#4a3e36",
    "hairdo": "short",
    "top": "jacket:#4b5b6b",
    "bottom": "jeans:#2b3648",
    "shoes": "boots:#3b2d22",
    "hat": "beanie:#3b4652",
}

NEW_RUNNER = {
    "build": "man",
    "skin": "#ab7654",
    "hair": "#1f1712",
    "hairdo": "short",
    "top": "tee:#2e6896",
    "bottom": "shorts:#1e222a",
    "shoes": "runners:#e8ecf2:#2e6896",
}

COACH = {
    "build": "man",
    "skin": "#9b6b4c",
    "age": "old",
    "hair": "#8b9098",
    "hairdo": "short",
    "top": "halfzip:#2c3542",
    "bottom": "joggers:#1e232c",
    "shoes": "sneakers:#d8dce2",
    "hat": "cap:#1f2732",
}

CLUB_LEADER = {
    "build": "man",
    "skin": "#b8805c",
    "hair": "#201712",
    "hairdo": "buzz",
    "top": "tee:#1d3b6b",
    "bottom": "shorts:#161b24",
    "shoes": "runners:#f2f4f8:#e8b92a",
    "socks": "#1d3b6b",
}

CLUB_SKINS = ("#d4a282", "#8e5c3e", "#c28c68", "#6d442b", "#d09b7a", "#a47050")

DAD_STROLLER = {
    "build": "man",
    "skin": "#c99573",
    "hair": "#362519",
    "hairdo": "short",
    "top": "longsleeve:#4c6e58",
    "bottom": "joggers:#282c34",
    "shoes": "runners:#e4e8ee:#4c6e58",
}

OLD_RUNNER_M = {
    "build": "man",
    "skin": "#cca082",
    "age": "old",
    "hair": "#aeb3bc",
    "hairdo": "short",
    "top": "longsleeve:#8c4248",
    "bottom": "leggings:#20232a",
    "shoes": "runners:#dde1e8:#8c4248",
}

STUDENT_A = {
    "build": "woman",
    "skin": "#c48d6b",
    "hair": "#1c130f",
    "hairdo": "bun",
    "top": "tee:#e09a2b",
    "bottom": "leggings:#1e222a",
    "shoes": "runners:#eaedf2:#e09a2b",
}

STUDENT_B = {
    "build": "man",
    "skin": "#d6a788",
    "hair": "#4d3522",
    "hairdo": "short",
    "top": "tee:#5a708c",
    "bottom": "shorts:#22262e",
    "shoes": "runners:#e2e6ec:#5a708c",
}


# ---------------------------------------------------------------- math helpers
def ramp01(x):
    u = max(0.0, min(1.0, float(x)))
    return u * u * (3.0 - 2.0 * u)


def pulse01(x, width=1.0):
    u = x / max(1e-4, float(width))
    if abs(u) >= 1.0:
        return 0.0
    c = 0.5 * (1.0 + math.cos(math.pi * u))
    return c * c


def mix_v(a, b, u):
    return Vector(a).lerp(Vector(b), max(0.0, min(1.0, float(u))))


def hold_on(ob, S, actor, bone_name, offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    """Rigidly bind a prop to a hand bone so it never floats or lags."""
    r = Euler(rot, "XYZ").to_matrix().to_4x4()
    off = Matrix.Translation(Vector(offset)) @ r
    S.move(ob, lambda g: S.bone(actor, bone_name, g) @ off)
    return ob


# ---------------------------------------------------------------- xray helpers
def thigh_xray(at, amount, fire_amount=None, *, side="R", r=0.115, fire_r=0.088, color="#ff6e26", power=2.4):
    cfg = {
        "at": at,
        "r": r,
        "amount": [(int(round(f)), float(v)) for f, v in amount],
        "show": ["bone", "muscle", "vessel"],
        "glass": 0.92,
        "side": side,
    }
    if fire_amount is not None:
        cfg["fire"] = {
            "at": at,
            "r": fire_r,
            "amount": [(int(round(f)), float(v)) for f, v in fire_amount],
            "power": power,
            "color": color,
        }
    return cfg


def torso_leg_xray(amount, *, r=0.17, color="#3bd4ff", power=0.35):
    return {
        "at": ["chest", "pelvis", "hipR", "kneeR"],
        "r": r,
        "amount": [(int(round(f)), float(v)) for f, v in amount],
        "show": ["bone", "muscle", "vessel", "heart", "lungs"],
        "glass": 0.92,
        "fire": {
            "at": ["hipR", "kneeR"],
            "r": 0.095,
            "amount": [(int(round(f)), float(v) * 0.65) for f, v in amount],
            "power": power,
            "color": "#ff6a28",
        },
        "side": "R",
    }


# ---------------------------------------------------------------- world props
def wet_leaves(name="wet_leaves", *, x0=-2.1, x1=2.2, y0=-9.5, y1=11.0, n=75, seed=19):
    """Scattered damp autumn leaves hugging the sidewalk pavers (zero floating)."""
    rnd = R.rng(seed)
    mats = [
        Q.col("leaf_ochre", (0.48, 0.24, 0.06), rough=0.22, coat=0.72),
        Q.col("leaf_rust", (0.36, 0.12, 0.045), rough=0.24, coat=0.68),
        Q.col("leaf_brown", (0.20, 0.10, 0.05), rough=0.26, coat=0.65),
    ]
    k = Q.Kit()
    for i in range(n):
        lx = rnd.uniform(x0, x1)
        ly = rnd.uniform(y0, y1)
        ang = rnd.uniform(0.0, TAU)
        sx = rnd.uniform(0.032, 0.058)
        sy = sx * rnd.uniform(1.35, 1.85)
        mx = Matrix.Translation((lx, ly, 0.0045)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Diagonal((sx, sy, 0.005, 1.0))
        k.ball((0, 0, 0), 1.0, mats[i % 3], 6, mx=mx)
    return k.ob(name)


def finish_photo(name="door_photo", at=(-2.56, 2.75, 1.98)):
    """Finish-line photo taped to Nina's rowhouse door (visual storytelling, zero words)."""
    k = Q.Kit()
    sky = Q.col("photo_sky", (0.42, 0.64, 0.90), rough=0.35, coat=0.3)
    road = Q.col("photo_road", (0.18, 0.20, 0.22), rough=0.4)
    tape = Q.col("mask_tape", (0.86, 0.80, 0.62), rough=0.65)
    ribbon = Q.col("photo_tape", (0.94, 0.22, 0.16), rough=0.3, glow=0.3)
    white = Q.col("photo_paper", (0.92, 0.90, 0.86), rough=0.45)
    # Paper frame on door facing +X
    k.box((0.006, 0.22, 0.16), (0, 0, 0), white, 0.002)
    k.box((0.008, 0.19, 0.085), (0.001, 0, 0.025), sky, 0.001)
    k.box((0.008, 0.19, 0.048), (0.001, 0, -0.042), road, 0.001)
    # Tiny finish gantry & red tape + arms-up silhouette
    k.box((0.010, 0.012, 0.085), (0.002, -0.072, -0.005), white)
    k.box((0.010, 0.012, 0.085), (0.002, 0.072, -0.005), white)
    k.box((0.011, 0.145, 0.010), (0.003, 0, -0.012), ribbon)
    k.ball((0.003, 0, 0.014), 0.011, white, 8)
    # Corner masking tape strips
    for sy in (-0.095, 0.095):
        k.box((0.009, 0.036, 0.016), (0.002, sy, 0.072), tape, 0.001)
    ob = k.ob(name)
    ob.location = Vector(at)
    return ob


def bakery_rack(name="bakery_rack", at=(-1.98, 5.45, 0.0)):
    """Bakery tray cart on casters outside rowhouse shop window, warm croissants on sheets."""
    steel = Q.col("rack_steel", (0.58, 0.60, 0.62), rough=0.25, metal=0.92)
    tray_m = Q.col("bake_tray", (0.36, 0.37, 0.39), rough=0.35, metal=0.85)
    bread = Q.col("croissant", (0.64, 0.36, 0.13), rough=0.58)
    rubber = Q.col("caster_rub", (0.06, 0.06, 0.065), rough=0.75)
    k = Q.Kit()
    for sx in (-0.24, 0.24):
        for sy in (-0.34, 0.34):
            k.tube([(sx, sy, 0.06), (sx, sy, 1.18)], 0.012, steel, n=8)
            k.lathe([(0, 0), (0.032, 0), (0.032, 0.022), (0, 0.022)], rubber, (sx, sy, 0.03), "X", 14)
    for z in (0.34, 0.62, 0.90, 1.16):
        k.box((0.50, 0.68, 0.022), (0, 0, z), tray_m, 0.004)
        for ix in (-0.13, 0.0, 0.13):
            for iy in (-0.22, -0.07, 0.08, 0.23):
                k.ball((ix, iy, z + 0.032), 0.036, bread, 10, (1.15, 0.72, 0.68))
    ob = k.ob(name)
    ob.location = Vector(at)
    return ob


def bulldog(S, name, root_fn, *, look_back_f=None, seed=9):
    """Cute sculpted sleepy bulldog on sidewalk with gentle waddle & optional head turn."""
    coat = Q.col("dog_fawn", (0.58, 0.42, 0.28), rough=0.78)
    cream = Q.col("dog_chest", (0.80, 0.74, 0.66), rough=0.80)
    muzzle = Q.col("dog_muzzle", (0.14, 0.11, 0.09), rough=0.62)
    collar = Q.col("dog_collar", (0.68, 0.14, 0.12), rough=0.45)
    brass = Q.col("dog_tag", (0.76, 0.58, 0.22), rough=0.28, metal=1.0)
    k = Q.Kit()
    # Barrel chest & compact rump (+y forward in local space; rotated by root_fn)
    k.ball((0, 0.02, 0.26), 0.145, coat, 16, (0.96, 1.25, 0.88))
    k.ball((0, 0.12, 0.22), 0.118, cream, 12, (0.82, 0.88, 0.72))
    k.ball((0, -0.15, 0.27), 0.112, coat, 14, (0.92, 0.96, 0.86))
    k.ball((0, -0.25, 0.29), 0.032, coat, 8, (0.8, 1.2, 0.8))  # short stub tail
    # Four sturdy short legs touching z=0
    for sx, sy in ((-0.105, 0.13), (0.105, 0.13), (-0.095, -0.14), (0.095, -0.14)):
        k.tube([(sx, sy, 0.23), (sx * 1.02, sy, 0.025)], 0.040, coat, n=10, radii=[0.044, 0.032])
        k.ball((sx * 1.02, sy + 0.022, 0.024), 0.034, cream, 10, (0.92, 1.20, 0.68))
    # Collar
    k.tube([(0.095 * math.cos(a), 0.165 + 0.095 * math.sin(a) * 0.4, 0.31 + 0.075 * math.sin(a)) for a in np.linspace(0, TAU, 18)], 0.015, collar, n=8)
    k.ball((0, 0.21, 0.22), 0.015, brass, 8)
    body = k.ob(name)

    kh = Q.Kit()
    kh.ball((0, 0.03, 0.0), 0.108, coat, 16, (1.06, 0.98, 0.94))
    kh.ball((0, 0.115, -0.024), 0.056, muzzle, 12, (1.12, 0.72, 0.72))
    kh.ball((0, 0.148, -0.008), 0.018, Q.col("dog_nose", (0.04, 0.03, 0.03), rough=0.18), 10)
    for sx in (-0.048, 0.048):
        kh.ball((sx, 0.11, 0.022), 0.014, Q.col("dog_eye", (0.03, 0.02, 0.02), rough=0.05), 8)
        kh.ball((sx * 1.75, -0.01, 0.078), 0.036, coat, 10, (0.65, 0.88, 1.12))
    head = kh.ob(f"{name}_head")
    head.parent = body
    head.location = Vector((0, 0.175, 0.345))

    def move_body(g):
        m = root_fn(g)
        waddle = 0.045 * math.sin(g * 0.38 + seed)
        bob = abs(math.sin(g * 0.38 + seed)) * 0.012
        return m @ Matrix.Translation((0, 0, bob)) @ Matrix.Rotation(waddle, 4, "Y")

    def move_head(g):
        turn = 0.0
        if look_back_f is not None:
            turn = 0.95 * ramp01((g - look_back_f) / 10.0)
        return Matrix.Translation((0, 0.175, 0.345)) @ Matrix.Rotation(turn, 4, "Z")

    S.move(body, move_body)
    S.move(head, move_head)
    return body


def leash_rope(S, name, hand_fn, dog_fn):
    """Taut slight-sag leash connecting dog walker's hand rigidly to bulldog collar."""
    strap = Q.col("leash_col", (0.62, 0.14, 0.12), rough=0.55)
    ob = Q.Kit().tube([(0, 0, 0), (0, 0, 1.0)], 0.008, strap, n=6).ob(name)

    def xform(g):
        a = Vector(hand_fn(g))
        b = Vector(dog_fn(g))
        d = b - a
        ln = max(0.05, d.length)
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        return Matrix.Translation(a) @ rot @ Matrix.Diagonal((1.0, 1.0, ln, 1.0))

    S.move(ob, xform, scale=True)
    return ob


def breath_puffs(S, name, mouth_fn, f0, *, period=22, n=3, dir_vec=(0, -1, 0.12), alpha=0.06):
    """Whisper-soft cold-morning breath vapor wisps drifting out of mouth on exhale."""
    m = Q.col(f"{name}_mat", (0.90, 0.93, 0.98), rough=1.0, alpha=min(alpha, 0.08), glow=0.0)
    dv = Vector(dir_vec).normalized()
    obs = []
    for i in range(n):
        ob = Q.Kit().ball((0, 0, 0), 0.022, m, 10, (0.85, 1.55, 0.72)).ob(f"{name}_{i}")
        def puff_mx(g, i=i):
            phase = ((g - f0 + i * (period / n)) % period) / float(period)
            if g < f0 or phase > 0.65:
                return Matrix.Translation((0, 0, -20.0)) @ Matrix.Scale(0.001, 4)
            u = phase / 0.65
            p = Vector(mouth_fn(g)) + dv * (0.07 + 0.24 * u) + Vector((0, 0, 0.04 * u))
            sc = 0.55 + 1.85 * u
            return Matrix.Translation(p) @ Matrix.Scale(sc, 4)
        S.move(ob, puff_mx, scale=True)
        obs.append(ob)
    return obs


def stroller_prop(S, name, root_fn):
    """Modern matte-charcoal running stroller pushed cleanly along river path."""
    frame = Q.col("stroller_frame", (0.08, 0.09, 0.10), rough=0.36, metal=0.65)
    fabric = Q.col("stroller_fab", (0.18, 0.24, 0.30), rough=0.78)
    tire = Q.col("stroller_tire", (0.04, 0.04, 0.045), rough=0.78)
    k = Q.Kit()
    # 3 modern jogger wheels touching z=0 (two rear, one front toward -y)
    for wx, wy in ((-0.26, 0.12), (0.26, 0.12), (0.0, -0.52)):
        k.lathe([(0, -0.025), (0.16, -0.025), (0.16, 0.025), (0, 0.025)], tire, (wx, wy, 0.16), "X", 20)
        k.lathe([(0, -0.028), (0.09, -0.028), (0.09, 0.028), (0, 0.028)], frame, (wx, wy, 0.16), "X", 14)
    # Tubular aluminum frame + handlebar at y=+0.45, z=0.98
    for sx in (-0.25, 0.25):
        k.tube([(sx, 0.12, 0.16), (sx, -0.22, 0.42), (0.0, -0.52, 0.16)], 0.014, frame, n=8)
        k.tube([(sx, 0.12, 0.16), (sx, 0.26, 0.62), (sx, 0.44, 0.96)], 0.015, frame, n=8)
    k.tube([(-0.25, 0.44, 0.96), (0.25, 0.44, 0.96)], 0.018, tire, n=10)
    # Seat & sun canopy
    k.box((0.42, 0.36, 0.08), (0, -0.06, 0.44), fabric, 0.02)
    k.box((0.42, 0.08, 0.44), (0, 0.12, 0.66), fabric, 0.02, (-0.30, 0, 0))
    k.ball((0, 0.02, 0.86), 0.24, fabric, 14, (0.92, 1.08, 0.72))
    ob = k.ob(name)
    S.move(ob, root_fn)
    return ob


def scull_boat(S, name, x, y0, v, z=-1.62):
    """Sleek rowing shell gliding smoothly along the river."""
    k = Q.Kit()
    hull = Q.col("scull_hull", (0.86, 0.84, 0.78), rough=0.22, coat=0.75)
    rows = []
    for u in np.linspace(-0.99, 0.99, 24):
        w = 0.28 * max(0.04, (1.0 - u * u) ** 0.55)
        rows.append([(w * s_, 3.6 * u, 0.18 - 0.24 * (1.0 - abs(s_))) for s_ in np.linspace(-1, 1, 7)])
    k.grid(rows, hull)
    ob = k.ob(name)
    S.move(ob, lambda g: Matrix.Translation((x, y0 + v * (g - S.total * 0.5) / FPS, z)))
    return ob


def chalk_line(name="chalk_line", y=1.5, x0=-2.2, x1=2.2):
    m = Q.col("chalk", (0.92, 0.90, 0.86), rough=0.92)
    return Q.Kit().box((x1 - x0, 0.065, 0.004), ((x0 + x1) * 0.5, y, 0.004), m).ob(name)


# ---------------------------------------------------------------- anatomy primitives
def bio_world(S, tint=(0.032, 0.010, 0.009), exposure=0.38, far=80.0):
    Q.tag(S.name)
    places.begin(S, far=far, exposure=exposure)
    S.inside, S.hand = True, 0.35
    S.sky(tint, 0.95)


def rbc_mesh(name="rbc", r=0.055):
    """Biconcave red blood cell disc."""
    prof = []
    for i in range(18):
        a = TAU * i / 18.0
        ca, sa = math.cos(a), math.sin(a)
        rr = r * (0.5 + 0.5 * ca)
        th = r * 0.34 * sa * (0.36 + 0.82 * (rr / r) ** 2)
        prof.append((max(0.001, rr), th))
    m = Q.col("rbc_red", (0.58, 0.036, 0.024), rough=0.26, coat=0.72, glow=0.12)
    k = Q.Kit()
    k.lathe(prof, m, (0, 0, 0), "Z", 24)
    return k.mesh(name), m


def mito_mesh(name="mito", length=0.34, r=0.105, mat=None):
    """Ribbed bean-shaped mitochondrion power plant."""
    k = Q.Kit()
    pts = [(-length * 0.45, 0.02, 0), (-length * 0.16, -0.025, 0), (length * 0.16, -0.02, 0), (length * 0.45, 0.028, 0)]
    rs = [r * 0.68, r * 1.0, r * 0.98, r * 0.65]
    k.tube(pts, r, mat, n=18, radii=rs, res=5)
    # Inner cristae ribs visible along outer ridge
    for i in range(-2, 3):
        x = i * length * 0.14
        k.tube([(x, -r * 0.85, -r * 0.52), (x, -r * 0.95, 0.0), (x, -r * 0.85, r * 0.52)], 0.012, mat, n=7)
    return k.mesh(name)
