"""Người của phim `mouse`: bàn viết 1926, người nhảy dù, người thu nhỏ trên bàn thợ, mảnh vải một phần trăm, cân đòn một nghìn người, ống gió. C03–C05, C07–C10.

Nhà sinh học là người có thật: chỉ thấy lưng và bàn tay."""
import math
import os

import belly_water as W
import bpy
import moves
import mouse_kit as M
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
import skydive_kit as K
from mathutils import Matrix, Vector
from moves import mood
from props import Kit, col, grain

FONT = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
BOFFIN = {"build": "man", "skin": "#d2a184", "hair": "#2a1d15", "hairdo": "short", "top": "blazer:#4a4236", "bottom": "trousers:#3b362f", "shoes": "boots:#2a1c12"}
NOA = {"build": "man", "skin": "#8f5b3d", "hair": "#120d0a", "hairdo": "short", "suit": "skydive", "suit_color": "suit:#c9391f:#e9e4d8", "hat": "sky:#e9e4d8", "gloves": "#1a1c20", "shoes": "runners:#e6e2d8:#c9391f"}
TEAL = "#1f7f86"
EVE = {"build": "woman", "skin": "#b98260", "hair": "#2b1a10", "hairdo": "ponytail", "top": f"longsleeve:{TEAL}", "bottom": "leggings:#243038", "shoes": "sneakers:#e8e4da"}
BEN = {"build": "man", "skin": "#c58c66", "hair": "#3a2616", "hairdo": "short", "beard": "stubble", "top": "tee:#d9902a", "bottom": "jeans:#2a3a52", "shoes": "sneakers:#e6e6e2"}


def script(text, at, h, m, font="segoesc.ttf", align="LEFT"):
    """Chữ viết tay nằm trên trang giấy (đọc từ phía −y nhìn về +y khi yaw = 0)."""
    cu = bpy.data.curves.new(Q.tagged(f"ink_{text[:12]}"), "FONT")
    cu.font = bpy.data.fonts.load(os.path.join(FONT, font), check_existing=True)
    cu.body, cu.size, cu.align_x, cu.resolution_u, cu.offset = text, h, align, 3, 0.00006
    cu.materials.append(m)
    ob = P.put("ink", cu, None, at)
    return ob


