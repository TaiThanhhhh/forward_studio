"""D-057 — đồ nghề riêng cho phim dizzy: nhân vật, đèn, máu/mạch phát sáng, chó nằm thảm, TV, cửa kính, bát bỏng ngô."""
import math

import moves
import places
import props as Q
import rig as R
import wardrobe
from mathutils import Matrix, Vector
from props import Kit, col, empty, grain

FPS, TAU = 30.0, math.tau
J = wardrobe.J

# Dàn nhân vật xuyên suốt phim
BEN = {
    "build": "man", "skin": "#c99573", "hair": "#2c1d13", "hairdo": "short", "beard": "stubble",
    "top": "hoodie:#6b7178", "bottom": "jeans:#2b3d54", "shoes": "socks:#d8d2c6", "socks": "#d8d2c6",
}
BEN_OUT = {**BEN, "shoes": "runners:#e9e4da:#c85630"}
LENA = {
    "build": "woman", "skin": "#c28866", "hair": "#231712", "hairdo": "bob",
    "top": "sweater:#b45238", "bottom": "jeans:#26303d", "shoes": "socks:#dfd8cb",
}
SAM = {
    "build": "man", "skin": "#986344", "hair": "#17110d", "hairdo": "buzz",
    "top": "tee:#30584e", "bottom": "joggers:#2b3038", "shoes": "socks:#3a4450",
}
ASTRO_SPACE = {
    "build": "woman", "skin": "#be8a69", "hair": "#4d3523", "hairdo": "ponytail",
    "suit": "flight", "suit_color": "suit:#1e4d82:#c9d4e0",
}
ASTRO_CREW = {
    "build": "man", "skin": "#7c4e33", "hair": "#17110e", "hairdo": "buzz",
    "suit": "flight", "suit_color": "suit:#254b75:#b5c4d2",
}
ASTRO_LAND = {
    "build": "woman", "skin": "#be8a69", "hair": "#4d3523", "hairdo": "bun",
    "suit": "astronaut", "visor": "off",
}
HELPER1 = {
    "build": "man", "skin": "#d19d7a", "hair": "#3b2c20", "hairdo": "short",
    "top": "jacket:#d0621e", "bottom": "trousers:#2c323a", "shoes": "boots:#2b231d", "hat": "cap:#1e2b3a",
}
HELPER2 = {
    "build": "man", "skin": "#8a593c", "hair": "#16100d", "hairdo": "short",
    "top": "jacket:#1d5f78", "bottom": "trousers:#2c323a", "shoes": "boots:#2b231d",
}
MEDIC = {
    "build": "woman", "skin": "#cf9c7a", "hair": "#1c1310", "hairdo": "bun",
    "suit": "lab", "top": "longsleeve:#2b5570", "bottom": "trousers:#252c36", "shoes": "sneakers:#dedbd4",
}
VOL = {
    "build": "woman", "skin": "#cb9676", "hair": "#2f1e15", "hairdo": "ponytail",
    "top": "sweater:#346b7a", "bottom": "leggings:#20252d", "shoes": "runners:#e5e2dc:#2f838b",
}
VOL2 = {
    "build": "woman", "skin": "#8d5c3e", "hair": "#17110e", "hairdo": "curly",
    "top": "tee:#3a6a5e", "bottom": "jeans:#2b3645", "shoes": "sneakers:#d9d4c9",
}
VOL3 = {
    "build": "woman", "skin": "#d4a585", "hair": "#5a3d24", "hairdo": "bob",
    "top": "halfzip:#5b6782", "bottom": "leggings:#252830", "shoes": "runners:#dad6ce:#b85842",
}
RES = {
    "build": "woman", "skin": "#ba8361", "hair": "#201510", "hairdo": "bun",
    "suit": "lab", "top": "shirt:#e2e5e8", "bottom": "trousers:#27303c", "shoes": "sneakers:#33373d",
}
COURIER = {
    "build": "man", "skin": "#c58f6c", "hair": "#241911", "hairdo": "short",
    "top": "jacket:#9c2c22", "bottom": "jeans:#262d36", "shoes": "runners:#2d3036:#e0622b", "hat": "cap:#8e251c",
}

