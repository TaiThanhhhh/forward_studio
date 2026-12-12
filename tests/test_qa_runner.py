"""Bước 6 — Kiểm chứng cổng QA xếp loại theo id cố định, đổi nhãn tiếng Việt không đổi kết quả đỏ/vàng."""
import unittest

from vidlib import qagate
from vidlib.qa.types import Check


class QARunnerIDTests(unittest.TestCase):
    def test_label_rename_does_not_change_blocking_severity(self):
        c_red = Check(id="loudness", label_vi="Nhãn tiếng Việt hoàn toàn mới", severity="yellow", value="-22 LUFS", ok=False)
        c_yel = Check(id="custom_info_only", label_vi="loudness giả mạo nhãn", severity="red", value="warn", ok=False)
        rows = qagate.classify([c_red, c_yel])
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(by_id["loudness"]["level"], "red")
        self.assertEqual(by_id["custom_info_only"]["level"], "yellow")

    def test_blocking_ids_are_english_identifiers(self):
        for item in qagate.blocking():
            self.assertRegex(item, r"^[a-z0-9_]+$")


if __name__ == "__main__":
    unittest.main()
