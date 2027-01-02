"""Đồ dùng chung của phim `finger` (ngón áp út không nhấc được): người, bàn gỗ, dáng bàn tay úp với ngón giữa gập xuống dưới."""
import math

import bpy
import elbow_hand as H
import elbow_kit as EK
import figure as F
import moves
import numpy as np
import places_in as places
import props as Q
import real
import rig as R
from mathutils import Matrix, Quaternion, Vector
from props import col, Kit

MARA = {"build": "woman", "skin": "#c08a64", "hair": "#2a1a10", "hairdo": "bun", "top": "longsleeve:#a9772f", "bottom": "jeans:#39506b", "shoes": "sneakers:#d8d2c4"}
THEO = {"build": "man", "skin": "#8a5a3c", "hair": "#14100d", "hairdo": "short", "top": "longsleeve:#4f7a78", "bottom": "trousers:#3c3a36", "shoes": "sneakers:#2c2c2e"}
SEAT, TOP = 0.462, 0.745
WRIST = 0.030                                                                      # tim cổ tay cao hơn mặt bàn: ngón giữa gập nằm lọt dưới lòng bàn tay
#                 gập gốc, gập giữa, gập đầu, xoè (+ về phía ngón cái) cho cái, trỏ, giữa, áp út, út
FLAT = np.array([(-6, 2, 2, 14), (4, -10, -8, 6), (4, -10, -8, 1), (4, -10, -8, -5), (4, -8, -7, -12)], float)
FOLD = np.array([(-6, 2, 2, 14), (8, -8, -8, 7), (72, 98, 50, 0), (8, -7, -8, -4), (8, -6, -7, -12)], float)
UP = {0: (-16, -6, -4, 4), 1: (-24, -6, -2, 0), 2: (-22, -6, -2, 0), 3: (-20, -5, -2, 0), 4: (-26, -6, -2, -2)}     # cộng thêm khi ngón nhấc lên


def table(w=1.5, d=0.80, y=-0.58, top=TOP, name="table"):
    """Bàn gỗ sồi mặt dày, cạnh bo; người ngồi phía +y nhìn về −y."""
    wood = places.oak(f"{name}_oak", (0.085, 0.042, 0.020), (0.215, 0.115, 0.055), "X", 0.38)
    k = Kit().box((w, d, 0.034), (0, y, top - 0.017), wood, 0.006)
    for x in (-1, 1):
        for s in (-1, 1):
            k.box((0.055, 0.055, top - 0.034), (x * (w / 2 - 0.07), y + s * (d / 2 - 0.07), (top - 0.034) / 2), wood, 0.004)
    return k.box((w - 0.2, d - 0.2, 0.06), (0, y, top - 0.064), wood, 0.004).ob(Q.tagged(name))


def sit(seed, at=(0, 0, 0), yaw=0, *, hand=(-0.13, -0.335), turn=-0.16, lean=14, look=None, wrist=None):
    """Người ngồi, tay phải úp trên bàn: hand = chỗ cổ tay trên mặt bàn (hệ của người), turn = bàn tay chếch vào trong. wrist(khung) = nâng thêm cổ tay (m)."""
    m = moves.stand("seated", seed=seed, pose={**moves.seat_pose(SEAT, lean=lean), "look": look or (hand[0], hand[1] - 0.14, TOP)}, at=at, yaw=yaw)
    root, up = m["root"], wrist or (lambda _g: 0.0)
    spot = lambda g: root(g) @ Vector((hand[0], hand[1], TOP + WRIST + up(g)))  # noqa: E731
    return m.but("R", **moves.hand_on(spot, "R", had=(-turn, -1, -0.02), hap=(0, 0, -1), root=root, body=m.pose, hold=False))   # nhịp tay: bàn tay nằm yên trên bàn, chỉ ngón cử động (beats.stroke ở finger_rooms)


