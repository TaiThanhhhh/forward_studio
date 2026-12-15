"""PHẦN E6 — Nhịp film_day + nguyên nhân→hậu quả + QA VÀNG effect_missing + foley mô phỏng/reveal."""

import copy
import json
import os
import unittest

from vidlib.audio import action_sfx
from vidlib.common import ROOT
from vidlib.plan import film_pacing, storyboard
from vidlib.qa import qagate
from vidlib.qa.runner import resolve_id


def _shot(sid, vo, props, sec=2.4, look="film_day", **params):
    return {"id": sid, "vo": vo, "target_sec": sec, "segment_look": look, "mode": "code",
            "code": {"scene": "stage", "params": {"segment_look": look, "props": props, **params}}}


def _sb(*shots, **flags):
    return {"topic": "soap", "shots": list(shots), **flags}


class TestCauses(unittest.TestCase):
    def test_find_causes_in_vo(self):
        got = film_pacing.find_causes("She scrubs her hands, then pours water and touches the pan.")
        self.assertEqual([c for c, _w in got], ["scrub", "pour", "touch"])
        self.assertEqual(film_pacing.find_causes("The sky is blue."), [])

    def test_every_cause_auto_fill_is_known_data(self):
        cfg = film_pacing.load_config()
        with open(os.path.join(ROOT, "config", "prop_actions.json"), encoding="utf-8") as fh:
            acts = json.load(fh)["actions"]
        with open(os.path.join(ROOT, "config", "materials3d.json"), encoding="utf-8") as fh:
            decals = json.load(fh)["decals"]["kinds"]
        with open(os.path.join(ROOT, "config", "gestures.json"), encoding="utf-8") as fh:
            gest = json.load(fh)["gestures"]
        for name, spec in cfg["causes"].items():
            a = spec["auto"]
            if a["kind"] == "prop_action":
                self.assertIn(a["action"], acts, name)
            elif a["kind"] == "decal":
                self.assertIn(a["decal"], decals, name)
            elif a["kind"] == "reaction":
                self.assertIn(a["gesture"], gest, name)
            if a.get("also"):
                self.assertIn(a["also"], acts, name)


class TestApplyFilmPacing(unittest.TestCase):
    def test_missing_effect_is_auto_filled_in_next_shot(self):
        sb = _sb(
            _shot("C01", "She scrubs her hands with soap.", [{"id": "hands", "type": "box"}]),
            _shot("C02", "Nothing seems to change.", [{"id": "hands", "type": "box"}]),
            _shot("C03", "Then she burns the toast.", [{"id": "cook", "type": "adult"}, {"id": "toast", "type": "box"}]),
            _shot("C04", "Smoke.", [{"id": "toast", "type": "box"}]),
        )
        out = film_pacing.apply_film_pacing(copy.deepcopy(sb))
        c2 = out["shots"][1]["code"]["params"]
        self.assertEqual(c2["props"][0]["prop_actions"][0]["action"], "foam_on")       # chà → bọt ở shot sau
        c4 = out["shots"][3]["code"]["params"]
        self.assertEqual(c4["decals"][0]["kind"], "burn")                                # đốt → vết cháy lan + lửa
        self.assertGreater(c4["decals"][0]["spread_to"], c4["decals"][0]["spread_from"])
        self.assertEqual(c4["props"][0]["prop_actions"][0]["action"], "burn")
        autos = [b for b in out["auto_beats"] if b["kind"] == "effect_auto"]
        self.assertEqual({b["cause"] for b in autos}, {"scrub", "burn"})
        self.assertTrue(all(e["effects"] for e in out["_effect_report"]))
        self.assertTrue(film_pacing.check_effect_missing(out).ok)
        # idempotent
        again = film_pacing.apply_film_pacing(out)
        self.assertEqual(len(again["shots"][1]["code"]["params"]["props"][0]["prop_actions"]), 1)

    def test_existing_effect_is_respected(self):
        sb = _sb(
            _shot("C01", "Rinse it off.", [{"id": "plate", "type": "box"}]),
            _shot("C02", "Clean.", [{"id": "plate", "type": "box"}],
                  decals=[{"kind": "dirt", "of": "plate", "spread_from": 0.3, "spread_to": 0.0}]),
        )
        out = film_pacing.apply_film_pacing(copy.deepcopy(sb))
        self.assertEqual(len(out["shots"][1]["code"]["params"]["decals"]), 1)
        self.assertEqual(out["_effect_report"][0]["effects"], ["decal"])
        self.assertFalse([b for b in out["auto_beats"] if b["kind"] == "effect_auto"])

    def test_reaction_and_sim_and_reveal_count_as_effects(self):
        sim = _shot("X", "", [{"id": "jug", "type": "box", "prop_actions": [{"action": "splash"}]}])
        self.assertIn("sim", film_pacing.visible_effects(sim))
        react = _shot("X", "", [{"id": "a", "type": "adult", "keys": [{"u": 0.2, "expr": "shock"}]}])
        self.assertIn("reaction", film_pacing.visible_effects(react))
        rv = _shot("X", "", [{"id": "a", "type": "box"}], reveals=[{"type": "xray_reveal", "of": "a"}])
        self.assertIn("reveal", film_pacing.visible_effects(rv))
        organ = _shot("X", "", [{"id": "b", "type": "body", "keys": [{"u": 0, "fill": 0.2}, {"u": 1, "fill": 0.8}]}])
        self.assertTrue({"organ", "state"} <= film_pacing.visible_effects(organ))
        self.assertEqual(film_pacing.visible_effects(_shot("X", "", [{"id": "a", "type": "box"}])), set())

    def test_touch_makes_character_react(self):
        sb = _sb(_shot("C01", "He touches the hot pan.", [{"id": "cook", "type": "adult"}]),
                 _shot("C02", "Ouch.", [{"id": "cook", "type": "adult"}]))
        out = film_pacing.apply_film_pacing(sb)
        ch = out["shots"][1]["code"]["params"]["props"][0]
        self.assertEqual(ch["keys"][-1]["expr"], "shock")
        self.assertEqual(ch["keys"][-1]["hold_frames"], 7)
        self.assertEqual(ch["gestures"][0]["name"], "gasp")

    def test_film_day_pacing_hint_and_cut_on_action(self):
        sb = _sb(
            _shot("C01", "Look.", [{"id": "a", "type": "box", "prop_actions": [{"action": "spin"}]}], sec=4.8),
            _shot("C02", "Inside.", [{"id": "a", "type": "box"}], sec=4.8, look="night_stage"),
            _shot("C03", "Fast.", [{"id": "a", "type": "box"}], sec=2.0),
        )
        out = film_pacing.apply_film_pacing(sb)
        s1, s2, s3 = out["shots"]
        self.assertEqual(s1["pace_hint_sec"], 3.0)
        self.assertTrue(s1["cut_on_action"])
        self.assertNotIn("pace_hint_sec", s2)                    # đêm/sân khấu: không áp nhịp film_day
        self.assertNotIn("pace_hint_sec", s3)
        self.assertNotIn("cut_on_action", s3)                     # không có hành động → không đánh dấu

    def test_unfillable_cause_raises_yellow_effect_missing(self):
        sb = _sb(_shot("C01", "Pour it.", []), _shot("C02", "Done.", []))
        out = film_pacing.apply_film_pacing(sb)
        chk = film_pacing.check_effect_missing(out)
        self.assertFalse(chk.ok)
        self.assertEqual(chk.id, "effect_missing")
        self.assertIn("C01", chk.value)
        self.assertEqual(resolve_id(chk.label_vi), "effect_missing")
        self.assertEqual(qagate.level(chk.label_vi, chk.ok, check_id=chk.id), "yellow")    # VÀNG, không chặn


