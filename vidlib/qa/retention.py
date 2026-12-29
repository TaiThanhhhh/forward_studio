"""Vòng 23 — kiểm "giữ chân người xem" cho Shorts/Reels/TikTok (chủ kênh không đọc QA → cổng tự chặn).

Ba nhóm, mỗi nhóm là một dòng QA (tiền tố nằm trong `qa.blocking` → đỏ chặn xuất bản):

1. **hook** (shot đầu): ≤ 16 từ, có khoảng trống tò mò (câu hỏi / đảo ngược "not…/isn't/actually/but" / con số cụ thể /
   "why/how/what happens"), không mở đầu chậm ("In this video", "Today we", "Hey guys", "Welcome", "Let's talk").
2. **kịch bản giữ chân**: không câu độn ("basically", "let's dive in", "without further ado", "it's important to note"…),
   không xin tương tác trong lời đọc ("like and subscribe", "smash that"…) — vừa phạt giữ chân vừa là rủi ro spam;
   câu ≤ 24 từ; có ít nhất một câu nối lại (re-hook) ở giữa video ("but", "here's the", "the weird part", "turns out",
   câu hỏi…); câu cuối là cú chốt ngắn (≤ 16 từ) hoặc nối về ý mở đầu (xem lại vòng lặp); thời lượng 20–75 s.
3. **diễn viên**: video có ≥ 4 shot người tả thực phải dùng ≥ 2 góc nhìn (nghiêng/chính diện/sau lưng); người chính
   không trùng y hệt (loài + trang phục) với video ngay trước — tránh "cùng một người đổi màu" giữa các ngày.

Trung thực: hook phải đúng với nội dung (không câu kéo sai sự thật) — phần đó do sổ dữ kiện (`facts.py`) và `policy.py`
(số trong tiêu đề phải được nói) đảm nhận; ở đây chỉ đo cấu trúc giữ chân.
"""
import os
import re

from ..common import PROJECTS, load_json
from ..plan import pace

SLOW_OPENERS = ("in this video", "today we", "today i", "hey guys", "hi guys", "welcome", "let's talk", "lets talk",
                "have you ever wondered", "so, ", "so today", "in today's")
CURIOSITY = re.compile(r"\?|\b(not|isn't|isnt|aren't|don't|doesn't|never|actually|but|instead|wrong|myth|why|how|what "
                       r"happens|secret|weird|surprising|really|probably|only|just|more than|less than|\w+er than|faster|"
                       r"slower|makes you|can make|kills?|wrecks?|destroys?|shrinks?|crush(es)?|lies|lying|steals?|"
                       r"one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|"
                       r"hundred|thousand|million|billion|percent)\b|\d", re.I)
FILLER = ("basically", "let's dive in", "lets dive in", "without further ado", "it's important to note", "as we all know",
          "in conclusion", "needless to say", "at the end of the day", "fun fact:", "to sum up", "to summarize",
          "in summary", "long story short", "so, in short", "all in all")       # kết bằng tóm tắt = câu độn
ENGAGE_BAIT = ("like and subscribe", "smash that", "hit the like", "hit subscribe", "subscribe for more",
               "comment below", "follow for more", "don't forget to like", "share this video")
REHOOK = re.compile(r"\?|\b(but|here's the|heres the|the weird part|the twist|turns out|wait|plot twist|the catch|"
                    r"so why|that's why|here's why|the real|surprisingly|yet)\b", re.I)
STOP = set("the a an of to in on and or is are was were it its you your for with that this as at by be from".split())


def _vo(shot):
    return (shot.get("vo") or "").strip()


def _words(s):
    return re.findall(r"[\w']+", s or "")


def english(sb):
    """Kiểm giữ chân viết cho kênh tiếng Anh — dự án tiếng Việt cũ (không render lại) không áp dụng."""
    lg = str(sb.get("language") or "").lower()
    if lg and not lg.startswith("en"):
        return False
    txt = " ".join(_vo(s) for s in sb.get("shots") or [])
    letters = [ch for ch in txt if ch.isalpha()]
    return not letters or sum(ord(ch) > 127 for ch in letters) / len(letters) < 0.03


