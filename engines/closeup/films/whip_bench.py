"""Xưởng da của phim `whip` (C05, C06): người thợ già siết sợi bện quanh cán dày, rồi máy lướt dọc chiếc roi đã xong tới sợi chỉ cuối cùng."""
import math

import beats
import bpy
import hammer_kit as H
import moves
import numpy as np
import places_in as PI
import places_kit as P
import props as Q
import real
import whip_kit as W
from mathutils import Matrix, Vector
from props import Kit, col, grain

TOP = 0.86                                                                         # mặt bàn thợ
MASTER = {"build": "man", "age": "old", "skin": "#c69472", "hair": "#b9b4ac", "hairdo": "short", "beard": True, "top": "shirt_rolled:#5d6f7c", "bottom": "trousers:#3b332b", "shoes": "boots:#3f2a1c", "glasses": "#2a1a10", "face": 5}
CORE = Vector((-0.20, -0.16, 1.10))                                                # tay trái giữ cán tại đây
LONG, THICK = 2.15, 1.75


def coil(name, at, r=0.15, turns=4, mat=None, yaw=0.0):
    """Cuộn roi treo tường."""
    k, rnd = Kit(), np.random.default_rng(int(r * 1000) + turns)
    m = mat or W.braid_mat("whip_thong", *W.LEATHER)
    for i in range(turns):
        rr = r * (1 - 0.05 * i)
        a = np.linspace(0, math.tau, 40)
        k.tube([(rr * math.sin(t) * 0.82, -0.012 - 0.013 * i + 0.006 * math.sin(3 * t + i), -r + rr * math.cos(t) * 1.15) for t in a], 0.0085 - 0.0012 * i, m, n=10)
    k.tube([(0.02, -0.03, -r * 1.9), (0.05 + 0.02 * rnd.random(), -0.03, -r * 1.9 - 0.20)], 0.0155, W.braid_mat("whip_hilt", *W.LEATHER, two=0.9), n=14, radii=[0.9, 1.0]).ball((0.05, -0.03, -r * 1.9 - 0.215), 0.021, W.braid_mat("whip_hilt", *W.LEATHER, two=0.9), 18)
    k.tube([(0, 0.03, 0.03), (0, -0.05, 0.03), (0, -0.055, 0.045)], 0.005, col("peg", (0.05, 0.045, 0.04), rough=0.4, metal=0.7), n=8)
    ob = k.ob(name, None, at)
    ob.rotation_euler = (0, 0, yaw)
    return ob


