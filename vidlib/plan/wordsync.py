"""Vòng 28 (WP-4) — Keyframe khớp từng chữ của lời đọc (`at: {"word": ...}`).

Nguồn mốc: `vo` đã căn từ `vidlib/vo.py` (ElevenLabs / Edge WordBoundary / whisper / căn khoảng lặng).
`codeshot.py` đổi mọi `at` dạng từ thành số (`u` hoặc `frame`) TRƯỚC khi ghi `job.json` → engine không
bao giờ chứa logic thời gian lời nói.

Quy ước:
- `at = {"word": str, "nth": int = 1, "offset": float = 0.0, "edge": "start" | "end", "lead": int | None}`
- Luật thời điểm: hình/nhãn bắt đầu 0–3 frame TRƯỚC từ khoá (mặc định từ `channel.json → vo.react_lead_default`,
  giới hạn trong `react_lead_frames`), và nếu `clamp_read=True` đảm bảo còn ≥ 0.7 s đọc trước hết shot.
- Không tìm thấy từ → ném `WordSyncError` (lỗi lint / exit 3), KHÔNG âm thầm rơi về `u`.
"""
import copy
import os
import re
import unicodedata


from .. import tts
from ..common import FPS, StudioError, channel, clamp


class WordSyncError(StudioError):
    """Lỗi thiếu từ neo hoặc mốc từ không khớp — dừng pipeline với exit 3 (lint_failed / storyboard_invalid)."""


def _fold(s):
    s = unicodedata.normalize("NFD", str(s or "").lower()).replace("đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn" and (c.isalnum() or c in "°%"))


def _tokens_of(text):
    return [_fold(t) for t in re.split(r"\s+", tts.strip_tags(text or "").strip()) if _fold(t)]


def is_word_at(val):
    """True nếu `val` là mốc dạng từ `{"word": "..."}`."""
    return isinstance(val, dict) and isinstance(val.get("word"), str) and bool(val["word"].strip())


def default_lead_frames():
    vo_cfg = (channel().get("vo") or {})
    lo, hi = vo_cfg.get("react_lead_frames", [0, 3])
    dflt = vo_cfg.get("react_lead_default", 2)
    return int(round(clamp(float(dflt), float(lo), float(hi))))


def _extract_marks(shot, marks, fps=FPS):
    """Rút danh sách `[{"w", "start", "end"}]` (thời gian tương đối theo shot, giây) + `(shot_t0, shot_dur, n_frames)`.

    `marks` chấp nhận:
    - list các dict `{"w", "start", "end"}` (thời gian tương đối theo shot, hoặc tuyệt đối nếu `shot` có `start_f`),
    - dict `vo` từ `vidlib/vo.py` (`{"lines": [{"shots": [...], "words": [...]}]}`).
    """
    shot = shot or {}
    seg = shot.get("seg") if isinstance(shot.get("seg"), dict) else shot
    t0 = float(seg["start_f"]) / fps if "start_f" in seg else float(seg.get("t0", 0.0) or 0.0)
    if "n" in seg:
        n_frames = max(1, int(seg["n"]))
    elif "frames" in seg:
        n_frames = max(1, int(seg["frames"]))
    else:
        n_frames = max(1, int(round(float(seg.get("dur") or shot.get("target_sec") or 3.0) * fps)))
    dur = float(seg.get("dur") or (n_frames / fps))

    if isinstance(marks, dict) and "lines" in marks:
        shot_idx = shot.get("shot_idx")
        all_words = []
        picked = []
        if shot_idx is not None:
            for ln in marks.get("lines") or []:
                if shot_idx in (ln.get("shots") or []):
                    picked.extend(ln.get("words") or [])
        if not picked:
            for ln in marks.get("lines") or []:
                for w in ln.get("words") or []:
                    all_words.append(w)
                    if t0 - 0.12 <= float(w.get("start", 0.0)) <= t0 + dur + 0.12:
                        picked.append(w)
        # Chuyển sang thời gian tương đối theo shot
        rel = [
            {
                "w": w.get("w", ""),
                "start": float(w.get("start", 0.0)) - t0,
                "end": float(w.get("end", w.get("start", 0.0))) - t0,
            }
            for w in picked
        ]
        return rel, t0, dur, n_frames

    raw_list = list(marks or [])
    # Nếu mốc mang thời gian tuyệt đối lớn hơn t0 và `start_f` > 0 → tự quy về tương đối theo shot
    is_abs = bool(t0 > 0.05 and raw_list and min(float(w.get("start", 0.0)) for w in raw_list) >= t0 - 0.15)
    rel = [
        {
            "w": w.get("w", ""),
            "start": float(w.get("start", 0.0)) - (t0 if is_abs else 0.0),
            "end": float(w.get("end", w.get("start", 0.0))) - (t0 if is_abs else 0.0),
        }
        for w in raw_list
    ]
    return rel, t0, dur, n_frames


