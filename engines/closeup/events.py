"""D-070 — một sự kiện, cả cảnh cùng đáp lại đúng lúc.

Cách các thế giới mở (GTA, RDR2, Zelda BotW) giữ mọi thứ khớp nhau: va chạm không tự vẽ hiệu ứng. Nó phát ra MỘT sự kiện (loại, chỗ, lực,
hướng), rồi từng thứ quanh đó tra bảng luật của mình mà đáp: thân người, vật liệu, mặt nước, vải, người đứng xem, tiếng. Ở đây cũng vậy:

    ev = events.happen(S, "shake", S.f("C15", "shakes"), at=pos, force=0.8)        # phát một lần
    events.fling(S, "drops", ev, skin, pts, out, until=...)                          # nước văng từ chính bề mặt đang lắc
    m = events.struck(m, ev, push=(0, 1, 0))                                         # thân người bị đẩy
    n = events.notice(n, ev)                                                         # người đứng xem giật mình, quay nhìn

Mỗi hàm tự ghi phần mình đã lo vào `ev.done`. touch.py đối chiếu với LAW: thiếu phần nào thì báo ⛔."""
import math

import act
import beats
import numpy as np
from mathutils import Vector

G = 9.81
# loại sự kiện → những thứ bắt buộc phải đáp lại. "witness" chỉ tính khi trong cảnh còn người khác.
LAW = {
    "shake": ("body", "matter"), "splash": ("matter", "surface"), "step": ("matter", "surface"), "hit": ("body", "matter", "witness"),
    "fall": ("body", "matter", "surface", "witness"), "slip": ("body", "matter", "witness"), "wind": ("cloth", "matter"), "crack": ("surface", "matter", "witness"),
    "drop": ("surface", "matter"), "grab": ("body", "surface"),
}


class Event:
    def __init__(self, kind, f, at, force):
        self.kind, self.f, self.at, self.force, self.done, self.why = kind, float(f), at, float(force), set(), {}

    def point(self, g=None):
        return Vector(self.at(self.f if g is None else g) if callable(self.at) else self.at)

    def skip(self, part, why):
        """Phần này cố ý không có (ghi lý do), vd ev.skip("witness", "mọi người đều quay lưng")."""
        self.done.add(part)
        self.why[part] = why
        return self


def happen(S, kind, f, at, force=0.6):
    """Phát một sự kiện ở khung phim f, tại điểm `at` (Vector hoặc hàm(khung)). force 0..1."""
    if kind not in LAW:
        raise KeyError(f"không có sự kiện '{kind}', có: {', '.join(LAW)}")
    ev = Event(kind, f, at, force)
    S.__dict__.setdefault("events", []).append(ev)
    return ev


def missing(S):
    """[(sự kiện, phần chưa ai đáp lại)] của một sân khấu đã dựng."""
    out = []
    for ev in S.__dict__.get("events", ()):
        need = [p for p in LAW[ev.kind] if p not in ev.done and not (p == "witness" and len(S.people) < 2)]
        out += [(ev, p) for p in need]
    return out


# ================================================================ vật chất văng ra
def fall_speed(r, dense=1000.0):
    """Tốc độ rơi cuối cùng (m/s) của hạt bán kính r mét trong không khí: giọt 1 mm khoảng 6,5; giọt 0,2 mm khoảng 1,6; bụi 0,03 mm khoảng 0,1."""
    r = np.maximum(np.asarray(r, float), 1e-6)
    stokes = 2 / 9 * dense * G * r * r / 1.81e-5
    fast = np.sqrt(8 * r * dense * G / (3 * 1.2 * 0.5))
    return stokes * fast / (stokes + fast)


def flight(p0, v0, vt, t):
    """Vị trí, vận tốc sau t giây, có sức cản không khí. p0, v0 (n, 3); vt, t (n,)."""
    tau = (vt / G)[:, None]
    end = np.stack([np.zeros_like(vt), np.zeros_like(vt), -vt], 1)
    e = np.exp(-np.maximum(t, 0)[:, None] / tau)
    return p0 + end * np.maximum(t, 0)[:, None] + (v0 - end) * tau * (1 - e), end + (v0 - end) * e


