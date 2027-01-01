"""D-055 — xem trước phim dựng bằng Blender mà không đụng tới bản chính.

    python scripts/blender_film.py <slug>                       bản nháp nhỏ, đủ khung, ghép tiếng → qa/_fit/<slug>/nhap.mp4
    python scripts/blender_film.py <slug> --stills 6            6 ảnh mỗi cảnh trên một tấm → qa/_fit/<slug>/tam.jpg
    python scripts/blender_film.py <slug> --shots C03 C04 --scale 50 --samples 12

Bản đầy đủ dựng bằng lệnh thường: `python studio.py video <slug>` (phim có `takes.T1.blender`)."""

import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engines import adapter  # noqa: E402
from vidlib.common import load_json  # noqa: E402
from vidlib.plan import wordsync  # noqa: E402
from vidlib.render import bridge, codeshot  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--shots", nargs="*")
    ap.add_argument("--stills", type=int, default=0, help="số ảnh mỗi cảnh; 0 = dựng đủ khung và ghép video")
    ap.add_argument("--at", nargs="*", default=[], help="khung chụp từng cảnh, đi với --stills: C02:14,30 C05:8")
    ap.add_argument("--scale", type=int, default=35)
    ap.add_argument("--samples", type=int, default=8)
    a = ap.parse_args()
    os.chdir(ROOT)
    proj = os.path.join("projects", a.slug)
    sb, tl = load_json(os.path.join(proj, "storyboard.json")), load_json(os.path.join(proj, "work", "timeline.json"))
    segs, words = {s["sid"]: s for s in tl["segments"]}, wordsync.locked_marks(os.path.join(proj, "work"))
    home, batch = os.path.join("qa", "_fit", a.slug), []
    given = {q.partition(":")[0]: [int(f) for f in q.partition(":")[2].split(",")] for q in a.at}
    for sh in sb["shots"]:
        sid = sh["id"]
        if a.shots and sid not in a.shots:
            continue
        p = {**codeshot.take_shot(sb, sh, segs, locked=words)["code"]["params"], "story_film": True}
        p.setdefault("blender", {})
        n = segs[sid]["n"]
        job = adapter.get("three").job(
            adapter.ShotSpec(
                sid=sid,
                engine="three",
                scene="stage",
                params=p,
                frames=n,
                fps=30,
                width=1080,
                height=1920,
                style=sb["style"],
                work=os.path.join(home, sid),
            )
        )
        todo = given.get(sid) or (pick(p, n, a.stills) if a.stills else list(range(n)))
        batch.append((job, os.path.join(home, sid, "frames"), [f for f in todo if f < n]))
    sec = bridge.render(batch, scale=a.scale, samples=a.samples, fresh=True)
    print(f"{sum(len(b[2]) for b in batch)} khung · {sec:.0f}s")
    out = sheet(batch, home) if a.stills else film(batch, home, proj, tl)
    print(os.path.abspath(out))


def pick(params, n, k):
    """k khung cho mỗi góc máy trong cảnh (phim nhiều góc máy) hoặc k khung cho cả cảnh."""
    ends = [0, *(bridge.cuts(params, n) if (params["blender"] or {}).get("cams") else []), n]
    spans = [(a, b) for a, b in zip(ends, ends[1:], strict=False) if b > a]
    return sorted({min(b - 1, round(a + (j + 0.5) * (b - a) / k)) for a, b in spans for j in range(k)})


def sheet(batch, home):
    from PIL import Image, ImageDraw  # noqa: PLC0415

    ims = [Image.open(os.path.join(d, f"f{f:04d}.jpg")) for _j, d, fs in batch for f in fs]
    names = [f"{os.path.basename(os.path.dirname(d))} f{f}" for _j, d, fs in batch for f in fs]
    cols, w, h = max(len(batch[0][2]), min(8, len(ims))), 270, 480
    im = Image.new("RGB", (cols * w, -(-len(ims) // cols) * h))
    for i, q in enumerate(ims):
        im.paste(q.resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
        ImageDraw.Draw(im).text((i % cols * w + 6, i // cols * h + 4), names[i], fill=(255, 230, 0))
    out = os.path.join(home, "tam.jpg")
    im.save(out, quality=88)
    return out


def film(batch, home, proj, tl):
    lst, out = os.path.join(home, "khung.txt"), os.path.join(home, "nhap.mp4")
    with open(lst, "w", encoding="utf-8") as fh:
        for _j, d, fs in batch:
            fh.writelines(
                f"file '{os.path.abspath(os.path.join(d, f'f{f:04d}.jpg')).replace(os.sep, '/')}'\nduration {1 / 30:.6f}\n"
                for f in fs
            )
    first = os.path.basename(os.path.dirname(batch[0][1]))
    start = next(s["start_f"] for s in tl["segments"] if s["sid"] == first) / 30
    films = [os.path.join(q, "out", "final.mp4") for q in (proj, proj.removesuffix("-3d"))]
    voice = next(filter(os.path.exists, films), "")
    sound = (
        ["-ss", f"{start:.3f}", "-i", voice, "-map", "0:v", "-map", "1:a", "-shortest", "-c:a", "aac"]
        if os.path.exists(voice)
        else []
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-r",
            "30",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            lst,
            *sound,
            "-r",
            "30",
            "-vf",
            "scale=720:-2",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "19",
            out,
        ],
        check=True,
    )
    return out


main()
