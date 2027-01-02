"""Các cảnh ở vạch đích của phim `horse`: lần đầu có người thắng (C02), loạt năm ngựa thắng (C06), ngày nóng (C15), hai phút sau ngựa mới về (C16)."""
import math

import beats
import belly_water as W
import bpy
import downhill_kit as DK
import events
import horse_gait as G
import horse_hill as HH
import horse_land as L
import horse_tack as T
import horse_village as HV
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import real
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
VALE = HV.VALE
TAPE = (0.62, 0.045, 0.035)
FANS = (  # người đứng gần ống kính: lưới nhẹ nhưng mặc đồ thật
    {"build": "woman", "skin": "#d8a583", "hair": "#5a3418", "hairdo": "long", "top": "tee:#d8b23a", "bottom": "jeans:#35506e", "shoes": "sneakers:#e8e4da"},
    {"build": "man", "skin": "#c68f6c", "hair": "#8f8a82", "hairdo": "short", "top": "shirt_rolled:#6d8aa6", "bottom": "trousers:#5a4c3a", "shoes": "boots:#3a2618"},
    {"build": "man", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "buzz", "top": "polo:#2f6b4a", "bottom": "shorts:#8d8168", "shoes": "sneakers:#e8e4da"},
    {"build": "woman", "skin": "#e0b090", "hair": "#b06a30", "hairdo": "ponytail", "top": "tank_covered:#b8453a", "bottom": "shorts:#3b4a5c", "shoes": "sneakers:#f0ece2"},
    {"build": "man", "skin": "#d2a07c", "hair": "#2b1c12", "hairdo": "short", "top": "overshirt:#7a3b2a", "bottom": "jeans:#26364a", "shoes": "boots:#5a3a22"},
    {"build": "woman", "skin": "#b98260", "hair": "#1d130d", "hairdo": "bun", "top": "shirt:#e5ded0", "bottom": "slim:#4a5a46", "shoes": "sneakers:#d8d2c4"},
)

# mỗi năm một người chạy và một người cưỡi khác hẳn nhau; năm thứ ba là con ngựa và cô gái của cả phim
LOSERS = {"y1": {"build": "man", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "buzz", "top": "tee:#2f6b8a", "bottom": "shorts:#22262e", "shoes": "runners:#d8d4c8:#2f6b8a", "face": 23},
          "y2": {"build": "woman", "skin": "#e0b090", "hair": "#b06a30", "hairdo": "ponytail", "top": "tank_covered:#c9a227:#f2ede2", "bottom": "leggings:#23252c", "shoes": "runners:#f0ece2:#c9a227", "face": 24},
          "y3": {"build": "man", "age": "old", "skin": "#d2a07c", "hair": "#b9b4aa", "hairdo": "short", "top": "tee:#3f7a52", "bottom": "shorts:#2c2e33", "shoes": "runners:#e8e4da:#3f7a52", "face": 25}}
RIDERS = {"y1": {"build": "man", "skin": "#c98f6c", "hair": "#3a2415", "hairdo": "short", "top": "raincoat:#2c5a7a", "bottom": "leggings:#3a3f48", "shoes": "boots:#1a1410", "hat": "bike:#2a2c30", "gloves": "#1a1614", "face": 3},
          "y2": {"build": "woman", "skin": "#b98260", "hair": "#1d130d", "hairdo": "bun", "top": "sweater:#7a2f24", "bottom": "leggings:#d8cdb4", "shoes": "boots:#3a2414", "hat": "bike:#3a2018", "gloves": "#2a1c14", "face": 8}}


def fans(S, rows, cheer_at=None, name="fan", coats=False):
    """Khán giả sát dây rào: rows = [(x, y, yaw, kiểu đồ)]; reo lên ở khung cheer_at."""
    for i, (x, y, yaw, j) in enumerate(rows):
        kind = ("clap", "cheer", "clap", "cheer")[i % 4]
        m = moves.stand("relaxed", seed=i + 3, at=(x, y, 0.11), yaw=yaw, look=(0, -3, 1.3))
        m = moves.gesture(m, kind, (cheer_at if cheer_at is not None else S.film[0] - 20) + 5 * (i % 3), 400, "RL"[i % 2])
        look = dict(FANS[j % len(FANS)])
        if coats:
            look["top"] = ("raincoat:#c9a227", "raincoat:#27557a", "jacket:#4a5a3a", "raincoat:#a83a2c")[i % 4]
            look["bottom"] = "jeans:#2a3646"
        S.person(f"{S.name}_{name}{i}", look=look, extra=True, **m)


