"""Vòng 2 tuần 27 (story_film, S2/S3/S7): cổng kịch bản–dàn cảnh chặn TRƯỚC khi render.

Mỗi luật ứng với một ý review của chủ kênh (17/12/2026, D-030 trong docs/DECISIONS.md):
- `takeaway`            (G10) "giải thích xong không đưa giải pháp" → `question_arc.takeaway {shot, text, source}` bắt buộc,
                        nằm sau shot đáp án, nguồn có trong `sources`.
- `evidence_visual`     (G11) lời nhắc nghiên cứu / tình nguyện viên / bác sĩ / phòng lab mà shot không có người.
- `named_actor_idle`    (G3)  người/vật được gọi tên trong câu của shot nhưng không làm gì (robot đứng yên).
- `in_place_locomotion` (G3)  chạy / đi / cưỡi / đạp mà không di chuyển trong không gian (trừ `stationary: true`).
- `continuity`          (G2)  > 3 bối cảnh "ngoài đời" trong một video (cảnh bên trong cơ thể/đen không tính).
- `story_lead`          (F1)  thiếu `story.lead` hoặc nhân vật chính xuất hiện < 50 % shot đời thường (cảnh báo).
- `jargon_gate`         (F6)  thuật ngữ đọc ra mà câu đó / câu trước không giải nghĩa (cảnh báo).
Vòng 3 (18/12/2026, review "mỗi câu nói là 1 cảnh khác nhau… lê lê máy ảnh hoài trông mệt", "nhân vật thừa / quơ tay
múa chân không mục đích"):
- `one_line_per_shot`   mỗi shot đúng MỘT câu lời đọc — câu mới = cảnh mới.
- `shot_variety`        hai shot liền nhau cùng engine + bối cảnh + vật chính + khung máy = một cảnh kéo dài.
- `idle_extra`          nhân vật có mặt chỉ để đứng / nói / chỉ trỏ / vẫy mà câu không nhắc tới.
Chỉ chạy khi cờ `story_film` bật.
"""
import os
import re

from ..common import ROOT, load_json

EVIDENCE_RE = re.compile(
    r"\b(stud(?:y|ies)|lab|laborator(?:y|ies)|volunteers?|participants?|researchers?|doctors?|patients?|"
    r"experiments?|trials?|tested|testers?)\b", re.I)
LOCO_ACTIONS = {"run", "jog", "sprint", "walk", "ride", "trot", "gallop", "cycle", "swim", "march"}
ACTIVE_ACTIONS = LOCO_ACTIONS | {"drink", "wash", "tickle", "pull", "pull_finger", "bend_knuckles", "reach", "reach_take",
                                 "point", "wave", "clutch", "hand_to_side", "laugh", "squirm", "stroke", "type",
                                 "lift", "press", "pour", "stir", "eat", "bite", "jump", "breathe", "talk",
                                 "crack_knuckles", "cheer", "curl", "squat", "tickle_self", "look_hand", "shrug", "sit",
                                 "cycle", "ride"}
# động tác "lấp chỗ" — người đứng đó cho có (reviewer: "chỉ quơ tay múa chân", "nhân vật 2D bị thừa")
FILLER_ACTIONS = {"idle", "talk", "point", "wave", "breathe", "cheer", "", None}
SENT_RE = re.compile(r"[^.!?]+[.!?]+[\"')\]]*|[^.!?]+$")
ANIMALS = {"horse", "dog", "cat", "bee", "bird", "fish", "mouse", "rat", "cow", "pig", "sheep", "insect", "worker_bee"}
INSIDE_SETS = {"black", "inside_body", "void", None, ""}
GENERIC_TOKENS = {"model", "prop", "hero", "main", "the", "left", "right", "glow", "card", "rig", "set", "body",
                  "label", "item", "thing", "one", "two"}
MAX_PLACES = 3
EXPLAIN_CUES = re.compile(r"\b(called|means?|meaning|like|is when|name|known as|that's|which is)\b", re.I)


def _issue(level, where, msg):
    return {"level": level, "where": where, "msg": msg}


def _params(sh):
    code = sh.get("code") if isinstance(sh, dict) else None
    p = (code or {}).get("params") if isinstance(code, dict) else None
    return p if isinstance(p, dict) else {}


def _props(sh):
    pr = _params(sh).get("props")
    return [p for p in pr if isinstance(p, dict) and p.get("role") != "dressing"] if isinstance(pr, list) else []


def _rig(pr):
    d = str(pr.get("draw") or pr.get("rig_human") or "")
    return d[4:] if d.startswith("rig:") else ""


def is_character(pr):
    t = str(pr.get("type") or "").lower()
    return t in ("creature", "card2d", "mannequin", "human3d", "runner3d", "adult", "kid", "horse", "dog", "cat") \
        and (t != "card2d" or bool(_rig(pr)))