def skin_points(ob, n, seed=3, keep=None):
    """n điểm rải đều trên mặt một lưới (toạ độ của lưới) → (điểm, pháp tuyến). keep(điểm) → giữ hay bỏ."""
    me, rnd = ob.data, np.random.default_rng(seed)
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    tri = np.empty(len(me.loop_triangles) * 3, int)
    me.loop_triangles.foreach_get("vertices", tri)
    t = co.reshape(-1, 3)[tri.reshape(-1, 3)]
    if keep is not None:
        t = t[keep(t.mean(1))]
    no = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    size = np.linalg.norm(no, axis=1)
    i = rnd.choice(len(t), n, p=size / size.sum())
    a, b = np.sqrt(rnd.uniform(0, 1, n)), rnd.uniform(0, 1, n)
    w = np.stack([1 - a, a * (1 - b), a * b], 1)[:, :, None]
    return (t[i] * w).sum(1), no[i] / size[i, None]


def release(body, pts, out, f0, f1, *, rate, seed=5, least=0.25):
    """Hạt rời bề mặt đang chuyển động lúc nào, với vận tốc nào. body(khung) → hàm đưa (n, 3) điểm gốc tới chỗ của nó.

    Nước chỉ rời lông khi lực văng thắng sức căng mặt nước, nên hạt rời ở những khung bề mặt đi nhanh nhất, không rải đều."""
    rnd, fs = np.random.default_rng(seed), np.arange(f0, f1, 0.5)
    at = np.stack([body(f)(pts) for f in fs])                                      # (khung, n, 3)
    v = np.gradient(at, 0.5 * rate, axis=0)                                        # m/s thật (rate = giây thật mỗi khung: quay chậm thì nhỏ)
    speed = np.linalg.norm(v, axis=2)
    a = np.gradient(v, 0.5 * rate, axis=0)
    away = np.stack([body(f)(pts + out * 1e-3) for f in fs]) - at
    away /= np.maximum(np.linalg.norm(away, axis=2, keepdims=True), 1e-9)
    pull = np.maximum(-(a * away).sum(2), 0)                                       # gia tốc hướng vào thân = hạt bị hất ra
    w = np.maximum(speed - least * speed.max(), 0) ** 1.5 * (0.15 + pull / max(pull.max(), 1e-9)) + 1e-12
    w *= np.exp(-np.linspace(0, 2.2, len(fs)))[:, None]                            # nước vơi dần: loạt đầu nhiều nhất
    c = np.cumsum(w, 0)
    i = np.minimum((c < rnd.uniform(0, 1, len(pts)) * c[-1]).sum(0), len(fs) - 1)
    k = np.arange(len(pts))
    jit = rnd.normal(0, 0.16, (len(pts), 3)) * speed[i, k][:, None]
    return fs[i], at[i, k], v[i, k] * rnd.uniform(0.75, 1.1, (len(pts), 1)) + away[i, k] * 0.22 * speed[i, k][:, None] + jit


def spots(S, name, where, when, size, mat, lift=0.0006, sub=14):
    """Vệt ướt hoặc vệt bụi để lại đúng chỗ, đúng khung hạt chạm sàn."""
    import belly_water as W  # noqa: PLC0415
    a = np.linspace(0, math.tau, sub, endpoint=False)
    rnd = np.random.default_rng(9)
    edge = np.stack([np.cos(a), np.sin(a)], 1)[None] * (1 + 0.22 * rnd.normal(0, 1, (len(where), sub, 1)).clip(-1, 1))
    faces = np.array([(0, k + 1, (k + 1) % sub + 1) for k in range(sub)])
    full = (faces[None] + np.arange(len(where))[:, None, None] * (sub + 1)).reshape(-1, 3)

    def fn(g):
        k = np.clip((g - when) / 1.5, 0, 1)[:, None] * np.asarray(size)[:, None]
        rim = np.concatenate([np.zeros((len(where), 1, 2)), edge * k[:, None]], 1)
        co = np.concatenate([rim, np.zeros((len(where), sub + 1, 1))], 2) + where[:, None]
        co[:, 0, 2] += 0.25 * k[:, 0]                                              # giọt còn vồng lên một chút
        co[:, :, 2] += np.where(k > 0, lift, -1.0)
        return co.reshape(-1, 3)
    return W.morph(S, name, fn, full, mat)