ACTIVE_VERBS = re.compile(
    r"\b(runs?|running|sprints?|sprinting|jumps?|jumping|lifts?|lifting|crunch(?:es|ing)?|kicks?|kicking|"
    r"skates?|skating|slips?|slipping|falls?|falling|spins?|spinning|throws?|throwing|climbs?|climbing|"
    r"swims?|swimming|cycles?|cycling|squats?|squatting|curls?|curling|pushes?|pushing|pulls?|pulling)\b",
    re.I,
)


def hook_motion_check(sb):
    """Vòng 28 (WP-6 #2): chặn hook khi nhân vật 2D chỉ đứng/thở (`idle`/`stand`/`still`) mà lời có động từ vận động."""
    shots = sb.get("shots") or []
    if not shots:
        return ("không có shot", True)
    s0 = shots[0]
    vo0 = _vo(s0)
    m = ACTIVE_VERBS.search(vo0)
    if not m:
        return ("đạt", True)
    code = s0.get("code") or {}
    if code.get("scene") != "scene":
        return ("đạt", True)
    actors = ((code.get("params") or {}).get("actors") or [])
    rigs = [a for a in actors if isinstance(a, dict) and str(a.get("icon") or "").startswith("rig:")]
    if not rigs:
        return ("đạt", True)
    for a in rigs:
        parts = str(a.get("icon") or "").split(":")
        act0 = (a.get("action") or (parts[2] if len(parts) >= 3 else "idle")).lower()
        key_acts = {
            str(k.get("action") or "").lower()
            for k in (a.get("keys") or [])
            if isinstance(k, dict) and k.get("action")
        }
        all_acts = ({act0} | key_acts) - {""}
        if all_acts and all_acts <= STILL_ACTS:
            return (
                f"hook nói động từ vận động “{m.group(0)}” nhưng nhân vật '{a.get('id') or a.get('icon')}' chỉ "
                f"đứng/thở ({', '.join(sorted(all_acts))}) — đổi sang động tác khớp lời (run/crunch/skate/slip…)",
                False,
            )
    return ("đạt", True)


def hook_check(sb):
    shots = [s for s in (sb.get("shots") or []) if _vo(s)]
    if not shots:
        return ("không có lời đọc", None)
    first = _vo(shots[0])
    low = first.lower()
    n = len(_words(first))
    probs = []
    if any(low.startswith(o) for o in SLOW_OPENERS):
        probs.append("mở đầu chậm")
    if n > 16:
        probs.append(f"{n} từ (> 16)")
    if not CURIOSITY.search(first):
        probs.append("không có khoảng trống tò mò (câu hỏi/đảo ngược/con số)")
    hm_msg, hm_ok = hook_motion_check(sb)
    if hm_ok is False:
        probs.append(hm_msg)
    return (("; ".join(probs) + f" — “{first[:70]}”") if probs else f"đạt — “{first[:60]}”", not probs)


def script_check(sb, duration=None):
    shots = [s for s in (sb.get("shots") or []) if _vo(s)]
    if not shots:
        return ("không có lời đọc", None)
    vos = [_vo(s) for s in shots]
    full = " ".join(vos).lower()
    probs = []
    fill = [f for f in FILLER if f in full]
    if fill:
        probs.append("câu độn: " + ", ".join(fill[:3]))
    bait = [b for b in ENGAGE_BAIT if b in full]
    if bait:
        probs.append("xin tương tác trong lời đọc: " + ", ".join(bait[:2]))
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", " ".join(vos)) if x.strip()]
    long_s = [x for x in sents if len(_words(x)) > 24]
    if long_s:
        probs.append(f"{len(long_s)} câu > 24 từ (“{long_s[0][:40]}…”)")
    mid = vos[2:-1] if len(vos) > 4 else vos[1:-1]
    if len(vos) >= 5 and not any(REHOOK.search(v) for v in mid):
        probs.append("không có câu nối lại (re-hook) ở giữa video")
    last = vos[-1]
    first_kw = {w.lower() for w in _words(vos[0]) if w.lower() not in STOP and len(w) > 3}
    last_kw = {w.lower() for w in _words(last) if w.lower() not in STOP and len(w) > 3}
    is_fork_q = ("?" in last) and len(_words(last)) <= 12 and not any(b in last.lower() for b in ENGAGE_BAIT)
    if len(_words(last)) > 16 and not (first_kw & last_kw) and not is_fork_q:
        probs.append("câu kết dài và không nối về ý mở đầu")
    hi = max(75, pace.contract(sb)["max_sec"]) if pace.enabled(sb) else 75
    if duration is not None and not 20 <= float(duration) <= hi:
        probs.append(f"thời lượng {float(duration):.0f}s ngoài 20–{hi}s")
    return ("; ".join(probs) if probs else f"đạt ({len(sents)} câu)", not probs)


