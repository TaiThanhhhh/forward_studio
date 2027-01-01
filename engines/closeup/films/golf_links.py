"""1800s Scottish links & club maker's workshop stages: c03, c04."""
import math

import moves
import places
import props as Q
import rig as R
from golf_kit import (
    CADDIE,
    CADDIE_SZ,
    SCOT_A,
    SCOT_B,
    SCOT_SZ,
    SMITH,
    SMITH_SZ,
    dimpled_ball,
    face_fill,
    glow_mat,
    hickory_club,
    hold_in_hand,
    old_hammer,
    mixf,
    raise_hand_pose,
    ramp,
    ribbon_sheet,
    smooth_ball,
    soft_light,
    turn_m,
)
from mathutils import Matrix, Vector


# ================================================================ C03: 1800s windy Scottish links
def c03(S):
    f0, f_old, f_far = S.f("C03", 0), S.f("C03", "old"), S.f("C03", "farther")
    hit_b = f_old + 22
    # Scot B swings scarred ball with wooden hickory club
    mb = moves.golf(hit_b, tee=0.050, speed=50.0, launch=16.0, at=(0, 0, 0), yaw=90.0, size=SCOT_SZ, face="focus")
    S.person("scot_b", look=SCOT_B, size=SCOT_SZ, seed=11, keys=[
        (f_far + 2, {**moves.mood("surprise", 1.0), "look": (0.0, 22.0, 4.0)}, 6),
    ], **mb)
    # Scot A watches beside him with open mouth
    ma = moves.stand("waiting", seed=14, at=(-1.45, -0.45, 0), yaw=165, size=SCOT_SZ, face="curious")
    S.person("scot_a", look=SCOT_A, size=SCOT_SZ, seed=14, keys=[
        (0, {"look": ma.own((0.0, 18.0, 2.5))}, 1),
        (f_far + 4, {**moves.mood("surprise", 0.95), "jaw": 0.45}, 6),
    ], **ma)
    # Caddie boy runs slightly forward to chase the long ball after impact
    mc = moves.walk(2.3, frm=(1.65, 1.35), to=(2.45, 8.2), start=hit_b + 8, arms="hold")
    S.person("caddie", look=CADDIE, size=CADDIE_SZ, seed=18, **mc)
    p0 = mb.p0

    def scarred_pos(g):
        if g < hit_b:
            return Vector(p0)
        u = min(1.0, (g - hit_b) / max(1.0, f0 + 150 - hit_b))
        return Vector((mixf(p0.x, 3.0, u), mixf(p0.y, 92.0, u), mixf(p0.z, 2.5, u) + 18.0 * u * (1.0 - u)))

    # Smooth brown gutta-percha ball resting short down the fairway
    smooth_pos = Vector((-1.4, 34.0, 0.04))
    S.track("scarred", scarred_pos)
    S.track("tee_ball", lambda g: Vector(p0))
    if S.ghost:
        return
    places.golf_course(S, links=True, cart=False)
    cb = hickory_club("scot_club")
    S.move(cb, lambda g: mb.club(g))
    # Caddie carries a loose wooden club in handR
    cad_cl = hickory_club("caddie_club")
    hold_in_hand(S, "caddie", "R", cad_cl, offset=(0.02, -0.04, 0.16), rot=(0.45, 0.15, 0.0))
    # Scarred beat-up ball on small grass mound/tee
    t = Q.tee("scot_tee")
    S.move(t.root, lambda g: Vector((p0.x, p0.y, 0.0)))
    sc = dimpled_ball(0.030, scuffed=True, name="scarred_ball", subdiv=6, dimples=120, depth=0.045, rad=0.115)
    S.move(sc, lambda g: Matrix.Translation(scarred_pos(g)) @ turn_m(-(g - hit_b) * 0.25, 0.15, 0.0))
    sm = smooth_ball(0.030, color=(0.42, 0.29, 0.17), name="gutta_smooth", subdiv=5, rough=0.32, coat=0.45)
    S.move(sm, lambda g: Matrix.Translation(smooth_pos))
    face_fill(S, "scot_b", power=14.0, color=(0.95, 0.92, 0.86))
    places.haze(S, 22, 650, 0.94)


