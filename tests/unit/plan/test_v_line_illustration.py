"""Unit test & kiểm chứng cho PHẦN V (V1–V6 — Mỗi câu một hình minh hoạ đúng ý)."""

import os
import tempfile
import unittest

from vidlib.pipeline import make as make_mod
from vidlib.plan import story_lint, storyboard, svg_gen, visual_intent
from vidlib.qa.checks import shot_match

SIDE_STITCH_LINES = [
    ("C01", "hook", "Why do runners suddenly get a sharp side stitch mid-run?"),
    ("C02", "setup", "Most runners blame a cramp in the muscle."),
    ("C03", "escalate", "Studies measured two hundred volunteers on treadmills."),
    ("C04", "escalate", "Running compared to horseback riding triggers the same pain."),
    ("C05", "escalate", "Your diaphragm pumps up and down with every breath."),
    ("C06", "escalate", "Water sloshing in your stomach pulls downward on every stride."),
    ("C07", "escalate", "Inside your abdomen, two wet layers of peritoneum rub together."),
    ("C08", "escalate", "Friction irritates the phrenic nerve signal to your shoulder."),
    ("C09", "escalate", "Scientists found sugary drinks double the stitch risk."),
    ("C10", "escalate", "Wait, it is not actually a muscle cramp at all."),
    ("C11", "payoff", "The sharp pain bursts when those wet linings tug apart."),
    ("C12", "twist", "Even riders sitting on a horse feel that exact stab."),
    ("C13", "outro", "So next time, sip less before running and exhale slowly."),
]

SOURCES = [{
    "id": "S1", "title": "Morton & Callister 2015", "publisher": "Sports Medicine", "year": 2015,
    "url": "https://pubmed.ncbi.nlm.nih.gov/25164465/", "kind": "journal",
}]


def _side_stitch_13_before():
    """Bản nháp TRƯỚC PHẦN V: 13 câu nhưng lặp cùng một runner chỉ đổi góc máy."""
    shots = []
    for idx, (sid, beat, vo) in enumerate(SIDE_STITCH_LINES):
        shots.append({
            "id": sid, "beat": beat, "vo": vo, "target_sec": 3.0, "mode": "code",
            "code": {
                "engine": "three", "scene": "stage",
                "params": {
                    "set": "track",
                    "camera": {"move": "push_in" if idx % 2 == 0 else "orbit_slow", "dist": 3.0 + (idx % 3) * 0.4},
                    "props": [{
                        "id": "runner_main", "type": "creature", "species": "adult",
                        "action": "run", "travel": 2.5, "role": "hero",
                    }],
                },
            },
        })
    return {
        "topic": "Why do runners get a side stitch?",
        "story_film": True, "line_illustration": True, "sources": SOURCES,
        "question_arc": {
            "answer_shot": "C11",
            "takeaway": {"shot": "C13", "text": "Sip less and exhale slowly.", "source": "S1"},
        },
        "shots": shots,
    }