def _find_word_mark(word_query, rel_marks, nth=1):
    """Tìm lần xuất hiện thứ `nth` (1-indexed) của `word_query` (1 từ hoặc cụm từ ngắn) trong `rel_marks`."""
    q_toks = _tokens_of(word_query)
    if not q_toks:
        return None
    m_toks = [_fold(w.get("w", "")) for w in rel_marks]
    hits = []
    if len(q_toks) == 1:
        want = q_toks[0]
        # Ưu tiên khớp đúng từ; chỉ khớp chứa nếu không có khớp đúng
        exact = [i for i, tok in enumerate(m_toks) if tok == want]
        if exact:
            hits = [(i, i) for i in exact]
        else:
            hits = [(i, i) for i, tok in enumerate(m_toks) if want and want in tok]
    else:
        L = len(q_toks)
        for i in range(0, len(m_toks) - L + 1):
            if m_toks[i:i + L] == q_toks:
                hits.append((i, i + L - 1))
    idx = max(1, int(nth or 1)) - 1
    if idx >= len(hits):
        return None
    i0, i1 = hits[idx]
    return {
        "w": " ".join(rel_marks[k]["w"] for k in range(i0, i1 + 1)),
        "start": float(rel_marks[i0]["start"]),
        "end": float(rel_marks[i1]["end"]),
    }


def resolve(at, shot, marks, *, fps=FPS, lead_frames=None, min_read_sec=0.7, clamp_read=False):
    """Đổi `at = {"word", "nth"=1, "offset"=0, "edge"="start"|"end", "lead"=None}` → chỉ số `frame` (int) trong shot.

    Không tìm thấy từ → ném `WordSyncError` (không âm thầm rơi về `u`).
    """
    if not is_word_at(at):
        raise WordSyncError(f"Mốc `at` dạng từ không hợp lệ: {at!r} (cần dict có 'word').")
    sid = (shot or {}).get("id") or (shot or {}).get("sid") or "?"
    word = at["word"].strip()
    nth = int(at.get("nth") or 1)
    offset = float(at.get("offset") or 0.0)
    edge = str(at.get("edge") or "start").lower()
    if edge not in ("start", "end"):
        raise WordSyncError(f"{sid}: at.edge '{edge}' không hợp lệ (chỉ 'start' hoặc 'end').")

    rel_marks, _t0, dur, n_frames = _extract_marks(shot, marks, fps=fps)
    if not rel_marks:
        raise WordSyncError(
            f"{sid}: mốc từ '{word}' không thể căn vì shot chưa có dữ liệu timing/VO (không tự rơi về u)."
        )
    hit = _find_word_mark(word, rel_marks, nth=nth)
    if hit is None:
        avail = " ".join(m["w"] for m in rel_marks[:16])
        raise WordSyncError(
            f"{sid}: không tìm thấy từ '{word}' (lần thứ {nth}) trong mốc lời đọc của shot (có: \"{avail}\")."
        )

    base_t = hit["start"] if edge == "start" else hit["end"]
    if at.get("lead") is not None:
        lead_f = int(round(clamp(float(at["lead"]), 0.0, 3.0)))
    elif lead_frames is not None:
        lead_f = int(round(clamp(float(lead_frames), 0.0, 3.0)))
    else:
        lead_f = default_lead_frames() if edge == "start" else 0
    t_sec = base_t - (lead_f / float(fps)) + offset
    if clamp_read or at.get("clamp_read"):
        max_t = max(0.0, dur - float(min_read_sec))
        t_sec = min(t_sec, max_t)
    frame = int(round(t_sec * fps))
    return int(clamp(frame, 0, max(0, n_frames - 1)))


