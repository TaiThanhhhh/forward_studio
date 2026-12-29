"""Chạy một file Python trong Blender (nền, không cửa sổ), xếp hàng chờ card cùng các việc khác.

    python scripts/blend.py thu_nghiem.py [tham số…]          ảnh thử: card rảnh thì dùng card, không thì CPU

Trong file: `import` thẳng các module của engines/closeup (rig, act, figure, world, moves, wardrobe, places…)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from vidlib.render import bridge, gpuslot  # noqa: E402

BOOT = (
    "import sys,runpy;sys.path[:0]=[{0!r}];sys.argv=[{1!r}]+sys.argv[sys.argv.index('--')+1:];"
    "runpy.run_path({1!r},run_name='__main__')"
)


def main():
    script = os.path.abspath(sys.argv[1])
    with gpuslot.slot("still") as env:
        r = subprocess.run(
            [bridge.blender(), "-b", "--factory-startup", "--python-exit-code", "1", "--python-expr",
             BOOT.format(os.path.join(ROOT, "engines", "closeup"), script), "--", *sys.argv[2:]],
            cwd=ROOT, env={**os.environ, **env, "PYTHONIOENCODING": "utf-8"}, capture_output=True, text=True,
            encoding="utf-8", errors="replace", check=False,
        )  # fmt: skip
    noise = ("Fra:", "Saved:", "Time:", "Blender ", "Read prefs", " Time", "OBJ import")
    print("\n".join(s for s in (r.stdout + r.stderr).splitlines() if s.strip() and not s.startswith(noise))[-6000:])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
