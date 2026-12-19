"""Tuần 27 — lỗi pipeline tìm thấy khi làm pilot (R11–R14), mỗi lỗi một test hồi quy."""

import os
import tempfile
import unittest


class TestR11PreviewWordMarks(unittest.TestCase):
    """`sb preview` phải dựng được shot có mốc theo từ (motion_director tự chèn `at: {word}`)."""

    def test_no_word_anchor_keeps_job_unchanged(self):
        from vidlib.plan.sbedit import _preview_marks

        shot = {"id": "C01", "vo": "Hello there", "code": {"params": {"props": [{"id": "a", "keys": [{"u": 0}]}]}}}
        self.assertEqual(_preview_marks("nowhere", {"shots": [shot]}, shot, None, 60), (None, None))

    def test_word_anchor_without_vo_falls_back_to_spread_words(self):
        from vidlib.plan import wordsync
        from vidlib.plan.sbedit import _preview_marks

        shot = {"id": "C01", "vo": "What causes a side stitch?",
                "code": {"params": {"props": [{"id": "g", "keys": [{"at": {"word": "stitch"}, "opacity": 1}]}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            marks, seg = _preview_marks(tmp, {"shots": [shot]}, shot, None, 66)
        self.assertIsNone(seg)
        self.assertEqual([m["w"] for m in marks][-1], "stitch")
        params, _evs = wordsync.resolve_shot_params(shot["code"]["params"], {**shot, "seg": {"n": 66, "dur": 2.2}},
                                                    marks, fps=30)
        u = params["props"][0]["keys"][0]["u"]
        self.assertGreater(u, 0.6, "từ cuối câu → mốc ở cuối shot, không rơi về u = 0")


class TestR12RideWithCardHorse(unittest.TestCase):
    def _shot(self, vo, props):
        return {"shots": [{"id": "C02", "vo": vo, "code": {"engine": "three", "scene": "stage",
                                                            "params": {"set": "track", "props": props}}}]}

    def test_card2d_horse_is_the_mount_no_3d_twin(self):
        from vidlib.plan.verb_motion import apply_verb_motion

        horse = {"id": "horse", "type": "card2d", "draw": "rig:horse", "at": [0.7, 0, 0],
                 "keys": [{"u": 0, "pos": [0.7, 0, 0]}, {"u": 1, "pos": [-0.5, 0, 0]}]}
        rider = {"id": "rider", "type": "card2d", "draw": "rig:casual", "action": "sit", "seat_y": 0.72,
                 "at": [0.58, 0.78, 0.03]}
        out = apply_verb_motion(self._shot("Horse riders get them too.", [horse, rider]))
        props = out["shots"][0]["code"]["params"]["props"]
        self.assertEqual([p["id"] for p in props], ["horse", "rider"], "không thêm ngựa 3D thứ hai")
        self.assertEqual(props[0]["at"], [0.7, 0, 0], "ngựa giữ chỗ tác giả đặt")
        self.assertEqual(props[1].get("ride_of"), "horse")
        self.assertEqual(props[1]["action"], "sit")

    def test_runner_next_to_horse_is_not_pinned(self):
        from vidlib.plan.verb_motion import apply_verb_motion

        horse = {"id": "horse2", "type": "card2d", "draw": "rig:horse", "at": [-0.4, 0, -0.6],
                 "keys": [{"u": 0, "pos": [-0.4, 0, -0.6]}, {"u": 1, "pos": [-1.4, 0, -0.6]}]}
        runner = {"id": "runner2", "type": "card2d", "draw": "rig:runnerf", "action": "run", "at": [0.55, 0, 0.35]}
        out = apply_verb_motion(self._shot("What riders and runners share is the jolt.", [horse, runner]))
        props = out["shots"][0]["code"]["params"]["props"]
        self.assertNotIn("ride_of", props[1])
        # vòng 2: hành động tác giả ghi (run) thắng danh từ "riders" → người chạy được gán đường chạy riêng, giữ làn z
        self.assertEqual(props[1]["at"][2], 0.35)
        self.assertEqual(props[1]["action"], "run")


class TestR13CountStack(unittest.TestCase):
    def test_count_only_when_the_prop_is_counted(self):
        from vidlib.plan.beat_director import _counts_prop

        self.assertFalse(_counts_prop("in studies, big drinks two hours before exercise raised the risk.", "drink"))
        self.assertTrue(_counts_prop("drop two coins on the table", "coin"))
        self.assertTrue(_counts_prop("three big cups of water", "cups"))
        self.assertTrue(_counts_prop("stack the coins", "coin"))


class TestR14ActionSfxDucking(unittest.TestCase):
    def test_merge_without_duck_db_reads_mix_config(self):
        from vidlib.audio import action_sfx

        cues, gains = action_sfx.merge_into_cues([(1.0, "pop")], [{"t": 2.0, "sfx": "whoosh"}])
        self.assertIn((2.0, "whoosh"), cues)
        self.assertIn((2.0, "whoosh"), gains)


class TestR15DirectorSfxExist(unittest.TestCase):
    def test_every_beat_director_sfx_is_in_the_library(self):
        from vidlib.audio import sfx
        from vidlib.plan.beat_director import PROP_VERB_MAP

        lib = set(sfx.available())
        missing = sorted({s for _rx, _a, s in PROP_VERB_MAP if s not in lib})
        self.assertEqual(missing, [], "SFX D4 không có trong assets/sfx → stage audio dừng")


class TestR16CleanFrameDropsOverlay2d(unittest.TestCase):
    def test_strip_text_removes_anchored_labels(self):
        from vidlib.plan.sbedit import strip_text

        p = strip_text({"overlay2d": [{"text": "62% OF RIDERS", "of": "rider"}], "props": [{"id": "rider"}]})
        self.assertNotIn("overlay2d", p)
        self.assertEqual(p["props"], [{"id": "rider"}])


class TestR18BodyCutawayCountsAsInside(unittest.TestCase):
    def test_no_extra_cutaway_when_a_body_shot_exists(self):
        from vidlib.qa.checks.visual_craft import apply_inside_view

        sb = {"shots": [
            {"id": "C01", "vo": "Why does your heart rate climb?", "target_sec": 3,
             "code": {"scene": "stage", "params": {"props": [{"id": "runner", "type": "card2d"}]}}},
            {"id": "C02", "vo": "Inside, the heart pumps blood.", "target_sec": 3,
             "code": {"scene": "stage", "params": {"props": [{"id": "cyclist", "type": "card2d"}]}}},
            {"id": "C03", "vo": "Each beat squeezes.", "target_sec": 3,
             "code": {"scene": "stage", "params": {"props": [{"id": "torso", "type": "body"}]}}},
        ]}
        out = apply_inside_view(sb)
        self.assertNotIn("cutaway", out["shots"][1]["code"]["params"])


class TestR20BodyPropNoGlowOn(unittest.TestCase):
    def test_naming_an_organ_pulses_the_cutaway_instead_of_tinting_it(self):
        from vidlib.plan.beat_director import direct_beats

        sb = {"shots": [{"id": "C05", "vo": "Your heart beats faster.", "target_sec": 3,
                         "code": {"engine": "three", "scene": "stage", "params": {"props": [
                             {"id": "torso", "type": "body", "focus": "heart"}]}}}]}
        out = direct_beats(sb)
        acts = [a["action"] for a in out["shots"][0]["code"]["params"]["props"][0].get("prop_actions", [])]
        self.assertNotIn("glow_on", acts)


class TestR21PropKeyPosAlias(unittest.TestCase):
    def test_pos_keys_become_at_keys(self):
        from vidlib.plan.storyboard import _alias_prop_key_pos

        shot = {"code": {"params": {"props": [{"id": "runner", "keys": [
            {"u": 0, "pos": [-0.9, 0, 0]}, {"at": {"word": "stitch"}, "opacity": 1}]}]}}}
        _alias_prop_key_pos(shot)
        keys = shot["code"]["params"]["props"][0]["keys"]
        self.assertEqual(keys[0], {"u": 0, "at": [-0.9, 0, 0]})
        self.assertEqual(keys[1], {"at": {"word": "stitch"}, "opacity": 1})


class TestR22ShortSentenceFallbackWord(unittest.TestCase):
    def test_fallback_pulse_never_names_a_word_missing_from_the_vo(self):
        from vidlib.plan.beat_director import direct_beats

        sb = {"shots": [{"id": "C02", "vo": "No. The waves only reach an inch.", "target_sec": 4,
                         "code": {"engine": "three", "scene": "stage", "params": {"props": [
                             {"id": "food", "type": "food_block"}]}}}]}
        out = direct_beats(sb)
        for a in out["shots"][0]["code"]["params"]["props"][0].get("prop_actions", []):
            w = (a.get("at") or {}).get("word")
            if w:
                self.assertIn(w, "no. the waves only reach an inch.")


class TestR23FrameKeySeesRigAndSet(unittest.TestCase):
    def test_different_rigs_on_different_sets_are_not_the_same_frame(self):
        from vidlib.qa.policy import frame_key, same_frame

        def shot(draw, st):
            return {"mode": "code", "code": {"engine": "three", "scene": "stage", "params": {
                "set": st, "props": [{"type": "card2d", "draw": draw}, {"type": "glow"}]}}}

        a, b = frame_key(shot("rig:runnerf", "track")), frame_key(shot("rig:cyclist", "gym"))
        self.assertFalse(same_frame(a, b, sim=0.6))
        self.assertTrue(same_frame(a, frame_key(shot("rig:runnerf", "track")), sim=0.6))


class TestR24LoopOutroDropsWordEvents(unittest.TestCase):
    def test_outro_has_no_word_marks_and_keeps_start_position(self):
        from vidlib.pipeline.stages.text import build_loop_frame_outro

        csb = {"shots": [{"id": "C01", "vo": "Why does it climb?", "code": {"engine": "three", "scene": "stage", "params": {
            "props": [{"id": "runner", "keys": [{"u": 0, "at": [-0.6, 0, 0]}, {"u": 1, "at": [0.3, 0, 0]}],
                       "prop_actions": [{"action": "pulse", "at": {"word": "does"}}],
                       "do": [{"at": {"word": "climb"}, "verb": "pop"}]}]}}}]}
        pr = build_loop_frame_outro(csb)["code"]["params"]["props"][0]
        self.assertNotIn("prop_actions", pr)
        self.assertNotIn("do", pr)
        self.assertEqual(pr["keys"][0]["at"], [-0.6, 0, 0])
        self.assertEqual(pr["keys"][1]["at"], [-0.6, 0, 0])



class TestR27VoOverrides(unittest.TestCase):
    def test_default_unchanged_and_override_applies(self):
        from vidlib.plan.voices import vo_cfg
        base = vo_cfg({"style": "cinema3d-night"})
        self.assertEqual(vo_cfg({"style": "cinema3d-night", "vo_overrides": {}}), base)
        got = vo_cfg({"style": "cinema3d-night", "vo_overrides": {"pre_payoff_pause_ms": 1500, "speed": 2.0}})
        self.assertEqual(got["pre_payoff_pause_ms"], 1500)
        self.assertEqual(got.get("speed"), base.get("speed"))      # chỉ nhận khoá *_ms / pad_all_lines


if __name__ == "__main__":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    unittest.main()
