"""Đường ngắm máy quay từng góc của một phim Blender, bắt góc nhún theo nhịp bước (D-061).

    python scripts/films/aim.py <slug>-3d [sân khấu…]        ⛔ = góc bị nhún → thêm soft=20 vào cam(...) rồi chạy lại `make.py board`"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from vidlib.common import load_json, save_json  # noqa: E402
from vidlib.plan import wordsync  # noqa: E402
from vidlib.qa.checks import jitter  # noqa: E402
from vidlib.render import bridge, codeshot  # noqa: E402


JOBS = 3                                                                           # chỉ giải dáng, không đụng card; mỗi tiến trình khoảng 0.3 GB RAM


def main(slug, *only):
    os.chdir(ROOT)
    proj = f"projects/{slug}"
    sb, segs = load_json(f"{proj}/storyboard.json"), load_json(f"{proj}/work/timeline.json")["segments"]
    by = {s["sid"]: s for s in segs}
    shot = next(s for s in sb["shots"] if s["id"] in by)
    prm = codeshot.take_shot(sb, shot, by, locked=wordsync.locked_marks(f"{proj}/work/"))["code"]["params"]
    spec = bridge.spec_of({**prm, "story_film": True})
    home = os.path.join(ROOT, "qa", "_fit", slug)
    os.makedirs(home, exist_ok=True)
    base = {k: spec[k] for k in ("cams", "act", "total", "film", "marks") if spec.get(k)}
    names = list(only) or list(dict.fromkeys(c["stage"] for c in spec["cams"]))
    runs, rows = [], []
    for i in range(min(JOBS, len(names))):
        src, out = os.path.join(home, f"aim{i}.json"), os.path.join(home, f"aim_out{i}.json")
        save_json(src, {**base, "only": names[i::JOBS]})
        if os.path.exists(out):
            os.remove(out)
        runs.append((out, subprocess.Popen([bridge.blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", "engines/closeup/aim.py", "--", src, out],
                                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=bridge.GENTLE)))
    with ThreadPoolExecutor(len(runs)) as pool:                                    # đọc chữ của mọi Blender cùng lúc: ống đầy là Blender đứng chờ
        logs = list(pool.map(lambda r: r[1].communicate()[0], runs))
    for (out, p), log in zip(runs, logs, strict=True):
        if p.returncode:
            print("\n".join(log.splitlines()[-12:]))
            return 1
        rows += load_json(out)
    rows.sort(key=lambda w: w["a"])
    bad = lost = 0
    for w in [w for w in rows if not w["px"]]:
        print(f"⛔ {w['shot']} {w['stage'][:16]:16} góc máy chỉ dài {w['n']} khung → từ mốc lặp lại trong câu thì thêm nth=2")
    for w in [w for w in rows if w["px"]]:
        sid = next((s["sid"] for s in segs if s["start_f"] <= w["a"] + 1 < s["start_f"] + s["n"]), "?")
        d = np.asarray(w["px"], np.float32)
        amp = float((d - np.convolve(np.pad(d, 8, mode="edge"), np.ones(17) / 17, "valid")).std())
        shaky = amp > 1.2 and amp / max(d.mean(), 0.1) > 0.18
        bad += shaky
        print(f"{'⛔' if shaky else '  '} {sid} {w['stage'][:16]:16} khung {w['a']:4}+{len(d):3} trôi {d.mean():5.1f} px · nhấp nhô {amp:4.1f} px · rung {jitter.analyze_span(d)['osc'] * 100:3.0f}%")
        for who, deg in w.get("gaze", {}).items():
            lost += 1
            print(f"⛔ {sid} {w['stage'][:16]:16} {who} nhìn lệch {deg}° so với ngực → ghi look bằng m.own(điểm thế giới)")
    print(f"{bad} góc bị nhún · {lost} người nhìn lệch")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(*sys.argv[1:]))
