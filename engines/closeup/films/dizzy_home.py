"""D-057 — sân khấu phòng khách & hành lang của phim dizzy (C01, C02, C04, C10, C15, C16, C21, C22)."""
import math

import moves
import places
import props as Q
from dizzy_kit import (
    BEN,
    COURIER,
    FPS,
    J,
    LENA,
    RED,
    SAM,
    WARM_ALARM,
    cling,
    drive_of,
    face,
    glowing,
    hand_cling,
    key_light,
    lerp,
    lit,
    make_blood_rig,
    make_dog,
    make_door_front,
    make_pint_glass,
    make_pizza_box,
    make_popcorn_bowl,
    make_tv,
    patch_move,
    pulse,
    ramp,
    rim_light,
    xform,
)
from mathutils import Matrix, Vector
from props import Kit


def _friends(S, f0, f1, *, copy_knees=False, peek=False):
    """Lena và Sam ngồi hai đầu sofa, luôn sống động (thở, gật, nhặt bỏng ngô hoặc bắt chước nâng gối)."""
    seat = 0.43
    l_base = moves.seat_pose(seat, 0.0, look=(0.0, -3.5, 1.25))
    s_base = moves.seat_pose(seat, 0.0, look=(-0.3, -3.5, 1.22))

    def knee_march(base, phase=0.0):
        def fn(f):
            u = ramp(f, f0, f0 + 18) * (1.0 - ramp(f, f1 - 12, f1)) if copy_knees else 0.0
            k = 0.5 + 0.5 * math.sin((f - f0) / FPS * 5.6 + phase)
            d = dict(base)
            if copy_knees and u > 0.01:
                lift_r = 0.025 + 0.16 * k * u
                lift_l = 0.025 + 0.16 * (1.0 - k) * u
                d["ftR"] = (-0.12, -0.34, lift_r)
                d["ftL"] = (0.12, -0.34, lift_l)
            else:
                d["ftR"] = (-0.12, -0.38, 0.025)
                d["ftL"] = (0.12, -0.38, 0.025)
            return d
        return fn

    l_mood = face("surprise" if copy_knees else "calm", 0.65)
    s_mood = face("curious" if peek else "calm", 0.6)
    l_m = moves.Move(l_base, drive_of(knee_march(l_base, 0.0), ("ftR", "ftL")), lambda _g: xform((-0.82, 1.18, 0.0), (0, 0, -0.18)))
    s_m = moves.Move(s_base, drive_of(knee_march(s_base, math.pi), ("ftR", "ftL")), lambda _g: xform((0.80, 1.16, 0.0), (0, 0, 0.22)))
    S.person(
        "lena", look=LENA, seed=11,
        keys=[(f0, {**l_mood, "headr": (4, 0, 12 if not peek else -18)}, 10)],
        **l_m.plus(moves.idle("seated", 11, arms=False, look=False)),
    )
    S.person(
        "sam", look=SAM, seed=17,
        keys=[(f0, {**s_mood, "headr": (3, 0, -14 if not peek else 16)}, 10)],
        **s_m.plus(moves.idle("seated", 17, arms=False, look=False)),
    )


def _courier_outside(S, wave_f=None, box_stay=True):
    """Người giao pizza đứng ngoài cửa kính dưới đèn hiên, đổi chân cầm hộp chờ cửa."""
    base = moves.stand("waiting", seed=21)
    m = base.but("R", "L")

    def arms(f):
        sway = 0.025 * math.sin(f / FPS * 2.2)
        wave = ramp(f, wave_f, wave_f + 12) * (1.0 - ramp(f, wave_f + 42, wave_f + 56)) if wave_f is not None else 0.0
        return {
            "haR": (-0.18, -0.34, 1.08 + sway) if wave < 0.05 else (-0.34, -0.24, 1.48 + 0.08 * math.sin(f / FPS * 9.0)),
            "haL": (0.18, -0.34, 1.08 - sway),
            "onR": 0.0, "onL": 0.0, "curlR": 0.25, "curlL": 0.35,
            "look": (0.0, 4.0, 1.45),
        }

    p = patch_move(m, arms, ("haR", "haL", "onR", "onL", "curlR", "curlL", "look"), root=lambda _g: xform((1.66, -5.02, 0.0), (0, 0, math.pi)))
    S.person("courier", look=COURIER, seed=21, extra=False, keys=[(S.film[0], face("joy", 0.55), 8)], **p)
    if box_stay and not S.ghost:
        box = make_pizza_box(steam_on=True, S=S, name="courier_pizza")
        hand_cling(S, box, "courier", "L", (0.04, -0.14, 0.02))


