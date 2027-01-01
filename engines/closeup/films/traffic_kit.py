"""Đồ nghề của phim kẹt xe ma: mô hình sóng phanh, xa lộ nhiều giờ trong ngày, buồng lái, người lái. Sân khấu ở traffic.py, traffic_ring.py, traffic_far.py."""
import math
from functools import lru_cache

import bpy
import inside
import moves
import numpy as np
import places
import places_out
import props as Q
import rig as R
from mathutils import Matrix, Vector

TAU, GAP, V0, DAN, FPS = 1.30, 7.0, 14.0, 8, 30.0
LANES = {"A": (14.0, 0.0), "B": (10.4, 0.45), "C": (17.6, 0.90)}                   # làn → (x, trễ giây so với làn của Daniel)
Y0 = 100.0                                                                         # chỗ Daniel dừng hẳn, trên toạ độ của places.highway
#        tốc độ thấp nhất, sức ghì m/s², đứng yên mấy giây
WAVE = ((10.4, 3.4, 0.6), (7.6, 4.6, 0.7), (5.4, 5.2, 0.8), (3.0, 5.7, 0.9), (1.0, 6.0, 1.2), (0, 6.4, 4.5), (0, 6.6, 7.0), (0, 6.8, 9.0), (0, 6.8, 11.0))
DANIEL = {"build": "man", "skin": "#c58f6c", "hair": "#2b1c13", "top": "shirt_rolled:#a4bdd8", "bottom": "trousers:#2c2f36", "shoes": "sneakers:#d9d6cf"}
LENA = {"build": "woman", "skin": "#e0ac8a", "hair": "#6b3a1e", "hairdo": "bob", "top": "sweater:#b5533c", "bottom": "jeans", "shoes": "sneakers:#e9e6df"}


def under(v, x):
    """Diện tích dưới đường cong (quãng đường từ tốc độ)."""
    v, x = np.asarray(v, float), np.asarray(x, float)
    return float(((v[1:] + v[:-1]) / 2 * np.diff(x)).sum())


def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


ease = moves.st5


# ================================================================ mô hình dòng xe
@lru_cache(None)
def profile(i):
    """Tốc độ và quãng đường của xe i theo giây s kể từ lúc nó bắt đầu phanh: s, v, x (x = 0 tại s = 0)."""
    low, hard, hold = WAVE[min(i, len(WAVE) - 1)]
    dt, s = 1 / 120, np.arange(-12, 60, 1 / 120)
    down = np.clip(V0 - hard * np.maximum(s, 0), low, V0)
    t1 = (V0 - low) / hard + hold
    v = np.where(s < t1, down, np.minimum(V0, low + 1.9 * (s - t1)))
    w = np.hanning(41)
    v = np.convolve(np.pad(v, 20, mode="edge"), w / w.sum(), "valid")
    x = np.cumsum(v) * dt
    return s, v, x - np.interp(0, s, x), np.gradient(v, dt)


def flow(i, t):
    """(vị trí, tốc độ, gia tốc) của xe i trên làn A lúc t giây (t = 0: xe 0 chạm phanh). Xe 1 bám sát quá nên gần hơn mẫu 10,5 m."""
    s, v, x, a = profile(i)
    u = t - i * TAU
    if u < s[0]:
        p = x[0] + V0 * (u - s[0])
    else:
        p = float(np.interp(u, s, x))
    return p - i * GAP + (10.5 if i else 0.0), float(np.interp(u, s, v)), float(np.interp(u, s, a))


STOP = flow(DAN, DAN * TAU + 8)[0]                                                 # Daniel đứng ở đây


class Cars:
    """Nguồn xe chung: lớp con cho `at(làn, xe, khung) → (chỗ, tốc độ, gia tốc)`; hướng, độ chúi, đèn phanh, đồng hồ dùng chung."""
    spans, RED = ((0, 0.0, 1.0),), 7.5

    def clock(self, g):
        """khung phim → giây của mô hình. spans = [(khung phim, giây, nhịp)]; cắt cảnh thì nhảy."""
        row = [r for r in self.spans if r[0] <= g + 0.01]
        f0, t0, rate = row[-1] if row else self.spans[0]
        return t0 + (g - f0) / FPS * rate

    def heading(self, lane, i, g):
        return 180.0

    def dist(self, lane, i, g):
        return self.at(lane, i, g)[0].y

    def lift(self, lane, i, g):
        """Mặt đường nhô lên bao nhiêu và dốc bao nhiêu độ dưới xe (C13)."""
        return 0.0, 0.0

    def matrix(self, lane, i, g):
        z, slope = self.lift(lane, i, g)
        return Matrix.Translation(self.at(lane, i, g)[0] + Vector((0, 0, z))) @ Matrix.Rotation(math.radians(self.heading(lane, i, g)), 4, "Z") @ Matrix.Rotation(math.radians(slope), 4, "X")

    def dip(self, lane, i, g):
        """Mũi xe chúi khi phanh, ngóc khi tăng tốc (độ)."""
        return -0.27 * self.at(lane, i, g - 2)[2]

    def body(self, lane, i, g):
        return self.matrix(lane, i, g) @ pitch(self.dip(lane, i, g))

    def lamp(self, lane, i, g):
        _p, v, a = self.at(lane, i, g)
        return self.RED if a < -0.6 or v < 0.2 else 0.5


