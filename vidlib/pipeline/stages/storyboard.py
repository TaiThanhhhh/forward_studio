"""Pipeline stage group: storyboard."""
import os

from ... import (boardplan, brief, compiler, lang, linter, narratives,
                 page, styles, textstyle, tts, voices)
from ... import storyboard as sbm
from ...plan import look_profiles
from ...common import (CONFIG_DIR, PROMPTS_DIR, ROOT, load_json, save_json, save_text)
from ..helpers import Stop, _fp, textstyle_cache_clear


class StoryboardStages:
    def s_storyboard(self):
        sp = sbm.path_of(self.proj)
        if os.path.exists(sp):
            self.apply_cli_overrides()
        if not os.path.exists(sp):
            plan = self.make_plan()
            kind = "có Flow" if plan["uses_flow"] else "toàn code, không Flow"
            self.log(f"  · kế hoạch: style {plan['style']} ({kind}) — "
                     f"{plan['reason']}" + (f" · giọng {voices.short(plan['voice'])}" if plan.get("voice") else ""))
            if plan.get("narrative"):
                self.log(f"  · dạng kịch bản: {plan['narrative']} ({narratives.get(plan['narrative'])['name']}) — "
                         f"{plan.get('narrative_reason', '')}")
            if plan.get("archetype") and narratives.get_archetype(plan["archetype"]):
                self.log(f"  · archetype đạo diễn: {plan['archetype']} "
                         f"({narratives.get_archetype(plan['archetype'])['name']}) — "
                         f"{plan.get('archetype_reason', '')}")
            if plan.get("format_family") and narratives.get_format(plan["format_family"]):
                self.log(f"  · format family: {plan['format_family']} "
                         f"({narratives.get_format(plan['format_family'])['name']}) — "
                         f"{plan.get('format_reason', '')}")
            text = brief.build(self.idea, self.slug, self.model, self.proj, plan=plan, log=self.log)
            bp = self.p("brief.md")
            with open(bp, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            if not self.ai:
                raise Stop("need_storyboard",
                           f"Chưa có storyboard.json. Brief cho LLM: {os.path.relpath(bp, ROOT)}\n"
                           f"  • Trong Claude Code: /video tự viết storyboard từ brief rồi chạy tiếp.\n"
                           f"  • Ngoài Claude Code: thêm --ai claude (cần ANTHROPIC_API_KEY) hoặc dán brief.md vào app "
                           f"Claude/Gemini, lưu JSON trả về thành {os.path.relpath(sp, ROOT)} rồi chạy lại.")
            self.head("storyboard", f"nhờ {self.ai} viết storyboard")
            raw = brief.ask(self.ai, text)
            from ... import cost  # noqa: PLC0415
            cost.record(self.proj, "llm", **brief.LAST_USAGE)
            if brief.LAST_RESEARCH:                           # vòng 21: URL thật đã tìm/mở → facts.py đối chiếu `sources`
                save_json(os.path.join(self.work, "research.json"), dict(brief.LAST_RESEARCH))
                self.log(f"  · nghiên cứu web: {len(brief.LAST_RESEARCH.get('queries', []))} truy vấn, "
                         f"{len(brief.LAST_RESEARCH.get('urls', []))} URL → work/research.json")
            save_text(self.p("brief_response.txt"), raw)      # AUD-206: lưu phản hồi LLM trước khi parse
            data = brief.strip_json(raw)
            data["slug"] = self.slug
            sbm.save(self.proj, data)
        raw = sbm.load(self.proj)
        if getattr(self, "hook_variant", None):
            raw = sbm.apply_hook_variant(raw, self.hook_variant)
        # PHẦN X1: một đường duy nhất — nếu dự án có manifest.json thì nạp và biên dịch ref giống studio.py make
        from ...plan import manifest as _man_mod  # noqa: PLC0415
        proj_man = _man_mod.load_manifest(self.proj)
        if isinstance(proj_man, dict) and not raw.get("manifest"):
            raw = {**raw, "manifest": proj_man, "scene_manifest": True}
        sb = sbm.normalize(raw, self.model)
        sb["slug"] = self.slug
        lang.set_project_language(sb.get("language"))
        textstyle_cache_clear()
        plan = load_json(self.p("plan.json"), {}) if os.path.exists(self.p("plan.json")) else {}
        if sb.get("style") == "auto" and not sb.get("style_resolved") and plan.get("style") in styles.available():
            sb["style_resolved"] = plan["style"]          # style đã chọn lúc viết brief → kịch bản và hình khớp nhau
        style, note = styles.resolve(sb, self.slug)
        sb = look_profiles.with_auto_style(raw, sb, style, lambda r: {**sbm.normalize(r, self.model), "slug": self.slug})
        errs, warns = sbm.validate(sb)
        if not textstyle.style_exists(style):
            errs.append(f"style '{style}' không có trong styles/ (có: {', '.join(styles.available())}).")
        elif styles.info(style)["code_only"]:
            non = [s["id"] for s in sb["shots"] if not s.get("code")]
            if non:
                errs.append(f"style '{style}' dựng TOÀN BỘ bằng code — các shot sau chưa có 'code': {', '.join(non)}.")
        sb["style_resolved"] = style
        if style in styles.available():
            sb["assembly_resolved"] = boardplan.assembly(sb, style)
            if sb["assembly_resolved"] == "board_spine":
                fx = [s["id"] for s in sb["shots"] if s.get("text_fx") and not s["board"].get("marks")]
                if fx:
                    warns.append("board_spine: text_fx của " + ", ".join(fx) + " được đổi thành nhãn băng dính trên "
                                 "bảng (muốn chủ động hơn: dùng beat_recipe NAME_TAG / board.marks).")
        if note:
            warns.append(note)
        if sb.get("voice", "auto") == "auto" and not sb.get("voice_resolved"):
            old = (load_json(self.p("audio", "vo_alignment.json"), {}) or {}).get("voice") \
                if os.path.exists(self.p("audio", "vo_alignment.json")) else None
            if old and old.get("id"):        # video làm trước vòng 7b: giữ đúng giọng + tốc độ cũ (không gọi TTS lại)
                sb["voice_resolved"] = {**old, "auto_pick": True, "legacy": True}
            elif (plan.get("voice") or {}).get("id"):
                sb["voice_resolved"] = {**plan["voice"], "auto_pick": True}
        voice, vnote = voices.resolve(sb, self.slug)
        if voice:
            sb["voice_resolved"] = voice
        if vnote:
            (errs if voice is None else warns).append(vnote)
        nid, nnote = narratives.resolve(sb, plan)
        if nid:
            sb["narrative_resolved"] = nid
        if nnote:
            warns.append(nnote)
        aid, anote = narratives.resolve_archetype(sb, plan)
        if aid:
            sb["archetype_resolved"] = aid
        if anote:
            warns.append(anote)
        fid, fnote = narratives.resolve_format(sb, plan)
        if fid:
            sb["format_family_resolved"] = fid
        if fnote:
            warns.append(fnote)
        if errs:
            raise Stop("storyboard_invalid", "storyboard.json còn lỗi:\n  ✖ " + "\n  ✖ ".join(errs))
        self.sb = sb
        for w in warns:
            self.log("  ⚠ " + w)
        self.write_script()

    def write_script(self):
        """Stage `script`: bản đọc dễ của kịch bản (sinh từ storyboard — không phải nguồn)."""
        words = sum(lang.word_count(tts.strip_tags(s.get("vo", ""))) for s in self.sb["shots"])
        L = [f"# {self.sb.get('title') or self.sb['topic']}", "",
             f"_Hook:_ {self.sb.get('hook', '')}  ·  style `{self.sb['style_resolved']}`  ·  {words} từ ≈ "
             f"{words / lang.pace():.1f}s đọc ({lang.pace()} từ/giây)", ""]
        for s in self.sb["shots"]:
            fxs = " · ".join(f.get("text", "") for f in (s.get("text_fx") or []))
            mode = " `code`" if s.get("code") else ""
            L.append(f"- **{s['id']}** `{s['beat']}`{mode} {s['target_sec']:g}s — {s.get('vo') or '·'}"
                     + (f"  \n  _chữ:_ {fxs}" if fxs else ""))
        L += ["", f"**Outro:** {lang.copy('next_prefix')} {self.sb.get('outro', {}).get('teaser', '')}", "", "Nguồn:"]
        L += [f"- {x}" for x in self.sb.get("sources", [])]
        with open(self.p("script.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(L) + "\n")

    def s_prompts(self):
        no_clip = [s["id"] for s in self.sb["shots"]
                   if not os.path.exists(self.p(s.get("clip_file") or f"clips/{s['id']}.mp4"))
                   and not self.ingested(s["id"])]
        self.csb = compiler.compile_all(self.sb, auto_code_ids=no_clip)
        for s in self.csb["shots"]:
            if s.get("code", {}) and s["code"].get("auto_reason") and s["id"] in no_clip:
                self.log(f"  · {s['id']}: {s['code']['auto_reason']}")
        self.issues = linter.lint(self.csb, proj=self.proj)
        fp = _fp(self.csb, os.path.join(PROMPTS_DIR, "blocks"), os.path.join(CONFIG_DIR, "flow-models.json"))
        raw = sbm.load(self.proj)
        merged = dict(self.csb)
        merged["shots"] = [dict(s) for s in self.csb["shots"]]
        if raw != merged:
            sbm.save(self.proj, merged)
        has_flow = any(s.get("mode_resolved") != "code" for s in self.csb["shots"])
        if has_flow:
            for d in ("clips", "frames", "refs"):
                os.makedirs(self.p(d), exist_ok=True)
            page.export_text(self.csb, self.p("prompts.txt"))
            page.write_json_prompts(self.csb, os.path.join(self.work, "prompts.json"))
        n_err = len(linter.errors(self.issues))
        if self.state.get("prompts") != fp or n_err:
            n_code = sum(s.get("mode_resolved") == "code" for s in self.csb["shots"])
            self.head("prompts", f"{len(self.csb['shots'])} cảnh ({n_code} code) · "
                                 f"model {self.csb['flow']['video_model']} · "
                                 f"{n_err} lỗi, {len(self.issues) - n_err} cảnh báo")
            if self.issues:
                self.log(linter.format_issues(self.issues, sb=self.csb, compact=True))
        self.mark("prompts", fp)
