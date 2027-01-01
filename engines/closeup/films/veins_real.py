"""Lưới người thật (BodyParts3D) cho phim `veins`: cẳng tay với tĩnh mạch nông nổi dần, bàn tay trỏ, lát cắt ngang chi, khối da – mỡ – cơ."""
import math

import anatomy as A
import bmesh
import body_kit as BK
import bpy
import inner
import numpy as np
import props as Q
import rig as R
import tunnel as T
from figure import digits
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

TAU = math.tau
MID = Vector((-0.232, -0.118, 0.905))                                              # giữa cẳng tay phải trong toạ độ cơ thể
FRONT = Vector((-0.30, -0.95, 0.0)).normalized()                                   # mặt trong cẳng tay nhìn về phía này


# ================================================================ da
def skin_mat(S, name, color, *, vein=(0.075, 0.135, 0.185), wipe=None, wet=0.18):
    """Da cận cảnh: loang hồng – vàng, lỗ chân lông, nếp da; tĩnh mạch nông ánh xanh qua da (thuộc tính `vein`). wipe(khung) = cao độ z đã vuốt cạn tới đâu."""
    m, nt, p = R._nodes(Q.tagged(name))
    c = np.array(R.hexlin(color))
    v = R._coords(nt)
    broad, mid, fine = R._noise(nt, v, 26, 4, 0.55), R._noise(nt, v, 160, 5, 0.6), R._noise(nt, v, 1500, 3, 0.6)
    tone = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", broad, 0.6), BK.math_(nt, "MULTIPLY", mid, 0.4))
    base = R._ramp(nt, tone, [(0.34, tuple(c * np.array([0.92, 0.70, 0.62]))), (0.52, tuple(c)), (0.68, tuple(np.minimum(c * np.array([1.10, 1.12, 1.10]), 1)))])
    fac = BK.attr(nt, "vein")
    if wipe:                                                                       # đoạn đã vuốt: hết máu nên hết xanh
        gone = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", BK.value(S, nt, wipe), BK.attr(nt, "along")), 140.0, clamp=True)
        fac = BK.math_(nt, "MULTIPLY", fac, BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "MULTIPLY", gone, 0.88)))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "MULTIPLY", fac, 0.62), mix.inputs[0])
    nt.links.new(base, mix.inputs[6])
    mix.inputs[7].default_value = (*vein, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.45, 0.006, (1.0, 0.36, 0.20)
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.46, wet, 0.30
    crease = nt.nodes.new("ShaderNodeTexVoronoi")
    crease.feature = "DISTANCE_TO_EDGE"
    crease.inputs["Scale"].default_value = 620
    nt.links.new(v, crease.inputs["Vector"])
    high = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", crease.outputs["Distance"], 1.4, clamp=True), BK.math_(nt, "MULTIPLY", fine, 0.7))
    R._bump(nt, p, high, 0.30, 0.00035)
    return m


def _skin(mat, test, sub=1):
    ob = A.keep(A.load("skin", mat, name=Q.tagged("skin")), test)
    A.weld(ob)
    A.largest(ob)
    bpy.context.view_layer.objects.active = ob
    if sub:
        R.subdivide(ob, sub)
        bpy.ops.object.modifier_apply(modifier="sub")
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


def _net():
    """Tĩnh mạch nông của cẳng tay: ba dây thật (đầu, nền, giữa cẳng tay) và các nhánh nối, vẽ theo (ngang −1..1, cao z)."""
    return [[(0.42, 1.10), (0.40, 1.03), (0.22, 0.985), (0.28, 0.94), (0.10, 0.89), (0.16, 0.84), (0.0, 0.79), (0.05, 0.74)],
            [(0.22, 0.985), (-0.16, 0.955), (-0.30, 0.90), (-0.22, 0.85), (-0.40, 0.79), (-0.34, 0.74)],
            [(0.28, 0.94), (0.54, 0.90), (0.50, 0.84), (0.60, 0.77)], [(-0.27, 0.885), (-0.225, 0.858), (-0.12, 0.832), (0.0, 0.800), (0.01, 0.782)]]   # nhánh nối tách ra từ gân này rồi nhập vào gân kia: hai đầu nằm hẳn trên gân, không thì trông như vết xước


def _lay(co, no, lines, n):
    """Áp các đường (ngang, z) lên mặt da nhìn về phía n → [mảng điểm từng dây]."""
    side = Vector((-n.y, n.x, 0))
    see = no @ np.array(n) > 0.12
    pc, ps = co[see], co[see] @ np.array(side)
    gz = np.arange(0.725, 1.125, 0.004)                                            # hai mép tay theo cao độ, làm êm: chỗ ngón cái loe ra dây không bị giật ngang
    edge = np.array([(ps[b].min(), ps[b].max()) if (b := np.abs(pc[:, 2] - z) < 0.006).sum() > 3 else (np.nan, np.nan) for z in gz])
    ok = ~np.isnan(edge[:, 0])
    edge = np.stack([np.convolve(np.pad(np.interp(gz, gz[ok], edge[ok, j]), 6, "edge"), np.ones(13) / 13, "valid") for j in (0, 1)], -1)
    kd = KDTree(len(pc))
    for i, q in enumerate(pc):
        kd.insert((q @ np.array(side), q[2], 0.0), i)
    kd.balance()
    out = []
    for ln in lines:
        pts = []
        for (s0, z0), (s1, z1) in zip(ln, ln[1:], strict=False):
            for k in range(26):
                u = k / 26
                pts.append((s0 + (s1 - s0) * (u * u * (3 - 2 * u)) + 0.022 * math.sin(k * 0.52 + z0 * 60), z0 + (z1 - z0) * u))
        row = []
        for s, z in pts:
            lo, hi = (np.interp(z, gz, edge[:, j]) for j in (0, 1))
            x = (lo + hi) / 2 + s * (hi - lo) / 2
            hit = kd.find_n((x, z, 0.0), 6)
            w = np.array([1 / (h[2] + 5e-4) ** 2 for h in hit])
            deep = float((pc[[h[1] for h in hit]] @ np.array(n)) @ w / w.sum())     # chiều sâu lấy trung bình mấy đỉnh quanh đó, vị trí ngang giữ nguyên nên dây trơn, không răng cưa
            row.append(np.array(side) * x + np.array(n) * deep + np.array([0, 0, z]))
        row = np.array(row)
        for _ in range(24):
            row[1:-1] = (row[:-2] + 2 * row[1:-1] + row[2:]) / 4
        far = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))])
        dense = np.arange(0.0, far[-1], 0.0003)                                    # điểm cách nhau 0,3 mm: cách 2 mm thì gờ nổi thành từng hạt như khoá kéo
        out.append(np.stack([np.interp(dense, far, row[:, j]) for j in range(3)], -1))
    return out


