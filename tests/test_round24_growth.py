"""Vòng 24: bìa ↔ hook, từ khoá thật (gợi ý YouTube), vai trò ý tưởng search/viral, nhận diện kênh + series,
tiêu đề theo góc, brief bìa chỉ định frame/circle."""
import os
import tempfile
import unittest
from unittest import mock

from vidlib import identity, ideas, keywords, retention, seo, thumbs
from vidlib import storyboard as sbm
from vidlib.common import StudioError


def _sb(vos, variants, **kw):
    return {"shots": [{"id": f"C0{i + 1}", "vo": v} for i, v in enumerate(vos)],
            "thumbnail": {"variants": variants}, **kw}


class CoverHook(unittest.TestCase):
    def test_words_and_spoken_numbers_match(self):
        self.assertIn("lactic", retention.cover_hits("NOT LACTIC ACID", "Sore muscles aren't caused by lactic acid."))
        self.assertIn("0.1", retention.cover_hits("0.1+0.1 ≠ 0.2", "Point one plus point one isn't point two."))
        self.assertIn("80", retention.cover_hits("80% EASY", "About eighty percent of their running is easy."))
        self.assertEqual(retention.cover_hits("SAME LUNGS?", "Caffeine doesn't give your muscles more oxygen."), [])

    def test_pick_first_matching_variant(self):
        sb = _sb(["Caffeine doesn't add oxygen.", "Adenosine builds up in your brain."],
                 [{"id": "T1", "text": "SAME LUNGS?"}, {"id": "T2", "text": "IT'S YOUR BRAIN"}])
        v, hits = retention.cover_pick(sb)
        self.assertEqual(v["id"], "T2")
        self.assertIn("brain", hits)
        self.assertTrue(retention.cover_check(sb)[1])

    def test_blocks_when_no_variant_matches(self):
        sb = _sb(["Your muscles grow at night."], [{"id": "T1", "text": "8.5 H VS 5.5 H"}])
        label, ok = retention.cover_check(sb)
        self.assertFalse(ok)
        self.assertIn("hook ↔ bìa (chữ bìa có trong 2 câu đầu)", retention.checks(sb))


