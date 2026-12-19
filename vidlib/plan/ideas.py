"""Stage `idea`: 10 ý tưởng theo format của cartoon-short-kit (title, hook nghịch lý, twist, khoảnh khắc thị giác,
nhãn True / Disputed / Hypothetical), người dùng chọn → pipeline chạy tiếp. --auto-pick: chọn ý tưởng điểm cao nhất.

  python studio.py ideas "<chủ đề>"                → ideas/<slug>/brief.md, dừng need_ideas (LLM viết ideas.json)
  python studio.py ideas <slug>                    → in bảng, dừng pick_idea
  python studio.py ideas <slug> --pick 3[,7]       → tạo dự án cho ý tưởng 3 (và 7) rồi chạy /video
  python studio.py ideas <slug> --auto-pick        → chọn theo điểm + cân vai trò search/viral và chủ đề lõi
                                                     (channel.json → identity) + từ khoá có thật (gợi ý YouTube)

Vai trò (vòng 24): "search" = câu người ta gõ tìm đều đặn (`search_phrase`, tool kiểm bằng gợi ý tìm kiếm YouTube —
vidlib/keywords.py) · "viral" = giải trí, lan bằng chia sẻ. Một tháng cần cả hai (identity.search_share).
"""
import datetime
import os
import re

from .. import identity, lang, narratives, styles
from ..common import PROJECTS, PROMPTS_DIR, ROOT, StudioError, channel, load_json, save_json, slugify

IDEAS_DIR = os.path.join(ROOT, "ideas")
TRUTH = ("True", "Disputed", "Hypothetical")
ROLES = ("search", "viral")
EXIT = {"need_ideas": 5, "pick_idea": 6}


def batch_dir(arg):
    p = os.path.join(IDEAS_DIR, arg)
    if os.path.isdir(p):
        return p, arg, False
    s = slugify(arg)
    return os.path.join(IDEAS_DIR, s), arg, not os.path.isdir(os.path.join(IDEAS_DIR, s))


def brief(theme):
    cfg = channel()
    with open(os.path.join(PROMPTS_DIR, "ideas_brief.md"), encoding="utf-8") as f:
        tpl = f.read()
    rec = [slug for _, slug, _ in styles.history()[:8]]
    unis = "\n".join(f"- {k}) {n}: {desc}" for k, (n, desc) in cfg["universes"].items() if k in cfg["universe"])
    vals = {"channel_name": cfg["name"], "format_label": cfg["format_label"], "language_name": "English"
            if lang.language().startswith("en") else lang.language(), "locale": lang.locale(), "theme": theme,
            "min_sec": cfg["duration"]["min_sec"], "max_sec": cfg["duration"]["max_sec"], "universes": unis,
            "recent": ", ".join(rec) or "—", "identity_block": identity.block(), "performance_block": _performance(),
            "narratives": "\n".join(f"  - `{k}` — {v['shape']}" for k, v in narratives.config()["narratives"].items())}
    text = re.sub(r"\{(\w+)\}", lambda m: str(vals.get(m.group(1), m.group(0))), tpl)
    return text.replace("{{", "{").replace("}}", "}")


def _performance():
    from .. import analytics  # noqa: PLC0415 — bài học từ báo cáo YouTube Analytics gần nhất (rỗng nếu chưa có)
    return analytics.brief_block()


QUESTION_ARC_KEYS = ("question", "answer", "wrong_guess")


def question_arc_errors(it):
    """Kiểm 3 trường bắt buộc (question, answer, wrong_guess) cho một ý tưởng mới."""
    return [f"thiếu '{k}'" for k in QUESTION_ARC_KEYS if not str((it or {}).get(k) or "").strip()]


def filter_question_arc(ideas_list):
    """Giữ các ý tưởng đủ (question, answer, wrong_guess), trả về (hợp_lệ, bị_loại)."""
    kept, dropped = [], []
    for it in ideas_list or []:
        errs = question_arc_errors(it)
        if errs:
            dropped.append((it, errs))
        else:
            kept.append(it)
    return kept, dropped


def validate(data, require_question_arc=False):
    errs = []
    ideas = data.get("ideas") or []
    if len(ideas) != 10:
        errs.append(f"cần đúng 10 ý tưởng (có {len(ideas)}).")
    any_qa = require_question_arc or any(
        any(k in (it or {}) for k in QUESTION_ARC_KEYS) for it in ideas
    )
    for k, it in enumerate(ideas, 1):
        for key in ("title", "hook", "twist", "visual", "truth"):
            if not it.get(key):
                errs.append(f"#{k}: thiếu '{key}'.")
        if any_qa:
            for e in question_arc_errors(it):
                errs.append(f"#{k}: {e} (bắt buộc cho vòng câu hỏi).")
        if it.get("truth") not in TRUTH:
            errs.append(f"#{k}: truth phải là {' / '.join(TRUTH)}.")
        if it.get("hook", "").rstrip().endswith("?"):
            errs.append(f"#{k}: hook phải là nghịch lý nói như sự thật, không phải câu hỏi.")
        n = len((it.get("title") or "").split())
        if n and not 4 <= n <= 9:
            errs.append(f"#{k}: title {n} từ (nên 5–8).")
        role = it.get("role")
        if role is not None and role not in ROLES:                 # lô cũ (trước vòng 24) không có role → vẫn hợp lệ
            errs.append(f"#{k}: role phải là search | viral.")
        if role == "search" and len(str(it.get("search_phrase") or "").split()) < 3:
            errs.append(f"#{k}: ý tưởng vai trò search cần search_phrase ≥ 3 từ (đúng cụm người ta gõ).")
        if it.get("series") and not identity.series(it["series"]):
            errs.append(f"#{k}: series '{it['series']}' không có trong channel.json → identity.series.")
    return errs


