"""Unit tests for PHẦN B7: 3D asset pack look tags and style gate."""

import unittest

from vidlib.core import assets3d


class TestB7StyleGate(unittest.TestCase):
    def test_every_pack_tagged_with_expected_look(self):
        pks = assets3d.packs()
        self.assertEqual(pks["polyhaven"]["look"], "pbr")
        self.assertEqual(pks["threejs-robot"]["look"], "toy")
        for lp in (
            "kenney-platformer", "kenney-city", "kenney-racing", "kenney-arena",
            "kaykit-city", "kaykit-furniture", "kaykit-restaurant", "kaykit-prototype", "kaykit-space",
        ):
            self.assertEqual(pks[lp]["look"], "lowpoly", f"pack {lp}")
        for fn in (
            "kaykit-halloween", "kaykit-dungeon", "kaykit-hexagon",
            "kaykit-adventurers", "kaykit-skeletons",
        ):
            self.assertEqual(pks[fn]["look"], "fantasy", f"pack {fn}")

    def test_cinema3d_night_style_allows_pbr_only_and_never_fantasy(self):
        looks = assets3d.allowed_looks_for_style("cinema3d-night", flat_moment=False)
        self.assertEqual(looks, ["pbr"])
        looks_flat = assets3d.allowed_looks_for_style("cinema3d-night", flat_moment=True)
        self.assertIn("pbr", looks_flat)
        self.assertIn("lowpoly", looks_flat)
        self.assertNotIn("fantasy", looks_flat)

    def test_fantasy_pack_models_blocked_in_strict_or_style_lookup(self):
        # ribcage (kaykit-halloween) and rogue (kaykit-adventurers) are fantasy → never auto-selected
        nm, _e, _sc = assets3d.lookup_with_score("ribs", semantic=True, style="cinema3d-night")
        self.assertIsNone(nm)
        nm2, _e2, _sc2 = assets3d.lookup_with_score("rogue", semantic=True, style="cinema3d-night")
        self.assertIsNone(nm2)
        nm3, _e3, _sc3 = assets3d.lookup_with_score("ribcage", strict=True)
        self.assertIsNone(nm3)


if __name__ == "__main__":
    unittest.main()
