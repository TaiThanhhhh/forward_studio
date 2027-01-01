"""Sân khấu lịch sử & quy mô lớn của phim 'tug': olympic_1908 (C05, C06, C07), championship_hall (C13), taiwan_riverside (C19, C20).

Luật người thật:
- Olympic 1908 (C05–C07): chỉ quay từ sau lưng, rất xa, hoặc bàn tay/đôi giày; KHÔNG lộ mặt, KHÔNG cờ/biển chữ.
- Taiwan 1997 (C19–C20): đám đông nhìn từ xa/sau lưng, băng rôn không chữ, KHÔNG thương tích/máu."""
import math

import body_kit as BK
import bpy
import moves
import numpy as np
import places
import props as Q
import tug_parts as P
from arms_kit import calm
from habit_beast import fingers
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
    P.crumbs(S, lambda g: Vector((1.30 - pull(g), 0.0, 0.03)), f_pulled + 10, n=110, color=(0.20, 0.155, 0.125), way=(-0.6, 0, 0.7), size=(0.004, 0.013))
    _straw_hat(S, f_once - 10, (1.8, -0.35, 0.45))


# ================================================================ C06: Đội Mỹ không đổ lỗi cho tay, họ chỉ xuống đôi giày cảnh sát
def _iron_heels(S, name):
    """Vành sắt gót giày đi theo hai bàn chân của người đang đứng hoặc đang kéo."""
    for q in "RL":
        S.move(P.heel_iron(f"iron_{name}{q}"), lambda g, q=q: S.bone(name, f"foot{q}", g) @ Matrix.Diagonal((1 if q == "R" else -1, 1, 1, 1)), scale=True)


def c06(S):
    f0, f_blamed = S.f("C06", 0), S.f("C06", "blamed")
    usa_m = moves.stand("waiting", seed=201, at=(-0.45, -0.10, 0.0), yaw=165, look=(0.45, 0.55, 0.20))
    usa_m = moves.gesture(usa_m, "flex", f0 + 4, 20, side="R")
    flexed = dict(usa_m["drive"])
    aim = Vector((0.48, 0.44, -0.76)).normalized()                                 # từ vai xuống hai gót ủng của cảnh sát
    here = usa_m["root"](f0).to_3x3().inverted()
    up = lambda g: herm01((g - f_blamed + 12.0) / 14.0)  # noqa: E731
    usa_m = usa_m.but("R", **moves.hand_on(lambda g: Vector((0.06, 0.27, 0.98)) + aim * 0.025 * math.sin(max(0.0, g - f_blamed) * 0.30), "R", had=here @ aim, hap=here @ Vector((-0.70, 0.20, -0.68)), root=usa_m["root"], body=usa_m.pose, w=up, curl=0.95, out=0.5, hold=False))
    for k, (raised, point) in {k: (flexed.get(k), usa_m["drive"][k]) for k in list(usa_m["drive"]) if k[-1] == "R"}.items():
        if raised:                                                                 # gồng bắp tay trước, hạ xuống rồi mới chỉ
            usa_m["drive"][k] = lambda g, a=raised, b=point: b(g) if up(g) > 0 else a(g)
    pol_m = moves.stand("waiting", seed=101, at=(0.62, 0.85, 0.0), yaw=180, look=(0.0, 2.0, 1.0))
    S.person("usa", look=AMERICAN_1908, seed=201, extra=True, **usa_m)
    S.person("pol", look=POLICE_1908, seed=101, **pol_m)
    S.track("heels", lambda g: (S.joint("pol", "ankleR", g) + S.joint("pol", "ankleL", g)) / 2)
    if S.ghost:
        return
    places.olympic_1908(S, people=True)
    _iron_heels(S, "pol")
    fingers(S, "usa", "R", lambda g: {1: 0.95 - 0.92 * up(g), 0: 0.75})              # ngón trỏ duỗi thẳng khi chỉ
    BK.lamp((1.25, 0.10, 0.50), (0.62, 0.85, 0.05), 15, (1.0, 0.92, 0.82), 0.4)
    BK.lamp((0.05, 0.62, 0.22), (0.62, 0.85, 0.03), 3, (0.86, 0.92, 1.0), 0.2)


