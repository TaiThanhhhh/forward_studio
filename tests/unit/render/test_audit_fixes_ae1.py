"""Kiểm toán A–E1 (handoff Mục 4): các bản vá lỗi tinh vi trước khi làm E2.

- ong 6 chân không còn làm vỡ trang (creatures.js: pha gait chia theo i % n — dáng kiềng ba chân);
- body + inside_view: máy không còn macro_slide trên đỉnh vỏ thân (beat_director + stage.js nhắm tâm cơ quan);
- direct_beats idempotent; cờ D/E chỉ vào params khi BẬT (job_hash không đổi khi tắt);
- normalize() gắn segment_look khi film_look bật; HDRI cục bộ chỉ khi film_look + segment film_day + có file;
- pill chương vẽ ở bước ghép cuối cho shot 3D (không vẽ lại trên shot html), phụ đề nhận sb (punch_center);
- tiếng theo động tác (D6) vào bảng cue với trần 3/s tính cả cue sẵn có, tiếng lặp nhỏ hơn, duck dưới lời đọc;
- rig 2D đọc vai từ config/cast_roles.json (không bảng cứng) + cử chỉ D5 từ config/gestures.json.
"""

import json
import os
import subprocess
import unittest
from unittest import mock

import numpy as np
from PIL import Image

from engines.js_source import js_source
from vidlib.common import ROOT