def _side_stitch_13_after():
    """Bản nháp SAU PHẦN V: mỗi câu một hình minh hoạ đúng loại câu + từ khoá."""
    codes = [
        ("three", "stage", {"set": "track", "props": [{
            "id": "runner_stitch", "type": "creature", "species": "adult",
            "action": "run", "travel": 3.0, "role": "hero",
        }]}),
        ("three", "stage", {"set": "black", "inside_view": True, "props": [{
            "id": "muscle_cramp", "type": "muscle_fiber", "role": "hero",
        }]}),
        ("html", "dossier", {
            "tag": "SPORTS MED 2015", "headline": "200 volunteers on treadmills",
            "evidence": [{"k": "Volunteers", "v": "200"}], "highlight": "200",
        }),
        ("html", "compare", {
            "left": {"icon": "runner", "label": "Running", "value": 69, "unit": "%"},
            "right": {"icon": "horse", "label": "Riding", "value": 62, "unit": "%"},
        }),
        ("three", "stage", {"set": "black", "shell": "inside_body", "inside_view": True, "props": [{
            "id": "diaphragm_pump", "type": "body", "organ": "diaphragm", "focus": "diaphragm", "role": "hero",
        }]}),
        ("three", "stage", {
            "set": "black", "shell": "inside_body", "inside_view": True,
            "props": [{"id": "stomach_water", "type": "body", "organ": "stomach", "focus": "stomach", "role": "hero"}],
            "overlay2d": [{"kind": "insert", "of": "stomach_water", "text": "Water pulls down", "u0": 0.1, "u1": 0.9}],
        }),
        ("html", "xray_cutaway", {
            "shell_icon": "abdomen", "core_icon": "peritoneum", "callout_label": "Peritoneum layers",
        }),
        ("html", "process", {
            "title": "Nerve signal",
            "steps": [{"icon": "nerve", "label": "Friction"}, {"icon": "signal", "label": "Phrenic nerve"}],
        }),
        ("html", "hero_stat", {"number": 2, "suffix": "x", "label": "Sugary drinks risk"}),
        ("html", "fact", {"text": "Not a muscle cramp", "em": "MYTH", "icon": "muscle"}),
        ("three", "stage", {
            "set": "black", "shell": "inside_body", "cutaway": {"of": "lining_tug", "plane": "z"},
            "props": [{"id": "lining_tug", "type": "body", "organ": "peritoneum", "focus": "peritoneum", "role": "hero"}],
        }),
        ("three", "stage", {"set": "street", "props": [
            {"id": "horse_mount", "type": "creature", "species": "horse", "action": "ride", "travel": 2.5, "role": "hero"},
            {"id": "rider_main", "type": "creature", "species": "adult", "action": "ride", "ride_of": "horse_mount"},
        ]}),
        ("three", "stage", {"set": "track", "props": [
            {"id": "bottle_sip", "type": "model:bottle-a-brown", "role": "hero"},
            {"id": "runner_exhale", "type": "creature", "species": "adult", "action": "drink", "stationary": True},
        ]}),
    ]
    shots = []
    for idx, ((sid, beat, vo), (eng, sc, prm)) in enumerate(zip(SIDE_STITCH_LINES, codes)):
        sh = {
            "id": sid, "beat": beat, "vo": vo, "target_sec": 2.4 if idx == 0 else 3.0,
            "mode": "code", "code": {"engine": eng, "scene": sc, "params": prm},
        }
        if sid == "C03":
            sh["claims"] = ["K1"]
        elif sid == "C09":
            sh["claims"] = ["K2"]
        shots.append(sh)
    return {
        "topic": "Why do runners get a side stitch?",
        "story_film": True, "line_illustration": True, "sources": SOURCES,
        "claims": [
            {"id": "K1", "text": "200 volunteers measured", "value": 200, "source": "S1"},
            {"id": "K2", "text": "Sugary drinks 2x risk", "value": 2, "source": "S1"},
        ],
        "question_arc": {
            "answer_shot": "C11",
            "takeaway": {"shot": "C13", "text": "Sip less and exhale slowly.", "source": "S1"},
        },
        "shots": shots,
    }