def face_line(s, ys, j0=0):
    return [(s * 2.78, y, -s * 84, j0 + i) for i, y in enumerate(ys)]


def racer(S, f0, y0=0.0, *, speed=4.0, **kw):
    man = L.man(VALE, y0=y0, f0=f0, speed=speed, dx=0.0, **kw)
    S.track("run", man.at)
    return man


def tape_mat():
    return Q.fabric("finish_tape", TAPE, 500)


def tape(S, hit, man):
    """Băng đích căng ngang; người chạy lao vào thì vắt qua ngực, hai đầu bay ngược ra sau, phất theo gió."""
    n, half = 90, 2.25
    u = np.linspace(-1, 1, n)
    chest = lambda g: man.at(g) + V3((0, -0.165, 1.235))  # noqa: E731

    def fn(g):
        c = np.array(chest(g))
        rest = np.stack([u * half, np.zeros(n) - 0.02, 1.13 + 0.05 * u * u + 0 * u], 1)
        t = (g - hit) / 30
        if t <= 0:
            mid = rest
        else:
            k = beats.ease(t / 0.30)
            s = np.abs(u) * half
            side = np.sign(u)
            wrap = np.clip(s / 0.20, 0, 1)
            x = c[0] + side * (0.185 * np.sin(wrap * math.pi / 2) + 0.05 * np.clip(s - 0.3, 0, 9) + 0.05 * np.sin(s * 6 - g * 0.62 + side) * np.clip(s - 0.25, 0, 1))
            y = c[1] + 0.17 * (1 - np.cos(wrap * math.pi / 2)) + np.clip(s - 0.20, 0, 9) * 0.90
            z = c[2] - 0.02 - 0.16 * np.clip(s - 0.2, 0, 9) + 0.07 * np.sin(s * 5 - g * 0.55) * np.clip(s - 0.25, 0, 1)
            pull = np.stack([rest[:, 0] * (1 - k), rest[:, 1] * 0 + np.minimum(0, c[1]) * np.exp(-(s / (0.25 + 2.2 * k)) ** 2), rest[:, 2]], 1)
            mid = pull * (1 - k) + np.stack([x, y, z], 1) * k
        w = 0.045
        tw = 0.5 * np.sin(u * 9 + g * 0.3) * (1 if t > 0 else 0.1)
        off = np.stack([0 * u, np.sin(tw) * w, np.cos(tw) * w], 1)
        return np.concatenate([mid - off, mid + off])
    i = np.arange(n - 1)
    W.morph(S, "tape", fn, np.stack([i, i + 1, i + 1 + n, i + n], 1), tape_mat(), shadow=True)


def tape_join(S, shot, edge):
    joins.sweep(S, joins.sheet(f"tapefly_{shot}{edge}", tape_mat(), rough=0.010, seed=5), shot, edge, tilt=(0.1, 0, 0.35))


