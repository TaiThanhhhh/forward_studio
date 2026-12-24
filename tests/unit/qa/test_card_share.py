"""Unit tests for VIỆC 4 — card_share QA check."""
import unittest

from vidlib.qa import runner


class TestCardShare(unittest.TestCase):

    def test_runner_resolves_card_share_id(self):
        self.assertEqual(runner.resolve_id("hạn mức thẻ chữ (card_share)"), "card_share")


if __name__ == "__main__":
    unittest.main()
