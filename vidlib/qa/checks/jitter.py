"""S0 (vòng 2 tuần 27) — Đo "giựt" (`jitter`): rung/phồng-xẹp chu kỳ ngắn và hoạt hình bước (on twos).

Cách đo (khung 108×192 xám, bỏ hai dải phụ đề 14–26 % và 60–86 % chiều cao):
- d[i] = sai khác trung bình giữa khung i và i-1 → chuyển động mượt cho d gần như hằng; rung/phồng xẹp cho d dao động
  chu kỳ 3–6 khung; hoạt hình vẽ 15 khung/giây trên video 30 khung cho d xen kẽ cao–gần 0 (chu kỳ 2 khung).
- Trượt cửa sổ 12 khung trong từng shot (bỏ 2 khung đầu sau điểm cắt): e = d − d làm mượt; cửa sổ "giựt" khi e đổi dấu
  ≥ 4 lần và std(e)/mean(d) > 0.22 (mean d ≥ 0.6, tức có chuyển động thật). Đổi dấu gần như mọi khung → "on twos".
- `spikes`: d > 45 ở giữa shot (giật hình không phải điểm cắt).
Kiểm trên video tổng hợp: lia mượt 0 %, on-twos 100 %, phồng xẹp 4,4 Hz 100 %.
ĐỎ (chặn) khi storyboard bật `story_film`; còn lại VÀNG để không đổi baseline cũ.
"""
import json
import os

import numpy as np

from ...render import bridge, closeups
from ...render.composer import head_window, tail_window
from ..types import Check

W, H = 108, 192
CAPTION_BAND = (0.60, 0.86)
# story_film đổi phụ đề + chip nguồn lên dải trên (vidlib/render/subject_map.BANDS top: y 292–455 / 1920) → chữ hiện
# từng từ ở đó bị đếm thành "rung" (microwave vòng 2: 62 % ở shot đứng yên). Loại cả dải trên.
TOP_CAPTION_BAND = (0.14, 0.26)
WIN = 12
MIN_MEAN = 0.6
MIN_SIGN_CHANGES = 4
MIN_REL_AMP = 0.22
TWOS_ALT = 0.8
SPIKE = 45.0
LIMITS = {"osc_share": 0.08, "twos_share": 0.02, "spikes": 0}


GRID = (6, 4)


def frame_diffs(video_path, blocks=False, captions=True):
    """Chuỗi d[i] (d[0] = 0) trên toàn video. blocks: thêm chuỗi thứ hai = ô TRUNG VỊ trong lưới 6×4.

    Rung máy, phồng xẹp làm cả khung đổi nên ô trung vị cũng dao động; vạch kẻ đường lướt qua sát ống kính, bàn chân nhịp
    pedal chỉ đổi vài ô nên ô trung vị đứng yên (phim kẹt xe 27/12/2026: vạch đường bị đếm 78 % rung).
    captions=False: hình chưa có phụ đề (bản thử) thì đo trọn khung. Chân trời trượt ra vào dải chừa từng làm số đo nhảy
    bậc, máy lướt êm bị đếm 27 % rung (tàu lượn C07, 01/01/2027)."""
    import cv2  # noqa: PLC0415

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return np.zeros(0, np.float32)
    keep = np.ones((H, W), bool)
    for a, b in (CAPTION_BAND, TOP_CAPTION_BAND) if captions else ():
        keep[int(H * a):int(H * b)] = False
    out, prev, mid = [], None, []
    cells = [np.ix_(r, c) for r in np.array_split(np.arange(H), GRID[0]) for c in np.array_split(np.arange(W), GRID[1])]
    cells = [q for q in cells if keep[q].mean() > 0.5]
    try:
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
            q = None if prev is None else np.abs(g - prev)
            out.append(0.0 if q is None else float(q[keep].mean()))
            if blocks:
                mid.append(0.0 if q is None else float(np.median([q[c][keep[c]].mean() for c in cells])))
            prev = g
    finally:
        cap.release()
    return (np.asarray(out, np.float32), np.asarray(mid, np.float32)) if blocks else np.asarray(out, np.float32)


def analyze_span(d):
    """{osc, twos, spikes, n} cho một đoạn d của MỘT shot (đã bỏ khung điểm cắt)."""
    d = np.asarray(d, np.float32)
    n = len(d)
    res = {"n": n, "osc": 0.0, "twos": 0.0, "spikes": int(np.sum(d > SPIKE))}
    if n < WIN:
        return res
    k = np.array([1, 2, 3, 2, 1], np.float32)
    k /= k.sum()
    e = d - np.convolve(np.pad(d, 2, mode="edge"), k, "valid")
    osc = np.zeros(n, bool)
    twos = np.zeros(n, bool)
    for i in range(n - WIN + 1):
        w = e[i:i + WIN]
        dm = float(d[i:i + WIN].mean())
        if dm < MIN_MEAN:
            continue
        flips = np.sign(w[1:]) != np.sign(w[:-1])
        if int(flips.sum()) >= MIN_SIGN_CHANGES and float(w.std()) / dm > MIN_REL_AMP:
            osc[i:i + WIN] = True
            if float(flips.mean()) > TWOS_ALT:
                twos[i:i + WIN] = True
    res["osc"] = float(osc.mean())
    res["twos"] = float(twos.mean())
    return res


