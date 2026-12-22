"""Pipeline orchestrator (Run): state, fingerprints, exit codes, and stage dispatch."""
import os

from .. import codeshot, ingest, timeline
from ..common import ROOT, load_json, save_json, save_text, valid_media
from .helpers import (ALIASES, EXIT, STAGES, Stop, _board_src_fp, _fp, code_rev, list_models, open_file,  # noqa: F401
                      project_for, resolve_stage, status, textstyle_cache_clear)
from .stages.audio import AudioStages
from .stages.flow import FlowStages
from .stages.plan import PlanStages
from .stages.preview import PreviewStages
from .stages.publish import PublishStages
from .stages.qa import QAStages
from .stages.render import RenderStages
from .stages.storyboard import StoryboardStages
from .stages.text import TextStages
from .stages.voice import VoiceStages


class Run(PlanStages, StoryboardStages, FlowStages, VoiceStages, TextStages,
          AudioStages, PreviewStages, RenderStages, QAStages, PublishStages):
    def __init__(self, arg, frm=None, only=None, dry=False, model=None, ai=None, yes=False, no_open=False, log=print,
                 look_ok=False, tts_force=False, style=None, voice=None, flow=None, narrative=None, accept_qa=False,
                 platforms=None, captions=None, archetype=None, length=None, animatic=False, sample=False,
                 hook_variant=None, brief_output=False):
        self.proj, self.idea, self.new = project_for(arg)
        self.slug = os.path.basename(self.proj)
        self.frm, self.only = resolve_stage(frm), resolve_stage(only)
        self.dry, self.model, self.ai, self.yes, self.no_open = dry, model, ai, yes, no_open
        self.look_ok, self.tts_force = look_ok, tts_force
        self.want_animatic = bool(animatic) or self.only == "animatic"
        self.want_sample = bool(sample) or self.only == "sample"
        self.hook_variant = hook_variant
        self.brief_output = bool(brief_output)
        self.want_style, self.want_voice, self.want_flow = style, voice, flow   # cờ --style / --voice / --flow|--no-flow
        self.want_narrative = narrative                                       # cờ --narrative
        self.want_archetype = archetype                                       # cờ --archetype (Vòng 13)
        self.want_length = length                                             # cờ --length short|deep (Vòng 18)
        self.want_captions = captions                  # cờ --captions (capcut_pop/pill/box, vox_highlight, off)
        self.accept_qa = accept_qa                     # --accept-qa: người làm duyệt tay video bị cổng QA chặn
        self.platforms = platforms                     # --platforms youtube_shorts,tiktok… (mặc định delivery.default)
        self._raw_log = log
        self.log = self._brief_log if self.brief_output else log
        self.work = os.path.join(self.proj, "work")
        self.state_path = os.path.join(self.work, "state.json")
        self.state = load_json(self.state_path, {})
        self.notes = []
        self.code_stats = {}
        self.code_cues = []

    # ---------------------------------------------------------------- helpers
    def p(self, *a):
        return os.path.join(self.proj, *a)

    def forced(self, stage):
        if self.only:
            return stage == self.only
        return bool(self.frm) and STAGES.index(stage) >= STAGES.index(self.frm)

    def after_only(self, stage):
        """True nếu --only đã xong và stage này nằm SAU nó → dừng."""
        if not self.only:
            return False
        return STAGES.index(stage) >= STAGES.index(self.only)

    def fresh(self, stage, fp, outputs):
        """Đã làm với đúng đầu vào này VÀ đầu ra còn dùng được (không chỉ "tồn tại": file 48 byte sau khi bị ngắt
        không còn được coi là mới — AUD-203/805)."""
        return (not self.forced(stage) and self.state.get(stage) == fp
                and all(valid_media(o) for o in outputs))

    def mark(self, stage, fp):
        self.state[stage] = fp
        save_json(self.state_path, self.state)

    def _brief_log(self, msg):
        s = str(msg or "")
        if any(s.startswith(p) for p in ("⛔", "✖", "✔", "::stage=", "[BRIEF]", "  ⛔")):
            self._raw_log(s)

    def head(self, stage, msg=""):
        if self.brief_output and stage not in ("qa", "look", "pack"):
            return
        self.log(f"▶ {stage}{(' · ' + msg) if msg else ''}")

    def ingested(self, sid):
        p = ingest.ingested(self.proj, sid)
        return p if os.path.exists(p) else None

    def code_shots(self):
        return [s for s in self.csb["shots"] if s.get("mode_resolved") == "code" and codeshot.is_3d(s)]

    def is_loop_outro(self):
        return timeline.is_seamless_loop(getattr(self, "csb", None) or getattr(self, "sb", None))

    def is_loop_frame_outro(self):
        from ..common import channel  # noqa: PLC0415

        o = (getattr(self, "csb", None) or getattr(self, "sb", None) or {}).get("outro") or {}
        mode = o.get("mode") or (channel().get("outro") or {}).get("mode", "card")
        return str(mode).lower() == "loop_frame" and o.get("enabled", True) is not False

    def outro_code(self):
        o = self.csb.get("outro", {})
        if self.is_loop_frame_outro() and not self.spine():
            return True
        return (o.get("enabled", True) and o.get("mode", "code") in ("code", "card")
                and not self.is_loop_outro() and not self.spine())

    def spine(self):
        return self.sb.get("assembly_resolved") == "board_spine"

    def board_ids(self):
        return [s["id"] for s in self.csb["shots"] if codeshot.is_board(s)]

    # ---------------------------------------------------------------- run
    def run(self):
        if self.dry:      # dự án chạy thử: ghi dấu NGAY để UI "Chạy tiếp" giữ chế độ giả (không gọi ElevenLabs)
            os.makedirs(self.work, exist_ok=True)
            save_text(self.p("work", "DRYRUN"), "dry-run (dữ liệu giả)")
        try:
            self.s_idea()
            self.s_storyboard()
            self.s_prompts()
            if self.after_only("prompts"):
                return self.finish("done")
            self.s_page()
            if self.after_only("page"):
                return self.finish("done")
            self.s_clips()
            self.s_ingest()
            self.s_trim()
            self.s_page(quiet=True)  # cập nhật trạng thái clip/seed trên trang
            if self.after_only("trim"):
                return self.finish("done")
            fp = self.render_inputs_fp()
            final = self.p("out", "final.mp4")
            heavy = STAGES[STAGES.index("voice"):]
            if self.only == "thumbnails":
                self.trims = getattr(self, "trims", {})
                self.s_thumbnails()
                return self.finish("done")
            from .. import lean  # noqa: PLC0415 — vòng 23: đầu ra gọn (qa/ đã dọn → dấu "xong" là out/post.md)
            done_mark = self.p("out", "post.md") if lean.enabled() and not self.dry else self.p("qa", "report.html")
            qfp = self.qa_fp(fp)
            if (self.fresh("render", fp, [final, done_mark]) and self.state.get("qa") == qfp
                    and not any(self.forced(s) for s in heavy) and not self.tts_force):
                self.head("render", "đã mới nhất + đã qua cổng QA — bỏ qua (dùng --from render để làm lại)")
                return self.finish("done")
            self.s_voice()
            self.s_assemble()
            self.s_text()
            if self.after_only("text"):
                return self.finish("done")
            self.s_outro()
            self.s_audio()
            if self.after_only("audio"):
                return self.finish("done")
            if self.want_animatic:
                self.s_animatic()
            if self.want_sample:
                self.s_sample()
            self.s_look()
            if self.after_only("look"):
                return self.finish("done")
            self.s_code()
            if self.after_only("code"):
                return self.finish("done")
            self.s_render()
            self.mark("render", fp)
            if self.after_only("render"):
                return self.finish("done")
            self.s_thumbnails()
            verdict = self.s_qa()
            try:                                                    # F3: production.json (chỉ khi cờ flag_experiments)
                from ..publish import experiments  # noqa: PLC0415
                experiments.record_run(self)
            except Exception as ex:  # noqa: BLE001
                self.log(f"  ⚠ không ghi được production.json: {ex}")
            if verdict == "red" and not self.accept_qa:
                self.state.pop("qa", None)                          # lần sau vẫn chạy lại QA (AUD-902)
                save_json(self.state_path, self.state)
                self.s_version(verdict, keep=False)
                reds = self.gate["red_items"]
                raise Stop("qa_failed", "⛔ Cổng QA ĐỎ — chưa xuất publish.md / gói nền tảng:\n  • " + "\n  • ".join(reds)
                           + f"\n  Xem {os.path.relpath(self.p('qa', 'report.html'), ROOT)}. Sửa rồi chạy lại; hoặc "
                           "duyệt tay bằng --accept-qa (ghi vào manifest).")
            self.mark("qa", qfp)
            if self.after_only("qa"):
                return self.finish("done")
            self.s_publish()
            if lean.enabled() and not self.dry:             # vòng 23: một file MP4 cho mọi nền tảng + bìa 9:16 + post.md
                self.s_version(verdict, keep=False)
                word = {"green": "XANH", "yellow": "VÀNG", "red": "ĐỎ (duyệt tay)"}[verdict]
                res = lean.pack(self.proj, self.csb, word, log=self.log)
                self.head("pack", f"out/final.mp4 · out/cover-9x16.jpg · out/captions.srt · out/post.md "
                                  f"(dọn {res['freed'] / 1e6:.0f} MB)")
                return self.finish("done")
            self.s_deliver()
            self.s_version(verdict)
            return self.finish("done")
        except Stop as st:
            self.log(str(st))
            return self.finish(st.stage)

    def finish(self, stage):
        if self.brief_output:
            imgs = [
                os.path.relpath(p, ROOT) for p in (
                    self.p("qa", "look", "sheet.jpg"),
                    self.p("out", "cover-9x16.jpg"),
                    self.p("qa", "report.html"),
                    self.p("out", "final.mp4"),
                ) if os.path.exists(p)
            ]
            gate = getattr(self, "gate", None) or {}
            qa_str = (
                f"{gate.get('red', 0)} đỏ · {gate.get('yellow', 0)} vàng · {gate.get('green', 0)} xanh"
                if gate else "chưa chạy QA"
            )
            self._raw_log(f"[BRIEF] {self.slug} · stage={stage} · QA: {qa_str} · files: {', '.join(imgs) or '—'}")
        elif stage == "done":
            final = self.p("out", "final.mp4")
            if os.path.exists(final):
                self.log(f"✔ Xong: {final}")
        self._raw_log(f"::stage={stage} project={self.proj}")
        return EXIT.get(stage, 1)
