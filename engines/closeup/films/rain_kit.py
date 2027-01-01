"""Đồ nghề dùng chung riêng cho phim rain: nhân vật, hộp bánh, mưa xiên động, giọt macro, cửa vàng, áo ướt."""
import math
from types import SimpleNamespace as NS

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from arms_kit import calm
from mathutils import Matrix, Vector

FPS = 30.0
JUNE_SIZE = 0.94
JUNE = {
    "build": "woman", "skin": "#d8a583", "hair": "#231610", "hairdo": "ponytail",
    "top": "shirt:#cfd4d8", "bottom": "trousers:#2c3036",
    "shoes": "sneakers:#dcdad4:#30353b", "belt": "#281c14",
}
JUNE_RAIN = {
    **JUNE,
    "top": "raincoat:#e3b32c", "shoes": "boots:#3a281d",
}
STILL_MAN = {
    "build": "man", "skin": "#b98260", "hair": "#1f1916", "hairdo": "short",
    "top": "jacket:#354656", "bottom": "jeans:#2b3b50", "shoes": "sneakers:#c9c7c0:#24262b",
}
BENT_MAN = {
    "build": "man", "skin": "#c89674", "hair": "#3e3630", "hairdo": "short",
    "top": "coat:#4a4e54", "bottom": "trousers:#25272b", "shoes": "boots:#2d2018",
}
DAD = {
    "build": "man", "skin": "#d4a182", "hair": "#c6c4be", "hairdo": "short", "age": "old",
    "top": "sweater:#6d4732", "bottom": "trousers:#2e3138", "shoes": "sneakers:#514b46",
}
MOM = {
    "build": "woman", "skin": "#d4a182", "hair": "#b2a99f", "hairdo": "bun", "age": "old",
    "top": "sweater:#8e4e58", "bottom": "trousers:#32353d", "shoes": "sneakers:#dad7cf",
}
SIS = {
    "build": "woman", "skin": "#d8a583", "hair": "#2a1911", "hairdo": "bob",
    "top": "longsleeve:#3f635d", "bottom": "jeans:#2c4059", "shoes": "sneakers:#e5e3dc",
}
KID = {
    "build": "kid", "skin": "#d8a583", "hair": "#2a1911", "hairdo": "short",
    "top": "hoodie:#c96e35", "bottom": "joggers:#2b313a", "shoes": "sneakers:#e2dfd8",
}
TESTER_A = {
    "build": "man", "skin": "#9d6e4c", "hair": "#1c1512", "hairdo": "short",
    "top": "hoodie:#a82e24", "bottom": "joggers:#9b2820", "shoes": "runners:#2a2c30",
    "hat": "beanie:#8c221a",
}
TESTER_B = {
    "build": "man", "skin": "#b98260", "hair": "#261a14", "hairdo": "short",
    "top": "hoodie:#a82e24", "bottom": "joggers:#9b2820", "shoes": "runners:#32353a",
    "hat": "beanie:#8c221a",
}
WEATHER_A = {
    "build": "man", "skin": "#c89674", "hair": "#2c221c", "hairdo": "short",
    "top": "hoodie:#85898f", "bottom": "joggers:#7e8288", "shoes": "runners:#d2d4d8",
    "hat": "beanie:#767a80",
}
WEATHER_B = {
    "build": "man", "skin": "#c28e6b", "hair": "#3a2e25", "hairdo": "short",
    "top": "hoodie:#85898f", "bottom": "joggers:#7e8288", "shoes": "runners:#c9cbd0",
    "hat": "beanie:#767a80",
}
BRADLEY = {
    "build": "man", "skin": "#d9a98b", "hair": "#46372c", "hairdo": "short",
    "top": "coat:#232833", "bottom": "trousers:#1d2026", "shoes": "boots:#1e1610",
    "hat": "flatcap:#24211d",
}


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def ramp(x):
    t = clamp(x)
    return t * t * (3.0 - 2.0 * t)


def mix_val(a, b, t):
    u = clamp(t)
    return a + (b - a) * u


def _clear_keys(ob):
    if ob and ob.animation_data:
        ob.animation_data_clear()