def stroke(S, name, pts, r, m, grow=None, parent=None):
    """Nét mực: ống dẹt mảnh; grow(khung) 0..1 = vẽ tới đâu."""
    cu = bpy.data.curves.new(Q.tagged(name), "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 1, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts, strict=True):
        q.co = (*p, 1)
    cu.materials.append(m)
    ob = P.put(name, cu, parent)
    ob.scale.z = 0.25
    if grow:
        cu.bevel_factor_mapping_end = "SPLINE"
        S.value(cu, "bevel_factor_end", lambda g: min(1.0, max(0.0, grow(g))))
    return ob


def dense(pts, n=12):
    p = np.asarray(pts, float)
    t = np.arange(len(p))
    return [tuple(moves.pchip(t, p, u)) for u in np.linspace(0, len(p) - 1, n * (len(p) - 1) + 1)]


# ================================================================ C03: bàn viết 1926
PAGE = Vector((1.00, -0.050, 0.7835))


def _drawn(S, paper):
    """Trang viết tay: câu của Haldane (1926) và hai hình phác: con chuột đi tiếp, người ngã."""
    ink = col("iron_ink", (0.012, 0.012, 0.030), rough=0.45)
    del paper
    lines = ("You can drop a mouse down a", "thousand-yard mine shaft; and,", "on arriving at the bottom,", "it gets a slight shock", "and walks away ...")
    turn = Matrix.Rotation(math.pi, 4, "Z")                                        # người viết ngồi phía +y: chữ xuôi với người ấy
    root = Q.empty("page_ink")
    for i, t in enumerate(lines):
        script(t, (-0.092, 0.118 - 0.0165 * i, 0.0006), 0.0118, ink).parent = root
    script("... a man is broken.", (-0.030, -0.128, 0.0006), 0.0118, ink).parent = root
    mouse = [(-0.086, -0.004), (-0.078, 0.004), (-0.066, 0.008), (-0.056, 0.017), (-0.040, 0.019), (-0.028, 0.012), (-0.024, 0.002), (-0.034, -0.003), (-0.052, -0.004), (-0.070, -0.004), (-0.086, -0.004)]
    man = {"spine": [(0.040, -0.040), (0.047, -0.056), (0.058, -0.070)], "legA": [(0.058, -0.070), (0.074, -0.066), (0.084, -0.052)], "legB": [(0.058, -0.070), (0.072, -0.080), (0.090, -0.080)],
           "armA": [(0.042, -0.044), (0.030, -0.056), (0.016, -0.052)], "armB": [(0.043, -0.045), (0.058, -0.040), (0.066, -0.026)]}
    rows = {"mouse": mouse, "tail": [(-0.024, 0.002), (-0.012, 0.000), (-0.004, 0.008), (0.006, 0.006)], "ear": [(-0.068, 0.009), (-0.069, 0.016), (-0.062, 0.017), (-0.060, 0.010)], "l1": [(-0.064, -0.004), (-0.068, -0.011)], "l2": [(-0.058, -0.004), (-0.055, -0.011)],
            "l3": [(-0.036, -0.003), (-0.040, -0.010)], "l4": [(-0.030, 0.000), (-0.026, -0.009)], "road": [(-0.092, -0.0125), (-0.050, -0.0120), (0.004, -0.0128)], **man}
    for i in range(4):
        rows[f"wind{i}"] = [(0.022 + 0.019 * i, -0.010 + 0.004 * (i % 2)), (0.022 + 0.019 * i, -0.022 + 0.003 * (i % 2))]
    rows["floor"] = [(0.004, -0.099), (0.050, -0.100), (0.094, -0.0985)]
    for k, p in rows.items():
        stroke(S, f"sk_{k}", [(x, y, 0.0004) for x, y in dense(p, 9)], 0.00042, ink, parent=root)
    stroke(S, "sk_head", [(0.0335 + 0.0062 * math.cos(a), -0.0330 + 0.0070 * math.sin(a), 0.0004) for a in np.linspace(0, math.tau * 1.04, 40)], 0.00042, ink, parent=root)
    stroke(S, "sk_eye", [(-0.0775, 0.0015, 0.0004), (-0.0770, 0.0018, 0.0004)], 0.0008, ink, parent=root)
    root.matrix_world = Matrix.Translation(PAGE + Vector((0, 0, 0.0004))) @ turn @ Matrix.Rotation(-0.10, 4, "Z")
    return root.matrix_world.copy()


def desk(S):
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    page = Matrix.Translation(PAGE + Vector((0, 0, 0.0004))) @ Matrix.Rotation(math.pi - 0.10, 4, "Z")
    on = lambda x, y, z=0.0: page @ Vector((x, y, z))  # noqa: E731
    a, b, c, d = on(0.010, -0.018), on(0.100, -0.094), on(0.098, -0.020), on(0.012, -0.092)
    t0, t1 = f("said") + 4, f("wouldnt")
    up = Vector((0, 0, 0.016))
    w0 = f("biologist")
    rows = [(f(0.0) - 4, on(-0.050, 0.050)), (w0, on(-0.012, 0.050)), (w0 + 8, on(0.02, 0.036) + up), (t0 - 2, a + up), (t0, a), (t0 + 9, b), (t0 + 12, (b + c) / 2 + up), (t1, c), (t1 + 9, d), (t1 + 16, d + up * 2.2), (f(1.0) + 6, d + up * 3 + Vector((-0.03, 0.03, 0)))]
    base = moves.through([(g, {"p": p}) for g, p in rows])
    wig = lambda g: Vector((0.0012 * math.sin(g * 1.7), 0.0022 * math.sin(g * 2.3), 0)) * (g < w0)  # noqa: E731
    tip = lambda g: Vector(base(g)["p"]) + wig(g)  # noqa: E731
    m = moves.stand("seated", seed=3, pose={**moves.seat_pose(0.46, lean=10), "look": (0.0, -0.62, 0.80)}, at=(1.02, 0.50, 0), yaw=0, arms=False)
    m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ (tip(g) + Vector((0, 0, 0.02)))))
    shaft = Vector((-0.10, 0.42, 0.90)).normalized()                              # bút tựa kẽ ngón cái, thân bút nhô lên khỏi bàn tay
    m = m.but("R", **moves.hand_on(lambda g: tip(g) + Vector((-0.034, 0.042, 0.036)), "R", root=m["root"], body=m.pose, curl=0.62, out=0.5, had=(0.42, -0.80, -0.40), hap=(0.55, 0.12, -0.82)))
    m = m.but("L", **moves.hand_on(lambda _g: PAGE + Vector((0.165, 0.080, 0.016)), "L", root=m["root"], body=m.pose, curl=0.18, out=0.55, had=(-0.52, -0.85, -0.04), hap=(0.0, 0.0, -1.0)))
    S.person("boffin", look=BOFFIN, keys=[(f(0.0), mood("focus", 0.7), 0)], **m)
    S.track("page", lambda _g: PAGE.copy())
    S.track("fig", lambda _g: on(0.050, -0.055))
    S.track("tip", tip)
    if S.ghost:
        return
    out = places.patent_office(S, "evening")
    out.chair.location, out.chair.rotation_euler = (1.02, 0.56, 0), (0, 0, 0)
    paper = col("cream_paper", (0.70, 0.63, 0.48), rough=0.85, noise=0.10, scale=40)
    k = Kit()
    for i, (dx, dy, a_) in enumerate(((0.012, -0.010, 0.05), (-0.008, 0.006, -0.03), (0, 0, -0.10))):
        k.box((0.225, 0.300, 0.0005), (0, 0, 0), paper, mx=Matrix.Translation(PAGE + Vector((dx, dy, -0.0012 + 0.0006 * i))) @ Matrix.Rotation(a_, 4, "Z"))
    k.ob("sheets")
    _drawn(S, paper)
    red = col("red_ink", (0.55, 0.012, 0.010), rough=0.35)
    lift = lambda p: p + Vector((0, 0, 0.0005))  # noqa: E731
    bow = lambda p, q: [tuple(lift(p.lerp(q, u) + Vector((0.004 * math.sin(math.pi * u), 0.003 * math.sin(math.pi * u), 0)))) for u in np.linspace(0, 1, 24)]  # noqa: E731
    for n, p, q, g0 in (("x1", a, b, t0), ("x2", c, d, t1)):
        ob = stroke(S, n, bow(p, q), 0.0011, red, lambda g, g0=g0: 0.0001 if g < g0 else M.st(g, g0, g0 + 9))
        ob.scale.z = 1.0
    pen = Kit().lathe([(0.0002, 0), (0.0012, 0.006), (0.0024, 0.018), (0.0030, 0.022)], col("nib", (0.62, 0.45, 0.16), rough=0.22, metal=1.0), n=14)
    pen.lathe([(0.0030, 0.022), (0.0046, 0.030), (0.0056, 0.060), (0.0056, 0.118), (0.0048, 0.135), (0, 0.137)], col("ebonite", (0.012, 0.010, 0.010), rough=0.16, coat=0.8), n=22).lathe([(0.0059, 0.080), (0.0059, 0.084)], Q.mats_get("nib"), n=22)
    x = shaft.orthogonal().normalized()
    basis = Matrix((x, shaft.cross(x), shaft)).transposed().to_4x4()
    S.move(pen.ob("pen"), lambda g: Matrix.Translation(tip(g)) @ basis)
    P.imported("tea_set_01", 0.125, (1.40, -0.06, 0.7825), 0.6, part="cup|Cup") if _has("tea_set_01", "cup") else None
    P.soft((0.62, 0.55, 1.45), PAGE, 5.0, (1.0, 0.78, 0.50), 0.25)
    P.soft((1.7, -0.9, 1.35), PAGE + Vector((0, 0.3, 0.2)), 7.0, (1.0, 0.70, 0.42), 0.4)


