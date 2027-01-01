"""Phim `twitch`: mặt tiền chung cư có mười cửa sổ (C03) và phòng ngủ thí nghiệm (C04)."""
import math

import blanket
import bpy
import moves
import neuro_kit as NK
import numpy as np
import places
import places_home as PH
import places_kit as P
import props as Q
import props_kit
import tunnel as TN
import twitch_kit as T
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from moves import mood
from places_kit import plaster
from props import col, fabric, Kit

W, H, Z0 = 3.0, 3.0, 0.75                                                         # một ô mặt tiền 3 × 3 m; chân tường cao 0.75
WAKE = {(0, 2): 0, (1, 2): 1, (0, 3): 2, (1, 3): 3, (1, 1): 4, (0, 1): 5, (0, 4): 6}   # bảy ô (cột, tầng) giật mình, theo thứ tự
SLEEPERS = {(0, 2): ({"build": "woman", "skin": "#d7a684", "hair": "#3a2418", "hairdo": "long", "top": "tee:#8d6f7a", "bottom": "joggers:#4a4a55", "shoes": "bare"}, "R"),
            (1, 2): ({"build": "man", "skin": "#7a4e36", "hair": "#120d0a", "hairdo": "short", "top": "tee:#6f8076", "bottom": "joggers:#34383f", "shoes": "bare"}, "L"),
            (1, 3): ({"build": "man", "skin": "#c99a78", "hair": "#8b8580", "hairdo": "short", "top": "tee:#9a8f7c", "bottom": "joggers:#3f4450", "shoes": "bare"}, "R")}


def _cell(i, j):
    return Vector(((i - 0.5) * W, 0, Z0 + j * H))