RED = (0.95, 0.10, 0.06)
RED_DIM = (0.28, 0.03, 0.025)
PLASMA = (0.96, 0.84, 0.56)
WARM_ALARM = (1.0, 0.48, 0.10)
NERVE_GOLD = (1.0, 0.68, 0.24)
COOL_BLUE = (0.28, 0.68, 1.0)


# ================================================================ toán & chuyển động
def st(x):
    x = min(1.0, max(0.0, float(x)))
    return x * x * (3.0 - 2.0 * x)


def ramp(g, a, b):
    return st((g - a) / (b - a)) if b != a else float(g >= a)


def lerp(a, b, u):
    return a + (b - a) * u


def pulse(t, bpm=72.0):
    """Nhịp tim 0..1 dạng lub-dub gọn."""
    p = (t * bpm / 60.0) % 1.0
    return math.exp(-((p - 0.10) / 0.055) ** 2) + 0.45 * math.exp(-((p - 0.28) / 0.065) ** 2)


def face(name, k=1.0, **more):
    """Nét mặt an toàn cho cả nam và nữ (không mở miệng cười quá rộng gây lệch môi trên rig nữ)."""
    m = moves.mood(name, k)
    return {**m, "grin": min(m.get("grin", 0.0), 0.46), "jaw": min(m.get("jaw", 0.0), 0.16), **more}


def cling(S, ob, who, bone, local=None):
    m = local or Matrix()
    return S.move(ob, lambda g: S.bone(who, bone, g) @ m, scale=True)


def hand_cling(S, ob, who, side="L", offset=(0.0, -0.14, 0.02)):
    """Gắn đồ vật vào bàn tay `side` theo đúng toạ độ gốc khớp bàn tay `J['ha' + side]`."""
    p = J[f"ha{side}"] + Vector(offset)
    return S.move(ob, lambda g: S.bone(who, f"hand{side}", g) @ Matrix.Translation(p), scale=True)


def lit(name, color, power=2.0):
    m = col(name, tuple(min(1.0, c * 0.65) for c in color), rough=0.25, glow=power)
    return m


def glowing(S, m, fn):
    S.value(Q.glow(m), "default_value", fn)


def key_light(at, look, power=55, color=(1.0, 0.85, 0.68), size=1.4):
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


def rim_light(at, look, power=40, color=(0.56, 0.76, 1.0), size=1.2):
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


def dark_world(S, bg=(0.032, 0.010, 0.012), exposure=0.2):
    S.sky(bg, 1.0)
    S.far, S.near, S.exposure, S.inside = 80.0, 0.008, exposure, True