def wet_shirt(S, who, top_fn=None, front_fn=None, base_hex="#cfd4d8"):
    """Làm sẫm và bóng vùng vai trên và mặt trước áo theo khung phim bằng node shader (không z-fighting)."""
    mat = bpy.data.materials.get(f"{who}:shirt") or bpy.data.materials.get(f"{who}:jacket") or bpy.data.materials.get(f"{who}:coat")
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return
    if "rain_wet_top" in nt.nodes:
        w_top = nt.nodes["rain_wet_top"].outputs[0]
        w_front = nt.nodes["rain_wet_front"].outputs[0]
    else:
        n_top = nt.nodes.new("ShaderNodeValue")
        n_top.name = "rain_wet_top"
        n_top.outputs[0].default_value = 0.0
        n_front = nt.nodes.new("ShaderNodeValue")
        n_front.name = "rain_wet_front"
        n_front.outputs[0].default_value = 0.0
        w_top, w_front = n_top.outputs[0], n_front.outputs[0]

        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])

        noise = R._noise(nt, tc.outputs["Object"], 16.0, 4, 0.55)
        jitter = nt.nodes.new("ShaderNodeMath")
        jitter.operation = "MULTIPLY_ADD"
        jitter.inputs[1].default_value = 0.14
        jitter.inputs[2].default_value = -0.07
        nt.links.new(noise, jitter.inputs[0])

        z_j = nt.nodes.new("ShaderNodeMath")
        z_j.operation = "ADD"
        nt.links.new(sep.outputs["Z"], z_j.inputs[0])
        nt.links.new(jitter.outputs[0], z_j.inputs[1])

        top_mask = nt.nodes.new("ShaderNodeMapRange")
        top_mask.clamp = True
        top_mask.inputs["From Min"].default_value = 1.18
        top_mask.inputs["From Max"].default_value = 1.38
        nt.links.new(z_j.outputs[0], top_mask.inputs["Value"])

        y_j = nt.nodes.new("ShaderNodeMath")
        y_j.operation = "ADD"
        nt.links.new(sep.outputs["Y"], y_j.inputs[0])
        nt.links.new(jitter.outputs[0], y_j.inputs[1])

        front_mask = nt.nodes.new("ShaderNodeMapRange")
        front_mask.clamp = True
        front_mask.inputs["From Min"].default_value = -0.01
        front_mask.inputs["From Max"].default_value = -0.14
        nt.links.new(y_j.outputs[0], front_mask.inputs["Value"])

        m_top = nt.nodes.new("ShaderNodeMath")
        m_top.operation = "MULTIPLY"
        nt.links.new(top_mask.outputs["Result"], m_top.inputs[0])
        nt.links.new(w_top, m_top.inputs[1])

        m_front = nt.nodes.new("ShaderNodeMath")
        m_front.operation = "MULTIPLY"
        nt.links.new(front_mask.outputs["Result"], m_front.inputs[0])
        nt.links.new(w_front, m_front.inputs[1])

        wet = nt.nodes.new("ShaderNodeMath")
        wet.operation = "MAXIMUM"
        wet.use_clamp = True
        nt.links.new(m_top.outputs[0], wet.inputs[0])
        nt.links.new(m_front.outputs[0], wet.inputs[1])

        old_col_link = bsdf.inputs["Base Color"].links[0] if bsdf.inputs["Base Color"].links else None
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(wet.outputs[0], mix.inputs["Factor"])
        if old_col_link:
            nt.links.new(old_col_link.from_socket, mix.inputs["A"])
            dry = R.hexlin(base_hex)
        else:
            dry = tuple(bsdf.inputs["Base Color"].default_value[:3])
            mix.inputs["A"].default_value = (*dry, 1.0)
        mix.inputs["B"].default_value = (dry[0] * 0.34, dry[1] * 0.37, dry[2] * 0.42, 1.0)
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

        rmix = nt.nodes.new("ShaderNodeMapRange")
        rmix.clamp = True
        rmix.inputs["From Min"].default_value = 0.0
        rmix.inputs["From Max"].default_value = 1.0
        rmix.inputs["To Min"].default_value = 0.85
        rmix.inputs["To Max"].default_value = 0.24
        nt.links.new(wet.outputs[0], rmix.inputs["Value"])
        nt.links.new(rmix.outputs["Result"], bsdf.inputs["Roughness"])

    if top_fn is not None:
        S.value(nt.nodes["rain_wet_top"].outputs[0], "default_value", top_fn)
    if front_fn is not None:
        S.value(nt.nodes["rain_wet_front"].outputs[0], "default_value", front_fn)


