"""Vòng 3 tuần 27 (review 18/12/2026) — các luật ở mức tool để mọi video story_film đều theo:
mỗi câu một cảnh, cảnh liền nhau phải khác hình, không nhân vật thừa, nhân vật giấy không bị nhìn xiên, keyframe tự sinh
của verb_motion không chặn máy bám theo; bộ icon/phông/động tác 2D mới tồn tại và được Python đọc thấy."""

import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def _scene(sid, vo, actors, camera=None, backdrop=None):
    params = {"actors": actors, "labels": []}
    if camera is not None:
        params["camera"] = camera
    if backdrop:
        params["backdrop"] = backdrop
    return {"id": sid, "vo": vo, "code": {"engine": "html", "scene": "scene", "params": params}}


def _sb(shots):
    return {"story_film": True, "story": {"lead": "rig:casual"}, "shots": shots}


class TestSentences(unittest.TestCase):
    def test_sentence_split_keeps_decimals_and_titles(self):
        from vidlib.plan.story_lint import sentences
        self.assertEqual(len(sentences("Dr. Unger cracked 2.5 knuckles a day.")), 1)
        self.assertEqual(len(sentences("Same touch. So what's different?")), 2)

    def test_two_sentences_in_one_shot_blocks(self):
        from vidlib.plan.story_lint import lint_one_line
        out = lint_one_line(_sb([_scene("C01", "After the dishes: raisins. Most think skin soaks water.", [])]))
        self.assertTrue(any(i["level"] == "error" and "one_line_per_shot" in i["where"] for i in out))
        self.assertEqual(lint_one_line(_sb([_scene("C01", "Why do wet fingers wrinkle?", [])])), [])


class TestVariety(unittest.TestCase):
    def test_same_picture_twice_blocks_but_dolly_counts_as_new_framing(self):
        from vidlib.plan.story_lint import lint_variety
        a = [{"id": "kn", "icon": "knuckle", "x": 0.5, "y": 0.45, "size": 1000}]
        cam0 = [{"u": 0, "x": 0.5, "y": 0.45, "z": 0}, {"u": 1, "x": 0.5, "y": 0.45, "z": 0.1}]
        cam1 = [{"u": 0, "x": 0.5, "y": 0.45, "z": 0.3}, {"u": 1, "x": 0.5, "y": 0.45, "z": 0.5}]
        same = lint_variety(_sb([_scene("C01", "a", a, cam0), _scene("C02", "b", a, cam0)]))
        self.assertTrue(any("shot_variety" in i["where"] for i in same))
        self.assertEqual(lint_variety(_sb([_scene("C01", "a", a, cam0), _scene("C02", "b", a, cam1)])), [])


class TestIdleExtra(unittest.TestCase):
    def test_bystander_talking_not_in_vo_blocks(self):
        from vidlib.plan.story_lint import lint_idle_extra
        doc = {"id": "doc2", "icon": "rig:casual:point", "x": 0.3, "y": 0.5, "size": 900}
        pt = {"id": "patient", "icon": "rig:casualf:look_hand", "x": 0.7, "y": 0.5, "size": 900}
        out = lint_idle_extra(_sb([_scene("C01", "Doctors still use this as a nerve test.", [doc, pt])]))
        self.assertTrue(any("idle_extra" in i["where"] for i in out))

    def test_character_named_in_vo_or_acting_is_fine(self):
        from vidlib.plan.story_lint import lint_idle_extra
        doc = {"id": "doctor", "icon": "rig:casual:point", "x": 0.3, "y": 0.5, "size": 900}
        you = {"id": "you", "icon": "rig:casual:tickle_self", "x": 0.5, "y": 0.5, "size": 900}
        self.assertEqual(lint_idle_extra(_sb([_scene("C01", "The doctor checks it.", [doc]),
                                              _scene("C02", "Why can't you tickle yourself?", [you])])), [])


