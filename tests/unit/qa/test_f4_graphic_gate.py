"""PHẦN F4 — cổng nội dung y khoa/đồ hoạ (cờ graphic_gate): VÀNG thân video, ĐỎ thumbnail/khung 0."""

import json
import os
import unittest

from PIL import Image

from vidlib.common import ROOT
from vidlib.qa import qagate
from vidlib.qa.checks import graphic_risk as G
from vidlib.qa.runner import resolve_id


def _shot(sid, vo="", props=None, decals=None, sec=2.0, **params):
    return {"id": sid, "vo": vo, "target_sec": sec, "mode": "code",
            "code": {"scene": "stage", "params": {"props": props or [], "decals": decals or [], **params}}}


def _img(color, share=1.0):
    im = Image.new("RGB", (100, 100), "#202830")
    if share > 0:
        im.paste(Image.new("RGB", (100, int(100 * share)), color), (0, 0))
    return im


class TestGraphicGate(unittest.TestCase):
    def test_config_clinical_defaults(self):
        r = G.level_rules()
        self.assertEqual(G.load_levels()["default_level"], "clinical")
        self.assertTrue(r["allow_clean_anatomy_cutaway"])
        self.assertTrue(r["forbid_blood_pool_or_spray"])
        self.assertEqual(r["wound_burn_decal_max_area_share"], 0.18)
        self.assertEqual(r["wound_closeup_max_sec"], 1.5)
        self.assertTrue(r["forbid_graphic_on_frame0_or_thumbnail"])

    def test_registered_blocking_and_flag_off(self):
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            ms = json.load(fh)
        self.assertIs(ms["graphic_gate"], False)
        self.assertFalse(G.enabled({}, ms))
        self.assertIn("graphic_risk", qagate.blocking())
        self.assertEqual(resolve_id(G.LABEL), "graphic_risk")

    def test_blood_colour_band(self):
        self.assertGreater(G.blood_share(_img("#6e0f18")), 0.9)      # decal cut
        self.assertEqual(G.blood_share(_img("#FF2D2D")), 0.0)        # đỏ cảnh báo của kênh
        self.assertEqual(G.blood_share(_img("#e0343c")), 0.0)        # decal viêm (sắc đỏ trên mô)
        self.assertEqual(G.blood_share(_img("#F2A33A")), 0.0)        # accent cam

    def test_clean_video_green(self):
        sb = {"shots": [_shot("C01", "Why does soap work?"),
                        _shot("C02", "It grabs oil.", reveals=[{"type": "xray_reveal"}])]}
        chk = G.check_graphic_risk(sb, [(0.5, _img("#6e0f18", 0.05))], _img("#3050a0"), [])
        self.assertIs(chk.ok, True)

    def test_body_issues_yellow(self):
        sb = {"shots": [_shot("C01", "Why do burns hurt?"),
                        _shot("C02", "The cut stays open.", decals=[{"kind": "cut", "of": "arm"}], sec=2.4,
                              camera={"move": "hands_ecu"}),
                        _shot("C03", "No pool of blood here.")]}
        chk = G.check_graphic_risk(sb, [(1.0, _img("#6e0f18", 0.4))], _img("#3050a0"), [])
        self.assertIsNone(chk.ok)
        self.assertIn("cận cảnh vết thương", chk.detail)
        self.assertIn("blood_pool", chk.detail)
        self.assertIn("đỏ máu", chk.detail)
        self.assertEqual(qagate.level(chk.label_vi, chk.ok, check_id=chk.id), "yellow")

    def test_frame0_or_cover_graphic_red(self):
        sb = {"shots": [_shot("C01", "Look at this burn.", decals=[{"kind": "burn", "of": "hand"}]), _shot("C02")]}
        chk = G.check_graphic_risk(sb, [], None, [])
        self.assertIs(chk.ok, False)
        self.assertIn("khung 0", chk.value)
        self.assertEqual(qagate.level(chk.label_vi, chk.ok, check_id=chk.id), "red")
        sb = {"shots": [_shot("C01"), _shot("C02", reveals=[{"type": "cut_reveal", "of": "arm"}])],
              "thumbnail": {"variants": [{"id": "T1", "text": "x", "frame": {"shot": "C02", "u": 0.5}}]}}
        chk = G.check_graphic_risk(sb, [], None, [])
        self.assertIs(chk.ok, False)
        self.assertIn("bìa lấy từ C02", chk.value)

    def test_red_pixels_alone_on_frame0_only_yellow(self):
        sb = {"shots": [_shot("C01", "Your heart races.")]}
        chk = G.check_graphic_risk(sb, [], _img("#6e0f18", 0.5), [])
        self.assertIsNone(chk.ok)
        self.assertIn("soi bằng mắt", chk.value)
        sb = {"shots": [_shot("C01", "Ouch.", decals=[{"kind": "inflammation", "of": "knee"}])]}
        chk = G.check_graphic_risk(sb, [], _img("#6e0f18", 0.5), [])
        self.assertIs(chk.ok, False)

    def test_injured_child_and_eye_puncture(self):
        sh = _shot("C02", props=[{"id": "kid", "type": "child"}], decals=[{"kind": "cut", "of": "kid"}])
        iss, graphic = G.shot_issues(sh)
        self.assertTrue(any("trẻ em" in x for x in iss))
        iss, graphic = G.shot_issues(_shot("C03", "A needle in the eye."))
        self.assertTrue(any("eye_puncture" in x for x in iss))
        self.assertTrue(graphic)

    def test_risk_doc_has_policy_links(self):
        with open(os.path.join(ROOT, "docs", "YOUTUBE_RISK.md"), encoding="utf-8") as fh:
            doc = fh.read()
        self.assertIn("Hình ảnh y khoa, cơ thể và nội dung đồ hoạ (kiếm tiền & hạn chế độ tuổi)", doc)
        self.assertIn("https://support.google.com/youtube/answer/2802008", doc)
        self.assertIn("https://support.google.com/youtube/answer/6162278", doc)
        self.assertIn("Educational content, not medical advice.", doc)
