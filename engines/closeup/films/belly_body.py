"""Người của phim `belly`: anh nhảy tháp (người thật: không bao giờ thấy mặt), Max trượt chân ở bể bơi, cô nhảy cầu. Dáng nằm phẳng, dáng chui nước, đường rơi."""
import contextlib
import math

import act
import moves
import numpy as np
from mathutils import Matrix, Vector
from moves import mood
from moves_core import _hang, _pose, STAND_Z, trunk

G, FPS = 9.81, 30.0
ACE = {"build": "man", "skin": "#c89070", "hair": "#4a3626", "hairdo": "short", "top": "longsleeve:#c63a1e", "bottom": "leggings:#1b2230", "shoes": "bare"}
MAX = {"build": "man", "skin": "#c58c66", "hair": "#1d130d", "hairdo": "short", "top": "tee:#e8b23a", "bottom": "shorts:#1f4f66", "shoes": "bare"}
DIVER = {"build": "woman", "skin": "#a8714c", "hair": "#17100b", "hairdo": "bun", "top": "longsleeve:#d8452e", "bottom": "leggings:#141a33", "shoes": "bare"}
MEDIC = {"build": "woman", "skin": "#8a5a3c", "hair": "#1a120d", "hairdo": "ponytail", "top": "polo:#1d3557", "bottom": "trousers:#20242c", "shoes": "sneakers:#e6e6e2", "gloves": "#3b6ea8"}
UP = Vector((0, 0, 1))


def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease(g, a, b):
    return st((g - a) / max(1e-6, b - a))


def path(rows):
    """Đường êm qua các mốc [(khung, số | bộ số)]."""
    fs = np.array([r[0] for r in rows], float)
    vs = np.array([tuple(r[1]) if isinstance(r[1], (tuple, list, Vector)) else (r[1],) for r in rows], float)
    if vs.shape[1] == 1:
        return lambda g: float(moves.pchip(fs, vs, g)[0])
    return lambda g: Vector(moves.pchip(fs, vs, g))


def arms(pose, out, fwd, up, *, had=(0, 0, 1), hap=(0, -1, 0), curl=0.12, bend=1.0, elbow=(1.0, 0.1, 0.1)):
    """Hai tay theo hướng (ngang ra ngoài, ra trước, lên) tính từ vai; bend 1 = duỗi hết cỡ."""
    c = trunk(pose)[2]
    r = c.to_3x3()
    s = dict(pose)
    for q, x in (("R", -1), ("L", 1)):
        d = (r @ Vector((x * out, -fwd, up))).normalized()
        s |= {f"ha{q}": c @ moves.J[f"sh{q}"] + d * 0.545 * bend, f"had{q}": (r @ Vector((x * had[0], had[1], had[2]))).normalized(), f"hap{q}": (r @ Vector((x * hap[0], hap[1], hap[2]))).normalized(),
              f"pol{q}": Vector((x * elbow[0], elbow[1], elbow[2])), f"curl{q}": curl, f"on{q}": 0.0}
    return s


def flat(knee=0.10, arch=5.0, **kw):
    """Dáng nằm phẳng của anh nhảy tháp, viết lúc đứng thẳng: hai tay vươn ra trước đầu hơi mở, thân ưỡn nhẹ, gối hơi gập."""
    s = _pose((0, -0.02, STAND_Z), (-1, 0, 0), (-arch * 0.5, 0, 0), (-arch, 0, 0), sole=0.0, look=(0, -2.2, 3.4), splay=(10, 10))
    s |= {"ftR": (-0.12, 0.02 + knee, 0.10), "ftrR": (62, 8, 0), "ftL": (0.12, 0.02 + knee * 1.3, 0.11), "ftrL": (62, -8, 0)}
    return arms(s, **{"out": 0.30, "fwd": 0.10, "up": 1.0, "bend": 0.93, **kw})