# ================================================================ C02
def first(S):
    a, hit, b = S.f("C02", 0), S.f("C02", "anyone"), S.f("C02", 1.0)
    man = racer(S, hit, -0.02 - 0.0, speed=3.9, look=(0, -8, 1.45))
    for q, x, late in (("R", -1, 0), ("L", 1, 3)):                                  # hai tay vung lên ăn mừng, lấy đà xuống một chút, tay trái trễ vài khung
        go = beats.stroke(hit + 17 + late, up=12, hold=8, down=None, wind=0.06, over=0.05)
        up = lambda g, go=go: max(0.0, go(g))  # noqa: E731
        pt = lambda g, x=x, up=up, rt=man["root"]: rt(g) @ V3((x * (0.30 + 0.10 * up(g)), -0.10 - 0.18 * math.sin(math.pi * min(1, up(g))), 1.25 + 0.72 * up(g)))  # noqa: E731
        man = man.but(q, **moves.hand_on(pt, q, had=(x * 0.12, -0.10, 1.0), hap=(0, -1, 0.1), root=man["root"], body=man.pose, curl=0.75, w=lambda g, up=up: min(1.0, up(g))))
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("strain", 0.8), "jaw": 0.25}, 0), (hit - 4, {**moves.mood("joy", 1.0, grin=0.9), "jaw": 0.45}, 9)], **man)
    fans(S, face_line(1, (-4.2, -2.6, 1.6)) + face_line(-1, (-3.4, 1.9, 3.1), 3), hit)
    for i, s in enumerate((-1, 1)):                                                # hai người giữ băng
        m = moves.stand("relaxed", seed=8 + i, at=(s * 2.42, -0.20, 0.06), yaw=-s * 60, look=(0, -3, 1.3))
        let = lambda g: 1 - beats.ease((g - hit - 1) / 9)  # noqa: E731
        m = m.but("R" if s > 0 else "L", **moves.hand_on(lambda g, s=s: V3((s * 2.25, -0.02, 1.18)), "R" if s > 0 else "L", had=(0, -0.9, 0.2), hap=(0, 0, -1), root=m["root"], body=m.pose, w=let))
        S.person(f"hold{i}", look=FANS[1 + 3 * i], extra=True, **m)
    go = G.Pace("trot", VALE.line(0.0, 74.0), lambda g: 3.0 * (g - a) / 30, ground=VALE.z)
    solve = G.tracks(S, go)
    ride = T.rider(go, solve)
    S.person("ride", look=L.RIDE, extra=True, **ride)
    if S.ghost:
        return
    S.shutter = 0.22
    HV.town(S, "noon", close=True)
    HH.mount(S, go, ride, voxel=0.011, hairs=0.25)
    DK.cloth(S, "run", man)
    DK.squash(S, "run", man)
    tape(S, hit, man)
    tape_join(S, "C02", "out")
    HH.face_light(S, man, 40)
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.8)


# ================================================================ C06: 24 cuộc, ngựa về trước
def year(name, sky, u0, u1, *, coat, pad, trim, rider, banner, wet=0.0, coats=False, kind="canter", speed=6.2, cross=0.45, seed=3, behind=9.0, far_man=True, blaze=0.018, socks=("HL",)):
    """Một năm đua: ngựa băng qua vạch trước, người chạy còn lẹt đẹt phía sau."""
    def make(S):
        a, n = S.f("C06", 0), S.f("C06", 1.0) - S.f("C06", 0)
        f0, f1 = a + n * u0, a + n * u1
        mid = f0 + (f1 - f0) * cross
        go = G.Pace(kind, VALE.line(0.15, 0.4), lambda g: speed * (g - mid) / 30, ground=VALE.z, neck=(0.16, 0, 0))
        solve = G.tracks(S, go)
        ride = T.rider(go, solve)
        S.person("ride" if not rider else f"ride_{name}", look=rider or L.RIDE, keys=[(0, moves.mood("joy", 0.7), 0)], **ride)
        S.track("hoof", lambda g: V3((0.0, (solve(g)["body"] @ V3((0, -0.45, 0))).y, 0.30)))
        man = L.man(VALE, y0=behind, f0=mid, speed=2.9, dx=-0.9, effort=0.9, look=(0.2, -6, 0.9))
        S.person(f"run_{name}", look=LOSERS[name], extra=True, **man)
        S.track("run", man.at)
        fans(S, face_line(1, (-3.4, -1.8, 2.0), seed) + face_line(-1, (-2.6, 1.8), seed + 2), f0 - 20, coats=coats)
        hits = L.kicks(S, name, go, f0 - 2, f1, land=VALE, n=90, color=(0.16, 0.13, 0.10), wide=0.08)
        if S.ghost:
            return
        S.shutter = 0.20
        HV.town(S, sky, wet=wet, close=True, banner=banner, coats=coats, seed=seed)
        HH.mount(S, go, ride, coat=coat, pad=pad, wet=lambda _g: 0.8 if wet else 0.4, blaze=blaze, socks=socks, voxel=0.0080)
        if wet:
            P.rain(S, center=(0, -1.5, 3))
            splashes(S, hits)
        else:
            HH.dust(S, hits, f0, f1, k=0.22)
        P.soft((-1.9, -3.4, 2.6), (0, 0, 1.9), 55, (1.0, 0.95, 0.88), 1.2)
        P.soft((2.4, 2.4, 3.0), (0, 0, 1.6), 45, (0.75, 0.86, 1.0), 1.4)
        real.mood(bpy.context.scene, V3((0.1, 0, 2.3)), world=0.8)
    return make