# sa bàn dựng sẵn có người thật trong cảnh: đủ làm dẫn chứng (không phải nhân vật rời, nên không xét luật đứng thừa)
WITH_PERSON = {
    "arm_walk", "belt_runner", "book_drop", "cramp_runner", "elevator_car", "golfer", "gym_lift", "habit_path", "hill_run",
    "ice_spin", "moon_drop", "new_face", "rain_lane", "seat_person", "snow_phone", "stair_walk", "tug_line", "wind_rider",
}  # fmt: skip


def is_human(pr):
    t = str(pr.get("type") or "").lower()
    if t in ("mannequin", "human3d", "runner3d", "adult", "kid"):
        return True
    if t == "creature":
        return str(pr.get("species") or "human").lower() in ("human", "person", "adult", "kid", "child")
    if t == "card2d":
        r = _rig(pr)
        return bool(r) and r not in ANIMALS
    return False


def _tokens(pr):
    out = set()
    for k in ("id", "label", "type", "draw", "species", "role_name"):
        v = str(pr.get(k) or "").lower()
        v = re.sub(r"^(model|rig|obj|char):", "", v)
        for t in re.findall(r"[a-z]{3,}", v.replace("_", " ").replace("-", " ")):
            if t not in GENERIC_TOKENS:
                out.add(t)
    return out


def mentioned(pr, vo):
    """Từ khoá của vật/nhân vật xuất hiện nguyên từ (so 4 chữ đầu) trong lời đọc của shot."""
    words = set(re.findall(r"[a-z]+", str(vo or "").lower()))
    for t in _tokens(pr):
        for w in words:
            if w == t or (len(t) >= 4 and len(w) >= 4 and (w.startswith(t[:4]) and t.startswith(w[:4]))):
                return t
    return None


def _moves(pr):
    keys = [k for k in pr.get("keys") or [] if isinstance(k, dict)]
    pos = {tuple(k["at"]) for k in keys if isinstance(k.get("at"), (list, tuple))}
    return bool(pr.get("travel") or pr.get("path") or len(pos) >= 2)


IDLE_KEY_FIELDS = {"u", "at", "rot", "scale", "opacity", "ease", "hold_frames", "expr", "view"}


def is_active(pr):
    """Người / model có làm việc gì không. Chỉ xoay chậm (turntable), đổi nét mặt, hay clip `Idle` = ĐỨNG YÊN
    (robot tự cù vòng 1: xoay 30° + clip Idle → reviewer: "con robot mà nó chỉ đứng yên")."""
    keys = [k for k in pr.get("keys") or [] if isinstance(k, dict)]
    if any(isinstance(k.get("at"), dict) or set(k) - IDLE_KEY_FIELDS for k in keys):
        return True
    anim = str(pr.get("anim") or "").lower()
    if anim and anim not in ("idle", "none", "static", "t-pose", "tpose"):
        return True
    if pr.get("do") or pr.get("gestures") or pr.get("gait") or _moves(pr):
        return True
    if any(str(pa.get("action") or "") not in ("glow_on", "pulse")
           for pa in pr.get("prop_actions") or [] if isinstance(pa, dict)):
        return True
    act = str(pr.get("action") or "").lower()
    return act in ACTIVE_ACTIONS


def _helped(pr, props):
    """Vật được nhắc có "người làm hộ" đang chạy khoá: prop khác khai `acts_for: <id>` (đèn trong lò sáng dần, hơi
    bốc lên…) — lò vi sóng đang chạy = đèn trong lò bật, không phải xoay lò."""
    pid = pr.get("id")
    for q in props:
        if q is pr or not pid or q.get("acts_for") != pid:
            continue
        ks = [k for k in q.get("keys") or [] if isinstance(k, dict)]
        if len(ks) >= 2 or any(isinstance(k.get("at"), dict) for k in ks):
            return True
    return False


def _loco(pr):
    act = str(pr.get("action") or pr.get("gait") or "").lower()
    return act if act in LOCO_ACTIONS else None


def lint_takeaway(sb):
    qa = sb.get("question_arc") if isinstance(sb.get("question_arc"), dict) else {}
    tk = qa.get("takeaway")
    ids = [s.get("id") for s in sb.get("shots") or [] if isinstance(s, dict)]
    if not isinstance(tk, dict) or not tk.get("shot") or not str(tk.get("text") or "").strip():
        return [_issue("error", "takeaway", "Thiếu giải pháp cho người xem: question_arc.takeaway {shot, text, source} — "
                                            "kênh giáo dục phải kết bằng việc làm được ('So next time…').")]
    out = []
    if tk["shot"] not in ids:
        out.append(_issue("error", "takeaway", f"takeaway.shot '{tk['shot']}' không có trong storyboard."))
    ans = qa.get("answer_shot")
    if ans in ids and tk["shot"] in ids and ids.index(tk["shot"]) < ids.index(ans):
        out.append(_issue("error", "takeaway", "Giải pháp phải nằm sau shot đáp án (answer_shot)."))
    src_ids = {s.get("id") for s in sb.get("sources") or [] if isinstance(s, dict)}
    if not tk.get("source") or tk["source"] not in src_ids:
        out.append(_issue("error", "takeaway", "Giải pháp phải có nguồn (takeaway.source = id trong sources) — "
                                                "không khuyên điều nguồn không nói."))
    return out


