"""D-057 — sân khấu thế giới của phim dizzy: thảo nguyên hươu cao cổ (C07–C09), trạm vũ trụ (C17), bãi hạ cánh (C18), phòng thí nghiệm (C19–C20)."""
import math

import animals_kit as AN
import body_kit as BK
import bpy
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
    RES,
    VOL,
    VOL2,
    VOL3,
    drain,
    drive_of,
    face,
    glowing,
    key_light,
    lerp,
    lit,
    patch_move,
    ramp,
    rim_light,
    xform,
)
from mathutils import Euler, Matrix, Vector
from props import Kit, col, empty, grain


# ================================================================ C07: Hươu cao cổ uống nước ngẩng đầu
def savanna_drink(S):
    f_g, f_f = S.f("C07", "giraffe"), S.f("C07", "faint")
    at, yaw = Vector((-1.95, 2.05, 0.0)), 1.86
    nod = lambda g: 1.0 - ramp(g, f_g - 10, f_f + 14)   # noqa: E731
    put = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    S.track("muzzle", lambda g: put @ AN.muzzle(nod(g)))
    S.track("mid", lambda g: (put @ AN.muzzle(nod(g))) * 0.5 + (put @ Vector((0, -0.4, 2.3))) * 0.5)
    if S.ghost:
        return
    places.savanna(S, time="golden", water=True, herd=True)
    AN.giraffe(S, at, yaw, neck=nod, drink=True)
    water = R.solid("water_drop", (0.95, 0.97, 1.0), rough=0.02, trans=1.0, ior=1.33)
    rnd = np.random.RandomState(31)
    for _ in range(46):                                                            # nước rớt từ mõm theo đường đầu quét lên
        t0, v, sz = f_g - 6 + rnd.uniform(0, 20), rnd.normal(0, 1, 3), rnd.uniform(0.008, 0.024)
        ob = R.ball((0, 0, 0), 1.0, water, 16)

        def fall(g, t0=t0, v=v, sz=sz):
            t = (g - t0) / FPS
            if t <= 0 or t > 0.9:
                return Matrix.Translation((0, 0, -6)) @ Matrix.Scale(1e-4, 4)
            a, b = put @ AN.muzzle(nod(t0)), put @ AN.muzzle(nod(t0 + 1))
            q = a + ((b - a) * FPS * 0.45 + Vector(v) * 0.35) * t + Vector((0, 0, -4.9 * t * t))
            return Matrix.Translation(q) @ Matrix.Diagonal((sz, sz, sz * 1.5, 1))
        S.move(ob, fall, scale=True)
    for i in range(4):                                                             # vòng sóng lan từ chỗ mõm chạm nước
        ring = Q.Kit().lathe([(0.96, 0.0), (1.0, 0.012), (1.04, 0.0)], water, n=72).ob(f"ripple{i}")
        base = put @ AN.muzzle(1.0)

        def spread(g, i=i, base=base):
            t = ((g - S.film[0]) / FPS + i * 0.45) % 1.8
            return Matrix.Translation((base.x, base.y, -0.135)) @ Matrix.Diagonal((0.10 + 0.75 * t, 0.10 + 0.75 * t, max(0.02, 1 - t / 1.8), 1))
        S.move(ring, spread, scale=True)


