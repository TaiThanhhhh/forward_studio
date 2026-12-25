"""Vòng 2 tuần 27 (story_film) — S0 đo giựt, S1 làm êm storyboard, S5 phụ đề né vật chính."""

import math
import os
import unittest

import numpy as np


def _series(kind, n=120):
    """Chuỗi hiệu khung d[i] giả lập cho từng kiểu chuyển động (giá trị khớp đo thật trên video tổng hợp)."""
    if kind == "smooth":
        return np.full(n, 1.15, np.float32) + np.random.default_rng(1).normal(0, 0.01, n).astype(np.float32)
    if kind == "twos":
        return np.array([2.25 if i % 2 == 0 else 0.01 for i in range(n)], np.float32)
    if kind == "pulse":   # scale_wave 4,4 Hz: |đạo hàm| dao động chu kỳ ~3,4 khung
        return np.array([abs(10.5 * math.cos(i / 30 * 2 * math.pi * 4.4)) + 0.4 for i in range(n)], np.float32)
    raise ValueError(kind)


class TestJitterMetric(unittest.TestCase):
    def test_smooth_motion_is_clean(self):
        from vidlib.qa.checks import jitter
        r = jitter.analyze_span(_series("smooth"))
        self.assertEqual(r["osc"], 0.0)
        self.assertEqual(r["twos"], 0.0)

    def test_on_twos_is_flagged_as_twos(self):
        from vidlib.qa.checks import jitter
        r = jitter.analyze_span(_series("twos"))
        self.assertGreater(r["twos"], 0.9)

    def test_scale_pulse_is_flagged_as_oscillation(self):
        from vidlib.qa.checks import jitter
        r = jitter.analyze_span(_series("pulse"))
        self.assertGreater(r["osc"], 0.9)
        self.assertLess(r["twos"], 0.2)

    def test_measure_skips_cut_frames_and_blocks_only_when_asked(self):
        from vidlib.qa.checks import jitter
        d = np.concatenate([_series("smooth", 60), np.array([80.0], np.float32), _series("pulse", 60)])
        segs = [{"sid": "C01", "start_f": 0, "n": 60}, {"sid": "C02", "start_f": 60, "n": 61},
                {"sid": "OUTRO", "start_f": 121, "n": 10}]
        m = jitter.measure(d, segs)
        self.assertEqual(m["spikes"], 0, "khung điểm cắt không tính là giật")
        self.assertEqual(m["shots"]["C01"]["osc"], 0.0)
        self.assertGreater(m["shots"]["C02"]["osc"], 0.8)
        self.assertFalse(jitter.check_jitter(m, blocking=True).ok)
        self.assertIsNone(jitter.check_jitter(m, blocking=False).ok, "không bật story_film → chỉ VÀNG")
        clean = jitter.measure(_series("smooth", 120), [{"sid": "C01", "start_f": 0, "n": 120}])
        self.assertTrue(jitter.check_jitter(clean, blocking=True).ok)


def _sb():
    return {
        "story_film": True,
        "shots": [
            {"id": "C01", "transition_in": "cut", "edge_foreground": True, "code": {"scene": "stage", "params": {
                "edge_foreground": True,
                "camera": {"move": "orbit_slow", "of": "brain"},
                "props": [
                    {"id": "runner", "type": "card2d", "draw": "rig:runnerf"},
                    {"id": "kn", "type": "finger", "do": [{"u": 0.3, "verb": "squash"}, {"u": 0.6, "verb": "lift"}],
                     "prop_actions": [{"action": "pulse", "at": {"u": 0.2}, "amp": 0.08, "dur_sec": 0.45}]},
                ]}}},
            {"id": "C02", "transition_in": "whip_match", "code": {"scene": "stage", "params": {
                "camera": {"move": "crash_zoom", "handheld": True}, "props": []}}},
            {"id": "C03", "transition_in": "zoom_through", "code": {"scene": "stage", "params": {"props": []}}},
            {"id": "C04", "transition_in": "fade", "code": {"scene": "stage", "params": {"props": []}}},
        ],
    }


