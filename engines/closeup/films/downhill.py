"""D-057 — phim downhill: Ben lao xuống dốc, hai ngày sau đùi mới đau. File này: mọi cảnh trên núi và ngọn đồi thoai thoải; nhà ở downhill_home, phòng thí nghiệm ở downhill_lab, trong cơ ở downhill_inside."""
import math

import bpy
import downhill_home
import downhill_inside
import downhill_lab
import downhill_walks
import moves
import numpy as np
import places
import props as Q
import rig as R
from downhill_kit import (BEN, clocked, cloth, cloud, fill, Flat, FPS, ghostly, glow, Kit, puff_mat, ramp, runner, RUTH, shake, Slope, spray, squash, TAU, trail, warm, window)
from mathutils import Matrix, Vector

HILL = Slope()


def hiker(S, name, at, land, turn=180, look=None, seed=1, top="jacket:#c4581f", hair="#3a2415", build="man", watch=None, **kw):
    """Người leo núi đứng né sang bên, mệt, ngoái theo Ben."""
    z = land.z(*at)
    m = moves.stand("tired", seed=seed, at=(at[0], at[1], z), yaw=turn)
    if watch:                                                                      # mắt và đầu đuổi theo người chạy
        inv = m["root"](0).inverted()
        m = m.but(look=lambda g: (1.0, inv @ (watch(g) + Vector((0, 0, 1.3)))))
    S.person(name, look={"build": build, "skin": "#c9835f", "hair": hair, "hairdo": "short" if build == "man" else "ponytail", "top": top, "bottom": "trousers:#3b3a32", "shoes": "boots:#5a3a22", "hat": "beanie:#7a2f22" if seed % 2 else None}, extra=True, **m)
    return m


def poles(S, spots, land):
    """Gậy leo núi cắm bên người nghỉ."""
    k, al, grip_ = Kit(), Q.col("pole_alu", (0.45, 0.46, 0.47), rough=0.3, metal=1.0), Q.col("pole_cork", (0.20, 0.12, 0.06), rough=0.8)
    for x, y in spots:
        z = land.z(x, y)
        k.tube([(x, y, z - 0.03), (x + 0.05, y + 0.12, z + 1.08)], 0.0065, al, n=8).tube([(x + 0.05, y + 0.12, z + 1.08), (x + 0.056, y + 0.134, z + 1.21)], 0.015, grip_, n=10)
        k.lathe([(0.03, 0), (0.03, 0.004), (0.006, 0.01)], grip_, (x + 0.003, y + 0.006, z + 0.04), n=16)
    k.ob("poles")


# ================================================================ C01, C17: lao xuống dốc
def bystanders(S, m, land, spots=((1.75, -3.0), (1.95, -4.4))):
    hiker(S, "walkerA", spots[0], land, 168, seed=3, watch=m.at)
    hiker(S, "walkerB", spots[1], land, 158, seed=6, top="sweater:#2d6a63", hair="#7a4a22", build="woman", watch=m.at)
    if not S.ghost:
        poles(S, [(spots[0][0] + 0.34, spots[0][1] + 0.25), (spots[1][0] - 0.32, spots[1][1] - 0.15)], land)


def rush(S, f0, y0, *, xr=None, clock=None, strike=None, faces=(), hikers=True, people=False, land=HILL, **kw):
    """Ben lao xuống con dốc dưới nắng, sỏi bắn tung; hai người leo núi nép sang bên."""
    m = runner(land, y0=y0, f0=f0, strike=strike, clock=clock, **kw)
    S.person("ben", look={**BEN, **({"xray": xr} if xr else {})}, keys=list(faces), **m)
    S.track("ben", m.at)
    if hikers:
        bystanders(S, m, land)
    if S.ghost:
        return m
    trail(S, land, people)
    cloth(S, "ben", m)
    squash(S, "ben", m)
    fill(S, m)
    spray(S, m, m.clock(min(S.film)), m.clock(max(S.film)))
    return m


