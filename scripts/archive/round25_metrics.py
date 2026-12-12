"""Vòng 25 — chỉ số "Measured Cinema" đo trên video cuối (dùng cho WP-0 "trước" và WP-8/WP-9 "sau").

    python scripts/round25_metrics.py <slug|file.mp4> [...] [--out qa/round25/before] [--sheet]

Đo trên frame (không cần storyboard), nên chạy được cho mọi engine và cho cả video cũ:
- void      : tỉ lệ khung "khoảng đen trống" — phần lớn khung là đen phẳng, không có bối cảnh (D1).
- board     : tỉ lệ khung có "bảng chữ" — hình chữ nhật viền sáng, ruột phẳng, có chữ OCR bên trong (D2).
- heading   : tỉ lệ khung có "tiêu đề slide" — chữ ở dải trên khung, đứng yên ≥ 1 s, không bám vật (D8).
- camera    : tỉ lệ thời gian máy DI CHUYỂN RÕ (≥ 3% khung/giây, cả khung cùng dịch) — máy đứng/trôi chậm + vật đi
              thì thấp (D5/D11).
- cuts      : số lần cắt cứng / phút.
- brightness: độ sáng trung bình (0..255).
Kèm contact sheet (--sheet) để người xem đối chiếu bằng mắt. Ngưỡng ở đầu file; đổi ngưỡng = đổi cả "trước" lẫn "sau".
"""

import argparse
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vidlib import ocr  # noqa: E402
from vidlib.common import PROJECTS, ROOT, ffbin, save_json, save_text  # noqa: E402

FPS = 2  # khung lấy mẫu / giây cho void/board/heading
FLOW_FPS = 6  # khung / giây cho đo chuyển động máy
W_SMALL = 360  # bề rộng khi phân tích
VOID_LUMA = 14  # điểm ảnh "đen" (0..255)
VOID_FRAC = 0.62  # khung "trống" khi ≥ 62% diện tích là đen phẳng
CAP_ZONE = 0.64  # bỏ phần dưới (chip nguồn + phụ đề tự động ở ~0.66–0.75 chiều cao) khi đo
HEAD_BAND = 0.26  # dải trên cùng cho tiêu đề slide
CAM_FLOW = 1.2  # "máy di chuyển rõ": cả khung dịch ≥ 1.2 px/cặp ở 240 px × 6 fps ≈ 3% bề rộng khung/giây
# (trôi chậm/creep chống đứng hình ~1%/s KHÔNG tính — đó không phải máy kể chuyện)


def _frames(path, fps, width):
    pr = subprocess.run(
        [
            ffbin("ffprobe"),
            "-v",
            "error",
            "-select_streams",
            "v",
            "-show_entries",
            "stream=width,height",
            "-of",
            "csv=p=0",
            path,
        ],
        capture_output=True,
        text=True,
    )
    w0, h0 = (int(x) for x in pr.stdout.strip().split(",")[:2])
    h = int(round(width * h0 / w0 / 2) * 2)
    raw = subprocess.run(
        [
            ffbin("ffmpeg"),
            "-v",
            "error",
            "-i",
            path,
            "-vf",
            f"fps={fps},scale={width}:{h}",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-",
        ],
        capture_output=True,
    ).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, width, 3)


def _pil(bgr):
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


def is_void(fr):
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)[: int(fr.shape[0] * CAP_ZONE)]
    dark = g < VOID_LUMA
    flat = cv2.blur(np.abs(cv2.Laplacian(g, cv2.CV_16S)).astype(np.float32), (9, 9)) < 3
    return float((dark & flat).mean()) >= VOID_FRAC