def shop(S):
    """Xưởng nhỏ: cửa sổ bên trái hắt nắng ngang bàn, da thuộc treo, cuộn roi, giá dụng cụ, đèn bão."""
    P.begin(S, far=200.0, exposure=0.28)
    sun = (-64, 26)
    P.dome(S, sun=sun, nishita=0.10, air=(0.78, 0.76, 0.70), sunny=(2.0, 1.6, 1.1), clouds=0.3)
    wood = grain("shop_boards", (0.090, 0.050, 0.026), (0.215, 0.130, 0.070), scale=3, axis=(9, 9, 0.5), bump=0.45, dist=0.004, rough=0.75)
    PI.shell(S, -2.5, 2.9, -3.4, 1.75, 2.8, wood, P.planks("shop_floor", (0.10, 0.060, 0.033), (0.22, 0.135, 0.075)), windows=[("W", -1.3, 0.5, 0.95, 2.15, 2, 1), ("N", 0.95, 2.0, 1.15, 2.15, 2, 1)], ceiling=wood)
    P.sunlight(sun, 4.6, (1.0, 0.82, 0.56), 0.7)
    oak = grain("bench_oak", (0.120, 0.066, 0.032), (0.33, 0.205, 0.108), scale=3.2, axis=(0.6, 9, 9), bump=0.55, dist=0.0022, rough=0.55, coat=0.12)
    k = Kit()
    for i in range(4):                                                             # mặt bàn bốn tấm ván dày, mép mòn
        k.box((3.3, 0.198, 0.07), (0.55, -0.62 + 0.20 * i, TOP - 0.035), oak, 0.008)
    for x in (-0.95, 0.6, 2.05):
        for y in (-0.60, 0.0):
            k.box((0.10, 0.10, TOP - 0.07), (x, y, (TOP - 0.07) / 2), oak, 0.008)
    k.box((3.1, 0.05, 0.14), (0.55, -0.64, TOP - 0.15), oak, 0.006)
    steel, horn = col("tool_steel", (0.50, 0.49, 0.47), rough=0.30, metal=1.0), grain("tool_handle", (0.16, 0.060, 0.020), (0.36, 0.165, 0.060), scale=20, axis=(1, 6, 6), bump=0.1, dist=0.001, rough=0.35, coat=0.4)
    for i, (x, y, a) in enumerate(((0.16, -0.10, 0.5), (0.27, -0.06, 0.35), (0.98, 0.03, -0.2))):   # dùi, dao thợ da
        t = Matrix.Translation((x, y, TOP + 0.014)) @ Matrix.Rotation(a, 4, "Z")
        k.tube([(0, 0, 0), (0.05, 0, 0), (0.10, 0, 0)], 0.013, horn, n=14, radii=[0.75, 1.0, 0.7], mx=t).tube([(0.10, 0, 0), (0.18 - 0.03 * i, 0, -0.008)], 0.0024, steel, n=8, radii=[1, 0.35], mx=t)
    for x, y, c, h in ((1.55, 0.02, (0.34, 0.15, 0.05), 0.085), (1.68, 0.05, (0.06, 0.035, 0.022), 0.085), (1.62, -0.05, (0.52, 0.38, 0.20), 0.07)):   # cuộn dây da cắt sẵn
        k.lathe([(0.012, 0), (0.046, 0), (0.046, 0.006), (0.032, 0.008), (0.040, h * 0.5), (0.032, h - 0.008), (0.046, h - 0.006), (0.046, h), (0.012, h)], grain(f"lace{int(c[0] * 100)}", tuple(q * 0.6 for q in c), c, scale=300, axis=(0.1, 0.1, 4), bump=0.8, dist=0.0012, rough=0.5), (x, y, TOP), n=32)
    k.ob("bench")
    hide = Kit()
    for i, (x, c) in enumerate(((-1.55, (0.34, 0.165, 0.065)), (-1.05, (0.20, 0.085, 0.035)), (2.45, (0.42, 0.25, 0.12)))):
        m = grain(f"hide{i}", tuple(q * 0.65 for q in c), c, scale=14, bump=0.25, dist=0.002, rough=0.5, coat=0.1)
        hide.grid([[(x + 0.24 * u * (1 + 0.22 * math.sin(v * 3.1 + i)) + 0.02 * math.sin(v * 9 + i), 1.62 - 0.03 * math.cos(u * 5 + v * 3 + i) - 0.02, 2.25 - 1.15 * v - 0.08 * u * u * math.sin(i + 2)) for u in np.linspace(-1, 1, 22)] for v in np.linspace(0, 1, 26)], m)
        hide.tube([(x - 0.30, 1.60, 2.26), (x + 0.30, 1.60, 2.26)], 0.012, steel, n=10)
    hide.ob("hides").modifiers.new("thick", "SOLIDIFY").thickness = 0.004
    for i, (x, z, r) in enumerate(((-0.48, 2.12, 0.15), (-0.08, 2.16, 0.17), (0.34, 2.10, 0.14), (0.66, 2.15, 0.16))):
        coil(f"coil{i}", (x, 1.69, z), r, 4 - i % 2)
    s = Kit().box((1.25, 0.22, 0.03), (0.08, 1.62, 1.42), oak, 0.004)
    for i in range(7):
        h = 0.10 + 0.05 * (i * 3 % 4) / 3
        s.lathe([(0, 0), (0.038, 0), (0.040, 0.004), (0.040, h), (0.030, h + 0.012), (0.030, h + 0.03), (0, h + 0.03)], (Q.glass("dye_glass", (0.20, 0.10, 0.04)), col("tin_can", (0.28, 0.26, 0.22), rough=0.4, metal=0.7), horn)[i % 3], (-0.42 + 0.16 * i, 1.60, 1.436), n=24)
    s.ob("shelf")
    P.imported("Lantern_01", 0.30, (1.95, 0.02, TOP), 0.4)
    P.imported("wooden_crate_01", 0.55, (1.55, 1.25, 0.0), 0.2)
    P.soft((-1.9, -1.0, 1.9), (0.0, -0.1, 1.1), 46, (1.0, 0.86, 0.66), 1.0)
    P.soft((1.9, -2.2, 2.2), (0.9, -0.3, 0.9), 14, (1.0, 0.84, 0.66), 1.6)
    P.dust(S, (3, 2.4, 1.6), 150, (0.012, 0.010, 0.012), (0, -0.3, 1.4), 0.0014, (1.0, 0.84, 0.58), 1.4)