def splashes(S, hits):
    """Móng đạp xuống đường ướt: nước bắn thành vành thấp."""
    mat, rnd = W.drop_mat("hoofsplash"), np.random.default_rng(4)
    n = 46
    rows = [(g, np.array(p)) for g, _q, p in hits]
    th, v, up, r = rnd.uniform(0, tau, (len(rows), n)), rnd.uniform(0.6, 2.2, (len(rows), n)), rnd.uniform(0.5, 1.9, (len(rows), n)), rnd.uniform(0.002, 0.0065, (len(rows), n))

    def fn(g):
        pos, size = [], []
        for i, (f, p) in enumerate(rows):
            t = max(0.0, (g - f) / 30)
            z = p[2] + 0.02 + up[i] * t - 4.9 * t * t
            pos.append(np.stack([p[0] + (0.06 + v[i] * t) * np.cos(th[i]), p[1] + (0.06 + v[i] * t) * np.sin(th[i]), z], 1))
            size.append(r[i] * (t > 0) * (z > p[2]))
        return np.concatenate(pos), np.concatenate(size)
    W.beads(S, "hoofsplash", fn, mat, 1)


Y1 = year("y1", "grey", 0.0, 0.36, coat="grey", pad=(0.10, 0.20, 0.36), trim=(0.5, 0.5, 0.5), rider=RIDERS["y1"], banner=(0.05, 0.16, 0.34), wet=1.0, coats=True, seed=3, cross=0.55)
Y2 = year("y2", "fair", 0.34, 0.68, coat="chestnut", pad=(0.06, 0.26, 0.12), trim=(0.7, 0.6, 0.1), rider=RIDERS["y2"], banner=(0.05, 0.30, 0.12), seed=4, kind="trot", speed=4.6, cross=0.55, blaze=0.030, socks=("HL", "HR", "FL"))
Y3 = year("y3", "noon", 0.66, 1.0, coat="bay", pad=(0.50, 0.49, 0.45), trim=(0.07, 0.12, 0.24), rider={}, banner=(0.55, 0.05, 0.035), seed=5, cross=0.62, behind=7.0)


# ================================================================ C15: ngày nóng
def straw_hat(k, straw, band):
    k.lathe([(0.19, 0.0), (0.185, 0.006), (0.098, 0.012), (0.094, 0.060), (0.082, 0.100), (0.045, 0.115), (0, 0.117), (0, 0.112), (0.044, 0.110), (0.078, 0.096), (0.090, 0.058), (0.094, 0.008), (0.185, 0.001), (0.19, 0.0)], straw, n=40)
    k.lathe([(0.0985, 0.014), (0.0965, 0.040), (0.0945, 0.040), (0.0965, 0.014)], band, n=40)


