"""Nhịp động tác theo tư thế mốc (D-067): lấy đà → chạm → lố nhẹ hoặc nén → ổn định, và cơ thể lệch nhịp (mắt, đầu, ngực, hông).

`keys` của đạo diễn đã qua lò xo của `act.Actor`; còn tay, đầu điều khiển bằng công thức (`hand_on`, `look` trong drive) đi thẳng tới đích
nên thiếu lấy đà và mọi phần cùng xoay một lúc. Dùng file này cho đúng các chỗ đó:

    go = beats.stroke(S.f("C05", "tap"), up=11, hold=6, hard=0.6)      # 0 = nghỉ, 1 = đúng khung chạm
    m = m.but("R", **moves.hand_on(beats.reach(REST, BUTTON, go, arc=(0, 0, 1)), "R", root=m["root"], body=m.pose))
    m = beats.alive(m, at=S.f("C05"))                                  # gọi SAU CÙNG, khi `look` đã đặt xong
"""

import math
from functools import lru_cache


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (10 - 15 * u + 6 * u * u)


def ring(t, hz=2.4, damp=5.0):
    """Dư âm quanh 0 sau t khung: bắt đầu bằng 0, vọt lên cao nhất 1 rồi tắt."""
    if t <= 0:
        return 0.0
    w = math.tau * hz / 30
    top = math.atan(w * damp) / w
    return math.exp(-t / damp) * math.sin(w * t) / (math.exp(-top / damp) * math.sin(w * top))


def stroke(hit, *, up=11, hold=8, down=14, wind=0.08, over=0.0, hard=0.3, ready=5):
    """Hàm(khung) của một động tác có đủ bốn mốc. Bằng 0 lúc nghỉ, bằng đúng 1 ở khung `hit`.

    ready khung lấy đà ngược −wind; up khung đi tới đích; hold khung ở lại; down khung về chỗ cũ (None = ở lại luôn).
    hard 0 = đưa tới nhẹ nhàng, 1 = đập mạnh (còn tăng tốc tới lúc chạm).
    over = lố qua đích bao nhiêu phần đường rồi về; chạm VẬT CỨNG thì phải để 0, không thì tay chìm vào vật."""
    go = hit - up

    def fn(g):
        if g <= go:
            return -wind * ease((g - go + ready) / ready)
        if g < hit:
            x = (g - go) / up
            return -wind + (1 + wind) * ((1 - hard) * ease(x) + hard * x ** 2.2)
        t = g - hit
        if down is None or t <= hold:
            return 1.0 + over * ring(t)
        a = 1.0 + over * ring(hold)
        t -= hold
        return a * (1 - ease(t / down)) - 0.4 * wind * ring(t - 0.8 * down) * ease((t - 0.8 * down) / 4)
    return fn


def reach(a, b, go, *, arc=(0, 0, 1), bulge=0.14):
    """Điểm bàn tay đi từ a tới b theo đường CONG (tay người không đi thẳng). a, b = điểm hoặc hàm(khung); go = `stroke(...)`; bulge = độ cong / độ dài."""
    fa, fb = (v if callable(v) else (lambda _g, v=v: v) for v in (a, b))
    n = math.sqrt(sum(c * c for c in arc)) or 1.0

    def fn(g):
        p, q, s = fa(g), fb(g), go(g)
        far = math.dist(p, q)
        c = min(1.0, max(0.0, s))
        k = 4 * c * (1 - c) * bulge * far / n
        return tuple(x + (y - x) * s + d * k for x, y, d in zip(p, q, arc, strict=True))
    return fn


def alive(m, *, at=None, lead=4, lag=4, chest=0.20, hips=0.07, blur=3):
    """Người quay đầu: mắt tới trước `lead` khung, ngực theo sau `lag` khung, hông sau nữa. m = moves.Move có `look` trong drive.

    at = khung đầu cảnh: hướng nhìn lúc đó là gốc, nên dáng đã đặt sẵn không bị xoay. Đầu vẫn nhìn đúng đích vì tính theo ngực mới."""
    pose = lru_cache(None)(lambda g: tuple(float(c) for c in m.pose(g)["look"]))

    def yaw(g):
        x, y, _z = pose(g)
        return math.degrees(math.atan2(x, -y))

    @lru_cache(None)
    def soft(g):
        return sum(yaw(g + d) for d in range(-blur, blur + 1)) / (2 * blur + 1)
    zero = lru_cache(None)(lambda: soft(at) if at is not None else 0.0)
    late = lambda g, n: max(-70.0, min(70.0, soft(g - n) - zero()))  # noqa: E731

    def eyes(g):
        p, q = pose(g), pose(g + lead)
        return 1.0, tuple(b - a for a, b in zip(p, q, strict=True))
    return m.plus({"+eyes": eyes, "+ch": lambda g: (1.0, (0.0, chest * late(g, lag), 0.0)), "+pelr": lambda g: (1.0, (0.0, hips * late(g, 2 * lag), 0.0))})
