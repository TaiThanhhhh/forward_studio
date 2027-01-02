"""D-059 — thử nhanh cả phim ở cỡ rất nhỏ TRƯỚC khi dựng thật: bắt chớp, rung, giật, khung trống; in dải 7 giây đầu.

    python scripts/films/precheck.py elevator                 cả phim
    python scripts/films/precheck.py elevator C02 C04         chỉ các cảnh này
    python scripts/films/precheck.py elevator --no-render     chấm lại từ khung thử đã có

Đo bằng đúng thước của cổng QA (`vidlib/qa/checks/jitter.py`). Ảnh nhỏ có nhiễu hạt nên đây là lưới lọc sớm, không thay cổng QA.
Kết quả: qa/_fit/<slug>/thu.json và qa/_fit/<slug>/7giay.jpg (nửa giây một ảnh, xem không tiếng)."""

import argparse
import contextlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from scripts.films import make, touch  # noqa: E402
from vidlib.common import load_json, save_json  # noqa: E402

FLAT = 2.5          # độ lệch chuẩn độ sáng (0–255) dưới mức này là khung trống trơn
FPS = 30
DRY = 30.0          # hai bên chỗ cắt lệch nhau hơn mức này (0–255, ảnh thu còn 9×16) là cắt khô: không có vật nào phủ ống kính


def flat_frames(stds, limit=FLAT):
    """Số thứ tự các khung trống. stds: độ lệch chuẩn độ sáng từng khung."""
    return [i for i, s in enumerate(stds) if s < limit]


def verdict(shots, blanks, limits):
    """{cảnh: [lỗi]} từ số đo từng cảnh (`jitter.measure → shots`) và khung trống từng cảnh."""
    out = {}
    for sid, r in shots.items():
        bad = []
        if r.get("osc", 0) > 3 * limits["osc_share"]:                          # một cảnh được lệch nhiều hơn trung bình cả phim
            bad.append(f"rung hoặc chớp {r['osc'] * 100:.0f}%")
        if r.get("twos", 0) > 3 * limits["twos_share"]:
            bad.append(f"nhấp nháy từng khung {r['twos'] * 100:.0f}%")
        if r.get("spikes", 0) > limits["spikes"]:
            bad.append(f"giật {r['spikes']} lần")
        if blanks.get(sid):
            bad.append(f"khung trống: {', '.join(map(str, blanks[sid][:8]))}")
        if bad:
            out[sid] = bad
    return out


