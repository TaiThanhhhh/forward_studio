"""Unit tests for VIỆC 5 — hybrid_grammar QA check and config."""
import json
import os
import unittest

from vidlib.common import ROOT
from vidlib.qa import runner


class TestHybridGrammar(unittest.TestCase):
    def test_config_hybrid_grammar_has_four_layers(self):
        with open(os.path.join(ROOT, "config", "hybrid_grammar.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        self.assertEqual(set(cfg["layers"].keys()), {"world", "character", "ink", "flat_moment"})
        self.assertGreater(cfg["paper"]["thickness"], 0)
        self.assertEqual(cfg["paper"]["look"], "cutout")

    def test_runner_resolves_hybrid_grammar_id(self):
        self.assertEqual(runner.resolve_id("ngữ pháp hybrid (hybrid_grammar)"), "hybrid_grammar")


if __name__ == "__main__":
    unittest.main()
