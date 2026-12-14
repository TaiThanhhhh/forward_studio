"""PHẦN A3 — QA VÀNG `verb_motion`: phát hiện shot có động từ hành động trong VO nhưng nhân vật đứng yên cả shot."""
import math

from ...plan.verb_motion import detect_verbs
from ..types import Check

_CHAR_3D = frozenset({
    "creature", "adult", "kid", "child", "horse", "dog", "cat", "fox", "wolf",
    "bear", "rabbit", "pig", "cow", "sheep", "chicken", "bird", "duck",
    "penguin", "fish", "frog", "turtle", "dino", "dinosaur",
    "mannequin", "human3d", "runner3d", "runner", "lifter", "lifter3d", "scientist3d",
})


def _is_character(pr):
    if not isinstance(pr, dict):
        return False
    pt = str(pr.get("type") or "").lower()
    if pt in _CHAR_3D or pr.get("species"):
        return True
    if pt == "card2d":
        draw = str(pr.get("draw") or pr.get("icon") or "").lower()
        return draw.startswith("rig:") or draw == "human" or bool(pr.get("rig_human"))
    return False


def _character_is_moving(pr):
    for key in ("gait", "action", "pose", "anim"):
        v = str(pr.get(key) or "").strip().lower()
        if v and v not in ("idle", "stand", "none"):
            return True
    if pr.get("do") or pr.get("ride_of") or pr.get("attach"):
        return True
    pts = []
    if isinstance(pr.get("at"), list) and len(pr["at"]) >= 3:
        pts.append([float(x) for x in pr["at"][:3]])
    for k in pr.get("keys") or []:
        if not isinstance(k, dict):
            continue
        for key in ("gait", "action", "pose", "anim"):
            v = str(k.get(key) or "").strip().lower()
            if v and v not in ("idle", "stand", "none"):
                return True
        if isinstance(k.get("at"), list) and len(k["at"]) >= 3:
            pts.append([float(x) for x in k["at"][:3]])
    return len(pts) >= 2 and any(math.dist(a, b) > 0.08 for a, b in zip(pts, pts[1:]))


def check_verb_motion(csb):
    """QA VÀNG `verb_motion`: lời đọc có động từ hành động mà mọi nhân vật trong shot đều đứng yên."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    stalled = []
    for s in shots:
        vo = str(s.get("vo") or "")
        verbs = detect_verbs(vo)
        if not verbs:
            continue
        p = (s.get("code") or {}).get("params") or {}
        chars = [pr for pr in (p.get("props") or []) if _is_character(pr)]
        if not chars:
            continue
        if not any(_character_is_moving(ch) for ch in chars):
            stalled.append(f"{s.get('id', '?')} ('{verbs[0]['verb']}')")

    if stalled:
        return Check(
            id="verb_motion",
            label_vi="hành động khớp động từ (verb_motion)",
            severity="yellow",
            value=f"{len(stalled)} shot nhân vật đứng yên dù VO có động từ: {', '.join(stalled[:4])}",
            limit="mọi shot có động từ hành động phải có nhân vật chuyển động/diễn động tác",
            detail=", ".join(stalled),
            ok=None,
        )
    return Check(
        id="verb_motion",
        label_vi="hành động khớp động từ (verb_motion)",
        severity="green",
        value="đạt (nhân vật chuyển động đúng động từ lời đọc)",
        limit="mọi shot có động từ hành động phải có nhân vật chuyển động/diễn động tác",
        ok=True,
    )