def finished():
    """Chiếc roi đã xong nằm dọc bàn: uốn lượn nhẹ, từ núm cán tới tua sợi."""
    z = TOP + 0.012
    return W.Lay([(-0.42, -0.47, z + 0.013), (-0.20, -0.455, z + 0.011), (0.05, -0.43, z + 0.008), (0.40, -0.47, z + 0.004), (0.75, -0.40, z), (1.05, -0.45, z - 0.003), (1.35, -0.395, z - 0.006), (1.62, -0.43, z - 0.008), (1.90, -0.40, z - 0.009), (2.2, -0.41, z - 0.009)],
                 length=LONG, fat=THICK, n=2600)


def braid(S):
    f0, pull = S.f("C05", 0), S.f("C05", "thick")
    hits = [f0 + 16, f0 + 37, pull + 2, pull + 25, pull + 47]                      # mỗi lần siết một sợi: kéo căng, nhả, luồn qua, kéo tiếp
    go = [beats.stroke(h, up=9, hold=4, down=8, hard=0.55, wind=0.10) for h in hits]
    tight = lambda g: max(q(g) for q in go)  # noqa: E731
    which = lambda g: sum(g > h + 8 for h in hits) % 2  # noqa: E731
    near, far = Vector((0.085, -0.175, 1.135)), Vector((0.245, -0.235, 1.19))
    lay = lambda g: Vector((0, 0.028 * math.sin(g * 0.14), 0.020 * math.cos(g * 0.14)))  # noqa: E731
    right = beats.reach(lambda g: near + lay(g), lambda g: far + Vector((0, 0.03 * (1 - 2 * which(g)), 0.05 * which(g))), tight, arc=(0, -0.4, 1), bulge=0.18)
    left = lambda g: CORE + Vector((-0.016 * tight(g), 0.004 * math.sin(g * 0.11), 0.004 * tight(g)))  # noqa: E731
    sit = moves.stand("relaxed", seed=9, at=(0.0, 0.24, 0.0), yaw=0, arms=True).plus({"+ch": lambda g: (1.0, (12 + 2.0 * tight(g), -4 * tight(g), 0.0)), "+sp": lambda g: (1.0, (6.0, 0.0, 0.0))})
    m = sit.but("L", **moves.hand_on(lambda g: Vector(right(g)), "L", had=(-0.55, -0.80, 0.05), hap=(-0.15, 0.10, -1.0), root=sit["root"], body=sit.pose, curl=0.97, out=0.80))
    m = m.but("R", **moves.hand_on(left, "R", had=(0.10, -0.92, 0.38), hap=(0.0, -0.38, -0.92), root=sit["root"], body=sit.pose, curl=0.93, out=0.65))
    S.track("work", lambda _g: Vector((-0.03, -0.18, 1.12)))
    S.person("master", look=MASTER, seed=9, keys=[(f0, {"look": m.own((-0.03, -0.25, 1.08)), **moves.mood("focus", 0.9)}, 6), *[(h - 3, {"look": m.own((-0.01, -0.25, 1.10)), **moves.mood("effort", 0.55)}, 5) for h in hits], *[(h + 7, {"look": m.own((-0.05, -0.25, 1.08)), **moves.mood("focus", 0.8)}, 6) for h in hits]], **m)
    whip = finished()
    S.track("run", lambda g: Vector(whip.p[int(np.clip(beats.ease((g - S.f("C06", 0)) / (S.f("C06", 1.0) - S.f("C06", 0))), 0, 1) * (whip.n - 1))]))
    for i, u in enumerate((0.02, 0.14, 0.42, 0.70, 0.90, 1.0)):
        S.track(f"p{i}", lambda _g, u=u: Vector(whip.p[int(u * (whip.n - 1))]))
    if S.ghost:
        return
    shop(S)
    W.skin(S, "finished_whip", whip, seg=40, carve=True, two=(0.9, 0.25), tuft=70, still=True)
    # cán đang bện: lõi trần bên phải, phần đã bện bên trái, mép bện loe ra tám sợi
    hold = lambda g: H.fist(S, "master", "R", g).translation  # noqa: E731
    rad = lambda s: np.interp(s, (0, 0.006, 0.020, 0.036, 0.048, 0.30), (0.006, 0.026, 0.0345, 0.032, 0.0225, 0.0215))  # noqa: E731
    stub = W.Lay([(-0.115, 0, 0), (0.0, 0, 0), (0.185, 0, 0)], length=0.30, n=520, r=rad)
    done = W.skin(S, "working_hilt", stub, seg=56, carve=True, two=(0.9, 0.0), tuft=0, still=True)
    lean = Matrix.Rotation(-0.10, 4, "Y") @ Matrix.Rotation(-0.10, 4, "Z")
    S.move(done, lambda g: Matrix.Translation(hold(g)) @ lean)
    core = Kit().tube([(0.16, 0, 0), (0.30, 0, 0)], 0.0165, grain("core_cord", (0.30, 0.22, 0.13), (0.55, 0.43, 0.28), scale=70, axis=(1, 5, 5), bump=0.7, dist=0.0012, rough=0.85), n=24).ob("whip_core")
    S.move(core, lambda g: Matrix.Translation(hold(g)) @ lean)
    strands(S, hold, lean, lambda g: H.fist(S, "master", "L", g).translation, tight, which)
    real.mood(bpy.context.scene, Vector((0.0, 0.05, 1.52)))