def fanning(S, rows):
    """Khán giả lấy mũ rơm quạt: cổ tay phẩy, mũ bám đúng bàn tay."""
    straw, hats = Q.grain("straw", (0.42, 0.29, 0.12), (0.72, 0.56, 0.30), scale=70, axis=(1, 1, 3), bump=0.5, dist=0.001, rough=0.85), []
    for i, (x, y, yaw, j) in enumerate(rows):
        m = moves.stand("tired", seed=i + 11, at=(x, y, 0.11), yaw=yaw, look=(0.1 * (-1) ** i, -3, 1.3))
        q, s = ("R", -1) if i % 2 else ("L", 1)
        swing = lambda g, i=i: math.sin(g * 0.52 + i * 1.9) * (0.75 + 0.25 * math.sin(g * 0.06 + i))  # noqa: E731
        pt = lambda g, m=m, s=s, sw=swing: m["root"](g) @ V3((s * (0.235 + 0.075 * sw(g)), -0.355 - 0.02 * abs(sw(g)), 1.305 + 0.05 * sw(g)))  # noqa: E731
        m = m.but(q, **moves.hand_on(pt, q, had=lambda g, s=s, sw=swing: V3((-s * (0.35 + 0.45 * sw(g)), -0.45, 0.80)), hap=(-s * 0.3, 0.9, 0.3), root=m["root"], body=m.pose, curl=0.85))
        S.person(f"hot{i}", look=FANS[j % len(FANS)], extra=True, keys=[(0, moves.mood("tired", 0.6), 0)], **m)
        hats.append((i, q, pt, m, s, swing))
    if S.ghost:
        return
    for i, _q, pt, m, s, sw in hats:
        k = Kit()
        straw_hat(k, straw, Q.fabric(f"hatband{i % 3}", ((0.35, 0.04, 0.03), (0.04, 0.08, 0.20), (0.03, 0.03, 0.03))[i % 3], 400))
        ob = k.ob(f"hat{i}")

        def at(g, pt=pt, m=m, s=s, sw=sw):
            up = (m["root"](g).to_3x3() @ V3((-s * (0.35 + 0.45 * sw(g)), -0.45, 0.80))).normalized()   # mũ nối dài theo bàn tay, lòng mũ quay vào mặt
            back = m["root"](g).to_3x3() @ V3((0, 1, 0))
            zax = (-(back - up * back.dot(up))).normalized()
            xax = up.cross(zax)
            r = Matrix((xax, up, zax)).transposed().to_4x4()
            return Matrix.Translation(pt(g) + up * 0.165) @ r
        S.move(ob, at)


def pour_arm(S, man, lift, tip):
    """Tay phải giơ chai lên trên đầu, nghiêng cổ chai xuống."""
    pt = lambda g: man["root"](g) @ V3((-0.30 + 0.15 * lift(g), -0.24 + 0.10 * lift(g) - 0.10 * math.sin(math.pi * lift(g)), 1.12 + 0.80 * lift(g)))  # noqa: E731
    w = lambda g: beats.ease(lift(g) * 2.5)  # noqa: E731
    return man.but("R", **moves.hand_on(pt, "R", had=lambda g: V3((0.75 * lift(g), -0.35, 0.55)), hap=lambda g: V3((0.35, 0.10 - 0.3 * tip(g), -0.75)), root=man["root"], body=man.pose, curl=0.85, w=w, down=(-1, 0, -0.1), out=0.9)), pt


def hotday(S):
    a, pour, b = S.f("C15", 0), S.f("C15", "day"), S.f("C15", 1.0)
    man = racer(S, pour, 1.2, speed=3.0, cadence=162, look=(0, -5, 1.35), effort=0.6)
    lift = lambda g: beats.ease((g - pour + 22) / 18)  # noqa: E731
    tip = lambda g: beats.ease((g - pour + 8) / 9)  # noqa: E731
    man, pt = pour_arm(S, man, lift, tip)
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("tired", 0.8), "jaw": 0.28}, 0), (pour - 3, {**moves.mood("relief", 0.9), "shut": 0.95, "jaw": 0.35, "headr": (-14, 0, 0)}, 7), (b - 14, {"shut": 0.0, "headr": (-3, 0, 0)}, 8)], **man)
    fanning(S, face_line(1, (-3.6, -2.2, -0.9, 0.6), 0) + face_line(-1, (-2.9, -1.4, 0.2, 1.8), 2))
    if S.ghost:
        return
    S.shutter = 0.22
    HV.town(S, "hot", close=True, cheer=0.2)
    DK.cloth(S, "run", man)
    DK.squash(S, "run", man)
    bt = Q.bottle(color=(0.06, 0.28, 0.50), name="pourbottle", style="sport")

    def hold(g):
        d = man["root"](g).to_3x3() @ V3((0.35 * tip(g), -0.10, 1.0 - 1.75 * tip(g)))
        up = d.normalized()
        return Matrix.Translation(V3(pt(g)) - up * 0.085) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4()
    S.move(bt.root, hold)
    neck = lambda g: hold(g) @ V3((0, 0, 0.215))  # noqa: E731
    water(S, neck, lambda g: S.joint("run", "head", g) + V3((0, 0, 0.02)), pour, b)
    HH.face_light(S, man, 40)
    HH.shade_sheet(S, "C15", "in", color=(2.4, 2.05, 1.5), way=(-1, 0), span=12)
    water_join(S, "C15", "out")
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.8)


