"""Pipeline stage group: audio."""
import os

from ... import audio as audiolib
from ... import (vcam)


class AudioStages:
    def s_audio(self):
        cues, gains = self.code_cues, None
        if self._flag_on("motion_director"):
            # D6: tiếng theo động tác (bước chân khớp gait, óc ách, cọ xát, count_stack, foley E4/E6) vào bảng cue,
            # giữ trần 3 tiếng/giây tính cả cue sẵn có; tiếng lặp nhỏ hơn và duck dưới lời đọc.
            from ...audio import action_sfx  # noqa: PLC0415
            from ...common import FPS  # noqa: PLC0415

            evs = action_sfx.plan_storyboard_sfx(self.csb, self.tl, fps=FPS)
            cues, gains = action_sfx.merge_into_cues(self.code_cues, evs, vo=self.vo)
            self.action_sfx_count = len(cues) - len(self.code_cues)
        self.mix = audiolib.mix(self.proj, self.csb, self.tl, self.vo, self.text_sfx, self.music,
                                os.path.join(self.work, "mix.wav"), cues, cue_gains=gains)
        lv = self.mix["levels"]
        self.head("audio", f"{len(self.mix['sfx'])} SFX · nhạc: {self.mix['music'] or 'không'}"
                           + (f" (dừng ở twist {self.mix['music_stop']:.2f}s)" if self.mix.get("music_stop") else "")
                           + f" · nhạc {lv.get('music_db_vs_voice', '—')} dB / SFX {lv.get('sfx_db_vs_voice', '—')} dB "
                             f"so với giọng (gated RMS) · mode {lv['mode']}")

    def _flag_on(self, name):
        """Cờ ở storyboard (ưu tiên) hoặc brand/motion_system.json (mặc định false)."""
        if name in (self.csb or {}):
            return bool(self.csb[name])
        from ...common import ROOT, load_json  # noqa: PLC0415

        return bool((load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}).get(name, False))

    def directions(self):
        sids = [s["id"] for s in self.csb["shots"] if s.get("mode_resolved") != "code"]
        return vcam.directions_from_clips(self.trims, self.ingested, sids)