def _outside_street_cars(S):
    """Xe hơi chạy nhẹ ngoài cửa kính phía tây tạo chuyển động hậu cảnh."""
    car_ob = Q.car_far("blue", "sedan", name="street_car")
    S.move(car_ob, lambda g: Matrix.Translation((-9.5, -18.0 + ((g * 0.12) % 36.0), -15.4)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))


# ================================================================ C01: Hook
def hook(S):
    f0, f_up, f_diz = S.f("C01", 0), S.f("C01", "standing"), S.f("C01", "dizzy")
    # Ben bật dậy từ sofa rồi khựng lại, một tay ôm trán, một tay tìm lưng sofa
    m = moves.sit_to_stand(f_up - 22, dur=42, seat=0.43, dizzy=0.92, at=(0.0, 1.15, 0.0), yaw=0.0, sole=0.0)
    m = moves.gesture(m, "head", f_diz - 2, 34, "R")
    S.person(
        "ben", look=BEN, seed=7,
        keys=[
            (f0, face("calm", 0.7), 1),
            (f_up, face("focus", 0.8), 6),
            (f_diz - 2, face("surprise", 0.9), 4),
            (f_diz + 8, face("fear", 0.75, shut=0.85), 5),
            (f_diz + 18, face("pain", 0.65, shut=0.25), 6),
        ],
        **m,
    )
    _friends(S, f0, f_diz + 35)
    S.track("doorbell", lambda _g: Vector((2.21, -4.34, 1.44)))
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_tv(S, mode="giraffe")
    make_door_front(S, doorbell_fn=lambda g: 0.2 + 8.0 * ramp(g, f0 + 4, f0 + 12))
    make_popcorn_bowl((0.46, 0.90, 0.44), S=S, name="sofa_popcorn")
    make_dog(S, (-0.28, 0.06, 0.016), yaw=0.22)
    _outside_street_cars(S)
    key_light((-0.85, -1.95, 1.85), (0.0, 0.85, 1.32), 75, (1.0, 0.84, 0.66), 1.4)
    rim_light((1.35, 1.95, 2.05), (0.0, 0.85, 1.35), 42, (0.56, 0.74, 1.0), 1.2)


