"""Bức tường ảnh trong quán rượu của phim `horse` (C17, C18): vẫn căn phòng của C04, nhiều năm sau; năm người thắng giữa hàng dài ngựa, chủ quán đóng đinh mới, ngựa thò đầu qua cửa sổ."""
import math

import beats
import bpy
import hammer_kit as HK
import horse_gait as G
import horse_land as L
import horse_pub as PUB
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import real
import rig as R
import tongue_archive as TA
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
WX = 3.690                                                                         # mặt tường phía đông
# (y, z, rộng, cao, ảnh, khung): W = người thắng, H = ngựa
ROWS = [(2.62, 1.66, 0.270, 0.480, "horse_w0", 1)]
NAIL = V3((WX - 0.004, 1.42, 1.80))


def _rows():
    """Xếp ảnh hai hàng dọc tường, bốn người thắng còn lại rải giữa ngựa."""
    rnd, out, wins, h = R.rng(12), list(ROWS), {3: "horse_w1", 7: "horse_w2", 12: "horse_w3", 15: "horse_w4"}, 0
    n = 0
    for y in (2.20, 1.90, 1.08, 0.74, 0.28, -0.04, -0.36, -0.68):
        for z in (1.36, 1.84):
            if y == 0.28 and z > 1.6:                                              # chừa chỗ ngọn đèn tường ở y = 0,55
                z = 1.90
            tall = rnd.random() < 0.5
            w, hh = (0.225, 0.300) if tall else (0.285, 0.225)
            name = wins.get(n)
            if name:
                w, hh = 0.235, 0.315
            else:
                name, h = f"horse_h{h % 9}", h + 1
            out.append((y + rnd.uniform(-0.015, 0.015), z + rnd.uniform(-0.02, 0.02), w, hh, name, 1 if name[6] == "w" else 0))
            n += 1
    return out


def frames(S, rows):
    """Khung ảnh thật: nẹp gỗ vát, bìa bồi, kính; ảnh in giấy cũ."""
    dark = Q.grain("frame_dark", (0.030, 0.014, 0.007), (0.095, 0.045, 0.020), scale=7, axis=(8, 8, 0.8), bump=0.2, dist=0.0008, rough=0.3, coat=0.5)
    gold = Q.grain("frame_gold", (0.34, 0.20, 0.050), (0.66, 0.44, 0.14), scale=60, bump=0.4, dist=0.0008, rough=0.34, metal=0.85)
    card = Q.grain("frame_card", (0.60, 0.55, 0.45), (0.72, 0.67, 0.56), scale=300, bump=0.2, dist=0.0002, rough=0.9)
    k = Kit()
    for i, (y, z, w, h, img, win) in enumerate(rows):
        m, b = (gold, 0.026) if win else (dark, 0.020)
        gap = 0.0 if i == 0 else 0.022
        W_, H_ = w + 2 * gap, h + 2 * gap
        x = WX
        for s in (-1, 1):
            k.box((0.026, W_ + 2 * b, b), (x - 0.013, y, z + s * (H_ / 2 + b / 2)), m, 0.005).box((0.026, b, H_ + 2 * b), (x - 0.013, y + s * (W_ / 2 + b / 2), z), m, 0.005)
        if gap:
            k.box((0.006, W_, H_), (x - 0.006, y, z), card, 0.0)
        ob = R.mesh_from(f"photo{i}", [(x - 0.0105, y + w / 2, z - h / 2), (x - 0.0105, y - w / 2, z - h / 2), (x - 0.0105, y - w / 2, z + h / 2), (x - 0.0105, y + w / 2, z + h / 2)], [(0, 1, 2, 3)], TA.paper_mat(f"print_{img}", f"{img}.jpg", tone=(1.0, 0.98, 0.94), rough=0.45))
        TA._uv(ob, np.array((0.0, 1.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0, 1.0)))
        if win and i:                                                              # tấm biển đồng nhỏ dưới ảnh người thắng
            k.box((0.004, 0.07, 0.018), (x - 0.028, y, z - H_ / 2 - b / 2), Q.col("pub_brass", (0.60, 0.38, 0.12), rough=0.22, metal=1.0), 0.002)
    k.ob("photoframes")