GRIN = {**moves.mood("joy", 0.85, jaw=0.30, grin=0.75, squint=0.2, brow=0.45), "look": (0, -7, 0.6)}


def c01(S):
    f0 = S.f("C01", 0.0)
    rush(S, f0, 4.6, strike=(f0 + 5, "R"), faces=[(0, GRIN, 0)])


def c17(S):
    """Ba góc: mặt thở êm bằng mũi · đùi sáng theo từng cú chạm · sát gót giày, khung cuối trùng khung đầu của C01."""
    f0, f1, f2, end = S.f("C17", 0.0), S.f("C17", 0.42), S.f("C17", "the"), S.f("C17", 1.0) + 1
    clock = lambda g: S.f("C01", 0.0) + (g - end if g >= f2 else g - f1 if g >= f1 else g - f0)
    calm = {**moves.mood("calm", 1.0, smile=0.42, brow=0.10), "look": (-0.7, -2.6, 1.42)}
    m = rush(S, S.f("C01", 0.0), 4.6, clock=clock, strike=(S.f("C01", 0.0) + 5, "R"), faces=[(f0, calm, 0), (f0 + 12, {"shut": 0.55}, 8), (f0 + 26, {"shut": 0.0, "smile": 0.6}, 8), (f2, GRIN, 0)], xr=window(S, "R", f1, f2 - 1))
    if not S.ghost:
        glow(S, "ben", "R", m.load("R"))


# ================================================================ C02: gót giày chạm dốc, quay chậm; bóng mờ của bước trên đất phẳng
def ring(S, p, f, clock, n, speed, r, *, mat=None, name="ring", seed=1, tilt=0.0, alpha=1.0):
    """Vòng bụi toả ra quanh chỗ chạm: n cụm, bay đều mọi phía rồi khựng lại vì không khí."""
    rnd, spots = R.rng(seed), []
    for i in range(n):
        a = TAU * (i + rnd.uniform(-0.25, 0.25)) / n
        d = Vector((math.cos(a), math.sin(a), 0))
        d.z = d.y * tilt + rnd.uniform(0.10, 0.22)
        k = rnd.uniform(0.80, 1.15)
        spots.append((f + rnd.uniform(0, 0.4), p + Vector((d.x * 0.03, d.y * 0.07, 0.018)), d * speed * k, r * rnd.uniform(0.75, 1.2)))
    cloud(S, spots, clock, name=name, mat=mat, life=0.75, alpha=alpha)