def fling(S, name, ev, body, pts, out, until, *, r=(0.0004, 0.0016), rate=1 / 30, mat=None, floor=0.0, seed=5, dense=1000.0, mark=None, sub=2):
    """Nước, bụi, tuyết văng khỏi một bề mặt đang lắc hoặc đang chạy. Bay có sức cản không khí, chạm sàn thì dừng và để lại vệt.

    body(khung) → hàm (n, 3) → (n, 3); pts, out = điểm gốc và pháp tuyến (xem skin_points); until = khung hết lắc; r = bán kính nhỏ nhất, lớn nhất (mét).
    rate = giây thật của một khung phim: cảnh quay chậm 5 lần thì 1 / 150, mọi thứ trong cảnh chậm đều như nhau."""
    import belly_water as W  # noqa: PLC0415
    rnd, n = np.random.default_rng(seed + 1), len(pts)
    size = r[0] + (r[1] - r[0]) * rnd.uniform(0, 1, n) ** 2.4                       # phần đông là giọt nhỏ
    t0, p0, v0 = release(body, pts, out, ev.f, until, rate=rate, seed=seed)
    vt = fall_speed(size, dense)
    land = np.full(n, np.inf)
    for k in np.arange(0.0, 2.5, 0.01):                                            # lúc chạm sàn
        z = flight(p0, v0, vt, np.full(n, k))[0][:, 2]
        land = np.where((z <= floor) & np.isinf(land), k, land)
    spot = flight(p0, v0, vt, np.where(np.isinf(land), 0, land))[0]

    def fn(g):
        t = (g - t0) * rate
        p, v = flight(p0, v0, vt, t)
        on = (t > 0) & (t < land)
        return p, size * on * np.minimum(1, t / max(rate, 1e-6) / 1.2).clip(0.35, 1), v * rate * 6
    ob = W.beads(S, name, fn, mat or W.drop_mat(name), sub)
    if mark:
        hit = np.isfinite(land)
        where = spot[hit].copy()
        where[:, 2] = floor
        spots(S, f"{name}_spots", where, t0[hit] + land[hit] / rate, size[hit] * 2.6, mark)
        ev.done.add("surface")
    ev.done |= {"matter", "body"}
    return ob


def puff(S, name, ev, color=(0.20, 0.15, 0.10), *, n=420, r=(0.00005, 0.0009), wide=0.05, up=0.9, rate=1 / 30, floor=None, seed=6, push=(0, 0, 0)):
    """Bụi, tuyết, lá vụn hất lên quanh một chỗ chạm đất: hạt to rơi ngay, hạt mịn lơ lửng rồi lắng."""
    import belly_water as W  # noqa: PLC0415
    from props import col  # noqa: PLC0415
    rnd, c = np.random.default_rng(seed), np.array(ev.point())
    low = c[2] if floor is None else floor
    a, far = rnd.uniform(0, math.tau, n), np.sqrt(rnd.uniform(0, 1, n))
    size = r[0] + (r[1] - r[0]) * rnd.uniform(0, 1, n) ** 3.0
    p0 = np.stack([c[0] + wide * far * np.cos(a), c[1] + wide * far * np.sin(a), np.full(n, low + 0.001)], 1)
    k = (0.25 + 0.75 * rnd.uniform(0, 1, n)) * up * (0.4 + ev.force)
    v0 = np.stack([np.cos(a) * k * 0.9, np.sin(a) * k * 0.9, k * rnd.uniform(0.35, 1.0, n)], 1) + np.array(push, float)
    vt = np.maximum(fall_speed(size, 1500), 0.10)

    def fn(g):
        t = (g - ev.f) * rate
        p, v = flight(p0, v0, vt, np.full(n, max(t, 0.0)))
        return p, size * (t > 0) * (p[:, 2] > low - 1e-4), v * rate * 4
    ob = W.beads(S, name, fn, col(f"{name}_grain", color, rough=0.95), 1)
    ob["grain"] = 1
    ev.done |= {"matter", "surface"}
    return ob


