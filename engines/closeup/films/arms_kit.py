"""Đồ nghề riêng cho phim "Why Do We Swing Our Arms When We Walk?" (arms).

Chứa tạo hình nhân vật, các kiểu vung tay tuỳ chỉnh (bó sát, cùng bên, giơ cao kiểu em bé,
đặt tay lên đầu khi chạy, đút túi áo), cột năng lượng phát sáng, vòng xoắn hông/vai, mũi tên mô-men xoắn dưới giày."""
import math

import figure as F
import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector

FPS = 30.0

THEO = {"build": "man", "skin": "#d6a27e", "hair": "#2b1d14", "hairdo": "short", "beard": "stubble",
        "top": "parka:#2e5a44", "bottom": "jeans:#2b3d59", "shoes": "sneakers:#ded9cf:#2e5a44"}
THEO_LAB = {"build": "man", "skin": "#d6a27e", "hair": "#2b1d14", "hairdo": "short", "beard": "stubble",
            "top": "tee:#4d6f80", "bottom": "joggers:#2a2f38", "shoes": "runners:#e5e2dc:#e86a33"}
THEO_PARK = {"build": "man", "skin": "#d6a27e", "hair": "#2b1d14", "hairdo": "short", "beard": "stubble",
             "top": "hoodie:#2e5a44", "bottom": "joggers:#2c323b", "shoes": "runners:#e5e2dc:#e86a33"}
PARTNER = {"build": "woman", "skin": "#c9906b", "hair": "#1f1510", "hairdo": "ponytail",
           "top": "sweater:#c77b4b", "bottom": "jeans:#384c6b", "shoes": "socks:#e8e2d8"}
MILA_1 = {"build": "kid", "skin": "#deb190", "hair": "#3b2618", "hairdo": "curly",
          "top": "longsleeve:#e89b72", "bottom": "leggings:#3b4d68", "shoes": "socks:#e8e3d9", "head": (1.30, 1.56, 1.32)}
MILA_BOOT = {"build": "kid", "skin": "#deb190", "hair": "#3b2618", "hairdo": "curly",
             "top": "longsleeve:#e89b72", "bottom": "leggings:#3b4d68", "shoes": "boots:#d9a520", "head": (1.26, 1.42, 1.28)}
MILA_2 = {"build": "kid", "skin": "#deb190", "hair": "#3b2618", "hairdo": "curly",
          "top": "hoodie:#e28a58", "bottom": "joggers:#3b4d68", "shoes": "runners:#f0ede6:#e28a58"}
RESEARCHER = {"build": "woman", "skin": "#c99472", "hair": "#201610", "hairdo": "bun",
              "top": "shirt:#6c889e", "bottom": "trousers:#2a2d33", "shoes": "sneakers:#d8d5ce:#445566",
              "glasses": True, "suit": "lab"}
VOLUNTEER = {"build": "woman", "skin": "#8a5a3c", "hair": "#140e0b", "hairdo": "bob",
             "top": "hoodie:#7a5a68", "bottom": "joggers:#2c2f36", "shoes": "runners:#eceae4:#4f8498"}
RUNNER_W = {"build": "woman", "skin": "#b98260", "hair": "#1d140f", "hairdo": "ponytail",
            "top": "longsleeve:#2e7d7b", "bottom": "leggings:#232730", "shoes": "runners:#f0ede6:#2e9a8f",
            "headphones": True}

