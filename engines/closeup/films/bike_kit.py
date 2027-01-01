"""Đạo cụ, nhân vật và công thức dùng chung cho phim bike (D-057)."""
import math
from types import SimpleNamespace

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector

FPS = 30.0
RUBY_SIZE = 0.68
GRANDPA_SIZE = 1.0
BIKE_R = 0.34
WHEELBASE = 1.06

# Bảng nhân vật cố định suốt phim
RUBY = {
    "build": "kid",
    "skin": "#d6a07e",
    "hair": "#3a2315",
    "hairdo": "ponytail",
    "top": "hoodie:#e04f3e:#f6c844",
    "bottom": "jeans:#2b4a6f",
    "shoes": "sneakers:#f0ede6:#e04f3e",
    "hat": "bike:#f2c230",
}
GRANDPA = {
    "build": "man",
    "age": "old",
    "skin": "#c99674",
    "hair": "#b8b4ad",
    "hairdo": "short",
    "beard": "stubble",
    "glasses": True,
    "top": "overshirt:#4c6055",
    "bottom": "trousers:#46423c",
    "shoes": "sneakers:#ddd9cf:#3a4a42",
}
KEEPER = {
    "build": "man",
    "skin": "#b47b59",
    "hair": "#2c221b",
    "hat": "cap:#2a4f38",
    "top": "polo:#2e5b41",
    "bottom": "trousers:#3a3c38",
    "shoes": "boots:#4e3522",
}
TEEN_LOOKS = [
    {"build": "teen", "skin": "#d9a98b", "hair": "#1f1510", "top": "tee:#3f6e8c", "bottom": "shorts:#26292e", "shoes": "runners:#e5e7ea:#3f6e8c", "hat": "bike:#d9e0e5"},
    {"build": "teen", "skin": "#926043", "hair": "#140e0b", "hairdo": "curly", "top": "hoodie:#c98a2e", "bottom": "jeans:#2c4059", "shoes": "sneakers:#eceae4", "hat": "bike:#2a3440"},
    {"build": "teen", "skin": "#bf8865", "hair": "#3e2718", "hairdo": "ponytail", "top": "longsleeve:#5f7a52", "bottom": "joggers:#2b2e33", "shoes": "runners:#f0eee9", "hat": "bike:#d85a4a"},
]
STUDENT_LOOKS = [
    {"build": "man", "skin": "#c89270", "hair": "#1d140e", "top": "hoodie:#2d4054", "bottom": "jeans:#2b3b52", "shoes": "sneakers"},
    {"build": "woman", "skin": "#d8a888", "hair": "#2e1b12", "hairdo": "bob", "top": "sweater:#8e4a3d", "bottom": "slim:#2a2c30", "shoes": "runners"},
    {"build": "man", "skin": "#8a5a3c", "hair": "#120c09", "top": "hoodie:#4e6350", "bottom": "joggers:#24262b", "shoes": "sneakers"},
    {"build": "woman", "skin": "#b67e5c", "hair": "#1a120d", "hairdo": "ponytail", "top": "jacket:#c89836", "bottom": "jeans:#2a3d56", "shoes": "boots"},
]
RESEARCHER = {
    "build": "man",
    "skin": "#c48d6a",
    "hair": "#2a1f18",
    "top": "shirt_rolled:#cfdbe8",
    "bottom": "trousers:#33373d",
    "shoes": "sneakers:#34363b",
}

RED_BIKE = (0.68, 0.06, 0.04)
BLUE_BIKE = (0.04, 0.22, 0.58)
OLD_BIKE = (0.28, 0.34, 0.26)


def sstep(x):
    u = max(0.0, min(1.0, float(x)))
    return u * u * (3.0 - 2.0 * u)


def pulse(u, c=0.5, w=0.25):
    if w <= 0:
        return 0.0
    d = abs(u - c) / w
    if d >= 1.0:
        return 0.0
    return (1.0 - d * d) ** 2


def lerp_val(a, b, u):
    return a + (b - a) * u


def steer_path(dist_fn, steer_fn, f0, f1, step=0.5, start=(0.0, 0.0), yaw0=0.0):
    """Tích phân đường đi thực của xe đạp (mặt về -y) từ tốc độ/quãng và góc lái."""
    n = max(4, int((f1 - f0) / step) + 2)
    fs = np.linspace(f0, f1, n)
    xs, ys, yaws = np.zeros(n), np.zeros(n), np.zeros(n)
    xs[0], ys[0], yaws[0] = start[0], start[1], math.radians(yaw0)
    d_prev = dist_fn(float(fs[0]))
    for i in range(1, n):
        d_cur = dist_fn(float(fs[i]))
        ds = d_cur - d_prev
        d_prev = d_cur
        ang = math.radians(steer_fn(float(fs[i - 1])))
        dpsi = ds * math.tan(ang) / WHEELBASE
        psi = yaws[i - 1] + 0.5 * dpsi
        xs[i] = xs[i - 1] + ds * math.sin(psi)
        ys[i] = ys[i - 1] - ds * math.cos(psi)
        yaws[i] = yaws[i - 1] + dpsi

    def sample(g):
        x = float(np.interp(g, fs, xs))
        y = float(np.interp(g, fs, ys))
        yaw = float(np.interp(g, fs, yaws))
        return x, y, yaw

    return sample, (fs, xs, ys, yaws)


