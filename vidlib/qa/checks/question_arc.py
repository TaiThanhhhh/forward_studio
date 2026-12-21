"""Kiểm QA Việc 2 (nhánh feat/question-arc):
- id = "question_arc" (ĐỎ trong qa.blocking; thiếu question_arc -> VÀNG cho storyboard cũ)
- id = "accent_reveal" (VÀNG, chưa chặn): đo diện tích màu accent <= 0.5% trước answer_shot, >= 2% trong answer_shot
"""
import re
import unicodedata

import cv2
import numpy as np

from ...core.common import hook_sec
from ..types import Check


def _norm(text):
    s = str(text or "").replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s.lower()).strip()


def _contains_kw(haystack, kw):
    nk = _norm(kw)
    if not nk:
        return False
    nh = _norm(haystack)
    return re.search(rf"(?<![a-z0-9]){re.escape(nk)}(?![a-z0-9])", nh) is not None


def _shot_timings(csb, tl=None):
    """Trả về ({sid: (start_sec, end_sec)}, total_sec)."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    by_id = {}
    if tl and tl.get("segments"):
        t = 0.0
        for seg in tl["segments"]:
            sid = seg.get("sid")
            dur = float(seg.get("dur") or 0.0)
            if sid and sid != "OUTRO":
                t0 = float(seg.get("start_sec", t))
                by_id[sid] = (t0, t0 + dur)
            t += dur
        total = float(tl.get("duration") or t)
        if by_id:
            return by_id, max(total, 0.1)

    t = 0.0
    for s in shots:
        dur = float(s.get("target_sec") or 3.0)
        by_id[s.get("id", "")] = (t, t + dur)
        t += dur
    return by_id, max(t, 0.1)


def _question_end_sec(csb, vo=None):
    """Mốc kết thúc câu hỏi chính từ timing VO (hoặc target_sec của shot 1)."""
    lines = (vo or {}).get("lines") or []
    if lines:
        ln0 = lines[0]
        words = ln0.get("words") or []
        if words and words[-1].get("end") is not None:
            return float(words[-1]["end"])
        if ln0.get("end") is not None:
            return float(ln0["end"])
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    if shots and shots[0].get("target_sec") is not None:
        return float(shots[0]["target_sec"])
    return None


def _early_texts_before(csb, answer_shot):
    """Thu thập [(vị_trí, nội_dung)] trước answer_shot + tiêu đề, bìa, caption TikTok."""
    out = []
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    for s in shots:
        sid = s.get("id", "?")
        if sid == answer_shot:
            break
        if s.get("vo"):
            out.append((f"{sid}.vo", str(s["vo"])))
        tfx = s.get("text_fx") or []
        if isinstance(tfx, dict):
            tfx = [tfx]
        for ev in tfx:
            if isinstance(ev, dict) and ev.get("text"):
                out.append((f"{sid}.text_fx", str(ev["text"])))
        hud = s.get("story_hud")
        if isinstance(hud, dict):
            for k in ("label", "title", "text", "value"):
                if hud.get(k):
                    out.append((f"{sid}.story_hud.{k}", str(hud[k])))

    top_hud = (csb or {}).get("story_hud")
    if isinstance(top_hud, dict):
        for k in ("label", "title", "text"):
            if top_hud.get(k):
                out.append((f"story_hud.{k}", str(top_hud[k])))
        # PHẦN C4: kiểm cả steps[].text trước answer_shot để chặn lộ đáp án trong pill chương
        pre_sids = {s.get("id") for s in shots}
        if answer_shot:
            pre_sids = set()
            for s in shots:
                if s.get("id") == answer_shot:
                    break
                pre_sids.add(s.get("id"))
        for idx, st in enumerate(top_hud.get("steps") or []):
            if isinstance(st, dict) and st.get("text"):
                st_sid = st.get("shot")
                if not st_sid or st_sid in pre_sids:
                    out.append((f"story_hud.steps[{idx}].text", str(st["text"])))

    if (csb or {}).get("title"):
        out.append(("title", str(csb["title"])))
    pub = (csb or {}).get("publish") or {}
    yt = pub.get("youtube_shorts") or {}
    for i, t in enumerate(yt.get("titles") or pub.get("titles") or [], 1):
        out.append((f"publish.title[{i}]", str(t)))
    for v in ((csb or {}).get("thumbnail") or {}).get("variants") or []:
        if isinstance(v, dict) and v.get("text"):
            out.append((f"thumbnail.{v.get('id', '?')}", str(v["text"])))
    tt_cap = (pub.get("tiktok") or {}).get("caption")
    if tt_cap:
        out.append(("publish.tiktok.caption", str(tt_cap)))
    return out


def check_question_arc(csb, vo=None, tl=None):
    """Kiểm 5 luật vòng câu hỏi (`question_arc`):
    - Thiếu question_arc -> VÀNG (storyboard cũ vẫn chạy).
    - Có question_arc -> kiểm đủ 5 luật, vi phạm -> ĐỎ.
    """
    qa_obj = (csb or {}).get("question_arc")
    if not qa_obj:
        return Check(
            id="question_arc",
            label_vi="vòng câu hỏi (question_arc)",
            severity="yellow",
            value="thiếu question_arc (storyboard cũ)",
            limit="đủ 5 luật vòng câu hỏi",
            ok=None,
        )

    violations = []
    timings, total_sec = _shot_timings(csb, tl)

    # 1. Câu hỏi chính nói xong <= 2.5s (và <= 12 từ)
    q_text = str(qa_obj.get("question") or "").strip()
    if not q_text:
        violations.append("thiếu question_arc.question")
    elif len(q_text.split()) > 12:
        violations.append(f"câu hỏi quá dài ({len(q_text.split())} từ > 12)")
    q_end = _question_end_sec(csb, vo=vo)
    if q_end is not None and q_end > hook_sec() + 1e-6:
        violations.append(f"câu hỏi đầu xong ở {q_end:.2f}s (> {hook_sec():g}s)")

    # 2. Khoảng giữa hai mốc micro liên tiếp (và từ 0s tới mốc đầu) <= 8s
    micro = qa_obj.get("micro") or []
    micro_times = []
    for m in micro:
        sid = m.get("shot") if isinstance(m, dict) else None
        if sid in timings:
            micro_times.append((sid, timings[sid][0]))
    micro_times.sort(key=lambda x: x[1])
    if not micro_times and total_sec > 8.0:
        violations.append("thiếu các mốc micro mỗi 5–8s")
    else:
        prev_t = 0.0
        for sid, t_start in micro_times:
            gap = t_start - prev_t
            if gap > 8.0 + 1e-6:
                violations.append(f"khoảng trống {gap:.1f}s tới micro {sid} (> 8s)")
            prev_t = t_start

    # 3. Shot đáp án bắt đầu ở 65–85% thời lượng
    ans_shot = str(qa_obj.get("answer_shot") or "").strip()
    if ans_shot not in timings:
        violations.append(f"answer_shot '{ans_shot}' không có trong timeline")
    else:
        ans_pct = timings[ans_shot][0] / max(total_sec, 0.1)
        if not (0.65 - 1e-6 <= ans_pct <= 0.85 + 1e-6):
            violations.append(f"answer_shot {ans_shot} ở {ans_pct * 100:.0f}% (cần 65–85%)")

    # 4. Không lộ answer_keywords trước answer_shot hay trong tiêu đề/bìa/caption TikTok
    kws = [str(k).strip() for k in (qa_obj.get("answer_keywords") or []) if str(k).strip()]
    if kws and ans_shot:
        for where, txt in _early_texts_before(csb, ans_shot):
            for kw in kws:
                if _contains_kw(txt, kw):
                    violations.append(f"lộ đáp án '{kw}' sớm tại {where}")
                    break

    # 5. Bonus <= 16 từ
    bonus = str(qa_obj.get("bonus") or "").strip()
    if len(bonus.split()) > 16:
        violations.append(f"câu thưởng bonus {len(bonus.split())} từ (> 16)")

    if violations:
        return Check(
            id="question_arc",
            label_vi="vòng câu hỏi (question_arc)",
            severity="red",
            value="; ".join(violations[:4]),
            limit="≤2.5s hỏi · ≤8s micro · 65–85% đáp án · không lộ sớm · bonus ≤16 từ",
            detail="; ".join(violations),
            ok=False,
        )
    return Check(
        id="question_arc",
        label_vi="vòng câu hỏi (question_arc)",
        severity="green",
        value=f"đạt ({len(micro_times)} micro, đáp án {ans_shot})",
        limit="≤2.5s hỏi · ≤8s micro · 65–85% đáp án · không lộ sớm · bonus ≤16 từ",
        ok=True,
    )


def _hex_to_bgr(hex_color):
    h = str(hex_color or "#F2A33A").lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return np.array([b, g, r], dtype=np.uint8)


def accent_area_share(frame_bgr, accent_hex="#F2A33A"):
    """Đo tỉ lệ điểm ảnh mang màu accent (dùng HSV hue gần màu đích + saturation/value đủ cao)."""
    if frame_bgr is None or frame_bgr.size == 0:
        return 0.0
    target_bgr = _hex_to_bgr(accent_hex).reshape(1, 1, 3)
    target_hsv = cv2.cvtColor(target_bgr, cv2.COLOR_BGR2HSV)[0, 0]
    t_h = int(target_hsv[0])

    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    h = hsv[:, :, 0].astype(np.int16)
    s = hsv[:, :, 1]
    v = hsv[:, :, 2]
    dh = np.minimum(np.abs(h - t_h), 180 - np.abs(h - t_h))
    mask = (dh <= 14) & (s >= 110) & (v >= 90)
    return float(np.mean(mask))


def check_accent_reveal(frames_before, frames_answer, accent_hex="#F2A33A", before_max=0.005, answer_min=0.02):
    """Kiểm QA `accent_reveal` (vàng, chưa chặn):
    - Trước answer_shot: diện tích màu accent <= 0.5%
    - Trong answer_shot: diện tích màu accent >= 2.0%
    """
    if not frames_before or not frames_answer:
        return Check(
            id="accent_reveal",
            label_vi="màu đáp án (accent_reveal)",
            severity="yellow",
            value="không đủ frame mẫu để đo",
            limit="≤0.5% trước đáp án · ≥2% tại đáp án",
            ok=None,
        )
    before_share = float(np.mean([accent_area_share(f, accent_hex) for f in frames_before]))
    answer_share = float(np.mean([accent_area_share(f, accent_hex) for f in frames_answer]))
    ok = (before_share <= before_max + 1e-6) and (answer_share >= answer_min - 1e-6)
    return Check(
        id="accent_reveal",
        label_vi="màu đáp án (accent_reveal)",
        severity="green" if ok else "yellow",
        value=f"trước {before_share * 100:.2f}% · đáp án {answer_share * 100:.2f}%",
        limit="≤0.5% trước đáp án · ≥2% tại đáp án",
        ok=True if ok else None,
    )


def _shot_has_prop(shot, prop_id):
    target = _norm(str(prop_id or "").replace("obj:", "").replace("char:", "").replace("_", " "))
    target_raw = _norm(str(prop_id or ""))
    props = ((shot.get("code") or {}).get("params") or {}).get("props") or []
    for pr in props:
        if not isinstance(pr, dict):
            continue
        for cand in (pr.get("id"), pr.get("ref"), pr.get("manifest_ref"), pr.get("focus"), pr.get("type")):
            if not cand:
                continue
            cn = _norm(str(cand).replace("obj:", "").replace("char:", "").replace("_", " "))
            if cn == target or _norm(str(cand)) == target_raw:
                return True
    return False


def check_question_clue(csb):
    """PHẦN C3 — QA `question_clue` (VÀNG):
    `clue.prop` phải xuất hiện ở shot 1 và ít nhất 1 shot giữa trước `answer_shot`;
    tên vật manh mối không được xuất hiện trong VO các shot trước `answer_shot`.
    """
    qa_obj = (csb or {}).get("question_arc") or {}
    clue = qa_obj.get("clue")
    if not isinstance(clue, dict) or not str(clue.get("prop") or "").strip():
        return Check(
            id="question_clue",
            label_vi="cài manh mối (question_clue)",
            severity="green",
            value="không khai clue",
            ok=True,
        )

    prop_id = str(clue["prop"]).strip()
    clue_name = prop_id.replace("obj:", "").replace("char:", "").replace("_", " ").strip()
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    ans_shot = str(qa_obj.get("answer_shot") or "").strip()

    pre_shots = []
    for sh in shots:
        if ans_shot and sh.get("id") == ans_shot:
            break
        pre_shots.append(sh)

    issues = []
    if not shots or not _shot_has_prop(shots[0], prop_id):
        issues.append(f"thiếu manh mối '{prop_id}' ở shot đầu")

    mid_hits = [sh.get("id", "?") for sh in pre_shots[1:] if _shot_has_prop(sh, prop_id)]
    if not mid_hits:
        issues.append(f"thiếu manh mối '{prop_id}' ở ≥ 1 shot giữa trước {ans_shot or 'đáp án'}")

    for sh in pre_shots:
        vo_txt = str(sh.get("vo") or "")
        if clue_name and _contains_kw(vo_txt, clue_name):
            issues.append(f"lộ tên manh mối '{clue_name}' trong VO tại {sh.get('id', '?')}")

    ok = not issues
    return Check(
        id="question_clue",
        label_vi="cài manh mối (question_clue)",
        severity="green" if ok else "yellow",
        value=f"đạt ({prop_id} ở shot 1 & {', '.join(mid_hits)})" if ok else "; ".join(issues[:3]),
        limit="có ở shot 1 + ≥1 shot giữa, không gọi tên trước answer_shot",
        ok=ok,
        detail="; ".join(issues),
    )
