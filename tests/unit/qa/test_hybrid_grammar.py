"""Unit tests for VIỆC 5 — hybrid_grammar QA check and config."""
import json
import os
import unittest

from vidlib.common import ROOT
from vidlib.qa import runner
from vidlib.qa.checks.visual_craft import check_hybrid_grammar


class TestHybridGrammar(unittest.TestCase):
    def test_config_hybrid_grammar_has_four_layers(self):
        with open(os.path.join(ROOT, "config", "hybrid_grammar.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        self.assertEqual(set(cfg["layers"].keys()), {"world", "character", "ink", "flat_moment"})
        self.assertGreater(cfg["paper"]["thickness"], 0)
        self.assertEqual(cfg["paper"]["look"], "cutout")

    def test_compliant_hybrid_storyboard_is_green(self):
        sb = {
            "hybrid_grammar": True,
            "shots": [
                {
                    "id": "C01",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "apartment_night",
                            "props": [
                                {"id": "hero", "type": "bulb", "at": [0, 0.5, 0]},
                                {
                                    "id": "person",
                                    "type": "card2d",
                                    "draw": "rig:casual",
                                    "look": "cutout",
                                    "thickness": 0.025,
                                    "cut_edge": True,
                                    "at": [-0.5, 0, 0],
                                },
                            ],
                            "overlay2d": [{"of": "hero", "text": "1901 BULB"}],
                        },
                    },
                },
                {
                    "id": "C02",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {"set": "apartment_night", "props": [{"id": "h2", "type": "bulb", "at": [0, 0.5, 0]}]},
                    },
                },
            ],
        }
        chk = check_hybrid_grammar(sb)
        self.assertEqual(chk.id, "hybrid_grammar")
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)

    def test_flat_2d_character_and_sandwiched_html_is_yellow(self):
        sb = {
            "shots": [
                {
                    "id": "C01",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "apartment_night",
                            "props": [{"id": "flat_guy", "type": "character", "at": [0, 0, 0]}],
                            "overlay2d": [{"text": "FLOATING LABEL"}],
                        },
                    },
                },
                {
                    "id": "C02",
                    "code": {"engine": "html", "scene": "fact", "params": {"text": "Card"}},
                },
                {
                    "id": "C03",
                    "code": {"engine": "three", "scene": "stage", "params": {"set": "apartment_night", "props": []}},
                },
            ]
        }
        chk = check_hybrid_grammar(sb)
        self.assertEqual(chk.severity, "yellow")
        self.assertIsNone(chk.ok)
        self.assertIn("character", chk.detail)
        self.assertIn("chen giữa video three", chk.detail)
        self.assertIn("thiếu neo", chk.detail)

    def test_runner_resolves_hybrid_grammar_id(self):
        self.assertEqual(runner.resolve_id("ngữ pháp hybrid (hybrid_grammar)"), "hybrid_grammar")


if __name__ == "__main__":
    unittest.main()
