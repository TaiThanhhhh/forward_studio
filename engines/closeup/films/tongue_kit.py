"""Đồ nghề của phim `tongue` (lưỡi dính lan can): lan can phủ sương, cái lưỡi thè ra ép đúng vào ống thép, hơi thở, dáng đứng của bé gái.

Lan can chạy dọc trục x. Tâm ống RAIL, bán kính RR. Bé đứng phía +y, mặt quay về −y; máy quay đứng phía −y."""
import math

import belly_body as B
import belly_water as W
import body_kit as BK
import bpy
import figure as F
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
import world
from mathutils import Matrix, Vector
from moves import mood
from moves_core import _pose, STAND_Z
from props import col, grain, Kit

ease, path, st = B.ease, B.path, B.st
SIZE, HEAD = 0.68, 1.16                                                            # bé gái năm tuổi: cỡ người, đầu to theo tuổi (wardrobe kid)
RAIL, RR = Vector((0.0, -0.245, 0.868)), 0.019                                     # tay vịn thép 38 mm; cao độ được khớp lại theo miệng bé trong fit()
LILY = {"build": "kid", "skin": "#e2b598", "hair": "#4a2c1a", "hairdo": "long", "top": "puffer:#c8452f", "bottom": "joggers:#2b3550", "shoes": "boots:#5a4636", "hat": "beanie:#e0b23c", "gloves": "#2f6f73", "face": 11}
SAM = {"build": "kid", "skin": "#b9805e", "hair": "#1c130d", "hairdo": "short", "top": "parka:#2f6d8c", "bottom": "joggers:#2a2d33", "shoes": "boots:#3d342c", "gloves": "#a8372c", "face": 5}
MUM = {"build": "woman", "skin": "#dcae90", "hair": "#4a2c1a", "hairdo": "ponytail", "top": "parka:#56604a", "bottom": "jeans:#28344a", "shoes": "boots:#3a2c22", "scarf": "#b9853a", "gloves": "#6d3b2e", "face": 23}
PIV = Vector(F.J["head"])


def head_at(S, who, g, p, k=HEAD):
    """Điểm p của khuôn mặt lúc đứng gốc (toạ độ ictface) → thế giới; đầu trẻ em to hơn k lần quanh khớp đầu."""
    return S.bone(who, "head", g) @ (PIV + (Vector(p) - PIV) * k)


def cold_skin(S, who, *, fine=0.28, red=0.48):
    """Da trẻ em ở cỡ siêu cận: bớt ô da (mặc định nhìn gần thành da nứt), mũi và má ửng đỏ vì lạnh."""
    if S.ghost:
        return
    for m in [q for q in bpy.data.materials if q.name.startswith(f"{who}:skin") and q.node_tree]:
        nt = m.node_tree
        p = nt.nodes.get("Principled BSDF")
        if not p or not p.inputs["Base Color"].is_linked:
            continue
        for b in [n for n in nt.nodes if n.type == "BUMP"]:
            b.inputs["Distance"].default_value *= fine
        v, amt = R._coords(nt, kind="rest"), None
        for at, r in (((0, -0.212, 1.482), 0.017), ((0.046, -0.168, 1.474), 0.026), ((-0.046, -0.168, 1.474), 0.026)):
            d = nt.nodes.new("ShaderNodeVectorMath")
            d.operation, d.inputs[1].default_value = "DISTANCE", at
            nt.links.new(v, d.inputs[0])
            k = BK.math_(nt, "EXPONENT", BK.math_(nt, "MULTIPLY", BK.math_(nt, "POWER", BK.math_(nt, "DIVIDE", d.outputs["Value"], r), 2.0), -1.0))
            amt = k if amt is None else BK.math_(nt, "MAXIMUM", amt, k)
        amt = BK.math_(nt, "MULTIPLY", amt, BK.math_(nt, "MULTIPLY_ADD", R._noise(nt, v, 70, 4, 0.6), 0.8, 0.55))
        mx, old = nt.nodes.new("ShaderNodeMix"), p.inputs["Base Color"].links[0].from_socket
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        nt.links.new(BK.math_(nt, "MULTIPLY", amt, red, clamp=True), mx.inputs[0])
        nt.links.new(old, mx.inputs[6])
        mx.inputs[7].default_value = (1.0, 0.42, 0.40, 1)
        nt.links.new(mx.outputs[2], p.inputs["Base Color"])