# ================================================================ C02: Máu dồn xuống
def drop(S):
    f0, f_pull, f_pint, f_blood = S.f("C02", 0), S.f("C02", "pulls"), S.f("C02", "pint"), S.f("C02", "blood")
    m = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.4))
    m = patch_move(m, root=lambda _g: xform((0.0, 0.82, 0.0), (0, 0, 0.0)))
    S.person(
        "ben", look={
            **BEN,
            "xray": {
                "at": ["chest", "belly", "hipR", "kneeR", "ankleR", "hipL", "kneeL", "ankleL"],
                "r": 0.22, "amount": [(0, 0.88), (1000, 0.88)],
                "show": ["vessel", "heart"], "glass": 0.85,
            },
        },
        seed=7,
        keys=[
            (f0, face("fear", 0.65), 1),
            (f_pull, face("doubt", 0.7), 8),
            (f_blood, face("pain", 0.55, shut=0.4), 8),
        ],
        **m,
    )
    _friends(S, f0, f0 + 140)
    S.track("pint", lambda _g: Vector((1.12, -0.22, 0.44)))
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_tv(S, mode="giraffe")
    make_door_front(S, doorbell_fn=lambda _g: 4.5)
    make_popcorn_bowl((0.55, 0.92, 0.43), S=S, name="sofa_popcorn")
    make_dog(S, (-0.55, -0.18, 0.016), yaw=0.40)
    make_pint_glass(S, (1.12, -0.22, 0.36), level_fn=lambda g: lerp(0.08, 0.88, ramp(g, f_pull, f_pint + 18)))

    # Mạch máu phát sáng trên người Ben trượt từ đầu/ngực xuống bụng và bắp chân
    make_blood_rig(
        S, "ben",
        level_fn=lambda g: lerp(0.95, 0.32, ramp(g, f_pull, f_blood + 34)),
        power_fn=lambda g: 1.8 + 2.6 * ramp(g, f_pull, f_blood + 12) + 1.2 * pulse(g / FPS, 66),
        width=1.18, name="drop_bv",
    )
    # Quầng máu tụ màu đỏ vùng bụng và bắp chân
    pool_m = lit("blood_pool", RED, 0.2)
    for tag, bone, loc, sc in (
        ("belly", "spine", (0.0, -0.13, 0.98), (0.11, 0.06, 0.13)),
        ("calfR", "shinR", (-0.096, -0.065, 0.28), (0.052, 0.052, 0.14)),
        ("calfL", "shinL", (0.096, -0.065, 0.28), (0.052, 0.052, 0.14)),
    ):
        ob = Kit().ball(loc, 1.0, pool_m, 14, sc).ob(f"pool_{tag}")
        cling(S, ob, "ben", bone)
    glowing(S, pool_m, lambda g: 0.1 + 3.2 * ramp(g, f_pull + 4, f_blood + 32))
    key_light((-0.95, -2.0, 1.85), (0.0, 0.82, 1.25), 68, (1.0, 0.82, 0.65), 1.5)
    rim_light((1.45, 1.85, 1.95), (0.0, 0.82, 1.25), 42, (0.50, 0.72, 1.0), 1.2)


# ================================================================ C04: Nằm dài trên sofa, bơm tắt
def couch(S):
    f0, f_off = S.f("C04", 0), S.f("C04", "off")
    # Ben ngả lưng trên sofa, chân gác lên bàn trà (x=1.22, y=-0.05)
    slouch = {
        **moves.seat_pose(0.43, 0.0, look=(0.8, -2.5, 1.1)),
        "pel": (0.0, 0.0, 0.48),
        "pelr": (-20, 0, 0),
        "sp": (-6, 0, 0),
        "ch": (-2, 0, 0),
        "headr": (14, 0, -10),
        "ftR": (-0.10, -0.82, 0.42),
        "ftL": (0.10, -0.80, 0.46),
        "haR": (-0.28, -0.22, 0.56),
        "haL": (0.28, -0.20, 0.56),
    }
    def drive(f):
        return {**slouch, "pel": (0.0, 0.0, 0.48 + 0.006 * math.sin(f / FPS * 1.4))}

    m = moves.Move(slouch, drive_of(drive, ("pel",)), lambda _g: xform((0.18, 0.92, 0.0), (0, 0, -0.46)))
    S.person(
        "ben", look={
            **BEN,
            "xray": {"at": ["kneeR", "ankleR"], "r": 0.14, "amount": [(0, 1.0), (1000, 1.0)], "show": ["muscle", "vessel"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("tired", 0.8, shut=0.55), 1)],
        **m,
    )
    S.track("feet", lambda _g: Vector((0.62, 0.18, 0.48)))
    _friends(S, f0, f0 + 90)
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_tv(S, mode="giraffe")
    make_popcorn_bowl((0.0, 0.72, 0.43), S=S, name="sofa_popcorn")
    make_dog(S, (0.58, 0.25, 0.44), yaw=0.25)
    # Ống tĩnh mạch mờ & máu lững lờ trong bắp chân Ben
    vein_m = lit("slack_vein", (0.55, 0.12, 0.10), 0.7)
    ob = Kit().tube([(-0.095, -0.055, 0.48), (-0.095, -0.055, 0.16)], 0.016, vein_m, n=10).ob("slack_vein_tube")
    cling(S, ob, "ben", "shinR")
    glowing(S, vein_m, lambda g: lerp(1.6, 0.35, ramp(g, f0 + 18, f_off)))
    key_light((1.35, -1.65, 1.45), (0.35, 0.45, 0.65), 62, (1.0, 0.82, 0.62), 1.4)
    rim_light((-1.25, 1.85, 1.90), (0.25, 0.65, 0.85), 36, (0.56, 0.76, 1.0), 1.2)


# ================================================================ C10: Đèn báo động nhấp nháy ở cổ
def neck_cue(S):
    f0, f_alarm = S.f("C10", 0), S.f("C10", "alarm")
    m = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.45))
    m = patch_move(m, lambda _f: {"headr": (6, 0, -24)}, ("headr",), root=lambda _g: xform((0.0, 0.88, 0.0), (0, 0, 0.28)))
    S.person(
        "ben", look=BEN, seed=7,
        keys=[(f0, face("doubt", 0.75), 1), (f_alarm, face("surprise", 0.65), 8)],
        **m,
    )
    S.track("alarm", lambda g: S.bone("ben", "neck", g) @ Vector((-0.052, -0.042, 1.455)))
    _friends(S, f0, f0 + 70)
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_tv(S, mode="giraffe")
    make_dog(S, (0.55, -0.05, 0.016), yaw=0.28)
    # Điểm báo động ấm nhấp nháy dưới hàm bên phải cổ Ben
    am = lit("neck_alarm", WARM_ALARM, 0.2)
    ob = Kit().ball((-0.052, -0.042, 1.455), 0.018, am, 14).ob("alarm_dot")
    cling(S, ob, "ben", "neck")
    glowing(S, am, lambda g: 0.2 + 8.5 * ramp(g, f_alarm - 4, f_alarm + 4) * (0.55 + 0.45 * math.sin((g - f_alarm) / FPS * 14.0)))
    key_light((-0.85, -1.65, 1.72), (0.0, 0.88, 1.45), 68, (1.0, 0.84, 0.68), 1.3)
    rim_light((1.35, 1.85, 1.95), (0.0, 0.88, 1.45), 40, (0.54, 0.74, 1.0), 1.1)


