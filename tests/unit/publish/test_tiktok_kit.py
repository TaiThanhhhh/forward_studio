"""Việc 1 (nhánh feat/tiktok-kit) — Unit tests cho vidlib/publish/tiktok_kit.py (không gọi mạng)."""
import json
import os
import tempfile
import unittest
from unittest import mock

from vidlib.core.common import StudioError
from vidlib.publish import tiktok_kit


def _make_fake_project(root, slug, yt_rec=None, sb=None, make_mp4=True, make_kit=False, make_cover=True):
    proj = os.path.join(root, slug)
    os.makedirs(os.path.join(proj, "out"), exist_ok=True)
    if yt_rec is not None:
        with open(os.path.join(proj, "out", "youtube_upload.json"), "w", encoding="utf-8") as fh:
            json.dump(yt_rec, fh)
    if sb is None:
        sb = {
            "slug": slug,
            "topic": f"Topic {slug}",
            "title": f"Clean Science Title {slug}",
            "shots": [{"id": "C01", "vo": "Test line.", "mode": "code", "text_fx": [{"text": "9.8 m/s2"}]}],
            "outro": {"copy": {"follow": "Follow for more physics"}},
            "publish": {
                "tiktok": {
                    "caption": f"Why {slug} happens in physics.",
                    "hashtags": ["physics", "science"],
                }
            },
        }
    with open(os.path.join(proj, "storyboard.json"), "w", encoding="utf-8") as fh:
        json.dump(sb, fh)
    if make_mp4:
        deliv = os.path.join(proj, "out", "deliver", "tiktok")
        os.makedirs(deliv, exist_ok=True)
        with open(os.path.join(deliv, f"{slug}.mp4"), "wb") as fh:
            fh.write(b"FAKE_MP4_DATA_" + slug.encode())
        if make_cover:
            with open(os.path.join(deliv, "cover.jpg"), "wb") as fh:
                fh.write(b"FAKE_JPG")
    if make_kit:
        os.makedirs(os.path.join(proj, "out", "tiktok"), exist_ok=True)
        with open(os.path.join(proj, "out", "tiktok", "kit.json"), "w", encoding="utf-8") as fh:
            json.dump({"slug": slug, "posted_at": None}, fh)
    return proj


