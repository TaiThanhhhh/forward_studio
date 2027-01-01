"""Soi bản thật ở cỡ lớn, mỗi cảnh một khung: python scripts/films/closelook.py <key> [vị trí 0..1, mặc định 0.7]

Lưới ảnh nhỏ giấu các lỗi như thanh xuyên mặt số, đồ lòi qua áo, đốm sáng trên mặt. Ảnh ra: qa/_fit/<slug>/soi_1.jpg, soi_2.jpg…"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from scripts.films import make  # noqa: E402
from vidlib.common import load_json  # noqa: E402

COLS, ROWS, W, H = 6, 2, 400, 711


def spots(segments, total, u=0.7):
    """[(cảnh, khung)]: khung nằm ở phần u của mỗi cảnh."""
    ends = [s["start_f"] for s in segments[1:]] + [total]
    return [(s["sid"], int(s["start_f"] + (e - s["start_f"]) * u)) for s, e in zip(segments, ends, strict=True)]


def main(key, u="0.7"):
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    slug = make.slug(key)
    proj, home = os.path.join(ROOT, "projects", slug), os.path.join(ROOT, "qa", "_fit", slug)
    os.makedirs(home, exist_ok=True)
    film, ims = cv2.VideoCapture(os.path.join(proj, "out", "final.mp4")), []
    for sid, f in spots(load_json(os.path.join(proj, "work", "timeline.json"))["segments"], int(film.get(cv2.CAP_PROP_FRAME_COUNT)), float(u)):
        film.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok, im = film.read()
        if not ok:
            print(f"⛔ {sid}: không đọc được khung {f}")
            return 1
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
        ims.append(cv2.putText(im, sid, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2))
    n = COLS * ROWS
    for i in range(0, len(ims), n):
        page = ims[i:i + n] + [np.zeros((H, W, 3), np.uint8)] * (n - len(ims[i:i + n]))
        out = os.path.join(home, f"soi_{i // n + 1}.jpg")
        ok, raw = cv2.imencode(".jpg", np.vstack([np.hstack(page[r * COLS:(r + 1) * COLS]) for r in range(ROWS)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
        raw.tofile(out)
        print(os.path.relpath(out, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