# ================================================================ C15: Hành lang & đồng hồ 10 giây
def hall(S):
    f0, f_ten = S.f("C15", 0), S.f("C15", "ten")
    base = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.4))
    m = patch_move(
        base,
        lambda f: {
            "pel": (0.0, 0.0, 0.89 + 0.010 * math.sin(f / FPS * 2.2)),
            "sp": (6, 0, -3), "ch": (4, 0, -4),
            "headr": (10, 0, -10),
        },
        ("pel", "sp", "ch", "headr"),
        root=lambda _g: xform((0.68, -2.55, 0.0), (0, 0, -0.58)),
    )
    S.person(
        "ben", look=BEN, seed=7,
        keys=[(f0, face("tired", 0.82, shut=0.55), 1), (f_ten, face("focus", 0.62, shut=0.25), 10)],
        **m,
    )
    _courier_outside(S)
    S.track("clock", lambda _g: Vector((0.18, -1.15, 2.02)))
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_door_front(S, doorbell_fn=lambda _g: 5.5)
    # Tường hành lang mảnh gần Ben + đồng hồ tường hiện đại kim giây quét rõ 10 giây
    wall_m = places.plaster("hall_wall", (0.58, 0.55, 0.50))
    Kit().box((1.35, 0.14, 2.75), (0.18, -1.06, 1.375), wall_m, 0.008).ob("hall_divider")
    clk = Q.wall_clock(S, seconds=lambda g: (g - f0) / FPS * 1.4, name="hall_clock", style="modern", start=36600.0)
    clk.root.location = (0.18, -1.14, 2.02)
    _outside_street_cars(S)
    key_light((-0.95, -3.45, 2.05), (0.68, -2.55, 1.42), 78, (1.0, 0.84, 0.66), 1.5)
    key_light((-0.35, -2.10, 2.15), (0.18, -1.14, 2.02), 45, (1.0, 0.90, 0.78), 1.0)
    rim_light((1.65, -3.95, 2.15), (0.68, -2.55, 1.42), 38, (0.58, 0.76, 1.0), 1.2)


