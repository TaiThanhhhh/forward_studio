"""Các phòng của phim `finger`: bàn gỗ cạnh cửa sổ (C01, C04, C13, C14), quán cà phê (C02, C03), phòng tập đàn (C11, C12)."""
import math

import beats
import events
import finger_kit as K
import moves
import places_in as places
import places_kit as P
import props_home as PH
from mathutils import Matrix, Vector

AT = Vector((-1.15, -0.85, 0.0))                                                   # chỗ người ngồi trong bếp: cửa sổ lớn ở ngay bên tay phải (−x)
HAND = Vector((-0.13, -0.335, 0.0))


def _bump(g, f, up=5, hold=3, down=6):
    """Một cái nhấc rồi hạ: 0 → 1 → 0."""
    return beats.ease((g - f) / up) * (1 - beats.ease((g - f - up - hold) / down))


def table(S):
    """Bàn tay thử trò ngón áp út: gồng mà không nhấc (C01, C04), thả ngón giữa ra thì nhấc được (C13), gõ nhịp rồi gập lại như đầu phim (C14)."""
    go, rises, c14, end = S.f("C13", "middle"), S.f("C13", "rises"), S.f("C14", 0), S.f("C14", 1.0)
    late = S.f("C13", 0) - 2
    tries = [S.f("C01", "finger") - 2, S.f("C01", "stuck") - 1, S.f("C01", "wrong") - 4, S.f("C04", "whats"), S.f("C04", "holding")]
    strain = lambda g: 0.0 if g > late else max(_bump(g, f, 5, 13, 8) for f in tries)  # noqa: E731
    open_ = lambda g: beats.ease((g - go) / 20) * (1 - beats.ease((g - end + 22) / 18)) if g > late else 0.0  # noqa: E731
    arc = lambda g: math.sin(math.pi * open_(g))  # noqa: E731
    drum = [S.f("C14", w) for w in ("time", "hand", "holding")]
    order = {4: 0, 3: 4, 2: 8, 1: 12}

    def tap(k):
        def u(g):
            if k == 3 and late < g < c14:
                return beats.ease((g - rises + 7) / 12) * (1 - beats.ease((g - c14 + 9) / 8))
            return max((0.62 * _bump(g, f + order[k] - 6, 5, 0, 4) for f in drum), default=0.0) if g >= c14 else 0.0
        return u

    def base(land):
        bent, flat = land(K.FOLD), land(K.FLAT)
        return lambda g: bent + (flat - bent) * open_(g)
    m = K.sit(3, at=tuple(AT), wrist=lambda g: 0.016 * arc(g) + 0.0015 * strain(g))
    mood = moves.mood
    eyes = tuple(AT + HAND + Vector((0.0, -0.13, K.TOP)))
    keys = [(S.film[0], {"look": eyes, **mood("curious", 0.8)}, 4), (S.f("C01", "nothings"), {"look": eyes, **mood("doubt", 0.8)}, 8),
            (late, {"look": eyes, **mood("focus", 0.7)}, 4), (rises, {"look": eyes, **mood("surprise", 0.7)}, 7), (c14 + 10, {"look": eyes, **mood("joy", 0.7)}, 12)]
    K.person(S, "mara", K.MARA, m, seed=3, keys=keys, base=base, rows={k: tap(k) for k in (1, 3, 4)}, strain=strain)
    at = AT + HAND + Vector((0, 0, K.TOP))
    S.track("hand", lambda _g: at + Vector((0.0, -0.10, 0.025)))
    S.track("knuckles", lambda _g: at + Vector((0.018, -0.088, 0.040)))
    S.track("wrist", lambda _g: at + Vector((0.0, 0.010, 0.034)))
    S.track("face", lambda g: S.joint("mara", "head", g))
    for f in (S.f("C01", "stuck") - 1,):
        events.happen(S, "grab", f, at + Vector((0.03, -0.17, 0)), 0.5).skip("surface", "đầu ngón dính yên trên gỗ, chính là ý của câu").done.add("body")      # ngón áp út gồng run (strain)
    if S.ghost:
        return
    places.kitchen(S, time="morning", season="spring", table=False)
    K.table(1.35, 0.78, name="table").location = (AT.x + 0.05, AT.y, 0)
    cup = PH.cup(S, color=(0.74, 0.70, 0.62))
    cup.matrix_world = Matrix.Translation((AT.x + 0.24, AT.y - 0.62, K.TOP)) @ Matrix.Rotation(-0.7, 4, "Z")
    P.soft((AT.x - 1.1, AT.y - 1.3, 1.75), tuple(at), 5.0, (1.0, 0.89, 0.74), 0.45)      # nắng cửa sổ xiên ngang mu tay: gân và khớp nổi khối
    P.soft((AT.x + 1.3, AT.y - 1.2, 1.5), tuple(at + Vector((0, 0.1, 0.3))), 1.4, (0.74, 0.85, 1.0), 1.2)


STAGES = {"table": table}
