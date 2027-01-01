"""Khói ống gió: các sợi khói thật sự trôi trong trường gió quanh quả bóng, tính bằng hàm dòng rồi in thành một dải ảnh chiếu lên tấm phẳng cắt dọc giữa bóng
(đúng cách phòng thí nghiệm rọi màn sáng để chụp dòng khí).

Đơn vị trong phép tính: bán kính bóng = 1, gió thổi theo +y. Trước bóng là dòng thế quanh trụ tròn; sau bóng là vùng xoáy có bề ngang `wide` (bóng trơn: rời
sớm, vùng xoáy rộng; bóng lõm: ôm thêm một đoạn, vùng xoáy hẹp), hai mép cuộn thành xoáy trôi theo gió."""
import copy
import hashlib
import math
import os
import tempfile

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix


class Flow:
    """wide: nửa bề ngang vùng xoáy. sep: chỗ khí rời mặt bóng (y). churn: độ mạnh xoáy. skin: xoáy lăn tăn sát mặt (bóng lõm). lift: gió bị bẻ xuống sau bóng quay."""

    def __init__(self, wide=1.18, sep=-0.05, churn=0.85, skin=0.0, lift=0.0, u=0.11, seed=3):
        self.wide, self.sep, self.churn, self.skin, self.lift, self.u = wide, sep, churn, skin, lift, u
        rng = np.random.default_rng(seed)
        self.jit, self.amp, self.small = rng.uniform(-1, 1, (64, 3)), rng.uniform(0.7, 1.25, 64), rng.uniform(-1, 1, (64, 4))

    def edge(self, y):
        """Nửa bề ngang của "vật" mà gió ngoài phải vòng qua: nửa trước là bóng, sau điểm rời là vùng xoáy."""
        ball = np.sqrt(np.maximum(1 - np.clip(y, -1, 1) ** 2, 0.0))
        s = np.clip((y - self.sep) / 1.5, 0, 1)
        h0 = math.sqrt(1 - self.sep ** 2)
        return np.where(y < self.sep, ball, h0 + (self.wide - h0) * s * s * (3 - 2 * s))

    def bend(self, y):
        return -0.62 * self.lift * (np.sqrt(y * y + 1) - 1)

    def eddies(self, t):
        """(y, z, sức, cỡ) của các xoáy ở thời điểm t."""
        out = []
        if self.churn:
            gap, run = 0.62, 9.0
            for k in range(int(run / gap)):
                d = (k * gap + 0.55 * self.u * t) % run
                i, side = int(k) % 64, 1 if k % 2 else -1
                a = self.churn * self.amp[i] * min(1.0, d / 1.1) * min(1.0, max(0.0, run - d) / 1.5)
                y, s = self.sep + 0.15 + d, 0.20 + 0.075 * min(d, 4.0)
                out.append((y, side * self.wide * (0.78 + 0.10 * self.jit[i, 0]) * min(1.0, 0.75 + d * 0.2), -side * a, s))
                out.append((y + 0.25 * self.jit[i, 1], self.wide * 0.62 * self.jit[i, 2] + 0.10 * math.sin(t * 0.05 + i), 0.95 * a * (1 if self.small[i, 0] > 0 else -1), s * 0.62))
        return out

    def vel(self, y, z, t, eddies):
        yp = np.maximum(y, 0.0)
        c, dc = self.bend(yp), -0.62 * self.lift * yp / np.sqrt(yp * yp + 1)                         # sau bóng quay, cả luồng lệch xuống
        q = z - c
        r2 = np.maximum(y * y + q * q, 0.98)
        uy = 1 - (q * q * -1 + y * y) / r2 ** 2                                    # trụ tròn
        uz = -2 * y * q / r2 ** 2
        back = y > 0 if self.sep <= 0 else y > self.sep
        h, e = self.edge(y), 0.02
        dh = (self.edge(y + e) - self.edge(y - e)) / (2 * e)
        a = np.maximum(np.abs(q), h * 0.999)
        by, bz = 1 + (h / a) ** 2 * np.clip(1.35 - 0.22 * np.maximum(y, 0), 0.25, 1), 2 * h * dh / a * np.sign(q)
        m = np.clip((y - max(self.sep, 0) + 0.10) / 0.35, 0, 1)
        uy, uz = uy * (1 - m) + by * m, uz * (1 - m) + bz * m
        inside = back & (np.abs(q) < h)
        k = np.clip(np.abs(q) / np.maximum(h, 1e-3), 0, 1)
        uy, uz = np.where(inside, -0.14 + 0.95 * k ** 2.4, uy), np.where(inside, 0.0, uz)
        if self.lift:                                                              # bóng quay ngược: trên nhanh, dưới chậm
            rr = np.sqrt(r2)
            uy, uz = uy + self.lift * 0.75 * q / rr ** 2, uz - self.lift * 0.75 * y / rr ** 2
        uz = uz + dc * np.maximum(uy, 0)
        for ey, ez, g, s in eddies:
            dy, dz = y - ey, z - ez - self.bend(max(ey, 0.0))
            w = np.exp(-(dy * dy + dz * dz) / (2 * s * s)) * g / s
            uy, uz = uy - dz * w, uz + dy * w
        if self.skin:                                                              # lớp khí sát mặt lăn tăn vì vết lõm
            rr, th = np.sqrt(y * y + q * q), np.arctan2(q, -y)
            near = np.exp(-((rr - 1.075) / 0.055) ** 2) * (np.abs(th) > 0.55)
            ph = 13.0 * np.abs(th) - 1.05 * self.u * t * 6.0
            n = self.skin * near * (np.sin(ph) + 0.6 * np.sin(1.73 * ph + 1.0))
            uy, uz = uy - n * np.cos(th), uz + n * np.sin(th)
        return uy * self.u, uz * self.u


