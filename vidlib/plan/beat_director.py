"""PHẦN D4 — Đạo diễn nhịp (`beat_director.py`): tự điền sự kiện thấy được theo từng câu lời đọc.

Chạy sau storyboard, trước render khi cờ `motion_director` bật:
  - Mỗi câu VO có ≥ 1 sự kiện thấy được đặt đúng từ khoá (`at: {"word": ...}`).
  - Thay đổi thấy được tối thiểu mỗi 1.5 s; tối đa 1 chuyển động máy mỗi shot.
  - Câu cú lật ("but", "turns out", "actually", "yet", "instead") → nhân vật phản ứng + giữ dáng 6–8 frame.
  - Đồ vật được gọi tên trong câu → tự động `glow_on` / `pulse` (hoặc động tác khớp động từ như `pour`, `fill_level`).
  - Mọi mục tự điền ghi vào `storyboard["auto_beats"]` để chủ kênh xem và sửa.
  - QA VÀNG: `beat_coverage` và `dead_air` (dùng chung cách đo `static_share` C7).
"""

import os
import re

from ..common import ROOT, load_json
from ..qa.types import Check
from . import action_lexicon

TWIST_RE = re.compile(r"\b(but|turns out|actually|yet|instead|except|until)\b", re.I)
PROP_VERB_MAP = (
    (re.compile(r"\b(pour|pours|pouring|spill)\b", re.I), "pour", "splash"),
    # R15: "water_slosh" không có trong assets/sfx → dùng "splash"
    (re.compile(r"\b(slosh|sloshes|sloshing|fill|fills|filling|water|liquid|drink)\b", re.I), "fill_level", "splash"),
    (re.compile(r"\b(spin|spins|spinning|rotate|twirl)\b", re.I), "spin", "whoosh"),
    (re.compile(r"\b(bounce|bounces|bouncing|hop|trot)\b", re.I), "bounce", "pop"),
    (re.compile(r"\b(grow|grows|expand|expands|inflate|inflates|swell)\b", re.I), "grow", "whoosh"),
    (re.compile(r"\b(shrink|shrinks|deflate|deflates|collapse)\b", re.I), "shrink", "whoosh"),
    (re.compile(r"\b(open|opens|unlock)\b", re.I), "open", "click"),
    (re.compile(r"\b(close|closes|shut)\b", re.I), "close", "click"),
    (re.compile(r"\b(break|breaks|shatter|crack|snap)\b", re.I), "break", "snap"),
    (re.compile(r"\b(melt|melts|soften|warm)\b", re.I), "melt", "sizzle"),
    (re.compile(r"\b(flow|flows|stream|rush|air|oxygen|blood)\b", re.I), "flow_along", "whoosh"),
    (re.compile(r"\b(one|two|three|four|five|count|stack)\b", re.I), "count_stack", "pop"),
    (re.compile(r"\b(rub|rubs|rubbing|friction|scrape|irritat)\b", re.I), "pulse", "scrape"),
    (re.compile(r"\b(splash|splashes|spray)\b", re.I), "splash", "splash"),
    (re.compile(r"\b(foam|lather|bubble|soap)\b", re.I), "foam_on", "bubbles"),
    (re.compile(r"\b(steam|boil|vapor|smoke)\b", re.I), "steam", "sizzle"),
    (re.compile(r"\b(burn|burns|ignite|fire|spark)\b", re.I), "burn", "sizzle"),
)
COMMON_VERBS_RE = re.compile(
    r"\b(run|runs|running|sprint|jog|walk|ride|riding|breathe|breathing|drink|drinking|sip|jump|fall|"
    r"clutch|point|shrug|wave|sit|pour|slosh|fill|spin|bounce|grow|shrink|open|close|break|melt|flow|"
    r"rub|rubbing|tug|tugs|pull|pulls|push|pushes|chew|chews|swim|fly|climb|throw|catch|squeeze|stretch)\b",
    re.I,
)


_COUNT_WORDS = r"(?:one|two|three|four|five|\d+)"