# ------------------------------------------------------------------ bìa ↔ hook
WEAK = {"not", "no", "yes", "same", "only", "more", "less", "real", "big", "too", "very", "all", "new", "one", "it's",
        "isn't", "don't", "vs", "this", "that", "here", "now", "still", "even", "ever", "make", "makes"}
NUM = re.compile(r"\d+(?:[.,]\d+)?")


def _variant_text(v):
    return " ".join(str(v.get(k) or "") for k in ("text", "number")).strip()


def _opening(sb):
    """Lời đọc + chữ trên hình của 2 shot có lời đầu tiên (2–3 giây đầu người xem nghe/thấy)."""
    shots = [s for s in (sb.get("shots") or []) if _vo(s)][:2]
    return " ".join([_vo(s) for s in shots] + [str(t.get("text") or "") for s in shots for t in s.get("text_fx") or []
                                               if isinstance(t, dict)] + [str(s.get("onscreen") or "") for s in shots])


def cover_hits(text, pool):
    """Từ nội dung / con số của chữ bìa có trong `pool` (số so cả dạng chữ: 80 ↔ eighty, 0.1 ↔ point one)."""
    from .. import lang, seo  # noqa: PLC0415
    low = pool.lower()
    stems = {seo._stem(w) for w in seo.words(pool)}
    hits = [w for w in seo.words(text) if w not in WEAK and not NUM.fullmatch(w) and seo._stem(w) in stems]
    for n in NUM.findall(text):
        forms = {n, n.replace(",", "")}
        try:
            w = lang.number_words(n)
            forms |= {w, w.removeprefix("zero ")}
        except (ValueError, IndexError):
            pass
        if any(re.search(r"(?<![\w.])" + re.escape(f.lower()) + r"(?![\w])", low) for f in forms if f):
            hits.append(n)
    return hits


def cover_pick(sb):
    """Biến thể làm bìa chính: biến thể ĐẦU TIÊN (theo thứ tự storyboard, T1 trước) có chữ khớp câu mở đầu → (biến thể,
    các từ khớp); không biến thể nào khớp → (biến thể đầu, [])."""
    vs = [v for v in ((sb.get("thumbnail") or {}).get("variants") or []) if isinstance(v, dict)]
    if not vs:
        return None, []
    pool = _opening(sb)
    for v in vs:
        h = cover_hits(_variant_text(v), pool) if _variant_text(v) else []
        if h:
            return v, h
    return vs[0], []


def cover_topic(sb):
    """Vòng 27: từ chủ đề bìa phải có = hashtag YouTube đầu tiên (không chung chung) xuất hiện trong tiêu đề — "Rain" cho
    "How Fast Raindrops Fall", "GPS", "Cats", "Hail". None nếu không hashtag nào nằm trong tiêu đề."""
    from ..seo import _cfg as seo_cfg  # noqa: PLC0415
    pub = sb.get("publish") or {}
    yt = pub.get("youtube_shorts") or {}
    title = str(sb.get("title") or (pub.get("titles") or [""])[0]).lower()
    generic = {str(g).lower() for g in (seo_cfg().get("title_hashtags") or {}).get("generic") or []}
    for tag in list(yt.get("hashtags") or []) + list(pub.get("hashtags") or []):
        tg = str(tag).lstrip("#").strip()
        if len(tg) >= 2 and tg.lower() not in generic and re.search(r"\b" + re.escape(tg.lower()), title):
            return tg
    return None