def resolve_shot_params(params, shot, marks, *, fps=FPS):
    """Duyệt toàn bộ `code.params` của 1 shot, đổi mọi `at` dạng `{"word": ...}` thành số (`u` hoặc `frame`).

    Áp cho:
    - `stage`: `props[].keys[].at`, `camera.keys[].at`, `focus_pull[].at`, `fx[].at` / `fx[].start_at` / `fx[].end_at`,
      `body.release` (hoặc `props[].body.release`), `explode.at` / `explode.start_at`, `light_sweep.at`.
    - `html` `scene`: `actors[].keys[].at`, `labels[].at`, `callouts[].at`, và bất kỳ khoá nào có `at: {"word": ...}`.

    Trả về `(resolved_params, events)` với `events = [{where, word, frame, u, t_shot, t_abs, sfx}]`.
    Nếu thiếu từ → ném `WordSyncError` ngay.
    """
    out = copy.deepcopy(params or {})
    _, t0, _dur, n_frames = _extract_marks(shot, marks, fps=fps)
    events = []

    def _conv(at_dict, where, as_frame=False, clamp_read=False):
        f = resolve(at_dict, shot, marks, fps=fps, clamp_read=clamp_read)
        u = round(f / max(n_frames - 1, 1), 6)
        ev = {
            "where": where,
            "word": at_dict["word"],
            "frame": f,
            "u": u,
            "t_shot": round(f / float(fps), 3),
            "t_abs": round(t0 + f / float(fps), 3),
        }
        if at_dict.get("sfx"):
            ev["sfx"] = str(at_dict["sfx"])
        events.append(ev)
        return f if as_frame else u

    def _walk(node, path):
        if isinstance(node, list):
            for i, item in enumerate(node):
                _walk(item, f"{path}[{i}]")
            return
        if not isinstance(node, dict):
            return
        is_label = any(tok in path for tok in ("labels", "callouts", "text"))
        for k in list(node.keys()):
            v = node[k]
            sub = f"{path}.{k}" if path else k
            if k in ("at", "u", "start_at", "end_at", "release", "from_at", "to_at", "hold_at", "t_in") and is_word_at(v):
                sfx_name = v.get("sfx") or node.get("sfx")
                at_spec = dict(v)
                if sfx_name and not at_spec.get("sfx"):
                    at_spec["sfx"] = sfx_name
                u_val = _conv(at_spec, sub, as_frame=False, clamp_read=is_label)
                # `keys[].at` trong stage/html là vị trí [x,y,z], còn thời điểm là `u` (0..1) → đổi sang `u`.
                in_key_like = any(tok in path for tok in (".keys[", ".focus_pull[", ".camera[", ".labels["))
                if k == "at" and in_key_like:
                    node.pop("at", None)
                    node["u"] = u_val
                else:
                    node[k] = u_val
            elif k == "frame" and is_word_at(v):
                node[k] = _conv(v, sub, as_frame=True, clamp_read=is_label)
            else:
                _walk(v, sub)

    _walk(out, "params")
    return out, events


def has_word_at(obj):
    """True nếu bất kỳ nơi nào trong dict/list có `{"word": "..."}` cần `wordsync`."""
    if is_word_at(obj):
        return True
    if isinstance(obj, dict):
        return any(has_word_at(v) for v in obj.values())
    if isinstance(obj, list):
        return any(has_word_at(v) for v in obj)
    return False


# ------------------------------------------------------------------ Mốc theo từ trong một cú máy liền (D-047)
# Khoá nằm ở `storyboard.takes` ghi {"shot": "C05", "word": "faster", "nth"?, "offset"?, "edge"?, ...giá trị}.
# `u` do tool điền: lúc viết là ước lượng theo độ dài từ, lúc dựng là đúng mốc giọng đọc.
# Nhờ vậy tim, tốc độ, nét mặt đổi ngay ở chữ đang đọc.
def word_keys(node):
    """Mọi khoá {shot, word} nằm trong `node` (vật, nhãn, máy quay, phản ứng nhân vật)."""
    if isinstance(node, list):
        for x in node:
            yield from word_keys(x)
    elif isinstance(node, dict):
        if isinstance(node.get("shot"), str) and isinstance(node.get("word"), str):
            yield node
        for v in node.values():
            yield from word_keys(v)