def water_mat():
    m = Q.glass("headwater", (0.88, 0.94, 0.97), 1.33)
    return m


def water_join(S, shot, edge):
    """Gáo nước hất vào ống kính: tấm nước lồi lõm, có bọt khí, phủ kín khung."""
    m = Q.grain("lenswater", (0.20, 0.34, 0.42), (0.70, 0.82, 0.88), scale=22, bump=0.9, dist=0.006, rough=0.06, coat=1.0)
    joins.sweep(S, joins.sheet(f"splash_{shot}{edge}", m, rough=0.016, seed=9), shot, edge, tilt=(0.25, 0, 0.5), way=(-0.5, 0.85))


def water(S, src, head, f0, f1):
    """Nước rơi từ cổ chai xuống đỉnh đầu theo g, vỡ thành tia và giọt, chảy xuống mặt, vai."""
    rnd, n = np.random.default_rng(7), 900
    born = np.sort(rnd.uniform(f0, f1 - 2, n))
    jit, side, lift, r, slow = rnd.normal(0, 0.008, (n, 3)), rnd.uniform(0, tau, n), rnd.uniform(0.1, 1.0, n), 0.0028 + 0.0050 * rnd.random(n) ** 2, rnd.uniform(0.3, 1.3, n)
    at0 = np.array([tuple(src(f)) for f in born])
    vel = np.array([tuple((src(f + 1) - src(f - 1)) * 15) for f in born])
    hd = np.array([tuple(head(f + 4)) for f in born])
    fall = np.sqrt(np.maximum(0.01, 2 * (at0[:, 2] - hd[:, 2] - 0.10) / 9.81))

    def fn(g):
        t = (g - born) / 30
        p = at0 + jit + vel * np.minimum(t, fall)[:, None]
        p[:, 2] = at0[:, 2] - 4.9 * np.minimum(t, fall) ** 2
        q = np.maximum(0, t - fall)
        out = np.stack([np.cos(side), np.sin(side)], 1) * slow[:, None]
        p[:, :2] += out * (0.07 * (q > 0) + 0.85 * q)[:, None] + vel[:, :2] * q[:, None] * 0.8
        p[:, 2] += lift * 1.3 * q - 4.9 * q * q
        ok = (t > 0) & (p[:, 2] > 0.05)
        v = np.stack([vel[:, 0], vel[:, 1], np.where(q > 0, lift * 1.3 - 9.81 * q, -9.81 * t)], 1) / 30
        return p, r * ok, v * 0.7
    W.beads(S, "pourwater", fn, water_mat(), 2)


