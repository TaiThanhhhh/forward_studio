"""Các sân khấu phố mưa của phim rain: C01, C02, C03, C04, C07, C11, C12, C17, C19, C20, C21."""
import math

import moves
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from rain_kit import (
    BENT_MAN,
    DAD,
    JUNE,
    JUNE_SIZE,
    KID,
    MOM,
    SIS,
    STILL_MAN,
    box_from_hands,
    bus_stop,
    cake_box,
    calm,
    clamp,
    cyclist_pass,
    flower_shop_buckets,
    follow,
    macro_drop,
    mix_val,
    puddle,
    ramp,
    slanted_rain,
    splash_crown,
    street_setup,
    umbrella_from_hand,
    wet_shirt,
    yellow_door,
)


def _hold_cake(S, who="june", *, open_fn=None, spots=0.0):
    cb = cake_box(S, open_fn=open_fn, spots=spots, size=JUNE_SIZE)
    S.move(cb.root, lambda g, w=who: box_from_hands(S, w, g, size=JUNE_SIZE))
    return cb


def _june_track(S, m, name="june"):
    follow(S, m, name)


# ================================================================ C01: lao ra mưa từ dưới mái bạt
def c01(S):
    f0, f_run, f1 = S.f("C01", 0), S.f("C01", "run"), S.f("C01", 1)
    # Đứng dưới mái bạt cửa hàng (x=-1.80, y=2.6) ôm hộp bánh, đến chữ "run" bật chạy qua vũng nước
    stand_m = moves.stand("waiting", seed=3, at=(-1.55, 2.35, 0), yaw=0.0, size=1.0, look=(-0.3, -4.0, 1.45), face="focus")
    stand_m = moves.carry(stand_m, "box")
    run_m = moves.run(3.1, frm=(-1.45, 2.15), to=(-0.15, -3.65), start=f_run - 6)
    run_m = moves.carry(run_m, "box")
    m = moves.blend(stand_m, run_m, f_run - 6, f_run + 4)

    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, moves.mood("focus", 0.7), 6),
                 (f_run, {**moves.mood("strain", 0.45), "look": (0.0, -5.0, 1.38)}, 5),
                 (f1 - 8, {**moves.mood("focus", 0.9), "look": (0.0, -5.0, 1.42)}, 6),
             ], **m)
    _june_track(S, m)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=True)
    hit = f_run + 12                                                               # vũng nước nằm đúng chỗ cô chạy qua
    at = m["root"](hit).translation
    puddle("c01_puddle", (at.x, at.y - 0.10, 0.004), rx=0.62, ry=0.48)
    splash_crown(S, (at.x + 0.06, at.y - 0.12, 0.005), hit_f=hit, scale=1.25)
    _hold_cake(S, "june", spots=0.0)
    cyclist_pass(S, "cyc01", x=4.1, y0=9.5, vy=-3.8)
    yellow_door(S, (-2.52, -3.4, 0.0))
    # Đèn ấm hắt lên mặt June để nổi bật trong mưa tối
    key = R.area((0.5, -6.2, 2.9), (-0.9, 0.6, 1.2), 210, (1.0, 0.86, 0.68), 1.8)
    key.visible_camera = False


# ================================================================ C02: mưa xiên dần vào mặt June → người đứng yên dưới mưa thẳng
def c02(S):
    f0, f_slant = S.f("C02", 0), S.f("C02", "slant")
    m = moves.run(3.2, frm=(-0.15, 2.60), to=(-0.15, -4.80), start=f0 - 30)
    shield = moves.carry(m, "cover")
    m_mix = moves.blend(moves.carry(m, "box"), shield, f0 + 4, f0 + 20)
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, {**moves.mood("strain", 0.55), "brow": 0.4}, 6),
                 (f_slant, {**moves.mood("surprise", 0.55), "shut": 0.35}, 6),
             ], **m_mix)
    _june_track(S, m_mix)

    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False, keep_default_rain=False)
    _hold_cake(S, "june", spots=0.15)
    # Khi góc nhìn từ June: mưa nghiêng dần về +y (vào mặt cô) theo tốc độ chạy
    vy_fn = lambda g: mix_val(0.5, 7.6, ramp((g - f0) / max(1, f_slant - f0)))
    slanted_rain(S, "c02_rain", box=(6.5, 7.0, 5.2), n=900, speed=9.8,
                 vx_fn=0.0, vy_fn=vy_fn,
                 center_fn=lambda g: m_mix["root"](g).translation + Vector((0.0, -0.4, 2.2)),
                 r=0.0018, length=0.25, seed=11)
    key = R.area((1.7, -4.6, 2.5), (0.0, 0.0, 1.3), 42, (1.0, 0.88, 0.72), 2.0)
    key.visible_camera = False


