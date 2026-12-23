"""Stage `script/storyboard`: sinh brief cho LLM (Claude Code / API / dán tay) để viết storyboard.json."""
import json
import os
import re

from ..common import PROMPTS_DIR, StudioError, brand, channel, flow_models


LANG_NAMES = {"en": "English", "vi": "Vietnamese"}


def engine_help(compact=False, include_experimental=True):
    """Beat của engine html/manim (vòng 7) — mô tả lấy từ PARAMS của từng engine, không viết tay ở đây.
    compact=True (K3): chỉ nhúng tên beat + dẫn tới prompts/reference/html_icons.md để tiết kiệm token.
    """
    from engines import html, manim  # noqa: PLC0415

    from .. import textstyle  # noqa: PLC0415
    by = {}
    for sid in textstyle.list_styles():
        e = textstyle.load_style(sid).get("code_engine")
        if e in ("html", "manim"):
            by.setdefault(e, []).append(sid)
    if compact:
        groups = ", ".join(f"{g} ({len(items)})" for g, items in html.icon_groups().items())
        out = [
            '**Motion-graphics (`html`):** `"mode": "code", "code": {"scene": "<beat>", "params": {...}}`. '
            f'Icon groups ({groups}) — search via `studio.py assets search "<term>" --svg` or '
            '`prompts/reference/html_icons.md`, or compose `{"parts": [...]}`. '
            "Roles: hot | cold | accent | ink | dim." + _user_assets_help(),
            "Engine `html` beats: " + ", ".join(f"`{b}`" for b in html.BEATS) + ".",
            "Html `layout` variants (omit for auto-rotation): " + " · ".join(
                f"`{b}`: {'|'.join(opts)}" for b, opts in html.LAYOUTS.items()
            ) + ".",
        ]
        if include_experimental:
            m_beats = ", ".join(f"`{b}`" for b in manim.BEATS)
            out.append(f"Experimental engines (only when requested): `manim` ({m_beats}).")
        out.append(mix_help(compact=True))
        out.append(cinema_help(compact=True))
        return "\n\n".join(out).replace("{{", "{").replace("}}", "}")

    out = ["**Motion-graphics engines (no Flow clip, no JavaScript).** Styles built in code use them: write "
           '`"mode": "code", "code": {{"scene": "<beat>", "params": {{...}}}}` for EVERY shot. Every beat also accepts '
           "`kicker`, `title`. **Icons** (`icon` fields) draw THIS video's objects in the style's palette. Name one "
           "(grouped by the channel's topic areas):\n"
           + "\n".join(f"  - {g}: {', '.join(items)}" for g, items in html.icon_groups().items())
           + "\n  Plain words map to the nearest icon (\"marathon\" → runner, \"bench press\" → barbell, \"pull request\" → "
           "branch, \"titanic\" → ship). Nothing close? Compose it: "
           "`\"icon\": {{\"parts\": [{{\"k\": \"circle\", \"x\": 0, \"y\": 0, \"r\": 0.6, \"role\": \"hot\"}}, "
           "{{\"k\": \"rect\", \"x\": -0.5, \"y\": 0.4, \"w\": 1, \"h\": 0.3, \"rad\": 0.1, \"role\": \"ink\"}}]}}` "
           "(k: circle|rect|poly{{pts}}|line{{pts}}|arc{{r,a0,a1}}; coordinates -1..1, y down). An unknown icon name is an "
           "error. `role` is hot | cold | accent | ink | dim. All on-screen strings must be short natural English."
           + _user_assets_help()]
    for name, mod in (("html", html), ("manim", manim)):
        beats = " · ".join(
            f"`{b}` — {mod.PARAMS[b][1]}" if b in mod.PARAMS else f"`{b}`"
            for b in mod.BEATS
        )
        out.append(f"Engine `{name}` (styles: {', '.join(by.get(name, [])) or '—'}): {beats}")
    lh = getattr(html, "LAYOUT_HELP", None) or {}        # mô tả bố cục (engines/html, nếu có) — không viết tay ở đây
    layouts = " · ".join(f"`{b}`: " + " | ".join(f"{o} ({lh[b][o]})" if (lh.get(b) or {}).get(o) else o for o in opts)
                         for b, opts in html.LAYOUTS.items())
    out.append("Html beat `layout` variants (omit `layout` and the tool picks one that fits the data and was not used in "
               f"this video or the channel's last videos; or pick one): {layouts}.")
    out.append('A beat the style engine lacks falls back to `html`. Force an engine with `"engine": "three|html|manim"`.')
    out.append(mix_help())
    out.append(cinema_help())
    return "\n\n".join(out).replace("{{", "{").replace("}}", "}")


def _user_assets_help():
    """Tài sản người dùng đang có (assets/user/svg|lottie|rive) — LLM chỉ được gọi đúng các tên này."""
    from .. import userassets  # noqa: PLC0415

    have = {k: userassets.names(k) for k in userassets.KINDS}
    txt = ("\n  **User assets** (licensed files the owner imported; use them when they fit the idea): "
           "SVG icons → `\"icon\": \"svg:<name>\"` anywhere an icon goes (and `stage` prop `\"type\": \"svg:<name>\"` = "
           "extruded 3D); `scene` actor `\"lottie\": \"<name>\"` (colors: palette | <role> | keep) or "
           "`\"rive\": \"<name>\"` "
           "(animation | state_machine) = a ready-made animation playing in place of an icon (speed, loop, start s).")
    listing = "; ".join(f"{k}: {', '.join(v)}" for k, v in have.items() if v)
    return txt + (f" Available now — {listing}." if listing else " None imported yet: do not invent names.")


