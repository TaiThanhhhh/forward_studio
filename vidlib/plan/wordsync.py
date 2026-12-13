"""Vòng 28 (WP-4) — Keyframe khớp từng chữ của lời đọc (`at: {"word": ...}`).

Nguồn mốc: `vo` đã căn từ `vidlib/vo.py` (ElevenLabs / Edge WordBoundary / whisper / căn khoảng lặng).
`codeshot.py` đổi mọi `at` dạng từ thành số (`u` hoặc `frame`) TRƯỚC khi ghi `job.json` → engine không
bao giờ chứa logic thời gian lời nói (cùng kiến trúc với `boardplan.py`).

Quy ước:
- `at = {"word": str, "nth": int = 1, "offset": float = 0.0, "edge": "start" | "end", "lead": int | None}`
- Luật thời điểm: hình/nhãn bắt đầu 0–3 frame TRƯỚC từ khoá (mặc định từ `channel.json → vo.react_lead_default`,
  giới hạn trong `react_lead_frames`), và nếu `clamp_read=True` đảm bảo còn ≥ 0.7 s đọc trước hết shot.
- Không tìm thấy từ → ném `WordSyncError` (lỗi lint / exit 3), KHÔNG âm thầm rơi về `u`.
"""
import copy
import re
import unicodedata

import numpy as np

from .. import timing, tts
from ..common import FPS, StudioError, channel, clamp
from ..core.wav import write_wav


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


def resolve_u(at, shot, marks, *, fps=FPS, lead_frames=None, min_read_sec=0.7, clamp_read=False):
    """Đổi `at` dạng từ → `u` chuẩn hoá `[0.0, 1.0]` cho các engine nhận keyframe theo `u`."""
    _, _, _, n_frames = _extract_marks(shot, marks, fps=fps)
    f = resolve(at, shot, marks, fps=fps, lead_frames=lead_frames, min_read_sec=min_read_sec, clamp_read=clamp_read)
    return round(f / max(n_frames - 1, 1), 6)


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
    3. Video có cảnh 3D `stage` + VO nên có ≥ 1 "khoảnh khắc 3D đúng chữ" (`at.word` trong `stage`) (thiếu → warn).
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

    has_stage_3d = False
    has_word_3d_moment = False
    has_any_word_sync = False

    for s in shots:
        sid = s.get("id", "?")
        vo_txt = line_text_by_shot.get(sid, "")
        vo_toks = _tokens_of(vo_txt)
        code = s.get("code") or {}
        params = code.get("params") or {}
        is_stage = code.get("scene") == "stage" and code.get("engine") in (None, "three")
        if is_stage and vo_txt:
            has_stage_3d = True

        refs = _collect_word_refs(params, "code.params") + _collect_word_refs(s.get("text_fx") or [], "text_fx")
        if refs:
            has_any_word_sync = True
            if is_stage:
                has_word_3d_moment = True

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

    if has_stage_3d and not has_word_3d_moment and not has_any_word_sync:
        issues.append({
            "level": "warn",
            "where": "wordsync",
            "msg": "[wordsync] Video có `stage` 3D nhưng chưa có 'khoảnh khắc 3D đúng chữ' (`at.word`).",
        })
    return issues


# ------------------------------------------------------------------ Đo độ chính xác mốc từ (whisper / acoustic fallback)
def measure_vo_accuracy(vo_obj):
    """So mốc từ gốc trong `vo_obj` với whisper (nếu cài) để đo độ lệch ms (mục tiêu: trung vị ≤ 40 ms, tối đa ≤ 200 ms).

    Nếu máy chưa cài faster-whisper/openai-whisper: KHÔNG bịa số whisper — ghi rõ `whisper_available=False`
    và đo kiểm chéo biên độ bắt đầu từng câu trên audio thật (`method="acoustic_onset"`).
    """
    if not vo_obj or not vo_obj.get("lines") or vo_obj.get("audio") is None:
        return None
    audio = np.asarray(vo_obj["audio"], np.float32)
    mono = audio.mean(axis=1) if audio.ndim == 2 else audio
    sr = int(vo_obj.get("sr") or 48000)
    lines = vo_obj["lines"]
    orig_words = [w for ln in lines for w in (ln.get("words") or [])]
    if not orig_words:
        return None

    ww, why = timing.whisper_words(mono, sr, write_wav)
    if ww:
        matched = timing.match_whisper(ww, lines) or []
        diffs_ms = []
        for a, b in zip(orig_words, matched):
            if _fold(a.get("w")) == _fold(b.get("w")):
                diffs_ms.append(abs(float(a["start"]) - float(b["start"])) * 1000.0)
        if diffs_ms:
            arr = np.asarray(diffs_ms, float)
            med = round(float(np.median(arr)), 1)
            p95 = round(float(np.percentile(arr, 95)), 1)
            mx = round(float(np.max(arr)), 1)
            return {
                "method": "whisper",
                "whisper_available": True,
                "note": why,
                "timing_source": vo_obj.get("timing", ""),
                "n_compared": int(len(diffs_ms)),
                "median_ms": med,
                "p95_ms": p95,
                "max_ms": mx,
                "ok": bool(med <= 40.0 and mx <= 200.0),
            }

    # Không có whisper → kiểm chéo trung thực bằng khởi phát tiếng (RMS onset) đầu mỗi câu trên audio thật
    win = max(1, int(0.01 * sr))
    m = len(mono) // win
    if m < 5:
        return {
            "method": "none",
            "whisper_available": False,
            "note": why,
            "timing_source": vo_obj.get("timing", ""),
            "n_compared": 0,
            "median_ms": None,
            "max_ms": None,
            "ok": None,
        }
    rms = np.sqrt((mono[:m * win].reshape(m, win) ** 2).mean(1) + 1e-12)
    db = 20.0 * np.log10(rms / (rms.max() + 1e-12))
    voiced = db >= -34.0
    onset_diffs = []
    for ln in lines:
        ws = ln.get("words") or []
        if not ws:
            continue
        t_mark = float(ws[0]["start"])
        i_mark = int(round(t_mark * 100))
        lo = max(0, i_mark - 25)
        hi = min(m, i_mark + 25)
        # Tìm biên chuyển lặng→có tiếng gần mốc từ đầu câu nhất
        edges = [idx for idx in range(max(1, lo), hi) if voiced[idx] and not voiced[idx - 1]]
        if edges:
            nearest = min(edges, key=lambda idx: abs(idx - i_mark))
            onset_diffs.append(abs(nearest - i_mark) * 10.0)
        elif 0 <= i_mark < m and voiced[i_mark]:
            onset_diffs.append(0.0)
    med = round(float(np.median(onset_diffs)), 1) if onset_diffs else None
    mx = round(float(np.max(onset_diffs)), 1) if onset_diffs else None
    return {
        "method": "acoustic_onset",
        "whisper_available": False,
        "note": f"{why} — đo dự phòng bằng biên khởi phát âm thanh đầu câu",
        "timing_source": vo_obj.get("timing", ""),
        "n_compared": int(len(onset_diffs)),
        "median_ms": med,
        "max_ms": mx,
        "ok": None if med is None else bool(med <= 40.0 and mx <= 200.0),
    }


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