def snug(S, who):
    """Mũ len ôm đầu: thân mũ phồng ra ngoài tóc, gấu mũ áp vào thân mũ, tóc nằm hẳn trong mũ (mặc định tóc dài dày hơn mũ, trồi ra khe hai bên)."""
    if S.ghost:
        return
    own = [o for o in bpy.data.objects if f"{who}:" in o.name]
    C = np.array((0.0, -0.080, 1.545))
    for hat in [o for o in own if o.type == "MESH" and ":beanie" in o.name and len(o.data.vertices) == 1920 and "snug" not in o]:
        rig = hat.parent
        co = np.array([v.co for v in hat.data.vertices])
        dome, cuff = co[:1536].reshape(24, 64, 3) - C, co[1536:].reshape(64, 6, 3) - C
        dome[..., :2] *= (1 + 0.085 * np.sin(np.pi * np.linspace(0, 1, 24)) ** 0.7)[:, None, None]
        rad, zs = np.hypot(dome[..., 0], dome[..., 1]), dome[..., 2]
        for j in range(64):
            out = dome[0, j, :2] / rad[0, j]
            for i, o in enumerate((0.0005, 0.0050, 0.0062, 0.0058, 0.0034, -0.0010)):
                cuff[j, i, :2] = out * (np.interp(cuff[j, i, 2], zs[:, j], rad[:, j]) + o)
        hat.data.vertices.foreach_set("co", np.concatenate([(dome + C).reshape(-1, 3), (cuff + C).reshape(-1, 3)]).astype(np.float32).ravel())
        hat.data.update()
        hat["snug"] = True
        full = np.linalg.norm(dome, axis=2)
        el, az = np.arcsin(np.clip(zs / full, -1, 1)), np.arctan2(dome[0, :, 0], -dome[0, :, 1]) % math.tau
        grid = np.linspace(-0.2, math.pi / 2, 60)
        order = np.argsort(az)
        tab = np.stack([np.interp(grid, el[:, j], full[:, j]) for j in order])
        for hair in [o for o in own if o.type == "CURVES" and o.parent == rig and ":hair" in o.name]:
            n = len(hair.data.points)
            q = np.empty(n * 3, np.float32)
            hair.data.attributes["position"].data.foreach_get("vector", q)
            q = q.reshape(-1, 3) - C
            r3 = np.maximum(np.linalg.norm(q, axis=1), 1e-6)
            a_ = np.arctan2(q[:, 0], -q[:, 1]) % math.tau
            col = np.searchsorted(az[order], a_) % 64
            low, wide = zs[0][order][col], rad[0][order][col]
            row = np.clip(np.interp(np.arcsin(np.clip(q[:, 2] / r3, -1, 1)), grid, np.arange(60)), 0, 59).round().astype(int)
            inside = q[:, 2] > low
            q *= np.where(inside, np.minimum(1, (tab[col, row] - 0.0045) / r3), 1.0)[:, None]
            flat = np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-6)                    # dưới gấu mũ: tóc xoè ra từ từ
            q[:, :2] *= np.where(inside, 1.0, np.minimum(1, (wide - 0.0045 + 0.45 * (low - q[:, 2])) / flat))[:, None]
            hair.data.attributes["position"].data.foreach_set("vector", (q + C).astype(np.float32).ravel())
            hair.data.update_tag()


# ================================================================ dáng của bé
def leaning(k=1.0, look=(0, -0.62, 0.72), **more):
    """Bé đứng chồm về phía lan can: hông lùi, lưng gập, cổ vươn ra."""
    s = _pose((0, 0.10 * k, STAND_Z - 0.012 * k), (13 * k, 0, 0), (10 * k, 0, 0), (9 * k, 0, 0), feet={"R": (-0.10, 0.02, 7, 0), "L": (0.10, -0.03, -7, 0)}, look=look, splay=(5, 5))
    return {**s, **more}


def cold(seed=3, k=0.5):
    return moves.idle("cold", seed, arms=False, shift=False, look=False, k=k)