def _has(name, word):
    """Trong bộ mẫu quét có mảnh tên chứa `word` không."""
    import json  # noqa: PLC0415
    path = os.path.join(f"{P.LIB}_more", name, f"{name}.gltf")
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf8") as fh:
        return any(word in (q.get("name") or "").lower() for q in json.load(fh)["nodes"])


# ================================================================ C04–C05: giữa trời
def jump(S):
    """Rơi nhanh dần rồi khí đẩy lại vừa bằng sức nặng."""
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    push, same = f("air"), f("just")
    v = M.path([(f(0.0) - 5, 14.0), (f("speeds"), 26.0), (push, 47.0), (same + 6, 54.0), (f(1.0) + 6, 54.0)])
    buck = lambda g: M.st(g, push - 4, push + 8) * (1 - 0.45 * M.st(g, same, f("hard")))  # noqa: E731
    m = moves.freefall("belly", seed=12)
    m = m.ride(lambda g: Matrix.Translation((0.02 * math.sin(g * 0.09), 0, 0.05 * M.st(g, push, same) + 0.010 * buck(g) * math.sin(g * 0.9))) @ Matrix.Rotation(0.05 * math.sin(g * 0.05), 4, "Z"))
    S.person("noa", look=NOA, keys=[(f(0.0), {"look": (0.1, -3.0, 2.6), **mood("fear", 0.5)}, 0), (push, {"look": (0.1, -3.2, 3.2), **mood("strain", 0.8)}, 8), (same + 4, {"look": (0.2, -3.4, 3.6), **mood("relief", 0.8)}, 12)], **m)
    S.track("noa", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    fall = K.fell([(g, v(g)) for g in np.linspace(f(0.0) - 5, f(1.0) + 6, 24)], 300)
    K.air(S, fall)
    K.dress(S, "noa", on=lambda g: M.lerp(0.35, 1.25, min(1.0, v(g) / 54)), cheeks=0.9)
    run = K.fell([(g, v(g) * 0.052) for g in np.linspace(f(0.0) - 60, f(1.0) + 8, 24)])
    lines = [[p + Vector((0, -0.25, -0.10)) for p in ln] for ln in K.around(0.42, wide=1.6, rings=3, spokes=13, lo=-2.0, hi=1.6, squash=(1.0, 1.25))]
    K.parcels(S, "under", K.rush(lines, 130, run, on=lambda g, i: 0.25 + 0.75 * M.st(g, push - 10, same) if i % 2 else M.st(g, push - 14, push + 4)), 0.019)
    K.face_light((0.9, -2.0, -0.9), (0, -0.6, 0), 9)


def terminal(S):
    """Cận mặt, má rung vì gió; đồng hồ trên cổ tay dừng ở 120."""
    f = lambda w, n=1: S.f("C05", w, n)  # noqa: E731
    lift = f("about")
    m = moves.freefall("belly", seed=14, calm=0.7)
    near, away = ((0.13, -0.36, 1.46), (-0.95, -0.02, 0.28), (0.05, -0.90, -0.42), 0.35), ((0.42, -0.10, 1.40), (0.3, 0.1, 0.9), (0, -1, 0), 0.15)
    m = K.hand(m, "L", [(lift - 6, 0, *away), (lift + 10, 1, *near), (f(1.0) + 4, 1, *near)], 0.0018)
    eye = M.path([(lift, Vector((0.2, -4.0, -0.6))), (lift + 10, Vector((0.12, -0.55, -0.34)))])
    m = K.gaze(m, eye)
    S.person("noa", look=NOA, keys=[(f(0.0), mood("strain", 0.8), 0), (lift + 4, mood("focus", 0.8), 10), (f("twenty") + 6, mood("surprise", 0.7), 8)], **m)
    S.track("dial", lambda g: K.dial_at(S, "noa", g)[0])

    def lens(k, side, up):
        def fn(g):
            p, n, y = K.dial_at(S, "noa", g)
            return p + (n + y.cross(n).normalized() * side + y * up).normalized() * k
        return fn
    S.track("eye", lens(0.34, -0.25, -0.20))
    S.track("near", lens(0.17, 0.30, -0.45))
    if S.ghost:
        return
    K.air(S, K.fell([(f(0.0) - 5, 54.0), (f(1.0) + 5, 54.0)], 1300))
    K.dress(S, "noa", cheeks=1.35)
    K.dial(S, "noa", lambda g: 0.60 + (0.0 if g > f("hundred") else -0.030 * (1 - M.st(g, lift, f("hundred")))) + 0.0022 * math.sin(g * 1.9))
    K.face_light((0.7, -1.2, -0.2), (0.1, -0.5, -0.3), 5, 0.5)


# ================================================================ xưởng mộc: mặt bàn z = 0
def workshop(S, *, top=(2.7, 1.25), sun=(-52, 24), exposure=0.05, clear=False):
    """Xưởng nhỏ có nắng chiều; gốc ở giữa mặt bàn thợ cao 0,86 m."""
    fl = -0.86
    P.begin(S, far=300.0, exposure=exposure)
    P.dome(S, sun=sun, nishita=0.10, air=(0.74, 0.72, 0.70), sunny=(2.0, 1.5, 1.0), clouds=0.4)
    P.sunlight(sun, 4.6, (1.0, 0.80, 0.56), 0.7)
    wall = P.planks("shed_wall", (0.17, 0.125, 0.085), (0.36, 0.28, 0.20), width=0.19, length=2.6, rough=0.7, coat=0.0, axis="Z") if clear is None else grain("shed_wall", (0.20, 0.155, 0.110), (0.40, 0.32, 0.235), scale=5, axis=(9, 9, 0.5), bump=0.4, dist=0.004, rough=0.75)
    k = Kit()
    k.box((9.0, 9.0, 0.1), (0, 0, fl - 0.05), grain("shed_floor", (0.16, 0.155, 0.145), (0.32, 0.31, 0.29), scale=3, bump=0.25, dist=0.004, rough=0.75))
    rnd = R.rng(6)
    for x in np.arange(-3.6, 3.6, 0.20):                                           # vách ván phía sau, có cửa sổ bên trái
        if not -2.35 < x < -0.95:
            k.box((0.192, 0.03, 3.6), (x + 0.1, 2.35 + rnd.uniform(-0.004, 0.004), fl + 1.8), wall, 0.004)
        else:
            k.box((0.192, 0.03, 1.35), (x + 0.1, 2.35, fl + 0.675), wall, 0.004).box((0.192, 0.03, 0.75), (x + 0.1, 2.35, fl + 3.22), wall, 0.004)
    fr = col("sash_paint", (0.55, 0.53, 0.47), rough=0.55)
    for x in (-2.20, -1.50, -0.80):
        k.box((0.07, 0.07, 1.55), (x, 2.33, fl + 2.10), fr, 0.006)
    for z in (1.33, 2.10, 2.87):
        k.box((1.47, 0.07, 0.07), (-1.50, 2.33, fl + z), fr, 0.006)
    back = col("shed_gap", (0.030, 0.024, 0.018), rough=0.9)                        # lớp ván lót phía sau: khe ván tối, không lọt sáng
    k.box((1.40, 0.02, 3.6), (-2.92, 2.385, fl + 1.8), back).box((1.45, 0.02, 1.34), (-1.50, 2.385, fl + 0.67), back).box((4.42, 0.02, 3.6), (1.42, 2.385, fl + 1.8), back)
    for s in (-1, 1):
        k.box((0.05, 5.4, 3.6), (s * 3.6, -0.3, fl + 1.8), wall)
    k.box((7.4, 5.6, 0.05), (0, -0.3, fl + 3.62), wall)
    k.ob("shed")
    wood, leg = P.planks("bench_top", (0.23, 0.145, 0.080), (0.46, 0.32, 0.195), width=0.155, length=2.9, rough=0.55, coat=0.08, axis="X"), grain("bench_leg", (0.15, 0.095, 0.055), (0.32, 0.215, 0.135), scale=5, axis=(9, 9, 0.7), bump=0.4, dist=0.003, rough=0.7)
    b = Kit().box((top[0], top[1], 0.07), (0, 0, -0.035), wood, 0.007).box((top[0] - 0.16, 0.04, 0.14), (0, -top[1] / 2 + 0.09, -0.14), leg, 0.004).box((top[0] - 0.16, 0.04, 0.14), (0, top[1] / 2 - 0.09, -0.14), leg, 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((0.11, 0.11, 0.79), (sx * (top[0] / 2 - 0.14), sy * (top[1] / 2 - 0.12), -0.465), leg, 0.008)
    b.box((top[0] - 0.2, top[1] - 0.2, 0.03), (0, 0, -0.62), leg, 0.004)
    b.ob("bench")
    P.imported("steel_frame_shelves_01", 1.95, (1.95, 2.05, fl), 0.0)
    P.imported("metal_tool_chest", 0.62, (1.72, 1.98, fl + 0.90), 0.1)
    P.imported("plastic_crate_01", 0.42, (2.15, 2.02, fl + 1.32), 0.2)
    P.imported("wooden_crate_01", 0.70, (0.55, 2.00, fl), 0.05)
    P.imported("wooden_bucket_01", 0.34, (0.52, 1.98, fl + 0.36), 0.3)
    P.imported("portable_generator", 0.70, (-2.75, 1.70, fl), 0.5)
    P.soft((-1.68, 2.15, 1.25), (0.2, 0, 0.1), 70, (1.0, 0.90, 0.76), 1.4)
    P.soft((1.7, -2.2, 1.7), (0, 0, 0.2), 45, (1.0, 0.86, 0.68), 1.3)
    P.dust(S, (3, 2, 2), 130, (0.01, 0.01, 0.012), (-0.4, 0.4, 0.8), 0.0012, (1.0, 0.86, 0.62), 1.2)
    return fl


RULE = Vector((0.31, 0.12, 0))
FOOT = 0.3048


def rule(at=RULE, feet=6):
    """Thước gỗ đứng 6 foot, vạch từng inch, số to; kẹp trong đế gỗ."""
    box, ink, br = grain("boxwood", (0.52, 0.36, 0.15), (0.72, 0.54, 0.27), scale=6, axis=(9, 9, 0.6), bump=0.08, dist=0.0006, rough=0.42, coat=0.3), col("rule_ink", (0.015, 0.012, 0.010), rough=0.5), col("brass_cap", (0.62, 0.42, 0.14), rough=0.28, metal=1.0)
    h = feet * FOOT
    k = Kit().box((0.085, 0.012, h), (at.x, at.y, h / 2), box, 0.001).box((0.088, 0.015, 0.018), (at.x, at.y, h - 0.004), br, 0.002)
    k.box((0.20, 0.05, 0.035), (at.x, at.y + 0.032, 0.0175), box, 0.004)
    for i in range(1, feet * 12):
        big = i % 12 == 0
        ln = 0.085 if big else 0.034 if i % 6 == 0 else 0.022
        k.box((ln, 0.0006, 0.0028 if big else 0.0014), (at.x - 0.0425 + ln / 2, at.y - 0.0062, i * FOOT / 12), ink)
    for i in range(1, 12):                                                         # nửa inch ở foot đầu tiên: chỗ người tí hon đứng
        k.box((0.012, 0.0006, 0.0009), (at.x - 0.0425 + 0.006, at.y - 0.0062, (i - 0.5) * FOOT / 12), ink)
    k.ob("rule")
    for i in range(1, feet):
        cu = bpy.data.curves.new(Q.tagged(f"n{i}"), "FONT")
        cu.body, cu.size, cu.align_x, cu.extrude = str(i), 0.060, "CENTER", 0.0002
        cu.materials.append(ink)
        P.put("num", cu, None, (at.x + 0.014, at.y - 0.0064, i * FOOT + 0.010), (math.pi / 2, 0, 0))
    for i in range(1, 12):
        cu = bpy.data.curves.new(Q.tagged(f"i{i}"), "FONT")
        cu.body, cu.size, cu.align_x, cu.extrude = str(i), 0.0105, "CENTER", 0.0001
        cu.materials.append(ink)
        P.put("num", cu, None, (at.x - 0.0425 + 0.030, at.y - 0.0064, i * FOOT / 12 - 0.0038), (math.pi / 2, 0, 0))


def bench(S):
    """Eve đứng cạnh thước, thu nhỏ còn một phần mười."""
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    a, b = f("shrink"), f("tenth")
    size = lambda g: 0.94 * math.exp(math.log(0.1) * M.st(g, a, b))  # noqa: E731
    spot = Vector((-0.02, -0.06, 0))
    base = moves.stand("curious", seed=8, size=1.0)
    wide = M.path([(a - 2, 0.0), (a + 12, 1.0), (b - 6, 1.0), (b + 8, 0.35)])
    m = base.plus({"+headr": lambda g: (1.0, (6 * wide(g), 24 * math.sin((g - b) * 0.10) * M.st(g, b, b + 10), 0))})
    m = moves.gesture(m, "wow", int(b) + 4, 30) if "wow" in _gestures() else m
    put = lambda g: Matrix.Translation(spot) @ Matrix.Rotation(math.radians(12), 4, "Z") @ Matrix.Scale(size(g), 4)  # noqa: E731
    S.person("eve", look=EVE, root=put, keys=[(f(0.0), {"look": (0.9, -2.0, 1.5), **mood("curious", 0.7)}, 0), (a + 6, {"look": (0.2, -1.6, 0.4), **mood("fear", 0.8)}, 8), (b - 4, {"look": (1.2, -1.4, 2.6), **mood("awe", 0.9)}, 12)], **{k: v for k, v in m.items() if k != "root"})
    S.track("eve", lambda g: spot + Vector((0, 0, 1.45 * size(g))))
    S.track("mid", lambda g: (spot + RULE) / 2 + Vector((0, 0, 0.98 * size(g))))
    if S.ghost:
        return
    workshop(S)
    rule()
    P.imported("Drill_01", 0.24, (-0.62, 0.26, 0.0), 0.8, lay=(90, 0))
    P.imported("vintage_stapler", 0.17, (-0.30, 0.30, 0.0), -0.5)
    P.imported("retro_multimeter", 0.17, (0.78, 0.30, 0.0), -0.3)
    P.imported("food_apple_01", 0.082, (0.16, 0.24, 0.0), 0.4)
    P.imported("garden_gloves_01", 0.26, (-0.86, -0.02, 0.0), 1.0)


def _gestures():
    import inspect  # noqa: PLC0415
    return inspect.getsource(moves.gesture)


# ================================================================ C08: một phần trăm mảnh vải
SIDE = 1.36


def sheet_z(x, y):
    """Mặt vải: phẳng quanh chỗ người đứng, gợn dần ra xa."""
    r = np.hypot(x + 0.20, y + 0.42)
    return 0.0022 + 0.0085 * M.s1(r, 0.16, 0.55) * np.maximum(0, P.fbm(x * 3.1 + 4, y * 3.1, 17, 4) - 0.40) * 2.0


def cloth(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    cell = SIDE / 10
    px, py = -SIDE / 2 + 3.5 * cell, -SIDE / 2 + 1.5 * cell                        # ô mà mảnh vải nhỏ phủ vừa khít
    at = Vector((px - 0.118, py + 0.018, 0.0024))
    m = moves.real("idle", f(0.0) - 6, cut=(20, 260), at=at, yaw=62, size=0.094)
    look = M.path([(f(0.0), Vector((px, py, 0.0))), (f("less"), Vector((px, py, 0.0))), (f("skin") + 6, Vector((0.35, 0.10, 0.02))), (f(1.0), Vector((0.45, 0.35, 0.02)))])
    m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ look(g)))
    S.person("eve", look=EVE, size=0.094, keys=[(f(0.0), mood("curious", 0.8), 0), (f("skin"), mood("awe", 0.9), 10)], **m)
    S.track("eve", lambda _g: at + Vector((0.06, 0, 0.085)))
    S.track("patch", lambda _g: Vector((px, py, 0.004)))
    if S.ghost:
        return
    workshop(S, sun=(-40, 30))
    n = 240
    u = np.linspace(-SIDE / 2, SIDE / 2, n)
    U, V = np.meshgrid(u, u)
    edge = 0.625 - 0.012                                                           # mép bàn theo y: phần dư rủ xuống
    over = np.maximum(0, np.abs(V) - edge)
    bend = 0.018
    th = np.minimum(over / bend, math.pi / 2)
    hang = np.maximum(0, over - bend * math.pi / 2)
    ripple = 0.016 * np.sin(U * 21 + 0.8 * np.sin(U * 6)) * M.s1(hang, 0.0, 0.05)
    Y = np.sign(V) * (np.minimum(np.abs(V), edge) + bend * np.sin(th) + 0.004 + np.maximum(ripple, -0.002))
    Z = sheet_z(U, V) - bend * (1 - np.cos(th)) - hang
    weave = Q.fabric("teal_cloth", tuple(R.hexlin(TEAL)), 900)
    chalk = col("tailor_chalk", (0.80, 0.80, 0.74), rough=0.95)
    ob = P.put("big_cloth", P.quads("big_cloth", np.stack([U, Y, Z], -1).reshape(-1, 3), W.grid_faces(n, n), weave))
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.0011
    k = Kit()

    def on(a_, b_):
        i, j = (a_ + SIDE / 2) / SIDE * (n - 1), (b_ + SIDE / 2) / SIDE * (n - 1)
        i0, j0 = int(min(n - 2, i)), int(min(n - 2, j))
        return Vector((U[j0, i0] + (i - i0) * (u[1] - u[0]), Y[j0, i0] + (j - j0) * (Y[j0 + 1, i0] - Y[j0, i0]), Z[j0, i0] + (j - j0) * (Z[j0 + 1, i0] - Z[j0, i0]) + 0.0008))
    for i in range(11):                                                            # kẻ phấn 10 × 10 ô
        s = -SIDE / 2 + i * cell
        s = min(max(s, -SIDE / 2 + 0.003), SIDE / 2 - 0.003)
        for run in (lambda t, s=s: on(s, t), lambda t, s=s: on(t, s)):
            k.tube([run(t) for t in np.linspace(-SIDE / 2 + 0.003, SIDE / 2 - 0.003, 150)], 0.0008, chalk, n=5)
    k.ob("chalk")
    q = np.linspace(-cell / 2 + 0.001, cell / 2 - 0.001, 50)                       # mảnh vải của người tí hon: đúng một ô, màu cam để thấy
    X2, Y2 = np.meshgrid(q, q)
    lift = 0.0052 * M.s1(X2 + Y2, cell * 0.55, cell * 0.98) + 0.0009 * np.sin(X2 * 90) * np.sin(Y2 * 70)
    small = P.put("small_cloth", P.quads("small_cloth", np.stack([X2 + px, Y2 + py, sheet_z(X2 + px, Y2 + py) + 0.0030 + np.maximum(0, lift)], -1).reshape(-1, 3), W.grid_faces(50, 50), Q.fabric("amber_cloth", (0.72, 0.36, 0.09), 1600)))
    small.modifiers.new("thick", "SOLIDIFY").thickness = 0.0008
    P.imported("vintage_stapler", 0.17, (0.98, 0.22, 0.0), 0.5)
    P.imported("jug_01", 0.24, (-1.05, 0.30, 0.0), 0.3)


# ================================================================ C09: cân đòn, một nghìn người tí hon
ARM, POST = 1.95, 3.05
DECK = (1.95, 1.50)


def balance(S, tilt):
    """Cân đòn lớn: trụ gang, đòn gỗ bọc sắt, hai sàn treo bằng xích. tilt(khung) radian: dương = bên trái (−x) nặng."""
    iron, wood, ch = grain("cast_iron", (0.020, 0.022, 0.026), (0.070, 0.075, 0.085), scale=18, bump=0.25, dist=0.002, rough=0.48, metal=0.7), grain("beam_oak", (0.13, 0.075, 0.038), (0.32, 0.205, 0.115), scale=5, axis=(0.6, 9, 9), bump=0.4, dist=0.003, rough=0.55, coat=0.15), col("chain", (0.32, 0.32, 0.33), rough=0.35, metal=1.0)
    deck = P.planks("deck_oak", (0.26, 0.165, 0.090), (0.46, 0.32, 0.19), width=0.13, length=2.4, rough=0.55, coat=0.05, axis="X")
    k = Kit().lathe([(0.55, 0), (0.55, 0.05), (0.42, 0.09), (0.16, 0.16), (0.11, 0.30), (0.085, 1.4), (0.075, POST - 0.10), (0.11, POST - 0.06), (0.11, POST), (0, POST)], iron, (0, 0.62, 0), n=44)
    k.box((0.10, 0.70, 0.10), (0, 0.31, POST - 0.02), iron, 0.012)
    k.ob("post")
    b = Kit()
    for s in (-1, 1):
        b.grid([[(s * x, y * 0.055, z) for y, z in ((-1, 0.115 - 0.065 * x / ARM), (1, 0.115 - 0.065 * x / ARM), (1, -0.115 + 0.065 * x / ARM), (-1, -0.115 + 0.065 * x / ARM))] for x in np.linspace(0, ARM + 0.05, 9)], wood, False, wrap=True)
        b.box((0.06, 0.13, 0.12), (s * ARM, 0, 0), iron, 0.008).box((0.05, 0.124, 0.17), (s * 0.95, 0, 0), iron, 0.006)
    b.lathe([(0.09, -0.085), (0.09, 0.085)], iron, (0, 0, 0), "Y", 32).lathe([(0, -0.086), (0.09, -0.086)], iron, (0, 0, 0), "Y", 32).box((0.022, 0.03, 0.62), (0, -0.075, 0.36), iron, 0.004)
    beam = b.ob("beam")
    S.move(beam, lambda g: Matrix.Translation((0, 0, POST)) @ Matrix.Rotation(-tilt(g), 4, "Y"))
    for s, name in ((-1, "left"), (1, "right")):
        d = Kit().box((*DECK, 0.06), (0, 0, -0.03), deck, 0.006).box((DECK[0] + 0.03, 0.05, 0.09), (0, DECK[1] / 2, -0.045), iron, 0.005).box((DECK[0] + 0.03, 0.05, 0.09), (0, -DECK[1] / 2, -0.045), iron, 0.005)
        for x in (-1, 1):
            d.box((0.05, DECK[1], 0.09), (x * DECK[0] / 2, 0, -0.045), iron, 0.005)
            for y in (-1, 1):
                p0, p1 = Vector((x * (DECK[0] / 2 - 0.02), y * (DECK[1] / 2 - 0.02), 0)), Vector((0, 0, DROP))
                n = int((p1 - p0).length / 0.052)
                for i in range(n):                                                 # xích mắt xen kẽ
                    c, dr = p0.lerp(p1, (i + 0.5) / n), (p1 - p0).normalized()
                    mx = Matrix.Translation(c) @ dr.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2 * (i % 2), 4, "Z")
                    d.tube([(0.013 * math.cos(t), 0, 0.034 * math.sin(t)) for t in np.linspace(0, math.tau, 11)], 0.0055, ch, n=5, mx=mx)
        S.move(d.ob(f"deck_{name}"), lambda g, s=s: Matrix.Translation(hang(tilt, s, g)))


