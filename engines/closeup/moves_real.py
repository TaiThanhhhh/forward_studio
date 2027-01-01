"""Chuyển động quay từ người thật (CMU Graphics Lab Motion Capture Database) → đúng các kênh của Actor (D-064).

`real("111_12", f0=…, at=…, yaw=…)` trả về một Move như mọi hàm khác: nối bằng blend(), chồng plus(), thả tay bằng but("R"), đặt nét mặt bằng keys.
Tên bắt đầu bằng `s_` (vd "s_Neutral_ID", "s_Tiptoe_FW") là 100STYLE của Ian Mason, CC BY 4.0: phim dùng thì ghi nguồn trong mô tả.
Tỉ lệ người được đổi sang khung xương của mình; bàn chân đang trụ được khoá cứng xuống sàn (không trượt), thân, đầu gối, khuỷu, tay không bao giờ dưới mặt sàn."""
import functools
import math
import os

import act
import numpy as np
from mathutils import Matrix, Vector
from moves_core import A1, A2, FPS, J, LEG, LEGS, SHOE, Move, bases, lowest, place, rot, trunk

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "lib", "mocap", "clips")
JN = ("hip", "abdomen", "chest", "neck", "head", *(f"{q}{n}" for q in "rl" for n in ("Shldr", "ForeArm", "Hand", "Thigh", "Shin", "Foot")), "rToe", "lToe")
AT = {n: i for i, n in enumerate(JN)}
HAND = {"R": Vector((-0.93, -0.36, 0.05)), "L": Vector((0.93, -0.36, 0.05))}          # hướng bàn tay ở dáng chữ T
ROUND = {"pel": 0.105, "chest": 0.115, "head": 0.100, "knee": 0.055, "el": 0.045, "ha": 0.035}   # bán kính cơ thể quanh khớp: sàn không được vào trong
# mã → (tên gọi, đoạn hay nhất tính bằng khung của clip)
NAMES = {
    "idle": "s_ArmsBySide_ID", "idle2": "s_Neutral_ID", "arms_folded": "s_ArmsFolded_ID", "hands_on_hips": "s_Akimbo_ID", "on_phone": "s_OnPhoneRight_ID", "talk": "18_08", "listen": "19_08", "laugh": "13_14", "drink": "13_09",
    "yawn": "111_32", "yawn2": "141_13", "lie_down": "111_12", "lie_and_rise": "113_08",
    "walk": "104_02", "walk_careful": "105_18", "walk_scared": "105_32", "limp": "105_16", "walk_hurt": "105_24", "walk_belly": "105_26", "walk_sad": "105_13", "walk_happy": "104_11",
    "stumble": "104_13", "happy": "142_08", "knee_hurt": "142_12", "sad": "142_15", "scared": "142_16", "sneak": "139_29", "bump": "22_12", "bumped": "23_12",
    "pick_up": "137_27", "bend_box": "115_01", "wave": "111_37", "wave2": "141_16", "sit_face_hands": "22_03", "sit_chin": "13_04", "sit_think": "14_30", "sit": "114_05",
    "chair_up": "111_09", "chair_down_up": "143_18", "jump_far": "141_04", "jump_up": "143_06", "jump": "13_39", "hop": "02_04", "point": "13_26", "reach": "15_07", "trip": "105_59", "dive_roll": "127_23",
}


# Bản FBX của những clip bắt đầu lúc đang nằm mất độ cao và cả hướng xoay của hông (đo 31/12/2026): không dùng. Cảnh đứng dậy lấy nửa sau của lie_and_rise.
BROKEN = {"77_16", "77_17", "77_18", "111_06", "111_07", "111_08", "114_02", "114_11", "139_16", "139_17", "139_18", "140_01", "140_02", "140_03", "140_04", "140_08", "140_09"}


def _soft(a, s):
    """Làm mượt nhẹ theo thời gian (Gauss, s khung), giữ hai đầu."""
    if s <= 0 or len(a) < 5:
        return a
    k = np.exp(-0.5 * (np.arange(-int(3 * s) - 1, int(3 * s) + 2) / s) ** 2)
    pad = len(k) // 2
    b = np.concatenate([np.repeat(a[:1], pad, 0), a, np.repeat(a[-1:], pad, 0)])
    return np.stack([np.convolve(b[:, i], k / k.sum(), "valid") for i in range(a.shape[1])], 1)


