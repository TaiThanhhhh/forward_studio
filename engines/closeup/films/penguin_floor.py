"""Sàn khô và phòng đo của phim `penguin`: gót chạm thảm đẩy sàn ra trước (C04, C05), đo lực trên lối đi (C08, C09)."""
import math

import bpy
import events
import joins
import moves
import numpy as np
import penguin_kit as K
import penguin_people as H
import places
import places_in as PI
import places_kit as P
import props as Q
import real
from mathutils import Matrix, Vector

SUBJECT = {"build": "man", "skin": "#8a5a3c", "hair": "#17110d", "hairdo": "buzz", "top": "tee:#2c3e50", "bottom": "leggings:#15181d", "shoes": "runners:#d8d8d4:#c23b22"}


def hall(S):
    """Sảnh nhà khô ráo sáng sớm: sàn gỗ, thảm dài, áo khoác treo, ô cửa kính hắt nắng xiên."""
    P.begin(S, far=260.0, exposure=0.22)
    PI.outside(S, "garden", "morning", 0, (0, -1))
    cream, dado = P.plaster("hall_wall", (0.66, 0.60, 0.50)), Q.col("hall_dado", (0.16, 0.23, 0.24), rough=0.5)
    PI.shell(S, -1.25, 1.25, -5.2, 6.0, 2.9, cream, P.planks("hall_oak", (0.24, 0.14, 0.07), (0.44, 0.29, 0.15), axis="Y", rough=0.30, coat=0.35), windows=[("E", -2.2, -0.8, 0.5, 2.4, 2, 1), ("E", 1.2, 2.4, 0.5, 2.4, 2, 1)], doors=[("N", -0.5, 0.5, 2.15)],
             skirting=Q.col("hall_trim", (0.74, 0.72, 0.66), rough=0.45), sill=Q.col("hall_trim", (0.74, 0.72, 0.66), rough=0.45))
    k = Q.Kit()
    k.box((0.02, 11.0, 0.95), (-1.235, 0.4, 0.55), dado).box((0.035, 11.0, 0.05), (-1.23, 0.4, 1.04), Q.col("hall_trim", (0.74, 0.72, 0.66), rough=0.45), 0.006)
    k.box((1.0, 0.06, 2.12), (0, 6.02, 1.06), Q.col("hall_door", (0.33, 0.045, 0.03), rough=0.3, coat=0.5), 0.01).ball((0.38, 5.96, 1.02), 0.032, Q.col("brass", (0.55, 0.36, 0.12), rough=0.25, metal=1.0), 14)
    oak = PI.oak("bench_oak", (0.25, 0.15, 0.08), (0.45, 0.30, 0.17), "Y")
    k.box((0.34, 1.30, 0.045), (-1.02, 2.5, 0.46), oak, 0.008)
    for y in (1.95, 3.05):
        k.box((0.30, 0.045, 0.44), (-1.02, y, 0.22), oak, 0.006)
    for i, c in enumerate(((0.28, 0.05, 0.04), (0.10, 0.16, 0.20), (0.42, 0.33, 0.14))):   # áo khoác, khăn treo móc
        y, m = 2.05 + 0.42 * i, Q.fabric(f"hung{i}", c, 420)
        k.tube([(-1.22, y, 1.72), (-1.13, y, 1.70), (-1.12, y, 1.75)], 0.008, Q.col("brass", (0.55, 0.36, 0.12), rough=0.25, metal=1.0), n=8)
        k.grid([[(-1.13 + d * math.cos(a), y + w * math.sin(a) + 0.012 * math.sin(4 * a + z * 7), z) for a in np.linspace(0, math.tau, 30, endpoint=False)] for z, w, d in ((1.72, 0.03, 0.02), (1.64, 0.16, 0.07), (1.35, 0.17, 0.09), (1.00, 0.19, 0.10), (0.86, 0.20, 0.10))], m, wrap=True)
    k.ob("hall_things")
    PI.big_plant("hall_plant", (0.85, 3.6, 0), 1.2, S=S)
    P.sunlight((62, 24), 5.0, (1.0, 0.84, 0.62), 0.7)
    P.soft((1.15, -1.9, 1.2), (0, 0, 0.1), 55, (1.0, 0.93, 0.84), 1.4)
    P.dust(S, (2.2, 5, 2.2), 90, (0.01, 0.01, -0.01), (0, 0, 1.0), 0.0011, (1.0, 0.9, 0.7), 0.7)


