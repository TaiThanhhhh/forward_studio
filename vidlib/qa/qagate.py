"""Cổng QA đỏ/vàng/xanh (AUD-901/902/905) + kiểm spec file thật bằng ffprobe (AUD-301/305/306/307/401).

Mỗi dòng kiểm (nhãn → (giá trị, đạt?)) được xếp mức:
- xanh: đạt;
- đỏ:   không đạt và nhãn bắt đầu bằng một tiền tố trong `config/channel.json → qa.blocking` → CHẶN xuất bản
        (không ghi publish.md, không xuất gói nền tảng, pipeline thoát mã 12 `qa_failed`);
- vàng: không đạt nhưng không chặn, hoặc không đo được (giá trị None).
`--accept-qa` cho phép người làm duyệt tay một video đỏ (ghi lại trong manifest).
"""
import json

from ..common import channel, run

DEFAULT_BLOCKING = [
    "dimensions", "fps", "audio_tracks", "codec", "loudness", "true_peak", "freeze", "black_frame",
    "text_spelling", "text_overlap", "color_bt709", "pix_fmt", "faststart", "audio_48khz",
    "corrupt_file", "platform_metadata", "rights_forbidden", "duplicate_frame",
    "text_on_object", "motion", "ocr_readable", "facts_ledger", "seo_shorts", "hook", "cast",
    "retention_script", "question_arc", "video_brightness", "dead_air", "hook_frame_fill", "shot_match",
    "graphic_risk", "jitter", "caption_over_subject", "title_over_subject", "label_over_subject", "empty_frame",
]


def blocking():
    raw = list((channel().get("qa") or {}).get("blocking") or DEFAULT_BLOCKING)
    from ..qa.runner import LEGACY_PREFIX_TO_ID  # noqa: PLC0415
    return [LEGACY_PREFIX_TO_ID.get(item, item) for item in raw]


def level(label, ok, check_id=None):
    if ok is True:
        return "green"
    if ok is None:
        return "yellow"
    from ..qa.runner import resolve_id  # noqa: PLC0415
    cid = resolve_id(label, explicit_id=check_id)
    return "red" if cid in set(blocking()) else "yellow"


def classify(checks):
    """checks: {nhãn: (giá trị, đạt?)} hoặc list[Check] → [{id, label, value, ok, level, ...}]."""
    from ..qa.runner import to_checks  # noqa: PLC0415
    return [c.to_row() for c in to_checks(checks, level)]


def verdict(rows):
    lv = {r["level"] for r in rows}
    return "red" if "red" in lv else "yellow" if "yellow" in lv else "green"


FILE_IDS = frozenset(("dimensions", "fps", "audio_tracks", "codec", "loudness", "true_peak", "lra", "color_bt709",
                      "color_range", "pix_fmt", "faststart", "bitrate", "h264_profile", "audio_48khz"))


def fold(checks, resolve):
    """D-043: gom dòng ĐẠT về định dạng tệp và nguồn đã có trong sổ quyền thành hai dòng; dòng không đạt vẫn đứng riêng."""
    out, spec, known = {}, 0, []
    for label, (val, ok) in checks.items():
        if ok is True and resolve(label) in FILE_IDS:
            spec += 1
        elif resolve(label) == "rights_note" and ok is not False and "chưa có trong" not in str(val):
            known.append((label.partition(": ")[2], ok))
        else:
            out[label] = (val, ok)
    if spec:
        out["định dạng tệp (hình, màu, tiếng)"] = (f"{spec} mục đạt", True)
    if known:
        note = [a for a, ok in known if ok is None]
        out["quyền: nguồn dùng trong video"] = (f"{len(known)} nguồn đều có trong sổ quyền"
                                                + (f" · có ghi chú: {', '.join(note)}" if note else ""), True)
    return out


def summary(rows):
    v = verdict(rows)
    reds = [r for r in rows if r["level"] == "red"]
    yel = [r for r in rows if r["level"] == "yellow"]
    return {"verdict": v, "red": len(reds), "yellow": len(yel), "green": len(rows) - len(reds) - len(yel),
            "red_items": [f"{r['label']}: {r['value']}" for r in reds],
            "yellow_items": [f"{r['label']}: {r['value']}" for r in yel]}


# ------------------------------------------------------------------ spec file (ffprobe)
def probe_full(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], "ffprobe")
    return json.loads(r.stdout.decode("utf-8", "replace"))


def moov_first(path):
    """True nếu atom moov nằm trước mdat (faststart)."""
    with open(path, "rb") as fh:
        pos = 0
        while True:
            fh.seek(pos)
            hdr = fh.read(16)
            if len(hdr) < 8:
                return False
            size = int.from_bytes(hdr[:4], "big")
            kind = hdr[4:8]
            if size == 1:
                size = int.from_bytes(hdr[8:16], "big")
            if kind == b"moov":
                return True
            if kind == b"mdat":
                return False
            if size < 8:
                return False
            pos += size


def spec_checks(path, max_mbps=None):
    """Dòng kiểm spec container/codec của một MP4 thật: màu BT.709, dải tv, yuv420p, faststart, edit list, bitrate,
    audio 48 kHz. Không đọc được file → một dòng đỏ 'file hỏng'."""
    try:
        d = probe_full(path)
    except Exception as e:  # noqa: BLE001
        return {"file hỏng / không đọc được": (str(e).splitlines()[0][:80], False)}
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = d.get("format") or {}
    color = (v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"))
    br = float(fmt.get("bit_rate") or 0) / 1e6
    cap = max_mbps or float((channel().get("qa") or {}).get("max_mbps", 20))
    out = {
        "màu BT.709 (primaries/transfer/matrix)": ("/".join(str(c) for c in color), color == ("bt709", "bt709", "bt709")),
        "màu dải limited (tv)": (v.get("color_range"), v.get("color_range") == "tv"),
        "pix_fmt yuv420p": (v.get("pix_fmt"), v.get("pix_fmt") == "yuv420p"),
        "faststart (moov trước mdat)": ("có" if moov_first(path) else "không", moov_first(path)),
        "bitrate tổng": (f"{br:.1f} Mb/s (trần {cap:g})", br <= cap),
        "profile H.264": (f"{v.get('profile')} L{v.get('level')}", str(v.get("profile", "")).lower().startswith("high")),
    }
    if a is not None:
        out["audio 48 kHz"] = (a.get("sample_rate"), str(a.get("sample_rate")) == "48000")
    return out


def audio_checks(loud, target_lufs, tp_max):
    """loud: {lufs, true_peak, lra?} → dòng loudness + true peak (TP tách riêng, không còn khoảng nới +0.3 dB)."""
    if not loud or loud.get("lufs") is None:
        return {"loudness": ("không đo được", None)}
    out = {"loudness (LUFS tích hợp)": (f"{loud['lufs']:.1f} LUFS (mục tiêu {target_lufs:g} ±1)",
                                        abs(loud["lufs"] - target_lufs) <= 1.0),
           "true peak": (f"{loud['true_peak']:.1f} dBTP (≤ {tp_max:g})", loud["true_peak"] <= tp_max + 1e-6)}
    if loud.get("lra") is not None:
        out["LRA"] = (f"{loud['lra']:.1f} LU", loud["lra"] <= 12)
    return out
