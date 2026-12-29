"""Các sân khấu phòng thí nghiệm đi bộ (sport_lab) của phim `arms`:
- lab_still (C04): tay giữ cứng sát sườn trên máy chạy, mặt nạ VO2, 2 cột năng lượng (+12%).
- lab_wrong (C05): vung tay cùng bên (chân trái với tay trái!), nghiên cứu viên cười chỉ cách làm.
- lab_cost26 (C06): ba cột năng lượng (+12%, +26%), cận giày xoắn trên băng chạy.
- shoulder_free (C13a): nhìn xuyên khớp vai Theo ("almost free").
- passive_ramp (C13b): mô hình người đi bộ thụ động không động cơ bước xuống dốc tự vung tay!"""
import math

import moves
import numpy as np
import places
import props as Q
from arms_kit import (
    RESEARCHER, THEO_LAB, VOLUNTEER,
    bone_pt, breath_mask, energy_columns, ground_point, metabolic_cart, ramp, same_side_arms,
    shoe_torque_arc, stiff_arms,
)
from mathutils import Matrix, Vector


def _lab_crew(S, demo=False, smile_at=None, seat_look=(0.0, -2.0, 1.0)):
    """Nhân viên nghiên cứu đứng quan sát / minh hoạ vung tay ngược, cùng tình nguyện viên ngồi ghế chờ."""
    f0 = S.film[0]
    res_pose = {**moves.STAND_RELAXED, "look": (0.2, -1.6, 1.45)}
    res_m = moves.stand("relaxed", seed=12, at=(1.72, 1.18, 0.0), yaw=-48.0, pose="STAND_RELAXED")
    if demo:
        # Chị nghiên cứu cười minh hoạ vung tay ngược/cùng bên bằng hai tay của mình
        def res_arms(f, _s, c, _ph):
            ph = (f - f0) * 0.22
            out = {}
            for q, sg in (("R", -1), ("L", 1)):
                w = sg * math.cos(ph)
                out |= moves.arm_fk(c, q, flex=8.0 + 28.0 * w, abd=12.0, elbow=24.0, inward=16.0, pro=25.0, wrist=4.0)
                out[f"curl{q}"] = 0.35
            return out
        from arms_kit import custom_arms
        res_m = custom_arms(res_m, res_arms)
    S.person("researcher", look=RESEARCHER, seed=12,
             keys=[
                 (f0, {"look": (-0.9, -1.4, 1.4), **moves.mood("joy" if demo else "focus", 0.7)}, 6),
                 *([(smile_at, {**moves.mood("joy", 0.85)}, 7)] if smile_at is not None else []),
             ], **res_m)

    # Tình nguyện viên ngồi trên ghế dài bên phải phía sau (không chắn máy chạy)
    sit = {**moves.seat_pose(0.45), "look": seat_look}
    vol_m = moves.Move(sit, {}, lambda _f: Matrix.Translation((2.35, -0.35, 0.0)) @ Matrix.Rotation(math.radians(-115.0), 4, "Z"))
    S.person("volunteer", look=VOLUNTEER, extra=True, seed=15, **vol_m)
    del res_pose


def _lab_bench():
    """Ghế băng gỗ/thép nhỏ đặt đúng dưới volunteer tại (2.35, -0.35)."""
    k = Q.Kit()
    wood = Q.col("bench_oak", (0.50, 0.35, 0.20), rough=0.48)
    steel = Q.col("bench_steel", (0.14, 0.15, 0.17), rough=0.38, metal=0.8)
    bx, by = 2.35, -0.35
    k.box((0.46, 1.35, 0.045), (bx, by, 0.425), wood, 0.008)
    for sy in (-0.52, 0.52):
        k.box((0.40, 0.05, 0.405), (bx, by + sy, 0.202), steel, 0.005)
    k.ob("lab_bench")