def rug(S, heel, hit, slide=0.045):
    """Thảm chùi chân dệt sọc: gót chạm thì cả mảng dưới gót bị đẩy ra trước, vải dồn thành gợn phía trước rồi đứng lại."""
    xs, ys = np.linspace(-0.40, 0.40, 90), np.linspace(-0.75, 0.55, 260)
    X, Y = np.meshgrid(xs, ys)
    X, Y = X + heel.x * 0, Y + heel.y
    rib = 0.0016 * np.sin(Y * 2 * math.pi / 0.011)
    u = Y - heel.y
    side = np.exp(-((X - heel.x) / 0.26) ** 4)
    back, front = np.clip((0.40 - u) / 0.30, 0, 1), np.clip((u + 0.62) / 0.42, 0, 1)
    push = -slide * side * (back ** 2 * (3 - 2 * back)) * (front ** 2 * (3 - 2 * front))
    wave = 0.022 * side * (np.exp(-((u + 0.33) / 0.026) ** 2) + 0.75 * np.exp(-((u + 0.43) / 0.024) ** 2) + 0.45 * np.exp(-((u + 0.51) / 0.022) ** 2))
    k = Q.Kit()
    dark, red, cream = (Q.fabric(f"rug_{n}", c, 700) for n, c in (("dark", (0.035, 0.060, 0.075)), ("red", (0.36, 0.055, 0.035)), ("cream", (0.62, 0.55, 0.42))))
    pick = lambda c, _i, _j: cream if abs(((c[1] - heel.y + 2) % 0.26) - 0.13) < 0.016 else red if abs(((c[1] - heel.y + 2) % 0.26) - 0.05) < 0.03 else dark  # noqa: E731
    k.grid([[(X[j, i], Y[j, i], 0.010 + rib[j, i]) for i in range(len(xs))] for j in range(len(ys))], pick)
    ob = k.ob("rug")
    co = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    i, j = np.rint((co[:, 0] + 0.40) / 0.80 * 89).astype(int), np.rint((co[:, 1] - heel.y + 0.75) / 1.30 * 259).astype(int)
    ob.shape_key_add(name="base")
    key = ob.shape_key_add(name="shoved")
    co[:, 1] += push[j, i]
    co[:, 2] += wave[j, i]
    key.data.foreach_set("co", co.ravel())
    S.value(key, "value", lambda g: float(shove(g, hit)))
    return ob


def shove(g, hit):
    """Thảm bị đẩy đi rồi được sàn giữ lại: vọt nhanh, hãm, hơi bật về."""
    t = max(0.0, (g - hit) / 30)
    return 0.0 if t <= 0 else min(1.06, 1 - math.exp(-t * 11) * math.cos(t * 13))


# ================================================================ C04: một bước chậm trên sàn khô
def step(S):
    f0, hit0 = S.f("C04", 0), S.f("C04", "shove")
    w = moves.walk(1.15, frm=(0.10, 0.9, 0), to=(0.10, -6, 0), at_f=f0, seed=3).slow(0.45, f0)
    hit, q = H.heel(w, hit0, 24)
    S.track("boot", lambda g: Vector(w.world(f"ft{q}", g)))
    S.track("her", lambda g: w.world("pel", g))
    S.track("land", lambda _g: Vector(w.world(f"ft{q}", hit)))
    S.person("her", look={**H.HER, "hat": None, "change": "ở trong nhà, cởi mũ len"}, seed=1, keys=[(f0, {"look": (0, -6, 1.3), **moves.mood("calm")}, 6)], **w)
    if S.ghost:
        return
    hall(S)
    joins.gust(S, "C04", "in", K.lens_snow(), seed=5)                                 # tuyết theo cửa lùa vào sảnh