class Road(Cars):
    """Đồng hồ của một cảnh: clock(khung phim) → giây của mô hình. rows = [(khung phim, giây)], đi đều giữa hai mốc; cắt cảnh thì nhảy."""

    def __init__(self, S, spans, ref=STOP, y0=Y0):
        self.S, self.spans, self.ref, self.y0 = S, spans, ref, y0

    def at(self, lane, i, g):
        x, late = LANES[lane]
        p, v, a = flow(i, self.clock(g) - late)
        return Vector((x, p - self.ref + self.y0 - GAP / TAU * late, 0)), v, a


def pitch(deg):
    return Matrix.Translation((0, 0, 0.5)) @ Matrix.Rotation(math.radians(deg), 4, "X") @ Matrix.Translation((0, 0, -0.5))


TINT = ("white", "silver", "blue", "gray", "red", "black", "white", "teal", "silver", "beige", "orange", "gray")


def kind_of(lane, i):
    return ("suv", "sedan", "hatch", "suv", "sedan", "hatch", "suv")[(i * 3 + ord(lane)) % 7]


def fleet(S, road, *, skip=(), span=(-75, 210), near=34.0, first=0, last=26, lanes="ABC", people=1):
    """Mọi xe trên ba làn trong khoảng `span` quanh chỗ Daniel dừng. Gần thì xe đủ bánh lăn, người lái; xa thì lưới gộp."""
    out = {}
    for lane in lanes:
        for i in range(first, last):
            if (lane, i) in skip:
                continue
            ys = [road.at(lane, i, g)[0].y - road.y0 for g in (S.film[0], S.film[len(S.film) // 2], S.film[-1])]
            if max(ys) < span[0] or min(ys) > span[1]:
                continue
            tint, kind, name = TINT[(i * 5 + ord(lane) * 2) % len(TINT)], kind_of(lane, i), f"{lane}{i}"
            if min(abs(y) for y in ys) < near:
                out[lane, i] = real_car(S, road, lane, i, tint, kind, people)
                continue
            ob = Q.car_far(tint, kind, name=f"far{name}")
            red = own_red(f"tail{name}")
            for q in ob.material_slots:
                if q.material and "|tail_" in q.material.name:
                    q.material = red
            S.value(Q.glow(red), "default_value", lambda g, lane=lane, i=i: road.lamp(lane, i, g))
            S.move(ob, lambda g, lane=lane, i=i: road.body(lane, i, g))
    return out


def own_red(name):
    m = Q.mat(name, lambda n: R.solid(n, (0.42, 0.010, 0.006), rough=0.2, coat=1.0, glow=0.5))
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.035, 0.012, 1)
    m.cycles.emission_sampling = "NONE"
    return m


def real_car(S, road, lane, i, tint, kind, people=1):
    c = Q.car(tint, kind, people=people, name=f"car{lane}{i}")
    c.drive(S, lambda g: (0, 0, 0, road.dist(lane, i, g)), lambda g: road.lamp(lane, i, g))
    c.root.animation_data_clear()
    S.move(c.root, lambda g: road.matrix(lane, i, g))
    S.move(c.body, lambda g: pitch(road.dip(lane, i, g)))
    return c


# ================================================================ nơi chốn: cùng một xa lộ, nhiều giờ trong ngày
LIGHT = {
    "gold": ({}, (5.0, (1.0, 0.60, 0.30), 1.0)),
    "haze": ({"nishita": 0.085, "air": (0.82, 0.55, 0.42), "sunny": (2.6, 1.35, 0.62), "clouds": 0.55}, (3.6, (1.0, 0.52, 0.26), 2.0)),
    "dusk": ({"stops": [(0.0, (0.46, 0.20, 0.13)), (0.10, (0.24, 0.145, 0.19)), (0.35, (0.055, 0.075, 0.17)), (1.0, (0.018, 0.030, 0.085))], "air": (0.30, 0.165, 0.17), "sunny": (1.25, 0.46, 0.20), "clouds": 0.5,
              "lit": (0.62, 0.27, 0.20), "shade": (0.085, 0.080, 0.14)}, (0.35, (1.0, 0.45, 0.25), 4.0)),
    "blue": ({"stops": [(0.0, (0.22, 0.17, 0.21)), (0.12, (0.10, 0.12, 0.21)), (0.4, (0.035, 0.060, 0.15)), (1.0, (0.012, 0.024, 0.075))], "air": (0.13, 0.13, 0.20), "sunny": (0.50, 0.27, 0.22), "clouds": 0.45,
              "lit": (0.24, 0.18, 0.22), "shade": (0.050, 0.060, 0.11)}, (0.10, (0.7, 0.75, 1.0), 6.0)),
    "snow": ({"nishita": 0.09, "air": (0.60, 0.66, 0.78), "sunny": (1.3, 1.05, 0.85), "clouds": 0.8, "lit": (0.95, 0.92, 0.92), "shade": (0.45, 0.50, 0.60)}, (1.7, (1.0, 0.80, 0.62), 3.0), (-28, 16)),
    "coast": ({"nishita": 0.12, "air": (0.60, 0.72, 0.84), "sunny": (1.7, 1.45, 1.1), "clouds": 0.4, "lit": (1.35, 1.25, 1.12)}, (4.8, (1.0, 0.86, 0.68), 0.8), (-52, 34)),
    "night": ({"stops": [(0.0, (0.085, 0.062, 0.085)), (0.10, (0.036, 0.034, 0.066)), (0.4, (0.010, 0.013, 0.032)), (1.0, (0.003, 0.005, 0.015))], "air": (0.050, 0.042, 0.062), "sunny": (0.08, 0.06, 0.07), "clouds": 0.0, "stars": 0.25},
              (0.06, (0.6, 0.7, 1.0), 6.0), (-28, 30)),
}


def highway(S, light="gold", back=True, wild=None, **kw):
    """places.highway với giờ khác trong ngày; xe của ta do `fleet` đặt. back = có dòng xe thoáng ở chiều kia."""
    sky, (power, color, size), *sun = LIGHT[light]
    real = places_out.dome, places_out.sunlight, places_out.trees
    places_out.dome = lambda s, **k: real[0](s, **{**k, **sky})
    places_out.sunlight = lambda sun, *_a: real[1](sun, power, color, size)
    if wild:                                                                       # wild(tên, chỗ, loại) → (chỗ, loại, mùa) cho hàng cây ven đường
        places_out.trees = lambda s, name, spots, kind="oak", **k: (lambda q: real[2](s, name, q[0], q[1], q[2], variants=1) if q[0] else None)(wild(name, spots, kind))
    try:
        p = places.highway(S, cars=False, sun=sun[0] if sun else (-24, 9) if light == "gold" else (-24, 6), **kw)
    finally:
        places_out.dome, places_out.sunlight, places_out.trees = real
    if back:
        places.traffic(S, [(3.6, -1, 25.0, 48.0), (0.0, -1, 27.5, 57.0)], "back", span=(-40, 330), seed=5)
        places.haze(S)
    return p


# ================================================================ buồng lái: xe gầm cao điện, dựng theo số đo của props.KINDS["suv"]
SEAT, HUB, UP, AXIS = Vector((0.36, -0.05, 0.67)), Vector((0.36, -0.49, 0.96)), Vector((0, -0.2816, 0.9595)), Vector((0, 0.9595, 0.2816))
FLOOR = 0.42


def lump(k, at, size, m, e=0.45, mx=None, n=26, rot=(0, 0, 0)):
    """Khối đệm bo tròn (siêu elip): ghế, tựa đầu, nệm tay."""
    pw = lambda v: math.copysign(abs(v) ** e, v)
    t = Matrix.Translation(Vector(at)) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    rows = [[(size[0] * pw(math.cos(b)) * pw(math.cos(a)), size[1] * pw(math.cos(b)) * pw(math.sin(a)), size[2] * pw(math.sin(b))) for a in np.linspace(0, math.tau, n, endpoint=False)]
            for b in np.linspace(-math.pi / 2, math.pi / 2, n // 2)]
    return k.grid(rows, m, wrap=True, mx=mx @ t if mx else t)


def clear_glass():
    """Kính xe trong: phản chiếu tăng dần theo góc nhìn, hai mặt như nhau (nút Fresnel phản xạ toàn phần ở mặt sau nên kính nghiêng thành tấm gương)."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, tr, gl, lay = (nt.nodes.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeLayerWeight"))
        tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, lay.inputs["Blend"].default_value = (0.76, 0.82, 0.80, 1), 0.015, 0.5
        q = inside.Nodes(nt)
        nt.links.new(q.op("ADD", q.op("MULTIPLY", q.op("POWER", lay.outputs["Facing"], 3.2), 0.80), 0.085), mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(gl.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        return m
    return Q.mat("cab_glass", make)


def gut(body, open_window=False):
    """Bỏ ghế, táp lô, vô lăng thô của xe nền; mở kính cửa lái nếu cần; kính trong hơn. Lưới riêng của xe này."""
    me = body.data.copy()
    body.data = me
    for i, m in enumerate(me.materials):
        if m.name.endswith("|car_glass"):
            me.materials[i] = clear_glass()
    names = [m.name.split("|")[1].replace("cab_glass", "car_glass") for m in me.materials]
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    import bmesh  # noqa: PLC0415
    bm = bmesh.new()
    bm.from_mesh(me)
    gone = []
    for f in bm.faces:
        c, n = f.calc_center_median(), names[f.material_index]
        inside = abs(c.x) < 0.80 and -1.02 < c.y < 1.5 and 0.30 < c.z < 1.62
        if (inside and n in ("seat", "car_seat", "car_gap", "gap")) or (inside and n in ("car_dark", "dark") and c.y < -0.3 and c.z < 1.2):
            gone.append(f)
        elif open_window and n == "car_glass" and c.x > 0.6 and -0.80 < c.y < 0.24:
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(me)
    bm.free()


def fill(car, power=5.0, at=(-0.10, -0.92, 1.42), to=(0.05, 0.10, 1.05), color=(1.0, 0.80, 0.60), size=0.55):
    """Đèn dịu trong buồng lái (như tấm hắt sáng đặt sau kính chắn gió), máy quay và gương không thấy."""
    ob = R.area(at, to, power, color, size)
    ob.parent = car.body
    ob.visible_camera = ob.visible_glossy = False
    return ob


TRIM = {"tan": ((0.26, 0.115, 0.050), (0.46, 0.43, 0.39)), "grey": ((0.23, 0.23, 0.235), (0.50, 0.50, 0.49)), "black": ((0.030, 0.030, 0.033), (0.12, 0.12, 0.125)), "cream": ((0.52, 0.47, 0.39), (0.56, 0.54, 0.50))}


def cockpit(S, car, wheel, *, trim="tan", brake=None, gas=None, speed=None, cake=None, coffee=None, name="cab", mirror=True, drop=0.0):
    """Nội thất đầy đủ gắn vào thân xe: táp lô, hai màn hình, vô lăng, ghế khâu chỉ, cửa, trụ, trần, bàn đạp, dây an toàn, hộc giữa. Trả về vật cần điều khiển."""
    hide, top = TRIM[trim]                                                         # drop: hạ hai màn hình khi máy quay từ mũi xe (chỉ thấy lưng màn hình)
    lea = Q.grain(f"hide_{trim}", tuple(c * 0.72 for c in hide), hide, scale=420, bump=0.35, dist=0.0006, rough=0.46, coat=0.12)
    dash, liner = Q.grain("dash_soft", (0.014, 0.014, 0.015), (0.028, 0.028, 0.030), scale=700, bump=0.35, dist=0.0005, rough=0.62), Q.fabric(f"liner_{trim}", top, 900)
    dark, wood, chrome = Q.col("cab_dark", (0.016, 0.016, 0.018), rough=0.5), Q.grain("cab_oak", (0.12, 0.060, 0.028), (0.27, 0.15, 0.075), scale=10, axis=(0.4, 9, 9), bump=0.2, dist=0.001, rough=0.42, coat=0.25), Q.col("cab_alu", (0.55, 0.55, 0.56), rough=0.25, metal=1.0)
    rug, thread, glow = Q.fabric("cab_rug", (0.020, 0.020, 0.022), 300), Q.col("cab_thread", (0.62, 0.55, 0.45), rough=0.8), Q.col("cab_line", (1.0, 0.42, 0.14), glow=1.6)
    K = Q.KINDS["suv"]
    p = np.array(K.p)
    L = p[-1, 0]
    zt, zr, zs, wd, wr = (Q.pchip(p[:, 0], p[:, i]) for i in range(1, 6))
    k = Q.Kit()
    # táp lô: mặt cắt chạy ngang xe, hõm trước mặt người lái
    prof = [(-1.16, 1.095), (-0.98, 1.110), (-0.80, 1.112), (-0.690, 1.095), (-0.655, 1.065), (-0.665, 1.030), (-0.690, 1.018), (-0.690, 0.962), (-0.655, 0.950), (-0.640, 0.915), (-0.660, 0.875), (-0.74, 0.845), (-0.95, 0.80)]
    xs = np.linspace(-0.86, 0.86, 45)
    lift = lambda x: 0.018 * math.exp(-((x - 0.36) / 0.20) ** 4)
    k.grid([[(x, y + 0.05 * (abs(x) / 0.86) ** 4, z + (lift(x) if j < 5 else 0)) for j, (y, z) in enumerate(prof)] for x in xs], lambda _c, _i, j: wood if j == 6 else dash)
    k.grid([[(x, -0.6885 + 0.05 * (abs(x) / 0.86) ** 4, z) for z in (0.964, 1.016)] for x in xs], wood)
    k.tube([(x, -0.652 + 0.05 * (abs(x) / 0.86) ** 4, 0.951) for x in xs[1:-1]], 0.0022, glow, n=5)
    for x in (-0.70, -0.13, 0.13, 0.70):                                           # cửa gió mảnh
        k.box((0.17, 0.02, 0.026), (x, -0.672 + 0.05 * (abs(x) / 0.86) ** 4, 0.990), dark, 0.004).box((0.16, 0.008, 0.003), (x, -0.660 + 0.05 * (abs(x) / 0.86) ** 4, 0.990), chrome)
    # màn hình giữa: bản đồ, không chữ
    tilt = Matrix.Translation((0.02, -0.635, 1.125 - drop)) @ Matrix.Rotation(0.12, 4, "Z") @ Matrix.Rotation(-0.20, 4, "X")
    k.box((0.36, 0.014, 0.215), (0, 0, 0), dark, 0.006, mx=tilt)
    scr = [Q.col(f"scr_{n}", c, glow=g, rough=0.2) for n, c, g in (("bg", (0.016, 0.030, 0.050), 1.0), ("road", (0.30, 0.36, 0.42), 1.0), ("go", (0.10, 0.45, 1.0), 2.2), ("jam", (1.0, 0.10, 0.04), 3.0), ("soft", (0.55, 0.62, 0.70), 1.0))]
    k.box((0.345, 0.001, 0.200), (0, 0.0075, 0), scr[0], mx=tilt)
    for (x0, z0), (x1, z1), w, m in (((-0.16, -0.05), (0.16, 0.03), 0.004, 1), ((-0.10, 0.095), (-0.02, -0.095), 0.004, 1), ((0.09, 0.095), (0.12, -0.095), 0.003, 1), ((-0.16, 0.055), (0.16, 0.075), 0.003, 1),
                                     ((0.035, -0.095), (0.030, -0.01), 0.008, 2), ((0.030, -0.01), (0.022, 0.05), 0.008, 3), ((0.022, 0.05), (0.030, 0.095), 0.008, 2)):
        a, b = Vector((x0, 0.0085 + 0.0004 * m, z0)), Vector((x1, 0.0085 + 0.0004 * m, z1))
        n = (b - a).cross(Vector((0, 1, 0))).normalized() * w / 2
        k.add([a - n, a + n, b + n, b - n], [(0, 1, 2, 3)], scr[m], False, tilt)
    # màn hình sau vô lăng: đồng hồ kim
    cl = Matrix.Translation((0.36, -0.665, 1.135 - 0.6 * drop)) @ Matrix.Rotation(-0.24, 4, "X")
    k.box((0.29, 0.016, 0.112), (0, 0, 0), dark, 0.006, mx=cl).box((0.276, 0.001, 0.100), (0, 0.0085, 0), scr[0], mx=cl)
    for i in range(25):
        a = math.radians(210 - 240 * i / 24)
        r0, big = 0.043, i % 4 == 0
        k.box((0.0016 if big else 0.0009, 0.0008, 0.0085 if big else 0.005), (r0 * math.cos(a), 0.0095, r0 * math.sin(a) - 0.006), scr[4], rot=(0, math.pi / 2 - a, 0), mx=cl)
    for x in (-0.105, 0.105):
        k.box((0.040, 0.0008, 0.004), (x, 0.0095, 0.020), scr[4], mx=cl).box((0.026, 0.0008, 0.004), (x, 0.0095, 0.006), scr[2], mx=cl).box((0.034, 0.0008, 0.004), (x, 0.0095, -0.008), scr[4], mx=cl)
    k.tube([HUB - AXIS * 0.02, HUB - AXIS * 0.30], 0.045, dark, n=16)
    # sàn, vách chân, hộc giữa
    k.grid([[(x, y, z) for x in np.linspace(-0.84, 0.84, 9)] for y, z in ((1.9, 0.44), (0.9, 0.43), (0.3, FLOOR), (-0.80, FLOOR), (-0.93, FLOOR + 0.05), (-1.06, FLOOR + 0.20), (-1.10, 0.84))], rug)
    k.box((0.46, 0.52, 0.012), (0.34, -0.55, FLOOR + 0.006), Q.fabric("cab_mat", (0.035, 0.034, 0.036), 160), 0.005)
    lump(k, (0, -0.10, 0.60), (0.115, 0.62, 0.175), dash, 0.22).box((0.165, 0.46, 0.006), (0, -0.33, 0.777), wood, 0.003)
    lump(k, (0, 0.27, 0.80), (0.105, 0.20, 0.045), lea, 0.3)
    for y in (-0.16, -0.28):
        k.lathe([(0.043, 0.0), (0.043, 0.004), (0.037, 0.004), (0.036, -0.055), (0, -0.055)], chrome, (0, y, 0.779), n=28)
    # ghế: nệm, hông đệm, lưng, tựa đầu, chỉ khâu
    for s in (1, -1):
        x = s * 0.36
        lump(k, (x, 0.0, 0.585), (0.245, 0.285, 0.085), lea, 0.32, rot=(-0.05, 0, 0))
        back = Matrix.Translation((x, 0.215, 0.70)) @ Matrix.Rotation(-0.20, 4, "X")
        lump(k, (0, 0.055, 0.34), (0.235, 0.065, 0.36), lea, 0.35, back)
        for q in (-1, 1):
            lump(k, (x + q * 0.222, -0.01, 0.640), (0.040, 0.250, 0.055), lea, 0.55)
            lump(k, (q * 0.215, -0.005, 0.30), (0.038, 0.060, 0.255), lea, 0.55, back)
            k.tube([(q * 0.165, -0.012, z) for z in np.linspace(0.02, 0.62, 12)], 0.0014, thread, n=5, mx=back)
            k.tube([(q * 0.05, 0.05, 0.66), (q * 0.05, 0.05, 0.80)], 0.007, chrome, mx=back)
        for z in (0.16, 0.27, 0.38, 0.49):
            k.tube([(u, -0.0115 - 0.001 * abs(u), z) for u in np.linspace(-0.16, 0.16, 8)], 0.0014, thread, n=5, mx=back)
        lump(k, (0, 0.045, 0.80), (0.140, 0.052, 0.098), lea, 0.45, back)
        # chốt dây
        k.box((0.028, 0.035, 0.10), (x - s * 0.245, 0.14, 0.70), dark, 0.006)
    lump(k, (0, 1.02, 0.60), (0.66, 0.26, 0.10), lea, 0.3)
    lump(k, (0, 1.36, 0.98), (0.64, 0.08, 0.36), lea, 0.3, rot=(-0.25, 0, 0))
    # cửa, nẹp kính, trụ, trần
    for s in (-1, 1):
        ys = np.linspace(-0.98, 1.80, 30)
        X = lambda y, z, s=s: s * (float(wd(y + L / 2)) * 0.955 - 0.050 - 0.020 * math.sin(math.pi * min(1, max(0, (z - 0.45) / 0.6))))
        k.grid([[(X(y, z), y, z) for z in (0.44, 0.60, 0.70, 0.78, 0.86, 0.96, 1.03, float(zs(y + L / 2)) - 0.004)] for y in ys], lambda _c, _i, j: dash if j < 2 or j > 4 else lea)
        k.tube([(X(y, 1.0) - s * 0.004, y, 1.000) for y in ys[1:18]], 0.0022, glow, n=5)
        k.tube([(X(y, 1.04) - s * 0.008, y, float(zs(y + L / 2)) - 0.004) for y in ys], 0.018, dash, n=8)
        lump(k, (s * 0.800, -0.12, 0.835), (0.040, 0.30, 0.026), lea, 0.4)
        k.tube([(s * 0.79, -0.40, 0.93), (s * 0.755, -0.38, 0.94), (s * 0.755, -0.24, 0.94), (s * 0.79, -0.22, 0.93)], 0.008, chrome, n=8, res=4)
        rim = [(s * (float(wr(t)) - 0.030), t - L / 2, float(zr(t)) - 0.012) for t in np.linspace(1.24, 4.26, 26)]
        k.tube(rim, 0.030, liner, n=10)
        for t in K.pillars:
            k.tube([(s * (float(wd(t)) * 0.955 - 0.045), t - L / 2, float(zs(t))), (s * (float(wr(t)) - 0.030), t - L / 2, float(zr(t)))], 0.040, liner, n=10)
        k.box((0.30, 0.15, 0.014), (s * 0.32, -0.20, 1.600), liner, 0.006, (0.30, 0, 0))
    k.grid([[(u * (float(wr(t)) - 0.02), t - L / 2, float(zt(t)) - 0.030 - 0.045 * abs(u) ** 3) for u in np.linspace(-1, 1, 13)] for t in np.linspace(2.02, 4.24, 16)], liner)
    k.tube([(u * 0.60, 2.03 - L / 2, 1.600) for u in np.linspace(-1, 1, 9)], 0.026, liner, n=8)
    if mirror:
        k.tube([(0, -0.33, 1.610), (0, -0.40, 1.555)], 0.010, dark)
        lump(k, (0, -0.415, 1.525), (0.125, 0.016, 0.034), dark, 0.35)
        k.box((0.228, 0.002, 0.052), (0, -0.398, 1.525), Q.col("mirror", (0.85, 0.86, 0.88), rough=0.02, metal=1.0), 0.0008, (0.10, 0, 0.16))
    k.ob(f"{name}_trim", car.body)
    # vô lăng
    w = Q.Kit()
    ring = np.linspace(0, math.tau, 49)[:-1]
    w.tube([(0.185 * math.cos(a), 0.185 * math.sin(a), 0) for a in [*ring, ring[0]]], 0.0145, lea if trim != "tan" else dash, n=12)
    lump(w, (0, -0.01, -0.012), (0.070, 0.056, 0.020), dash, 0.6)
    for a in (0, math.pi, -math.pi / 2):
        w.tube([(0.05 * math.cos(a), 0.05 * math.sin(a) - 0.01, -0.012), (0.12 * math.cos(a), 0.12 * math.sin(a), -0.008), (0.178 * math.cos(a), 0.178 * math.sin(a), 0)], 0.013, chrome if a < 0 else dash, n=8, radii=[1.6, 1.0, 1.1])
    hub = w.ob(f"{name}_wheel", car.body)
    frame = Matrix.Translation(HUB) @ Matrix((Vector((1, 0, 0)), UP, Vector((0, 1, 0)).cross(Vector((0, 0, 1))) * 0 + Vector((1, 0, 0)).cross(UP))).transposed().to_4x4()
    S.move(hub, lambda g: frame @ Matrix.Rotation(math.radians(wheel(g) if wheel else 0.0), 4, "Z"))
    # kim đồng hồ
    if speed:
        nd = Q.Kit().box((0.0022, 0.0012, 0.044), (0, 0, 0.018), Q.col("needle", (1.0, 0.16, 0.05), glow=5.0)).ob(f"{name}_needle", car.body)
        S.move(nd, lambda g: cl @ Matrix.Translation((0, 0.0108, -0.006)) @ Matrix.Rotation(math.radians(-120 + 240 * speed(g) / 40.0), 4, "Y"))
    # bàn đạp treo: bản lề ở trên, đạp thì lùi vào
    for n, (x, y, z), size, fn, deg in (("gas", (0.175, -0.905, FLOOR + 0.13), (0.060, 0.012, 0.155), gas, 7), ("brk", (0.285, -0.890, FLOOR + 0.17), (0.098, 0.014, 0.072), brake, 13)):
        q = Q.Kit().box(size, (0, 0, 0), chrome, 0.005, mx=Matrix.Rotation(-0.62, 4, "X"))
        for j in range(4):
            q.box((size[0] * 0.82, 0.006, size[2] * 0.10), (0, 0.008, size[2] * (j - 1.5) * 0.23), dark, 0.002, mx=Matrix.Rotation(-0.62, 4, "X"))
        q.tube([(0, -0.012, 0.02), (0, -0.055, 0.12), (0, -0.075, 0.30)], 0.011, dark, res=4)
        ob = q.ob(f"{name}_{n}", car.body)
        piv = Matrix.Translation((x, y - 0.075, z + 0.30))
        S.move(ob, lambda g, fn=fn, deg=deg, piv=piv: piv @ Matrix.Rotation(math.radians(-deg * (fn(g) if fn else 0.0)), 4, "X") @ Matrix.Translation((0, 0.075, -0.30)))
    if cake:
        cake_box(S, car.body, cake)
    if coffee:
        coffee_cup(S, car.body, coffee)
    return hub


def cake_box(S, body, slide):
    """Hộp bánh sinh nhật trắng, ruy băng, một cây nến dán trên nắp; slide(g) = mét trượt tới trước."""
    card, rib, wax = Q.col("cake_card", (0.80, 0.79, 0.76), rough=0.55), Q.col("cake_ribbon", (0.62, 0.075, 0.12), rough=0.35, coat=0.3), Q.col("candle", (0.20, 0.52, 0.72), rough=0.35, coat=0.3)
    k = Q.Kit().box((0.268, 0.268, 0.125), (0, 0, 0.0635), card, 0.004).box((0.276, 0.276, 0.040), (0, 0, 0.128), card, 0.004)
    k.box((0.030, 0.279, 0.004), (0, 0, 0.1492), rib).box((0.279, 0.030, 0.004), (0, 0, 0.1492), rib)
    for s in (-1, 1):
        k.box((0.030, 0.003, 0.150), (0, s * 0.1392, 0.075), rib).box((0.003, 0.030, 0.150), (s * 0.1392, 0, 0.075), rib)
        k.tube([(0, 0, 0.152), (s * 0.030, 0.012, 0.176), (s * 0.062, 0.004, 0.172), (s * 0.050, -0.012, 0.157), (0, 0, 0.153)], 0.0075, rib, n=8, res=6)
        k.tube([(0, 0, 0.153), (s * 0.020, -0.030, 0.157), (s * 0.045, -0.062, 0.153)], 0.0065, rib, n=6, res=5)
    k.lathe([(0, 0), (0.0052, 0), (0.0052, 0.072), (0.0035, 0.075), (0, 0.075)], wax, (-0.095, 0.075, 0.1545), axis="X", n=14)
    for i in range(6):
        k.lathe([(0.0055, 0), (0.0055, 0.004)], card, (-0.090 + 0.011 * i, 0.075, 0.1545), axis="X", n=14)
    k.tube([(-0.020, 0.075, 0.1545), (-0.012, 0.075, 0.1550)], 0.0008, Q.col("wick", (0.02, 0.018, 0.016), rough=0.9))
    k.box((0.018, 0.040, 0.0006), (-0.062, 0.075, 0.1602), Q.glass("tape", (0.86, 0.84, 0.76)))
    root = Q.empty("cake", (-0.36, 0.02, 0.672), body)
    k.ob("cake_box", root)
    S.move(root, lambda g: Matrix.Translation((-0.36, 0.02 - slide(g), 0.672)))
    web = Q.fabric("belt_web", (0.030, 0.030, 0.033), 1200)                          # dây an toàn vòng trước hộp, còn chùng vài phân
    pts = [(-0.62, 0.16, 0.66), (-0.555, -0.03, 0.725), (-0.49, -0.185, 0.752), (-0.36, -0.205, 0.752), (-0.23, -0.185, 0.752), (-0.165, -0.03, 0.725), (-0.118, 0.14, 0.72)]
    ribbon(pts, 0.044, web, body, "cake_belt", up=(0, 0, 1))
    ribbon([(-0.80, 0.24, 1.36), (-0.62, 0.10, 1.12), (-0.40, -0.09, 0.90), (-0.28, -0.170, 0.80), (-0.17, -0.03, 0.735), (-0.118, 0.14, 0.72)], 0.044, web, body, "cake_belt2", up=(0.3, -0.6, 0.6))


def ribbon(pts, wide, m, parent, name, up=(0, 0, 1)):
    """Dải dẹt (dây an toàn) qua các điểm, bản rộng hướng theo `up`."""
    p = np.array(moves_path(pts, 8))
    rows = []
    for i in range(len(p)):
        t = Vector(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        u = (Vector(up) - t * Vector(up).dot(t)).normalized() * wide / 2
        n = t.cross(u).normalized() * 0.0009
        c = Vector(p[i])
        rows.append([c - u + n, c + u + n, c + u - n, c - u - n])
    k = Q.Kit().grid(rows, m, wrap=True)
    return k.ob(name, parent)


def moves_path(pts, res):
    p = np.array([tuple(q) for q in pts], float)
    e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = e[i:i + 4]
        out += [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in np.arange(res) / res]
    return [*out, p[-1]]


def coffee_cup(S, body, tip, at=(0, -0.28, 0.728)):
    """Ly cà phê mang đi, không nắp: tip(g) = độ nghiêng của mặt cà phê (sóng sánh lên phía trước khi phanh)."""
    paper, sleeve, cof = Q.col("cup_paper", (0.72, 0.68, 0.60), rough=0.6), Q.grain("cup_sleeve", (0.20, 0.11, 0.055), (0.34, 0.21, 0.11), scale=40, axis=(9, 9, 0.3), bump=0.5, dist=0.001, rough=0.9), Q.col("coffee", (0.045, 0.016, 0.006), rough=0.06, coat=1.0)
    k = Q.Kit().lathe([(0, 0), (0.029, 0), (0.0425, 0.108), (0.0445, 0.110), (0.0445, 0.1135), (0.0415, 0.1125), (0.0405, 0.106), (0.030, 0.01), (0, 0.01)], paper, n=48)
    k.lathe([(0.0340, 0.030), (0.0352, 0.030), (0.0404, 0.078), (0.0392, 0.078)], sleeve, n=48)
    k.ob("cup", body, at)
    top = Q.Kit().grid([[(r * math.cos(a), r * math.sin(a), 0.0009 * math.sin(3 * a) * r / 0.04) for a in np.linspace(0, math.tau, 40, endpoint=False)] for r in (0.0005, 0.012, 0.025, 0.0395)], cof, wrap=True).ob("coffee_top", body)
    S.move(top, lambda g: Matrix.Translation((at[0], at[1], at[2] + 0.092)) @ Matrix.Rotation(math.radians(tip(g)), 4, "X"))
    return top


def belt(S, name, g0, car):
    """Dây an toàn vắt chéo ngực người lái: bắn tia lên áo ở khung g0 rồi buộc theo xương ngực."""
    bpy.context.scene.frame_set(int(round(g0 - S.start)))
    dg = bpy.context.evaluated_depsgraph_get()
    base = car.matrix_world.copy()
    inv, pts = base.inverted(), []
    wear = [ob for ob in bpy.data.objects if ob.type == "MESH" and ob.name.startswith(f"{name}:") and any(t in ob.name for t in ("tee", "sweater", "shirt", "hoodie", "jacket", "polo", "longsleeve", "crowd", "halfzip"))]
    a, b = Vector((0.505, 0, 1.30)), Vector((0.215, 0, 0.80))                      # vai trái → hông phải (toạ độ xe)
    for u in np.linspace(0, 1, 17):
        p = a.lerp(b, u)
        p0, d = base @ Vector((p.x, -0.42, p.z)), (base.to_3x3() @ Vector((0, 1, 0))).normalized()
        best = None
        for ob in wear:
            m = ob.matrix_world.inverted()
            hit, loc, _n, _i = ob.evaluated_get(dg).ray_cast(m @ p0, (m.to_3x3() @ d).normalized(), distance=1.2, depsgraph=dg)
            if hit:
                w = inv @ (ob.matrix_world @ loc)
                best = w.y if best is None else min(best, w.y)
        if best is not None:
            pts.append(Vector((p.x, best - 0.007, p.z)))
    if len(pts) < 5:
        print("belt: không bắn trúng áo", name, len(pts), len(wear))
        return
    ys = [q.y for q in pts]
    for i in range(1, len(pts) - 1):                                               # căng qua chỗ lõm của nếp áo
        pts[i].y = min(ys[i], (ys[i - 1] + ys[i + 1]) / 2)
    path = [Vector((0.70, 0.22, 1.38)), *pts, Vector((0.125, 0.10, 0.74))]
    ob = ribbon(path, 0.046, Q.fabric("belt_web", (0.030, 0.030, 0.033), 1200), None, f"belt_{name}", up=(0.55, -0.1, 0.8))
    rel = S.bone(name, "chest", g0).inverted() @ base
    S.move(ob, lambda g: S.bone(name, "chest", g) @ rel)


def crew(S, name, look, mat, *, taps=(), keys=(), steer=None, face=None, seed=3, tweak=None, extra=False, gaze=(0, -30, 0.55)):
    """Người ngồi lái trong xe có ma trận thân `mat(g)`. tweak(m) → Move để đổi tay. Trả về Move."""
    own = moves.driver(taps, steer=steer, at=SEAT, seed=seed, look=gaze, face=face).ride(mat)
    m = tweak(own) if tweak else own
    m.__dict__.update({k: v for k, v in own.__dict__.items() if k not in m.__dict__})   # blend() bỏ mất .wheel .brake .gas
    S.person(name, look=look, keys=list(keys), seed=seed, extra=extra, **m)
    return m


def when(road, S, t, span=0):
    """Khung phim mà đồng hồ của góc máy thứ `span` chỉ t giây."""
    f0, t0, rate = road.spans[span]
    return f0 + (t - t0) / rate * FPS
FAMILY = {"gran": {"build": "woman", "age": "old", "skin": "#d8a583", "hair": "#cfcac2", "hairdo": "bun", "top": "sweater:#7d8fb0", "bottom": "trousers", "shoes": "sneakers"},
          "grandpa": {"build": "man", "age": "old", "skin": "#d8a583", "hair": "#c9c6c0", "hat": "flatcap:#5b5347", "top": "polo:#6f8f6a", "bottom": "trousers", "shoes": "sneakers"},
          "kid": {"build": "kid", "skin": "#e0ac8a", "hair": "#a5622d", "hairdo": "ponytail", "top": "tee:#f2c14e", "bottom": "leggings", "shoes": "sneakers"}}


def shoe_light(car, power=9.0, color=(1.0, 0.82, 0.66)):
    """Ba đèn dịu dưới gầm táp lô: chính từ phía máy quay, ven lạnh từ trước mũi giày, hắt sàn."""
    for at, to, p, c, size in (((-0.16, -0.66, 0.83), (0.27, -0.84, 0.54), power, color, 0.26), ((0.52, -1.02, 0.80), (0.24, -0.78, 0.52), power * 0.5, (0.72, 0.84, 1.0), 0.16), ((0.10, -0.40, 0.86), (0.28, -0.78, 0.48), power * 0.55, color, 0.30)):
        ob = R.area(at, to, p, c, size)
        ob.parent = car.body
        ob.visible_camera = ob.visible_glossy = False


def beams(S, road, i, car, power=260):
    """Đèn pha chiếu xuống đường trước mũi xe."""
    for x in (-0.68, 0.68):
        li = bpy.data.lights.new("beam", "SPOT")
        li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = power, (0.92, 0.96, 1.0), math.radians(58), 0.8, 0.06
        ob = Q.put("beam", li, car.body, (x, -2.46, 0.74))
        ob.rotation_euler = (Vector((x * 0.3, -14, -1.4))).to_track_quat("-Z", "Y").to_euler()


def thin(S, start=120.0, depth=1500.0, top=0.80):
    """Trời trong: đẩy sương của sân khấu này ra xa (nhóm nút sương đã dựng từ places.highway)."""
    for n in bpy.data.node_groups[f"haze|{S.name}"].nodes:
        if n.type == "MATH" and not n.inputs[1].is_linked:
            if n.operation == "DIVIDE" and n.inputs[1].default_value < 0:
                n.inputs[1].default_value = -depth
            elif n.operation == "SUBTRACT":
                n.inputs[1].default_value = start
            elif n.operation == "MULTIPLY":
                n.inputs[1].default_value = top