def cover_check(sb):
    """Bìa phải khớp câu mở đầu: người bấm vì bìa phải nghe/thấy đúng lời hứa đó trong 2–3 giây đầu (không câu kéo lệch
    nội dung). Đạt khi có biến thể mà một từ nội dung hoặc con số trên bìa có trong 2 câu đầu — biến thể đó làm bìa."""
    v, hits = cover_pick(sb)
    if v is None or not _variant_text(v):
        return ("không có chữ bìa", True)
    topic = cover_topic(sb)
    if topic and topic.lower() not in _variant_text(v).lower():
        return (f"chữ bìa “{_variant_text(v)}” thiếu từ chủ đề “{topic.upper()}” — người lướt ở cỡ bìa nhỏ phải biết video "
                f"nói về cái gì (vòng 27: harsh-viewer chấm bìa không có RAIN / GPS / CATS)", False)
    if hits:
        return (f"đạt — bìa {v.get('id')} “{_variant_text(v)}” ↔ mở đầu có: {', '.join(hits)}", True)
    first = next((_vo(s) for s in sb.get("shots") or [] if _vo(s)), "")
    return (f"không biến thể bìa nào có từ/số của 2 câu đầu (T1 “{_variant_text(v)}”) — sửa chữ bìa cho khớp lời hứa "
            f"của hook (“{first[:60]}”)", False)


def cover_image_check(sb, made):
    """Vòng 26: bìa chính phải có HÌNH (frame/clip/ảnh), không phải nền code dự phòng chỉ có chữ — ở lưới kênh và kết quả
    tìm kiếm, "600 MPH?" trên nền trống không cho biết video nói về gì. made = thumbs.make_all()[0]."""
    v, _ = cover_pick(sb)
    row = next((m for m in made or [] if v and m.get("id") == v.get("id")), None)
    if row is None:
        return ("chưa dựng bìa", None)
    src = str(row.get("bg_vertical") or "")
    if src == "code":
        return (f"bìa {row['id']} chỉ có chữ trên nền trống — đặt `thumbnail.variants[].frame` {{shot, u}} vào khoảnh khắc "
                "có vật chính rồi chạy lại `--from thumbnails`", False)
    return (f"đạt — bìa {row['id']} nền {src}", True)


# ------------------------------------------------------------------ diễn viên
def _humans(sb):
    """[(sid, loài, góc, trang phục)] cho mọi diễn viên rig người tả thực trong shot code."""
    from engines.html import rig2d  # noqa: PLC0415
    table = rig2d.table()
    out = []
    for s in sb.get("shots") or []:
        p = ((s.get("code") or {}).get("params") or {})
        for a in p.get("actors") or []:
            r = rig2d.parse(a.get("icon")) if isinstance(a.get("icon"), str) else None
            if not r or table.get(r["species"]) != "human":
                continue
            views = {a.get("view") or r.get("view") or "side"} | {k["view"] for k in a.get("keys") or [] if k.get("view")}
            out.append((s.get("id"), r["species"], views, a.get("outfit") or ""))
    return out


def main_cast(sb):
    """Người xuất hiện nhiều shot nhất: 'loài/trang phục' (None nếu video không có người)."""
    cnt = {}
    for _sid, sp, _v, outfit in _humans(sb):
        cnt[f"{sp}/{outfit}"] = cnt.get(f"{sp}/{outfit}", 0) + 1
    return max(cnt, key=cnt.get) if cnt else None


