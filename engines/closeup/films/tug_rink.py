"""Sân khấu winter_rink của phim 'tug': C01, C02, C03, C04, C10, C23 (vòng lặp nối C23 -> C01)."""
import math

import moves
import numpy as np
import places
import props as Q
import tug_parts as P
from mathutils import Vector
from tug_kit import (
    DADS_LOOK,
    KID_SIZE,
    KIDS_LOOK,
    SOLE,
    Z_ROPE,
    animate_arrow,
    build_tug_rope,
    force_arrow,
    herm01,
    puff_frost,
    quint01,
    rink_warm_fill,
    rubber_mat,
    tug_team,
)

MAT_Z = 0.025
KID_XS = (-1.15, -2.15, -3.15)
DAD_XS = (1.15, 2.20, 3.25)


def _setup_rink(S):
    places.ice_rink(S, style="fair", people=7)
    rubber_mat(x0=-7.5, x1=-0.30, half_y=1.15, thick=MAT_Z)
    rink_warm_fill(S)


def _add_fair_spectators(S):
    """Vài người nền đứng xem bên kia hàng rào hội chợ (xa >= 4.8m để không bao giờ chắn cận cảnh)."""
    coats = (
        {"build": "man", "skin": "#c89572", "hair": "#2c1e15", "top": "parka:#4e5c45", "bottom": "jeans:#2b3d57", "shoes": "boots:#2e2017", "hat": "beanie:#6e3128"},
        {"build": "woman", "skin": "#d6a482", "hair": "#3a2518", "top": "coat:#6e2d2c", "bottom": "slim:#24262b", "shoes": "boots:#221c18"},
        {"build": "man", "skin": "#8a5a3c", "hair": "#140e0a", "top": "puffer:#2f4a62", "bottom": "trousers:#2d2f34", "shoes": "boots:#2a1d14", "hat": "cap:#3a3e44"},
        {"build": "woman", "skin": "#b6805f", "hair": "#1a120d", "top": "parka:#9b7032", "bottom": "jeans:#2a3e58", "shoes": "boots:#35261c"},
    )
    spots = ((-4.8, 5.2, 20), (-2.4, 5.8, 8), (0.2, 6.0, -5), (2.8, 5.7, -14), (5.0, 5.1, -24))
    for i, (x, y, yaw) in enumerate(spots):
        m = moves.extras_cycle("cheer" if i % 2 == 0 else "watch", 0.17 * i, at=(x, y, 0.0), yaw=yaw)
        S.person(f"fan{i}", look=coats[i % len(coats)], seed=50 + i, extra=True, **m)


# ================================================================ C01: Ba ông bố trên băng bắt đầu trượt về phía 3 đứa trẻ
def c01(S):
    f0, f_lose = S.f("C01", 0), S.f("C01", "lose")
    pull = lambda g: 0.06 * herm01((g - f0) / 48.0) + 0.56 * quint01((g - f_lose + 4.0) / 38.0)
    dad_keys = ([(f_lose - 14, moves.mood("joy", 0.8), 6), (f_lose + 2, moves.mood("surprise", 1.0), 5)], (), ())
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS, side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=MAT_Z, faces=("strain", "strain", "focus"), hero_names={"priya"}, seed0=10)
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS, side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, faces=("joy", "focus", "focus"), keys_list=dad_keys, hero_names={"dad"}, seed0=20)
    S.track("mid", lambda g: Vector((-pull(g), 0.0, Z_ROPE)))
    S.track("kid_gloves", lambda g: kid_ms[0].rope(g)[0])
    S.track("dad_gloves", lambda g: dad_ms[0].rope(g)[0])
    S.track("dad_feet", lambda g: Vector((DAD_XS[0] - pull(g), 0.0, 0.08)))
    if S.ghost:
        return
    _setup_rink(S)
    _add_fair_spectators(S)
    build_tug_rope(S, kid_ms, dad_ms, pull, z_world=Z_ROPE)
    puff_frost(S, lambda g: Vector((DAD_XS[0] - pull(g), 0.05, 0.03)), f_lose, n=14, name="skid_ice")