def spear(**kw):
    """Dáng chui nước: người duỗi thẳng như mũi tên, hai tay kẹp tai, mũi chân duỗi."""
    s = _pose((0, -0.02, STAND_Z), (0, 0, 0), (0, 0, 0), (-2, 0, 0), sole=0.0, look=(0, -1.5, 3.6), splay=(2, 2))
    s |= {"ftR": (-0.055, 0.02, 0.085), "ftrR": (68, 4, 0), "ftL": (0.055, 0.02, 0.085), "ftrL": (68, -4, 0), "toeR": 0.5, "toeL": 0.5}
    return arms(s, **{"out": -0.20, "fwd": 0.12, "up": 1.0, "curl": 0.04, "elbow": (0.9, 0.35, 0.0), **kw})


def splat(k=1.0):
    """Ngã sấp hoảng hốt: tay xoè, chân doãi lệch nhau, ngẩng đầu."""
    s = _pose((0, -0.02, STAND_Z), (-4, 0, 3), (-5, 0, 2), (-8, 0, -2), sole=0.0, look=(0.2, -1.5, 2.6), splay=(20, 14))
    s |= {"ftR": (-0.26, 0.10, 0.12), "ftrR": (55, 14, 0), "ftL": (0.20, 0.34, 0.36), "ftrL": (70, -12, 0)}
    return _hang(s, R={"flex": 14, "abd": 84 * k, "elbow": 30, "inward": 40, "pro": 70, "wrist": -24}, L={"flex": 6, "abd": 92 * k, "elbow": 40, "inward": 60, "pro": 70, "wrist": -28})


def merge(a, b, w, lag=0.0):
    """Tư thế a → b theo w(khung); trả về bảng drive. Bàn tay xoay theo đường ngắn nhất."""
    names = [k for k in a if k in b and k[:2] != "at" and k not in act.FACE]

    def fn(k):
        if k[:3] in ("had", "hap"):
            q = k[3]
            return lambda f: (1.0, moves.wrist_turn(a[f"had{q}"], a[f"hap{q}"], b[f"had{q}"], b[f"hap{q}"], w(f))[k[:3] == "hap"])
        x, y = np.array(act.flat(a[k]), float), np.array(act.flat(b[k]), float)
        return lambda f: (1.0, list(x + (y - x) * w(f - lag * (k[:2] in ("ha", "po", "cu")))))
    return {k: fn(k) for k in names}


def tilt(pitch, yaw=0.0, roll=0.0):
    """Hướng thân: pitch 0 = đứng, 90 = nằm sấp đầu hướng −y, 180 = cắm đầu."""
    return (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Rotation(math.radians(pitch), 4, "X"))


HIP = Vector((0, -0.05, 0.93))


def stay(mx):
    """Gốc đứng yên cho người không di chuyển."""
    return lambda _g: mx


def hung(at, pitch, yaw=0.0, roll=0.0, pivot=HIP):
    """Gốc của người: điểm `pivot` (hông) nằm ở at(khung), thân nghiêng pitch(khung)."""
    num = lambda v, g: v(g) if callable(v) else v  # noqa: E731
    return lambda g: Matrix.Translation(at(g)) @ tilt(num(pitch, g), num(yaw, g), num(roll, g)) @ Matrix.Translation(-pivot)


def buffet(k=1.0, seed=2.0):
    """Gió đập: tay chân run nhẹ, đầu lắc."""
    n = lambda i, f, hz=1.0: moves.wob(f / FPS * hz, seed + i)  # noqa: E731
    d = {f"+ha{q}": (lambda f, i=i: (k, (0.010 * n(i, f, 5), 0.010 * n(i + 2, f, 6), 0.012 * n(i + 4, f, 4)))) for i, q in enumerate("RL")}
    d |= {f"+ft{q}": (lambda f, i=i: (k, (0.012 * n(i + 6, f, 3), 0.018 * n(i + 8, f, 4), 0.008 * n(i + 9, f, 3)))) for i, q in enumerate("RL")}
    return {**d, "+headr": lambda f: (k, (1.6 * n(11, f, 4), 1.2 * n(12, f, 3), 0))}