# ================================================================ C03: rơi cùng giọt mưa to 22 mph
def c03(S):
    f0, f_str = S.f("C03", 0), S.f("C03", "straight")
    still_m = moves.stand("waiting", seed=8, at=(0.55, 1.15, 0.0), yaw=-10.0, size=0.99, look=(0.0, -2.5, 1.65), face="calm")
    S.person("still", look=STILL_MAN, size=0.99, seed=8, **still_m)

    def drop_pos(g):
        u = clamp((g - f0) / max(1, f_str - f0))
        z = mix_val(6.6, 1.68, u)
        return Vector((0.52, 1.08, z))
    S.track("drop3", drop_pos)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False, keep_default_rain=False)
    bus_stop((1.55, 1.25, 0.0))
    cyclist_pass(S, "cyc03", x=3.8, y0=12.0, vy=-8.8)

    d_main = macro_drop("c03_main_drop", r=0.052)
    S.move(d_main, lambda g: Matrix.Translation(drop_pos(g)) @ Matrix.Diagonal((1.0 + 0.07 * math.sin(g * 0.55), 1.0 + 0.07 * math.cos(g * 0.48), 1.0 - 0.06 * math.sin(g * 0.55), 1.0)), scale=True)

    # Mấy giọt bạn đồng hành rơi ngang hàng
    for i, (dx, dy, dz) in enumerate(((-0.28, 0.35, 0.14), (0.34, 0.28, -0.18), (-0.16, -0.22, -0.28), (0.24, 0.58, 0.26))):
        db = macro_drop(f"c03_nb{i}", r=0.022 + 0.005 * (i % 2))
        S.move(db, lambda g, dx=dx, dy=dy, dz=dz: Matrix.Translation(drop_pos(g) + Vector((dx, dy, dz))))

    slanted_rain(S, "c03_rain", box=(7.5, 8.0, 6.5), n=900, speed=9.8,
                 vx_fn=0.0, vy_fn=0.0, center_fn=lambda g: drop_pos(g) if g < f_str else Vector((0.4, 1.2, 2.8)),
                 r=0.0028, length=0.30, seed=14)
    # Điểm sáng lạnh tạo viền lung linh cho giọt nước macro
    rim = R.area((-1.2, 0.2, 5.2), (0.5, 1.1, 3.0), 220, (0.86, 0.94, 1.0), 1.5)
    rim.visible_camera = False