def _refine(ob, pts, near=0.009, edge=0.0009):
    """Chia nhỏ lưới da dọc theo gân (cạnh ≤ 0,9 mm): lưới gốc có cạnh dài cả chục mm, gờ gân rộng 2,6 mm dựng trên đó thành răng cưa."""
    kd = KDTree(len(pts))
    for i, q in enumerate(pts):
        kd.insert(q, i)
    kd.balance()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(6):
        cut = []
        for e in bm.edges:
            ln = e.calc_length()
            if ln > edge and kd.find((e.verts[0].co + e.verts[1].co) / 2)[2] < near + ln / 2:
                cut.append(e)
        if not cut:
            break
        bmesh.ops.subdivide_edges(bm, edges=cut, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.update()


def forearm(S, name, color, *, swell=None, veins=None, wipe=None, at=(0, 0, 0), high=0.0030, wet=0.18, hairs=True):
    """Cẳng tay phải thật, bàn tay ở dưới, khuỷu ở trên, gốc toạ độ ở giữa cẳng tay. swell(khung) cơ phồng, veins(khung) gân nổi 0..1,
    wipe(khung) 0..1: vuốt dây giữa từ gần cổ tay lên tới gần khuỷu, xẹp đúng tới đâu vuốt tới đó."""
    zw, ze = 0.800, 0.950                                                          # đoạn được vuốt (cổ tay → khuỷu)
    m = skin_mat(S, f"{name}_skin", color, wet=wet, wipe=(lambda g: zw + (ze - zw) * wipe(g) + (0.0 if wipe(g) > 0.002 else -1.0)) if wipe else None)
    ob = _skin(m, lambda c: c.x < -0.165 and 0.60 < c.z < 1.14, sub=2)

    def skin():
        no = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("normal", no)
        return inner.co_of(ob), no.reshape(-1, 3)
    rows = _lay(*skin(), _net(), FRONT)
    pts = np.concatenate(rows)
    _refine(ob, pts)
    co, no = skin()
    n = len(co)
    d = []
    for r in rows:                                                                 # đo tới từng dây rồi lấy dây nổi nhất: chỗ hai dây gặp nhau hoà vào nhau, không có bậc
        kd = KDTree(len(r))
        for i, q in enumerate(r):
            kd.insert(q, i)
        kd.balance()
        d.append([kd.find(q)[2] for q in co])
    d = np.array(d)
    facing = np.clip((no @ np.array(FRONT) + 0.05) / 0.25, 0, 1)
    thin = np.array([1.0, 0.85, 0.75, 0.45])[:, None]
    each = np.exp(-(d / (0.0026 * thin)) ** 2) * thin
    who = each.argmax(0)
    ridge = each.max(0) * facing * BK.sm(co[:, 2], 0.760, 0.800) * (1 - BK.sm(co[:, 2], 1.05, 1.09))
    inner.write(ob, "vein", np.clip((np.exp(-(d / (0.0036 * thin)) ** 2) * thin).max(0) * facing, 0, 1))
    inner.write(ob, "along", np.where(who == 0, co[:, 2], 9.0))
    base = co - np.array(MID)
    ob.data.vertices.foreach_set("co", base.ravel())
    ob.data.update()
    ax = np.stack([np.interp(co[:, 2], [0.75, 0.90, 1.05], [q[j] for q in ((-0.255, -0.145), (-0.232, -0.112), (-0.212, -0.075))]) for j in (0, 1)], -1)
    out = np.concatenate([co[:, :2] - ax, np.zeros((n, 1))], 1)
    belly = np.exp(-((co[:, 2] - 0.985) / 0.075) ** 2)[:, None]
    zero = lambda _g: 0.0   # noqa: E731
    BK.shape(S, ob, "swell", base + out * 0.13 * belly, swell or zero)
    BK.shape(S, ob, "veins", base + no * (high * ridge)[:, None], veins or zero)
    if wipe:
        k = 14
        for i in range(k):
            a, b = zw + (ze - zw) * i / k, zw + (ze - zw) * (i + 1) / k
            band = BK.sm(co[:, 2], a - 0.004, a + 0.004) - BK.sm(co[:, 2], b - 0.004, b + 0.004)
            BK.shape(S, ob, f"w{i}", base - no * (high * 1.02 * ridge * (who == 0) * band)[:, None], lambda g, i=i: min(1.0, max(0.0, wipe(g) * k - i)) * (veins(g) if veins else 0))
    mx = at if isinstance(at, Matrix) else Matrix.Translation(Vector(at))
    root = Q.empty(Q.tagged(f"{name}_root"))
    root.matrix_world = mx
    ob.parent = root
    if hairs:
        rnd = np.random.RandomState(5)
        hm = Q.col(f"{name}_hair", (0.060, 0.036, 0.022), rough=0.5)
        k = Q.Kit()
        pick = rnd.permutation(np.where((co[:, 2] > 0.80) & (co[:, 2] < 1.06) & (ridge < 0.2) & (no @ np.array(FRONT) < 0.60))[0])[:520]
        for i in pick:
            q, nn = Vector(base[i]), Vector(no[i])
            down = (Vector((0.25 * rnd.normal(), 0.25 * rnd.normal(), -1)) - nn * Vector((0, 0, -1)).dot(nn)).normalized()
            ln = rnd.uniform(0.005, 0.010)
            k.tube([q - nn * 0.0004, q + nn * 0.0016 + down * ln * 0.45, q + nn * 0.0022 + down * ln], 0.000055, hm, n=3, res=2, radii=[1, 0.8, 0.3])
        k.ob(Q.tagged(f"{name}_hairs"), root).visible_shadow = False
    main = rows[0][np.argsort(rows[0][:, 2])]

    def on(u, lift=0.0):
        """Điểm trên dây giữa ở mức vuốt u (0 = gần cổ tay, 1 = gần khuỷu), và hướng da ở đó."""
        z = zw + (ze - zw) * u
        p = np.array([np.interp(z, main[:, 2], main[:, j]) for j in range(3)])
        i = np.linalg.norm(co - p, axis=1).argsort()[:24]
        nn = Vector(no[i].mean(0)).normalized()
        return mx @ (Vector(p - np.array(MID)) + nn * lift), mx.to_3x3() @ nn
    return {"ob": ob, "root": root, "on": on}


def lights(at=(0, 0, 0), key=5.2, rim=6.0, back=True):
    """Sáng tạt ngang mặt da để gờ tĩnh mạch đổ bóng, viền lạnh phía sau."""
    x, y, z = at
    BK.lamp((x + 0.52, y - 0.20, z + 0.20), (x, y - 0.03, z), key, (1.0, 0.86, 0.72), 0.16)
    BK.lamp((x - 0.42, y - 0.62, z + 0.10), (x, y, z), key * 0.34, (1.0, 0.92, 0.84), 0.50)
    BK.lamp((x - 0.46, y + 0.34, z + 0.22), (x, y, z), rim, (0.60, 0.78, 1.0), 0.30)
    if back:
        for q, p, c in (((-0.75, 1.7, 0.35), 0.10, (1.0, 0.70, 0.40)), ((0.55, 2.0, 0.60), 0.13, (1.0, 0.76, 0.50)), ((0.80, 1.8, -0.20), 0.08, (0.45, 0.70, 1.0)), ((-0.30, 2.2, -0.45), 0.10, (0.50, 0.72, 1.0))):
            ob = R.ball(q, p, Q.col(f"bokeh{c}", c, glow=2.2), 16)
            ob.visible_diffuse = ob.visible_glossy = False
            ob.hide_render = True                                                  # nền trơn: chấm sáng tròn trông như vật thừa


def band(a, z0, z1, off, mat, name="band", rows=14, folds=0.0, flare=0.0):
    """Dải vải ôm đúng chu vi cánh tay từ cao độ z0 tới z1 (mét, gốc giữa cẳng tay)."""
    co = np.array([v.co for v in a["ob"].data.shape_keys.reference_key.data]) if a["ob"].data.shape_keys else inner.co_of(a["ob"])
    th = np.linspace(-math.pi, math.pi, 96, endpoint=False)
    out = []
    for i, z in enumerate(np.linspace(z0, z1, rows)):
        q = co[np.abs(co[:, 2] - z) < 0.006][:, :2]
        c = (q.min(0) + q.max(0)) / 2
        an, rr = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]), np.linalg.norm(q - c, axis=1)
        rad = np.array([np.max(rr[np.abs(np.angle(np.exp(1j * (an - t)))) < 0.12], initial=0.0) for t in th])
        rad[rad == 0] = np.median(rr)
        for _ in range(5):
            rad = (np.roll(rad, 1) + 2 * rad + np.roll(rad, -1)) / 4
        u = i / (rows - 1)
        edge = 0.0016 * math.sin(math.pi * u) ** 0.5
        rad = rad + off * (0.55 + 0.45 * math.sin(math.pi * min(1, max(0, u))) ** 0.4) + edge + flare * u ** 2 + folds * (np.sin(7 * th + 5 * u) + 0.6 * np.sin(13 * th - 9 * u) + 1.3 * math.sin(u * 19))
        out.append(np.stack([c[0] + np.cos(th) * rad, c[1] + np.sin(th) * rad, np.full(96, z)], -1))
    ob = BK.mesh(Q.tagged(name), np.array(out), BK.grid_faces(rows, 96), mat)
    ob.modifiers.new("thick", "SOLIDIFY").thickness = -0.0016
    ob.parent = a["root"]
    return ob


