"""Tiếng foley đi theo hành động mô phỏng và reveal (config/action_sfx.json)."""
import json
import os
import unittest

from vidlib.audio import action_sfx
from vidlib.common import ROOT


def _shot(sid, vo, props, sec=2.4, look="film_day", **params):
    return {"id": sid, "vo": vo, "target_sec": sec, "segment_look": look, "mode": "code",
            "code": {"scene": "stage", "params": {"segment_look": look, "props": props, **params}}}


class TestFoley(unittest.TestCase):
    def test_sim_and_reveal_foley_events(self):
        props = [{"id": "jug", "type": "box", "prop_actions": [
            {"action": "pour", "u": 0.1}, {"action": "splash", "u": 0.3}, {"action": "foam_on", "u": 0.5},
            {"action": "steam", "u": 0.7}, {"action": "burn", "u": 0.9}]}]
        sh = _shot("C01", "", props, sec=6.0, reveals=[{"type": "cut_reveal", "of": "jug", "u": [0.2, 0.7]}])
        ev = action_sfx.plan_shot_sfx(sh, t_start=0.0, dur_sec=6.0)
        by = {e["reason"]: e["sfx"] for e in ev}
        self.assertEqual(by["prop_action_pour"], "splash")
        self.assertEqual(by["prop_action_splash"], "splash")
        self.assertEqual(by["prop_action_foam_on"], "bubbles")
        self.assertEqual(by["prop_action_steam"], "sizzle")
        self.assertEqual(by["prop_action_burn"], "sizzle")
        self.assertEqual(by["reveal_cut_reveal"], "snap")
        t = {e["reason"]: e["t"] for e in ev}
        self.assertAlmostEqual(t["reveal_cut_reveal"], 1.2, places=2)

    def test_every_sim_action_has_foley(self):
        cfg = action_sfx.load_config()["actions"]
        with open(os.path.join(ROOT, "config", "prop_actions.json"), encoding="utf-8") as fh:
            acts = json.load(fh)["actions"]
        sims = [k for k, v in acts.items() if v.get("kind") == "sim" or v.get("sim_kind")]
        self.assertTrue(sims)
        for a in sims + ["cut_reveal", "xray_reveal", "micro_zoom"]:
            self.assertIn(a, cfg, a)
        from vidlib.audio import sfx  # noqa: PLC0415
        lib = set(sfx.DESCRIPTIONS) if hasattr(sfx, "DESCRIPTIONS") else None
        if lib:
            for a in sims:
                self.assertIn(cfg[a]["sfx"], lib)


if __name__ == "__main__":
    unittest.main()