# ================================================================ C02: Tua lại 10 giây trước khi kéo (3 VS 3)
def c02(S):
    f0, f_kids = S.f("C02", 0), S.f("C02", "three", nth=2)
    # Đội bố đứng tự tin, chưa kéo căng
    dad_ms = []
    for i, (nm, lk, x0) in enumerate(zip(("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS)):
        m = moves.stand("waiting", seed=20 + i, at=(x0, 0.16, 0.0), yaw=-90, look=(-1.5, -2.5, 1.1), face="joy" if i == 0 else "calm")
        if i == 0:
            m = moves.gesture(m, "flex", f0 + 2, 36, side="L")
        elif i == 1:
            m = moves.gesture(m, "rub", f0 + 10, 42)
        else:
            m = moves.gesture(m, "hip", f0 + 8, 50)
        S.person(nm, look=lk, seed=20 + i, extra=(nm != "dad"), **m)
        dad_ms.append(m)
    # Đội trẻ con trên thảm cao su: nghiêm túc, tập trung
    kid_ms = []
    for i, (nm, lk, x0) in enumerate(zip(("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS)):
        m = moves.stand("curious", seed=10 + i, at=(x0, 0.14, MAT_Z), yaw=90, size=KID_SIZE, look=(1.2, -1.8, 0.9), face="focus" if i == 0 else "curious")
        if i == 0:
            m = moves.gesture(m, "rub", f_kids - 8, 38)
        S.person(nm, look=lk, seed=10 + i, size=KID_SIZE, extra=(nm != "priya"), **m)
        kid_ms.append(m)
    S.track("dad_row", lambda g: Vector((2.1, 0.0, 1.25)))
    S.track("kid_row", lambda g: Vector((-2.0, 0.0, 0.85)))
    if S.ghost:
        return
    _setup_rink(S)
    _add_fair_spectators(S)
    # Dây nằm chùng nhẹ trên mặt đất giữa hai đội trước khi bắt đầu
    def slack_pts(_g):
        xs = np.linspace(-4.2, 4.2, 24)
        return [Vector((float(x), -0.18, 0.028 if x < -0.30 else 0.020)) for x in xs]
    Q.rope(S, slack_pts, r=0.019, color=(0.56, 0.41, 0.22), name="c02_rope")
    k = Q.Kit()
    k.lathe([(0.020, -0.022), (0.025, 0.0), (0.020, 0.022)], Q.fabric("tug_ribbon", (0.68, 0.06, 0.04), 300), (0.0, -0.18, 0.025), "X", 20).ob("c02_ribbon")


# ================================================================ C03: Dây kéo hai đội bằng nhau (2 mũi tên cùng độ dài)
def c03(S):
    f0, f_pulls, f_eq = S.f("C03", 0), S.f("C03", "pulls"), S.f("C03", "equally")
    tight = lambda g: herm01((g - f0 - 6.0) / 18.0)
    sag = lambda g: 0.24 * (1.0 - tight(g))
    pull = lambda g: 0.015 * math.sin((g - f0) * 0.22) * tight(g)
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS, side=-1, pull=pull, f0=f0 + 4, f1=S.film[-1] + 20, ground="grip", z_floor=MAT_Z, hero_names={"priya"}, seed0=10)
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS, side=1, pull=pull, f0=f0 + 4, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, hero_names={"dad"}, seed0=20)
    S.track("ribbon", lambda g: Vector((-pull(g), 0.0, Z_ROPE - sag(g))))
    if S.ghost:
        return
    _setup_rink(S)
    _add_fair_spectators(S)
    build_tug_rope(S, kid_ms, dad_ms, pull, z_world=Z_ROPE, sag_fn=sag)
    puff_frost(S, lambda _g: Vector((0.0, 0.0, Z_ROPE)), f0 + 14, n=16, name="rope_frost")
    # Hai mũi tên lực bằng hệt nhau hướng ra hai đội từ dải ruy băng đỏ
    arr_l = force_arrow("force_left", color=(1.0, 0.68, 0.14))
    arr_r = force_arrow("force_right", color=(0.24, 0.78, 1.0))
    grow = lambda g: 0.85 * quint01((g - f_pulls) / max(12.0, f_eq - f_pulls))
    animate_arrow(S, arr_l, lambda g: Vector((-pull(g) - 0.06, -0.05, Z_ROPE + 0.14)), lambda _g: Vector((-1.0, 0.0, 0.0)), grow)
    animate_arrow(S, arr_r, lambda g: Vector((-pull(g) + 0.06, -0.05, Z_ROPE + 0.14)), lambda _g: Vector((1.0, 0.0, 0.0)), grow)


# ================================================================ C04: Không phải do tay khoẻ — vậy là gì?
def c04(S):
    f0, f_what = S.f("C04", 0), S.f("C04", "what")
    pull = lambda g: 0.22 * herm01((g - f0) / 74.0)
    priya_keys = ([(f_what - 2, {"look": (1.5, -0.2, 0.18), **moves.mood("curious", 0.9)}, 8)], (), ())
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS, side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=MAT_Z, faces=("curious", "strain", "focus"), keys_list=priya_keys, hero_names={"priya"}, seed0=10)
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS, side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, faces=("strain", "strain", "strain"), hero_names={"dad"}, seed0=20)
    S.track("dad_arm", lambda g: Vector((DAD_XS[0] - pull(g) - 0.18, 0.0, 0.98)))
    if S.ghost:
        return
    _setup_rink(S)
    _add_fair_spectators(S)
    build_tug_rope(S, kid_ms, dad_ms, pull, z_world=Z_ROPE)


def c08_feet(S):
    """C08, mở đầu: giày bố trượt trên mặt băng, cận đế giày."""
    f0 = S.f("C08", 0)
    pull = lambda g: 0.05 + 0.34 * herm01((g - f0 + 4) / 44.0)  # noqa: E731
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, DAD_XS, side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, hero_names={"dad"}, seed0=20)
    S.track("shoe", lambda g: S.joint("dad", "ankleR", g) + Vector((-0.04, 0, -0.03)))
    if S.ghost:
        return
    _setup_rink(S)
    build_tug_rope(S, [], dad_ms, pull, z_world=Z_ROPE, tail=3.0)
    P.crumbs(S, lambda g: S.joint("dad", "ankleR", g) + Vector((-0.10, 0, -0.095)), f0 + 4, n=70, color=(0.80, 0.86, 0.92), way=(-0.8, -0.1, 0.45), size=(0.0010, 0.0035), speed=0.9)


# ================================================================ C10: Người lớn trên băng trượt thẳng về phía trẻ con
def c10(S):
    f0, f_slide = S.f("C10", 0), S.f("C10", "slide")
    pull = lambda g: 0.10 + 1.48 * quint01((g - f0) / 118.0)
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, (-1.25, -2.25, -3.25), side=-1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="grip", z_floor=MAT_Z, faces=("joy", "joy", "focus"), hero_names={"priya"}, seed0=10)
    dad_ms = tug_team(S, ("dad", "dad2", "dad3"), DADS_LOOK, (1.25, 2.30, 3.35), side=1, pull=pull, f0=f0 - 40, f1=S.film[-1] + 20, ground="ice", z_floor=0.0, faces=("surprise", "fear", "surprise"), hero_names={"dad"}, seed0=20)
    S.track("dads_slide", lambda g: Vector((1.25 - pull(g), 0.0, 1.0)))
    S.track("priya_win", lambda g: Vector((-1.25 - pull(g), 0.0, 0.85)))
    if S.ghost:
        return
    _setup_rink(S)
    _add_fair_spectators(S)
    build_tug_rope(S, kid_ms, dad_ms, pull, z_world=Z_ROPE)
    puff_frost(S, lambda g: Vector((1.25 - pull(g), 0.0, 0.04)), f_slide, n=18, name="slide_ice")


