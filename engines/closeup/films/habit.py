"""D-057 — phim "thói quen mất bao lâu": gom các sân khấu. Nhà: habit_home · phòng khám và toà nhà: habit_city · chuột và não: habit_lab · rạp phim: habit_cinema."""
from functools import wraps

import habit_cinema
import habit_city
import habit_home
import habit_lab
from act import FACE
from habit_beast import collar


def quick(fn):
    """Lò xo của mỗi người chỉ chạy tới hết đoạn đang dựng, không chạy cả phim (15 người: 50 giây còn khoảng 15)."""
    @wraps(fn)
    def run(S, **kw):
        total, person = S.total, S.person

        def one(*a, **k):
            said = {c for _f, row, _d in k.get("keys", ()) for c in row}           # nét mặt, hướng nhìn đã khoá tay thì thắng nét mặt đi kèm động tác
            k["drive"] = {c: v for c, v in (k.get("drive") or {}).items() if c.lstrip("+") not in said or c not in (*FACE, "look")}
            S.total = min(total, S.film[-1] + 60)
            try:
                man = person(*a, **k)
            finally:
                S.total = total
            if not S.ghost and not k.get("extra") and str((k.get("look") or {}).get("top", "")).startswith("hoodie"):
                collar(S, a[0])
            return man
        S.person = one
        return fn(S, **kw)
    return run


STAGES = {k: quick(v) for k, v in {**habit_home.STAGES, **habit_city.STAGES, **habit_lab.STAGES, **habit_cinema.STAGES}.items()}