# story_film (vòng 2 tuần 27): các "động tác" chỉ làm vật phồng/xoay/nảy tại chỗ — chính là nguồn "giựt giựt" reviewer
# chê ở cả 7 video. Ở chế độ phim, chuyển động liên tục đến từ nhân vật đi trong không gian + máy bám theo.
STORY_FILM_SKIP_ACTIONS = {"pulse", "bounce", "spin", "count_stack", "grow", "shrink"}


def _story_film_on(sb):
    if "story_film" in sb:
        return bool(sb.get("story_film"))
    ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool(ms.get("story_film", False))


def _counts_prop(s_low, tok):
    """tuần 27 (R13): `count_stack` (nhân bản vật thành chồng) chỉ khi câu ĐẾM chính vật đó ("two cups", "stack of
    coins") — trước đây mọi số đếm trong câu đều kích hoạt, vd "big drinks two hours before" → chồng 5 cái ấm."""
    if re.search(r"\b(count|counts|counting|stack|stacks|stacked)\b", s_low):
        return True
    stem = re.escape(str(tok or "").lower()[:4])
    return bool(stem) and bool(re.search(rf"\b{_COUNT_WORDS}\s+(?:\w+\s+)?{stem}", s_low))


def _split_sentences(vo_text):
    raw = re.sub(r"\[[^\]]+\]", " ", str(vo_text or "")).strip()
    if not raw:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw) if s.strip()]


def _word_u(sentence, word, seg_u0=0.0, seg_u1=1.0):
    toks = re.findall(r"[a-z0-9']+", sentence.lower())
    if not toks:
        return round((seg_u0 + seg_u1) * 0.5, 3)
    w = str(word or "").lower()
    for i, t in enumerate(toks):
        if t == w or (len(w) > 3 and (t.startswith(w[:4]) or w.startswith(t[:4]))):
            frac = i / max(1, len(toks))
            return round(seg_u0 + (seg_u1 - seg_u0) * frac, 3)
    return round(seg_u0 + (seg_u1 - seg_u0) * 0.35, 3)


def _load_action_sfx():
    return load_json(os.path.join(ROOT, "config", "action_sfx.json"), {}) or {}


def _is_character_prop(pr):
    if not isinstance(pr, dict):
        return False
    pt = str(pr.get("type") or "").lower()
    return pt in ("creature", "card2d", "mannequin", "human3d", "runner3d", "adult", "kid", "horse", "dog", "cat")


def _prop_matches_sentence(pr, sentence_low):
    cands = []
    for k in ("id", "type", "focus", "manifest_ref", "ref"):
        v = str(pr.get(k) or "").replace("obj:", "").replace("char:", "").replace("_", " ").lower().strip()
        if v and v not in ("creature", "recipe", "body", "card2d", "model"):
            cands.append(v)
    for c in cands:
        if re.search(rf"\b{re.escape(c)}\b", sentence_low) or (len(c) > 4 and c.rstrip("s") in sentence_low):
            return c
    return None