def ripples(ev, *, speed=0.55, size=0.006, wave=0.05, rate=1 / 30):
    """Hàm (X, Y, khung) → độ cao gợn nước lan từ sự kiện; cộng nhiều sự kiện lại rồi đưa vào belly_water.pond."""
    import belly_water as W  # noqa: PLC0415
    ev.done.add("surface")

    def h(X, Y, g):
        c, t = ev.point(), (g - ev.f) * rate
        return W.ring(np.hypot(X - c.x, Y - c.y), t, speed=speed, size=size * (0.4 + ev.force), wave=wave) if t > 0 else np.zeros_like(X)
    return h


# ================================================================ thân người
def _local(m, v, f):
    return m["root"](f).to_3x3().normalized().inverted() @ Vector(v)


def struck(m, ev, push, *, where="chest"):
    """Người bị một lực đẩy (va, giật, hẫng): phần bị đẩy đi trước, sóng lan qua ngực → đầu → hông trễ dần, vai co, tay bung giữ thăng bằng, rồi lấy lại thế.

    push = hướng lực trong thế giới. force trong sự kiện: 0.2 = chạm vai, 0.6 = xô, 1 = ngã tới nơi. Người còn sống thì tự cứu mình, không đổ như búp bê."""
    d = _local(m, push, ev.f)
    d = d.normalized() if d.length else d
    k, f0 = ev.force, ev.f
    late = {"chest": (0, 2, 3), "head": (2, 0, 5), "hips": (3, 5, 0)}[where]

    def wave(g, lag, hz=1.5, damp=9.0):
        t = g - f0 - lag
        return beats.ring(t, hz, damp) if t > 0 else 0.0
    add = {
        "+ch": lambda g: (1.0, (15 * k * -d.y * wave(g, late[0]), 6 * k * d.x * wave(g, late[0]), 11 * k * d.x * wave(g, late[0]))),
        "+headr": lambda g: (1.0, (-13 * k * -d.y * wave(g, late[1], 2.0, 7), 0.0, -12 * k * d.x * wave(g, late[1], 2.0, 7))),      # cổ mềm: đầu ở lại sau
        "+pelr": lambda g: (1.0, (-5 * k * -d.y * wave(g, late[2]), 0.0, -5 * k * d.x * wave(g, late[2]))),
        "+pel": lambda g: (1.0, (0.05 * k * d.x * wave(g, late[2], 1.1, 12), 0.05 * k * d.y * wave(g, late[2], 1.1, 12), -0.020 * k * abs(wave(g, late[2], 1.1, 12)))),
    }
    for q, x in (("R", -1), ("L", 1)):                                             # tay bung sang bên bị đổ tới
        side = 0.6 + 0.6 * max(0.0, d.x * x)
        add[f"+ha{q}"] = lambda g, x=x, side=side: (1.0, tuple(k * side * max(0.0, wave(g, 4, 1.1, 12)) * v for v in (0.16 * x, -0.10, 0.20)))
    ev.done.add("body")
    out = m.plus(add)
    return out.but(**{f"clv{q}": lambda g: (1.0, (12 * k * max(0.0, wave(g, 1, 1.0, 11)), 4 * k * max(0.0, wave(g, 1, 1.0, 11)))) for q in "RL"})


