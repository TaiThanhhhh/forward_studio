"""Lời đọc: tách câu, cắt lặng, tăng tốc, lấy mốc từng từ.

Luồng: audio/vo.* (một file) hoặc audio/vo_01.*, vo_02.* (mỗi câu một file)
  1. Tách câu: file đơn → N−1 khoảng lặng dài nhất (≥ line_gap_min_ms) làm ranh giới câu.
  2. Cắt lặng: khoảng lặng > max_silence_ms rút còn keep_silence_ms; giữ nhịp thở tự nhiên giữa các câu (line_gap_min_ms),
     chuyển beat (setup → escalate → payoff → twist) và khoảng ngừng rõ trước payoff/twist (pre_payoff_pause_ms).
     Lặng đầu file rút còn ~0.05s (VO phải bắt đầu trước frame 6).
  3. Tăng tốc: ffmpeg atempo (giữ cao độ).
  4. Mốc từng từ (vidlib/timing.py): timestamp ElevenLabs (audio/vo_alignment.json) → whisper → căn theo khoảng lặng
     (port timing.py của cartoon-short-kit, đã chuẩn hoá số trước khi đếm âm tiết). Chế độ cuối được IN RÕ ra màn hình.
"""
import os
import re
import tempfile

import numpy as np

from .. import lang, timing, tts
from .. import sfx as sfxlib
from ..common import AUDIO_EXT, ROOT, channel, find_file, load_json, run
from ..core.wav import write_wav

STUDIO_POLISH_PATH = os.path.join(ROOT, "config", "studio_polish.json")
PRONUNCIATION_PATH = os.path.join(ROOT, "config", "pronunciation.json")

WIN = 0.01  # 10 ms


def vo_lines(sb):
    """[{text, shots:[idx…], beat}] — shot có 'vo' mở câu mới; shot không 'vo' minh hoạ tiếp câu trước."""
    lines = []
    for i, s in enumerate(sb["shots"]):
        if tts.strip_tags(s.get("vo", "")):
            lines.append({"text": tts.strip_tags(s["vo"]), "raw": s["vo"].strip(), "shots": [i], "beat": s.get("beat")})
        elif lines:
            lines[-1]["shots"].append(i)
    return lines


def find_vo(proj, n_lines):
    adir = os.path.join(proj, "audio")
    per = [find_file(adir, [f"vo_{k + 1:02d}", f"vo_{k + 1}"], AUDIO_EXT) for k in range(n_lines)]
    if n_lines and all(per):
        return "lines", per
    one = find_file(adir, ["vo", "voice", "voiceover"], AUDIO_EXT)
    return ("single", one) if one else (None, None)