def direct_beats(sb, manifest=None, vo=None):
    """Tự điền sự kiện thấy được theo câu VO, ghi vào `sb['auto_beats']` và phát hiện động từ chưa có mapping."""
    if not isinstance(sb, dict):
        return sb
    if sb.get("_beats_directed"):
        # Idempotent: normalize() có thể chạy lại trên storyboard đã đạo diễn → không nhân đôi prop_actions/cues
        return sb
    auto_beats = []
    unmapped_verbs = set()
    sfx_cfg = _load_action_sfx().get("actions") or {}
    lex = action_lexicon.load_lexicon()
    sf = _story_film_on(sb)
    mapped_kw = {str(kw).lower() for spec in lex.values() for kw in (spec.get("keywords") or [])}

    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        vo_txt = str(sh.get("vo") or "").strip()
        sents = _split_sentences(vo_txt)
        if not sents:
            continue
        code = sh.get("code")
        if not isinstance(code, dict):
            continue
        params = code.setdefault("params", {})
        props = params.get("props") if isinstance(params.get("props"), list) else []
        dur_sec = max(1.0, float(sh.get("target_sec") or 3.0))

        # Kiểm tra động từ chưa có động tác/clip
        for vm in COMMON_VERBS_RE.finditer(vo_txt):
            v = vm.group(1).lower()
            is_prop_v = any(rx.search(v) for rx, _a, _s in PROP_VERB_MAP)
            if v not in mapped_kw and not is_prop_v:
                unmapped_verbs.add(v)

        # Luật: tối đa 1 chuyển động máy mỗi shot (gợi ý nếu chưa có camera move)
        if not params.get("camera") and code.get("scene") == "stage":
            body = next((pr for pr in props if isinstance(pr, dict) and pr.get("type") == "body"), None)
            if body is not None and params.get("inside_view"):
                # inside_view + body: cú dive vào tâm cơ quan focus (stage.js) CHÍNH là chuyển động máy duy nhất
                auto_beats.append({
                    "shot": sid, "kind": "camera", "target": body.get("id", "body"),
                    "action": "inside_view_dive", "u": 0.45, "reason": "inside_view dive to focus organ (max 1/shot)",
                })
            else:
                cam = {"move": "push_in"}
                if body is not None:
                    # push_in nhắm tâm cơ quan focus (không phải macro_slide trượt trên đỉnh vỏ thân)
                    if body.get("id"):
                        cam["of"] = body["id"]
                    if body.get("focus"):
                        cam["organ"] = body["focus"]
                params["camera"] = cam
                auto_beats.append({
                    "shot": sid, "kind": "camera", "target": cam.get("of", "camera"),
                    "action": "push_in", "u": 0.0, "reason": "auto camera move (max 1/shot)",
                })

        chars = [pr for pr in props if _is_character_prop(pr)]
        objs = [pr for pr in props if isinstance(pr, dict) and not _is_character_prop(pr)]

        for s_idx, sent in enumerate(sents):
            u0 = s_idx / len(sents)
            u1 = (s_idx + 1) / len(sents)
            s_low = sent.lower()
            sent_events = 0

            # 1. Hành động nhân vật từ action_lexicon
            act_hits = action_lexicon.lookup_actions_in_text(sent)
            if act_hits and chars:
                act = act_hits[0]
                resolved = action_lexicon.resolve_action(act) or {}
                kw = next((k for k in (lex.get(act, {}).get("keywords") or [act]) if k in s_low), act)
                u_hit = _word_u(sent, kw, u0, u1)
                ch = chars[0]
                if resolved.get("procedural_gait") and not ch.get("gait"):
                    ch["gait"] = resolved["procedural_gait"]
                if resolved.get("pose") and not ch.get("pose"):
                    ch["pose"] = resolved["pose"]
                if resolved.get("gesture"):
                    ch.setdefault("gestures", []).append({"name": resolved["gesture"], "u": u_hit, "word": kw})
                sfx_name = (sfx_cfg.get(act) or {}).get("sfx") or ("footstep" if act in ("run", "jog", "walk") else None)
                auto_beats.append({
                    "shot": sid, "kind": "character_action", "target": ch.get("id", "char"),
                    "action": act, "word": kw, "u": u_hit, "sfx": sfx_name,
                    "reason": "matched verb in action_lexicon",
                })
                sent_events += 1

            # 2. Cú lật ("but", "turns out", "actually") → phản ứng + giữ dáng 6–8 frame
            tw = TWIST_RE.search(sent)
            if tw and chars:
                kw = tw.group(1)
                u_hit = _word_u(sent, kw, u0, u1)
                ch = chars[0]
                hold = 0 if sf else 7          # story_film: không khoá dáng 7 khung (đứng hình giữa lúc máy đang trôi)
                ch.setdefault("keys", []).append({"u": u_hit, "expr": "shock", **({"hold_frames": hold} if hold else {})})
                ch.setdefault("gestures", []).append({"name": "gasp", "u": u_hit, **({"hold_frames": hold} if hold else {})})
                auto_beats.append({
                    "shot": sid, "kind": "twist_reaction", "target": ch.get("id", "char"),
                    "action": "face_react+gasp", "word": kw, "u": u_hit, "hold_frames": 7,
                    "sfx": "sting", "reason": "twist keyword reaction hold",
                })
                sent_events += 1

            # 3. Đồ vật được nhắc trong câu → động tác theo động từ hoặc glow_on/pulse
            for pr in objs:
                if pr.get("auto_actions") is False:      # R22b: tác giả tự lo hiệu ứng (vd. heat/conduct của food_block)
                    continue
                matched_tok = _prop_matches_sentence(pr, s_low)
                if not matched_tok:
                    continue
                if sf and pr.get("type") == "body":
                    continue            # lát cắt cơ thể tự có chuyển động sinh lý (thở, sóng sánh, màng cọ)
                # R20: glow_on trên lát cắt `body` làm cả thân ám màu accent — cơ quan focus đã nổi sẵn → chỉ pulse
                chosen_act, chosen_sfx = ("pulse", "ting") if pr.get("type") == "body" else ("glow_on", "ting")
                for rx, pa_name, pa_sfx in PROP_VERB_MAP:
                    if rx.search(s_low):
                        if pa_name == "count_stack" and not _counts_prop(s_low, matched_tok):
                            continue
                        chosen_act, chosen_sfx = pa_name, pa_sfx
                        break
                if sf:
                    if chosen_act in STORY_FILM_SKIP_ACTIONS:
                        chosen_act, chosen_sfx = "glow_on", None
                    if chosen_act == "glow_on":
                        chosen_sfx = None       # không "ting" mỗi lần gọi tên vật
                        if any(pa.get("action") == "glow_on" for pa in pr.get("prop_actions") or []):
                            continue            # mỗi vật sáng lên một lần mỗi shot là đủ
                u_hit = _word_u(sent, matched_tok, u0, u1)
                pr.setdefault("prop_actions", []).append({
                    "action": chosen_act, "at": {"word": matched_tok, "u": u_hit},
                })
                auto_beats.append({
                    "shot": sid, "kind": "prop_action", "target": pr.get("id", pr.get("type", "prop")),
                    "action": chosen_act, "word": matched_tok, "u": u_hit, "sfx": chosen_sfx,
                    "reason": "object mentioned in VO sentence",
                })
                sent_events += 1

            # 4. Nếu câu vẫn chưa có sự kiện nào → tự điền pulse trên vật/nhân vật chính
            if sent_events == 0 and props and not sf:
                target = props[0]
                words = re.findall(r"[a-zA-Z]{4,}", sent) or re.findall(r"[a-zA-Z]+", sent)
                first_w = (words or ["beat"])[0].lower()
                u_hit = _word_u(sent, first_w, u0, u1)
                # R22: câu cực ngắn ("No.") không có từ ≥ 4 chữ → mốc theo từ có thật, không thì chỉ theo u
                at = {"word": first_w, "u": u_hit} if words else {"u": u_hit}
                target.setdefault("prop_actions", []).append({"action": "pulse", "at": at, "dur_sec": 0.6})
                auto_beats.append({
                    "shot": sid, "kind": "prop_action", "target": target.get("id", "hero"),
                    "action": "pulse", "word": first_w, "u": u_hit, "sfx": "pop",
                    "reason": "sentence coverage fallback",
                })

        # 5. Đảm bảo có thay đổi thấy được ít nhất mỗi 1.5 s trong shot dài
        if dur_sec > 1.5 and props and not sf:
            n_slots = int(dur_sec // 1.5)
            existing_us = [b["u"] for b in auto_beats if b["shot"] == sid and isinstance(b.get("u"), (int, float))]
            for k in range(1, n_slots + 1):
                target_u = round((k * 1.45) / dur_sec, 3)
                if target_u < 0.95 and not any(abs(eu - target_u) <= (0.7 / dur_sec) for eu in existing_us):
                    props[0].setdefault("prop_actions", []).append({
                        "action": "pulse", "at": {"u": target_u}, "amp": 0.08, "dur_sec": 0.45,
                    })
                    auto_beats.append({
                        "shot": sid, "kind": "pacing_pulse", "target": props[0].get("id", "hero"),
                        "action": "pulse", "u": target_u, "reason": "<= 1.5s visible change rule",
                    })

        # Ghi cues SFX tổng hợp vào shot params (D6 giới hạn ≤ 3 tiếng/giây)
        cues = params.setdefault("cues", [])
        shot_sfx = [b for b in auto_beats if b["shot"] == sid and b.get("sfx")]
        for b in shot_sfx[: max(1, int(dur_sec * 3))]:
            cues.append({"u": b["u"], "sfx": b["sfx"]})

    sb["auto_beats"] = auto_beats
    sb["_beats_directed"] = True
    sb["_unmapped_verbs"] = sorted(unmapped_verbs)
    from . import transitions  # noqa: PLC0415
    transitions.apply_transition_rules(sb)
    return sb


def check_beat_coverage(csb):
    """QA VÀNG `beat_coverage`: mỗi câu lời đọc phải có ít nhất 1 sự kiện thấy được."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    auto_by_shot = {}
    for b in (csb or {}).get("auto_beats") or []:
        if isinstance(b, dict) and b.get("shot"):
            auto_by_shot.setdefault(b["shot"], []).append(b)

    missing = []
    total_sents = 0
    for sh in shots:
        sents = _split_sentences(sh.get("vo") or "")
        if not sents:
            continue
        total_sents += len(sents)
        sid = sh.get("id", "?")
        params = ((sh.get("code") or {}).get("params") or {})
        props = params.get("props") or []
        has_explicit = any(
            isinstance(pr, dict) and (
                (len(pr.get("keys") or []) >= 1)
                or bool(pr.get("prop_actions"))
                or bool(pr.get("gestures"))
                or bool(pr.get("do"))
                or str(pr.get("gait") or "") not in ("", "idle", "auto")
                or pr.get("type") == "body"
            )
            for pr in props
        ) or bool(sh.get("text_fx")) or bool(params.get("camera")) or bool(auto_by_shot.get(sid))
        if not has_explicit:
            missing.append(sid)

    ok = not missing
    return Check(
        id="beat_coverage",
        label_vi="phủ sự kiện theo câu (beat_coverage)",
        severity="green" if ok else "yellow",
        value=f"đạt ({total_sents} câu)" if ok else f"{len(missing)} shot thiếu sự kiện: {', '.join(missing[:4])}",
        limit="≥ 1 sự kiện thấy được / câu lời đọc",
        ok=ok,
        detail=", ".join(missing),
    )


def ambient_counts_as_change(dead_air_spans, max_still_sec=None):
    """PHẦN W4: chuyển động phụ (ambient motion) chỉ tính là 'có thay đổi' khi không có đoạn nào đứng yên > 1.5 s."""
    if max_still_sec is None:
        cfg = load_json(os.path.join(ROOT, "config", "ambient_motion.json"), {}) or {}
        max_still_sec = float(cfg.get("dead_air_max_still_sec", 1.5))
    for sp in dead_air_spans or []:
        if isinstance(sp, (list, tuple)) and len(sp) >= 2 and (float(sp[1]) - float(sp[0])) > max_still_sec:
            return False
        if isinstance(sp, dict) and float(sp.get("dur", 0)) > max_still_sec:
            return False
    return True


def check_dead_air_visual(video_or_frames, max_share=0.05, sample_fps=4.0, has_ambient=False):
    """QA ĐỎ `dead_air` (trong `qa.blocking`; chung bộ đo `static_share` của C7): quãng > 1.5 s không có thay đổi."""
    from ..qa.checks import static_share  # noqa: PLC0415

    m = (
        static_share.measure_video(video_or_frames, sample_fps=sample_fps, dead_air_sec=1.5)
        if isinstance(video_or_frames, (str, bytes))
        else static_share.measure_frames(video_or_frames, sample_fps=sample_fps, dead_air_sec=1.5)
    )
    spans = m.get("dead_air_spans") or []
    share = float(m.get("dead_air_share") or 0.0)
    ok = share <= max_share + 1e-9 and (not has_ambient or ambient_counts_as_change(spans))
    return Check(
        id="dead_air",
        label_vi="đoạn chết > 1.5s (dead_air)",
        severity="green" if ok else "red",
        value=f"{share * 100:.1f}% ({m.get('dead_air_sec', 0):.2f}s)",
        limit=f"≤ {max_share * 100:.0f}% thời lượng",
        ok=ok,
        detail=str(spans),
    )
