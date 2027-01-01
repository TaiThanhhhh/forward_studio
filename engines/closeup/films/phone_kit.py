"""Đồ nghề dùng chung cho phim phone: nhân vật, điện thoại màn hình động, người tuyết, nhiệt kế, cáp sạc, hơi thở, tuyết phủ."""
import math
import os
from types import SimpleNamespace as NS

import body_kit as BK
import bpy
import moves
import numpy as np
import props as Q
import rig as R
from clips_things import _text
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


IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")


def picture_mat(name, file):
    """Kính tối, bên dưới là ảnh phát sáng (màn hình đang bật); độ sáng ở Q.glow(m)."""
    m = R.solid(Q.tagged(name), (0.004, 0.005, 0.007), rough=0.10, coat=0.6)
    nt = m.node_tree
    p, tx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexImage")
    path = os.path.join(IMG, file)
    if os.path.exists(path):
        tx.image = bpy.data.images.load(path, check_existing=True)
        nt.links.new(tx.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 1.0
    return m


def picture(name, m, w, h, r, at=(0, 0, 0)):
    """Tấm ảnh bo góc quay mặt về −y, đủ toạ độ ảnh."""
    v = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        v += [(cx + r * math.cos(math.radians(a0 + q)), 0.0, cz + r * math.sin(math.radians(a0 + q))) for q in range(0, 91, 10)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [tuple(range(len(v)))[::-1]])
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        x, _, z = v[lp.vertex_index]
        uv.data[lp.index].uv = (x / w + 0.5, z / h + 0.5)
    me.materials.append(m)
    me.update()
    return Q.put(name, me, None, at)


def rime_mat(name, half, amount=0.5, size=None):
    """Lớp sương giá mờ: dày ở mép, tan dần vào giữa, viền lởm chởm như hoa băng. half = nửa rộng, nửa cao của tấm (mét)."""
    m = R.solid(Q.tagged(name), (0.80, 0.87, 0.94), rough=0.75)
    nt = m.node_tree
    p, tc, sp = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    ex = BK.math_(nt, "ABSOLUTE", BK.math_(nt, "DIVIDE", sp.outputs[0], half[0]))
    ez = BK.math_(nt, "ABSOLUTE", BK.math_(nt, "DIVIDE", sp.outputs[2], half[1]))
    no, fine = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeTexNoise")
    k = size or 0.9 / min(half)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = k, 6.0, 1.6
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = k * 16, 5.0
    for q in (no, fine):
        nt.links.new(tc.outputs["Object"], q.inputs["Vector"])
    e = BK.math_(nt, "MAXIMUM", ex, ez)
    a = BK.math_(nt, "ADD", e, BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", no.outputs[0], 0.5), 1.5))
    a = BK.math_(nt, "DIVIDE", BK.math_(nt, "SUBTRACT", a, 1.02 - 0.55 * amount), 0.42, clamp=True)
    a = BK.math_(nt, "MULTIPLY", a, BK.math_(nt, "MULTIPLY_ADD", fine.outputs[0], 1.3, 0.10), clamp=True)
    nt.links.new(a, p.inputs["Alpha"])
    return m


def snow_cap(name, kit_fn, voxel=0.004):
    """Tuyết đọng thật: nhiều khối tròn hoà liền thành một mảng mềm. kit_fn(k, m) thả các khối."""
    m = Q.grain(f"{name}_m", (0.62, 0.68, 0.76), (0.90, 0.93, 0.97), scale=60, bump=0.35, dist=0.002, rough=0.82)
    k = Q.Kit()
    kit_fn(k, m)
    return BK.blend(name, k, m, voxel, 5)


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

    em_list = []
    root = Q.empty(name)
    if mode != "black":
        sm = picture_mat(f"{name}_pic", {"ivy": "finder.png", "warm": "photo.png"}.get(mode, mode))
        em_list.append((sm, 1.0))
        picture(f"{name}_screen", sm, 0.0676, 0.1456, 0.0033, (0, -0.00475, 0)).parent = root
    if frosty > 0.0:
        rm = rime_mat(f"{name}_rime", (0.0360, 0.0750), frosty)
        Q.Kit().box((0.0722, 0.0002, 0.1500), (0, -0.0050, 0), rm, 0.0001).box((0.0722, 0.0002, 0.1500), (0, 0.0049, 0), rm, 0.0001).ob(f"{name}_rime", root)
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


def thermometer(at=(0, 0, 0), yaw=0.0, frost=0.8, name="thermo", temp=28.0):
    """Nhiệt kế vườn tráng men: thang °F có số, vạch 32 xanh, cột cồn đỏ dừng ở `temp`; tuyết đọng trên đỉnh, sương giá bám mép."""
    k = Q.Kit()
    wood = Q.grain("th_wood", (0.16, 0.085, 0.045), (0.30, 0.18, 0.10), scale=18.0, axis=(3, 3, 0.4), bump=0.35, dist=0.002, rough=0.70)
    red = Q.col("th_red", (0.72, 0.025, 0.015), rough=0.14, coat=1.0)
    glass = Q.clear_glass("th_glass", (0.94, 0.97, 1.0))
    ink, blue = Q.col("th_ink", (0.020, 0.022, 0.028), rough=0.5), Q.col("th_blue", (0.015, 0.16, 0.62), rough=0.4)
    plate, steel = Q.col("th_plate", (0.80, 0.78, 0.71), rough=0.30, coat=0.5), Q.col("th_steel", (0.55, 0.55, 0.54), rough=0.3, metal=1.0)

    def z_of(t):
        return -0.082 + (t + 20) * 0.00155                                         # −20 → 120 °F
    k.box((0.086, 0.016, 0.330), (0, 0.012, 0), wood, 0.005).box((0.070, 0.004, 0.300), (0, 0.003, 0), plate, 0.0018)
    k.lathe([(0.0050, 0), (0.0050, z_of(120) + 0.112), (0.0035, z_of(120) + 0.117), (0, z_of(120) + 0.118)], glass, (0, -0.006, -0.106), "Z", 20)
    k.ball((0, -0.006, -0.112), 0.0105, red, 24)
    k.lathe([(0.0030, 0), (0.0030, z_of(temp) + 0.112), (0, z_of(temp) + 0.113)], red, (0, -0.006, -0.112), "Z", 14)
    for cz in (-0.092, z_of(116)):
        k.tube([(-0.011, 0.001, cz), (-0.007, -0.010, cz), (0.007, -0.010, cz), (0.011, 0.001, cz)], 0.0012, steel, n=6, res=4)
    for cz in (-0.140, 0.140):
        k.lathe([(0.0045, 0), (0.0040, 0.0015), (0, 0.0020)], steel, (0, 0.0005, cz), "Y", 16)
    for t in range(-20, 121, 2):
        w = 0.0095 if t % 20 == 0 else 0.0068 if t % 10 == 0 else 0.0042
        k.box((w, 0.0006, 0.0008 if t % 10 else 0.0012), (0.0085 + w / 2, 0.0008, z_of(t)), ink)
    k.box((0.030, 0.0007, 0.0018), (-0.0225, 0.0006, z_of(32)), blue).box((0.0135, 0.0008, 0.0018), (0.0152, 0.0006, z_of(32)), blue)
    root = Q.empty(name, at)
    body = k.ob(f"{name}_body", root)
    for t in range(-20, 121, 20):
        _text(str(t).replace("-", "\u2212"), 0.0110, ink, (0.0258, 0.0005, z_of(t))).parent = root
    _text("32", 0.0150, blue, (-0.0250, 0.0004, z_of(32) + 0.0092)).parent = root
    _text("\u00b0F", 0.0150, ink, (-0.0225, 0.0004, z_of(108))).parent = root
    if frost > 0.0:
        Q.Kit().box((0.0705, 0.0002, 0.3005), (0, -0.00125, 0), rime_mat("th_rime", (0.0352, 0.150), 0.24 * frost)).ob(f"{name}_rime", root)

        def lumps(q, m):
            rnd = R.rng(19)
            for i in range(26):
                x = -0.044 + 0.088 * i / 25
                q.ball((x, 0.010 + rnd.uniform(-0.004, 0.004), 0.166 + 0.006 * math.cos(x * 34)), rnd.uniform(0.010, 0.0145), m, 10, (1.2, 1.1, 0.72))
            for i in range(9):
                q.ball((-0.026 + i * 0.0065, 0.001, 0.151), rnd.uniform(0.004, 0.0065), m, 8, (1.3, 0.8, 0.6))
        snow_cap("th_snow", lumps, 0.0018).parent = root
    root.rotation_mode = "XYZ"
    root.rotation_euler = (0, 0, math.radians(yaw))
    return NS(root=root, body=body)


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


def pouch_cell(name="pouch_cell", frosty=0.0, size=(0.064, 0.0055, 0.095)):
    """Viên pin điện thoại thật: túi nhôm đen mờ, mép hàn gập hai bên, nhãn trắng, bản mạch bảo vệ nhỏ và tai cực trên đầu."""
    k = Q.Kit()
    foil = Q.grain(f"{name}_foil", (0.022, 0.023, 0.026), (0.050, 0.052, 0.058), scale=90, bump=0.18, dist=0.0003, rough=0.36, metal=0.55)
    seal = Q.grain(f"{name}_seal", (0.30, 0.31, 0.32), (0.58, 0.59, 0.60), scale=220, bump=0.5, dist=0.0002, rough=0.34, metal=1.0)
    label, ink = Q.col(f"{name}_label", (0.72, 0.72, 0.70), rough=0.55), Q.col(f"{name}_ink", (0.03, 0.03, 0.035), rough=0.6)
    pcb, chip = Q.col(f"{name}_pcb", (0.010, 0.075, 0.040), rough=0.35, coat=0.4), Q.col(f"{name}_chip", (0.018, 0.019, 0.021), rough=0.4)
    nickel, gold = Q.col(f"{name}_ni", (0.62, 0.61, 0.58), rough=0.28, metal=1.0), Q.col(f"{name}_gold", (0.82, 0.56, 0.20), rough=0.25, metal=1.0)
    sx, sy, sz = size
    k.box((sx, sy, sz), (0, 0, 0), foil, sy * 0.36)
    for s in (-1, 1):
        k.box((sy * 0.16, sy * 0.86, sz * 0.985), (s * (sx / 2 + sy * 0.07), 0, 0), seal, sy * 0.05)
    k.box((sx * 0.74, sy * 0.012, sz * 0.40), (0, -sy * 0.503, -sz * 0.10), label, sy * 0.004)
    rnd = R.rng(5)
    for r in range(9):
        z = -sz * 0.10 + sz * 0.105 - r * sz * 0.030
        x = -sx * 0.33
        while x < sx * (0.10 if r > 3 else 0.30):
            w = rnd.uniform(0.02, 0.07) * sx
            k.box((w, sy * 0.010, sz * 0.011), (x + w / 2, -sy * 0.512, z), ink)
            x += w + sx * 0.014
    for a in range(11):                                                            # mã vạch
        k.box((sx * (0.006 + 0.007 * (a % 3)), sy * 0.010, sz * 0.090), (sx * (0.16 + a * 0.017), -sy * 0.512, -sz * 0.235), ink)
    top = sz / 2
    k.box((sx * 0.86, sy * 0.30, sz * 0.055), (0, 0, top + sz * 0.036), pcb, sy * 0.03)
    for x in (-0.33, 0.33):
        k.box((sx * 0.13, sy * 0.10, sz * 0.065), (sx * x, -sy * 0.20, top + sz * 0.016), nickel, sy * 0.02)
    for x, w in ((-0.14, 0.11), (0.02, 0.11), (0.16, 0.06)):
        k.box((sx * w, sy * 0.26, sz * 0.034), (sx * x, -sy * 0.27, top + sz * 0.038), chip, sy * 0.03)
    for i in range(5):
        k.box((sx * 0.016, sy * 0.12, sz * 0.012), (sx * (-0.05 + i * 0.030), -sy * 0.18, top + sz * 0.056), gold)
    k.tube([(sx * 0.24, 0, top + sz * 0.05), (sx * 0.24, -sy * 0.2, top + sz * 0.11), (sx * 0.16, -sy * 0.5, top + sz * 0.15)], sy * 0.14, gold, n=8, res=5)
    root = Q.empty(name)
    body = k.ob(f"{name}_body", root)
    if frosty > 0.0:
        Q.Kit().box((sx * 1.01, sy * 0.02, sz * 1.0), (0, -sy * 0.56, 0), rime_mat(f"{name}_rime", (sx / 2, sz / 2), frosty)).ob(f"{name}_rime", root)
    return NS(root=root, body=body)


def usb_cable_plug(name="usb_cable"):
    """Đầu cáp sạc USB-C trắng, dây thõng xuống mặt quầy rồi chạy tới cục sạc (gốc = đầu cắm, mặt quầy thấp hơn 13 cm)."""
    k = Q.Kit()
    white = Q.col("usb_white", (0.86, 0.86, 0.84), rough=0.35, coat=0.4)
    tip = Q.col("usb_metal", (0.68, 0.70, 0.73), rough=0.22, metal=0.98)
    k.box((0.012, 0.032, 0.007), (0, 0, 0), white, 0.0025)
    k.box((0.0085, 0.0085, 0.0032), (0, -0.020, 0), tip, 0.001)
    pts = [(0, 0.016, 0), (-0.004, 0.050, -0.004), (-0.030, 0.082, -0.050), (-0.055, 0.075, -0.112), (-0.085, 0.030, -0.128), (-0.135, 0.030, -0.128), (-0.165, 0.075, -0.125)]
    k.tube(pts, 0.0026, white, n=10, res=8)
    k.box((0.046, 0.046, 0.030), (-0.172, 0.098, -0.117), white, 0.006)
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
