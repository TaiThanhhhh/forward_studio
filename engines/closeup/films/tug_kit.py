"""Đồ nghề dùng chung cho phim Blender 'tug' (Can the Stronger Team Lose at Tug of War?).

Quy ước toạ độ: dây kéo co chạy dọc trục X (z = Z_ROPE), đội trái (trẻ con / cảnh sát / Đài Loan trái) ở x < 0,
quay mặt về +x (yaw = +90), pull(g) > 0 nghĩa là kéo về −x. Đội phải (bố / Mỹ / anh trai) ở x > 0, yaw = −90, dùng −pull(g).
Mọi tên hàm tránh 'smooth'/'ease' theo luật kiểm thử của studio."""
import math

import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector

FPS = 30.0
Z_ROPE = 0.72
ROPE_R = 0.0170
SOLE = moves.SHOE
KID_SIZE = 0.68
BRO_SIZE = 0.82

# ================================================================ nhân vật
PRIYA = {
    "build": "kid", "skin": "#a86d48", "hair": "#16100c", "hairdo": "bob",
    "top": "parka:#e0ae1c", "bottom": "jeans:#25354f", "shoes": "boots:#3b2c22",
    "hat": "beanie:#b33a24", "gloves": "#d44b31",
}
KID2 = {
    "build": "kid", "skin": "#d6a482", "hair": "#472c18", "hairdo": "short",
    "top": "puffer:#2f6356", "bottom": "joggers:#2d3138", "shoes": "boots:#2d2a26",
    "hat": "beanie:#3b5a7c", "gloves": "#304861",
}
KID3 = {
    "build": "kid", "skin": "#7c4e33", "hair": "#120c09", "hairdo": "curly",
    "top": "hoodie:#b84b44", "bottom": "slim:#2b2c32", "shoes": "boots:#4a3322",
    "hat": "beanie:#d89c2e", "gloves": "#2a2b30",
}
KIDS_LOOK = (PRIYA, KID2, KID3)

BROTHER = {
    "build": "teen", "skin": "#a66b47", "hair": "#16100c", "hairdo": "short",
    "top": "hoodie:#35597a", "bottom": "jeans:#2b3d57", "shoes": "boots:#3b2c22",
    "hat": "beanie:#233242", "gloves": "#26282e",
}

DAD = {
    "build": "man", "skin": "#a66a46", "hair": "#17110d", "hairdo": "short",
    "beard": "stubble", "top": "jacket:#2d3b4e", "bottom": "trousers:#3a3936",
    "shoes": "sneakers:#4a2916:#e6e2da", "scarf": "#b03228", "gloves": "#231c18",
}
DAD2 = {
    "build": "man", "skin": "#d4a07e", "hair": "#3b2414", "hairdo": "short",
    "top": "puffer:#355246", "bottom": "jeans:#2a3c55", "shoes": "sneakers:#4b2d1b:#e2dfd8",
    "gloves": "#2b2a2c",
}
DAD3 = {
    "build": "man", "skin": "#7a4c31", "hair": "#140e0a", "hairdo": "buzz",
    "beard": "beard", "top": "parka:#584538", "bottom": "slim:#2e2f34",
    "shoes": "sneakers:#382214:#e0ddd6", "gloves": "#3a2c22",
}
DADS_LOOK = (DAD, DAD2, DAD3)

# 1908 Olympics: plain period silhouettes, NO flags/logos, real history shown only from behind / far / hands & boots
POLICE_1908 = {
    "build": "man", "skin": "#d2a284", "hair": "#2d1d12", "hairdo": "short",
    "top": "longsleeve:#1c2538", "bottom": "trousers:#d6d2c6", "shoes": "boots:#141312",
}
AMERICAN_1908 = {
    "build": "man", "skin": "#d9a98b", "hair": "#3d2616", "hairdo": "short",
    "top": "longsleeve:#c9c3b6", "bottom": "shorts:#262932", "shoes": "runners:#5a4d3f",
}
OFFICIAL_1908 = {
    "build": "man", "skin": "#cfa080", "hair": "#5a534c", "hairdo": "short",
    "top": "blazer:#202226", "shirt": "#e4e0d5", "bottom": "trousers:#2a2b30",
    "shoes": "boots:#181615", "hat": "tophat:#18181a",
}

