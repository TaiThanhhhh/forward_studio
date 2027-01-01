"""University wind tunnel, cutaway workbench, polishing range & dual wake payoff: c07–c14."""
import math

import moves
import numpy as np
import places
import props as Q
import treadmill_kit as TK
from golf_kit import (
    MAYA_LAB,
    MAYA_SZ,
    TECH,
    TECH_SZ,
    cut_ball,
    dimpled_ball,
    face_fill,
    glow_mat,
    ramp_ab,
    soft_light,
    tracer,
    turn_m,
)
from mathutils import Matrix, Vector


# ================================================================ C11: workbench cutaway ball + depth gauge + 3 paper sheets
def c11(S):
    f0, f_hun = S.f("C11", 0), S.f("C11", "hundredth")
    bz = 0.88
    ball_pt = Vector((0.0, -0.28, bz + 0.14))
    # Maya stands behind workbench squinting and laughing at how tiny 0.01 inch is!
    mm = moves.stand("curious", seed=3, at=(-0.18, 0.36, 0.0), yaw=-8, size=MAYA_SZ, face="curious", look=(0.0, -0.28, bz + 0.14))
    S.person("maya", look=MAYA_LAB, size=MAYA_SZ, seed=3, keys=[
        (f_hun - 4, {**moves.mood("joy", 0.92), "squint": 0.48}, 7),
    ], **mm)
    # Lab technician stands to the right side clearly separated
    tm = moves.stand("waiting", seed=25, at=(0.95, 0.18, 0.0), yaw=-45, size=TECH_SZ, face="calm", look=(0.0, -0.28, bz + 0.14))
    S.person("tech", look=TECH, size=TECH_SZ, seed=25, **tm)
    S.track("cut", lambda g: ball_pt)
    S.track("gauge", lambda g: ball_pt + Vector((0.0, -0.02, 0.125)))
    if S.ghost:
        return
    wall_m = Q.grain("lab_wall_c11", (0.28, 0.31, 0.34), (0.38, 0.41, 0.44), scale=2.5, bump=0.04, rough=0.45)
    floor_m = Q.grain("lab_fl_c11", (0.09, 0.095, 0.105), (0.15, 0.16, 0.17), scale=12, bump=0.05, rough=0.38)
    places.shell(S, -3.2, 3.2, -2.5, 2.4, 3.0, wall_m, floor_m, windows=[("N", -1.4, 1.4, 1.0, 2.4, 2, 0)])
    S.sky((0.06, 0.09, 0.13), 1.0)
    # Workbench table
    top_m = Q.grain("bench_top", (0.22, 0.17, 0.12), (0.34, 0.27, 0.20), scale=5, rough=0.42)
    steel = Q.col("bench_steel", (0.24, 0.26, 0.28), rough=0.35, metal=0.85)
    k = Q.Kit()
    k.box((2.4, 0.85, 0.06), (0.1, -0.32, bz - 0.03), top_m, 0.01)
    for lx in (-0.98, 1.18):
        for ly in (-0.66, 0.02):
            k.box((0.06, 0.06, bz - 0.06), (lx, ly, (bz - 0.06) * 0.5), steel)
    # Stand cradle for cutaway golf ball
    k.lathe([(0, 0), (0.065, 0), (0.050, 0.025), (0.028, 0.048), (0.028, 0.065), (0, 0.065)], steel, (ball_pt.x, ball_pt.y, bz), n=24)
    # Tray of spare white golf balls on left
    k.box((0.36, 0.28, 0.028), (-0.56, -0.28, bz + 0.014), Q.col("tray_blk", (0.05, 0.052, 0.06), rough=0.45), 0.008)
    # Stack of THREE crisp office paper sheets right next to the ball for 0.01" visual comparison!
    paper_m = Q.col("office_paper", (0.94, 0.93, 0.90), rough=0.65)
    for i in range(3):
        k.box((0.20, 0.14, 0.0018), (0.24, -0.30, bz + 0.001 + i * 0.0022), paper_m, 0.0004)
    # Brass depth gauge frame aligned directly over the top dimple of the cutaway ball
    brass = Q.col("gauge_brass", (0.72, 0.54, 0.22), rough=0.28, metal=0.92)
    k.box((0.028, 0.028, 0.37), (0.14, ball_pt.y, bz + 0.185), brass, 0.004)
    k.box((0.18, 0.026, 0.026), (0.06, ball_pt.y, bz + 0.35), brass, 0.004)
    k.ob("c11_bench")
    # Spare white balls neatly in tray
    for i in range(6):
        sb = dimpled_ball(0.022, name=f"tray_b_{i}", subdiv=5, depth=0.030)
        S.move(sb, lambda g, i=i: Matrix.Translation((-0.64 + (i % 3) * 0.08, -0.34 + (i // 3) * 0.08, bz + 0.044)))
    # Cutaway hero golf ball rotating slowly under bench lamp!
    cb = cut_ball(0.12, name="c11_cut_ball")
    S.move(cb, lambda g: Matrix.Translation(ball_pt) @ turn_m(0.0, 0.0, 0.18 * math.sin((g - f0) / 28.0)))
    # Moving fine measuring needle seated straight through the brass arm into the top dimple!
    needle = Q.Kit().lathe([(0, 0), (0.0012, 0.015), (0.0045, 0.095), (0.0045, 0.125), (0.016, 0.132), (0.016, 0.155), (0, 0.155)], brass, n=18).ob("gauge_needle")
    S.move(needle, lambda g: Matrix.Translation((ball_pt.x, ball_pt.y, bz + 0.286 - 0.028 * ramp_ab(g, f_hun - 10, f_hun + 8))))
    # Warm architect desk lamp + cool background rim (balanced exposure so red core & rim read crisply!)
    soft_light((-0.38, -0.58, 1.55), ball_pt, 28.0, (1.0, 0.84, 0.62), 0.55, gloss=True)
    soft_light((0.65, 0.85, 1.95), ball_pt, 18.0, (0.55, 0.78, 1.0), 1.3)
    face_fill(S, "maya", power=16.0)


# ================================================================ C13bench: polishing wheel lifts breath of white dust
def c13bench(S):
    """Mũi phay đầu tròn khoét sâu thêm một vết lõm; đồng hồ đo nhảy từ 0.010 lên 0.011 inch."""
    f0, f_th = S.f("C13", 0), S.f("C13", "thousandth")
    bz, r = 0.90, 0.085
    ball = Vector((0.0, -0.10, bz + 0.135))
    S.track("polish", lambda _g: ball + Vector((0.0, 0.0, 0.055)))
    if S.ghost:
        return
    places.shell(S, -2.8, 2.8, -2.4, 2.4, 2.8, Q.grain("pol_wall", (0.10, 0.12, 0.14), (0.16, 0.18, 0.21), scale=2.5, rough=0.45), Q.grain("pol_fl", (0.08, 0.085, 0.095), (0.14, 0.15, 0.16), scale=12, rough=0.40))
    S.sky((0.05, 0.07, 0.10), 1.0)
    steel, dark, brass = Q.col("mill_steel", (0.62, 0.63, 0.65), rough=0.22, metal=1.0), Q.col("mill_dark", (0.05, 0.055, 0.06), rough=0.4, metal=0.7), Q.col("mill_brass", (0.72, 0.50, 0.20), rough=0.28, metal=1.0)
    k = Q.Kit().box((1.6, 0.9, 0.06), (0, 0.1, bz - 0.03), Q.grain("mill_bed", (0.16, 0.17, 0.18), (0.23, 0.24, 0.25), scale=30, rough=0.38), 0.006)
    for x in (-0.30, -0.15, 0.15, 0.30):                                           # rãnh chữ T trên bàn máy
        k.box((0.016, 0.86, 0.004), (x, 0.1, bz + 0.0005), dark)
    k.lathe([(0, 0.0), (0.095, 0.0), (0.095, 0.014), (0.060, 0.022), (0.052, 0.040), (0.066, 0.078), (0.060, 0.080), (0.046, 0.052), (0, 0.050)], brass, (ball.x, ball.y, bz), n=48)
    for a in (0.6, 2.7, 4.8):
        k.lathe([(0, 0.014), (0.010, 0.014), (0.010, 0.024), (0, 0.024)], steel, (ball.x + 0.079 * math.cos(a), ball.y + 0.079 * math.sin(a), bz), n=6)
    k.ob("mill_table")
    b = dimpled_ball(r, name="mill_ball", subdiv=7, depth=0.038)
    b.location = ball
    t = Q.Kit().lathe([(0, 0.0), (0.0035, 0.0010), (0.0060, 0.0045), (0.0065, 0.010), (0.0065, 0.060)], steel, n=24)   # đầu dao tròn, cán, măng ranh, trục chính
    for q in range(2):
        t.tube([(0.0062 * math.cos(6 * u + q * math.pi), 0.0062 * math.sin(6 * u + q * math.pi), 0.004 + 0.034 * u) for u in np.linspace(0, 1, 30)], 0.0012, dark, n=6)
    t.lathe([(0.0065, 0.056), (0.017, 0.060), (0.022, 0.085), (0.030, 0.090), (0.030, 0.118), (0.026, 0.122), (0.038, 0.150), (0.038, 0.175), (0, 0.175)], steel, n=40)
    for q in range(6):
        t.box((0.010, 0.006, 0.020), (0.030 * math.cos(q * math.pi / 3), 0.030 * math.sin(q * math.pi / 3), 0.104), dark, 0.001, (0, 0, q * math.pi / 3 + math.pi / 2))
    tool = t.ob("mill_tool")
    house = Q.Kit().lathe([(0.040, 0.168), (0.062, 0.172), (0.066, 0.30), (0.066, 0.75)], dark, n=48).lathe([(0.0665, 0.200), (0.068, 0.202), (0.068, 0.212), (0.0665, 0.214)], brass, n=48).ob("mill_house")
    top = ball + Vector((0.0, 0.0, r))
    dip = lambda g: 0.050 * (1 - ramp_ab(g, f0 - 4, f0 + 22)) - 0.0040 * ramp_ab(g, f_th - 10, f_th + 8)  # noqa: E731
    S.move(tool, lambda g: Matrix.Translation(top + Vector((0, 0, dip(g)))) @ Matrix.Rotation(g * 1.9, 4, "Z"))
    S.move(house, lambda g: top + Vector((0, 0, dip(g))))
    rn, chip = np.random.default_rng(4), Q.col("mill_chip", (0.90, 0.90, 0.88), rough=0.6)
    for i in range(34):                                                            # phoi nhựa trắng văng ra rồi rơi xuống bàn
        a, v, t0 = rn.uniform(0, 2 * math.pi), rn.uniform(0.0016, 0.0042), f_th - 9 + i * 0.9
        ob = Q.Kit().tube([(0, 0, 0), (0.0022, 0.0008, 0.0010), (0.0030, 0.0030, 0.0006)], 0.0007, chip, n=5).ob(f"chip{i}")

        def hop(g, a=a, v=v, t0=t0):
            u = max(0.0, g - t0)
            z = max(bz + 0.002, top.z + 0.0032 * u - 0.00034 * u * u)
            w = min(u, 28)
            return Matrix.Translation((top.x + v * w * math.cos(a), top.y + v * w * math.sin(a), z)) @ Matrix.Rotation(0.6 * w, 4, "X") @ Matrix.Scale(1.0 if u > 0 else 0.0001, 4)
        S.move(ob, hop, scale=True)
    TK.board(S, "depth", [((0.45, 1.0, 0.62), ["0.010", "0.011"], lambda g: int(g >= f_th + 2), None)], (0.57, 1.34, 1.42), yaw=-32, w=0.56)
    soft_light((-0.6, -0.9, 1.65), ball, 24.0, (1.0, 0.92, 0.82), 0.7, gloss=True)
    soft_light((0.8, 0.5, 1.5), ball, 16.0, (0.58, 0.80, 1.0), 0.9)


# ================================================================ C13range: hai máy đánh gôn giống hệt nhau, hai độ sâu vết lõm, hai đường bay
def _robot(S, x, hit, name):
    """Máy đánh gôn: bệ, trụ, hộp trục nghiêng, tay quay và gậy; đầu gậy qua đúng chỗ bóng ở khung hit."""
    ball, v = Vector((x, 0.25, 0.075)), Vector((0, 1, 0))
    u = Vector((0.64, 0, -0.768)).normalized()
    hub, n = ball - u * 1.47, u.cross(v).normalized()
    white, dark, steel = Q.col("rob_white", (0.80, 0.81, 0.82), rough=0.28, coat=0.5), Q.col("rob_dark", (0.050, 0.055, 0.062), rough=0.42, metal=0.6), Q.col("rob_steel", (0.55, 0.56, 0.58), rough=0.24, metal=1.0)
    orange = Q.col("rob_band", (0.86, 0.24, 0.03), rough=0.35)
    face = Matrix((v.cross(n), v, n)).transposed().to_4x4()
    k = Q.Kit().box((0.95, 0.95, 0.05), (hub.x - 0.30, 0.25, 0.025), dark, 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0, 0), (0.026, 0), (0.026, 0.02), (0.014, 0.02), (0.014, 0.034), (0, 0.034)], steel, (hub.x - 0.30 + sx * 0.40, 0.25 + sy * 0.40, 0.05), n=6)
    k.box((0.24, 0.30, 0.86), (hub.x - 0.34, 0.25, 0.47), white, 0.03).box((0.245, 0.305, 0.05), (hub.x - 0.34, 0.25, 0.66), orange, 0.004)
    k.ob(f"{name}_base")
    k = Q.Kit().lathe([(0, -0.46), (0.115, -0.46), (0.125, -0.45), (0.125, -0.12), (0.10, -0.08), (0.055, -0.07), (0.055, 0.0), (0, 0.0)], white, n=40).lathe([(0.1255, -0.40), (0.128, -0.40), (0.128, -0.36), (0.1255, -0.36)], orange, n=40)
    k.ob(f"{name}_drive").matrix_world = Matrix.Translation(hub) @ face

    def turn(g):
        q = g - hit
        if q < 0:
            a = max(0.0, 1 + q / 13.0)
            return math.radians(-205 * (1 - a ** 2.4))
        return math.radians(195 * (1 - math.exp(-q / 5.0)))

    def swing(g):
        a = turn(g)
        d, w = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        return Matrix.Translation(hub) @ Matrix((w.cross(d), -w, -d)).transposed().to_4x4()
    arm = Q.empty(f"{name}_arm")
    k = Q.Kit().lathe([(0, -0.075), (0.072, -0.075), (0.072, 0.075), (0, 0.075)], steel, axis="Y", n=32).box((0.060, 0.050, 0.42), (0, 0, -0.24), white, 0.010).box((0.075, 0.065, 0.12), (0, 0, -0.47), dark, 0.010)
    k.ob(f"{name}_link", arm)
    c = Q.club("driver", f"{name}_club")
    c.root.parent, c.root.location = arm, (0.052, 0.0, -0.485)
    S.move(arm, swing)


def c13range(S):
    f_and, f_cmp, f_end = S.f("C13", "and"), S.f("C13", "completely"), S.f("C13", 1)
    hit = f_and + 14
    mm = moves.stand("curious", seed=3, at=(-2.9, -0.5, 0.0), yaw=168, size=MAYA_SZ, face="curious")
    S.person("maya", look=MAYA_LAB, size=MAYA_SZ, seed=3, keys=[
        (0, {"look": mm.own((0.0, 16.0, 3.0))}, 1),
        (f_cmp - 4, {"look": mm.own((0.0, 28.0, 12.0)), **moves.mood("doubt", 0.9)}, 8),
        (f_cmp + 16, {"look": mm.own((0.0, 28.0, 2.0)), **moves.mood("surprise", 0.8)}, 8),
    ], **mm)

    def path(x, side, y1, top):
        def fn(g):
            u = max(0.0, (g - hit) / max(1.0, f_end + 6 - hit))
            u = 1 - (1 - min(1.0, u)) ** 1.5                                       # bóng nhanh lúc đầu, chậm dần vì sức cản
            return Vector((x + side * u, 0.25 + y1 * u, 0.075 + 4 * top * u * (1 - 0.88 * u)))
        return fn
    hi, lo = path(0.0, -1.2, 74.0, 11.0), path(2.4, 2.0, 46.0, 3.6)
    S.track("mid", lambda g: (hi(g) + lo(g)) * 0.5)
    S.track("robot", lambda _g: Vector((0.75, 0.1, 0.95)))
    if S.ghost:
        return
    places.golf_course(S, time="evening", links=False, cart=False)
    for x, n, fn, c in ((0.0, "rob_a", hi, (0.55, 0.86, 1.0)), (2.4, "rob_b", lo, (1.0, 0.56, 0.24))):
        _robot(S, x, hit, n)
        t = Q.tee(f"{n}_tee")
        t.root.location = (x, 0.25, 0.0)
        b = dimpled_ball(0.0225, name=f"{n}_ball", subdiv=5)
        S.move(b, lambda g, fn=fn: Matrix.Translation(fn(g)))
        big = Q.Kit().ball((0, 0, 0), 0.10, Q.col(f"{n}_dot", c, glow=1.6), 16).ob(f"{n}_dot")                     # đầu vệt: chấm đủ to để thấy bóng ở xa
        S.move(big, lambda g, fn=fn: Matrix.Translation(fn(g)) @ Matrix.Scale(min(1.0, max(0.0001, (fn(g).y - 5) / 20)), 4), scale=True)
        tracer(S, f"{n}_way", fn, hit, f_end + 2, glow_mat(f"{n}_way", c, power=0.9, alpha=0.5), r=0.018)
    face_fill(S, "maya", power=34.0)
    places.haze(S, 22, 420, 0.94)