def mix_help(compact=False):
    """Đoạn "trộn engine trong một video" — danh sách cảnh lấy từ engine thật (không viết tay tên cảnh)."""
    from engines import html  # noqa: PLC0415

    from .. import codeshot, motionplan  # noqa: PLC0415
    c = motionplan.cfg()
    three = [s for s in codeshot.scenes("three") if s not in ("charsheet", "outro")]
    mech = [b for b in html.BEATS if b in set(c["mechanism_scenes"]) and b != "scene"]
    generic = [b for b in html.BEATS if b in set(c["generic_beats"])]
    data = [b for b in ("graph", "scale") if b in html.BEATS]
    lines = [
        "**MOTION MIX — mechanism first, numbers second** "
        "(primary engines: `three` + `html`; consecutive html shots fly as one camera):",
        "  - Ask *what physically happens?* and SHOW it: "
        f"html `scene` or mechanism beats ({', '.join(f'`{b}`' for b in mech)}).",
        f"  - Physical action, bodies, animals, objects in space → engine `three`: {', '.join(f'`{s}`' for s in three)}.",
        f"  - A number ALONE gets a card ({', '.join(f'`{b}`' for b in generic)}) "
        f"≤ {float(c['generic_max_share']):.0%} of shots; "
        f"curves/ladders: {', '.join(f'`{b}`' for b in data)}; ≥ {c['min_mechanism_shots']} mechanism shots.",
    ]
    if compact:
        lines.append(
            "  - Visual budget: 1 shot = 1 beat (≤ 3 actors in `scene`, ≤ 5 framed props in `stage`); "
            "subjects in Zone B (`y: 390–1240`), captions in Zone C (`y: 1340–1460`). "
            "Cinema 2D beats: `dossier`, `xray_cutaway`, `hero_stat`; persistent `story_hud` in Zone A; "
            "3D `frame.preset`: `ecu_macro|low_hero|tracking_low|over_shoulder|dolly_zoom`."
        )
        return "\n".join(lines)
    from engines import manim  # noqa: PLC0415
    if manim.available():
        lines.append("  - Forces, equations, plotted functions → engine `manim` (`\"engine\": \"manim\"`): "
                     "`vectors`, `equation`, `graph`.")
    lines.append(f"  - At least {c['min_mechanism_shots']} shots show a mechanism. Change engine at a beat change "
                 "(setup → escalate → payoff), not every shot. `scale` and `outro` exist in both three and html: html "
                 "`scale` needs `items[]`.")
    lines.append(
        "\n**VISUAL BUDGET & STORYTELLING RULES (LESS IS MORE — Vox / Fern / Johnny Harris standard):**\n"
        "  - **1 Shot = 1 Single Visual Beat**: at most 1 Hero subject + 1 interacting mechanism (≤ 3 prominent actors "
        "in `scene`, ≤ 5 framed props in `stage`). If a sentence explains two mechanisms, split into 2 consecutive shots.\n"
        "  - **Show, Don't Type (Visual-First)**: Auto-captions (`studio_clean`, Zone C `y: 1340–1460`) already carry the "
        "spoken narration. Do NOT repeat the VO on screen. Keep on-screen text to at most 1 short anchor (≤ 4 words or "
        "one number + unit like `41.2°C`, `157 BPM`), and omit redundant `kicker`/`title`/`sub` on action shots.\n"
        "  - **Context Coherence & Grounded Physics**: every prop must physically belong in its environment. Never paste "
        "a giant floating thermometer or floating lungs onto an outdoor running track. Show overheating/strain directly "
        "on the actor via `heat: 0..1` (thermal core glow in both 2D `scene` and 3D `stage`), and cut to a dedicated "
        "clean dark-background anatomical cutaway shot when explaining internal organs.\n"
        "  - **Cinematic Adult Pacing & 3-Zone 9:16 Grid**: calm, authoritative ~3.0 wps narration, 2.4–3.8 s per shot "
        "(10–13 high-craft shots for a 40 s short) with continuous internal motion; keep all visual subjects and labels "
        "cleanly inside Zone B (`y: 390–1240`) so Zone C captions never touch characters or labels.\n"
        "\n**AGENCY CINEMA TOOLKIT (Round 13 — Anti-PowerPoint Craft):**\n"
        "  - **3 Cinema 2D Beats (engine `html`):**\n"
        "    - `dossier` *(LEMMiNO / Fern archival card)*: `{tag, stamp?, headline, evidence: [{k, v}], highlight, "
        "visual_icon?, cite?}` — structured dark-mode evidence card with animated highlighter sweep.\n"
        "    - `xray_cutaway` *(Zack D. Films / Fern anatomical cutaway)*: `{shell_icon, core_icon, flow: [{from, to, "
        "via?, count, color_role, speed}], pulse_rate?, callout_num?, callout_label?}` — 2-layer X-ray silhouette with "
        "live Bézier flow particles (blood, nerve signals, heat, oxygen).\n"
        "    - `hero_stat` *(Vox / Cleo Abram architectural stat)*: `{number, prefix?, suffix?, unit?, label, "
        "sub_bar?: {from, to}, bg_motif?: \"rings\"|\"bars\"|\"grid\"|\"wave\", role?}` — full-frame kinetic "
        "typography reacting to the number.\n"
        "  - **Persistent `story_hud` (top-level or per-shot):** `{kind: \"clock\"|\"temp\"|\"bpm\"|\"meter\"|\"chapter\", "
        "label, from, to, unit, role}` — ultra-clean telemetry bar in Zone A (`y: 260–310`) that smoothly interpolates "
        "across shots to build continuous rising stakes.\n"
        "  - **5 Cinematic 3D `stage` Camera Presets (`frame.preset`):** `ecu_macro` (extreme close-up hook), "
        "`low_hero` (dramatic low upward angle), `tracking_low` (low side-tracking motion), `over_shoulder` "
        "(perspective clash/target view), `dolly_zoom` (Vertigo tension push/FOV shift). Vary presets across 3D shots.\n"
        "  - **4 Agency Transitions (`transition_in`):** `zoom_through` + `through: \"hero.eye\"` (dive INTO a "
        "character/prop part of the previous shot — 2D portal or 3D `frame.dive`), `iris_match` (scale-through match cut "
        "into the subject), `whip_match` (directional momentum whip), `tape_stop` (pattern interrupt / myth-busting cut)."
    )
    return "\n".join(lines)


