"""Pipeline stage group: render."""
import os
import time

from ... import (boardplan, codeshot, mix, render, textfx, thumbs, vcam)
from ...common import (ROOT, duration_profile, load_json,
                       save_json)
from ..helpers import Stop


class RenderStages:
    def s_code(self):
        if self.board and not self.spine():
            self.board_shot_frames()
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
        for sid in self.code_jobs:
            seg = next(s for s in self.tl["segments"] if s["sid"] == sid)
            if codeshot.have_all(self.proj, sid, seg["n"]):
                continue
            if bud and bud.applied:
                jp = self.code_jobs[sid]
                job = load_json(jp, {})
                if bud.apply(job):
                    save_json(jp, job)
            self.log(f"  · render shot code {sid}: {seg['n']} frame")
            t0 = time.time()
            st = codeshot.render_shot(self.proj, sid, log=self.log)
            self.code_stats[sid] = st
            if bud:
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
        if self.spine():
            from engines.board import render as brender  # noqa: PLC0415
            from ... import autocaptions  # noqa: PLC0415
            boardplan.media_sources(self.proj, self.csb, self.tl, self.trims, self.ingested, extract=True, log=self.log)
            bc = boardplan.cfg()
            prof = duration_profile(self.csb)
            is_deep = prof["name"] == "deep"
            b_crf = prof.get("board_crf", bc.get("crf", 19)) if is_deep else bc.get("crf", 19)
            b_rate = prof.get("board_maxrate", bc.get("maxrate", "10M")) if is_deep else bc.get("maxrate", "10M")
            cap_preset = getattr(self, "cap_preset", None) or autocaptions.resolve_preset(
                self.csb, self.want_captions, self.sb["style_resolved"]
            )
            cap_cfg = (
                {"vo": self.vo, "preset": cap_preset, "style": self.sb["style_resolved"]}
                if cap_preset != "off" and self.vo
                else None
            )
            st = brender.render_full(
                self.board_path, vid, workers=bc.get("workers", 0), crf=b_crf,
                captions=cap_cfg, maxrate=b_rate,
            )
            self.board_stats = st
            save_json(os.path.join(self.work, "board_stats.json"), st)
            self.render_events = []
            self.rinfo = {"kinds": {"board": len(self.board["items"])}, "samples": [], "first_frame": None, "stills": []}
            self.loud = mix.master(vid, os.path.join(self.work, "mix.wav"), final)
            self.head("render", f"{os.path.relpath(final, ROOT)} · engine board {st['workers']} tiến trình · "
                                f"{st['sec_per_frame']} s/frame · {self.loud['output_lufs']} LUFS / TP "
                                f"{self.loud['output_tp']} dBTP")
            return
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
        self.thumbs, sheet = thumbs.make_all(self.proj, self.csb, self.trims, self.ingested)
        self.head("thumbnails", f"{len(self.thumbs)} biến thể · {os.path.relpath(sheet, ROOT)}")
