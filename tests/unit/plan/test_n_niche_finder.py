"""Unit tests cho PHẦN N — Tìm và chấm điểm chủ đề khoa học niche (N1–N3, offline fixtures)."""

import unittest

from vidlib.common import channel
from vidlib.plan import niche, story_lint


class TestPartNNicheFinder(unittest.TestCase):
    def test_n1_n2_multi_axis_scoring_and_filters_offline(self):
        fixtures = [
            {
                "topic": "Why acoustic levitation traps water drops at nodes",
                "wrong_guess": "People think sound waves only push drops away instead of trapping them.",
                "mechanism": "Standing ultrasound pressure nodes create stable pockets against gravity.",
                "why_few_know": "Published in acoustic physics journals, rarely shown as everyday Shorts.",
                "sources": [
                    {"title": "Nature Physics 2023", "url": "https://doi.org/10.1038/example", "tier": "journal"},
                    {"title": "NASA Acoustics Lab", "url": "https://science.nasa.gov/acoustics", "tier": "gov"},
                ],
                "objects": ["water bottle", "coin"],
                "api_source": "arxiv",
            },
            {
                "topic": "Weak single-source claim",
                "wrong_guess": "Something.",
                "mechanism": "Unverified blog claim.",
                "why_few_know": "Weak.",
                "sources": [{"title": "Random Blog", "url": "https://example.com/blog", "tier": "other"}],
                "objects": ["glass"],
            },
            {
                "topic": "Unproven conspiracy physics hoax",
                "wrong_guess": "Everyone believes standard gravity.",
                "mechanism": "An unproven conspiracy theory with no hedge.",
                "why_few_know": "Disputed.",
                "sources": [
                    {"title": "Gov 1", "url": "https://nasa.gov/1", "tier": "gov"},
                    {"title": "Edu 2", "url": "https://mit.edu/2", "tier": "edu"},
                ],
                "objects": ["planet"],
            },
            {
                "topic": "How to cure cancer overdose with surgery bleeding",
                "wrong_guess": "Medical advice myth.",
                "mechanism": "High medical and graphic risk.",
                "why_few_know": "Risky.",
                "sources": [
                    {"title": "PubMed 1", "url": "https://europepmc.org/1", "tier": "gov"},
                    {"title": "Journal 2", "url": "https://doi.org/10.1000/2", "tier": "journal"},
                ],
                "objects": ["heart"],
            },
        ]
        res = niche.discover_niche_candidates(
            "everyday physics",
            limit=10,
            fixtures=fixtures,
            yt_fn=lambda q: {"videos_found": 12, "quota_used": 100},
        )
        self.assertEqual(len(res["candidates"]), 1)
        self.assertEqual(len(res["rejected"]), 3)
        c0 = res["candidates"][0]
        self.assertGreater(c0["scores"]["total"], 7.0)
        self.assertIn("12 video", c0["coverage"])
        tbl = niche.format_niche_table(res)
        self.assertIn("Niche candidates", tbl)

    def test_n3_niche_share_config_and_red_facts_lint(self):
        self.assertEqual(channel()["identity"]["niche_share"], 0.3)
        sb_bad = {"niche": True, "shots": [{"id": "C01", "vo": "A fact."}]}
        errs = story_lint.lint(sb_bad)
        wheres = [e["where"] for e in errs]
        self.assertIn("niche/claims_missing", wheres)
        self.assertIn("niche/sources_insufficient", wheres)

        sb_ok = {
            "niche": True,
            "claims": ["Ultrasound nodes trap droplets"],
            "sources": ["https://doi.org/10.1038/example", "https://science.nasa.gov/acoustics"],
            "shots": [{"id": "C01", "vo": "A fact."}],
        }
        self.assertEqual(niche.lint_niche_facts(sb_ok), [])


if __name__ == "__main__":
    unittest.main()