def scene_help(plan=None, compact=None):
    if compact is None:
        compact = bool((channel().get("brief_budget") or {}).get("compact", True))
    allow_exp = bool((channel().get("engines") or {}).get("allow_experimental", False))
    return _three_help(compact=compact) + "\n\n" + engine_help(compact=compact, include_experimental=allow_exp)


def _three_help(compact=False):
    """Dòng '// params:' + dòng mô tả đầu của mỗi engines/three/scenes/*.js → gợi ý cho LLM."""
    from .. import codeshot  # noqa: PLC0415
    if compact:
        presets = [s for s in codeshot.scenes() if s not in ("charsheet", "stage")]
        return (
            "Preset 3D scenes: " + ", ".join(f"`{s}`" for s in presets) + ".\n"
            "**`stage` — the GENERAL code scene for ANY idea** (compose from data: `set`, `place`, `foreground`, "
            "`light_rig`, `lens`, `aperture`, `focus`, `props[]`, `camera`, `frame`, `cutaway`, `explode`, `fx[]`, "
            "`time[]`; word sync `\"at\": {\"word\": \"...\", \"offset_frames\": -2}`). "
            "Full field spec: `prompts/reference/three_stage.md`; search models via `studio.py assets search`."
        )
    out = []
    for name in codeshot.scenes():
        if name in ("charsheet", "stage"):
            continue
        with open(os.path.join(codeshot.SCENES_DIR, f"{name}.js"), encoding="utf-8") as f:
            head = [ln[2:].strip() for ln in f.read().splitlines()[:6] if ln.startswith("//")]
        par = next((h for h in head if h.startswith("params:")), "")
        out.append(f"`{name}` — {par or head[0] if head else ''}")
    with open(os.path.join(codeshot.SCENES_DIR, "stage.js"), encoding="utf-8") as f:
        stage = []
        for ln in f.read().splitlines():
            if not ln.startswith("//"):
                break
            stage.append(ln[2:].rstrip())
    return ("Preset scenes (fixed layout, only params): " + " · ".join(out) + "\n\n"
            "**`stage` — the GENERAL code scene for ANY idea** (no JavaScript: compose it from data). Use it whenever "
            "no preset fits. Keep the layout TALL for 9:16 (stack things vertically, ≤ ~1.4 m wide); leave `camera` empty "
            "to auto-frame everything; put in-world words on `sign`/`text` props (spelled exactly, no digits in VO):\n```\n"
            + "\n".join(stage) + "\n```")


def _story_film_block(plan):
    from .story_film import brief_block  # noqa: PLC0415  (vòng 2 tuần 27)
    return brief_block(plan).replace("{", "{{").replace("}", "}}")


def identity_block():
    """Vòng 24: nhận diện kênh (định vị, giọng điệu, khán giả, series) — channel.json → identity."""
    from .. import identity  # noqa: PLC0415
    return identity.block()