def lint_shots(sb):
    out = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid, vo, props = sh.get("id", "?"), str(sh.get("vo") or ""), _props(sh)
        if not props:
            continue
        if EVIDENCE_RE.search(vo) and not any(is_human(p) or p.get("type") in WITH_PERSON for p in props):
            m = EVIDENCE_RE.search(vo).group(1)
            out.append(_issue("error", f"{sid}/evidence_visual",
                              f"Lời nhắc '{m}' nhưng hình không có người làm thí nghiệm đó — dẫn chứng phải là một cảnh."))
        for pr in props:
            who = pr.get("id") or pr.get("type")
            tok = mentioned(pr, vo)
            if tok and (is_character(pr) or str(pr.get("type", "")).startswith("model:")) and not is_active(pr) \
                    and not _helped(pr, props):
                out.append(_issue("error", f"{sid}/named_actor_idle",
                                  f"'{who}' được nhắc ('{tok}') nhưng đứng yên — cho nó làm đúng việc trong câu."))
            lc = _loco(pr)
            mount = next((q for q in props if pr.get("ride_of") and q.get("id") == pr.get("ride_of")), None)
            if mount is not None and (_moves(mount) or mount.get("stationary")):
                lc = None                               # người cưỡi đi theo con ngựa đang đi tới
            if lc and not pr.get("stationary") and not _moves(pr):
                out.append(_issue("error", f"{sid}/in_place_locomotion",
                                  f"'{who}' {lc} tại chỗ — thêm `travel` (m/s) hoặc `path`, hoặc `stationary: true` "
                                  "nếu thật sự đứng yên (xe đạp tập trong lab)."))
    return out


def lint_continuity(sb):
    out = []
    places = []
    for sh in sb.get("shots") or []:
        st = _params(sh).get("set")
        if st not in INSIDE_SETS and st not in places:
            places.append(st)
    if len(places) > MAX_PLACES:
        out.append(_issue("error", "continuity", f"{len(places)} bối cảnh ({', '.join(map(str, places))}) — tối đa "
                                                 f"{MAX_PLACES}; câu chuyện phải liền mạch, đổi nơi bằng match cut."))
    story = sb.get("story") if isinstance(sb.get("story"), dict) else {}
    lead = str(story.get("lead") or "")
    if not lead:
        out.append(_issue("warn", "story_lead", "Thiếu story.lead (nhân vật chính xuyên suốt, vd 'rig:runnerf')."))
        return out
    outside = [sh for sh in sb.get("shots") or [] if _params(sh).get("set") not in INSIDE_SETS]
    if outside:
        has = sum(1 for sh in outside if any((p.get("draw") == lead or p.get("id") == lead or p.get("lead"))
                                             for p in _props(sh)))
        if has / len(outside) < 0.5:
            out.append(_issue("warn", "story_lead",
                              f"Nhân vật chính '{lead}' chỉ có ở {has}/{len(outside)} shot đời thường."))
    return out


def _jargon():
    j = load_json(os.path.join(ROOT, "config", "jargon.json"), {}) or {}
    return [str(t).lower() for t in j.get("terms") or []]


def lint_jargon(sb):
    terms = _jargon()
    if not terms:
        return []
    out, prev = [], ""
    for sh in sb.get("shots") or []:
        vo = str((sh or {}).get("vo") or "")
        for sent in re.split(r"(?<=[.!?])\s+", vo):
            low = sent.lower()
            for t in terms:
                if t in low and not (EXPLAIN_CUES.search(sent) or EXPLAIN_CUES.search(prev)):
                    out.append(_issue("warn", f"{sh.get('id', '?')}/jargon_gate",
                                      f"Thuật ngữ '{t}' chưa được giải nghĩa/ví von trong câu này hoặc câu trước."))
            if sent.strip():
                prev = sent
    return out


def sentences(vo):
    """Câu của lời đọc: tách theo . ! ? (giữ "Dr." / số thập phân không tách)."""
    t = re.sub(r"\b(Dr|Mr|Mrs|Ms|vs|St|approx|e\.g|i\.e)\.", lambda m: m.group(0)[:-1] + "\u2024", str(vo or ""))
    t = re.sub(r"(\d)\.(\d)", "\\1\u2024\\2", t)
    return [x.strip().replace("\u2024", ".") for x in SENT_RE.findall(t) if re.search(r"[A-Za-z0-9]", x)]


def lint_one_line(sb):
    out = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        ss = sentences(sh.get("vo"))
        if len(ss) > 1:
            out.append(_issue("error", f"{sh.get('id', '?')}/one_line_per_shot",
                              f"{len(ss)} câu trong một shot — tách mỗi câu thành một cảnh riêng (khung/vật/góc máy "
                              f"khác nhau): {' | '.join(x[:40] for x in ss)}"))
    return out