def mouth_of(pose, drive=None, size=SIZE):
    """Chỗ của miệng khi người đứng ở gốc toạ độ: để đặt lan can đúng tầm, không gõ tay."""
    man = world.Pose(None, pose, [], 9999, seed=7, drive=drive or {}, root=lambda _g: Matrix.Scale(size, 4))
    m = man.root(0) @ man.solve(0)["head"]
    return m @ (PIV + (Vector((0, -0.186, 1.440)) - PIV) * HEAD), m.to_3x3().normalized()


def on_rail(m, side, x, C, *, r=RR, size=SIZE, turn=0.0, lift=None, curl=0.80, w=None, skin=0.017):
    """Bàn tay đeo găng đặt trên tay vịn tại hoành độ x: lòng bàn tay úp, ngón quặp ra trước. lift(khung) = nhấc lên (m)."""
    up = r + (skin - 0.030) * size
    fn = lambda g: Vector((x, C.y, C.z + up + (lift(g) if lift else 0.0)))  # noqa: E731
    s = -1 if side == "R" else 1
    return m.but(side, **moves.hand_on(fn, side, root=m["root"], body=m.pose, had=(-s * math.sin(turn), -math.cos(turn), -0.10), hap=(0, 0.08, -1), curl=curl, w=w, down=(0, 0.3, -1), out=0.7))


# ================================================================ sương giá, băng
def rime_mat(name="rime_needles"):
    """Kim sương: trắng, hơi trong, lấp lánh."""
    def make(n):
        m, _nt, p = R._nodes(n)
        p.inputs["Base Color"].default_value = (0.86, 0.92, 0.98, 1)
        p.inputs["Roughness"].default_value, p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = 0.22, 0.35, 1.31
        p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.4, 0.001
        return m
    return Q.mat(name, make)


def needles(name, at, out, long, mat, *, wide=0.16, seed=1, lean=0.5):
    """Rất nhiều kim sương trong một lưới: at, out = (n, 3), long = (n,). Mỗi kim là một tháp ba cạnh nhọn đầu."""
    rnd, n = np.random.RandomState(seed), len(at)
    d = out + rnd.normal(0, lean, (n, 3)) * 0.6
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    a = np.cross(d, rnd.normal(size=(n, 3)))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b, w = np.cross(d, a), (long * wide)[:, None]
    co = np.stack([at - d * long[:, None] * 0.12 + a * w, at - d * long[:, None] * 0.12 - a * w * 0.5 + b * w * 0.8, at - d * long[:, None] * 0.12 - a * w * 0.5 - b * w * 0.8,
                   at + d * long[:, None]], 1).reshape(-1, 3)
    f = (np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3)])[None] + np.arange(n)[:, None, None] * 4).reshape(-1, 3)
    ob = P.put(name, P.quads(name, co, f, mat, smooth=False))
    ob.visible_shadow = False
    return ob