def _previous(slug):
    from .. import motionplan  # noqa: PLC0415
    me = motionplan.birth(slug) if slug else None
    best = None
    for s in os.listdir(PROJECTS) if os.path.isdir(PROJECTS) else []:
        if s == slug or s.startswith(("_", ".", "cmp-")):
            continue
        b = motionplan.birth(s)
        if b is None or (me is not None and b >= me):
            continue
        if best is None or b > best[0]:
            best = (b, s)
    return best[1] if best else None


def cast_check(sb, slug=None):
    hs = _humans(sb)
    if not hs:
        return ("không có người tả thực", True)
    shots = {}
    for sid, _sp, views, _o in hs:
        shots.setdefault(sid, set()).update(views)
    all_views = set().union(*shots.values())
    probs = []
    if len(shots) >= 4 and len(all_views) < 2:
        probs.append(f"{len(shots)} shot người đều một góc ({', '.join(sorted(all_views))}) — thêm góc chính diện/sau lưng")
    prev = _previous(slug) if slug else None
    if prev:
        psb = load_json(os.path.join(PROJECTS, prev, "storyboard.json"), {}) or {}
        mine, theirs = main_cast(sb), main_cast(psb)
        if mine and mine == theirs:
            probs.append(f"người chính trùng video trước ({prev}): {mine}")
    return ("; ".join(probs) if probs else f"đạt — {len(shots)} shot người, góc {', '.join(sorted(all_views))}", not probs)


# ------------------------------------------------------------------ vòng 27: đoạn chết (không có gì đổi trên hình)
DEAD_MAX = 3.5          # giây liền không có sự kiện hình nào (vật/nhãn/hạt/ánh sáng đổi) → người xem lướt
WALL_T = (4.5, 8.0)     # vách 5–7 s (analytics: người xem rời nhiều nhất quanh giây 6)
WALL_MAX = 2.0          # trong vách, khoảng trống dài nhất cho phép
_SKIP = {"camera", "time", "cues", "dof", "spine", "backdrop"}
_EVENT_SCENES = {"scene", "stage"}      # beat khác (counter, graph, process…) tự chuyển động suốt shot
STILL_ACTS = {"idle", "stand", "still", "sit", "pose", "rest"}


_NUM_WORDS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                 "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand "
                 "million billion and point percent".split())


def _norm_words(t):
    """Từ của lời đọc, bỏ thẻ [tông], dấu câu và mọi token số (TTS đọc "1912" thành chữ)."""
    ws = re.sub(r"[^a-z0-9]+", " ", re.sub(r"\[[^\]]*\]", " ", str(t or "").lower())).split()
    return [w for w in ws if not any(c.isdigit() for c in w) and w not in _NUM_WORDS]


def timeline_fresh(sb, slug):
    """Timeline còn khớp lời hiện tại? (vòng 2 tuần 27: sửa lời rồi chạy lại → linter đọc timeline CŨ, báo video > 45 s
    và "đoạn chết" theo độ dài shot cũ, chặn pipeline trước cả bước đọc lại giọng). So với toàn văn audio/vo_alignment."""
    ap = os.path.join(PROJECTS, slug, "audio", "vo_alignment.json")
    al = load_json(ap) if os.path.exists(ap) else None
    if not isinstance(al, dict) or not al.get("text"):
        return True
    said = _norm_words(al["text"])
    now = [w for s in sb.get("shots") or [] if isinstance(s, dict) for w in _norm_words(s.get("vo"))]
    return not now or said == now


def _shot_secs(sb, slug=None):
    """{sid: (t0, dur)} — ưu tiên work/timeline.json (độ dài thật theo VO), không có thì target_sec/gen_sec."""
    out = {}
    tp = os.path.join(PROJECTS, slug, "work", "timeline.json") if slug else ""
    tl = load_json(tp) if tp and os.path.exists(tp) and timeline_fresh(sb, slug) else None
    if isinstance(tl, dict) and tl.get("segments"):
        fps = float(tl.get("fps") or 30)
        for s in tl["segments"]:
            out[s["sid"]] = (s["start_f"] / fps, s["n"] / fps)
        return out
    t = 0.0
    for s in sb.get("shots") or []:
        d = float(s.get("target_sec") or s.get("gen_sec") or 0) or 4.0
        out[s["id"]] = (t, d)
        t += d
    return out