# ================================================================ C07: trọng tài lật giày lên, gõ bút chì kiểm tra; rồi gót giày đang bấu xuống nền xỉ
def c07(S):
    f0 = S.f("C07", 0)
    top = 0.800
    tap = lambda g: 0.016 * abs(math.sin((g - f0) * 0.26))  # noqa: E731
    pen = lambda g: Vector((-0.134 + 0.030 * herm01((g - f0) / 50.0), -0.110 - tap(g), top + 0.140))  # noqa: E731
    off_m = moves.stand("waiting", seed=302, at=(-0.02, 0.44, 0.0), yaw=0, look=(0.0, -0.10, 0.95))
    off_m = off_m.but("R", **moves.hand_on(pen, "R", had=(0.30, -0.86, -0.42), hap=(0.55, 0.05, -0.83), root=off_m["root"], body=off_m.pose, curl=0.82))
    off_m = off_m.but("L", **moves.hand_on(lambda _g: Vector((0.115, -0.105, top + 0.125)), "L", had=(-0.45, -0.85, -0.25), hap=(-0.20, -0.15, -0.95), root=off_m["root"], body=off_m.pose, curl=0.55))
    S.person("off", look=OFFICIAL_1908, seed=302, **off_m)
    S.track("boot_hand", lambda _g: Vector((0.0, -0.05, top + 0.11)))
    if S.ghost:
        return
    places.olympic_1908(S, people=True)
    wood = Q.grain("crate_wood", (0.16, 0.10, 0.055), (0.34, 0.23, 0.13), scale=8, axis=(0.15, 1, 1), bump=0.45, dist=0.004, rough=0.82)
    nail = Q.col("crate_nail", (0.20, 0.19, 0.18), rough=0.45, metal=0.9)
    k = Q.Kit()
    for h in range(2):                                                             # hai thùng gỗ đóng nan chồng lên nhau
        z0 = h * top / 2
        for i in range(3):
            for y in (-0.24, 0.24):
                k.box((0.66, 0.018, 0.118), (0, y, z0 + 0.066 + i * 0.130), wood, 0.004)
            for x in (-0.325, 0.325):
                k.box((0.018, 0.46, 0.118), (x, 0, z0 + 0.066 + i * 0.130), wood, 0.004)
        for x in (-0.300, 0.300):
            for y in (-0.254, 0.254):
                k.box((0.050, 0.016, top / 2 - 0.004), (x, y, z0 + top / 4), wood, 0.004)
                for i in range(3):
                    k.ball((x, y - 0.009, z0 + 0.066 + i * 0.130), 0.0045, nail, 8, (1, 0.5, 1))
    for i in range(5):
        k.box((0.128, 0.50, 0.018), (-0.268 + i * 0.134, 0, top - 0.009), wood, 0.004)
    k.ob("inspect_crate")
    bt = P.boot("inspected")
    ez = Vector((0.20, 0.98, 0.04)).normalized()                                   # ủng nằm nghiêng trên thùng, cả mặt đế quay về ống kính, mũi về bên phải
    ey = -(Vector((1, 0, 0)) - ez * ez.x).normalized()
    ex = ey.cross(ez)
    bt.matrix_world = Matrix.Translation((0.0, -0.085, top + 0.056)) @ Matrix((ex, ey, ez)).transposed().to_4x4()
    k = Q.Kit().lathe([(0.0, -0.125), (0.0036, -0.125), (0.0036, 0.036), (0.0010, 0.052), (0.0, 0.054)], Q.col("pencil_wood", (0.52, 0.30, 0.05), rough=0.5, coat=0.3), n=6, smooth=False)
    k.lathe([(0.0011, 0.0505), (0.0, 0.0560)], Q.col("pencil_tip", (0.05, 0.05, 0.05), rough=0.6), n=6)
    way = Vector((0.25, 0.45, -0.85)).to_track_quat("Z", "X").to_matrix().to_4x4()
    S.move(k.ob("official_pencil"), lambda g: Matrix.Translation(pen(g) + Vector((0.012, -0.006, -0.030))) @ way)
    BK.lamp((-0.9, -1.2, 1.9), (0.0, 0.0, top + 0.2), 42, (1.0, 0.92, 0.80), 0.9)