def strands(S, hold, lean, fist, tight, which):
    """Tám sợi da: hai sợi trong tay kéo căng, sáu sợi buông cong theo sức nặng. Dải dẹt rộng 7 mm."""
    import belly_water as BW  # noqa: PLC0415
    n, seg = 8, 26
    t = np.linspace(0, 1, seg)
    rnd = np.random.default_rng(3)
    ln, ph = rnd.uniform(0.26, 0.40, n), rnd.uniform(0, 6.28, n)

    def co(g):
        mx = Matrix.Translation(hold(g)) @ lean
        end, k, out = np.array(fist(g)), tight(g), []
        pulled = (0, 4) if which(g) else (1, 5)
        for i in range(n):
            a = i / n * math.tau + 0.3
            base = np.array(mx @ Vector((0.180, 0.0200 * math.cos(a), 0.0200 * math.sin(a))))
            off = np.array(lean.to_3x3() @ Vector((0.035, 0.045 * math.cos(a), 0.045 * math.sin(a))))
            hang = base + off * 1.5 + np.array((0.05 + 0.02 * math.sin(ph[i] + g * 0.06), 0.03 * math.cos(a), -ln[i] * 0.62))
            w = 1.0 if i in pulled else 0.0
            goal = end * w + hang * (1 - w)
            sag = (1 - k) * 0.05 * w
            c = (1 - t)[:, None] ** 3 * base + 3 * (t * (1 - t) ** 2)[:, None] * (base + off) + 3 * (t ** 2 * (1 - t))[:, None] * (goal * (0.45 if w else 0.0) + (base + off) * (0.55 if w else 1.0) + (np.array((0.045, 0, 0.0)) if not w else 0)) + (t ** 3)[:, None] * goal
            c[:, 2] -= sag * np.sin(t * math.pi)
            d = np.gradient(c, axis=0)
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            rad = np.array(lean.to_3x3() @ Vector((0, math.cos(a), math.sin(a))))
            side = np.cross(d, rad)
            side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
            no = np.cross(side, d)
            out.append(np.stack([c + side * 0.0036 + no * 0.0008, c - side * 0.0036 + no * 0.0008, c - side * 0.0036 - no * 0.0008, c + side * 0.0036 - no * 0.0008], 1))
        return np.concatenate(out).reshape(-1, 3)
    f = BW.grid_faces(seg, 4, True)
    faces = np.concatenate([f + i * seg * 4 for i in range(n)])
    ob = BW.morph(S, "leather_strands", co, faces, grain("lace_light", (0.24, 0.100, 0.032), (0.42, 0.195, 0.070), scale=240, bump=0.3, dist=0.0005, rough=0.5, coat=0.15), shadow=True)
    dark = grain("lace_dark", (0.030, 0.012, 0.006), (0.085, 0.034, 0.015), scale=240, bump=0.3, dist=0.0005, rough=0.45, coat=0.2)
    ob.data.materials.append(dark)
    ob.data.polygons.foreach_set("material_index", np.repeat(np.arange(n) % 2, len(f)).astype(np.int32))


STAGES = {"braid": braid}