def steel_mat(name="rail_steel", frost=0.55, bare=None):
    """Thép mạ kẽm phủ sương: mặt trên trắng đục, chỗ ít sương lộ thép xám. bare = (tâm x, nửa rộng) chỗ đã bị chùi sạch."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        big, fine = R._noise(nt, v, 38, 5, 0.6), R._noise(nt, v, 520, 6, 0.7)
        amt = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", sep.outputs["Z"], 0.35), BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", big, 0.9), BK.math_(nt, "MULTIPLY", fine, 0.55)))
        k = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", amt, 1.10 - 0.75 * frost), 2.8, clamp=True)
        if bare:
            sx = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(v, sx.inputs[0])
            far = BK.math_(nt, "DIVIDE", BK.math_(nt, "ABSOLUTE", BK.math_(nt, "SUBTRACT", sx.outputs["X"], bare[0])), bare[1])
            k = BK.math_(nt, "MULTIPLY", k, BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", BK.math_(nt, "ADD", far, BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", R._noise(nt, v, 75, 5, 0.65), 0.5), 3.4), BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", fine, 0.5), 1.1))), 0.95), 1.7, clamp=True), clamp=True)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(k, mix.inputs[0])
        nt.links.new(R._ramp(nt, big, [(0.3, (0.20, 0.215, 0.23)), (0.7, (0.36, 0.375, 0.39))]), mix.inputs[6])
        mix.inputs[7].default_value = (0.80, 0.86, 0.93, 1)
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
        nt.links.new(BK.math_(nt, "SUBTRACT", 0.95, BK.math_(nt, "MULTIPLY", k, 0.95)), p.inputs["Metallic"])
        nt.links.new(BK.math_(nt, "MULTIPLY_ADD", k, 0.45, 0.30), p.inputs["Roughness"])
        R._bump(nt, p, BK.math_(nt, "MULTIPLY", fine, k), 0.8, 0.0012)
        return m
    return Q.mat(name, make)


def railing(S, C=None, *, x0=-1.9, x1=1.9, frost=0.6, clear=None, snow=True, fuzz=1.0, r=RR, name="railing"):
    """Lan can thép: tay vịn tròn, thanh giữa, cột có đế bắt bu lông, sương muối mọc tua tủa. clear = (x, nửa rộng) chỗ sương đã tan."""
    C = Vector(C or RAIL)
    m, k = steel_mat(f"{name}_steel", frost, clear), Kit()
    xs = np.linspace(x0, x1, 90)
    k.tube([(x, C.y, C.z) for x in xs], r, m, n=40)
    for z in (0.34, 0.60):
        k.tube([(x0, C.y, C.z * z), (x1, C.y, C.z * z)], r * 0.62, m, n=16)
    posts = np.arange(x0 + 0.02, x1, (x1 - x0 - 0.04) / 3 - 1e-6)
    for x in posts:
        k.tube([(x, C.y, -0.06), (x, C.y, C.z - r * 0.4)], r * 0.92, m, n=20)
        k.lathe([(0, 0.012), (0.052, 0.012), (0.056, 0.008), (0.056, -0.05)], m, (x, C.y, 0.0), n=28)
        k.ball((x, C.y, C.z - r * 0.85), r * 1.16, m, 18, (1.1, 1.0, 0.75))
    k.ob(name)
    rnd = np.random.RandomState(4)
    n = int(26000 * fuzz)
    x, a = np.concatenate([rnd.uniform(x0, x1, n // 3), rnd.normal(0, 0.16, n - n // 3)]), rnd.normal(0, 1.15, n)
    x = np.clip(x, x0, x1)
    out = np.stack([0 * x, np.sin(a), np.cos(a)], 1)
    clump = P.fbm(x * 46 + 200, a * 3.0 + 40, 3, 4)
    long = 0.0034 * np.clip(clump * 2.2 - 0.45, 0.10, 1.5) * rnd.uniform(0.5, 1.2, n) * np.clip(1.15 - 0.33 * np.abs(a), 0.15, 1) * frost / 0.6
    if clear:
        far = np.abs(x - clear[0]) / clear[1] + 2.6 * (P.fbm(x * 75 + 90, a * 1.7 + 30, 8, 5) - 0.5)   # mép tan lởm chởm từng mảng, kim ngắn dần
        long *= np.clip((far - 0.95) * 1.1, 0, 1)
    ok = long > 0.0003
    needles(f"{name}_rime", (np.array(C) + out * r + np.stack([x, 0 * x, 0 * x], 1))[ok], out[ok], long[ok], rime_mat(), seed=6)
    if snow:                                                                       # tuyết đọng từng ụ nhỏ trên thanh giữa và chân cột
        white = grain(f"{name}_snow", (0.62, 0.68, 0.76), (0.90, 0.93, 0.97), scale=60, bump=0.35, dist=0.002, rough=0.82)
        s = Kit()
        for z in (0.34, 0.60):
            u = np.linspace(x0, x1, 260)
            h = np.clip(P.fbm(u * 3.1, u * 0 + z * 9, 7, 4) - 0.36, 0, 1) * 0.062
            for i in range(len(u) - 1):
                if h[i] > 0.004:
                    s.ball((u[i], C.y, C.z * z + r * 0.5 + h[i] * 0.42), 0.0125, white, 10, (1.0, 0.95, h[i] / 0.0125 * 0.75))
        for x in posts:
            s.ball((x, C.y, 0.0), 0.12, white, 20, (1.0, 0.9, 0.30))
        s.ob(f"{name}_snowcaps")
    return C


def thaw(S, C, half, amount, *, r=RR, name="thaw", n=90, seed=21):
    """Chỗ sương vừa tan: màng nước mỏng loang lổ trên thép và giọt đọng dọc mép. amount(khung) 0..1."""
    nu, nv = 120, 60
    X, V = np.meshgrid(np.linspace(-1.5, 1.5, nu), np.linspace(-1.9, 1.75, nv), indexing="ij")
    lump = 0.9 - np.abs(X) - 1.5 * (P.fbm(X * half * 75 + 90, V * 1.7 + 30, 8, 5) - 0.5)
    wave = P.fbm(X * 5 + 11, V * 3 + 7, 3, 4)
    lump = np.minimum(lump, np.minimum((1.42 - np.abs(X)) * 3, np.minimum(V + 1.75, 1.60 - V) * 2))   # hết tấm lưới thì nước phải hết trước

    def film(g):
        h = np.clip(lump * 1.6, 0, 1) ** 0.6 * (0.00052 + 0.00050 * wave) * amount(g) - 0.00040   # ngoài chỗ tan: chìm dưới mặt thép
        rad = r + 0.00030 + h
        return np.stack([C.x + X * half, C.y + rad * np.sin(V), C.z + rad * np.cos(V)], -1).reshape(-1, 3)
    W.calm_water(W.morph(S, f"{name}_film", film, W.grid_faces(nu, nv), W.surface(S, f"{name}_water", (0.96, 0.99, 1.0), ripple=0.05, scale=120, rate=0.5)))
    rnd = np.random.RandomState(seed)
    x, a = rnd.choice((-1, 1), n) * half * rnd.normal(0.95, 0.24, n), rnd.uniform(-1.7, 1.6, n)
    size, late = rnd.uniform(0.0003, 0.0011, n) * rnd.uniform(0.6, 1.2, n), rnd.uniform(0, 0.6, n)
    at = np.stack([C.x + x, C.y + (r + 0.0002) * np.sin(a), C.z + (r + 0.0002) * np.cos(a)], 1)
    W.beads(S, f"{name}_beads", lambda g: (at, size * np.clip((amount(g) - late) / 0.4, 0, 1) + 1e-7), W.drop_mat(f"{name}_drop"), sub=3)


# ================================================================ cái lưỡi
def tongue_mat(name="tongue_live", grow=1.0):
    """Mặt lưỡi: gai chỉ li ti trắng hồng, nấm vị giác đỏ, rãnh giữa, ướt bóng. Đọc `tg` = (dọc, ngang, mặt trên 0..1) tính bằng mm."""
    def make(n):
        m, nt, p = R._nodes(n)
        at, sep = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeSeparateXYZ")
        at.attribute_name = "tg"
        nt.links.new(at.outputs["Vector"], sep.inputs[0])
        v = at.outputs["Vector"]

        def cells(scale, feature="F1"):
            q = nt.nodes.new("ShaderNodeTexVoronoi")
            q.voronoi_dimensions, q.feature, q.inputs["Scale"].default_value = "2D", feature, scale
            nt.links.new(v, q.inputs["Vector"])
            return q.outputs["Distance"]
        fil, fun = cells(1.9 / grow), cells(0.30 / grow)                            # gai chỉ cách nhau ~0,5 mm; nấm ~3 mm
        top = sep.outputs["Z"]
        coat = BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 0.62, fil), 1.5, clamp=True), BK.math_(nt, "MULTIPLY", top, 0.62))
        red = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 0.20, fun), 9.0, clamp=True)
        blot = R._noise(nt, v, 0.16, 4, 0.6)
        base = R._ramp(nt, blot, [(0.32, (0.50, 0.125, 0.120)), (0.68, (0.66, 0.215, 0.190))])
        a, b = nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
        a.data_type = b.data_type = "RGBA"
        nt.links.new(coat, a.inputs[0])
        nt.links.new(base, a.inputs[6])
        a.inputs[7].default_value = (0.80, 0.50, 0.45, 1)
        nt.links.new(BK.math_(nt, "MULTIPLY", red, BK.math_(nt, "MULTIPLY", top, 0.75)), b.inputs[0])
        nt.links.new(a.outputs[2], b.inputs[6])
        b.inputs[7].default_value = (0.62, 0.070, 0.070, 1)
        nt.links.new(b.outputs[2], p.inputs["Base Color"])
        h = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 0.6, fil), top), BK.math_(nt, "MULTIPLY", red, 0.9))
        R._bump(nt, p, h, 0.55, 0.00035 * grow)
        p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.42, 0.75, 0.10
        p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.55, 0.004, (1.0, 0.25, 0.15)
        return m
    return Q.mat(name, make)


NU, NV = 84, 72


def _tongue_co(line, C, k=0.79, r=RR, wide=1.0):
    """Lưới lưỡi quanh đường giữa `line` (n, 3) từ trong miệng ra đầu lưỡi; phần chạm ống bị ép dẹt đúng theo mặt ống."""
    p = np.asarray(line, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    ln = far[-1]
    u = np.sin(np.linspace(0, math.pi / 2, NU)) * ln                                # dày dần về đầu lưỡi cho tròn
    p = np.stack([np.interp(u, far, p[:, i]) for i in range(3)], 1)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    side = np.array([1.0, 0, 0]) - t * t[:, :1]
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, t)
    up *= np.sign(up[:, 2].mean() or 1)
    end = np.clip((ln - u) / (0.0150 * k), 0, 1)
    tip = np.sqrt(np.clip(1 - (1 - end) ** 2, 0, 1))                               # đầu lưỡi tròn
    body = (0.0170 - 0.0035 * np.clip((ln - u) / (0.045 * k), 0, 1)) * k * wide          # ngang môi thì hẹp lại để lọt khoé miệng
    w, h = body * tip, 0.0062 * k * (0.55 + 0.45 * np.clip((ln - u) / (0.030 * k), 0, 1)) * np.sqrt(np.clip(1 - (1 - np.clip((ln - u) / (0.0055 * k), 0, 1)) ** 2, 0, 1))
    a = np.linspace(0, math.tau, NV, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    sx, sz = np.sign(c) * np.abs(c) ** 0.86, np.sign(s) * np.abs(s) ** 0.92
    z = h[:, None] * sz[None] * np.where(s > 0, 1.0, 1.15)
    groove = 0.0016 * k * np.exp(-(sx / 0.13) ** 2) * (s > 0)                      # rãnh giữa ở mặt trên
    z = z - groove[None] * tip[:, None] ** 2 + 0.0010 * k * (np.abs(sx) ** 2.0)[None] * (s > 0) * tip[:, None]
    q = p[:, None] + side[:, None] * (w[:, None] * sx[None])[..., None] + up[:, None] * z[..., None]
    if C is not None:                                                              # ép vào ống: đẩy ra đúng mặt ống, chừa màng nước 0,2 mm
        d = q[..., 1:] - np.array(C)[None, None, 1:]
        n = np.linalg.norm(d, axis=-1)
        lim = r + 0.0002
        push = np.where(n < lim, lim / np.maximum(n, 1e-6), 1.0)
        q = q.copy()
        q[..., 1:] = np.array(C)[None, None, 1:] + d * push[..., None]
    return q.reshape(-1, 3)


def _bend(pts, n=60):
    """Đường mềm qua các mốc."""
    p = np.array([tuple(q) for q in pts], float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    fs = [Q.pchip(s, p[:, i]) for i in range(3)]
    x = np.linspace(0, s[-1], n)
    return np.stack([f(x) for f in fs], 1)


def tongue(S, who, tip, C, *, r=RR, name="tongue_out", mat=None, sag=0.0, wide=1.0, droop=None):
    """Lưỡi thè ra: gốc bám theo miệng của `who`, đầu lưỡi ở tip(khung) (thế giới). Đầu ngập vào ống bao nhiêu thì bẹt ra bấy nhiêu; kéo dài thì thon lại."""
    base = {}

    def co(g):
        a, b, c = (np.array(head_at(S, who, g, q)) for q in ((0, -0.128, 1.428), (0, -0.162, 1.4335), (0, -0.192, 1.4320)))
        e = np.array(tip(g))
        mid = (c + e) / 2 + np.array((0, 0, -(droop(g) if droop else sag)))
        ln = np.linalg.norm(e - c)
        far = base.setdefault("ln", max(ln, 0.012))
        thin = min(1.12, max(0.80, math.sqrt(far / max(ln, 1e-4)))) if ln > far else 1.0
        return _tongue_co(_bend([a, b, c, mid, e]), C, r=r, wide=wide * thin)
    faces = W.grid_faces(NU, NV, True)
    ob = W.morph(S, name, co, faces, mat or tongue_mat(), shadow=True)
    u, a = np.meshgrid(np.sin(np.linspace(0, math.pi / 2, NU)) * 62, np.linspace(0, math.tau, NV, endpoint=False), indexing="ij")
    tg = np.stack([u, np.cos(a) * 17, np.clip(np.sin(a) * 1.5 + 0.35 + 0.9 * (u / 62) ** 8, 0, 1)], -1)
    ob.data.attributes.new("tg", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", tg.astype(np.float32).ravel())
    return ob


def skirt(S, C, x=0.0, phi=38.0, amount=None, *, half=0.0135, r=RR, name="ice_collar", clear=None):
    """Viền băng quanh chỗ lưỡi chạm ống: băng trắng xù xì thành vành bầu dục; clear(khung) 0..1 = tan thành nước trong."""
    n, m = 96, 14
    a, v = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(0, 1, m), indexing="ij")
    rough = P.fbm(np.cos(a) * 5 + 3, np.sin(a) * 5 + v * 4, 5, 5) - 0.5
    ph = math.radians(phi)

    def co(g):
        k, wet = (amount(g) if amount else 1.0), (clear(g) if clear else 0.0)
        ring = 0.80 + (0.50 + 0.65 * rough * (1 - wet)) * v * k
        high = (0.0024 * (1 - v) ** 0.7 * (1 + 1.6 * rough * (1 - wet)) + 0.00015) * k * (1 - 0.35 * wet) * np.where(v > 0.985, 0, 1)
        X, along = x + half * ring * np.cos(a), 0.0068 * ring * np.sin(a)
        t = ph + along / r
        rad = r + np.maximum(high, 0.0)
        return np.stack([X, C.y + rad * np.cos(t), C.z + rad * np.sin(t)], -1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m - 1), indexing="ij"))
    f = np.stack([i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1], 1)
    return W.morph(S, name, co, f, ice_mat(S, f"{name}_mat", clear))


def ice_mat(S, name="ice", clear=None, *, scale=420.0, dist=0.0006, deep=0.55):
    """Băng nước bọt: trắng đục có vân và bọt khí; clear(khung) → 1 thì trong veo như nước."""
    m, nt, out = W._new(name)
    v = R._coords(nt)
    gl, wh, tl, a, b = (nt.nodes.new(q) for q in ("ShaderNodeBsdfGlass", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    gl.inputs["IOR"].default_value, gl.inputs["Color"].default_value = 1.31, (0.93, 0.98, 1.0, 1)
    wh.inputs[0].default_value = tl.inputs[0].default_value = (0.86, 0.93, 0.98, 1)
    a.inputs[0].default_value = 0.45
    nt.links.new(wh.outputs[0], a.inputs[1])
    nt.links.new(tl.outputs[0], a.inputs[2])
    fine, big = R._noise(nt, v, scale, 6, 0.7), R._noise(nt, v, scale * 0.25, 4, 0.6)
    vein = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", fine, 0.7), BK.math_(nt, "MULTIPLY", big, 0.6)), 0.62 - deep * 0.45), 2.6, clamp=True)
    solid = BK.math_(nt, "SUBTRACT", 1.0, W._clock(S, nt, clear)) if clear else 1.0
    nt.links.new(BK.math_(nt, "MULTIPLY", vein, solid, clamp=True), b.inputs[0])
    nt.links.new(BK.math_(nt, "MULTIPLY", solid, 0.18), gl.inputs["Roughness"])
    nt.links.new(gl.outputs[0], b.inputs[1])
    nt.links.new(a.outputs[0], b.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = dist
    nt.links.new(fine, bp.inputs["Height"])
    nt.links.new(BK.math_(nt, "MULTIPLY", solid, 0.6), bp.inputs["Strength"])
    for q in (gl, wh):
        nt.links.new(bp.outputs[0], q.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    m["own"] = True
    return m


# ================================================================ hơi thở
def _puff_mat(S, name, clock, fade, strength):
    m, nt, out = W._new(name)
    uv, sub, ln = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeVectorMath")
    sub.operation, ln.operation = "SUBTRACT", "LENGTH"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(uv.outputs["Generated"], sub.inputs[0])
    flat = nt.nodes.new("ShaderNodeVectorMath")
    flat.operation, flat.inputs[1].default_value = "MULTIPLY", (1, 1, 0)
    nt.links.new(sub.outputs[0], flat.inputs[0])
    nt.links.new(flat.outputs[0], ln.inputs[0])
    n = W._noise4(nt, uv.outputs["Generated"], W._clock(S, nt, clock), 3.4, 5, 0.58)
    ball = BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "MULTIPLY", ln.outputs["Value"], 2.05), clamp=True)
    dens = BK.math_(nt, "MULTIPLY", BK.math_(nt, "POWER", ball, 1.25), BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", n, 0.36), 3.2, clamp=True))
    tr, em, mx = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
    em.inputs[0].default_value, em.inputs[1].default_value = (0.86, 0.92, 1.0, 1), 0.85
    nt.links.new(BK.math_(nt, "MULTIPLY", dens, BK.math_(nt, "MULTIPLY", W._clock(S, nt, fade), strength), clamp=True), mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    m["own"] = True
    return m


def breath(S, frm, to, starts, *, dur=34, strength=0.5, size=(0.030, 0.13), n=4, name="breath"):
    """Hơi thở trời lạnh: mỗi lần thở ra là mấy cụm sương xoè dần rồi tan. frm(khung) = miệng, to = độ dời (m) khi sắp tan; starts = khung bắt đầu thở ra."""
    eye, to = BK.eye(S), Vector(to)
    for i, f0 in enumerate(starts):
        if f0 > S.film[-1] or f0 + dur + 3 * n < S.film[0]:
            continue
        for j in range(n):
            a = f0 + 2.6 * j
            age = lambda g, a=a: min(1.0, max(0.0, (g - a) / dur))  # noqa: E731
            m = _puff_mat(S, f"{name}{i}_{j}", lambda g, j=j, i=i: 5.0 * i + 1.7 * j + g * 0.018, lambda g, age=age: st(age(g) / 0.14) * (1 - st((age(g) - 0.30) / 0.70)) if 0 < age(g) < 1 else 0.0, strength)
            ob = P.put(f"{name}{i}_{j}", P.quads(f"{name}{i}_{j}", np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], float), np.array([(0, 1, 2, 3)]), m))
            ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
            swirl = Vector((math.sin(j * 2.1 + i), 0.25 * math.cos(j * 1.3), 0.45 * math.cos(j * 2.7 + i)))
            src = Vector(frm(a))

            def fn(g, age=age, src=src, swirl=swirl, j=j):
                u = age(g)
                if not 0 < u < 1:
                    return Matrix.Translation((0, 0, -50)) @ Matrix.Scale(1e-4, 4)
                go = 1 - (1 - u) ** 2.2                                             # phụt nhanh rồi chậm lại
                p = src + to * go * (0.75 + 0.12 * j) + swirl * 0.030 * go + Vector((0, 0, 0.05 * u * u))
                e = eye(g) or p + Vector((0, -1, 0))
                r = size[0] + (size[1] - size[0]) * go
                return Matrix.Translation(p) @ (e - p).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(0.9 * j + 0.3 * u, 4, "Z") @ Matrix.Scale(r, 4)
            S.move(ob, fn, scale=True)


# ================================================================ sân tuyết
def yard(S, time="golden", C=None, *, clear=None, frost=0.6, people=True, fall=True, fuzz=1.0, stall=True):
    """Công viên phủ tuyết có lan can ở trước mặt; tuyết chỉ rơi phía sau để không hạt nào đè ống kính."""
    places.snowy_park(S, time, stall=stall, people=people, falling=False)
    C = railing(S, C, clear=clear, frost=frost, fuzz=fuzz)
    if fall:
        P.snow(S, (7, 5, 6), 420, 0.75, (0, 3.6, 2.6), 0.0055, 2)
    return C


_ = (bpy, mood, col)