def notice(m, ev, *, sound=True, hold=34, seed=0.0, keep=0.15):
    """Người đứng gần đáp lại: giật vai và chớp mắt ngay, mắt liếc tới trước, đầu theo sau, ngực xoay nhẹ, rồi quay lại việc cũ.

    Càng xa càng chậm và càng nhẹ (phản xạ với tiếng khoảng 5 khung, nhìn thấy rồi mới quay khoảng 7–9 khung)."""
    here = m["root"](ev.f) @ Vector((0, 0, 1.45))
    far = (ev.point() - here).length
    near = max(keep, min(1.0, 2.2 / max(far, 0.5)))
    start = ev.f + (4 if sound else 7) + 30 * far / 340 + 3 * abs(math.sin(seed * 12.9))
    k = ev.force * near
    old = m["drive"].get("look")
    jump = lambda g: act.ease((g - start) / 3) * (1 - act.ease((g - start - 4) / 16)) if g > start else 0.0  # noqa: E731
    turn = lambda g: act.ease((g - start - 2) / (9 + 4 * (1 - near))) * (1 - act.ease((g - start - hold) / 16))  # noqa: E731

    def look(g):
        was = Vector(old(g)[1] if old else act.flat(m["base"]["look"]))
        return 1.0, was.lerp(m["root"](g).inverted() @ ev.point(g), turn(g))
    clv = {f"clv{q}": lambda g: (1.0, (15 * k * jump(g), 5 * k * jump(g))) for q in "RL"}
    ev.done.add("witness")
    return m.but(look=look, **clv).plus({"+shut": lambda g: (1.0, 0.9 * k * max(0.0, 1 - abs(g - start - 3) / 3)), "+wide": lambda g: (1.0, 0.45 * k * turn(g)),
                                         "+ch": lambda g: (1.0, (-4 * k * jump(g), 0.0, 0.0)), "+pel": lambda g: (1.0, (0, 0, -0.012 * k * jump(g)))})


def trail(fn, *, hz=3.0, damp=0.30, gain=1.0, pre=20):
    """Vật treo mềm (tai, đuôi, tóc, khăn, dây, má) theo sau vật gắn nó: fn(khung) → số hoặc Vector; trả về hàm(khung) → độ lệch trễ của lò xo."""
    memo = {}

    def run(g):
        g = int(round(g))
        if g in memo:
            return memo[g]
        a = g - pre
        x, v, w, dt = np.array(act.flat(fn(a)), float), 0.0, math.tau * hz, 1 / 120
        for f in range(a, g + 1):
            goal = np.array(act.flat(fn(f)), float)
            for _ in range(4):
                v = v + (w * w * (goal - x) - 2 * damp * w * v) * dt
                x = x + v * dt
        d = (x - np.array(act.flat(fn(g)), float)) * gain
        memo[g] = float(d[0]) if len(d) == 1 else Vector(d)
        return memo[g]
    return run


def soak(S, ob, ev, level, *, dark=0.5, shine=0.18, edge=0.03):
    """Vải, lông, đất bị ướt dần: mọi chỗ thấp hơn level(khung) (theo thuộc tính `rest`, mét) sẫm đi và bóng lên. Mép ướt loang không đều."""
    import body_kit as BK  # noqa: PLC0415
    from belly_water import _noise4  # noqa: PLC0415
    for m in {q.material for q in ob.material_slots if q.material}:
        nt, p = m.node_tree, m.node_tree.nodes.get("Principled BSDF")
        if not p:
            continue
        at, sep = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeSeparateXYZ")
        at.attribute_name = "rest"
        nt.links.new(at.outputs["Vector"], sep.inputs[0])
        rag = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", _noise4(nt, at.outputs["Vector"], BK.value(S, nt, lambda _g: 0.0), 26, 4, 0.6), 0.5), 4 * edge)
        high = BK.math_(nt, "ADD", BK.value(S, nt, level), rag)
        wet = BK.math_(nt, "DIVIDE", BK.math_(nt, "SUBTRACT", high, sep.outputs[2]), 0.016, clamp=True)
        for name, goal, kind in (("Base Color", (dark, dark, dark * 1.04, 1), "RGBA"), ("Roughness", shine, "FLOAT")):
            sock = p.inputs[name]
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = kind
            a, b, o = (6, 7, 2) if kind == "RGBA" else (2, 3, 0)
            if kind == "RGBA":
                mix.blend_type = "MULTIPLY"
            if sock.links:
                nt.links.new(sock.links[0].from_socket, mix.inputs[a])
            else:
                mix.inputs[a].default_value = sock.default_value
            mix.inputs[b].default_value = goal
            nt.links.new(wet, mix.inputs[0])
            nt.links.new(mix.outputs[o], sock)
    ev.done.add("surface")
