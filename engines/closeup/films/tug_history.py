"""Sân khấu lịch sử & quy mô lớn của phim 'tug': olympic_1908 (C05, C06, C07), championship_hall (C13), taiwan_riverside (C19, C20).

Luật người thật:
- Olympic 1908 (C05–C07): chỉ quay từ sau lưng, rất xa, hoặc bàn tay/đôi giày; KHÔNG lộ mặt, KHÔNG cờ/biển chữ.
- Taiwan 1997 (C19–C20): đám đông nhìn từ xa/sau lưng, băng rôn không chữ, KHÔNG thương tích/máu."""
import math

import moves
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from tug_kit import (
    AMERICAN_1908,
    CHAMP_A,
    CHAMP_B,
    CHAMP_REF,
    FPS,
    OFFICIAL_1908,
    POLICE_1908,
    TW_A,
    TW_B,
    Z_ROPE,
    build_tug_rope,
    herm01,
    quint01,
    tug_team,
)

ROPE_1908 = 0.78


def _dust_puff(S, center_fn, f_start, n=18, color=(0.30, 0.24, 0.18), name="cinder_dust"):
    m = Q.col(f"{name}_mat", color, rough=0.95)
    for i in range(n):
        ang = i * 2.39996
        sp = 0.55 + 0.55 * ((i * 5) % 9) / 9.0
        vz = 0.45 + 0.45 * ((i * 3) % 7) / 7.0
        ob = Q.Kit().ball((0, 0, 0), 0.025 + 0.015 * (i % 3), m, 6).ob(f"{name}_{i}")
        def mv(g, ang=ang, sp=sp, vz=vz):
            t = max(0.0, (g - f_start) / FPS)
            c = Vector(center_fn(f_start))
            s = max(0.001, (1.0 - t / 1.1) * (1.0 + t * 2.0)) if g >= f_start else 0.001
            p = c + Vector((math.cos(ang) * sp * t, math.sin(ang) * sp * t * 0.5, vz * t - 0.5 * t * t))
            return Matrix.Translation(p) @ Matrix.Scale(s, 4)
        S.move(ob, mv, scale=True)


def _straw_hat(S, f_start, p0):
    """Mũ rơm rơi lăn trên đường chạy xỉ than khi đội Mỹ ngã về trước."""
    m = Q.col("straw_hat", (0.68, 0.56, 0.34), rough=0.88)
    band = Q.col("hat_band", (0.08, 0.09, 0.14), rough=0.7)
    k = Q.Kit()
    k.lathe([(0.165, 0.0), (0.165, 0.008), (0.105, 0.010), (0.102, 0.088), (0.0, 0.092)], m, n=28)
    k.lathe([(0.106, 0.012), (0.107, 0.036)], band, n=28)
    ob = k.ob("straw_hat")
    def mv(g):
        t = max(0.0, (g - f_start) / FPS)
        p = Vector(p0) + Vector((-1.4 * t, 0.35 * t, max(0.03, 0.55 * abs(math.sin(t * 5.0)) * math.exp(-t * 1.4))))
        return Matrix.Translation(p) @ Matrix.Rotation(t * 6.5, 4, "Y") @ Matrix.Rotation(0.35, 4, "X")
    S.move(ob, mv)