class TestPartVLineIllustration(unittest.TestCase):
    def test_v1_v2_analyze_sentence_and_grammar_types(self):
        self.assertEqual(visual_intent.classify_sentence("Studies found 200 volunteers had pain."), "claim")
        self.assertEqual(visual_intent.classify_sentence("Running compared to cycling burns more."), "comparison")
        self.assertEqual(visual_intent.classify_sentence("Your heart pumps 70 percent faster."), "number")
        self.assertEqual(visual_intent.classify_sentence("Inside the stomach, water rubs the membrane."), "mechanism")
        self.assertEqual(visual_intent.classify_sentence("So next time, drink slowly before running."), "takeaway")

        sb = storyboard.normalize(_side_stitch_13_after())
        self.assertIn("visual_intents", sb)
        self.assertEqual(len(sb["visual_intents"]), 13)
        self.assertTrue(all(it.get("intent_type") and it.get("keywords") for it in sb["visual_intents"]))

    def test_v3_before_fails_and_after_passes_illustration_and_variety(self):
        before = storyboard.normalize(_side_stitch_13_before())
        before_iss = story_lint.lint_variety(before) + story_lint.lint_illustration_match(before)
        before_errs = [i for i in before_iss if i["level"] == "error"]
        self.assertGreaterEqual(len(before_errs), 8, f"Bản nháp trước phải bị chặn mạnh: {before_errs}")

        after = storyboard.normalize(_side_stitch_13_after())
        after_iss = story_lint.lint_variety(after) + story_lint.lint_illustration_match(after)
        after_errs = [i for i in after_iss if i["level"] == "error"]
        self.assertEqual(after_errs, [], f"Bản nháp sau PHẦN V còn lỗi: {after_errs}")

        scores = [shot_match.fallback_score(sh, actors=True)[0] for sh in after["shots"]]
        matched_ratio = sum(1 for sc in scores if sc >= 0.5) / len(scores)
        self.assertGreaterEqual(matched_ratio, 0.80, f"Tỉ lệ khớp từ khoá thấp: {scores}")

    def test_v4_insert_limit_and_label_word_limit(self):
        sb = _side_stitch_13_after()
        sb["shots"][0]["code"]["params"]["overlay2d"] = [
            {"kind": "icon_pop", "icon": "water", "text": "Too many words in label here"},
            {"kind": "pip", "icon": "lungs", "text": "Lungs"},
            {"kind": "diagram", "steps": ["A", "B"]},
        ]
        iss = story_lint.lint_illustration_match(sb)
        wheres = [i["where"] for i in iss]
        self.assertIn("C01/insert_limit", wheres)
        self.assertIn("C01/insert_label", wheres)

    def test_v5_svg_style_lint_and_retry_to_registry(self):
        bad_svg = '<svg viewBox="0 0 128 128"><text x="10" y="20">NO TEXT</text></svg>'
        self.assertTrue(svg_gen.lint_svg_style(bad_svg))

        good_svg = (
            '<svg viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg">'
            '<circle cx="64" cy="64" r="40" fill="#F2A33A" stroke="#F2F4F8" stroke-width="5"/>'
            '<line x1="34" y1="64" x2="94" y2="64" stroke="#F2F4F8" stroke-width="5"/>'
            '</svg>'
        )
        self.assertEqual(svg_gen.lint_svg_style(good_svg), [])

        def fake_gen(cid, desc, prev_errs, attempt):
            return bad_svg if attempt == 1 else good_svg

        with tempfile.TemporaryDirectory() as tmp:
            res = svg_gen.generate_or_retry_2d(
                "peritoneum_valve", "two wet membrane layers",
                generator_fn=fake_gen, registry_dir=tmp, max_retries=2, use_browser=False,
            )
            self.assertTrue(res["ok"], res)
            self.assertEqual(res["attempts"], 2)
            self.assertTrue(os.path.isfile(res["path"]))
            self.assertTrue(os.path.isfile(res["preview"]))
            res2 = svg_gen.generate_or_retry_2d("peritoneum_valve", "two wet membrane layers", registry_dir=tmp)
            self.assertEqual(res2["source"], "registry_2d")

            fail_res = svg_gen.generate_or_retry_2d(
                "broken_item", "bad",
                generator_fn=lambda *_a: bad_svg, registry_dir=tmp, max_retries=2, use_browser=False,
            )
            self.assertFalse(fail_res["ok"])
            self.assertEqual(fail_res["source"], "card2d_fallback")

    def test_v6_explainer_v2_profile_does_not_change_defaults(self):
        prof = make_mod.load_profile("explainer_v2")
        for key in ("story_film", "line_illustration", "shot_match", "motion_director",
                    "scene_manifest", "punch_center_captions", "chapter_pill"):
            self.assertTrue(prof.get(key), f"explainer_v2 thiếu cờ {key}")
        defaults = make_mod._motion_flags()
        self.assertFalse(defaults.get("line_illustration"))
        self.assertFalse(defaults.get("story_film"))


if __name__ == "__main__":
    unittest.main()