def bike_matrix(x, y, yaw_rad, roll_deg=0.0, scale=1.0, z=0.0):
    return (
        Matrix.Translation((x, y, z))
        @ Matrix.Rotation(yaw_rad, 4, "Z")
        @ Matrix.Rotation(math.radians(roll_deg), 4, "Y")
        @ Matrix.Scale(scale, 4)
    )


def place_bike(S, color, dist_fn, steer_fn, root_fn, name="bike", scale=1.0, gear=2.6):
    b = Q.bicycle(color, name=name)
    S.move(b.root, lambda g: root_fn(g) @ Matrix.Scale(scale, 4), scale=True)
    b.ride(S, dist_fn, steer_fn, gear=gear)
    return b


def wheel_pair(k, r, w, mat_tire, mat_rim, mat_hub, mat_spoke, center=None, n_spokes=18):
    """Thêm một bánh xe đạp chi tiết vào Kit k tại center, quay quanh trục X."""
    center = Vector((0, 0, 0)) if center is None else center
    k.lathe(
        [(r - w + w * math.cos(a), w * math.sin(a)) for a in np.linspace(0, math.tau, 12)],
        mat_tire, center, "X", 48,
    )
    k.lathe(
        [(r - 2.1 * w + 0.011 * math.cos(a), 0.011 * math.sin(a)) for a in np.linspace(0, math.tau, 10)],
        mat_rim, center, "X", 44,
    )
    k.lathe([(0, -0.042), (0.014, -0.042), (0.018, -0.025), (0.018, 0.025), (0.014, 0.042), (0, 0.042)], mat_hub, center, "X", 16)
    for i in range(n_spokes):
        a = i * math.tau / n_spokes
        s = -1 if i % 2 else 1
        b = a + (0.35 if i % 4 < 2 else -0.35)
        k.tube(
            [
                center + Vector((s * 0.024, 0.015 * math.cos(b), 0.015 * math.sin(b))),
                center + Vector((0, (r - 2.2 * w) * math.cos(a), (r - 2.2 * w) * math.sin(a))),
            ],
            0.0014, mat_spoke, n=4,
        )