# ================================================================ C08: Tim hươu bơm mạnh gấp đôi, so với Ben
def _gauge(S, at, level, name):
    """Huyết áp kế thuỷ ngân kiểu cũ phóng to: bảng gỗ, ống thuỷ tinh, vạch chia, cột máu đỏ dâng tới `level(khung)` mét."""
    wood, iron, ink = places.oak(f"{name}_wood", (0.20, 0.105, 0.05), (0.36, 0.21, 0.11), "Z", 0.4), col("gauge_iron", (0.05, 0.052, 0.056), rough=0.4, metal=0.8), col("gauge_ink", (0.90, 0.88, 0.82), rough=0.5)
    k = Kit().box((0.30, 0.05, 2.55), (0, 0.05, 1.38), wood, 0.012).box((0.46, 0.34, 0.10), (0, 0.05, 0.05), iron, 0.015)
    for i in range(25):
        w = 0.085 if i % 5 == 0 else 0.045
        k.box((w, 0.004, 0.007), (0.052 + w / 2, 0.022, 0.24 + i * 0.09), ink)
    k.lathe([(0.0, 0.10), (0.060, 0.10), (0.060, 0.19), (0.042, 0.215), (0.0, 0.215)], iron, (0, 0, 0), n=28)
    k.lathe([(0.0, 2.50), (0.046, 2.50), (0.046, 2.56), (0.0, 2.58)], iron, (0, 0, 0), n=28)
    k.ob(name, at=at)
    Kit().lathe([(0.036, 0.20), (0.036, 2.50)], Q.clear_glass("gauge_glass", (0.95, 0.97, 0.98)), n=36).ob(f"{name}_tube", at=at)
    red = R.solid(f"{name}_red", (0.70, 0.020, 0.012), rough=0.12, coat=1.0, glow=0.35)
    ob = Kit().lathe([(0.0, 0.0), (0.030, 0.0), (0.030, 0.985), (0.022, 1.0), (0.0, 1.0)], red, n=32).ob(f"{name}_blood")
    S.move(ob, lambda g: Matrix.Translation(Vector(at) + Vector((0, 0, 0.21))) @ Matrix.Diagonal((1, 1, max(0.02, level(g)), 1)), scale=True)


def savanna_press(S):
    f0, f_twice = S.f("C08", 0), S.f("C08", "twice")
    m = moves.stand("curious", seed=7).plus(moves.idle("curious", 7, look=False, k=0.45))
    m = patch_move(m, lambda _f: {"headr": (-16, 0, 14)}, ("headr",), root=lambda _g: xform((2.72, 1.05, 0.0), (0, 0, -0.35)))
    S.person("ben", look=BEN, seed=7, keys=[(f0, face("surprise", 0.72), 1)], **m)
    at, yaw = Vector((-0.45, 2.2, 0.0)), 1.42
    put = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    S.track("gheart", lambda _g: put @ Vector((0, -0.50, 2.36)))
    S.track("gneck", lambda _g: put @ Vector((0, -1.16, 3.55)))
    S.track("compare", lambda _g: Vector((1.10, 1.6, 2.25)))
    if S.ghost:
        return
    places.savanna(S, time="golden", water=True, herd=True)
    n = BK.count(65)
    AN.giraffe(S, at, yaw, see=lambda g: ramp(g, f0 + 6, f0 + 26), beat=n, side=-1)
    kick = lambda g: BK.beats(n(g), 0)[0]   # noqa: E731
    _gauge(S, (1.22, 0.75, 0.0), lambda g: (2.02 + 0.07 * kick(g)) * ramp(g, f_twice - 12, f_twice + 14), "g_gauge")
    _gauge(S, (2.02, 0.75, 0.0), lambda g: (1.00 + 0.04 * kick(g)) * ramp(g, f_twice - 12, f_twice + 8), "b_gauge")
    key_light((2.4, -2.4, 2.6), (1.8, 1.1, 1.3), 90, (1.0, 0.86, 0.68), 1.6)
    key_light((-1.2, -2.2, 3.4), (0.0, 2.2, 2.6), 160, (1.0, 0.88, 0.72), 1.8)


# ================================================================ C09: Da chân căng như tất bó
def savanna_skin(S):
    f0, f_up = S.f("C09", 0), S.f("C09", "up")
    m = moves.stand("waiting", seed=7).plus(moves.idle("relaxed", 7, look=False, k=0.25))
    m = patch_move(m, lambda _f: {"headr": (28, 0, 10)}, ("headr",), root=lambda _g: xform((1.10, 0.10, 0.0), (0, 0, 0.10)))
    S.person("ben", look={**BEN, "bottom": "shorts:#3a4656", "shoes": "kneesocks:#26324c"}, seed=7, keys=[(f0, face("doubt", 0.72), 1)], **m)
    at, yaw = Vector((-1.55, 1.9, 0.0)), 1.5708
    f_push = S.f("C09", "pushing")
    stroll = lambda g: 0.0062 * min(g - f0, f_push - f0 - 12 + 12 * (1 - math.exp(-max(0.0, g - f_push + 12) / 12)))   # noqa: E731  bước chậm dần rồi đứng lại
    put = lambda g: Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Translation((0, -stroll(g), 0))   # noqa: E731
    S.track("knees", lambda g: put(g) @ Vector((0, -0.10, 1.05)))
    S.track("shin", lambda g: put(g) @ Matrix.Translation((-0.20, -0.66, 2.10)) @ Matrix.Rotation(0.27 * math.sin(stroll(g) / 0.62 * math.pi), 4, "X") @ Vector((0.01, 0.0, -1.44)))
    if S.ghost:
        return
    places.savanna(S, time="golden", water=True, herd=False)
    AN.giraffe(S, at, yaw, walk=stroll, see=lambda g: ramp(g, f_push - 6, f_push + 12), up=lambda g: 0.020 * (g - f0) + 0.30 * ramp(g, f_up - 26, f_up + 10))
    key_light((1.7, -1.9, 1.1), (1.10, 0.10, 0.3), 70, (1.0, 0.86, 0.70), 1.2)
    key_light((-1.6, -1.4, 1.5), (-0.9, 1.7, 0.7), 80, (1.0, 0.86, 0.70), 1.2)