# ================================================================ C04: chạy ngang cùng June rồi dừng máy cho mưa dựng thẳng
def c04(S):
    f0, f_side, f1 = S.f("C04", 0), S.f("C04", "sideways"), S.f("C04", 1)
    m = moves.run(3.1, frm=(-0.25, 3.80), to=(-0.25, -4.60), start=f0 - 20)
    m = moves.carry(m, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, moves.mood("focus", 0.8), 6),
                 (f_side, {**moves.mood("surprise", 0.85), "look": (-0.6, -2.0, 1.48)}, 5),
             ], **m)
    follow(S, m, n=24)                                                             # chạy 3,1 m/s: lấy trung bình dài hơn cho cận mặt khỏi nhún

    # Máy chạy ngang lúc đầu rồi dừng lại để khán giả thấy mưa dựng thẳng đứng trở lại
    f_stop = f0 + int((f_side - f0) * 0.58)
    def cam_pos(g):
        jy = m["root"](min(g, f_stop)).translation.y
        return Vector((-2.10, jy - 0.65, 1.38))
    S.track("cam4", calm(cam_pos, 12))

    still_m = moves.stand("waiting", seed=8, at=(1.35, 0.25, 0.0), yaw=-20.0, size=0.99, look=(-0.6, -1.5, 1.48), face="calm")
    S.person("still", look=STILL_MAN, size=0.99, seed=8, **still_m)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False, keep_default_rain=False)
    bus_stop((2.08, 0.25, 0.0))
    _hold_cake(S, "june", spots=0.20)
    # Trước f_stop: máy theo June -> mưa xiên mạnh; sau f_stop: máy đứng -> mưa thẳng đứng!
    vy_fn = lambda g: 6.4 * (1.0 - ramp((g - f_stop) / 8.0))
    slanted_rain(S, "c04_rain", box=(6.5, 7.5, 5.2), n=850, speed=9.8,
                 vx_fn=0.0, vy_fn=vy_fn,
                 center_fn=lambda g: m["root"](g).translation + Vector((0.0, 0.0, 2.2)),
                 r=0.0017, length=0.24, seed=17)
    key = R.area((-2.2, -3.6, 2.1), (-0.25, -0.6, 1.45), 60, (1.0, 0.88, 0.74), 1.6)   # đèn cửa hàng hắt lên mặt lúc cận má
    key.visible_camera = False
    # Một giọt chạm má cận cảnh ở đoạn cuối (đặt gọn ở má trái không chắn mũi/miệng)
    cd = macro_drop("c04_cheek_drop", r=0.009)
    S.move(cd, lambda g: Matrix.Translation(S.joint("june", "eyes", g) + Vector((-0.056, -0.025 - 0.14 * max(0.0, (f1 - 16 - g) / 14.0), 0.12 * max(0.0, (f1 - 16 - g) / 14.0) - 0.022))))


# ================================================================ C07: June do dự dưới tán cây nhỏ giọt
def c07(S):
    f0, f_wet, f1 = S.f("C07", 0), S.f("C07", "wetter"), S.f("C07", 1)
    m0 = moves.stand("waiting", seed=4, at=(0.95, 5.85, 0.0), yaw=-8.0, size=JUNE_SIZE, look=(0.0, -3.5, 1.38), face="doubt")
    m0 = moves.carry(m0, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, {**moves.mood("doubt", 0.9), "look": (0.1, -0.6, 1.05)}, 6),
                 (f_wet - 8, {**moves.mood("tired", 0.65), "look": (0.0, -0.45, 0.96)}, 6),
             ], **m0)
    _june_track(S, m0)
    S.track("box", lambda g: box_from_hands(S, "june", g, size=JUNE_SIZE).translation)

    kid_m = moves.stand("curious", seed=12, at=(-1.15, 3.60, 0.0), yaw=28.0, size=0.68, look=(0.95, 5.85, 1.15), face="curious")
    kid_m = moves.carry(kid_m, "umbrella", side="R")
    S.person("kid", look=KID, size=0.68, seed=12, extra=True, **kid_m)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False)
    wet_shirt(S, "june", top_fn=lambda _g: 0.45, front_fn=lambda _g: 0.62)
    _hold_cake(S, "june", spots=lambda g: 0.35 + 0.65 * ramp((g - f0) / max(1, f1 - f0)))
    um = Q.umbrella((0.76, 0.56, 0.10), r=0.40, name="kid_um")
    S.move(um.root, lambda g: umbrella_from_hand(S, "kid", g, side="R", tilt=8.0))


# ================================================================ C11: hai cách bị ướt — trên vai và mặt trước
def c11(S):
    f0, f_two = S.f("C11", 0), S.f("C11", "two")
    m = moves.run(2.9, frm=(-0.15, 6.20), to=(-0.15, 1.40), start=f0 - 20)
    m = moves.carry(m, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, moves.mood("focus", 0.7), 6),
                 (f_two, {**moves.mood("doubt", 0.8), "look": (0.0, -0.5, 0.95)}, 6),
             ], **m)
    _june_track(S, m)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=True)
    flower_shop_buckets((-2.05, 4.6, 0.0))
    _hold_cake(S, "june", spots=0.65)
    wet_shirt(S, "june",
              top_fn=lambda g: mix_val(0.18, 0.95, ramp((g - f0) / 28.0)),
              front_fn=lambda g: mix_val(0.10, 0.95, ramp((g - f_two) / 26.0)))