def guess_marks(text, dur):
    """Mốc từ ước lượng khi chưa có giọng: chia thời lượng theo số chữ cái, dấu câu nghỉ thêm một nhịp."""
    words = tts.strip_tags(text or "").split()
    weight = [len(_fold(w)) + 1.5 + (3 if w[-1:] in ",.:;?!" else 0) for w in words]
    unit, at, out = max(0.3, float(dur) - 0.2) / max(1.0, sum(weight)), 0.08, []
    for w, k in zip(words, weight):
        out.append({"w": w, "start": round(at, 3), "end": round(at + k * unit * 0.85, 3)})
        at += k * unit
    return out


def locked_marks(work):
    """{cảnh: mốc từ thật} đã khoá sau khi có giọng (`work/timeline_lock.json`); chưa có thì rỗng."""
    from ..common import load_json  # noqa: PLC0415
    shots = (load_json(os.path.join(work, "timeline_lock.json"), {}) or {}).get("shots") or {}
    return {sid: [{"w": w, "start": a, "end": b} for w, a, b in v.get("words") or []] for sid, v in shots.items()}


def place_take_words(node, shots, segs=None, *, vo=None, locked=None, only_missing=False, fps=FPS):
    """Điền `u` cho mọi khoá {shot, word} trong `node` (sửa tại chỗ) → danh sách mốc [{shot, word, frame, u}].

    Nguồn theo thứ tự: `vo` (lúc dựng) → `locked` (đã có giọng) → ước lượng. Sai từ thì ném `WordSyncError`."""
    by_id = {s.get("id"): (i, s) for i, s in enumerate(shots or [])}
    events = []
    for k in word_keys(node):
        if only_missing and isinstance(k.get("u"), (int, float)):
            continue
        sid = k["shot"]
        if sid not in by_id:
            raise WordSyncError(f"Mốc từ '{k['word']}' trỏ tới cảnh không có: {sid}.")
        idx, shot = by_id[sid]
        seg = (segs or {}).get(sid) or {}
        n = int(seg.get("n") or max(2, round(float(shot.get("target_sec") or 2) * fps)))
        if vo and seg:
            ctx, marks = {"id": sid, "shot_idx": idx, "seg": {"start_f": int(seg.get("start_f") or 0), "n": n}}, vo
        else:
            ctx, marks = {"id": sid, "seg": {"n": n}}, (locked or {}).get(sid) or guess_marks(shot.get("vo"), n / fps)
        f = resolve({a: k[a] for a in ("word", "nth", "offset", "edge", "lead") if a in k}, ctx, marks, fps=fps)
        k["u"] = round(f / max(1, n - 1), 5)
        events.append({"shot": sid, "word": k["word"], "frame": f, "u": k["u"]})
    return events


def _lint_take_words(sb, texts):
    """Từ phải có trong câu đọc của cảnh; phim đã dùng mốc từ thì cảnh nào cũng nên có ít nhất một thay đổi bám vào lời."""
    issues, used = [], set()
    for k in word_keys(sb.get("takes") or {}):
        sid, toks = k["shot"], _tokens_of(texts.get(k["shot"], ""))
        used.add(sid)
        if _find_word_mark(k["word"], [{"w": t, "start": 0, "end": 0} for t in toks], int(k.get("nth") or 1)) is None:
            issues.append({"level": "error", "where": sid,
                           "msg": f"[nhịp từ] từ '{k['word']}' không có trong câu đọc (\"{texts.get(sid, '')[:90]}\")."})
    if used:
        for sid, text in texts.items():
            if text and sid not in used:
                issues.append({"level": "warn", "where": sid,
                               "msg": "[nhịp từ] chưa có vật hay nhân vật nào đổi theo một từ của câu đọc."})
    return issues


# ------------------------------------------------------------------ Linter tĩnh (chạy ở stage prompts → exit 3)
_WORD_AT_KEYS = ("at", "u", "start_at", "end_at", "release", "from_at", "to_at", "hold_at", "t_in", "frame")


def _collect_word_refs(obj, path=""):
    refs = []
    if isinstance(obj, list):
        for i, item in enumerate(obj):
            refs.extend(_collect_word_refs(item, f"{path}[{i}]"))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            sub = f"{path}.{k}" if path else k
            if k in _WORD_AT_KEYS and is_word_at(v):
                refs.append((sub, v))
            else:
                refs.extend(_collect_word_refs(v, sub))
    return refs