# ================================================================ bàn tay trỏ
def pointing(S, name, color, side="R", *, cuff=None, fold=1.0):
    """Bàn tay thật (da BodyParts3D) nắm hờ, ngón trỏ duỗi. Gốc ở búp ngón trỏ; −z = hướng ngón chỉ tới, −y = mặt lòng bàn tay. Trả về root để đặt."""
    s = -1 if side == "R" else 1
    ob = _skin(skin_mat(S, f"{name}_skin", color, wet=0.12), lambda c: c.x * s > 0.165 and 0.55 < c.z < 0.90)
    co = inner.co_of(ob)
    dig, lines = digits(side), {}
    word = "right" if side == "R" else "left"
    for f, pts in dig.items():
        if pts[0].z > 0.5 and A._table().get(f"distal phalanx of {word} {f}"):
            lines[f] = [np.array(p) for p in pts]
    keep = [f for f in lines if "index" in f]
    idx = keep[0]
    owner, dist = np.full(len(co), -1), np.full(len(co), 9.0)
    order = list(lines)
    for i, f in enumerate(order):
        for a, b in zip(lines[f], lines[f][1:], strict=False):
            t = np.clip((co - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            q = np.linalg.norm(co - (a + (b - a) * t[:, None]), axis=1)
            hit = q < dist
            owner[hit], dist[hit] = i, q[hit]
    mcp = {f: lines[f][0] for f in order}
    palm_c = np.mean([mcp[f] for f in order if "thumb" not in f], 0)
    long_ = np.mean([lines[f][-1] - lines[f][0] for f in order if "thumb" not in f], 0)
    long_ /= np.linalg.norm(long_)
    across = mcp[idx] - mcp[[f for f in order if "little" in f][0]]
    across -= long_ * (across @ long_)
    across /= np.linalg.norm(across)
    palm = np.cross(across, long_) * (1 if side == "R" else -1)                    # hướng lòng bàn tay
    if palm @ (lines[[f for f in order if "thumb" in f][0]][-1] - palm_c) < 0:
        palm = -palm
    new = co.copy()
    for i, f in enumerate(order):
        if "thumb" in f:
            bend = (0.10, 0.45)
        elif f == idx:
            bend = (0.10, 0.14, 0.05)
        else:
            bend = (1.05, 1.45, 0.75)
        p = [q.copy() for q in lines[f]]
        mine = owner == i
        q = new[mine]
        for j, an in enumerate(bend):
            an = an * (fold if f != idx else 1.0)
            pivot, d = p[j], p[j + 1] - p[j]
            d = d / np.linalg.norm(d)
            axis = np.cross(d, palm)
            axis /= np.linalg.norm(axis)
            w = BK.sm((q - pivot) @ d, -0.010, 0.010)
            for frac in (0.25, 0.25, 0.25, 0.25):                                  # xoay từng phần tư, gốc ngón gập tròn chứ không gãy
                rot = np.array(Matrix.Rotation(an * frac, 3, Vector(axis)))
                full = (q - pivot) @ rot.T + pivot
                q = q + (full - q) * w[:, None]
                for k in range(j + 1, len(p)):
                    p[k] = (p[k] - pivot) @ rot.T + pivot
        new[mine] = q
        if f == idx:
            tip, dirn = p[-1], p[-1] - p[-2]
    link = [[] for _ in range(len(co))]                                            # chỗ nối giữa hai ngón: làm mềm
    for e in ob.data.edges:
        a, b = e.vertices
        link[a].append(b)
        link[b].append(a)
    seam = {i for i in range(len(co)) if any(owner[j] != owner[i] for j in link[i])}
    for _ in range(3):
        seam |= {j for i in list(seam) for j in link[i]}
    seam = [i for i in seam if link[i]]
    for _ in range(14):
        new[seam] = [new[link[i]].mean(0) * 0.6 + new[i] * 0.4 for i in seam]
    z = -dirn / np.linalg.norm(dirn)                                               # đưa về hệ: ngón chỉ −z, lòng tay −y
    y = -palm + z * (palm @ z)
    y /= np.linalg.norm(y)
    x = np.cross(y, z)
    pad = tip + palm * 0.0062
    loc = (new - pad) @ np.stack([x, y, z], 1)
    if np.linalg.det(np.stack([x, y, z], 1)) < 0:
        loc[:, 0] *= -1
    ob.data.vertices.foreach_set("co", loc.ravel())
    ob.data.update()
    inner.write(ob, "vein", np.zeros(len(co)))
    root = Q.empty(Q.tagged(f"{name}_root"))
    ob.parent = root
    if cuff:                                                                       # cổ tay áo che chỗ da kết thúc
        top = loc[loc[:, 2] > np.percentile(loc[:, 2], 90)]
        c, r = top.mean(0), np.percentile(np.linalg.norm(top[:, :2] - top[:, :2].mean(0), axis=1), 92)
        cuff(root, Vector(c), float(r))
    return root


def aim(point, normal, along, pitch=0.62):
    """Ma trận đặt `pointing`: búp ngón chạm `point`, lòng bàn tay úp xuống da (`normal` = da nhìn ra), tay đi tới từ hướng `along`."""
    n = Vector(normal).normalized()
    a = Vector(along)
    a = (a - n * a.dot(n)).normalized()
    z = (a * math.cos(pitch) + n * math.sin(pitch)).normalized()
    y = (n - z * n.dot(z)).normalized()
    return Matrix.Translation(point) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


# ================================================================ lát cắt ngang chi
ARM_M = "|".join(inner.ARM.split("|")[10:]).replace("{s} brachioradialis", "{s} brachioradialis|humeral head of {s} pronator teres|humeral head of {s} flexor carpi ulnaris|{s} palmaris longus|{s} flexor pollicis longus|{s} abductor pollicis longus|{s} supinator|{s} extensor pollicis longus|{s} extensor pollicis brevis|{s} extensor indicis|{s} extensor digiti minimi")
LEG_M = "right rectus femoris|right vastus lateralis|right vastus medialis|right vastus intermedius|right sartorius|right gracilis|right adductor longus|right adductor magnus|right semitendinosus|right semimembranosus|long head of right biceps femoris|short head of right biceps femoris"


def cap(ob, z, mat):
    """Chỉ giữ tiết diện của `ob` tại cao độ z → lưới phẳng (hoặc None nếu không cắt qua)."""
    n0 = len(ob.data.materials)
    BK.slice_(ob, (0, 0, z), (0, 0, 1), mat)
    if len(ob.data.materials) == n0:
        bpy.data.objects.remove(ob)
        return None
    import bmesh  # noqa: PLC0415
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != n0], context="FACES")
    bm.to_mesh(ob.data)
    empty = not len(bm.faces)
    bm.free()
    if empty:
        bpy.data.objects.remove(ob)
        return None
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
    return ob


