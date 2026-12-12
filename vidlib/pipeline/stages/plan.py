"""Pipeline stage group: plan."""
import os

from ... import (lang, narratives,
                 styles, voices)
from ... import storyboard as sbm
from ...common import (ROOT, load_json, save_json)


class PlanStages:
    def s_idea(self):
        os.makedirs(self.proj, exist_ok=True)
        for d in ("audio", "thumbnails", "out", "qa", "work"):
            os.makedirs(self.p(d), exist_ok=True)
        ip = self.p("idea.txt")
        if not os.path.exists(ip):
            with open(ip, "w", encoding="utf-8", newline="\n") as f:
                f.write(self.idea + "\n")
            self.head("idea", f"tạo dự án {os.path.relpath(self.proj, ROOT)}")

    def make_plan(self):
        """plan.json: style + giọng + dạng kịch bản + archetype đạo diễn chọn TRƯỚC khi viết kịch bản."""
        pp = self.p("plan.json")
        plan = load_json(pp, {}) if os.path.exists(pp) else {}
        idea = load_json(self.p("idea.json"), {}) if os.path.exists(self.p("idea.json")) else {}
        if plan and self.want_style is None and self.want_flow is None and self.want_voice is None:
            dirty = False
            if self.want_narrative is not None or "narrative" not in plan:     # plan.json cũ (trước khi có dạng kịch bản)
                plan.update(narratives.plan(self.idea, self.slug, want=self.want_narrative, idea=idea))
                dirty = True
            if self.want_archetype is not None or "archetype" not in plan:     # plan.json cũ (trước Vòng 13)
                plan.update(narratives.plan_archetype(self.idea, self.slug, want=self.want_archetype, idea=idea))
                dirty = True
            if "format_family" not in plan:                                   # plan.json cũ (trước Vòng 14)
                plan.update(narratives.plan_format(self.idea, self.slug, idea=idea))
                dirty = True
            if self.want_length is not None and plan.get("length_profile") != self.want_length:
                plan["length_profile"] = self.want_length
                dirty = True
            if dirty:
                save_json(pp, plan)
            return plan
        plan = styles.plan(self.idea, self.slug, flow=self.want_flow, style=self.want_style)
        v, why = voices.resolve({"voice": self.want_voice or "auto", "style_resolved": plan["style"],
                                 "language": lang.language()}, self.slug)
        if v:
            plan["voice"], plan["voice_reason"] = v, why or "chỉ định tay (--voice)"
        plan.update(narratives.plan(self.idea, self.slug, want=self.want_narrative, idea=idea))
        plan.update(narratives.plan_archetype(self.idea, self.slug, want=self.want_archetype, idea=idea))
        plan.update(narratives.plan_format(self.idea, self.slug, idea=idea))
        # 30/11/2026: video ~30 s dẫn đầu kênh → viral = short (24–36 s); search cần giải thích cơ chế = explainer (≤ 45 s)
        plan["length_profile"] = self.want_length or ("explainer" if (idea or {}).get("role") == "search" else "short")
        save_json(pp, plan)
        return plan

    def apply_cli_overrides(self):
        """--style / --voice khi đã có storyboard: ghi vào storyboard.json (nguồn sự thật) để lần sau vẫn giữ."""
        if self.want_narrative is not None:
            self.log("  ⚠ --narrative chỉ có tác dụng khi CHƯA có storyboard (lời đọc đã viết theo dạng cũ). "
                     "Muốn đổi: xoá storyboard.json để viết lại.")
        if self.want_style is None and self.want_voice is None:
            if self.want_flow is not None:
                self.log("  ⚠ --flow/--no-flow chỉ có tác dụng khi CHƯA có storyboard (kịch bản đã viết theo style cũ). "
                         "Muốn đổi: --style <id> hoặc xoá storyboard.json để viết lại.")
            return
        raw = sbm.load(self.proj)
        if self.want_style is not None and raw.get("style") != self.want_style:
            raw["style"] = self.want_style
            raw.pop("style_resolved", None)
            self.log(f"  · --style → storyboard.style = {self.want_style}")
        if self.want_voice is not None and raw.get("voice") != self.want_voice:
            raw["voice"] = self.want_voice
            raw.pop("voice_resolved", None)
            self.log(f"  · --voice → storyboard.voice = {self.want_voice}")
        sbm.save(self.proj, raw)
