"""D-070 — đường đi của cánh tay giữa hai tư thế, theo cú giơ và hạ tay quay từ người thật (arm_curves.json).

Kéo bàn tay thẳng tới đích rồi giải ngược khuỷu thì vai đứng im, khuỷu xoè như cánh chim, mọi khớp dừng cùng một khung. Người thật: khuỷu gập
trước, bàn tay đi sát thân, cánh tay trên nhấc theo, cẳng tay duỗi sau cùng; hạ xuống thì khuỷu rơi trước, cẳng tay còn hướng lên, rồi cả tay
đung đưa nhẹ. Dùng qua `moves.gesture(...)`; cần đường riêng thì gọi `swing`."""
import json
import math
import os

import act
import beats
import numpy as np
from mathutils import Quaternion, Vector

J = act.J
L1, L2 = (J["elR"] - J["shR"]).length, (J["wrR"] - J["elR"]).length
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arm_curves.json"), encoding="utf-8") as _f:
    CURVES = {k: np.array(v, float) for k, v in json.load(_f).items() if not k.startswith("_")}


def split(c, q, wrist, pole):
    """Tư thế bàn tay → (hướng cánh tay trên, hướng cẳng tay) trong hệ của ngực. pole như kênh `pol`."""
    _g, s, e, w = act.reach_arm(c, q, Vector(wrist), c.to_3x3() @ Vector(pole))
    inv = c.to_3x3().inverted()
    return (inv @ (e - s)).normalized(), (inv @ (w - e)).normalized()


def join(c, q, u, f):
    """Ngược lại: hai hướng trong hệ của ngực → (cổ tay, pole) cho kênh `ha`, `pol`."""
    u, f = Vector(u).normalized(), Vector(f).normalized()
    far = math.sqrt(max(0.0, L1 * L1 + L2 * L2 + 2 * L1 * L2 * u.dot(f))) / (L1 + L2)
    s = act.girdle(q, u, far) @ J[f"sh{q}"]
    e = s + u * L1
    w = e + f * L2
    out = e - (s + w) / 2
    return c @ w, out.normalized() if out.length > 1e-4 else Vector((0, 0, -1))


def _slerp(a, b, t):
    """Xoay từ hướng a sang hướng b; t ngoài 0..1 thì xoay lố hoặc lùi."""
    axis, ang = a.rotation_difference(b).to_axis_angle()
    return Quaternion(axis, ang * t) @ a


def _curve(name, t, x):
    v = CURVES[name]
    t, r = min(max(t, 0.0), 1.0), 0.20                                             # hai đầu khuôn còn đang chạy: cho vào đà, hãm lại trong 20 % quãng
    t = (t * t / (2 * r) if t < r else 1 - r - (1 - t) ** 2 / (2 * r) if t > 1 - r else t - r / 2) / (1 - r)
    k = t * (len(v) - 1)
    i = min(int(k), len(v) - 2)
    p0, p1, p2, p3, k = v[max(0, i - 1)], v[i], v[i + 1], v[min(len(v) - 1, i + 2)], k - i
    r = p1 + 0.5 * k * (p2 - p0 + k * (2 * p0 - 5 * p1 + 4 * p2 - p3 + k * (3 * (p1 - p2) + p3 - p0)))      # nối cong: nối thẳng thì tay khựng ở từng điểm mẫu
    return Vector((r[0] * x, r[1], r[2])).normalized(), Vector((r[3] * x, r[4], r[5])).normalized()


def travel(u0, u1):
    return math.degrees(u0.angle(u1))


def frames(u0, u1, f0=None, f1=None, calm=1.0):
    """Số khung tự nhiên cho quãng đường này: giơ cao qua đầu thong thả khoảng 0,8 giây, đưa tay ngang ngực khoảng 0,5 giây."""
    far = travel(u0, u1)
    if f0:                                                                         # chống hông, xem đồng hồ: gần như chỉ gập khuỷu, người thật làm chậm hơn cú vung cả tay
        far = max(far, (1.35 - 0.53 * act.F._st((far - 40) / 50)) * travel(f0, f1))
    return round((9 + 0.115 * far) * calm)


def route(q, a, b):
    """Khuôn nào hợp với đích này: giơ sang bên hay ra trước. Chọn MỘT lần cho cả cú: chọn lại từng khung thì bàn tay đang vẫy làm khuôn đổi qua đổi lại, tay giật."""
    top = a[0] if a[0].z > b[0].z else b[0]
    return "side" if top.x * (-1 if q == "R" else 1) > 0.62 else "front"


