"""Vòng 28 (WP-5b) — Tạo tờ tiếp xúc 3×4 (12 khung hình) từ một video MP4 để harsh-viewer đọc gọn trong 1 ảnh.

Cách dùng:
    python scripts/contact_sheet.py <input.mp4> [--out sheet_3x4.jpg] [--cols 4] [--rows 3] [--tile-w 270]
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from vidlib.common import ffbin, probe  # noqa: E402


def make_contact_sheet(mp4_path, out_path, cols=4, rows=3, tile_w=270):
    """Lấy `cols*rows` mẫu đều nhau từ `mp4_path` → ghép lưới `cols×rows` kèm nhãn giây → trả về `out_path`."""
    if not os.path.exists(mp4_path):
        raise FileNotFoundError(mp4_path)
    info = probe(mp4_path)
    dur = max(0.2, float(info.get("duration") or 10.0))
    n = max(1, int(cols) * int(rows))
    tile_h = int(round(tile_w * 16 / 9))
    grid = Image.new("RGB", (tile_w * cols, tile_h * rows), (6, 8, 12))
    # Bắt đầu từ 0.3s (hoặc 3% đầu) tới 97% cuối để thấy hook lẫn payoff
    t0 = min(0.3, dur * 0.03)
    t1 = max(t0 + 0.1, dur * 0.97)
    for k in range(n):
        ts = t0 + (t1 - t0) * (k / max(1, n - 1))
        raw = subprocess.run(
            [
                ffbin("ffmpeg"), "-v", "error", "-ss", f"{ts:.3f}", "-i", mp4_path,
                "-frames:v", "1", "-vf", f"scale={tile_w}:{tile_h}:force_original_aspect_ratio=decrease,"
                f"pad={tile_w}:{tile_h}:(ow-iw)/2:(oh-ih)/2:black",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
            ],
            capture_output=True,
        ).stdout
        if len(raw) >= tile_w * tile_h * 3:
            arr = np.frombuffer(raw[:tile_w * tile_h * 3], np.uint8).reshape(tile_h, tile_w, 3)
            im = Image.fromarray(arr, "RGB")
        else:
            im = Image.new("RGB", (tile_w, tile_h), (12, 14, 20))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, tile_w, 24], fill=(8, 10, 14))
        d.text((8, 5), f"#{k + 1:02d} · {ts:.1f}s", fill=(242, 163, 58))
        grid.paste(im, ((k % cols) * tile_w, (k // cols) * tile_h))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    grid.save(out_path, quality=92)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tạo tờ tiếp xúc 3×4 (12 khung) từ MP4 cho harsh-viewer")
    ap.add_argument("mp4", help="đường dẫn file video đầu vào")
    ap.add_argument("--out", help="đường dẫn ảnh JPG đầu ra (mặc định: <mp4>_sheet_3x4.jpg)")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--tile-w", type=int, default=270)
    a = ap.parse_args(argv)
    out = a.out or (os.path.splitext(a.mp4)[0] + "_sheet_3x4.jpg")
    make_contact_sheet(a.mp4, out, cols=a.cols, rows=a.rows, tile_w=a.tile_w)
    print(f"✔ {out} ({a.cols}×{a.rows})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
