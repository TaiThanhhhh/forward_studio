"""Spec 3.2, 3.3, 3.4, 4.3, 5.2, 5.3 — Unit tests cho an toàn kênh YouTube, score-calibrate, sequel/remake, hook_variants."""
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from vidlib import ideas, seo, storyboard, viralscore, ytupload
from vidlib.common import StudioError


class _Exec:
    def __init__(self, data):
        self._data = data

    def execute(self):
        return self._data


class _FakeYT:
    def __init__(self, privacy="public", age_days=5, existing_comments=None):
        self.privacy = privacy
        self.age_days = age_days
        self.existing_comments = existing_comments or []
        self.updated_bodies = []
        self.inserted_comments = []

    def videos(self):
        outer = self

        class _V:
            def list(self, **kw):
                pub = (datetime.now(timezone.utc) - timedelta(days=outer.age_days)).isoformat()
                return _Exec({"items": [{
                    "id": kw.get("id", "vid123"),
                    "status": {"privacyStatus": outer.privacy},
                    "snippet": {
                        "title": "Old Running Title About Heart Rate Drift",
                        "description": "Original description preserved.",
                        "tags": ["running", "heart rate"],
                        "categoryId": "27",
                        "defaultLanguage": "en",
                        "publishedAt": pub,
                    },
                    "statistics": {"viewCount": "1234"},
                }]})

            def update(self, **kw):
                outer.updated_bodies.append(kw["body"])
                return _Exec({"id": kw["body"]["id"]})

        return _V()

    def commentThreads(self):
        outer = self

        class _C:
            def list(self, **kw):
                return _Exec({"items": outer.existing_comments})

            def insert(self, **kw):
                outer.inserted_comments.append(kw["body"])
                return _Exec({"id": "cmt_001"})

        return _C()


