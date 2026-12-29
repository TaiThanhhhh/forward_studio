"""Các sân khấu trên phố chạy đua (`race_street`): C01, C02, C12, C15, C16pour, C16run."""
import math

import moves
import numpy as np
import places
import props as Q
from cramp_kit import (
    BANANA_LOOK,
    HELPER_W,
    MARCUS,
    banana_prop,
    banana_shell,
    drink_table,
    finish_arch,
    hold_on,
    leg_xray,
    race_runners,
    ramp01,
    salt_bottle,
)
from mathutils import Euler, Matrix, Vector


def _street_world(S, time="evening", crowd_run=True):
    ns = places.city_street(S, weather="dry", time=time, on="road", style="shops", event="race", people=0, cars=False)
    finish_arch("finish_arch", y=16.5, w=8.4, h=4.8)
    if crowd_run:
        race_runners(S, [
            ("bg_r1", -2.3, 4.2, 2.8, 0),
            ("bg_r2", 2.4, 6.0, 2.6, 1),
            ("bg_r3", -1.9, 10.5, 2.9, 2),
            ("bg_r4", 1.9, 13.0, 2.5, 3),
        ], seed_base=41)
    return ns


def c01(S):
    """Hook: Marcus running well, on 'cramp' his right calf knots up, foot points down, grabs calf."""
    f0, cramp_f = S.f("C01", 0), S.f("C01", "cramp")
    spd = 2.9
    run_mv = moves.run(spd, frm=(0.48, 3.60), to=(0.48, -1.20), start=f0 - 30, stop=cramp_f + 4, seed=7, face="joy")
    base_stand = moves.bases(moves.SHOE)["STAND"]

    def grab_drive(f):
        u = ramp01((f - cramp_f + 2) / 7.0)
        hop = math.sin(max(0.0, f - cramp_f) * 0.48) * 0.045 * u
        p = Vector(run_mv.pose(f)["pel"])
        out = {
            "pel": p + Vector((0.02 * u, 0.0, -0.095 * u + hop)),
            "pelr": (14.0 * u, 4.0 * u, -4.0 * u),
            "sp": (18.0 * u, 2.0 * u, 0.0),
            "ch": (14.0 * u, 0.0, 0.0),
            "ftR": Vector((-0.11, -0.08 * u, moves.SOLE + moves.SHOE + 0.045 * u + hop * 0.5)),
            "ftrR": (28.0 * u, 6.0, 0.0),
            "mtpR": 22.0 * u,
            "ftL": Vector((0.10, 0.06, moves.SOLE + moves.SHOE)),
            "ftrL": (0.0, -6.0, 0.0),
            "haR": Vector((-0.17, -0.30, 0.46)),
            "hadR": (0.06, -0.15, -0.98),
            "hapR": (0.98, -0.12, 0.05),
            "polR": (0.28, -0.82, -0.42),
            "curlR": 0.90,
            "onR": 0.0,
            "haL": Vector((0.03, -0.34, 0.56)),
            "hadL": (-0.15, -0.25, -0.95),
            "hapL": (-0.95, -0.15, 0.08),
            "polL": (-0.20, -0.85, -0.45),
            "curlL": 0.65,
            "onL": 0.0,
        }
        return out

    grab_mv = moves.Move(base_stand, moves.drives(grab_drive, list(grab_drive(cramp_f + 6).keys())), root=run_mv["root"])
    hero_mv = moves.blend(run_mv, grab_mv, cramp_f - 2, cramp_f + 6)
    look = {
        **MARCUS,
        "xray": leg_xray(
            ["kneeR", "ankleR"],
            [(S.l("C01", 0), 0.0), (S.l("C01", "cramp") - 12, 0.0), (S.l("C01", "cramp") - 4, 0.85), (S.l("C01", 1), 0.90)],
            [(S.l("C01", "cramp") - 10, 0.0), (S.l("C01", "cramp") - 2, 1.0), (S.l("C01", 1), 1.0)],
            color="#ff3c14",
            r=0.105,
            fire_r=0.080,
            power=2.6,
        ),
    }
    S.person("hero", look=look, seed=7, keys=[
        (f0, moves.mood("joy", 0.7), 6),
        (cramp_f - 1, {**moves.mood("pain", 1.0), "brow": 0.85, "jaw": 0.48, "headr": (16, 0, -6)}, 4),
    ], **hero_mv)
    race_runners(S, [
        ("r_left", -1.95, 2.5, 2.75, 0),
        ("r_right", 2.10, 3.8, 2.65, 1),
        ("r_back", -1.35, 8.2, 2.95, 2),
        ("r_far", 1.75, 11.4, 2.50, 3),
    ], seed_base=14)
    if S.ghost:
        return
    _street_world(S, "evening", crowd_run=False)
    places.haze(S)