def _actors(sh):
    a = _params(sh).get("actors")
    return [x for x in a if isinstance(x, dict)] if isinstance(a, list) else []


def _sig(sh):
    """Chữ ký hình của shot: engine, bối cảnh, vật chính (to nhất), khung máy."""
    code = sh.get("code") or {}
    P = _params(sh)
    eng = code.get("engine")
    place = P.get("set") or P.get("backdrop") or P.get("place") or ""
    if eng == "html":
        acts = _actors(sh)
        main = max(acts, key=lambda a: float(a.get("size") or 0), default={})
        icons = tuple(sorted(str(a.get("icon"))[:24] for a in acts if not isinstance(a.get("icon"), dict)))
        cam = tuple((round(float(k.get("zoom", 1) or 1), 1), round(float(k.get("x", 0.5) or 0.5), 1),
                     round(float(k.get("y", 0.5) or 0.5), 1),
                     round(float(k.get("z", 0) or 0) / 0.15))          # z = dolly 2D: đổi cỡ cảnh thật
                    for k in P.get("camera") or [] if isinstance(k, dict))[-1:]
        beat_scene = str(code.get("scene") or "")
        return (
            eng, beat_scene, str(place), str(main.get("icon"))[:24],
            round(float(main.get("size") or 0) / 120), icons, cam,
        )
    props = _props(sh)
    cam = P.get("camera")
    camk = None
    if isinstance(cam, dict):
        camk = (cam.get("move"), cam.get("of"), round(float(cam.get("dist") or 0), 1),
                round(float(cam.get("azim") or 0) / 15),
                round(float(cam.get("elev") or 0) / 10), cam.get("organ"))
    main = next((p for p in props if p.get("role") == "hero"), props[0] if props else {})
    return (eng, str(place), str(main.get("type")), str(main.get("id")), camk)


def _primary_subject_key(sh):
    """Định danh vật chính của shot (bỏ qua khác biệt góc máy) để phát hiện 'chỉ đổi góc máy trên cùng vật' (PHẦN V3)."""
    code = sh.get("code") or {}
    P = _params(sh)
    eng = code.get("engine") or "three"
    scene = code.get("scene") or ""
    place = str(P.get("set") or P.get("backdrop") or P.get("place") or "")
    if eng == "html":
        acts = _actors(sh)
        if acts:
            main = max(acts, key=lambda a: float(a.get("size") or 0), default={})
            return (eng, scene, place, str(main.get("id") or main.get("icon") or "")[:32])
        return (eng, scene, place, str(P.get("icon") or P.get("core_icon") or scene)[:32])
    props = _props(sh)
    main = next((p for p in props if p.get("role") == "hero"), props[0] if props else {})
    return (eng, scene, place, str(main.get("id") or main.get("type") or ""))


def _framing_detail_key(sh):
    """Đo mức cận / góc / cơ quan đang soi để kiểm câu thứ 2 trên cùng vật phải là cận chi tiết khác."""
    code = sh.get("code") or {}
    P = _params(sh)
    if code.get("engine") == "html":
        cam = tuple(
            (round(float(k.get("zoom", 1) or 1), 1), round(float(k.get("z", 0) or 0), 2))
            for k in P.get("camera") or [] if isinstance(k, dict)
        )[-1:]
        acts = _actors(sh)
        main = max(acts, key=lambda a: float(a.get("size") or 0), default={})
        return (cam, round(float(main.get("size") or 0) / 80), str(main.get("focus") or ""))
    cam = P.get("camera") if isinstance(P.get("camera"), dict) else {}
    fr = P.get("frame") if isinstance(P.get("frame"), dict) else {}
    props = _props(sh)
    main = next((p for p in props if p.get("role") == "hero"), props[0] if props else {})
    return (
        fr.get("preset"),
        P.get("lens"),
        cam.get("dist"),
        cam.get("organ") or main.get("focus"),
        main.get("detail"),
        bool(P.get("cutaway") or P.get("explode") or P.get("inside_view")),
    )


def _is_closeup_or_detail(sh):
    """True nếu shot là cận cảnh / chi tiết / cắt mở (được phép theo sau 1 shot cùng vật cùng câu chuyện)."""
    P = _params(sh)
    fr = P.get("frame") if isinstance(P.get("frame"), dict) else {}
    cam = P.get("camera") if isinstance(P.get("camera"), dict) else {}
    if fr.get("preset") in ("ecu_macro", "over_shoulder") or P.get("cutaway") or P.get("explode") or P.get("inside_view"):
        return True
    if P.get("lens") and float(P.get("lens") or 0) >= 75:
        return True
    if cam.get("dist") is not None and float(cam.get("dist") or 99) <= 2.2:
        return True
    for pr in _props(sh):
        if pr.get("detail") == "macro" or pr.get("focus"):
            return True
    for k in P.get("camera") or []:
        if isinstance(k, dict) and (float(k.get("zoom") or 1) >= 1.35 or float(k.get("z") or 0) >= 0.25):
            return True
    return False