CROWD_LOOKS = [
    {"build": "man", "skin": "#b98260", "hair": "#1b120d", "hairdo": "short", "top": "coat:#364152", "bottom": "trousers:#22262e", "shoes": "boots:#2b231e"},
    {"build": "woman", "skin": "#d4a281", "hair": "#3d2718", "hairdo": "bob", "top": "puffer:#8c3f36", "bottom": "jeans:#2b3b54", "shoes": "sneakers:#e0dbd1:#333333"},
    {"build": "man", "skin": "#8a5a3c", "hair": "#100c09", "hairdo": "buzz", "top": "jacket:#6c5844", "bottom": "slim:#2b2e33", "shoes": "runners:#d6d3cb:#444444"},
    {"build": "woman", "skin": "#c9906b", "hair": "#1a110c", "hairdo": "long", "top": "coat:#4a584e", "bottom": "trousers:#2b2926", "shoes": "boots:#352921"},
    {"build": "man", "skin": "#d8a888", "hair": "#473322", "hairdo": "short", "top": "hoodie:#4a4e58", "bottom": "jeans:#31425e", "shoes": "sneakers:#e3e0d8:#555555"},
    {"build": "woman", "skin": "#6b4028", "hair": "#120c09", "hairdo": "bun", "top": "puffer:#c29442", "bottom": "leggings:#242830", "shoes": "runners:#eae6de:#2e4a3b"},
]


def ramp(x):
    x = max(0.0, min(1.0, float(x)))
    return x * x * (3.0 - 2.0 * x)


def glow_mat(name, color, power=3.0, alpha=0.88):
    def make(n):
        m, nt, p = R._nodes(n)
        p.inputs["Base Color"].default_value = (*color, 1.0)
        p.inputs["Roughness"].default_value = 0.22
        p.inputs["Alpha"].default_value = alpha
        p.inputs["Emission Color"].default_value = (*color, 1.0)
        p.inputs["Emission Strength"].default_value = power
        m.cycles.emission_sampling = "NONE"
        return m
    return Q.mat(name, make)


# ---------------------------------------------------------------- tuỳ chỉnh chuyển động tay
def custom_arms(m, fn):
    """Thay toàn bộ kênh tay của `m` bằng fn(f, m, c, ph) → dict kênh tay (ha/had/hap/pol/elb/on/curl)."""
    arm_only = m.but("arms")

    def state(f):
        s = arm_only.pose(f)
        c = moves.trunk(s)[2]
        ph = m.gait.turn(f / FPS) if hasattr(m, "gait") else 0.0
        return fn(f, s, c, ph)
    return arm_only.but(**moves.drives(state, moves.ARMS))


def stiff_arms(m, curl=0.85, abd=6.0):
    """Hai tay kẹp cứng sát sườn, nắm đấm."""
    def fn(_f, _s, c, ph):
        out = {}
        for q, sg in (("R", -1), ("L", 1)):
            out |= moves.arm_fk(c, q, flex=2.0 + 1.5 * math.cos(ph) * sg * 0.1, abd=abd, elbow=8.0, inward=5.0, pro=16.0, wrist=2.0)
            out[f"curl{q}"] = curl
        return out
    return custom_arms(m, fn)


def same_side_arms(m, amp=26.0, wobble=0.0):
    """Vung tay CÙNG BÊN với chân (sai cách): chân phải tới thì tay phải tới!"""
    def fn(f, _s, c, ph):
        out = {}
        for q, sg in (("R", 1), ("L", -1)):
            w = sg * math.cos(ph - 0.14)
            grab = wobble(f) if callable(wobble) else 0.0
            flex = 2.0 + amp * w
            abd = 11.0 + 4.0 * grab
            el = 18.0 + 12.0 * max(0.0, w) + 28.0 * grab
            out |= moves.arm_fk(c, q, flex=flex, abd=abd, elbow=el, inward=16.0, pro=28.0, wrist=6.0)
            out[f"curl{q}"] = 0.55
        return out
    # Tăng lắc hông/ngực theo kiểu khối cứng để thấy rõ sự gượng gạo
    lurch = {
        "+pelr": lambda f: (1.0, (0.0, 4.5 * math.cos(m.gait.turn(f / FPS)), 3.2 * math.sin(m.gait.turn(f / FPS)))),
        "+ch": lambda f: (1.0, (1.5, 9.5 * math.cos(m.gait.turn(f / FPS) - 0.1), 4.0 * math.sin(m.gait.turn(f / FPS)))),
        "+sp": lambda f: (1.0, (1.0, 5.5 * math.cos(m.gait.turn(f / FPS) - 0.08), 1.5 * math.sin(m.gait.turn(f / FPS)))),
    }
    return custom_arms(m, fn).plus(lurch)