DROP = 2.10


def hang(tilt, s, g):
    """Mặt sàn cân bên s ở khung g: treo thẳng đứng dưới đầu đòn."""
    t = tilt(g)
    return Vector((s * ARM * math.cos(t), 0, POST - DROP + s * ARM * math.sin(t)))


def _tiny_mesh(S, spots, lift):
    """Người tí hon thật (năm bộ đồ, năm dáng đứng), nhân bản thành đám đông trên sàn cân."""
    import wardrobe  # noqa: PLC0415,F401
    looks = [("top", "tee:#c9402a", "jeans:#2a3a52", "man", "#c58c66", "#2a1b10"), ("top", "longsleeve:#e0b040", "trousers:#3a3f48", "woman", "#8a5a3c", "#120d0a"), ("top", "sweater:#2f6f8f", "jeans:#22303f", "man", "#6b4028", "#0f0b08"),
             ("top", "tee:#e9e4d8", "leggings:#30343a", "woman", "#d8a583", "#5a3a20"), ("top", "hoodie:#4f7a4a", "joggers:#2b2f36", "man", "#b98260", "#20140e")]
    clips = ("idle", "idle2", "arms_folded", "hands_on_hips", "idle")
    rnd = np.random.default_rng(12)
    pick = rnd.integers(0, 5, len(spots))
    for i, ((_t, top, bot, build, skin, hair), c) in enumerate(zip(looks, clips, strict=True)):
        who = f"tiny{i}"
        man = S.person(who, look={"build": build, "skin": skin, "hair": hair, "hairdo": "short" if build == "man" else "bob", "top": top, "bottom": bot, "shoes": "sneakers:#e6e6e2"}, extra=True, **moves.real(c, S.film[0] - 5 * i, cut=(20, 200), at=(0, 0, 0)))
        bpy.context.scene.frame_set(S.frames[0])
        me_ob = P.put(f"tiny_src{i}", Q.fuse(man.arm, f"tiny_mesh{i}"))
        S.people.pop(who)
        rows = [(x, y, 0.0, a, s) for (x, y, a, s), p in zip(spots, pick, strict=True) if p == i]
        ob = P.scatter(f"crowd{i}", me_ob, rows, still=True)
        S.move(ob, lift)


