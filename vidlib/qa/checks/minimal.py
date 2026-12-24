"""PHẦN M7 — đo khung hình của look minimal-studio: ít màu, nền ít nét, có khoảng trống, có quầng sau lưng, vật tách nền,
nhãn không đè vật chính/phụ đề. Ngưỡng ở `config/minimal_studio.json → qa`. Các kiểm cũ đòi nền DÀY chi tiết (flat_set,
empty_void, set_ink, frame_fill ≥ 20%) không áp cho look này."""

import os

import cv2
import numpy as np
from PIL import Image

from ...core.common import CONFIG_DIR, load_json
from ..types import Check

W, H = 270, 480
TITLE_Y = (265, 335)  # dải chữ của tiêu đề chương trên khung 1080×1920
CFG_PATH = os.path.join(CONFIG_DIR, "minimal_studio.json")


def config():
    return (load_json(CFG_PATH, {}) or {}).get("qa") or {}


def applies(style):
    from ... import textstyle  # noqa: PLC0415

    st = textstyle.load_style(style) if style else {}
    return str(((st or {}).get("world") or {}).get("look3d") or "") == "minimal_studio"


def _load(img):
    im = Image.open(img) if isinstance(img, (str, os.PathLike)) else img
    return np.asarray(im.convert("RGB").resize((W, H), Image.Resampling.BOX))