# ================================================================ C05: gót chạm thảm, đẩy ra trước
def heel(S):
    f0, push = S.f("C05", 0), S.f("C05", "pushes")                                # gót chạm ở "front", tới "pushes" thảm bị đẩy khi chân còn đè lên
    w, hit, q = H.timed(lambda s: moves.walk(1.15, frm=(0.10, 0.75, 0), to=(0.10, -6, 0), at_f=f0 + s, seed=3).slow(0.20, f0), S.f("C05", "front"), 0.20, 45)
    at = Vector(w.world(f"ft{q}", hit)) + Vector((0, 0.05, 0))
    w = w.plus({f"+ft{q}": lambda g: (1.0, (0, -0.042 * shove(g, push) * (1 - moves.act.ease((g - push - 62) / 16)), 0.012))})
    S.track("boot", lambda g: Vector(w.world(f"ft{q}", g)))
    S.track("land", lambda _g: at)
    S.person("her", look={**H.HER, "hat": None, "change": "ở trong nhà, cởi mũ len"}, seed=1, keys=[(f0, {"look": (0, -6, 1.3), **moves.mood("calm")}, 6)], **w)
    ev = events.happen(S, "step", push, at, 0.5)
    if S.ghost:
        return
    hall(S)
    rug(S, at, push)
    events.puff(S, "lint", ev, (0.50, 0.44, 0.34), n=150, r=(0.0001, 0.0006), wide=0.05, up=0.28, rate=0.34 / 30, floor=0.014)


# ================================================================ C08, C09: lối đi có tấm đo lực
LANE = 0.10


def markers(S, who="sub"):
    """Chấm phản quang ở gối, cổ chân, hông: bám đúng xương."""
    import figure as F  # noqa: PLC0415
    dot, pad = Q.col("marker_ball", (0.85, 0.86, 0.88), rough=0.25, glow=0.5), Q.col("marker_pad", (0.02, 0.02, 0.022), rough=0.6)
    for q, s in (("R", -1), ("L", 1)):
        for bone, j, off in (("thigh", "hip", (s * 0.085, -0.02, -0.10)), ("thigh", "knee", (s * 0.064, -0.01, 0.045)), ("shin", "knee", (s * 0.058, -0.02, -0.17)), ("shin", "ankle", (s * 0.052, 0.0, 0.055))):
            p = Vector(F.J[f"{j}{q}"]) + Vector(off)
            ob = Q.Kit().ball((0, 0, 0), 0.0095, dot, 16).ball((-s * 0.007, 0, 0), 0.013, pad, 14, (0.35, 1, 1)).ob(f"mark_{bone}{j}{q}")
            S.move(ob, lambda g, bone=bone, p=p, q=q: S.bone(who, f"{bone}{q}", g) @ Matrix.Translation(p))


def monitor(S, at, yaw, hits):
    """Màn hình lực cản cạnh lối đi: hai đường cong, bước dài hơn thì đỉnh cao hơn 24 %."""
    root = Q.empty("gait_monitor")
    root.location, root.rotation_mode, root.rotation_euler = at, "XYZ", (0, 0, yaw)
    blk, st = Q.col("mon_black", (0.018, 0.019, 0.021), rough=0.35), Q.col("mon_steel", (0.45, 0.46, 0.47), rough=0.3, metal=1.0)
    k = Q.Kit().box((0.86, 0.035, 0.52), (0, 0.022, 0), blk, 0.008).box((0.82, 0.004, 0.48), (0, 0.002, 0), Q.col("mon_bg", (0.010, 0.022, 0.034), rough=0.15, coat=0.5, glow=0.5))
    k.tube([(0, 0.05, -0.10), (0, 0.06, -0.75), (0, 0.06, -1.05)], 0.022, st, n=12).box((0.50, 0.36, 0.025), (0, 0.06, -at[2] + 0.014), blk, 0.008)
    for i in range(5):
        k.box((0.74, 0.001, 0.0014), (0, -0.002, -0.17 + 0.085 * i), Q.col("mon_grid", (0.07, 0.15, 0.20), glow=0.6))
    k.ob("gait_screen", root)
    for i, (hit, c, high, x) in enumerate(hits):
        us = np.linspace(0, 1, 44)
        ys = high * np.sin(math.pi * us) ** 1.3 * (1 - 0.35 * np.sin(2 * math.pi * us))
        ln = Q.Kit().tube([(x + 0.29 * u - 0.145, -0.005, -0.17 + y) for u, y in zip(us, ys, strict=True)], 0.0060, Q.col(f"mon_line{i}", c, glow=5.0), n=8).ob(f"gait_line{i}", root)
        ln.visible_shadow = False
        S.move(ln, lambda g, hit=hit: Matrix.Translation((0, 0, -0.17)) @ Matrix.Diagonal((1, 1, max(0.002, moves.act.ease((g - hit) / 9)), 1)) @ Matrix.Translation((0, 0, 0.17)), scale=True)