def lint_variety(sb):
    from . import visual_intent as vi  # noqa: PLC0415

    v_on = vi.enabled(sb)
    out, prev = [], None
    same_subj_run = 1
    prev_subj = None
    prev_sh = None
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        s0 = _sig(sh)
        if prev is not None and s0 == prev[1]:
            out.append(_issue("error", f"{sh.get('id', '?')}/shot_variety",
                              f"Hình giống hệt shot {prev[0]} (cùng bối cảnh, vật chính, khung máy) — câu mới phải là cảnh "
                              "mới: đổi cỡ cảnh (toàn/trung/cận), góc máy, hoặc vật đang nói."))
        if v_on:
            subj = _primary_subject_key(sh)
            if prev_subj is not None and subj == prev_subj and subj[3]:
                same_subj_run += 1
                # Hai câu liền có thực sự nói cùng vật đó không?
                cur_toks = set(vi.extract_keywords(sh.get("vo") or ""))
                prev_toks = set(vi.extract_keywords((prev_sh or {}).get("vo") or ""))
                subj_toks = {t for t in re.findall(r"[a-z]{3,}", subj[3].lower().replace("_", " "))}
                both_about_subj = bool((cur_toks & prev_toks) or ((cur_toks & subj_toks) and (prev_toks & subj_toks)))
                if same_subj_run > 2:
                    out.append(_issue(
                        "error", f"{sh.get('id', '?')}/shot_variety",
                        f"Quá 2 shot liên tiếp trên cùng vật chính '{subj[3]}' (từ {prev[0]} → {sh.get('id', '?')}) — "
                        "chỉ đổi góc máy không tính là hình minh hoạ mới.",
                    ))
                elif not both_about_subj:
                    out.append(_issue(
                        "error", f"{sh.get('id', '?')}/shot_variety",
                        f"Chỉ đổi góc máy trên cùng vật chính '{subj[3]}' như {prev[0]} dù câu đã sang ý khác — "
                        "chọn vật/cảnh minh hoạ đúng từ khoá câu mới.",
                    ))
                elif _framing_detail_key(sh) == _framing_detail_key(prev_sh) and not _is_closeup_or_detail(sh):
                    out.append(_issue(
                        "error", f"{sh.get('id', '?')}/shot_variety",
                        f"Shot thứ 2 liên tiếp trên '{subj[3]}' phải cận chi tiết khác (macro/lens ≥ 75/cutaway/zoom) "
                        "chứ không chỉ lia nhẹ camera.",
                    ))
            else:
                same_subj_run = 1
            prev_subj = subj
            prev_sh = sh
        prev = (sh.get("id"), s0)
    return out


def _shot_matches_grammar(sh, intent_type, rules):
    """Kiểm shot có cấu trúc hình tương ứng với intent_type (number/comparison/mechanism/claim) trong visual_grammar.json."""
    code = sh.get("code") or {}
    scene = str(code.get("scene") or "").lower()
    P = _params(sh)
    props = _props(sh)
    acts = _actors(sh)
    if intent_type == "number":
        if scene in ("counter", "hero_stat", "units", "meter", "scale", "graph", "timeline"):
            return True
        if any(str(p.get("type") or "") in ("lightlabel", "ruler", "thermometer", "scale") for p in props):
            return True
        if any(re.search(r"\d", str((d or {}).get("text") or ""))
               for d in (P.get("diegetic") or []) if isinstance(d, dict)):
            return True
        if any(re.search(r"\d", str((fx or {}).get("text") or "")) for fx in (sh.get("text_fx") or [])):
            return True
        if any(re.search(r"\d", str((lb or {}).get("text") or ""))
               for lb in (P.get("labels") or []) + (P.get("overlay2d") or []) if isinstance(lb, dict)):
            return True
        return False
    if intent_type == "comparison":
        if scene in ("compare", "split", "scale", "fork"):
            return True
        if P.get("twin") or P.get("left") or P.get("right"):
            return True
        distinct_props = {str(p.get("id") or p.get("type") or "") for p in props}
        distinct_acts = {str(a.get("id") or a.get("icon") or "") for a in acts}
        return len(distinct_props) >= 2 or len(distinct_acts) >= 2
    if intent_type == "mechanism":
        if scene in ("xray_cutaway", "invisible_fx", "process", "scene", "callout", "vectors", "graph"):
            return True
        if P.get("cutaway") or P.get("inside_view") or P.get("explode") or P.get("shell") == "inside_body":
            return True
        if any(
            str(p.get("type") or "") in ("body", "invisible_fx") or p.get("look") == "xray" or p.get("organ")
            for p in props
        ):
            return True
        if any(a.get("xray") or a.get("organs") for a in acts):
            return True
        return False
    if intent_type == "claim":
        if scene in ("dossier", "fact", "hero_stat", "counter", "compare", "xray_cutaway", "invisible_fx", "checklist"):
            return True
        if any(is_human(p) for p in props) or any(str(a.get("icon") or "").startswith("rig:") for a in acts):
            return True
        if any(isinstance(d, dict) and d.get("text") for d in (P.get("diegetic") or [])):
            return True
        return bool(sh.get("claims")) and bool(P.get("labels") or P.get("overlay2d") or sh.get("text_fx"))
    return True