def test_bike(name="tbike", transparent=False, glow_front=False, glow_back=False):
    """Xe thử nghiệm không ghế kiểu Kooijman & Meijaard (2011): hai bánh dưới nhỏ + hai bánh quay ngược bên trên,
    khối nặng phía trước nằm thấp trước trục cổ lái."""
    root = Q.empty(name)
    r = 0.165
    rear = Vector((0, 0.42, r))
    front_ax = Vector((0, -0.44, r))
    head0 = Vector((0, -0.26, 0.44))
    head1 = Vector((0, -0.18, 0.62))

    def mk_mat(tag, rgb, rough=0.35, metal=0.6, glow=0.0):
        if glow > 0:
            return Q.col(tag, rgb, rough=0.25, glow=glow)
        if transparent:
            return Q.clear_glass(tag, rgb)
        return Q.col(tag, rgb, rough=rough, metal=metal)

    frame_back = mk_mat(f"{name}_back", (0.10, 0.36, 0.95), rough=0.32, metal=0.35, glow=1.65 if glow_back else 0.0)
    frame_front = mk_mat(f"{name}_front", (1.0, 0.38, 0.03), rough=0.28, metal=0.35, glow=1.95 if glow_front else 0.0)
    alu = Q.col(f"{name}_alu", (0.64, 0.66, 0.68), rough=0.25, metal=0.95)
    rub = Q.col(f"{name}_rub", (0.02, 0.02, 0.022), rough=0.72)
    brass = Q.col(f"{name}_mass", (0.23, 0.24, 0.26), rough=0.42, metal=0.85)
    dark = Q.col(f"{name}_dark", (0.03, 0.03, 0.035), rough=0.45, metal=0.5)

    def make_wheel(wname, tire_c=None):
        wk = Q.Kit()
        t_mat = Q.col(wname, tire_c, rough=0.5) if tire_c else rub
        wheel_pair(wk, r, 0.017, t_mat, alu, alu, dark, Vector((0, 0, 0)), n_spokes=14)
        wk.box((0.028, 0.022, 0.014), (0, r - 0.032, 0), Q.col(f"{wname}_mark", (0.95, 0.84, 0.14), rough=0.4), 0.002)
        return wk.mesh(Q.tagged(f"{wname}_m"))

    me_low = make_wheel(f"{name}_low")
    me_hi = make_wheel(f"{name}_hi", (0.08, 0.09, 0.11))

    # Khung sau (không yên, kiểu scooter thép)
    k = Q.Kit()
    k.tube([rear + Vector((0.055, 0, 0)), Vector((0.05, 0.12, 0.30)), Vector((0.045, -0.22, 0.34))], 0.013, frame_back, n=10)
    k.tube([rear + Vector((-0.055, 0, 0)), Vector((-0.05, 0.12, 0.30)), Vector((-0.045, -0.22, 0.34))], 0.013, frame_back, n=10)
    k.tube([rear + Vector((0.055, 0, 0)), rear + Vector((0.055, 0, 2 * r)), Vector((0.05, 0.24, 0.56))], 0.011, frame_back, n=10)
    k.tube([rear + Vector((-0.055, 0, 0)), rear + Vector((-0.055, 0, 2 * r)), Vector((-0.05, 0.24, 0.56))], 0.011, frame_back, n=10)
    k.tube([Vector((0, 0.16, 0.31)), Vector((0, 0.24, 0.56)), head1 + Vector((0, 0.01, -0.02))], 0.015, frame_back, n=10)
    k.tube([head0, head1], 0.019, frame_back, n=12)
    k.tube([rear + Vector((-0.055, 0, 0.0)), rear + Vector((0.055, 0, 0.0))], 0.009, alu, n=8)
    # Thanh cao chứa trọng tâm sau
    k.box((0.11, 0.26, 0.08), (0, 0.22, 0.59), frame_back, 0.015)
    for s in (-1, 1):                                                              # đai ốc trục, mối hàn, hộp đo và dây
        for c in (rear, rear + Vector((0, 0, 2 * r))):
            k.tube([c + Vector((s * 0.052, 0, 0)), c + Vector((s * 0.070, 0, 0))], 0.013, alu, n=6)
        k.ball((s * 0.05, 0.12, 0.30), 0.017, frame_back, 12)
    k.box((0.075, 0.12, 0.042), (0, 0.22, 0.650), dark, 0.006).box((0.05, 0.05, 0.004), (0, 0.24, 0.673), alu, 0.002)
    k.tube([(0.02, 0.16, 0.655), (0.05, 0.02, 0.655), (0.03, -0.12, 0.645), (0.012, -0.17, 0.600)], 0.0035, rub, n=6)
    k.ob(f"{name}_rear_frame", root)

    w_rl = Q.put(f"{name}_wheel_rl", me_low, root, rear)
    w_rh = Q.put(f"{name}_wheel_rh", me_hi, root, rear + Vector((0, 0, 2 * r)))

    axis = (head1 - head0).normalized()
    front = Q.empty(f"{name}_front", head0, root)
    tilt = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    base = Matrix.Translation(head0) @ tilt
    front.matrix_basis = base
    inv = base.inverted()

    kf = Q.Kit()
    for s in (-1, 1):
        kf.tube([inv @ (head0 + Vector((s * 0.048, 0, -0.02))), inv @ (front_ax + Vector((s * 0.048, 0, 0)))], 0.012, frame_front, n=10)
        kf.tube([inv @ (front_ax + Vector((s * 0.052, 0, 0))), inv @ (front_ax + Vector((s * 0.052, 0, 2 * r)))], 0.010, frame_front, n=8)
        kf.tube([inv @ (head1 + Vector((s * 0.045, 0, 0))), inv @ (front_ax + Vector((s * 0.052, 0, 2 * r)))], 0.010, frame_front, n=8)
    kf.tube([inv @ (head0 + Vector((-0.052, 0, -0.02))), inv @ (head0 + Vector((0.052, 0, -0.02)))], 0.014, frame_front, n=8)
    # Thanh vươn mang khối nặng thấp phía trước trục lái (đặc trưng CL6)
    mass_p = Vector((0, -0.62, 0.14))
    kf.tube([inv @ (front_ax + Vector((-0.048, 0, -0.01))), inv @ (mass_p + Vector((-0.05, 0, 0)))], 0.010, frame_front, n=8)
    kf.tube([inv @ (front_ax + Vector((0.048, 0, -0.01))), inv @ (mass_p + Vector((0.05, 0, 0)))], 0.010, frame_front, n=8)
    for q in range(5):                                                             # khối nặng: năm tấm chì xếp chồng, hai bu lông xuyên qua
        kf.box((0.128, 0.084, 0.0135), inv @ (mass_p + Vector((0, 0, -0.031 + 0.0155 * q))), brass, 0.003)
    for s in (-1, 1):
        kf.tube([inv @ (mass_p + Vector((s * 0.042, 0, -0.048))), inv @ (mass_p + Vector((s * 0.042, 0, 0.054)))], 0.0055, alu, n=8)
        kf.tube([inv @ (mass_p + Vector((s * 0.042, 0, 0.040))), inv @ (mass_p + Vector((s * 0.042, 0, 0.048)))], 0.011, dark, n=6)
        for c in (front_ax, front_ax + Vector((0, 0, 2 * r))):                     # đai ốc trục bánh
            kf.tube([inv @ (c + Vector((s * 0.050, 0, 0))), inv @ (c + Vector((s * 0.068, 0, 0)))], 0.013, alu, n=6)
    # Ống nối gọn phía trên thay tay lái thường
    kf.tube([inv @ head1, inv @ (head1 + axis * 0.07), inv @ (head1 + axis * 0.07 + Vector((0, -0.06, 0)))], 0.011, alu, n=8)
    kf.ob(f"{name}_front_frame", front)

    hold_fl = Q.empty(f"{name}_hold_fl", (0, 0, 0), front)
    hold_fl.matrix_basis = Matrix.Translation(inv @ front_ax) @ tilt.inverted()
    w_fl = Q.put(f"{name}_wheel_fl", me_low, hold_fl, (0, 0, 0))

    hold_fh = Q.empty(f"{name}_hold_fh", (0, 0, 0), front)
    hold_fh.matrix_basis = Matrix.Translation(inv @ (front_ax + Vector((0, 0, 2 * r)))) @ tilt.inverted()
    w_fh = Q.put(f"{name}_wheel_fh", me_hi, hold_fh, (0, 0, 0))

    def drive_bike(S, dist_fn, steer_fn=lambda _g: 0.0, spin_extra=lambda _g: 0.0):
        for w in (w_rl, w_fl):
            Q.roll(S, w, lambda g: dist_fn(g) / r + spin_extra(g), w.location.copy())
        for w in (w_rh, w_fh):
            Q.roll(S, w, lambda g: -(dist_fn(g) / r + spin_extra(g)), w.location.copy())
        S.move(front, lambda g: base @ Matrix.Rotation(math.radians(steer_fn(g)), 4, "Z"))

    return SimpleNamespace(
        root=root,
        front=front,
        head=head0.lerp(head1, 0.5),
        front_pair=front_ax + Vector((0, 0, r)),
        mass_pos=mass_p,
        r=r,
        drive=drive_bike,
    )