class TestStoryFilmPass(unittest.TestCase):
    def test_transitions_camera_props(self):
        from vidlib.plan.story_film import apply_story_film
        sb = apply_story_film(_sb())
        c1, c2, c3, c4 = sb["shots"]
        self.assertEqual(c2["transition_in"], "cut")
        self.assertEqual(c3["transition_in"], "fade")
        self.assertEqual(c4["transition_in"], "fade")
        self.assertNotIn("edge_foreground", c1)
        self.assertNotIn("edge_foreground", c1["code"]["params"])
        self.assertEqual(c1["code"]["params"]["camera"]["angle"], 20)
        self.assertEqual(c2["code"]["params"]["camera"]["move"], "push_in")
        self.assertFalse(c2["code"]["params"]["camera"]["handheld"])
        runner, kn = c1["code"]["params"]["props"]
        self.assertEqual(runner["anim_step"], 1)
        self.assertEqual([d["verb"] for d in kn["do"]], ["lift"])
        pa = kn["prop_actions"][0]
        self.assertLessEqual(pa["amp"], 0.04)
        self.assertEqual(pa["freq"], 0.5)
        self.assertGreaterEqual(pa["dur_sec"], 0.8)
        self.assertTrue(sb["_story_film_notes"])

    def test_idempotent(self):
        from vidlib.plan.story_film import apply_story_film
        a = apply_story_film(_sb())
        import copy
        b = apply_story_film(copy.deepcopy(a))
        self.assertEqual(a["shots"], b["shots"])

    def test_beat_director_adds_no_filler_pulses(self):
        from vidlib.plan.beat_director import direct_beats
        sb = {"story_film": True, "shots": [{"id": "C01", "vo": "The heart beats faster. Nothing else changes here.",
                                              "target_sec": 6.0, "code": {"scene": "stage", "params": {
                                                  "props": [{"id": "heart", "type": "heart", "label": "heart"}]}}}]}
        out = direct_beats(sb)
        acts = [pa["action"] for pa in out["shots"][0]["code"]["params"]["props"][0].get("prop_actions", [])]
        self.assertNotIn("pulse", acts)
        self.assertLessEqual(acts.count("glow_on"), 1)
        self.assertFalse([b for b in out["auto_beats"] if b["kind"] == "pacing_pulse"])

    def test_beat_director_unchanged_without_flag(self):
        from vidlib.plan.beat_director import direct_beats
        params = {"props": [{"id": "x", "type": "box"}]}
        sb = {"story_film": False, "shots": [{"id": "C01", "vo": "Nothing else changes here.", "target_sec": 6.0,
                                               "code": {"scene": "stage", "params": params}}]}
        out = direct_beats(sb)
        self.assertTrue([b for b in out["auto_beats"] if b["kind"] == "pacing_pulse"], "baseline cũ giữ nguyên")


class TestSubjectMap(unittest.TestCase):
    def _map(self, box):
        from vidlib.render.subject_map import SubjectMap
        segs = [{"sid": "C01", "start_f": 30, "n": 90}]
        return SubjectMap(segs, {"C01": [{"f": f, "box": box} for f in range(0, 90, 3)]})

    def test_subject_low_moves_captions_to_top(self):
        sm = self._map([300, 900, 800, 1700])          # người đứng, chân xuống tới 1700 px
        self.assertEqual(sm.band(1.2, 2.5), "top")

    def test_subject_high_keeps_bottom(self):
        sm = self._map([300, 400, 800, 1100])
        self.assertEqual(sm.band(1.2, 2.5), "bottom")

    def test_no_boxes_is_old_behaviour(self):
        from vidlib.render.subject_map import SubjectMap
        sm = SubjectMap([{"sid": "C01", "start_f": 0, "n": 30}], {})
        self.assertFalse(sm)
        self.assertEqual(sm.band(0, 1), "bottom")

    def test_covered_share_counts_frames_not_whole_captions(self):
        from vidlib.render.subject_map import SubjectMap
        far, near = [300, 200, 800, 900], [300, 900, 800, 1700]
        boxes = [{"f": f, "box": near if f < 3 else far} for f in range(0, 30, 3)]
        sm = SubjectMap([{"sid": "C01", "start_f": 0, "n": 30}], {"C01": boxes})
        self.assertAlmostEqual(sm.covered_share(0, 0.9, "bottom", 0.12), 0.1)
        self.assertGreater(sm.overlap_share(0, 0.9, "bottom"), 0.12)
        self.assertEqual(sm.covered_share(5, 6, "bottom", 0.12), 0.0)

    def test_caption_layer_uses_top_band_and_reports(self):
        from PIL import Image

        from vidlib.render import autocaptions
        vo = {"lines": [{"words": [{"w": "In", "start": 1.1, "end": 1.3}, {"w": "two", "start": 1.3, "end": 1.6},
                                   {"w": "hundred", "start": 1.6, "end": 2.0}]}]}
        try:
            layer = autocaptions.Layer(vo, "studio_clean")
        except Exception as e:  # pragma: no cover — font thiếu trên máy test
            self.skipTest(f"không dựng được lớp phụ đề: {e}")
        if not layer.chunks:
            self.skipTest("định dạng vo không tạo cụm phụ đề")
        layer.subject_map = self._map([300, 900, 800, 1700])
        img = Image.new("RGB", (1080, 1920), (20, 20, 20))
        cy, _ = layer._choose_cy(img, 0)
        self.assertEqual(cy, 330)
        rep = layer.subject_overlap_report()
        self.assertGreater(rep["top_band_sec"], 0)
        self.assertEqual(rep["over_subject_share"], 0.0)