def c02(S):
    """Drinks table: sweat drop macro on brow -> three helpful hands reaching in (cup, banana, salt)."""
    f0, sweat_f, salt_f = S.f("C02", 0), S.f("C02", "sweat"), S.f("C02", "salt")
    hero_mv = moves.stand("tired", seed=7, at=(0.0, 0.0, 0.0), yaw=0.0, face="strain", look=(0.0, -1.8, 1.35))
    S.person("hero", look=MARCUS, seed=7, keys=[
        (f0, {**moves.mood("tired", 0.9), "brow": 0.55}, 6),
        (salt_f - 4, {**moves.mood("surprise", 0.85), "look": (-0.2, -1.0, 1.32)}, 5),
        (salt_f + 10, {**moves.mood("doubt", 0.8), "look": (0.15, -1.0, 1.30)}, 6),
    ], **hero_mv)

    # Three helpers positioned clearly in front/sides, never overlapping Marcus or crossing his chest
    def offer_arm(mv, side, target_fn, f_start):
        hand = moves.hand_on(target_fn, side, root=mv["root"], had=(0.0, 0.9, 0.2), hap=(0, 0, 1), curl=0.75, down=(0.0, -0.5, -0.85), out=0.45, body=mv.pose)
        return moves.blend(mv, mv.but(side, **hand), f_start, f_start + 12)

    vol = moves.stand("relaxed", seed=12, at=(-0.82, -0.54, 0.0), yaw=-108.0, look=(0.0, 0.0, 1.45), face="joy")
    vol = offer_arm(vol, "R", lambda g: Vector((-0.34, -0.46, 1.24 + 0.02 * math.sin(g * 0.15))), salt_f - 18)
    S.person("vol_cup", look={"build": "woman", "skin": "#d6a484", "hair": "#3a2416", "hairdo": "ponytail", "top": "tee:#2d7c66", "bottom": "jeans:#2b3d54", "shoes": "runners"}, seed=12, **vol)

    ban_w = moves.stand("relaxed", seed=15, at=(0.82, -0.48, 0.0), yaw=108.0, look=(0.0, 0.0, 1.45), face="joy")
    ban_w = offer_arm(ban_w, "L", lambda g: Vector((0.34, -0.44, 1.22 + 0.02 * math.cos(g * 0.14))), salt_f - 16)
    S.person("vol_ban", look={"build": "woman", "skin": "#8d5b3e", "hair": "#16110e", "hairdo": "bun", "top": "sweater:#c48e32", "bottom": "trousers:#2d3036", "shoes": "sneakers"}, seed=15, **ban_w)

    salt_m = moves.stand("relaxed", seed=19, at=(-0.82, -1.04, 0.0), yaw=-128.0, look=(0.0, 0.0, 1.45), face="focus")
    salt_m = offer_arm(salt_m, "R", lambda g: Vector((-0.24, -0.68, 1.34 + 0.025 * math.sin(max(0.0, g - salt_f) * 0.7))), salt_f - 14)
    S.person("vol_salt", look={"build": "man", "skin": "#b8825e", "hair": "#2a1e16", "top": "jacket:#465a70", "bottom": "jeans:#263448", "shoes": "sneakers"}, seed=19, **salt_m)

    if S.ghost:
        return
    _street_world(S, "evening", crowd_run=True)
    drink_table((-1.85, 0.85, 0.0), yaw=0.0, name="drink_table")

    # Sweat drop rolling smoothly off Marcus's right brow
    sw_mat = Q.col("sweat_drop", (0.86, 0.94, 0.98), rough=0.02, coat=1.0, alpha=0.58)
    drop_ob = Q.Kit().ball((0, 0, 0), 0.0046, sw_mat, 14, (0.85, 0.75, 1.35)).ob("sweat_drop")
    S.move(drop_ob, lambda g: S.bone("hero", "head", g) @ Matrix.Translation((0.034, -0.118, 1.560 - 0.068 * ramp01((g - sweat_f + 10) / 30.0))))

    # Salt lines on cap brim
    sc = Q.col("cap_salt", (0.88, 0.87, 0.83), rough=0.88)
    salt_arc = Q.Kit().tube([(0.068 * math.cos(a), -0.112 - 0.015 * math.sin(a), 1.588) for a in np.linspace(0.45, math.pi - 0.45, 16)], 0.0022, sc, n=6).ob("cap_salt_line")
    S.move(salt_arc, lambda g: S.bone("hero", "head", g))

    # Handheld props locked to bones
    cup = Q.paper_cup(S=None, sleeve=(0.14, 0.48, 0.72), lid=False, name="offer_cup")
    S.move(cup.root, hold_on(S, "vol_cup", "handR", (0.0, -0.02, -0.05)))
    ban = banana_prop("offer_banana")
    S.move(ban, hold_on(S, "vol_ban", "handL", (0.0, -0.02, 0.0), (18, 0, 22)))
    sb = salt_bottle("offer_salt")
    S.move(sb, hold_on(S, "vol_salt", "handR", (0.0, -0.02, -0.05), (155, 0, 0)))
    places.soft((0.30, -0.95, 1.65), (0.0, -0.1, 1.52), 12, (1.0, 0.86, 0.72), 1.0)
    places.haze(S)


