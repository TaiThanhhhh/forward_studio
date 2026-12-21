import unittest

from vidlib.core.common import StudioError
from vidlib.publish import tiktok_api as T


class TestTiktokApi(unittest.TestCase):
    def test_chunk_plan_small_is_single(self):
        self.assertEqual(T.chunk_plan(4 * 1024 * 1024), (4 * 1024 * 1024, 1))

    def test_chunk_plan_folds_remainder_into_last(self):
        size = 25_400_000
        chunk, total = T.chunk_plan(size)
        last = size - chunk * (total - 1)
        self.assertEqual(total, 2)
        self.assertGreaterEqual(last, T.MIN_CHUNK)

    def test_chunk_plan_between_5_and_20mb_is_single_part(self):
        for size in (6_000_000, 12_000_000, 19_999_999):
            self.assertEqual(T.chunk_plan(size), (size, 1))

    def test_pkce_hex_and_b64(self):
        v, c = T.pkce_pair("hex")
        self.assertEqual(len(c), 64)
        self.assertNotEqual(T.pkce_pair("b64")[1], c)
        self.assertGreaterEqual(len(v), 43)

    def test_post_info_private_and_limits(self):
        info = T.build_post_info("hi #a", "SELF_ONLY", False)
        self.assertEqual(info["privacy_level"], "SELF_ONLY")
        self.assertIn("brand_content_toggle", info)
        with self.assertRaises(StudioError):
            T.build_post_info("x" * 2201, "SELF_ONLY")

    def test_utf16_counts_emoji_as_two(self):
        self.assertEqual(T.utf16_len("a😀"), 3)

    def test_caption_best_practice_limits(self):
        from vidlib.publish import tiktok_kit as K
        many = K.validate_project("p", {}, "x", "hi #a #b #c #d #e #f")
        self.assertTrue(any("hashtag" in r for r in many))
        long = K.validate_project("p", {}, "x", "x" * 301)
        self.assertTrue(any("caption" in r for r in long))
        ok = K.validate_project("p", {}, "x", "short question? #a #b #c")
        self.assertFalse(any("hashtag" in r or "caption" in r for r in ok))

    def test_ai_label_follows_youtube_decision(self):
        from vidlib.publish import tiktok_kit as K
        sb = {"publish": {"youtube_shorts": {"altered_content": True}}}
        self.assertIn("nên bật", K.ai_label_text("projects/_none", sb))


if __name__ == "__main__":
    unittest.main()
