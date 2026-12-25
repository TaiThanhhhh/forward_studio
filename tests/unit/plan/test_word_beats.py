"""D-047 — nhịp theo từ trong một cú máy liền: vật, số chạy và cảm xúc phải đổi đúng lúc từ được đọc."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT
from vidlib.plan import facts, wordsync
from vidlib.render import codeshot, hud

JS = """
const { stateAt, MOODS } = await import(process.argv[1]);
const K = [
  { f: 0, mood: 'calm' }, { f: 30, mood: 'surprise', act: 'flinch' }, { f: 90, mood: 'joy', arms: 'fist' },
];
const pick = (f) => {
  const s = stateAt(K, f, 30);
  return { brow: s.brow, smile: s.smile, act: Math.abs(s.act[0]), arms: s.arms };
};
const out = { calm: pick(29), wow: pick(80), joy: pick(150), hit: pick(33), again: pick(33) };
console.log(JSON.stringify({ ...out, moods: Object.keys(MOODS) }));
"""


def film():
    """Hai cảnh trong một cú máy; tim tăng khi đọc 'climbs', người giật mình ở 'hundred'."""
    keys = [{"shot": "C01", "word": "rest", "v": 0}, {"shot": "C02", "word": "climbs", "v": 1}]
    react = [{"shot": "C02", "word": "hundred", "mood": "surprise"}]
    take = {"props": [{"id": "man", "type": "belt_runner", "tracks": {"o2": keys}, "react": react}]}
    shots = [
        {"id": "C01", "vo": "Your heart is at rest.", "target_sec": 2, "code": {"params": {"take": "T1"}}},
        {"id": "C02", "vo": "Then it climbs past one hundred.", "target_sec": 3, "code": {"params": {"take": "T1"}}},
    ]
    return {"takes": {"T1": take}, "shots": shots}


SEGS = {"C01": {"start_f": 0, "n": 60}, "C02": {"start_f": 60, "n": 91}}
SPOKEN = {
    "C01": [{"w": "Your", "start": 0.0, "end": 0.2}, {"w": "rest", "start": 1.0, "end": 1.4}],
    "C02": [{"w": "climbs", "start": 0.9, "end": 1.2}, {"w": "hundred", "start": 2.0, "end": 2.4}],
}


class WordBeats(unittest.TestCase):
    def test_keys_land_on_the_spoken_word_of_their_own_shot(self):
        sb = film()
        lead = wordsync.default_lead_frames()
        for shot in sb["shots"]:  # dựng cảnh nào thì mốc của cả cú máy cũng phải như nhau, không lấy lời của cảnh đang dựng
            p = codeshot.take_shot(sb, shot, SEGS, locked=SPOKEN)["code"]["params"]["props"][0]
            self.assertAlmostEqual(p["tracks"]["o2"][0]["u"], (30 - lead) / 59, 4)
            self.assertAlmostEqual(p["tracks"]["o2"][1]["u"], (27 - lead) / 90, 4)
            self.assertAlmostEqual(p["react"][0]["u"], (60 - lead) / 90, 4)
        self.assertNotIn("u", sb["takes"]["T1"]["props"][0]["react"][0])  # storyboard không bị sửa

    def test_guess_keeps_word_order_without_a_voice(self):
        marks = wordsync.guess_marks("Then it climbs past one hundred.", 3)
        self.assertEqual([m["w"] for m in marks][-1], "hundred.")
        self.assertTrue(all(a["end"] <= b["start"] for a, b in zip(marks, marks[1:])))
        self.assertLessEqual(marks[-1]["end"], 3)

    def test_wrong_word_is_an_error_not_a_guess(self):
        sb = film()
        sb["takes"]["T1"]["props"][0]["react"][0]["word"] = "banana"
        with self.assertRaises(wordsync.WordSyncError):
            wordsync.place_take_words(sb["takes"], sb["shots"], SEGS)
        self.assertTrue(any(i["level"] == "error" and "banana" in i["msg"] for i in wordsync.lint_storyboard(sb)))

    def test_rolling_label_must_stop_on_a_known_number(self):
        chip = {"type": "label_chip", "text": "167 BPM", "values": [{"v": 132}, {"v": 167}]}
        shown = facts.shown_numbers({"code": {"scene": "stage", "params": {"props": [chip]}}})
        self.assertEqual({x for x, _ in shown}, {167.0})
        chip["values"][-1]["v"] = 190  # số dừng khác chữ → phải lộ ra để bị đối chiếu với claim
        shown = facts.shown_numbers({"code": {"scene": "stage", "params": {"props": [chip]}}})
        self.assertIn(190.0, {x for x, _ in shown})
        clock = {"type": "label_chip", "text": "2:00", "values": [{"v": 0}, {"v": 120}]}
        shown = facts.shown_numbers({"code": {"scene": "stage", "params": {"props": [clock]}}})
        self.assertEqual({x for x, _ in shown}, {2.0})

    def test_untitled_closeup_has_no_title_to_overlap(self):
        sb = {"shots": [{"id": "C01"}, {"id": "C02", "story_hud": False}, {"id": "C03"}]}
        steps = {"steps": [{"shot": "C01", "text": "The fall"}]}
        shown = [hud.resolve_chapter_step(sb, steps, s["id"])["text"] for s in sb["shots"]]
        self.assertEqual(shown, ["THE FALL", "", "THE FALL"])

    def test_moods_hold_until_the_next_word_and_acts_play_once(self):
        react = "file:///" + os.path.join(ROOT, "engines", "three", "props", "react.js").replace("\\", "/")
        run = subprocess.run(
            ["node", "--input-type=module", "-e", JS, react],
            capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=False,
        )  # fmt: skip
        self.assertEqual(run.returncode, 0, run.stderr)
        s = json.loads(run.stdout)
        self.assertEqual(s["calm"]["brow"], 0)
        self.assertAlmostEqual(s["wow"]["brow"], 1, 3)
        self.assertAlmostEqual(s["wow"]["act"], 0, 3)  # giật mình một lần rồi thôi
        self.assertGreater(s["hit"]["act"], 0.05)
        self.assertEqual(s["hit"], s["again"])  # cùng frame → cùng dáng
        self.assertAlmostEqual(s["joy"]["smile"], 1, 3)
        self.assertEqual(s["joy"]["arms"], [{"name": "fist", "w": 1}])
        self.assertGreaterEqual(len(s["moods"]), 10)


if __name__ == "__main__":
    unittest.main()
