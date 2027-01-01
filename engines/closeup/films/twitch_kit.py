"""Đồ nghề của phim `twitch` (giật mình khi ngủ): người ngủ, dáng nằm, cú đá, gối, chăn."""
import math

import belly_body as B
import blanket
import moves
import numpy as np
import places_kit as P
import props as Q
from mathutils import Matrix, Vector
from moves_core import _hang, _pose, fold, STAND_Z, trunk
from places_kit import fabric, fbm
from props import Kit

ease, path, st = B.ease, B.path, B.st
BED = (-1.30, 1.34, 0.50, 1.60, 2.00)                                              # tâm x, y, mặt nệm, rộng, dài (phòng ngủ chung)
NOA = {"build": "man", "skin": "#b98563", "hair": "#1c130d", "hairdo": "short", "top": "tee:#7d95a8", "bottom": "joggers:#3a3f4a", "shoes": "bare", "tuck": 0.036}
BACK = 0.162                                                                       # từ trục thân tới lưng


def supine(hands="side", knee=0.0, **more):
    """Nằm ngửa, viết như lúc đứng: đầu hơi cúi vì có gối, bàn chân đổ ra ngoài, tay buông."""
    s = _pose((0, -0.02, STAND_Z), (0, 0, 0), (0, 0, 0), (4, 0, 0), sole=0.0, look=(0.25, -3.4, 2.5), splay=(26, 22))
    s |= {"ftR": (-0.150, -0.020 - 0.30 * knee, 0.075 + 0.16 * knee), "ftrR": (34 - 14 * knee, 10, 0), "ftL": (0.140, -0.012, 0.070), "ftrL": (32, -8, 0)}
    if hands == "side":
        s = _hang(s, R={"flex": -4, "abd": 24, "elbow": 26, "inward": 6, "pro": 66, "wrist": 4}, L={"flex": -4, "abd": 20, "elbow": 20, "inward": 4, "pro": 60, "wrist": 4})
    elif hands == "chest":                                                         # một tay đặt trên bụng, tay kia buông
        s = _hang(s, R={"flex": -4, "abd": 24, "elbow": 26, "inward": 6, "pro": 66, "wrist": 4}, L={"flex": 4, "abd": 26, "elbow": 88, "inward": 62, "pro": 82, "wrist": 0})
    elif hands == "up":                                                            # tay trái gác cạnh gối, lòng bàn tay úp xuống nệm
        s = _hang(s, R={"flex": -4, "abd": 24, "elbow": 26, "inward": 6, "pro": 66, "wrist": 4}, L={"flex": -4, "abd": 38, "elbow": 100, "inward": -40, "pro": 60, "wrist": 0})
        s |= {"haL": (0.385, 0.047, 1.335), "hadL": (-0.10, 0.05, 1.0), "hapL": (0.0, 1.0, 0.05), "polL": fold(trunk(s)[2], "L", None, (0.45, 0.30, -1.0), 0.35)}
    return {**s, "curlR": 0.42, "curlL": 0.40, **more}


def lying(at, yaw=0.0, roll=0.0, pitch=-90.0):
    """Gốc của người nằm ngửa: at = điểm giữa hông trên mặt nệm (đầu hướng +y khi yaw = 0)."""
    fn = at if callable(at) else (lambda _g: Vector(at))
    return B.hung(lambda g: fn(g) + Vector((0, 0, BACK)), pitch, yaw, roll)


def breath(k=1.0, slow=4.6):
    """Nhịp thở khi ngủ: ngực và bụng nâng chậm."""
    b = lambda g: 0.5 - 0.5 * math.cos(math.tau * g / 30 / slow)  # noqa: E731
    return {"+ch": lambda g: (k, (-2.2 * b(g), 0, 0)), "+sp": lambda g: (k, (1.2 * b(g), 0, 0))}


def kick(f0, k=1.0, side="R"):
    """Cú giật khi ngủ: hông, gối gập và duỗi trong 5–6 khung, tay giật theo, rồi rơi về chỗ cũ. Trả về drive cộng thêm."""
    t = lambda g: (g - f0) / 30  # noqa: E731
    p = lambda g: 0.0 if t(g) <= 0 else st(t(g) / 0.10) * (1 - st((t(g) - 0.16) / 0.34))  # noqa: E731
    q = lambda g: 0.0 if t(g) <= 0.12 else math.exp(-(t(g) - 0.12) / 0.10) * math.sin((t(g) - 0.12) * 34) * 0.25  # noqa: E731
    o, x = "L" if side == "R" else "R", -1 if side == "R" else 1
    return {f"+ft{side}": lambda g: (k, (x * 0.02 * p(g), -0.40 * p(g) + 0.03 * q(g), 0.30 * p(g))), f"+ftr{side}": lambda g: (k, (-22 * p(g), 0, 0)),
            f"+ft{o}": lambda g: (k, (0, -0.07 * p(g - 1), 0.05 * p(g - 1))), "+pelr": lambda g: (k, (5 * p(g), -x * 4 * p(g), 0)), "+ch": lambda g: (k, (9 * p(g - 1), 0, 3 * p(g))),
            "+haR": lambda g: (k, (-0.03 * p(g), -0.10 * p(g - 1), 0.06 * p(g))), "+haL": lambda g: (k, (0.03 * p(g), -0.13 * p(g - 2), 0.08 * p(g))), "+headr": lambda g: (k, (-9 * p(g - 1), 0, 4 * p(g)))}


def pillow(name, at, yaw=0.0, *, dent=0.045, size=(0.70, 0.44, 0.192), color=(0.62, 0.605, 0.57)):
    """Gối thật: bốn góc nhọn, mặt phồng, lõm chỗ đầu nằm, nhăn quanh mép. at = tâm đáy gối."""
    u, v = np.meshgrid(np.linspace(-1, 1, 64), np.linspace(-1, 1, 44), indexing="ij")
    puff = np.clip((1 - u ** 4) * (1 - v ** 4), 0, 1) ** 0.42
    x, y = u * size[0] / 2 * (1 - 0.07 * (1 - v ** 2) ** 2 * 0 - 0.05 * v ** 2 * (1 - np.abs(u) ** 6)), v * size[1] / 2 * (1 - 0.08 * (1 - np.abs(v) ** 6) * u ** 2)
    n = fbm(u * 2.4, v * 2.0, 5, 11) - 0.5
    rim = np.exp(-((1 - np.maximum(np.abs(u), np.abs(v))) / 0.16) ** 2)
    top = size[2] * 0.62 * puff + 0.022 * n * puff + 0.010 * rim * np.sin(26 * (u + v)) * puff - dent * np.exp(-((u / 0.42) ** 2 + (v / 0.62) ** 2))
    low = -size[2] * 0.38 * puff ** 0.8
    m, k = fabric(name, color, 420), Kit()
    k.grid(np.stack([x, y, top + size[2] * 0.38], 2), m).grid(np.stack([x, y, low + size[2] * 0.38], 2)[:, ::-1], m)
    ob = k.ob(name)
    ob.matrix_basis = Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z")
    return ob


def duvet(name="duvet_cloth"):
    return fabric(name, (0.50, 0.50, 0.49), 260), fabric(f"{name}_in", (0.30, 0.36, 0.42), 260)


_ = (blanket, moves, P, Q)