# ================================================================ C12: dừng đèn đỏ, đầu vai hứng mưa mỗi giây
def c12(S):
    f0, f_every = S.f("C12", 0), S.f("C12", "every")
    m = moves.stand("cold", seed=5, at=(0.30, 14.2, 0.0), yaw=0.0, size=JUNE_SIZE, look=(0.0, -4.0, 1.42), face="tired")
    m = moves.carry(m, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[(f0, moves.mood("tired", 0.75), 6), (f_every, {**moves.mood("pain", 0.45), "shut": 0.45}, 6)], **m)
    _june_track(S, m)

    def d12_pos(g):
        u = clamp((g - f0) / max(1, f_every - f0))
        head = S.joint("june", "eyes", g) + Vector((0.0, 0.06, 0.16))
        return head + Vector((0.0, 0.0, mix_val(3.2, 0.02, u)))
    S.track("drop12", d12_pos)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False)
    wet_shirt(S, "june", top_fn=lambda g: mix_val(0.65, 1.0, ramp((g - f0) / 50.0)), front_fn=lambda _g: 0.75)
    _hold_cake(S, "june", spots=0.72)

    d = macro_drop("c12_drop", r=0.028)
    S.move(d, lambda g: Matrix.Translation(d12_pos(g)) @ Matrix.Scale(1.0 if g < f_every else 0.0001, 4), scale=True)   # chạm tóc là vỡ, không treo lại trên đầu
    splash_crown(S, tuple(S.joint("june", "eyes", f_every) + Vector((0.0, 0.06, 0.155))), hit_f=f_every, name="c12_hit", scale=0.42)
    key = R.area((1.5, 12.0, 3.0), (0.30, 14.2, 1.35), 120, (1.0, 0.88, 0.72), 1.8)
    key.visible_camera = False
    # Đèn giao thông đỏ hiện đại phía sau bên mép đường
    tk = Q.Kit()
    pole_m = Q.col("tl_pole", (0.12, 0.13, 0.14), rough=0.35, metal=0.8)
    red_m = Q.col("tl_red", (1.0, 0.12, 0.08), glow=14.0)
    off_m = Q.col("tl_off", (0.04, 0.04, 0.045), rough=0.3)
    tk.tube([(2.15, 22.8, 0.0), (2.15, 22.8, 3.8)], 0.065, pole_m, n=12)
    tk.box((0.28, 0.24, 0.84), (2.15, 22.65, 3.35), pole_m, 0.025)
    tk.ball((2.15, 22.52, 3.60), 0.09, red_m, 14)
    tk.ball((2.15, 22.52, 3.35), 0.09, off_m, 12)
    tk.ball((2.15, 22.52, 3.10), 0.09, off_m, 12)
    tk.ob("traffic_light")


# ================================================================ C17: chia đôi bởi cột đèn — chạy giữ khô đầu
def c17(S):
    f0, f_saves = S.f("C17", 0), S.f("C17", "saves")
    # June chạy (trái, x=-0.95) đã về tới cửa vàng; June đi bộ (phải, x=0.35) còn mắc giữa trời mưa
    m_run = moves.run(3.2, frm=(-0.95, 2.2), to=(-1.25, -2.6), start=f0 - 10, stop=f_saves + 6)
    m_run = moves.carry(m_run, "box")
    m_walk = moves.walk(1.15, frm=(0.35, 2.2), to=(0.35, -1.5), start=f0 - 10)
    m_walk = moves.carry(m_walk, "box")

    S.person("june_r", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[(f_saves, moves.mood("relief", 0.9), 7)], **m_run)
    S.person("june_w", look=JUNE, size=JUNE_SIZE, seed=4,
             keys=[(f0, moves.mood("tired", 0.8), 6)], **m_walk)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False)
    yellow_door(S, (-2.52, -2.8, 0.0), open_fn=lambda g: 32.0 * ramp((g - f_saves) / 14.0))
    wet_shirt(S, "june_r", top_fn=lambda _g: 0.25, front_fn=lambda _g: 0.88)
    wet_shirt(S, "june_w", top_fn=lambda _g: 0.98, front_fn=lambda _g: 0.88)
    cb_r = cake_box(S, name="cb_r", spots=0.35, size=JUNE_SIZE)
    S.move(cb_r.root, lambda g: box_from_hands(S, "june_r", g, size=JUNE_SIZE))
    cb_w = cake_box(S, name="cb_w", spots=0.85, size=JUNE_SIZE)
    S.move(cb_w.root, lambda g: box_from_hands(S, "june_w", g, size=JUNE_SIZE))


