"""D-055 — mặt người nằm ở đâu trên khung của phim nhiều góc máy: chỉ giải dáng và máy quay, không vẽ gì.

blender -b --factory-startup -P faces.py -- spec.json out.json  →  {khung phim: [x0, y0, x1, y1] px 1080×1920}, mỗi 3 khung."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act  # noqa: E402
import shoot  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

STEP = 3
CROWN, CHIN = Vector((0, -0.05, 1.63)), Vector((0, -0.12, 1.41))                  # đỉnh đầu, cằm trong dáng đứng gốc
CHEEK, FRONT = Vector((0.075, -0.05, 1.51)), Vector((0, -0.16, 1.518))


class Pose(act.Actor):
    """Chỉ cần đầu và khớp lớn: khỏi dựng nhân vật nên không có xương ngón."""

    def _digits(self, *_a, **_k):
        return None


def main():
    src, out = sys.argv[sys.argv.index("--") + 1:][:2]
    with open(src, encoding="utf-8") as fh:
        spec = json.load(fh)
    spec["start"], total = 0, int(spec["total"])
    s = shoot.Set(list(range(total)), spec, 1)
    a = spec["act"]
    base = {**getattr(act, a.get("base", "SIT")), **(a.get("start") or {})}
    keys = [(k[0], getattr(act, k[1]) if isinstance(k[1], str) else k[1], k[2]) for k in a["keys"]]
    s.man = Pose(None, base, keys, total, dangle=[tuple(d) for d in a.get("dangle") or []])
    s.span = {i: [f for f in s.frames if s.live(f) == i] for i in range(len(s.cams))}
    got = {}
    for i, c in enumerate(s.cams):
        if c["stage"] != "room" or not s.span[i]:
            continue
        s._camera(i)
        for f in s.span[i]:
            if f % STEP:
                continue
            s.sc.frame_set(f)
            head = s.man.solve(f)["head"]
            pts = [head @ p for p in (CROWN, CHIN, CHEEK, Vector((-CHEEK.x, CHEEK.y, CHEEK.z)), FRONT)]
            v = [world_to_camera_view(s.sc, s.shot[i], p) for p in pts]
            if min(q.z for q in v) <= 0.02:
                continue
            x, y = [q.x * 1080 for q in v], [(1 - q.y) * 1920 for q in v]
            if max(x) > 0 and min(x) < 1080 and max(y) > 0 and min(y) < 1920:
                got[f] = [round(min(x)), round(min(y)), round(max(x)), round(max(y))]
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(got, fh)


main()
