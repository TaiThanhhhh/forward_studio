"""Các sân khấu phố thành phố & dưới mặt kính giày của phim `arms`:
- street_open (C01): đám đông buổi sáng vung tay ngược chiều, chỉ mình Theo đút túi đứng im tay.
- street_cross (C08): ngã tư sáng, người quanh Theo bắt đầu bước và vung tay, anh nhìn xuống hông mình.
- hip_twist (C09): nhìn xuyên hông/cột sống dưới áo Theo, vòng xoắn cho thấy mỗi bước vặn hông một chiều.
- foot_fight (C10): nhìn xuyên bắp chân/ống quyển căng cứng + mũi tên xoắn đỏ quanh giày trên vỉa hè.
- under_glass (C11): NHÌN TỪ DƯỚI MẶT KÍNH lên hai đế giày cạnh nhau (+63% mô-men xoắn khi giữ tay cứng!).
- cancel_twist (C12): Theo rút tay vung tự nhiên, vòng vai và vòng hông quay ngược chiều nhau, giảm xoắn!
- street_evening (C14): chiều tối phố lên đèn ấm, cận bàn tay rời túi áo rồi bắt nhịp vung cùng đám đông."""
import math

import moves
import places
import props as Q
from arms_kit import (
    CROWD_LOOKS,
    THEO,
    bone_pt,
    calm,
    ground_point,
    pocket_arms,
    ramp,
    shoe_torque_arc,
    stiff_arms,
    twist_ring,
)
from mathutils import Matrix, Vector


def _commuters(S, f0, specs, start_idx=0):
    """Đoàn người đi đường nền (extra=True), mỗi người vung tay nhịp nhàng đúng chiều."""
    for i, (x, y0, v, dir_, lk_i, pk) in enumerate(specs):
        lk = CROWD_LOOKS[lk_i % len(CROWD_LOOKS)]
        m = moves.walk(v, frm=(x, y0, 0.0), to=(x, y0 + dir_ * 12.0, 0.0), at_f=f0,
                       arms="hold" if pk else "free", seed=30 + start_idx + i)
        if pk:
            m = pocket_arms(m)
        S.person(f"cm{start_idx + i}", extra=True, look=lk, seed=30 + start_idx + i, **m)


# ================================================================ C01: mở đầu — chỉ Theo đút túi không vung tay
def street_open(S):
    f0, f_arms = S.f("C01", 0), S.f("C01", "arms")
    # Theo đi ngược về phía máy quay (-y) giữa vỉa hè, hai tay đút sâu túi parka
    theo_raw = moves.walk(1.24, frm=(0.0, 2.2, 0.0), to=(0.0, -4.2, 0.0), at_f=f0, arms="hold", seed=1)
    theo_m = pocket_arms(theo_raw)
    S.person("theo", look=THEO, seed=1,
             keys=[
                 (f0, {"look": (0.0, -6.0, 1.45), **moves.mood("focus", 0.5)}, 6),
                 (f_arms - 6, {"look": (-0.9, -1.5, 1.05), **moves.mood("curious", 0.85)}, 7),
                 (f_arms + 10, {"look": (0.9, -1.5, 1.05), **moves.mood("curious", 0.9)}, 7),
             ], **theo_m)
    S.track("theo", calm(lambda g: bone_pt(S, "theo", "chest", "chest", g)))
    S.track("theo_eye", calm(lambda g: bone_pt(S, "theo", "head", "head", g, (0, -0.05, 0.05))))

    # Đám đông đi cả hai bên Theo, mọi cánh tay đều vung rõ rệt!
    _commuters(S, f0, [
        (-0.82, 1.5, 1.38, -1, 0, False),
        (0.84, 1.9, 1.42, -1, 1, False),
        (-1.45, 3.8, 1.28, -1, 2, False),
        (1.48, 3.2, 1.30, -1, 3, False),
        (-0.78, 5.2, 1.34, -1, 4, False),
        (0.95, 5.8, 1.25, -1, 5, False),
    ])

    if S.ghost:
        return
    places.city_street(S, weather="dry", time="morning", on="sidewalk", people=5, cars=True)