def _flat(rows):
    return np.array([act.flat(r) for r in rows], float)


@functools.lru_cache(64)
def clip(name, a, b, mirror, sole):
    """Kênh Actor của một clip, mỗi khung một dòng: {kênh: mảng (khung, n)}. Gốc toạ độ = dưới hông ở khung đầu, mặt quay về −y."""
    d = np.load(os.path.join(HOME, f"{NAMES.get(name, name)}.npz"))
    p, r = d["p"].astype(float)[a:b], d["r"].astype(float)[a:b]
    assert NAMES.get(name, name) not in BROKEN, f"clip {name} hỏng gốc hông, dùng lie_and_rise"
    if mirror:
        flip = np.diag((-1.0, 1, 1))
        swap = [AT[{"r": "l", "l": "r"}[n[0]] + n[1:]] if n[0] in "rl" and n[1].isupper() else AT[n] for n in JN]
        p, r = (p @ flip)[:, swap], (flip @ r @ flip)[:, swap[:-2]]
    side = {"R": Vector((-d["hand"][0], 0, 0)), "L": Vector((d["hand"][0], 0, 0))} if "hand" in d else HAND
    n = len(p)
    leg = np.median(np.linalg.norm(p[:, AT["rThigh"]] - p[:, AT["rShin"]], axis=1) + np.linalg.norm(p[:, AT["rShin"]] - p[:, AT["rFoot"]], axis=1))
    k = LEG / leg
    fwd = r[0, AT["hip"]] @ np.array((0, -1, 0))
    if abs(fwd[2]) > 0.8:                                                          # bắt đầu lúc đang nằm: lấy hướng từ hông lên đầu
        fwd = (p[0, AT["head"]] - p[0, AT["hip"]]) * (1, 1, 0) * (1 if fwd[2] < 0 else -1)
    turn = np.array(Matrix.Rotation(-math.atan2(fwd[0], -fwd[1]), 3, "Z"))
    p, r = (p - p[0, AT["hip"]] * (1, 1, 0)) @ turn.T * k, turn @ r
    m3 = lambda i, j: Matrix(r[i, AT[j]].tolist())  # noqa: E731
    v3 = lambda i, j: Vector(p[i, AT[j]])  # noqa: E731
    mid = (p[:, AT["rThigh"]] + p[:, AT["lThigh"]]) / 2
    ch, last = {}, {}

    def put(key, val):
        ch.setdefault(key, []).append(act.flat(val))

    def deg(key, m):                                                               # góc liền mạch, không nhảy 360°
        e = m.to_euler("XYZ", last[key]) if key in last else m.to_euler("XYZ")
        last[key] = e
        return tuple(math.degrees(x) for x in (e.x, e.z, e.y))
    for i in range(n):
        pel, sp, che = m3(i, "hip"), m3(i, "abdomen"), m3(i, "chest")
        put("pel", mid[i])
        put("pelr", deg("pelr", pel))
        put("sp", deg("sp", pel.inverted() @ sp))
        put("ch", deg("ch", sp.inverted() @ che))
        put("hd", deg("hd", che.inverted() @ m3(i, "head")))
        put("_up", (v3(i, "head").z,))
        put("look", v3(i, "head") + m3(i, "head") @ Vector((0, -3.0, 0)))
        for q, s in (("R", "r"), ("L", "l")):
            hip, knee, ank = (v3(i, s + j) for j in ("Thigh", "Shin", "Foot"))
            ax = (ank - hip).normalized()
            out = (knee - hip) - ax * (knee - hip).dot(ax)
            w = min(1.0, out.length / 0.045)
            front = pel @ Vector((0, -1, 0))
            put(f"kpl{q}", (out.normalized() * w + (front - ax * front.dot(ax)) * (1 - w)).normalized())
            put(f"ft{q}", ank - hip)
            put(f"ftr{q}", deg(f"ftr{q}", m3(i, f"{s}Foot")))
            u, f = (v3(i, f"{s}ForeArm") - v3(i, f"{s}Shldr")).normalized(), (v3(i, f"{s}Hand") - v3(i, f"{s}ForeArm")).normalized()
            put(f"arm{q}", (*u, *f))
            put(f"had{q}", m3(i, f"{s}Hand") @ side[q].normalized())
            put(f"hap{q}", m3(i, f"{s}Hand") @ Vector((0, 0, -1)))
    ch = {key: _soft(np.array(v, float), 0.9) for key, v in ch.items()}
    return _ground(ch, n, sole)


