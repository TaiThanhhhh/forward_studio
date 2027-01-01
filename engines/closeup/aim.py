"""D-059 — đường ngắm của máy quay trong phim nhiều góc: chỉ giải dáng và máy, không vẽ gì.

blender -b --factory-startup -P aim.py -- spec.json out.json  →  [{stage, a, px: [...]}] mỗi góc máy một dòng.
px[i] = nền ở xa hơn vật chính 3 m trôi bao nhiêu điểm ảnh (khung cao 1920) giữa hai khung liền nhau. Máy lướt êm thì px gần
như hằng; ngắm theo xương ngực của người đang bước thì px nhấp nhô theo từng bước, cả căn phòng giật theo."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shoot  # noqa: E402
import world  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402


def gaze(s, i, cam):
    """Ai trong khung mà điểm nhìn nằm sau vai (quá 88° so với ngực): gần như luôn do ghi `look` theo toạ độ thế giới. Trả về {tên: góc}."""
    st, out, mid = s.stages[s.cams[i]["stage"]], {}, s.span[i][:: max(1, len(s.span[i]) // 5)]
    for name, man in st.people.items():
        if name in st.crowd:
            continue
        seen = []
        for f in mid:
            s.sc.frame_set(f)
            q = world_to_camera_view(s.sc, cam, st.joint(name, "eyes", f))
            if 0 < q.x < 1 and 0 < q.y < 1 and q.z > 0:
                D = man.solve(f)
                seen.append(abs(man._angles(D, man.at("look", f))[0]))
        if len(seen) > 1 and sorted(seen)[len(seen) // 2] > 88:
            out[name] = round(sorted(seen)[len(seen) // 2])
    return out


def main():
    src, out = sys.argv[sys.argv.index("--") + 1:][:2]
    with open(src, encoding="utf-8") as fh:
        spec = json.load(fh)
    spec["start"], total = 0, int(spec["total"])
    s = shoot.Set(list(range(total)), spec, 1)
    s.span = {i: [f for f in s.frames if s.live(f) == i] for i in range(len(s.cams))}
    for name in sorted({c["stage"] for i, c in enumerate(s.cams) if s.span[i] and c["stage"] in s.film and c["stage"] in spec.get("only", s.film)}):
        mine = [f for i, c in enumerate(s.cams) if c["stage"] == name for f in s.span[i]]
        st = s.stages[name] = world.Stage(s.spec, name, mine, ghost=True)
        s.film[name](st)
    rows = []
    for i, c in enumerate(s.cams):
        if len(s.span[i]) < 8 and c["stage"] in spec.get("only", s.film):                        # góc gần như không ai kịp thấy: thường do từ mốc trùng từ đứng trước trong câu
            rows.append({"stage": c["stage"], "a": (s.span[i] or [0])[0], "px": [], "shot": c["keys"][0].get("shot", "?"), "n": len(s.span[i])})
        if len(s.span[i]) < 3 or c["stage"] not in s.stages:
            continue
        s._camera(i)
        cam, ms = s.shot[i], []
        for f in s.span[i]:
            s.sc.frame_set(f)
            ms.append((cam.matrix_world.copy(), cam.data.dof.focus_distance))
        px = []
        for f, (m, d) in zip(s.span[i][1:], ms, strict=False):
            p = m @ Vector((0, 0, -(d + 3.0 * s.stages[c["stage"]].unit)))                       # điểm nền đứng giữa khung ở khung trước
            s.sc.frame_set(f)
            q = world_to_camera_view(s.sc, cam, p)
            px.append(round((((q.x - 0.5) * 1080) ** 2 + ((q.y - 0.5) * 1920) ** 2) ** 0.5, 2))
        rows.append({"stage": c["stage"], "a": s.span[i][0], "px": px, "gaze": gaze(s, i, cam)})
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rows, fh)


main()