def c02(S):
    go, hit = S.f("C02", "landings"), S.f("C02", "hit")
    clock = clocked([(S.f("C02", 0.0) - 40, 1.0), (go - 1, 1.0), (go, 0.34), (hit - 2, 0.30), (hit, 0.13), (S.f("C02", 1.0), 0.13), (S.f("C02", 1.0) + 60, 0.13)])
    th = clock(hit)
    m = runner(HILL, y0=-0.4, f0=th, strike=(th, "R"), clock=clock)
    S.person("ben", look=BEN, keys=[(0, GRIN, 0)], **m)
    S.track("ben", m.at)
    f, _q, p = min(m.hits(th - 3, th + 3), key=lambda h: abs(h[0] - th))
    S.track("hit", lambda _g: p)
    flat = Flat(0.0)
    w = runner(flat, y0=-0.4, f0=th, strike=(th, "R"), clock=clock, back=0, sink=0.0)
    _f, _q2, p2 = min(w.hits(th - 3, th + 3), key=lambda h: abs(h[0] - th))
    side = p + Vector((-0.30, 0.0, 0.030)) - p2
    w = w.ride(lambda _g: Matrix.Translation(side))
    S.person("flat", look={**BEN, "hat": None, "watch": None}, **w)
    if S.ghost:
        return
    trail(S, HILL, False)
    cloth(S, "ben", m)
    squash(S, "ben", m, 1.5)
    shake(S, "ben", m)
    fill(S, m)
    ghostly("flat")
    on, gone = go + 2, S.f("C02", 1.0) + 30                                        # bóng mờ chỉ có mặt trong cú cận
    for ob in [o for o in bpy.data.objects if o.name.startswith("flat:")]:
        if ob.type == "MESH" and not ob.hide_render:
            for g in (min(S.film), on):
                ob.hide_render = g < on
                ob.keyframe_insert("hide_render", frame=round(g) - S.start)
    at2 = p + Vector((-0.30, 0.0, 0.030))
    pale, k = R.ghost(Q.tagged("level"), (0.62, 0.80, 1.0), 0.35, 0.9), Kit()
    k.lathe([(0.115, 0), (0.118, 0.0015), (0.121, 0)], Q.col("level_edge", (0.55, 0.78, 1.0), glow=1.6), n=60)
    k.lathe([(0, 0), (0.115, 0)], pale, n=60)
    plate = k.ob("levelplate")
    plate.visible_shadow = False
    S.move(plate, lambda g: Matrix.Translation(at2 + Vector((0, -0.05, -0.002))) @ Matrix.Diagonal((1.0, 1.75, 1.0, 1.0)) @ Matrix.Scale(max(1e-3, ramp(g, go, hit - 2)), 4), scale=True)
    spray(S, m, clock(min(S.film)), th - 4)
    spray(S, m, th - 1, th + 1, chips=46, puffs=0, seed=8, kick=1.0)
    ring(S, p + Vector((0, 0.05, 0)), f, clock, 17, 1.54, 0.105, tilt=HILL.slope, alpha=1.6)
    ring(S, at2 + Vector((0, 0.05, 0)), f, clock, 13, 0.80, 0.055, tilt=0.0, name="ringflat", mat=puff_mat("puff_pale", (0.62, 0.78, 1.0), 0.75), seed=5, alpha=1.5)
    del gone


# ================================================================ C03, C04: cẳng chân kính, sóng va chạm đi lên · đùi mới là chỗ sáng
def shock(S, who, m, q="R", glow_=6.0):
    """Mỗi cú chạm đất gửi một vòng sáng trắng chạy từ cổ chân qua gối rồi tắt ở đùi dưới."""
    mt = Q.col("shockring", (0.80, 0.92, 1.0), glow=glow_)
    J = places_J()
    for i, (r, late) in enumerate(((0.062, 0.0), (0.054, 0.9), (0.047, 1.8))):
        ob = Kit().lathe([(1.0 + 0.045 * math.cos(a), 0.045 * math.sin(a)) for a in np.linspace(0, TAU, 9)], mt, n=48).ob(f"shock{q}{i}")
        ob.visible_shadow = False

        def at(g, r=r, late=late):
            t = m.clock(g) / FPS
            u = ((t - m.gait.land(m.gait.index(q, t))) * FPS - late) / 6.2
            if not 0 < u < 1:
                return Matrix.Translation(S.bone(who, f"shin{q}", g) @ J[f"ankle{q}"]) @ Matrix.Scale(1e-4, 4)
            s = u * 1.45
            if s < 1:
                bone, a, b, v = f"shin{q}", J[f"ankle{q}"], J[f"knee{q}"], s
            else:
                bone, a, b, v = f"thigh{q}", J[f"knee{q}"], J[f"hip{q}"], s - 1
            d = (b - a).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
            wide = r * (1.0 + 0.45 * v if s < 1 else 1.45 + 0.4 * v)
            return S.bone(who, bone, g) @ Matrix.Translation(a.lerp(b, v)) @ d @ Matrix.Scale(wide, 4) @ Matrix.Diagonal((1, 1, max(0.15, 1 - u), 1))
        S.move(ob, at, scale=True)


def places_J():
    import act  # noqa: PLC0415
    return act.J