def lift(base, rows, strain=None):
    """Dáng tay theo khung: base = mảng 5 × 4; rows = {ngón: hàm(khung) → 0..1 độ nhấc}; strain(khung) = ngón áp út gồng run mà không rời bàn."""
    def fn(g):
        out = np.array(base(g) if callable(base) else base, float)
        for k, u in rows.items():
            out[k] += np.array(UP[k], float) * u(g)
        if strain and (s := strain(g)) > 0:
            out[3] += np.array([-3.2 + 0.7 * math.sin(g * 1.9), 3.6, 1.2, 0.0]) * s          # gốc cố nhấc, đốt giữa oằn xuống, đầu ngón vẫn dính bàn
        return out
    return fn


def tip_at(S, who, q, k, row, g):
    """Chỗ thế giới của đầu ngón k khi gập theo row = (gốc, giữa, đầu, xoè); cùng cách quay với elbow_kit.hand_pose."""
    bones, x, up = S.people[who].arm.data.bones, -1 if q == "R" else 1, S.bone(who, f"hand{q}", g)
    for i in range(3):
        b = bones.get(f"f{k}{i}{q}")
        if not b:
            break
        a, last = b.head_local, b.tail_local
        bend = Vector((0.25, 0, x * -0.9)) if k == 0 else (last - a).normalized().cross(F.FRONT)
        r = Quaternion(bend.normalized(), math.radians(row[i]))
        if i == 0:
            r = Quaternion(F.FRONT, math.radians(x * row[3])) @ r
        up = up @ Matrix.Translation(a) @ r.to_matrix().to_4x4() @ Matrix.Translation(-a)
    return up @ last


def pad(S, who, q, k, row, g):
    """Cao độ thế giới của đầu ngón k."""
    return tip_at(S, who, q, k, row, g).z


def rest_on(S, who, q, base, g, top=TOP, skin=0.0085):
    """Giải góc gốc của từng ngón (trừ ngón cái và ngón đang gập) để đầu ngón vừa chạm mặt bàn ở khung g."""
    out = np.array(base, float)
    for k in range(1, 5):                                                          # ngón cái nằm nghiêng bên cạnh, dáng riêng
        if out[k][0] > 60:
            continue
        lo, hi = -35.0, 70.0
        for _ in range(22):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if pad(S, who, q, k, (mid, *out[k][1:]), g) < top + skin else (mid, hi)
        out[k][0] = (lo + hi) / 2
    return out


def person(S, name, look, m, *, seed, keys, base=FOLD, rows=None, strain=None, left=None):
    """Người có bàn tay phải úp trên bàn. base = dáng hoặc hàm(khung, giải) → dáng; giải(dáng) đặt đầu ngón chạm gỗ."""
    S.person(name, look=look, seed=seed, keys=keys, **m)
    if S.ghost:
        return
    land = lambda a: rest_on(S, name, "R", a, S.film[0])  # noqa: E731
    print("TAM NGON", name, land(FOLD)[:, 0].round(1), land(FLAT)[:, 0].round(1), "khớp gốc cao", [round((S.bone(name, "handR", S.film[0]) @ S.people[name].arm.data.bones[f"f{k}0R"].head_local).z - TOP, 4) for k in range(5)])
    EK.hand_pose(S, name, "R", lift(base(land) if callable(base) else land(base), rows or {}, strain))
    EK.hand_pose(S, name, "L", left or (lambda _g: EK.REST))
    H.fine_hands(S, name)


def lens_hand(name, tone="#c08a64"):
    """Bàn tay lướt sát ống kính ở chỗ nối hai câu: bốn ngón khép, da thật."""
    skin = F.skin_mat(R.hexlin(tone))
    k = Kit().ball((0, 0, 0), 0.046, skin, 36, (1.0, 1.25, 0.42))
    for i in range(4):
        x = -0.030 + 0.020 * i
        k.tube([(x, 0.030, 0), (x * 1.06, 0.072, -0.004), (x * 1.10, 0.104 - 0.006 * abs(i - 1.4), -0.012)], 0.0108, skin, n=16, res=6)
    return k.tube([(-0.040, -0.020, 0), (-0.066, 0.012, -0.006), (-0.074, 0.040, -0.012)], 0.0120, skin, n=16, res=6).ob(name)


def mood(at, **kw):
    """Đèn mặt một bên theo D-068."""
    return real.mood(bpy.context.scene, Vector(at), **kw)


_ = col