def c12(S):
    """Locked calf: Marcus pushing hard knot with thumbs -> pleading face as banana runner jogs past."""
    f0, cant_f = S.f("C12", 0), S.f("C12", "can't")
    sit_pel = 0.56
    base = moves.bases(moves.SHOE)["STAND"]

    def crouch_push(f):
        press = 0.012 * math.sin((f - f0) * 0.42)
        return {
            "pel": Vector((0.0, 0.06, sit_pel)),
            "pelr": (20.0, 0.0, 0.0),
            "sp": (22.0, 0.0, 0.0),
            "ch": (14.0, 0.0, 0.0),
            "ftR": Vector((-0.11, -0.24, moves.SOLE + moves.SHOE + 0.055)),
            "ftrR": (32.0, 4.0, 0.0),
            "mtpR": 24.0,
            "ftL": Vector((0.12, 0.08, moves.SOLE + moves.SHOE)),
            "ftrL": (0.0, -6.0, 0.0),
            "haR": Vector((-0.18, -0.29 + press * 0.5, 0.37)),
            "hadR": (0.35, -0.20, -0.92),
            "hapR": (0.90, -0.22, 0.25),
            "polR": (0.28, -0.82, -0.42),
            "curlR": 0.85,
            "onR": 0.0,
            "haL": Vector((-0.02, -0.34 + press * 0.5, 0.42)),
            "hadL": (-0.38, -0.25, -0.88),
            "hapL": (-0.88, -0.22, 0.20),
            "polL": (-0.20, -0.85, -0.45),
            "curlL": 0.85,
            "onL": 0.0,
        }

    look = {
        **MARCUS,
        "xray": leg_xray(
            ["kneeR", "ankleR"],
            [(S.l("C12", 0), 0.90), (S.l("C12", 1), 0.90)],
            [(S.l("C12", 0), 1.0), (S.l("C12", 1), 0.95)],
            color="#ff2e10",
            r=0.115,
            fire_r=0.095,
            power=2.8,
        ),
    }
    mv = moves.Move(base, moves.drives(crouch_push, list(crouch_push(f0).keys())))
    S.person("hero", look=look, seed=7, keys=[
        (f0, {**moves.mood("pain", 1.0), "look": (-0.11, -0.30, 0.32), "brow": 0.90, "jaw": 0.50}, 6),
        (cant_f, {**moves.mood("doubt", 0.95), "look": (0.10, -1.40, 0.78), "jaw": 0.38, "headr": (-34, 0, -6)}, 6),
    ], **mv)

    # Fun banana-costume runner jogging smoothly behind Marcus
    ban_mv = moves.run(2.6, frm=(-3.8, 3.2), to=(7.5, 3.2), start=f0 - 10, seed=55, face="joy")
    S.person("banana_guy", look=BANANA_LOOK, seed=55, **ban_mv)
    if S.ghost:
        return
    _street_world(S, "evening", crowd_run=True)
    # Attach yellow banana costume shell to banana runner's chest bone
    bs = banana_shell("banana_costume_shell")
    S.move(bs, lambda g: S.bone("banana_guy", "chest", g) @ Matrix.Translation((0.0, 0.04, -1.18)))

    # Weak blue pulse dying halfway down the calf nerve
    bl_mat = Q.col("weak_blue_12", (0.20, 0.65, 1.0), glow=7.5)
    sp = Q.Kit().ball((0, 0, 0), 0.015, bl_mat, 12).ob("weak_blue_pulse")
    def blue_pos(g):
        u = ((g - f0) % 28) / 28.0
        a = S.bone("hero", "shinR", g) @ moves.J["kneeR"]
        b = S.bone("hero", "shinR", g) @ moves.J["ankleR"]
        return Matrix.Translation(a.lerp(b, min(0.55, u * 0.75)) + Vector((0.0, 0.055, 0.0)))
    S.move(sp, blue_pos)
    S.value(Q.glow(bl_mat), "default_value", lambda g: max(0.0, 9.0 * (1.0 - (((g - f0) % 28) / 22.0))))
    places.haze(S)