def c03r(S):
    a, b = S.f("C03", 0.0), S.f("C03", "on")
    clock = clocked([(a - 40, 0.62), (a, 0.62), (b, 0.5), (b + 60, 0.5)])
    m = rush(S, clock(a), 2.2, clock=clock, strike=(clock(S.f("C03", "pounding")) + 1, "R"), faces=[(0, GRIN, 0)], xr=window(S, "R", S.f("C03", "blame"), b + 20, low=True, r=0.125, soft=6), hikers=False)
    if S.ghost:
        return
    shock(S, "ben", m)


def c04r(S):
    a = S.f("C04", "your")
    clock = clocked([(a - 40, 0.42), (a, 0.42), (a + 80, 0.42)])
    m = rush(S, clock(a), 1.4, clock=clock, strike=(clock(S.f("C04", "thighs")) + 1, "R"), xr=window(S, "R"), hikers=False)
    if not S.ghost:
        glow(S, "ben", "R", m.load("R"), 1.6)


REST_ = Slope(0.07)                                                                # chỗ nghỉ: đường mòn gần như bằng


def c03b(S):
    """Ghế nghỉ bên đường: Ben sờ xương bánh chè, nghi ngờ; bà Ruth lắc đầu cười rồi chỉ cao hơn một gang tay."""
    at = Vector((0.55, 0.55, 0.0))
    at.z = REST_.z(at.x, at.y)
    tap, no, high, hum = S.f("C03", "joints"), S.f("C03", "joints") + 4, S.f("C04", "the"), S.f("C04", "the") + 5
    put = Matrix.Translation(at + Vector((-0.10, -0.02, 0)))
    pose = moves.seat_pose(0.46, lean=16, look=(-0.1, -0.62, 0.45))
    knee = lambda q, along_, out=0.085: {f"at{q}": (-1 if q == "R" else 1, 0, along_, out, 0.004 if q == "R" else -0.004)}
    doubt = moves.mood("doubt", 0.95)
    S.person("ben", look=BEN, base=pose, root=lambda _g: put, drive=moves.idle("seated", 3, arms=False, look=False, k=0.7),
             keys=[(0, {**doubt, **knee("R", 0.93), "look": (-0.12, -0.55, 0.52)}, 0), (tap - 4, knee("R", 1.03, 0.075), 6), (tap + 3, knee("R", 0.94), 4), (tap + 8, knee("R", 1.03, 0.075), 5), (tap + 16, {"look": (0.9, -0.5, 1.2)}, 8),
                   (S.f("C04", 0.0), {**knee("R", 1.0), "look": (-0.12, -0.55, 0.55)}, 0), (high + 6, {**knee("R", 0.60, 0.082), "look": (-0.12, -0.50, 0.62)}, 9), (hum + 6, {**moves.mood("surprise", 0.55, skew=0.4), "look": (0.8, -1.2, 1.35)}, 7)])
    ru = Vector((1.18, -0.02, 0.0))
    ru.z = REST_.z(ru.x, ru.y)
    m = moves.stand("curious", seed=4, at=ru, yaw=-52, look=(-0.35, -1.0, 0.95), pose="STAND_RELAXED")
    m = moves.gesture(m, "hip", -30, 9999, "L")
    fing = lambda _g: S.joint("ben", "kneeR", _g) + Vector((0.055, 0.02 + 0.13 * ramp(_g, high - 8, high + 5), 0.150))
    m = m.but("R", **moves.hand_on(fing, "R", had=(0.10, -0.80, -0.60), hap=(0.55, 0.30, -0.70), root=m["root"], body=m.pose, curl=0.42, w=lambda g: ramp(g, S.f("C04", 0.0) - 10, S.f("C04", 0.0)))).plus(
        {"+pelr": lambda g: (ramp(g, S.f("C04", 0.0) - 12, S.f("C04", 0.0)), (20, 0, 0)), "+sp": lambda g: (ramp(g, S.f("C04", 0.0) - 12, S.f("C04", 0.0)), (12, 0, 0))})
    shakes = [(no + 5 * i, {"headr": (0, (13 if i % 2 else -13), 0)}, 5) for i in range(6)]
    S.person("ruth", look=RUTH, size=0.95, keys=[(0, {**moves.mood("joy", 0.55), "look": (-0.35, -1.0, 0.95)}, 0), *shakes, (no + 32, {"headr": (0, 0, 0)}, 6), (S.f("C04", 0.0), {"headr": (0, 0, 0), "look": (-0.45, -0.8, 0.55)}, 0), (hum + 4, {"look": (-0.5, -0.8, 1.0), **moves.mood("joy", 0.8)}, 8)], **m)
    S.track("ben", lambda _g: put.translation)
    hiker(S, "walkerA", (-0.75, 7.2), REST_, 12, seed=3)
    hiker(S, "walkerB", (-0.05, 8.3), REST_, -18, seed=6, top="sweater:#2d6a63", hair="#7a4a22", build="woman")
    if S.ghost:
        return
    places.mountain_trail(S, sun=(-58, 40), slope=REST_.slope, people=False)
    b = Q.bench()
    b.root.location = at + Vector((0.12, 0.10, -0.005))
    bottle = Q.bottle((0.80, 0.35, 0.06), "benchbottle", "steel")
    bottle.root.location = at + Vector((-0.42, -0.02, 0.462))
    warm((-1.1, -2.2, 1.9), (0.5, 0.3, 1.0), 46, (1.0, 0.88, 0.74), 1.4)