def _police_boot_prop(name="inspect_boot", metal_rim=True):
    """Đôi giày da cảnh sát 1908 mũi tròn dày, gót có vành sắt mảnh để quay cận/soi đế."""
    lea = Q.grain("boot_leather", (0.018, 0.016, 0.015), (0.055, 0.048, 0.044), scale=40, bump=0.35, dist=0.001, rough=0.28, coat=0.45)
    sole = Q.grain("leather_sole", (0.10, 0.065, 0.038), (0.18, 0.12, 0.07), scale=60, bump=0.45, dist=0.002, rough=0.82)
    rim = Q.col("heel_iron", (0.48, 0.49, 0.51), rough=0.28, metal=1.0)
    k = Q.Kit()
    # Đế và gót dày
    k.box((0.112, 0.295, 0.022), (0.0, -0.045, 0.014), sole, 0.008)
    k.box((0.098, 0.088, 0.032), (0.0, 0.068, 0.018), sole, 0.006)
    if metal_rim:
        # Vành sắt mảnh quanh gót giày cảnh sát Liverpool 1908
        k.tube([(-0.049, 0.032, 0.004), (-0.049, 0.106, 0.004), (0.049, 0.106, 0.004), (0.049, 0.032, 0.004)], 0.0045, rim, n=8)
    # Thân giày da bo tròn, mũi gọn và cổ giày có viền da mượt (không giống ống lon khi lật ngược)
    k.box((0.104, 0.268, 0.072), (0.0, -0.036, 0.056), lea, 0.032)
    k.lathe([(0.052, 0.068), (0.050, 0.145), (0.053, 0.180), (0.048, 0.184)], lea, (0.0, 0.052, 0.0), n=28)
    # Dây buộc và mắt đồng mảnh
    lace = Q.col("boot_lace", (0.03, 0.025, 0.022), rough=0.8)
    brass = Q.col("boot_eyelet", (0.58, 0.44, 0.20), rough=0.35, metal=0.9)
    for i in range(5):
        z_l = 0.098 + 0.017 * i
        y_l = -0.022 + 0.015 * i
        k.tube([(-0.034, y_l, z_l), (0.034, y_l, z_l)], 0.0028, lace, n=6)
        for sx in (-1, 1):
            k.ball((sx * 0.034, y_l, z_l), 0.004, brass, 8)
    return k.ob(name)


# ================================================================ C05: Olympic London 1908 — cảnh sát Liverpool kéo đội Mỹ qua vạch
def c05(S):
    f0, f_pulled, f_once = S.f("C05", 0), S.f("C05", "pulled"), S.f("C05", "once")
    pull = lambda g: 0.06 * herm01((g - f0) / 88.0) + 1.95 * quint01((g - f_pulled + 4.0) / max(36.0, f_once - f_pulled + 16.0))
    xs_pol = tuple(-1.35 - 0.96 * i for i in range(6))
    xs_usa = tuple(1.35 + 0.96 * i for i in range(6))
    pol_ms = tug_team(S, tuple(f"pol{i}" for i in range(6)), (POLICE_1908,) * 6, xs_pol, side=-1, pull=pull, f0=f0 - 20, f1=S.film[-1] + 20, ground="grip", z_world=ROPE_1908, extra=True, seed0=100)
    usa_ms = tug_team(S, tuple(f"usa{i}" for i in range(6)), (AMERICAN_1908,) * 6, xs_usa, side=1, pull=pull, f0=f0 - 20, f1=S.film[-1] + 20, ground="ice", z_world=ROPE_1908, extra=True, seed0=200)
    # Trọng tài đứng xa phía sau, hạ tay ra hiệu
    judge = moves.stand("waiting", seed=300, at=(0.0, 2.2, 0.0), yaw=0, look=(0, -3.0, 1.0))
    judge = moves.gesture(judge, "wave", f0 + 18, 28, side="R")
    S.person("judge", look=OFFICIAL_1908, seed=300, extra=True, **judge)
    S.track("mid", lambda g: Vector((-pull(g) * 0.4, 0.0, ROPE_1908)))
    S.track("pol_line", lambda g: Vector((-3.1 - pull(g), 0.0, 0.85)))
    if S.ghost:
        return
    places.olympic_1908(S, people=True)
    build_tug_rope(S, pol_ms, usa_ms, pull, z_world=ROPE_1908, r=0.022, color=(0.50, 0.37, 0.21))
    _dust_puff(S, lambda g: Vector((1.35 - pull(g), 0.0, 0.05)), f_pulled + 10, n=20)
    _straw_hat(S, f_once - 10, (1.8, -0.35, 0.45))