def cake_box(S=None, *, name="cake_box", open_fn=None, spots=0.0, size=JUNE_SIZE, ribbon=(0.76, 0.14, 0.18)):
    """Hộp bánh sinh nhật phẳng 28×28×12 cm kèm ruy băng nơ, nắp mở được và bánh kem bên trong. Gốc: tâm mặt đáy hộp."""
    Q.tag(S.name if S else "rain")
    sc = size
    w, d, h = 0.28 * sc, 0.28 * sc, 0.12 * sc
    card = Q.grain("cake_card", (0.88, 0.85, 0.80), (0.94, 0.92, 0.88), scale=120, bump=0.05, rough=0.72)
    rib = Q.mat(f"ribbon_{name}", lambda n: R.solid(n, ribbon, rough=0.35, coat=0.3))
    gold = Q.col("cake_board", (0.72, 0.56, 0.22), rough=0.25, metal=0.85)
    root = Q.empty(name)

    base = Q.Kit()
    base.box((w, d, 0.008 * sc), (0, 0, 0.004 * sc), card, 0.002 * sc)
    for sx in (-1, 1):
        base.box((0.007 * sc, d, h * 0.78), (sx * (w / 2 - 0.0035 * sc), 0, h * 0.39), card, 0.0015 * sc)
        base.box((w, 0.007 * sc, h * 0.78), (0, sx * (d / 2 - 0.0035 * sc), h * 0.39), card, 0.0015 * sc)
    base.lathe([(0, 0.008 * sc), (0.112 * sc, 0.008 * sc), (0.115 * sc, 0.013 * sc), (0, 0.013 * sc)], gold, n=36)
    base.ob(f"{name}_base", root)

    # Bánh kem bên trong (lớp kem trắng + dâu + 3 nến nhỏ lung linh)
    ck = Q.Kit()
    frost = Q.grain("cake_frost", (0.96, 0.90, 0.82), (0.99, 0.95, 0.88), scale=30, bump=0.14, rough=0.52, coat=0.2)
    jam = Q.col("cake_berry", (0.64, 0.06, 0.08), rough=0.20, coat=0.85)
    choc = Q.col("cake_choc", (0.18, 0.08, 0.04), rough=0.35, coat=0.45)
    leaf = Q.col("cake_mint", (0.08, 0.30, 0.09), rough=0.55)
    ck.lathe([(0, 0.013 * sc), (0.098 * sc, 0.013 * sc), (0.100 * sc, 0.048 * sc), (0.098 * sc, 0.072 * sc), (0, 0.072 * sc)], frost, n=40)
    ck.lathe([(0, 0.042 * sc), (0.0995 * sc, 0.042 * sc), (0.0995 * sc, 0.049 * sc), (0, 0.049 * sc)], choc, n=40)
    for i in range(10):
        a = i * math.tau / 10
        r = 0.076 * sc
        ck.ball((r * math.cos(a), r * math.sin(a), 0.076 * sc), 0.011 * sc, jam, 12, (1.0, 1.0, 1.15))
        ck.ball(((r - 0.012 * sc) * math.cos(a), (r - 0.012 * sc) * math.sin(a), 0.073 * sc), 0.008 * sc, leaf, 8, (1.4, 0.8, 0.3))
    for i, (cx, cy, c_col) in enumerate(((-0.022, 0.010, (0.95, 0.35, 0.32)), (0.0, -0.018, (0.28, 0.62, 0.90)), (0.024, 0.012, (0.96, 0.78, 0.25)))):
        wax = Q.col(f"candle_{i}", c_col, rough=0.45)
        ck.tube([(cx * sc, cy * sc, 0.071 * sc), (cx * sc, cy * sc, 0.112 * sc)], 0.0038 * sc, wax, n=10)
        ck.ball((cx * sc, cy * sc, 0.120 * sc), 0.0045 * sc, Q.col("candle_flame", (1.0, 0.72, 0.22), glow=16.0), 10, (0.7, 0.7, 1.8))
    ck.ob(f"{name}_cake", root)

    # Nắp hộp gắn bản lề ở cạnh bên (+x) để khi mở rộng sang bên không bao giờ che bánh hay che mặt người!
    hinge = Q.empty(f"{name}_hinge", (w / 2, 0.0, h), root)
    lid = Q.Kit()
    lid.box((w + 0.008 * sc, d + 0.008 * sc, 0.006 * sc), (-w / 2, 0.0, 0.003 * sc), card, 0.002 * sc)
    for sx in (-1, 1):
        lid.box((0.006 * sc, d + 0.008 * sc, 0.028 * sc), (-w / 2 + sx * (w / 2 + 0.001 * sc), 0.0, -0.011 * sc), card, 0.0015 * sc)
        lid.box((w + 0.008 * sc, 0.006 * sc, 0.028 * sc), (-w / 2, sx * (d / 2 + 0.001 * sc), -0.011 * sc), card, 0.0015 * sc)
    # Ruy băng chữ thập + nơ
    lid.box((0.022 * sc, d + 0.011 * sc, 0.008 * sc), (-w / 2, 0.0, 0.004 * sc), rib, 0.001 * sc)
    lid.box((w + 0.011 * sc, 0.022 * sc, 0.008 * sc), (-w / 2, 0.0, 0.004 * sc), rib, 0.001 * sc)
    for s in (-1, 1):
        lid.tube([(-w / 2, 0.0, 0.010 * sc), (-w / 2 + s * 0.036 * sc, -0.012 * sc, 0.026 * sc), (-w / 2 + s * 0.056 * sc, 0.0, 0.012 * sc), (-w / 2, 0.0, 0.008 * sc)], 0.007 * sc, rib, n=8)
    lid.ball((-w / 2, 0.0, 0.011 * sc), 0.012 * sc, rib, 10, (1.1, 1.0, 0.7))

    spot_mat = Q.col(f"{name}_spot", (0.50, 0.48, 0.45), rough=0.18, coat=0.9)
    spot_kit = Q.Kit()
    rn = np.random.default_rng(19)
    for _i in range(14):
        sx = -w / 2 + rn.uniform(-0.10, 0.10) * sc
        sy = rn.uniform(-0.10, 0.10) * sc
        sr = rn.uniform(0.006, 0.020) * sc
        spot_kit.lathe([(0, 0.0068 * sc), (sr, 0.0068 * sc), (sr, 0.0072 * sc), (0, 0.0072 * sc)], spot_mat, (sx, sy, 0), n=12)
    spot_ob = spot_kit.ob(f"{name}_spots", hinge)
    lid.ob(f"{name}_lid", hinge)

    if callable(spots) and S:
        S.move(spot_ob, lambda g: Matrix.Scale(max(0.01, spots(g)), 4), scale=True)
    elif spots <= 0:
        spot_ob.hide_render = True

    if open_fn and S:
        # Xoay +Y lật nắp mở hẳn sang phải (+x) rời khỏi mặt và bánh kem!
        S.move(hinge, lambda g: Matrix.Translation((w / 2, 0.0, h)) @ Matrix.Rotation(math.radians(open_fn(g)), 4, "Y"))
    return NS(root=root, hinge=hinge, spots=spot_ob)