class Keywords(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = mock.patch.object(keywords, "CACHE", os.path.join(self.tmp.name, "s.json"))
        self.p.start()

    def tearDown(self):
        self.p.stop()
        self.tmp.cleanup()

    def test_network_error_is_unknown_not_failure(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("offline")):
            self.assertIsNone(keywords.suggest("why do muscles get sore"))
            self.assertIsNone(keywords.demand("why do muscles get sore")["seen"])

    def test_demand_matches_and_caches(self):
        calls = []

        def fake(q, timeout=5.0, cache=None):
            calls.append(q)
            return ["why do muscles feel sore after workout"] if q.startswith("why do muscles") else []
        with mock.patch.object(keywords, "suggest", side_effect=fake):
            d = keywords.demand("why do muscles get sore after workout")
        self.assertTrue(d["seen"])
        self.assertEqual(d["match"], "why do muscles feel sore after workout")


class IdeaRoles(unittest.TestCase):
    def _idea(self, **kw):
        base = {"title": "Why Sore Muscles Aren't Lactic Acid", "hook": "Lactic acid is gone in an hour.",
                "twist": "x", "visual": ["a"], "truth": "True", "score": 7}
        return {**base, **kw}

    def test_validate_role_and_phrase(self):
        data = {"ideas": [self._idea(role="search", search_phrase="sore")] + [self._idea()] * 9}
        errs = ideas.validate(data)
        self.assertTrue(any("search_phrase" in e for e in errs))
        data = {"ideas": [self._idea(role="maybe")] + [self._idea()] * 9}
        self.assertTrue(any("role phải là" in e for e in ideas.validate(data)))
        self.assertEqual(ideas.validate({"ideas": [self._idea()] * 10}), [])      # lô cũ không role vẫn hợp lệ

    def test_pick_balances_roles_and_real_demand(self):
        hist = [{"role": "viral", "universe": "A"}] * 4
        s = ideas.pick_score(self._idea(role="search", search_seen=True), hist)
        v = ideas.pick_score(self._idea(role="viral"), hist)
        self.assertGreater(s, v)                                       # đang thiếu search
        miss = ideas.pick_score(self._idea(role="search", search_seen=False), hist)
        self.assertLess(miss, s)

    def test_secondary_universe_capped(self):
        hist = [{"role": "viral", "universe": "C"}] + [{"role": "viral", "universe": "A"}] * 3
        self.assertLess(ideas.pick_score(self._idea(universe="D"), hist), ideas.pick_score(self._idea(universe="A"), hist))


class IdentityAndTitles(unittest.TestCase):
    def test_identity_block_and_series(self):
        b = identity.block()
        self.assertIn("CHANNEL IDENTITY", b)
        self.assertTrue(identity.series("body-myths"))
        self.assertIsNone(identity.series("nope"))

    def test_title_issues(self):
        sb = {"publish": {"youtube_shorts": {"titles": ["Sore Muscles Aren't Lactic Acid", "Sore Muscles: Not Lactic Acid",
                                                        "Why Your Legs Hurt Two Days Later"],
                                             "title_angles": ["curiosity", "search", "story"]}}}
        msgs = seo.title_issues(sb)
        self.assertTrue(any("gần như trùng" in m for m in msgs))
        self.assertTrue(any("góc search" in m for m in msgs))


class CoverBrief(unittest.TestCase):
    def test_circled_phrase_and_subject(self):
        self.assertEqual(thumbs._circled("Lifter at night gym with an ice tub circled"), ["ice", "tub"])
        self.assertEqual(thumbs._subject("Lifter at night gym with an ice tub circled"), {"lift"})

    def test_validate_warns_on_bad_frame_and_circle(self):
        sb = sbm.normalize({"title": "t", "shots": [{"id": "C01", "vo": "x", "code": {"scene": "scene", "params": {
            "actors": [{"id": "r", "icon": "rig:athlete:run"}]}}}],
            "thumbnail": {"variants": [{"id": "T1", "archetype": "red_circle", "text": "X",
                                        "frame": {"shot": "C01"}, "circle": "q.thigh"},
                                       {"id": "T2", "archetype": "vs", "text": "Y", "frame": {"shot": "C09"}}]},
            "series": "nope"})
        _errs, warns = sbm.validate(sb)
        self.assertTrue(any("circle 'q.thigh'" in w for w in warns))
        self.assertTrue(any("frame.shot 'C09'" in w for w in warns))
        self.assertTrue(any("series 'nope'" in w for w in warns))


class YouTubeSchedule(unittest.TestCase):
    def test_time_parsing(self):
        from datetime import datetime
        from vidlib import ytupload
        tz = ytupload.parse_tz("+07:00")
        d = ytupload.parse_when("2026-12-01 07:00", tz)
        self.assertEqual(ytupload.rfc3339(d), "2026-12-01T00:00:00Z")
        self.assertEqual(ytupload.rfc3339(ytupload.parse_when("01/12/2026 07:30", tz)), "2026-12-01T00:30:00Z")
        with self.assertRaises(StudioError):
            ytupload.rfc3339(datetime(2026, 12, 1, 7, 0))
        self.assertEqual(ytupload.parse_tz("-05:00").utcoffset(None).total_seconds(), -5 * 3600)

    def test_parse_week_table(self):
        from vidlib import ytupload
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "WEEK.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("| Ngày | Video |\n|---|---|\n| Thứ Hai 01/12 | **A**<br>`slug-a` | x |\n"
                         "| Thứ Ba 02/12 | **B**<br>`slug-b` | y |\n")
            rows = ytupload.parse_week(p, "07:00", ytupload.parse_tz("+07:00"))
        self.assertEqual([s for s, _ in rows], ["slug-a", "slug-b"])
        self.assertEqual((rows[0][1].day, rows[0][1].month, rows[0][1].hour), (1, 12, 7))

    def test_scheduled_upload_sets_publish_at_playlist_and_blocks_duplicates(self):
        import json
        from vidlib import ytupload
        calls = {"videos": [], "pl_insert": [], "items": [], "thumbs": []}

        class Req:
            def __init__(self, resp):
                self.resp = resp

            def execute(self):
                return self.resp

            def next_chunk(self):
                return None, self.resp

        class Fake:
            def videos(self):
                return self

            def insert(self, **kw):
                calls["videos"].append(kw)
                return Req({"id": "vid1"})

            def playlists(self):
                outer = self

                class P:
                    def list(self, **kw):
                        return Req({"items": []})

                    def insert(self, **kw):
                        calls["pl_insert"].append(kw)
                        return Req({"id": "pl1"})
                return P() if outer else None

            def playlistItems(self):
                class Items:
                    def insert(self, **kw):
                        calls["items"].append(kw)
                        return Req({})
                return Items()

            def thumbnails(self):
                class T:
                    def set(self, **kw):
                        calls["thumbs"].append(kw)
                        raise RuntimeError("Shorts custom thumbnails need YPP")
                return T()

        with tempfile.TemporaryDirectory() as tmp:
            sb = {"title": "t", "series": "body-myths", "language": "en", "shots": [],
                  "publish": {"youtube_shorts": {"titles": ["Sore Muscles Aren't Lactic Acid"], "description": "d"}}}
            with open(os.path.join(tmp, "storyboard.json"), "w", encoding="utf-8") as fh:
                json.dump(sb, fh)
            os.makedirs(os.path.join(tmp, "out"))
            for f in ("final.mp4", "cover-9x16.jpg"):
                with open(os.path.join(tmp, "out", f), "wb") as fh:
                    fh.write(b"x" * 4096)
            when = ytupload.parse_when("2099-12-01 07:00", ytupload.parse_tz("+07:00"))
            with mock.patch.object(ytupload, "_media_upload", side_effect=lambda p, *a, **k: {"path": p}):
                res = ytupload.upload(tmp, publish_at=when, upload_srt=False, service=Fake(), log=lambda *_: None)
                st = calls["videos"][0]["body"]["status"]
                self.assertEqual((st["privacyStatus"], st["publishAt"]), ("private", "2099-12-01T00:00:00Z"))
                self.assertEqual(res["playlist"], "pl1")
                self.assertEqual(calls["pl_insert"][0]["body"]["snippet"]["title"], "Body Myths: What Really Happens")
                self.assertFalse(res["cover_set"])
                self.assertTrue(any("YPP" in w or "Partner" in w for w in res["warnings"]))
                with self.assertRaises(StudioError):                    # đã đăng → không đăng lại
                    ytupload.upload(tmp, service=Fake(), log=lambda *_: None)


if __name__ == "__main__":
    unittest.main()