def _ground(ch, n, sole):
    """Dựng lại bằng khung xương của mình rồi sửa chỗ chạm: khoá chân trụ, nâng những phần dưới sàn."""
    up = ch.pop("_up")[:, 0]
    stood = up > 0.86 * up.max()                                                   # chỉ những khung đang đứng mới cho biết mặt sàn và thế bàn chân phẳng
    for q in "RL":                                                                 # bàn chân mẫu có thể nghiêng sẵn vài độ: lấy lúc đứng làm chuẩn
        z = ch["pel"][:, 2] + ch[f"ft{q}"][:, 2]
        flat = stood & (z < np.percentile(z[stood], 25) + 0.02)
        ch[f"ftr{q}"][:, 0] -= np.median(ch[f"ftr{q}"][flat, 0])
        ch[f"ftr{q}"][:, 2] -= np.median(ch[f"ftr{q}"][flat, 2])
    rows, low = [], np.zeros((n, 2))
    for i in range(n):
        s = {"pel": ch["pel"][i], "pelr": ch["pelr"][i], "sp": ch["sp"][i], "ch": ch["ch"][i]}
        p, _w, c = trunk(s)
        row = {"p": p, "c": c}
        for j, q in enumerate("RL"):
            row[f"ft{q}"] = (p @ J[f"hip{q}"]) + Vector(ch[f"ft{q}"][i])
            low[i, j] = min(v.z for v in lowest(q, row[f"ft{q}"], rot(*ch[f"ftr{q}"][i]), 0.0, sole))
        rows.append(row)
    base = float(np.percentile(low[stood].min(1), 8))                                     # mặt sàn của clip
    ch["pel"][:, 2] -= base
    ft = {q: np.array([row[f"ft{q}"] for row in rows]) - (0, 0, base) for q in "RL"}
    low -= base
    for j, q in enumerate("RL"):
        v = np.linalg.norm(np.gradient(ft[q], axis=0), axis=1) * FPS
        on = (low[:, j] < 0.045) & (v < 0.32)
        fix, seen, i = np.zeros((n, 3)), np.zeros(n, bool), 0
        while i < n:
            if not on[i]:
                i += 1
                continue
            e = i
            while e + 1 < n and on[e + 1]:
                e += 1
            if e - i >= 3:
                at = np.median(ft[q][i:e + 1], 0)
                fix[i:e + 1, :2], fix[i:e + 1, 2], seen[i:e + 1] = (at - ft[q][i:e + 1])[:, :2], -low[i:e + 1, j], True
                a = ch[f"ftr{q}"][i:e + 1]
                a[:, 0] = np.where(np.abs(a[:, 0]) < 7, a[:, 0] * 0.15, a[:, 0])
            i = e + 1
        if seen.any():
            t = np.arange(n)
            fix = np.stack([np.interp(t, t[seen], fix[seen, c]) for c in range(3)], 1)
        ft[q] = ft[q] + _soft(fix, 1.2)
        for i in range(n):                                                         # chân đang bay cũng không được quẹt sàn
            z = min(v.z for v in lowest(q, Vector(ft[q][i]), rot(*ch[f"ftr{q}"][i]), max(0.0, min(55.0, ch[f"ftr{q}"][i, 0])), sole))
            ft[q][i, 2] += max(0.0, -z)
        ch[f"ft{q}"], ch[f"mtp{q}"] = ft[q], np.clip(ch[f"ftr{q}"][:, :1], 0, 55) * (low[:, j:j + 1] < 0.12)
    lift = np.zeros((n, 1))
    for i in range(n):                                                             # nằm, ngồi bệt: hông, ngực, đầu nằm trên sàn chứ không lún
        p, _w, c = trunk({"pel": ch["pel"][i], "pelr": ch["pelr"][i], "sp": ch["sp"][i], "ch": ch["ch"][i]})
        lift[i] = max(0.0, ROUND["pel"] - (p @ J["pelvis"]).z, ROUND["chest"] - (c @ Vector((0, -0.06, 1.24))).z, ROUND["head"] - (c @ Vector((0, -0.085, 1.54))).z)
    ch["pel"][:, 2:] += _soft(lift, 2.0)
    for i in range(n):
        _p, _w, c = trunk({"pel": ch["pel"][i], "pelr": ch["pelr"][i], "sp": ch["sp"][i], "ch": ch["ch"][i]})
        for q in "RL":
            a = ch.pop(f"arm{q}") if f"arm{q}" in ch else ch[f"_{q}"]
            ch[f"_{q}"] = a
            u, f = Vector(a[i, :3]).normalized(), Vector(a[i, 3:]).normalized()
            sh = c @ act.girdle(q, c.to_3x3().inverted() @ u, math.sqrt(max(0.0, 2 + 2 * u.dot(f))) / 2) @ J[f"sh{q}"]
            el = sh + u * A1
            el.z = max(el.z, ROUND["el"])
            wr = el + f * A2
            wr.z = max(wr.z, ROUND["ha"])
            out = el - (sh + wr) / 2
            ch.setdefault(f"ha{q}", np.zeros((n, 3)))[i] = wr
            ch.setdefault(f"pol{q}", np.zeros((n, 3)))[i] = c.to_3x3().inverted() @ (out.normalized() if out.length > 0.004 else u)
    for q in "RL":
        ch.pop(f"_{q}")
        ch[f"ha{q}"] = _soft(ch[f"ha{q}"], 0.7)
    return ch