def slanted_rain(S, name="srain", *, box=(8, 8, 6), n=950, speed=9.8, vx_fn=None, vy_fn=None, center_fn=None, r=0.0028, seed=7, length=0.22, near=-99.0):
    """Mưa động mà góc nghiêng thực sự đổi theo vận tốc tương đối (vx_fn(g), vy_fn(g), -speed). near: bỏ giọt có y (so với tâm) nhỏ hơn, để không vệt nào sát ống kính."""
    vx_f = vx_fn if callable(vx_fn) else (lambda _g, v=float(vx_fn or 0.0): v)
    vy_f = vy_fn if callable(vy_fn) else (lambda _g, v=float(vy_fn or 0.0): v)
    c_base = Vector((0, 0, 2.8)) if center_fn is None else Vector(center_fn) if not callable(center_fn) else None
    c_f = center_fn if callable(center_fn) else (lambda _g, c=c_base: c)

    rnd = R.rng(seed)
    m = Q.col(f"srain_m_{name}", (0.78, 0.85, 0.94), rough=0.05, glow=0.35, alpha=0.48)
    k = Q.Kit()
    for _ in range(n):
        p = Vector((rnd.uniform(-0.5, 0.5) * box[0], rnd.uniform(-0.5, 0.5) * box[1], rnd.uniform(-0.5, 0.5) * box[2]))
        rr = min(r, 0.0022) * rnd.uniform(0.60, 1.15)
        ln = length * rnd.uniform(0.65, 1.30)
        if p.y < near:
            continue
        k.add([
            p + Vector((0, 0, -ln * 0.6)),
            p + Vector((rr, 0, 0)),
            p + Vector((0, rr, 0)),
            p + Vector((-rr, -rr * 0.7, 0)),
            p + Vector((0, 0, ln * 0.4)),
        ], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)], m)
    ob = k.ob(name)
    ob.visible_shadow = False

    def xform(g):
        vx, vy = vx_f(g), vy_f(g)
        c = Vector(c_f(g))
        vel = Vector((vx, vy, -speed))
        vdir = vel.normalized()
        rot_q = Vector((0, 0, -1)).rotation_difference(vdir).to_matrix().to_4x4()
        # Lặp tuần hoàn dọc đúng phương vdir (tránh nhảy khung)
        step = (g / FPS * vel.length) % (box[2] * 0.45)
        return Matrix.Translation(c + vdir * step - vdir * (box[2] * 0.22)) @ rot_q

    S.move(ob, xform)
    return ob