def facade(S):
    """C03: hai cột năm tầng = mười cửa sổ; bảy ô lần lượt có người giật mình và đèn ngủ bật lên."""
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    a, b, t0, t1 = f(0.0), f(1.0), f("seven") - 8, f("felt") - 6
    at = {c: t0 + (t1 - t0) * n / 6 for c, n in WAKE.items()}
    beds = {}
    for n, (c, (look, side)) in enumerate(SLEEPERS.items()):
        o = _cell(*c)
        hip = o + Vector((0.12, 0.92, 0.82))                                       # giường kê sát cửa sổ, đầu người về −x
        beds[c] = (hip.x, hip.y, hip.z, 0.98, 2.0)
        m = moves.Move(T.supine("side"), {}, T.lying(hip, 90)).plus(T.breath(0.8, 4.2 + 0.4 * n), T.kick(at[c], 1.0, side))
        S.person(f"sleeper{n}", look=look, keys=[(a - 20, mood("relief", 0.0, shut=1.2, jaw=0.06), 0), (at[c] + 4, mood("surprise", 0.9), 4)], **m)
    S.track("first", lambda g: beds[(0, 2)][0:3] and Vector(beds[(0, 2)][0:3]))
    if S.ghost:
        return
    P.begin(S, far=600.0, exposure=0.55)
    P.dome(S, sun=(-60, 3), stops=[(0.0, (0.040, 0.050, 0.095)), (0.20, (0.013, 0.020, 0.050)), (1.0, (0.003, 0.006, 0.019))], air=(0.05, 0.07, 0.12), sunny=(0.10, 0.10, 0.14), stars=0.7)
    kit = "modular_urban_apartments_facade"
    for i in range(-2, 4):                                                         # khối nhà rộng hơn khung; hai cột giữa là mười cửa sổ của câu chuyện
        for j in range(5):
            o = _cell(i, j)
            if i in (0, 1):
                P.imported(kit, None, o, part=r"^wall_window_centered_large_02")
                P.imported(kit, None, o + Vector((0, 0.045, 0.30)), part=r"^window_centered_large_02")
            else:
                P.imported(kit, None, o, part=r"^wall_standard_standard_01")
        P.imported(kit, None, (_cell(i, 0).x, -0.10, 0), part=r"^base_standard_01")
        P.imported(kit, None, (_cell(i, 0).x, -0.12, Z0 + 5 * H), part=r"^crown_standard_standard_01")
        for j in range(1, 5):
            P.imported(kit, None, (_cell(i, 0).x, -0.03, Z0 + j * H - 0.12), part=r"^cornice_standard_standard_01")
    _glass()
    for i in (-1, 0, 1, 2):
        for j in range(5):
            P.imported(kit, None, (_cell(i, 0).x + (W / 2), -0.02, Z0 + j * H), part=r"^wall_pier_standard_01")
    tones = [(0.40, 0.33, 0.27), (0.23, 0.30, 0.33), (0.42, 0.37, 0.24), (0.36, 0.25, 0.24), (0.27, 0.32, 0.25)]
    for i in (0, 1):
        for j in range(5):
            _flat(S, i, j, plaster(f"flat{(i * 2 + j * 3) % 5}", tones[(i * 2 + j * 3) % 5]), at.get((i, j)))
    for n, c in enumerate(SLEEPERS):
        x, y, z, w, d = beds[c]
        k = Kit()
        PH.mattress(k, 0, 0, 0, w, d, PH.linen("sheet", (0.62, 0.605, 0.57)))
        k.box((w + 0.04, d + 0.06, 0.24), (0, 0, -0.30), PH.linen("bed_frame", (0.30, 0.29, 0.265)), 0.04).box((w + 0.08, 0.09, 0.95), (0, d / 2 + 0.03, 0.05), PH.linen("bed_frame", (0.30, 0.29, 0.265)), 0.04)
        ob = k.ob(f"cot{n}")
        ob.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
        T.pillow(f"pil{n}", (x - 0.82, y, z), math.pi / 2)
        q = [(0.20, 0.30, 0.36), (0.46, 0.38, 0.27), (0.38, 0.20, 0.17)][n]
        blanket.cover(S, f"sleeper{n}", a - 3, b + 4, fabric(f"quilt{n}", q, 260), bed=(x, y, z, 2.0, w), at=(x + 0.42, y), size=(1.55, 1.50), n=(56, 54), name=f"quilt{n}")
    P.soft((-9, -16, 14), (0, 0, 8), 900, (0.42, 0.55, 1.0), 7.0)                   # trăng quét lên gạch
    P.soft((7, -7, 1.2), (0, 0, 4), 180, (1.0, 0.62, 0.30), 1.0)                    # đèn đường hắt lên