# ================================================================ C08, C09: thời gian chạy ngược rồi khựng lại · đùi là phanh
def c08h(S):
    """Dốc núi chạy ngược: bụi hút về gót giày, rồi khựng lại giữa sải chân ngay trước khi gót chạm đất."""
    a, stop, end = S.f("C08", "on"), S.f("C08", "hill"), S.f("C08", 1.0)
    clock = clocked([(a - 30, -1.15), (stop - 1, -1.15), (stop + 1, -0.012), (end + 60, -0.012)])
    tau = clock(stop + 1)
    m = rush(S, tau, -0.2, clock=clock, strike=(tau + 1.9, "R"), faces=[(0, GRIN, 0)])
    if S.ghost:
        return
    rnd, near = R.rng(5), m.at(end)                                                # sỏi treo lơ lửng quanh chân trong khoảnh khắc đứng hình
    k = Kit()
    for _ in range(60):
        p = near + Vector((rnd.uniform(-0.75, 0.75), rnd.uniform(-0.9, 0.7), rnd.uniform(0.05, 0.75) ** 1.3))
        k.ball(p, rnd.uniform(0.003, 0.0085), Q.grain("chipstone", (0.16, 0.115, 0.075), (0.38, 0.30, 0.21), scale=3, bump=0.5, dist=0.1, rough=0.9), 7, (1.0, rnd.uniform(0.6, 1), rnd.uniform(0.5, 0.9)))
    ob = k.ob("hanging")
    for g in (min(S.film), stop - 6):
        ob.hide_render = g < stop - 6
        ob.keyframe_insert("hide_render", frame=round(g) - S.start)


def tilted(land, y, x=0.0):
    """Khung của vật lăn trên dốc (xe đạp): gốc ở mặt đường, trục y nằm dọc dốc."""
    a = math.atan(land.slope)
    z = float(np.mean(land.zs(np.full(9, x), y + np.linspace(-0.5, 0.5, 9), rough=False)))
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "X")