def hollow(name, keep):
    """Áo quần thật đang treo: giữ lại đúng các mảnh vải (`keep` = đầu tên), giấu người bên trong."""
    for ob in bpy.data.objects:
        if ob.name.startswith(f"{name}:") and ob.type != "ARMATURE" and not ob.name.split(":", 1)[1].startswith(tuple(keep)):
            ob.hide_render = True


def hanger(k, at, m, w=0.20):
    """Móc áo thép: móc cong trên thanh, hai vai xuôi."""
    x, y, z = at
    k.tube([(x, y, z), (x, y, z + 0.055), (x + 0.018, y, z + 0.078), (x + 0.036, y, z + 0.060), (x + 0.032, y, z + 0.046)], 0.0028, m, n=8, res=5)
    k.tube([(x, y, z), (x - w * 0.5, y, z - 0.035), (x - w, y, z - 0.085), (x - w * 0.5, y, z - 0.088), (x + w * 0.5, y, z - 0.088), (x + w, y, z - 0.085), (x + w * 0.5, y, z - 0.035), (x, y, z)], 0.0034, m, n=8, res=4)


def follow(S, m, name="june", n=16):
    """Mốc cho máy quay: đường đi, mắt, ngực của người, trung bình qua trọn hai bước nên máy trôi êm, không nảy theo đầu."""
    S.track(name, calm(lambda g: m["root"](g).translation, n))
    for part in ("eyes", "chest"):
        S.track(f"{name}_{part}", calm(lambda g, part=part: S.joint(name, part, g), n))


def macro_drop(name="macro_drop", r=0.045, glass_tint=(0.86, 0.94, 1.0)):
    """Giọt mưa to cận cảnh: hơi dẹt đáy như cái bánh bao, vật liệu nước trong suốt phản chiếu phố."""
    mat = Q.mat(f"drop_mat_{name}", lambda n: R.solid(n, glass_tint, rough=0.015, coat=1.0))
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Transmission Weight"].default_value = 0.98
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.85

    k = Q.Kit()
    rings = []
    for i in range(28):
        th = -math.pi * 0.499 + math.pi * 0.998 * (i / 27.0)
        z = math.sin(th)
        # Đáy dẹt (bun shape) do lực cản không khí từ dưới đẩy lên
        rad = 1.08 * math.cos(th) ** (0.66 if z < 0 else 1.0)                     # hai nửa gặp nhau trơn ở chỗ phình nhất, không có vành
        z_flat = (z * 0.46) if z < 0 else (z * 0.86)
        rings.append([(r * rad * math.cos(a), r * rad * math.sin(a), r * z_flat) for a in np.linspace(0, math.tau, 32, endpoint=False)])
    k.grid(rings, mat, wrap=True)
    ob = k.ob(name)
    ob.visible_shadow = False
    return ob


def puddle(name="puddle", at=(-0.75, 1.05, 0.004), rx=0.68, ry=0.52):
    """Vũng nước mỏng bóng loáng phản chiếu đèn phố."""
    m = Q.mat(f"puddle_{name}", lambda n: R.solid(n, (0.04, 0.05, 0.06), rough=0.015, coat=1.0))
    k = Q.Kit()
    pts = [(0, 0, 0)]
    for i in range(28):
        a = i * math.tau / 28
        wob = 1.0 + 0.14 * math.sin(3 * a + 0.4) + 0.08 * math.cos(5 * a)
        pts.append((rx * wob * math.cos(a), ry * wob * math.sin(a), 0))
    k.add(pts, [(0, i + 1, (i + 1) % 28 + 1) for i in range(28)], m, True)
    ob = k.ob(name, None, at)
    ob.visible_shadow = False
    return ob


