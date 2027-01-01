"""Các sân khấu mưa đóng băng và bão gió ven biển của phim rain: C13, C14, C15, C16, C18."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from rain_kit import (
    JUNE,
    JUNE_RAIN,
    JUNE_SIZE,
    box_from_hands,
    cake_box,
    cyclist_pass,
    follow,
    macro_drop,
    mix_val,
    ramp,
    slanted_rain,
    street_setup,
    wet_shirt,
    yellow_door,
)


def _frozen_drop_grid(name, pts, r=0.010, tint=(0.76, 0.88, 0.98), clear=0.88, alpha=0.56):
    """Xây một đám giọt mưa đóng băng dạng giọt nước bóng trong suốt (không giống tuyết trắng)."""
    m = Q.mat(f"fdrop_{name}", lambda n: R.solid(n, tint, rough=0.02, coat=1.0))
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Transmission Weight"].default_value = clear
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Alpha"].default_value = alpha
    k = Q.Kit()
    for p, rr in pts:
        k.ball(p, rr, m, 8, (1.10, 1.10, 0.68))
    ob = k.ob(name)
    ob.visible_shadow = False
    return ob


def _shape(x, z, at=0.0):
    """Bóng người nhìn thẳng (đang ôm hộp): đầu, cổ, vai, thân, tay, hai chân."""
    x = abs(x - at)
    return (x / 0.125) ** 2 + ((z - 1.505) / 0.165) ** 2 < 1 or (x < 0.20 and 0.80 < z < 1.37) or (x < 0.255 and 0.95 < z < 1.22) or (x < 0.175 and 0.0 < z <= 0.80)


def _rim(x, z, d):
    """Điểm nằm cách mép bóng người không quá d."""
    return any(_shape(x + d * math.cos(a), z + d * math.sin(a)) for a in (q * math.tau / 10 for q in range(10)))


def _face(rn, y, lanes=(0.0,), half=1.7, step=0.037, r=0.0072):
    """Một lát màn mưa bị khoét đúng dáng người: giọt đều khắp mặt, viền lỗ có một hàng giọt sát nhau cho nét rõ."""
    out = [(px, pz) for px in np.arange(-half, half, step) for pz in np.arange(0.05, 2.35, step)]
    out = [(px + rn.uniform(-0.4, 0.4) * step, pz + rn.uniform(-0.4, 0.4) * step) for px, pz in out]
    out = [q for q in out if not any(_shape(*q, lx) or _rim(q[0] - lx, q[1], 0.022) for lx in lanes)]
    edge = [(px, pz) for px in np.arange(-0.32, 0.32, 0.016) for pz in np.arange(0.04, 1.72, 0.016) if not _shape(px, pz) and _rim(px, pz, 0.014)]
    out = [(q, r) for q in out] + [((px + lx, pz), r * 1.25) for lx in lanes for px, pz in edge]
    return [((px, y + rn.uniform(-0.03, 0.03), pz), rr * rn.uniform(0.75, 1.15)) for (px, pz), rr in out]


# ================================================================ C13: mưa đóng băng giữa không trung
def c13(S):
    f0, f_frz = S.f("C13", 0), S.f("C13", "frozen")
    stand_m = moves.stand("curious", seed=3, at=(0.0, 0.25, 0.0), yaw=0.0, size=JUNE_SIZE, look=(0.0, -2.5, 1.50), face="surprise")
    point_at = lambda _g: Vector((-0.24, -0.28, 1.44))
    reach_arm = stand_m.but("R", **moves.hand_on(point_at, "R", root=stand_m["root"], had=(-0.2, -0.92, 0.15), hap=(0.8, 0.0, -0.4), curl=0.12, body=stand_m.pose, down=(0.2, -0.85, -0.45), out=0.45))
    reach = moves.blend(stand_m, reach_arm, f_frz - 10, f_frz + 4)
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, {**moves.mood("curious", 0.7), "look": (0.0, -0.5, 1.05)}, 6),
                 (f_frz, {**moves.mood("surprise", 0.95), "look": (-0.24, -0.45, 1.44)}, 6),
             ], **reach)
    # Điểm macro nơi đầu ngón tay chạm giọt nước treo
    follow(S, reach)
    S.track("touch", lambda _g: Vector((-0.24, -0.35, 1.44)))
    if S.ghost:
        return
    street_setup(S, weather="frozen", time="evening", extras=False)
    wet_shirt(S, "june", top_fn=lambda _g: 0.35, front_fn=lambda _g: 0.55)
    cyclist_pass(S, "cyc13", x=3.6, y0=4.8, vy=-5.0, frozen_at=True)
    # Giọt macro lơ lửng ngay trước đầu ngón trỏ cô
    md = macro_drop("c13_hero_drop", r=0.022)
    S.move(md, lambda _g: Matrix.Translation(Vector((-0.24, -0.39, 1.44))))
    # Nhiều giọt nước trong suốt treo quanh cô
    rn = np.random.default_rng(61)
    pts = []
    for _ in range(420):
        px, py, pz = rn.uniform(-1.9, 1.9), rn.uniform(-2.6, 2.4), rn.uniform(0.35, 2.35)
        if math.hypot(px, py - 0.25) > 0.42:
            pts.append(((px, py, pz), rn.uniform(0.008, 0.015)))
    _frozen_drop_grid("c13_near", pts)


# ================================================================ C14: bước qua mưa tĩnh, khoét đường hầm bóng người
def c14(S):
    f0, f_tun = S.f("C14", 0), S.f("C14", "tunnel")
    # Đẩy lên y=14..18 để phía sau lưng và phía trước đều có phố/cửa hàng đầy đặn
    m = moves.walk(1.18, frm=(0.0, 17.80), to=(0.0, 13.35), start=f0 - 8)
    m = moves.carry(m, "box")
    wave = moves.gesture(m, "wave", f_tun + 12, 32, side="R")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, moves.mood("curious", 0.8), 6),
                 (f_tun, {**moves.mood("joy", 0.7), "smile": 0.65}, 7),
             ], **wave)
    follow(S, m)
    if S.ghost:
        return
    street_setup(S, weather="frozen", time="evening", extras=False)
    wet_shirt(S, "june", top_fn=lambda _g: 0.30, front_fn=lambda g: mix_val(0.20, 0.88, ramp((g - f0) / 70.0)))
    cb = cake_box(S, spots=0.35, size=JUNE_SIZE)
    S.move(cb.root, lambda g: box_from_hands(S, "june", g, size=JUNE_SIZE))

    old_drops = bpy.data.objects.get("drops")
    if old_drops:
        old_drops.hide_render = True
    # Màn giọt đứng yên dày đặc; sau lưng June là đường hầm rỗng đúng dáng người
    rn = np.random.default_rng(64)
    kept = []
    for _ in range(5000):
        px, py, pz = rn.uniform(-1.9, 1.9), rn.uniform(11.4, 18.2), rn.uniform(0.06, 2.35)
        lens = py < 16.0 and math.hypot(px - 0.30, pz - 1.42) < 0.34                # lối của máy quay trước mặt cô: không giọt nào che mặt
        if not lens and not (_shape(px, pz) and py > 14.0):
            kept.append(((px, py, pz), rn.uniform(0.005, 0.0085)))
    _frozen_drop_grid("c14_curtain", kept)
    _frozen_drop_grid("c14_face", _face(rn, 18.30), tint=(0.86, 0.95, 1.0), clear=0.55, alpha=1.0)        # mặt cắt ngay cửa hầm, sâu vào trong thưa dần
    _frozen_drop_grid("c14_deep", [q for y in (17.9, 17.5, 17.1, 16.7) for q in _face(rn, y, step=0.10)], tint=(0.86, 0.95, 1.0), clear=0.8, alpha=0.85)
    R.area((-0.7, 11.0, 2.7), (0.0, 16.5, 1.2), 150, (0.86, 0.93, 1.0), 2.0).visible_camera = False


# ================================================================ C15: mọi giọt trong đường hầm đập lên mặt trước áo
def c15(S):
    f0, f_your = S.f("C15", 0), S.f("C15", "your")
    m = moves.stand("curious", seed=3, at=(0.0, 14.65, 0.0), yaw=0.0, size=JUNE_SIZE, look=(0.0, 11.5, 1.25), face="doubt")
    m = moves.carry(m, "box")
    S.person("june", look=JUNE, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, {**moves.mood("doubt", 0.7), "look": (0.0, 14.1, 0.95)}, 6),
                 (f_your, {**moves.mood("surprise", 0.65), "look": (-1.2, 12.0, 1.28)}, 6),
             ], **m)
    follow(S, m)
    if S.ghost:
        return
    street_setup(S, weather="frozen", time="evening", extras=False)
    yellow_door(S, (-2.52, 11.8, 0.0))
    wet_shirt(S, "june", top_fn=lambda _g: 0.30, front_fn=lambda g: mix_val(0.35, 0.98, ramp((g - f0) / 48.0)))
    cb = cake_box(S, spots=0.55, size=JUNE_SIZE)
    S.move(cb.root, lambda g: box_from_hands(S, "june", g, size=JUNE_SIZE))

    old_drops = bpy.data.objects.get("drops")
    if old_drops:
        old_drops.hide_render = True
    # Bức màn phía trước chờ sẵn giữa cô và cửa vàng
    rn = np.random.default_rng(65)
    pts = []
    for _ in range(6000):
        px, py, pz = rn.uniform(-1.95, 1.95), rn.uniform(11.4, 14.45), rn.uniform(0.18, 2.25)
        lens = py < 13.9 and math.hypot(px - 0.62, pz - 1.38) < 0.45                # sát ống kính: giọt nào cũng thành vệt nhoè to
        if not lens and not _shape(px, pz):
            pts.append(((px, py, pz), rn.uniform(0.0055, 0.0095)))
    _frozen_drop_grid("c15_front_wall", pts)

    # Đúng những giọt nằm trong đường hầm dáng người lao vào ngực áo, vỡ ra trên vải
    drop = Q.mat("tunnel_drop", lambda n: R.solid(n, (0.82, 0.90, 0.97), rough=0.02, coat=1.0))
    p = drop.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = 0.80, 1.333
    rows = [Q.Kit() for _ in range(9)]
    n = 0
    while n < 380:
        x, z = rn.uniform(-0.26, 0.26), rn.uniform(0.30, 1.66)
        if _shape(x, z):
            rows[n % 9].ball((x, rn.uniform(-0.14, 0.14), z), rn.uniform(0.0065, 0.0105), drop, 9, (0.9, 1.35, 0.9))
            n += 1
    for r, k in enumerate(rows):
        ob = k.ob(f"tunnel_row_{r}")
        ob.visible_shadow = False
        ys = 14.10 - r * 0.30
        S.move(ob, lambda g, ys=ys: Matrix.Translation((0.0, min(14.60, ys + 0.034 * max(0.0, g - f0)), 0.0)))


# ================================================================ C16: ba June đi / chạy bộ / nước rút — 3 đường hầm bằng nhau!
def c16(S):
    f0, f_same = S.f("C16", 0), S.f("C16", "same")
    lanes = (-1.15, 0.0, 1.15)
    # Đi (trái), chạy bộ (giữa), nước rút (phải) cùng về vạch y = -3.20 trước cửa vàng
    m0 = moves.walk(1.18, frm=(lanes[0], 2.20), to=(lanes[0], -3.20), start=f0 - 4, stop=f_same - 4)
    m1 = moves.run(2.15, frm=(lanes[1], 2.20), to=(lanes[1], -3.20), start=f0 - 4, stop=f_same - 22)
    m2 = moves.run(3.60, frm=(lanes[2], 2.20), to=(lanes[2], -3.20), start=f0 - 4, stop=f_same - 42, effort=0.75)

    for who, m, seed in (("june_w", m0, 3), ("june_j", m1, 4), ("june_s", m2, 5)):
        mm = moves.carry(m, "box")
        S.person(who, look=JUNE, size=JUNE_SIZE, seed=seed,
                 keys=[(f_same, {**moves.mood("doubt", 0.85), "look": (0.0, -4.0, 1.38)}, 7)], **mm)
        if not S.ghost:
            cb = cake_box(S, name=f"cb_{who}", spots=0.55, size=JUNE_SIZE)
            S.move(cb.root, lambda g, w=who: box_from_hands(S, w, g, size=JUNE_SIZE))

    S.track("cam16", lambda g: Vector((0.0, mix_val(-4.0, -7.8, ramp((g - f0) / max(1, f_same - f0))), 2.65)))
    S.track("mid16", lambda g: Vector((0.0, mix_val(1.4, -3.0, ramp((g - f0) / max(1, f_same - f0))), 1.08)))
    if S.ghost:
        return
    street_setup(S, weather="frozen", time="evening", extras=False)
    yellow_door(S, (-2.52, -3.2, 0.0))
    for who in ("june_w", "june_j", "june_s"):
        wet_shirt(S, who, top_fn=lambda _g, w=who: 0.82 if w == "june_w" else 0.52 if w == "june_j" else 0.28, front_fn=lambda _g: 0.90)

    old_drops = bpy.data.objects.get("drops")
    if old_drops:
        old_drops.hide_render = True
    # Ba vách mưa đóng băng với 3 đường hầm GIỐNG HỆT kích thước phía sau 3 làn
    rn = np.random.default_rng(66)
    kept = []
    for _ in range(3000):
        px = rn.uniform(-2.1, 2.1)
        py = rn.uniform(-2.6, 2.8)
        pz = rn.uniform(0.2, 2.2)
        if any(_shape(px, pz, lx) for lx in lanes) or (py > -1.6 and math.hypot(px, pz - 1.4) < 0.8):   # chừa lối cho máy quay sau lưng
            continue
        kept.append(((px, py, pz), rn.uniform(0.0055, 0.0095)))
    _frozen_drop_grid("c16_lanes", kept)
    _frozen_drop_grid("c16_face", _face(rn, -2.35, lanes, 2.0), tint=(0.86, 0.95, 1.0), clear=0.55, alpha=1.0)   # ba lỗ cùng một dáng, cùng một cỡ
    _frozen_drop_grid("c16_deep", [q for y in (-2.55, -2.75) for q in _face(rn, y, lanes, 2.0, 0.10)], tint=(0.86, 0.95, 1.0), clear=0.8, alpha=0.85)
    R.area((0.0, -6.2, 3.0), (0.0, -2.0, 1.0), 120, (0.86, 0.93, 1.0), 2.0).visible_camera = False
    tk = Q.Kit()                                                                   # vạch sơn mảnh hai mép mỗi làn: ba làn rộng bằng nhau
    paint = Q.grain("lane_paint", (0.52, 0.50, 0.44), (0.74, 0.72, 0.66), scale=30, bump=0.2, dist=0.001, rough=0.6)
    for lx in lanes:
        for sx in (-0.27, 0.27):
            tk.box((0.035, 5.8, 0.004), (lx + sx, -0.5, 0.003), paint)
    tk.ob("c16_lines")


# ================================================================ C18: gió bão sau lưng trên bờ kè biển — chạy bằng tốc độ gió!
def c18(S):
    f0, f_match = S.f("C18", 0), S.f("C18", "match")
    # Bờ kè chạy dọc x (lan can biển ở y = 1.9, gió thổi theo +x)
    walk_m = moves.walk(1.15, frm=(-4.2, -0.4), to=(4.8, -0.4), start=f0 - 10)
    run_m = moves.run(3.8, frm=(-1.2, -0.4), to=(6.8, -0.4), start=f_match - 8)
    m = moves.blend(walk_m, run_m, f_match - 8, f_match + 6)
    S.person("june", look=JUNE_RAIN, size=JUNE_SIZE, seed=3,
             keys=[
                 (f0, moves.mood("strain", 0.55), 6),
                 (f_match + 12, {**moves.mood("joy", 0.9), "smile": 0.85}, 7),
             ], **m)
    follow(S, m)
    if S.ghost:
        return
    places.beach(S, time="day", weather="storm", promenade=True, crowd=False)
    # Tắt mưa mặc định để thay bằng mưa xiên phản ứng theo đúng tốc độ June
    for ob in list(bpy.data.objects):
        if ob.name.startswith(("rain0", "rain1")):
            ob.hide_render = True
    # Trước "match": gió đẩy mưa bay gần ngang (+x); sau "match": June bắt kịp gió -> mưa dựng thẳng đứng!
    vx_fn = lambda g: 8.6 * (1.0 - ramp((g - f_match) / 14.0))
    slanted_rain(S, "c18_rain", near=-1.3, box=(9.0, 6.0, 5.2), n=1000, speed=9.8,
                 vx_fn=vx_fn, vy_fn=0.0,
                 center_fn=lambda g: m["root"](g).translation + Vector((0.0, 0.0, 2.2)),
                 r=0.0032, length=0.30, seed=71)

    # Túi giấy kraft nhăn mép trên bay ngang hông cô khi chạy bằng tốc độ gió
    bk = Q.Kit()
    pm = Q.grain("paper_bag", (0.58, 0.42, 0.24), (0.70, 0.54, 0.34), scale=20, rough=0.88)
    bk.grid([[(-0.095 + 0.012 * v, -0.065 * (1 - 0.18 * v), -0.13 + 0.26 * v), (0.095 - 0.012 * v, -0.065 * (1 - 0.18 * v), -0.13 + 0.26 * v),
              (0.095 - 0.012 * v, 0.065 * (1 - 0.18 * v), -0.13 + 0.26 * v), (-0.095 + 0.012 * v, 0.065 * (1 - 0.18 * v), -0.13 + 0.26 * v)] for v in np.linspace(0, 1, 5)], pm, wrap=True)
    bag = bk.ob("wind_bag")
    S.move(bag, lambda g: Matrix.Translation((m["root"](g).translation.x + mix_val(-2.8, 0.52, ramp((g - f0) / max(1, f_match - f0))),
                                              -1.02, 0.95 + 0.08 * math.sin(g * 0.24))) @ Matrix.Rotation(0.35 * math.sin(g * 0.19), 4, "Y"))

    # Hai con hải âu treo lơ lửng trong gió ngược
    gm = Q.col("gull_w", (0.86, 0.88, 0.90), rough=0.6)
    for i, (gx, gy, gz) in enumerate(((-1.2, 2.8, 3.6), (2.4, 3.6, 4.1))):
        gk = Q.Kit()
        gk.tube([(-0.48, 0, -0.04), (-0.18, 0, 0.08), (0, 0, 0), (0.18, 0, 0.08), (0.48, 0, -0.04)], 0.032, gm, n=8, radii=[0.3, 1.0, 1.2, 1.0, 0.3])
        gob = gk.ob(f"gull_{i}")
        S.move(gob, lambda g, gx=gx, gy=gy, gz=gz, i=i: Matrix.Translation((gx + 0.25 * math.sin(g * 0.08 + i), gy, gz + 0.14 * math.sin(g * 0.11 + i))) @ Matrix.Rotation(0.18 * math.sin(g * 0.25 + i), 4, "X"))

    # Đèn mềm giữ sắc vàng tươi của áo mưa giữa trời bão xám
    key = R.area((0.0, -3.5, 2.4), (0.0, 0.0, 1.2), 140, (1.0, 0.92, 0.82), 2.2)
    key.visible_camera = False