def _rms_db(mono, sr):
    w = int(WIN * sr)
    m = len(mono) // w
    if m == 0:
        return np.zeros(0)
    rms = np.sqrt((mono[: m * w].reshape(m, w) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(rms / (rms.max() + 1e-12))


def silent_runs(mono, sr, db=-38.0):
    """Các đoạn lặng [(start_s, end_s)] (tính theo cửa sổ 10ms)."""
    lv = _rms_db(mono, sr)
    sil = lv < db
    runs, i, m = [], 0, len(sil)
    while i < m:
        if sil[i]:
            j = i
            while j < m and sil[j]:
                j += 1
            runs.append((i * WIN, j * WIN))
            i = j
        else:
            i += 1
    return runs


def split_lines(mono, sr, n, min_gap, weights=None):
    """Ranh giới câu: chọn n−1 khoảng lặng sao cho độ dài từng câu khớp nhất với số âm tiết của câu đó
    (giọng TTS thật hay ngừng ở dấu phẩy/hai chấm lâu hơn giữa câu → "lặng dài nhất" là chưa đủ).
    Quy hoạch động: chi phí = lệch vị trí so với kỳ vọng theo âm tiết − thưởng nhẹ cho khoảng lặng dài."""
    dur = len(mono) / sr
    runs = [r for r in silent_runs(mono, sr) if r[0] > 0.02 and r[1] < dur - 0.02 and r[1] - r[0] >= min_gap]
    if n <= 1:
        return [(0.0, dur)]
    if len(runs) < n - 1:
        return None
    w = np.asarray(weights if weights is not None else [1.0] * n, float)
    exp = np.cumsum(w)[:-1] / w.sum() * dur  # vị trí kỳ vọng của n−1 ranh giới
    mids = np.array([(a + b) / 2 for a, b in runs])
    lens = np.array([b - a for a, b in runs])
    bonus = 0.35 * lens / (lens.max() + 1e-9)  # giây
    m, k = len(runs), n - 1
    inf = float("inf")
    cost = np.full((k, m), inf)
    back = np.zeros((k, m), int)
    cost[0] = np.abs(mids - exp[0]) - bonus
    for j in range(1, k):
        best, arg = inf, -1
        for i in range(m):
            if i >= 1 and cost[j - 1, i - 1] < best:
                best, arg = cost[j - 1, i - 1], i - 1
            if arg >= 0:
                cost[j, i] = best + abs(mids[i] - exp[j]) - bonus[i]
                back[j, i] = arg
    i = int(np.argmin(cost[k - 1]))
    pick = [i]
    for j in range(k - 1, 0, -1):
        i = back[j, i]
        pick.append(i)
    pick.reverse()
    bounds = [0.0] + [float(mids[p]) for p in pick] + [dur]
    return list(zip(bounds, bounds[1:]))


def boundary_pause(prev_beat, next_beat, cfg=None):
    """Khoảng lặng thở (giây) giữa hai câu VO theo bước chuyển beat — tránh dính câu nghẹt thở."""
    cfg = cfg or channel()["vo"]
    keep = float(cfg.get("keep_silence_ms", 140)) / 1000.0
    line_gap = max(keep, float(cfg.get("line_gap_min_ms", 160)) / 1000.0)
    pre_payoff = float(cfg.get("pre_payoff_pause_ms", 420)) / 1000.0
    pre_twist_ms = cfg.get("pre_twist_pause_ms", min(320, max(240, int(round(pre_payoff * 720)))))
    pre_twist = float(pre_twist_ms) / 1000.0
    beat_gap_ms = cfg.get("beat_transition_pause_ms", max(220, int(round(line_gap * 1375))))
    beat_gap = float(beat_gap_ms) / 1000.0
    if next_beat == "payoff" and prev_beat != "payoff":
        return max(line_gap, pre_payoff)
    if next_beat == "twist" and prev_beat != "twist":
        return max(line_gap, pre_twist)
    if prev_beat and next_beat and prev_beat != next_beat:
        return max(line_gap, beat_gap)
    return line_gap


def _run_overlap(a, b, key):
    """Độ chồng lấn (>0 nếu khớp) giữa khoảng lặng [a, b] và mốc thời gian hoặc khoảng (g0, g1)."""
    if isinstance(key, (tuple, list)) and len(key) == 2:
        g0, g1 = float(key[0]), float(key[1])
        if g1 < g0:
            g0, g1 = g1, g0
        if g1 - g0 < 1e-6:
            return 1.0 if a <= g0 <= b else 0.0
        return max(0.0, min(b, g1) - max(a, g0))
    t0 = float(key)
    return 1.0 if a <= t0 <= b else 0.0


def compress(mono, sr, max_sil, keep, keep_at=None, lead=0.05, pad_at=None):
    """Rút các khoảng lặng dài. keep_at: {thời điểm gốc|(g0,g1): độ dài giữ} cho khoảng lặng khớp.
    pad_at: {thời điểm gốc|(g0,g1): độ dài tối thiểu} — mở rộng mượt khoảng lặng thật nếu quá gấp (trước payoff/twist).
    Trả về (audio mới, hàm warp(t_gốc) → t_mới)."""
    keep_at = keep_at or {}
    pad_at = pad_at or {}
    dur = len(mono) / sr
    runs = silent_runs(mono, sr)
    # mỗi ranh giới trong pad_at chỉ nới đúng 1 khoảng lặng nội bộ khớp nhất
    pad_for = {}
    for key, min_len in pad_at.items():
        best_i, best_ov = None, 0.0
        for idx, (a, b) in enumerate(runs):
            if a <= 0.0001 or b >= dur - 0.0001:
                continue
            ov = _run_overlap(a, b, key)
            if ov > best_ov:
                best_i, best_ov = idx, ov
        if best_i is not None:
            pad_for[best_i] = max(pad_for.get(best_i, 0.0), float(min_len))
    cuts = []  # (orig_start, orig_end, new_len)
    for idx, (a, b) in enumerate(runs):
        want = keep
        for key, k in keep_at.items():
            if _run_overlap(a, b, key) > 0:
                want = max(want, float(k))
        if a <= 0.0001:  # lặng đầu file
            if b > lead:
                cuts.append((0.0, b, lead))
            continue
        if b >= dur - 0.0001:
            cuts.append((a, dur, min(b - a, 0.25)))
            continue
        pad_min = pad_for.get(idx, 0.0)
        if pad_min > b - a + 0.01:
            cuts.append((a, b, pad_min))
        elif b - a > max_sil and b - a > want:
            cuts.append((a, b, want))
    pieces, xs, ys = [], [0.0], [0.0]
    pos, new = 0.0, 0.0
    fade_max = max(1, int(0.005 * sr))
    for a, b, nl in cuts:
        pieces.append(mono[int(pos * sr):int(a * sr)])
        new += a - pos
        xs.append(a)
        ys.append(new)
        if nl <= b - a:
            h = nl / 2
            pieces.append(mono[int(a * sr):int((a + h) * sr)])
            pieces.append(mono[int((b - h) * sr):int(b * sr)])
        else:
            mid = (a + b) / 2
            left = mono[int(a * sr):int(mid * sr)].copy()
            right = mono[int(mid * sr):int(b * sr)].copy()
            fade = min(fade_max, len(left), len(right))
            if fade > 1:
                ramp = np.linspace(1.0, 0.0, fade, dtype=np.float32)
                left[-fade:] *= ramp
                right[:fade] *= ramp[::-1]
            pad_n = max(0, int(round(nl * sr)) - len(left) - len(right))
            pieces.append(left)
            if pad_n:
                pieces.append(np.zeros(pad_n, np.float32))
            pieces.append(right)
        new += nl
        xs.append(b)
        ys.append(new)
        pos = b
    pieces.append(mono[int(pos * sr):])
    new += dur - pos
    xs.append(dur)
    ys.append(new)
    nonempty = [p for p in pieces if len(p)]
    out = np.concatenate(nonempty) if nonempty else mono
    xs_a, ys_a = np.array(xs), np.array(ys)
    return out.astype(np.float32), (lambda t: float(np.interp(t, xs_a, ys_a)))


def atempo(mono, sr, speed):
    if abs(speed - 1.0) < 1e-3:
        return mono
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        write_wav(src, np.stack([mono, mono], 1), sr)
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter:a", f"atempo={speed:.4f}", "-ac", "1", "-ar", str(sr), dst],
            "ffmpeg (atempo)")
        return sfxlib.decode(dst, sr, mono=True)


def _tokens(text):
    """Token hiển thị (giữ dấu câu dính từ) + trọng số âm tiết."""
    toks = [t for t in re.split(r"\s+", text.strip()) if t]
    return [(t, max(1, lang.syllables_spoken(t) or 1)) for t in toks]


def voiced_mask(mono, sr, db=-38.0):
    return _rms_db(mono, sr) >= db


def distribute(text, start, end, mask):
    """Chia token theo thời gian CÓ TIẾNG trong [start, end)."""
    toks = _tokens(text)
    if not toks:
        return []
    i0, i1 = int(start / WIN), max(int(start / WIN) + 1, int(end / WIN))
    seg = mask[i0:i1] if i1 <= len(mask) else np.concatenate([mask[i0:], np.ones(i1 - len(mask), bool)])
    if seg.sum() < 3:
        seg = np.ones(i1 - i0, bool)
    cum = np.cumsum(seg) / seg.sum()
    total = sum(w for _, w in toks)
    out, acc = [], 0
    for tok, w in toks:
        a, b = acc / total, (acc + w) / total
        ia = int(np.searchsorted(cum, a, side="right"))
        ib = int(np.searchsorted(cum, b - 1e-9, side="left"))
        out.append({"w": tok, "start": round(start + ia * WIN, 3), "end": round(start + (ib + 1) * WIN, 3)})
        acc += w
    return out


def _raw_words(proj, src, raw, sr, lines, log):
    """Mốc từ trên audio GỐC: ElevenLabs → whisper → căn theo khoảng lặng. Trả về (words, nguồn, ghi chú)."""
    notes = []
    al = tts.load_alignment(proj, src)
    if al:
        toks = [(k, t) for k, ln in enumerate(lines) for t in ln["text"].split()]
        aw = al.get("words") or []
        if len(aw) == len(toks) and all(a["w"] == t for a, (_, t) in zip(aw, toks)):
            src_label = "Edge TTS WordBoundary timestamps" if al.get("provider") == "edge_tts" else "ElevenLabs timestamps"
            return [dict(w, line=k) for w, (k, _) in zip(aw, toks)], src_label, notes
        notes.append("vo_alignment.json không khớp lời hiện tại (đã sửa vo sau khi tạo giọng?) — bỏ qua.")
    ww, why = timing.whisper_words(raw, sr, write_wav)
    if ww:
        return timing.match_whisper(ww, lines), why, notes
    notes.append(f"whisper: {why}")
    dur = len(raw) / sr
    # như silencedetect d=0.12 của kit: lặng ngắn hơn 0.12s (giữa âm tiết) không phải ranh giới cụm
    runs = [r for r in silent_runs(raw, sr) if r[1] - r[0] >= 0.12]
    segs = timing.speech_segments(runs, dur)
    words, _, cost = timing.align(" ".join(ln["text"] for ln in lines), segs)
    log("  " + timing.SILENCE_NOTICE)
    notes.append(timing.SILENCE_NOTICE)
    if not words:  # DP không khớp nổi → tách câu theo lặng dài nhất + chia âm tiết trong vùng có tiếng
        split = split_lines(raw, sr, len(lines), channel()["vo"]["line_gap_min_ms"] / 1000,
                            weights=[max(1, lang.syllables_spoken(ln["text"])) for ln in lines]) \
            or [(dur * k / len(lines), dur * (k + 1) / len(lines)) for k in range(len(lines))]
        mask = voiced_mask(raw, sr)
        out = []
        for k, (ln, (a, b)) in enumerate(zip(lines, split)):
            out += [dict(w, line=k) for w in distribute(ln["text"], a, b, mask)]
        return out, "căn theo khoảng lặng (tách câu + chia âm tiết)", notes
    out = []
    for k, grp in enumerate(timing.assign_lines(words, lines)):
        out += [dict(w, line=k) for w in grp]
    return out, f"căn theo khoảng lặng (cost {cost:.2f})", notes


def process(proj, sb, sr=None, log=print):
    """Trả về dict {audio (N,2), duration, lines:[{text,start,end,shots,words}], source, timing, notes} hoặc None."""
    from ..voices import vo_cfg  # noqa: PLC0415
    cfg = vo_cfg(sb)
    sr = sr or channel()["audio"]["sample_rate"]
    lines = vo_lines(sb)
    if not lines:
        return None
    kind, src = find_vo(proj, len(lines))
    if not kind:
        return None
    notes = []
    gap = cfg["keep_silence_ms"] / 1000
    max_sil = cfg["max_silence_ms"] / 1000
    words_by_line = None
    how = "chia theo vùng có tiếng"
    if kind == "lines":
        parts, bounds, t = [], [], 0.0
        for k, p in enumerate(src):
            a = sfxlib.decode(p, sr, mono=True)
            a, _ = compress(a, sr, max_sil, gap, lead=0.0)
            if k:
                g = boundary_pause(lines[k - 1]["beat"], lines[k]["beat"], cfg)
                parts.append(np.zeros(int(round(g * sr)), np.float32))
                t += g
            parts.append(a)
            bounds.append((t, t + len(a) / sr))
            t += len(a) / sr
        mono = np.concatenate(parts)
    else:
        raw = sfxlib.decode(src, sr, mono=True)
        words, how, n2 = _raw_words(proj, src, raw, sr, lines, log)
        notes += n2
        raw_bounds = []
        for k in range(len(lines)):
            ws = [w for w in words if w["line"] == k]
            raw_bounds.append((ws[0]["start"], ws[-1]["end"]) if ws else None)
        keep_at, pad_at = {}, {}
        for k in range(1, len(lines)):
            if not (raw_bounds[k] and raw_bounds[k - 1]):
                continue
            prev_end, next_start = raw_bounds[k - 1][1], raw_bounds[k][0]
            prev_beat, next_beat = lines[k - 1]["beat"], lines[k]["beat"]
            want_gap = boundary_pause(prev_beat, next_beat, cfg)
            key = (prev_end, next_start) if next_start > prev_end else (prev_end + next_start) / 2
            keep_at[key] = max(keep_at.get(key, 0.0), want_gap)
            if cfg.get("pad_all_lines") or (next_beat in ("payoff", "twist") and prev_beat != next_beat):
                pad_at[key] = max(pad_at.get(key, 0.0), want_gap)     # vòng 25: style có thể bắt khoảng thở ở MỌI câu
        mono, warp = compress(raw, sr, max_sil, gap, keep_at, pad_at=pad_at)
        words_by_line = [[{"w": w["w"], "start": warp(w["start"]), "end": warp(w["end"])}
                          for w in words if w["line"] == k] for k in range(len(lines))]
        bounds = [((ws[0]["start"], ws[-1]["end"]) if ws else (0.0, 0.0)) for ws in words_by_line]
    from ..voices import tempo_for  # noqa: PLC0415 — mỗi video một giọng → atempo theo nhịp thật của giọng đó
    speed, why = tempo_for(proj, sb, float(cfg.get("speed") or 1.0))
    if why:
        notes.append(why)
    before = len(mono) / sr
    mono = atempo(mono, sr, speed)
    k = (len(mono) / sr) / max(before, 1e-6)
    bounds = [(a * k, b * k) for a, b in bounds]
    mask = voiced_mask(mono, sr)
    out_lines = []
    for i, (ln, (a, b)) in enumerate(zip(lines, bounds)):
        if words_by_line is not None and words_by_line[i]:
            ws = [{"w": w["w"], "start": round(w["start"] * k, 3), "end": round(w["end"] * k, 3)} for w in words_by_line[i]]
        else:  # file từng câu: bám vào vùng có tiếng rồi chia âm tiết
            i0, i1 = int(a / WIN), min(len(mask), int(b / WIN) + 1)
            idx = np.nonzero(mask[i0:i1])[0]
            if len(idx):
                a, b = a + idx[0] * WIN, a + (idx[-1] + 1) * WIN
            ws = distribute(ln["text"], a, b, mask)
        out_lines.append({"text": ln["text"], "shots": ln["shots"], "beat": ln["beat"], "start": round(ws[0]["start"], 3)
                          if ws else round(a, 3), "end": round(ws[-1]["end"], 3) if ws else round(b, 3), "words": ws})
    notes.append(f"Mốc từ: {how}")
    # PHẦN Z1: Chuỗi xử lý giọng đọc ffmpeg (cờ voice_chain) — lọc trầm 80Hz, presence EQ, de-ess, nén nhẹ
    voice_chain_rep = None
    ms_cfg = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    vc_on = bool(sb.get("voice_chain")) if isinstance(sb, dict) and "voice_chain" in sb else bool(ms_cfg.get("voice_chain"))
    if vc_on and len(mono) > 0:
        mono, voice_chain_rep = apply_voice_chain_array(mono, sr)
        notes.append(
            f"Chuỗi giọng Z1: LUFS {voice_chain_rep['before_lufs']}→{voice_chain_rep['after_lufs']} · "
            f"DR {voice_chain_rep['before_dr_db']}→{voice_chain_rep['after_dr_db']} dB"
        )
    stereo = np.stack([mono, mono], 1).astype(np.float32)
    return {"audio": stereo, "sr": sr, "duration": len(mono) / sr, "lines": out_lines, "source": kind,
            "speed": speed, "timing": how, "notes": notes, "voice_chain": voice_chain_rep}


def apply_pronunciation(text, lexicon=None):
    """PHẦN Z1 — Thay từ khó đọc / viết tắt / đơn vị theo `config/pronunciation.json` trước khi gửi TTS."""
    terms = lexicon if lexicon is not None else ((load_json(PRONUNCIATION_PATH, {}) or {}).get("terms") or {})
    out = str(text or "")
    for src, spoken in sorted(terms.items(), key=lambda kv: -len(kv[0])):
        if not src:
            continue
        pat = re.escape(src)
        if src[0].isalnum():
            pat = r"\b" + pat
        if src[-1].isalnum():
            pat = pat + r"\b"
        out = re.sub(pat, str(spoken), out)
    return out


def voice_chain_filter(cfg=None):
    """Dựng chuỗi bộ lọc ffmpeg xử lý giọng đọc từ `config/studio_polish.json → voice_chain`."""
    c = dict((load_json(STUDIO_POLISH_PATH, {}) or {}).get("voice_chain") or {})
    if cfg:
        c.update(cfg)
    hp = float(c.get("highpass_hz", 80))
    p_hz = float(c.get("presence_hz", 3200))
    p_g = float(c.get("presence_gain_db", 2.4))
    p_q = float(c.get("presence_q", 1.2))
    d_hz = float(c.get("deess_hz", 6800))
    d_g = float(c.get("deess_gain_db", -2.8))
    d_q = float(c.get("deess_q", 1.8))
    th = float(c.get("comp_threshold_db", -18.0))
    ratio = float(c.get("comp_ratio", 2.2))
    atk = float(c.get("comp_attack_ms", 12.0))
    rel = float(c.get("comp_release_ms", 120.0))
    mk = float(c.get("comp_makeup_db", 1.5))
    return (
        f"highpass=f={hp:.1f},"
        f"equalizer=f={p_hz:.1f}:t=q:w={p_q:.2f}:g={p_g:.2f},"
        f"equalizer=f={d_hz:.1f}:t=q:w={d_q:.2f}:g={d_g:.2f},"
        f"acompressor=threshold={th:.1f}dB:ratio={ratio:.2f}:attack={atk:.1f}:release={rel:.1f}:makeup={mk:.2f}"
    )


def _crest_dr_db(mono):
    a = np.asarray(mono, dtype=np.float32)
    if not len(a):
        return 0.0
    rms = float(np.sqrt(np.mean(a ** 2))) + 1e-9
    p99 = float(np.percentile(np.abs(a), 99.5)) + 1e-9
    return round(float(20.0 * np.log10(p99 / rms)), 2)


def apply_voice_chain_wav(in_wav, out_wav, cfg=None):
    """Chạy chuỗi giọng ffmpeg từ `in_wav` → `out_wav`, đo & trả số liệu trước/sau (LUFS + dải động)."""
    import importlib  # noqa: PLC0415

    mix_mod = importlib.import_module("vidlib.audio.mix")
    pre_m = mix_mod.measure(in_wav) or {}
    pre_a = sfxlib.decode(in_wav, 48000, mono=True)
    af = voice_chain_filter(cfg)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", in_wav, "-af", af,
         "-ar", "48000", "-ac", "1", out_wav], "ffmpeg (voice_chain Z1)")
    post_m = mix_mod.measure(out_wav) or {}
    post_a = sfxlib.decode(out_wav, 48000, mono=True)
    return {
        "filter": af,
        "before_lufs": pre_m.get("lufs"),
        "after_lufs": post_m.get("lufs"),
        "before_lra": pre_m.get("lra"),
        "after_lra": post_m.get("lra"),
        "before_dr_db": _crest_dr_db(pre_a),
        "after_dr_db": _crest_dr_db(post_a),
    }