def chalk(k, y, c, w=0.62):
    k.grid([[(x, y + s * 0.011 + 0.0016 * math.sin(x * 90 + s), 0.0062) for x in np.linspace(-w / 2, w / 2, 60)] for s in (-1, 1)], c)


def lane(S, hits=(), lines=()):
    places.sport_lab(S, time="day", treadmill=None, bed=False, plates=True, people=False)
    k = Q.Kit()
    white, gold = Q.grain("chalk", (0.55, 0.55, 0.53), (0.86, 0.86, 0.83), scale=160, bump=0.4, rough=0.95), Q.grain("chalk_gold", (0.70, 0.42, 0.03), (0.95, 0.62, 0.08), scale=160, bump=0.4, rough=0.95)
    for y, which in lines:
        chalk(k, y, gold if which else white)
    k.ob("chalk_lines")
    monitor(S, (-1.25, -0.10, 1.18), math.radians(50), hits)


def ready(S):
    f0, go = S.f("C08", 0), S.f("C08", "your")
    w = moves.walk(1.25, frm=(0, 1.30, 0), to=(0, -3.4, 0), start=go - 6, seed=5)
    S.track("sub", lambda g: w.world("pel", g))
    S.track("feet", lambda g: (Vector(w.world("ftR", g)) + Vector(w.world("ftL", g))) / 2)
    S.person("sub", look=SUBJECT, seed=5, keys=[(f0, {"look": (0, -1.3, 0.1), **moves.mood("focus", 0.6)}, 6), (go - 8, {"look": (0, -6, 1.3), **moves.mood("calm")}, 10)], **w)
    if S.ghost:
        return
    lane(S, [(1e6, (0.25, 0.85, 1.0), 0.20, -0.19), (1e6, (1.0, 0.68, 0.12), 0.248, 0.19)], [(-0.42, 0), (-0.52, 1)])
    markers(S)
    joins.sweep(S, K.lens_glove("join_glove_in", 0.42), "C08", "in", far=0.056, path=(0.16, -0.02), spin=0.5)
    real.mood(bpy.context.scene, Vector((0, 1.2, 1.55)))


def gait(S):
    f0, lab, quarter = S.f("C09", 0), S.f("C09", "longer"), S.f("C09", "quarter")
    w = moves.walk(1.42, frm=(0, 1.9, 0), to=(0, -6.0, 0), at_f=f0, cadence=96, seed=5).slow(0.50, f0)
    h1, q1 = H.heel(w, lab, 26)
    h2, _q = H.heel(w, max(quarter, h1 + 14), 26)
    heel_y = Vector(w.world(f"ft{q1}", h1)).y + 0.055
    shift = -0.30 - heel_y                                                          # dời cả lượt đi để gót chạm đúng vạch vàng trên tấm đo
    w = w.ride(lambda _g: Matrix.Translation((0, shift, 0)))
    S.track("sub", lambda g: w.world("pel", g))
    S.track("boot", lambda g: Vector(w.world(f"ft{q1}", g)))
    S.track("line", lambda _g: Vector((0, -0.25, 0.01)))
    S.track("screen", lambda _g: Vector((-1.25, -0.10, 1.18)))
    S.person("sub", look=SUBJECT, seed=5, keys=[(f0, {"look": (0, -6, 1.3), **moves.mood("calm")}, 6)], **w)
    if S.ghost:
        return
    lane(S, [(f0 - 20, (0.25, 0.85, 1.0), 0.20, -0.19), (h1, (1.0, 0.68, 0.12), 0.248, 0.19)], [(-0.20, 0), (-0.302, 1)])
    markers(S)
    joins.gust(S, "C09", "out", K.lens_snow(), seed=12)
    del h2


STAGES = {"step": step, "heel": heel, "ready": ready, "gait": gait}
