"""Pipeline stage group: publish."""
import os

from ... import (codeshot, qa)
from ...common import (ROOT, load_json, save_json, save_text)
from ..helpers import Stop


class PublishStages:
    def s_publish(self):
        path, warns = qa.write_publish(self.csb, self.p("publish.md"))
        for w in warns:
            self.log("  ⚠ " + w)
        self.notes += warns
        self.head("publish", os.path.relpath(path, ROOT))

    def s_deliver(self):
        """Gói theo nền tảng (Shorts/Reels/TikTok/16:9) — chỉ chạy khi cổng QA không đỏ (hoặc --accept-qa)."""
        from ... import deliver, manifest  # noqa: PLC0415
        ai = (getattr(self, "rights_report", None) or {}).get("ai") or {}
        res = deliver.build(self.proj, self.platforms, meta=manifest.metadata_tags(self.csb, ai), log=self.log, sb=self.csb)
        self.deliver_res = res
        reds = [f"{r['label']}: {row['label']} = {row['value']}" for r in res.values() for row in r["rows"]
                if row["level"] == "red"]
        self.head("deliver", " · ".join(f"{r['label']} {r['verdict']}" for r in res.values()))
        if reds and not self.accept_qa:
            raise Stop("qa_failed", "⛔ Gói nền tảng không đạt spec:\n  • " + "\n  • ".join(reds))
        self.append_publish_kit(res, ai)

    def append_publish_kit(self, res, ai):
        """publish.md: nhãn AI theo nền tảng (AUD-1201) + checklist trước khi đăng (AUD-1202) + đường dẫn gói."""
        p = self.p("publish.md")
        cur = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        cur = cur.split("\n## Nhãn AI", 1)[0].rstrip() + "\n"
        need = ai.get("need") or {}
        L = ["", "## Nhãn AI (bắt buộc kiểm trước khi đăng)", "",
             f"- Thành phần AI: {', '.join(ai.get('components') or []) or 'không (toàn bộ dựng bằng code)'}",
             f"- YouTube: {need.get('youtube', '—')}", f"- TikTok: {need.get('tiktok', '—')}",
             f"- Instagram: {need.get('instagram', '—')}"]
        if ai.get("description_line"):
            L.append(f"- Dòng cho mô tả: `{ai['description_line']}`")
        L += ["", "## Gói theo nền tảng", ""]
        for r in res.values():
            L.append(f"- **{r['label']}** ({r['verdict']}): `{r['video']}` · bìa `{r['cover']}`"
                     + (f" · `{r['caption']}`" if r.get("caption") else "")
                     + (" · `captions.srt`" if r["srt"] else "") + f" — {r['ai_label']}")
        L += ["", "## Checklist trước khi đăng", "",
              "- [ ] Xem hết video ở tốc độ thật, có tiếng (lỗi khựng, chữ sai, tiếng click)",
              "- [ ] Cổng QA không đỏ (`qa/report.html`); mục vàng đã đọc và chấp nhận",
              "- [ ] Bật nhãn AI theo đúng từng nền tảng (mục trên)",
              "- [ ] Tiêu đề ≤ 60 ký tự, mô tả 2 câu + nguồn/nhãn sự thật (True/Disputed/Hypothetical)",
              "- [ ] Bìa đúng nền tảng (gói ở trên), chữ trên bìa đọc được ở cỡ nhỏ",
              "- [ ] Phụ đề `.srt` đã tải lên (YouTube/TikTok)",
              "- [ ] Quyền sử dụng: không có mục đỏ trong `out/rights.json` (gói ElevenLabs/Flow đã xác nhận)",
              "- [ ] Ghi lại version đã đăng (`out/manifest.json → version`)", ""]
        save_text(p, cur + "\n".join(L))

    def s_version(self, verdict, keep=True):
        """out/manifest.json (+ version vNNN khi qua cổng) — AUD-1101/1102."""
        from ... import cost, manifest  # noqa: PLC0415
        for sid, st in (self.code_stats or {}).items():
            if isinstance(st, dict) and st.get("sec"):
                cost.record(self.proj, "render", engine=st.get("engine", "code"), sec=st["sec"], shot=sid)
        if getattr(self, "board_stats", None) and self.board_stats.get("sec"):
            cost.record(self.proj, "render", engine="board", sec=self.board_stats["sec"])
        gate = getattr(self, "gate", {}) or {}
        qa_info = {"verdict": verdict, "accepted_by_hand": bool(self.accept_qa and verdict == "red"),
                   **{k: v for k, v in gate.items() if k in ("red", "yellow", "green", "red_items")}}
        extra = {"deliver": {k: v["verdict"] for k, v in (getattr(self, "deliver_res", None) or {}).items()},
                 "provenance": (getattr(self, "rights_report", None) or {}).get("ai")}
        kw = {"plan": load_json(self.p("plan.json"), {}), "qa": qa_info, "cost": cost.summary(self.proj),
              "engine_rev": codeshot.engine_rev(), "extra": extra}
        if not keep:
            save_json(self.p("out", "manifest.json"), manifest.build(self.proj, self.csb, **kw))
            return None
        v, m = manifest.write(self.proj, self.csb, **kw)
        save_json(self.p("out", "provenance.json"), {"version": v, "ai": extra["provenance"],
                                                     "git": m["git"], "tool": m["versions"]["tool"]})
        self.head("version", f"{v} · out/versions/{v}/ · manifest + provenance")
        return v