# ================================================================ C23: Bố gồng tay chụp ảnh rồi bước ra băng — nối lại cảnh đầu (Loop)
def c23(S):
    f0, f_but = S.f("C23", 0), S.f("C23", "but")
    # Phần đầu: bố đứng gồng bắp tay cười khoe trước khi kéo
    pull_end = lambda g: 0.08 * herm01((g - f_but) / 50.0)
    dad_flex = moves.stand("relaxed", seed=20, at=(DAD_XS[0], 0.34, 0.0), yaw=-90, look=(-1.5, -2.5, 1.25), face="joy")
    dad_flex = moves.gesture(dad_flex, "flex", f0 + 2, 40, side="L")
    dad_tug = moves.tug(lambda g: -pull_end(g), f0=f_but - 10, f1=S.film[-1] + 20, ground="ice", phase=0.11, z=Z_ROPE - SOLE, at=(DAD_XS[0], 0.0, 0.0), yaw=-90, sole=SOLE, face="surprise")
    S.person("dad", look=DADS_LOOK[0], seed=20, **moves.blend(dad_flex, dad_tug, f_but - 1, f_but))
    dad_ms = [dad_tug]
    for i in (1, 2):
        m = moves.tug(lambda g: -pull_end(g), f0=f_but - 10, f1=S.film[-1] + 20, ground="ice", phase=0.11 + 0.27 * i, z=Z_ROPE - SOLE, at=(DAD_XS[i], 0.0, 0.0), yaw=-90, sole=SOLE, face="focus")
        S.person(f"dad{i + 1}", look=DADS_LOOK[i], seed=20 + i, extra=True, **m)
        dad_ms.append(m)
    kid_ms = tug_team(S, ("priya", "kid2", "kid3"), KIDS_LOOK, KID_XS, side=-1, pull=pull_end, f0=f_but - 10, f1=S.film[-1] + 20, ground="grip", z_floor=MAT_Z, faces=("joy", "strain", "focus"), hero_names={"priya"}, seed0=10)
    S.track("dad_gloves", lambda g: dad_ms[0].rope(g)[0])
    S.track("kid_gloves", lambda g: kid_ms[0].rope(g)[0])
    if S.ghost:
        return
    _setup_rink(S)
    _add_fair_spectators(S)
    build_tug_rope(S, kid_ms, dad_ms, pull_end, z_world=Z_ROPE)