# ================================================================ C08: ngã tư, Theo đứng khựng lại tự hỏi vì sao
def street_cross(S):
    f0, f_mat, f_why = S.f("C08", 0), S.f("C08", "matters"), S.f("C08", "why")
    theo_raw = moves.walk(1.05, frm=(0.0, 0.0, 0.0), to=(0.0, -1.8, 0.0), start=f_why - 4, arms="hold", seed=1)
    theo_m = moves.gesture(pocket_arms(theo_raw), "chin", f_mat - 6, 40, side="R")
    S.person("theo", look=THEO, seed=1,
             keys=[
                 (f0, {"look": (-0.6, -2.5, 1.25), **moves.mood("curious", 0.7)}, 6),
                 (f_mat, {"look": (0.8, -2.0, 1.05), **moves.mood("curious", 0.9)}, 7),
                 (f_why, {"look": (0.0, -0.8, 0.80), **moves.mood("doubt", 0.95)}, 8),
             ], **theo_m)
    S.track("theo", calm(lambda g: bone_pt(S, "theo", "chest", "chest", g)))
    S.track("theo_hip", calm(lambda g: bone_pt(S, "theo", "pelvis", "pelvis", g)))

    _commuters(S, f0, [
        (-0.84, 2.2, 1.38, -1, 1, False),
        (0.86, 2.8, 1.42, -1, 2, False),
        (-1.32, 4.2, 1.30, -1, 3, False),
        (1.36, 4.8, 1.34, -1, 4, False),
    ])

    if S.ghost:
        return
    places.city_street(S, weather="dry", time="morning", on="sidewalk", people=4, cars=True)


# ================================================================ C09: nhìn xuyên hông xoay như vô-lăng
def hip_twist(S):
    f0, f_tw = S.f("C09", 0), S.f("C09", "twists")
    theo_raw = moves.walk(1.22, frm=(0.0, 0.0, 0.0), to=(0.0, 4.8, 0.0), at_f=f0, arms="hold", seed=1)
    theo_m = stiff_arms(theo_raw, curl=0.70, abd=8.0)
    look = {
        **THEO,
        "xray": {
            "at": ["pelvis", "waist"],
            "r": 0.24,
            "amount": [(S.l("C09", 0), 0.72), (S.l("C09", "twists"), 0.88)],
            "show": ["bone", "muscle"],
            "glass": 0.82,
            "fire": {
                "at": ["pelvis"],
                "r": 0.14,
                "amount": [(S.l("C09", 0), 0.20), (S.l("C09", "twists"), 0.55)],
                "power": 0.35,
                "color": "#ff9e2a",
            },
        },
    }
    S.person("theo", look=look, seed=1,
             keys=[(f0, {"look": (0.0, -5.0, 1.45), **moves.mood("focus", 0.6)}, 6)], **theo_m)
    S.track("hip", calm(lambda g: bone_pt(S, "theo", "pelvis", "pelvis", g)))
    _commuters(S, f0, [
        (-1.15, -1.2, 1.48, 1, 0, False),
        (1.18, -0.4, 1.44, 1, 3, False),
    ])

    if S.ghost:
        return
    places.city_street(S, weather="dry", time="morning", on="sidewalk", people=3, cars=True)
    # Vòng xoắn sáng vàng cam bám sát xương chậu để thấy rõ mỗi bước xoay một chiều!
    twist_ring(
        S, "pelvis_ring", color=(1.0, 0.42, 0.06), radius=0.26, thick=0.006,
        at_fn=lambda g: bone_pt(S, "theo", "pelvis", "pelvis", g, (0, 0, 0.05)),
        yaw_fn=lambda g: S.bone("theo", "pelvis", g).to_euler().z,
        power=0.7,
    )
    del f_tw