def annotate(ideas, log=print):
    """Kiểm `search_phrase` bằng gợi ý tìm kiếm YouTube (một lần, ghi vào ý tưởng): search_seen True/False/None."""
    from .. import keywords  # noqa: PLC0415
    changed = False
    for it in ideas:
        ph = str(it.get("search_phrase") or "").strip()
        if not ph or "search_seen" in it:
            continue
        d = keywords.demand(ph)
        it["search_seen"], it["search_match"] = d["seen"], d["match"]
        changed = True
    if changed:
        n = sum(1 for it in ideas if it.get("search_seen") is True)
        m = sum(1 for it in ideas if it.get("search_phrase"))
        log(f"  · từ khoá: {n}/{m} cụm search có trong gợi ý tìm kiếm YouTube")
    return changed


def recent(n=5):
    """Vai trò + universe của n dự án gần nhất (đọc idea.json; dự án cũ không có → bỏ qua)."""
    from .. import motionplan  # noqa: PLC0415
    out = []
    for s in sorted(motionplan.projects(), key=lambda x: motionplan.birth(x) or 0, reverse=True)[:n]:
        it = load_json(os.path.join(PROJECTS, s, "idea.json"), {}) or {}
        out.append({"slug": s, "role": it.get("role"), "universe": it.get("universe")})
    return out


def table(ideas):
    rows = []
    for k, it in enumerate(ideas, 1):
        vis = it["visual"] if isinstance(it["visual"], str) else " / ".join(it["visual"])
        shape = f" · {it['narrative']}" if it.get("narrative") else ""
        if it.get("role"):
            seen = {True: " ✓ có người gõ", False: " ⚠ chưa thấy trong gợi ý"}.get(it.get("search_seen"), "")
            shape += f" · {it['role']}{seen}" + (f" · {it['series']}" if it.get("series") else "")
        rows.append(f"  {k:>2}. [{it.get('score', '?')}] {it['title']}  ({it['truth']}{shape})\n"
                    f"      hook : {it['hook']}\n      twist: {it['twist']}\n      hình : {vis}")
    return "\n".join(rows)


def _date_peg_within_days(date_peg, days=21, today=None):
    """True nếu `date_peg` chứa ngày YYYY-MM-DD nằm trong [today, today + days]."""
    raw = str(date_peg or "").strip()
    if not raw:
        return False
    ref = today or datetime.date.today()
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", raw)
    if not m:
        return False
    try:
        target = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return False
    delta = (target - ref).days
    return 0 <= delta <= int(days)


def pick_score(it, hist=(), today=None):
    """Điểm chọn = score của AI + cân lịch đăng + thưởng chi tiết bị bỏ qua (+1.0) & date_peg trong 21 ngày (+0.5)."""
    sc = float(it.get("score") or 0)
    roles = [h["role"] for h in hist if h.get("role")]
    if it.get("role") in ROLES and roles:
        share = sum(r == "search" for r in roles) / len(roles)
        need = "search" if share < identity.search_share() else "viral"
        sc += 1.5 if it["role"] == need else 0
    if it.get("role") == "search":
        sc += {True: 0.5, False: -2.0}.get(it.get("search_seen"), 0.0)
    ln = identity.lane(it.get("universe"))
    seen = [h["universe"] for h in hist if h.get("universe")]
    if ln and seen:
        share = sum(1 for u in seen if u in ln) / len(seen)
        target = identity.mix()[ln]
        if share > target + 0.2:
            sc -= 1.5
        elif share < target - 0.2:
            sc += 1.0
    if str(it.get("noticed_detail") or "").strip():
        sc += 1.0
    if _date_peg_within_days(it.get("date_peg"), days=21, today=today):
        sc += 0.5
    return sc


def best(ideas, hist=None):
    order = {t: i for i, t in enumerate(TRUTH)}
    hist = recent() if hist is None else hist
    return max(range(len(ideas)), key=lambda i: (pick_score(ideas[i], hist), -order.get(ideas[i].get("truth"), 9)))


def make_project(it):
    slug = slugify(it["title"])
    proj = os.path.join(PROJECTS, slug)
    os.makedirs(proj, exist_ok=True)
    ip = os.path.join(proj, "idea.txt")
    if not os.path.exists(ip):
        with open(ip, "w", encoding="utf-8", newline="\n") as f:
            f.write(it["title"] + "\n")
    save_json(os.path.join(proj, "idea.json"), it)
    return slug


