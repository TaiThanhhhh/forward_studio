"""Pipeline stage group: render."""
import os
import time

from ... import (codeshot, mix, render, textfx, thumbs, vcam)
from ...common import (ROOT, load_json,
                       save_json)
from ..helpers import Stop, _fp


class RenderStages:
    def s_code(self):
        from ...render import budget as budget_mod  # noqa: PLC0415
        from ...render import shotcomp, shotstore  # noqa: PLC0415
        if shotcomp.enabled(self.csb):
            wait = shotstore.unapproved(self.work, self.code_jobs)
            if wait and shotstore.cfg().get("final_needs_approval"):
                raise Stop("look_check", f"⛔ Chưa duyệt nháp / còn lỗi: {', '.join(wait)}. Xem rồi chạy: "
                                         f"python studio.py shot {self.slug} {' '.join(wait)} --approve")
            if wait:
                self.log(f"  ⚠ shot chưa duyệt hoặc còn ghi lỗi: {', '.join(wait)}")
        bud = budget_mod.Budget() if budget_mod.enabled(self.csb) else None     # F2: chỉ khi cờ preview_first
        todo = [s["sid"] for s in self.tl["segments"]
                if s["sid"] in self.code_jobs and not codeshot.have_all(self.proj, s["sid"], s["n"])]
        if todo and not bud:
            self.log(f"  · render {len(todo)} shot code: {', '.join(todo)}")
            self.code_stats.update(codeshot.render_shots(self.proj, todo, log=self.log))
            todo = []
        for sid in todo:                                       # có ngân sách: từng shot một để kịp hạ bậc giữa chừng
            seg = next(s for s in self.tl["segments"] if s["sid"] == sid)
            if bud.applied:
                jp = self.code_jobs[sid]
                job = load_json(jp, {})
                if bud.apply(job):
                    save_json(jp, job)
            self.log(f"  · render shot code {sid}: {seg['n']} frame")
            t0 = time.time()
            st = codeshot.render_shot(self.proj, sid, log=self.log)
            self.code_stats[sid] = st
            step = bud.observe(sid, time.time() - t0, seg["n"] / 30.0)
            if step:
                self.log(f"  ⚠ vượt ngân sách render → {budget_mod.STEP_VI[step]}")
        if bud:
            for ln in bud.log_lines():
                self.log("  " + ln)
            budget_mod.write_production(self.proj, "render_budget", bud.to_dict())
        if self.code_jobs:
            done = {k: v for k, v in self.code_stats.items() if v.get("sec_per_frame")}
            msg = ", ".join(f"{k} {v['rendered']}f {v['sec_per_frame']}s/f×{v['workers']}w" for k, v in done.items())
            self.head("code", f"{len(self.code_jobs)} shot code" + (f" · {msg}" if msg else " · đã có đủ frame (RESUME)"))
            save_json(os.path.join(self.work, "code_stats.json"), self.code_stats)

    def s_render(self):
        final = self.p("out", "final.mp4")
        vid = os.path.join(self.work, "video.mp4")
        if not getattr(self, "cams", None):
            self.cams = vcam.plan(self.tl, self.csb, [(x["t"], x["name"]) for x in self.mix["sfx"]], self.directions())
        layer, cap_layer = self.compose_layers()
        from ...render import shotcomp  # noqa: PLC0415
        cache_on = shotcomp.enabled(self.csb)
        args = (self.proj, self.csb, self.tl, layer, self.trims, self.ingested, self.cams, vid)
        self.rinfo = (shotcomp.render(*args, captions=cap_layer, log=self.log) if cache_on
                      else render.render(*args, captions=cap_layer))
        if cache_on:
            from ..shot_cli import record_inputs  # noqa: PLC0415
            record_inputs(self)
            if len(self.rinfo["built"]) == self.rinfo["pieces"] and self.code_jobs and not self.code_stats:
                self.log("  · thay đổi áp dụng toàn video (màu, phụ đề, font, mã ghép): chỉ ghép lại, không vẽ lại 3D")
        _cl = getattr(cap_layer, "inner", cap_layer)
        if getattr(_cl, "subject_map", None):
            save_json(os.path.join(self.work, "caption_subject.json"), _cl.subject_overlap_report())
        self.loud = mix.master(vid, os.path.join(self.work, "mix.wav"), final)
        self.head("render", f"{os.path.relpath(final, ROOT)} · nguồn {self.rinfo['kinds']} · "
                            f"{self.loud['output_lufs']} LUFS / TP {self.loud['output_tp']} dBTP "
                            f"(gain {self.loud['gain_db']} dB)")

    def compose_layers(self, code_dir_of=None):
        """(lớp chữ text_fx, lớp phủ phụ đề + pill chương) của bản ghép. `code_dir_of`: dự án chứa meta.json của các shot
        (mặc định chính nó)."""
        self.render_events = textfx.build_events(self.csb, self.tl, self.vo, getattr(self, "analyses", {}), self.trims,
                                                 self.sb["style_resolved"])
        layer = textfx.Layer(self.csb, self.render_events)
        from ... import autocaptions  # noqa: PLC0415

        cap_preset = getattr(self, "cap_preset", None) or autocaptions.resolve_preset(
            self.csb, self.want_captions, self.sb["style_resolved"]
        )
        cap_layer = (autocaptions.Layer(self.vo, cap_preset, self.sb["style_resolved"], sb=self.csb)
                     if cap_preset != "off" else None)
        from ...plan import story_film as _sf  # noqa: PLC0415
        if cap_layer is not None and _sf.enabled(self.csb, load_json(os.path.join(ROOT, "brand", "motion_system.json"), {})):
            from ...render import subject_map as _smap  # noqa: PLC0415
            cap_layer.subject_map = _smap.load(code_dir_of or self.proj, self.tl.get("segments") or [], sb=self.csb) or None
        from ...render import hud as _hud  # noqa: PLC0415
        return layer, _hud.with_chapter_pill(cap_layer, self.csb, self.tl)   # C4: pill chương cho shot không phải html

    def s_thumbnails(self):
        rec_p, sheet = self.p("work", "thumbs.json"), self.p("thumbnails", "contact-sheet.png")
        fp, rec = _fp("thumbs", self.render_inputs_fp()), load_json(rec_p, None) or []
        if rec and self.fresh("thumbnails", fp, [sheet] + [self.p(f) for m in rec for f in m["files"]]):
            self.thumbs = rec
            self.head("thumbnails", f"{len(rec)} biến thể · đã mới nhất")
            return
        self.thumbs, sheet = thumbs.make_all(self.proj, self.csb, self.trims, self.ingested)
        save_json(rec_p, self.thumbs)
        self.mark("thumbnails", fp)
        self.head("thumbnails", f"{len(self.thumbs)} biến thể · {os.path.relpath(sheet, ROOT)}")
