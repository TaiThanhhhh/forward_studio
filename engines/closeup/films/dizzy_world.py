"""D-057 — sân khấu thế giới của phim dizzy: thảo nguyên hươu cao cổ (C07–C09), trạm vũ trụ (C17), bãi hạ cánh (C18), phòng thí nghiệm (C19–C20)."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from dizzy_kit import (
    ASTRO_CREW,
    ASTRO_LAND,
    ASTRO_SPACE,
    BEN,
    COOL_BLUE,
    FPS,
    HELPER1,
    HELPER2,
    MEDIC,
    PLASMA,
    RED,
    RES,
    TAU,
    VOL,
    VOL2,
    VOL3,
    cling,
    drive_of,
    face,
    glowing,
    key_light,
    lerp,
    lit,
    patch_move,
    pulse,
    ramp,
    rim_light,
    xform,
)
from mathutils import Matrix, Vector
from props import Kit, col, empty, grain


def _giraffe_mat():
    """Hoa văn da hươu cao cổ màu vàng nâu có mảng đốm rõ nét."""
    return grain("giraffe_hide", (0.24, 0.10, 0.03), (0.82, 0.62, 0.28), scale=2.2, bump=0.22, rough=0.72)


def make_giraffe(S, at=(0.0, 2.2, 0.0), yaw=1.45, neck_fn=None, walk_fn=None, show_heart=False, show_shin=False, name="giraffe"):
    """Hươu cao cổ cách điệu-tả thực cao ~4.8m, cổ khớp xoay mượt, chân dài xoay đúng từ khớp hông/vai."""
    hide = _giraffe_mat()
    dark = col(f"{name}_dark", (0.14, 0.075, 0.03), rough=0.65)
    root = empty(name, at)

    # Thân hươu + bốn chân dài (xoay quanh khớp hông/vai ở z=2.18 để không tách rời khỏi thân)
    bk = Kit()
    bk.ball((0.0, 0.0, 2.42), 0.72, hide, 20, (0.78, 1.55, 0.85))
    bk.ball((0.0, -0.62, 2.66), 0.54, hide, 18, (0.75, 0.90, 1.05))
    bk.tube([(0.0, 0.95, 2.38), (0.0, 1.18, 1.85), (0.0, 1.24, 1.48)], 0.04, dark, n=8, radii=[1.1, 0.8, 1.4])
    legs = []
    for q, sx, sy in (("fl", -0.28, -0.68), ("fr", 0.28, -0.68), ("bl", -0.26, 0.74), ("br", 0.26, 0.74)):
        lk = Kit()
        lk.ball((0.0, 0.0, 0.0), 0.145, hide, 12, (0.95, 1.05, 1.15))
        lk.tube([(0.0, 0.0, 0.0), (0.0, 0.0, -1.02), (0.0, 0.0, -2.10)], 0.105, hide, n=12, radii=[1.30, 0.70, 0.54])
        lk.lathe([(0.0, -2.18), (0.085, -2.18), (0.072, -2.07), (0.0, -2.06)], dark, n=12)
        leg_ob = lk.ob(f"{name}_leg_{q}", root, (sx, sy, 2.18))
        legs.append((leg_ob, sx, sy))
    bk.ob(f"{name}_body", root)

    # Cổ xoay ở gốc vai (0, -0.78, 2.75) + bờm cong bám sát gáy
    neck_piv = empty(f"{name}_neck_piv", (0.0, -0.78, 2.75), root)
    nk = Kit()
    nk.tube([(0.0, 0.0, 0.0), (0.0, -0.18, 1.05), (0.0, -0.34, 2.15)], 0.19, hide, n=18, radii=[1.22, 0.92, 0.64])
    nk.tube([(0.0, 0.20, 0.04), (0.0, -0.02, 1.05), (0.0, -0.22, 2.12)], 0.042, dark, n=8, radii=[1.1, 1.0, 0.8])
    nk.ball((0.0, -0.46, 2.28), 0.17, hide, 16, (0.78, 1.48, 0.85))
    nk.ball((0.0, -0.68, 2.20), 0.095, dark, 12, (0.85, 1.35, 0.78))
    for s in (-1, 1):
        nk.tube([(s * 0.07, -0.38, 2.40), (s * 0.08, -0.38, 2.58)], 0.022, dark, n=8)
        nk.ball((s * 0.14, -0.36, 2.36), 0.065, hide, 10, (1.2, 0.5, 0.75))
    neck_ob = nk.ob(f"{name}_neck", neck_piv)

    def root_mx(g):
        dx = walk_fn(g) if walk_fn else 0.0
        return xform((at[0] + dx, at[1], at[2]), (0, 0, yaw))

    S.move(root, root_mx)
    S.move(neck_piv, lambda g: Matrix.Translation((0.0, -0.78, 2.75)) @ Matrix.Rotation(neck_fn(g) if neck_fn else -0.25, 4, "X"))
    if walk_fn:
        for i, (lob, sx, sy) in enumerate(legs):
            ph = 0.0 if i in (0, 3) else math.pi
            S.move(lob, lambda g, sx=sx, sy=sy, ph=ph: Matrix.Translation((sx, sy, 2.18)) @ Matrix.Rotation(0.18 * math.sin(g / FPS * 3.4 + ph), 4, "X"))

    # Tim đặt gốc (0,0,0) rồi S.move tới ngực để không bị cộng đôi vị trí!
    if show_heart:
        hm = lit("g_heart_glow", RED, 2.4)
        h_ob = Kit().ball((0.0, 0.0, 0.0), 0.24, hm, 18, (0.95, 1.12, 1.10)).ob(f"{name}_heart", root)
        S.move(h_ob, lambda g: xform((0.0, -0.62, 2.52), (0, 0, 0), (1.0 + 0.12 * pulse(g / FPS, 62),) * 3), scale=True)
        cm = lit("g_neck_pulse", RED, 2.6)
        Kit().tube([(0.0, -0.10, 0.02), (0.0, -0.28, 1.05), (0.0, -0.42, 2.15)], 0.045, cm, n=10).ob(f"{name}_artery", neck_piv)
        glowing(S, cm, lambda g: 1.4 + 2.4 * pulse(g / FPS, 62))
    if show_shin:
        sm = lit("g_shin_fluid", PLASMA, 2.4)
        Kit().tube([(0.0, -0.09, -1.96), (0.0, -0.09, -0.85)], 0.044, sm, n=10).ob(f"{name}_shin_col", legs[0][0])
        glowing(S, sm, lambda g: 1.5 + 2.0 * (0.5 + 0.5 * math.sin(g / FPS * 4.5)))

    return root, neck_piv, neck_ob, legs[0][0]


# ================================================================ C07: Hươu cao cổ uống nước ngẩng đầu
def savanna_drink(S):
    _f0, f_g, f_f = S.f("C07", 0), S.f("C07", "giraffe"), S.f("C07", "faint")
    S.track("giraffe_head", lambda g: Vector((-0.55, 2.4, lerp(1.15, 4.45, ramp(g, f_g - 6, f_f + 16)))))
    if S.ghost:
        return
    places.savanna(S, time="golden", water=True, herd=True)
    # Ngẩng cổ mượt từ mặt nước (góc +1.75 rad) lên trời (-0.22 rad)
    make_giraffe(S, (0.35, 2.6, 0.0), yaw=1.45, neck_fn=lambda g: lerp(1.72, -0.22, ramp(g, f_g - 8, f_f + 18)))
    # Giọt nước văng vàng dưới nắng
    drop_m = lit("water_drop", (0.98, 0.90, 0.72), 2.4)
    rnd = R.rng(31)
    for i in range(16):
        vx, vy, vz = rnd.uniform(-0.8, 0.8), rnd.uniform(-0.6, 0.6), rnd.uniform(1.8, 3.6)
        ob = Kit().ball((0, 0, 0), rnd.uniform(0.024, 0.048), drop_m, 8).ob(f"drop_{i}")
        def mv(g, vx=vx, vy=vy, vz=vz):
            t = max(0.0, (g - f_g + 4) / FPS)
            if t <= 0:
                return Vector((0, 0, -5))
            return Vector((-0.55 + vx * t, 2.4 + vy * t, max(0.0, 0.9 + vz * t - 4.9 * t * t)))
        S.move(ob, mv)


# ================================================================ C08: So sánh áp lực máu 2x với Ben
def savanna_press(S):
    f0, f_twice = S.f("C08", 0), S.f("C08", "twice")
    m = moves.stand("curious", seed=7).plus(moves.idle("curious", 7, look=False, k=0.45))
    m = patch_move(m, root=lambda _g: xform((1.65, 1.35, 0.0), (0, 0, -0.25)))
    S.person("ben", look=BEN, seed=7, keys=[(f0, face("surprise", 0.72), 1)], **m)
    S.track("gheart", lambda _g: Vector((-0.55, 2.0, 2.55)))
    S.track("compare", lambda _g: Vector((0.35, 1.8, 2.15)))
    if S.ghost:
        return
    places.savanna(S, time="golden", water=True, herd=True)
    make_giraffe(S, (-0.35, 2.2, 0.0), yaw=1.42, neck_fn=lambda _g: -0.20, show_heart=True)
    # Hai cột ánh sáng đỏ song song để so sánh: hươu cao gấp đôi người!
    col_m = lit("press_bar", RED, 1.8)
    g_bar = Kit().tube([(0.0, 0.0, 0.0), (0.0, 0.0, 3.4)], 0.070, col_m, n=14).ob("g_press_bar", at=(0.58, 1.65, 0.12))
    h_bar = Kit().tube([(0.0, 0.0, 0.0), (0.0, 0.0, 1.68)], 0.070, col_m, n=14).ob("h_press_bar", at=(1.02, 1.65, 0.12))
    S.move(g_bar, lambda g: xform((0.58, 1.65, 0.12), (0, 0, 0), (1, 1, max(0.05, ramp(g, f_twice - 12, f_twice + 12)))), scale=True)
    S.move(h_bar, lambda g: xform((1.02, 1.65, 0.12), (0, 0, 0), (1, 1, max(0.05, ramp(g, f_twice - 12, f_twice + 12)))), scale=True)
    key_light((1.6, -1.8, 2.2), (1.65, 1.35, 1.45), 65, (1.0, 0.86, 0.68), 1.6)


# ================================================================ C09: Da chân căng như tất bó + tất tụt của Ben
def savanna_skin(S):
    f0, _f_skin, _f_up = S.f("C09", 0), S.f("C09", "skin"), S.f("C09", "up")
    m = moves.stand("waiting", seed=7).plus(moves.idle("relaxed", 7, look=False, k=0.4))
    m = patch_move(m, lambda _f: {"headr": (28, 0, 10)}, ("headr",), root=lambda _g: xform((1.45, 1.15, 0.0), (0, 0, 0.15)))
    S.person("ben", look=BEN, seed=7, keys=[(f0, face("doubt", 0.72), 1)], **m)
    S.track("ghoof", lambda g: Vector((-0.65 + (g - f0) * 0.008, 1.65, 0.55)))
    S.track("gshin", lambda g: Vector((-0.65 + (g - f0) * 0.008, 1.65, 0.82)))
    if S.ghost:
        return
    places.savanna(S, time="golden", water=True, herd=False)
    make_giraffe(S, (-0.35, 2.0, 0.0), yaw=1.42, neck_fn=lambda _g: -0.25, walk_fn=lambda g: (g - f0) * 0.008, show_shin=True)
    # Tất tụt hài hước quanh cổ chân Ben
    sock_m = col("droop_sock", (0.76, 0.72, 0.64), rough=0.85)
    sk = Kit().lathe([(0.056, 0.04), (0.068, 0.06), (0.060, 0.09), (0.052, 0.11)], sock_m, n=16).ob("droopy_sock")
    cling(S, sk, "ben", "shinR")
    key_light((1.45, -1.65, 1.05), (1.45, 1.15, 0.22), 55, (1.0, 0.85, 0.68), 1.3)


# ================================================================ C17: Trạm vũ trụ & tĩnh mạch tay mất 15% dịch
def space_station(S):
    f0, f_shed, f_fif = S.f("C17", 0), S.f("C17", "shed"), S.f("C17", "fifteen")
    # Phi hành gia lơ lửng ngay giữa khoang trắng (mặt sáng hướng về máy & cửa sổ Trái Đất)
    def astro_root(g):
        t = (g - f0) / FPS
        return xform((lerp(-0.18, 0.14, ramp(g, f0, f_shed + 20)), 0.18 + 0.04 * math.sin(t), -0.92 + 0.05 * math.cos(t * 1.1)), (0.14, -0.10 + 0.06 * math.sin(t * 0.9), -0.35))

    fl = moves.stand("relaxed", seed=5, pose="ELEVATOR_FLOAT")
    m = patch_move(fl, root=astro_root)
    S.person("astro", look=ASTRO_SPACE, seed=5, keys=[(f0, face("calm", 0.78), 1)], **m)
    # Phi hành gia thứ hai đạp xe tập phía sau xa
    S.person("crew", look=ASTRO_CREW, seed=9, extra=True, keys=[(f0, face("focus", 0.6), 1)], **moves.stand("relaxed", seed=9, at=(-0.45, 2.85, -0.95), yaw=22.0))
    S.track("astro", lambda g: S.joint("astro", "chest", g))
    if S.ghost:
        return
    places.station(S)
    # Khuôn cảnh bên trong tĩnh mạch tay đặt ở x=2.82 (ngoài khoang, cắt sang ở từ "shed")
    vein_m = R.flesh("sp_vein", (0.12, 0.05, 0.16), (0.34, 0.14, 0.36), scale=20, bump=0.22, rough=0.28, wet=0.85)
    v_ob = Kit().lathe([(0.30, -1.0), (0.30, 1.5)], vein_m, n=32).ob("arm_vein_tube", at=(2.82, 0.45, 0.0))
    v_ob.rotation_euler = (math.pi / 2, 0, 0)
    S.move(v_ob, lambda g: xform((2.82, 0.45, 0.0), (math.pi / 2, 0, 0), (lerp(1.0, 0.74, ramp(g, f_shed, f_fif + 20)), lerp(1.0, 0.74, ramp(g, f_shed, f_fif + 20)), 1.0)), scale=True)
    # Dịch plasma vàng nhạt rút dần đi khi tới từ "fifteen"
    pl_m = lit("plasma_drop", PLASMA, 1.6)
    rnd = R.rng(41)
    for i in range(28):
        a, rad = rnd.uniform(0, TAU), rnd.uniform(0.05, 0.22)
        y_off = rnd.uniform(-0.8, 1.3)
        ob = Kit().ball((0, 0, 0), rnd.uniform(0.018, 0.032), pl_m, 8).ob(f"pl_{i}")
        S.move(ob, lambda g, a=a, rad=rad, y_off=y_off: Vector((2.82 + rad * math.cos(a) + (0.9 * ramp(g, f_shed + 6, f_fif + 26) * math.cos(a)), 0.45 + ((y_off + g * 0.025) % 2.0) - 0.8, rad * math.sin(a) + (0.9 * ramp(g, f_shed + 6, f_fif + 26) * math.sin(a)))))
    glowing(S, pl_m, lambda g: lerp(2.2, 0.22, ramp(g, f_shed + 6, f_fif + 28)))
    # Hồng cầu vẫn chảy trong lòng ống hẹp hơn
    rm = col("sp_rbc", (0.86, 0.05, 0.03), rough=0.22, coat=0.75, glow=0.55)
    cme = Kit().ball((0, 0, 0), 0.032, rm, 12, (1.0, 0.36, 1.0)).mesh("sp_rbc_mesh")
    for i in range(22):
        a, rad, yo = rnd.uniform(0, TAU), rnd.uniform(0.02, 0.14), rnd.uniform(-0.8, 1.2)
        ob = Q.put(f"sr_{i}", cme)
        S.move(ob, lambda g, a=a, rad=rad, yo=yo: Vector((2.82 + rad * math.cos(a), 0.45 + ((yo + g * 0.03) % 2.0) - 0.8, rad * math.sin(a))))
    R.area((2.82, -0.5, 0.25), (2.82, 0.7, 0.0), 16, (1.0, 0.86, 0.68), 0.55).visible_camera = False


# ================================================================ C18: Bãi hạ cánh bình minh, phi hành gia ngất được đỡ
def landing(S):
    f0, f_up, f_faint = S.f("C18", 0), S.f("C18", "standing"), S.f("C18", "faint")
    rise = moves.sit_to_stand(f0 - 12, dur=42, seat=0.45, dizzy=0.0, at=(0.0, 0.0, 0.0), yaw=0.0, sole=moves.SHOE)

    def drive(f):
        d = rise.pose(f)
        slump = ramp(f, f_faint - 8, f_faint + 18)
        d["pel"] = (d["pel"][0], d["pel"][1], d["pel"][2] - 0.28 * slump)
        d["pelr"] = (d["pelr"][0] + 18 * slump, 0, 0)
        d["sp"] = (d["sp"][0] + 14 * slump, 0, 0)
        d["headr"] = (18 * slump, 0, 12 * slump)
        return d

    m = patch_move(rise, drive, ("pel", "pelr", "sp", "headr"))
    S.person(
        "astro", look=ASTRO_LAND, seed=5,
        keys=[(f0, face("joy", 0.55), 1), (f_up, face("surprise", 0.62), 8), (f_faint, face("tired", 0.9, shut=0.92), 6)],
        **m,
    )
    # Hai nhân viên cứu hộ đỡ sát hai bên + bác sĩ quỳ bên cạnh
    for nm, lk, sx in (("h1", HELPER1, -0.56), ("h2", HELPER2, 0.56)):
        hm = moves.stand("waiting", seed=12, at=(sx, 0.05, 0.0), yaw=-sx * 38.0).plus(moves.idle("waiting", 12, look=False, k=0.4))
        S.person(nm, look=lk, seed=12, extra=True, keys=[(f0, face("focus", 0.65), 1)], **hm)
    S.person("medic", look=MEDIC, seed=15, extra=True, base=moves.KNEEL, at=(-0.92, -0.45, 0.0), yaw=-52.0)
    if S.ghost:
        return
    places.savanna(S, time="sunrise", water=False, herd=False)
    # Khoang tàu đổ bộ cháy xém nằm nghiêng + dù sọc phía sau
    scorch = grain("capsule_scorch", (0.08, 0.075, 0.072), (0.34, 0.30, 0.26), scale=2.2, bump=0.5, rough=0.68, metal=0.4)
    cap = Kit().lathe([(0.0, 0.0), (1.15, 0.0), (1.28, 0.65), (0.95, 1.45), (0.42, 1.95), (0.0, 2.02)], scorch, n=28).ob("capsule", at=(2.6, 5.2, 0.95))
    cap.rotation_euler = (1.22, 0.35, -0.4)
    chute_m = col("chute_stripe", (0.86, 0.38, 0.14), rough=0.82)
    Kit().ball((-3.2, 8.2, 0.5), 2.8, chute_m, 18, (1.45, 0.85, 0.35)).ob("parachute")
    # Cánh quạt trực thăng xa chậm dần
    heli = empty("far_heli", (-6.5, 18.0, 0.6))
    blk = col("heli_blk", (0.08, 0.09, 0.11), rough=0.4, metal=0.6)
    Kit().ball((0, 0, 0.8), 1.0, blk, 12, (2.2, 0.9, 0.8)).ob("heli_body", heli)
    blades = Kit().box((7.5, 0.16, 0.04), (0, 0, 1.85), blk).ob("heli_blades", heli)
    S.move(blades, lambda g: Matrix.Translation((0, 0, 1.85)) @ Matrix.Rotation(g * 0.28, 4, "Z"))
    # Máu tụ nhanh xuống chân khi đứng dậy
    bv_m = lit("land_bv", RED, 2.8)
    for q, sx in (("R", -1), ("L", 1)):
        ob = Kit().tube([(sx * 0.095, -0.055, 0.48), (sx * 0.095, -0.045, 0.12)], 0.015, bv_m, n=10).ob(f"land_calf_{q}")
        cling(S, ob, "astro", f"shin{q}")
    glowing(S, bv_m, lambda g: 0.6 + 3.6 * ramp(g, f_up - 4, f_faint))
    key_light((-1.2, -2.5, 1.85), (0.0, 0.0, 1.15), 68, (1.0, 0.84, 0.66), 1.6)


# ================================================================ C19: Phòng lab, nâng gối trước khi đứng
def study_knees(S):
    f0, f_ra = S.f("C19", 0), S.f("C19", "raised")
    seat = 0.47
    sit_p = moves.seat_pose(seat, moves.SHOE, look=(0.0, -3.0, 1.25))

    def drive(f):
        k_on = ramp(f, f0 + 4, f0 + 18)
        ph = (f - f0) / FPS * 5.8
        sv = 0.5 + 0.5 * math.sin(ph)
        d = dict(sit_p)
        d["ftR"] = (-0.115, -0.34, 0.025 + 0.21 * sv * k_on)
        d["ftL"] = (0.120, -0.34, 0.025 + 0.21 * (1.0 - sv) * k_on)
        d["pel"] = (0.0, 0.0, seat + 0.088)
        return d

    m = moves.Move(sit_p, drive_of(drive, ("pel", "ftR", "ftL")), lambda _g: xform((0.0, 0.0, 0.0), (0, 0, 0.0)))
    S.person(
        "vol", look={
            **VOL,
            "xray": {"at": ["hipR", "kneeR", "hipL", "kneeL"], "r": 0.16, "amount": [(0, 0.0), (S.l("C19", "raised") - 24, 0.0), (S.l("C19", "raised") - 8, 1.0)], "show": ["muscle", "vessel"], "glass": 0.85},
        },
        seed=23,
        keys=[(f0, face("curious", 0.68), 1), (f_ra, face("joy", 0.52), 10)],
        **m,
    )
    # Nhà nghiên cứu và 2 tình nguyện viên ngồi chờ phía sau
    S.person("res", look=RES, seed=31, extra=True, base=moves.STAND_RELAXED, at=(1.32, 0.65, 0.0), yaw=-54.0)
    S.person("v2", look=VOL2, seed=37, extra=True, base=moves.seat_pose(0.47, moves.SHOE), at=(-2.1, 2.2, 0.0), yaw=26.0)
    S.person("v3", look=VOL3, seed=41, extra=True, base=moves.seat_pose(0.47, moves.SHOE), at=(-1.35, 2.35, 0.0), yaw=-20.0)
    if S.ghost:
        return
    places.sport_lab(S, time="day", treadmill=None, bed=False, plates=True, people=False)
    Q.office_chair((0.08, 0.12, 0.16), "vol_chair").root.location = (0.0, 0.0, 0.0)
    Q.office_chair((0.08, 0.12, 0.16), "v2_chair").root.location = (-2.1, 2.2, 0.0)
    Q.office_chair((0.08, 0.12, 0.16), "v3_chair").root.location = (-1.35, 2.35, 0.0)
    # Cơ đùi phát sáng bơm máu lên ngực mỗi lần nâng gối
    tm = lit("study_thigh_glow", RED, 0.2)
    for q, sx in (("R", -1), ("L", 1)):
        ob = Kit().tube([(sx * 0.092, -0.055, 0.84), (sx * 0.096, -0.048, 0.48)], 0.017, tm, n=10).ob(f"vol_thigh_{q}")
        cling(S, ob, "vol", f"thigh{q}")
    glowing(S, tm, lambda g: 0.2 + 3.4 * ramp(g, f_ra - 4, f_ra + 6) * (0.55 + 0.45 * math.sin(g / FPS * 5.8)))
    key_light((-1.4, -2.2, 1.85), (0.0, 0.0, 0.92), 68, (1.0, 0.90, 0.78), 1.5)


# ================================================================ C20: Đứng lên mượt, đồ thị 2 đường áp suất & nụ cười nhẹ nhõm
def study_graph(S):
    f0, f_less, f_bet = S.f("C20", 0), S.f("C20", "less"), S.f("C20", "better")
    m = moves.sit_to_stand(f0 - 8, dur=32, seat=0.47, dizzy=0.0, at=(0.0, 0.0, 0.0), yaw=0.0, sole=moves.SHOE)
    S.person(
        "vol", look=VOL, seed=23,
        keys=[(f0, face("focus", 0.6), 1), (f_less, face("surprise", 0.68), 8), (f_bet, face("relief", 0.82, grin=0.45), 10)],
        **m,
    )
    S.person("res", look=RES, seed=31, extra=True, base=moves.STAND_RELAXED, at=(1.32, 0.65, 0.0), yaw=-54.0)
    S.track("graph", lambda _g: Vector((-0.62, 1.35, 1.62)))
    if S.ghost:
        return
    places.sport_lab(S, time="day", treadmill=None, bed=False, plates=True, people=False)
    Q.office_chair((0.08, 0.12, 0.16), "vol_chair").root.location = (0.0, 0.0, 0.0)
    # Màn đồ thị sạch KHÔNG CHỮ: đường mờ cũ tụt sâu, đường sáng mới chỉ hơi võng!
    bg_m = col("g_panel", (0.03, 0.045, 0.06), rough=0.18, coat=0.8)
    old_m = lit("g_old_line", (0.58, 0.24, 0.20), 1.4)
    new_m = lit("g_new_line", COOL_BLUE, 3.6)
    gk = Kit().box((1.12, 0.03, 0.68), (-0.62, 1.38, 1.62), bg_m, 0.012)
    xs = np.linspace(-0.46, 0.46, 28)
    old_pts = [(-0.62 + x, 1.355, 1.72 - 0.34 * math.exp(-((x + 0.02) / 0.16) ** 2)) for x in xs]
    new_pts = [(-0.62 + x, 1.352, 1.74 - 0.09 * math.exp(-((x + 0.02) / 0.16) ** 2)) for x in xs]
    gk.tube(old_pts, 0.012, old_m, n=8)
    gk.tube(new_pts, 0.018, new_m, n=10)
    gk.ob("bp_graph")
    glowing(S, new_m, lambda g: 1.5 + 3.8 * ramp(g, f0 + 4, f_less + 8))
    key_light((-0.85, -1.85, 1.92), (0.0, 0.0, 1.48), 72, (1.0, 0.90, 0.78), 1.4)
    rim_light((1.35, 1.45, 2.05), (0.0, 0.0, 1.48), 38, (0.62, 0.80, 1.0), 1.2)
