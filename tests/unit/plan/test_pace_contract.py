import unittest

from vidlib.common import hook_sec, pace_cfg
from vidlib.plan import pace, story_lint


def _sb(words_per_shot, n, **kw):
    sb = {"story_film": True, "shots": [{"id": f"C{i:02d}", "vo": " ".join(["word"] * words_per_shot)} for i in range(n)]}
    sb.update(kw)
    return sb


class TestPaceContract(unittest.TestCase):
    def test_one_hook_number_everywhere(self):
        self.assertEqual(hook_sec(), pace_cfg()["hook_sec"])

    def test_profile_follows_script_length(self):
        self.assertEqual(pace.contract(_sb(6, 10))["profile"], "short")      # 60 từ ≈ 22 s
        self.assertEqual(pace.contract(_sb(8, 14))["profile"], "explainer")  # 112 từ ≈ 41 s
        self.assertEqual(pace.contract(_sb(10, 14))["profile"], "long")      # 140 từ ≈ 52 s

    def test_explicit_profile_wins(self):
        self.assertEqual(pace.contract(_sb(6, 10, length_profile="long"))["profile"], "long")

    def test_legacy_video_keeps_old_numbers(self):
        sb = _sb(6, 10)
        sb["story_film"] = False
        prof = {"name": "short", "shot_max_sec": 5.5}
        self.assertEqual(pace.apply(sb, prof), prof)

    def test_story_video_gets_contract_band(self):
        p = pace.apply(_sb(8, 12), {"name": "short"})
        self.assertEqual(p["shot_max_sec"], pace_cfg()["shot_max"])
        self.assertEqual(p["hook_max_sec"], hook_sec() + 1.5)

    def test_hook_clean_flags_hook_labels(self):
        sb = {"shots": [{"id": "C01", "vo": "Hi.", "code": {"params": {"labels": [{"text": "X"}]}}},
                        {"id": "C02", "vo": "Yo."}]}
        self.assertTrue(any("hook_clean" in i["where"] for i in story_lint.lint_hook_clean(sb)))
        sb["shots"][0]["code"]["params"]["labels"] = []
        self.assertEqual(story_lint.lint_hook_clean(sb), [])


if __name__ == "__main__":
    unittest.main()