def splash_crown(S, at=(-0.75, 1.05, 0.005), hit_f=15, name="splash_crown", scale=1.0):
    """Nước bắn lên đúng lúc bàn chân đáp: các tia mảnh toả thấp ra quanh, đầu tia đứt thành giọt."""
    m = Q.mat(f"crown_{name}", lambda n: R.solid(n, (0.84, 0.91, 0.97), rough=0.03, coat=1.0))
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = 0.75, 1.333
    k, rn = Q.Kit(), np.random.default_rng(int(abs(at[0]) * 100) + 7)
    for i in range(46):
        a, lift, far = i * 2.39996, rn.uniform(0.25, 1.15), rn.uniform(0.09, 0.24)
        way = Vector((math.cos(a) * math.cos(lift), math.sin(a) * math.cos(lift), math.sin(lift)))
        p0, p1 = way * far * 0.55, way * far
        k.tube([p0, p0.lerp(p1, 0.5) + Vector((0, 0, 0.006)), p1], 1.0, m, n=6, radii=[0.0010, 0.0026, 0.0014])
        for q in range(2):
            k.ball(tuple(way * far * (1.16 + 0.2 * q) + Vector((0, 0, -0.012 * q))), rn.uniform(0.0022, 0.0050), m, 7)
    ob = k.ob(name, None, at)
    ob.visible_shadow = False

    def sc(g):
        dt = g - hit_f
        if dt < -0.5 or dt > 18:
            return Matrix.Translation(at) @ Matrix.Scale(0.001, 4)
        u = clamp(dt / 14.0)
        xy = scale * (0.25 + 1.45 * (u ** 0.72))
        zz = scale * (1.35 * math.sin(u * math.pi) if u < 1.0 else 0.001)
        return Matrix.Translation(at) @ Matrix.Diagonal((xy, xy, max(0.01, zz), 1.0))

    S.move(ob, sc, scale=True)
    return ob


def yellow_door(S, at=(-2.52, -3.20, 0.0), open_fn=None, name="yellow_door", warm_light=True):
    """Cánh cửa gỗ màu vàng ấm ở vách cửa hàng bên trái (mở vào trong), ô kính ấm hắt sáng ra vỉa hè."""
    frame = Q.col("yd_frame", (0.14, 0.13, 0.12), rough=0.45)
    yel = Q.col("yd_paint", (0.86, 0.62, 0.11), rough=0.30, coat=0.45)
    brass = Q.col("yd_brass", (0.76, 0.56, 0.22), rough=0.22, metal=1.0)
    glow = Q.col("yd_glow", (1.0, 0.78, 0.44), glow=3.6)

    root = Q.empty(name, at)
    fk = Q.Kit()
    fk.box((0.16, 1.24, 2.48), (-0.02, 0, 1.24), frame, 0.012)
    fk.box((0.28, 1.38, 0.18), (0.04, 0, 2.52), frame, 0.015)
    fk.box((0.24, 1.28, 0.06), (0.08, 0, 0.03), frame, 0.008)
    # Tấm sáng vàng ấm phía sau cửa (để khi mở thấy hành lang sáng)
    fk.box((0.06, 1.02, 2.26), (-0.10, 0, 1.15), glow)
    fk.ob(f"{name}_frame", root)

    hinge = Q.empty(f"{name}_hinge", (0.05, -0.50, 0.0), root)
    dk = Q.Kit()
    dk.box((0.055, 1.00, 2.26), (0.0, 0.50, 1.14), yel, 0.01)
    dk.box((0.065, 0.72, 0.68), (0.01, 0.50, 1.56), glow, 0.008)
    dk.box((0.072, 0.76, 0.035), (0.012, 0.50, 1.56), yel, 0.004)
    dk.box((0.072, 0.035, 0.72), (0.012, 0.50, 1.56), yel, 0.004)
    dk.box((0.068, 0.70, 0.62), (0.01, 0.50, 0.52), yel, 0.012)
    dk.ball((0.065, 0.88, 1.00), 0.032, brass, 12)
    dk.ob(f"{name}_panel", hinge)

    if open_fn and S:
        S.move(hinge, lambda g: Matrix.Translation((0.05, -0.50, 0.0)) @ Matrix.Rotation(math.radians(open_fn(g)), 4, "Z"))
    if warm_light:
        li = R.area((at[0] + 0.35, at[1], 1.75), (at[0] + 2.4, at[1], 0.9), 110, (1.0, 0.78, 0.46), 0.9)
        li.visible_camera = False
    return NS(root=root, hinge=hinge)