def _glass():
    """Kính cửa sổ của bộ quét vốn đặc: thay bằng kính nhìn xuyên được, có ánh trời phản chiếu nhẹ."""
    import bpy  # noqa: PLC0415
    for m in [q for q in bpy.data.materials if "apartments_facade_glass" in q.name]:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        tr, gl, fr, mix, mul = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeMixShader", "ShaderNodeMath"))
        gl.inputs["Roughness"].default_value, mul.operation, mul.inputs[1].default_value = 0.03, "MULTIPLY", 0.55
        for a, b in ((fr.outputs[0], mul.inputs[0]), (mul.outputs[0], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (gl.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs["Surface"])):
            nt.links.new(a, b)


def _flat(S, i, j, wall, wake):
    """Một căn phòng sau cửa sổ: tường, tủ đầu giường, đèn bật lên khi giật mình, rèm vải."""
    o, k = _cell(i, j), Kit()
    k.box((2.9, 0.05, 2.9), (0, 2.6, 1.45), wall).box((0.05, 2.5, 2.9), (-1.44, 1.35, 1.45), wall).box((0.05, 2.5, 2.9), (1.44, 1.35, 1.45), wall)
    k.box((2.9, 2.5, 0.05), (0, 1.35, 2.86), plaster("flat_top", (0.55, 0.53, 0.49))).box((2.9, 2.5, 0.05), (0, 1.35, 0.03), P.grain("flat_floor", (0.20, 0.13, 0.08), (0.32, 0.22, 0.14), scale=5, axis=(1, 8, 8), bump=0.1, rough=0.5))
    lin = fabric(f"flat_drape{(i + j) % 3}", [(0.52, 0.46, 0.38), (0.30, 0.34, 0.38), (0.45, 0.30, 0.22)][(i + j) % 3], 240)
    shut = (i, j) not in SLEEPERS
    from places_in import curtain  # noqa: PLC0415
    for s in (-1, 1):
        inner = 0.05 if shut else 0.78
        curtain(k, *sorted((s * 1.15, s * inner)), 0.12, 2.55, lin, Matrix.Translation((0, 0.42, 0)), 9 if shut else 4, 0.0)
    ob = k.ob(f"flat_{i}_{j}")
    ob.location = o
    fr = P.imported("hanging_picture_frame_01", 0.52, o + Vector((0.45, 2.56, 1.55)))
    fr.name = f"art_{i}_{j}"
    lx = o + Vector((-1.12, 1.75, 0.0))
    P.imported("ClassicNightstand_01", 0.56, lx, math.pi / 2)
    lamp = Kit()
    shade = Q.mat(f"shade_{i}_{j}", lambda n: P.R.solid(n, (0.86, 0.66, 0.42), glow=1.0, rough=0.8))
    lamp.lathe([(0, 0), (0.07, 0), (0.07, 0.015), (0.012, 0.03), (0.012, 0.20)], col("frame_black", (0.022, 0.023, 0.025), rough=0.4), n=20).lathe([(0.13, 0.19), (0.085, 0.40)], shade, n=28)
    lamp.ob(f"lamp_{i}_{j}").location = lx + Vector((0, 0, 0.56))
    on = (lambda g: 0.0) if wake is None else (lambda g: T.st((g - wake - 5) / 3) * (1 + 0.25 * math.exp(-max(0.0, g - wake - 5) / 3)))
    Q.glow(shade).default_value = 0.0
    S.value(Q.glow(shade), "default_value", lambda g: 3.2 * on(g))
    li = P.soft(lx + Vector((0.45, -0.25, 1.5)), o + Vector((0.1, 0.9, 0.6)), 0.0, (1.0, 0.66, 0.36), 0.35)
    S.value(li.data, "energy", lambda g: 0.8 + 58 * on(g))


# ================================================================ C04: phòng ngủ thí nghiệm
def lab(S):
    """Người ngủ gắn điện cực; máy ghi điện cơ chạy giấy, kim quật mạnh đúng lúc chân giật."""
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    a, b, j1, j2 = f(0.0), f(1.0), f("jerk") - 1, f("causes") - 2
    bx, by, bz = 1.45, 0.15, 0.72
    hip = Vector((bx, by - 0.16, bz))
    m = moves.Move(T.supine("side"), {}, T.lying(hip)).plus(T.breath(0.8), T.kick(j1, 0.7), T.kick(j2, 0.5, "L"))
    S.person("noa", look=T.NOA, keys=[(a - 20, mood("relief", 0.0, shut=1.2, jaw=0.05), 0), (j1 + 3, mood("strain", 0.25, shut=1.2), 4), (j1 + 24, mood("relief", 0.0, shut=1.2, jaw=0.05), 14)], **m)
    S.track("foot", lambda g: S.joint("noa", "ankleR", g))
    dx, dy, dz = 0.52, -0.62, 0.90                                                  # máy ghi trên xe đẩy, cạnh giường
    S.track("pen", lambda _g: Vector((dx, dy, dz)))
    if S.ghost:
        return
    was, props_kit.SOFT = props_kit.SOFT, True                                               # đệm giường nằm sát máy: cạnh bo tròn thật, không gấp góc
    places.sport_lab(S, "dim", None, bed=True, plates=False, people=False)
    props_kit.SOFT = was
    T.pillow("lab_pillow", (bx, by + 0.67, bz), 0.0, size=(0.58, 0.38, 0.172))
    x, y = fabric("lab_blanket", (0.40, 0.47, 0.50), 300), fabric("lab_blanket_in", (0.32, 0.38, 0.41), 300)
    blanket.cover(S, "noa", a - 3, b + 4, x, bed=(bx, by, bz, 0.68, 1.95), at=(bx, by - 0.27), size=(1.30, 1.02), under=y, n=(62, 42), mass=1.0, name="lab_cloth")
    _recorder(S, a, b, (j1, j2), dx, dy, dz)
    pad, gel = col("electrode", (0.72, 0.71, 0.66), rough=0.6), col("electrode_snap", (0.42, 0.43, 0.44), rough=0.3, metal=1.0)
    wires = [(0.55, 0.03, 0.02), (0.03, 0.16, 0.42), (0.50, 0.36, 0.03), (0.03, 0.26, 0.10)]
    for i, off in enumerate((None, None, 0.52, 0.72)):
        _patch(S, i, off, a, pad, gel, col(f"lead{i}", wires[i], rough=0.45), Vector((dx + 0.02 + 0.03 * i, dy + 0.20, dz + 0.02)))
    P.soft((0.4, -2.2, 2.2), (1.2, 0, 0.8), 34, (0.62, 0.78, 1.0), 1.0)
    P.soft((2.6, 1.6, 1.7), (bx, 0.4, 0.8), 20, (1.0, 0.70, 0.45), 0.7)


def _brow(who, x, z=1.572):
    """Điểm trên da trán ở dáng đứng gốc: ma trận có trục z hướng ra ngoài da."""
    best = None
    for o in bpy.data.objects:
        if o.name.startswith(f"{who}:") and o.type == "MESH" and o.data.attributes.get("flush"):
            hit = BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]).ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
            if hit[0] and (best is None or hit[0].y < best[0].y):
                best = hit
    n = best[1] if best[1].y < 0 else -best[1]
    return Matrix.Translation(best[0] + n * 0.001) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4()