def knocks(S):
    a = S.f("C17", 0)
    return [a + 30, a + 47, S.f("C17", "won") + 8, S.f("C17", "four") + 6, S.f("C17", "times") + 2, S.f("C17", 1.0) + 2]


def nailing(S, hits):
    """Chủ quán quay mặt vào tường: tay trái đỡ tường cạnh đinh, tay phải nhấc búa ra sau vai rồi gõ."""
    out = lambda g: 0.034 - 0.0042 * sum(beats.ease((g - h) / 1.5) for h in hits)  # noqa: E731
    go = [beats.stroke(h, up=8, hold=1, down=7, hard=0.85, wind=0.10) for h in hits]
    k = lambda g: max(f(g) for f in go)  # noqa: E731
    m = moves.stand("relaxed", seed=14, at=(WX - 0.60, NAIL.y + 0.06, 0), yaw=90, look=(0.02, -0.55, 1.74))
    inv = m["root"](0).to_3x3().inverted()
    face = lambda g: V3((NAIL.x - out(g), NAIL.y, NAIL.z))  # noqa: E731
    tilt = lambda g: 0.95 * (1 - min(1.0, max(0.0, k(g))))  # noqa: E731
    had = lambda g: inv @ V3((math.cos(tilt(g)), 0, math.sin(tilt(g))))  # noqa: E731

    def hand(g):
        t = tilt(g)
        head = V3((math.cos(t) * 0.062, 0, math.sin(t) * 0.062)) + V3((-math.sin(t), 0, math.cos(t))) * 0.212
        return face(g) - head + V3((-0.16, -0.05, 0.03)) * (t / 0.95)
    m = m.but("R", **moves.hand_on(hand, "R", had=had, hap=lambda _g: inv @ V3((0, 1, 0)), root=m["root"], body=m.pose, curl=0.95, out=0.35))
    rest = V3((WX - 0.016, NAIL.y + 0.20, 1.56))
    m = m.but("L", **moves.hand_on(lambda _g: rest, "L", had=inv @ V3((0.12, -0.25, 1.0)), hap=inv @ V3((1, 0, 0)), root=m["root"], body=m.pose, curl=0.08, out=0.5))
    m = m.plus({"+ch": lambda g: (1.0, (2.5 * sum(beats.ring(g - h, 3.0, 4.0) for h in hits), 5.0 * (1 - k(g)), 0))})
    return m, out


STRIKE = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4()                         # mặt búa theo hướng các khớp ngón


def visitor(S):
    """Con ngựa ngoài cửa sổ: bước tới, thò đầu qua khung, nhìn quanh, rồi rút ra bước đi."""
    a, h, almost, year, b = S.f("C18", 0), S.f("C18", "horses"), S.f("C18", "almost"), S.f("C18", "year"), S.f("C18", 1.0)
    poke = lambda g: beats.ease((g - h + 14) / 26) * (1 - beats.ease((g - year - 2) / 22))  # noqa: E731
    go = G.Rest((5.10, -1.90), -90, ground=lambda _x, _y: -0.02, pose=lambda g: (0.30 + 0.36 * poke(g), 0.18 * math.sin((g - a) * 0.085) * poke(g), 0.10 - 0.16 * poke(g) + 0.06 * beats.ring(g - almost, 1.6, 12)), cocked="HL")
    far = lambda g: 1.15 - 1.28 * poke(g) + 0.5 * beats.ease((g - year - 10) / 28)  # noqa: E731
    walk = G.Pace("walk", G.straight((5.10, -1.90), -90), lambda g: -far(g), ground=lambda _x, _y: -0.02, neck=(0.3, 0, 0), stride=1.1)
    walk.neck = go.neck
    solve = G.tracks(S, walk, "visitor")
    S.track("muzzle", lambda g: solve(g)["head"] @ V3((0, *G.B._h(-1.36, 1.66))))
    S.track("sill", lambda _g: V3((WX, -1.90, 1.48)))
    del b
    return walk, solve