def food_cart(S, at=(1.65, 8.8, 0.0), name="food_cart"):
    """Xe bán đồ ăn nóng có hơi bốc lên và đèn vàng ấm làm hậu cảnh sống động."""
    root = Q.empty(name, at)
    k = Q.Kit()
    body = Q.col("cart_body", (0.20, 0.24, 0.28), rough=0.35, metal=0.4)
    steel = Q.col("cart_steel", (0.62, 0.64, 0.66), rough=0.25, metal=0.95)
    awn = Q.col("cart_awn", (0.66, 0.22, 0.14), rough=0.65)
    lamp = Q.col("cart_lamp", (1.0, 0.80, 0.48), glow=11.0)
    k.box((1.05, 1.75, 0.92), (0, 0, 0.64), body, 0.025)
    k.box((1.12, 1.82, 0.05), (0, 0, 1.12), steel, 0.01)
    for sx in (-0.48, 0.48):
        for sy in (-0.82, 0.82):
            k.tube([(sx, sy, 1.12), (sx, sy, 2.22)], 0.020, steel, n=8)
    k.box((1.35, 2.05, 0.08), (0, 0, 2.26), awn, 0.02)
    k.box((0.12, 1.45, 0.05), (0, 0, 2.18), lamp, 0.01)
    for sx in (-0.42, 0.42):
        for sy in (-0.58, 0.58):
            k.lathe([(0, -0.05), (0.16, -0.05), (0.16, 0.05), (0, 0.05)], Q.col("cart_tire", (0.04, 0.04, 0.045), rough=0.8), (sx, sy, 0.16), "X", 18)
    k.ob(f"{name}_body", root)
    Q.steam(S, (at[0] - 0.1, at[1] - 0.2, 1.18), h=0.95, r=0.22, strength=0.65, name=f"{name}_steam")
    li = R.area((at[0] - 0.4, at[1] - 0.2, 2.05), (at[0] - 1.2, at[1] - 0.2, 0.8), 85, (1.0, 0.78, 0.48), 0.7)
    li.visible_camera = False
    return root


def bus_stop(at=(1.65, 1.8, 0.0), name="bus_stop"):
    """Nhà chờ xe buýt kính hiện đại bên mép vỉa hè."""
    root = Q.empty(name, at)
    st = Q.col("bus_steel", (0.12, 0.13, 0.14), rough=0.35, metal=0.8)
    gl = Q.clear_glass("bus_glass", (0.86, 0.92, 0.94))
    wood = Q.grain("bus_wood", (0.34, 0.22, 0.12), (0.48, 0.32, 0.18), scale=12, rough=0.6)
    k = Q.Kit()
    k.box((0.06, 2.55, 2.38), (0.62, 0, 1.22), gl, 0.004)
    for y in (-1.28, 0.0, 1.28):
        k.box((0.08, 0.08, 2.42), (0.62, y, 1.21), st, 0.01)
    k.box((1.36, 2.86, 0.08), (0.04, 0, 2.42), st, 0.015)
    k.box((0.42, 1.85, 0.05), (0.36, 0, 0.48), wood, 0.01)
    for y in (-0.75, 0.75):
        k.box((0.36, 0.06, 0.46), (0.38, y, 0.23), st, 0.008)
    k.box((0.04, 1.95, 0.04), (-0.42, 0, 2.34), Q.col("bus_led", (0.95, 0.92, 0.84), glow=6.0))
    k.ob(f"{name}_body", root)
    return root


def box_from_hands(S, who, g, *, size=JUNE_SIZE):
    """Đặt tâm mặt đáy hộp bánh đúng giữa hai bàn tay thật (theo S.bone, đúng với mọi size= và mọi blend)."""
    mr = S.bone(who, "handR", g)
    ml = S.bone(who, "handL", g)
    pr = mr @ Vector(moves.J["haR"])
    pl = ml @ Vector(moves.J["haL"])
    mid = (pr + pl) * 0.5
    right_to_left = (pl - pr)
    right_to_left.z = 0.0
    if right_to_left.length < 1e-4:
        right_to_left = Vector((1, 0, 0))
    right_to_left.normalize()
    fwd = Vector((0, 0, 1)).cross(right_to_left).normalized()
    # Nếu tay giơ cao che đầu ("cover"), đặt hộp sát ngay lòng bàn tay (không hở!)
    chest_z = (S.bone(who, "chest", g) @ Vector(moves.J["ch"])).z if "ch" in moves.J else 1.2 * size
    overhead = mid.z > chest_z + 0.25 * size
    z_off = -0.025 * size if overhead else -0.012 * size
    fwd_off = -0.020 * size if overhead else -0.085 * size
    pos = mid + fwd * fwd_off + Vector((0, 0, z_off))
    yaw = math.atan2(fwd.x, fwd.y)
    return Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, "Z")


def umbrella_from_hand(S, who, g, *, side="R", tilt=10.0):
    """Cầm ô bám chặt bàn tay thật (S.bone), đúng với mọi size=."""
    mb = S.bone(who, f"hand{side}", g)
    p = mb @ (Vector(moves.J[f"ha{side}"]) + Vector((0.0, -0.055, 0.015)))
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(tilt), 4, "X")