def _us(node, sid=None, take=False, acc=None):
    """Mọi mốc u (0…1) của sự kiện hình trong cây params (bỏ camera/thời gian/âm). Với take: chỉ khoá có shot == sid."""
    acc = [] if acc is None else acc
    if isinstance(node, dict):
        mine = (not take) or node.get("shot") == sid
        for k in ("u", "out", "from", "to", "at_u", "at", "start_at"):
            v = node.get(k)
            if mine and isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1 and \
                    (k != "from" and k != "to" or "shot" in node):
                acc.append(float(v))
            elif mine and k in ("at", "start_at") and isinstance(v, dict) and v.get("word"):
                acc.append(0.45)
        if take and mine and isinstance(node.get("word"), str) and "u" not in node:
            acc.append(0.45)
        for k, v in node.items():
            if k not in _SKIP:
                _us(v, sid, take, acc)
    elif isinstance(node, list):
        for v in node:
            _us(v, sid, take, acc)
    return acc


def story_film_on(sb):
    if "story_film" in sb:
        return bool(sb.get("story_film"))
    ms = load_json(os.path.join(os.path.dirname(PROJECTS), "brand", "motion_system.json"), {}) or {}
    return bool(ms.get("story_film"))


# vật tự chuyển động liên tục mỗi frame (tick)
CONT_TYPES = {"water_molecules", "traffic_ring", "freefall_pair", "wind_rider", "nerve_rig", "hill_run", "habit_path"}


def _continuous_us(p):
    """Vòng 2 tuần 27 (story_film): chuyển động LIÊN TỤC trong stage cũng là "hình đổi" — nhân vật đang chạy/đạp/uống/cù
    (card2d action ≠ đứng yên), vật `travel` đi qua cảnh, model chạy clip anim, vật tự động (tick), và đoạn nội suy giữa
    hai khoá có kênh số khác nhau (lớp nhiệt lan, đèn sáng dần…). Trước đây chỉ đếm mốc khoá → shot kể chuyện liền
    mạch bị coi là "đoạn chết" và tool chèn nhịp phồng-xẹp vô nghĩa (reviewer: "giựt giựt")."""
    out = []
    for pr in p.get("props") or []:
        if not isinstance(pr, dict) or pr.get("role") == "dressing":
            continue
        act = str(pr.get("action") or "").lower()
        anim = str(pr.get("anim") or "").lower()
        if (pr.get("type") == "card2d" and act and act not in STILL_ACTS) or pr.get("travel") \
                or (anim and anim not in ("idle", "none", "false")) or pr.get("type") in CONT_TYPES:
            out += [i / 10 for i in range(11)]
            continue
        keys = sorted((k for k in pr.get("keys") or [] if isinstance(k, dict) and isinstance(k.get("u"), (int, float))),
                      key=lambda k: k["u"])
        for a, b in zip(keys, keys[1:]):
            ch = [c for c, v in b.items() if c not in ("u", "ease") and a.get(c) is not None and v != a.get(c)
                  and (isinstance(v, (int, float)) or isinstance(v, list)) and not isinstance(v, bool)]
            if ch:
                n = max(1, int((b["u"] - a["u"]) * 10))
                out += [a["u"] + (b["u"] - a["u"]) * i / n for i in range(n + 1)]
    return out