# Championship hall teams (plain jerseys, flat rubber shoes) + modern referee (NO top hat!)
CHAMP_A = {
    "build": "man", "skin": "#c99573", "hair": "#2a1b12", "hairdo": "short",
    "top": "longsleeve:#214e6b", "bottom": "shorts:#1f2228", "shoes": "sneakers:#24262a:#d8d6cf",
}
CHAMP_B = {
    "build": "man", "skin": "#9b6745", "hair": "#17110d", "hairdo": "buzz",
    "top": "longsleeve:#8f2e24", "bottom": "shorts:#1e2024", "shoes": "sneakers:#28292c:#e0dfd8",
}
CHAMP_REF = {
    "build": "man", "skin": "#c99878", "hair": "#3a2c22", "hairdo": "short",
    "top": "polo:#22262c", "bottom": "trousers:#2d3036", "shoes": "sneakers:#1e2024:#d6d4cd",
}

# Oxford researchers (only backs, sleeves, hands visible)
OX_A = {
    "build": "man", "skin": "#d2a182", "hair": "#3a291e", "hairdo": "short",
    "top": "shirt_rolled:#d2dce6", "bottom": "trousers:#3b3832", "shoes": "boots:#2e1f16",
}
OX_B = {
    "build": "woman", "skin": "#c58f6e", "hair": "#261812", "hairdo": "bun",
    "top": "sweater:#634338", "bottom": "trousers:#2d3036", "shoes": "boots:#281c14",
}

# Taiwan 1997 pullers (white caps, plain shirts, seen from behind / far away)
TW_A = {
    "build": "man", "skin": "#d2a17e", "hair": "#161210", "hairdo": "short",
    "top": "tee:#e3e0d8", "bottom": "joggers:#2b3545", "shoes": "runners:#d6d4cd", "hat": "cap:#e8e7e2",
}
TW_B = {
    "build": "man", "skin": "#c4916f", "hair": "#1a1412", "hairdo": "short",
    "top": "tee:#d5483a", "bottom": "shorts:#2a2c32", "shoes": "runners:#2d3138", "hat": "cap:#e8e7e2",
}


# ================================================================ toán chuyển động
def clamp01(x):
    return max(0.0, min(1.0, float(x)))


def herm01(x):
    u = clamp01(x)
    return u * u * (3.0 - 2.0 * u)


def quint01(x):
    u = clamp01(x)
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def rope_local_z(world_z, size=1.0, sole=SOLE):
    """Đổi độ cao dây thế giới sang tham số z cục bộ của moves.tug (để tay bé 0.68 khớp tay bố 1.0)."""
    return world_z / size - sole


def tug_team(S, names, looks, xs, *, side, pull, f0, f1, ground="grip", z_world=Z_ROPE, z_floor=0.0, sizes=None, faces=None, keys_list=None, extra=False, hero_names=None, seed0=10, slip=None):
    """Dựng một đội kéo co dọc trục X. side = -1 (đội trái, mặt +x, yaw +90) hoặc +1 (đội phải, mặt −x, yaw −90)."""
    yaw = 90.0 if side < 0 else -90.0
    p_fn = pull if side < 0 else (lambda g: -pull(g))
    moves_out = []
    for i, (nm, lk, x0) in enumerate(zip(names, looks, xs)):
        sz = sizes[i] if sizes else (KID_SIZE if lk.get("build") == "kid" else BRO_SIZE if lk.get("build") == "teen" else 1.0)
        fc = faces[i] if faces else "strain"
        ks = keys_list[i] if keys_list else ()
        is_extra = extra if hero_names is None else (nm not in hero_names)
        m = moves.tug(
            p_fn, f0=f0, f1=f1, ground=ground, phase=(i * 0.27 + (0.11 if side > 0 else 0.0)) % 1.0,
            z=rope_local_z(z_world - z_floor, sz, SOLE), at=(x0, 0.0, z_floor), yaw=yaw, size=sz, sole=SOLE, face=fc, curl=0.80 if sz < 0.75 else 0.92, palm=0.034 if sz < 0.75 else 0.030, slip=slip,
        )
        S.person(nm, look=lk, keys=ks, seed=seed0 + i * 3 + (1 if side > 0 else 0), size=sz, extra=is_extra, **m)
        moves_out.append(m)
    return moves_out