class TestNormalizeFlag(unittest.TestCase):
    def _sb(self, **flags):
        return _sb(_shot("C01", "She scrubs the pan.", [{"id": "pan", "type": "box"}]),
                   _shot("C02", "Shiny.", [{"id": "pan", "type": "box"}]), **flags)

    def test_off_by_default_on_with_flag(self):
        off = storyboard.normalize(self._sb())
        self.assertNotIn("_film_paced", off)
        self.assertFalse(off["shots"][1]["code"]["params"]["props"][0].get("prop_actions"))
        on = storyboard.normalize(self._sb(film_pacing=True))
        self.assertTrue(on["_film_paced"])
        self.assertEqual(on["shots"][1]["code"]["params"]["props"][0]["prop_actions"][0]["action"], "foam_on")

    def test_runner_registers_check_only_with_flag(self):
        with open(os.path.join(ROOT, "vidlib", "qa", "runner.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('("film_pacing", "film_look")', src)
        self.assertIn("check_effect_missing", src)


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


class TestPartEFixture(unittest.TestCase):
    """KIỂM E: storyboard mẫu xà phòng (cờ Phần E bật) phải hợp lệ, đủ hậu quả thấy được, và khi bước sau không có
    prop (lựa chọn html) thì hậu quả được dựng ngay trong shot nguyên nhân."""

    def setUp(self):
        with open(os.path.join(ROOT, "tests", "fixtures", "part_e_soap_film_storyboard.json"), encoding="utf-8") as fh:
            self.sb = json.load(fh)

    def test_fixture_validates_and_effects_are_visible(self):
        csb = storyboard.normalize(copy.deepcopy(self.sb))
        errs, _warns = storyboard.validate(csb)
        self.assertEqual(errs, [])
        res = film_pacing.check_effect_missing(csb)
        self.assertTrue(res.ok, res.value)
        self.assertIn("3 nguyên nhân", res.value)

    def test_effect_lands_in_cause_shot_when_next_shot_has_no_props(self):
        shots = [_shot("A", "Now wash it off.", [{"id": "soap", "type": "box"}]),
                 {"id": "B", "vo": "Your call.", "target_sec": 2.0, "mode": "code",
                  "code": {"engine": "html", "scene": "fork", "params": {}}}]
        self.assertIs(film_pacing._effect_shot(shots, 0), shots[0])
        shots[1] = _shot("B", "Rinsed.", [{"id": "soap", "type": "box"}])
        self.assertIs(film_pacing._effect_shot(shots, 0), shots[1])