def load(name, mat, test=None, limit=30000):
    if name not in A._table():
        return None
    ob = A.weld(A.load(name, mat, name=Q.tagged(name)), 0.0003)
    if test:
        A.keep(ob, test)
    return inner.light(ob, limit) if len(ob.data.vertices) else (bpy.data.objects.remove(ob) or None)


def stump(S, name, at, z, *, length=0.13, swell=0.0, turn=0.0, size=1.0):
    """Khúc cẳng tay thật cắt ngang ở cao độ z: da, mỡ, từng bó cơ có vỏ, xương quay và xương trụ có tuỷ, mạch máu. swell = cơ phồng thêm bao nhiêu (0.1 = 10 %)."""
    keep = lambda c: c.x < -0.165 and z - length - 0.02 < c.z < z + 0.03   # noqa: E731
    root = Q.empty(Q.tagged(f"{name}_root"))
    root.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4)
    mus = inner.muscle_mat()
    cut = R.flesh(Q.tagged("cutmuscle"), (0.30, 0.030, 0.024), (0.62, 0.150, 0.105), scale=520, bump=0.45, dist=0.0006, rough=0.36, wet=0.6, sss_scale=0.003)
    fat = R.flesh(Q.tagged("cutfat"), (0.72, 0.44, 0.13), (0.96, 0.76, 0.36), scale=420, bump=0.6, dist=0.0008, rough=0.34, wet=0.7, sss_scale=0.004, radius=(1, 0.6, 0.25))
    derm = R.flesh(Q.tagged("cutderm"), (0.70, 0.42, 0.33), (0.90, 0.66, 0.55), scale=700, bump=0.2, dist=0.0004, rough=0.45, wet=0.3, sss_scale=0.003)
    bone = R.flesh(Q.tagged("cutbone"), (0.70, 0.60, 0.44), (0.92, 0.86, 0.72), scale=300, bump=0.2, dist=0.0004, rough=0.5, wet=0.3, sss_scale=0.003)
    marrow = R.flesh(Q.tagged("marrow"), (0.52, 0.14, 0.07), (0.86, 0.46, 0.22), scale=700, bump=0.7, dist=0.0008, rough=0.4, wet=0.5, sss_scale=0.003)
    skin = skin_mat(S, f"{name}_skin", "#d6a07d")
    centre = np.array([MID.x, MID.y, z])
    flat = lambda c: np.stack([np.interp(c[:, 2], [0.75, 0.90, 1.05], [q[j] for q in ((-0.255, -0.145), (-0.232, -0.112), (-0.212, -0.075))]) for j in (0, 1)], -1)   # noqa: E731
    grow = math.sqrt(1 + swell)

    def seat(ob, k=1.0):
        co = inner.co_of(ob)
        ax = flat(co)
        co[:, :2] = ax + (co[:, :2] - ax) * k
        ob.data.vertices.foreach_set("co", (co - centre).ravel())
        ob.data.update()
        ob.parent = root
        return ob
    for i, q in enumerate(x.strip().format(s="right") for x in ARM_M.replace("\n", "").split("|")):
        ob = load(q, mus, keep)
        if ob:
            inner.grain(ob, i)
            BK.slice_(ob, (0, 0, z), (0, 0, 1), cut)
            BK.slice_(ob, (0, 0, z - length), (0, 0, -1))
            seat(ob, grow)
    for q in ("right radius", "right ulna"):
        ob = load(q, bone, keep)
        if ob:
            co = inner.co_of(ob)
            BK.slice_(ob, (0, 0, z), (0, 0, 1), bone)
            BK.slice_(ob, (0, 0, z - length), (0, 0, -1))
            ring = co[np.abs(co[:, 2] - z) < 0.006]
            c = ring.mean(0)
            seat(ob)
            r = np.linalg.norm(ring[:, :2] - c[:2], axis=1).mean() * 0.52
            Q.Kit().lathe([(0, 0.0), (r, 0.0)], marrow, tuple(c[:2] - centre[:2]) + (0.0006,), n=28).ob(Q.tagged("marrow"), root)
    outer_ = _skin(skin, lambda c: c.x < -0.165 and z - length < c.z < z, sub=0)
    co = inner.co_of(outer_)
    th = np.linspace(-math.pi, math.pi, 160, endpoint=False)

    def contour(z_, dz=0.013):
        """Đường viền da tại cao độ z_: bán kính theo góc quanh trục cẳng tay."""
        q = co[np.abs(co[:, 2] - z_) < dz]
        ax = flat(np.array([[0, 0, z_]]))[0]
        d = q[:, :2] - ax
        a, rr = np.arctan2(d[:, 1], d[:, 0]), np.linalg.norm(d, axis=1)
        rad = np.array([np.max(rr[np.abs(np.angle(np.exp(1j * (a - t)))) < 0.10], initial=0.0) for t in th])
        ok = rad > 0
        rad = np.interp(th, th[ok], rad[ok], period=TAU)
        for _ in range(8):
            rad = (np.roll(rad, 1) + 2 * rad + np.roll(rad, -1)) / 4
        return ax, rad
    zs = np.linspace(z - length + 0.004, z - 0.004, 22)
    rings = [contour(q) for q in zs]
    even = np.array([q[1] for q in rings])
    for _ in range(14):                                                            # da trơn liền từ lát này sang lát kia
        even[1:-1] = (even[:-2] + 2 * even[1:-1] + even[2:]) / 4
    rings = [(q[0], e) for q, e in zip(rings, even, strict=True)]
    tk = {"skin": 0.0, "derm": 0.0019, "fat": 0.0055 + 0.0010}
    bulge = 1 + (grow - 1) * 0.90

    def wall(off, zz=None):
        return np.stack([np.stack([ax[0] + np.cos(th) * (rad * bulge - off), ax[1] + np.sin(th) * (rad * bulge - off), np.full(len(th), q)], -1) for (ax, rad), q in zip(rings, np.linspace(z - length, z, 22), strict=True)])
    bpy.data.objects.remove(outer_)
    o = BK.mesh(Q.tagged("skin_wall"), wall(tk["skin"]) - centre, BK.grid_faces(22, 160), skin)
    o.parent = root
    inner.write(o, "vein", np.zeros(22 * 160))
    top = {k: wall(v)[-1] - centre for k, v in tk.items()}
    for a, b, m, up in (("skin", "derm", derm, 0.0), ("derm", "fat", fat, 0.0)):
        lay = np.concatenate([top[a] + [0, 0, up], top[b] + [0, 0, up]])
        BK.mesh(Q.tagged(f"rim_{a}"), lay, [(j, (j + 1) % 160, 160 + (j + 1) % 160, 160 + j) for j in range(160)], m).parent = root
    base = R.flesh(Q.tagged("fascia"), (0.60, 0.34, 0.13), (0.88, 0.66, 0.36), scale=500, bump=0.5, dist=0.0006, rough=0.4, wet=0.6, sss_scale=0.003)
    BK.mesh(Q.tagged("bedfat"), np.concatenate([top["fat"] - [0, 0, 0.0012], [top["fat"].mean(0) - [0, 0, 0.0012]]]), [(j, (j + 1) % 160, 160) for j in range(160)], base).parent = root
    blue = inner.vessel_mat(Q.tagged("vein_w"), (0.05, 0.07, 0.24), (0.17, 0.23, 0.50))
    dark = R.solid(Q.tagged("vein_l"), (0.10, 0.004, 0.012), rough=0.15, coat=1.0)
    ax, rad = rings[-1]
    spots = []
    for an, r in ((-1.95, 0.0021), (-0.95, 0.0018), (-2.75, 0.0019), (0.55, 0.0015)):  # tĩnh mạch nông nằm trong lớp mỡ, cỡ y hệt ở cả hai tay
        j = int(((an + math.pi) / TAU) * 160) % 160
        rr = rad[j] * bulge - tk["derm"] - r - 0.0006
        c = Vector((ax[0] + math.cos(th[j]) * rr - centre[0], ax[1] + math.sin(th[j]) * rr - centre[1], 0))
        k = Q.Kit().tube([c + Vector((0, 0, -0.004)), c + Vector((0, 0, 0.0016))], r, blue, n=24).lathe([(0, 0.0020), (r * 0.74, 0.0020)], dark, tuple(c), n=24)
        k.ob(Q.tagged("vein"), root)
        spots.append(root.matrix_world @ c)
    return root, spots


