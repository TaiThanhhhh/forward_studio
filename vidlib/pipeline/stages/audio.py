"""Pipeline stage group: audio."""
import os

from ... import audio as audiolib
from ... import (vcam)


class AudioStages:
    def s_audio(self):
        self.mix = audiolib.mix(self.proj, self.csb, self.tl, self.vo, self.text_sfx, self.music,
                                os.path.join(self.work, "mix.wav"), self.code_cues)
        lv = self.mix["levels"]
        self.head("audio", f"{len(self.mix['sfx'])} SFX · nhạc: {self.mix['music'] or 'không'}"
                           + (f" (dừng ở twist {self.mix['music_stop']:.2f}s)" if self.mix.get("music_stop") else "")
                           + f" · nhạc {lv.get('music_db_vs_voice', '—')} dB / SFX {lv.get('sfx_db_vs_voice', '—')} dB "
                             f"so với giọng (gated RMS) · mode {lv['mode']}")

    def directions(self):
        sids = [s["id"] for s in self.csb["shots"] if s.get("mode_resolved") != "code"]
        return vcam.directions_from_clips(self.trims, self.ingested, sids)