def xform(pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (
        Matrix.Translation(Vector(pos))
        @ Matrix.Rotation(rot[2], 4, "Z")
        @ Matrix.Rotation(rot[1], 4, "Y")
        @ Matrix.Rotation(rot[0], 4, "X")
        @ Matrix.Diagonal((*scale, 1.0))
    )


def drive_of(fn, keys):
    """Chuyển fn(f) → dict thành dict kênh → (1.0, giá trị) cho moves.Move."""
    return {k: (lambda f, k=k: (1.0, fn(f)[k])) for k in keys}


def patch_move(m, extra_fn=None, keys=(), *, root=None, base=None):
    """Bản sao moves.Move có ghi đè kênh từ extra_fn và/hoặc root mới."""
    drv = dict(m["drive"])
    if extra_fn and keys:
        drv |= drive_of(extra_fn, keys)
    return moves.Move(base or m["base"], drv, root if root is not None else m["root"])


def vessel_glow(name, color=RED, power=2.5, rough=0.22):
    m = col(name, color, rough=rough, coat=0.6, glow=power)
    return m


# ================================================================ vật sống động phụ trợ
def sofa_lie_pose(seat=0.43, yaw=0.0):
    """Tư thế nằm dài trên sofa: đầu tựa tay ghế bên trái (−x), chân duỗi sang phải (+x)."""
    # Trong local của actor, mặt hướng −y, đầu dọc +z; xoay để người nằm ngang mặt hơi hướng về máy (−y)
    return {
        **moves.LIE,
        "pel": (0.0, 0.0, seat + 0.14),
        "pelr": (-6, 0, 0),
        "sp": (6, 0, 0),
        "ch": (8, 0, 0),
        "headr": (16, 0, -18),
        "ftR": (-0.11, -0.05, 0.08),
        "ftL": (0.12, -0.08, 0.12),
        "haR": (-0.28, -0.14, 0.56),
        "haL": (0.28, -0.12, 0.62),
        "curlR": 0.3,
        "curlL": 0.3,
    }


def make_tv(S, mode="giraffe", at=(0.20, -4.32, 1.24), size=(1.55, 0.88)):
    """TV OLED viền siêu mảnh đặt trên kệ thấp phía trước sofa (y0 = -4.4)."""
    w, h = size
    frame = col("tv_bezel", (0.012, 0.012, 0.014), rough=0.25, metal=0.6)
    wood = places.oak("tv_console_oak", (0.31, 0.21, 0.12), (0.48, 0.34, 0.21), "X", 0.45)
    k = Kit()
    k.box((w + 0.03, 0.032, h + 0.03), at, frame, 0.008)
    k.box((w + 0.45, 0.38, 0.36), (at[0], at[1] + 0.16, 0.30), wood, 0.008)
    for sx in (-1, 1):
        k.box((0.025, 0.30, 0.12), (at[0] + sx * (w * 0.48), at[1] + 0.16, 0.06), frame, 0.004)
    k.ob("oled_tv")

    # Màn hình phát sáng giả lập cảnh thảo nguyên hươu cao cổ hoặc không gian
    sky_c = (0.95, 0.62, 0.28) if mode == "giraffe" else (0.06, 0.16, 0.36)
    gnd_c = (0.58, 0.38, 0.12) if mode == "giraffe" else (0.14, 0.42, 0.78)
    scr_m = col(f"tv_scr_{mode}", sky_c, rough=0.12, coat=1.0, glow=2.6 if mode == "giraffe" else 2.2)
    gnd_m = col(f"tv_gnd_{mode}", gnd_c, rough=0.18, glow=1.6)
    sil_m = col(f"tv_sil_{mode}", (0.16, 0.08, 0.03) if mode == "giraffe" else (0.78, 0.84, 0.90), rough=0.4, glow=0.4)
    sk = Kit()
    y = at[1] + 0.020
    sk.box((w, 0.004, h * 0.60), (at[0], y, at[2] + h * 0.20), scr_m)
    sk.box((w, 0.004, h * 0.40), (at[0], y, at[2] - h * 0.30), gnd_m)
    if mode == "giraffe":
        gx = at[0] - 0.12
        sk.tube([(gx, y + 0.006, at[2] - 0.22), (gx + 0.06, y + 0.006, at[2] - 0.02), (gx + 0.12, y + 0.006, at[2] + 0.24)], 0.030, sil_m, n=8)
        sk.ball((gx - 0.08, y + 0.006, at[2] - 0.18), 0.09, sil_m, 12, (1.4, 0.25, 0.8))
        sk.ball((gx + 0.15, y + 0.006, at[2] + 0.25), 0.045, sil_m, 10, (1.4, 0.25, 0.85))
    else:
        sk.ball((at[0] + 0.15, y + 0.006, at[2] - 0.10), 0.24, gnd_m, 20, (1.0, 0.12, 1.0))
        sk.box((0.28, 0.008, 0.05), (at[0] - 0.20, y + 0.008, at[2] + 0.12), sil_m)
    ob = sk.ob("tv_picture")
    glowing(S, scr_m, lambda g: (2.4 if mode == "giraffe" else 2.2) + 0.35 * math.sin(g / FPS * 2.6))
    return ob


def make_popcorn_bowl(at=(0.0, 0.68, 0.44), jump_fn=None, S=None, name="popcorn"):
    """Bát gốm hiện đại đựng bỏng ngô trên sofa/bàn trà."""
    bowl_m = col(f"{name}_bowl", (0.76, 0.72, 0.66), rough=0.32, coat=0.45)
    corn_m = grain(f"{name}_corn", (0.72, 0.56, 0.22), (0.94, 0.86, 0.55), scale=65, bump=0.5, rough=0.75)
    k = Kit()
    k.lathe([(0.0, 0.0), (0.065, 0.0), (0.105, 0.045), (0.120, 0.105), (0.112, 0.105), (0.095, 0.045), (0.0, 0.015)], bowl_m, n=28)
    root = empty(name, at)
    k.ob(f"{name}_body", root)
    pk = Kit()
    rnd = R.rng(19)
    for _ in range(38):
        r, a = rnd.uniform(0.0, 0.092), rnd.uniform(0.0, TAU)
        pk.ball((r * math.cos(a), r * math.sin(a), rnd.uniform(0.072, 0.108)), rnd.uniform(0.013, 0.020), corn_m, 8)
    puffs = pk.ob(f"{name}_puffs", root)
    if S and jump_fn:
        S.move(puffs, lambda g: Vector((0.0, 0.0, jump_fn(g))))
    return root


def make_pint_glass(S, at=(1.12, -0.22, 0.36), level_fn=None, name="pint"):
    """Ly pint thuỷ tinh rõ nét (`clear_glass`), mức chất lỏng đỏ dâng lên đúng từ 'pint'."""
    root = empty(name, at)
    k = Kit()
    prof = [(0.0, 0.0), (0.032, 0.0), (0.035, 0.012), (0.043, 0.145), (0.041, 0.148), (0.039, 0.145), (0.031, 0.014), (0.0, 0.014)]
    k.lathe(prof, Q.clear_glass(f"{name}_g", (0.94, 0.96, 0.97)), n=36)
    k.ob(f"{name}_cup", root)
    liq_m = col(f"{name}_red", (0.85, 0.04, 0.03), rough=0.10, coat=0.9, glow=2.0)
    lk = Kit().lathe([(0.0, 0.0), (0.030, 0.0), (0.038, 0.13), (0.0, 0.13)], liq_m, n=32)
    liq = lk.ob(f"{name}_liq", root, (0.0, 0.0, 0.014))
    fn = level_fn or (lambda _g: 0.72)
    S.move(liq, lambda g: Matrix.Translation((0.0, 0.0, 0.014)) @ Matrix.Diagonal((1.0, 1.0, max(0.02, fn(g)), 1.0)), scale=True)
    return root


def make_dog(S, at=(-0.45, -0.18, 0.016), yaw=0.35, breathing=True, name="dog"):
    """Chú chó nằm ngủ cuộn ấm áp trên thảm (hoặc trên chân Ben) — tai rủ, mõm tròn, đuôi cuộn."""
    fur = grain(f"{name}_fur", (0.44, 0.28, 0.14), (0.68, 0.48, 0.27), scale=28, bump=0.45, rough=0.82)
    cream = grain(f"{name}_belly", (0.66, 0.54, 0.38), (0.82, 0.72, 0.56), scale=24, bump=0.35, rough=0.85)
    dark = col(f"{name}_nose", (0.03, 0.025, 0.022), rough=0.22, coat=0.6)
    collar_m = col(f"{name}_collar", (0.62, 0.14, 0.08), rough=0.48)
    k = Kit()
    k.ball((0.0, 0.0, 0.12), 0.145, fur, 18, (1.55, 1.02, 0.78))
    k.ball((-0.14, -0.02, 0.14), 0.095, cream, 14, (1.1, 0.95, 0.88))
    k.ball((-0.24, -0.05, 0.15), 0.078, fur, 16, (1.15, 0.95, 0.88))
    k.ball((-0.32, -0.06, 0.125), 0.042, cream, 12, (1.25, 0.92, 0.78))
    k.ball((-0.37, -0.065, 0.13), 0.016, dark, 10)
    for s in (-1, 1):
        k.ball((-0.22, -0.05 + s * 0.075, 0.115), 0.038, fur, 10, (0.75, 0.36, 1.35))
        k.ball((-0.28, -0.05 + s * 0.034, 0.175), 0.009, dark, 8)
        k.tube([(-0.18, s * 0.08, 0.06), (-0.31, s * 0.07, 0.032)], 0.028, fur, n=8, radii=[1.0, 0.85])
    k.tube([(0.19, 0.04, 0.11), (0.27, 0.12, 0.09), (0.20, 0.18, 0.08)], 0.026, fur, n=8, res=3, radii=[1.2, 1.0, 0.6])
    k.tube([(-0.17, -0.03, 0.14), (-0.17, -0.03, 0.142)], 0.085, collar_m, n=14)
    ob = k.ob(name, at=at)
    ob.rotation_euler = (0.0, 0.0, yaw)
    if breathing:
        S.move(ob, lambda g: xform(at, (0, 0, yaw), (1.0, 1.0 + 0.025 * math.sin(g / FPS * 2.1), 1.0 + 0.03 * math.sin(g / FPS * 2.1))), scale=True)
    return ob


def make_door_front(S, open_fn=None, doorbell_fn=None, at=(1.65, -4.38, 0.0)):
    """Cửa ra vào hiện đại có ô kính `clear_glass`, đèn hiên ấm và đèn chuông báo hiệu."""
    x, y, z = at
    wood = grain("door_oak", (0.24, 0.15, 0.09), (0.38, 0.25, 0.16), scale=12, axis=(2, 2, 12), bump=0.25, rough=0.42, coat=0.25)
    frame = col("door_frame", (0.04, 0.042, 0.046), rough=0.35, metal=0.6)
    hinge = empty("front_door_hinge", (x - 0.44, y, z))
    k = Kit()
    k.box((0.88, 0.055, 0.90), (0.44, 0.0, 0.45), wood, 0.006)
    k.box((0.18, 0.055, 1.18), (0.09, 0.0, 1.49), wood, 0.006)
    k.box((0.18, 0.055, 1.18), (0.79, 0.0, 1.49), wood, 0.006)
    k.box((0.88, 0.055, 0.16), (0.44, 0.0, 2.02), wood, 0.006)
    k.box((0.52, 0.008, 1.04), (0.44, 0.0, 1.42), Q.clear_glass("door_glass", (0.90, 0.93, 0.95)))
    k.box((0.03, 0.06, 0.34), (0.78, 0.06, 1.04), frame, 0.005)
    k.ob("front_door_panel", hinge)
    if open_fn:
        S.move(hinge, lambda g: Matrix.Translation((x - 0.44, y, z)) @ Matrix.Rotation(open_fn(g), 4, "Z"))
    # Đèn chuông cửa nhỏ trên tường bên phải cửa
    bell_m = lit("doorbell_lamp", WARM_ALARM, 0.2)
    bk = Kit()
    bk.box((0.07, 0.03, 0.12), (x + 0.56, y + 0.04, 1.42), frame, 0.006)
    bk.ball((x + 0.56, y + 0.06, 1.44), 0.020, bell_m, 12)
    bk.ob("doorbell_unit")
    if doorbell_fn:
        glowing(S, bell_m, doorbell_fn)
    # Đèn hiên bên ngoài + bậc thềm & tường hiên để nhìn qua cửa mở không thấy chân trời trống
    porch_m = grain("porch_tile", (0.24, 0.22, 0.20), (0.34, 0.31, 0.28), scale=6, bump=0.2, rough=0.65)
    pwall = places.plaster("porch_wall", (0.38, 0.36, 0.33))
    pk = Kit()
    pk.box((4.2, 3.0, 0.12), (x, y - 1.5, -0.06), porch_m)
    pk.box((4.2, 0.16, 2.75), (x, y - 2.85, 1.375), pwall)
    pk.box((0.16, 3.0, 2.75), (x + 1.95, y - 1.5, 1.375), pwall)
    pk.ob("front_porch")
    R.area((x, y - 0.55, 2.22), (x, y - 1.15, 1.25), 55, (1.0, 0.78, 0.52), 0.45).visible_camera = False
    return hinge


def make_pizza_box(at=(0, 0, 0), parent=None, steam_on=False, S=None, name="pizza_box"):
    """Hộp pizza giấy Kraft thập niên 2020 sắc nét, có mép gập."""
    card = grain(f"{name}_card", (0.58, 0.44, 0.28), (0.74, 0.60, 0.42), scale=35, bump=0.2, rough=0.82)
    trim = col(f"{name}_trim", (0.58, 0.16, 0.10), rough=0.72)
    k = Kit()
    k.box((0.36, 0.36, 0.044), (0, 0, 0.022), card, 0.004)
    k.box((0.366, 0.366, 0.012), (0, 0, 0.042), card, 0.003)
    k.box((0.28, 0.28, 0.002), (0, 0, 0.049), trim)
    ob = k.ob(name, parent, at)
    if steam_on and S:
        Q.steam(S, (0.0, 0.0, 0.06), h=0.28, r=0.06, parent=ob, strength=0.45, name=f"{name}_steam")
    return ob


def make_blood_rig(S, who, level_fn, power_fn=None, width=1.0, name="bv"):
    """Hệ thống mạch máu phát sáng đi bám theo xương của `who` (cổ, ngực, bụng, đùi, bắp chân).

    level_fn(g) → độ cao z (tính theo tỉ lệ 0..1 từ cổ chân tới đỉnh đầu) của mực máu sáng."""
    art_m = lit(f"{name}_art", RED, 3.0)
    dim_m = lit(f"{name}_dim", RED_DIM, 0.25)

    def make_seg(seg_name, bone, p0, p1, r, z_tag):
        k = Kit().tube([p0, p1], r * width, art_m, n=10)
        ob = k.ob(f"{name}_{seg_name}")
        cling(S, ob, who, bone)
        return ob

    # Thân, bụng, cổ, chân trái/phải (đặt hơi nhô mặt trước để đọc rõ qua vỏ kính/áo)
    make_seg("chest", "chest", (0.0, -0.118, 1.15), (0.0, -0.110, 1.38), 0.017, 0.72)
    make_seg("belly", "spine", (0.0, -0.125, 0.90), (0.0, -0.118, 1.16), 0.023, 0.56)
    make_seg("neck_R", "neck", (-0.036, -0.056, 1.40), (-0.038, -0.050, 1.54), 0.009, 0.84)
    make_seg("neck_L", "neck", (0.036, -0.056, 1.40), (0.038, -0.050, 1.54), 0.009, 0.84)
    for q, sx in (("R", -1), ("L", 1)):
        make_seg(f"thigh_{q}", f"thigh{q}", (sx * 0.092, -0.088, 0.85), (sx * 0.096, -0.072, 0.48), 0.016, 0.38)
        make_seg(f"calf_{q}", f"shin{q}", (sx * 0.096, -0.068, 0.48), (sx * 0.098, -0.058, 0.12), 0.014, 0.18)

    # Tim phát sáng
    hk = Kit().ball((-0.030, -0.118, 1.24), 0.048 * width, art_m, 14, (0.95, 0.85, 1.15))
    h_ob = hk.ob(f"{name}_heart")
    cling(S, h_ob, who, "chest")
    # Các mạch nhánh mờ nền
    glowing(S, art_m, power_fn or (lambda g: 2.2 + 1.6 * pulse(g / FPS, 74)))
    S.value(Q.glow(dim_m), "default_value", lambda _g: 0.25)
    return h_ob, art_m
