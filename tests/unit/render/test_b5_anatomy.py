"""Unit tests for PHẦN B5: data-driven cutaway human body builder (type 'body')."""

import json
import os
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class TestB5Anatomy(unittest.TestCase):
    def test_anatomy_config_contains_required_organs(self):
        path = os.path.join(ROOT, "config", "anatomy.json")
        with open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
        organs = cfg.get("organs") or {}
        required = {
            "ribs", "lungs", "diaphragm", "heart", "liver",
            "stomach", "intestines", "kidneys", "spine", "peritoneum", "abs",
        }
        self.assertTrue(required.issubset(set(organs.keys())))
        for name in required:
            self.assertIn("pos", organs[name])
            self.assertIn("size_m", organs[name])
            self.assertIn("color", organs[name])

    def test_anatomy_js_build_focus_and_physiological_motion(self):
        script = r"""
import fs from 'fs';
import * as THREE from './vendor/three/three.module.js';
import { makeBodyProp } from './engines/three/anatomy.js';

const anatomy = JSON.parse(fs.readFileSync('./config/anatomy.json', 'utf8'));
// Thêm cơ quan mới hoàn toàn bằng dữ liệu để kiểm tra không cần sửa JS
anatomy.organs.spleen = {
  label: 'Spleen', shape: 'ellipsoid', pos: [0.09, 1.06, -0.02],
  size_m: [0.07, 0.11, 0.05], color: '#7a2c44', opacity: 0.9,
};
const ctx = {
  THREE,
  world: { accent: '#F2A33A' },
  job: { fps: 30, frames: 90, anatomy, body_bright: false },
};
const body = makeBodyProp(ctx, {
  id: 'runner_body',
  type: 'body',
  show: ['ribs', 'lungs', 'diaphragm', 'stomach', 'peritoneum', 'spleen'],
  focus: 'peritoneum',
  cut: 'front',
  pose: 'run',
});
const lungL0 = body.organs.lungs.refs.leftLobe.scale.x;
const diaY0 = body.organs.diaphragm.refs.dome.position.y;
const liqRot0 = body.organs.stomach.refs.liquid.rotation.z;
const periIn0 = body.organs.peritoneum.refs.inner.position.y;
const fricOp0 = body.organs.peritoneum.refs.frictionPatch.material.opacity;

body.tick(0);
const diaAt0 = body.organs.diaphragm.refs.dome.position.y;
const lungAt0 = body.organs.lungs.refs.leftLobe.scale.x;
const fricAt0 = body.organs.peritoneum.refs.frictionPatch.material.opacity;

body.tick(10);
const lungAt10 = body.organs.lungs.refs.leftLobe.scale.x;
const diaAt10 = body.organs.diaphragm.refs.dome.position.y;
const liqAt10 = body.organs.stomach.refs.liquid.rotation.z;
const periIn10 = body.organs.peritoneum.refs.inner.position.y;
const periOut10 = body.organs.peritoneum.refs.outer.position.y;

body.tick(80);
const fricAt80 = body.organs.peritoneum.refs.frictionPatch.material.opacity;
const focusPos = body.getOrganWorldPos('peritoneum');

const out = {
  organCount: Object.keys(body.organs).length,
  hasSpleen: Boolean(body.organs.spleen),
  lungsMoved: Math.abs(lungAt10 - lungAt0) > 0.01,
  diaMoved: Math.abs(diaAt10 - diaAt0) > 0.004,
  stomachSloshed: Math.abs(liqAt10 - liqRot0) > 0.05,
  peritoneumOppositeSlide: (periIn10 * periOut10) < 0,
  frictionReddened: fricAt80 > fricAt0 + 0.2,
  focusPosValid: Boolean(focusPos && Number.isFinite(focusPos.y)),
  lungL0, diaY0, periIn0, fricOp0,
};
console.log(JSON.stringify(out));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(res["organCount"], 6)
        self.assertTrue(res["hasSpleen"])
        self.assertTrue(res["lungsMoved"])
        self.assertTrue(res["diaMoved"])
        self.assertTrue(res["stomachSloshed"])
        self.assertTrue(res["peritoneumOppositeSlide"])
        self.assertTrue(res["frictionReddened"])
        self.assertTrue(res["focusPosValid"])

    def test_adapter_embeds_anatomy_only_when_body_present(self):
        from engines.adapter import _needs_anatomy_data

        self.assertFalse(_needs_anatomy_data({"props": [{"type": "ball"}]}))
        self.assertTrue(_needs_anatomy_data({"props": [{"type": "body", "focus": "lungs"}]}))


if __name__ == "__main__":
    unittest.main()
