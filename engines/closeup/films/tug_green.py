"""Sân khấu village_green của phim 'tug': C11, C12, C14, C16_green, C17, C18, C21, C22."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from tug_kit import (
    BRO_SIZE,
    BROTHER,
    DAD,
    DADS_LOOK,
    FPS,
    KID_SIZE,
    KIDS_LOOK,
    PRIYA,
    Z_ROPE,
    animate_arrow,
    build_tug_rope,
    force_arrow,
    herm01,
    quint01,
    tug_team,
)

KID_XS = (-1.15, -2.15, -3.15)
DAD_XS = (1.15, 2.20, 3.25)


def _green_fill(S, warm=120):
    li = R.area((-1.0, -4.4, 2.2), (0.0, 0.0, 1.0), warm, (1.0, 0.88, 0.72), 3.4)
    li.visible_camera = False


def _grass_tufts(S, center_fn, f_start, n=18, name="tufts"):
    m = Q.col(f"{name}_mat", (0.14, 0.22, 0.06), rough=0.85)
    for i in range(n):
        ang = i * 2.39996
        sp = 0.45 + 0.55 * ((i * 5) % 9) / 9.0
        vz = 0.55 + 0.55 * ((i * 3) % 7) / 7.0
        ob = Q.Kit().box((0.012, 0.055, 0.008), (0, 0, 0), m, 0.002, (0.3, 0.2, ang)).ob(f"{name}_{i}")
        def mv(g, ang=ang, sp=sp, vz=vz):
            t = max(0.0, (g - f_start) / FPS)
            c = Vector(center_fn(f_start))
            s = max(0.001, 1.0 - t / 0.85) if g >= f_start else 0.001
            p = c + Vector((math.cos(ang) * sp * t, math.sin(ang) * sp * t * 0.45, max(0.01, vz * t - 2.4 * t * t)))
            return Matrix.Translation(p) @ Matrix.Rotation(t * 7.0 + ang, 4, "X") @ Matrix.Scale(s, 4)
        S.move(ob, mv, scale=True)


# ================================================================ C11: Tái đấu trên cỏ — người lớn thắng dễ
def c11(S):
    f0, f_grass = S.f("C11", 0), S.f("C11", "grass")
    # Dây chạy nhanh về phía bố (+x => pull < 0)
    pull = lambda g: -1.35 * quint01((g - f0 - 6.0) / 48.0)
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS, side=-1, pull=pull, f0=f0 - 30, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, faces=("surprise", "fear", "surprise"), hero_names={"priya"}, seed0=10)
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS, side=1, pull=pull, f0=f0 - 30, f1=S.film[-1] + 20, ground="grip", z_floor=0.0, faces=("joy", "focus", "calm"), hero_names={"dad"}, seed0=20)
    S.track("ribbon", lambda g: Vector((-pull(g), 0.0, Z_ROPE)))
    S.track("priya_face", lambda g: Vector((KID_XS[0] - pull(g), 0.0, 0.72)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S)
    build_tug_rope(S, kid_ms, dad_ms, pull, z_world=Z_ROPE)
    _grass_tufts(S, lambda g: Vector((KID_XS[0] - pull(g), 0.0, 0.04)), f_grass - 18, n=16)


# ================================================================ C12: Nặng hơn ép nhiều điểm đế giày chạm đất hơn
def c12(S):
    f_press = S.f("C12", "presses")
    # Đứng cạnh nhau trên bãi cỏ: Priya bên trái, bố bên phải
    pm = moves.stand("relaxed", seed=10, at=(-0.38, 0.0, 0.0), yaw=12, size=KID_SIZE, look=(0.1, -2.0, 0.5), face="curious")
    dm = moves.stand("relaxed", seed=20, at=(0.40, 0.0, 0.0), yaw=-12, look=(-0.1, -2.0, 0.5), face="calm")
    S.person("priya", look=PRIYA, seed=10, size=KID_SIZE, **pm)
    S.person("dad", look=DAD, seed=20, **dm)
    S.track("boots", lambda _g: Vector((0.0, 0.0, 0.08)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S, warm=140)
    # Tấm kính/bản đồ điểm tiếp xúc sáng nằm sát mặt cỏ dưới hai bàn chân
    k = Q.Kit()
    base = Q.col("contact_plate", (0.04, 0.05, 0.06), rough=0.45)
    k.box((1.36, 0.62, 0.014), (0.0, 0.0, 0.008), base, 0.006).ob("contact_plate")
    glow_k = Q.col("dot_kid", (1.0, 0.62, 0.14), glow=4.5)
    glow_d = Q.col("dot_dad", (0.28, 0.88, 1.0), glow=5.5)
    glow_k.cycles.emission_sampling = "NONE"
    glow_d.cycles.emission_sampling = "NONE"
    # Dưới giày bé Priya: ít đốm sáng rời rạc quanh mép đế
    kid_dots = Q.Kit()
    rng = R.rng(12)
    for sx in (-0.065, 0.065):
        for dx, dy, r in ((-0.036, -0.065, 0.014), (0.036, -0.040, 0.013), (-0.030, 0.045, 0.012), (0.034, 0.025, 0.011)):
            kid_dots.lathe([(0.0, 0.0), (r, 0.0), (r, 0.007), (0.0, 0.007)], glow_k, (-0.38 + sx + dx, dy, 0.014), n=14)
    ko = kid_dots.ob("kid_contact")
    # Dưới giày bố to & nặng: hàng chục đốm sáng to hơn, lan rộng và nối vào nhau
    dad_dots = Q.Kit()
    for sx in (-0.095, 0.095):
        for _j in range(20):
            dx = rng.uniform(-0.036, 0.036)
            dy = rng.uniform(-0.115, 0.115)
            r = rng.uniform(0.018, 0.029)
            dad_dots.lathe([(0.0, 0.0), (r, 0.0), (r, 0.007), (0.0, 0.007)], glow_d, (0.40 + sx + dx, dy, 0.014), n=16)
    do = dad_dots.ob("dad_contact")
    for ob in (ko, do):
        S.move(ob, lambda g: Matrix.Translation((0, 0, 0)) @ Matrix.Diagonal((1.0, 1.0, 0.15 + 1.8 * quint01((g - f_press + 6.0) / 28.0), 1.0)), scale=True)


# ================================================================ C14: Chiều tối trên bãi cỏ — Priya đấu anh trai nặng hơn
def c14(S):
    f0, f_same = S.f("C14", 0), S.f("C14", "same")
    pull = lambda g: -0.30 * herm01((g - f0) / 76.0)
    kid_ms = tug_team(S, ("priya",), (PRIYA,), (-1.05,), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, sizes=(KID_SIZE,), faces=("strain",), keys_list=([(f_same - 8, {"look": (0.8, -0.4, 0.72), **moves.mood("curious", 0.9)}, 7)],), seed0=10)
    bro_ms = tug_team(S, ("brother",), (BROTHER,), (1.05,), side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=0.0, sizes=(BRO_SIZE,), faces=("joy",), seed0=30)
    S.track("priya_eyes", lambda g: Vector((-1.05 - pull(g), 0.0, 0.88)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S, warm=150)
    build_tug_rope(S, kid_ms, bro_ms, pull, z_world=Z_ROPE)


# ================================================================ C16_green: Priya đột ngột nới nhẹ dây, anh trai bật ngửa và trượt
def c16_green(S):
    f0, f_eases, f_lurch, f_slips = S.f("C16", 0), S.f("C16", "eases"), S.f("C16", "lurches"), S.f("C16", "slips")
    # Trước khi nới: anh trai kéo dần về +x; sau khi nới & trượt: giày anh trai bung trượt về -x!
    pull = lambda g: -0.18 * herm01((g - f0) / max(10.0, f_eases - f0)) + 0.82 * quint01((g - f_lurch + 2.0) / 36.0)
    sag = lambda g: 0.34 * herm01((g - f_eases) / 9.0) * (1.0 - herm01((g - f_slips + 4.0) / 14.0))
    kid_ms = tug_team(S, ("priya",), (PRIYA,), (-1.05,), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=0.0, sizes=(KID_SIZE,), faces=("focus",), keys_list=([(f_eases, moves.mood("joy", 0.7), 5)],), seed0=10)
    bro_ms = tug_team(S, ("brother",), (BROTHER,), (1.05,), side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, sizes=(BRO_SIZE,), faces=("joy",), keys_list=([(f_lurch - 2, moves.mood("surprise", 1.0), 4), (f_slips, moves.mood("fear", 0.9), 5)],), seed0=30)
    S.track("bro_feet", lambda g: Vector((1.05 - pull(g), 0.0, 0.10)))
    S.track("pair", lambda g: Vector((-pull(g), 0.0, 0.72)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S)
    build_tug_rope(S, kid_ms, bro_ms, pull, z_world=Z_ROPE, sag_fn=sag)
    _grass_tufts(S, lambda g: Vector((1.05 - pull(g), 0.0, 0.04)), f_slips - 4, n=18)


# ================================================================ C17: Canh sai nhịp — Priya tự trượt trước, hai anh em bật cười
def c17(S):
    f0, f_slip = S.f("C17", 0), S.f("C17", "slip")
    pull = lambda g: -0.92 * quint01((g - f_slip + 12.0) / 34.0)
    kid_ms = tug_team(S, ("priya",), (PRIYA,), (-1.05,), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, sizes=(KID_SIZE,), faces=("strain",), keys_list=([(f_slip - 2, moves.mood("surprise", 1.0), 4), (f_slip + 18, moves.mood("joy", 0.9), 7)],), seed0=10)
    bro_ms = tug_team(S, ("brother",), (BROTHER,), (1.05,), side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=0.0, sizes=(BRO_SIZE,), faces=("focus",), keys_list=([(f_slip + 12, moves.mood("joy", 0.95), 7)],), seed0=30)
    S.track("mid", lambda g: Vector((-pull(g) * 0.4, 0.0, 0.72)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S)
    build_tug_rope(S, kid_ms, bro_ms, pull, z_world=Z_ROPE)
    _grass_tufts(S, lambda g: Vector((-1.05 - pull(g), 0.0, 0.04)), f_slip, n=14)


# ================================================================ C18: Đáp án — không phải kéo dây mà là ĐẠP ĐẤT
def c18(S):
    f0, f_push = S.f("C18", 0), S.f("C18", "pushing")
    pull = lambda g: 0.14 * quint01((g - f_push) / 36.0)
    kid_ms = tug_team(S, ("priya",), (PRIYA,), (-1.05,), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=0.0, sizes=(KID_SIZE,), faces=("curious",), keys_list=([(f_push - 8, moves.mood("relief", 0.7), 6), (f_push + 6, moves.mood("joy", 0.8), 7)],), seed0=10)
    bro_ms = tug_team(S, ("brother",), (BROTHER,), (1.05,), side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, sizes=(BRO_SIZE,), faces=("focus",), seed0=30)
    S.track("priya", lambda g: Vector((-1.05 - pull(g), 0.0, 0.76)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S, warm=150)
    build_tug_rope(S, kid_ms, bro_ms, pull, z_world=Z_ROPE)
    # Hai mũi tên phản lực: chân đạp xuống-tới (+x, -z) / đất đẩy ngược lên-lùi (-x, +z)
    a_down = force_arrow("push_ground", color=(1.0, 0.56, 0.12), glow=5.5, shaft_r=0.020, head_r=0.056, head_l=0.14)
    a_up = force_arrow("ground_back", color=(0.24, 0.90, 0.72), glow=6.0, shaft_r=0.022, head_r=0.060, head_l=0.15)
    len_fn = lambda g: 0.92 * quint01((g - f_push + 4.0) / 18.0)
    animate_arrow(S, a_down, lambda g: Vector((-0.94 - pull(g), -0.18, 0.24)), lambda _g: Vector((0.88, 0.0, -0.47)), len_fn)
    animate_arrow(S, a_up, lambda g: Vector((-0.90 - pull(g), -0.18, 0.04)), lambda _g: Vector((-0.88, 0.0, 0.47)), len_fn)


# ================================================================ C21: Không bao giờ quấn dây quanh tay
def c21(S):
    f_wrap = S.f("C21", "wrap")
    # Bố quỳ cạnh bạn nhỏ của Priya, hai tay đặt đúng vào đoạn dây phía trước (y <= -0.24, khuỷu hướng trước)
    meet_k = lambda _g: Vector((-0.14, -0.28, 0.62))
    meet_d = lambda _g: Vector((0.08, -0.28, 0.62))
    dad_m = moves.stand("curious", seed=20, pose="KNEEL", at=(0.30, 0.0, 0.0), yaw=-28, look=(-0.10, -0.28, 0.62), face="focus")
    dad_m = dad_m.but("R", **moves.hand_on(meet_d, "R", root=dad_m["root"], had=(-0.35, -0.85, -0.15), hap=(0.0, 0.0, -1.0), curl=0.75, body=dad_m.pose, down=(0.2, -0.85, -0.45), out=0.45))
    kid_m = moves.stand("curious", seed=12, at=(-0.32, 0.0, 0.0), yaw=28, size=KID_SIZE, look=(0.08, -0.28, 0.62), face="curious")
    kid_m = kid_m.but("R", **moves.hand_on(meet_k, "R", root=kid_m["root"], had=(0.35, -0.85, -0.10), hap=(0.0, 0.0, -1.0), curl=0.85, body=kid_m.pose, down=(0.2, -0.85, -0.45), out=0.45))
    S.person("dad", look=DAD, seed=20, **dad_m)
    S.person("kid2", look=KIDS_LOOK[1], seed=12, size=KID_SIZE, **kid_m)
    S.track("hands", lambda g: S.joint("kid2", "handR", g).lerp(S.joint("dad", "handR", g), 0.5))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S, warm=150)
    # Đoạn dây thực sự bám đúng khớp bàn tay S.joint của CẢ hai người (không trôi, không cắt ngang thân!)
    def hand_rope(g):
        pk = S.joint("kid2", "handR", g)
        pd = S.joint("dad", "handR", g)
        return [pk + Vector((-0.55, -0.08, -0.12)), pk + Vector((-0.18, -0.02, -0.03)), pk, pd, pd + Vector((0.18, 0.02, -0.03)), pd + Vector((0.55, 0.06, -0.12))]
    Q.rope(S, hand_rope, r=0.019, color=(0.56, 0.41, 0.22), name="safe_rope")
    # Vòng dây cảnh báo đỏ mờ tan đi khi bố nhắc không quấn tay
    loop_m = Q.col("warn_loop", (0.85, 0.14, 0.10), rough=0.4, glow=2.8)
    loop_m.cycles.emission_sampling = "NONE"
    k = Q.Kit()
    k.tube([(0.044 * math.cos(a), 0.044 * math.sin(a), 0.0) for a in np.linspace(0, math.tau, 24)], 0.006, loop_m, n=6)
    lo = k.ob("warn_ring")
    S.move(lo, lambda g: Matrix.Translation(S.joint("kid2", "handR", g)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(1.0 + 0.3 * herm01((g - f_wrap) / 14.0), 4), scale=True)
    S.value(lo, "hide_render", lambda g: g > f_wrap + 22)


# ================================================================ C22: Kiểm tra đế giày, ngả người ra sau, đạp bằng chân
def c22(S):
    f0, f_lean, f_push = S.f("C22", 0), S.f("C22", "lean"), S.f("C22", "push")
    pull = lambda g: 0.92 * quint01((g - f_push + 6.0) / 48.0)
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS, side=-1, pull=pull, f0=f_lean - 18, f1=S.film[-1] + 20, ground="grip", z_floor=0.0, faces=("focus", "strain", "strain"), hero_names={"priya"}, seed0=10)
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS, side=1, pull=pull, f0=f_lean - 18, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, faces=("calm", "focus", "surprise"), keys_list=([(f_push, moves.mood("surprise", 0.95), 5)], (), ()), hero_names={"dad"}, seed0=20)
    S.track("priya_boot", lambda g: Vector((KID_XS[0] - pull(g) + 0.14, 0.0, 0.08)))
    S.track("kids_line", lambda g: Vector((-2.15 - pull(g), 0.0, 0.65)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S, warm=140)
    build_tug_rope(S, kid_ms, dad_ms, pull, z_world=Z_ROPE)
    _grass_tufts(S, lambda g: Vector((KID_XS[0] - pull(g), 0.0, 0.03)), f0 + 16, n=16, name="mud_crumbs")
