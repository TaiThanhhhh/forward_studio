"""Đồ nghề dùng chung cho phim phone: nhân vật, điện thoại màn hình động, người tuyết, nhiệt kế, cáp sạc, hơi thở, tuyết phủ."""
import math
from types import SimpleNamespace as NS

import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector

MARCUS = {
    "build": "man",
    "skin": "#c89270",
    "hair": "#261911",
    "beard": "beard",
    "hat": "beanie:#2d4a5e",
    "top": "parka:#3b4d3f",
    "bottom": "jeans:#2b3a4a",
    "shoes": "boots:#4e3524",
    "scarf": "#9b4232",
}

IVY = {
    "build": "kid",
    "skin": "#d49e7c",
    "hair": "#382214",
    "hairdo": "ponytail",
    "hat": "beanie:#d49e3a",
    "top": "puffer:#b82a2e",
    "bottom": "joggers:#8f1e22",
    "shoes": "boots:#3a281c",
    "scarf": "#d9c698",
    "gloves": "#223044",
}
IVY_SIZE = 0.68

TECH = {
    "build": "woman",
    "skin": "#9b6647",
    "hair": "#1a120e",
    "hairdo": "bun",
    "suit": "lab",
    "bottom": "trousers:#2c2f36",
    "shoes": "sneakers:#dcdad4",
    "gloves": "#1d2229",
}
TECH_SIZE = 0.94

SELLER = {
    "build": "man",
    "skin": "#8c5b3e",
    "hair": "#1c1410",
    "age": "old",
    "beard": "stubble",
    "hat": "beanie:#7c2d23",
    "top": "sweater:#6e4b30",
    "bottom": "trousers:#282a2e",
    "shoes": "boots:#3c281c",
}

EXTRAS_WINTER = (
    {"build": "woman", "skin": "#d6a482", "hair": "#4a2c18", "hairdo": "bob", "hat": "beanie:#7b3f44", "top": "puffer:#344a5e", "bottom": "jeans:#283444", "shoes": "boots:#3c2a1e"},
    {"build": "man", "skin": "#a87050", "hair": "#1a120e", "hat": "beanie:#48543d", "top": "parka:#2a323b", "bottom": "trousers:#26282c", "shoes": "boots:#3a2c22"},
    {"build": "teen", "skin": "#c08968", "hair": "#2d1d14", "hat": "beanie:#b05a28", "top": "hoodie:#3f5866", "bottom": "joggers:#24262b", "shoes": "sneakers:#d8d5cd"},
)


def clamp01(x):
    return max(0.0, min(1.0, float(x)))


def ramp(x):
    u = clamp01(x)
    return u * u * (3.0 - 2.0 * u)


def s5(x):
    u = clamp01(x)
    return u * u * u * (u * (6.0 * u - 15.0) + 10.0)


def mix_val(a, b, t):
    return a + (b - a) * clamp01(t)


def vec3(v):
    return Vector((float(v[0]), float(v[1]), float(v[2])))


def emit_mat(name, color, strength=1.0, rough=0.18, base=None):
    def make(n):
        m = R.solid(n, base or tuple(c * 0.14 for c in color), rough=rough, glow=strength)
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value = (*color, 1.0)
        m.cycles.emission_sampling = "NONE"
        return m
    return Q.mat(name, make)


