"""Các sân khấu phòng khách, hành lang lớn lên, công viên của phim `arms`:
- baby_home (C02): bé Mila 1 tuổi tập đi, hai tay giơ cao ngang tai ("high guard").
- baby_hall (C03): một năm trôi qua dọc hành lang, ánh sáng mùa hè → tuyết → mùa xuân, Mila bắt đầu vung tay!
- park_headrun (C07): chạy trong công viên với hai tay đặt trên đỉnh đầu vs nữ vận động viên vung tay tự nhiên.
- park_loop (C15): chiều vàng một năm sau, Theo và Mila 2 tuổi cùng vung tay đi dạo, khép vòng lặp về C01."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from arms_kit import (
    FPS,
    MILA_1,
    MILA_2,
    MILA_BOOT,
    PARTNER,
    RUNNER_W,
    THEO,
    THEO_PARK,
    baby_arms,
    bone_pt,
    calm,
    child_move,
    hands_on_head_run,
    ramp,
)
from mathutils import Matrix, Vector


def _toy_blocks(at=(-0.55, -0.35, 0.0)):
    """Vài khối đồ chơi gỗ màu pastel & gấu bông đơn giản trên thảm phòng khách (nhận diện ngay nhà có em bé)."""
    k = Q.Kit()
    cols = [(0.82, 0.34, 0.28), (0.30, 0.60, 0.72), (0.90, 0.72, 0.28), (0.45, 0.68, 0.42)]
    wood = Q.col("toy_wood", (0.76, 0.62, 0.44), rough=0.55)
    for i, (dx, dy, rz, s) in enumerate((
        (0.0, 0.0, 0.25, 0.068), (0.09, 0.03, -0.4, 0.068), (0.04, 0.01, 0.7, 0.068),
        (-0.18, 0.14, 0.15, 0.062), (0.22, -0.10, -0.25, 0.072),
    )):
        z = s * 0.5 + (0.068 if i == 2 else 0.016)
        k.box((s, s, s), (at[0] + dx, at[1] + dy, z), Q.col(f"toy_{i}", cols[i % len(cols)], rough=0.45), 0.006, (0, 0, rz))
    # Vòng gỗ xếp chồng bên phải thảm
    rx, ry = at[0] + 1.05, at[1] + 0.18
    k.lathe([(0, 0.016), (0.07, 0.016), (0.07, 0.032), (0.012, 0.032), (0.012, 0.16), (0, 0.16)], wood, (rx, ry, 0), n=24)
    for j in range(4):
        r = 0.062 - 0.010 * j
        k.tube([(rx + r * math.cos(a), ry + r * math.sin(a), 0.042 + 0.022 * j) for a in np.linspace(0, math.tau, 24)],
               0.012, Q.col(f"ring_{j}", cols[j], rough=0.42), n=10)
    k.ob("baby_toys")


# ================================================================ C02: em bé giơ tay cao ("high guard")
def baby_home(S):
    f0, f_walk, f_high = S.f("C02", 0), S.f("C02", "first"), S.f("C02", "high")
    f_end = S.f("C02", 1)

    # Em bé đi từ gần sofa (y = 0.85) về phía mẹ/máy quay (y = -0.35), bước lạch bạch rộng chân
    kid_raw = moves.walk(0.85, cadence=132, frm=(0.0, 0.0, 0.0), to=(0.0, -1.75, 0.0), start=f_walk - 12,
                         stop=f_high + 10, arms="hold", width=0.22, sole=0.0, face="joy", seed=4)
    kid_m = baby_arms(
        kid_raw,
        level_fn=lambda f: 0.96,
        swing_fn=lambda _f: 0.0,
        clap_fn=lambda f: ramp((f - (f_high + 10)) / 8.0),
    )
    # Bé lắc lư qua lại dễ thương kiểu mới biết đi
    kid_m = kid_m.plus({
        "+pelr": lambda f: (1.0, (7.0, 3.0 * math.sin(f * 0.25), 5.5 * math.sin(f * 0.22))),
    })
    kid_m = child_move(kid_m, at=(0.0, 0.72, 0.016), yaw=0.0, size=0.455, wide=1.24)

    S.person("mila", look=MILA_1, seed=4, size=0.455,
             keys=[
                 (f0, {"look": (0.0, -1.8, 0.65), **moves.mood("curious", 0.7)}, 6),
                 (f_walk, {"look": (0.0, -1.5, 0.55), **moves.mood("joy", 0.85)}, 8),
                 (f_high - 4, {"look": (0.2, -1.4, 0.70), **moves.mood("joy", 1.0)}, 8),
                 (f_end, {"look": (0.0, -1.2, 0.60), **moves.mood("joy", 1.0)}, 6),
             ], **kid_m)
    S.track("mila", calm(lambda g: bone_pt(S, "mila", "chest", "chest", g)))
    S.track("mila_feet", lambda g: Vector((0.0, kid_m["root"](g).translation.y, 0.08)))

    # Bạn gái quỳ mở vòng tay đón ở phía trước bên trái, cười rạng rỡ
    partner_pose = {
        **moves.KNEEL,
        "pel": (0.0, 0.0, 0.56),
        "pelr": (16.0, 0.0, 0.0), "sp": (12.0, 0.0, 0.0), "ch": (8.0, 0.0, 0.0),
        "look": (0.2, -1.2, 0.65),
        **moves.mood("joy", 0.9),
    }
    p_m = moves.Move(partner_pose, {}, lambda _f: Matrix.Translation((0.68, -0.52, 0.0)) @ Matrix.Rotation(math.radians(-148.0), 4, "Z"))
    def open_arms(f, _s, c, _ph):
        w = 0.04 * math.sin(f * 0.14)
        out = {}
        for q, _sg in (("R", -1), ("L", 1)):
            out |= moves.arm_fk(c, q, flex=48.0 + w * 40, abd=24.0, elbow=28.0, inward=10.0, pro=10.0, wrist=-6.0)
            out[f"curl{q}"] = 0.15
        return out
    from arms_kit import custom_arms
    p_m = custom_arms(p_m, open_arms)
    S.person("partner", look=PARTNER, seed=9, **p_m)

    if S.ghost:
        return
    places.flat(S, time="morning", coffee=True)
    _toy_blocks((-0.65, -0.15, 0.0))


# ================================================================ C03: hành lang thời gian — 1 năm học vung tay
def _hallway(S):
    """Hành lang sáng có 3 khung cửa sổ đổi mùa (hè ấm → đông tuyết → xuân sáng) và vạch chiều cao trên khung cửa."""
    Q.tag(S.name)
    places.begin(S, far=120.0, exposure=0.14)
    k = Q.Kit()
    wal = places.plaster("hall_wall", (0.72, 0.69, 0.64))
    trim = Q.col("hall_trim", (0.86, 0.84, 0.80), rough=0.45)
    oak = places.planks("hall_oak", (0.36, 0.24, 0.14), (0.54, 0.40, 0.25))
    k.box((3.2, 11.0, 0.04), (0.0, -0.5, -0.02), oak)
    k.box((3.2, 11.0, 0.08), (0.0, -0.5, 2.74), Q.col("hall_ceil", (0.90, 0.89, 0.86), rough=0.75))
    # Tường sau (+x, máy ở phía -x nhìn ngang qua Bé sang tường +x)
    k.box((0.18, 11.0, 2.75), (1.35, -0.5, 1.375), wal)
    k.box((0.06, 11.0, 0.14), (1.24, -0.5, 0.07), trim, 0.005)
    # Tường đầu và cuối hành lang
    k.box((3.2, 0.20, 2.75), (0.0, 4.9, 1.375), wal)
    k.box((3.2, 0.20, 2.75), (0.0, -5.9, 1.375), wal)
    # Ba ô cửa sổ sáng đổi mùa: mùa hè (y=+2.1), mùa đông (y=-0.3), mùa xuân (y=-2.7)
    seasons = [
        (2.1, (0.95, 0.78, 0.42), 2.4, (0.28, 0.52, 0.24)),
        (-0.3, (0.62, 0.78, 0.96), 2.2, (0.82, 0.88, 0.95)),
        (-2.7, (0.76, 0.88, 0.62), 2.5, (0.58, 0.78, 0.46)),
    ]
    for i, (wy, col, pwr, hill_col) in enumerate(seasons):
        # Khung cửa sổ sâu hiện đại
        k.box((0.16, 1.52, 1.60), (1.28, wy, 1.42), trim, 0.012)
        pane = Q.col(f"win_season_{i}", col, rough=0.10, glow=pwr)
        k.box((0.03, 1.32, 1.40), (1.33, wy, 1.42), pane)
        # Mảng đồi/tán cây mùa phía ngoài kính để ô cửa có chiều sâu (không trắng bẹt)
        k.box((0.02, 1.32, 0.52), (1.315, wy, 1.00), Q.col(f"win_hill_{i}", hill_col, rough=0.65, glow=0.75))
        # Chấn song mảnh hiện đại
        k.box((0.05, 0.038, 1.40), (1.255, wy, 1.42), trim)
        k.box((0.05, 1.32, 0.038), (1.255, wy, 1.34), trim)
        # Đèn hắt từ ô cửa vào hành lang
        R.area((1.05, wy, 1.45), (-0.4, wy, 0.5), 95, col, 1.3, size_y=1.3).visible_camera = False
        # Khung cửa đi xen kẽ + vạch thước đo chiều cao (không chữ!)
        dy = wy - 1.22
        if i < 2:
            k.box((0.10, 0.11, 2.25), (1.23, dy, 1.125), trim, 0.008)
            k.box((0.12, 0.13, 0.09), (1.23, dy, 2.25), trim, 0.008)
            mark = Q.col("height_mark", (0.28, 0.22, 0.18), rough=0.6)
            for j in range(6):
                z_m = 0.55 + 0.08 * j + 0.05 * i
                k.box((0.012, 0.065 if j % 2 == 0 else 0.042, 0.006), (1.175, dy, z_m), mark)
    # Tranh treo nhỏ & chậu cây đầu hành lang
    k.box((0.03, 0.56, 0.72), (1.24, 3.6, 1.50), Q.col("frame_oak", (0.52, 0.36, 0.22), rough=0.5), 0.004)
    k.box((0.032, 0.48, 0.64), (1.238, 3.6, 1.50), Q.col("art_soft", (0.76, 0.64, 0.52), rough=0.8))
    k.ob("hallway")
    # Sáng mềm ấm phía trước để mặt Mila rõ nét
    places.soft((-2.2, -1.5, 1.8), (0.0, -0.3, 0.55), 130, (1.0, 0.90, 0.76), 2.6)
    places.soft((-2.2, 2.2, 1.8), (0.0, 1.6, 0.55), 110, (1.0, 0.88, 0.72), 2.4)
    places.dust(S, (2.2, 7.5, 2.2), 45, (0.01, 0.01, 0.01), (0.0, -0.3, 1.1), 0.0018, (1.0, 0.94, 0.78), 0.9)


def baby_hall(S):
    f0, f_yr, f_sw = S.f("C03", 0), S.f("C03", "year"), S.f("C03", "swing")
    f1 = S.f("C03", 1)

    kid_raw = moves.walk(1.12, cadence=124, frm=(0.0, 0.0, 0.0), to=(0.0, -7.2, 0.0), at_f=f0,
                         arms="hold", width=0.14, sole=0.022, face="curious", seed=7)
    # Tay hạ dần từ ngang tai (1.0) → ngang ngực (0.45) → buông và vung tự nhiên (0.0)!
    kid_m = baby_arms(
        kid_raw,
        level_fn=lambda f: 0.95 * (1.0 - ramp((f - f0) / max(1, f_yr - f0 - 6))),
        swing_fn=lambda f: ramp((f - (f_yr - 4)) / 18.0),
    )
    kid_m = child_move(kid_m, at=(0.25, 2.2, 0.0), yaw=0.0, size=0.53, wide=1.16)
    S.person("mila", look=MILA_BOOT, seed=7, size=0.53,
             keys=[
                 (f0, {"look": (0.0, -4.0, 0.8), **moves.mood("curious", 0.7)}, 6),
                 (f_yr, {"look": (-0.3, -2.0, 0.6), **moves.mood("focus", 0.5)}, 8),
                 (f_sw - 4, {"look": (-0.45, -0.35, 0.45), **moves.mood("surprise", 0.8)}, 7),
                 (f1, {"look": (-0.25, -0.6, 0.55), **moves.mood("joy", 0.95)}, 8),
             ], **kid_m)
    S.track("mila", calm(lambda g: bone_pt(S, "mila", "chest", "chest", g)))
    if S.ghost:
        return
    _hallway(S)


# ================================================================ C07: chạy tay đặt trên đỉnh đầu trong công viên
def park_headrun(S):
    f0, f_cost, f1 = S.f("C07", 0), S.f("C07", "costs"), S.f("C07", 1)

    theo_raw = moves.run(2.45, frm=(-0.45, -1.5, 0.0), to=(-0.45, 11.5, 0.0), at_f=f0,
                         arms="hold", effort=0.68, seed=2)
    theo_m = hands_on_head_run(theo_raw)
    S.person("theo", look=THEO_PARK, seed=2,
             keys=[
                 (f0, {"look": (0.0, -10.0, 1.5), **moves.mood("strain", 0.65)}, 6),
                 (f_cost, {"look": (0.0, -8.0, 1.4), **moves.mood("strain", 0.95), "jaw": 0.25}, 7),
                 (f1, {"look": (0.0, -8.0, 1.4), **moves.mood("tired", 0.85)}, 6),
             ], **theo_m)
    S.track("theo", calm(lambda g: bone_pt(S, "theo", "chest", "chest", g)))
    S.track("theo_eye", calm(lambda g: bone_pt(S, "theo", "head", "head", g, (0, -0.05, 0.05))))

    # Nữ chạy bộ lướt qua dễ dàng bên phải với tay vung tự nhiên
    w_m = moves.run(3.15, frm=(0.82, -4.2, 0.0), to=(0.82, 14.5, 0.0), at_f=f0,
                    arms="free", effort=0.10, seed=11)
    S.person("runner", look=RUNNER_W, seed=11,
             keys=[(f0, {"look": (0.0, -12.0, 1.55), **moves.mood("calm")}, 6)], **w_m)

    if S.ghost:
        return
    places.park(S, time="morning", people=True, benches=True, shafts=True)


# ================================================================ C15: một năm sau, khép vòng lặp với Mila 2 tuổi
def park_loop(S):
    f0, f_help, f1 = S.f("C15", 0), S.f("C15", "helping"), S.f("C15", 1)

    # Theo và Mila đi cùng chiều (+y) trong nắng chiều vàng
    theo_m = moves.walk(1.18, frm=(-0.42, 0.0, 0.0), to=(-0.42, 6.2, 0.0), at_f=f0,
                        arms="free", seed=1)
    S.person("theo", look=THEO, seed=1,
             keys=[
                 (f0, {"look": (0.5, -3.0, 1.15), **moves.mood("relief", 0.8)}, 6),
                 (f_help, {"look": (0.6, -1.2, 0.90), **moves.mood("joy", 0.9)}, 6),
                 (f1, {"look": (0.0, -8.0, 1.45), **moves.mood("joy", 0.85)}, 8),
             ], **theo_m)
    S.track("theo", calm(lambda g: bone_pt(S, "theo", "chest", "chest", g)))

    kid_raw = moves.walk(1.65, cadence=112, frm=(0.0, 0.0, 0.0), to=(0.0, 8.8, 0.0), at_f=f0,
                         arms="hold", sole=0.022, width=0.13, face="joy", seed=8)
    # Mila vung tay hơi to để bắt chước bố; tới lúc "helping" hơi vấp → tay vung ra đỡ thăng bằng!
    def mila_arms_fn(f, _s, c, ph):
        bump = math.sin(ramp((f - (f_help - 6)) / 8.0) * math.pi) * (1.0 - ramp((f - (f_help + 16)) / 10.0))
        out = {}
        for q, sg in (("R", -1), ("L", 1)):
            w = sg * math.cos(ph - 0.18)
            flex = 6.0 + 32.0 * w + (28.0 * bump if q == "R" else 14.0 * bump)
            abd = 12.0 + (48.0 * bump if q == "R" else 18.0 * bump)
            out |= moves.arm_fk(c, q, flex=flex, abd=abd, elbow=20.0 + 18.0 * max(0.0, w), inward=15.0, pro=22.0, wrist=4.0)
            out[f"curl{q}"] = 0.28
        return out
    from arms_kit import custom_arms
    kid_m = custom_arms(kid_raw, mila_arms_fn).plus({
        "+pelr": lambda f: (1.0, (10.0 * math.sin(ramp((f - (f_help - 6)) / 12.0) * math.pi), 0.0, 8.0 * math.sin(ramp((f - (f_help - 6)) / 12.0) * math.pi))),
    })
    kid_m = child_move(kid_m, at=(0.45, 0.0, 0.0), yaw=0.0, size=0.68)
    S.person("mila", look=MILA_2, seed=8, size=0.68,
             keys=[
                 (f0, {"look": (0.0, -5.0, 1.0), **moves.mood("joy", 0.9)}, 6),
                 (f_help - 2, {"look": (-0.6, -1.0, 1.3), **moves.mood("surprise", 0.85)}, 5),
                 (f_help + 14, {"look": (-0.5, -1.0, 1.4), **moves.mood("joy", 1.0)}, 7),
             ], **kid_m)

    # Hai người đi dạo nền phía trước cho đông vui
    for i, (x, y0, v, dir_, lk) in enumerate((
        (-1.25, 4.5, 1.25, 1, {"build": "woman", "skin": "#c9906b", "hair": "#20140e", "hairdo": "bob", "top": "coat:#4a584e", "bottom": "jeans:#2b3b54", "shoes": "sneakers"}),
        (1.15, 7.2, 1.20, -1, {"build": "man", "skin": "#8a5a3c", "hair": "#120c09", "hairdo": "short", "top": "jacket:#6e4a38", "bottom": "trousers:#2a2d33", "shoes": "boots"}),
    )):
        m_bg = moves.walk(v, frm=(x, y0, 0.0), to=(x, y0 + dir_ * 9.0, 0.0), at_f=f0, arms="free", seed=20 + i)
        S.person(f"park_bg{i}", extra=True, look=lk, seed=20 + i, **m_bg)

    if S.ghost:
        return
    places.park(S, time="evening", people=True, benches=True, shafts=True)
    # Viên đá lát bị kênh một góc ngay chỗ Mila vấp nhẹ
    rt = Q.Kit()
    slab = Q.col("loose_slab", (0.40, 0.37, 0.33), rough=0.88)
    y_trip = 0.0 + (f_help - f0) / FPS * 1.12
    rt.box((0.44, 0.30, 0.05), (0.50, y_trip + 0.12, 0.004), slab, 0.006, (-0.10, 0.03, 0.02))
    rt.ob("park_slab")
    # Khung ấm nhẹ cho mặt khi ngược nắng vàng
    places.soft((0.8, 4.2, 2.1), (0.0, 1.8, 1.1), 85, (1.0, 0.84, 0.62), 2.2)