def real(name, f0=0.0, *, cut=(0, None), speed=1.0, at=(0, 0, 0), yaw=0.0, size=1.0, mirror=False, sole=SHOE, loop=False, curl=0.38, look=None, head=True, still=(), face=None):
    """Clip chuyển động thật bắt đầu ở khung phim f0. cut = (đầu, cuối) khung của clip; hết clip thì đứng lại ở dáng cuối, loop = đi qua đi lại.

    look = điểm nhìn riêng (mắt); head=False: đầu theo `look` thay vì theo người quay. still = kênh không lấy từ clip, vd ("R",) để tay phải làm việc khác, ("legs",) giữ chân yên."""
    ch = clip(name, cut[0], cut[1], mirror, sole)
    n = len(ch["pel"])

    def u_of(f):
        x = max(0.0, (f - f0) * speed)
        if loop:
            x = x % (2 * (n - 1))
            x = 2 * (n - 1) - x if x > n - 1 else x
        return min(x, n - 1.0)

    def track(key):
        a = ch[key]

        def fn(f):
            x = u_of(f)
            i = min(int(x), n - 2) if n > 1 else 0
            return 1.0, (a[i] + (a[min(i + 1, n - 1)] - a[i]) * (x - i)).tolist()
        return fn
    from moves_core import mood  # noqa: PLC0415
    base = {**bases(sole)["STAND"], "curlR": curl, "curlL": curl, **(mood(face) if face else {}), **({"look": look} if look else {})}
    skip = {"look"} if look else set()
    skip |= set() if head else {"hd", "look"}
    drv = {k: track(k) for k in ch if k not in skip}
    put = place(at, yaw, size)
    out = Move({**base, **{k: ch[k][0].tolist() for k in ch if k in base and k not in skip}}, drv, lambda _f: put, clip=ch, frames=n, end=f0 + (n - 1) / speed, put=put)
    if still:
        out = out.but(*still)
        if "legs" in still:
            out = out.but(*[f"kpl{q}" for q in "RL"], base={k: v for k, v in bases(sole)["STAND"].items() if k in LEGS})
    return out