class TestCiteChipFollowsBand(unittest.TestCase):
    def test_chip_moves_with_band(self):
        from PIL import Image

        from vidlib.plan.facts import CiteChip
        from vidlib.render.subject_map import SubjectMap
        sb = {"shots": [{"id": "C01", "claims": ["K1"]}], "claims": [{"id": "K1", "source": "S1"}],
              "sources": [{"id": "S1", "publisher": "Test Journal", "year": 2011, "title": "x"}]}
        chip = CiteChip(sb)
        if not chip.first.get("C01"):
            self.skipTest("chip nguồn tắt trong cấu hình")
        chip.subject_map = SubjectMap([{"sid": "C01", "start_f": 0, "n": 200}],
                                      {"C01": [{"f": f, "box": [200, 900, 880, 1700]} for f in range(0, 200, 3)]})
        img = Image.new("RGB", (1080, 1920), (0, 0, 0))
        out = chip.draw(img, {"id": "C01"}, 100, 200, t0=0.0)
        arr = np.asarray(out).astype(int).sum(axis=2)
        rows = np.where(arr.max(axis=1) > 60)[0]
        self.assertTrue(len(rows))
        self.assertLess(rows.mean(), 600, "chip lên dải trên khi vật chiếm dải dưới")


if __name__ == "__main__":
    unittest.main()