def dead_air(sb, slug=None):
    """[(sid, t0_abs, t1_abs, trong_vách)] — các khoảng không có sự kiện hình, chỉ cho shot dàn cảnh (html `scene`,
    three.js `stage`): máy chỉ bám theo vật (`follow`) không tính là sự kiện — vật nằm giữa khung đứng yên trên màn."""
    secs, out = _shot_secs(sb, slug), []
    takes = sb.get("takes") or {}
    for s in sb.get("shots") or []:
        code = s.get("code") or {}
        if str(s.get("mode") or "") != "code" or code.get("scene") not in _EVENT_SCENES or s["id"] not in secs:
            continue
        p = code.get("params") or {}
        take = p.get("take") if isinstance(p.get("take"), str) else None
        us = _us(takes.get(take) or {}, s["id"], True) if take else _us(p)
        for a in ([] if take else p.get("actors") or []):     # rig đang làm động tác = chuyển động liên tục tới `freeze`
            act = str(a.get("icon") or "").split(":")
            if len(act) == 3 and act[0] == "rig" and act[2] not in STILL_ACTS:
                end = float(a["freeze"]) if isinstance(a.get("freeze"), (int, float)) and a["freeze"] > 0 else 1.0
                us += [i / 10 for i in range(int(end * 10) + 1)]
        if story_film_on(sb) and not take:
            us += _continuous_us(p)
        t0, d = secs[s["id"]]
        marks = sorted({0.0, 1.0} | {round(u, 4) for u in us})
        for a, b in zip(marks, marks[1:]):
            g0, g1 = t0 + a * d, t0 + b * d
            wall = max(0.0, min(g1, WALL_T[1]) - max(g0, WALL_T[0]))
            if g1 - g0 > DEAD_MAX or wall > WALL_MAX:
                out.append((s["id"], round(g0, 1), round(g1, 1), wall > WALL_MAX))
    return out


def dead_air_check(sb, slug=None):
    gaps = dead_air(sb, slug)
    if not gaps:
        return ("đạt — mọi shot dàn cảnh đổi hình ít nhất mỗi 3.5 s, vách 5–7 s ≤ 2 s trống", True)
    txt = "; ".join(f"{sid} {a:.1f}–{b:.1f}s{' (vách 5–7 s)' if w else ''}" for sid, a, b, w in gaps[:4])
    return (f"{len(gaps)} đoạn không có gì đổi trên hình: {txt} — thêm khoá vật/nhãn/hạt (máy bám vật không tính)", False)


def long_gate_check(sb, slug=None, duration=None):
    """Vòng 28 (WP-5a): cổng đỏ cho video > 45 s (dữ liệu kênh 30–33 s dẫn đầu → > 45 s là ngoại lệ có lý do).
    Chỉ qua khi: length_profile='long' + có lý do (long_reason) + mỗi đoạn ≤ 5 s có đổi hình + re-hook mỗi ~15 s."""
    secs = _shot_secs(sb, slug)
    total = float(duration) if duration is not None else sum(d for _, d in secs.values())
    if total <= 45.0:
        return (f"không áp dụng ({total:.1f}s ≤ 45s)", True)
    probs = []
    free = "long" if pace.enabled(sb) else ""  # độ dài theo kịch bản (D-050): chỉ cần nêu lý do
    lp = str(sb.get("length_profile") or sb.get("duration_profile") or free).strip().lower()
    if lp not in ("long", "deep"):
        probs.append("thời lượng > 45s nhưng chưa khai báo `length_profile: \"long\"`")
    reason = str(sb.get("long_reason") or sb.get("length_reason") or "").strip()
    if len(reason) < 10:
        probs.append("thiếu `long_reason` giải thích vì sao cần > 45s (cơ chế ≥ 4 bước)")
    shots = sb.get("shots") or []
    takes = sb.get("takes") or {}
    # Kiểm đổi hình mỗi ≤ 5 s: shot dài > 5.2 s phải có keyframe/đổi trạng thái bên trong
    long_static = []
    for s in shots:
        sid = s.get("id", "?")
        if sid not in secs:
            continue
        _t0, d = secs[sid]
        if d > 5.2:
            p = (s.get("code") or {}).get("params") or {}
            take = p.get("take") if isinstance(p.get("take"), str) else None
            us = _us(takes.get(take) or {}, sid, True) if take else _us(p)
            if not any(0.15 < u < 0.85 for u in us):
                long_static.append(f"{sid} ({d:.1f}s)")
    if long_static:
        probs.append(f"shot > 5s không có thay đổi hình giữa cảnh: {', '.join(long_static[:3])}")
    # Kiểm re-hook mỗi ~15 s (cửa sổ 10–23 s, 25–39 s, và 40–54 s nếu total ≥ 52 s)
    windows = [(10.0, 23.0), (25.0, 39.0)]
    if total >= 52.0:
        windows.append((40.0, 54.0))
    miss_win = []
    asks = {m.get("shot") for m in (sb.get("question_arc") or {}).get("micro") or []}  # mở câu hỏi mới = re-hook
    for w0, w1 in windows:
        if w0 >= total - 4.0:
            continue
        has_rh = False
        for s in shots:
            sid = s.get("id")
            if sid not in secs:
                continue
            t0, d = secs[sid]
            mid = t0 + d * 0.5
            if w0 <= mid <= w1 and (REHOOK.search(_vo(s)) or sid in asks or "rehook" in (s.get("beat"), s.get("story_beat"))
                                    or s.get("beat") == "twist"):
                has_rh = True
                break
        if not has_rh:
            miss_win.append(f"{int(w0)}–{int(w1)}s")
    if miss_win:
        probs.append(f"thiếu re-hook ở cửa sổ {', '.join(miss_win)} (yêu cầu mỗi ~15 s)")
    return ("; ".join(probs) if probs else f"đạt ({total:.1f}s, profile {lp}, đủ re-hook ~15s)", not probs)