def measure(d, segments, skip_head=2, mid=None):
    """Đo theo shot. segments: [{sid, start_f, n}] (timeline). Trả {shots: {...}, osc_share, twos_share, spikes}."""
    shots, tot, osc_f, twos_f, spikes = {}, 0, 0.0, 0.0, 0
    for idx, s in enumerate(segments):
        if s.get("sid") == "OUTRO":
            continue
        a, n = int(s["start_f"]), int(s["n"])
        # vòng 3 tuần 27: shot html trong "một cú máy liền" (spine) bay sang ô kế ~L khung ở đầu và cuối — cú bay có chủ
        # đích như một điểm cắt, không phải rung → bỏ như khung điểm cắt (`spine_frames`, runner đọc từ job.json)
        sp = int(s.get("spine_frames") or 0)
        lo = a + max(skip_head, sp)
        if s.get("cams"):
            head_pad = head_window(s.get("transition"))
            next_tr = segments[idx + 1].get("transition") if idx + 1 < len(segments) else None
            tail_pad = tail_window(next_tr, n)
            lo = a + max(skip_head, sp, head_pad + 1 if head_pad else 0)
            hi = a + n - max(3, sp, tail_pad + 1 if tail_pad else 0)
            pad = 2
            marks = [lo, *sorted(a + c for c in s.get("cut_frames") or [] if lo < a + c < hi), hi + pad]
            src = mid if mid is not None else d
            parts = []
            for i, (p, q) in enumerate(zip(marks, marks[1:], strict=False)):
                u, v = p + pad * (i > 0), max(p + pad * (i > 0), q - pad)
                parts.append({**analyze_span(src[u:v]), "spikes": int(np.sum(d[u:v] > SPIKE))})
        else:
            hi = a + n - 1 - sp
            # D-051: cận cảnh cắt vào giữa câu là điểm cắt có chủ đích → đo từng khúc giữa hai điểm cắt
            marks = [lo, *sorted(a + c for c in s.get("cut_frames") or [] if lo < a + c < hi), hi + 1]
            parts = [{**analyze_span(d[p + (i > 0):q - 1]), "spikes": int(np.sum(d[p + (i > 0):q - 1] > SPIKE))}
                     for i, (p, q) in enumerate(zip(marks, marks[1:], strict=False))]
        for x, p, q in zip(parts, marks, marks[1:], strict=False):  # tim đập, số tầng nhảy: nhịp là nội dung
            if any(a + u <= (p + q) / 2 < a + v for u, v in s.get("pulse_spans") or []):
                x["osc"] = x["twos"] = 0.0
        r = {"n": sum(x["n"] for x in parts), "spikes": sum(x["spikes"] for x in parts)}
        r.update({k: sum(x[k] * x["n"] for x in parts) / max(1, r["n"]) for k in ("osc", "twos")})
        shots[s["sid"]] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}
        tot += r["n"]
        osc_f += r["osc"] * r["n"]
        twos_f += r["twos"] * r["n"]
        spikes += r["spikes"]
    tot = max(tot, 1)
    return {"shots": shots, "osc_share": round(osc_f / tot, 4), "twos_share": round(twos_f / tot, 4),
            "spikes": spikes}


def check_jitter(m, blocking=False):
    """Check QA từ kết quả `measure`. blocking=True → ok=False thành ĐỎ qua qa.blocking (id `jitter`)."""
    bad = (m["osc_share"] > LIMITS["osc_share"] or m["twos_share"] > LIMITS["twos_share"]
           or m["spikes"] > LIMITS["spikes"])
    worst = sorted(m["shots"].items(), key=lambda kv: -(kv[1].get("osc", 0) + kv[1].get("twos", 0)))[:3]
    val = (f"rung {m['osc_share'] * 100:.1f}% · vẽ bước {m['twos_share'] * 100:.1f}% · giật {m['spikes']}"
           + (" — tệ nhất " + ", ".join(f"{k} {v.get('osc', 0) * 100:.0f}%" for k, v in worst) if bad else ""))
    sev = "red" if (bad and blocking) else ("yellow" if bad else "green")
    ok = (not bad) if blocking else (True if not bad else None)
    return Check(id="jitter", label_vi="độ giựt hình (jitter)", severity=sev, value=val,
                 limit=f"rung ≤ {LIMITS['osc_share'] * 100:.0f}%, vẽ bước ≤ {LIMITS['twos_share'] * 100:.0f}%, 0 giật",
                 detail=json.dumps(m["shots"], ensure_ascii=False), ok=ok)


def with_spine_frames(segments, work_dir):
    """Gắn `spine_frames` (= spine.L + 1 của job html) cho từng đoạn timeline; đoạn không có job/spine giữ nguyên."""
    out = []
    for s in segments:
        s = dict(s)
        try:
            with open(os.path.join(work_dir, "code", str(s.get("sid")), "job.json"), encoding="utf-8") as fh:
                job = json.load(fh)
            sp = job.get("spine") or {}
            if wins := (job.get("params") or {}).get("closeups"):
                s["cut_frames"] = sorted({f for w in wins for f in (w["a"], w["b"])})
                lib = closeups.config()["clips"]
                s["pulse_spans"] = [(w["a"], w["b"]) for w in wins if lib.get(w["clip"], {}).get("pulse")]
            if ((job.get("params") or {}).get("blender") or {}).get("cams"):   # D-055: phim nhiều góc máy cắt giữa câu
                s["cut_frames"], s["cams"] = bridge.cuts(job["params"], int(job["frames"])), True
            if isinstance(sp, dict) and sp.get("L"):
                s["spine_frames"] = int(sp["L"]) + 1
        except (OSError, ValueError):
            pass
        out.append(s)
    return out


def run(video_path, segments, work_dir=None, blocking=False):
    many = any(s.get("cams") for s in segments)
    d, mid = frame_diffs(video_path, blocks=True) if many else (frame_diffs(video_path), None)
    m = measure(d, segments, mid=mid)
    if work_dir:
        with open(os.path.join(work_dir, "jitter.json"), "w", encoding="utf-8") as fh:
            json.dump(m, fh, ensure_ascii=False, indent=1)
    return check_jitter(m, blocking=blocking), m