# ================================================================ C16: Khoảng hụt bắt kịp
def catchup(S):
    f0, f_gap, f_up = S.f("C16", 0), S.f("C16", "gap"), S.f("C16", "catches")
    base = moves.stand("relaxed", seed=7).plus(moves.idle("relaxed", 7, look=False, k=0.45))

    def drive(f):
        rel = ramp(f, f_up - 8, f_up + 20)
        return {
            "pel": (0.0, 0.0, lerp(0.90, 0.94, rel)),
            "sp": (lerp(6, 0, rel), 0, 0),
            "ch": (lerp(4, 0, rel), 0, 0),
            "headr": (lerp(10, -2, rel), 0, lerp(-8, 0, rel)),
        }

    m = patch_move(base, drive, ("pel", "sp", "ch", "headr"), root=lambda _g: xform((0.68, -2.45, 0.0), (0, 0, -0.25)))
    S.person(
        "ben", look=BEN, seed=7,
        keys=[
            (f0, face("tired", 0.78, shut=0.45), 1),
            (f_gap, face("doubt", 0.65), 8),
            (f_up, face("surprise", 0.72), 6),
            (f_up + 20, face("relief", 0.85, grin=0.45), 10),
        ],
        **m,
    )
    _friends(S, f0, f0 + 130, peek=True)
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_door_front(S, doorbell_fn=lambda _g: 4.5)
    # Máu ấm dâng từ cổ áo lên mặt theo 3 nhịp tim chắc (nằm gọn mặt trước cổ, không xuyên ra sau gáy/tóc)
    neck_m = lit("catch_neck", RED, 2.2)
    face_m = lit("catch_face", WARM_ALARM, 0.05)
    neck_ob = Kit().tube([(-0.036, -0.056, 1.38), (-0.038, -0.052, 1.48)], 0.008, neck_m, n=10).ob("catch_neck_L")
    neck_ob2 = Kit().tube([(0.036, -0.056, 1.38), (0.038, -0.052, 1.48)], 0.008, neck_m, n=10).ob("catch_neck_R")
    head_ob = Kit().ball((0.0, -0.095, 1.56), 0.024, face_m, 12, (1.2, 0.45, 0.95)).ob("catch_head_glow")
    for o in (neck_ob, neck_ob2):
        cling(S, o, "ben", "neck")
    cling(S, head_ob, "ben", "head")
    glowing(S, neck_m, lambda g: 1.5 + 2.4 * pulse(g / FPS, 88))
    glowing(S, face_m, lambda g: 0.0 + 1.8 * ramp(g, f_up - 10, f_up + 18) * (0.75 + 0.25 * pulse(g / FPS, 92)))
    key_light((0.35, -3.75, 1.88), (0.68, -2.45, 1.52), 58, (1.0, 0.85, 0.68), 1.4)
    rim_light((1.60, -1.65, 2.02), (0.68, -2.45, 1.52), 40, (0.56, 0.76, 1.0), 1.2)


# ================================================================ C21: Mẹo nâng gối tại sofa
def knees_home(S):
    f0, f_sit, f_kn, f_st = S.f("C21", 0), S.f("C21", "sit"), S.f("C21", "knees"), S.f("C21", "then")
    seat = 0.43
    sit_p = moves.seat_pose(seat, 0.0, look=(0.0, -3.5, 1.25))
    stand_m = moves.sit_to_stand(f_st - 4, dur=34, seat=seat, dizzy=0.0, at=(0.0, 1.15, 0.0), yaw=0.0, sole=0.0)

    def drive(f):
        if f >= f_st - 4:
            return stand_m.pose(f)
        k_on = ramp(f, f_kn - 6, f_kn + 6) * (1.0 - ramp(f, f_st - 10, f_st - 4))
        ph = (f - f_kn) / FPS * 6.2
        s_val = 0.5 + 0.5 * math.sin(ph)
        d = dict(sit_p)
        d["pel"] = (0.0, 0.0, seat + 0.088 + 0.01 * math.sin(ph * 2.0) * k_on)
        d["ftR"] = (-0.115, -0.34, 0.028 + 0.19 * s_val * k_on)
        d["ftL"] = (0.120, -0.34, 0.028 + 0.19 * (1.0 - s_val) * k_on)
        d["sp"] = (lerp(18, 4, ramp(f, f0, f_sit + 12)), 0, 0)
        return d

    m = moves.Move(sit_p, drive_of(drive, ("pel", "ftR", "ftL", "sp", "pelr", "ch", "haR", "haL", "onR", "onL")), lambda _g: xform((0.0, 1.15, 0.0), (0, 0, 0.0)))
    S.person(
        "ben", look=BEN, seed=7,
        keys=[(f0, face("focus", 0.65), 1), (f_kn, face("joy", 0.55), 8), (f_st + 12, face("relief", 0.8), 10)],
        **m,
    )
    _friends(S, f_kn - 2, f_st + 25, copy_knees=True)
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_tv(S, mode="giraffe")
    make_door_front(S, doorbell_fn=lambda g: 0.4 + 7.5 * (0.5 + 0.5 * math.sin(g / FPS * 9.0)))
    make_popcorn_bowl((0.0, 0.58, 0.43), jump_fn=lambda g: 0.032 * max(0.0, math.sin((g - f_kn) / FPS * 12.4)) * ramp(g, f_kn, f_kn + 6) * (1.0 - ramp(g, f_st - 4, f_st + 2)), S=S, name="sofa_popcorn")
    make_dog(S, (0.55, -0.05, 0.016), yaw=0.28)
    key_light((-0.85, -1.95, 1.85), (0.0, 0.95, 1.15), 76, (1.0, 0.85, 0.68), 1.5)
    rim_light((1.40, 1.95, 2.05), (0.0, 0.95, 1.15), 42, (0.56, 0.76, 1.0), 1.2)