def _step(fl, y, z, t, dt):
    ed = fl.eddies(t)
    a, b = fl.vel(y, z, t, ed)
    c, d = fl.vel(y + a * dt / 2, z + b * dt / 2, t, ed)
    y, z = y + c * dt, z + d * dt
    r = np.sqrt(y * y + z * z)
    k = np.where(r < 1.012, 1.012 / np.maximum(r, 1e-6), 1.0)
    return y * k, z * k, np.hypot(c, d) / fl.u


def _blur(a, s):
    n = int(3 * s + 1)
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        a = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, a)
    return a


def film(name, frames, flow, *, lines, box, px=150, heat=0.0, soft=1.0, puff=0.0, gain=1.0, lead=110, to=None):
    """In ảnh khói cho từng khung hình cần dựng. lines = cao độ các vòi khói (đầu gió). box = (y0, y1, z0, z1). heat = tô theo tốc độ (nhanh lạnh, chậm ấm).
    to = (dòng khác, khung bắt đầu, khung xong): đổi dần từ dòng này sang dòng kia."""
    key = hashlib.md5(repr((flow.wide, flow.sep, flow.churn, flow.skin, flow.lift, flow.u, to and (sorted((k, v) for k, v in vars(to[0]).items() if isinstance(v, float | int)), to[1:]), list(map(float, lines)), box, px, heat, soft, puff, gain, lead,
                            open(__file__, "rb").read())).encode()).hexdigest()[:12]
    root = os.path.join(tempfile.gettempdir(), "forward_smoke", f"{name}_{key}")
    os.makedirs(root, exist_ok=True)
    todo = {f for f in frames if not os.path.exists(os.path.join(root, f"s_{f:04d}.png"))}
    if not todo:
        return root
    w, h = int((box[1] - box[0]) * px), int((box[3] - box[2]) * px)
    rng, lines = np.random.default_rng(5), np.asarray(lines, float)
    rate, start = 36, -max(3.0, -box[0] + 0.3)
    th = np.concatenate([np.linspace(0.25, 0.98, 5), -np.linspace(0.25, 0.98, 5)]) * math.acos(max(-0.99, min(0.99, flow.sep)))     # khói rỉ ra sau lưng bóng: thấy khí quẩn
    back = np.stack([np.cos(th), np.sin(th)], 1) * 1.05
    y = z = born = np.zeros(0)
    lane = np.zeros(0, int)
    end, sub = box[1] + 0.3, 2
    im = bpy.data.images.new(f"{name}_buf", w, h, alpha=True, float_buffer=False)
    a0 = {k: getattr(flow, k) for k in ("wide", "sep", "churn", "skin", "lift")}
    now = copy.copy(flow)
    for f in range(min(frames) - lead, max(todo) + 1):
        if to:
            e = float(np.clip((f - to[1]) / max(1, to[2] - to[1]), 0, 1))
            e = e * e * (3 - 2 * e)
            for k, v in a0.items():
                setattr(now, k, v + (getattr(to[0], k) - v) * e)
        for q in range(sub):
            t = f + q / sub
            n = rate * len(lines) // sub
            i = np.arange(n) % len(lines)
            y = np.concatenate([y, start + now.u / sub * ((np.arange(n) // len(lines) + rng.uniform(0, 1, n)) / (n / len(lines)))])
            z = np.concatenate([z, lines[i] + rng.normal(0, 0.0035 * soft, n)])
            born, lane = np.concatenate([born, np.full(n, t)]), np.concatenate([lane, i])
            m = 110 if now.churn else 0
            j, far = rng.integers(0, len(back), m), rng.uniform(0, 1, m) < 0.45                    # gần nửa số khói thả giữa vùng xoáy cho đầy bên trong
            y = np.concatenate([y, np.where(far, now.sep + 1.9 + 0.5 * np.sin(j * 2.1) + 0.3 * np.sin(t * 0.07 + j), back[j, 0]) + rng.normal(0, 0.014, m)])
            z = np.concatenate([z, np.where(far, now.wide * 0.62 * np.sin(j * 1.7 + 0.4 + 0.03 * t), back[j, 1]) + rng.normal(0, 0.014, m)])
            born, lane = np.concatenate([born, np.full(m, t)]), np.concatenate([lane, np.full(m, 99)])
            y, z, v = _step(now, y, z, t, 1 / sub)
            wake = (y > now.sep) & (np.abs(z) < now.edge(y) * 1.25)
            z = z + np.where(wake, rng.normal(0, 0.0022, len(z)), 0.0)
            ok = (y < end) & (np.abs(z) < 6) & (t - born < 420)
            y, z, born, lane, v = y[ok], z[ok], born[ok], lane[ok], v[ok]
        if f not in todo:
            continue
        ix, iz = (y - box[0]) * px, (z - box[2]) * px
        on = (ix >= 0) & (ix < w - 1) & (iz >= 0) & (iz < h - 1)
        ix, iz, vv = ix[on], iz[on], v[on]
        a = 1.0 if not puff else 1 + puff * np.sin(born[on] * 0.55 + lane[on] * 0.3)
        a = a * (0.55 + 0.45 * np.minimum(vv, 2.2))                                 # chỗ khí chạy nhanh khói bị kéo thưa, bù lại cho sợi liền
        jx, jz = ix.astype(int), iz.astype(int)
        fx, fz = ix - jx, iz - jz
        den, warm = np.zeros((h, w)), np.zeros((h, w))
        c = np.clip((1.45 - vv) / 1.1, 0, 1)
        for ox, oz, wt in ((0, 0, (1 - fx) * (1 - fz)), (1, 0, fx * (1 - fz)), (0, 1, (1 - fx) * fz), (1, 1, fx * fz)):
            np.add.at(den, (jz + oz, jx + ox), wt * a)
            np.add.at(warm, (jz + oz, jx + ox), wt * a * c)
        s = 0.0085 * px * soft
        den, warm = _blur(den, s) + 0.35 * _blur(den, s * 3.2), _blur(warm, s) + 0.35 * _blur(warm, s * 3.2)
        full = rate / (now.u * px) / (s * 2.5)
        al = 1 - np.exp(-gain * 1.25 * den / full)
        c = heat * np.clip(warm / np.maximum(den, 1e-6), 0, 1)[..., None]
        cold, hot = np.array([0.80, 0.90, 1.0]), np.array([1.0, 0.62, 0.26])
        rgb = (1 - c) * (cold if heat else np.array([0.93, 0.96, 1.0])) + c * hot
        fade = np.minimum(1, np.minimum(np.arange(w), np.arange(w)[::-1]) / (0.10 * w)) * np.minimum(1, np.minimum(np.arange(h), np.arange(h)[::-1]) / (0.08 * h))[:, None]
        out = np.empty((h, w, 4), np.float32)
        out[..., :3], out[..., 3] = rgb, al * fade
        im.pixels.foreach_set(out.ravel())
        im.filepath_raw, im.file_format = os.path.join(root, f"s_{f:04d}.png"), "PNG"
        im.save()
    bpy.data.images.remove(im)
    return root


def _pane(name, m, r, box, x):
    y0, y1, z0, z1 = (q * r for q in box)
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for lp, q in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1)), strict=True):
        uv.data[lp.index].uv = q
    me.materials.append(m)
    ob = Q.put(name, me)
    ob.visible_shadow = False
    return ob


def sheet(S, name, flow, r, *, lines=None, box=(-2.8, 4.6, -2.2, 2.2), px=150, power=1.0, alpha=0.95, x=0.0, soft=0.09, **kw):
    """Tấm khói cắt dọc giữa quả bóng bán kính r (gốc tấm = tâm bóng); trả về vật để gắn theo bóng."""
    if lines is None:
        lines = np.linspace(-2.05, 2.05, 34)
    root = film(name, [int(g) for g in S.film], flow, lines=lines, box=box, px=px, **kw)
    m = R.solid(Q.tagged(name), (0.0, 0.0, 0.0), rough=1.0)
    nt = m.node_tree
    p, tx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexImage")
    p.inputs["Specular IOR Level"].default_value = 0.0
    im = bpy.data.images.load(os.path.join(root, f"s_{int(S.film[0]):04d}.png"))
    im.source, tx.image, tx.extension, tx.interpolation = "SEQUENCE", im, "CLIP", "Cubic"
    u = tx.image_user
    u.frame_start, u.frame_offset, u.frame_duration, u.use_auto_refresh = 1, int(S.film[0] - S.frames[0]), 100000, True
    k = nt.nodes.new("ShaderNodeMath")
    k.name, k.operation, k.inputs[1].default_value = "fade", "MULTIPLY", alpha
    nt.links.new(tx.outputs["Alpha"], k.inputs[0])
    nt.links.new(_edge(nt, k.outputs[0], soft), p.inputs["Alpha"])
    nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = power
    return _pane(name, m, r, box, x)


def _edge(nt, a, soft):
    """Nhân độ đậm với mép mềm: khói tan dần ở bốn cạnh, không lộ khung chữ nhật."""
    def op(kind, *vals):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate(vals):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    uv, sep = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], sep.inputs[0])
    for ax in ("X", "Y"):
        d = op("MINIMUM", sep.outputs[ax], op("SUBTRACT", 1.0, sep.outputs[ax]))
        r = nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Max"].default_value = soft
        nt.links.new(d, r.inputs["Value"])
        a = op("MULTIPLY", a, r.outputs["Result"])
    return a


