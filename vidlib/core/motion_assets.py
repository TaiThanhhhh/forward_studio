"""PHẦN W6 — Kho Lottie / Rive cục bộ có kiểm giấy phép thương mại và tự đổi màu theo palette kênh.

Thư mục tài sản (gitignored): `assets/user/lottie/` và `assets/user/rive/`.
Mỗi thư mục có `index.json` ghi: name, tags, source, license, author, commercial.
Chỉ nhận giấy phép thương mại rõ ràng (CC0, MIT, Apache-2.0, BSD, ISC, channel-original, commercial-licensed).
Đồng bộ bản ghi vào `rights/ledger.json` khi đăng ký.
"""

import os
import re

from ..common import ROOT, load_json, save_json

ALLOWED_COMMERCIAL_LICENSES = {
    "cc0",
    "cc0-1.0",
    "mit",
    "apache-2.0",
    "bsd-3-clause",
    "bsd-2-clause",
    "isc",
    "cc-by-4.0",
    "channel-original",
    "commercial-licensed",
}
FORBIDDEN_LICENSE_RE = re.compile(r"\b(nc|non-?commercial|personal|editorial|unknown|all rights reserved)\b", re.I)


def validate_commercial_license(license_str):
    """Kiểm giấy phép có cho phép dùng thương mại rõ ràng không → (ok, reason)."""
    raw = str(license_str or "").strip()
    if not raw:
        return False, "Thiếu thông tin giấy phép."
    if FORBIDDEN_LICENSE_RE.search(raw):
        return False, f"Giấy phép '{raw}' không cho phép dùng thương mại."
    norm = raw.lower().replace(" ", "-")
    if norm in ALLOWED_COMMERCIAL_LICENSES:
        return True, "ok"
    return False, f"Giấy phép '{raw}' chưa nằm trong danh sách thương mại được duyệt."


def index_path(kind, base_dir=None):
    root = base_dir or os.path.join(ROOT, "assets", "user", kind)
    return os.path.join(root, "index.json")


def load_index(kind, base_dir=None):
    p = index_path(kind, base_dir=base_dir)
    data = load_json(p, {"items": []})
    return data if isinstance(data, dict) else {"items": []}


def register_asset(
    kind,
    name,
    file_path,
    tags,
    source,
    license_str,
    author,
    base_dir=None,
    ledger_path=None,
):
    """Đăng ký 1 file Lottie/Rive vào index.json + rights/ledger.json sau khi kiểm giấy phép thương mại."""
    if kind not in ("lottie", "rive"):
        return {"ok": False, "reason": f"Loại '{kind}' không hợp lệ (chỉ lottie | rive)."}
    ok_lic, reason = validate_commercial_license(license_str)
    if not ok_lic:
        return {"ok": False, "reason": reason}
    if not os.path.isfile(file_path):
        return {"ok": False, "reason": f"Không tìm thấy file: {file_path}"}

    data = load_index(kind, base_dir=base_dir)
    items = [it for it in (data.get("items") or []) if it.get("name") != name]
    entry = {
        "name": name,
        "kind": kind,
        "file": os.path.basename(file_path),
        "tags": sorted({str(t).strip().lower() for t in (tags or []) if str(t).strip()}),
        "source": str(source or "").strip(),
        "license": str(license_str).strip(),
        "author": str(author or "").strip(),
        "commercial": "yes",
        "colors": "palette",
    }
    items.append(entry)
    data["items"] = sorted(items, key=lambda x: x["name"])
    p = index_path(kind, base_dir=base_dir)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    save_json(p, data)

    lp = ledger_path or os.path.join(ROOT, "rights", "ledger.json")
    if os.path.isfile(lp):
        ledger = load_json(lp, {}) or {}
        assets = list(ledger.get("assets") or [])
        aid = f"{kind}:{name}"
        assets = [a for a in assets if a.get("id") != aid]
        assets.append({
            "id": aid,
            "path": f"assets/user/{kind}/{entry['file']}",
            "source": entry["source"],
            "license": entry["license"],
            "author": entry["author"],
            "commercial": "yes",
        })
        ledger["assets"] = assets
        save_json(lp, ledger)
    return {"ok": True, "entry": entry}


def search_motion_asset(query, base_dirs=None):
    """Tìm Lottie/Rive thương mại hợp lệ khớp tên hoặc tag; trả actor spec đã bật `colors: 'palette'`."""
    toks = {t for t in re.findall(r"[a-z0-9]+", str(query or "").lower()) if len(t) >= 2}
    if not toks:
        return None
    best = None
    for kind in ("lottie", "rive"):
        bdir = (base_dirs or {}).get(kind)
        idx = load_index(kind, base_dir=bdir)
        for it in idx.get("items") or []:
            ok_lic, _ = validate_commercial_license(it.get("license"))
            if not ok_lic:
                continue
            cand_toks = set(re.findall(r"[a-z0-9]+", str(it.get("name") or "").lower()))
            cand_toks |= {str(t).lower() for t in (it.get("tags") or [])}
            score = len(toks & cand_toks)
            if score > 0 and (best is None or score > best[0]):
                best = (score, {
                    "kind": kind,
                    "name": it["name"],
                    "source": f"{kind}_library",
                    "license": it["license"],
                    "author": it.get("author", ""),
                    "actor": {kind: it["name"], "colors": it.get("colors") or "palette"},
                })
    return best[1] if best else None