# ================================================================ khối da – mỡ – cơ nhìn từ mặt cắt
def layers(S, shove, *, name="block", half=1.55, deep=1.6, swell_h=0.34):
    """Khối mô cắt dọc (1 đơn vị ≈ 1 cm), mặt cắt ở y = 0 nhìn từ −y: cơ có bó sợi, mạc, mỡ có thuỳ, tĩnh mạch nằm trong mỡ, bì, biểu bì. shove(khung) 0..1: cơ phồng đẩy tĩnh mạch và da lên."""
    nx, ny = 260, 46
    X, Y = np.meshgrid(np.linspace(-half, half, nx), np.concatenate([[0], np.linspace(0, 1, ny - 1) ** 1.3 * deep + 0.001]))
    wob = lambda f, a, p: a * (np.sin(f * X + p) + 0.6 * np.sin(1.7 * f * X + 1.3 * Y + 2 * p) + 0.5 * np.sin(2.1 * Y + 0.6 * f * X))   # noqa: E731
    hump = np.exp(-(X / 0.72) ** 2)
    ridge = np.exp(-(X / 0.165) ** 2)
    rest = {"muscle": -0.42 + wob(2.2, 0.020, 0.3), "derm0": 0.22 + wob(3.1, 0.016, 1.0), "epi0": 0.385 + wob(3.6, 0.012, 2.0) + 0.010 * np.sin(26 * X + 3 * np.sin(5 * Y)), "top": 0.425 + wob(3.6, 0.012, 2.0)}
    up = {"muscle": rest["muscle"] + swell_h * hump, "derm0": rest["derm0"] + 0.10 * hump + 0.115 * ridge, "epi0": rest["epi0"] + 0.10 * hump + 0.120 * ridge, "top": rest["top"] + 0.10 * hump + 0.125 * ridge}
    top_noise = 0.010 * (R_noise(X * 9, Y * 9) - 0.5)
    out = {}

    def band(lo, hi, mat, nm, rows=26, hole=None):
        """Mặt cắt trước giữa hai lớp."""
        t = np.linspace(0, 1, rows)[:, None]
        co = lambda h: np.stack([np.broadcast_to(X[0], (rows, nx)), -0.012 * np.sin(math.pi * np.broadcast_to(t, (rows, nx))), lo(h) * (1 - t) + hi(h) * t], -1)   # noqa: E731
        q0, fc = co(rest).reshape(-1, 3), BK.grid_faces(rows, nx, False)
        if hole:                                                                   # chừa lòng tĩnh mạch: nhìn thấu vào trong ống
            fc = [f for f in fc if math.hypot(*(q0[list(f)].mean(0)[[0, 2]] - np.array(hole[:2]))) > hole[2]]
        ob = BK.mesh(Q.tagged(nm), q0, fc, mat)
        BK.shape(S, ob, "up", co(up), shove)
        inner.write(ob, "restp", co(rest), "FLOAT_VECTOR")
        out[nm] = ob
    mus, fat, der, epi = _muscle_cut(), _fat_cut(), R.flesh(Q.tagged("dermis"), (0.66, 0.30, 0.25), (0.92, 0.66, 0.56), fiber=(1, 0, 0), scale=20, bump=0.5, dist=0.004, rough=0.42, wet=0.55, sss_scale=0.03), R.flesh(Q.tagged("epi"), (0.42, 0.19, 0.12), (0.62, 0.34, 0.22), scale=60, bump=0.3, dist=0.002, rough=0.45, wet=0.3, sss_scale=0.02)
    floor = np.full(nx, -1.75)
    band(lambda h: floor, lambda h: h["muscle"][0], mus, "muscle", 60)
    band(lambda h: h["muscle"][0], lambda h: h["muscle"][0] + 0.022, R.flesh(Q.tagged("fascia"), (0.72, 0.62, 0.56), (0.96, 0.90, 0.84), scale=30, bump=0.3, dist=0.003, wet=0.95, rough=0.2, sss_scale=0.02), "fascia", 4)
    band(lambda h: h["muscle"][0] + 0.022, lambda h: h["derm0"][0], fat, "fat", 90, hole=(0.05 * math.sin(-0.26), -0.12, 0.146))
    band(lambda h: h["derm0"][0], lambda h: h["epi0"][0], der, "dermis", 16)
    band(lambda h: h["epi0"][0], lambda h: h["top"][0], epi, "epidermis", 6)
    skin = skin_mat(S, f"{name}_skin", "#d6a07d")
    for q in skin.node_tree.nodes:                                                 # mảng da tính bằng cm: vân to gấp 100 lần mét
        if q.type in ("TEX_NOISE", "TEX_VORONOI"):
            q.inputs["Scale"].default_value *= 0.02
    skin.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.05
    for q in skin.node_tree.nodes:
        if q.type == "BUMP":
            q.inputs["Distance"].default_value = 0.012
    sheet = lambda h: np.stack([X, Y, h["top"] + top_noise], -1)   # noqa: E731
    s = BK.mesh(Q.tagged("skin_top"), sheet(rest), BK.grid_faces(ny, nx, False), skin)
    BK.shape(S, s, "up", sheet(up), shove)
    inner.write(s, "vein", (np.exp(-((X - 0.05 * np.sin(2 * Y)) / 0.20) ** 2) * 0.85).ravel())
    rnd = np.random.RandomState(4)
    hm = Q.col(Q.tagged("hair"), (0.06, 0.035, 0.02), rough=0.45)
    for i in range(26):
        ix, iy = rnd.randint(6, nx - 6), rnd.randint(2, ny - 2)
        ln = rnd.uniform(0.35, 0.62)
        ob = Q.Kit().tube([(0.42 * ln * t ** 2.2, 0.06 * t ** 2, -0.04 + ln * 0.80 * (t - 0.22 * t ** 2.4)) for t in np.linspace(0, 1, 9)], 0.0042, hm, n=8, radii=list(np.linspace(1.0, 0.15, 9))).ob(Q.tagged(f"hair{i}"))
        S.move(ob, lambda g, ix=ix, iy=iy: Matrix.Translation((X[iy, ix], Y[iy, ix], rest["top"][iy, ix] + (up["top"] - rest["top"])[iy, ix] * shove(g))))
    # tĩnh mạch: ống ba lớp nằm trong mỡ, chạy vào sâu; bị cơ đẩy lên thì hơi dẹt theo chiều đứng
    z0 = -0.12
    lift = lambda g: 0.285 * shove(g)   # noqa: E731
    vm = R.flesh(Q.tagged("vein_out"), (0.10, 0.11, 0.30), (0.26, 0.28, 0.52), scale=22, bump=0.3, dist=0.004, rough=0.32, wet=0.8, sss_scale=0.03, radius=(0.5, 0.6, 1.0))
    med = R.flesh(Q.tagged("vein_wall"), (0.55, 0.26, 0.28), (0.84, 0.58, 0.55), scale=40, bump=0.3, dist=0.003, rough=0.35, wet=0.7, sss_scale=0.02)
    lum = BK.lumen_mat("vein_in", (0.22, 0.035, 0.060), (0.52, 0.14, 0.17), cell=30)
    root = Q.empty(Q.tagged("vein_root"))
    S.move(root, lambda g: Matrix.Translation((0, 0, z0 + lift(g))) @ Matrix.Diagonal((1 + 0.10 * shove(g), 1, 1 - 0.04 * shove(g), 1)), scale=True)
    path = np.array([[0.05 * math.sin(2 * y), y, 0.0] for y in np.linspace(-0.13, deep, 40)])
    r = 0.165
    a = T.pipe(Q.tagged("vein_out"), path, r, vm, ring=56)
    b = BK.wall(Q.tagged("vein_lumen"), path, r * 0.80, lum, ring=56)
    k = Q.Kit().lathe([(r * 0.80, 0.0), (r * 0.90, -0.006), (r, 0.0)], med, tuple(path[0]), "Y", 56)
    for ob in (a, b, k.ob(Q.tagged("vein_rim"))):
        ob.parent = root
    return root, path, r * 0.80