def wall(S):
    """C17 → C18 một đường máy: mở trên tấm ảnh người thắng, lùi ra thấy chủ quán đóng đinh, lướt dọc hàng ảnh ngựa tới cửa sổ rồi chui ra."""
    hits = knocks(S)
    m, out = nailing(S, hits)
    S.person("host", look=PUB.HOST, keys=[(0, moves.mood("focus", 0.6), 0), (S.f("C17", "four"), moves.mood("joy", 0.4, grin=0.3), 10)], **m)
    S.track("photo", lambda _g: V3((WX - 0.0105, ROWS[0][0], ROWS[0][1])))
    S.track("nail", lambda _g: NAIL)
    go, solve = visitor(S)
    if S.ghost:
        return
    P.begin(S, far=900, exposure=0.35)
    mm = PUB.mats()
    PUB.room(S, mm, later=True)
    PUB.outside(S)
    G.build(S, go, "visitor", "chestnut", blaze=0.028, fur=60000, ears=lambda g, s: 0.05 + 0.14 * math.sin(g * 0.19 + 1.7 * s), breath=(0.7, 0.8))
    frames(S, _rows())
    ham = HK.tool()
    S.move(ham.root, lambda g: HK.fist(S, "host", "R", g) @ STRIKE)
    steel = Q.col("nail_steel", (0.42, 0.42, 0.43), rough=0.28, metal=1.0)
    nail = Kit().tube([(0, 0, 0), (0.05, 0, 0)], 0.0017, steel, n=10).tube([(0, 0, 0), (0.0018, 0, 0)], 0.0042, steel, n=14).ob("newnail")
    S.move(nail, lambda g: V3((NAIL.x - out(g), NAIL.y, NAIL.z)))
    plaster(S, hits)
    for i, (x, y, full) in enumerate(((2.22, -0.38, 0.8), (2.48, -0.14, 0.4))):
        PUB.pint(mm, f"pint{i}", full, (x, y, 0.735))
    for y, pw in ((2.35, 15), (1.0, 17), (-0.35, 15)):                             # đèn soi tranh, lệch một phía
        P.soft((2.55, y + 0.35, 2.40), (WX, y, 1.6), pw, (1.0, 0.78, 0.52), 0.35)
    P.soft((5.0, -3.2, 2.6), (4.2, -1.9, 1.5), 60, (1.0, 0.95, 0.86), 1.0)
    for shot, edge in (("C18", "out"),):
        joins.sweep(S, joins.sheet("curtain_out", curtain_mat(), rough=0.010, seed=8), shot, edge, tilt=(0.1, 0.2, 0.05))
    real.mood(bpy.context.scene, V3((WX - 0.5, NAIL.y, 1.7)), world=0.9)


def curtain_mat():
    return Q.fabric("pub_curtain", (0.42, 0.33, 0.20), 420)


def plaster(S, hits):
    """Vụn vữa li ti rơi khỏi chỗ đinh mỗi lần gõ."""
    import belly_water as W  # noqa: PLC0415
    rnd, n = np.random.default_rng(5), 14 * len(hits)
    born = np.repeat(np.array(hits, float), 14)
    p0 = np.array(tuple(NAIL))[None] + rnd.normal(0, 0.006, (n, 3)) * (0.2, 1, 1) + (-0.004, 0, 0)
    v, r = np.stack([-rnd.uniform(0.05, 0.5, n), rnd.normal(0, 0.18, n), rnd.uniform(-0.2, 0.35, n)], 1), rnd.uniform(0.0004, 0.0016, n)

    def fn(g):
        t = np.maximum(0, (g - born) / 30)
        p = p0 + v * t[:, None]
        p[:, 2] -= 4.9 * t * t
        return p, r * ((t > 0) & (p[:, 2] > 0.01))
    W.beads(S, "plasterbits", fn, Q.col("plaster_bit", (0.60, 0.50, 0.34), rough=0.95), 1)


STAGES = {"wall": wall}
__all__ = ["L"]