def measure(img, boxes=None, cfg=None):
    """Chỉ số của một khung. `boxes`: hộp bao vật chính [[x0,y0,x1,y1]…] theo tỉ lệ khung (nếu engine có ghi)."""
    cfg = cfg or config()
    a = _load(img)
    lab = cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    lum, chroma = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    smooth = cv2.GaussianBlur(lum, (0, 0), 1.0)
    edges = cv2.Canny((smooth * 2.55).astype(np.uint8), 24, 60) > 0
    # nền = phần sáng mượt của khung: trung vị theo vùng rộng; vật = chỗ sáng/đậm màu hơn nền đó rõ rệt
    back = (
        cv2.resize(cv2.medianBlur(cv2.resize((lum * 2.55).astype(np.uint8), (68, 120)), 41), (W, H)).astype(np.float32)
        / 2.55
    )
    fg = ((lum - back) > 14) | (chroma > float(cfg.get("chroma_min", 26)))
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    near = cv2.dilate((fg | edges).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    subj = fg.copy()
    if boxes:
        subj[:] = False
        for x0, y0, x1, y1 in boxes:
            subj[int(max(0, y0) * H) : int(min(1, y1) * H) + 1, int(max(0, x0) * W) : int(min(1, x1) * W) + 1] = True
    fat = cv2.dilate(subj.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    bg = ~fat
    # quầng: nền sát quanh vật sáng hơn nền ở góc khung
    ring = (cv2.dilate(subj.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0) & ~near
    corner = np.zeros((H, W), bool)
    k = 34
    corner[:k, :k] = corner[:k, -k:] = corner[-k:, :k] = corner[-k:, -k:] = True
    corner &= ~near
    halo = float(np.median(lum[ring]) - np.median(lum[corner])) if ring.sum() > 200 and corner.sum() > 200 else None
    col = chroma > float(cfg.get("chroma_min", 26))
    hue = (np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) + 360) % 360
    hist, _ = np.histogram(hue[col], bins=36, range=(0, 360))
    big = hist / float(W * H) >= float(cfg.get("hue_area_min", 0.004)) / 2
    groups = sum(1 for i in range(36) if big[i] and not big[i - 1]) or int(big.all())
    return {
        "bg_edge": round(float(edges[bg].mean()) if bg.any() else 0.0, 4),
        "empty": round(float((~near).mean()), 3),
        "subject": round(float(fg.mean()), 3),
        "halo": None if halo is None else round(halo, 1),
        "separation": round(float(np.percentile(lum[fg], 70) - np.median(back)), 1) if fg.any() else 0.0,
        "hues": int(groups),
        "bg_luma": round(float(np.median(back)), 1),
    }


def boxes_from_meta(work_dir, shot_ids, size=(1080, 1920)):
    """({shot: [hộp vật chính]}, {shot: [{text, box}]}) ở GIỮA shot, theo tỉ lệ khung — đọc meta.json engine ghi."""
    subj, labels = {}, {}
    k = (size[0], size[1], size[0], size[1])
    for sid in shot_ids:
        rows = (load_json(os.path.join(work_dir, "code", str(sid), "meta.json"), {}) or {}).get("subject_boxes") or []
        if not rows:
            continue
        mid = rows[len(rows) // 2]
        subj[sid] = [[v / q for v, q in zip(mid["box"], k)]]
        parts = [[v / q for v, q in zip(b, k)] for b in mid.get("parts") or []]        # từng vật, không cả khối
        labels[sid] = [
            {"text": b["text"], "box": [v / q for v, q in zip(b["box"], k)], "parts": parts} for b in mid.get("labels") or []
        ]
    return subj, labels


def _cover(box, b):
    """Phần diện tích `box` bị `b` che."""
    x0, y0, x1, y1 = box
    return max(0, min(x1, b[2]) - max(x0, b[0])) * max(0, min(y1, b[3]) - max(y0, b[1])) / max(1e-6, (x1 - x0) * (y1 - y0))


def title_overlaps(csb, work_dir, size=(1080, 1920)):
    """[(shot, tiêu đề, phần khung hình bị đè)] tiêu đề chương chữ trần (y 265–335) nằm trên một vật, xét MỌI khung đã đo."""
    from ...render import hud, subject_map  # noqa: PLC0415

    if not subject_map.title_on_top(csb):
        return []
    out, lim = [], float(config().get("title_overlap_max", 0.05))
    for shot in csb.get("shots") or []:
        sid = shot["id"]
        text = hud.resolve_chapter_step(csb, csb["story_hud"], sid)["text"]
        rows = (load_json(os.path.join(work_dir, "code", str(sid), "meta.json"), {}) or {}).get("subject_boxes") or []
        rows = [r for r in rows if r.get("parts")]
        if not text or not rows:
            continue
        half = min(0.41 * size[0], 20 * len(text))
        box = (size[0] / 2 - half, TITLE_Y[0], size[0] / 2 + half, TITLE_Y[1])
        share = sum(1 for r in rows if sum(_cover(box, b) for b in r["parts"]) > lim) / len(rows)
        if share > 0.1:
            out.append((sid, text, round(share, 2)))
    return out


def label_overlaps(csb, subject_boxes, label_boxes):
    """[(shot, chữ, tỉ lệ)] nhãn đè lên vật chính. Hộp theo tỉ lệ khung, cùng khung hình."""
    out = []
    for sid, labels in (label_boxes or {}).items():
        for lb in labels:
            x0, y0, x1, y1 = lb["box"]
            area = max(1e-6, (x1 - x0) * (y1 - y0))
            for b in lb.get("parts") or (subject_boxes or {}).get(sid) or []:
                ov = max(0.0, min(x1, b[2]) - max(x0, b[0])) * max(0.0, min(y1, b[3]) - max(y0, b[1]))
                if ov / area > 0.3 and lb.get("over") is not True:
                    out.append((sid, lb["text"], round(ov / area, 2)))
                    break
    return out


def labels_on_title(csb, work_dir, size=(1080, 1920)):
    """[(shot, chữ, phần khung hình)] nhãn nằm chồng lên tiêu đề chương, xét MỌI khung đã đo."""
    from ...render import hud, subject_map  # noqa: PLC0415

    if not subject_map.title_on_top(csb):
        return []
    out = []
    for shot in csb.get("shots") or []:
        text = hud.resolve_chapter_step(csb, csb["story_hud"], shot["id"])["text"]
        meta = load_json(os.path.join(work_dir, "code", str(shot["id"]), "meta.json"), {}) or {}
        rows = meta.get("subject_boxes") or []
        half = min(0.41 * size[0], 20 * len(text or ""))
        box = (size[0] / 2 - half, TITLE_Y[0], size[0] / 2 + half, TITLE_Y[1])
        hit = {}
        for r in rows:
            for lb in r.get("labels") or []:
                if text and _cover(lb["box"], box) > 0.05:
                    hit[lb["text"]] = hit.get(lb["text"], 0) + 1
        out += [(shot["id"], t, round(n / len(rows), 2)) for t, n in hit.items()]
    return out


def _row(cid, label, bad, rows, value, limit):
    share = len(bad) / max(1, len(rows))
    ok = share <= float(config().get("bad_share", 0.34))
    return Check(
        id=cid,
        label_vi=f"{label} ({cid})",
        severity="green" if ok else "yellow",
        value=value + (f" · lệch: {', '.join(bad[:4])}" if bad else ""),
        limit=limit,
        ok=ok,
    )


def staged_shots(csb):
    """Shot có phông cảnh thật (`env` trong take hoặc trong shot): nền CỐ Ý nhiều người, nhiều màu, không có quầng studio."""
    from ...plan.takes import in_scene  # noqa: PLC0415

    takes, out = (csb or {}).get("takes") or {}, set()
    order = [s["id"] for s in (csb or {}).get("shots") or []]
    for shot in (csb or {}).get("shots") or []:
        p = ((shot.get("code") or {}).get("params")) or {}
        if p.get("env") or in_scene(takes.get(p.get("take")) or {}, shot["id"], order).get("env"):
            out.add(shot["id"])
    return out


def check_frames(frames, *, csb=None, subject_boxes=None, label_boxes=None, work_dir=None):
    """frames: {shot_id: ảnh}. → (checks, rows)"""
    cfg = config()
    rows = [{"shot": sid, **measure(p, (subject_boxes or {}).get(sid), cfg)} for sid, p in (frames or {}).items()]
    if not rows:
        return [], []

    staged = staged_shots(csb)
    plain = [r for r in rows if r["shot"] not in staged]        # luật nền trống chỉ áp cho khung không có phông cảnh

    def bad(fn, src=None):
        return [r["shot"] for r in (rows if src is None else src) if fn(r)]

    def mean(k, src=None):
        v = [r[k] for r in (rows if src is None else src) if r[k] is not None]
        return sum(v) / len(v) if v else 0.0

    hal = [r for r in plain if r["halo"] is not None]
    checks = []
    if plain:
        checks += [
            _row(
                "color_noise",
                "số màu nhấn",
                bad(lambda r: r["hues"] > int(cfg.get("max_hue_groups", 3)), plain),
                plain,
                f"nhiều nhất {max(r['hues'] for r in plain)} nhóm màu",
                f"≤ {cfg.get('max_hue_groups', 3)} nhóm màu mỗi khung",
            ),
            _row(
                "busy_set",
                "nền ít nét",
                bad(lambda r: r["bg_edge"] > float(cfg.get("bg_edge_max", 0.045)), plain),
                plain,
                f"cạnh nền TB {mean('bg_edge', plain) * 100:.1f}%",
                f"≤ {float(cfg.get('bg_edge_max', 0.045)) * 100:.1f}%",
            ),
            _row(
                "empty_space",
                "khoảng trống quanh vật",
                bad(lambda r: not float(cfg["empty_min"]) <= r["empty"] <= float(cfg["empty_max"]), plain),
                plain,
                f"trống TB {mean('empty', plain) * 100:.0f}%",
                f"{float(cfg['empty_min']) * 100:.0f}–{float(cfg['empty_max']) * 100:.0f}%",
            ),
            _row(
                "halo_missing",
                "quầng sau lưng vật",
                [r["shot"] for r in hal if r["halo"] < float(cfg.get("halo_delta_min", 3))],
                hal or plain,
                f"quầng sáng hơn góc khung TB {mean('halo', plain):.1f}",
                f"≥ {cfg.get('halo_delta_min', 3)}",
            ),
        ]
    checks.append(
        _row(
            "subject_separation",
            "vật tách khỏi nền",
            bad(lambda r: r["separation"] < float(cfg.get("separation_luma_min", 26))),
            rows,
            f"chênh sáng TB {mean('separation'):.0f}",
            f"≥ {cfg.get('separation_luma_min', 26)}",
        )
    )
    over = label_overlaps(csb, subject_boxes, label_boxes) + (labels_on_title(csb, work_dir) if work_dir else [])
    checks.append(
        Check(
            id="label_over_subject",
            label_vi="nhãn không đè vật chính (label_over_subject)",  # và không chồng tiêu đề chương
            severity="red" if over else "green",
            value="; ".join(f"{s} “{t}” {v:.0%}" for s, t, v in over[:4]) or "đạt",
            limit="nhãn đè vật chính ≤ 30% diện tích nhãn; không chồng tiêu đề chương",
            ok=not over,
        )
    )
    if work_dir:
        t_over = title_overlaps(csb, work_dir)
        checks.append(
            Check(
                id="title_over_subject",
                label_vi="tiêu đề chương không đè hình (title_over_subject)",
                severity="red" if t_over else "green",
                value="; ".join(f"{s} “{t}” {v:.0%} thời lượng" for s, t, v in t_over[:4]) or "đạt",
                limit="≤ 10% số khung có vật dưới tiêu đề",
                ok=not t_over,
            )
        )
    return checks, rows
