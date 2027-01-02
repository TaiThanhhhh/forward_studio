"""D-067 — duyệt tư thế mốc TRƯỚC khi vẽ bản thử: mỗi cảnh chỉ chụp các khung mà mã phim gắn động tác vào (mốc từ), không chụp cách đều.

    python scripts/films/poses.py elbow              cả phim
    python scripts/films/poses.py elbow C02 C05      chỉ các cảnh này
    python scripts/films/poses.py elbow --list       chỉ in khung, không chụp

Ảnh: qa/_fit/<slug>/tam.jpg; chụp cả phim thì giữ thêm dang.jpg, `make.py final` đòi có ảnh này. Đọc mã phim bằng ast nên không phải mở Blender để tìm mốc."""

import argparse
import ast
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from scripts.films import make  # noqa: E402
from vidlib.common import load_json  # noqa: E402

MOST = 6      # nhiều nhất mấy ảnh một cảnh
NEAR = 5      # hai mốc sát nhau hơn chừng này khung thì chụp một


def _cue(call, shot=None):
    """(cảnh, từ hoặc phần câu, lần thứ mấy) của `S.f("C05", "tap", 2)` hay `f("tap", 2)` (khi f đã gắn sẵn cảnh)."""
    vals = [a.value if isinstance(a, ast.Constant) else None for a in call.args]
    nth = next((k.value.value for k in call.keywords if k.arg == "nth" and isinstance(k.value, ast.Constant)), None)
    if shot is None:
        shot, vals = (vals or [None])[0], vals[1:]
    if not isinstance(shot, str) or (vals and vals[0] is None):
        return None
    when = vals[0] if vals else 0.0
    return shot, when, int(nth or (vals[1] if len(vals) > 1 and vals[1] else 1))


def cues(source):
    """Mọi mốc mà một file phim dùng tới."""
    out = []
    for fn in [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)]:
        bound = {}
        for n in ast.walk(fn):
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Lambda) and isinstance(n.value.body, ast.Call) and isinstance(n.targets[0], ast.Name):
                c = n.value.body
                if isinstance(c.func, ast.Attribute) and c.func.attr == "f" and c.args and isinstance(c.args[0], ast.Constant):
                    bound[n.targets[0].id] = c.args[0].value
        for c in [n for n in ast.walk(fn) if isinstance(n, ast.Call)]:
            if isinstance(c.func, ast.Attribute) and c.func.attr == "f":
                out.append(_cue(c))
            elif isinstance(c.func, ast.Name) and c.func.id in bound:
                out.append(_cue(c, bound[c.func.id]))
    return sorted({q for q in out if q}, key=str)


def thin(frames, n, most=MOST, near=NEAR):
    """Bỏ mốc sát nhau, luôn giữ khung cuối động tác; quá nhiều thì rải đều."""
    keep = []
    for f in sorted({min(n - 2, max(1, int(round(f)))) for f in frames}):
        if not keep or f - keep[-1] >= near:
            keep.append(f)
    if len(keep) > most:
        keep = [keep[round(i * (len(keep) - 1) / (most - 1))] for i in range(most)]
    return keep


def frames(key, shots=()):
    """{cảnh: [khung trong cảnh]}: đúng khung mốc và khung sau mốc 6 khung cuối cùng của câu (lúc động tác đã xong)."""
    from vidlib.plan import wordsync  # noqa: PLC0415

    work = os.path.join(ROOT, "projects", make.slug(key), "work")
    said, segs = wordsync.locked_marks(work), {s["sid"]: s for s in load_json(os.path.join(work, "timeline.json"))["segments"]}
    code = [p for p in glob.glob(os.path.join(ROOT, "engines", "closeup", "films", f"{key}*.py")) if os.path.basename(p)[len(key)] in "._"]
    out = {}
    for p in code:
        with open(p, encoding="utf-8") as fh:
            got = cues(fh.read())
        for sid, when, nth in got:
            if sid not in segs or (shots and sid not in shots):
                continue
            if isinstance(when, str):
                w = make.plain(when) if hasattr(make, "plain") else when.lower()
                hit = [q["start"] * 30 for q in said.get(sid) or [] if "".join(c for c in q["w"].lower() if c.isalnum()) == "".join(c for c in w if c.isalnum())]
                if len(hit) < nth:
                    continue
                out.setdefault(sid, []).append(hit[nth - 1])
            else:
                out.setdefault(sid, []).append(float(when) * (segs[sid]["n"] - 1))
    for sid, s in segs.items():
        if (not shots or sid in shots) and sid != "OUTRO":
            out.setdefault(sid, []).append(s["n"] * 0.92)
    return {sid: thin(fs, segs[sid]["n"]) for sid, fs in sorted(out.items())}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("key")
    ap.add_argument("shots", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--scale", type=int, default=30)
    a = ap.parse_args()
    got = frames(a.key, a.shots)
    for sid, fs in got.items():
        print(sid, *fs)
    if a.list:
        return 0
    at = [f"{sid}:{','.join(map(str, fs))}" for sid, fs in got.items()]
    cmd = [sys.executable, os.path.join("scripts", "blender_film.py"), make.slug(a.key), "--stills", "1", "--scale", str(a.scale), "--samples", "6", "--shots", *got, "--at", *at]
    rc = subprocess.run(cmd, cwd=ROOT, check=False).returncode
    home = os.path.join(ROOT, "qa", "_fit", make.slug(a.key))
    if not rc and not a.shots and os.path.exists(os.path.join(home, "tam.jpg")):    # giữ riêng: các lượt chụp khác ghi đè tam.jpg
        shutil.copyfile(os.path.join(home, "tam.jpg"), os.path.join(home, "dang.jpg"))
    return rc


if __name__ == "__main__":
    sys.exit(main())