def c15(S):
    """Marcus sits on curb with right leg straight; woman runner kneels and slowly stretches his toes back."""
    f0, tendon_f, stop_f = S.f("C15", 0), S.f("C15", "tendon"), S.f("C15", "stop")
    seat_h = 0.22
    sit_base = moves.seat_pose(seat_h, moves.SHOE, hands="thighs")

    def marcus_drive(f):
        pull = ramp01((f - f0 - 6) / 68.0)
        return {
            "pel": Vector((0.0, 0.0, seat_h + 0.088 - moves.SHOE)),
            "pelr": (-8.0 - 4.0 * pull, 0.0, 0.0),
            "sp": (2.0 - 4.0 * pull, 0.0, 0.0),
            "ch": (2.0 - 5.0 * pull, 0.0, 0.0),
            "ftR": Vector((-0.11, -0.78, moves.SOLE + moves.SHOE + 0.04)),
            "ftrR": (22.0 - 38.0 * pull, 4.0, 0.0),
            "mtpR": 0.0,
            "ftL": Vector((0.14, -0.44, moves.SOLE + moves.SHOE)),
            "ftrL": (0.0, -6.0, 0.0),
            "haR": Vector((-0.16, -0.24, seat_h + 0.14)),
            "hadR": (0.12, -0.92, -0.35),
            "hapR": (0.0, 0.0, -1.0),
            "polR": (0.30, -0.60, -0.70),
            "curlR": 0.30,
            "onR": 0.0,
            "haL": Vector((0.16, -0.24, seat_h + 0.14)),
            "hadL": (-0.12, -0.92, -0.35),
            "hapL": (0.0, 0.0, -1.0),
            "polL": (-0.30, -0.60, -0.70),
            "curlL": 0.30,
            "onL": 0.0,
        }

    look = {
        **MARCUS,
        "xray": leg_xray(
            ["kneeR", "ankleR"],
            [(S.l("C15", 0), 0.30), (S.l("C15", "tendon"), 0.90), (S.l("C15", "stop") + 10, 0.85), (S.l("C15", 1), 0.25)],
            [(S.l("C15", 0), 0.90), (S.l("C15", "tendon") + 12, 0.35), (S.l("C15", "stop") + 12, 0.0)],
            color="#ff4818",
            r=0.115,
            fire_r=0.090,
            power=2.2,
        ),
    }
    hero_mv = moves.Move(sit_base, moves.drives(marcus_drive, list(marcus_drive(f0).keys())))
    S.person("hero", look=look, seed=7, keys=[
        (f0, {**moves.mood("strain", 0.8), "look": (-0.10, -0.78, 0.22)}, 6),
        (stop_f - 8, {**moves.mood("relief", 1.0), "headr": (-18, 0, 0), "smile": 0.55, "shut": 0.25}, 10),
    ], **hero_mv)

    # Helpful woman runner kneeling facing Marcus's right foot cleanly with space to pull toes
    kn_base = moves.bases(moves.SHOE)["KNEEL"]
    w_root = Matrix.Translation((-0.14, -1.52, 0.0)) @ Matrix.Rotation(math.pi, 4, "Z")

    def toe_pt(g):
        pull = ramp01((g - f0 - 6) / 68.0)
        return Vector((-0.11, -0.88 + 0.08 * pull, 0.14 + 0.055 * pull))

    w_mv = moves.Move(kn_base, {}, root=lambda _g: w_root)
    inv = w_root.inverted()
    hR = moves.hand_on(lambda g: inv @ (toe_pt(g) + Vector((-0.05, 0.0, 0.0))), "R", root=lambda _g: w_root, had=(0.15, -0.85, -0.42), hap=(0.95, 0.0, 0.2), curl=0.80, down=(0.2, -0.85, -0.45), out=0.45, body=w_mv.pose)
    hL = moves.hand_on(lambda g: inv @ (toe_pt(g) + Vector((0.05, 0.0, 0.0))), "L", root=lambda _g: w_root, had=(-0.15, -0.85, -0.42), hap=(-0.95, 0.0, 0.2), curl=0.80, down=(-0.2, -0.85, -0.45), out=0.45, body=w_mv.pose)
    w_mv = w_mv.but("arms", **hR, **hL)
    S.person("helper", look=HELPER_W, seed=18, keys=[
        (f0, {**moves.mood("focus", 0.7), "look": (0.0, -0.46, 0.20)}, 6),
        (stop_f + 4, {**moves.mood("joy", 0.65), "look": (0.0, -1.25, 0.85)}, 8),
    ], **w_mv)

    if S.ghost:
        return
    _street_world(S, "evening", crowd_run=True)
    # Cool curb block Marcus sits on
    Q.Kit().box((1.65, 0.56, seat_h), (0.0, 0.14, seat_h * 0.5), Q.col("curb_sit", (0.34, 0.33, 0.31), rough=0.82), 0.025).ob("sit_curb")

    # Luminous blue tendon signal pulses returning on "stop back on"
    bl = Q.col("tendon_blue_15", (0.18, 0.78, 1.0), glow=14.0)
    k = Q.Kit()
    orbs = [k.ball((0, 0, 0), 0.011, bl, 10).ob(f"tendon_orb_{i}") for i in range(4)]
    for i, ob in enumerate(orbs):
        def pos_orb(g, i=i):
            u = ((g - tendon_f + i * 7) % 26) / 26.0
            a = S.bone("hero", "footR", g) @ moves.J["ankleR"]
            b = S.bone("hero", "shinR", g) @ moves.J["kneeR"]
            return Matrix.Translation(a.lerp(b, u) + Vector((0.0, 0.052, 0.0)))
        S.move(ob, pos_orb)
    S.value(Q.glow(bl), "default_value", lambda g: 16.0 * ramp01((g - tendon_f + 2) / 14.0))
    places.soft((0.35, -1.15, 1.35), (0.0, 0.0, 0.95), 14, (1.0, 0.88, 0.72), 1.0)
    places.haze(S)