class StoryFilmS3S4Test(unittest.TestCase):
    """Vòng 2 tuần 27 — S3 nhân vật đi tới thật + máy bám; S4 bày biện nơi chốn theo dữ liệu."""

    def _sb(self, props, set_="track", place=None, camera=None):
        params = {"set": set_, "props": props}
        if place:
            params["place"] = place
        if camera:
            params["camera"] = camera
        return {"story_film": True, "shots": [{"id": "C01", "code": {"scene": "stage", "params": params}}]}

    def test_runner_gets_travel_and_follow_camera(self):
        from vidlib.plan.story_film import apply_story_film
        sb = apply_story_film(self._sb([{"id": "runner", "type": "card2d", "draw": "rig:athlete", "action": "run"}],
                                       camera={"move": "orbit_slow", "of": "runner", "dist": 3, "angle": 60}))
        p = sb["shots"][0]["code"]["params"]
        self.assertGreater(p["props"][0]["travel"], 2.0)
        self.assertEqual(p["camera"]["move"], "follow_lock")
        self.assertEqual(p["camera"]["of"], "runner")
        self.assertNotIn("dist", p["camera"])

    def test_stationary_and_indoor_are_left_alone(self):
        from vidlib.plan.story_film import apply_story_film
        sb = apply_story_film(self._sb([{"id": "a", "type": "card2d", "action": "cycle", "stationary": True}]))
        self.assertNotIn("travel", sb["shots"][0]["code"]["params"]["props"][0])
        sb = apply_story_film(self._sb([{"id": "b", "type": "card2d", "action": "cycle"}], set_="gym"))
        self.assertNotIn("travel", sb["shots"][0]["code"]["params"]["props"][0])

    def test_auto_keyframes_replaced_by_real_speed(self):
        from vidlib.plan.story_film import apply_story_film
        horse = {"id": "horse", "type": "card2d", "action": "run", "ease_reason": "accel_brake_max_3mps2",
                 "keys": [{"u": 0, "at": [-0.7, 0, 0]}, {"u": 1, "at": [0.5, 0, 0], "ease": "easeOut"}]}
        p = apply_story_film(self._sb([horse]))["shots"][0]["code"]["params"]
        h = p["props"][0]
        self.assertGreater(h["travel"], 2.0)
        self.assertFalse(any("at" in k for k in h["keys"]))

    def test_dressing_by_place_keyword_and_repeat_along_travel(self):
        from vidlib.plan.story_film import apply_story_film
        sb = apply_story_film(self._sb([{"id": "r", "type": "card2d", "action": "ride"},
                                        {"id": "horse", "type": "card2d", "action": "run"}], place="riding arena at dusk"))
        p = sb["shots"][0]["code"]["params"]
        dress = [x for x in p["props"] if x.get("role") == "dressing"]
        self.assertEqual(p["_dressed"], "riding_arena")
        self.assertGreaterEqual(len(dress), 12)
        self.assertTrue(all(x["frame"] is False for x in dress))
        xs = [x["at"][0] for x in dress]
        self.assertGreater(max(xs) - min(xs), 15.0)      # dài theo quãng ngựa chạy, không chỉ ở giữa
        again = apply_story_film(sb)                      # idempotent
        self.assertEqual(len([x for x in again["shots"][0]["code"]["params"]["props"] if x.get("role") == "dressing"]),
                         len(dress))

    def test_inside_and_black_sets_are_not_dressed(self):
        from vidlib.plan.story_film import apply_story_film
        p = apply_story_film(self._sb([{"id": "b", "type": "brain_v2"}], set_="black"))["shots"][0]["code"]["params"]
        self.assertFalse(any(x.get("role") == "dressing" for x in p["props"]))

    def test_dressing_models_exist_in_library(self):
        from vidlib.common import ROOT, load_json
        from vidlib.core import assets3d
        cfg = load_json(os.path.join(ROOT, "config", "set_dressing.json"), {})
        for name, v in cfg["variants"].items():
            for it in v["items"]:
                for t in [it["type"]] + it.get("cycle", []):
                    self.assertTrue(assets3d.job_data(t[6:]), f"{name}: {t}")

    def test_story_lint_ignores_dressing(self):
        from vidlib.plan import story_lint
        sh = {"id": "C01", "vo": "A robot strokes your palm.", "code": {"params": {"set": "tabletop", "props": [
            {"id": "dress_1", "type": "model:robot", "role": "dressing", "frame": False}]}}}
        errs = [e for e in story_lint.lint_shots({"shots": [sh]}) if "dress_1" in str(e)]
        self.assertEqual(errs, [])


class StoryFilmLintFixesTest(unittest.TestCase):
    """Đoạn chết tính chuyển động liên tục; người cưỡi theo ngựa; vật được 'người làm hộ' (acts_for)."""

    def _stage(self, props, sf=True):
        return {"story_film": sf, "shots": [{"id": "C01", "mode": "code", "target_sec": 8,
                                             "code": {"scene": "stage", "params": {"set": "street", "props": props}}}]}

    def test_running_card_is_not_dead_air_in_story_film(self):
        from vidlib.qa import retention
        props = [{"id": "r", "type": "card2d", "action": "run", "travel": 2.8}]
        self.assertEqual(retention.dead_air(self._stage(props)), [])
        self.assertTrue(retention.dead_air(self._stage(props, sf=False)))     # cờ tắt: hành vi cũ giữ nguyên

    def test_channel_ramp_counts_as_change(self):
        from vidlib.qa import retention
        props = [{"id": "b", "type": "body", "keys": [{"u": 0, "focus_tint": 0}, {"u": 1, "focus_tint": 0.8}]}]
        self.assertEqual(retention.dead_air(self._stage(props)), [])
        still = [{"id": "b", "type": "body", "keys": [{"u": 0, "focus_tint": 0.5}]}]
        self.assertTrue(retention.dead_air(self._stage(still)))

    def test_rider_on_travelling_horse_is_not_in_place(self):
        from vidlib.plan import story_lint
        sh = {"id": "C01", "vo": "The rider trots on.", "code": {"params": {"set": "track", "props": [
            {"id": "horse", "type": "card2d", "action": "trot", "travel": 3.6},
            {"id": "rider", "type": "card2d", "action": "ride", "ride_of": "horse"}]}}}
        errs = [e for e in story_lint.lint_shots({"shots": [sh]}) if "in_place" in str(e)]
        self.assertEqual(errs, [])

    def test_acts_for_helper_makes_named_model_active(self):
        from vidlib.plan import story_lint
        oven = {"id": "oven", "type": "model:microwave"}
        glow = {"id": "glow", "type": "glow", "acts_for": "oven",
                "keys": [{"u": 0, "opacity": 0.2}, {"u": 0.3, "opacity": 0.9}]}
        sh = {"id": "C01", "vo": "The microwave hums.", "code": {"params": {"set": "tabletop", "props": [oven, glow]}}}
        idle = [e for e in story_lint.lint_shots({"shots": [sh]}) if "named_actor_idle" in str(e)]
        self.assertEqual(idle, [])