def _scale(S, many):
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    cut = f("thousand")
    if many:
        tilt = lambda g: 0.045 * math.exp(-(g - cut + 4) / 26) * math.cos((g - cut + 4) * 0.13)  # noqa: E731  ngang bằng, còn lắc nhẹ
    else:
        tilt = lambda g: 0.300 + 0.006 * math.sin(g * 0.08)  # noqa: E731
    left = lambda g: hang(tilt, -1, g)  # noqa: E731
    m = moves.real("idle2", f(0.0) - 8, cut=(30, 260), at=(0, 0, 0), yaw=18)
    root = lambda g: Matrix.Translation(left(g)) @ Matrix.Rotation(math.radians(18), 4, "Z")  # noqa: E731
    aim_ = lambda g: hang(tilt, 1, g) + Vector((-0.3, 0, 0.12))  # noqa: E731
    m = m.but("look", look=lambda g: (1.0, root(g).inverted() @ aim_(g)))
    S.person("ben", look=BEN, root=root, keys=[(f(0.0), mood("curious", 0.7), 0), (cut + 6, mood("awe", 0.9), 8)], **{k: v for k, v in m.items() if k != "root"})
    S.track("left", lambda g: left(g) + Vector((0, 0, 0.95)))
    S.track("right", lambda g: hang(tilt, 1, g) + Vector((0, 0, 0.08)))
    if not many:
        w = moves.real("wave", f(0.0) - 4, cut=(0, 200), at=(0, 0, 0), yaw=-18)
        tr = lambda g: Matrix.Translation(hang(tilt, 1, g) + Vector((-0.25, -0.42, 0))) @ Matrix.Rotation(math.radians(-18), 4, "Z") @ Matrix.Scale(0.1, 4)  # noqa: E731
        S.person("tiny", look={**BEN}, root=tr, keys=[(f(0.0), mood("joy", 0.8), 0)], **{k: v for k, v in w.items() if k != "root"})
        S.track("tiny", lambda g: tr(g) @ Vector((0, 0, 1.2)))
    if S.ghost:
        return
    hall = places.sports_hall(S, "warehouse", people=False)
    for ob in hall.rain:                        # kho khô: tắt dàn phun nước
        ob.hide_render = True
    balance(S, tilt)
    if many:
        rnd = np.random.default_rng(5)
        spots = [(-0.90 + 1.80 * (i + 0.5) / 40 + rnd.uniform(-0.004, 0.004), -0.68 + 1.36 * (j + 0.5) / 25 + rnd.uniform(-0.005, 0.005), rnd.uniform(-0.35, 0.35) - 0.35, 0.1 * rnd.uniform(0.94, 1.04)) for i in range(40) for j in range(25)]
        assert len(spots) == 1000
        _tiny_mesh(S, spots, lambda g: hang(tilt, 1, g))
    P.soft((-2.6, -3.4, 3.4), (-1.4, 0, 1.6), 150, (1.0, 0.88, 0.72), 1.6)
    P.soft((3.2, -2.8, 3.2), (1.6, 0, 1.0), 130, (1.0, 0.92, 0.82), 1.4)
    P.soft((0.5, 4.0, 3.6), (0, 0, 1.6), 120, (0.62, 0.78, 1.0), 1.6)