def frost_mat(name, tint=(0.76, 0.88, 1.0), glow_s=0.0):
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt, (18, 18, 18), "Object")
        ns = R._noise(nt, v, 36.0, 5, 0.65)
        nt.links.new(R._ramp(nt, ns, [(0.35, tuple(c * 0.72 for c in tint)), (0.72, (0.94, 0.97, 1.0))]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.28
        p.inputs["Coat Weight"].default_value = 0.85
        p.inputs["Coat Roughness"].default_value = 0.08
        p.inputs["Subsurface Weight"].default_value = 0.45
        p.inputs["Subsurface Scale"].default_value = 0.02
        if glow_s:
            p.inputs["Emission Color"].default_value = (*tint, 1.0)
            p.inputs["Emission Strength"].default_value = glow_s
            m.cycles.emission_sampling = "NONE"
        R._bump(nt, p, ns, 0.55, 0.0025)
        return m
    return Q.mat(name, make)


def glass_shell_mat(name, tint=(0.68, 0.86, 0.98), alpha=0.35, rough=0.04):
    def make(n):
        m = R.solid(n, tint, rough=rough, coat=1.0)
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Transmission Weight"].default_value = 0.88
        p.inputs["IOR"].default_value = 1.38
        p.inputs["Alpha"].default_value = alpha
        return m
    return Q.mat(name, make)


def hand_matrix(S, who, side="R", g=0, offset=(0.0, 0.0, 0.0), rot_xyz=(0.0, 0.0, 0.0)):
    """Ma trận bám đúng xương cổ tay (handR/handL) theo quy tắc chống trôi."""
    j = moves.J[f"ha{side}"]
    r = Matrix.Rotation(rot_xyz[2], 4, "Z") @ Matrix.Rotation(rot_xyz[1], 4, "Y") @ Matrix.Rotation(rot_xyz[0], 4, "X")
    return S.bone(who, f"hand{side}", g) @ Matrix.Translation(Vector(j) + Vector(offset)) @ r


def camera_phone(name="hero_phone", frosty=0.0, mode="ivy", screen_fn=None, flash_fn=None, S=None):
    """Điện thoại hiện đại viền mỏng 7.2 × 15.0 × 0.82 cm, mặt kính hướng −y.

    mode = "ivy" (ảnh bé gái áo đỏ + người tuyết) | "black" (tắt đen) | "warm" (ảnh ấm).
    Có vòng nút chụp rõ nét ở đáy màn hình, viền nhôm titanium, cụm 3 camera sau, lớp sương giá nếu frosty > 0.
    """
    k = Q.Kit()
    frame = Q.col(f"{name}_frame", (0.14, 0.15, 0.17), rough=0.22, metal=0.95)
    back = Q.col(f"{name}_back", (0.09, 0.10, 0.13), rough=0.35, metal=0.35, coat=0.7)
    glass = Q.col(f"{name}_glass", (0.004, 0.005, 0.008), rough=0.02, coat=1.0)
    ring = Q.col(f"{name}_ring", (0.28, 0.30, 0.33), rough=0.18, metal=1.0)
    # Thân máy vát cạnh
    k.box((0.0725, 0.0082, 0.1505), (0, 0, 0), frame, 0.0036)
    k.box((0.0685, 0.0012, 0.1465), (0, 0.0040, 0), back, 0.0015)
    k.box((0.0695, 0.0010, 0.1475), (0, -0.0041, 0), glass, 0.0005)
    # Nút nguồn bên hông phải (-x)
    k.box((0.0022, 0.0022, 0.018), (-0.0368, 0, 0.020), ring, 0.0006)
    k.box((0.0020, 0.0020, 0.013), (0.0368, 0, 0.028), ring, 0.0006)
    k.box((0.0020, 0.0020, 0.013), (0.0368, 0, 0.010), ring, 0.0006)
    # Cụm camera sau
    k.box((0.028, 0.0026, 0.030), (0.016, 0.0052, 0.052), back, 0.0020)
    for cx, cz in ((0.009, 0.059), (0.009, 0.045), (0.023, 0.052)):
        k.lathe([(0.0058, 0), (0.0058, 0.0022), (0.0046, 0.0022), (0, 0.0014)], ring, (cx, 0.0056, cz), "Y", 18)
        k.lathe([(0.0042, 0.0020), (0, 0.0020)], glass, (cx, 0.0058, cz), "Y", 14)

    # Màn hình: cảnh công viên tuyết + Ivy áo đỏ + người tuyết + nút chụp tròn trắng
    em_list = []

    def scr(n, c, g):
        m = emit_mat(f"{name}_{n}", c, g, rough=0.06, base=(0.004, 0.005, 0.008))
        em_list.append((m, g))
        return m

    if mode != "black":
        sky_m = scr("sky", (0.72, 0.56, 0.42) if mode == "ivy" else (0.98, 0.68, 0.34), 2.1)
        snow_m = scr("snow", (0.82, 0.87, 0.96), 1.9)
        suit_m = scr("suit", (0.92, 0.16, 0.18), 2.4)
        hat_m = scr("hat", (0.96, 0.72, 0.16), 2.5)
        skin_m = scr("skin", (0.96, 0.72, 0.56), 2.0)
        snowman_m = scr("man", (0.95, 0.97, 1.0), 2.2)
        carrot_m = scr("carrot", (1.0, 0.42, 0.06), 2.8)
        ui_m = scr("ui", (0.98, 0.99, 1.0), 3.6)
        dark_m = scr("dark", (0.05, 0.06, 0.08), 0.7)
        bat_m = scr("bat_red", (1.0, 0.16, 0.12) if mode == "ivy" else (0.20, 0.95, 0.42), 3.2)

        y0 = -0.0049
        k.box((0.0650, 0.0002, 0.1415), (0, y0, 0), dark_m)
        k.box((0.0630, 0.0002, 0.072), (0, y0 - 0.0001, 0.022), sky_m)
        k.box((0.0630, 0.0002, 0.044), (0, y0 - 0.00015, -0.026), snow_m)
        # Thanh pin góc trên phải
        k.box((0.011, 0.0002, 0.0052), (-0.021, y0 - 0.00025, 0.063), ui_m)
        k.box((0.0055 if mode == "ivy" else 0.0095, 0.0002, 0.0038), (-0.023 if mode == "ivy" else -0.021, y0 - 0.0003, 0.063), bat_m)
        # Đĩa người tuyết
        for cz, r in ((-0.020, 0.0135), (0.001, 0.0102), (0.017, 0.0074)):
            a = np.linspace(0, math.tau, 24)
            k.add([(-0.014, y0 - 0.00025, cz), *[(-0.014 + r * math.cos(t), y0 - 0.00025, cz + r * math.sin(t)) for t in a]],
                  [(0, i + 1, i + 2) for i in range(23)], snowman_m, False)
        k.box((0.008, 0.0002, 0.0022), (-0.008, y0 - 0.00035, 0.017), carrot_m)
        # Ivy áo đỏ đứng cạnh người tuyết
        k.box((0.014, 0.0002, 0.026), (0.012, y0 - 0.0003, -0.012), suit_m, 0.002)
        k.ball((0.012, y0 - 0.00035, 0.008), 0.0068, skin_m, 14, (1.0, 0.15, 1.0))
        k.ball((0.012, y0 - 0.00040, 0.014), 0.0072, hat_m, 14, (1.0, 0.15, 0.72))
        k.box((0.009, 0.0002, 0.004), (0.001, y0 - 0.00035, 0.000), suit_m)
        # Nút chụp tròn trắng ở dưới màn hình
        a = np.linspace(0, math.tau, 32)
        k.add([(0, y0 - 0.0003, -0.052), *[(0.0102 * math.cos(t), y0 - 0.0003, -0.052 + 0.0102 * math.sin(t)) for t in a]],
              [(0, i + 1, i + 2) for i in range(31)], ui_m, False)
        k.add([(0, y0 - 0.00038, -0.052), *[(0.0084 * math.cos(t), y0 - 0.00038, -0.052 + 0.0084 * math.sin(t)) for t in a]],
              [(0, i + 1, i + 2) for i in range(31)], dark_m, False)
        k.add([(0, y0 - 0.00044, -0.052), *[(0.0072 * math.cos(t), y0 - 0.00044, -0.052 + 0.0072 * math.sin(t)) for t in a]],
              [(0, i + 1, i + 2) for i in range(31)], ui_m, False)

    # Sương giá phủ cạnh nếu cần
    if frosty > 0.0:
        fm = frost_mat(f"{name}_frost", (0.78, 0.90, 1.0), glow_s=0.05)
        rnd = R.rng(47)
        for _ in range(int(70 * frosty)):
            side = rnd.choice((-1, 1))
            fx = side * rnd.uniform(0.025, 0.036)
            fz = rnd.uniform(-0.072, 0.072)
            fy = rnd.uniform(-0.0046, 0.0048)
            k.ball((fx, fy, fz), rnd.uniform(0.0022, 0.0055), fm, 7, (1.1, 0.35, 1.4))

    root = Q.empty(name)
    body = k.ob(f"{name}_body", root)

    flash_ob = None
    if flash_fn is not None and S is not None:
        fl = R.area((0, 0, 0), (0, 1, 0), 0.0, (1.0, 0.96, 0.90), 0.08)
        fl.parent = root
        fl.location = (0.016, 0.018, 0.052)
        fl.rotation_euler = (-math.pi / 2, 0, 0)
        fl.visible_camera = False
        S.value(fl.data, "energy", flash_fn)
        flash_ob = fl

    if screen_fn is not None and S is not None:
        for m, base_g in em_list:
            S.value(Q.glow(m), "default_value", lambda g, bg=base_g: bg * screen_fn(g))

    return NS(root=root, body=body, lit=em_list, flash=flash_ob)


def breath_cloud(S, who, name="breath", f0=0, period=55, strength=0.42):
    """Đám hơi thở mờ bốc ra từ miệng nhân vật khi trời lạnh."""
    ob = Q.steam(S, (0, 0, 0), h=0.28, r=0.075, strength=strength, name=name)
    ob.visible_shadow = False

    def follow(g):
        head = S.bone(who, "head", g)
        u = ((g - f0) % period) / period
        puff = 0.25 + 0.85 * ramp(u / 0.35) * (1.0 - ramp((u - 0.55) / 0.45))
        pos = head @ Vector((0.0, -0.175 - 0.14 * u, 1.465 + 0.06 * u))
        return Matrix.Translation(pos) @ Matrix.Rotation(math.radians(-62), 4, "X") @ Matrix.Scale(puff, 4)

    S.move(ob, follow, scale=True)
    return ob


def snowman(at=(0.0, 0.0, 0.0), yaw=0.0, carrot=True, scarf=False, name="snowman"):
    """Người tuyết cổ điển 3 quả cầu tuyết sần, mắt than, cúc áo, tay cành cây, cà rốt và khăn quàng."""
    k = Q.Kit()
    sn = Q.grain("sman_snow", (0.58, 0.63, 0.72), (0.86, 0.89, 0.94), scale=8.0, bump=0.42, dist=0.008, rough=0.86)
    coal = Q.col("sman_coal", (0.025, 0.025, 0.028), rough=0.55)
    twig = Q.grain("sman_twig", (0.12, 0.075, 0.04), (0.22, 0.14, 0.08), scale=12.0, bump=0.4, dist=0.004, rough=0.88)
    car_m = Q.col("sman_carrot", (0.88, 0.28, 0.04), rough=0.52)
    sc_m = Q.fabric("sman_scarf", (0.64, 0.12, 0.12), 450)
    sc_t = Q.fabric("sman_stripe", (0.86, 0.76, 0.52), 450)

    k.ball((0, 0, 0.28), 0.34, sn, 26, (1.03, 1.0, 0.90))
    k.ball((0, 0, 0.70), 0.25, sn, 24, (1.02, 0.98, 0.92))
    k.ball((0, 0, 1.03), 0.17, sn, 22, (1.0, 0.98, 0.96))
    # Mắt than & nụ cười sỏi
    for sx in (-1, 1):
        k.ball((sx * 0.062, -0.152, 1.075), 0.020, coal, 10)
    for i in range(5):
        a = -0.58 + 0.29 * i
        k.ball((0.082 * math.sin(a), -0.154 * math.cos(a) - 0.008, 0.985 + 0.016 * (1 - math.cos(a * 2.2))), 0.013, coal, 8)
    # Ba cúc áo
    for cz in (0.80, 0.69, 0.57):
        k.ball((0, -0.238, cz), 0.022, coal, 10)
    # Tay cành cây
    for sx in (-1, 1):
        k.tube([(sx * 0.21, 0.0, 0.74), (sx * 0.44, -0.04, 0.84), (sx * 0.58, -0.08, 0.98)], 0.016, twig, n=8, radii=[1.1, 0.8, 0.45])
        k.tube([(sx * 0.47, -0.05, 0.88), (sx * 0.54, -0.07, 1.03)], 0.009, twig, n=6, radii=[0.9, 0.4])
    if carrot:
        k.lathe([(0.026, 0), (0.019, 0.055), (0.010, 0.115), (0, 0.155)], car_m, (0, -0.158, 1.03), "Y", 14, mx=Matrix.Translation((0, -0.158, 1.03)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, 0.158, -1.03)))
    if scarf:
        ring = [(0.165 * math.cos(a), 0.165 * math.sin(a), 0.895 + 0.008 * math.sin(a * 2)) for a in np.linspace(0, math.tau, 28)]
        k.tube(ring, 0.036, sc_m, n=10)
        k.tube([(-0.08, -0.16, 0.89), (-0.11, -0.20, 0.74), (-0.09, -0.22, 0.58)], 0.032, sc_m, n=8, radii=[1.0, 1.15, 0.95])
        k.tube([(-0.10, -0.21, 0.65), (-0.095, -0.215, 0.62)], 0.034, sc_t, n=8)
    root = Q.empty(name, at)
    root.rotation_mode = "XYZ"
    root.rotation_euler = (0, 0, math.radians(yaw))
    return NS(root=root, body=k.ob(f"{name}_body", root))


def carrot_prop(name="carrot"):
    """Củ cà rốt tươi cầm tay bé Ivy, gốc ở giữa thân củ."""
    k = Q.Kit()
    car_m = Q.col("carrot_body", (0.90, 0.28, 0.04), rough=0.48)
    leaf = Q.col("carrot_leaf", (0.09, 0.30, 0.08), rough=0.7)
    k.lathe([(0.0, -0.075), (0.011, -0.025), (0.020, 0.035), (0.024, 0.068), (0.016, 0.080), (0, 0.080)], car_m, (0, 0, 0), "Y", 14)
    for i in range(4):
        a = i * math.tau / 4
        k.tube([(0, 0.078, 0), (0.018 * math.cos(a), 0.118, 0.018 * math.sin(a))], 0.0045, leaf, n=5, radii=[1.1, 0.4])
    root = Q.empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def thermometer(at=(0, 0, 0), yaw=0.0, frost=0.8, name="thermo"):
    """Nhiệt kế ống thuỷ tinh gắn gỗ ngoài công viên, cột cồn đỏ nằm ngay dưới vạch 32°F (đóng băng)."""
    k = Q.Kit()
    wood = Q.grain("th_wood", (0.20, 0.12, 0.07), (0.36, 0.23, 0.13), scale=5.0, bump=0.35, dist=0.003, rough=0.78)
    brass = Q.col("th_brass", (0.68, 0.50, 0.22), rough=0.28, metal=0.95)
    red = Q.col("th_red", (0.86, 0.06, 0.04), rough=0.14, coat=1.0, glow=0.28)
    glass = Q.clear_glass("th_glass", (0.92, 0.96, 1.0))
    tick = Q.col("th_tick", (0.08, 0.09, 0.11), rough=0.5)
    blue_tick = Q.col("th_freeze", (0.14, 0.48, 0.92), rough=0.3, glow=0.65)
    plate = Q.col("th_plate", (0.86, 0.85, 0.80), rough=0.45)

    # Bảng gỗ + mặt sáng có vạch chia (không chữ để tuân luật hình)
    k.box((0.082, 0.018, 0.310), (0, 0.012, 0), wood, 0.006)
    k.box((0.066, 0.003, 0.275), (0, 0.002, 0), plate, 0.002)
    # Ống thuỷ tinh & bầu cồn đỏ dưới đáy
    k.lathe([(0.009, 0), (0.009, 0.215), (0, 0.222)], glass, (0, -0.008, -0.100), "Z", 20)
    k.ball((0, -0.008, -0.105), 0.018, red, 18)
    # Cột cồn đỏ dừng ngay dưới vạch băng (z = 0.008)
    k.lathe([(0.0046, 0), (0.0046, 0.112), (0, 0.112)], red, (0, -0.008, -0.105), "Z", 14)
    # Vòng kẹp đồng
    for cz in (-0.065, 0.078):
        k.box((0.032, 0.016, 0.008), (0, -0.006, cz), brass, 0.002)
    # Các vạch chia nhiệt độ; vạch xanh lam đậm = điểm đóng băng 32°F
    for i in range(15):
        z = -0.065 + i * 0.0125
        is_freeze = i == 6  # z = 0.010, ngay trên đỉnh cột đỏ!
        w = 0.022 if is_freeze else (0.016 if i % 2 == 0 else 0.010)
        h = 0.0036 if is_freeze else 0.0018
        m = blue_tick if is_freeze else tick
        for sx in (-1, 1):
            k.box((w, 0.0014, h), (sx * (0.014 + w / 2), -0.0005, z), m)
    # Tinh thể băng bám quanh ống và mép gỗ
    if frost > 0.0:
        fm = frost_mat("th_frost", (0.76, 0.90, 1.0), glow_s=0.14)
        rnd = R.rng(19)
        for _ in range(int(55 * frost)):
            fx = rnd.uniform(-0.044, 0.044)
            fz = rnd.uniform(-0.12, 0.145)
            fy = rnd.uniform(-0.012, 0.004)
            if abs(fx) > 0.011 or fz > 0.02:
                k.ball((fx, fy, fz), rnd.uniform(0.0035, 0.009), fm, 7, (1.2, 0.45, 0.9))

    root = Q.empty(name, at)
    root.rotation_mode = "XYZ"
    root.rotation_euler = (0, 0, math.radians(yaw))
    return NS(root=root, body=k.ob(f"{name}_body", root))


def park_tree_trunk(at=(-0.56, -0.22, 0.0), r=0.22, h=3.2, name="thermo_tree"):
    """Thân cây gỗ xù xì gần máy để gắn nhiệt kế tiền cảnh ở C02."""
    k = Q.Kit()
    bark = Q.grain("pt_bark", (0.11, 0.075, 0.055), (0.22, 0.155, 0.115), scale=9.0, axis=(4, 4, 1.2), bump=0.65, dist=0.010, rough=0.92)
    snow_m = Q.grain("pt_snow", (0.56, 0.62, 0.72), (0.85, 0.88, 0.94), scale=4.0, bump=0.3, dist=0.006, rough=0.86)
    pts = [(at[0] + 0.03 * math.sin(z * 1.4), at[1] + 0.02 * math.cos(z * 1.1), z) for z in np.linspace(-0.1, h, 10)]
    radii = [r * (1.22 if i == 0 else 1.0 - 0.14 * i / 9) for i in range(10)]
    k.tube(pts, 1.0, bark, n=18, radii=radii)
    k.ball((at[0], at[1], 0.04), r * 1.35, snow_m, 14, (1.1, 1.1, 0.35))
    return k.ob(name)


def pouch_cell(name="pouch_cell", frosty=0.0, size=(0.064, 0.0055, 0.095), glow_amber=0.0):
    """Viên pin Li-ion túi bạc hiện đại có tai cực đồng/nhôm và lớp sương giá nếu lạnh."""
    k = Q.Kit()
    foil = Q.col(f"{name}_foil", (0.64, 0.67, 0.72), rough=0.26, metal=0.92)
    tape = Q.col(f"{name}_tape", (0.88, 0.68, 0.16), rough=0.35)
    tab_c = Q.col(f"{name}_tabc", (0.84, 0.48, 0.24), rough=0.22, metal=0.96)
    tab_a = Q.col(f"{name}_taba", (0.76, 0.79, 0.83), rough=0.24, metal=0.96)
    sx, sy, sz = size
    k.box((sx, sy, sz), (0, 0, 0), foil, min(sx, sy) * 0.38)
    k.box((sx * 0.82, sy + 0.0008, sz * 0.12), (0, 0, sz * 0.40), tape, 0.0006)
    k.box((sx * 0.16, 0.0012, sz * 0.16), (-sx * 0.22, 0, sz * 0.56), tab_c, 0.0004)
    k.box((sx * 0.16, 0.0012, sz * 0.16), (sx * 0.22, 0, sz * 0.56), tab_a, 0.0004)
    if glow_amber > 0.0:
        gm = emit_mat(f"{name}_warm", (1.0, 0.62, 0.18), glow_amber)
        k.box((sx * 0.72, sy + 0.0010, sz * 0.66), (0, 0, -sz * 0.04), gm, 0.001)
    if frosty > 0.0:
        fm = frost_mat(f"{name}_fr", (0.76, 0.90, 1.0), glow_s=0.10)
        rnd = R.rng(31)
        for _ in range(int(85 * frosty)):
            fx = rnd.uniform(-sx * 0.52, sx * 0.52)
            fz = rnd.uniform(-sz * 0.52, sz * 0.52)
            fy = rnd.choice((-1, 1)) * sy * 0.52
            k.ball((fx, fy, fz), rnd.uniform(0.0025, 0.0068), fm, 7, (1.2, 0.5, 1.0))
    root = Q.empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def usb_cable_plug(name="usb_cable"):
    """Đầu cáp sạc USB-C trắng hiện đại kèm dây cong mềm."""
    k = Q.Kit()
    white = Q.col("usb_white", (0.86, 0.86, 0.84), rough=0.35, coat=0.4)
    tip = Q.col("usb_metal", (0.68, 0.70, 0.73), rough=0.22, metal=0.98)
    k.box((0.012, 0.032, 0.007), (0, 0, 0), white, 0.0025)
    k.box((0.0085, 0.0085, 0.0032), (0, -0.020, 0), tip, 0.001)
    pts = [(0, 0.016, 0), (0, 0.055, -0.018), (0.015, 0.12, -0.055), (0.05, 0.22, -0.095), (0.09, 0.34, -0.10)]
    k.tube(pts, 0.0030, white, n=8, res=5)
    root = Q.empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def marsh_bowl(at=(0, 0, 0), name="marsh_bowl"):
    """Bát nhỏ đựng kẹo marshmallow trên quầy ca cao."""
    k = Q.Kit()
    bowl = Q.col("mb_ceramic", (0.76, 0.72, 0.66), rough=0.28, coat=0.6)
    marsh = Q.col("mb_white", (0.92, 0.89, 0.83), rough=0.82)
    k.lathe([(0, 0), (0.042, 0), (0.068, 0.032), (0.072, 0.058), (0.066, 0.058), (0.060, 0.030), (0.036, 0.006), (0, 0.006)], bowl, n=26)
    for x, y, z, r in ((0, 0, 0.048, 0.012), (-0.024, 0.014, 0.046, 0.011), (0.022, -0.010, 0.047, 0.011), (0.010, 0.024, 0.045, 0.011), (-0.018, -0.022, 0.045, 0.011), (0.0, 0.0, 0.062, 0.011)):
        k.lathe([(r, -0.009), (r, 0.009), (0, 0.009)], marsh, (x, y, z), n=12)
    root = Q.empty(name, at)
    return NS(root=root, body=k.ob(f"{name}_body", root))