# ================================================================ C19: ngày không gió — nghiêng người tới trước và chạy nhanh
def c19(S):
    f_lean, f_go = S.f("C19", "lean"), S.f("C19", "go")
    # Chạy sẵn, tới chữ "lean" thì cả thân đổ tới trước (đứng yên mà đổ người thì thành dáng ngồi xuống)
    run_m = moves.run(3.4, frm=(-0.15, 9.60), to=(-0.15, -6.0), start=S.f("C19", 0) - 24)
    lean_add = lambda g: (1.0, (6.0 * ramp((g - f_lean) / 14.0), 0.0, 0.0))
    sp_add = lambda g: (1.0, (9.0 * ramp((g - f_lean) / 14.0), 0.0, 0.0))
    m = run_m.plus({"+pelr": lean_add, "+sp": sp_add})
    m = moves.carry(m, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[(f_lean, moves.mood("focus", 0.9), 6), (f_go, moves.mood("joy", 0.55), 6)], **m)
    _june_track(S, m)

    # Em bé dưới mái bạt nghiêng người bắt chước
    kid_m = moves.stand("curious", seed=12, at=(-1.75, 1.65, 0.0), yaw=-15.0, size=0.68, look=(-0.15, 0.8, 1.1), face="joy")
    kid_m = kid_m.plus({"+pelr": lambda g: (1.0, (13.0 * ramp((g - f_go + 4) / 12.0), 0.0, 0.0))})
    S.person("kid", look=KID, size=0.68, seed=12, extra=True, **kid_m)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False)
    wet_shirt(S, "june", top_fn=lambda _g: 0.40, front_fn=lambda _g: 0.82)
    _hold_cake(S, "june", spots=0.62)
    yellow_door(S, (-2.52, -3.8, 0.0))
    wet_y = m["root"](f_go + 8).translation.y                                      # vũng nước đúng chỗ bàn chân đáp ở chữ "go"
    puddle("c19_pud", (-0.15, wet_y, 0.004), rx=0.65, ry=0.55)
    splash_crown(S, (-0.15, wet_y, 0.005), hit_f=f_go + 8, name="c19_sp", scale=1.2)


# ================================================================ C20: đừng nghiêng khi đi bộ — lưng thành mục tiêu lớn
def c20(S):
    f0, f_big = S.f("C20", 0), S.f("C20", "bigger")
    # Bên trái: ông đi bộ cúi gập người (lưng trải rộng như mặt bàn)
    bent_m = moves.walk(1.15, frm=(-0.62, 1.80), to=(-0.62, -1.60), start=f0 - 40)
    bent_m = bent_m.plus({"+pelr": lambda _g: (1.0, (24.0, 0.0, 0.0)), "+sp": lambda _g: (1.0, (18.0, 0.0, 0.0))})
    S.person("bent", look=BENT_MAN, size=1.02, seed=9,
             keys=[(f_big, {**moves.mood("pain", 0.55), "shut": 0.45}, 6)], **bent_m)
    S.track("bent", lambda g: bent_m["root"](g).translation)

    # Bên phải: người đi thẳng gọn gàng để so sánh diện tích hứng mưa từ trên cao
    up_m = moves.walk(1.15, frm=(0.68, 1.80), to=(0.68, -1.60), start=f0 - 40)
    S.person("upright", look=STILL_MAN, size=0.98, seed=15, extra=True, **up_m)
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False)
    wet_shirt(S, "bent", top_fn=lambda g: mix_val(0.55, 1.0, ramp((g - f0) / 40.0)), front_fn=lambda _g: 0.40)
    wet_shirt(S, "upright", top_fn=lambda _g: 0.72, front_fn=lambda _g: 0.45)