def lint_storyboard(sb):
    """Kiểm tĩnh storyboard trước khi render:
    1. Mọi `at: {"word": ...}` trong `code.params` và `text_fx` phải khớp từ trong VO của shot (sai → error / exit 3).
    2. Mỗi beat hình có lời đọc nên có từ neo (`anchor_word`, `at.word`, hoặc `sync: vo_word:...`) (thiếu → warn).
    """
    issues = []
    shots = sb.get("shots") or []
    # Map mỗi shot tới toàn bộ lời đọc phủ qua shot đó (kể cả shot không có `vo` riêng nhưng minh hoạ tiếp câu trước)
    line_text_by_shot = {}
    cur_text = ""
    for s in shots:
        if tts.strip_tags(s.get("vo") or ""):
            cur_text = tts.strip_tags(s.get("vo") or "")
        line_text_by_shot[s.get("id", "?")] = cur_text

    issues += _lint_take_words(sb, line_text_by_shot)
    for s in shots:
        sid = s.get("id", "?")
        vo_txt = line_text_by_shot.get(sid, "")
        vo_toks = _tokens_of(vo_txt)
        code = s.get("code") or {}
        params = code.get("params") or {}
        refs = _collect_word_refs(params, "code.params") + _collect_word_refs(s.get("text_fx") or [], "text_fx")

        for where, spec in refs:
            edge = str(spec.get("edge") or "start").lower()
            if edge not in ("start", "end"):
                issues.append({"level": "error", "where": sid,
                               "msg": f"[wordsync] {where}.edge='{edge}' không hợp lệ (chỉ 'start'|'end')."})
            q_toks = _tokens_of(spec.get("word", ""))
            nth = int(spec.get("nth") or 1)
            if not q_toks:
                issues.append({"level": "error", "where": sid,
                               "msg": f"[wordsync] {where}.word trống."})
                continue
            if not vo_toks:
                issues.append({"level": "error", "where": sid,
                               "msg": f"[wordsync] {where} neo vào từ '{spec['word']}' nhưng shot không có lời đọc VO."})
                continue
            if len(q_toks) == 1:
                want = q_toks[0]
                hits = [i for i, t in enumerate(vo_toks) if t == want] or [i for i, t in enumerate(vo_toks) if want in t]
            else:
                L = len(q_toks)
                hits = [i for i in range(0, len(vo_toks) - L + 1) if vo_toks[i:i + L] == q_toks]
            if len(hits) < nth:
                issues.append({
                    "level": "error",
                    "where": sid,
                    "msg": f"[wordsync] {where} yêu cầu từ '{spec['word']}' (lần {nth}) nhưng không có trong VO của shot "
                           f"(\"{vo_txt[:90]}\"). Sửa đúng từ có trong VO — không tự rơi về u.",
                })

        # Kiểm từ neo của beat hình (mức vàng)
        if vo_txt and (code.get("scene") or s.get("text_fx")):
            has_anchor = bool(
                s.get("anchor_word")
                or refs
                or any(str((fx or {}).get("sync") or "").find("vo_word:") >= 0 for fx in (s.get("text_fx") or []))
                or any((fx or {}).get("weight_split") for fx in (s.get("text_fx") or []))
            )
            if not has_anchor and s.get("beat") not in ("outro",):
                issues.append({
                    "level": "warn",
                    "where": sid,
                    "msg": "[wordsync] Beat hình chưa nêu từ neo (`anchor_word`, `at.word` hoặc `sync: vo_word:...`).",
                })

    return issues


# ------------------------------------------------------------------ Đo độ chính xác mốc từ (whisper / acoustic fallback)


def verdict(m):
    """(chuỗi mô tả tiếng Việt, đạt?|None) cho `qa/report.md` (mức VÀNG khi vượt ngưỡng hoặc thiếu whisper)."""
    if not m:
        return ("không có VO", None)
    if m.get("method") == "whisper" and m.get("median_ms") is not None:
        s = f"whisper: trung vị {m['median_ms']:.1f}ms, tối đa {m['max_ms']:.1f}ms ({m['n_compared']} từ)"
        return (s, True if m.get("ok") else None)
    if m.get("median_ms") is not None:
        return (
            f"chưa cài whisper (kiểm biên âm đầu câu: trung vị {m['median_ms']:.1f}ms, tối đa {m['max_ms']:.1f}ms, "
            f"{m['n_compared']} câu · nguồn: {m.get('timing_source', '?')})",
            None,
        )
    return (f"chưa đo được ({m.get('note', 'thiếu whisper')})", None)