def apply_voice_chain_array(mono, sr, cfg=None):
    """Áp chuỗi giọng Z1 lên mảng float32 mono (dùng trực tiếp trong `vo.process`)."""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.wav")
        dst = os.path.join(tmp, "out.wav")
        write_wav(src, np.stack([mono, mono], 1).astype(np.float32), sr)
        rep = apply_voice_chain_wav(src, dst, cfg=cfg)
        out = sfxlib.decode(dst, sr, mono=True)
    return out, rep


def check_pronunciation_whisper(wav_path, script_text, transcribe_fn=None):
    """PHẦN Z1 — Đọc lại audio bằng Whisper (nếu đã cài) so với kịch bản; lệch từ → QA VÀNG `pronunciation`."""
    from ..qa.types import Check  # noqa: PLC0415

    heard = None
    if transcribe_fn is not None:
        heard = str(transcribe_fn(wav_path) or "")
    else:
        try:
            from faster_whisper import WhisperModel  # noqa: PLC0415
            model = WhisperModel("base.en", device="cpu", compute_type="int8")
            segs, _ = model.transcribe(wav_path)
            heard = " ".join(s.text for s in segs)
        except Exception as ex:  # noqa: BLE001 — chưa cài hoặc không tải được model: báo rõ, không làm sập QA
            why = ("chưa cài faster-whisper" if isinstance(ex, ImportError)
                   else f"không chạy được model ({type(ex).__name__})")
            return Check(
                id="pronunciation",
                label_vi="phát âm chuẩn thuật ngữ (pronunciation)",
                severity="yellow",
                value=f"{why} — CHƯA kiểm đọc lại",
                limit="từ đọc lại khớp kịch bản",
                ok=None,
            )
    exp_words = re.findall(r"[a-z]{4,}", str(script_text or "").lower())
    got_words = set(re.findall(r"[a-z]{3,}", str(heard or "").lower()))
    mismatched = [
        w for w in dict.fromkeys(exp_words)
        if w not in got_words and not any(g.startswith(w[:4]) for g in got_words)
    ]
    ok = len(mismatched) <= max(1, int(len(exp_words) * 0.15))
    return Check(
        id="pronunciation",
        label_vi="phát âm chuẩn thuật ngữ (pronunciation)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(mismatched)} từ lệch: {', '.join(mismatched[:5])}",
        limit="từ đọc lại khớp kịch bản",
        ok=ok,
        detail=", ".join(mismatched[:8]),
    )