def R_noise(x, y):
    import places_kit as P  # noqa: PLC0415
    return P.fbm(x, y, 6, 4)


def _cells(nt, p, coord, scale, *, edge, body, thick=0.06, grain=None, bump=(0.5, 0.01), stretch=(1, 1, 1)):
    """Vật liệu mặt cắt có ô: ranh giới mô liên kết `edge` quanh từng ô màu `body` (hai sắc)."""
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "ADD"
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = scale * 0.5
    nt.links.new(coord, no.inputs["Vector"])
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 0.35 / scale
    nt.links.new(no.outputs["Color"], sc.inputs[0])
    nt.links.new(coord, warp.inputs[0])
    nt.links.new(sc.outputs[0], warp.inputs[1])
    nt.links.new(warp.outputs[0], mp.inputs["Vector"])
    e, c = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeTexVoronoi")
    e.feature = "DISTANCE_TO_EDGE"
    for q in (e, c):
        q.inputs["Scale"].default_value = scale
        nt.links.new(mp.outputs[0], q.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(c.outputs["Color"], sep.inputs[0])
    tone = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", sep.outputs[0], 0.55), BK.math_(nt, "MULTIPLY", R._noise(nt, mp.outputs[0], scale * (grain or 6), 4, 0.6), 0.45))
    col = R._ramp(nt, tone, [(0.2, body[0]), (0.8, body[1])])
    inn = BK.math_(nt, "DIVIDE", e.outputs["Distance"], thick, clamp=True)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(inn, mix.inputs[0])
    mix.inputs[6].default_value = (*edge, 1)
    nt.links.new(col, mix.inputs[7])
    round_ = BK.math_(nt, "POWER", BK.math_(nt, "MULTIPLY", e.outputs["Distance"], 2.6, clamp=True), 0.5)
    return mix.outputs[2], round_


def _muscle_cut():
    """Mặt cắt cơ: bó sợi to có màng bọc trắng, trong mỗi bó là từng sợi nhỏ."""
    m, nt, p = R._nodes(Q.tagged("muscle_cut"))
    v = BK.attr(nt, "restp", "Vector")
    big, h1 = _cells(nt, p, v, 5.2, edge=(0.78, 0.58, 0.50), body=((0.24, 0.022, 0.018), (0.50, 0.085, 0.060)), thick=0.035)
    fine, h2 = _cells(nt, p, v, 34, edge=(0.60, 0.30, 0.25), body=((0.75, 0.75, 0.75), (1.0, 1.0, 1.0)), thick=0.05)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 0.85
    nt.links.new(big, mul.inputs[6])
    nt.links.new(fine, mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    R._bump(nt, p, BK.math_(nt, "ADD", h1, BK.math_(nt, "MULTIPLY", h2, 0.35)), 0.7, 0.018)
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.40, 0.55, 0.16
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.35, 0.03, (1.0, 0.25, 0.14)
    return m


def _fat_cut():
    """Mô mỡ dưới da: thuỳ mỡ vàng căng tròn, vách mô liên kết mảnh."""
    m, nt, p = R._nodes(Q.tagged("fat_cut"))
    v = BK.attr(nt, "restp", "Vector")
    c, h = _cells(nt, p, v, 9.5, edge=(0.80, 0.50, 0.28), body=((0.78, 0.45, 0.11), (0.97, 0.74, 0.32)), thick=0.05)
    nt.links.new(c, p.inputs["Base Color"])
    R._bump(nt, p, h, 0.9, 0.030)
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.34, 0.8, 0.12
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.6, 0.05, (1.0, 0.6, 0.25)
    return m