def c07_dig(S):
    """Gót sắt của cảnh sát bấu xuống nền xỉ khi cả đội ghì lại."""
    f0, f_pt = S.f("C07", "but"), S.f("C07", "point")
    pull = lambda g: 0.045 * herm01((g - f0) / 60.0)                               # ghì tại chỗ: gót sắt bấu đất, không nhấc chân
    ms = tug_team(S, ("pol0", "pol1", "pol2"), (POLICE_1908,) * 3, (0.0, -1.0, -2.0), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, z_world=ROPE_1908, hero_names={"pol0"}, seed0=100)
    S.track("heel", calm(lambda g: S.joint("pol0", "ankleR", g), n=40))
    if S.ghost:
        return
    places.olympic_1908(S, people=True)
    _iron_heels(S, "pol0")
    Q.rope(S, lambda g: [Vector((-4, 0, ROPE_1908 - 0.1)), *[p for m in reversed(ms) for p in reversed(m.rope(g))], Vector((5, 0, ROPE_1908))], r=0.020, color=(0.50, 0.37, 0.21), name="tug_rope")
    P.crumbs(S, lambda g: S.joint("pol0", "ankleR", g) + Vector((-0.05, 0, -0.085)), f0 + 6, n=60, color=(0.10, 0.075, 0.060), way=(-0.7, 0, 0.8))
    P.crumbs(S, lambda g: S.joint("pol0", "ankleL", g) + Vector((-0.05, 0, -0.085)), f_pt - 10, n=60, color=(0.12, 0.09, 0.070), way=(-0.7, 0, 0.8), seed=5)


# ================================================================ C13: Giải vô địch kéo co hiện đại — phải cân nặng trước khi kéo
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
    led = Q.col("scale_led", (1.0, 0.20, 0.04), glow=5.0)
    P.digits("82.5", led, (-2.392, -3.0345, 1.105), 0.075, "scale_digits")
    k = Q.Kit()
    k.box((0.76, 0.76, 0.065), (-1.8, -3.0, 0.032), st, 0.012)
    k.box((0.68, 0.68, 0.012), (-1.8, -3.0, 0.068), pad, 0.004)
    k.box((0.05, 0.05, 1.12), (-2.30, -3.0, 0.56), st, 0.008)
    k.box((0.36, 0.06, 0.16), (-2.30, -3.0, 1.14), pad, 0.012)
    k.ob("floor_scale")
    build_tug_rope(S, ms_a, ms_b, pull, z_world=Z_ROPE + 0.012, r=0.020)


