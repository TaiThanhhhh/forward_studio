"""D-051 — dựng một hay nhiều clip cận cảnh: blender -b -P engines/closeup/render.py -- --clip heart_beat --out <thư mục> [--frames 0,30] [--scale 50] [--samples 64]"""
import argparse
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import clips_body  # noqa: E402
import clips_pov  # noqa: E402
import clips_sport  # noqa: E402
import clips_things  # noqa: E402
import rig  # noqa: E402

CLIPS = {**clips_body.CLIPS, **clips_things.CLIPS, **clips_sport.CLIPS, **clips_pov.CLIPS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", nargs="+", required=True, help="tên, hoặc tên:số_khung để chỉ dựng tới khung đó")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=75)
    ap.add_argument("--frames")
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=64)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    failed = []
    for name, _, upto in (c.partition(":") for c in a.clip):
        t0 = time.time()
        sc = rig.reset(a.n, samples=a.samples)
        sc.render.resolution_percentage = a.scale
        try:
            CLIPS[name](a.n)
        except Exception:                                                       # một clip hỏng không chặn các clip còn lại
            traceback.print_exc()
            failed.append(name)
            continue
        t1 = time.time()
        d = os.path.join(a.out, name)
        os.makedirs(d, exist_ok=True)
        todo = [int(x) for x in a.frames.split(",")] if a.frames else range(int(upto or a.n))
        done = 0
        for f in todo:
            fp = os.path.join(d, f"f{f:04d}.jpg")
            if os.path.exists(fp) and not a.frames:
                continue
            sc.frame_set(f)
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            done += 1
        print(f"CLIP {name} dựng cảnh {t1 - t0:.1f}s · {done} khung {time.time() - t1:.1f}s", flush=True)
    if failed:
        print("ERROR clip hỏng:", ", ".join(failed), flush=True)
        os._exit(1)


main()