def run(arg, pick=None, auto_pick=False, log=print, run_video=None):
    d, theme, new = batch_dir(arg)
    os.makedirs(d, exist_ok=True)
    jp = os.path.join(d, "ideas.json")
    if not os.path.exists(jp):
        bp = os.path.join(d, "brief.md")
        with open(bp, "w", encoding="utf-8", newline="\n") as f:
            f.write(brief(theme))
        log(f"Chưa có ideas.json. Brief: {os.path.relpath(bp, ROOT)} → viết {os.path.relpath(jp, ROOT)} rồi chạy lại.")
        log(f"::stage=need_ideas project={d}")
        return EXIT["need_ideas"]
    data = load_json(jp)
    errs = validate(data)
    if errs:
        raise StudioError("ideas.json còn lỗi:\n  ✖ " + "\n  ✖ ".join(errs))
    ideas = data["ideas"]
    if annotate(ideas, log=log):                         # kết quả tra gợi ý YouTube lưu lại cho lần sau
        save_json(jp, {**data, "ideas": ideas})
    log(f"10 ý tưởng — {data.get('theme', theme)}\n" + table(ideas))
    picks = []
    if pick:
        picks = [int(x) - 1 for x in str(pick).split(",") if x.strip()]
        if any(not 0 <= i < len(ideas) for i in picks):
            raise StudioError(f"--pick phải trong 1–{len(ideas)}.")
    elif auto_pick:
        picks = [best(ideas)]
        it = ideas[picks[0]]
        log(f"  → --auto-pick chọn #{picks[0] + 1}: {it['title']} (điểm {it.get('score')}"
            + (f", vai trò {it['role']}" if it.get("role") else "") + ")")
    if not picks:
        log("Chọn: python studio.py ideas " + os.path.basename(d) + " --pick <số>[,<số>]   (hoặc --auto-pick)")
        log(f"::stage=pick_idea project={d}")
        return EXIT["pick_idea"]
    rc = 0
    for i in picks:
        slug = make_project(ideas[i])
        save_json(jp, {**data, "picked": sorted(set((data.get("picked") or []) + [i + 1]))})
        log(f"▶ dự án {slug}")
        if run_video:
            rc = run_video([slug])
    return rc


# ------------------------------------------------------------------ Spec 5.2: sequel & remake
def make_sequel(parent_slug, topic=None):
    """Tạo dự án phần 2 kế thừa style, voice, narrative từ dự án gốc và ghi parent_slug."""
    from ..common import PROJECTS, StudioError, load_json, save_json, save_text, slugify

    parent_dir = os.path.join(PROJECTS, parent_slug)
    if not os.path.isdir(parent_dir):
        raise StudioError(f"Không tìm thấy dự án gốc '{parent_slug}'.")
    p_sb = load_json(os.path.join(parent_dir, "storyboard.json"), {})
    p_plan = load_json(os.path.join(parent_dir, "plan.json"), {})
    base_topic = topic or f"{p_sb.get('topic') or parent_slug} — Part 2"
    slug = slugify(base_topic)
    proj = os.path.join(PROJECTS, slug)
    os.makedirs(proj, exist_ok=True)
    save_text(os.path.join(proj, "idea.txt"), base_topic + "\n")
    plan = {
        "parent_slug": parent_slug,
        "kind": "sequel",
        "style": p_sb.get("style_resolved") or p_sb.get("style") or p_plan.get("style") or "cinema3d-night",
        "voice": p_sb.get("voice_resolved") or p_sb.get("voice") or p_plan.get("voice") or "auto",
        "narrative": p_sb.get("narrative") or p_plan.get("narrative") or "auto",
    }
    save_json(os.path.join(proj, "plan.json"), plan)
    return proj, plan


def make_remake(parent_slug):
    """Sao chép storyboard gốc, giữ thân bài, đánh dấu viết lại hook 0–2s và rút về profile short (~30s)."""
    from ..common import PROJECTS, StudioError, load_json, save_json, save_text, slugify

    parent_dir = os.path.join(PROJECTS, parent_slug)
    sb_path = os.path.join(parent_dir, "storyboard.json")
    if not os.path.exists(sb_path):
        raise StudioError(f"Dự án gốc '{parent_slug}' chưa có storyboard.json.")
    sb = load_json(sb_path, {})
    slug = slugify(f"{parent_slug}-remake")
    proj = os.path.join(PROJECTS, slug)
    os.makedirs(proj, exist_ok=True)
    sb["parent_slug"] = parent_slug
    sb["kind"] = "remake"
    sb["duration_profile"] = "short"
    if sb.get("shots"):
        sb["shots"][0]["remake_hook_todo"] = "Rewrite 0-2s hook: start mid-action, <= 6-word hook text >= 2s, SFX <= 0.5s"
    save_text(os.path.join(proj, "idea.txt"), (sb.get("topic") or slug) + "\n")
    save_json(os.path.join(proj, "storyboard.json"), sb)
    return proj, sb