def lint_illustration_match(sb):
    """PHẦN V3 — Lint ĐỎ `illustration_match` + `illustration_grammar` khi `story_film` + `line_illustration` bật."""
    from ..qa.checks import shot_match as sm  # noqa: PLC0415
    from . import visual_intent as vi  # noqa: PLC0415

    if not vi.enabled(sb):
        return []
    g = vi.grammar()
    strict_types = set(g.get("strict_types_requiring_grammar") or ("number", "comparison", "mechanism", "claim"))
    intents = sb.get("visual_intents") or vi.analyze_storyboard(sb, manifest=sb.get("manifest"), write_to_sb=False)
    by_sid = {}
    for it in intents:
        by_sid.setdefault(it.get("shot_id"), []).append(it)
    rules = sm.load_rules()
    syn = rules.get("synonyms") or {}
    out = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        sh_intents = by_sid.get(sid) or []
        if not sh_intents:
            continue
        it0 = sh_intents[0]
        decl = sm.declared_text(sh, actors=True).lower()
        # Thêm refs manifest, beat scene và nhãn text_fx vào tập từ hình ảnh đã khai báo
        code = sh.get("code") or {}
        P = _params(sh)
        extra_bits = [
            str(code.get("scene") or ""),
            str(sh.get("location") or ""),
            str(sh.get("mechanism") or ""),
            *[str(p.get("manifest_ref") or p.get("ref") or "") for p in _props(sh)],
            *[str((fx or {}).get("text") or "") for fx in (sh.get("text_fx") or []) if isinstance(fx, dict)],
            *[str(it.get("icon") or "") for it in (P.get("overlay2d") or []) if isinstance(it, dict)],
        ]
        vis_blob = (decl + " " + " ".join(extra_bits)).lower().replace("_", " ").replace("-", " ")
        vis_toks = set(re.findall(r"[a-z]{3,}", vis_blob))

        kws = list(it0.get("keywords") or [])
        mids = list(it0.get("manifest_ids") or [])
        meta = it0.get("metaphor") or {}
        # Kiểm khớp: từ khoá (kèm đồng nghĩa 4 chữ đầu) HOẶC id manifest HOẶC metaphor đã chọn
        matched = False
        for kw in kws:
            cands = [kw] + list(syn.get(kw) or [])
            for c in cands:
                c0 = str(c).lower()
                if c0 in vis_toks or (len(c0) >= 4 and any(t.startswith(c0[:4]) or c0.startswith(t[:4]) for t in vis_toks)):
                    matched = True
                    break
            if matched:
                break
        if not matched and mids:
            for ref in mids:
                bare = ref.split(":", 1)[-1].lower().replace("_", " ")
                if ref.lower() in vis_blob or bare in vis_blob:
                    matched = True
                    break
        if not matched and meta:
            m_scene = str(meta.get("scene") or "").lower()
            m_id = str(meta.get("id") or "").lower().replace("_", " ")
            if (m_scene and m_scene == str(code.get("scene") or "").lower()) or (m_id and m_id in vis_blob):
                matched = True

        if kws and not matched:
            hint = (it0.get("grammar") or {}).get("hint_vi") or "Chọn vật chính khớp từ khoá câu."
            out.append(_issue(
                "error", f"{sid}/illustration_match",
                f"Vật chính của shot không khớp từ khoá câu ({', '.join(kws[:3])}) hay manifest/metaphor — {hint}",
            ))

        itype = it0.get("intent_type")
        if itype in strict_types and not _shot_matches_grammar(sh, itype, g):
            hint = ((g.get("intent_types") or {}).get(itype) or {}).get("hint_vi") or ""
            out.append(_issue(
                "error", f"{sid}/illustration_grammar",
                f"Câu loại `{itype}` nhưng shot chưa có hình minh hoạ tương ứng theo visual_grammar.json — {hint}",
            ))

        # V4: kiểm giới hạn hình chèn (insert) tối đa 2 mỗi shot, nhãn ≤ 3 từ
        max_ins = int(g.get("max_inserts_per_shot", 2))
        max_w = int(g.get("max_insert_label_words", 3))
        inserts = [
            ov for ov in (P.get("overlay2d") or [])
            if isinstance(ov, dict) and (ov.get("insert") or ov.get("kind") in ("insert", "pip", "diagram", "icon_pop"))
        ]
        if len(inserts) > max_ins:
            out.append(_issue(
                "error", f"{sid}/insert_limit",
                f"Shot có {len(inserts)} hình chèn (insert) > tối đa {max_ins} mỗi shot.",
            ))
        for ins in inserts:
            txt = str(ins.get("text") or ins.get("label") or "").strip()
            if txt and len(txt.split()) > max_w:
                out.append(_issue(
                    "error", f"{sid}/insert_label",
                    f"Nhãn hình chèn '{txt}' dài {len(txt.split())} từ > tối đa {max_w} từ.",
                ))
    return out


