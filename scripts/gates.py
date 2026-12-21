"""Chạy 5 cổng kiểm bắt buộc của forward_studio, in 1 dòng gọn mỗi cổng + tối đa 20 dòng lỗi đầu (PHẦN K2).

Cách dùng:
    python scripts/gates.py                          # chạy đủ 5 cổng
    python scripts/gates.py --fast                   # bỏ smoke (chạy ruff, unittest, visreg, baseline)
    python scripts/gates.py --only ruff,unittest     # chỉ chạy các cổng được chọn
    python scripts/gates.py --max-lines 20           # số dòng lỗi tối đa in ra khi fail
"""

import argparse
import glob
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if sys.platform == "win32":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass

MAX_ERR_LINES = 20


def _available_baseline_slugs():
    """Chọn các slug trong qa/baseline/*.json hiện có sẵn projects/<slug>/out/final.mp4 trên máy."""
    bdir = os.path.join(ROOT, "qa", "baseline")
    found = []
    for p in sorted(glob.glob(os.path.join(bdir, "*.json"))):
        slug = os.path.splitext(os.path.basename(p))[0]
        if os.path.exists(os.path.join(ROOT, "projects", slug, "out", "final.mp4")):
            found.append(slug)
    return found


def _tsc_bin():
    for cand in (
        os.path.join(ROOT, "engines", "remotion", "node_modules", ".bin", "tsc.cmd" if sys.platform == "win32" else "tsc"),
        "tsc.cmd" if sys.platform == "win32" else "tsc",
    ):
        if os.path.isfile(cand):
            return cand
    return None


def build_gates(include_types=False):
    py = sys.executable
    b_slugs = _available_baseline_slugs()
    base_cmd = [py, os.path.join("scripts", "baseline_check.py")]
    if b_slugs:
        base_cmd += ["--slugs", ",".join(b_slugs)]
    gates = [
        ("ruff", [py, "-m", "ruff", "check", "."]),
        ("unittest", [py, "-m", "unittest", "discover", "-s", "tests", "-t", "."]),
        ("smoke", [py, os.path.join("scripts", "smoke.py")]),
        ("visreg", [py, os.path.join("scripts", "visual_regression.py")]),
        ("baseline", base_cmd),
    ]
    if include_types:
        gates.append(("pyright", [py, "-m", "pyright", "--project", "pyrightconfig.json", "--level", "error"]))
        tsc = _tsc_bin()
        if tsc:
            gates.append(("tsc", [tsc, "-p", "tsconfig.engines.json"]))
    return gates


def summarize_output(name, rc, output):
    """Rút 1 cụm thông tin ngắn cho dòng kết quả của từng cổng."""
    lines = [ln.strip() for ln in (output or "").splitlines() if ln.strip()]
    if name == "ruff":
        if rc == 0:
            return "sạch"
        m = re.search(r"Found (\d+) error", output or "")
        return f"{m.group(1)} lỗi" if m else "có lỗi lint"
    if name == "unittest":
        m = re.search(r"Ran (\d+) tests? in ([\d.]+)s", output or "")
        if m:
            st = "OK" if rc == 0 else "FAIL"
            return f"{m.group(1)} tests ({st})"
        return "OK" if rc == 0 else "FAIL"
    if name == "smoke":
        cases = [ln.split()[0] for ln in lines if "exit " in ln]
        return f"{len(cases)} ca ({', '.join(cases[:6])})" if cases else ("OK" if rc == 0 else "FAIL")
    if name == "visreg":
        ok_n = sum(1 for ln in lines if ln.startswith("OK "))
        fail_n = sum(1 for ln in lines if ln.startswith("FAIL "))
        return f"{ok_n} OK, {fail_n} FAIL" if (ok_n or fail_n) else ("OK" if rc == 0 else "FAIL")
    if name == "baseline":
        ok_n = sum(1 for ln in lines if ln.startswith("[OK"))
        fail_n = sum(1 for ln in lines if ln.startswith("[FAIL"))
        return f"{ok_n} OK, {fail_n} FAIL" if (ok_n or fail_n) else ("OK" if rc == 0 else "FAIL")
    if name == "pyright":
        m = re.search(r"(\d+)\s+errors?,\s+(\d+)\s+warnings?", output or "")
        return f"{m.group(1)} err, {m.group(2)} warn" if m else ("sạch" if rc == 0 else "có lỗi kiểu")
    if name == "tsc":
        return "sạch" if rc == 0 else "có lỗi JS/TS"
    return "OK" if rc == 0 else f"exit {rc}"


def extract_error_lines(output, max_lines=MAX_ERR_LINES):
    """Lấy tối đa max_lines dòng lỗi đầu tiên (ưu tiên đoạn FAIL/ERROR/Traceback thay vì warning)."""
    raw = [ln for ln in (output or "").splitlines() if ln.strip()]
    filtered = [ln for ln in raw if not re.fullmatch(r"[.sFE]+", ln.strip())]
    for idx, ln in enumerate(filtered):
        if re.match(r"^(={10,}|FAIL:|ERROR:|Traceback \(most recent call last\):|\[FAIL)", ln.strip()):
            return filtered[idx:idx + max_lines]
    return filtered[:max_lines]


def run_gate(name, cmd, max_lines=MAX_ERR_LINES, cwd=ROOT):
    t0 = time.monotonic()
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    dt = time.monotonic() - t0
    combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    ok = proc.returncode == 0
    note = summarize_output(name, proc.returncode, combined)
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name:<9} ({dt:5.1f}s) · {note}"
    err_lines = [] if ok else extract_error_lines(combined, max_lines=max_lines)
    return {"name": name, "ok": ok, "rc": proc.returncode, "sec": round(dt, 2), "line": line, "errors": err_lines}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Chạy 5 cổng kiểm gọn (1 dòng/cổng, tối đa 20 dòng lỗi)")
    ap.add_argument("--only", help="Danh sách cổng cách nhau bằng dấu phẩy: ruff,unittest,smoke,visreg,baseline,pyright,tsc")
    ap.add_argument("--fast", action="store_true", help="Bỏ cổng smoke để kiểm nhanh khi đang sửa")
    ap.add_argument("--types", action="store_true", help="Chạy thêm kiểm kiểu pyright (Python) + tsc (engines/ JS)")
    ap.add_argument("--max-lines", type=int, default=MAX_ERR_LINES, help="Số dòng lỗi tối đa mỗi cổng thất bại")
    a = ap.parse_args(argv)

    want_types = bool(a.types) or bool(a.only and any(k in a.only.lower() for k in ("pyright", "tsc")))
    gates = build_gates(include_types=want_types)
    if a.only:
        want = {x.strip().lower() for x in a.only.split(",") if x.strip()}
        gates = [(n, c) for n, c in gates if n in want]
    elif a.fast:
        gates = [(n, c) for n, c in gates if n != "smoke"]

    failed = 0
    for name, cmd in gates:
        res = run_gate(name, cmd, max_lines=a.max_lines)
        print(res["line"], flush=True)
        if not res["ok"]:
            failed += 1
            for el in res["errors"]:
                print(f"  | {el}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