def wire_bike(name="wbike", color=(0.15, 0.85, 1.0), glow=1.5, r=0.34):
    """Mô hình máy tính: xe dựng bằng nét mảnh, đủ khung, hai vành, nan hoa, yên, ghi đông, giò đĩa."""
    root = Q.empty(name)
    m = Q.col(f"{name}_glow", color, rough=0.4, glow=glow)
    k = Q.Kit()
    rear, front = Vector((0, 0.435, r)), Vector((0, -0.625, r))
    bb, seat = Vector((0, 0, 0.285)), Vector((0, 0.205, 0.90))
    head0, head1 = Vector((0, -0.455, 0.70)), Vector((0, -0.405, 0.87))
    top = bb.lerp(seat, 0.84)
    for a, b in ((bb, seat), (bb, head0), (top, head1), (head0, head1)):           # mỗi ống là bốn đường sinh, như lưới CAD
        for q in range(4):
            c = 0.015 * Vector((math.cos(q * math.pi / 2), 0, math.sin(q * math.pi / 2)))
            k.tube([a + c, b + c], 0.0016, m, n=5)
    for s in (-1, 1):
        o = Vector((s * 0.05, 0, 0))
        for a, b in ((bb, rear), (top, rear), (head0, front)):
            k.tube([a + 0.4 * o, b + o], 0.0022, m, n=5)
        k.tube([head1 + Vector((0, -0.02, 0.10)), head1 + Vector((s * 0.13, -0.05, 0.13)), head1 + Vector((s * 0.27, 0.02, 0.12))], 0.0026, m, n=5)
        k.tube([bb + Vector((s * 0.07, 0, 0)), bb + Vector((s * 0.07, s * 0.12, -0.12)), bb + Vector((s * 0.15, s * 0.12, -0.12))], 0.0026, m, n=5)
    k.tube([bb + Vector((0.05, 0.095 * math.cos(a), 0.095 * math.sin(a))) for a in np.linspace(0, math.tau, 33)], 0.0018, m, n=5)
    k.tube([seat + Vector((0.075 * math.sin(a) * (0.55 + 0.45 * math.cos(a)), 0.13 * math.cos(a), 0.02)) for a in np.linspace(0, math.tau, 33)], 0.0024, m, n=5)
    k.ob(f"{name}_frame", root)

    def ring_ob(oname, center):
        wk = Q.Kit()
        for rr, x in ((r, 0.0), (r - 0.018, 0.017), (r - 0.018, -0.017), (r - 0.036, 0.0), (0.024, 0.035), (0.024, -0.035)):
            wk.tube([(x, rr * math.cos(a), rr * math.sin(a)) for a in np.linspace(0, math.tau, 65)], 0.0018, m, n=5)
        for i in range(28):
            a = i * math.tau / 28
            b = a + (0.5 if i % 4 < 2 else -0.5)
            wk.tube([((0.035 if i % 2 else -0.035), 0.024 * math.cos(b), 0.024 * math.sin(b)), (0, (r - 0.036) * math.cos(a), (r - 0.036) * math.sin(a))], 0.0009, m, n=4)
        ob = wk.ob(oname, root)
        ob.location = center
        return ob

    wr = ring_ob(f"{name}_wr", rear)
    wf = ring_ob(f"{name}_wf", front)

    def ride(S, dist_fn):
        for w in (wr, wf):
            Q.roll(S, w, lambda g: dist_fn(g) / r, w.location.copy())

    return SimpleNamespace(root=root, wr=wr, wf=wf, ride=ride)