def pocket_arms(m, pull_fn=None, amp=20.0):
    """Hai tay đút túi quần/áo khoác. pull_fn(f) ∈ [0,1]: 0 = trong túi, 1 = rút ra vung tự nhiên."""
    def fn(f, _s, c, ph):
        out = {}
        # R (x < 0, sg = -1) và L (x > 0, sg = +1): đút túi phía ngoài hông, không xuyên thân!
        for q, sg in (("R", -1), ("L", 1)):
            pk = moves.arm_fk(c, q, flex=4.0, abd=12.0, elbow=42.0, inward=18.0, pro=38.0, wrist=-6.0)
            w = sg * math.cos(ph - 0.22)
            fr = moves.arm_fk(c, q, flex=2.0 + amp * w, abd=9.5, elbow=16.0 + 9.0 * max(0.0, w), inward=18.0, pro=28.0, wrist=6.0)
            u = ramp(pull_fn(f)) if pull_fn else 0.0
            mid_u = math.sin(u * math.pi)
            for k in pk:
                if isinstance(pk[k], Vector):
                    v = pk[k].lerp(fr[k], u)
                    if k.startswith("ha") and not k.startswith("had") and not k.startswith("hap"):
                        v = v + c.to_3x3() @ Vector((sg * 0.06 * mid_u, -0.05 * mid_u, -0.03 * mid_u))
                    out[k] = v
                else:
                    out[k] = pk[k] * (1.0 - u) + fr[k] * u
            out[f"curl{q}"] = 0.72 * (1.0 - u) + 0.36 * u
        return out
    return custom_arms(m, fn)


def baby_arms(m, level_fn, swing_fn=None, clap_fn=None):
    """Tay em bé: level_fn(f) = 1.0 (giơ cao ngang tai "high guard"), 0.5 (ngang ngực), 0.0 (buông xuống).
    swing_fn(f) ∈ [0,1] = độ vung tay ngược chân khi đã biết vung."""
    def fn(f, _s, c, ph):
        lv = max(0.0, min(1.0, float(level_fn(f))))
        sw = max(0.0, min(1.0, float(swing_fn(f)))) if swing_fn else 0.0
        cl = max(0.0, min(1.0, float(clap_fn(f)))) if clap_fn else 0.0
        out = {}
        for q, sg in (("R", -1), ("L", 1)):
            # High guard thật: hai bàn tay giơ RỘNG hai bên tai (tuyệt đối không che mặt!), khuỷu mở ngang
            w = sg * math.cos(ph - 0.18)
            lo = moves.arm_fk(c, q, flex=4.0 + 34.0 * sw * w, abd=12.0 + 4.0 * (1.0 - sw),
                              elbow=18.0 + 16.0 * sw * max(0.0, w), inward=14.0, pro=22.0, wrist=4.0)
            hi_pos = c @ Vector((sg * 0.275, -0.145, 1.545 + 0.014 * math.sin(f * 0.23 + sg)))
            hi_had = (c.to_3x3() @ Vector((sg * 0.18, -0.18, 0.96))).normalized()
            hi_hap = (c.to_3x3() @ Vector((-sg * 0.25, -0.95, 0.12))).normalized()
            hi_pol = (c.to_3x3() @ Vector((sg * 0.88, -0.30, -0.36))).normalized()
            hi = {
                f"ha{q}": hi_pos, f"had{q}": hi_had, f"hap{q}": hi_hap,
                f"pol{q}": c.to_3x3().inverted() @ hi_pol, f"elb{q}": 15.0, f"on{q}": 0.0,
            }
            a = {}
            for k in lo:
                if isinstance(lo[k], Vector):
                    a[k] = lo[k].lerp(hi[k], lv)
                    if k.startswith(("had", "hap", "pol")) and a[k].length > 1e-4:
                        a[k] = a[k].normalized()
                else:
                    a[k] = lo[k] * (1.0 - lv) + hi[k] * lv
            if cl > 0.01:
                osc = abs(math.sin(f * 0.34))
                c_pos = c @ Vector((sg * (0.042 + 0.068 * osc), -0.285, 1.24))
                c_had = (c.to_3x3() @ Vector((-sg * 0.10, -0.78, 0.62))).normalized()
                c_hap = (c.to_3x3() @ Vector((-sg * 0.96, 0.15, 0.10))).normalized()
                a[f"ha{q}"] = a[f"ha{q}"].lerp(c_pos, cl)
                a[f"had{q}"] = a[f"had{q}"].lerp(c_had, cl).normalized()
                a[f"hap{q}"] = a[f"hap{q}"].lerp(c_hap, cl).normalized()
                a[f"pol{q}"] = moves.fold(c, q, a[f"ha{q}"], down=(0.15, -0.85, -0.45), out=0.45)
            out |= a
            out[f"curl{q}"] = 0.68 * lv + 0.32 * (1.0 - lv) * (1.0 - cl) + 0.10 * cl
        return out
    return custom_arms(m, fn)


