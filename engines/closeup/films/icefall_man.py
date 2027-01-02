"""Người của phim `icefall`: bám mép băng, ướt sũng, đạp chân, trườn, lăn, bò.

Mọi toạ độ viết như thể người quay mặt về −y và ra ở mép trước (y ≈ −0,42). turned=True: xoay cả người 180° quanh tâm hố (đã quay lại phía dấu chân, +y)."""
import math
from functools import lru_cache
from types import SimpleNamespace as NS

import beats
import belly_body as B
import bpy
import events
import icefall_kit as K
import moves
import real
from mathutils import Matrix, Vector
from moves_core import _pose, STAND_Z

MAN = {"build": "man", "skin": "#cf9a76", "hair": "#241811", "hairdo": "short", "beard": "stubble", "top": "parka:#d08a16", "bottom": "jeans:#2c3e57", "shoes": "boots:#3a2a1e", "gloves": "#7c2a22"}
SIDES = {"R": -1, "L": 1}
CHEST = Vector((0, -0.05, 1.20))                                                   # mốc đặt người: giữa ngực
TURN = Matrix.Translation((0, 2 * K.MID[1], 0)) @ Matrix.Rotation(math.pi, 4, "Z")
num = lambda v, g: v(g) if callable(v) else v  # noqa: E731


def flutter(amp=0.13, rate=0.11, *, back=0.06, bend=0.10, point=40.0, seed=0.0):
    """Hai chân đạp so le. amp, rate, back (chân để lệch ra sau), bend (gối co) có thể là hàm(khung); rate hằng số."""
    def fn(g, x):
        ph = (g * rate if not callable(rate) else rate(g)) + seed + (0 if x < 0 else math.pi)
        a, b = num(amp, g), num(bend, g)
        y = num(back, g) + a * math.sin(ph)
        z = 0.905 - math.sqrt(max(0.01, 0.800 ** 2 - (y + 0.05) ** 2))                 # bàn chân đi theo cung quanh khớp hông: chân gần thẳng, đá từ hông như bơi thật
        return Vector((x * 0.105, y, z + b * (0.5 + 0.5 * math.cos(ph)))), (num(point, g) + 16 * math.cos(ph) * min(1, a / 0.1), -x * 5, 0)
    return fn


def still(r=(-0.11, 0.06, 0.12), lf=(0.13, 0.03, 0.11), point=55.0):
    """Hai chân duỗi nằm yên."""
    return lambda g, x: (Vector(r if x < 0 else lf), (point, -x * 12, 0))


def body(at, pitch, *, yaw=0.0, roll=0.0, hands=None, legs=None, look=None, arch=0.0, quake=0.5, gasp=(0.26, 2.0), seed=3, turned=False, curl=0.22):
    """Người có ngực ở at(khung), thân nghiêng pitch (0 đứng, 90 nằm sấp đầu về −y).

    hands = {"R": {"at": điểm cổ tay (khung), "had", "hap", "out", "down", "curl", "w"}}; look = điểm nhìn; arch = ưỡn lưng (độ)."""
    put, fix = (TURN if turned else Matrix()), (lambda v: v if callable(v) else (lambda _g: v))
    loc = B.hung(fix(at), pitch, yaw, roll, pivot=CHEST)
    root = lru_cache(None)(lambda g: put @ loc(g))
    inv = lru_cache(None)(lambda g: root(g).inverted() @ put)
    turn3 = lru_cache(None)(lambda g: inv(g).to_3x3())
    m = moves.Move(_pose((0, -0.02, STAND_Z), splay=(8, 8), curl=curl), {}, root)
    bow, legs = fix(arch), legs or flutter()
    shake = lambda g, a: num(quake, g) * math.sin(g * 1.95 + a) * (0.55 + 0.45 * math.sin(g * 0.21 + a))  # noqa: E731   — run vì lạnh
    drv = {"pelr": lambda g: (1.0, (bow(g) * 0.35, 0, 0)), "sp": lambda g: (1.0, (-bow(g) * 0.55, 0, 0)),
           "ch": lambda g: (1.0, (-bow(g) * 0.80 - gasp[1] * math.sin(g * gasp[0] + seed) + 0.35 * shake(g, 0), 0.25 * shake(g, 2), 0)),
           "+headr": lambda g: (1.0, (0.9 * shake(g, 1), 0.7 * shake(g, 3), 0))}
    for q, x in SIDES.items():
        drv |= {f"ft{q}": lambda g, x=x: (1.0, legs(g, x)[0]), f"ftr{q}": lambda g, x=x: (1.0, legs(g, x)[1])}
    if look is not None:
        drv["look"] = lambda g: (1.0, tuple(inv(g) @ Vector(num(look, g))))
    m = m.but(**drv)
    for q, h in (hands or {}).items():                                            # nhịp tay: mốc tay (lấy đà, chạm, giữ) do từng cảnh đưa vào qua h["at"]
        x = SIDES[q]
        had, hap, down = (h.get(k, d) for k, d in (("had", (-x * 0.45, -0.9, -0.02)), ("hap", (0, 0, -1)), ("down", (x * 1.0, 0.1, -0.12))))
        m = m.but(**moves.hand_on(lambda g, h=h: put @ Vector(num(h["at"], g)), q, had=lambda g, v=had: turn3(g) @ Vector(num(v, g)), hap=lambda g, v=hap: turn3(g) @ Vector(num(v, g)),
                                  root=root, body=m.pose, down=down, out=h.get("out", 0.6), curl=h.get("curl", curl), hold=False, w=h.get("w")))
    m.put = put
    return m


def rest(reach=0.60, wide=0.27, y=-0.16, z=0.074, **kw):
    """Hai cẳng tay nằm trên mặt băng."""
    return {q: {"at": (x * wide, y - reach - 0.02 * x, z), **kw} for q, x in SIDES.items()}


def hang(*, bob=None, pitch=11.0, y=-0.20, z=-0.10, hands=None, look=(0, -4, 0.25), **kw):
    """Đứng nước, ngực tì mép băng, tay trên băng."""
    bob = bob or (lambda g: 0.006 * math.sin(g * 0.13))
    return body(lambda g: Vector((0, y, z + bob(g))), pitch, hands=hands or rest(), look=look, **kw)


def mood(at, **kw):
    """Đèn mặt một bên theo D-068."""
    return real.mood(bpy.context.scene, Vector(at), **kw)


def _shiver_ease(u):
    return beats.ease(u)


def hero(S, m, keys, *, seed=3, look=None, name="man"):
    return S.person(name, look={**MAN, **(look or {})}, seed=seed, keys=keys, **m)


def wet(S, level=1.36, who="man", ev=None):
    """Áo quần ướt sũng tới `level` (mét theo dáng đứng, số hoặc hàm(khung)), tóc bết."""
    fn = level if callable(level) else (lambda _g: level)
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and f"{who}:" in o.name and o.data.attributes.get("rest") and not any(k in o.name for k in ("skin", "eye", "lash", "brow", "tooth", "gum", "socket", "sclera", "cavity", "hair"))]:
        events.soak(S, ob, ev or NS(done=set()), fn, dark=0.50, shine=0.30, edge=0.05)
    for m in bpy.data.materials:
        if f"{who}:" in m.name and "hair" in m.name and m.use_nodes:
            for p in (n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"):
                p.inputs["Coat Weight"].default_value = 0.15


__all__ = ["B", "CHEST", "MAN", "TURN", "body", "flutter", "hang", "hero", "rest", "still", "wet"]