def checks(sb, slug=None, duration=None):
    """Dòng QA cho pipeline (nhãn bắt đầu bằng tiền tố chặn trong qa.blocking)."""
    if not english(sb):
        return {"hook 2 giây đầu (khoảng trống tò mò)": ("không áp dụng (kịch bản không phải tiếng Anh)", True)}
    return {"hook 2 giây đầu (khoảng trống tò mò)": hook_check(sb),
            "hook ↔ bìa (chữ bìa có trong 2 câu đầu)": cover_check(sb),
            "kịch bản giữ chân (độn/xin tương tác/re-hook/kết)": script_check(sb, duration),
            "kịch bản giữ chân — cổng video dài (> 45s)": long_gate_check(sb, slug, duration),
            "diễn viên đa dạng (góc nhìn, không lặp người chính)": cast_check(sb, slug),
            "đoạn chết (hình không đổi > 3.5 s / vách 5–7 s)": dead_air_check(sb, slug)}


HAND_WORDS = re.compile(r"(^|[_\-\s])(hand|hands|finger|fingers|palm|fist)s?($|[_\-\s\d])", re.I)


def drawn_hands(sb):
    """Vòng 27: bàn tay tự vẽ bằng `parts` trong storyboard đếm sai ngón (ai-hands r3: tay "chuẩn" 6 ngón ở 4 shot).
    → [(sid, actor id)] để linter nhắc dùng icon `hand` (+ `args.fingers`, `args.mark_extra`)."""
    out = []
    for s in sb.get("shots") or []:
        for a in ((s.get("code") or {}).get("params") or {}).get("actors") or []:
            if isinstance(a.get("icon"), dict) and a["icon"].get("parts") and \
                    (HAND_WORDS.search(str(a.get("id") or "")) or HAND_WORDS.search(str(a.get("name") or ""))
                     or sum(1 for p in a["icon"]["parts"]
                            if p.get("k") == "rect" and p.get("h", 0) > 2.5 * p.get("w", 1)) >= 4):
                out.append((s["id"], a.get("id")))
    return out


def lint(sb, slug=None):
    """Cho linter trước khi render (tiếng Việt, cùng nội dung với QA): [{level, where, msg}]."""
    out = [{"level": "warn", "where": sid, "msg": f"diễn viên '{aid}' là bàn tay tự vẽ bằng parts — dùng icon \"hand\" "
            "(args.fingers = số ngón trừ ngón cái, mặc định 4; args.mark_extra = tô ngón thừa) để đếm ngón luôn đúng"}
           for sid, aid in drawn_hands(sb)]
    for label, (val, ok) in checks(sb, slug).items():
        if ok is False:
            out.append({"level": "error", "where": "retention", "msg": f"{label}: {val}"})
    return out