def _act_of(a):
    icon = str(a.get("icon") or "")
    parts = icon.split(":")
    act = a.get("action") or (parts[2] if icon.startswith("rig:") and len(parts) > 2 else "")
    keyed = {str(k.get("action")) for k in a.get("keys") or [] if isinstance(k, dict) and k.get("action")}
    return str(act or "idle").lower(), keyed


def lint_idle_extra(sb):
    out = []
    pron = re.compile(r"\b(you|your|yourself|they|their|someone|people|he|she|his|her)\b", re.I)
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid, vo = sh.get("id", "?"), str(sh.get("vo") or "")
        cast = []
        for a in _actors(sh):
            if str(a.get("icon") or "").startswith("rig:"):
                act, keyed = _act_of(a)
                cast.append((a.get("id") or a.get("icon"), act, keyed, {"id": a.get("id"), "draw": a.get("icon")}))
        for pr in _props(sh):
            if is_human(pr):
                act = str(pr.get("action") or pr.get("pose") or "idle").lower()
                cast.append((pr.get("id") or pr.get("type"), act, set(), pr))
        for who, act, keyed, tokpr in cast:
            if act not in FILLER_ACTIONS or (keyed - FILLER_ACTIONS):
                continue
            named = mentioned(tokpr, vo) or (len(cast) == 1 and pron.search(vo))
            if not named:
                out.append(_issue("error", f"{sid}/idle_extra",
                                  f"'{who}' chỉ đứng/{act} mà câu không nhắc tới — bỏ nhân vật thừa, hoặc cho làm đúng việc "
                                  "trong câu."))
    return out


def lint_hook_clean(sb):
    """Hook = hình + lời + phụ đề, KHÔNG nhãn rời: nhãn ở hook đè lên vật chính (text_on_object) và làm khung hook
    trống (hook_frame_fill). Câu hỏi hook đã có phụ đề cháy; nhãn/giải thích dời sang shot sau."""
    out = []
    shots = [s for s in sb.get("shots") or [] if isinstance(s, dict)]
    if not shots:
        return out
    labs = (_params(shots[0]).get("labels") or [])
    if labs:
        out.append(_issue("warn", f"{shots[0].get('id', '?')}/hook_clean",
                          f"Hook có {len(labs)} nhãn — bỏ hết, để vật chính chiếm khung (phóng to) và "
                          "phụ đề nói câu hỏi."))
    return out


METRIC_HTML_BEATS = {"hero_stat", "counter", "units", "meter", "graph", "timeline", "scale", "compare", "split",
                     "dossier", "xray_cutaway", "process", "code_terminal", "chat_prompt", "fork", "ui_mock", "checklist",
                     "outro"}


def lint_single_icon_on_void(sb):
    """PHẦN W1 — Lint ĐỎ `single_icon_on_void` khi story_film + detail_scenes bật:
    shot html chỉ có 1 icon trên nền trống (không có backdrop / set_dressing_2d), trừ shot số liệu (number/metric)."""
    ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    ds_on = bool(sb.get("detail_scenes")) if "detail_scenes" in sb else bool(ms.get("detail_scenes", False))
    if not ds_on:
        return []
    out = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        code = sh.get("code") or {}
        if (code.get("engine") or "") != "html":
            continue
        sc = str(code.get("scene") or "").lower()
        if sc in METRIC_HTML_BEATS:
            continue
        P = _params(sh)
        if P.get("backdrop") or P.get("_set_dressing_2d") or P.get("void_ok"):
            continue
        if sc == "scene":
            acts = _actors(sh)
            if len(acts) <= 1 and not any(a.get("ground") for a in acts):
                out.append(_issue(
                    "error", f"{sh.get('id', '?')}/single_icon_on_void",
                    "Shot html `scene` chỉ có 1 vật trên nền đen trống — thêm `backdrop` từ config/set_dressing_2d.json "
                    "(vd office, street_night, kitchen, lab_bench…) để dựng cảnh nhiều lớp.",
                ))
        elif sc in ("title", "callout", "fact") and P.get("icon"):
            out.append(_issue(
                "error", f"{sh.get('id', '?')}/single_icon_on_void",
                f"Shot html `{sc}` chỉ vẽ 1 icon đơn lẻ trên nền trống — chuyển sang `scene` có `backdrop` nhiều lớp "
                "hoặc một trong 6 mẫu bố cục W3 (`ui_mock`, `dossier`, `compare`, `process`, `checklist`, `hero_stat`).",
            ))
    return out