# ================================================================ C04: 1800s club maker's workshop — denting balls by hand
def c04(S):
    f0, _f_dent, f_on = S.f("C04", 0), S.f("C04", "denting"), S.f("C04", "on")
    bench_z = 0.88
    cup_pos = Vector((0.0, -0.34, bench_z + 0.042))
    # Craftsman stands behind bench at y = +0.26 facing -y toward camera/bench
    base_s = moves.stand("relaxed", seed=21, at=(0.0, 0.26, 0), yaw=0, size=SMITH_SZ, face="focus", arms=False)

    # Búa đặt trước, tay nắm theo búa: mặt búa chạm đúng đỉnh bóng rồi nhấc lên
    top, d0, k_h = cup_pos + Vector((0.0, 0.0, 0.0355)), Vector((0.80, -0.60, 0.0)), 0.80
    beat = 17.0

    def lift(g):
        c = ((g - f0 + 3) % beat) / beat                                          # chạm bóng ở đầu mỗi nhịp, nhấc chậm, giáng nhanh
        return ramp(c / 0.62) if c < 0.62 else 1.0 - ((c - 0.62) / 0.38) ** 2.2

    def hammer_at(g):
        a = math.radians(34) * lift(g)
        d = (d0 * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)).normalized()
        x = (Vector((0, 0, 1)) * math.cos(a) - d0 * math.sin(a)).normalized()
        y = d.cross(x)
        rest = top + Vector((0, 0, 1)) * (0.062 * k_h) - d0 * (0.212 * k_h)
        return Matrix.Translation(rest + Vector((0, 0, 0.022 * lift(g)))) @ Matrix((x, y, d)).transposed().to_4x4()

    r_hand = lambda g: hammer_at(g).translation  # noqa: E731
    side = d0.cross(Vector((0, 0, 1))).normalized()

    def l_hand(g):
        return cup_pos + Vector((0.056, -0.020, -0.026))

    ms = raise_hand_pose(base_s, "R", r_hand, had=side, hap=lambda g: -(hammer_at(g).to_3x3() @ Vector((1, 0, 0))), down=(-0.6, 0.2, -0.75), curl=0.95)
    ms = raise_hand_pose(ms, "L", l_hand, had=(-0.38, -0.76, -0.25), hap=(-0.75, -0.25, -0.45), down=(0.22, -0.62, -0.75), curl=0.68)
    S.person("smith", look=SMITH, size=SMITH_SZ, seed=21, keys=[
        (f0, {"look": cup_pos, **moves.mood("focus")}, 6),
        (f_on + 2, {"look": Vector((0.72, -0.22, 1.38)), **moves.mood("joy", 0.75)}, 7),
    ], **ms)

    # Scot B leans in excitedly at the right end of bench holding out next ball
    mb_base = moves.stand("curious", seed=11, at=(0.82, -0.08, 0), yaw=-68, size=SCOT_SZ, face="joy", arms=False)
    mb = raise_hand_pose(mb_base, "R", lambda g: Vector((0.50, -0.26, bench_z + 0.16)),
                         had=(0.0, -0.82, 0.45), hap=(0.55, -0.3, 0.65), down=(-0.2, -0.85, -0.45), curl=0.55)
    S.person("scot_b", look=SCOT_B, size=SCOT_SZ, seed=11, keys=[
        (f_on, {"look": cup_pos, **moves.mood("joy", 0.9)}, 6),
    ], **mb)

    S.track("cup", lambda g: cup_pos + Vector((0, 0, 0.04)))
    S.track("row", lambda g: Vector((0.26, -0.34, bench_z + 0.05)))
    if S.ghost:
        return
    # Warm timber workshop shell
    wall_m = Q.grain("shop_wall", (0.14, 0.095, 0.062), (0.24, 0.165, 0.105), scale=4, axis=(1, 1, 5), bump=0.4, dist=0.004, rough=0.82)
    floor_m = Q.grain("shop_floor", (0.10, 0.065, 0.038), (0.19, 0.125, 0.072), scale=5, axis=(6, 0.8, 1), bump=0.5, dist=0.005, rough=0.78)
    wood_m = Q.grain("bench_timber", (0.17, 0.105, 0.055), (0.31, 0.20, 0.105), scale=6, axis=(6, 1, 1), bump=0.45, dist=0.003, rough=0.68)
    places.shell(S, -2.8, 2.8, -2.4, 2.0, 2.8, wall_m, floor_m, windows=[("N", -1.2, 0.8, 1.15, 2.25, 2, 1)])
    # Grey Scottish rainy sky outside window
    S.sky((0.36, 0.42, 0.48), 1.4)
    # Workbench + tools + cast iron stove glow on left
    k = Q.Kit()
    k.box((2.4, 0.78, 0.08), (0.2, -0.38, bench_z - 0.04), wood_m, 0.012)
    for lx in (-0.88, 1.28):
        for ly in (-0.68, -0.08):
            k.box((0.09, 0.09, bench_z - 0.08), (lx, ly, (bench_z - 0.08) * 0.5), wood_m, 0.008)
    # Wooden ball-holding cup seated solidly on bench
    k.lathe([(0, 0), (0.048, 0), (0.052, 0.030), (0.042, 0.042), (0.032, 0.025), (0, 0.020)], wood_m, (cup_pos.x, cup_pos.y, bench_z), n=24)
    # Cast iron stove at back left
    iron = Q.col("stove_iron", (0.06, 0.062, 0.068), rough=0.62, metal=0.75)
    k.lathe([(0, 0), (0.28, 0), (0.28, 0.72), (0.22, 0.76), (0.22, 0.80), (0, 0.80)], iron, (-1.85, 1.25, 0), n=22)
    k.tube([(-1.85, 1.25, 0.80), (-1.85, 1.25, 2.8)], 0.075, iron, n=12)
    k.box((0.18, 0.04, 0.14), (-1.85, 0.98, 0.35), glow_mat("stove_fire", (1.0, 0.42, 0.08), power=5.5), 0.01)
    k.ob("workshop_props")
    # Delicate thin curled wood shavings on bench
    shav_m = Q.col("shavings", (0.58, 0.40, 0.19), rough=0.72)
    rnd = R.rng(9)
    shav_curves = []
    for _ in range(14):
        px = rnd.uniform(-0.62, 0.65)
        py = rnd.uniform(-0.56, -0.18)
        if abs(px - cup_pos.x) < 0.085 and abs(py - cup_pos.y) < 0.085:
            continue
        ang = rnd.uniform(0, 6.28)
        shav_curves.append([
            Vector((px + math.cos(ang + u * 2.2) * 0.018 * (0.4 + u),
                    py + math.sin(ang + u * 2.2) * 0.018 * (0.4 + u),
                    bench_z + 0.004 + 0.010 * math.sin(u * 3.14)))
            for u in (0.0, 0.25, 0.5, 0.75, 1.0)
        ])
    ribbon_sheet("wood_shavings", shav_curves, width=0.007, mat=shav_m, normal=(0, 0, 1))
    # Ball seated inside the wooden cup, rotating gently as smith taps it!
    cup_ball = dimpled_ball(0.032, scuffed=True, color=(0.56, 0.43, 0.27), name="cup_ball", subdiv=6, dimples=120, depth=0.042, rad=0.115)
    S.move(cup_ball, lambda g: Matrix.Translation(cup_pos + Vector((0, 0, 0.004))) @ turn_m(0.15, 0.0, (g - f0) * 0.08))
    # Neat row of already-dented balls lined up on the bench
    for i in range(4):
        rb = dimpled_ball(0.028, scuffed=True, color=(0.54, 0.41, 0.26), name=f"bench_ball_{i}", subdiv=5, dimples=110, depth=0.042, rad=0.115)
        S.move(rb, lambda g, i=i: Matrix.Translation((0.18 + i * 0.085, -0.34, bench_z + 0.028)) @ turn_m(0, i * 0.7, i * 1.1))
    # Smooth ball held eagerly in Scot B's right hand
    next_b = smooth_ball(0.028, color=(0.50, 0.36, 0.22), name="next_smooth", subdiv=5, rough=0.30, coat=0.45)
    hold_in_hand(S, "scot_b", "R", next_b, offset=(0.0, -0.026, 0.016))
    # Small sharp hammer strictly attached to smith's right hand!
    S.move(old_hammer("smith_hammer"), lambda g: hammer_at(g) @ Matrix.Scale(k_h, 4), scale=True)
    # Warm hanging lamp + stove bounce + cool grey window rim (balanced exposure!)
    soft_light((0.05, -0.58, 1.85), (0.05, -0.25, bench_z), 16.0, (1.0, 0.78, 0.48), 0.75, gloss=True)
    soft_light((-1.5, 0.8, 0.7), (0.0, 0.1, 1.1), 18.0, (1.0, 0.48, 0.16), 0.9)
    soft_light((0.2, 1.4, 2.0), (0.1, -0.1, 1.2), 28.0, (0.64, 0.78, 0.94), 1.4)
    face_fill(S, "smith", power=6.5, color=(1.0, 0.82, 0.56))
    face_fill(S, "scot_b", power=6.5, color=(1.0, 0.84, 0.62))