def loose_wheel(name="lwheel", r=0.33):
    k = Q.Kit()
    rub = Q.col(f"{name}_rub", (0.02, 0.02, 0.022), rough=0.7)
    alu = Q.col(f"{name}_alu", (0.62, 0.63, 0.65), rough=0.22, metal=0.95)
    dark = Q.col(f"{name}_dark", (0.14, 0.15, 0.16), rough=0.35, metal=0.8)
    wheel_pair(k, r, 0.021, rub, alu, alu, dark, Vector((0, 0, 0)), n_spokes=24)
    k.lathe([(0.011, -0.105), (0.011, 0.105)], alu, (0, 0, 0), "X", 14)
    # Điểm đánh dấu vàng dễ thấy vòng quay
    k.box((0.016, 0.026, 0.052), (0, 0, r - 0.055), Q.col(f"{name}_ref", (0.98, 0.68, 0.08), rough=0.2, glow=0.8), 0.003)
    return k.ob(name)


def broom_prop(name="broom", length=1.32):
    """Cây chổi dựng ngược: gốc tại đầu cán cầm trên lòng bàn tay, đầu chổi ở +z."""
    k = Q.Kit()
    wood = Q.grain(f"{name}_wood", (0.36, 0.22, 0.10), (0.58, 0.39, 0.20), scale=12, axis=(1, 1, 0.2), rough=0.55)
    straw = Q.grain(f"{name}_straw", (0.56, 0.42, 0.17), (0.76, 0.60, 0.28), scale=26, axis=(3, 3, 0.4), rough=0.85)
    band = Q.col(f"{name}_band", (0.68, 0.14, 0.08), rough=0.55)
    k.tube([(0, 0, 0.0), (0, 0, length - 0.24)], 0.0135, wood, n=12)
    k.box((0.095, 0.050, 0.055), (0, 0, length - 0.23), band, 0.012)
    for i in range(9):
        u = (i - 4) / 4.0
        k.tube([(u * 0.036, 0, length - 0.22), (u * 0.078, 0.012 * ((i % 2) * 2 - 1), length)], 0.016, straw, n=6, radii=[0.9, 1.25])
    return k.ob(name)