SYSTEM_PROP_TYPES = {
    "lightlabel", "ruler", "arc", "band", "sign", "text", "glow", "fx", "vector", "card2d", "recipe",
    "creature", "body", "svgicon",
}


def lint_manifest_strict(sb):
    """PHẦN X1 + X5:
    - X1 (`unresolved_type`, ĐỎ): khi storyboard có `manifest_build`, prop 3D dùng type không có trong `manifest_build`
      (trừ prop hệ thống/dữ liệu & dressing) → báo ĐỎ, không lặng lẽ thay vật khác.
    - X5 (`primary_asset_fallback`, ĐỎ khi story_film bật): vật chính của một câu rơi về giấy cắt `card2d_fallback`.
    """
    build = sb.get("manifest_build")
    if not isinstance(build, dict) or not build:
        man = sb.get("manifest")
        build = (man.get("build") if isinstance(man, dict) else None) or {}
    if not build:
        return []
    allowed_types = {str(v.get("type") or "") for v in build.values() if isinstance(v, dict) and v.get("type")}
    fallback_refs = {k for k, v in build.items() if isinstance(v, dict) and v.get("source") == "card2d_fallback"}
    out = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        code = sh.get("code") or {}
        if (code.get("engine") or "three") != "three":
            continue
        props = _props(sh)
        for idx, pr in enumerate(props):
            pt = str(pr.get("type") or "")
            ref = str(pr.get("manifest_ref") or pr.get("ref") or "")
            if pt and pt not in SYSTEM_PROP_TYPES and pt not in allowed_types and not ref:
                out.append(_issue(
                    "error", f"{sid}/unresolved_type",
                    f"Prop '{pr.get('id') or pt}' dùng type '{pt}' không có trong manifest.build — "
                    "khai trong manifest.json để resolver giải thay vì ghép mờ.",
                ))
            is_primary = pr.get("role") == "hero" or idx == 0
            if is_primary and (ref in fallback_refs or pr.get("asset_fallback")):
                out.append(_issue(
                    "error", f"{sid}/primary_asset_fallback",
                    f"Vật chính '{ref or pr.get('id')}' rơi về giấy cắt dự phòng (card2d_fallback) — "
                    "đổi sang model có trong kho (`studio.py assets search`) hoặc dùng recipe (X2).",
                ))
    return out


def lint_morph_cut(sb):
    """PHẦN H6: chuyển cảnh biến hình `morph_cut` thuộc nhóm match của story_film, tối đa 1 lần mỗi video."""
    morphs = [
        sh.get("id", "?")
        for sh in (sb.get("shots") or [])
        if isinstance(sh, dict) and str(sh.get("transition_in") or "").lower() == "morph_cut"
    ]
    if len(morphs) <= 1:
        return []
    return [_issue(
        "error", f"{morphs[1]}/morph_cut_limit",
        f"Dùng {len(morphs)} lần `morph_cut` ({', '.join(morphs)}) — tối đa 1 lần mỗi video.",
    )]


def lint_flat_effects(sb):
    """Giới hạn hiệu ứng phẳng trong một video:
    - tối đa 2 khung 2D phẳng so sánh (`flat_compare`) mỗi video.
    - tối đa 2 lần tia tốc độ (`speed_lines`) mỗi video.
    """
    out = []
    speed_ids = []
    flat_ids = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        P = _params(sh)
        if P.get("speed_lines"):
            speed_ids.append(sid)
        if P.get("flat_compare") or sh.get("flat_compare"):
            flat_ids.append(sid)
    if len(speed_ids) > 2:
        out.append(_issue(
            "error", f"{speed_ids[2]}/speed_lines_limit",
            f"Dùng {len(speed_ids)} lần tia tốc độ ({', '.join(speed_ids)}) — tối đa 2 lần mỗi video (cú lật/punchline).",
        ))
    if len(flat_ids) > 2:
        out.append(_issue(
            "error", f"{flat_ids[2]}/flat_compare_limit",
            f"Dùng {len(flat_ids)} lần khung 2D phẳng so sánh ({', '.join(flat_ids)}) — tối đa 2 lần mỗi video.",
        ))
    return out


def lint(sb):
    if not isinstance(sb, dict):
        return []
    from . import niche, script_craft  # noqa: PLC0415
    return (lint_hook_clean(sb) + lint_takeaway(sb) + lint_shots(sb) + lint_continuity(sb) + lint_jargon(sb)
            + lint_one_line(sb) + lint_variety(sb) + lint_idle_extra(sb) + lint_illustration_match(sb)
            + lint_single_icon_on_void(sb) + lint_manifest_strict(sb) + lint_morph_cut(sb) + lint_flat_effects(sb)
            + niche.lint_niche_facts(sb) + script_craft.lint(sb))