# ================================================================ C06: Đội Mỹ không đổ lỗi cho tay, họ chỉ xuống đôi giày cảnh sát
def c06(S):
    f0, f_blamed = S.f("C06", 0), S.f("C06", "blamed")
    # Vận động viên Mỹ quay lưng hẳn về phía máy (yaw=180? No: camera at -y looking +y -> yaw=180 faces +y, back to camera!)
    usa_m = moves.stand("waiting", seed=201, at=(-0.45, -0.10, 0.0), yaw=165, look=(0.45, 0.55, 0.20))
    usa_m = moves.gesture(usa_m, "flex", f0 + 6, 36, side="R")
    usa_m = moves.gesture(usa_m, "point", f_blamed - 6, 52, side="R")
    pol_m = moves.stand("waiting", seed=101, at=(0.95, 0.85, 0.0), yaw=180, look=(0.0, 2.0, 1.0))
    S.person("usa", look=AMERICAN_1908, seed=201, extra=True, **usa_m)
    S.person("pol", look=POLICE_1908, seed=101, extra=True, **pol_m)
    S.track("boot_focus", lambda _g: Vector((0.30, 0.05, 0.07)))
    if S.ghost:
        return
    places.olympic_1908(S, people=True)
    # Đặt chiếc giày cảnh sát chi tiết tách bạch bên cạnh trên mặt xỉ (không chồng lên chân ai)
    boot = _police_boot_prop("c06_boot", metal_rim=True)
    boot.location = (0.30, 0.05, 0.004)
    boot.rotation_euler = (0.0, 0.0, -0.58)
    # Vài vụn xỉ than rơi quanh gót giày
    cinder = Q.col("cinder_crumb", (0.14, 0.11, 0.09), rough=0.95)
    for i in range(12):
        ob = Q.Kit().ball((0.30 + 0.15 * math.cos(i * 1.1), 0.05 + 0.15 * math.sin(i * 1.3), 0.015), 0.008 + 0.004 * (i % 3), cinder, 5).ob(f"crumb_{i}")
        S.move(ob, lambda g, i=i: Vector((0.30 + 0.15 * math.cos(i * 1.1), 0.05 + 0.15 * math.sin(i * 1.3), max(0.01, 0.05 - 0.12 * max(0.0, (g - f_blamed) / FPS)))))


# ================================================================ C07: Trọng tài kiểm tra đế giày bằng bút chì, cho phép thi đấu
def c07(S):
    f0 = S.f("C07", 0)
    # Chỉ dựng bàn tay và ống tay áo trọng tài (nhân vật lịch sử: KHÔNG lộ mặt!)
    off_m = moves.stand("waiting", seed=302, at=(-0.55, 0.35, 0.0), yaw=145, look=(0.0, 0.0, 0.6))
    S.person("off", look=OFFICIAL_1908, seed=302, extra=True, **off_m)
    S.track("boot_hand", lambda _g: Vector((0.0, 0.0, 0.62)))
    S.track("sole_seam", lambda _g: Vector((0.46, -0.26, 0.03)))
    if S.ghost:
        return
    places.olympic_1908(S, people=True)
    # Bục gỗ kiểm tra vững chãi đỡ lấy chiếc giày lật ngược (tuyệt đối không lơ lửng giữa trời!)
    wood = Q.grain("crate_wood", (0.20, 0.13, 0.07), (0.36, 0.24, 0.14), scale=8, bump=0.45, dist=0.004, rough=0.82)
    crate = Q.Kit()
    crate.box((0.56, 0.42, 0.46), (0.0, 0.0, 0.23), wood, 0.012)
    crate.box((0.60, 0.46, 0.03), (0.0, 0.0, 0.475), wood, 0.008)
    crate.ob("inspect_crate")
    boot = _police_boot_prop("inspected_boot", metal_rim=True)
    boot.location = (0.0, 0.0, 0.675)
    boot.rotation_euler = (math.radians(176.0), 0.0, math.radians(-22.0))
    # Bút chì gõ kiểm tra đế giày
    pen_m = Q.col("pencil_wood", (0.78, 0.58, 0.16), rough=0.55)
    tip_m = Q.col("pencil_tip", (0.14, 0.13, 0.12), rough=0.7)
    k = Q.Kit().lathe([(0.0, -0.09), (0.004, -0.09), (0.004, 0.07), (0.0, 0.09)], pen_m, n=6, smooth=False)
    k.lathe([(0.0012, 0.075), (0.0, 0.092)], tip_m, n=6)
    pencil = k.ob("official_pencil")
    S.move(pencil, lambda g: Matrix.Translation((0.03, -0.10 + 0.035 * abs(math.sin((g - f0) * 0.30)), 0.72 + 0.015 * abs(math.sin((g - f0) * 0.30)))) @ Matrix.Rotation(math.radians(65.0), 4, "X"))
    # Chiếc giày thứ hai đặt tách hẳn cạnh bục gỗ trên nền xỉ than để máy chúi vào khe hở đế–mặt xỉ (không chui vào trong bục)
    grounded = _police_boot_prop("ground_boot", metal_rim=True)
    grounded.location = (0.46, -0.26, 0.004)
    grounded.rotation_euler = (0.0, 0.0, 0.12)
    # Đèn mềm ấm chiếu lên đế giày cho rõ vành kim loại
    li = R.area((-0.8, -1.6, 1.3), (0.0, 0.0, 0.6), 90, (1.0, 0.90, 0.76), 1.6)
    li.visible_camera = False