def plan_block(plan):
    """Đoạn brief nói cho LLM: style hôm nay (có Flow hay toàn code), engine, giọng — để kịch bản viết đúng loại shot."""
    from .. import styles, textstyle, voices  # noqa: PLC0415
    if not plan or not plan.get("style"):
        return ('**STYLE:** "auto" — write `"style": "auto"`; the tool picks a style that fits the topic.')
    sid = plan["style"]
    st = textstyle.load_style(sid)
    eng = styles.engine(sid)
    alt = ", ".join(plan.get("alternatives") or [])
    head = (f'**STYLE FOR THIS VIDEO:** `{sid}` — {st.get("name", sid)}. Write `"style": "{sid}"`. '
            f"(Picked for this topic: {plan.get('reason', '')}"
            + (f"; close alternatives: {alt}" if alt else "") + ". The user can override with --style.)")
    if not plan.get("uses_flow"):
        body = ("**NO-FLOW DAY — every shot is built in code.** Every shot: `\"mode\": \"code\"` with "
                + ("a three.js scene (§4)" if eng == "three"
                   else f"a motion-graphics beat of engine `{eng}` (§4, list below)")
                + ". Write NO `start_frame`, `action`, `refs` or `ingredients`. Tell the story with the beats: one beat per "
                  "shot, 2–4 s each, a new visual every shot. **Stage 1–3 key physical/action moments with `scene`** "
                  "(multiple actors moving via `keys`, `arrows`, `fx`, `labels`) so the video shows things happening — "
                  "never repeat the same template chain (`title → counter → process → callout → compare`) or rely only on "
                  "single-icon cards. Template beats already have multiple layouts (auto-rotated by the tool). Choose "
                  "icons that show THIS topic (named icons or `{\"parts\": [...]}` drawn from shapes). All on-screen "
                  "strings short natural English.")
    elif (st.get("assembly") or "") == "board_spine":
        body = ("**FLOW DAY on the evidence board** — Flow clips become pinned cards; fill `beat_recipe` + `board` on every "
                "shot (§4b). Board-native recipes (DOC_FOCUS, NUMBER_CARD, THESIS, COUNTER…) need no Flow clip.")
    else:
        body = ("**FLOW DAY** — most shots are Google Flow clips (§3, `\"mode\": \"auto\"`). Use code shots only where Flow "
                "is weak: three.js scenes, or motion-graphics beats (`counter`, `graph`, `compare`, `scale`, `process`, "
                "`callout`) which render in this style's palette and font.")
    v = plan.get("voice") or {}
    voice = (f"\n**VOICE:** {v.get('name', voices.short(v))} (tags: {', '.join(v.get('tags', []))}). Write the narration "
             "for this voice: match its energy; audio tags only where they fit.") if v.get("id") else ""
    look = (st.get("flow") or {}).get("look") or ""
    persona = f"\nLook: {look}" if look else ""
    return head + "\n" + body + persona + voice


LAST_BRIEF_STATS = {}  # PHẦN K3: kích thước ký tự + ước lượng token của lần build brief gần nhất


def measure(text):
    """Đo kích thước brief (ký tự, ước lượng token ~4 ký tự/token, số dòng) so với config → brief_budget."""
    txt = str(text or "")
    chars = len(txt)
    tokens = (chars + 3) // 4
    budget = channel().get("brief_budget") or {}
    max_chars = int(budget.get("max_chars", 42000))
    max_tokens = int(budget.get("max_tokens", 10500))
    return {
        "chars": chars,
        "tokens": tokens,
        "lines": len(txt.splitlines()),
        "max_chars": max_chars,
        "max_tokens": max_tokens,
        "over_budget": chars > max_chars or tokens > max_tokens,
    }


def _read_ref(name):
    p = os.path.join(PROMPTS_DIR, "reference", name)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as fh:
        return fh.read().strip()


def _conditional_blocks(plan, active_st, vm, caps, im):
    """Chỉ nhúng khối Flow hoặc Evidence-Board khi video hiện tại thực sự dùng (PHẦN K3)."""
    pl = plan or {}
    flow_block = ""
    if pl.get("uses_flow"):
        tpl = _read_ref("flow_mode.md")
        flow_block = tpl.format(
            video_model=vm,
            durations=", ".join(str(x) for x in caps["durations_sec"]),
            first_last_max=caps.get("first_last_max_sec", "—"),
            image_model=im,
        )
    board_block = ""
    sid = str(pl.get("style") or "")
    if (
        (active_st or {}).get("assembly") == "board_spine"
        or pl.get("format_family") == "evidence_board_doc"
        or "board" in sid
    ):
        board_block = _read_ref("board_grammar.md")
    return flow_block, board_block


