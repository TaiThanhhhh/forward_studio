"""D-051 — dựng thư viện cận cảnh bằng Blender rồi đặt vào assets/lib/closeups/.

    python scripts/closeups.py                     liệt kê clip, clip nào đã có khung
    python scripts/closeups.py heart_beat brain_on dựng đủ khung (chạy lại thì chỉ vẽ khung còn thiếu)
    python scripts/closeups.py --all
    python scripts/closeups.py --film <slug>       dựng đúng số khung mà lời đọc của phim cần (chạy sau bước giọng)
    python scripts/closeups.py … --window          dựng ngay trong cửa sổ Blender để nhìn thấy từng khung
    python scripts/closeups.py heart_beat moon_dust --show   mở cửa sổ Blender chạy thử, không ghi file
    python scripts/closeups.py heart_beat --still 40 --scale 50 --out <thư mục>   ảnh thử, không vào thư viện"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vidlib.common import load_json  # noqa: E402
from vidlib.render import closeups  # noqa: E402

ENGINE = os.path.join(closeups.ROOT, "engines", "closeup", "render.py")


def blender():
    exe = os.environ.get("BLENDER") or shutil.which("blender")
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not (exe or found):
        sys.exit("Chưa có Blender. Cài bằng: winget install --id BlenderFoundation.Blender.LTS.4.5 -e")
    return exe or found[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--still", help="chỉ vẽ các khung này, vd 0,40")
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--film", help="slug: chỉ dựng những khung phim này cần")
    ap.add_argument("--window", action="store_true", help="dựng trong cửa sổ Blender thay vì chạy nền")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--n", type=int, default=75)
    ap.add_argument("--out")
    ap.add_argument("--show", action="store_true", help="mở cửa sổ Blender, tự dựng lần lượt từng clip")
    a = ap.parse_args()
    known = closeups.config()["clips"]
    names = list(known) if a.all else a.clip
    if a.film:
        proj = os.path.join(closeups.ROOT, "projects", a.film)
        sb = load_json(os.path.join(proj, "storyboard.json"))
        need = closeups.needed(sb, os.path.join(proj, "work"))
        names = [f"{c}:{k}" for c, k in need.items() if len(closeups.frames_of(c)) < k]
        if not names:
            print(f"Đủ khung cho {a.film}: {len(need)} cận cảnh.")
            return 0
    if not names:
        for n in known:
            print(f"  {len(closeups.frames_of(n)):4d} khung  {n}")
        return 0
    if a.show:
        show = ENGINE.replace("render.py", "show.py")
        subprocess.Popen([blender(), "--factory-startup", "-P", show, "--", "--clip", *names])
        return 0
    if a.window:                                                 # đóng cửa sổ giữa chừng thì phần thiếu dựng nốt ở nền
        show = ENGINE.replace("render.py", "show.py")
        subprocess.run([blender(), "--factory-startup", "-P", show, "--", "--out", closeups.LIB,
                        "--samples", str(a.samples), "--clip", *names], stdout=subprocess.DEVNULL)
    if a.still and not a.out:
        sys.exit("Ảnh thử phải có --out để không lẫn vào thư viện.")
    cmd = [blender(), "-b", "--factory-startup", "-P", ENGINE, "--", "--out", a.out or closeups.LIB, "--n", str(a.n)]
    cmd += ["--scale", str(a.scale), "--samples", str(a.samples), *(["--frames", a.still] if a.still else [])]
    cmd += ["--clip", *names]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace")
    keep = False
    for line in p.stdout:
        keep = keep or line.startswith("Traceback")
        if keep or line.startswith(("CLIP", "Error", "ERROR")):
            print(line.rstrip(), flush=True)
    return p.wait()


if __name__ == "__main__":
    sys.exit(main())
