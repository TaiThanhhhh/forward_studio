"""Cổng kiểm baseline cho giai đoạn dọn dẹp (Bước 0).

Cách dùng:
    python scripts/baseline_check.py --record [--render] [--slugs a,b]   # lưu qa/baseline/<slug>.json + sheet 3x4
    python scripts/baseline_check.py [--render] [--slugs a,b]            # so bản dựng hiện tại với baseline

Ngưỡng đạt:
    - Thời lượng lệch <= 1 frame (1/fps giây)
    - LUFS lệch <= 0.3 LUFS
    - SSIM trung bình 12 ô của contact sheet 3x4 >= 0.98
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from scripts.contact_sheet import make_contact_sheet  # noqa: E402
from vidlib import qagate, visreg  # noqa: E402
from vidlib.common import probe  # noqa: E402

DEFAULT_SLUGS = ["the-1901-centennial-light-story", "bench-tire-hairs"]
BASELINE_DIR = os.path.join(ROOT, "qa", "baseline")
COLS, ROWS, TILE_W = 4, 3, 270
MAX_LUFS_DIFF = 0.3
MIN_SHEET_SSIM = 0.98


def _parse_float(text):
    m = re.search(r"-?\d+(?:\.\d+)?", str(text or ""))
    return float(m.group(0)) if m else None


def _render_project(slug, from_stage="vo"):
    env = os.environ.copy()
    env["TTS_PROVIDER"] = "edge"
    env.setdefault("PYTHONIOENCODING", "utf-8")
    cmd = [
        sys.executable, os.path.join(ROOT, "studio.py"), "video", slug,
        "--from", from_stage, "--look-ok", "--yes", "--no-open", "--accept-qa",
    ]
    print(f"[render] {' '.join(cmd)} (TTS_PROVIDER=edge)")
    r = subprocess.run(cmd, cwd=ROOT, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"Render {slug} thất bại (exit {r.returncode})")


def collect_metrics(slug, sheet_path):
    pdir = os.path.join(ROOT, "projects", slug)
    mp4 = os.path.join(pdir, "out", "final.mp4")
    if not os.path.exists(mp4):
        raise FileNotFoundError(f"Chưa có video: {mp4}")

    info = probe(mp4)
    fps = float(info.get("fps") or 30.0)
    dur = float(info.get("duration") or 0.0)

    qa_path = os.path.join(pdir, "work", "qa.json")
    qa_data = json.load(open(qa_path, encoding="utf-8")) if os.path.exists(qa_path) else {}
    checks = qa_data.get("checks") or {}
    gate = qa_data.get("gate")
    if not gate and checks:
        gate = qagate.summary(qagate.classify(checks))
    gate = gate or {"verdict": "unknown", "red": 0, "yellow": 0, "green": 0, "red_items": [], "yellow_items": []}

    lufs_str = (checks.get("loudness (LUFS tích hợp)") or [""])[0]
    tp_str = (checks.get("true peak") or [""])[0]
    lufs = _parse_float(lufs_str)
    true_peak = _parse_float(tp_str)

    mg_path = os.path.join(pdir, "work", "motion_gate.json")
    mg = json.load(open(mg_path, encoding="utf-8")) if os.path.exists(mg_path) else {}

    make_contact_sheet(mp4, sheet_path, cols=COLS, rows=ROWS, tile_w=TILE_W)

    return {
        "slug": slug,
        "duration_sec": round(dur, 4),
        "fps": round(fps, 3),
        "lufs": lufs,
        "true_peak": true_peak,
        "motiongate": {
            "rapid": mg.get("rapid"),
            "still": mg.get("still"),
            "median_diff": mg.get("median_diff"),
            "frames": mg.get("frames"),
        },
        "qa": {
            "verdict": gate.get("verdict"),
            "red": int(gate.get("red", 0)),
            "yellow": int(gate.get("yellow", 0)),
            "green": int(gate.get("green", 0)),
            "red_items": list(gate.get("red_items") or []),
            "yellow_items": list(gate.get("yellow_items") or []),
        },
    }


def sheet_mean_ssim(path_a, path_b, cols=COLS, rows=ROWS):
    """Tính SSIM trung bình theo từng ô của contact sheet 3×4 (bỏ dải nhãn 24px trên cùng mỗi ô)."""
    im_a = cv2.imread(path_a, cv2.IMREAD_COLOR)
    im_b = cv2.imread(path_b, cv2.IMREAD_COLOR)
    if im_a is None:
        raise FileNotFoundError(path_a)
    if im_b is None:
        raise FileNotFoundError(path_b)
    if im_a.shape != im_b.shape:
        im_b = cv2.resize(im_b, (im_a.shape[1], im_a.shape[0]), interpolation=cv2.INTER_AREA)
    h, w = im_a.shape[:2]
    tw, th = w // cols, h // rows
    scores = []
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * th + 24, (r + 1) * th
            x0, x1 = c * tw, (c + 1) * tw
            scores.append(visreg.ssim(im_a[y0:y1, x0:x1], im_b[y0:y1, x0:x1]))
    return float(np.mean(scores)), float(np.min(scores))


def record_baseline(slugs, do_render=False, from_stage="vo"):
    os.makedirs(BASELINE_DIR, exist_ok=True)
    for slug in slugs:
        if do_render:
            _render_project(slug, from_stage=from_stage)
        sheet_path = os.path.join(BASELINE_DIR, f"{slug}_sheet_3x4.jpg")
        data = collect_metrics(slug, sheet_path)
        data["contact_sheet"] = os.path.relpath(sheet_path, ROOT).replace("\\", "/")
        out_json = os.path.join(BASELINE_DIR, f"{slug}.json")
        with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print(
            f"[recorded] {slug}: dur={data['duration_sec']}s · LUFS={data['lufs']} · "
            f"TP={data['true_peak']} · rapid={data['motiongate']['rapid']} · "
            f"red={data['qa']['red']} yellow={data['qa']['yellow']}"
        )
    return 0


def compare_baseline(slugs, do_render=False, from_stage="vo"):
    all_ok = True
    for slug in slugs:
        base_json = os.path.join(BASELINE_DIR, f"{slug}.json")
        base_sheet = os.path.join(BASELINE_DIR, f"{slug}_sheet_3x4.jpg")
        if not os.path.exists(base_json) or not os.path.exists(base_sheet):
            print(f"[FAIL] {slug}: thiếu baseline ({base_json}). Chạy --record trước.")
            all_ok = False
            continue
        if do_render:
            _render_project(slug, from_stage=from_stage)
        base = json.load(open(base_json, encoding="utf-8"))
        cur_sheet = os.path.join(ROOT, "projects", slug, "work", "baseline_cur_sheet_3x4.jpg")
        cur = collect_metrics(slug, cur_sheet)

        fps = float(base.get("fps") or 30.0)
        max_dur_diff = (1.0 / fps) + 1e-4
        dur_diff = abs(cur["duration_sec"] - base["duration_sec"])
        dur_ok = dur_diff <= max_dur_diff

        lufs_diff = (
            abs(cur["lufs"] - base["lufs"])
            if cur["lufs"] is not None and base["lufs"] is not None
            else 0.0
        )
        lufs_ok = lufs_diff <= MAX_LUFS_DIFF

        mean_ssim, min_ssim = sheet_mean_ssim(cur_sheet, base_sheet)
        ssim_ok = mean_ssim >= MIN_SHEET_SSIM

        red_diff = cur["qa"]["red"] - base["qa"]["red"]
        yel_diff = cur["qa"]["yellow"] - base["qa"]["yellow"]
        qa_ok = red_diff <= 0

        ok = dur_ok and lufs_ok and ssim_ok and qa_ok
        if not ok:
            all_ok = False
        tag = "OK  " if ok else "FAIL"
        print(
            f"[{tag}] {slug}: "
            f"Δdur={dur_diff:.4f}s ({'ok' if dur_ok else 'FAIL'}) · "
            f"ΔLUFS={lufs_diff:.2f} ({'ok' if lufs_ok else 'FAIL'}) · "
            f"SSIM={mean_ssim:.4f} (min {min_ssim:.4f}, {'ok' if ssim_ok else 'FAIL'}) · "
            f"red={cur['qa']['red']} ({red_diff:+d}) · yellow={cur['qa']['yellow']} ({yel_diff:+d})"
        )
    return 0 if all_ok else 1


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Lưu và so baseline 2 video chuẩn cho cổng kiểm dọn dẹp")
    ap.add_argument("--record", action="store_true", help="Ghi baseline mới vào qa/baseline/")
    ap.add_argument("--render", action="store_true", help="Dựng lại video bằng TTS_PROVIDER=edge trước khi đo")
    ap.add_argument("--from", dest="from_stage", default="vo", help="Stage bắt đầu khi --render (mặc định: vo)")
    ap.add_argument("--slugs", default=",".join(DEFAULT_SLUGS), help="Danh sách slug cách nhau bằng dấu phẩy")
    a = ap.parse_args(argv)
    slugs = [s.strip() for s in a.slugs.split(",") if s.strip()]
    if a.record:
        return record_baseline(slugs, do_render=a.render, from_stage=a.from_stage)
    return compare_baseline(slugs, do_render=a.render, from_stage=a.from_stage)


if __name__ == "__main__":
    sys.exit(main())
