"""Sân khấu village_green của phim 'tug': C11, C12, C14, C16_green, C17, C18, C21, C22."""
import math

import body_kit as BK
import moves
import numpy as np
import places
import props as Q
import rig as R
import tug_parts as P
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
    bro_ms = tug_team(S, ("brother",), (BROTHER,), (1.05,), side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, sizes=(BRO_SIZE,), faces=("joy",), keys_list=([(f_lurch - 2, moves.mood("surprise", 1.0), 4), (f_slips, moves.mood("fear", 0.9), 5)],), seed0=30, slip=f_slips - 6)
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
    kid_ms = tug_team(S, ("priya",), (PRIYA,), (-1.05,), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, sizes=(KID_SIZE,), faces=("strain",), keys_list=([(f_slip - 2, moves.mood("surprise", 1.0), 4), (f_slip + 18, moves.mood("joy", 0.9), 7)],), seed0=10, slip=f_slip - 2)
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
    a_down = force_arrow("push_ground", color=(1.0, 0.56, 0.12))
    a_up = force_arrow("ground_back", color=(0.24, 0.90, 0.72))
    len_fn = lambda g: 0.66 * quint01((g - f_push + 4.0) / 18.0)
    animate_arrow(S, a_down, lambda g: Vector((-1.32 - pull(g), -0.20, 0.44)), lambda _g: Vector((0.88, 0.0, -0.47)), len_fn)
    animate_arrow(S, a_up, lambda g: Vector((-0.70 - pull(g), -0.26, 0.20)), lambda _g: Vector((-0.88, 0.0, 0.47)), len_fn)


# ================================================================ C21: Không bao giờ quấn dây quanh tay
def c21(S):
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
    # Dây quấn mấy vòng quanh lòng bàn tay cậu bé (việc không được làm), bố giữ dây cho các vòng tuột dần ra tới khi dây chỉ còn nằm trong nắm tay
    f_off = S.f("C21", "around")
    turns = lambda g: 2.6 * (1.0 - herm01((g - f_off - 4) / 26.0))  # noqa: E731

    def hand_rope(g):
        pk, pd, n = S.joint("kid2", "handR", g), S.joint("dad", "handR", g), turns(g)
        had = Vector((0.35, -0.85, -0.10)).normalized()
        e1 = had.cross(Vector((0, 0, 1))).normalized()
        e2 = e1.cross(had).normalized()
        loose = 1.0 + 0.55 * herm01((g - f_off + 6) / 20.0)
        coil = []
        for u in np.linspace(0, 1, 40):
            a, k = math.pi * 1.5 + math.tau * n * u, min(1.0, n)
            coil.append(pk + (e1 * 0.043 * math.cos(a) + e2 * 0.034 * math.sin(a)) * k * loose + had * (-0.020 + 0.020 * n * u) * k)
        return [pk + Vector((-0.55, -0.08, -0.16)), pk + Vector((-0.20, -0.02, -0.05)), *coil, pk.lerp(pd, 0.5) + Vector((0, 0, -0.02 * loose)), pd, pd + Vector((0.18, 0.02, -0.03)), pd + Vector((0.55, 0.06, -0.12))]
    Q.rope(S, hand_rope, r=0.0115, color=(0.56, 0.41, 0.22), name="safe_rope")


# ================================================================ C22: Kiểm tra đế giày, ngả người ra sau, đạp bằng chân
def c22_sole(S):
    """Priya co một chân ra sau, ngoái xem đế ủng; đất dính rơi xuống."""
    f0 = S.f("C22", 0)
    up = lambda g: herm01((g - f0 + 10) / 16.0)  # noqa: E731
    pm = moves.stand("curious", seed=10, at=(0.0, 0.0, 0.0), yaw=90, size=KID_SIZE, look=(-0.55, 0.25, 0.42), face="focus")
    flat = moves.plant("R", -0.115, 0.02, -4)
    lift = {"ftR": Vector((-0.125, 0.33, 0.47)), "ftrR": moves.euler(moves.rot(74, -4))}
    pm = pm.but("ftR", "ftrR", "mtpR", **{k: (lambda g, k=k: (1.0, [a + (b - a) * up(g) for a, b in zip(flat[k], lift[k], strict=True)])) for k in lift})
    S.person("priya", look=PRIYA, seed=10, size=KID_SIZE, **pm)
    S.track("sole", lambda _g: Vector((-0.27, -0.09, 0.36)))
    if S.ghost:
        return
    places.village_green(S, time="winter", people=True, stalls=True)
    _green_fill(S, warm=140)
    BK.lamp((-1.3, -0.9, 0.9), (-0.25, -0.09, 0.34), 16, (1.0, 0.92, 0.82), 0.4)
    P.crumbs(S, lambda g: S.joint("priya", "ankleR", g) + Vector((-0.05, 0.0, 0.0)), f0 + 8, n=60, color=(0.10, 0.065, 0.040), way=(-0.25, 0, 0.1), size=(0.0015, 0.005), speed=0.5)


def c22(S):
    f_lean, f_push = S.f("C22", "lean"), S.f("C22", "push")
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