def between(q, a, b, t, kind=None):
    """Hai hướng (cánh tay trên, cẳng tay) ở phần thời gian t (0..1) khi đi từ a sang b. Quãng ngắn thì gần đường thẳng, quãng dài thì theo khuôn người thật."""
    x = -1 if q == "R" else 1
    (u0, f0), (u1, f1) = a, b
    up = u1.z > u0.z
    top = u1 if up else u0
    name = f"{kind or route(q, a, b)}_{'up' if up else 'down'}"
    s, late = beats.ease(t), beats.ease(t * 1.08 - 0.08)
    direct = (_slerp(u0, u1, s), _slerp(f0, f1, late))
    k = act.F._st((travel(u0, u1) - 20) / 70) * act.F._st((math.degrees(math.acos(max(-1.0, min(1.0, -top.z)))) - 40) / 35)   # khuôn chỉ hợp khi cánh tay nhấc cao
    if k <= 0:
        return direct
    (ua, fa), (ub, fb), (um, fm) = _curve(name, 0, x), _curve(name, 1, x), _curve(name, t, x)
    k *= act.F._st(((f1 if up else f0).z + 0.60) / 0.45)                            # chống hông: khuỷu cao mà cẳng tay chúc xuống, khuôn giơ tay không hợp
    out = []
    for m, m0, m1, v0, v1, w in ((um, ua, ub, u0, u1, s), (fm, fa, fb, f0, f1, late)):    # nắn hai đầu của khuôn cho đúng tư thế của cảnh
        fix = m0.rotation_difference(v0).slerp(m1.rotation_difference(v1), w)
        out.append((fix @ m).normalized())
    return _slerp(direct[0], out[0], k), _slerp(direct[1], out[1], k)


def hand(f, fa, fb, ha, hb, t, turn, drag):
    """Hướng bàn tay và lòng bàn tay: đi theo cẳng tay, chuyển sang thế cuối muộn hơn, cổ tay mềm nên bị kéo lại sau. ha, hb = (had, hap) trong hệ của ngực."""
    a, b = fa.rotation_difference(f), fb.rotation_difference(f)
    d, p = turn(a @ ha[0], a @ ha[1], b @ hb[0], b @ hb[1], beats.ease(t * 1.15 - 0.15))
    pull = drag - f * drag.dot(f)
    if pull.length > 0.28:
        pull = pull.normalized() * 0.28
    q = Vector(d).normalized().rotation_difference((Vector(d).normalized() - pull).normalized())
    return q @ Vector(d).normalized(), q @ Vector(p).normalized()


def swing(q, c, start, goal, turn, f0, hold, *, up=None, back=None, lag=0):
    """Hàm(khung) → {ha, had, hap, pol, u} cho cả vòng: nghỉ → giơ → giữ → hạ. c(f) = ngực; start(f), goal(f) = {"ha", "pol", "had", "hap"} trong hệ của người.

    up, back = None: tự tính theo quãng đường. lag = tay này chậm hơn tay kia mấy khung (hai tay người không bao giờ khớp từng khung)."""
    def ends(f):
        inv = c(f).to_3x3().inverted()
        out = []
        for v in (start(f), goal(f)):
            out.append((split(c(f), q, v["ha"], v["pol"]), (inv @ Vector(v["had"]), inv @ Vector(v["hap"]))))
        return out
    (a, _h), (b, _g) = ends(f0)
    n_up = up or frames(a[0], b[0], a[1], b[1])
    n_back = back or frames(a[0], b[0], a[1], b[1], 1.05)
    kind = route(q, a, b)
    f0 = f0 + lag
    f2 = f0 + n_up + hold

    def arm(f):
        (a, ha), (b, hb) = ends(f)
        if f <= f0 + n_up:
            t = (f - f0) / n_up
            return between(q, a, b, t, kind), t, (a, ha, b, hb)
        if f <= f2:
            sway = beats.ring(f - f0 - n_up, 2.1, 4.0)                             # dừng lại: cẳng tay lố rất nhẹ rồi yên
            u, w = b
            return (u, _slerp(w, (w + (w - u) * 0.10).normalized(), sway)), 1.0, (a, ha, b, hb)
        t = (f - f2) / n_back
        if t <= 1:
            return between(q, b, a, t, kind), t, (b, hb, a, ha)
        r = 5.0 * beats.ring(f - f2 - n_back, 1.05, 11.0)                          # buông xuống: cả tay đung đưa quanh vai rồi tắt
        turn_ = Quaternion((1, 0, 0), math.radians(-r))
        return (turn_ @ a[0], Quaternion((1, 0, 0), math.radians(-1.5 * r)) @ a[1]), 1.0, (b, hb, a, ha)

    def fn(f):
        if f <= f0:
            return None
        (u, w), t, (fa, ha, fb, hb) = arm(f)
        if f > f2 + n_back + 40:
            return None
        cc = c(f)
        drag = (w - arm(f - 1.5)[0][1]) * 0.85 if f - 1.5 > f0 else Vector((0, 0, 0))
        d, p = hand(w, fa[1], fb[1], ha, hb, t, turn, drag)
        wr, pole = join(cc, q, u, w)
        on = 1.0 if f0 + n_up <= f <= f2 else beats.ease((f - f0) / n_up) if f < f2 else 1 - beats.ease((f - f2) / n_back)
        return {"ha": wr, "had": cc.to_3x3() @ d, "hap": cc.to_3x3() @ p, "pol": pole, "u": on}
    fn.up, fn.back, fn.top, fn.end = n_up, n_back, f0 + n_up, f2 + n_back
    return fn