def _patch(S, i, off, a, pad, gel, lead, box):
    """Miếng điện cực dán lên da, có khuy kim loại và dây mềm chạy về máy ghi."""
    def spot(g):
        if off is None:                                                            # hai bên trán
            return S.joint("noa", "head", g)
        return S.joint("noa", "kneeR", g).lerp(S.joint("noa", "ankleR", g), off)
    p = spot(a)
    up = Vector((0.0, 0.0, 1.0))
    if off is None:
        stick = _brow("noa", 0.034 * (1 if i else -1))                             # dán đúng mặt da trán, đi theo xương đầu
        at = (S.bone("noa", "head", a) @ stick).translation
    else:
        at = p + up * 0.056
    k = Kit().lathe([(0.017, -0.002), (0.017, 0.001), (0.006, 0.002), (0, 0.002)], pad, n=26).lathe([(0.0055, 0.002), (0.0055, 0.006), (0, 0.007)], gel, n=16)
    ob = k.ob(f"electrode{i}")
    S.move(ob, (lambda g: S.bone("noa", "head", g) @ stick) if off is None else lambda g: Matrix.Translation(at + spot(g) - p))
    mid = at.lerp(box, 0.5) - Vector((0, 0, 0.10 if off is None else -0.02))
    pts = [at + up * 0.006, at + up * 0.03 + (box - at) * 0.08, mid + Vector((0, 0.02 * i, 0.03)), box + Vector((0, 0.10, 0.05)), box]
    if off is None:                                                                # dây ở trán đi vòng ra mép giường, không vắt qua ngực
        side = Vector((at.x - 0.40 - 0.02 * i, at.y - 0.06, at.z))
        pts = [at + up * 0.006, at + Vector((-0.05, 0.01, 0.035)), at + Vector((-0.20, -0.01, 0.0)), side - up * 0.10, Vector((side.x - 0.03, (at.y + box.y) / 2, box.z - 0.05)), box + Vector((0, 0.10, 0.05)), box]
    TN.pipe(f"lead{i}", NK.smooth_path(pts, 80, 8), 0.0022, lead, ring=8)