# ================================================================ C04: tay bó cứng + mặt nạ + 2 cột năng lượng
def lab_still(S):
    f0, f_12, f1 = S.f("C04", 0), S.f("C04", "twelve"), S.f("C04", 1)
    top = 0.185
    tm_m = moves.treadmill(1.38, frm=(0.0, 0.0, top), at_f=f0, arms="hold", seed=1)
    theo_m = stiff_arms(tm_m, curl=0.85, abd=6.0)

    S.person("theo", look=THEO_LAB, seed=1,
             keys=[
                 (f0, {"look": (0.0, -6.0, 1.5), **moves.mood("focus", 0.7)}, 6),
                 (f_12 - 8, {"look": (0.0, -5.0, 1.45), **moves.mood("strain", 0.6)}, 8),
                 (f1, {"look": (0.0, -5.0, 1.45), **moves.mood("strain", 0.75)}, 6),
             ], **theo_m)
    S.track("theo", lambda g: bone_pt(S, "theo", "chest", "chest", g))
    S.track("theo_head", lambda g: bone_pt(S, "theo", "head", "head", g, (0, -0.05, 0.04)))
    _lab_crew(S, demo=False)

    if S.ghost:
        return
    ns = places.sport_lab(S, time="day", treadmill="center", people=False)
    ns.treadmill.run(S, tm_m.belt)
    metabolic_cart((-0.95, -0.18, 0.0), yaw=28.0)
    breath_mask(S, "theo")
    energy_columns(S, base_at=(0.76, 0.08, 0.02), heights=(1.00, 1.12), starts=(f0 + 4, f_12 - 4),
                   colors=[(0.18, 0.76, 0.92), (0.98, 0.58, 0.16)])
    _lab_bench()


# ================================================================ C05: vung tay cùng bên (sai cách!)
def lab_wrong(S):
    f0, f_left, f_leg = S.f("C05", 0), S.f("C05", "left"), S.f("C05", "leg")
    top = 0.185
    tm_m = moves.treadmill(1.36, frm=(0.0, 0.0, top), at_f=f0, arms="hold", seed=3)
    theo_m = same_side_arms(tm_m, amp=27.0, wobble=lambda f: 0.42 * math.sin(ramp((f - (f_leg - 8)) / 10.0) * math.pi))

    S.person("theo", look=THEO_LAB, seed=3,
             keys=[
                 (f0, {"look": (0.8, -2.5, 1.5), **moves.mood("doubt", 0.75)}, 6),
                 (f_left, {"look": (0.0, -5.0, 1.35), **moves.mood("strain", 0.65)}, 6),
                 (f_leg - 3, {"look": (0.0, -4.0, 1.15), **moves.mood("surprise", 0.85)}, 5),
             ], **theo_m)
    S.track("theo", lambda g: bone_pt(S, "theo", "chest", "chest", g))
    _lab_crew(S, demo=True, smile_at=f_left)

    if S.ghost:
        return
    ns = places.sport_lab(S, time="day", treadmill="center", people=False)
    ns.treadmill.run(S, tm_m.belt)
    metabolic_cart((-0.95, -0.18, 0.0), yaw=28.0)
    breath_mask(S, "theo")
    _lab_bench()


# ================================================================ C06: 3 cột năng lượng (+26%) & cận giày trên băng
def lab_cost26(S):
    f0, f_26, f_pct = S.f("C06", 0), S.f("C06", "twenty-six"), S.f("C06", "percent")
    top = 0.185
    tm_m = moves.treadmill(1.42, frm=(0.0, 0.0, top), at_f=f0, arms="hold", seed=5)
    theo_m = same_side_arms(tm_m, amp=29.0)

    S.person("theo", look=THEO_LAB, seed=5,
             keys=[
                 (f0, {"look": (0.0, -5.0, 1.4), **moves.mood("strain", 0.85)}, 6),
                 (f_26, {"look": (0.0, -4.5, 1.4), **moves.mood("strain", 1.0), "jaw": 0.22}, 6),
             ], **theo_m)
    S.track("theo", lambda g: bone_pt(S, "theo", "chest", "chest", g))
    S.track("shoe", lambda g: ground_point(S, "theo", "footR", g, z=top + 0.05))
    _lab_crew(S, demo=False, smile_at=f_pct)

    if S.ghost:
        return
    ns = places.sport_lab(S, time="day", treadmill="center", people=False)
    ns.treadmill.run(S, tm_m.belt)
    metabolic_cart((-0.95, -0.18, 0.0), yaw=28.0)
    breath_mask(S, "theo")
    energy_columns(S, base_at=(0.78, 0.05, 0.02), heights=(1.00, 1.12, 1.26), starts=(f0 - 40, f0 - 30, f_26 - 6),
                   colors=[(0.18, 0.76, 0.92), (0.98, 0.58, 0.16), (0.98, 0.22, 0.18)])
    shoe_torque_arc(
        S, "tm_torque",
        at_fn=lambda g: ground_point(S, "theo", "footR", g, z=top + 0.008),
        angle_fn=lambda g: 0.45 * math.sin(g * 0.20),
        scale_fn=lambda g: 1.05 + 0.25 * ramp((g - f_26) / 10.0),
        color=(1.0, 0.20, 0.14),
    )
    _lab_bench()