def hands_on_head_run(m):
    """Chạy với hai tay đặt lên đỉnh đầu (cấm vươn xuyên ngực: khuỷu mở rộng và hướng trước)."""
    def fn(f, s, c, ph):
        out = {}
        bob = 0.010 * math.sin(2.0 * ph)
        for q, sg in (("R", -1), ("L", 1)):
            # R: x < 0, L: x > 0 (không đổi dấu qua 0, đặt hẳn hai bên đỉnh đầu)
            pt = c @ Vector((sg * 0.058, -0.095, 1.665 + bob))
            had = (c.to_3x3() @ Vector((-sg * 0.72, 0.18, -0.22))).normalized()
            hap = (c.to_3x3() @ Vector((0.0, -0.18, -0.98))).normalized()
            # Khuỷu mở sang bên và hơi ra trước
            pol = c.to_3x3() @ Vector((sg * 0.92, -0.32, 0.22))
            out |= {
                f"ha{q}": pt, f"had{q}": had, f"hap{q}": hap,
                f"pol{q}": c.to_3x3().inverted() @ pol.normalized(),
                f"elb{q}": 15.0, f"on{q}": 0.0, f"curl{q}": 0.58,
            }
        return out
    # Khi tay trên đầu khi chạy, ngực vặn mạnh qua lại như cánh cổng!
    twist = {
        "+pelr": lambda f: (1.0, (2.0, 5.0 * math.cos(m.gait.turn(f / FPS)), 3.0 * math.sin(m.gait.turn(f / FPS)))),
        "+ch": lambda f: (1.0, (2.0, 14.0 * math.cos(m.gait.turn(f / FPS) - 0.12), 4.5 * math.sin(m.gait.turn(f / FPS)))),
        "+sp": lambda f: (1.0, (1.5, 6.0 * math.cos(m.gait.turn(f / FPS) - 0.08), 1.5 * math.sin(m.gait.turn(f / FPS)))),
    }
    return custom_arms(m, fn).plus(twist)


def child_move(m, at=(0, 0, 0), yaw=0.0, size=0.52, wide=1.0):
    """Đưa chuyển động `m` (đi bộ gốc tại (0,0,0)) sang hệ thu nhỏ của em bé, giữ sải chân và đế giày khớp tuyệt đối."""
    base_m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((size * wide, size * wide, size, 1.0))   # wide: thân và tay chân bụ bẫm của em bé
    return m.ride(lambda _f: base_m)