class TestStoryFilmCamera(unittest.TestCase):
    def _p(self, props, camera, set_="street"):
        from vidlib.plan.story_film import apply_story_film
        params = {"set": set_, "props": props, "camera": camera}
        sb = {"story_film": True, "shots": [{"id": "C01", "code": {"scene": "stage", "params": params}}]}
        return apply_story_film(sb)["shots"][0]["code"]["params"]

    def test_paper_character_azimuth_is_clamped(self):
        p = self._p([{"id": "runner", "type": "card2d", "action": "drink", "stationary": True}],
                    {"move": "push_in", "of": "runner", "azim": 85, "elev": 4})
        self.assertLessEqual(abs(p["camera"]["azim"]), 30)

    def test_verb_motion_keys_do_not_block_follow_camera(self):
        runner = {"id": "runner", "type": "card2d", "action": "run", "at": [-1.2, 0, 0],
                  "keys": [{"u": 0.0, "at": [-1.2, 0.0, 0.0]}, {"u": 1.0, "at": [1.2, 0.0, 0.0], "ease": "sine"}]}
        p = self._p([runner], {"move": "push_in", "of": "runner", "azim": -25, "elev": 4, "dist": 1.6})
        self.assertEqual(p["camera"]["move"], "follow_lock")
        self.assertGreater(p["props"][0]["travel"], 2.0)

    def test_authored_path_keys_are_kept(self):
        runner = {"id": "runner", "type": "card2d", "action": "run",
                  "keys": [{"u": 0, "at": [0, 0, 0]}, {"u": 0.5, "at": [1, 0, 0]}, {"u": 1, "at": [1, 0, 2]}]}
        p = self._p([runner], {"move": "push_in", "of": "runner"})
        self.assertNotIn("travel", p["props"][0])


class TestNew2DKit(unittest.TestCase):
    def _src(self, name):
        with open(os.path.join(ROOT, "engines", "html", name), encoding="utf-8") as f:
            return f.read()

    def test_detail_icons_exist(self):
        src = self._src("icons_detail.js")
        names = set(re.findall(r"^  (\w+): ", src, re.M))
        for n in ("fingertip", "hand_up", "knuckle", "subpixels", "spectrum", "cones", "eye_section", "food_section",
                  "microwave", "h2o", "robot_arm", "brain_cb"):
            self.assertIn(n, names)
        eye = src[src.index("eye_section:"):src.index("food_section:")]
        self.assertNotRegex(eye, r"\bA\s*-?\d")   # không dùng cung SVG 'A'

    def test_backdrops_and_front_actions(self):
        bd = self._src("backdrops.js")
        for n in ("bathroom", "kitchen", "living_room", "clinic"):
            self.assertIn(f"'{n}'", bd)
        rig = self._src("rig_human.js")
        for a in ("tickle_self", "tickle", "wash", "crack_knuckles", "pull_finger", "look_hand"):
            self.assertIn(f"'{a}'", rig)

    def test_mirrored_actor_is_valid(self):
        from engines import html
        act = {"id": "h", "icon": "hand_up", "x": 0.5, "y": 0.5, "size": 400}
        errs = html.validate("scene", {"actors": [dict(act, sx=-1)]})
        self.assertFalse(any("sx" in str(e) for e in errs or []))
        errs = html.validate("scene", {"actors": [dict(act, sx=0.01)]})
        self.assertTrue(any("sx" in str(e) for e in errs or []))


class TestRound3QaFixes(unittest.TestCase):
    def test_jitter_skips_spine_travel_frames(self):
        import numpy as np
        from vidlib.qa.checks import jitter
        rng = np.random.default_rng(1)
        d = np.full(120, 0.3, np.float32)
        d[:10] = rng.uniform(5, 30, 10)            # cú bay vào ô
        d[-10:] = rng.uniform(5, 30, 10)           # cú bay sang ô kế
        seg = [{"sid": "C01", "start_f": 0, "n": 120}]
        self.assertGreater(jitter.measure(d, seg)["osc_share"], 0.0)
        self.assertEqual(jitter.measure(d, [dict(seg[0], spine_frames=10)])["osc_share"], 0.0)

    def test_shot_match_reads_2d_actors_only_in_story_film(self):
        from vidlib.qa.checks import shot_match
        sh = _scene("C01", "Why can't you tickle yourself?", [{"id": "you", "icon": "rig:casual:tickle_self"}])
        self.assertGreater(shot_match.fallback_score(sh, None, None, actors=True)[0], 0.12)
        self.assertEqual(shot_match.fallback_score(sh)[0], 0.0)

    def test_speed_lines_and_flat_compare_at_most_twice(self):
        from vidlib.plan import story_lint
        shots = [{"id": f"C0{i}", "code": {"params": {"speed_lines": True, "flat_compare": True}}} for i in (1, 2, 3)]
        self.assertEqual(story_lint.lint_flat_effects({"shots": shots[:2]}), [])
        where = [e["where"] for e in story_lint.lint_flat_effects({"shots": shots})]
        self.assertEqual(where, ["C03/speed_lines_limit", "C03/flat_compare_limit"])



if __name__ == "__main__":
    unittest.main()