def scales(S):
    _scale(S, False)


def scales_full(S):
    _scale(S, True)


# ================================================================ C10: ống gió đứng
def tunnel(S):
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    net = -1.35
    low = net + 0.235                                                              # hông của người nằm sấp trên lưới
    sink = M.path([(f(0.0) - 4, 0.42), (f("ounce"), 0.22), (f("has") + 6, low + 0.02), (f("times"), low), (f(1.0) + 4, low)])
    rise = M.path([(f(0.0) - 4, -0.62), (f("ounce"), -0.40), (f("ten"), 0.10), (f("grip"), 0.34), (f(1.0) + 4, 0.42)])
    big = moves.freefall("belly", seed=21, calm=0.9).ride(lambda g: Matrix.Translation((0.10, 0.55, sink(g))))
    S.person("ben", look={**BEN, "suit": "skydive", "suit_color": "suit:#2f5d8a:#e6e2d8", "hat": "sky:#23272e", "gloves": "#17191d"}, keys=[(f(0.0), {"look": (0, -3, 2.6), **mood("strain", 0.8)}, 0), (f("has"), {"look": (0, -2.4, 4.0), **mood("surprise", 0.8)}, 10)], **big)
    small = moves.freefall("belly", size=0.1, seed=22, calm=1.2)
    at = lambda g: Vector((-0.10 + 0.014 * math.sin(g * 0.07), -1.02 + 0.010 * math.sin(g * 0.05), rise(g) + 0.012 * math.sin(g * 0.16)))  # noqa: E731
    small = small.ride(lambda g: Matrix.Translation(at(g)) @ Matrix.Rotation(0.35 + 0.10 * math.sin(g * 0.045), 4, "Z"))
    S.person("eve", look={**EVE, "hairdo": "bun"}, size=0.1, keys=[(f(0.0), {"look": (0.1, -3, 2.6), **mood("curious", 0.8)}, 0), (f("ten"), {"look": (0.2, -3, 3.0), **mood("joy", 0.95)}, 10)], **small)
    S.track("tiny", at)
    S.track("big", lambda g: Vector((0.10, 0.55, sink(g))))
    for i, (x, y, c, build, top, bot) in enumerate(((-0.95, 3.35, "idle", "woman", "longsleeve:#a8492c", "jeans:#26303c"), (1.05, 3.55, "arms_folded", "man", "hoodie:#5a6a72", "joggers:#20242a"), (2.45, 2.75, "idle2", "man", "tee:#d8d2c2", "jeans:#2a3a52"))):
        S.person(f"guest{i}", look={"build": build, "skin": ("#c58c66", "#6b4028", "#d8a583")[i], "hair": ("#2a1b10", "#0f0b08", "#4a3018")[i], "hairdo": "bob" if build == "woman" else "short", "top": top, "bottom": bot, "shoes": "sneakers"}, extra=True, **moves.real(c, S.film[0] - 9 * i, cut=(20, 240), at=(x, y, net), yaw=-math.degrees(math.atan2(x, y))))
    if S.ghost:
        return
    places.wind_tunnel(S, "vertical", wind=9.0)
    for ob in [q for q in bpy.data.objects if q.name.startswith("gallery")]:        # người xem quét thật thay hình nhân
        for q in ob.children_recursive:
            q.hide_render = True
    K.fresh()
    K.clear_goggles("ben")
    K.flutter(S, "ben", 0.8)
    P.soft((-0.75, -1.70, 0.35), (-0.1, -1.0, 0.1), 5.0, (1.0, 0.90, 0.78), 0.3)
    P.soft((0.6, -1.6, -0.6), (0.1, 0.4, -0.7), 16, (0.80, 0.90, 1.0), 0.5)


STAGES = {"desk": desk, "jump": jump, "terminal": terminal, "bench": bench, "cloth": cloth, "scales": scales, "scales_full": scales_full, "tunnel": tunnel}