def _read(*parts):
    if parts[0] == "engines" and parts[-1].endswith(".js"):          # file đã tách: đọc cả các phần
        return js_source(*parts[1:])
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def _node(script):
    r = subprocess.run(["node", "--input-type=module", "-e", script], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


CTX = r"""
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
function makeCtx() {
  const scene = new THREE.Scene(), world = new THREE.Group(); scene.add(world);
  const group = (pa = world, x = 0, y = 0, z = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); pa.add(g); return g;
  };
  const toon = (col, o = {}) => new THREE.MeshStandardMaterial({ color: '#cccccc', ...o });
  const add = (geo, m, x = 0, y = 0, z = 0, pa = world) => {
    const me = new THREE.Mesh(geo, typeof m === 'string' ? toon(m) : m); me.position.set(x, y, z); pa.add(me); return me;
  };
  return { THREE, MO, scene, world, add, group, toon, C: (k) => k, N: 30, fps: 30, look3d: { kind: 'cinema' },
    job: { width: 1080, height: 1920, frames: 30, fps: 30, world: { colors: {} } } };
}
"""


class TestCreatureLegs(unittest.TestCase):
    def test_six_legged_bee_updates_without_crash_and_uses_tripod_phases(self):
        out = _node(CTX + r"""
import fs from 'fs';
import { creature } from './engines/three/creatures.js';
const ctx = makeCtx();
ctx.job.outfit_kit = JSON.parse(fs.readFileSync('./config/outfit_kit.json', 'utf8'));
ctx.job.scene_manifest = true;
const c = creature(ctx, { id: 'worker_bee', species: 'bee', gait: 'walk', at: [0, 0, 0], height_m: 0.015 });
for (const f of [0, 5, 11]) c.update(f);
const legs = c.joints && c.joints.legs ? c.joints.legs : [];
const rx = legs.map((l) => +l.hip.rotation.x.toFixed(4));
console.log(JSON.stringify({ n: legs.length, rx, plan: c.bodyPlan }));
""")
        self.assertEqual(out["n"], 6)
        rx = out["rx"]
        # trái 0-1-2 / phải 0-1-2 → pha i % 2: chân 0, 2, 4 cùng pha; 1, 3, 5 cùng pha
        self.assertAlmostEqual(rx[0], rx[2], places=4)
        self.assertAlmostEqual(rx[0], rx[4], places=4)
        self.assertAlmostEqual(rx[1], rx[3], places=4)


class TestBodyCamera(unittest.TestCase):
    def _sb(self, inside):
        return {"shots": [{
            "id": "C04", "vo": "Your lungs breathe hard while the diaphragm pumps.", "target_sec": 3.0,
            "code": {"engine": "three", "scene": "stage", "params": {
                **({"inside_view": True} if inside else {}),
                "props": [{"id": "lungs", "type": "body", "focus": "lungs"}]}},
        }]}

    def test_inside_view_body_gets_dive_not_macro_slide(self):
        from vidlib.plan import beat_director

        sb = beat_director.direct_beats(self._sb(True))
        params = sb["shots"][0]["code"]["params"]
        self.assertNotIn("camera", params)            # cú dive inside_view là chuyển động máy duy nhất
        cams = [b for b in sb["auto_beats"] if b["kind"] == "camera"]
        self.assertEqual(cams[0]["action"], "inside_view_dive")

    def test_body_without_inside_view_pushes_in_on_focus_organ(self):
        from vidlib.plan import beat_director

        sb = beat_director.direct_beats(self._sb(False))
        cam = sb["shots"][0]["code"]["params"]["camera"]
        self.assertEqual(cam, {"move": "push_in", "of": "lungs", "organ": "lungs"})

    def test_stage_targets_organ_world_pos_for_camera_object(self):
        src = _read("engines", "three", "scenes", "stage.js")
        self.assertIn("CAM_OBJ.organ || tgtIt.p.focus", src)
        self.assertIn("tgtIt.o.getOrganWorldPos(organName)", src)

    def test_direct_beats_is_idempotent(self):
        from vidlib.plan import beat_director

        sb = beat_director.direct_beats(self._sb(False))
        n1 = json.dumps(sb, sort_keys=True)
        sb = beat_director.direct_beats(sb)
        self.assertEqual(n1, json.dumps(sb, sort_keys=True))


class TestFlagPlumbing(unittest.TestCase):
    def test_pass_flags_only_when_on(self):
        from vidlib.render import codeshot

        self.assertIn("film_look", codeshot.PASS_FLAGS)
        self.assertIn("motion_director", codeshot.PASS_FLAGS)
        src = _read("vidlib", "render", "codeshot.py")
        self.assertIn("for fl in PASS_FLAGS:", src)
        self.assertIn("if v:\n            params[fl] = True", src)

    def test_normalize_assigns_segment_looks_only_when_film_look_on(self):
        from vidlib.plan import storyboard as sbm

        def raw(flag):
            return {
                "topic": "soap", "style": "cinema3d-night", **({"film_look": True} if flag else {}),
                "shots": [
                    {"id": "C01", "beat": "hook", "vo": "Why does soap still clean?", "mode": "code",
                     "code": {"engine": "three", "scene": "stage", "params": {"props": []}}},
                    {"id": "C02", "beat": "twist", "vo": "Inside, micelles grab the oil.", "mode": "code",
                     "code": {"engine": "three", "scene": "stage", "params": {"inside_view": True, "props": []}}},
                ],
            }

        off = sbm.normalize(raw(False))
        self.assertNotIn("segment_look", off["shots"][0])
        on = sbm.normalize(raw(True))
        self.assertEqual([s["segment_look"] for s in on["shots"]], ["film_day", "night_stage"])
        self.assertEqual(on["shots"][1]["transition_in"], "zoom_through")

    def test_local_hdri_only_with_film_look_film_day_and_file(self):
        from engines import adapter

        self.assertIsNone(adapter._local_hdri({"segment_look": "film_day"}))
        self.assertIsNone(adapter._local_hdri({"film_look": True, "segment_look": "night_stage"}))
        with mock.patch.object(adapter.os.path, "isdir", return_value=True), \
                mock.patch.object(adapter.os, "listdir", return_value=["b_room.hdr", "a_studio.hdr", "x.exr"]):
            got = adapter._local_hdri({"film_look": True, "segment_look": "film_day"})
            self.assertEqual(got, "/assets/lib/3d/polyhaven/hdri/a_studio.hdr")
            got = adapter._local_hdri({"film_look": True, "segment_look": "film_day", "hdri": "b_room"})
            self.assertEqual(got, "/assets/lib/3d/polyhaven/hdri/b_room.hdr")

    def test_film_day_is_segment_only_not_auto_picked(self):
        from vidlib.plan import styles

        self.assertFalse(styles.auto_ok("film-day"))


class TestChapterPillCompose(unittest.TestCase):
    def _sb(self):
        return {
            "chapter_pill": True,
            "story_hud": {"kind": "chapter", "style": "pill", "steps": [{"shot": "C01", "text": "The hexagon puzzle"}]},
            "question_arc": {"answer_shot": "C02"},
            "shots": [
                {"id": "C01", "beat": "hook", "code": {"engine": "three", "scene": "stage"}},
                {"id": "C02", "beat": "payoff", "code": {"engine": "html", "scene": "fork"}},
            ],
        }

    def test_pill_drawn_on_3d_shot_and_skipped_on_html_shot(self):
        from vidlib.render import hud

        tl = {"segments": [{"sid": "C01", "start_f": 0, "n": 30}, {"sid": "C02", "start_f": 30, "n": 30}]}
        layer = hud.with_chapter_pill(None, self._sb(), tl, fps=30)
        self.assertIsInstance(layer, hud.OverlayChain)
        img = Image.new("RGB", (1080, 1920), (40, 40, 40))
        out = np.asarray(layer.draw(img.copy(), 0.5, shot=self._sb()["shots"][0]))
        zone = out[255:316, :, :].astype(int)
        self.assertGreater(int(np.abs(zone - 40).sum()), 1000)        # pill có mặt trong Zone A
        html_out = np.asarray(layer.draw(img.copy(), 1.5, shot=self._sb()["shots"][1]))
        self.assertEqual(int(np.abs(html_out.astype(int) - 40).sum()), 0)   # html tự vẽ pill trong core.js

    def test_pill_layer_absent_when_flag_off(self):
        from vidlib.render import hud

        sb = self._sb()
        sb["chapter_pill"] = False
        self.assertIsNone(hud.with_chapter_pill(None, sb, {"segments": []}))

    def test_render_and_preview_pass_storyboard_to_captions(self):
        for st in ("render.py", "preview.py"):
            src = _read("vidlib", "pipeline", "stages", st)
            self.assertIn('sb=self.csb)', src, st)
            self.assertIn("with_chapter_pill(cap_layer, self.csb, self.tl)", src, st)


class TestActionSfxMerge(unittest.TestCase):
    def test_rate_cap_counts_existing_cues_and_repeating_are_quieter_and_ducked(self):
        from vidlib.audio import action_sfx, sfx

        existing = [(1.0, "whoosh"), (1.2, "pop"), (1.3, "ting")]
        evs = [
            {"t": 1.1, "sfx": "thud", "gain_db": -16.0, "repeating": True, "duck_under_vo": True},   # cửa sổ đầy → bỏ
            {"t": 3.0, "sfx": "thud", "gain_db": -16.0, "repeating": True, "duck_under_vo": True},
            {"t": 5.0, "sfx": "thud", "gain_db": -16.0, "repeating": True, "duck_under_vo": True},
        ]
        sr = 1000
        audio = np.zeros((6 * sr, 2), np.float32)
        audio[int(2.9 * sr):int(3.1 * sr)] = 0.5                     # đang nói ở 3.0 s, im ở 5.0 s
        cues, gains = action_sfx.merge_into_cues(existing, evs, vo={"audio": audio, "sr": sr}, duck_db=6)
        self.assertEqual(len(cues), 5)
        self.assertNotIn((1.1, "thud"), cues)
        base = -16.0 - sfx.level_db("thud")
        self.assertAlmostEqual(gains[(3.0, "thud")], round(min(0.0, base) - 6, 2))
        self.assertAlmostEqual(gains[(5.0, "thud")], round(min(0.0, base), 2))
        self.assertLess(gains[(3.0, "thud")], gains[(5.0, "thud")])

    def test_plan_uses_timeline_segments(self):
        from vidlib.audio import action_sfx

        sb = {"shots": [
            {"id": "C01", "target_sec": 9.0, "code": {"params": {"props": [{"type": "creature", "gait": "run"}]}}},
        ]}
        tl = {"segments": [{"sid": "C01", "start_f": 60, "n": 45}]}
        evs = action_sfx.plan_storyboard_sfx(sb, tl, fps=30)
        self.assertTrue(evs)
        self.assertTrue(all(2.0 <= e["t"] <= 3.5 for e in evs))

    def test_audio_stage_wires_action_sfx_behind_flag(self):
        src = _read("vidlib", "pipeline", "stages", "audio.py")
        self.assertIn('self._flag_on("motion_director")', src)
        self.assertIn("merge_into_cues", src)
        self.assertIn("cue_gains=gains", src)


class TestRig2DData(unittest.TestCase):
    def test_no_hardcoded_role_tables_and_gestures_from_data(self):
        src = _read("engines", "html", "rig_human.js")
        self.assertNotIn("ROLE_OUTFITS", src)
        self.assertNotIn("ROLE_FRONT", src)
        out = _node(r"""
import fs from 'fs';
import { rigPrims, setRigData } from './engines/html/rig2d.js';
const roles = JSON.parse(fs.readFileSync('./config/cast_roles.json', 'utf8')).roles;
const g = JSON.parse(fs.readFileSync('./config/gestures.json', 'utf8'));
const P = (args, f = 15) => JSON.stringify(rigPrims('rig:casual', { f, fps: 30, seed: 3, dur: 3, args }));
const plain = P({ action: 'idle', outfit: 'firefighter' });
setRigData({ roles });
const role = P({ action: 'idle', outfit: 'firefighter' });
const noG = P({ action: 'idle', gestures: [{ name: 'hand_to_side', u: 0.1 }] });
setRigData({ roles, gestures: g });
const withG = P({ action: 'idle', gestures: [{ name: 'hand_to_side', u: 0.1 }] });
const idleA = P({ action: 'idle' }, 10), idleB = P({ action: 'idle' }, 40);
console.log(JSON.stringify({ roleApplied: plain !== role, gestureApplied: noG !== withG, breathes: idleA !== idleB }));
""")
        self.assertTrue(out["roleApplied"])
        self.assertTrue(out["gestureApplied"])
        self.assertTrue(out["breathes"])

    def test_html_job_embeds_rig_data_only_when_used(self):
        from engines import adapter

        self.assertEqual(adapter._rig_roles_for({"items": [{"icon": "rig:casual"}]}), {})
        rr = adapter._rig_roles_for({"items": [{"icon": "rig:casual", "args": {"outfit": "chef"}}]})
        self.assertEqual(list(rr), ["chef"])
        self.assertFalse(adapter._html_needs_gestures({"items": []}))
        self.assertTrue(adapter._html_needs_gestures({"items": [{"args": {"gestures": [{"name": "nod"}]}}]}))

    def test_cast_role_names_validate_in_2d(self):
        from engines.html import rig2d

        roles = json.loads(_read("config", "cast_roles.json"))["roles"]
        self.assertTrue(set(roles) <= set(rig2d.outfits()))


if __name__ == "__main__":
    unittest.main()


class TestRecipeColorFromManifest(unittest.TestCase):
    def test_fallback_recipe_uses_manifest_color_and_material_and_cache_key(self):
        import tempfile

        from vidlib.plan import asset_resolve, recipe_check

        rec = recipe_check.procedural_fallback_recipe("hexagonal golden beeswax comb", 0.14, color="#e5a324")
        self.assertTrue(all(p["color"] == "#e5a324" for p in rec["parts"]))
        rec = recipe_check.procedural_fallback_recipe("hexagonal comb", 0.14)
        self.assertTrue(all(p["color"] == "#e5a324" for p in rec["parts"]))       # mặc định theo dạng vật
        drop = recipe_check.procedural_fallback_recipe("small wax drop", 0.03, color="#f0c060")
        self.assertEqual(drop["parts"][0]["k"], "lathe")
        self.assertTrue(recipe_check.check_recipe(drop, expected_size_m=0.03)[0])
        with tempfile.TemporaryDirectory() as d, mock.patch.object(recipe_check, "CACHE_DIR", d):
            obj = {"id": "honeycomb_cell", "shape_desc": "hexagonal golden beeswax comb cluster", "size_m": 0.14,
                   "material": "plastic_matte", "color": "#e5a324"}
            with mock.patch.object(recipe_check, "build_or_retry_recipe",
                                   wraps=lambda desc, size, generator_fn=None: {
                                       "ok": True, "source": "recipe",
                                       "recipe": generator_fn(desc, size, [], 0)}) as spy:
                res = asset_resolve.resolve_object(obj, flags={})
            self.assertIn("color=#e5a324", spy.call_args[0][0])
            parts = res["params"]["recipe"]["parts"]
            self.assertTrue(all(p["color"] == "#e5a324" for p in parts))


class TestIngestAuditFixes(unittest.TestCase):
    def test_full_text_licenses_normalised_and_forbidden_still_rejected(self):
        from vidlib.core import asset_ingest as ai

        self.assertEqual(ai.validate_license("Creative Commons Attribution 4.0 International")[1], "CC-BY-4.0")
        self.assertEqual(ai.validate_license("CC0 1.0 Universal")[1], "CC0-1.0")
        for bad in ("CC BY-NC 4.0", "Creative Commons Attribution-ShareAlike 4.0", "CC BY-ND", ""):
            self.assertFalse(ai.validate_license(bad)[0], bad)

    def test_smithsonian_only_cc0_media_and_plain_glb(self):
        from vidlib.core import asset_ingest as ai

        res = [{"url": "https://x/a-100k-2048_std_draco.glb"}, {"url": "https://x/a-150k-4096_std.glb"},
               {"url": "https://x/a-full_resolution-obj_std.zip"}]
        self.assertEqual(ai._si_pick_glb(res), "https://x/a-150k-4096_std.glb")
        rows = {"response": {"rows": [
            {"title": "Not open", "content": {"descriptiveNonRepeating": {"online_media": {"media": [
                {"type": "3d_voyager", "usage": {"access": "Usage conditions apply"}, "resources": res}]}}}},
            {"title": "No 3d", "content": {"descriptiveNonRepeating": {"online_media": {"media": [
                {"type": "Images", "usage": {"access": "CC0"}}]}}}},
        ]}}
        with mock.patch.object(ai, "_http_json", return_value=rows), mock.patch.object(ai, "_http_bytes") as dl:
            out = ai._ingest_smithsonian("skull", 5, "unused_dir_never_created")
        dl.assert_not_called()
        self.assertEqual(out["ingested"], 0)
        self.assertEqual(sorted(r["reason"].split(" ")[0] for r in out["rejected"]),
                         ["disallowed_license", "no_3d_media"])

    def test_obj_without_converter_is_rejected_not_copied(self):
        import builtins
        import tempfile

        from vidlib.core import asset_norm

        real_import = builtins.__import__

        def no_trimesh(name, *a, **k):
            if name == "trimesh":
                raise ImportError("no trimesh")
            return real_import(name, *a, **k)

        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "m.obj")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write("v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
            dst = os.path.join(d, "m.glb")
            with mock.patch.object(builtins, "__import__", side_effect=no_trimesh):
                r = asset_norm.normalize_to_glb(src, dst, name="m")
            self.assertFalse(r["ok"])
            self.assertIn("needs_trimesh", r["reject_reason"])
            self.assertFalse(os.path.exists(dst))