def _text_boxes(fr):
    """Từ OCR toàn khung (psm 11, chữ rời) → các cụm chữ [(x, y, w, h, text)] trên khung gốc (bỏ vùng phụ đề)."""
    top = fr[: int(fr.shape[0] * CAP_ZONE)]
    h0, w0 = top.shape[:2]
    k = 3 if h0 < 140 else (2 if max(h0, w0) < 1200 else 1)  # đúng hệ số phóng của ocr.prepare
    lang = ocr.langmod.ocr_lang()
    boxes = []
    # hai cách tiền xử lý: Otsu của ocr.prepare + xám đảo phóng 3× (chữ sáng màu nhạt trên nền tối, viền dày át Otsu)
    for img, kk, off in (
        (ocr.prepare(_pil(top)), k, 30),
        (
            Image.fromarray(
                255 - cv2.resize(cv2.cvtColor(top, cv2.COLOR_BGR2GRAY), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            ),
            3,
            0,
        ),
    ):
        for w in ocr._run(img, 11, lang):
            if w["conf"] < 55 or sum(c.isalnum() for c in w["text"]) < 2:
                continue
            x, y, bw, bh = w["box"]
            bx = ((x - off) / kk, (y - off) / kk, bw / kk, bh / kk, w["text"])
            if not any(abs(bx[0] - o[0]) < 4 and abs(bx[1] - o[1]) < 4 for o in boxes):
                boxes.append(bx)
    groups = []
    for bx in sorted(boxes, key=lambda t: (t[1], t[0])):
        for gi, gr in enumerate(groups):
            x, y, w, h, t = gr
            if abs((bx[1] + bx[3] / 2) - (y + h / 2)) < 0.6 * max(h, bx[3]) and bx[0] - (x + w) < 1.6 * max(h, bx[3]):
                nx, ny = min(x, bx[0]), min(y, bx[1])
                groups[gi] = (nx, ny, max(x + w, bx[0] + bx[2]) - nx, max(y + h, bx[1] + bx[3]) - ny, t + " " + bx[4])
                break
        else:
            groups.append(bx)
    return groups


def _side(edges, line_idx, span, axis):
    """Có một đường viền song song cạnh chữ (mật độ cạnh ≥ 0.5 dọc đoạn) tại hàng/cột line_idx?"""
    H, W = edges.shape
    a, b = max(0, int(span[0])), min(W if axis == 0 else H, int(span[1]))
    if b - a < 6 or not (0 <= line_idx < (H if axis == 0 else W)):
        return False
    seg = edges[line_idx, a:b] if axis == 0 else edges[a:b, line_idx]
    return seg.mean() / 255 >= 0.5


def boards(fr, use_ocr=True):
    """Chữ nằm trong khung viền (bảng/thẻ/biển/băng dính có mép) → danh sách chữ. Không OCR → không đo được (trả rỗng)."""
    if not use_ocr:
        return []
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    edges = cv2.dilate(cv2.Canny(g, 50, 140), np.ones((3, 3), np.uint8))
    found = []
    for x, y, w, h, t in _text_boxes(fr):
        pad = max(2, h * 0.5)
        sides = 0
        for d in range(2, int(1.6 * h) + 4):  # trên
            if _side(edges, int(y - d), (x - pad, x + w + pad), 0):
                sides += 1
                break
        for d in range(2, int(1.6 * h) + 4):  # dưới
            if _side(edges, int(y + h + d), (x - pad, x + w + pad), 0):
                sides += 1
                break
        for d in range(2, int(1.2 * h) + 6):  # trái
            if _side(edges, int(x - d), (y - pad, y + h + pad), 1):
                sides += 1
                break
        for d in range(2, int(1.2 * h) + 6):  # phải
            if _side(edges, int(x + w + d), (y - pad, y + h + pad), 1):
                sides += 1
                break
        if sides >= 3:
            found.append((int(x), int(y), int(w), int(h), t.strip()))
    return found


def heading(fr):
    band = fr[: int(fr.shape[0] * HEAD_BAND)]
    crop = cv2.resize(band, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)
    txt, conf = ocr.read(_pil(crop), psm=6)
    txt = (txt or "").strip()
    return txt if sum(ch.isalnum() for ch in txt) >= 3 and conf >= 55 else ""


def camera_ratio(path):
    """Tỉ lệ cặp khung mà CẢ khung dịch chuyển (máy quay động): theo vết điểm đặc trưng → biến đổi tương tự trội (RANSAC).
    Vật chạy trên nền đứng → biến đổi trội ≈ đứng yên. Nền đen trống (ít điểm trải khắp khung) → không tính là máy động."""
    fr = _frames(path, FLOW_FPS, 240)
    if len(fr) < 3:
        return 0.0, 0
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    H, W = g[0].shape
    moving, n, cuts = 0, 0, 0
    for a, b in zip(g, g[1:]):
        if np.abs(a.astype(np.int16) - b).mean() > 45:
            cuts += 1
            continue
        n += 1
        pts = cv2.goodFeaturesToTrack(a[: int(H * CAP_ZONE)], 300, 0.01, 6)
        if pts is None or len(pts) < 25:
            continue
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(a, b, pts, None)
        ok = st.ravel() == 1
        p0, p1 = pts[ok].reshape(-1, 2), nxt[ok].reshape(-1, 2)
        if len(p0) < 25:
            continue
        M, inl = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC, ransacReprojThreshold=1.0)
        if M is None or inl is None or inl.mean() < 0.5:
            continue
        q = p0[inl.ravel() == 1]
        if np.ptp(q[:, 0]) < 0.35 * W or np.ptp(q[:, 1]) < 0.3 * H * CAP_ZONE:
            continue  # điểm dồn vào một vật → không phải cả khung
        sc = float(np.hypot(M[0, 0], M[1, 0]))
        mag = float(np.hypot(M[0, 2], M[1, 2])) + abs(sc - 1) * np.hypot(W, H) / 2
        moving += mag > CAM_FLOW
    dur = len(fr) / FLOW_FPS
    return (moving / max(n, 1)), cuts / max(dur / 60, 1e-6)