class TimelineFreshTest(unittest.TestCase):
    def test_stale_timeline_detected_and_numbers_ignored(self):
        import json
        import tempfile
        from unittest import mock

        from vidlib.qa import retention
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "p", "audio"))
            with open(os.path.join(d, "p", "audio", "vo_alignment.json"), "w", encoding="utf-8") as fh:
                json.dump({"text": "[excited] In one thousand nine hundred twelve, cats slept. Why?"}, fh)
            with mock.patch.object(retention, "PROJECTS", d):
                same = {"shots": [{"vo": "In 1912, cats slept."}, {"vo": "Why?"}]}
                edited = {"shots": [{"vo": "Why do cats sleep?"}]}
                self.assertTrue(retention.timeline_fresh(same, "p"))
                self.assertFalse(retention.timeline_fresh(edited, "p"))


class SubjectEdgeClipTest(unittest.TestCase):
    def test_edge_clip_from_engine_boxes(self):
        import json
        import tempfile

        from vidlib.qa import lightcheck
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "code", "C01"))
            boxes = [{"f": 0, "box": [300, 400, 700, 1500]}, {"f": 3, "box": [0, 400, 500, 1500]}]
            with open(os.path.join(d, "code", "C01", "meta.json"), "w", encoding="utf-8") as fh:
                json.dump({"subject_boxes": boxes}, fh)
            self.assertEqual(lightcheck.subject_edge_clip(d, "C01"), 0.5)
            self.assertIsNone(lightcheck.subject_edge_clip(d, "C09"))


class StationaryKeepsPlaceTest(unittest.TestCase):
    def test_stationary_drop_auto_walk_keys(self):
        from vidlib.plan.story_film import apply_story_film
        pr = {"id": "runner", "type": "card2d", "action": "drink", "stationary": True, "at": [-1.2, 0, 0], "gait": "run",
              "keys": [{"u": 0.0, "at": [-1.2, 0, 0]}, {"u": 1.0, "at": [1.2, 0, 0], "ease": "sine"},
                       {"u": 0.5, "expr": "happy"}]}
        sb = {"story_film": True, "shots": [{"id": "C09", "mode": "code", "vo": "Drink as you go.",
                                             "code": {"scene": "stage", "params": {"set": "street", "props": [pr]}}}]}
        out = apply_story_film(sb)["shots"][0]["code"]["params"]["props"][0]
        self.assertEqual(out["at"], [-1.2, 0, 0])
        self.assertNotIn("gait", out)
        self.assertFalse(any("at" in k for k in out.get("keys") or []))
        self.assertTrue(any(k.get("expr") == "happy" for k in out["keys"]))


class VerbMotionAuthoredActionTest(unittest.TestCase):
    """Lời có "riders and runners" + nhân vật card2d action run → không tự sinh ngựa."""

    def test_authored_run_beats_ride_noun(self):
        from vidlib.plan import verb_motion
        sb = {"shots": [{"id": "C05", "vo": "So what do riders and runners have in common?",
                         "code": {"engine": "three", "scene": "stage", "params": {"set": "street", "props": [
                             {"id": "runner", "type": "card2d", "draw": "rig:marathoner", "action": "run",
                              "at": [0, 0, 0]}]}}}]}
        out = verb_motion.apply_verb_motion(sb)
        props = out["shots"][0]["code"]["params"]["props"]
        self.assertFalse(any(pr.get("ride_of") or pr.get("id") == "mount_horse" for pr in props))
        self.assertEqual(next(pr for pr in props if pr["id"] == "runner")["action"], "run")