# ---------------------------------------------------------------- đạo cụ trực quan (mặt nạ, cột, vòng, mũi tên)
def breath_mask(S, who="theo"):
    """Mặt nạ đo trao đổi khí VO2 gắn chuẩn theo xương head, kèm ống dẫn mềm nối sang xe máy phân tích khí."""
    k = Q.Kit()
    sil = Q.col("mask_sil", (0.14, 0.24, 0.28), rough=0.32, alpha=0.72, coat=0.6)
    ring = Q.col("mask_ring", (0.06, 0.07, 0.08), rough=0.38, metal=0.4)
    tube_m = Q.col("mask_hose", (0.18, 0.22, 0.25), rough=0.55)
    # Vỏ mặt nạ trước mũi/miệng (tính theo toạ độ dáng đứng figure.J: MOUTH ~ (0, -0.153, 1.458))
    k.lathe([(0.044, 0.0), (0.040, -0.022), (0.026, -0.052), (0.017, -0.060)], sil, (0.0, -0.135, 1.462), axis="Y", n=28)
    k.lathe([(0.020, -0.056), (0.020, -0.080), (0.016, -0.080), (0.016, -0.056)], ring, (0.0, -0.135, 1.462), axis="Y", n=24)
    # Van thở hai bên + dây đai ôm sau đầu
    for s in (-1, 1):
        k.lathe([(0.013, 0.0), (0.013, 0.010)], ring, (s * 0.032, -0.168, 1.458), axis="Y", n=16)
        k.tube([(s * 0.038, -0.140, 1.472), (s * 0.082, -0.105, 1.488), (s * 0.078, -0.030, 1.500), (s * 0.045, 0.012, 1.486)], 0.0045, ring, n=6, res=4)
        k.tube([(s * 0.036, -0.138, 1.445), (s * 0.075, -0.085, 1.430), (s * 0.050, -0.010, 1.422)], 0.0040, ring, n=6, res=4)
    mask_ob = k.ob("vo2_mask")
    S.move(mask_ob, lambda g: S.bone(who, "head", g))

    # Ống thở mềm nối từ van mặt nạ (đầu theo xương head) xuống máy phân tích cạnh trái máy chạy
    nozzle_local = Vector((0.0, -0.215, 1.458))
    end_pt = Vector((-0.82, -0.10, 1.18))
    hose = R.tube("vo2_hose", [tuple(end_pt + Vector((0, 0, 0.1 * i))) for i in range(10)], 0.016, tube_m, res=4, bevel=3)
    hose.data.use_fill_caps = True
    sp = hose.data.splines[0]
    for g, f in zip(S.film, S.frames):
        p0 = S.bone(who, "head", g) @ nozzle_local
        p1 = p0 + Vector((-0.05, -0.10, -0.12))
        p2 = Vector((-0.46, -0.26, 1.12))
        p3 = end_pt
        for i in range(10):
            u = i / 9.0
            v = 1.0 - u
            pt = v ** 3 * p0 + 3 * v ** 2 * u * p1 + 3 * v * u ** 2 * p2 + u ** 3 * p3
            sp.points[i].co = (pt.x, pt.y, pt.z, 1.0)
            sp.points[i].keyframe_insert("co", frame=f)
    return mask_ob, hose