@contextlib.contextmanager
def one_finger(side="R", deg=5.0):
    """Trong khối này bàn tay `side` chỉ duỗi ngón trỏ (bộ xương chung chỉ có một số cho cả bàn tay)."""
    old = act.Actor._digits

    def new(self, D, kind, q, parent, bend, roll=0.0):
        if kind == "f" and q == side:
            old(self, D, kind, q, parent, lambda k, i: (deg if i else deg * 0.6, None) if k == 1 else bend(k, i), roll)
        else:
            old(self, D, kind, q, parent, bend, roll)
    act.Actor._digits = new
    try:
        yield
    finally:
        act.Actor._digits = old


def outline(S, who, g, n=180, pad=0.02, z=0.0):
    """Hình chiếu của người xuống mặt nước ở khung g: (hàm khoảng cách tới thân (X, Y) → mét, mép (n, 3), hướng ra ngoài)."""
    b = lambda bone, j: S.bone(who, bone, g) @ moves.J[j]  # noqa: E731
    seg = [(b("pelvis", "pelvis"), b("chest", "chest"), 0.165), (b("chest", "chest"), b("chest", "neck"), 0.175), (b("chest", "neck"), b("head", "top"), 0.085)]
    for q in "RL":
        seg += [(b(f"thigh{q}", f"hip{q}"), b(f"thigh{q}", f"knee{q}"), 0.088), (b(f"shin{q}", f"knee{q}"), b(f"shin{q}", f"ankle{q}"), 0.058), (b(f"foot{q}", f"ankle{q}"), b(f"foot{q}", f"ball{q}"), 0.045),
                (b(f"arm{q}", f"sh{q}"), b(f"arm{q}", f"el{q}"), 0.055), (b(f"fore{q}", f"el{q}"), b(f"fore{q}", f"wr{q}"), 0.045), (b(f"hand{q}", f"wr{q}"), b(f"hand{q}", f"ha{q}"), 0.045)]
    A = np.array([(s[0].x, s[0].y) for s in seg])
    B = np.array([(s[1].x, s[1].y) for s in seg])
    r = np.array([s[2] for s in seg])

    def far(X, Y):
        p = np.stack([np.asarray(X, float), np.asarray(Y, float)], -1)[..., None, :]
        ab = B - A
        t = np.clip(((p - A) * ab).sum(-1) / np.maximum((ab ** 2).sum(-1), 1e-9), 0, 1)
        d = np.linalg.norm(p - A - t[..., None] * ab, axis=-1) - r
        k = 0.05
        return -k * np.log(np.exp(-d / k).sum(-1))                                 # hợp mềm: kẽ tay, kẽ chân không thành khe
    c = (A[:3].mean(0) + B[:3].mean(0)) / 2
    a = np.arange(n) / n * math.tau
    ray = np.stack([np.cos(a), np.sin(a)], 1)
    rs = np.linspace(0.02, 1.9, 380)
    grid = far(c[0] + ray[:, :1] * rs, c[1] + ray[:, 1:] * rs)
    last = np.array([rs[np.nonzero(row < pad)[0][-1]] if (row < pad).any() else 0.05 for row in grid])
    soft = np.array([np.mean([last[(i + k) % n] for k in range(-2, 3)]) for i in range(n)])
    xy = c + ray * soft[:, None]
    t = np.roll(xy, -1, 0) - np.roll(xy, 1, 0)
    out = np.stack([t[:, 1], -t[:, 0]], 1)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    return far, np.column_stack([xy, np.full(n, z)]), np.column_stack([out, np.zeros(n)])


__all__ = ["ACE", "arms", "buffet", "DIVER", "ease", "flat", "HIP", "hung", "MAX", "MEDIC", "merge", "mood", "one_finger", "outline", "path", "spear", "splat", "st", "stay", "tilt"]
