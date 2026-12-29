"""D-057 — sân khấu bên trong cơ thể của phim dizzy (C03, C05, C06, C11, C12, C13, C14)."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from dizzy_kit import (
    BEN_OUT,
    COOL_BLUE,
    FPS,
    NERVE_GOLD,
    RED,
    TAU,
    WARM_ALARM,
    cling,
    dark_world,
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
from props import Kit, col


def _rbc_stream(S, name, n=38, r_max=0.14, z0=-1.1, z1=1.1, speed=0.85, squeeze_fn=None, color=(0.86, 0.05, 0.03), seed=7, origin=(0.0, 0.0, 0.0)):
    """Dòng hồng cầu đĩa lõm hai mặt bay lên dọc trục z bên trong mạch máu."""
    rnd = R.rng(seed)
    rbc_m = col(f"{name}_mat", color, rough=0.22, coat=0.75, glow=0.45)
    k = Kit().ball((0, 0, 0), 0.036, rbc_m, 14, (1.0, 1.0, 0.36))
    me = k.mesh(f"{name}_cell")
    ox, oy, oz = origin
    for i in range(n):
        a = rnd.uniform(0.0, TAU)
        rad = r_max * math.sqrt(rnd.uniform(0.02, 1.0))
        z_off = rnd.uniform(0.0, z1 - z0)
        rx, ry, rz = rnd.uniform(0, TAU), rnd.uniform(0, TAU), rnd.uniform(0, TAU)
        ob = Q.put(f"{name}_{i}", me)

        def move(g, a=a, rad=rad, z_off=z_off, rx=rx, ry=ry, rz=rz):
            sq = squeeze_fn(g) if squeeze_fn else 1.0
            t = g / FPS
            z = oz + z0 + ((z_off + t * speed) % (z1 - z0))
            return xform(
                (ox + rad * sq * math.cos(a + t * 0.4), oy + rad * sq * math.sin(a + t * 0.4), z),
                (rx + t * 1.4, ry + t * 1.1, rz),
            )
        S.move(ob, move)


def _heart_mesh(name, beat_fn, S, cut=False, glow_color=RED, at=(0, 0, 0)):
    """Quả tim cơ ướt 3D có quai động mạch chủ; cut=True mở mặt trước cho thấy buồng tâm thất."""
    myo = R.flesh(f"{name}_myo", (0.24, 0.022, 0.020), (0.54, 0.068, 0.052), scale=28, bump=0.34, rough=0.40, wet=0.45, sss_scale=0.020)
    aorta_m = R.flesh(f"{name}_aorta", (0.44, 0.032, 0.026), (0.76, 0.095, 0.072), scale=24, bump=0.22, rough=0.38, wet=0.45)
    vc_m = R.flesh(f"{name}_vc", (0.04, 0.06, 0.22), (0.12, 0.18, 0.44), scale=22, rough=0.38, wet=0.45)
    cav_m = lit(f"{name}_cav", glow_color, 1.4)
    k = Kit()
    if cut:
        # Thành sau + hai môi cơ ôm quanh buồng tâm thất hõm
        k.ball((0.0, 0.09, 0.0), 0.25, myo, 24, (0.98, 0.62, 1.16))
        for sx in (-1, 1):
            k.ball((sx * 0.16, -0.02, -0.02), 0.14, myo, 16, (0.62, 0.72, 1.32))
        k.tube([(-0.04, 0.04, 0.08), (-0.02, 0.02, 0.44), (0.14, 0.04, 0.48), (0.20, 0.06, 0.22)], 0.072, aorta_m, n=16, res=5)
        k.tube([(-0.17, 0.04, 0.05), (-0.17, 0.04, 0.48)], 0.062, vc_m, n=14)
        body = k.ob(f"{name}_body", at=at)
        cham = Kit().ball((0.0, -0.01, -0.04), 0.135, cav_m, 18, (0.85, 0.46, 1.10)).ob(f"{name}_chamber", at=at)
        S.move(cham, lambda g: xform(at, (0, 0, 0), (lerp(0.58, 1.02, beat_fn(g)), 1.0, lerp(0.60, 1.02, beat_fn(g)))), scale=True)
        glowing(S, cav_m, lambda g: 0.7 + 2.0 * beat_fn(g))
        S.move(body, lambda g: xform(at, (0, 0, 0), (1.0 + 0.07 * beat_fn(g), 1.0 + 0.05 * beat_fn(g), 1.0 + 0.07 * beat_fn(g))), scale=True)
        return body
    k.ball((0.0, 0.0, 0.0), 0.25, myo, 24, (0.95, 0.85, 1.18))
    k.tube([(-0.04, 0.0, 0.08), (-0.02, -0.02, 0.42), (0.14, 0.02, 0.46), (0.20, 0.06, 0.22)], 0.070, aorta_m, n=16, res=5)
    k.tube([(-0.17, 0.02, 0.05), (-0.17, 0.02, 0.46)], 0.060, vc_m, n=14)
    body = k.ob(f"{name}_body", at=at)
    S.move(body, lambda g: xform(at, (0, 0, 0), (1.0 + 0.10 * beat_fn(g), 1.0 + 0.08 * beat_fn(g), 1.0 + 0.10 * beat_fn(g))), scale=True)
    return body


# ================================================================ C03a: Trong tĩnh mạch chân & van một chiều
def vein_valve(S):
    f0, _f_doors, _f_ev = S.f("C03", 0), S.f("C03", "doors"), S.f("C03", "every")
    if S.ghost:
        return
    dark_world(S, (0.028, 0.014, 0.028), exposure=0.35)
    wall_m = R.flesh("vein_wall", (0.09, 0.04, 0.14), (0.26, 0.12, 0.30), scale=22, bump=0.28, rough=0.28, wet=0.85)
    flap_m = R.flesh("valve_flap", (0.68, 0.56, 0.52), (0.90, 0.80, 0.72), scale=30, bump=0.14, rough=0.32, wet=0.75, sss=0.55)
    # Ống tĩnh mạch thẳng đứng z = -1.2 .. +1.2
    Kit().lathe([(0.28, -1.2), (0.30, -0.35), (0.32, 0.0), (0.29, 0.35), (0.28, 1.2)], wall_m, n=32).ob("deep_vein")
    # Cặp cánh van cong mềm mở lên trên khi máu đẩy lên, khép xuống khi máu dội lại
    for sx in (-1, 1):
        hinge = Kit().grid([
            [(0.0, -0.22 + 0.44 * v, -0.02 + 0.05 * (2 * v - 1) ** 2) for v in np.linspace(0, 1, 11)],
            [(sx * 0.14 * (1 - 0.15 * (2 * v - 1) ** 2), -0.21 + 0.42 * v, 0.14 + 0.04 * (2 * v - 1) ** 2) for v in np.linspace(0, 1, 11)],
            [(sx * 0.25 * (1 - 0.22 * (2 * v - 1) ** 2), -0.19 + 0.38 * v, 0.28) for v in np.linspace(0, 1, 11)],
        ], flap_m).ob(f"valve_leaf_{sx}")

        def move_leaf(g, sx=sx):
            t = (g - f0) / FPS
            cyc = 0.5 + 0.5 * math.sin(t * 3.8)
            ang = lerp(-0.55, 0.15, cyc) * sx
            return Matrix.Translation((sx * -0.25, 0.0, 0.02)) @ Matrix.Rotation(ang, 4, "Y")
        S.move(hinge, move_leaf)

    _rbc_stream(S, "v_rbc", n=40, r_max=0.20, z0=-1.0, z1=1.0, speed=0.92, seed=3)
    key_light((0.0, -0.22, -0.35), (0.0, 0.0, 0.25), 3.6, (1.0, 0.78, 0.62), 0.45)
    rim_light((0.0, 0.16, 0.85), (0.0, 0.0, 0.0), 4.0, (0.52, 0.72, 1.0), 0.50)


# ================================================================ C03b: Ký ức đi bộ trên phố, bơm cơ bắp chân
def calf_pump(S):
    f0, f_ev, _f_up = S.f("C03", "every"), S.f("C03", "every"), S.f("C03", "up")
    m = moves.walk(1.25, frm=(0.0, 2.2), to=(0.0, -2.2), start=f_ev - 20, seed=7)
    S.person(
        "ben", look={
            **BEN_OUT,
            "xray": {"at": ["kneeR", "ankleR"], "r": 0.145, "amount": [(0, 1.0), (1000, 1.0)], "show": ["muscle", "vessel"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("calm", 0.75), 1)],
        **m,
    )
    S.track("ben", lambda g: S.joint("ben", "ankleR", g))
    if S.ghost:
        return
    places.city_street(S, weather="dry", time="day", on="sidewalk", style="shops")
    # Cột máu phát sáng tăng lực đúng nhịp gót chân chạm đất
    vm = lit("pump_col", RED, 2.5)
    col_ob = Kit().tube([(-0.095, -0.055, 0.46), (-0.095, -0.055, 0.14)], 0.017, vm, n=10).ob("calf_vein_col")
    cling(S, col_ob, "ben", "shinR")
    glowing(S, vm, lambda g: 1.4 + 3.2 * (0.5 + 0.5 * math.sin((g - f_ev) / FPS * 7.2)))
    key_light((-1.4, -0.6, 1.1), (0.0, 0.0, 0.42), 36, (1.0, 0.90, 0.76), 1.0)
    # Gợi nhắc người đi bộ mờ hậu cảnh
    Q.bystander(S, lambda g: (1.5, 4.0 - (g % 240) * 0.03, 0, g * 0.03), "walk", seed=4, name="shopper1")
    Q.bystander(S, lambda g: (-1.7, -3.5 + (g % 260) * 0.025, 180, g * 0.025), "walk", seed=9, name="shopper2")


# ================================================================ C05: Tĩnh mạch chủ ít máu & tim đổ đầy ít
def heart_low(S):
    _f0, _f_gets, _f_heart = S.f("C05", 0), S.f("C05", "gets"), S.f("C05", "heart")
    S.track("heart", lambda _g: Vector((0.0, 0.0, 0.62)))
    if S.ghost:
        return
    dark_world(S, (0.030, 0.012, 0.018), exposure=0.35)
    vc_m = R.flesh("vc_wall", (0.06, 0.04, 0.14), (0.20, 0.12, 0.30), scale=20, bump=0.25, rough=0.28, wet=0.85)
    Kit().lathe([(0.24, -1.45), (0.26, -0.6), (0.24, 0.35)], vc_m, n=32).ob("great_vein")
    # Dòng hồng cầu thưa & mỏng
    _rbc_stream(S, "low_rbc", n=14, r_max=0.14, z0=-1.35, z1=0.35, speed=0.58, seed=11)
    # Quả tim cắt nửa phía trên tĩnh mạch, bơm yếu (chỉ đầy ~55%)
    _heart_mesh("low_heart", lambda g: 0.52 * pulse(g / FPS, 66), S, cut=True, glow_color=RED, at=(0.0, 0.0, 0.62))
    # Phổi phập phồng hai bên rìa khung
    lung_m = R.flesh("lung_side", (0.48, 0.22, 0.20), (0.76, 0.44, 0.38), scale=16, bump=0.22, rough=0.45, wet=0.55)
    for sx in (-1, 1):
        ob = Kit().ball((sx * 0.58, 0.22, 0.64), 0.32, lung_m, 16, (0.75, 0.90, 1.35)).ob(f"lung_{sx}")
        S.move(ob, lambda g, sx=sx: xform((sx * 0.58, 0.22, 0.64), (0, 0, 0), (1.0 + 0.05 * math.sin(g / FPS * 1.6),) * 3), scale=True)
    key_light((0.0, -0.18, -0.65), (0.0, 0.0, 0.25), 5.0, (1.0, 0.80, 0.62), 0.5)
    key_light((0.45, -1.10, 0.82), (0.0, 0.0, 0.62), 11.0, (1.0, 0.84, 0.68), 0.95)
    rim_light((-0.65, 0.85, 1.25), (0.0, 0.0, 0.62), 12.0, (0.50, 0.72, 1.0), 1.0)


# ================================================================ C06: Thước gỗ ánh sáng tim→não & mắt mờ
def brain_foot(S):
    f0, f_foot, f_not = S.f("C06", 0), S.f("C06", "foot"), S.f("C06", "notices")
    m = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.35))
    m = patch_move(m, lambda _f: {"headr": (0, 0, 0)}, ("headr",), root=lambda _g: xform((0.0, 0.0, 0.0), (0, 0, 0.0)))
    S.person(
        "ben", look={
            **BEN_OUT,
            "xray": {"at": ["chest", "neck", "head"], "r": 0.24, "amount": [(0, 0.85), (1000, 0.85)], "show": ["heart", "vessel", "brain"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("focus", 0.65), 1), (f_not, face("fear", 0.68, shut=0.45), 8)],
        **m,
    )
    S.track("mid", lambda g: (S.joint("ben", "chest", g) + S.joint("ben", "head", g)) * 0.5)
    if S.ghost:
        return
    dark_world(S, (0.025, 0.020, 0.032), exposure=0.22)
    # Thước gỗ mảnh phát sáng cạnh người: ~28 cm (gần 1 foot) giữa tim và não (đặt nhô phía trước vai)
    wood_m = lit("ruler_wood", (0.98, 0.78, 0.42), 1.6)
    tick_m = col("ruler_tick", (0.14, 0.08, 0.04), rough=0.5)
    rk = Kit().box((0.022, 0.012, 0.30), (-0.18, -0.22, 1.41), wood_m, 0.002)
    for i in range(11):
        rk.box((0.014 if i % 5 == 0 else 0.008, 0.014, 0.002), (-0.18, -0.22, 1.27 + i * 0.028), tick_m)
    rk.ob("height_ruler")
    # Sóng sáng động mạch cảnh yếu dần khi leo lên đỉnh đầu, não mờ dần
    car_m = lit("carotid_dim", RED, 2.2)
    ck = Kit().tube([(-0.032, -0.055, 1.26), (-0.036, -0.052, 1.44), (-0.030, -0.045, 1.60)], 0.009, car_m, n=10)
    cling(S, ck.ob("carotid_glow"), "ben", "neck")
    glowing(S, car_m, lambda g: lerp(2.8, 0.45, ramp(g, f_foot, f_not + 24)))
    key_light((-1.15, -0.95, 1.72), (0.0, 0.0, 1.48), 64, (1.0, 0.86, 0.72), 1.2)
    rim_light((1.15, 0.95, 1.85), (0.0, 0.0, 1.48), 36, (0.50, 0.72, 1.0), 1.1)


# ================================================================ C11: Ngã ba động mạch cảnh + dây thần kinh cảm biến áp
def carotid_on(S):
    _f0, _f_beat, f_str = S.f("C11", 0), S.f("C11", "heartbeat"), S.f("C11", "stretch")
    S.track("fork", lambda _g: Vector((0.0, 0.0, 0.14)))
    S.track("stem", lambda _g: Vector((0.0, 0.06, 0.88)))
    S.track("sig", lambda g: Vector((0.02, -0.02, lerp(0.18, 0.86, ramp(g, f_str - 4, f_str + 32)))))
    if S.ghost:
        return
    dark_world(S, (0.035, 0.012, 0.015), exposure=0.35)
    art_m = R.flesh("carotid_wall", (0.48, 0.045, 0.035), (0.80, 0.14, 0.10), scale=22, bump=0.28, rough=0.38, wet=0.45, sss=0.5)
    k = Kit()
    k.tube([(0.0, 0.0, -0.45), (0.0, 0.0, 0.10)], 0.14, art_m, n=24)
    k.ball((0.0, 0.0, 0.10), 0.148, art_m, 20, (1.05, 0.96, 1.12))
    k.tube([(0.0, 0.0, 0.10), (-0.11, 0.0, 0.42), (-0.16, 0.0, 0.88)], 0.095, art_m, n=20, res=4)
    k.tube([(0.0, 0.0, 0.10), (0.11, 0.0, 0.42), (0.14, 0.0, 0.88)], 0.088, art_m, n=20, res=4)
    fork_ob = k.ob("carotid_fork")
    S.move(fork_ob, lambda g: xform((0, 0, 0), (0, 0, 0), (1.0 + 0.045 * pulse(g / FPS, 72), 1.0 + 0.045 * pulse(g / FPS, 72), 1.0)), scale=True)

    # Sợi rễ thần kinh quấn quanh ngã ba động mạch cảnh, loé sáng theo nhịp giãn
    nerve_m = lit("baro_nerve", NERVE_GOLD, 1.0)
    nk = Kit()
    for a in np.linspace(-2.2, 2.2, 7):
        nk.tube([(0.155 * math.cos(a), 0.155 * math.sin(a), 0.04), (0.165 * math.cos(a + 0.18), 0.165 * math.sin(a + 0.18), 0.22), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.48), (0.0, -0.02, 0.88)], 0.011, nerve_m, n=8, res=3)
    nk.ob("baro_roots")
    glowing(S, nerve_m, lambda g: 1.5 + 1.8 * pulse(g / FPS, 72))

    # Thân não phía trên phát sáng ấm khi nhận xung đều
    stem_m = lit("brain_stem_on", (0.98, 0.72, 0.34), 1.2)
    Kit().ball((0.0, 0.06, 0.96), 0.22, stem_m, 18, (1.1, 0.9, 1.2)).ob("stem_on")
    glowing(S, stem_m, lambda g: 0.9 + 1.4 * pulse(g / FPS, 72))
    # Xung sáng chạy lên thân não
    sig_m = lit("nerve_pulse", (1.0, 0.90, 0.45), 6.0)
    sig_ob = Kit().ball((0, 0, 0), 0.042, sig_m, 12).ob("nerve_sig")
    S.move(sig_ob, lambda g: Vector((0.02, -0.05, lerp(0.18, 0.88, ramp(g, f_str - 4, f_str + 32)))))
    key_light((0.55, -1.15, 0.45), (0.0, 0.0, 0.18), 11, (1.0, 0.85, 0.68), 1.0)
    rim_light((-0.55, 0.95, 0.75), (0.0, 0.0, 0.28), 10, (0.50, 0.72, 1.0), 0.9)


# ================================================================ C12: Xung lặng dần → thân não đỏ báo động
def carotid_off(S):
    _f0, f_fade, f_quiet, f_alarm = S.f("C12", 0), S.f("C12", "fades"), S.f("C12", "quiet"), S.f("C12", "alarm")
    S.track("fork", lambda _g: Vector((0.0, 0.0, 0.14)))
    S.track("stem", lambda _g: Vector((0.0, 0.06, 0.88)))
    if S.ghost:
        return
    dark_world(S, (0.030, 0.010, 0.014), exposure=0.35)
    art_m = R.flesh("carotid_dim", (0.40, 0.038, 0.032), (0.68, 0.10, 0.07), scale=22, bump=0.28, rough=0.38, wet=0.45)
    k = Kit()
    k.tube([(0.0, 0.0, -0.45), (0.0, 0.0, 0.10)], 0.135, art_m, n=24)
    k.ball((0.0, 0.0, 0.10), 0.142, art_m, 20, (1.05, 0.96, 1.12))
    k.tube([(0.0, 0.0, 0.10), (-0.11, 0.0, 0.42), (-0.16, 0.0, 0.88)], 0.09, art_m, n=20, res=4)
    k.tube([(0.0, 0.0, 0.10), (0.11, 0.0, 0.42), (0.14, 0.0, 0.88)], 0.085, art_m, n=20, res=4)
    fork_ob = k.ob("carotid_fork_dim")
    S.move(fork_ob, lambda g: xform((0, 0, 0), (0, 0, 0), (1.0 + lerp(0.08, 0.01, ramp(g, f_fade, f_quiet)) * pulse(g / FPS, 55), 1.0 + lerp(0.08, 0.01, ramp(g, f_fade, f_quiet)) * pulse(g / FPS, 55), 1.0)), scale=True)

    nerve_m = lit("baro_off", NERVE_GOLD, 0.2)
    nk = Kit()
    for a in np.linspace(-2.2, 2.2, 7):
        nk.tube([(0.15 * math.cos(a), 0.15 * math.sin(a), 0.04), (0.158 * math.cos(a + 0.18), 0.158 * math.sin(a + 0.18), 0.22), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.48), (0.0, -0.02, 0.88)], 0.011, nerve_m, n=8, res=3)
    nk.ob("baro_roots_dim")
    glowing(S, nerve_m, lambda g: lerp(3.8, 0.05, ramp(g, f_fade, f_quiet + 14)) * (0.35 + 0.65 * pulse(g / FPS, 50)))

    stem_m = lit("brain_alarm", (1.0, 0.14, 0.08), 0.3)
    sk = Kit()
    sk.ball((-0.09, 0.06, 0.96), 0.18, stem_m, 20, (0.95, 0.9, 1.15))
    sk.ball((0.09, 0.06, 0.96), 0.18, stem_m, 20, (0.95, 0.9, 1.15))
    sk.ob("stem_alarm")
    glowing(S, stem_m, lambda g: 0.2 + 3.4 * ramp(g, f_quiet + 6, f_alarm + 12))
    key_light((0.50, -1.05, 0.40), (0.0, 0.0, 0.20), 10, (1.0, 0.82, 0.65), 0.95)
    rim_light((-0.55, 0.95, 0.85), (0.0, 0.0, 0.35), 10, (0.50, 0.72, 1.0), 0.9)


# ================================================================ C13: Tim đập nhanh & mạch máu co chặt
def rescue(S):
    f0, f_race, f_ves, f_sq = S.f("C13", 0), S.f("C13", "race"), S.f("C13", "vessels"), S.f("C13", "squeeze")
    S.track("heart", lambda _g: Vector((0.0, 0.0, 0.14)))
    if S.ghost:
        return
    dark_world(S, (0.036, 0.010, 0.012), exposure=0.35)
    # Tim ở phía trên/trước đập nhanh dần (68 -> 125 bpm)
    _heart_mesh("fast_heart", lambda g: pulse(g / FPS, lerp(68.0, 128.0, ramp(g, f0, f_race + 16))), S, cut=False, at=(0.0, 0.0, 0.14))
    # Động mạch nhỏ đặt tách riêng tại x=3.2 (cắt sang ở từ "vessels") để không che tim ở x=0
    sq_fn = lambda g: lerp(1.0, 0.56, ramp(g, f_ves, f_sq + 18))
    ring_m = R.flesh("smooth_ring", (0.52, 0.055, 0.045), (0.82, 0.18, 0.12), scale=26, bump=0.28, rough=0.38, wet=0.55)
    art_ob = Kit().lathe([(0.34, -1.0), (0.32, 0.0), (0.34, 1.0)], ring_m, n=36).ob("small_artery")
    S.move(art_ob, lambda g: xform((3.2, 0.0, -0.05), (0, 0, 0), (sq_fn(g), sq_fn(g), 1.0)), scale=True)
    _rbc_stream(S, "sq_rbc", n=36, r_max=0.22, z0=-0.95, z1=0.95, speed=1.35, squeeze_fn=sq_fn, seed=29, origin=(3.2, 0.0, 0.0))
    key_light((0.35, -1.25, 0.45), (0.0, 0.0, 0.14), 10, (1.0, 0.84, 0.66), 0.95)
    rim_light((-0.55, 0.95, 0.65), (0.0, 0.0, 0.14), 10, (0.50, 0.72, 1.0), 0.9)
    key_light((3.2, -0.10, -0.55), (3.2, 0.0, 0.55), 1.8, (1.0, 0.82, 0.64), 0.5)
    rim_light((3.2, 0.08, 0.88), (3.2, 0.0, -0.25), 2.0, (0.50, 0.72, 1.0), 0.5)


# ================================================================ C14: Cơ đùi giãn mạch kéo áp tụt thêm
def thigh_open(S):
    f0, f_open, f_pres = S.f("C14", 0), S.f("C14", "open"), S.f("C14", "pressure")
    m = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.4))
    m = patch_move(m, root=lambda _g: xform((0.0, 0.0, 0.0), (0, 0, 0.0)))
    S.person(
        "ben", look={
            **BEN_OUT,
            "xray": {"at": ["chest", "hipR", "kneeR", "hipL", "kneeL"], "r": 0.22, "amount": [(0, 1.0), (1000, 1.0)], "show": ["heart", "muscle", "vessel"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("strain", 0.72), 1), (f_pres, face("fear", 0.65), 10)],
        **m,
    )
    S.track("thigh", lambda g: S.joint("ben", "thighR", g))
    if S.ghost:
        return
    dark_world(S, (0.030, 0.012, 0.018), exposure=0.28)
    # Các mạch đùi đặt đúng tâm (0,0,0) rồi đưa về xương đùi để giãn đều quanh cơ mà không bị bẹt lệch
    tv_m = lit("thigh_open_v", RED, 2.2)
    for q, sx in (("R", -1), ("L", 1)):
        ob = Kit().tube([(0.0, 0.0, -0.18), (0.0, 0.0, 0.18)], 0.014, tv_m, n=12).ob(f"thigh_open_{q}")
        S.move(
            ob,
            lambda g, q=q, sx=sx: S.bone("ben", f"thigh{q}", g)
            @ Matrix.Translation((sx * 0.092, -0.068, 0.67))
            @ Matrix.Diagonal((lerp(0.65, 1.95, ramp(g, f_open - 4, f_open + 20)), lerp(0.65, 1.95, ramp(g, f_open - 4, f_open + 20)), 1.0, 1.0)),
            scale=True,
        )
    glowing(S, tv_m, lambda g: 1.4 + 3.8 * ramp(g, f_open - 6, f_open + 16))
    # Tim trên ngực cũng nháy nhanh đấu lại với hai đùi phía dưới
    hm = lit("pull_heart", WARM_ALARM, 2.6)
    h_ob = Kit().ball((-0.030, -0.092, 1.24), 0.052, hm, 14).ob("pull_heart_ob")
    cling(S, h_ob, "ben", "chest")
    glowing(S, hm, lambda g: 1.8 + 2.8 * pulse(g / FPS, 118))
    key_light((-1.2, -1.6, 1.45), (0.0, 0.0, 0.92), 62, (1.0, 0.84, 0.68), 1.4)
    rim_light((1.3, 1.4, 1.75), (0.0, 0.0, 0.92), 38, COOL_BLUE, 1.2)