# ================================================================ C22: Đi nhanh lấy pizza, quay lại sofa lặp vòng
def loop_end(S):
    f0, f_blood, f_start, f_end = S.f("C22", 0), S.f("C22", "blood"), S.f("C22", "start"), S.film[-1]
    walk_out = moves.walk(1.18, frm=(0.56, 0.25), to=(0.95, -2.05), start=f0, seed=7, sole=0.0)
    sit_back = moves.stand_to_sit(f_end - 34, dur=28, seat=0.43, at=(0.0, 1.15, 0.0), yaw=0.0, sole=0.0)
    m = moves.chain(walk_out, (f_end - 36, sit_back, 1))
    S.person(
        "ben", look=BEN, seed=7,
        keys=[(f0, face("focus", 0.6), 1), (f_blood, face("joy", 0.72), 8), (f_start, face("relief", 0.82), 8), (f_end - 4, face("calm", 0.7), 6)],
        **m,
    )
    _friends(S, f0, f_end)
    _courier_outside(S, wave_f=f_start - 8, box_stay=False)
    S.track("door_box", lambda _g: Vector((1.55, -3.95, 1.18)))
    if S.ghost:
        return
    places.flat(S, time="evening", tv=False, coffee=True)
    make_tv(S, mode="giraffe")
    make_door_front(S, open_fn=lambda g: -1.15 * ramp(g, f_blood, f_blood + 20) * (1.0 - ramp(g, f_end - 34, f_end - 12)), doorbell_fn=lambda _g: 0.6)
    make_popcorn_bowl((0.46, 0.90, 0.44), S=S, name="sofa_popcorn")
    make_dog(S, (-0.28, 0.06, 0.016), yaw=0.22)
    box = make_pizza_box(steam_on=True, S=S, name="ben_pizza")
    S.move(box, lambda g: S.bone("ben", "handL", g) @ Matrix.Translation(J["haL"] + Vector((0.04, -0.14, 0.02))) if g >= f_start - 10 and g < f_end - 22 else Matrix.Translation((0, 0, -5)), scale=True)
    make_blood_rig(
        S, "ben",
        level_fn=lambda g: lerp(0.55, 0.96, ramp(g, f0, f_blood + 12)),
        power_fn=lambda g: 2.2 + 2.2 * ramp(g, f0 + 4, f_blood + 14) * (1.0 - 0.85 * ramp(g, f_start + 8, f_end - 10)),
        width=1.08, name="loop_bv",
    )
    _outside_street_cars(S)
    key_light((-0.85, -1.95, 1.85), (0.2, 0.5, 1.25), 75, (1.0, 0.85, 0.68), 1.5)
    rim_light((1.40, 1.95, 2.05), (0.2, 0.5, 1.25), 42, (0.56, 0.76, 1.0), 1.2)