# ================================================================ C13a: nhìn xuyên khớp vai ("almost free")
def shoulder_free(S):
    f0 = S.f("C13", 0)
    top = 0.185
    tm_m = moves.treadmill(1.30, frm=(0.0, 0.0, top), at_f=f0, arms="free", seed=2)
    look = {
        **THEO_LAB,
        "xray": {
            "at": ["shR", "elR"],
            "r": 0.16,
            "amount": [(S.l("C13", 0), 0.78), (S.l("C13", "in"), 0.85)],
            "show": ["bone", "muscle"],
            "glass": 0.82,
            "fire": {
                "at": ["shR"],
                "r": 0.09,
                "amount": [(S.l("C13", 0), 0.18), (S.l("C13", "free"), 0.34), (S.l("C13", "in"), 0.18)],
                "power": 0.95,
                "color": "#55c8f0",
            },
            "side": "R",
        },
    }
    S.person("theo", look=look, seed=2,
             keys=[(f0, {"look": (0.0, -5.0, 1.5), **moves.mood("relief", 0.7)}, 6)], **tm_m)
    S.track("shR", lambda g: bone_pt(S, "theo", "armR", "shR", g))
    if S.ghost:
        return
    ns = places.sport_lab(S, time="dim", treadmill="center", people=False)
    ns.treadmill.run(S, tm_m.belt)
    # Nguồn sáng ấm nhẹ lên vai & mặt
    places.soft((-1.2, -1.5, 1.75), (-0.2, 0.0, 1.45), 95, (1.0, 0.88, 0.76), 1.8)


# ================================================================ C13b: mô hình đi bộ thụ động không động cơ
def _build_passive_walker(S, f_start, f_end, ramp_x=-0.35, ramp_y0=1.25, ramp_len=2.8, slope_deg=5.2):
    """Dựng mô hình cơ khí đi bộ thụ động cao ~0.62 m (khung nhôm phay, khớp đồng, chân cong rocker, hai tay tự do lắc ngược)."""
    slope = math.radians(slope_deg)
    root = Q.empty("pw_root")
    alu = Q.col("pw_alu", (0.76, 0.78, 0.80), rough=0.22, metal=0.95)
    brass = Q.col("pw_brass", (0.78, 0.56, 0.22), rough=0.26, metal=0.96)
    oak = Q.col("pw_oak", (0.48, 0.32, 0.18), rough=0.45)

    # Thân ngang + 2 khớp hông/vai đồng
    pel = Q.Kit()
    pel.box((0.20, 0.040, 0.040), (0, 0, 0.44), alu, 0.008)
    pel.tube([(0, 0, 0.44), (0, 0, 0.62)], 0.016, alu, n=12)
    pel.box((0.24, 0.036, 0.032), (0, 0, 0.62), alu, 0.006)
    pel.ball((0, 0, 0.68), 0.042, brass, 20)
    for sx in (-1, 1):
        pel.lathe([(0.022, -0.020), (0.022, 0.020)], brass, (sx * 0.10, 0, 0.44), "X", 20)
        pel.lathe([(0.018, -0.016), (0.018, 0.016)], brass, (sx * 0.125, 0, 0.62), "X", 18)
    pel.ob("pw_torso", root)

    def leg_part(name, sx):
        k = Q.Kit()
        k.tube([(0, 0, 0), (0, 0, -0.40)], 0.014, alu, n=12)
        # Bàn chân cong hình rocker gỗ/đồng
        arc = [(0.0, 0.10 * math.sin(a), -0.43 + 0.08 * (1.0 - math.cos(a))) for a in np.linspace(-0.75, 0.75, 16)]
        k.tube(arc, 0.015, oak, n=10)
        k.ball((0, 0, -0.40), 0.018, brass, 14)
        return k.ob(name, root, at=(sx * 0.10, 0, 0.44))

    def arm_part(name, sx):
        k = Q.Kit()
        k.tube([(0, 0, 0), (0, 0, -0.26)], 0.011, alu, n=10)
        k.ball((0, 0, -0.26), 0.020, brass, 14)
        return k.ob(name, root, at=(sx * 0.13, 0, 0.62))

    legR, legL = leg_part("pw_legR", -1), leg_part("pw_legL", 1)
    armR, armL = arm_part("pw_armR", -1), arm_part("pw_armL", 1)

    # Tấm dốc gỗ sồi + khung thép mảnh
    rk = Q.Kit()
    rmx = Matrix.Translation((ramp_x, ramp_y0 - ramp_len * 0.5, 0.55)) @ Matrix.Rotation(slope, 4, "X")
    rk.box((0.76, ramp_len, 0.045), (0, 0, -0.0225), oak, 0.008, mx=rmx)
    for sx in (-0.34, 0.34):
        rk.box((0.032, ramp_len, 0.026), (sx, 0, 0.006), alu, 0.004, mx=rmx)
    # Chân đỡ trước/sau chạm sàn z=0
    for dy, h in ((ramp_len * 0.44, 0.55 + ramp_len * 0.44 * math.sin(slope)), (-ramp_len * 0.44, 0.55 - ramp_len * 0.44 * math.sin(slope))):
        for sx in (-0.32, 0.32):
            rk.box((0.042, 0.042, h), (ramp_x + sx, ramp_y0 - ramp_len * 0.5 + dy, h * 0.5), Q.col("pw_leg_st", (0.14, 0.15, 0.17), rough=0.4, metal=0.7), 0.004)
    rk.ob("pw_ramp")

    # Chuyển động bước đi tự nhiên xuống dốc + tay tự do rơi vào nhịp ngược pha!
    def pos(g):
        u = max(0.0, min(1.0, (g - f_start) / max(1.0, f_end - f_start)))
        dist = 0.25 + 1.85 * (u * 0.92 + 0.08 * ramp(u * 2.0))
        local = Vector((0, ramp_len * 0.5 - dist, 0.0))
        w = rmx @ local
        return w

    def phase(g):
        return (g - f_start) * 0.19

    S.move(root, lambda g: Matrix.Translation(pos(g) + Vector((0, 0, 0.014 * abs(math.sin(phase(g)))))) @ Matrix.Rotation(slope, 4, "X") @ Matrix.Rotation(0.06 * math.sin(phase(g)), 4, "Z"))
    for ob, sg in ((legR, 1.0), (legL, -1.0)):
        S.move(ob, lambda g, sg=sg, sx=-1 if ob is legR else 1: (
            Matrix.Translation((sx * 0.10, 0, 0.44)) @ Matrix.Rotation(sg * 0.42 * math.sin(phase(g)), 4, "X")
        ))
    # Tay bắt đầu hơi đơ rồi tự vào nhịp NGƯỢC PHA chân!
    for ob, sg in ((armR, -1.0), (armL, 1.0)):
        S.move(ob, lambda g, sg=sg, sx=-1 if ob is armR else 1: (
            Matrix.Translation((sx * 0.13, 0, 0.62))
            @ Matrix.Rotation(sg * 0.48 * ramp((g - f_start) / 36.0) * math.sin(phase(g) - 0.18), 4, "X")
        ))
    S.track("walker", lambda g: pos(g) + Vector((0, 0, 0.42)))
    return root, rmx