def rider(clock, y_at, *, x=0.98):
    """Người đạp xe leo núi thả dốc bên cạnh, bóp phanh: y_at(khung chuyển động) = chỗ của xe."""
    y0 = y_at(0)
    go = lambda f: (y0 - y_at(clock(f))) / math.cos(math.atan(HILL.slope))
    m = moves.cycle(dist=go, turn=lambda _f: math.pi / 2, look=(0, -8, 0.5), face="focus", seed=7)
    base = lambda f: tilted(HILL, y_at(clock(f)), x)
    out = moves.Move(m["base"], m["drive"], lambda f: base(f) @ Matrix.Translation(Vector((0, go(f), 0))) @ m["root"](f))
    out.bike = lambda f: base(f) @ Matrix.Translation(Vector((0, go(f), 0))) @ m.bike(f)
    out.dist, out.steer = go, m.steer
    return out


def disc(S, bike, dist, hot):
    """Đĩa phanh khoan lỗ của bánh trước, cặp má phanh kẹp chặt, nóng đỏ dần. hot(g) 0..1."""
    hub = bpy.data.objects["bike_axle"]
    steel = R.solid(Q.tagged("rotor"), (0.42, 0.41, 0.40), rough=0.24, metal=1.0)
    n, p = steel.node_tree, steel.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.085, 0.008, 1)
    S.value(p.inputs["Emission Strength"], "default_value", lambda g: 0.85 * hot(g) ** 1.6)
    noise = R._noise(n, R._coords(n), 260, 3, 0.6)
    R._bump(n, p, noise, 0.25, 0.0004)
    k, x0 = Kit(), -0.0335
    wave = lambda a, r: r + 0.0015 * math.cos(12 * a)
    ang = np.linspace(0, TAU, 193)[:-1]
    for x, flip in ((x0 - 0.0011, 1), (x0 + 0.0011, -1)):
        k.grid([[(x, wave(a, r) * math.cos(a), wave(a, r) * math.sin(a)) for a in (ang if flip > 0 else ang[::-1])] for r in np.linspace(0.066, 0.092, 6)], steel, wrap=True)
    for r in (0.066, 0.092):
        k.grid([[(x, wave(a, r) * math.cos(a), wave(a, r) * math.sin(a)) for a in ang] for x in (x0 - 0.0011, x0 + 0.0011)], steel, wrap=True)
    dark, al, blue = Q.col("disc_hole", (0.004, 0.004, 0.005), rough=0.8), Q.col("disc_arm", (0.30, 0.30, 0.31), rough=0.3, metal=1.0), Q.col("disc_blue", (0.05, 0.22, 0.42), rough=0.3, metal=0.9)
    for i in range(48):
        a, r = TAU * i / 48, 0.079 + 0.0065 * ((i % 3) - 1)
        k.lathe([(0.0027, -0.0014), (0, -0.0014)], dark, (x0, r * math.cos(a), r * math.sin(a)), "X", 12)
    for i in range(6):
        a = TAU * i / 6
        k.tube([(x0, 0.020 * math.cos(a), 0.020 * math.sin(a)), (x0, 0.046 * math.cos(a + 0.35), 0.046 * math.sin(a + 0.35)), (x0, 0.068 * math.cos(a + 0.52), 0.068 * math.sin(a + 0.52))], 0.0038, al, n=8, res=4, radii=[1.3, 0.9, 1.0])
        k.lathe([(0.0042, -0.004), (0.0042, 0.002), (0, 0.002), (0, -0.004)], blue, (x0 - 0.002, 0.024 * math.cos(a + 0.2), 0.024 * math.sin(a + 0.2)), "X", 12)
    k.lathe([(0, -0.012), (0.024, -0.012), (0.027, -0.004), (0.027, 0.004)], al, (x0 + 0.004, 0, 0), "X", 32)
    spin = k.ob("rotor", bpy.data.objects["bike_wheel_f"])
    k, body, pad = Kit(), Q.col("caliper", (0.030, 0.031, 0.034), rough=0.35, metal=0.6), Q.grain("padstuff", (0.10, 0.07, 0.05), (0.24, 0.18, 0.13), scale=300, bump=0.4, dist=0.0004, rough=0.8)
    c = Matrix.Translation((x0, 0.058, 0.066)) @ Matrix.Rotation(-0.72, 4, "X")     # cùm phanh sau càng, hai nửa bắt ốc
    for s in (-1, 1):
        k.box((0.017, 0.060, 0.040), (s * 0.0135, 0, 0.004), body, 0.007, mx=c).lathe([(0.0125, -0.003), (0.0125, 0.002), (0.010, 0.004), (0, 0.004)], al, (s * 0.0225, 0, 0.004), "X", 28, mx=c)
        k.box((0.0040, 0.030, 0.022), (s * 0.0040, 0, -0.006), pad, 0.001, mx=c).box((0.0016, 0.034, 0.030), (s * 0.0066, 0, -0.002), al, 0.0006, mx=c)
        for y in (-0.023, 0.023):
            k.lathe([(0.0045, -0.002), (0.0045, 0.003), (0, 0.003)], blue, (s * 0.0225, y, 0.014), "X", 10, mx=c)
    k.tube([(x0 - 0.02, 0.066, 0.090), (x0 - 0.030, 0.078, 0.130), (x0 - 0.018, 0.060, 0.200), (x0 - 0.005, 0.020, 0.300)], 0.0026, body, n=8, res=8)
    k.ob("calipers", hub)
    return spin