# ================================================================ C21: hành lang ấm, bánh kem nguyên vẹn, vòng lặp về C01
def c21(S):
    f0, f_just = S.f("C21", 0), S.f("C21", "just")
    # Dựng căn phòng hành lang ấm ngay trong sân khấu (cửa vàng mở phía sau nhìn ra trời mưa!)
    june_m = moves.stand("relaxed", seed=3, at=(-0.10, -0.35, 0.0), yaw=0.0, size=JUNE_SIZE, look=(0.45, -1.2, 1.45), face="joy")
    june_m = moves.carry(june_m, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, {**moves.mood("relief", 0.9), "smile": 0.7}, 6),
                 (f_just, {**moves.mood("joy", 1.0), "smile": 0.95, "look": (-0.2, -3.2, 1.52)}, 6),
             ], **june_m)
    _june_track(S, june_m)

    # Bố 70 tuổi và gia đình đội mũ tiệc đứng quây quần
    dad_m = moves.stand("relaxed", seed=20, at=(0.68, 0.22, 0.0), yaw=36.0, size=0.99, look=(-0.10, -0.70, 1.52), face="joy")
    S.person("dad", look=DAD, size=0.99, seed=20, **dad_m)
    mom_m = moves.stand("relaxed", seed=21, at=(-0.80, 0.24, 0.0), yaw=-34.0, size=0.93, look=(-0.10, -0.70, 1.48), face="joy")
    S.person("mom", look=MOM, size=0.93, seed=21, extra=True, **mom_m)
    sis_m = moves.gesture(moves.stand("relaxed", seed=22, at=(1.18, 0.82, 0.0), yaw=30.0, size=0.94, look=(-0.10, -0.70, 1.50), face="joy"), "cheer", f0, 60)
    S.person("sis", look=SIS, size=0.94, seed=22, extra=True, **sis_m)

    # Người khác đứng dưới mái bạt ngoài cửa chờ lao ra (khớp tư thế C01!)
    out_m = moves.stand("waiting", seed=25, at=(-0.45, 3.65, 0.0), yaw=180.0, size=JUNE_SIZE, look=(0.0, 1.0, 1.4), face="focus")
    out_m = moves.carry(out_m, "box")
    S.person("next_runner", look={**JUNE, "top": "shirt:#9fb0be"}, size=JUNE_SIZE, seed=25, extra=True, **out_m)

    cb = None
    if not S.ghost:
        places.begin(S, far=120.0, exposure=0.0)
        S.sky((0.18, 0.24, 0.36), 0.7)
        wall = Q.grain("hall_wall", (0.68, 0.56, 0.42), (0.78, 0.66, 0.52), scale=6, bump=0.06, rough=0.78)
        floor = Q.grain("hall_wood", (0.34, 0.20, 0.10), (0.48, 0.30, 0.16), scale=8, bump=0.12, rough=0.45)
        trim = Q.col("hall_trim", (0.86, 0.82, 0.74), rough=0.55)
        k = Q.Kit()
        # Sàn, trần, 2 tường bên, tường sau có khung cửa mở rộng nhìn ra phố mưa
        k.box((5.2, 5.2, 0.08), (0, -0.5, -0.04), floor)
        k.box((5.2, 5.2, 0.10), (0, -0.5, 2.85), trim)
        k.box((0.14, 5.2, 2.9), (-2.1, -0.5, 1.45), wall)
        k.box((0.14, 5.2, 2.9), (2.1, -0.5, 1.45), wall)
        k.box((1.55, 0.16, 2.9), (-1.35, 1.65, 1.45), wall)
        k.box((1.55, 0.16, 2.9), (1.35, 1.65, 1.45), wall)
        k.box((1.22, 0.18, 0.58), (0, 1.65, 2.62), wall)
        # Thảm chùi chân ngay cửa
        k.box((0.92, 0.56, 0.015), (0, 1.15, 0.008), Q.grain("mat_coir", (0.32, 0.22, 0.12), (0.44, 0.32, 0.18), scale=80, bump=0.6, rough=0.95), 0.006)
        # Cánh cửa vàng mở vào trong bên trái
        yel = Q.col("c21_yel", (0.86, 0.62, 0.11), rough=0.30, coat=0.45)
        k.box((0.06, 1.00, 2.28), (-0.88, 1.25, 1.14), yel, 0.01, (0, 0, math.radians(-38)))
        # Dây đèn bóng ấm & bóng bay tiệc sinh nhật
        for i in range(9):
            bx = -1.6 + 0.4 * i
            k.ball((bx, 0.6, 2.58 - 0.12 * math.sin(i * 0.4)), 0.032, Q.col("fest_bulb", (1.0, 0.78, 0.42), glow=12.0), 10)
        for bx, by, bz, bc in ((-1.35, 0.9, 1.95, (0.82, 0.20, 0.22)), (1.28, 1.0, 2.05, (0.20, 0.54, 0.78)), (1.42, 0.65, 1.80, (0.90, 0.68, 0.18))):
            k.ball((bx, by, bz), 0.16, Q.col(f"bal_{bx}", bc, rough=0.22, coat=0.7), 16, (0.92, 0.92, 1.08))
            k.tube([(bx, by, bz - 0.16), (bx, by, 1.1)], 0.003, trim, n=5)
        # Vỉa hè mưa ngoài cửa (tạo chiều sâu lặp lại C01)
        pave = Q.grain("out_pave", (0.14, 0.15, 0.17), (0.22, 0.23, 0.26), scale=12, bump=0.2, rough=0.22, coat=0.8)
        k.box((8.0, 6.0, 0.08), (0, 4.6, -0.05), pave)
        k.box((8.0, 0.16, 2.4), (0, 7.2, 1.2), Q.col("out_dark", (0.08, 0.11, 0.16), rough=0.6))
        k.ob("hall_c21")

        # Mũ tiệc nón giấy cho bố, mẹ, chị
        for who, col_h in (("dad", (0.22, 0.48, 0.78)), ("mom", (0.82, 0.26, 0.34)), ("sis", (0.92, 0.70, 0.16))):
            pk = Q.Kit()
            pk.lathe([(0.072, 0.0), (0.004, 0.175)], Q.col(f"phat_{who}", col_h, rough=0.6), n=18)
            pk.ball((0, 0, 0.18), 0.018, Q.col("phat_pom", (0.95, 0.92, 0.85), rough=0.8), 10)
            pob = pk.ob(f"partyhat_{who}")
            S.move(pob, lambda g, w=who: S.bone(w, "head", g) @ Matrix.Translation((0, -0.04, 1.62)))

        # Đèn ấm trong hành lang, ánh xanh mưa ngoài cửa
        wli = R.area((0.0, -1.2, 2.55), (0.0, 0.0, 1.1), 85, (1.0, 0.84, 0.62), 1.8)
        wli.visible_camera = False
        oli = R.area((0.0, 4.2, 2.8), (0.0, 3.4, 1.0), 120, (0.58, 0.74, 1.0), 2.4)
        oli.visible_camera = False
        slanted_rain(S, "c21_rain", box=(4.8, 3.8, 3.4), n=450, speed=9.5, vx_fn=0.0, vy_fn=0.0, center_fn=Vector((0.0, 3.8, 1.6)), r=0.0028, length=0.24, seed=29)

        wet_shirt(S, "june", top_fn=lambda _g: 0.22, front_fn=lambda _g: 0.85)
        cb = _hold_cake(S, "june", open_fn=lambda g: 95.0 * ramp((g - f0 - 6) / 14.0), spots=0.35)
        cb2 = cake_box(S, name="cb_next", spots=0.0, size=JUNE_SIZE)
        S.move(cb2.root, lambda g: box_from_hands(S, "next_runner", g, size=JUNE_SIZE))
    S.track("cake", lambda g: box_from_hands(S, "june", g, size=JUNE_SIZE).translation)
    return cb