def fade(S, ob, fn):
    """Đổi độ đậm của tấm khói theo khung phim."""
    S.value(ob.data.materials[0].node_tree.nodes["fade"].inputs[1], "default_value", fn)


def slab(S, name, flow, r, at, **kw):
    """Tấm khói nằm ngang (nhìn từ trên xuống): gió +y rẽ hai bên thân người. at(g) = tâm thân ở độ cao tấm."""
    ob = sheet(S, name, flow, r, **{"soft": 0.26, "power": 0.75, **kw})
    S.move(ob, lambda g: Matrix.Translation(at(g)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    return ob


BODY = {"wide": 1.12, "sep": 0.10, "churn": 0.85}
SMOOTH = {"wide": 1.22, "sep": -0.12, "churn": 0.95}
DIMPLED = {"wide": 0.52, "sep": 0.62, "churn": 0.62, "skin": 0.42}


def skin_lines(n=11, far=9, top=2.0):
    """Vòi khói dày ở giữa (những sợi sẽ ôm sát mặt bóng), thưa dần ra ngoài."""
    near = [0.02 + 0.34 * (i / (n - 1)) ** 1.4 for i in range(n)]
    out = [0.36 + (top - 0.36) * (i + 1) / far for i in range(far)]
    return sorted([-q for q in near + out] + near + out)


def pressure(S, name, flow, r, *, box=(-2.6, 4.2, -2.6, 2.6), px=70, power=0.55, alpha=0.8, x=0.02):
    """Bản đồ áp suất quanh bóng: đỏ = cao (trước mũi), xanh = thấp (hông và vùng xoáy sau lưng)."""
    w, h = int((box[1] - box[0]) * px), int((box[3] - box[2]) * px)
    Y, Z = np.meshgrid(np.linspace(box[0], box[1], w), np.linspace(box[2], box[3], h))
    vy, vz = flow.vel(Y, Z, 0.0, [])
    cp = np.clip(1 - (vy * vy + vz * vz) / flow.u ** 2, -1.3, 1.0)
    back = (Y > 0) & (np.abs(Z) < flow.edge(Y))
    cp = np.where(back, -0.85 * np.clip(1.25 - 0.20 * Y, 0, 1), cp)
    cp = _blur(cp, 0.07 * px)
    hi, lo = np.array([1.0, 0.16, 0.05]), np.array([0.04, 0.26, 1.0])
    out = np.empty((h, w, 4), np.float32)
    fade = np.minimum(1, np.minimum(np.arange(w), np.arange(w)[::-1]) / (0.34 * w)) * np.minimum(1, np.minimum(np.arange(h), np.arange(h)[::-1]) / (0.34 * h))[:, None]
    out[..., :3] = np.where(cp[..., None] > 0, hi, lo)
    out[..., 3] = np.clip(np.abs(cp) * 1.05 - 0.05, 0, 1) ** 1.25 * fade ** 1.4
    path = os.path.join(tempfile.gettempdir(), "forward_smoke", f"{name}_{os.getpid()}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = bpy.data.images.new(f"{name}_buf", w, h, alpha=True)
    im.pixels.foreach_set(out.ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    m = R.solid(Q.tagged(name), (0.0, 0.0, 0.0), rough=1.0)
    nt = m.node_tree
    p, tx, k = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeMath")
    p.inputs["Specular IOR Level"].default_value = 0.0
    tx.image, tx.extension = bpy.data.images.load(path), "CLIP"
    k.operation, k.inputs[1].default_value = "MULTIPLY", alpha
    nt.links.new(tx.outputs["Alpha"], k.inputs[0])
    nt.links.new(k.outputs[0], p.inputs["Alpha"])
    nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = power
    ob = _pane(name, m, r, box, x)
    return ob, k.inputs[1]
