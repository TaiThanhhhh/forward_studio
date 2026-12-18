"""Vòng 2 tuần 27 (story_film S2/S3/S7) — cổng kịch bản–dàn cảnh bắt đúng các ý review của chủ kênh."""

import unittest


def _shot(sid, vo, props, st="track"):
    return {"id": sid, "vo": vo, "code": {"scene": "stage", "params": {"set": st, "props": props}}}


def _base(**kw):
    sb = {"story_film": True, "story": {"lead": "rig:runnerf"},
          "sources": [{"id": "S1", "title": "t"}],
          "question_arc": {"answer_shot": "C02", "takeaway": {"shot": "C03", "text": "Sip early.", "source": "S1"}},
          "shots": [
              _shot("C01", "Why does it hurt?", [{"id": "r", "type": "card2d", "draw": "rig:runnerf", "action": "run",
                                                   "travel": 2.8}]),
              _shot("C02", "Your gut tugs.", [{"id": "torso", "type": "body"}], st="black"),
              _shot("C03", "So sip early.", [{"id": "r2", "type": "card2d", "draw": "rig:runnerf", "action": "drink"}]),
          ]}
    sb.update(kw)
    return sb


class TestStoryLint(unittest.TestCase):
    def _errs(self, sb):
        from vidlib.plan import story_lint
        return [i for i in story_lint.lint(sb) if i["level"] == "error"]

    def test_clean_storyboard_passes(self):
        self.assertEqual(self._errs(_base()), [])

    def test_missing_takeaway_blocks(self):
        sb = _base()
        del sb["question_arc"]["takeaway"]
        self.assertTrue(any(i["where"] == "takeaway" for i in self._errs(sb)))

    def test_takeaway_before_answer_or_without_source_blocks(self):
        sb = _base()
        sb["question_arc"]["takeaway"] = {"shot": "C01", "text": "x", "source": "S9"}
        msgs = " ".join(i["msg"] for i in self._errs(sb))
        self.assertIn("sau shot đáp án", msgs)
        self.assertIn("nguồn", msgs)

    def test_runner_in_place_blocks_unless_stationary(self):
        sb = _base()
        del sb["shots"][0]["code"]["params"]["props"][0]["travel"]
        self.assertTrue(any("in_place_locomotion" in i["where"] for i in self._errs(sb)))
        sb["shots"][0]["code"]["params"]["props"][0]["stationary"] = True
        self.assertFalse(any("in_place_locomotion" in i["where"] for i in self._errs(sb)))

    def test_evidence_needs_people(self):
        sb = _base()
        sb["shots"][1]["vo"] = "In one study, patients' fingers stayed smooth."
        self.assertTrue(any("evidence_visual" in i["where"] for i in self._errs(sb)))
        sb["shots"][1]["code"]["params"]["props"].append({"id": "doc", "type": "card2d", "draw": "rig:medic",
                                                           "action": "point"})
        self.assertFalse(any("evidence_visual" in i["where"] for i in self._errs(sb)))

    def test_idle_robot_named_in_vo_blocks(self):
        sb = _base()
        robot = {"id": "robot", "type": "model:robot", "anim": "Idle",
                 "keys": [{"u": 0, "rot": [0, 40, 0]}, {"u": 1, "rot": [0, 70, 0]}]}
        sb["shots"][0]["code"]["params"]["props"].append(robot)
        sb["shots"][0]["vo"] = "A robot strokes your palm."
        self.assertTrue(any("named_actor_idle" in i["where"] for i in self._errs(sb)))
        robot["prop_actions"] = [{"action": "stroke", "at": {"word": "strokes"}}]
        self.assertFalse(any("named_actor_idle" in i["where"] for i in self._errs(sb)))

    def test_more_than_three_places_blocks(self):
        sb = _base()
        for i, st in enumerate(["gym", "street", "bedroom"]):
            sb["shots"].append(_shot(f"C0{4 + i}", "", [], st=st))
            sb["shots"][-1]["code"]["params"]["props"] = [{"id": f"x{i}", "type": "box"}]
        self.assertTrue(any(i["where"] == "continuity" for i in self._errs(sb)))

    def test_jargon_without_explanation_warns(self):
        from vidlib.plan import story_lint
        sb = _base()
        sb["shots"][1]["vo"] = "Your cerebellum turns it down."
        self.assertTrue(any("jargon_gate" in i["where"] for i in story_lint.lint(sb)))
        sb["shots"][1]["vo"] = "A brain part called the cerebellum turns it down."
        self.assertFalse(any("jargon_gate" in i["where"] for i in story_lint.lint(sb)))

    def test_linter_runs_story_lint_only_with_flag(self):
        from vidlib.plan import story_film
        self.assertTrue(story_film.enabled({"story_film": True}))
        self.assertFalse(story_film.enabled({"story_film": False}, {"story_film": True}))
        self.assertFalse(story_film.enabled({}, {}))


if __name__ == "__main__":
    unittest.main()