# ================================================================ C10: chân phải gồng chống lực xoắn
def foot_fight(S):
    f0, f_fight = S.f("C10", 0), S.f("C10", "fight")
    theo_raw = moves.walk(1.18, frm=(0.0, 0.0, 0.0), to=(0.0, 4.2, 0.0), at_f=f0, arms="hold", seed=1)
    theo_m = stiff_arms(theo_raw, curl=0.80, abd=6.0)
    look = {
        **THEO,
        "xray": {
            "at": ["kneeR", "ankleR"],
            "r": 0.14,
            "amount": [(S.l("C10", 0), 0.25), (S.l("C10", "feet"), 0.78), (S.l("C10", "fight"), 0.88)],
            "show": ["bone", "muscle"],
            "glass": 0.82,
            "fire": {
                "at": ["kneeR", "ankleR"],
                "r": 0.11,
                "amount": [(S.l("C10", "feet"), 0.18), (S.l("C10", "fight"), 0.92)],
                "power": 0.32,
                "color": "#ff4a24",
            },
            "side": "R",
        },
    }
    S.person("theo", look=look, seed=1,
             keys=[(f0, {"look": (0.0, -5.0, 1.45), **moves.mood("strain", 0.55)}, 6)], **theo_m)
    S.track("leg", calm(lambda g: bone_pt(S, "theo", "shinR", "kneeR", g, (0, 0, -0.18)), keep=0.35))
    S.track("foot", calm(lambda g: ground_point(S, "theo", "footR", g, z=0.05), keep=0.35))
    _commuters(S, f0, [(1.15, -0.5, 1.40, 1, 2, False)])

    if S.ghost:
        return
    places.city_street(S, weather="dry", time="morning", on="sidewalk", people=3, cars=True)
    shoe_torque_arc(
        S, "street_torque",
        at_fn=lambda g: ground_point(S, "theo", "footR", g, z=0.008),
        angle_fn=lambda g: 0.55 * math.sin(g * 0.20),
        scale_fn=lambda g: 0.75 + 0.55 * ramp((g - f_fight + 4) / 10.0),
        color=(0.85, 0.07, 0.03), radius=0.125, thick=0.006,
    )