# ================================================================ đạo cụ dùng chung
def build_tug_rope(S, left_ms, right_ms, pull_fn, *, z_world=Z_ROPE, r=ROPE_R, tail=1.25, sag_fn=None, ribbon=True, name="tug_rope", color=(0.56, 0.41, 0.22), n_mid=5):
    """Dựng dây thừng chạy đúng qua các bàn tay m.rope(g) của cả hai đội, không bao giờ lệch hoặc trôi."""
    def pts(g):
        anchors = []
        for m in sorted(left_ms, key=lambda mm: mm.rope(g)[0].x):
            a, b = m.rope(g)
            anchors.append(a if a.x < b.x else b)
            anchors.append(b if a.x < b.x else a)
        for m in sorted(right_ms, key=lambda mm: mm.rope(g)[0].x):
            a, b = m.rope(g)
            anchors.append(a if a.x < b.x else b)
            anchors.append(b if a.x < b.x else a)
        if not anchors:
            px = -pull_fn(g)
            return [Vector((px - 4.0, 0.0, z_world)), Vector((px + 4.0, 0.0, z_world))]
        x_min, x_max = anchors[0].x, anchors[-1].x
        out = [Vector((x_min - tail, 0.0, max(0.03, anchors[0].z - 0.14)))]
        out.append(Vector((x_min - 0.35, 0.0, anchors[0].z - 0.01)))
        for idx, p in enumerate(anchors):
            out.append(Vector((p.x, p.y, p.z)))
            if idx + 1 < len(anchors) and (anchors[idx + 1].x - p.x) > 0.7:
                p0, p1 = p, anchors[idx + 1]
                s_amt = sag_fn(g) if sag_fn else 0.0
                for j in range(1, n_mid + 1):
                    u = j / (n_mid + 1)
                    dip = s_amt * 4.0 * u * (1.0 - u)
                    out.append(p0.lerp(p1, u) + Vector((0.0, 0.0, -dip)))
        out.append(Vector((x_max + 0.35, 0.0, anchors[-1].z - 0.01)))
        out.append(Vector((x_max + tail, 0.0, max(0.03, anchors[-1].z - 0.14))))
        return out

    rope = Q.rope(S, pts, r=r, color=color, name=name)
    rib_ob = None
    if ribbon:
        k = Q.Kit()
        cloth = Q.fabric("tug_ribbon", (0.82, 0.06, 0.04), 300)
        k.lathe([(r * 1.02, -0.040), (r * 1.38, -0.032), (r * 1.42, 0.0), (r * 1.38, 0.032), (r * 1.02, 0.040)], cloth, axis="X", n=28)
        for sx in (-1, 1):
            k.grid([[(sx * (0.014 + 0.026 * u + 0.018 * v), 0.008 * sx * math.sin(v * 3.5) - 0.016, -r * 0.85 - 0.25 * v) for u in (0, 1)] for v in np.linspace(0, 1, 9)], cloth, smooth=True)
        rib_ob = k.ob(f"{name}_ribbon")

        def mid(g):                                                                # ruy băng nằm đúng trên dây, kể cả khi một đầu dây bị kéo thấp
            ps = pts(g)
            return Matrix.Translation((-pull_fn(g), 0.0, float(np.interp(-pull_fn(g), [p.x for p in ps], [p.z for p in ps]))))
        S.move(rib_ob, mid)
    return rope, rib_ob