def build(idea, slug, video_model=None, proj=None, plan=None, log=None):
    from .. import codeshot, director_skill, lang, motionplan, narratives, styles  # noqa: PLC0415
    from ..common import duration_profile  # noqa: PLC0415
    cfg = channel()
    extra = ""
    d0 = {}
    ij = os.path.join(proj, "idea.json") if proj else None
    if ij and os.path.exists(ij):
        with open(ij, encoding="utf-8") as f:
            d0 = json.load(f)
        extra = "\n".join(f"**{k.upper()}:** {d0[k]}" for k in ("hook", "twist", "visual", "truth") if d0.get(k))
        if d0.get("role") == "search" and d0.get("search_phrase"):   # vòng 24: video đánh từ khoá người ta gõ
            seen = " (confirmed in YouTube search suggestions)" if d0.get("search_seen") else ""
            extra += (f"\n**ROLE: SEARCH** — `publish.primary_keyword` = \"{d0['search_phrase']}\"{seen}: title 1 starts "
                      "with it, the description opens with it, and shot 1 or 2 SAYS it.")
        elif d0.get("role") == "viral":
            extra += "\n**ROLE: VIRAL** — entertainment first; the hook and cover carry it, search keyword second."
        if d0.get("series"):
            from .. import identity  # noqa: PLC0415
            sr = identity.series(d0["series"]) or {}
            extra += (f"\n**SERIES:** set top-level `\"series\": \"{d0['series']}\"` ({sr.get('name', d0['series'])} — "
                      f"{sr.get('premise', '')})")
    fm = flow_models()
    vm = video_model or cfg["flow"]["video_model"]
    caps = fm["video_models"][vm]
    im = cfg["flow"]["image_model"]
    p = cfg["pacing"]
    prof = duration_profile((plan or {}).get("length_profile"))
    if prof["name"] == "deep":
        length_block = (
            "**MINI DEEP-DIVE MODE (65–90s · TikTok Creator Rewards 1min+ & YouTube Extended Shorts):**\n"
            f"- Set `\"length_profile\": \"deep\"` and `\"format\": {{\"target_sec\": {prof['target_sec']}}}`.\n"
            "- Total spoken duration MUST exceed **62 seconds** (~210–255 spoken words across 18–24 visual shots) "
            "so the video qualifies for **TikTok Creator Rewards (>1 min)** while staying inside YouTube Shorts.\n"
            "- Use a **3-Act Micro-Documentary Arc** with **2 Re-Hooks**:\n"
            "  1. Act 1 (0–20s): Cold-open paradox hook + immediate stakes.\n"
            "  2. **Re-Hook #1 (~20s)**: Twist the assumption (*'But that's not even the crazy part…'* / engine switch).\n"
            "  3. Act 2 (20–48s): Deep mechanism breakdown with concrete literal visuals/numbers.\n"
            "  4. **Re-Hook #2 (~48s)**: Real-world consequence or second layer reveal.\n"
            "  5. Act 3 (48–75s+): Payoff + ironic final twist + seamless loop back to Shot 1."
        )
    else:
        length_block = (
            f"**STANDARD SHORT MODE ({prof['min_sec']}–{prof['max_sec']}s):** "
            "Tight single-idea paradox with 1 mid-video re-hook around 12–16s."
        )
    b = brand()
    man_block = ""
    if proj:
        from . import manifest as _man  # noqa: PLC0415

        man_data = _man.load_manifest(proj)
        if man_data:
            man_block = _man.brief_block(man_data)
            if extra:
                extra = extra + "\n\n" + man_block
            else:
                extra = man_block
    from ..publish import experiments as _exp  # noqa: PLC0415
    if _exp.enabled():                                  # F3: bài học cấp storyboard (rỗng khi chưa đủ mẫu)
        from ..publish import analytics as _an  # noqa: PLC0415
        sb_lessons = _an.brief_block(level="storyboard")
        if sb_lessons:
            extra = (extra + "\n\n" + sb_lessons) if extra else sb_lessons
    style_id = (plan or {}).get("style") or cfg.get("styles", {}).get("default", "auto")
    active_st = {}
    if style_id and style_id != "auto":
        try:
            from .. import textstyle  # noqa: PLC0415
            active_st = textstyle.load_style(style_id) or {}
        except Exception:  # noqa: BLE001
            active_st = {}
    if active_st.get("direction") == "minimal_studio":
        extra = f"{extra}\n\n{MINIMAL_TAKE}" if extra else MINIMAL_TAKE
    with open(os.path.join(PROMPTS_DIR, "storyboard_brief.md"), encoding="utf-8") as f:
        tpl = f.read()
    with open(os.path.join(PROMPTS_DIR, "storyboard_schema.json"), encoding="utf-8") as f:
        schema = f.read()
    compact_brief = bool((cfg.get("brief_budget") or {}).get("compact", True))
    if compact_brief:
        try:
            schema = json.dumps(json.loads(schema), ensure_ascii=False, separators=(",", ":"))
        except ValueError:
            pass
    unis = "\n".join(f"- {k}) {n}: {desc}" for k, (n, desc) in cfg["universes"].items() if k in cfg["universe"])
    flow_block, board_block = _conditional_blocks(plan, active_st, vm, caps, im)
    vals = {
        "channel_name": cfg["name"], "format_label": cfg["format_label"], "universes": unis, "idea": idea, "slug": slug,
        "min_sec": prof["min_sec"], "max_sec": prof["max_sec"], "target_sec": prof["target_sec"],
        "outro_sec": cfg["outro"]["duration_sec"], "video_model": vm,
        "durations": ", ".join(str(x) for x in caps["durations_sec"]),
        "first_last_max": caps.get("first_last_max_sec", "—"), "image_model": im,
        "hook_max": p["hook_max_sec"], "vo_speed": cfg["vo"]["speed"], "avg_min": prof["shot_avg_min"],
        "avg_max": prof["shot_avg_max"], "shot_max": prof["shot_max_sec"], "change_every": p["change_every_sec"],
        "length_block": length_block,
        "accent_name": b["accent_name"], "accent": b["colors"]["accent"], "danger": b["colors"]["danger"],
        "character": b["character"], "style_visual_desc": _style_visual_desc(active_st, b),
        "max_refs": fm["image_models"].get(im, {}).get("max_refs", 1),
        "thumb_words": cfg["thumbnail"]["max_words"], "schema": schema.replace("<slug>", slug),
        "idea_extra": extra, "language": lang.language(), "locale": lang.locale(),
        "language_name": LANG_NAMES.get(lang.language()[:2], lang.language()), "wps": lang.pace(),
        "style": (plan or {}).get("style") or cfg.get("styles", {}).get("default", "auto"),
        "styles": ", ".join(styles.available()), "plan_block": plan_block(plan),
        "narrative_block": narratives.block((plan or {}).get("narrative")),
        "format_block": narratives.format_block((plan or {}).get("format_family")).replace("{", "{{").replace("}", "}}"),
        "archetype_block": narratives.archetype_block((plan or {}).get("archetype")).replace("{", "{{").replace("}", "}}"),
        "scenes": ", ".join(s for s in codeshot.scenes() if s != "charsheet"),
        "scene_help": scene_help(plan=plan, compact=compact_brief),
        # §4c motion: cơ chế cho chủ đề + không lặp video trước + verb (ngoặc nhân đôi để qua bước gộp {{ }} bên dưới)
        "motion_block": motionplan.brief_block(idea, slug, plan, proj, d0).replace("{", "{{").replace("}", "}}"),
        "director_skill_block": director_skill.brief_block().replace("{", "{{").replace("}", "}}"),
        "identity_block": identity_block().replace("{", "{{").replace("}", "}}"),
        "story_film_block": _story_film_block(plan),
        "flow_block": flow_block.replace("{", "{{").replace("}", "}}"),
        "board_block": board_block.replace("{", "{{").replace("}", "}}"),
    }
    text = re.sub(r"\{(\w+)\}", lambda m: str(vals.get(m.group(1), m.group(0))), tpl)
    text = text.replace("{{", "{").replace("}}", "}")
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    stats = measure(text)
    LAST_BRIEF_STATS.clear()
    LAST_BRIEF_STATS.update({"slug": slug, **stats})
    if log:
        flag = " ⚠ vượt brief_budget" if stats["over_budget"] else ""
        log(f"  · brief.md: {stats['chars']:,} ký tự (~{stats['tokens']:,} token / trần {stats['max_tokens']:,}){flag}")
    return text