def passive_ramp(S):
    f_in, f_end = S.f("C13", "in"), S.f("C13", 1)
    # Theo quỳ một gối cạnh tấm dốc, lưng thẳng mỉm cười ngắm mô hình (tay tựa nhẹ lên đùi)
    kn_pose = {
        **moves.KNEEL,
        "pel": (0.0, 0.0, 0.62),
        "pelr": (10.0, 0.0, 0.0), "sp": (6.0, 0.0, 0.0), "ch": (4.0, 0.0, 0.0),
        "look": (-0.65, -0.25, 0.88),
    }
    t_m = moves.Move(kn_pose, {}, lambda _f: Matrix.Translation((0.56, -0.58, 0.0)) @ Matrix.Rotation(math.radians(-62.0), 4, "Z"))
    def knee_hands(f, _s, c, _ph):
        out = {}
        for q, _sg in (("R", -1), ("L", 1)):
            out |= moves.arm_fk(c, q, flex=32.0, abd=12.0, elbow=46.0, inward=16.0, pro=28.0, wrist=8.0)
            out[f"curl{q}"] = 0.25
        return out
    from arms_kit import custom_arms
    t_m = custom_arms(t_m, knee_hands)
    S.person("theo", look=THEO_LAB, seed=1,
             keys=[
                 (f_in, {"look": (-0.5, 0.2, 0.82), **moves.mood("curious", 0.85)}, 6),
                 (S.f("C13", "swung"), {"look": (-0.6, -0.2, 0.85), **moves.mood("joy", 0.95)}, 8),
             ], **t_m)
    S.track("theo_face", lambda g: bone_pt(S, "theo", "head", "head", g, (0, -0.05, 0.05)))

    if S.ghost:
        S.track("walker", lambda g: Vector((-0.35, 0.6 - 0.014 * (g - f_in), 0.92)))
        return
    places.sport_lab(S, time="day", treadmill="back", people=False)
    _build_passive_walker(S, f_in, f_end)
    # Bàn tay/chạm nhẹ của robot không cần, đặt đèn nhấn ánh đồng/nhôm đẹp sắc nét
    places.soft((-1.9, -1.8, 1.55), (-0.35, -0.1, 0.85), 110, (1.0, 0.90, 0.76), 1.8)