def street_setup(S, *, weather="rain", time="evening", extras=True, keep_default_rain=True):
    """Dựng phố mưa hiện đại với người cầm ô đi ở hậu cảnh, xe đồ ăn bốc hơi và cửa vàng."""
    p = places.city_street(S, weather=weather, time=time, on="sidewalk", style="shops", people=0, cars=True)
    if not keep_default_rain:
        for ob in list(bpy.data.objects):
            if ob.name.startswith(("rain0", "rain1")):
                ob.hide_render = True
    if extras:
        food_cart(S, (1.45, 9.6, 0.0))
        if weather == "rain":
            # Người cầm ô ở lề phải/sau lưng (không bao giờ chắn cận cảnh hay sau đầu June)
            spots = [
                (1.48, 8.4, -1, 0.72, (0.36, 0.04, 0.03), 12),
                (-1.25, 13.8, 1, 0.65, (0.04, 0.14, 0.22), 14),
                (13.1, 8.2, -1, 0.85, (0.58, 0.42, 0.08), 16),
                (13.2, 16.5, 1, 0.78, (0.06, 0.20, 0.16), 18),
            ]
            for i, (x, y0, way, v, col_u, seed) in enumerate(spots):
                who = f"bg_u{i}"
                f_mid = S.film[0]
                frm = (x, y0)
                to = (x, y0 + way * v * 9.0)
                m = moves.walk(v, frm=frm, to=to, start=f_mid - 120)
                m = moves.carry(m, "umbrella", side="R")
                S.person(who, look={"build": "man" if i % 2 == 0 else "woman", "skin": "#a57756", "top": f"coat:{('#2d3744','#4a3b34','#36423d','#3e3038')[i]}", "bottom": "trousers:#23252a", "shoes": "boots:#1e1915"},
                         seed=seed, size=0.96, extra=True, **m)
                if not S.ghost:
                    um = Q.umbrella(col_u, name=f"bg_um{i}")
                    S.move(um.root, lambda g, w=who: umbrella_from_hand(S, w, g, side="R", tilt=8.0))
    places.haze(S, 14, 210)
    return p


def flower_shop_buckets(at=(-2.05, 5.2, 0.0)):
    """Xô hoa hồng trước tiệm hoa làm điểm nhấn cho C11."""
    k = Q.Kit()
    zinc = Q.col("fl_zinc", (0.42, 0.44, 0.46), rough=0.35, metal=0.85)
    stem = Q.col("fl_stem", (0.05, 0.18, 0.05), rough=0.7)
    colors = ((0.76, 0.10, 0.12), (0.86, 0.56, 0.10), (0.76, 0.24, 0.46), (0.84, 0.80, 0.72))
    for i in range(4):
        bx = at[0] + (i % 2) * 0.34
        by = at[1] + (i // 2) * 0.38
        k.lathe([(0, 0), (0.11, 0), (0.145, 0.34), (0.135, 0.34)], zinc, (bx, by, 0), n=18)
        bm = Q.col(f"fl_b{i}", colors[i], rough=0.55)
        for j in range(9):
            a = j * math.tau / 9
            r = 0.06 + 0.04 * (j % 2)
            p = Vector((bx + r * math.cos(a), by + r * math.sin(a), 0.58 + 0.06 * (j % 3)))
            k.tube([(bx + r * 0.4 * math.cos(a), by + r * 0.4 * math.sin(a), 0.26), p], 0.006, stem, n=4)
            k.ball(p, 0.044, bm, 8)
    return k.ob("flower_buckets")


def cyclist_pass(S, name="cyc", x=3.8, y0=12.0, vy=-4.8, frozen_at=None, color=(0.16, 0.32, 0.48), seed=21):
    """Người đi xe đạp lướt qua lòng đường (hoặc đứng yên nghiêng người trong cảnh đóng băng)."""
    dist = (lambda g: 0.0) if frozen_at is not None else (lambda g: max(0.0, (g - S.film[0]) / FPS * abs(vy)))
    steer = (lambda _g: 0.18) if frozen_at is not None else (lambda _g: 0.0)
    m = moves.cycle(abs(vy), dist=dist, steer=steer, at=(0, 0, 0), seed=seed)
    yaw = 0.0 if vy < 0 else math.pi
    lean = 0.22 if frozen_at is not None else 0.04
    base = lambda g: Matrix.Translation((x, y0 + (0.0 if frozen_at is not None else (g - S.film[0]) / FPS * vy), -0.13)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(lean, 4, "Y")
    S.person(name, look={"build": "man", "skin": "#a57756", "hair": "#1c1512", "top": "jacket:#2d505e", "bottom": "slim:#23252a", "shoes": "sneakers", "hat": "bike:#d8dad6", "backpack": True},
             seed=seed, size=0.98, extra=True, **m.ride(base))
    if not S.ghost:
        b = Q.bicycle(color, "tour")
        S.move(b.root, lambda g: base(g) @ m.bike(g), scale=True)
        b.ride(S, m.dist, m.steer)