# ================================================================ C11: nhìn từ dưới mặt kính lên hai đế giày (+63%!)
def under_glass(S):
    f0, f_grew, f_63 = S.f("C11", 0), S.f("C11", "grew"), S.f("C11", "sixty-three")
    # Theo đi giữ tay cứng bên trái (-0.28), người vung tay tự nhiên bên phải (+0.28)
    theo_raw = moves.walk(1.12, frm=(-0.28, 0.8, 0.0), to=(-0.28, -2.4, 0.0), at_f=f0, arms="hold", seed=1)
    theo_m = stiff_arms(theo_raw, curl=0.80, abd=6.0)
    S.person("theo", look=THEO, seed=1,
             keys=[(f0, {"look": (0.0, -5.0, 1.45), **moves.mood("focus", 0.5)}, 6)], **theo_m)

    free_m = moves.walk(1.12, frm=(0.28, 0.8, 0.0), to=(0.28, -2.4, 0.0), at_f=f0, arms="free", seed=2)
    S.person("walker", look=CROWD_LOOKS[1], seed=2, **free_m)

    # bám thân người (đi đều) chứ không bám bàn chân (nhảy từng bước): máy bị vượt qua là hình lật ngược
    S.track("mid_soles", lambda g: Vector((0.0, 0.8 - 1.12 * max(0, g - f0) / 30, 0.02)))
    # góc cận: lấy trung bình một bước chân để máy trôi êm, không giật theo từng nhịp nhấc chân
    S.track("theo_sole", calm(lambda g: ground_point(S, "theo", "footR", g, z=0.01)))

    if S.ghost:
        return
    Q.tag(S.name)
    places.begin(S, far=120.0, exposure=0.22)
    # Bầu trời phố sáng trên đầu để phản chiếu và chiếu sáng đế giày qua kính
    places.dome(S, sun=(15, 36), nishita=0.12, air=(0.75, 0.82, 0.90), sunny=(1.8, 1.5, 1.2), clouds=0.35)
    # Tấm vỉa hè kính trong suốt dày 3.5 cm (dùng clear_glass!)
    gl = Q.clear_glass("walk_glass", (0.86, 0.93, 0.96))
    k = Q.Kit()
    k.box((3.2, 10.0, 0.036), (0.0, -2.5, -0.018), gl, 0.004)
    # Khung thép phân ô kính hiện đại bên rìa & thanh mảnh mờ tạo cảm giác vỉa hè kính
    fr = Q.col("glass_frame", (0.14, 0.16, 0.18), rough=0.35, metal=0.85)
    for sx in (-0.92, 0.92):
        k.box((0.06, 10.0, 0.05), (sx, -2.5, -0.025), fr, 0.006)
    for sy in (-6.0, -4.8, -3.6, -2.4, -1.2, 0.0, 1.2):
        k.box((1.90, 0.026, 0.018), (0.0, sy, -0.038), Q.col("glass_seam", (0.28, 0.34, 0.38), rough=0.4, alpha=0.55), 0.003)
    k.ob("glass_deck")

    # Đồng xu đồng thau nhỏ cạnh giày Theo, hơi xoay do lực xoắn cắt!
    coin = Q.Kit().lathe([(0.0, 0.0), (0.018, 0.0), (0.018, 0.003), (0.0, 0.003)],
                         Q.col("coin_brass", (0.86, 0.65, 0.24), rough=0.22, metal=0.98), n=24).ob("coin")
    S.move(coin, lambda g: (
        Matrix.Translation((-0.09, ground_point(S, "theo", "footR", g).y - 0.04, 0.001))
        @ Matrix.Rotation(0.95 * ramp((g - f_grew) / 22.0), 4, "Z")
    ))

    # Mũi tên mô-men xoắn dưới kính: ĐỎ (tay cứng, phình +63%!) vs XANH (vung tự nhiên)
    shoe_torque_arc(
        S, "arc_stiff",
        at_fn=lambda g: ground_point(S, "theo", "footR", g, z=-0.042),
        angle_fn=lambda g: 0.72 * math.sin(g * 0.22),
        scale_fn=lambda g: 1.00 + 0.63 * ramp((g - f_grew + 2) / max(8.0, f_63 - f_grew)),
        color=(0.85, 0.07, 0.03), radius=0.112, thick=0.0065,
    )
    shoe_torque_arc(
        S, "arc_free",
        at_fn=lambda g: ground_point(S, "walker", "footR", g, z=-0.042),
        angle_fn=lambda g: -0.25 * math.sin(g * 0.22),
        scale_fn=lambda _g: 1.0,
        color=(0.18, 0.76, 1.0), radius=0.112, thick=0.0065,
    )
    # Nguồn đèn ngược từ dưới đánh nhẹ lên gai cao su đế giày cho rõ từng rãnh!
    places.soft((0.0, -1.6, -0.75), (0.0, -0.4, 0.0), 85, (1.0, 0.94, 0.86), 1.8)
    places.soft((0.5, -4.4, -1.30), (-0.28, -3.2, 0.0), 85, (1.0, 0.94, 0.86), 1.8)
    places.soft((-0.9, -0.2, -0.65), (-0.28, -0.5, 0.0), 55, (0.76, 0.90, 1.0), 1.2)