# ================================================================ C19–C20: Đài Loan 1997 — 1.600 người làm đứt dây nylon dày 2 inch
def _taiwan_road(S):
    """Bãi nhựa rộng dọc bờ sông: dây chạy song song bờ, hàng cây, lan can và mặt nước ở phía sau đoàn người."""
    had = set(bpy.data.objects)
    places.river_path(S, time="morning", bench=False, people=False, oaks=False)
    turn = Q.empty("river_turn", (0.0, 11.0, 0.0))
    turn.rotation_mode = "XYZ"
    turn.rotation_euler = (0, 0, math.pi / 2)
    for ob in set(bpy.data.objects) - had - {turn}:
        if ob.parent is None:
            ob.parent = turn
    places.trees(S, "tw_row", [(-90 + 9.5 * i + 1.5 * math.sin(i * 2.1), 7.2 + math.sin(i * 1.7), 0, 0.85) for i in range(20)], "oak", variants=2)
    line = Q.col("tw_line", (0.70, 0.69, 0.66), rough=0.75)
    k = Q.Kit()
    k.box((230.0, 24.0, 0.08), (0.0, -7.4, -0.028), places.asphalt_mat("tw_asphalt"))
    k.box((230.0, 0.12, 0.003), (0.0, 3.6, 0.0135), line).box((0.10, 5.0, 0.003), (0.0, 0.0, 0.0135), Q.col("tw_mid", (0.70, 0.08, 0.05), rough=0.75))
    for x in range(-108, 109, 6):                                                  # cờ đuôi nheo trên cột dọc bãi
        k.lathe([(0.022, 0), (0.018, 4.6)], Q.col("tw_pole", (0.55, 0.56, 0.57), rough=0.4, metal=0.8), (x, 4.1, 0), n=12)
        c = ((0.62, 0.06, 0.04), (0.05, 0.20, 0.46), (0.86, 0.62, 0.06))[(x // 6) % 3]
        k.grid([[(x + 0.02 + 0.8 * u, 4.1 + 0.07 * math.sin(u * 5 + x), 4.5 - v * (0.62 - 0.50 * u) - 0.25 * u) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 5)], Q.fabric(f"tw_flag{(x // 6) % 3}", c, 300))
    k.ob("tw_road")


def _taiwan_crowd(S, pull_l, pull_r=None):
    """Mỗi bên dây hai hàng người kéo thật, chép dọc dây thành mấy trăm người: đúng một rừng người như ngày 25/10/1997."""
    n, xs = 12, tuple(1.3 + 0.90 * i for i in range(12))
    left, right = tuple(f"twl{i}" for i in range(n)), tuple(f"twr{i}" for i in range(n))
    ms_l = tug_team(S, left, (TW_A,) * n, tuple(-x for x in xs), side=-1, pull=pull_l, f0=-40, f1=S.film[-1] + 20, ground="grip", z_world=0.74, extra=True, seed0=310)
    ms_r = tug_team(S, right, (TW_B,) * n, xs, side=1, pull=pull_r or pull_l, f0=-40, f1=S.film[-1] + 20, ground="grip", z_world=0.74, extra=True, seed0=410)
    if not S.ghost:
        P.crowd_copies(left, -10.8, 8)
        P.crowd_copies(right, 10.8, 8)
    return ms_l, ms_r


def _long_rope(S, side, tip):
    """Nửa dây nylon chạy hết hàng người; tip(g) = danh sách điểm cuối về phía giữa dây."""
    return Q.rope(S, lambda g: [Vector((side * 98.0, 0, 0.70)), Vector((side * 50.0, 0, 0.74)), Vector((side * 20.0, 0, 0.74)), Vector((side * 6.0, 0, 0.74)), Vector((side * 2.6, 0, 0.74)), *tip(g)], r=0.0255, color=(0.74, 0.70, 0.60), name=f"nylon_run{side}")


def c19(S):
    f_huge = S.f("C19", "huge")
    pull = lambda g: 0.05 * herm01((g - f_huge + 10.0) / 36.0)
    _taiwan_crowd(S, pull)
    S.track("rope_run", lambda _g: Vector((0.0, 0.0, 0.74)))
    if S.ghost:
        return
    _taiwan_road(S)
    for sg in (-1, 1):
        _long_rope(S, sg, lambda _g: [Vector((0.0, 0.0, 0.74))])


def _apart(S):
    """Dây đứt: mỗi đội mất điểm tì, loạng choạng lùi về phía mình."""
    f0, f_snap = S.f("C20", 0), S.f("C20", "snapped")
    hold = lambda g: 0.035 * math.sin((g - f0) * 0.30) * (g < f_snap)  # noqa: E731
    back = lambda g: 0.75 * quint01((g - f_snap - 1) / 24.0)  # noqa: E731
    return f_snap, (lambda g: hold(g) + back(g)), (lambda g: hold(g) - back(g)), back


def c20(S):
    f_snap, pull_l, pull_r, back = _apart(S)
    _taiwan_crowd(S, pull_l, pull_r)
    S.track("snap_mid", lambda _g: Vector((0.0, 0.0, 0.74)))
    if S.ghost:
        return
    _taiwan_road(S)

    def tip(g, sg):
        t = max(0.0, (g - f_snap) / FPS)
        gap = 1.9 * (1.0 - math.exp(-t * 7.0))
        w, fall = 0.45 * math.sin(t * 20.0) * math.exp(-t * 3.2), max(0.03, 0.74 - 2.2 * t * t) if t > 0 else 0.74
        b = sg * back(g)
        return [Vector((sg * 1.9 + b, w * 0.2, 0.74 * 0.5 + fall * 0.5 + w * 0.2)), Vector((sg * (0.1 + gap * 0.8) + b, w * 0.7, fall + max(0, w) * 0.5)), Vector((sg * gap * 0.6 + b, w, fall))]
    for sg in (-1, 1):
        _long_rope(S, sg, lambda g, sg=sg: tip(g, sg))


def c20_snap(S):
    """Cận chỗ đứt: dây ba tao to bằng cổ tay, vài sợi bật ra rồi đứt phăng."""
    f_snap, pull_l, pull_r, _back = _apart(S)
    _taiwan_crowd(S, pull_l, pull_r)
    S.track("snap_mid", lambda _g: Vector((0.0, 0.0, 0.74)))
    if S.ghost:
        return
    _taiwan_road(S)
    P.nylon_break(S, 0.74, f_snap)
    for sg in (-1, 1):
        _long_rope(S, sg, lambda _g, sg=sg: [Vector((sg * 1.85, 0.0, 0.74))])
    P.crumbs(S, lambda _g: Vector((0, 0, 0.74)), f_snap, n=90, color=(0.80, 0.78, 0.70), way=(0, -0.2, 0.7), size=(0.0006, 0.0022), speed=2.2)
    BK.lamp((-0.7, -1.0, 1.7), (0, 0, 0.74), 24, (1.0, 0.92, 0.82), 0.5)
