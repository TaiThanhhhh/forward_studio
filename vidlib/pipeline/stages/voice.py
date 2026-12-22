"""Pipeline stage group: voice."""
import glob
import os

from ... import audio as audiolib
from ... import (boardplan, codeshot, fakes, ingest, timeline, tts, vo, voices)
from ...common import (BRAND_DIR, CONFIG_DIR, ROOT, channel, env, load_json, save_json)
from ..helpers import _board_src_fp, _fp, code_rev


class VoiceStages:
    def s_voice(self):
        """Lời đọc: VO người dùng (audio/vo.*) được giữ nguyên; không có thì tạo bằng ElevenLabs (có cache)."""
        lines = vo.vo_lines(self.csb)
        if not lines:
            return
        kind, src = vo.find_vo(self.proj, len(lines))
        made_by_tts = bool(src and kind == "single" and tts.load_alignment(self.proj, src))
        if kind and not made_by_tts:
            self.head("voice", f"dùng lời đọc có sẵn: {os.path.relpath(src if isinstance(src, str) else src[0], self.proj)}")
            return
        if self.dry and not made_by_tts:
            fakes.make_vo(self.p("audio", "vo.wav"), [ln["text"] for ln in lines])
            self.log("  · dry-run: sinh lời đọc giả → audio/vo.wav (không gọi ElevenLabs)")
            return
        provider_pref = (env("TTS_PROVIDER") or os.environ.get("TTS_PROVIDER") or "elevenlabs").strip().lower()
        voice_id = str((self.csb.get("voice_resolved") or {}).get("id") or "")
        use_edge = provider_pref == "edge" or voice_id.startswith("edge:")
        if not use_edge and not env(tts.voice_cfg().get("api_key_env", "ELEVENLABS_API_KEY")):
            if made_by_tts:
                self.log("  ⚠ không có ELEVENLABS_API_KEY — giữ audio/vo.mp3 cũ (có thể lệch lời mới)")
                return
            self.notes.append("Không có lời đọc: thiếu ELEVENLABS_API_KEY và chưa có audio/vo.*.")
            self.log("  ⚠ không có ELEVENLABS_API_KEY và chưa có audio/vo.* → dựng không có lời đọc")
            return
        ap = tts.synthesize(self.proj, [{"text": ln["raw"], "beat": ln["beat"]} for ln in lines], log=self.log,
                            force=self.tts_force, voice=self.csb.get("voice_resolved"),
                            rate_delta=voices.vo_cfg(self.csb).get("edge_rate_delta", 0))
        a = load_json(ap, {})
        who = (f"Edge Neural TTS {a.get('provider_voice')} (dự phòng, thay giọng {voices.short(a.get('voice') or {})})"
               if a.get("provider") == "edge_tts" else
               f"ElevenLabs {a.get('model_id')} · giọng {voices.short(a.get('voice') or {})}")
        self.head("voice", f"{who} · {a.get('duration', 0):.1f}s · {a.get('words_per_sec')} từ/giây")

    def qa_fp(self, fp):
        """Dấu "đã qua QA" = đầu vào của bản dựng + mã QA (U7). Tắt `shot_cache` → như cũ (mã QA đã nằm trong fp)."""
        from ...render import shotcomp  # noqa: PLC0415
        return _fp(fp, code_rev("qa", "publish")) if shotcomp.enabled(self.csb) else fp

    def render_inputs_fp(self):
        # Lời đọc sinh ra (vo.*) không nằm trong dấu vân tay: nó được quyết định bởi csb + config/voice.json (đã có ở
        # đây) → lần chạy sau TTS không render lại vô cớ (AUD-202). Chỉ âm thanh người dùng đưa vào (nhạc…) được tính.
        user_audio = sorted(f for f in glob.glob(self.p("audio", "*")) if not os.path.basename(f).startswith("vo"))
        from ...render import shotcomp, shotdeps  # noqa: PLC0415
        if shotcomp.enabled(self.csb) and shotdeps.enabled():        # U1/U7: chỉ mã + file engine mà video này dùng
            code, eng = code_rev("plan", "voice", "render", "compose"), shotdeps.current(self.work) or codeshot.engine_rev()
        else:
            code, eng = code_rev(), codeshot.engine_rev()
        return _fp(self.csb, load_json(os.path.join(self.work, "trim.json"), {}), *user_audio, _board_src_fp(),
                   code, os.path.join(CONFIG_DIR, "voice.json"),
                   os.path.join(CONFIG_DIR, "channel.json"), os.path.join(CONFIG_DIR, "mix.json"), BRAND_DIR,
                   os.path.join(ROOT, "styles"), os.path.join(ROOT, "assets", "brand"), os.path.join(ROOT, "assets", "sfx"),
                   eng, sorted(os.listdir(ingest.ingest_dir(self.proj)))
                   if os.path.isdir(ingest.ingest_dir(self.proj)) else [])

    def s_assemble(self):
        self.vo = vo.process(self.proj, self.csb, log=self.log)
        beats = None
        self.music = audiolib.music_file(self.proj)
        self.bpm = None
        if self.music:
            m = audiolib.sfxlib.decode(self.music, mono=True)
            self.bpm, beats = audiolib.detect_beats(m, channel()["audio"]["sample_rate"])
        o = self.csb.get("outro", {})
        if self.is_loop_frame_outro():
            outro_sec = max(1.0, min(1.5, float(o.get("loop_frame_sec") or channel()["outro"].get("loop_frame_sec", 1.2))))
        elif self.is_loop_outro():
            outro_sec = 0.0
        else:
            outro_sec = channel()["outro"]["duration_sec"] if o.get("enabled", True) else 0.0
        if self.spine() and outro_sec:
            outro_sec = boardplan.cfg().get("outro_sec", outro_sec)
        self.tl = timeline.build(self.csb, self.vo, beats, outro_sec)
        from ...render import shotcomp, timeline_lock  # noqa: PLC0415
        if shotcomp.enabled(self.csb) and not self.spine():
            timeline_lock.apply(self.work, self.tl, self.csb, self.vo, log=self.log)
        if self.spine():  # một camera liên tục: không còn điểm cắt — chuyển cảnh là camera/flash/glitch của board
            for seg in self.tl["segments"]:
                seg["transition"] = "glitch" if seg["sid"] == "OUTRO" else (
                    "flash" if seg["transition"] == "flash" else "cut")
        self.notes += self.tl["notes"]
        save_json(os.path.join(self.work, "timeline.json"), self.tl)
        self.head("assemble", f"{self.tl['duration']:.1f}s · {len(self.tl['segments'])} đoạn · "
                              f"{self.tl['auto_punches']} punch-in tự chèn"
                  + (f" · nhạc {self.bpm} BPM" if self.bpm else "")
                  + (f" · VO ({self.vo['timing']})" if self.vo else " · không VO"))
