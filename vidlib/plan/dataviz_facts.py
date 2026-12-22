"""PHẦN M3 — số trong lớp số liệu 3D phải ĐÚNG, không chỉ có nguồn.

`facts.lint` đã chặn số trên nhãn không có trong claim. File này kiểm thêm phần HÌNH: thông số đầu vào của quỹ đạo có trong
sổ dữ kiện không, đường vẽ có ra đúng tầm xa ghi trên nhãn không, hai đường so sánh có cùng tỉ lệ không, cung góc có mở đúng
số độ trên nhãn không.
"""

import math
import re

NUM = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)\s*(m|meters?|metres?|°|deg(?:rees)?)?(?=\W|$)", re.I)
TOL = 0.02


def projectile(v0, angle, h0=0.0, g=9.81):
    """→ {T, range, apex} của ném xiên không lực cản (mét, giây) — cùng công thức với engines/three/dataviz.js."""
    a = math.radians(angle)
    vy = v0 * math.sin(a)
    t = (vy + math.sqrt(vy * vy + 2 * g * h0)) / g
    return {"T": t, "range": v0 * math.cos(a) * t, "apex": h0 + vy * vy / (2 * g)}


def _err(where, msg):
    return {"level": "error", "where": where, "msg": "[M3] " + msg}


def _metres(text):
    return [
        float(m.group(1).replace(",", ""))
        for m in NUM.finditer(str(text or ""))
        if (m.group(2) or "").lower().startswith("m")
    ]


def _degrees(text):
    return [
        float(m.group(1))
        for m in NUM.finditer(str(text or ""))
        if (m.group(2) or "").lower() in ("°", "deg", "degree", "degrees")
    ]


def _known(sb, shot):
    """Mọi số trong claim gắn với shot + lời đọc của shot."""
    from ..qa.policy import word_numbers  # noqa: PLC0415
    from . import facts  # noqa: PLC0415

    mine = {r for r in shot.get("claims") or [] if isinstance(r, str)}
    blob = " ".join(
        [str(shot.get("vo") or "")]
        + [" ".join(str(c.get(k) or "") for k in ("text", "value", "quote")) for c in facts.claims(sb) if c["id"] in mine]
    )
    return {float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", blob)} | word_numbers(blob)


def lint(sb):
    out = []
    for s in (sb or {}).get("shots") or []:
        if not isinstance(s, dict) or (s.get("code") or {}).get("scene") != "stage":
            continue
        sid, props = (
            s.get("id", "?"),
            [p for p in ((s["code"].get("params") or {}).get("props") or []) if isinstance(p, dict)],
        )
        paths = [p for p in props if p.get("type") == "trajectory" and not p.get("of")]
        known = _known(sb, s) if paths else set()
        if len({(float(p.get("scale", 1)), float(p.get("g", 9.81))) for p in paths}) > 1:
            out.append(_err(sid, "hai quỹ đạo trong cùng shot khác tỉ lệ (`scale`) hoặc khác `g` — so sánh sẽ sai."))
        for p in paths:
            pid = p.get("id") or "trajectory"
            if not isinstance(p.get("v0"), (int, float)) or not isinstance(p.get("angle"), (int, float)):
                out.append(_err(sid, f"'{pid}' thiếu v0 (m/s) hoặc angle (độ) thật."))
                continue
            for k, need in (("v0", p["v0"]), ("angle", p["angle"]), ("h0", p.get("h0") or None)):
                if need is not None and not any(abs(need - x) <= max(0.05, 0.005 * abs(x)) for x in known):
                    out.append(
                        _err(sid, f"'{pid}'.{k} = {need:g} không có trong claim hay lời đọc của shot — gắn claim có số này.")
                    )
            info = projectile(p["v0"], p["angle"], p.get("h0") or 0.0, p.get("g", 9.81))
            for m in p.get("markers") or []:
                want = {"land": info["range"], "apex": info["apex"]}.get(m.get("at"))
                for x in _metres(m.get("text")):
                    if want and abs(x - want) > max(TOL * want, 0.5 * 10 ** -(len(str(x).split(".")[1]) if x % 1 else 0)):
                        out.append(_err(sid, f"'{pid}' ghi {x:g} m nhưng đường vẽ ra {want:.1f} m."))
        for p in props:
            if p.get("type") == "angle_arc":
                for x in _degrees(p.get("text")):
                    if abs(x - abs(p.get("a1", 45) - p.get("a0", 0))) > 0.5:
                        out.append(
                            _err(
                                sid,
                                f"'{p.get('id') or 'angle_arc'}' ghi {x:g}° nhưng cung mở "
                                f"{abs(p.get('a1', 45) - p.get('a0', 0)):g}°.",
                            )
                        )
            elif p.get("type") == "dimension" and p.get("unit_m"):
                a, b = p.get("from") or [0, 0, 0], p.get("to") or [0, 0, 0]
                real = math.dist(a, b) / float(p["unit_m"])
                for x in _metres(p.get("text")):
                    if abs(x - real) > max(TOL * real, 0.05):
                        out.append(
                            _err(
                                sid,
                                f"'{p.get('id') or 'dimension'}' ghi {x:g} m nhưng thước dài {real:.2f} m "
                                "theo tỉ lệ `unit_m`.",
                            )
                        )
    return out