def training_wheels(at=(-0.82, -0.55, 0.01)):
    k = Q.Kit()
    rub = Q.col("tw_rub", (0.02, 0.02, 0.022), rough=0.75)
    steel = Q.col("tw_steel", (0.56, 0.57, 0.59), rough=0.35, metal=0.9)
    for dx, dy, yaw in ((-0.16, 0.05, 0.4), (0.14, -0.06, -0.6)):
        m = Matrix.Translation((at[0] + dx, at[1] + dy, at[2] + 0.025)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
        k.lathe([(0.062 + 0.016 * math.cos(a), 0.016 * math.sin(a)) for a in np.linspace(0, math.tau, 10)], rub, m.translation, "Z", 24)
        k.box((0.022, 0.20, 0.008), m.translation + Vector((0, 0.09, 0.008)), steel, 0.002)
    return k.ob("training_wheels")


def orange_straps(parent):
    k = Q.Kit()
    orange = Q.col("strap_orange", (0.98, 0.34, 0.03), rough=0.52)
    buckle = Q.col("strap_buck", (0.08, 0.09, 0.10), rough=0.35, metal=0.7)
    for s in (-1, 1):
        p0 = Vector((s * 0.115, -0.422, 0.992))
        p1 = Vector((s * 0.014, -0.10, 0.815))
        k.tube([p0, p0.lerp(p1, 0.5) + Vector((s * 0.016, 0, -0.012)), p1], 0.010, orange, n=8)
        k.box((0.028, 0.040, 0.022), p0.lerp(p1, 0.45), buckle, 0.004)
    return k.ob("orange_straps", parent)


def gym_mat(center=(0.0, 0.0, 0.035), size=(3.8, 5.2, 0.07)):
    k = Q.Kit()
    blue = Q.grain("gmat_blue", (0.04, 0.14, 0.34), (0.07, 0.22, 0.48), scale=12, rough=0.55, bump=0.18)
    k.box(size, center, blue, 0.022)
    return k.ob("gym_mat")


def plumb_rig(S, b_root, name="plumb"):
    """Dụng cụ thật thay cho quả cầu sáng: thanh nhôm bắt sau yên, đĩa ngắm bốn múi và dây dọi treo quả nặng đồng."""
    alu, dark = Q.col(f"{name}_alu", (0.62, 0.64, 0.66), rough=0.28, metal=0.95), Q.col(f"{name}_blk", (0.015, 0.015, 0.017), rough=0.5)
    yel, brass = Q.col(f"{name}_yel", (0.96, 0.62, 0.04), rough=0.42), Q.col(f"{name}_brass", (0.80, 0.54, 0.20), rough=0.22, metal=1.0)
    root, tip = Q.empty(f"{name}_rig"), Vector((0, 0.86, 0.93))
    k = Q.Kit().tube([(0, 0.24, 0.86), (0, 0.34, 0.93), tip], 0.008, alu, n=10).box((0.045, 0.05, 0.035), (0, 0.25, 0.86), dark, 0.006)
    for q in range(4):                                                             # đĩa ngắm bốn múi đen vàng
        rim = [tip + Vector((0.062 * math.cos(a), 0.012, 0.062 * math.sin(a))) for a in np.linspace(q * math.pi / 2, (q + 1) * math.pi / 2, 10)]
        k.add([tip + Vector((0, 0.012, 0)), *rim], [(0, i + 1, i) for i in range(1, 10)], yel if q % 2 else dark, False)
    k.lathe([(0, -0.004), (0.064, -0.004), (0.066, 0.004), (0.066, 0.010), (0.060, 0.010)], alu, tip, "Y", 40)
    k.ob(f"{name}_arm", root)
    S.move(root, b_root)
    cord = Q.Kit().tube([(0, 0, 0), (0, 0, -1)], 0.0022, Q.col(f"{name}_cord", (0.92, 0.90, 0.84), rough=0.8), n=6).ob(f"{name}_cord")
    bob = Q.Kit().lathe([(0, -0.085), (0.004, -0.076), (0.019, -0.030), (0.021, -0.016), (0.016, -0.004), (0.007, 0.0), (0.007, 0.010), (0, 0.011)], brass, (0, 0, 0), "Z", 28).ob(f"{name}_bob")
    hang = lambda g: b_root(g) @ (tip + Vector((0, 0.02, 0)))
    S.move(cord, lambda g: Matrix.Translation(hang(g)) @ Matrix.Diagonal((1, 1, max(0.05, hang(g).z - 0.115), 1)), scale=True)
    S.move(bob, lambda g: Vector((hang(g).x, hang(g).y, 0.105)))


def tread(S, name, xs, ys, dist, *, color=(0.90, 0.88, 0.82), width=0.044, z=0.006, lag=0.42, back=4.0):
    """Vết lốp thật: gai lốp dính phấn in xuống mặt đường, chỉ hiện ở phía SAU bánh, bánh lăn tới đâu in tới đó."""
    p = np.stack([np.asarray(xs, float), np.asarray(ys, float)], 1)
    p = p[np.concatenate([[True], np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6])]
    d0 = (p[0] - p[1]) / np.linalg.norm(p[0] - p[1])
    p = np.concatenate([[p[0] + d0 * back], p])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) - back
    at = np.arange(-back, s[-1] - 0.05, 0.030)
    cx, cy = np.interp(at, s, p[:, 0]), np.interp(at, s, p[:, 1])
    tx, ty = np.gradient(cx), np.gradient(cy)
    n = np.hypot(tx, ty)
    tx, ty, vs, fs, ss = tx / n, ty / n, [], [], []
    rn = np.random.default_rng(3)
    for i in range(len(at)):
        for a, b, sk in ((-0.5, -0.20, 0.010), (-0.13, 0.13, 0.0), (0.20, 0.5, -0.010)):
            if rn.uniform() < 0.06:                                                # chỗ phấn không dính
                continue
            o = len(vs)
            for u, v in ((a, -0.009 + sk), (b, -0.009), (b, 0.009), (a, 0.009 + sk)):
                w = u * width * rn.uniform(0.94, 1.04)
                vs.append((cx[i] + tx[i] * v - ty[i] * w, cy[i] + ty[i] * v + tx[i] * w, z))
                ss.append(at[i])
            fs.append((o, o + 1, o + 2, o + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.attributes.new("run", "FLOAT", "POINT").data.foreach_set("value", ss)
    m, nt, pr = R._nodes(f"{name}_chalk")
    pr.inputs["Base Color"].default_value, pr.inputs["Roughness"].default_value = (*color, 1), 0.95
    at_n, cut = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMath")
    at_n.attribute_name, cut.operation = "run", "LESS_THAN"
    nt.links.new(at_n.outputs["Fac"], cut.inputs[0])
    nt.links.new(cut.outputs[0], pr.inputs["Alpha"])
    S.value(cut.inputs[1], "default_value", lambda g: dist(g) - lag)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tire_track(pts, width=0.040, z=0.006, color=(0.06, 0.055, 0.05), glow=0.0, name="track", thick=0.0):
    k = Q.Kit()
    mat = Q.col(f"{name}_m", color, rough=0.35 if glow == 0 else 0.2, glow=glow)
    if thick > 0:
        k.tube([Vector((p[0], p[1], z)) for p in pts], thick, mat, n=6)
    hw = width * 0.5
    rows = []
    for i, p in enumerate(pts):
        p = Vector((p[0], p[1], z))
        p_prev = Vector((pts[max(0, i - 1)][0], pts[max(0, i - 1)][1], z))
        p_next = Vector((pts[min(len(pts) - 1, i + 1)][0], pts[min(len(pts) - 1, i + 1)][1], z))
        tan = p_next - p_prev
        if tan.length < 1e-6:
            tan = Vector((0, -1, 0))
        side = Vector((-tan.y, tan.x, 0)).normalized() * hw
        rows.append([p - side, p + side])
    k.grid(rows, mat, smooth=False)
    return k.ob(name)


def curved_arrow(center, radius, a0, a1, color=(0.15, 0.85, 1.0), name="arrow", plane="YZ", thick=0.0055):
    k = Q.Kit()
    mat = Q.col(f"{name}_m", color, rough=0.45, glow=0.35)
    ang = np.linspace(a0, a1, 20)
    pts = []
    for a in ang:
        if plane == "YZ":
            pts.append(Vector(center) + Vector((0.0, radius * math.cos(a), radius * math.sin(a))))
        else:
            pts.append(Vector(center) + Vector((radius * math.cos(a), radius * math.sin(a), 0.0)))
    k.tube(pts, thick, mat, n=8)
    # Đầu mũi tên
    p_end = pts[-1]
    t_dir = (pts[-1] - pts[-2]).normalized()
    n_dir = Vector((1, 0, 0)) if plane == "YZ" else Vector((0, 0, 1))
    s_dir = t_dir.cross(n_dir).normalized()
    k.add(
        [p_end + t_dir * 0.045, p_end + s_dir * 0.028, p_end - s_dir * 0.028, p_end + n_dir * 0.022],
        [(0, 1, 3), (0, 3, 2), (0, 2, 1), (1, 2, 3)],
        mat, False,
    )
    return k.ob(name)


def puddle_patch(center=(0.0, 2.5, 0.004), rx=1.4, ry=0.95):
    k = Q.Kit()
    mat = Q.col("puddle_water", (0.04, 0.055, 0.068), rough=0.03, coat=1.0)
    a = np.linspace(0, math.tau, 28, endpoint=False)
    pts = [(center[0] + rx * math.cos(q) * (1 + 0.14 * math.sin(3 * q)), center[1] + ry * math.sin(q) * (1 + 0.12 * math.cos(2 * q)), center[2]) for q in a]
    faces = [(0, i + 1, (i + 1) % len(pts) + 1) for i in range(len(pts))]
    k.add([center, *pts], faces, mat, False)
    return k.ob("puddle")


def park_life(S, skip_path=True):
    """Đặt bối cảnh sống động hai bên bãi cỏ (cách xa lối đi để không chặn xe): thảm picnic, diều bay, người chạy bộ."""
    k = Q.Kit()
    blanket = Q.grain("picnic_bl", (0.58, 0.16, 0.12), (0.86, 0.78, 0.66), scale=9, rough=0.88)
    k.box((2.1, 1.7, 0.025), (-4.2, 6.5, 0.015), blanket, 0.008)
    k.box((0.40, 0.30, 0.24), (-3.8, 6.7, 0.14), Q.grain("basket", (0.42, 0.26, 0.11), (0.60, 0.40, 0.20), scale=16, rough=0.75), 0.02)
    # Diều trên cao bên trái nền trời thoáng (không bị trùng đầu cột đèn)
    kite_m = Q.col("kite_red", (0.94, 0.26, 0.14), rough=0.55)
    kite_y = Q.col("kite_yel", (0.96, 0.78, 0.16), rough=0.55)
    kp = Vector((-6.2, 22.0, 9.2))
    k.add([kp + Vector((0, 0, 0.68)), kp + Vector((0.52, 0, 0.0)), kp + Vector((0, 0, -0.68)), kp + Vector((-0.52, 0, 0.0))], [(0, 1, 2), (0, 2, 3)], kite_m, False)
    for i in range(4):
        k.box((0.08, 0.02, 0.14), kp + Vector((0.12 * math.sin(i * 1.2), 0.02, -0.95 - 0.32 * i)), kite_y, 0.01)
    k.ob("park_life")
    if skip_path:
        S.person(
            "picnic_a",
            extra=True,
            look={"build": "woman", "skin": "#c89070", "hair": "#2a1810", "top": "sweater:#d49e38", "bottom": "jeans:#314a6a", "shoes": "sneakers"},
            seed=12,
            **moves.stand("seated", pose=moves.seat_pose(0.08), at=(-4.55, 6.25, 0.02), yaw=125),
        )
        S.person(
            "picnic_b",
            extra=True,
            look={"build": "man", "skin": "#9d6a49", "hair": "#17110d", "top": "tee:#43697a", "bottom": "shorts:#31353a", "shoes": "runners"},
            seed=13,
            **moves.stand("seated", pose=moves.seat_pose(0.08), at=(-3.75, 5.95, 0.02), yaw=215),
        )
        j_m = moves.run(2.4, frm=(5.2, 16.0, 0), to=(4.6, -4.0, 0), start=S.film[0] - 40, seed=18)
        S.person("jogger", extra=True, look={"build": "woman", "skin": "#d7a584", "hair": "#3b2314", "hairdo": "ponytail", "top": "longsleeve:#447088", "bottom": "leggings:#202227", "shoes": "runners"}, seed=18, **j_m)


def park_set(S, time="morning"):
    p = places.park(S, time=time, people=False, benches=True, shafts=True, path=3.8)
    park_life(S)
    return p


def hall_set(S, students=True):
    places.sports_hall(S, kind="hall", people=False, time="day")
    if students:
        spots = [(-4.2, 5.8, -145), (-2.6, 6.0, -165), (3.1, 5.4, 155), (4.6, 5.8, 138)]
        for i, (x, y, yaw) in enumerate(spots):
            S.person(
                f"stu{i}",
                extra=True,
                look=STUDENT_LOOKS[i],
                seed=20 + i,
                **moves.stand("waiting", seed=20 + i, at=(x, y, 0.0), yaw=yaw),
            )


def led_stage(at, w, d, h):
    """Sân khấu màn hình LED của phòng mô phỏng: sàn và vách đen có lưới toạ độ, để khung dây sáng nổi rõ. Vách ở mép +x."""
    k, blk = Q.Kit(), Q.col("led_black", (0.006, 0.008, 0.012), rough=0.22, coat=0.6)
    line, rim = Q.col("led_line", (0.05, 0.26, 0.38), rough=0.4, glow=0.35), Q.col("led_rim", (0.03, 0.032, 0.035), rough=0.4, metal=0.5)
    x, y = at
    k.box((w, d, 0.004), (x, y, 0.001), blk, 0.001).box((0.10, d, h), (x + w / 2 + 0.05, y, h / 2), blk, 0.004)
    for i in range(int(w / 0.5) + 1):
        k.box((0.008, d, 0.0006), (x - w / 2 + 0.5 * i, y, 0.0036), line, 0)
    for i in range(int(d / 0.5) + 1):
        k.box((w, 0.008, 0.0006), (x, y - d / 2 + 0.5 * i, 0.0036), line, 0).box((0.0006, 0.008, h), (x + w / 2 - 0.0006, y - d / 2 + 0.5 * i, h / 2), line, 0)
    for i in range(int(h / 0.5) + 1):
        k.box((0.0006, d, 0.008), (x + w / 2 - 0.0006, y, 0.5 * i), line, 0)
    k.box((0.16, d + 0.1, 0.08), (x + w / 2 + 0.05, y, h + 0.04), rim, 0.01).box((0.05, d, 0.012), (x - w / 2 - 0.02, y, 0.004), rim, 0.002)
    return k.ob("led_stage")


def garage_set(S):
    return places.garage(S, time="morning", street=True)


def town_set(S):
    p = places.city_street(S, weather="dry", time="morning", on="road", style="shops", people=4, cars=False)
    # Đài phun nước nhỏ gọn phía xa bên vỉa hè trái làm điểm nhấn quảng trường cổ
    k = Q.Kit()
    stone = Q.grain("fnt_stone", (0.48, 0.46, 0.42), (0.64, 0.61, 0.56), scale=8, rough=0.8)
    water = Q.col("fnt_water", (0.08, 0.24, 0.30), rough=0.05, coat=1.0)
    fc = Vector((-3.6, 7.6, 0.0))
    k.lathe([(1.15, 0.0), (1.15, 0.48), (1.02, 0.48), (1.02, 0.14), (0, 0.14)], stone, fc, "Z", 32)
    k.lathe([(0.98, 0.38), (0, 0.38)], water, fc, "Z", 32)
    k.lathe([(0.18, 0.14), (0.14, 0.85), (0.42, 0.96), (0.42, 1.04), (0.08, 1.04), (0.06, 1.38), (0, 1.40)], stone, fc, "Z", 24)
    k.ob("fountain")
    return p