class ApiSafetyAndContentTests(unittest.TestCase):
    def test_title_check_good_and_bad(self):
        sb = {"publish": {"primary_keyword": "heart rate"}}
        self.assertEqual(seo.check_title("Why Your Heart Rate Rises on Easy Runs", sb), [])
        bad = seo.check_title("SHOCKING SECRET!! #viral", sb)
        self.assertGreaterEqual(len(bad), 4)

    def test_retitle_enforces_3_days_once_only_and_preserves_snippet(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "out"), exist_ok=True)
            with open(os.path.join(tmp, "out", "youtube_upload.json"), "w", encoding="utf-8") as fh:
                json.dump({"video_id": "vid123"}, fh)
            with open(os.path.join(tmp, "storyboard.json"), "w", encoding="utf-8") as fh:
                json.dump({"publish": {"primary_keyword": "heart rate"}}, fh)

            # Dưới 3 ngày -> từ chối
            with self.assertRaises(StudioError):
                ytupload.retitle(
                    tmp, title="Your Heart Rate Rises Even Without Speed",
                    service=_FakeYT(age_days=1), yes=True,
                )

            # Đủ 5 ngày -> thành công và giữ nguyên description/tags/categoryId
            yt = _FakeYT(age_days=5)
            ytupload.retitle(tmp, title="Your Heart Rate Rises Even Without Speed", service=yt, yes=True)
            self.assertEqual(len(yt.updated_bodies), 1)
            snip = yt.updated_bodies[0]["snippet"]
            self.assertEqual(snip["description"], "Original description preserved.")
            self.assertEqual(snip["tags"], ["running", "heart rate"])
            self.assertEqual(snip["categoryId"], "27")

            # Lần đổi thứ 2 -> từ chối
            with self.assertRaises(StudioError):
                ytupload.retitle(tmp, title="Another Heart Rate Title After First Change", service=yt, yes=True)

    def test_comment_video_enforces_public_once_and_no_link_or_begging(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "out"), exist_ok=True)
            with open(os.path.join(tmp, "out", "youtube_upload.json"), "w", encoding="utf-8") as fh:
                json.dump({"video_id": "vid123"}, fh)
            with open(os.path.join(tmp, "storyboard.json"), "w", encoding="utf-8") as fh:
                cmt = "Have you noticed your heart rate climbing at mile 8?"
                json.dump({"publish": {"youtube_shorts": {"pinned_comment": cmt}}}, fh)

            # Private -> từ chối
            with self.assertRaises(StudioError):
                ytupload.comment_video(tmp, service=_FakeYT(privacy="private"), yes=True)

            # Public -> đăng thành công lần 1
            yt = _FakeYT(privacy="public")
            res = ytupload.comment_video(tmp, service=yt, yes=True)
            self.assertEqual(res["comment_id"], "cmt_001")
            self.assertEqual(len(yt.inserted_comments), 1)

            # Lần 2 -> từ chối
            with self.assertRaises(StudioError):
                ytupload.comment_video(tmp, service=yt, yes=True)

        self.assertTrue(ytupload.validate_seed_comment("Check https://example.com for more"))
        self.assertTrue(ytupload.validate_seed_comment("Please like and subscribe!"))

    def test_viralscore_calibrate_6_axes(self):
        samples = [
            {
                "slug": "a", "averageViewDuration": 28.0,
                "axes": {
                    "hook_loop": 90, "narrative_freshness": 80, "visual_craft": 70,
                    "camera_matchcut": 60, "audio_tension": 85, "retention_pacing": 88,
                },
            },
            {
                "slug": "b", "averageViewDuration": 18.0,
                "axes": {
                    "hook_loop": 50, "narrative_freshness": 60, "visual_craft": 75,
                    "camera_matchcut": 70, "audio_tension": 55, "retention_pacing": 52,
                },
            },
            {
                "slug": "c", "averageViewDuration": 24.0,
                "axes": {
                    "hook_loop": 75, "narrative_freshness": 72, "visual_craft": 72,
                    "camera_matchcut": 65, "audio_tension": 70, "retention_pacing": 74,
                },
            },
        ]
        res = viralscore.calibrate(samples, log=lambda *_: None)
        self.assertEqual(len(res["correlations"]), 6)
        self.assertGreater(res["correlations"]["hook_loop"], 0.9)

    def test_sequel_remake_and_hook_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            p_dir = os.path.join(tmp, "demo-run")
            os.makedirs(p_dir, exist_ok=True)
            with open(os.path.join(p_dir, "storyboard.json"), "w", encoding="utf-8") as fh:
                json.dump({
                    "topic": "Why runners hit the wall",
                    "style_resolved": "plate-night",
                    "voice_resolved": "Brian",
                    "narrative": "myth_fact",
                    "shots": [{"id": "C01", "vo": "Original hook."}],
                }, fh)
            with mock.patch("vidlib.common.PROJECTS", tmp):
                sq_dir, sq_plan = ideas.make_sequel("demo-run")
                self.assertEqual(sq_plan["parent_slug"], "demo-run")
                self.assertEqual(sq_plan["style"], "plate-night")
                self.assertTrue(os.path.isdir(sq_dir))

                rm_dir, rm_sb = ideas.make_remake("demo-run")
                self.assertEqual(rm_sb["parent_slug"], "demo-run")
                self.assertEqual(rm_sb["duration_profile"], "short")
                self.assertIn("remake_hook_todo", rm_sb["shots"][0])
                self.assertTrue(os.path.isdir(rm_dir))

        sb = {
            "title": "Base",
            "shots": [{"id": "C01", "vo": "Base hook"}, {"id": "C02", "vo": "Body"}],
            "hook_variants": [
                {"vo": "Hook A", "title": "Title A"},
                {"vo": "Hook B", "title": "Title B"},
            ],
        }
        v1 = storyboard.apply_hook_variant(sb, 1)
        v2 = storyboard.apply_hook_variant(sb, 2)
        self.assertEqual(v1["shots"][0]["vo"], "Hook A")
        self.assertEqual(v2["shots"][0]["vo"], "Hook B")
        self.assertEqual(v1["shots"][1]["vo"], v2["shots"][1]["vo"])


if __name__ == "__main__":
    unittest.main()