def _recorder(S, a, b, jerks, x, y, z):
    """Máy ghi nhiều kim: hộp kim loại, giấy kẻ ô chạy ra, bốn kim; nét mực chỉ hiện sau khi kim đi qua."""
    k, st, blk = Kit(), col("rec_case", (0.33, 0.35, 0.35), rough=0.42, metal=0.3), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    k.box((0.44, 0.30, 0.13), (0, 0.17, -0.055), st, 0.014).box((0.40, 0.02, 0.07), (0, 0.012, 0.010), blk, 0.004)
    k.box((0.46, 0.62, 0.02), (0, 0.0, -0.13), col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0), 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 0.21, sy * 0.28, -0.14), (sx * 0.21, sy * 0.28, -z + 0.03)], 0.011, blk, n=10).ball((sx * 0.21, sy * 0.28, -z + 0.025), 0.025, blk, 14)
    for i in range(6):
        k.lathe([(0.013, 0), (0.012, 0.014), (0, 0.015)], blk, (-0.16 + 0.064 * i, 0.20, 0.010), n=20)
    k.ob("recorder").location = (x, y, z)
    speed, half = 0.055, 0.19                                                       # giấy chạy 5,5 cm mỗi giây về phía −y
    paper = col("chart_paper", (0.80, 0.79, 0.70), rough=0.85)
    g_, ink = Kit(), col("chart_ink", (0.015, 0.02, 0.09), rough=0.6)
    long_ = speed * (b - a + 12) / 30
    y_ = lambda t: (t - a) / 30 * speed                                            # noqa: E731    # chỗ giấy (hệ riêng của giấy) nằm dưới kim lúc t
    lo, hi = -0.42, long_ + 0.02
    g_.grid([[(half * u, v, 0.0) for u in (-1, 1)] for v in np.linspace(lo, hi, 40)], paper)
    thin, bold = col("chart_grid", (0.72, 0.42, 0.36), rough=0.85), col("chart_grid2", (0.58, 0.22, 0.18), rough=0.85)
    for i in range(int((hi - lo) / 0.01)):
        g_.box((2 * half, 0.0008 if i % 5 else 0.0014, 0.0002), (0, lo + 0.01 * i, 0.0002), thin if i % 5 else bold)
    for i in range(39):
        g_.box((0.0006 if i % 5 else 0.0012, hi - lo, 0.0002), (-half + 0.01 * i, (lo + hi) / 2, 0.0002), thin if i % 5 else bold)
    rnd = np.random.RandomState(8)
    ts = np.arange(a - 230, b + 20, 0.25)
    rough = np.convolve(rnd.normal(0, 1, len(ts)), np.ones(3) / 3, "same")
    burst = sum(np.exp(-np.clip(ts - q, 0, None) / 5) * (ts > q - 0.5) * (ts < q + 26) for q in jerks)
    old = np.exp(-np.clip(ts - (a - 150), 0, None) / 5) * (ts > a - 150)
    lines = []
    for i in range(4):
        amp = 0.0016 + (0.034, 0.030, 0.007, 0.004)[i] * (burst + 0.5 * old)
        lines.append(-0.135 + 0.09 * i + amp * np.sin(ts * (1.9 + 0.3 * i) + i) * (0.75 + 0.25 * rough) + 0.0022 * rough)
        g_.tube([(q, y_(t), 0.0008) for q, t in zip(lines[i], ts)], 0.0009, ink, n=5)
    roll = g_.ob("chart")
    S.move(roll, lambda g: Matrix.Translation((x, y - y_(g), z - 0.012)))
    for i in range(4):
        pen = Kit().tube([(0, 0.16, 0.030), (0, 0.05, 0.024), (0, 0.0, 0.004)], 0.0022, col("rec_pen", (0.42, 0.43, 0.44), rough=0.3, metal=1.0), n=8).lathe([(0.0035, 0.0), (0.0008, -0.004)], ink, (0, 0, 0.005), n=10).ob(f"pen{i}")
        S.move(pen, lambda g, i=i: Matrix.Translation((x + float(np.interp(g, ts, lines[i])), y, z - 0.012)))


STAGES = {"facade": facade, "lab": lab}