def c16pour(S):
    """Marcus laughs, pours the full paper cup of water over his own head."""
    f0, thirsty_f = S.f("C16", 0), S.f("C16", "thirsty")
    mv = moves.stand("relaxed", seed=7, at=(0.0, 0.0, 0.0), yaw=0.0, face="joy", look=(0.0, -2.0, 1.50))

    def pour_fn(f):
        u = ramp01((f - f0 - 6) / 16.0)
        return Vector((-0.05 * u, -0.22 - 0.08 * (1 - u), 1.38 + 0.42 * u))

    hand = moves.hand_on(pour_fn, "R", root=mv["root"], had=(-0.20, -0.55, 0.80), hap=(0.95, 0.0, 0.1), curl=0.82, down=(0.2, -0.85, -0.45), out=0.50, body=mv.pose)
    mv = mv.but("R", **hand)
    S.person("hero", look=MARCUS, seed=7, keys=[
        (f0, {**moves.mood("joy", 0.9), "smile": 0.65}, 6),
        (thirsty_f - 4, {**moves.mood("joy", 1.0), "smile": 0.85, "jaw": 0.35, "headr": (-14, 0, 4)}, 8),
    ], **mv)
    if S.ghost:
        return
    _street_world(S, "evening", crowd_run=True)
    cup = Q.paper_cup(S=None, sleeve=(0.14, 0.48, 0.72), lid=False, name="pour_cup")
    S.move(cup.root, lambda g: S.bone("hero", "handR", g) @ Matrix.Translation(moves.J["haR"]) @ Euler((math.radians(-125 * ramp01((g - f0 - 12) / 12.0)), 0, 0), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0, -0.02, -0.045)))

    # Shimmering falling water stream & droplets
    wm = Q.col("pour_water", (0.76, 0.90, 0.98), rough=0.02, coat=1.0, alpha=0.62, glow=0.35)
    for i in range(10):
        dr = Q.Kit().ball((0, 0, 0), 0.0085, wm, 10, (0.7, 0.7, 2.2)).ob(f"pour_drop_{i}")
        def dp(g, i=i):
            t = ((g - f0 - 14 + i * 2.5) % 18) / 18.0
            on = 1.0 if g >= f0 + 14 else 0.0
            src = S.bone("hero", "handR", g) @ moves.J["haR"]
            return Matrix.Translation(src + Vector((0.02 * math.sin(i * 2.1), -0.03 * t, -0.06 - 0.50 * t * t))) @ Matrix.Scale(max(0.01, on), 4)
        S.move(dr, dp, scale=True)
    places.haze(S)