def strip_json(text):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        raise StudioError("Câu trả lời của AI không chứa JSON.")
    return json.loads(text[a:b + 1])


LAST_USAGE = {}     # token của lần gọi gần nhất → pipeline ghi vào work/cost.json
LAST_RESEARCH = {}  # vòng 21: URL/truy vấn web THẬT của lần gọi gần nhất → work/research.json (facts.py đối chiếu)
MAX_CONTINUE = 6    # số lần nối tiếp tối đa khi server tạm dừng lượt (pause_turn) trong lúc tìm kiếm

RESEARCH_NOTE = """

## Research tools available in THIS call (fact discipline)
You have `web_search` and `web_fetch`. Before writing the JSON: search every number and factual claim you plan to use,
open (`web_fetch`) the primary source for each key number (agency, journal, institute, dataset), and cite in `sources`
ONLY pages you actually retrieved in this conversation (with `publisher` + `year`). Prefer primary sources over blogs,
social media or aggregator sites. If you cannot confirm a number, round it with a hedge ("about", "up to") and mark the
claim `estimate`, or drop it. When research is done, your FINAL message is ONLY the JSON object (no prose)."""


def web_tools():
    """Công cụ server của Claude API cho brief (config/channel.json → facts.web_search; tắt: BRIEF_WEB_SEARCH=0)."""
    cfg = channel().get("facts") or {}
    if not cfg.get("web_search", True) or os.environ.get("BRIEF_WEB_SEARCH", "1") == "0":
        return []
    return [{"type": "web_search_20260209", "name": "web_search", "max_uses": int(cfg.get("max_searches", 10))},
            {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": int(cfg.get("max_fetches", 6))}]


def _research_of(blocks):
    """(urls, queries) thật sự đã tìm/mở — từ các khối kết quả công cụ server trong câu trả lời."""
    urls, queries = [], []
    for b in blocks:
        t = getattr(b, "type", "")
        if t == "server_tool_use":
            inp = getattr(b, "input", None) or {}
            if isinstance(inp, dict) and inp.get("query"):
                queries.append(str(inp["query"]))
        elif t == "web_search_tool_result":
            c = getattr(b, "content", None)
            if isinstance(c, list):                   # thành công: danh sách kết quả; lỗi: một object (không raise)
                urls += [getattr(r, "url", None) for r in c if getattr(r, "url", None)]
        elif t == "web_fetch_tool_result":
            c = getattr(b, "content", None)
            if getattr(c, "url", None):
                urls.append(c.url)
    return list(dict.fromkeys(urls)), list(dict.fromkeys(queries))


def _final_text(blocks):
    """Chữ sau khối công cụ cuối cùng (phần trả lời; bỏ lời dẫn trước/giữa các lượt tìm)."""
    last = max((i for i, b in enumerate(blocks) if getattr(b, "type", "").endswith("tool_result")
                or getattr(b, "type", "") == "server_tool_use"), default=-1)
    return "".join(b.text for b in blocks[last + 1:] if getattr(b, "type", "") == "text")


def ask(provider, prompt):
    """Gọi API (cần key trong biến môi trường; không lưu key vào repo)."""
    if provider == "claude":
        import anthropic  # noqa: PLC0415 — chỉ cần khi dùng --ai claude
        model = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
        tools = web_tools()
        user = {"role": "user", "content": prompt + (RESEARCH_NOTE if tools else "")}
        client, blocks, tin, tout, msg = anthropic.Anthropic(), [], 0, 0, None
        # Output JSON dài → streaming để tránh timeout; effort "high" (mặc định của Opus 5.5 là medium);
        # fallback phía server khi bị từ chối nhầm; web search/fetch chạy phía server — pause_turn: gửi lại lượt dở dang
        # (không thêm tin nhắn "tiếp tục"), server tự chạy tiếp.
        for _ in range(MAX_CONTINUE + 1):
            messages = [user] + ([{"role": "assistant", "content": blocks}] if blocks else [])
            with client.beta.messages.stream(
                    model=model, max_tokens=64000, output_config={"effort": "high"},
                    betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                    messages=messages, **({"tools": tools} if tools else {})) as stream:
                msg = stream.get_final_message()
            u = getattr(msg, "usage", None)
            tin += getattr(u, "input_tokens", 0) or 0
            tout += getattr(u, "output_tokens", 0) or 0
            blocks = blocks + list(msg.content)
            if msg.stop_reason != "pause_turn":
                break
        if msg.stop_reason == "refusal":
            raise StudioError("Claude từ chối yêu cầu — thử diễn đạt lại ý tưởng.")
        if msg.stop_reason == "max_tokens":
            raise StudioError("Câu trả lời bị cắt (max_tokens) — rút gọn ý tưởng hoặc thử lại.")
        if msg.stop_reason == "pause_turn":
            raise StudioError(f"Claude còn đang tìm kiếm sau {MAX_CONTINUE} lần nối tiếp — giảm facts.max_searches "
                              "hoặc thử lại.")
        urls, queries = _research_of(blocks)
        LAST_RESEARCH.clear()
        LAST_RESEARCH.update({"provider": "claude", "model": model, "web_search": bool(tools), "urls": urls,
                              "queries": queries})
        LAST_USAGE.update({"provider": "claude", "model": model, "tokens_in": tin, "tokens_out": tout})
        return _final_text(blocks) if tools else "".join(b.text for b in blocks if getattr(b, "type", "") == "text")
    if provider == "gemini":
        from google import genai  # noqa: PLC0415

        from .. import aireview  # noqa: PLC0415
        from ..common import env  # noqa: PLC0415
        api_key = env("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise StudioError("Thiếu GEMINI_API_KEY trong .env (lấy miễn phí/credit Pro tại https://aistudio.google.com/apikey).")
        try:
            client = genai.Client(api_key=api_key, http_options={"retry_options": {"attempts": 1}})
        except TypeError:
            client = genai.Client(api_key=api_key)
        pref = os.environ.get("GEMINI_TEXT_MODEL")
        candidates = [pref] if pref else list(aireview.FALLBACK_MODELS)
        used_model = candidates[0]
        interaction = None
        for idx, cand in enumerate(candidates):
            used_model = cand
            try:
                interaction = client.interactions.create(model=cand, input=prompt)
                break
            except Exception as ex:  # noqa: BLE001
                if idx + 1 < len(candidates) and aireview._is_transient_err(ex):
                    continue
                raise StudioError(f"Gemini API lỗi với `{cand}`: {ex}") from ex
        usage = getattr(interaction, "usage", None)
        LAST_USAGE.update({
            "provider": "gemini",
            "model": used_model,
            "tokens_in": getattr(usage, "total_input_tokens", 0) or 0,
            "tokens_out": getattr(usage, "total_output_tokens", 0) or 0,
        })
        text = getattr(interaction, "output_text", None) or ""
        if not text:
            raise StudioError("Gemini không trả về nội dung văn bản — thử lại hoặc đổi GEMINI_TEXT_MODEL.")
        return text
    raise StudioError(f"--ai {provider} không hỗ trợ (dùng claude hoặc gemini).")


def _style_visual_desc(st, b):
    """Mô tả hình ảnh lấy từ style đang dùng (thay cho chuỗi flat 2D cố định ở storyboard_brief.md:158-160)."""
    st = st or {}
    if st.get("image_style"):
        return f"{st['image_style']} — accent {b['accent_name']} ({b['colors']['accent']})."
    if st.get("direction") == "measured_cinema" or (st.get("world") or {}).get("look3d"):
        return (
            f"3D night cinema (`{st.get('id', 'cinema3d-night')}`) with 4-layer hybrid grammar "
            f"(3D world + paper-cutout `card2d` characters + anchored `overlay2d` ink), "
            f"one accent {b['accent_name']} ({b['colors']['accent']})."
        )
    return (
        f"flat 2D vector, pure black background, bold white outlines, white/grey fills, "
        f"one accent {b['accent_name']} ({b['colors']['accent']}); simple 2D character: {b['character']}."
    )


def _engine_catalog():
    """Đọc tự động danh sách set (cinema.js), loài (creatures.js), vai nghề (cast_roles.json) cho brief."""
    import json as _json  # noqa: PLC0415
    import re as _re  # noqa: PLC0415

    from engines.js_source import js_source  # noqa: PLC0415

    from ..common import ROOT as _ROOT  # noqa: PLC0415

    sets = ["apartment_night", "rain_street"]
    if os.path.exists(os.path.join(_ROOT, "engines", "three", "cinema.js")):
        m = _re.search(r"export const SET_BUILDERS\s*=\s*\{([\s\S]*?)\};", js_source("three", "cinema.js"))
        if m:
            found = _re.findall(r"([a-z0-9_]+)\s*:", m.group(1))
            if found:
                sets = found

    roles = []
    cr_p = os.path.join(_ROOT, "config", "cast_roles.json")
    if os.path.exists(cr_p):
        with open(cr_p, encoding="utf-8") as fh:
            roles = sorted(((_json.load(fh) or {}).get("roles") or {}).keys())

    species = []
    if os.path.exists(os.path.join(_ROOT, "engines", "three", "creatures.js")):
        sm = _re.search(r"export const SPECIES\s*=\s*\{([\s\S]*?)\n\};", js_source("three", "creatures.js"))
        if sm:
            species = _re.findall(r"^\s{2}([a-z0-9_]+)\s*:", sm.group(1), _re.M)

    return {"sets": sets, "roles": roles, "species": species}


MINIMAL_TAKE = (
    "**LOOK `minimal-studio` (channel default) — ONE DETAILED MODEL WORLD, ONE CONTINUOUS CAMERA.** This replaces any "
    "rule above about night places, `place`/`foreground` or cutting between shots. Put the world in `takes.T1` "
    "(`props`, `flight`, `halo_of`, `floor`) and give every shot `params: {\"take\": \"T1\"}`. The camera glides from "
    "idea to idea with `flight` keys `{shot, u, look|of+index, dist, elev, azim, subject}`: arrive near u 0.4, drift, "
    "travel in the next shot's first third; mix close, wide and top views; finish on the opening frame. Replay events "
    "by rewinding, never by cutting. Fill the world with real detail (worn ground, edges, fences, trees, lamps, people "
    "for scale). Captions `minimal_key`; title `story_hud: {kind: \"chapter\", style: \"title\"}`. Full field list: "
    "`prompts/reference/three_stage.md`, section `minimal-studio`."
)


def cinema_help(compact=False):
    """Vòng 25+29 — ngữ pháp Measured Cinema cho brief; danh sách set/loài/vai đọc tự động từ engine."""
    cat = _engine_catalog()
    sets_str = " | ".join(cat["sets"])
    roles_str = ", ".join(cat["roles"]) if cat["roles"] else "firefighter, police, doctor, scientist, worker"
    species_str = ", ".join(cat["species"][:16]) if cat["species"] else "adult, kid, cat, dog"
    if compact:
        return (
            "**MEASURED CINEMA (`cinema3d-night`):** ONE world + ONE camera journey (`takes.T1` + shot `take: \"T1\"`). "
            f"Sets: `{sets_str}`. Species: `{species_str}`. Roles: `{roles_str}`. "
            "3 layers (`place` + `foreground`, never empty void); data in light (`lightlabel`, `ruler`, `vector`, `band`); "
            "1 inside-view before 40% (`frame.dive`/`explode`/`cutaway`); physics `fall` + `time` clock; "
            "truth glass (`truth: myth|disputed`)."
        )
    return (
        "**MEASURED CINEMA — the channel's direction (styles with direction \"measured_cinema\", e.g. `cinema3d-night`; "
        "every other style follows the same grammar in its own medium).** Write ONE world and ONE camera journey, "
        "not slides.\n"
        "- One take: put the shared world in top-level `takes: {{\"T1\": {{set, set_opts, props, "
        "camera, time, lights, dof}}}}` "
        "and give each 3D shot `\"code\": {{\"engine\": \"three\", \"scene\": \"stage\", \"params\": "
        "{{\"take\": \"T1\"}}}}`. "
        "Keys may say `{{\"shot\": \"C03\", \"u\": 0.4}}` (u inside that shot, synced to the voice). Shots render "
        f"separately but join frame-exact. Real places at night: `set: {sets_str}` (never `black`).\n"
        f"- Cast & roles (match the VO): species `{species_str}`; "
        f"human `role` values: `{roles_str}` (optional `era` e.g. `1901`).\n"
        "- Real places at night (3 layers): every 3D shot names `place` (night setting behind hero, e.g. tabletop "
        "with lit window, apartment_night, rain_street) and `foreground` (blurred edge framing prop); never float a "
        "subject on an empty black void.\n"
        "- Story camera: camera keys `{{u, pos, look}}` | `{{u, follow: id, offset, look_offset}}` | "
        "`{{u, orbit: {{of, r, az, el}}}}` | `{{u, pos, look_at: id}}`; move only for a reason (follow the subject, fall "
        "with it, crane to reveal, pass a door exactly when the idea changes). Hook: something moves TOWARD the lens in "
        "the first second.\n"
        "- Story clock `time: [{{u, rate}}]` (0 = freeze while the camera keeps moving = bullet time, at most 2 per video, "
        "only on the key physical moment). Visibility/reveal keys follow screen time, motion keys follow the story clock.\n"
        "- Real motion: falling things use `fall: {{u|shot, v_t (m/s, sourced), floor}}` (drag law, automatic impact "
        "cue/flash), never a linear y keyframe. Cat = `feline` (channels righting 0..1, spread, reach, flex, tuck_*); "
        "water drop = `raindrop` (d mm gives the true shape; bag, burst; shape \"tear\" only as a myth); hand = `hand`.\n"
        "- Data written in light, bound to things: `lightlabel {{of, offset, lines of at most 4 words, "
        "readout {{of, unit}}}}` "
        "(live speed from the fall model), `ruler {{from, to, ticks, labels}}` (true scale plus one everyday comparison), "
        "`vector {{of, dir, drag_of}}`, `band {{x, y}}` (uncertainty range), `arc {{points}}` (prediction branches). "
        "Show data as physical objects in the place (stacked items to count, real ruler/scale/thermometer, anchored "
        "lightlabels), NOT dashboard/UI cards (≤ 15% duration, max 1 card per video).\n"
        "- Inside view: for any physical mechanism, include 1 inside-view shot before 40% duration (max 2/video) "
        "using `frame.dive` + `zoom_through`, `explode`, or `cutaway: {{of, plane, u}}` (with optional prop "
        "`look: \"xray\"`); cutaway/dive/explode shots are automatically `void_ok`.\n"
        "- Truth material: `truth: myth|hypothesis|disputed` = ghost glass (a myth is shown once, never on the first "
        "frame); `marey: {{n at most 8, step}}` = chronophotograph trail; `twin: {{a, b, seam}}` = same world, ONE variable "
        "changed, a seam sweeps across (never \"VS\").\n"
        "- Script: at most about 1 hedge word (may/might/could) per 3 sentences; show uncertainty as a `band` or a "
        "spread of ghosts instead."
    )