# ================================================================ C13: Giải vô địch — cân đội trước khi kéo trên thảm cao su
def c13(S):
    f_before = S.f("C13", "before")
    # Đoạn 1: vận động viên bước lên cân sàn cạnh trọng tài; đoạn 2: 2 đội 4 người kéo đồng bộ
    pull = lambda g: 0.08 * math.sin((g - f_before) * 0.16) * herm01((g - f_before) / 14.0)
    xs_a = (-1.20, -2.15, -3.10, -4.05)
    xs_b = (1.20, 2.15, 3.10, 4.05)
    ms_a = tug_team(S, tuple(f"ca{i}" for i in range(4)), (CHAMP_A,) * 4, xs_a, side=-1, pull=pull, f0=f_before - 12, f1=S.film[-1] + 20, ground="grip", z_floor=0.012, extra=True, seed0=40)
    ms_b = tug_team(S, tuple(f"cb{i}" for i in range(4)), (CHAMP_B,) * 4, xs_b, side=1, pull=pull, f0=f_before - 12, f1=S.film[-1] + 20, ground="grip", z_floor=0.012, extra=True, seed0=60)
    # Vận động viên đứng trên cân sàn, trọng tài HIỆN ĐẠI (không đội mũ chóp 1908!) đứng lệch trái sau không che sàn đấu
    w_m = moves.stand("waiting", seed=88, at=(-1.8, -3.0, 0.075), yaw=-15, look=(0.4, -2.0, 1.1))
    ref_m = moves.stand("curious", seed=89, at=(-2.95, -2.85, 0.0), yaw=-65, look=(-1.8, -3.0, 1.0))
    S.person("weigh_ath", look=CHAMP_A, seed=88, extra=True, **w_m)
    S.person("weigh_ref", look=CHAMP_REF, seed=89, extra=True, **ref_m)
    S.track("scale_spot", lambda _g: Vector((-1.92, -3.0, 0.85)))
    S.track("match_mid", lambda _g: Vector((0.0, 0.0, 0.82)))
    if S.ghost:
        return
    places.sports_hall(S, kind="contest", people=True)
    # Cân sàn hiện đại chi tiết — cột LED đặt BÊN HÔNG (-2.28) để không che người VĐV!
    st = Q.col("scale_steel", (0.42, 0.44, 0.46), rough=0.32, metal=0.9)
    pad = Q.col("scale_pad", (0.04, 0.05, 0.06), rough=0.55)
    led = Q.col("scale_led", (0.20, 0.92, 0.65), glow=4.0)
    led.cycles.emission_sampling = "NONE"
    k = Q.Kit()
    k.box((0.76, 0.76, 0.065), (-1.8, -3.0, 0.032), st, 0.012)
    k.box((0.68, 0.68, 0.012), (-1.8, -3.0, 0.068), pad, 0.004)
    k.box((0.05, 0.05, 1.12), (-2.30, -3.0, 0.56), st, 0.008)
    k.box((0.36, 0.06, 0.16), (-2.30, -3.0, 1.14), pad, 0.012)
    k.box((0.28, 0.01, 0.08), (-2.30, -3.034, 1.14), led)
    k.ob("floor_scale")
    build_tug_rope(S, ms_a, ms_b, pull, z_world=Z_ROPE + 0.012, r=0.020)