def strip(files, out, sec=7.0):
    """Dải ảnh 7 giây đầu, nửa giây một ảnh."""
    from PIL import Image, ImageDraw  # noqa: PLC0415

    pick = [f for f in range(0, int(sec * FPS) + 1, FPS // 2) if f < len(files)]
    w, h, cols = 216, 384, 8
    im = Image.new("RGB", (cols * w, -(-len(pick) // cols) * h))
    for i, f in enumerate(pick):
        with Image.open(files[f]) as q:
            im.paste(q.convert("RGB").resize((w, h)), (i % cols * w, i // cols * h))
        ImageDraw.Draw(im).text((i % cols * w + 6, i // cols * h + 4), f"{f / FPS:.1f}s", fill=(255, 230, 0))
    im.save(out, quality=88)


def join(files, out):
    """Ghép khung thử thành video để đo; không cần tiếng nên không dùng bản nháp của blender_film."""
    lst = out + ".txt"
    with open(lst, "w", encoding="utf-8") as fh:
        fh.writelines(f"file '{os.path.abspath(f).replace(os.sep, '/')}'\nduration {1 / FPS:.6f}\n" for f in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-r", str(FPS), "-f", "concat", "-safe", "0", "-i", lst, "-r", str(FPS),
                    "-vf", "scale=360:-2", "-pix_fmt", "yuv420p", "-crf", "16", out], check=True)
    return out


def dry_joins(shots, ends, limit=DRY):
    """Chỗ nối hứa là "object" hoặc "through" mà khung cuối câu này và khung đầu câu sau khác hẳn nhau (D-071).

    shots: [{"id", "join"}] theo thứ tự; ends: {cảnh: (ảnh thu nhỏ khung đầu, khung cuối)}. Trả về {cảnh: độ lệch}."""
    out = {}
    for a, b in zip(shots, shots[1:], strict=False):
        if str(a.get("join") or "").split(":")[0] not in ("object", "through") or a["id"] not in ends or b["id"] not in ends:
            continue
        gap = float(abs(ends[a["id"]][1] - ends[b["id"]][0]).mean())
        if gap > limit:
            out[a["id"]] = gap
    return out


def flat_faces(sources):
    """File phim có người mà chưa đặt ánh sáng một bên mặt (D-068)."""
    return sorted(n for n, code in sources.items() if "S.person(" in code and "real.mood(" not in code)


def stiff(sources):
    """File phim điều khiển tay (`hand_on`) mà chưa dùng nhịp tư thế mốc của `beats` (D-067). sources = {tên file: mã}.

    Phải gọi đúng stroke, reach hoặc alive: gọi `beats.ease` cho việc khác không tính. Tay để yên hoặc có nhịp riêng thì ghi `# nhịp tay: lý do`."""
    return sorted(n for n, code in sources.items() if "hand_on(" in code and not re.search(r"beats\.(stroke|reach|alive)\(|# nhịp tay: \S", code))


def remind(key):
    """Lô phim từ sau 08/01/2027: in mọi luật còn thiếu và trả về danh sách; còn dòng nào thì `make.py final` chưa chạy."""
    if str(make.text(key).get("batch") or "") <= "2027-01-08":
        return []
    lack = []
    home, src = os.path.join(ROOT, "engines", "closeup", "films"), {}
    for n in os.listdir(home):
        if n == f"{key}.py" or (n.startswith(f"{key}_") and n.endswith(".py")):
            with open(os.path.join(home, n), encoding="utf-8") as fh:
                src[n] = fh.read()
    for n in stiff(src):
        lack.append(f"{n}: tay chưa có lấy đà và lệch nhịp, dùng beats.stroke / reach / alive (D-067)")
    for n in flat_faces(src):
        lack.append(f"{n}: có người mà chưa gọi real.mood, mặt sáng đều hai bên trông phẳng (D-068)")
    with open(os.path.join(ROOT, "scripts", "films", f"{key}.py"), encoding="utf-8") as fh:
        if "\nREAL = " not in fh.read():
            lack.append(f"scripts/films/{key}.py chưa ghi REAL = {{}}: người sẽ trông nhựa (D-068)")
    for s in lack:
        print(f"  ⛔ {s}")
    return lack


def check(key, only, scale, samples, render=True):
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    from vidlib.qa.checks import jitter  # noqa: PLC0415
    from vidlib.render import bridge  # noqa: PLC0415

    slug = make.slug(key)
    lack = remind(key)
    sunk = touch.main(key) if not only else 0                                 # đo trước khi vẽ: người chìm vào đồ thì sửa dáng đã, khỏi tốn lượt thử
    if render and make.preview(key, only, 0, scale, samples):
        return 1
    home, proj = os.path.join(ROOT, "qa", "_fit", slug), os.path.join(ROOT, "projects", slug)
    segs = [s for s in load_json(os.path.join(proj, "work", "timeline.json"))["segments"]
            if (not only or s["sid"] in only) and os.path.isdir(os.path.join(home, s["sid"], "blend"))]
    rows, files, blanks, short, ends, at = [], [], {}, {}, {}, 0
    for s in segs:
        # `blend` là khung thô ghi ngay khi dựng; `frames` chỉ đầy sau khi cả lượt xong, bị ngắt giữa chừng thì còn ảnh cũ
        fs = [os.path.join(home, s["sid"], "blend", f"f{i:04d}.jpg") for i in range(int(s["n"]))]
        fs, want = [f for f in fs if os.path.exists(f)], len(fs)
        if len(fs) < want:
            short[s["sid"]] = want - len(fs)
        if not fs:
            continue
        stds = []
        for f in fs:
            with Image.open(f) as q:
                stds.append(float(np.asarray(q.convert("L"), np.float32).std()))
        blanks[s["sid"]] = flat_frames(stds)
        ends[s["sid"]] = tuple(np.asarray(Image.open(f).convert("RGB").resize((9, 16), Image.BOX), np.float32) for f in (fs[0], fs[-1]))
        params = (load_json(os.path.join(home, s["sid"], "job.json"), None) or {}).get("params") or {}
        cams = (params.get("blender") or {}).get("cams")
        rows.append({"sid": s["sid"], "start_f": at, "n": len(fs),
                     **({"cams": True, "cut_frames": bridge.cuts(params, len(fs))} if cams else {})})
        files += fs
        at += len(fs)
    d, mid = jitter.frame_diffs(join(files, os.path.join(home, "thu.mp4")), blocks=True, captions=False)
    m = jitter.measure(d, rows, mid=mid)
    bad = verdict(m["shots"], blanks, jitter.LIMITS)
    for sid, k in short.items():                                              # thiếu khung thì số đo cảnh đó chưa tin được
        bad.setdefault(sid, []).append(f"thiếu {k} khung, chưa chấm đủ")
    if str(make.text(key).get("batch") or "") > "2027-01-08":
        for sid, gap in dry_joins(make.text(key)["shots"], ends).items():
            bad.setdefault(sid, []).append(f"chỗ nối sang câu sau là cắt khô (lệch {gap:.0f}, giới hạn {DRY:.0f}), chưa có vật phủ ống kính")
    if lack and not only:
        bad["luật"] = lack
    if sunk:
        bad["người"] = ["chìm vào đồ vật, xem danh sách ở trên (scripts/films/touch.py)"]
    if not only or only[0] == "C01":
        strip(files, os.path.join(home, "7giay.jpg"))
    save_json(os.path.join(home, "thu.json"), {"shots": m["shots"], "osc_share": m["osc_share"], "spikes": m["spikes"], "bad": bad})
    print(f"{slug}: {len(files)} khung · rung {m['osc_share'] * 100:.1f}% (giới hạn {jitter.LIMITS['osc_share'] * 100:.0f}%) · giật {m['spikes']}")
    for sid, why in bad.items():
        print(f"  ⛔ {sid}: {'; '.join(why)}")
    print("  ✔ không cảnh nào đáng ngờ" if not bad else f"  sửa {len(bad)} cảnh rồi thử lại: precheck.py {key} {' '.join(bad)}")
    return 2 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("key")
    ap.add_argument("shots", nargs="*")
    ap.add_argument("--scale", type=int, default=14)
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    with contextlib.suppress(AttributeError):
        sys.stdout.reconfigure(encoding="utf-8")
    return check(a.key, a.shots, a.scale, a.samples, not a.no_render)


if __name__ == "__main__":
    sys.exit(main())