def c09(S):
    """Ben lao tiếp, xe đạp vượt qua · đùi kính: chạm đất là cơ sáng lên trong lúc gối gập · đĩa phanh đỏ rực cùng một khuôn hình."""
    a, th, br, end = S.f("C09", 0.0), S.f("C09", "thighs"), S.f("C09", "brakes"), S.f("C09", 1.0)
    clock = clocked([(a - 40, 0.012), (a, 0.012), (a + 5, 1.0), (th - 1, 1.0), (th, 0.36), (br - 1, 0.36), (br, 0.8), (end + 60, 0.8)])
    m = runner(HILL, y0=2.6, f0=clock(a), clock=clock, strike=(clock(th + 7), "R"))
    S.person("ben", look={**BEN, "xray": window(S, "R", th, br - 1)}, keys=[(0, GRIN, 0)], **m)
    S.track("ben", m.at)
    t1 = clock(th)
    path = lambda f: m.raw["root"](f).translation.y + 1.35 - 2.7 * (f - clock(a)) / (t1 - clock(a)) if f < t1 else m.raw["root"](t1).translation.y - 1.35 - (f - t1) / FPS * 5.2 + 2.1 * ((f - t1) / FPS) ** 2
    who = rider(clock, path)
    S.person("cyc", look={"build": "man", "skin": "#8a5a3c", "hair": "#15100c", "top": "jacket:#d9a514", "bottom": "slim:#22262c", "shoes": "sneakers:#2b2f35", "hat": "bike:#e8e4da", "gloves": "#1c1d20"}, extra=True, **who)
    S.track("disc", lambda g: who.bike(g) @ Vector((-0.034, -0.625, 0.34)))
    if S.ghost:
        return
    trail(S, HILL, False)
    cloth(S, "ben", m)
    squash(S, "ben", m)
    fill(S, m)
    glow(S, "ben", "R", m.load("R"), 1.7)
    spray(S, m, clock(min(S.film)), clock(max(S.film)))
    bike = Q.bicycle((0.62, 0.16, 0.03), "bike")
    S.move(bike.root, who.bike, scale=True)
    bike.ride(S, who.dist, who.steer)
    disc(S, bike, who.dist, lambda g: 0.10 + 0.90 * ramp(g, br - 4, br + 14))


STAGES = {"c01": c01, "c02": c02, "c03r": c03r, "c03b": c03b, "c04r": c04r, "c08h": c08h, "c09": c09, "c17": c17, **downhill_home.STAGES, **downhill_lab.STAGES, **downhill_inside.STAGES, **downhill_walks.STAGES}
