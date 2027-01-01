"""D-057 — hàng chờ dựng bản thật: lần lượt từng phim theo thứ tự đăng, phim nào đạo diễn báo xong thì dựng.

    python scripts/films/render_queue.py add hammer          báo phim đã sẵn sàng (chỉ sau khi đã xem ảnh thử và bản nháp)
    python scripts/films/render_queue.py run                 chạy tới khi mọi phim đều xong; giữ máy không ngủ trong lúc chạy
    python scripts/films/render_queue.py show                tình trạng"""

import ctypes
import datetime
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from vidlib.common import load_json, save_json  # noqa: E402

HOME = os.path.join(ROOT, "qa", "_fit", "queue")
ORDER = ("gains", "hammer", "habit", "skydive", "traffic", "downhill", "throwing", "dizzy", "skater", "elevator", "arms", "tug", "bike", "rain", "cramp", "golf", "veins", "phone", "mile", "treadmill", "mosquito")  # fmt: skip


def path(key):
    return os.path.join(HOME, f"{key}.json")


def state(key):
    return load_json(path(key), {}) or {}


def mark(key, **kw):
    os.makedirs(HOME, exist_ok=True)
    save_json(path(key), {**state(key), **kw, "at": datetime.datetime.now().isoformat(timespec="minutes")})


def awake(on=True):
    """Xin Windows đừng ngủ trong lúc tiến trình này còn chạy; không đổi cài đặt nguồn điện."""
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if on else 0x80000000)


def run():
    awake()
    try:
        while True:
            todo = [k for k in ORDER if state(k).get("is") not in ("done", "failed")]
            if not todo:
                return 0
            ready = [k for k in todo if state(k).get("is") == "ready"]
            if not ready:
                time.sleep(20)
                continue
            k, t0 = ready[0], time.time()
            mark(k, **{"is": "rendering"})
            print(f"[{datetime.datetime.now():%H:%M}] dựng {k}", flush=True)
            shots = state(k).get("shots")
            with open(os.path.join(HOME, f"{k}.log"), "a", encoding="utf-8") as fh:   # tiến trình riêng: luôn dùng mã mới nhất
                code = subprocess.run([sys.executable, os.path.join("scripts", "films", "make.py"), "redo" if shots else "final", k, *(shots or [])],
                                      cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, check=False).returncode  # fmt: skip
            mark(k, **{"is": "done" if code == 0 else "failed", "exit": code, "minutes": round((time.time() - t0) / 60, 1), "shots": None})
            print(f"[{datetime.datetime.now():%H:%M}] {k}: mã {code} · {(time.time() - t0) / 60:.0f} phút", flush=True)
    finally:
        awake(False)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, *rest = sys.argv[1:] or ["show"]
    if cmd == "add":                                                           # add <key> [C05 C07]: chỉ dựng lại vài cảnh
        mark(rest[0], **{"is": "ready", "shots": rest[1:] or None})
    elif cmd == "run":
        return run()
    for k in ORDER:
        s = state(k)
        print(f"{k:10} {s.get('is', '–'):10} {s.get('at', '')} {s.get('minutes') or ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