def c16run(S):
    """Marcus jogs beside the woman toward the arch; last red spark fades, camera drops to match C01."""
    f0, _go_f = S.f("C16", "it's"), S.f("C16", "go")
    spd = 2.9
    hero_mv = moves.run(spd, frm=(0.48, 3.60), to=(0.48, -6.50), start=f0 - 10, seed=7, face="joy")
    helper_mv = moves.run(spd * 0.98, frm=(-0.58, 3.90), to=(-0.58, -6.20), start=f0 - 10, seed=18, face="joy")
    look = {
        **MARCUS,
        "xray": leg_xray(
            ["kneeR", "ankleR"],
            [(S.l("C16", "it's"), 0.75), (S.l("C16", "go"), 0.60), (S.l("C16", 1), 0.0)],
            [(S.l("C16", "it's"), 0.85), (S.l("C16", "go"), 0.35), (S.l("C16", 1), 0.0)],
            color="#ff3c14",
            r=0.105,
            fire_r=0.080,
            power=2.2,
        ),
    }
    S.person("hero", look=look, seed=7, **hero_mv)
    S.person("helper", look=HELPER_W, seed=18, **helper_mv)
    race_runners(S, [
        ("r_left", -1.95, 2.5, 2.75, 0),
        ("r_right", 2.10, 3.8, 2.65, 1),
        ("r_back", -1.35, 8.2, 2.95, 2),
        ("r_far", 1.75, 11.4, 2.50, 3),
    ], seed_base=14)
    if S.ghost:
        return
    _street_world(S, "evening", crowd_run=False)
    places.haze(S)