class TikTokKitTests(unittest.TestCase):
    def test_select_and_sort_by_analytics_or_upload_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            _make_fake_project(tmp, "vid-old", yt_rec={"video_id": "id1", "uploaded_at": "2026-11-01T00:00:00Z"})
            _make_fake_project(tmp, "vid-mid", yt_rec={"video_id": "id2", "uploaded_at": "2026-11-05T00:00:00Z"})
            _make_fake_project(tmp, "vid-new", yt_rec={"video_id": "id3", "uploaded_at": "2026-11-10T00:00:00Z"})
            _make_fake_project(tmp, "vid-not-uploaded", yt_rec=None)
            _make_fake_project(tmp, "vid-already-kit", yt_rec={"video_id": "id4"}, make_kit=True)

            # Không có analytics -> cũ nhất trước
            by_date = tiktok_kit.select_backlog(projects_dir=tmp, analytics_data={})
            self.assertEqual([c["slug"] for c in by_date], ["vid-old", "vid-mid", "vid-new"])

            # Có analytics -> thời gian xem trung bình cao nhất trước
            an = {"rows": [
                {"slug": "vid-old", "avg_dur": 18.0},
                {"slug": "vid-mid", "avg_dur": 31.5},
                {"slug": "vid-new", "avg_dur": 25.2},
            ]}
            by_perf = tiktok_kit.select_backlog(projects_dir=tmp, analytics_data=an)
            self.assertEqual([c["slug"] for c in by_perf], ["vid-mid", "vid-new", "vid-old"])

    def test_blocks_shorts_hashtag_youtube_and_bad_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_sb = {
                "slug": "bad-shorts",
                "shots": [{"id": "C01", "vo": "Hi", "text_fx": [{"text": "Subscribe now"}]}],
                "publish": {"tiktok": {"caption": "Cool fact #Shorts", "hashtags": ["physics"]}},
            }
            p = _make_fake_project(tmp, "bad-shorts", yt_rec={"video_id": "x"}, sb=bad_sb)
            with mock.patch.object(tiktok_kit, "probe", return_value={"width": 1080, "height": 1920, "duration": 30.0}):
                res = tiktok_kit.build_one(p, dry_run=True, log=lambda *_: None)
            self.assertFalse(res["ok"])
            joined = " ".join(res["reasons"]).lower()
            self.assertIn("#shorts", joined)
            self.assertIn("subscribe", joined)

            # Kích thước sai 1920x1080 -> chặn
            good_p = _make_fake_project(tmp, "bad-size", yt_rec={"video_id": "y"})
            with mock.patch.object(tiktok_kit, "probe", return_value={"width": 1920, "height": 1080, "duration": 30.0}):
                res2 = tiktok_kit.build_one(good_p, dry_run=True, log=lambda *_: None)
            self.assertFalse(res2["ok"])
            self.assertTrue(any("1080x1920" in r for r in res2["reasons"]))

    def test_per_day_hard_cap_at_2(self):
        with self.assertRaises(StudioError):
            tiktok_kit.run_backlog(per_day=3, dry_run=True, log=lambda *_: None)

    def test_dry_run_writes_no_files_and_real_run_plus_mark_posted(self):
        with tempfile.TemporaryDirectory() as tmp:
            p1 = _make_fake_project(tmp, "alpha-run", yt_rec={"video_id": "a1", "uploaded_at": "2026-11-01T00:00:00Z"})
            _make_fake_project(tmp, "beta-drop", yt_rec={"video_id": "b1", "uploaded_at": "2026-11-02T00:00:00Z"})
            fake_probe = {"width": 1080, "height": 1920, "duration": 32.0}

            with mock.patch.object(tiktok_kit, "probe", return_value=fake_probe):
                # --dry-run không ghi bất kỳ file nào
                dr = tiktok_kit.run_backlog(
                    limit=7, start="2026-12-15", time_str="19:00", tz_str="+07:00",
                    per_day=1, dry_run=True, projects_dir=tmp, analytics_data={}, log=lambda *_: None,
                )
                self.assertEqual(len(dr["accepted"]), 2)
                self.assertFalse(os.path.exists(os.path.join(p1, "out", "tiktok")))
                self.assertFalse(os.path.exists(dr["week_path"]))
                self.assertIn("alpha-run", dr["markdown"])
                self.assertIn("https://www.tiktok.com/tiktokstudio/upload", dr["markdown"])

                # Chạy thật ghi đủ file kit + TIKTOK_WEEK_2026-12-15.md
                real = tiktok_kit.run_backlog(
                    limit=7, start="2026-12-15", time_str="19:00", tz_str="+07:00",
                    per_day=1, dry_run=False, projects_dir=tmp, analytics_data={}, log=lambda *_: None,
                )
                self.assertEqual(len(real["accepted"]), 2)
                self.assertTrue(os.path.isfile(os.path.join(p1, "out", "tiktok", "alpha-run.mp4")))
                self.assertTrue(os.path.isfile(os.path.join(p1, "out", "tiktok", "caption.txt")))
                self.assertTrue(os.path.isfile(os.path.join(p1, "out", "tiktok", "ai_label.txt")))
                self.assertTrue(os.path.isfile(os.path.join(p1, "out", "tiktok", "kit.json")))
                self.assertTrue(os.path.isfile(real["week_path"]))

                # --mark-posted ghi posted_at và lần sau không chọn lại
                rec = tiktok_kit.mark_posted(p1)
                self.assertTrue(rec["posted_at"])
                again = tiktok_kit.select_backlog(projects_dir=tmp, analytics_data={})
                self.assertEqual(again, [])


if __name__ == "__main__":
    unittest.main()
