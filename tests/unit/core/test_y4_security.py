"""Unit tests cho PHẦN Y4 + Y5 — Bảo mật, chống path traversal, zip-slip, subprocess không shell, không except trần."""

import io
import os
import re
import tempfile
import unittest
import zipfile
from unittest import mock

from vidlib.core import asset_ingest, config_cache, security
from vidlib.core.common import ROOT, StudioError


class TestPartYSecurityAndCleanCore(unittest.TestCase):
    def test_y4_path_traversal_and_https_allowlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok = security.safe_subpath(tmp, "sub", "file.json")
            self.assertTrue(ok.startswith(os.path.realpath(tmp)))
            with self.assertRaises(StudioError):
                security.safe_subpath(tmp, "..", "outside.txt")

        self.assertEqual(
            security.validate_https_url("https://api.polyhaven.com/assets"),
            "https://api.polyhaven.com/assets",
        )
        with self.assertRaises(StudioError):
            security.validate_https_url("http://api.polyhaven.com/assets")
        with self.assertRaises(StudioError):
            security.validate_https_url("https://127.0.0.1/secret")
        with self.assertRaises(StudioError):
            security.validate_https_url("https://evil.example.com/payload.zip")

    def test_y4_zip_slip_and_zip_bomb_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            z_bad = os.path.join(tmp, "slip.zip")
            with zipfile.ZipFile(z_bad, "w") as zf:
                zf.writestr("../../pwn.txt", "bad")
            with self.assertRaises(StudioError):
                security.safe_extract_zip(z_bad, os.path.join(tmp, "out"))

            z_ok = os.path.join(tmp, "ok.zip")
            with zipfile.ZipFile(z_ok, "w") as zf:
                zf.writestr("model/cube.glb", b"glbdata")
                zf.writestr("model/skip.exe", b"exe")
            got = security.safe_extract_zip(z_ok, os.path.join(tmp, "out2"), allowed_exts={".glb"})
            self.assertEqual(len(got), 1)
            self.assertTrue(got[0].endswith("cube.glb"))

    def test_f1_gso_ingest_rejects_bad_zips(self):
        """Đường tải thật của asset_ingest (GSO): zip-slip và zip quá cỡ bị từ chối, không ghi gì ra ngoài."""
        def run(entries, **limits):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                for name, data in entries.items():
                    zf.writestr(name, data)
            real = security.safe_extract_zip
            item = {"name": "Shoe", "license_name": "CC-BY-4.0"}
            with tempfile.TemporaryDirectory() as tmp:
                with (mock.patch.object(asset_ingest.A, "LIB3D", os.path.join(tmp, "a", "b")),
                      mock.patch.object(asset_ingest, "_http_json", return_value=[item]),
                      mock.patch.object(asset_ingest, "_http_bytes", return_value=buf.getvalue()),
                      mock.patch.object(asset_ingest, "_upsert_index") as upsert,
                      mock.patch.object(security, "safe_extract_zip", lambda z, d, **k: real(z, d, **{**k, **limits}))):
                    res = asset_ingest.ingest_remote("gso", limit=1)
                left = [f for _dp, _dn, fs in os.walk(tmp) for f in fs]
            upsert.assert_not_called()
            return res["rejected"][0]["reason"], left

        why, left = run({"m.obj": "v 0 0 0", "../../pwn.txt": "bad"})
        self.assertIn("zip-slip", why)
        self.assertNotIn("pwn.txt", left)
        why, left = run({"m.obj": "0" * 5_000_000}, max_total_bytes=1_000_000)
        self.assertIn("vượt ngưỡng", why)
        self.assertEqual(left, [])

    def test_f1_only_security_module_extracts_archives(self):
        pat = re.compile(r"\.extractall\s*\(|\bunpack_archive\s*\(|\bzf\.extract\s*\(")
        hits = []
        for top in ("vidlib", "scripts", "engines", "studio.py"):
            base = os.path.join(ROOT, top)
            files = [base] if os.path.isfile(base) else [
                os.path.join(dp, f) for dp, _dn, fs in os.walk(base) if "node_modules" not in dp
                for f in fs if f.endswith(".py")]
            for fp in files:
                rel = os.path.relpath(fp, ROOT).replace(os.sep, "/")
                with open(fp, encoding="utf-8", errors="ignore") as fh:
                    if rel != "vidlib/core/security.py" and pat.search(fh.read()):
                        hits.append(rel)
        self.assertEqual(hits, [], "Giải nén phải đi qua security.safe_extract_zip")

    def test_y4_y5_secret_redaction_and_structured_log(self):
        raw = "Authorization: Bearer supersecrettoken123456 key=AIzaSyAbCdEfGhIjKlMnOpQrStUvWx"
        clean = security.redact_secrets(raw)
        self.assertNotIn("supersecrettoken123456", clean)
        self.assertNotIn("AIzaSyAbCdEfGhIjKlMnOpQrStUvWx", clean)
        line = config_cache.format_log_event("render_done", shot="C01", token="Bearer abcdefghijklmnop")
        self.assertNotIn("\n", line)
        self.assertNotIn("abcdefghijklmnop", line)

    def test_y4_y5_no_shell_true_and_no_bare_except_in_vidlib_and_scripts(self):
        bare_except = re.compile(r"^\s*except\s*:")
        shell_true = re.compile(r"\bshell\s*=\s*True\b")
        hits_except, hits_shell = [], []
        for root_dir in ("vidlib", "scripts"):
            for dp, _dn, fns in os.walk(os.path.join(ROOT, root_dir)):
                if "archive" in dp.split(os.sep) or "__pycache__" in dp:
                    continue
                for fn in fns:
                    if not fn.endswith(".py"):
                        continue
                    fp = os.path.join(dp, fn)
                    with open(fp, encoding="utf-8", errors="ignore") as fh:
                        for lineno, line in enumerate(fh, 1):
                            if bare_except.match(line):
                                hits_except.append(f"{os.path.relpath(fp, ROOT)}:{lineno}")
                            if shell_true.search(line):
                                hits_shell.append(f"{os.path.relpath(fp, ROOT)}:{lineno}")
        self.assertEqual(hits_shell, [], f"Phát hiện subprocess shell=True: {hits_shell}")
        self.assertEqual(hits_except, [], f"Phát hiện except: trần: {hits_except}")

    def test_y4_headless_engine_pages_zero_external_network_scripts(self):
        ext_re = re.compile(r"""<(?:script|link)[^>]+(?:src|href)\s*=\s*['"]https?://""", re.I)
        for rel in ("engines/html/index.html", "engines/three/index.html"):
            p = os.path.join(ROOT, rel)
            with open(p, encoding="utf-8") as fh:
                txt = fh.read()
            self.assertIsNone(ext_re.search(txt), f"Trang headless {rel} không được nạp script từ mạng ngoài")


if __name__ == "__main__":
    unittest.main()