def rubber_mat(x0=-8.5, x1=-0.30, half_y=1.15, thick=0.025, name="rubber_mat"):
    """Tấm thảm cao su đen dày có gân nhám để trẻ con bám chân ngay cạnh mặt băng sân trượt."""
    rub = Q.grain("epdm_mat", (0.016, 0.017, 0.020), (0.052, 0.055, 0.062), scale=120, bump=0.65, dist=0.0025, rough=0.80)
    trim = Q.col("mat_edge", (0.72, 0.56, 0.09), rough=0.50)
    k = Q.Kit()
    k.box((x1 - x0, half_y * 2.0, thick), ((x0 + x1) * 0.5, 0.0, thick * 0.5), rub, 0.004)
    # Vạch mép vàng-đen mảnh rõ ranh giới băng / cao su
    k.box((0.06, half_y * 2.0, 0.003), (x1 - 0.05, 0.0, thick + 0.0012), trim)
    k.box((0.04, half_y * 2.0, 0.003), (0.0, 0.0, 0.002), Q.col("center_tape", (0.68, 0.12, 0.08), rough=0.5))
    return k.ob(name)


def force_arrow(name, color=(1.0, 0.62, 0.16), glow=1.1, shaft_r=0.014, head_r=0.038, head_l=0.11):
    """Mũi tên lực 3D phát sáng mềm hướng theo trục +X cục bộ, gốc ở đuôi mũi tên, dài 1.0 m (dùng scale.x để kéo giãn)."""
    m = Q.col(f"{name}_mat", color, rough=0.3, glow=glow)
    m.cycles.emission_sampling = "NONE"
    k = Q.Kit()
    k.lathe([(0.0, 0.0), (shaft_r, 0.0), (shaft_r, 1.0 - head_l), (head_r, 1.0 - head_l), (0.002, 1.0)], m, axis="X", n=24)
    return k.ob(name)


def animate_arrow(S, ob, origin_fn, dir_fn, len_fn):
    """Đặt mũi tên gốc ở origin_fn(g), hướng theo vector dir_fn(g), độ dài len_fn(g)."""
    def mat(g):
        ln = max(0.001, float(len_fn(g)))
        d = Vector(dir_fn(g)).normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.95 else Vector((0.0, 1.0, 0.0))
        y = up.cross(d).normalized()
        z = d.cross(y).normalized()
        r3 = Matrix((d, y, z)).transposed()
        return Matrix.Translation(Vector(origin_fn(g))) @ r3.to_4x4() @ Matrix.Diagonal((ln, 1.0, 1.0, 1.0))
    S.move(ob, mat, scale=True)
    S.value(ob, "hide_render", lambda g: float(len_fn(g)) < 0.02)
    return ob


def rink_warm_fill(S):
    """Đèn ấm hắt mềm lên mặt nhân vật ở hội chợ mùa đông để mắt và biểu cảm đọc rõ trên điện thoại."""
    li = R.area((-1.2, -4.6, 2.3), (0.0, 0.0, 1.05), 140, (1.0, 0.88, 0.72), 3.6)
    li.visible_camera = False
    rim = R.area((2.8, 4.2, 2.8), (-0.4, 0.0, 1.0), 110, (0.62, 0.78, 1.0), 2.4)
    rim.visible_camera = False


def puff_frost(S, center_fn, f_start, n=18, name="frost"):
    """Mảnh băng/bụi trắng bay nhẹ khi dây siết căng hoặc trượt chân (tránh trông như tuyết rơi khắp khung)."""
    m = Q.col(f"{name}_mat", (0.90, 0.94, 1.0), rough=0.5, glow=0.45)
    objs = []
    for i in range(n):
        ang = i * 2.39996
        sp = 0.55 + 0.65 * ((i * 7) % 10) / 10.0
        vz = 0.45 + 0.55 * ((i * 3) % 7) / 7.0
        ox = 0.14 * math.sin(i * 1.7)
        ob = Q.Kit().ball((0, 0, 0), 0.003 + 0.002 * (i % 3), m, 5).ob(f"{name}_{i}")
        def mv(g, ang=ang, sp=sp, vz=vz, ox=ox):
            t = max(0.0, (g - f_start) / FPS)
            c = Vector(center_fn(f_start)) + Vector((ox, 0.0, 0.0))
            s = max(0.001, (1.0 - t / 0.75)) if g >= f_start else 0.001
            p = c + Vector((math.cos(ang) * sp * t, math.sin(ang) * sp * t * 0.4, vz * t - 1.5 * t * t))
            return Matrix.Translation(p) @ Matrix.Scale(s, 4)
        S.move(ob, mv, scale=True)
        objs.append(ob)
    return objs