# ================================================================ C16: hai phút
def win(S):
    """Người thắng chống gối thở; bảng giờ vẫn nhảy; mãi ngựa mới từ dốc chạy vào làng."""
    a, two, b = S.f("C16", 0), S.f("C16", "two"), S.f("C16", 1.0)
    m = moves.pant(a - 60, 400, at=(-0.62, -3.1, 0.05), yaw=14, rest=False, look=(0.15, -1.6, 0.55))
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("tired", 1.0), "jaw": 0.4}, 0), (two - 4, {**moves.mood("joy", 0.8, grin=0.6), "headr": (-16, 24, 0), "look": (0.65, -2.0, 1.05)}, 12)], **m)
    S.track("win", lambda _g: V3((-0.62, -3.35, 1.05)))
    go = G.Pace("trot", VALE.line(0.35, 3.2), lambda g: 3.5 * (g - b) / 30, ground=VALE.z, neck=(0.30, 0, -0.08), tired=0.5)
    solve = G.tracks(S, go)
    ride = T.rider(go, solve, look=(-0.3, -5, 1.3))
    S.person("ride", look=L.RIDE, keys=[(0, moves.mood("tired", 0.6), 0)], **ride)
    fans(S, face_line(1, (-4.9, -2.0, 1.4)) + face_line(-1, (-5.2, -4.0, 1.8), 3), a - 40)
    hits = L.kicks(S, "late", go, two - 4, b, land=VALE, n=90, color=(0.22, 0.17, 0.12), wide=0.08)
    clock = V3((1.72, -1.0, 1.78))
    S.track("clock", lambda _g: clock)
    if S.ghost:
        return
    S.shutter = 0.25
    HV.town(S, "hot", close=True, cheer=0.6)
    HH.mount(S, go, ride, wet=lambda _g: 1.0, breath=(2.0, 1.2))
    HH.dust(S, hits, two, b, k=0.20)
    board(S, clock, a, two, b)
    drips(S, m, a, b)
    P.soft((-2.6, -5.2, 2.5), (-0.6, -3.2, 1.0), 62, (1.0, 0.90, 0.76), 1.1)
    P.soft((1.9, -5.0, 2.8), (0.3, 1, 1.6), 40, (0.85, 0.92, 1.0), 1.5)
    real.mood(bpy.context.scene, V3((-0.62, -3.4, 1.2)), world=0.8)


def drips(S, m, a, b):
    """Mồ hôi nhỏ từ mặt xuống đường, đường lấm tấm ướt."""
    rnd, n = np.random.default_rng(3), 26
    born = rnd.uniform(a - 20, b, n)
    at0 = np.array([tuple(S.joint("run", "head", f) + V3((rnd.uniform(-0.04, 0.04), -0.07, -0.13))) for f in born])

    def fn(g):
        t = np.maximum(0, (g - born) / 30)
        z = at0[:, 2] - 4.9 * t * t
        return np.stack([at0[:, 0], at0[:, 1], z], 1), 0.0030 * (t > 0) * (z > 0.05), np.stack([0 * t, 0 * t, -9.81 * t / 30 * 0.5], 1)
    W.beads(S, "drips", fn, water_mat(), 2)


def board(S, at, a, two, b):
    """Đồng hồ cuộc đua trên chân đế: đếm số phút ngựa còn chậm hơn người thắng."""
    k, body, glass = Kit(), Q.col("clock_body", (0.025, 0.026, 0.028), rough=0.45), Q.col("clock_glass", (0.006, 0.006, 0.007), rough=0.08, coat=1.0)
    k.box((0.86, 0.16, 0.40), at, body, 0.02).box((0.78, 0.01, 0.32), at + V3((0, -0.082, 0)), glass, 0.0)
    for s in (-1, 1):
        k.tube([at + V3((s * 0.26, 0.05, -0.20)), V3((at.x + s * 0.36, at.y + 0.22, 0.05))], 0.016, body, n=8).tube([at + V3((s * 0.20, 0.0, -0.20)), V3((at.x + s * 0.24, at.y - 0.20, 0.05))], 0.016, body, n=8)
    k.ob("raceclock")
    lo = [(a + i * (two - a) / 9, f"+1:{49 + i:02d}") for i in range(9)] + [(two + 2 + i * 14, t) for i, t in enumerate(("+1:58", "+1:59", "+2:00", "+2:01"))]
    lo = [r for r in lo if r[0] < b + 1]
    for i, (f, s) in enumerate(lo):
        ob = HV.sign(s, at + V3((0, -0.090, 0)), 0.27, (1.0, 0.13, 0.03), glow=5.0, name=f"led{i}")
        end = lo[i + 1][0] if i + 1 < len(lo) else b + 9
        S.value(ob, "hide_render", lambda g, f=f, end=end, i=i: not ((g >= f or i == 0) and g < end))


STAGES = {"first": first, "y1": Y1, "y2": Y2, "y3": Y3, "hotday": hotday, "win": win}
__all__ = ["events"]
