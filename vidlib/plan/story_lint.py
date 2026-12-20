"""Vòng 2 tuần 27 (story_film, S2/S3/S7): cổng kịch bản–dàn cảnh chặn TRƯỚC khi render.

Mỗi luật ứng với một ý review của chủ kênh (17/12/2026, docs/WEEK27_ROUND2_STORY_FILM_MASTER_PROMPT.md):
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
        if EVIDENCE_RE.search(vo) and not any(is_human(p) for p in props):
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
        return (eng, str(place), str(main.get("icon"))[:24], round(float(main.get("size") or 0) / 120), icons, cam)
    props = _props(sh)
    cam = P.get("camera")
    camk = None
    if isinstance(cam, dict):
        camk = (cam.get("move"), cam.get("of"), round(float(cam.get("dist") or 0), 1),
                round(float(cam.get("azim") or 0) / 15),
                round(float(cam.get("elev") or 0) / 10), cam.get("organ"))
    main = next((p for p in props if p.get("role") == "hero"), props[0] if props else {})
    return (eng, str(place), str(main.get("type")), str(main.get("id")), camk)


def lint_variety(sb):
    out, prev = [], None
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        s0 = _sig(sh)
        if prev is not None and s0 == prev[1]:
            out.append(_issue("error", f"{sh.get('id', '?')}/shot_variety",
                              f"Hình giống hệt shot {prev[0]} (cùng bối cảnh, vật chính, khung máy) — câu mới phải là cảnh "
                              "mới: đổi cỡ cảnh (toàn/trung/cận), góc máy, hoặc vật đang nói."))
        prev = (sh.get("id"), s0)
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
                act = str(pr.get("action") or "idle").lower()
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


def lint(sb):
    if not isinstance(sb, dict):
        return []
    return (lint_hook_clean(sb) + lint_takeaway(sb) + lint_shots(sb) + lint_continuity(sb) + lint_jargon(sb)
            + lint_one_line(sb) + lint_variety(sb) + lint_idle_extra(sb))
