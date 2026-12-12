"""Vòng 25 — dựng khung/clip thử cho engine three.js (stage) từ một file JSON, không cần dự án.

    python scripts/round25_frames.py <spec.json> [--out qa/round25/styleframes] [--only name,...]
                                     [--frames 0,30,60] [--video]

spec.json: {"style": "cinema3d-night", "shots": [{"name": "cat-hook", "frames": 90, "params": {... params của stage ...},
            "stills": [0, 45, 89]}]}  — dựng stills (PNG) hoặc cả clip (--video → MP4 H.264).
Hai shot cùng "take" có thể nối khít: đặt "clock": {"offset", "total"} giống nhau trong params (xem stage.js).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vidlib import codeshot, coderender  # noqa: E402
from vidlib.common import ROOT, ffbin  # noqa: E402

TEST = os.path.join(ROOT, "projects", "_engine_test")


def render(spec_path, out, only=None, frames_override=None, video=False, workers=2):
    spec = json.load(open(spec_path, encoding="utf-8"))
    style = spec.get("style", "cinema3d-night")
    os.makedirs(out, exist_ok=True)
    made = []
    for sh in spec["shots"]:
        if only and sh["name"] not in only:
            continue
        sid = "R25_" + sh["name"].upper().replace("-", "_")
        n = int(sh.get("frames", 60))
        code = {
            "scene": sh.get("scene", "stage"),
            "params": sh["params"],
            **({"engine": sh["engine"]} if sh.get("engine") else {}),
        }
        job = codeshot.job_for(TEST, {}, {"id": sid, "code": code}, n, style)
        fdir = codeshot.frames_dir(TEST, sid)
        if os.path.isdir(fdir):
            shutil.rmtree(fdir)
        want = list(range(n)) if video else (frames_override or sh.get("stills") or [0, n // 2, n - 1])
        coderender.render(job, fdir, sorted(set(want)), workers=min(workers, len(want)), log=lambda m: None)
        if video:
            dst = os.path.join(out, f"{sh['name']}.mp4")
            subprocess.run(
                [
                    ffbin("ffmpeg"),
                    "-v",
                    "error",
                    "-y",
                    "-framerate",
                    "30",
                    "-i",
                    os.path.join(fdir, "f%04d.jpg"),
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-crf",
                    "18",
                    dst,
                ],
                check=True,
            )
            made.append(dst)
        for f in want if not video else sh.get("stills", []):
            src = os.path.join(fdir, f"f{f:04d}.jpg")
            if os.path.exists(src):
                dst = os.path.join(out, f"{sh['name']}-f{f:04d}.jpg")
                shutil.copy(src, dst)
                made.append(dst)
        print(sh["name"], "ok", flush=True)
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", default=os.path.join("qa", "round25", "styleframes"))
    ap.add_argument("--only", default="")
    ap.add_argument("--frames", default="")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    fr = [int(x) for x in a.frames.split(",") if x.strip()] or None
    only = [x for x in a.only.split(",") if x.strip()] or None
    for m in render(a.spec, os.path.join(ROOT, a.out), only, fr, a.video, a.workers):
        print(os.path.relpath(m, ROOT))


if __name__ == "__main__":
    main()
