"""D-067 — nhịp động tác: chạm đúng khung, lấy đà ngược, vật cứng không bị xuyên, mắt tới trước ngực; tìm mốc từ mã phim."""
import importlib.util
import os
import unittest

import numpy as np

from scripts.films import poses, precheck
from scripts.films import touch as touch_check

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("beats", os.path.join(ROOT, "engines", "closeup", "beats.py"))
beats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(beats)


class FakeMove:
    """Người quay nhìn từ thẳng trước mặt sang bên trong khung 20–32."""

    def __init__(self):
        self.layers = {}

    def pose(self, g):
        u = beats.ease((g - 20) / 12)
        return {"look": (3.0 * u, -3.0, 1.4)}

    def plus(self, *layers):
        for q in layers:
            self.layers |= q
        return self


class Stroke(unittest.TestCase):
    def test_touches_exactly_on_the_word(self):
        for hard in (0.0, 0.5, 1.0):
            go = beats.stroke(40, up=11, hold=8, hard=hard)
            self.assertAlmostEqual(go(40), 1.0, places=9)
            self.assertAlmostEqual(go(10), 0.0, places=9)
            self.assertLess(go(39), 1.0)

    def test_winds_up_the_other_way_first(self):
        go = beats.stroke(40, up=11, wind=0.1)
        self.assertAlmostEqual(min(go(g) for g in range(0, 41)), -0.1, places=6)

    def test_never_goes_through_a_solid_thing(self):
        go = beats.stroke(40, up=9, hold=12, hard=1.0)
        self.assertLessEqual(max(go(g / 4) for g in range(0, 400)), 1.0 + 1e-9)

    def test_free_target_overshoots_then_rests(self):
        go = beats.stroke(40, up=9, down=None, over=0.06)
        top = max(go(g / 4) for g in range(160, 400))
        self.assertAlmostEqual(top, 1.06, places=2)
        self.assertAlmostEqual(go(90), 1.0, places=3)

    def test_moves_without_jumps(self):
        go = beats.stroke(40, up=11, hold=6, down=14, over=0.05)
        step = max(abs(go(g + 1) - go(g)) for g in range(0, 100))
        self.assertLess(step, 0.26)

    def test_hand_path_is_curved_and_lands_on_target(self):
        p = beats.reach((0, 0, 0), (0.4, 0, 0), beats.stroke(40, up=20, wind=0.0, hard=0.0), arc=(0, 0, 1), bulge=0.15)
        self.assertAlmostEqual(p(40)[0], 0.4, places=9)
        self.assertAlmostEqual(p(40)[2], 0.0, places=9)
        self.assertAlmostEqual(p(30)[2], 0.06, places=3)


class Alive(unittest.TestCase):
    def test_eyes_lead_and_chest_follows(self):
        m = beats.alive(FakeMove(), at=0)
        eyes, chest, hips = (lambda g, k=k: m.layers[k](g)[1] for k in ("+eyes", "+ch", "+pelr"))
        self.assertGreater(eyes(18)[0], 0.0)                    # mắt đã đi trước khi đầu quay (khung 20)
        self.assertLess(abs(chest(18)[1]), 0.05)
        self.assertAlmostEqual(eyes(60)[0], 0.0, places=6)      # tới nơi rồi thì mắt và đầu cùng đích
        half = lambda fn: next(g for g in range(100) if abs(fn(g)[1]) >= 0.5 * abs(fn(90)[1]))  # noqa: E731
        self.assertLess(half(chest), half(hips))
        self.assertAlmostEqual(chest(90)[1], 9.0, places=2)     # 20 % của 45 độ

    def test_staged_pose_is_left_alone(self):
        class Still(FakeMove):
            def pose(self, g):
                return {"look": (2.0, -2.0, 1.2)}
        m = beats.alive(Still(), at=0)
        self.assertEqual([round(x, 9) for x in m.layers["+ch"](50)[1]], [0.0, 0.0, 0.0])


class SameLook(unittest.TestCase):
    """Cùng một nhân vật thì người và đồ mặc phải giống nhau ở mọi cảnh."""

    @staticmethod
    def rows(a, b):
        return [{"stage": "table", "f": 2, "worn": {"mara": a}}, {"stage": "piano", "f": 90, "worn": {"mara": b}}]

    def test_changed_top_is_reported(self):
        out = touch_check.changed(self.rows({"top": "a", "skin": "x"}, {"top": "b", "skin": "x"}))
        self.assertEqual(len(out), 1)
        self.assertIn("top", out[0])

    def test_reason_allows_clothes_but_never_face(self):
        old, home = {"top": "a", "skin": "x"}, {"change": "về nhà"}
        self.assertEqual(touch_check.changed(self.rows(old, {"top": "b", "skin": "x", **home})), [])
        self.assertEqual(len(touch_check.changed(self.rows(old, {"top": "a", "skin": "y", **home}))), 1)

    def test_same_look_passes(self):
        self.assertEqual(touch_check.changed(self.rows({"top": "a", "hat": None}, {"top": "a"})), [])


class Cues(unittest.TestCase):
    CODE = '''
def a(S):
    f = lambda w, n=1: S.f("C05", w, n)
    hit = f("tap") + 3
    again = f("tap", 2)
def b(S):
    x = S.f("C06", 0.0), S.f("C06", "ring", nth=3)
    y = S.f(sid, "loose")
'''

    def test_finds_every_cue(self):
        self.assertEqual(poses.cues(self.CODE), [("C05", "tap", 1), ("C05", "tap", 2), ("C06", "ring", 3), ("C06", 0.0, 1)])

    def test_close_frames_are_shot_once(self):
        self.assertEqual(poses.thin([0, 3, 20, 22, 60], 60), [1, 20, 58])
        self.assertEqual(len(poses.thin(range(0, 200, 6), 200)), poses.MOST)

    def test_reminds_when_hands_are_driven_without_beats(self):
        src = {"a_home.py": "m.but('R', **hand_on(p))", "a_lab.py": "go = beats.stroke(3); hand_on(p)", "a_kit.py": "x = 1"}
        self.assertEqual(precheck.stiff(src), ["a_home.py"])

    def test_an_unrelated_ease_does_not_count_as_arm_timing(self):
        tie = "m.hand_on(p)"
        src = {"a.py": f"{tie}\nz = beats.ease(u)", "b.py": f"{tie}  # nhịp tay: để yên", "c.py": f"{tie}  # nhịp tay: "}
        self.assertEqual(precheck.stiff(src), ["a.py", "c.py"])

    def test_people_need_side_light(self):
        src = {"a_home.py": "S.person('her')", "a_lab.py": "S.person('her'); real.mood(sc, face)", "a_kit.py": "x = 1"}
        self.assertEqual(precheck.flat_faces(src), ["a_home.py"])

    def test_dry_cut_is_caught_only_where_an_object_was_promised(self):
        dark, bright = np.zeros((16, 9, 3)), np.full((16, 9, 3), 90.0)
        joins = ("object:quả cam", "cut:cú ngã", "through:bụng chim", "loop")
        shots = [{"id": f"C0{i + 1}", "join": j} for i, j in enumerate(joins)]
        ends = {"C01": (dark, dark), "C02": (bright, dark), "C03": (bright, dark), "C04": (dark, dark)}
        self.assertEqual(precheck.dry_joins(shots, ends), {"C01": 90.0})


if __name__ == "__main__":
    unittest.main()