# ================================================================ C17: Trạm vũ trụ & tĩnh mạch tay mất 15% dịch
def space_station(S):
    f0, f_shed = S.f("C17", 0), S.f("C17", "shed")
    # Phi hành gia lơ lửng ngay giữa khoang trắng (mặt sáng hướng về máy & cửa sổ Trái Đất)
    def astro_root(g):
        t = (g - f0) / FPS
        turn = Euler((0.42 + 0.05 * math.sin(t * 0.7), -0.52 + 0.12 * t / 3, -0.42), "XYZ").to_matrix().to_4x4()
        chest = Vector((lerp(-0.12, 0.16, ramp(g, f0, f_shed + 20)), 0.20 + 0.04 * math.sin(t), 0.33 + 0.05 * math.cos(t * 1.1)))
        return Matrix.Translation(chest) @ turn @ Matrix.Translation((0, 0, -1.28))

    fl = moves.stand("relaxed", seed=5, pose="ELEVATOR_FLOAT")
    m = patch_move(fl, root=astro_root)
    S.person("astro", look=ASTRO_SPACE, seed=5, keys=[(f0, face("calm", 0.78), 1)], **m)
    # Phi hành gia thứ hai đạp xe tập phía sau xa
    S.person("crew", look=ASTRO_CREW, seed=9, extra=True, keys=[(f0, face("focus", 0.6), 1)], **patch_move(moves.stand("relaxed", seed=9, pose="ELEVATOR_FLOAT"), root=lambda g: Matrix.Translation((-0.42, 2.85, 0.40)) @ Euler((-0.30, 0.95, 0.4 + 0.004 * (g - f0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0, 0, -1.1))))
    S.track("astro", lambda g: S.joint("astro", "chest", g))
    if S.ghost:
        return
    places.station(S)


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
    # Hai nhân viên cứu hộ mỗi người một bên: một tay dưới nách, một tay sau lưng, hạ theo khi phi hành gia sụp xuống
    for nm, lk, sx in (("h1", HELPER1, -1), ("h2", HELPER2, 1)):
        at, yaw = Vector((sx * 0.60, 0.06, 0.0)), -sx * 62.0
        back = (Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")).inverted()

        def hold(f, sx=sx, back=back):
            low = ramp(f, f0 - 10, f_up + 6)
            z = lerp(0.88, 1.20, low) - 0.27 * ramp(f, f_faint - 8, f_faint + 18)
            front, rear = back @ Vector((sx * 0.235, -0.13, z)), back @ Vector((sx * 0.20, 0.17, z - 0.02))
            a, b = (front, rear) if sx < 0 else (rear, front)
            lean = 10 + 16 * ramp(f, f_faint - 8, f_faint + 18)
            return {"haR": tuple(a), "haL": tuple(b), "sp": (lean, 0, 0), "headr": (8, 0, 0)}
        hm = patch_move(moves.stand("waiting", seed=12, at=tuple(at), yaw=yaw), hold, ("haR", "haL", "sp", "headr"))
        S.person(nm, look=lk, seed=12, extra=True, keys=[(f0, face("focus", 0.65), 1), (f_faint, face("fear", 0.5), 8)], **hm)
    S.person("medic", look=MEDIC, seed=15, extra=True, base=moves.KNEEL, at=(-0.92, -0.45, 0.0), yaw=-52.0)
    if S.ghost:
        return
    places.savanna(S, time="sunrise", water=False, herd=False, wood=False)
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
    key_light((-1.2, -2.5, 1.85), (0.0, 0.0, 1.15), 68, (1.0, 0.84, 0.66), 1.6)


# ================================================================ C19: Phòng lab, nâng gối trước khi đứng
def study_knees(S):
    f0, f_ra = S.f("C19", 0), S.f("C19", "raised")
    seat = 0.47
    sit_p = moves.seat_pose(seat, moves.SHOE, look=(0.0, -3.0, 1.25))

    def drive(f):
        k_on = ramp(f, f0 + 4, f0 + 18)
        ph = (f - f0) / FPS * 5.8
        up_r, up_l = max(0.0, math.sin(ph)) * k_on, max(0.0, -math.sin(ph)) * k_on     # một chân nhấc, chân kia chống đất
        d = dict(sit_p)
        d["ftR"] = (-0.115, -0.34 + 0.05 * up_r, 0.025 + 0.22 * up_r)
        d["ftL"] = (0.120, -0.34 + 0.05 * up_l, 0.025 + 0.22 * up_l)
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
    # Mỗi lần gối nhấc lên, một đợt máu sáng chạy từ đùi lên bụng trong mạch thật
    drain(S, "vol", level=lambda g: 0.50 + 0.75 * (((g - f0) / FPS * 5.8 / math.pi) % 1.0), amp=lambda g: 2.6 * ramp(g, f_ra - 10, f_ra + 6), band=0.12)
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
    # Màn hình đo huyết áp: đường đỏ mờ (đứng dậy thường) tụt sâu, đường xanh (nâng gối trước) chỉ hơi võng, vẽ dần theo lời
    bg_m, edge_m = col("g_panel", (0.010, 0.014, 0.020), rough=0.65), col("g_frame", (0.05, 0.055, 0.062), rough=0.4, metal=0.5)
    grid_m = lit("g_grid", (0.20, 0.30, 0.36), 0.22)
    old_m, new_m = lit("g_old_line", (1.0, 0.22, 0.12), 1.5), lit("g_new_line", COOL_BLUE, 3.6)
    c, w, h = Vector((-0.62, 1.38, 1.62)), 1.16, 0.72
    gk = Kit().box((w + 0.05, 0.035, h + 0.05), tuple(c + Vector((0, 0.012, 0))), edge_m, 0.014).box((w, 0.03, h), tuple(c), bg_m, 0.004)
    for i in range(11):
        gk.box((0.0018, 0.002, h - 0.10), (c.x - 0.50 + i * 0.10, c.y - 0.016, c.z), grid_m)
    for i in range(7):
        gk.box((w - 0.14, 0.002, 0.0018), (c.x, c.y - 0.016, c.z - 0.30 + i * 0.10), grid_m)
    gk.ob("bp_graph")
    xs = np.linspace(-0.50, 0.50, 220)
    dip = lambda x, k: k * np.where(x < -0.12, np.exp(-((x + 0.12) / 0.075) ** 2), np.exp(-((x + 0.12) / 0.24) ** 2)) + 0.006 * np.sin(x * 190)   # noqa: E731  rơi nhanh, hồi chậm, gợn theo nhịp tim
    for nm, mt, k, r, a, b in (("old", old_m, 0.42, 0.0062, f0 - 14, f0 + 14), ("new", new_m, 0.13, 0.0085, f0 + 8, f_less + 12)):
        pts = [Vector((c.x + x, c.y - 0.022, c.z + 0.19 - d)) for x, d in zip(xs, dip(xs, k), strict=True)]
        cu = bpy.data.curves.new(f"g_{nm}", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 3, True
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for q, v in zip(sp.points, pts, strict=True):
            q.co = (*v, 1)
        cu.materials.append(mt)
        bpy.context.collection.objects.link(bpy.data.objects.new(f"g_{nm}", cu))
        S.value(cu, "bevel_factor_end", lambda g, a=a, b=b: max(0.001, ramp(g, a, b)))
    glowing(S, new_m, lambda g: 1.5 + 3.8 * ramp(g, f0 + 4, f_less + 8))
    key_light((-0.85, -1.85, 1.92), (0.0, 0.0, 1.48), 72, (1.0, 0.90, 0.78), 1.4)
    rim_light((1.35, 1.45, 2.05), (0.0, 0.0, 1.48), 38, (0.62, 0.80, 1.0), 1.2)
