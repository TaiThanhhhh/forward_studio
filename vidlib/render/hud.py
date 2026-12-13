"""Story HUD clock interpolation helpers (extracted from pipeline.py in Step 7)."""

def _parse_hud_clock(val):
    """Đọc mốc đồng hồ ('MM:SS', 'HH:MM:SS' hoặc số giây) → (seconds, show_hours, is_clock_str) hoặc None."""
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val), False, False
    if not isinstance(val, str):
        return None
    s = val.strip()
    if ":" in s:
        parts = s.split(":")
        try:
            nums = [float(p) for p in parts]
        except ValueError:
            return None
        if len(nums) == 2:
            return nums[0] * 60.0 + nums[1], False, True
        if len(nums) == 3:
            return nums[0] * 3600.0 + nums[1] * 60.0 + nums[2], True, True
        return None
    try:
        return float(s), False, False
    except ValueError:
        return None


def _fmt_hud_clock(sec, show_hours=False):
    tot = max(0, int(round(sec)))
    h = tot // 3600
    m = (tot % 3600) // 60
    s = tot % 60
    if show_hours or h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def _hud_decimals(a, b, given=None):
    if given is not None and not isinstance(given, bool):
        try:
            return max(0, min(3, int(given)))
        except (TypeError, ValueError):
            pass

    def _d(v):
        s = str(v)
        return min(2, len(s.split(".")[1])) if "." in s else 0

    return max(_d(a), _d(b))


def interpolate_story_hud(sb, tl, shot, seg):
    """Tính `story_hud` nội suy tuyến tính trên trục nội dung [0..content_end] cho một shot code.
    Trả về None nếu là outro, shot tắt `"story_hud": false`, hoặc cả storyboard lẫn shot đều không khai story_hud."""
    if seg is None or seg.get("sid") == "OUTRO" or not shot or shot.get("beat") == "outro":
        return None
    if shot.get("story_hud") is False:
        return None
    top_hud = sb.get("story_hud") if isinstance((sb or {}).get("story_hud"), dict) else None
    shot_hud = shot.get("story_hud") if isinstance(shot.get("story_hud"), dict) else None
    if not top_hud and not shot_hud:
        return None
    content_segs = [s for s in (tl or {}).get("segments", []) if s.get("sid") != "OUTRO"]
    content_end = max((int(s.get("start_f", 0)) + int(s.get("n", 0)) for s in content_segs), default=1)
    content_end = max(1, content_end)
    p0 = max(0.0, min(1.0, int(seg.get("start_f", 0)) / content_end))
    p1 = max(p0, min(1.0, (int(seg.get("start_f", 0)) + int(seg.get("n", 0))) / content_end))

    out = dict(top_hud or {})
    if shot_hud:
        out.update(shot_hud)
    has_shot_range = bool(shot_hud and ("from" in shot_hud or "to" in shot_hud))
    has_shot_prog = bool(shot_hud and ("progress_from" in shot_hud or "progress_to" in shot_hud))

    base_p0 = float((top_hud or {}).get("progress_from", 0.0))
    base_p1 = float((top_hud or {}).get("progress_to", 1.0))
    if not has_shot_prog:
        out["progress_from"] = round(base_p0 + (base_p1 - base_p0) * p0, 4)
        out["progress_to"] = round(base_p0 + (base_p1 - base_p0) * p1, 4)

    if not has_shot_range and top_hud and ("from" in top_hud or "to" in top_hud):
        kind = str(out.get("kind") or "meter").lower()
        raw_a = top_hud.get("from", top_hud.get("to"))
        raw_b = top_hud.get("to", top_hud.get("from"))
        if kind == "clock":
            pa, pb = _parse_hud_clock(raw_a), _parse_hud_clock(raw_b)
            if pa and pb:
                va, hrs_a, str_a = pa
                vb, hrs_b, str_b = pb
                v0 = va + (vb - va) * p0
                v1 = va + (vb - va) * p1
                if str_a or str_b:
                    out["from"] = _fmt_hud_clock(v0, hrs_a or hrs_b)
                    out["to"] = _fmt_hud_clock(v1, hrs_a or hrs_b)
                else:
                    out["from"] = round(v0, 2)
                    out["to"] = round(v1, 2)
        else:
            try:
                va, vb = float(raw_a), float(raw_b)
            except (TypeError, ValueError):
                pass
            else:
                dec = _hud_decimals(raw_a, raw_b, out.get("decimals"))
                if "decimals" not in out:
                    out["decimals"] = dec
                out["from"] = round(va + (vb - va) * p0, max(dec, 2))
                out["to"] = round(va + (vb - va) * p1, max(dec, 2))
    return out


def question_hud_for_shot(sb, shot_idx):
    """Part D (question_arc) — nhãn câu hỏi nhỏ ở phía trên từ giây 1 tới shot đáp án;
    tại shot đáp án đóng dấu đáp án bằng màu accent. Trả về None nếu storyboard không có question_arc.
    """
    qa_arc = (sb or {}).get("question_arc") or {}
    q = str(qa_arc.get("question") or "").strip()
    if not q:
        return None
    shots = (sb or {}).get("shots") or []
    ids = [s.get("id") for s in shots if isinstance(s, dict)]
    ans_sid = qa_arc.get("answer_shot")
    ans_idx = ids.index(ans_sid) if ans_sid in ids else len(ids) - 1
    if shot_idx < ans_idx:
        return {
            "mode": "question", "label": "QUESTION", "text": q,
            "role": "muted", "start_sec": 1.0 if shot_idx == 0 else 0.0,
        }
    ans_kws = qa_arc.get("answer_keywords") or []
    stamp = str(ans_kws[0]).upper() if ans_kws else "ANSWER"
    return {"mode": "answer", "label": "ANSWER", "text": stamp, "role": "accent", "start_sec": 0.0}