# ================================================================ C19–C20: Đài Loan 1997 — 1.600 người làm đứt dây nylon dày 2 inch
def _taiwan_road(S):
    places.river_path(S, time="morning", bench=False, people=False)
    # Đường kéo co rộng chạy dọc trục X/Y bên bờ sông (lót thảm vạch đường không chữ)
    asph = places.asphalt_mat("tw_asphalt")
    k = Q.Kit()
    k.box((120.0, 10.0, 0.06), (0.0, 0.0, -0.02), asph)
    k.box((120.0, 0.14, 0.004), (0.0, 0.0, 0.012), Q.col("tw_center", (0.80, 0.72, 0.24), rough=0.7))
    # Băng rôn treo xa dọc lan can không chữ
    for i in range(8):
        col = ((0.68, 0.18, 0.14), (0.14, 0.36, 0.58), (0.82, 0.76, 0.62))[i % 3]
        k.box((3.2, 0.04, 0.75), (-18.0 + 5.2 * i, 2.52, 0.72), Q.fabric(f"tw_ban{i % 3}", col, 300))
    k.ob("tw_road")


def _taiwan_crowd(S, pull_fn, snap_f=None):
    """Hai hàng kéo dài gồm người đội mũ trắng, nhìn từ xa / sau lưng."""
    xs_l = tuple(-1.1 - 0.90 * i for i in range(12))
    xs_r = tuple(1.1 + 0.90 * i for i in range(12))
    ms_l = tug_team(S, tuple(f"twl{i}" for i in range(12)), (TW_A,) * 12, xs_l, side=-1, pull=pull_fn, f0=-40, f1=S.film[-1] + 20, ground="grip", z_world=0.74, extra=True, seed0=310)
    ms_r = tug_team(S, tuple(f"twr{i}" for i in range(12)), (TW_B,) * 12, xs_r, side=1, pull=pull_fn, f0=-40, f1=S.film[-1] + 20, ground="grip", z_world=0.74, extra=True, seed0=410)
    # Hàng thứ hai phía sau mờ cho cảm giác hàng trăm người
    for side, s_x in ((-1, xs_l), (1, xs_r)):
        for i in range(0, 12, 2):
            m = moves.extras_cycle("stand", 0.13 * i, at=(s_x[i], 0.92 + 0.35 * (i % 3), 0.0), yaw=90 if side < 0 else -90)
            S.person(f"twb_{side}_{i}", look=TW_A if side < 0 else TW_B, seed=500 + i + (100 if side > 0 else 0), extra=True, **m)
    return ms_l, ms_r


def c19(S):
    f_huge = S.f("C19", "huge")
    pull = lambda g: 0.05 * herm01((g - f_huge + 10.0) / 36.0)
    ms_l, ms_r = _taiwan_crowd(S, pull)
    S.track("rope_run", lambda _g: Vector((0.0, 0.0, 0.74)))
    if S.ghost:
        return
    _taiwan_road(S)
    build_tug_rope(S, ms_l, ms_r, pull, z_world=0.74, r=0.028, tail=18.0, color=(0.82, 0.79, 0.70), name="nylon_rope", ribbon=False)