# ================================================================ C12: tay vung ngược chiều, triệt tiêu lực xoắn!
def cancel_twist(S):
    f0, f_other, f_can = S.f("C12", 0), S.f("C12", "other"), S.f("C12", "cancel")
    theo_raw = moves.walk(1.26, frm=(0.0, 1.6, 0.0), to=(0.0, -4.4, 0.0), at_f=f0, arms="hold", seed=1)
    theo_m = pocket_arms(theo_raw, pull_fn=lambda f: ramp((f - (f0 + 4)) / 18.0), amp=24.0)
    S.person("theo", look=THEO, seed=1,
             keys=[
                 (f0, {"look": (0.0, -6.0, 1.45), **moves.mood("focus", 0.5)}, 6),
                 (f_other, {"look": (0.2, -6.0, 1.45), **moves.mood("curious", 0.8)}, 7),
                 (f_can, {"look": (0.0, -6.0, 1.50), **moves.mood("relief", 0.95)}, 8),
             ], **theo_m)
    S.track("theo", calm(lambda g: bone_pt(S, "theo", "chest", "chest", g)))
    S.track("theo_hip", calm(lambda g: bone_pt(S, "theo", "pelvis", "pelvis", g)))

    _commuters(S, f0, [
        (-1.12, 2.8, 1.38, -1, 4, False),
        (1.16, 1.0, 1.32, -1, 2, False),
    ])

    if S.ghost:
        return
    places.city_street(S, weather="dry", time="morning", on="sidewalk", people=4, cars=True)
    # Hai vòng sáng quay NGƯỢC chiều nhau: VAI (xanh cyan) vs HÔNG (vàng cam)!
    twist_ring(
        S, "ring_shoulder", color=(0.18, 0.86, 1.0), radius=0.29, thick=0.006,
        at_fn=lambda g: bone_pt(S, "theo", "chest", "chest", g, (0, 0, 0.21)),
        yaw_fn=lambda g: S.bone("theo", "chest", g).to_euler().z,
        power=0.7,
    )
    twist_ring(
        S, "ring_pelvis", color=(1.0, 0.42, 0.06), radius=0.25, thick=0.006,
        at_fn=lambda g: bone_pt(S, "theo", "pelvis", "pelvis", g, (0, 0, 0.05)),
        yaw_fn=lambda g: S.bone("theo", "pelvis", g).to_euler().z,
        power=0.7,
    )
    shoe_torque_arc(
        S, "cancel_torque",
        at_fn=lambda g: ground_point(S, "theo", "footR", g, z=0.008),
        angle_fn=lambda g: 0.25 * math.sin(g * 0.20),
        scale_fn=lambda g: 1.25 - 0.65 * ramp((g - f_can + 4) / 14.0),
        color=(0.85, 0.07, 0.03), radius=0.125, thick=0.006,
    )


# ================================================================ C14: phố chiều tối, rút tay khỏi túi áo
def street_evening(S):
    f0, f_out, f_sw = S.f("C14", 0), S.f("C14", "out"), S.f("C14", "swing")
    theo_raw = moves.walk(1.30, frm=(0.0, 1.6, 0.0), to=(0.0, -4.6, 0.0), at_f=f0, arms="hold", seed=1)
    theo_m = pocket_arms(theo_raw, pull_fn=lambda f: ramp((f - (f_out - 4)) / 18.0), amp=24.0)
    S.person("theo", look=THEO, seed=1,
             keys=[
                 (f0, {"look": (-0.5, -2.0, 1.05), **moves.mood("curious", 0.6)}, 6),
                 (f_out + 8, {"look": (0.0, -5.0, 1.45), **moves.mood("relief", 0.9)}, 7),
                 (f_sw, {"look": (0.0, -6.0, 1.50), **moves.mood("joy", 0.85)}, 8),
             ], **theo_m)
    S.track("theo", calm(lambda g: bone_pt(S, "theo", "chest", "chest", g)))
    S.track("pocket", calm(lambda g: bone_pt(S, "theo", "handR", "haR", g)))

    # Người bên cạnh vẫn đút tay cứng nhắc trong áo khoác, Theo vượt qua đầy thoải mái!
    _commuters(S, f0, [
        (0.92, 0.4, 1.08, -1, 0, True),
        (-1.12, 2.5, 1.32, -1, 3, False),
        (1.42, 4.0, 1.34, -1, 5, False),
    ])

    if S.ghost:
        return
    places.city_street(S, weather="dry", time="evening", on="sidewalk", people=4, cars=True)