def metabolic_cart(at=(-0.92, -0.12, 0.0), yaw=28.0):
    """Xe đo trao đổi khí hiện đại cạnh máy chạy bộ (màn đồ thị trơn, không chữ)."""
    root = Q.empty("meta_cart", at)
    root.rotation_quaternion = Euler((0, 0, math.radians(yaw))).to_quaternion()
    k = Q.Kit()
    body_m = Q.col("cart_body", (0.82, 0.84, 0.86), rough=0.32, coat=0.4)
    dark = Q.col("cart_dark", (0.04, 0.045, 0.055), rough=0.45, metal=0.4)
    scr = glow_mat("cart_scr", (0.16, 0.72, 0.82), power=2.2, alpha=1.0)
    k.box((0.52, 0.44, 0.94), (0, 0, 0.56), body_m, 0.025)
    k.box((0.46, 0.38, 0.14), (0, 0, 1.06), dark, 0.015)
    k.box((0.42, 0.04, 0.28), (0, -0.10, 1.24), dark, 0.012, (-0.18, 0, 0))
    k.box((0.38, 0.008, 0.24), (0, -0.118, 1.242), scr, 0.002, (-0.18, 0, 0))
    # Đường sóng nhịp thở trên màn hình
    wave = [(-0.16 + 0.32 * i / 20.0, -0.125, 1.235 + 0.04 * math.sin(i * 0.9)) for i in range(21)]
    k.tube(wave, 0.004, glow_mat("cart_wave", (0.95, 0.98, 1.0), power=4.0, alpha=1.0), n=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.ball((sx * 0.20, sy * 0.16, 0.045), 0.045, dark, 12)
    k.ob("meta_cart_body", root)
    return root


def energy_columns(S, base_at=(0.86, 0.18, 0.18), heights=(1.00, 1.12), starts=(0, 20), colors=None, yaw=-22.0, unit=0.92):
    """Các ống đong thuỷ tinh đứng cạnh máy chạy: mực chất lỏng = năng lượng đốt mỗi phút, đúng tỉ lệ. Ống nào cũng bắt đầu ở mức "tay vung tự do", vạch trắng giữ nguyên mức đó để thấy phần dôi lên."""
    colors = colors or [(0.20, 0.42, 0.50), (0.80, 0.36, 0.05), (0.62, 0.07, 0.03)]
    root = Q.empty("energy_cols", base_at)
    root.rotation_quaternion = Euler((0, 0, math.radians(yaw))).to_quaternion()
    steel, tick = Q.col("tube_steel", (0.42, 0.43, 0.45), rough=0.28, metal=1.0), Q.col("tube_tick", (0.80, 0.81, 0.82), rough=0.5)
    gap, r, n, top = 0.205, 0.062, len(heights), unit * 1.42
    ox = -0.5 * (n - 1) * gap
    K = Q.Kit().box((n * gap + 0.10, 0.24, 0.040), (0, 0, 0.020), Q.col("col_base", (0.08, 0.09, 0.11), rough=0.35, metal=0.6), 0.010)
    glass = Q.clear_glass("tube_glass", (0.90, 0.96, 0.98))
    for i in range(n):
        x = ox + i * gap
        K.lathe([(r + 0.012, 0.04), (r + 0.012, 0.075), (r + 0.002, 0.080)], steel, (x, 0, 0), n=40).lathe([(r + 0.004, top), (r + 0.004, top + 0.018), (r - 0.004, top + 0.018), (r - 0.004, top)], steel, (x, 0, 0), n=40)
        K.lathe([(r, 0.075), (r, top)], glass, (x, 0, 0), n=48)
        for q in range(1, 14):                                                     # vạch chia mỗi 10%, vạch dài mỗi 50%
            z, w = 0.08 + unit * 0.1 * q, 0.42 if q % 5 == 0 else 0.22
            K.tube([(x + (r + 0.0015) * math.sin(a), -(r + 0.0015) * math.cos(a), z) for a in np.linspace(-w, w, 7)], 0.0014, tick, n=5)
    K.tube([(ox - r - 0.03, -r - 0.012, 0.08 + unit), (ox + (n - 1) * gap + r + 0.03, -r - 0.012, 0.08 + unit)], 0.0045, Q.col("tube_ref", (0.95, 0.95, 0.93), rough=0.4, glow=1.2), n=8)
    K.ob("energy_tubes", root)
    bars = []
    for i, (h, st_f) in enumerate(zip(heights, starts, strict=False)):
        m = Q.col(f"tube_fluid_{i}", colors[i % len(colors)], rough=0.12, coat=0.6, glow=0.35)
        ob = Q.Kit().lathe([(0, 0), (r - 0.004, 0), (r - 0.004, 0.997), (r - 0.006, 1.0), (0, 1.0)], m, n=44).ob(f"energy_fluid_{i}", root, at=(ox + i * gap, 0, 0.08))
        S.move(ob, lambda g, h=h, st_f=st_f, x=ox + i * gap: Matrix.Translation((x, 0, 0.08)) @ Matrix.Diagonal((1.0, 1.0, unit * (1.0 + (h - 1.0) * ramp((g - st_f) / 18.0)), 1.0)), scale=True)
        bars.append(ob)
    return root, bars


def _flat_arc(name, color, radius, arc, wide, z=0.0, both=False):
    """Mũi tên cong phẳng, mờ như giấy dán: đuôi vuốt nhỏ, đầu tam giác gọn. Không phát sáng."""
    m = Q.col(f"{name}_ink", color, rough=0.75, glow=0.18)
    head = 3.4 * wide / radius
    a0, a1 = -arc / 2 + (head if both else 0.0), arc / 2 - head
    rows = []
    for u in np.linspace(0, 1, 48):
        a, w = a0 + (a1 - a0) * u, wide * 0.5 * (1.0 if both else 0.18 + 0.82 * min(1.0, u * 1.8))
        rows.append([((radius + e * w) * math.cos(a), (radius + e * w) * math.sin(a), z) for e in (-1, 1)])
    k = Q.Kit().grid(rows, m, smooth=False)
    for a, s in ((a1, 1), (a0, -1))[: 2 if both else 1]:
        k.add([((radius + e * wide * 1.35) * math.cos(a), (radius + e * wide * 1.35) * math.sin(a), z) for e in (-1, 1)] + [(radius * math.cos(a + s * head), radius * math.sin(a + s * head), z)], [(0, 1, 2) if s > 0 else (1, 0, 2)], m, False)
    ob = k.ob(name)
    ob.visible_shadow = False
    return ob


def twist_ring(S, name, color=(0.18, 0.82, 0.98), radius=0.25, thick=0.010, arc=math.tau * 0.72, at_fn=None, yaw_fn=None, power=1.5):
    """Mũi tên cong hai đầu quanh hông hoặc vai: chiều xoắn của thân. Mỏng, phẳng, chỉ ở phía trước và hai bên."""
    ob = _flat_arc(name, tuple(0.8 * c for c in color), radius, min(arc, math.tau * 0.42), 1.9 * thick, both=True)
    if at_fn is not None:
        S.move(ob, lambda g: Matrix.Translation(at_fn(g)) @ Matrix.Rotation((yaw_fn(g) if yaw_fn else 0.0) - math.pi / 2, 4, "Z"))
    return ob


def shoe_torque_arc(S, name, at_fn, angle_fn, scale_fn=None, color=(0.98, 0.20, 0.14), radius=0.145, thick=0.009):
    """Mũi tên phấn vẽ trên mặt đường quanh đế giày: lực xoắn giữa đế và mặt đất."""
    ob = _flat_arc(name, tuple(0.8 * c for c in color), radius, math.pi * 1.05, 1.7 * thick, z=0.002)

    def mx(g):
        sc = scale_fn(g) if scale_fn else 1.0
        return Matrix.Translation(at_fn(g)) @ Matrix.Rotation(angle_fn(g), 4, "Z") @ Matrix.Scale(max(0.05, sc), 4)
    S.move(ob, mx, scale=True)
    return ob


def calm(fn, n=16, keep=0.0):
    """Mốc cho máy quay ngắm: trung bình ±n khung (trọn một bước trái + phải) để máy trôi theo người mà không nhún theo
    từng bước. keep: giữ lại bao nhiêu phần chuyển động gốc (cận bàn chân cần theo một ít cho khỏi ra khỏi khung)."""
    memo = {}

    def at(g):
        if g not in memo:
            memo[g] = Vector(fn(g))
        return memo[g]

    def out(g):
        mean = sum((at(g + d) * (0.5 if abs(d) == n else 1.0) for d in range(-n, n + 1)), Vector((0.0, 0.0, 0.0))) / (2 * n)
        return mean.lerp(at(g), keep)
    return out


def bone_pt(S, who, bone, joint, g, off=(0.0, 0.0, 0.0)):
    """Toạ độ thế giới thật của một khớp/điểm tính từ figure.J (S.bone là ma trận biến đổi từ dáng đứng gốc)."""
    base = F.J[joint] if isinstance(joint, str) else Vector(joint)
    return S.bone(who, bone, g) @ (base + Vector(off))


def ground_point(S, who, foot="footR", g=0, z=0.008):
    """Toạ độ thế giới dưới lòng bàn chân (dùng gắn mũi tên xoắn chính xác theo xương)."""
    joint = "ballR" if foot.endswith("R") else "ballL"
    p = S.bone(who, foot, g) @ F.J[joint]
    return Vector((p.x, p.y, z))