def c20(S):
    f0, f_tw, f_snap = S.f("C20", 0), S.f("C20", "Taiwan"), S.f("C20", "snapped")
    # Trước khi đứt: căng dần hết cỡ; lúc đứt: hai đám đông giật ngã lùi về hai phía (không máu/thương tích!)
    def pull_fn(g):
        if g < f_snap:
            return 0.04 * math.sin((g - f0) * 0.45) * herm01((g - f0) / 30.0)
        return 0.0
    ms_l, ms_r = _taiwan_crowd(S, pull_fn)
    S.track("snap_mid", lambda _g: Vector((0.0, 0.0, 0.74)))
    if S.ghost:
        return
    _taiwan_road(S)
    # Hai nửa dây nylon 2 inch: trước snap nối khít giữa; sau snap bật văng về hai phía như roi!
    nylon_col = (0.84, 0.81, 0.72)
    def left_pts(g):
        t = max(0.0, (g - f_snap) / FPS)
        gap = 2.8 * (1.0 - math.exp(-t * 6.5)) if g >= f_snap else 0.0
        whip = 0.65 * math.sin(t * 26.0) * math.exp(-t * 2.5) if g >= f_snap else 0.0
        return [Vector((-24.0, 0.0, 0.72)), Vector((-12.0, 0.0, 0.74)), Vector((-4.0 - gap * 0.4, whip * 0.4, 0.74 + whip * 0.25)), Vector((-gap, whip, 0.74 - whip * 0.35))]
    def right_pts(g):
        t = max(0.0, (g - f_snap) / FPS)
        gap = 2.8 * (1.0 - math.exp(-t * 6.5)) if g >= f_snap else 0.0
        whip = -0.65 * math.sin(t * 26.0) * math.exp(-t * 2.5) if g >= f_snap else 0.0
        return [Vector((gap, whip, 0.74 + whip * 0.35)), Vector((4.0 + gap * 0.4, whip * 0.4, 0.74 - whip * 0.25)), Vector((12.0, 0.0, 0.74)), Vector((24.0, 0.0, 0.72))]
    Q.rope(S, left_pts, r=0.028, color=nylon_col, name="nylon_L")
    Q.rope(S, right_pts, r=0.028, color=nylon_col, name="nylon_R")
    # Sợi nylon trắng mảnh bung xoắn cong mềm trước lúc đứt ở điểm giữa
    fib_m = Q.col("nylon_fiber", (0.94, 0.92, 0.86), rough=0.65)
    for i in range(18):
        ang = i * 2.39996
        ln = 0.06 + 0.04 * (i % 3)
        k = Q.Kit().tube([(0.0, 0.0, 0.0), (0.3 * ln * math.cos(ang), 0.3 * ln * math.sin(ang), 0.025), (0.65 * ln * math.cos(ang + 0.3), 0.65 * ln * math.sin(ang + 0.3), 0.045), (ln * math.cos(ang + 0.7), ln * math.sin(ang + 0.7), 0.015)], 0.0014, fib_m, n=4)
        fo = k.ob(f"fiber_{i}")
        def mv(g, i=i, ang=ang):
            fray = herm01((g - f_tw) / max(12.0, f_snap - f_tw))
            pop = max(0.0, (g - f_snap) / FPS)
            s = max(0.001, (0.2 + 1.4 * fray) * (1.0 - min(1.0, pop * 1.8)))
            return Matrix.Translation((0.02 * math.sin(i * 3), 0.03 * math.cos(ang) * fray, 0.74 + 0.03 * math.sin(ang) * fray + pop * 0.4)) @ Matrix.Scale(s, 4)
        S.move(fo, mv, scale=True)
    # Bụi sợi & vài chiếc mũ trắng bay lên khi dây đứt
    _dust_puff(S, lambda _g: Vector((0.0, 0.0, 0.74)), f_snap, n=16, color=(0.90, 0.88, 0.82), name="snap_puff")
    cap_m = Q.col("white_cap", (0.88, 0.87, 0.84), rough=0.7)
    for i in range(8):
        x0 = (-1 if i % 2 == 0 else 1) * (2.5 + 1.4 * (i // 2))
        co = Q.Kit().ball((0, 0, 0), 0.10, cap_m, 10, (1.0, 1.15, 0.55)).ob(f"cap_fly_{i}")
        def cmv(g, x0=x0, i=i):
            t = max(0.0, (g - f_snap) / FPS)
            p = Vector((x0 + (1 if x0 > 0 else -1) * 0.8 * t, 0.2 * math.sin(i), 1.45 + 1.6 * t - 2.6 * t * t))
            return Matrix.Translation(Vector((p.x, p.y, max(0.08, p.z)))) @ Matrix.Rotation(t * 5.0 + i, 4, "X")
        S.move(co, cmv)