def sheet(path, out_png, cols=8, fps=1.0):
    vf = f"fps={fps},scale=200:-1,tile={cols}x5:padding=4"
    subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-i", path, "-vf", vf, "-frames:v", "1", out_png])


def measure(path, use_ocr=True):
    fr = _frames(path, FPS, W_SMALL)
    voids = [is_void(f) for f in fr]
    brd = [boards(f, use_ocr) for f in fr]
    heads = [heading(f) if use_ocr else "" for f in fr]
    # tiêu đề slide = cùng chuỗi ở dải trên ≥ 2 mẫu liên tiếp (≥ 1 s)
    hd = [
        bool(h) and ((i > 0 and heads[i - 1] == h) or (i + 1 < len(heads) and heads[i + 1] == h))
        for i, h in enumerate(heads)
    ]
    cam, cuts = camera_ratio(path)
    n = max(len(fr), 1)
    g = np.mean([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).mean() for f in fr]) if len(fr) else 0
    return {
        "file": os.path.relpath(path, ROOT).replace("\\", "/"),
        "samples": len(fr),
        "void": round(sum(voids) / n, 3),
        "board": round(sum(bool(b) for b in brd) / n, 3),
        "heading": round(sum(hd) / n, 3),
        "camera": round(cam, 3),
        "cuts_per_min": round(cuts, 1),
        "brightness": round(float(g), 1),
        "board_texts": sorted({t for b in brd for *_, t in b if t})[:20],
        "heading_texts": sorted({h for h, k in zip(heads, hd) if k})[:20],
    }


def _resolve(x):
    if os.path.isfile(x):
        return x, os.path.splitext(os.path.basename(x))[0]
    p = os.path.join(PROJECTS, x, "out", "final.mp4")
    if not os.path.isfile(p):
        raise SystemExit(f"Không thấy video: {x}")
    return p, x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("items", nargs="+")
    ap.add_argument("--out", default=os.path.join("qa", "round25", "metrics"))
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    out = os.path.join(ROOT, a.out)
    os.makedirs(out, exist_ok=True)
    rows = []
    for it in a.items:
        path, name = _resolve(it)
        m = measure(path, use_ocr=not a.no_ocr)
        m["name"] = name
        rows.append(m)
        if a.sheet:
            sheet(path, os.path.join(out, f"{name}-sheet.jpg"))
        print(
            json.dumps({k: m[k] for k in ("name", "void", "board", "heading", "camera", "cuts_per_min")}, ensure_ascii=False)
        )
    save_json(os.path.join(out, "metrics.json"), rows)
    md = [
        "| video | khoảng đen trống | bảng chữ | tiêu đề slide | máy di chuyển rõ | cắt/phút | sáng |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in rows:
        md.append(
            f"| `{m['name']}` | {m['void']:.0%} | {m['board']:.0%} | {m['heading']:.0%} | {m['camera']:.0%} | "
            f"{m['cuts_per_min']} | {m['brightness']} |"
        )
    md.append("")
    for m in rows:
        if m["board_texts"] or m["heading_texts"]:
            md.append(
                f"- `{m['name']}` — bảng: {', '.join(m['board_texts']) or '—'} · "
                f"tiêu đề: {', '.join(m['heading_texts']) or '—'}"
            )
    save_text(os.path.join(out, "metrics.md"), "\n".join(md) + "\n")
    print(os.path.join(a.out, "metrics.md"))


if __name__ == "__main__":
    main()
