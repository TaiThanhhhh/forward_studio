"""PHẦN B0 — Nạp kho 3D đa nguồn có kiểm giấy phép thương mại, robots.txt, chuẩn hoá GLB và tạo mới (tuỳ chọn).

Nguồn hỗ trợ:
  - polyhaven    : CC0 PBR (API công khai api.polyhaven.com)
  - smithsonian  : CC0 Open Access 3D (api.si.edu)
  - gso          : Google Scanned Objects (CC-BY-4.0, Fuel/index)
  - sketchfab    : Sketchfab Download API chính thức (SKETCHFAB_API_TOKEN, chỉ lọc cc0 & by + downloadable)
  - bodyparts3d  : BodyParts3D (CC-BY-4.0, cơ quan cơ thể người)
  - mixamo       : CHỈ quét thư mục cục bộ assets/lib/mixamo/ (KHÔNG có link tải, no_redistribute)
  - local        : nhập gói --local <zip> (Kenney/Quaternius tự tải; từ chối QAL/NC/ND/SA)
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.robotparser
import zipfile

from . import asset_norm, security, semantic_index
from . import assets3d as A
from .common import ROOT, StudioError, load_json, save_json

UA = "forward-studio-assets-ingest/1.0 (local video tool; compliant CC0/CC-BY fetcher)"
MIXAMO_DIR = os.path.join(ROOT, "assets", "lib", "mixamo")

ALLOWED_COMMERCIAL = {
    "CC0-1.0",
    "CC0",
    "CC-BY-4.0",
    "CC-BY",
    "MIT",
    "ISC",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "Apache-2.0",
    "Mixamo",
}

FORBIDDEN_LICENSE_PATTERNS = (
    r"\bnc\b",
    r"\bnd\b",
    r"\bsa\b",
    r"non[- ]?commercial",
    r"no[- ]?deriv",
    r"share[- ]?alike",
    r"cc[- ]?by[- ]?sa",
    r"cc[- ]?by[- ]?nc",
    r"cc[- ]?by[- ]?nd",
    r"z-anatomy",
    r"qal\s*v?1",
    r"quaternius\s+asset\s+license",
)

MESH_ZIP_EXTS = frozenset({".obj", ".mtl", ".png", ".jpg", ".jpeg", ".sdf", ".config", ".pbtxt"})   # zip GSO

SOURCE_META = {
    "polyhaven": {
        "title": "Poly Haven 3D Models",
        "license": "CC0-1.0",
        "look": "pbr",
        "attribution": "Poly Haven (CC0 1.0)",
        "api_url": "https://api.polyhaven.com/assets?t=models",
    },
    "smithsonian": {
        "title": "Smithsonian Open Access 3D",
        "license": "CC0-1.0",
        "look": "pbr",
        "attribution": "Smithsonian Institution Open Access (CC0 1.0)",
        "api_url": "https://3d-api.si.edu/api/v1/content/models",
    },
    "gso": {
        "title": "Google Scanned Objects",
        "license": "CC-BY-4.0",
        "look": "pbr",
        "attribution": "Google Research — Google Scanned Objects (CC BY 4.0)",
        "api_url": "https://fuel.gazebosim.org/1.0/GoogleResearch/models",
    },
    "sketchfab": {
        "title": "Sketchfab Download API (CC0/CC-BY)",
        "license": "CC-BY-4.0",
        "look": "pbr",
        "attribution": "Sketchfab Creator (CC BY 4.0)",
        "api_url": "https://api.sketchfab.com/v3/search",
    },
    "bodyparts3d": {
        "title": "BodyParts3D / Anatomography",
        "license": "CC-BY-4.0",
        "look": "pbr",
        "attribution": "BodyParts3D, © The Database Center for Life Science (CC BY 4.0)",
        "api_url": "https://lifesciencedb.jp/bp3d/",
    },
    "mixamo": {
        "title": "Adobe Mixamo (Local FBX Import)",
        "license": "Mixamo",
        "look": "pbr",
        "no_redistribute": True,
        "attribution": "Mixamo animation asset (local video use only, no redistribution)",
    },
}


def normalize_license(raw):
    s = str(raw or "").strip()
    if not s:
        return None
    low = s.lower()
    for pat in FORBIDDEN_LICENSE_PATTERNS:
        if re.search(pat, low):
            return None
    if low in ("cc0", "cc0-1.0", "cc0 1.0", "public domain", "publicdomain", "zero"):
        return "CC0-1.0"
    if low in ("cc-by", "cc-by-4.0", "cc by", "cc by 4.0", "by", "attribution"):
        return "CC-BY-4.0"
    # dạng chữ đầy đủ (vd GSO: "Creative Commons Attribution 4.0 International") — NC/ND/SA đã bị chặn ở trên
    cc_by = r"(creative commons )?(attribution|cc[- ]?by)[- ]?(4\.0)?( international)?( license| public license)?"
    if re.fullmatch(cc_by, low):
        return "CC-BY-4.0" if "4.0" in low or "creative commons" in low else None
    if re.fullmatch(r"(creative commons )?(cc0|zero)[- ]?(1\.0)?( universal)?( public domain dedication)?", low):
        return "CC0-1.0"
    if low == "mit":
        return "MIT"
    if low == "isc":
        return "ISC"
    if low in ("bsd-2-clause", "bsd-3-clause"):
        return s.upper().replace("CLAUSE", "Clause")
    if low in ("apache-2.0", "apache 2.0"):
        return "Apache-2.0"
    if low == "mixamo":
        return "Mixamo"
    return None


def validate_license(raw_license, extra_text=""):
    """Trả về (ok, normalized_license, reason). Từ chối mọi NC/ND/SA/QAL/Z-Anatomy/không rõ."""
    combined = f"{raw_license or ''} {extra_text or ''}".strip()
    if not str(raw_license or "").strip():
        return False, None, "missing_license"
    for pat in FORBIDDEN_LICENSE_PATTERNS:
        if re.search(pat, combined.lower()):
            return False, None, f"forbidden_license ({raw_license})"
    norm = normalize_license(raw_license)
    if not norm or norm not in ALLOWED_COMMERCIAL:
        return False, None, f"disallowed_license ({raw_license})"
    return True, norm, "ok"


def check_robots_allowed(url, ua=UA):
    """Tôn trọng robots.txt; trả về (allowed, host). Nếu bị cấm ghi nhận để đưa vào blocked_sources."""
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    if not host:
        return False, ""
    idx = A.index()
    blocked = ((idx.get("policy") or {}).get("blocked_sources") or {})
    if any(b in host for b in blocked):
        return False, host
    rp = urllib.robotparser.RobotFileParser()
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        req = urllib.request.Request(robots_url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as r:
            lines = r.read().decode("utf-8", "replace").splitlines()
        rp.parse(lines)
        return rp.can_fetch(ua, url), host
    except Exception:  # noqa: BLE001
        return True, host


def record_blocked_source(host, reason):
    idx = load_json(A.INDEX, {}) or {}
    pol = idx.setdefault("policy", {})
    bs = pol.setdefault("blocked_sources", {})
    if host and host not in bs:
        bs[host] = reason
        save_json(A.INDEX, idx)


def _http_json(url, headers=None, timeout=30):
    ok, host = check_robots_allowed(url)
    if not ok:
        record_blocked_source(host, f"robots.txt disallowed ({time.strftime('%Y-%m-%d')})")
        raise StudioError(f"Nguồn {host} chặn tải tự động theo robots.txt — đã dừng và ghi vào blocked_sources.")
    hdrs = {"User-Agent": UA, **(headers or {})}
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _http_bytes(url, headers=None, timeout=60):
    ok, host = check_robots_allowed(url)
    if not ok:
        record_blocked_source(host, f"robots.txt disallowed ({time.strftime('%Y-%m-%d')})")
        raise StudioError(f"Nguồn {host} chặn tải tự động theo robots.txt.")
    hdrs = {"User-Agent": UA, **(headers or {})}
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _safe_slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", str(name or "").lower()).strip("-")
    return s or "asset"


def ingest_mixamo_local(limit=20):
    """Quét assets/lib/mixamo/ (gitignore), chuyển FBX/GLB sang GLB chuẩn và ghi chỉ mục (KHÔNG có URL tải)."""
    os.makedirs(MIXAMO_DIR, exist_ok=True)
    found = []
    rejected = []
    for root_d, _, files in os.walk(MIXAMO_DIR):
        for fn in sorted(files):
            if os.path.splitext(fn)[1].lower() in (".fbx", ".glb", ".gltf"):
                found.append(os.path.join(root_d, fn))
            if len(found) >= limit:
                break
    out_dir = os.path.join(A.LIB3D, "mixamo")
    os.makedirs(out_dir, exist_ok=True)
    added = []
    for src in found[:limit]:
        slug = "mixamo-" + _safe_slug(os.path.splitext(os.path.basename(src))[0])
        dst = os.path.join(out_dir, f"{slug}.glb")
        norm = asset_norm.normalize_to_glb(src, dst, name=slug)
        if not norm["ok"]:
            rejected.append({"name": slug, "reason": norm["reject_reason"]})
            continue
        added.append({
            "name": slug,
            "pack": "mixamo",
            "file": A.rel(dst),
            "license": "Mixamo",
            "no_redistribute": True,
            "look": "pbr",
            "group": "person",
            "author": "Adobe Mixamo (user local import)",
            "attribution": SOURCE_META["mixamo"]["attribution"],
            "dims": norm["dims"],
            "tris": norm["tris"],
            "bbox": norm["bbox"],
            "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 1.72, 3),
            "keywords": [_safe_slug(os.path.splitext(os.path.basename(src))[0]), "human", "character", "mixamo"],
            "tags": ["person", "animated"],
            "sha256": A.sha256_file(dst),
        })
    if added:
        _upsert_index("mixamo", SOURCE_META["mixamo"], added)
    return {"source": "mixamo", "ingested": len(added), "rejected": rejected, "items": added}


def ingest_local_zip(zip_path, source_name="local", look="lowpoly", limit=20):
    """Nhập gói zip người dùng tự tải (vd Kenney/Quaternius) — kiểm chặt giấy phép bên trong zip."""
    if not os.path.isfile(zip_path):
        raise StudioError(f"Không thấy file zip: {zip_path}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        lic_files = [n for n in names if any(k in os.path.basename(n).lower() for k in ("license", "licence", "readme"))]
        lic_txt = "\n".join(zf.read(n).decode("utf-8", "ignore") for n in lic_files[:4])
        # Tự phát hiện giấy phép trong văn bản zip
        detected = ""
        low = lic_txt.lower()
        if "qal" in low or "quaternius asset license" in low:
            detected = "QAL"
        elif "cc-by-sa" in low or "sharealike" in low:
            detected = "CC-BY-SA"
        elif "cc-by-nc" in low or "noncommercial" in low:
            detected = "CC-BY-NC"
        elif "cc0" in low or "public domain" in low:
            detected = "CC0-1.0"
        elif "cc-by" in low or "cc by" in low or "attribution 4.0" in low:
            detected = "CC-BY-4.0"
        elif "mit license" in low:
            detected = "MIT"
        ok, norm_lic, reason = validate_license(detected, lic_txt)
        if not ok:
            return {
                "source": source_name,
                "ingested": 0,
                "rejected": [{"name": os.path.basename(zip_path), "reason": reason}],
                "items": [],
            }
        out_dir = os.path.join(A.LIB3D, _safe_slug(source_name))
        os.makedirs(out_dir, exist_ok=True)
        model_files = [n for n in names if os.path.splitext(n)[1].lower() in (".glb", ".gltf", ".obj")][:limit]
        added, rejected = [], []
        for mf in model_files:
            base = os.path.basename(mf)
            slug = f"{_safe_slug(source_name)}-{_safe_slug(os.path.splitext(base)[0])}"
            raw_p = os.path.join(out_dir, base)
            with open(raw_p, "wb") as fh:
                fh.write(zf.read(mf))
            dst_glb = os.path.join(out_dir, f"{slug}.glb")
            norm = asset_norm.normalize_to_glb(raw_p, dst_glb, name=slug)
            if not norm["ok"]:
                rejected.append({"name": slug, "reason": norm["reject_reason"]})
                continue
            added.append({
                "name": slug,
                "pack": _safe_slug(source_name),
                "file": A.rel(dst_glb),
                "license": norm_lic,
                "look": look,
                "group": "prop",
                "author": source_name,
                "attribution": f"{source_name} ({norm_lic})",
                "dims": norm["dims"],
                "tris": norm["tris"],
                "bbox": norm["bbox"],
                "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 0.5, 3),
                "keywords": A.tokens(slug),
                "tags": [look],
                "sha256": A.sha256_file(dst_glb),
            })
        if added:
            meta = {"title": source_name, "license": norm_lic, "look": look, "attribution": f"{source_name} ({norm_lic})"}
            _upsert_index(_safe_slug(source_name), meta, added)
        return {"source": source_name, "ingested": len(added), "rejected": rejected, "items": added}


def ingest_remote(source, query=None, limit=20):
    """Nạp mẫu từ nguồn từ xa (polyhaven | smithsonian | gso | sketchfab | bodyparts3d)."""
    src = str(source or "").lower()
    if src == "mixamo":
        return ingest_mixamo_local(limit=limit)
    if src not in SOURCE_META:
        raise StudioError(f"Nguồn không hỗ trợ: {source} (có: {', '.join(sorted(SOURCE_META))}).")

    limit = max(1, min(int(limit or 20), 200))
    out_dir = os.path.join(A.LIB3D, src)
    os.makedirs(out_dir, exist_ok=True)
    added, rejected = [], []

    if src == "polyhaven":
        catalog = _http_json(SOURCE_META["polyhaven"]["api_url"])
        keys = sorted(catalog.keys())
        if query:
            ql = query.lower()
            keys = [k for k in keys if ql in k.lower() or ql in " ".join(catalog[k].get("tags") or []).lower()]
        for aid in keys[:limit]:
            info = catalog[aid]
            f_data = _http_json(f"https://api.polyhaven.com/files/{aid}")
            gltf_sec = ((f_data.get("gltf") or {}).get("1k") or (f_data.get("gltf") or {}).get("2k") or {}).get("gltf")
            if not gltf_sec or not gltf_sec.get("url"):
                rejected.append({"name": aid, "reason": "no_gltf_url"})
                continue
            url = gltf_sec["url"]
            sub_dir = os.path.join(out_dir, aid)
            os.makedirs(sub_dir, exist_ok=True)
            dst_gltf = os.path.join(sub_dir, os.path.basename(urllib.parse.urlparse(url).path))
            if not os.path.isfile(dst_gltf):
                with open(dst_gltf, "wb") as fh:
                    fh.write(_http_bytes(url))
            for rel_u, meta_u in (gltf_sec.get("include") or {}).items():
                inc_p = os.path.join(sub_dir, rel_u.replace("/", os.sep))
                os.makedirs(os.path.dirname(inc_p), exist_ok=True)
                if not os.path.isfile(inc_p) and meta_u.get("url"):
                    with open(inc_p, "wb") as fh:
                        fh.write(_http_bytes(meta_u["url"]))
            norm = asset_norm.normalize_to_glb(dst_gltf, dst_gltf, name=aid, compress=False)
            if not norm["ok"]:
                rejected.append({"name": aid, "reason": norm["reject_reason"]})
                continue
            slug = _safe_slug(aid)
            added.append({
                "name": slug,
                "pack": "polyhaven",
                "file": A.rel(dst_gltf),
                "url": url,
                "license": "CC0-1.0",
                "look": "pbr",
                "group": (info.get("categories") or ["prop"])[0],
                "author": ", ".join((info.get("authors") or {}).keys()) or "Poly Haven",
                "attribution": SOURCE_META["polyhaven"]["attribution"],
                "dims": norm["dims"],
                "tris": norm["tris"],
                "bbox": norm["bbox"],
                "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 0.5, 3),
                "keywords": list(dict.fromkeys(A.tokens(aid) + [str(t).lower() for t in (info.get("tags") or [])])),
                "tags": [str(c).lower() for c in (info.get("categories") or ["pbr"])],
                "render": norm["render"],
                "sha256": A.sha256_file(dst_gltf),
            })
        if added:
            _upsert_index("polyhaven", SOURCE_META["polyhaven"], added)
        return {"source": src, "ingested": len(added), "rejected": rejected, "items": added}

    if src == "sketchfab":
        token = os.environ.get("SKETCHFAB_API_TOKEN", "").strip()
        if not token:
            raise StudioError("Thiếu SKETCHFAB_API_TOKEN trong môi trường — tạo token tại sketchfab.com/settings/password.")
        q = urllib.parse.quote(query or "science")
        url = (
            "https://api.sketchfab.com/v3/search?type=models&downloadable=true"
            f"&licenses=cc0,by&q={q}&count={min(limit, 24)}"
        )
        hdrs = {"Authorization": f"Token {token}"}
        res = _http_json(url, headers=hdrs)
        for it in (res.get("results") or [])[:limit]:
            lic_slug = (it.get("license") or {}).get("slug") or ""
            ok, norm_lic, reason = validate_license(lic_slug)
            if not ok:
                rejected.append({"name": it.get("name") or it.get("uid"), "reason": reason})
                continue
            uid = it.get("uid")
            dl = _http_json(f"https://api.sketchfab.com/v3/models/{uid}/download", headers=hdrs)
            glb_url = (dl.get("glb") or {}).get("url")
            if not glb_url:
                rejected.append({"name": uid, "reason": "no_glb_download"})
                continue
            slug = "sf-" + _safe_slug(it.get("name") or uid)
            dst = os.path.join(out_dir, f"{slug}.glb")
            with open(dst, "wb") as fh:
                fh.write(_http_bytes(glb_url))
            norm = asset_norm.normalize_to_glb(dst, dst, name=slug)
            if not norm["ok"]:
                rejected.append({"name": slug, "reason": norm["reject_reason"]})
                continue
            author = (it.get("user") or {}).get("displayName") or "Sketchfab Creator"
            added.append({
                "name": slug,
                "pack": "sketchfab",
                "file": A.rel(dst),
                "url": it.get("viewerUrl") or "",
                "license": norm_lic,
                "look": "pbr",
                "group": "prop",
                "author": author,
                "attribution": f'"{it.get("name", slug)}" by {author} ({norm_lic}, Sketchfab)',
                "dims": norm["dims"],
                "tris": norm["tris"],
                "bbox": norm["bbox"],
                "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 0.5, 3),
                "keywords": A.tokens(it.get("name") or slug),
                "tags": ["sketchfab", "pbr"],
                "render": norm["render"],
                "sha256": A.sha256_file(dst),
            })
        if added:
            _upsert_index("sketchfab", SOURCE_META["sketchfab"], added)
        return {"source": src, "ingested": len(added), "rejected": rejected, "items": added}

    if src == "gso":
        q_str = f"?q={urllib.parse.quote(query)}" if query else ""
        url = f"{SOURCE_META['gso']['api_url']}{q_str}"
        items = _http_json(url)
        for it in (items if isinstance(items, list) else [])[:limit]:
            mname = it.get("name") or ""
            lic = it.get("license_name") or "CC-BY-4.0"
            ok, norm_lic, reason = validate_license(lic)
            if not ok:
                rejected.append({"name": mname, "reason": reason})
                continue
            slug = "gso-" + _safe_slug(mname)
            dl_url = f"https://fuel.gazebosim.org/1.0/GoogleResearch/models/{urllib.parse.quote(mname)}/tip/{urllib.parse.quote(mname)}.zip"
            zpath = os.path.join(out_dir, f"{slug}.zip")
            try:
                with open(zpath, "wb") as fh:
                    fh.write(_http_bytes(dl_url))
                with zipfile.ZipFile(zpath, "r") as zf:
                    obj_name = next((n for n in zf.namelist() if n.lower().endswith(".obj")), None)
                    if not obj_name:
                        rejected.append({"name": slug, "reason": "no_obj_in_zip"})
                        continue
                    sub = os.path.join(out_dir, slug)
                    security.safe_extract_zip(zpath, sub, allowed_exts=MESH_ZIP_EXTS)
                    src_obj = os.path.join(sub, obj_name)
                    dst_glb = os.path.join(sub, f"{slug}.glb")
                    norm = asset_norm.normalize_to_glb(src_obj, dst_glb, name=slug)
                    if not norm["ok"]:
                        rejected.append({"name": slug, "reason": norm["reject_reason"]})
                        continue
                    added.append({
                        "name": slug,
                        "pack": "gso",
                        "file": A.rel(dst_glb),
                        "url": dl_url,
                        "license": norm_lic,
                        "look": "pbr",
                        "group": "prop",
                        "author": "Google Research",
                        "attribution": SOURCE_META["gso"]["attribution"],
                        "dims": norm["dims"],
                        "tris": norm["tris"],
                        "bbox": norm["bbox"],
                        "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 0.25, 3),
                        "keywords": A.tokens(mname),
                        "tags": ["gso", "pbr"],
                        "render": norm["render"],
                        "sha256": A.sha256_file(dst_glb),
                    })
            except Exception as ex:  # noqa: BLE001
                rejected.append({"name": slug, "reason": str(ex)[:100]})
            finally:
                if os.path.exists(zpath):
                    os.remove(zpath)
        if added:
            _upsert_index("gso", SOURCE_META["gso"], added)
        return {"source": src, "ingested": len(added), "rejected": rejected, "items": added}

    if src in ("smithsonian", "bodyparts3d"):
        if src == "smithsonian":
            return _ingest_smithsonian(query, limit, out_dir)
        # bodyparts3d: người dùng tải gói OBJ từ lifesciencedb.jp/bp3d/ rồi nạp qua --local <zip>
        return {
            "source": "bodyparts3d",
            "ingested": 0,
            "rejected": [{"name": "bodyparts3d", "reason": "use --local <bp3d_obj.zip> (CC-BY-4.0)"}],
            "items": [],
        }

    return {"source": src, "ingested": 0, "rejected": rejected, "items": added}


def _si_pick_glb(resources):
    """Chọn GLB chuẩn không nén Draco (trimesh không đọc Draco), ưu tiên bản ≤ 150k tam giác."""
    urls = [str(r.get("url") or "") for r in resources or [] if isinstance(r, dict)]
    glbs = [u for u in urls if u.lower().endswith(".glb") and "draco" not in u.lower()]
    glbs.sort(key=lambda u: (0 if "150k" in u or "100k" in u else 1, len(u)))
    return glbs[0] if glbs else None


def _ingest_smithsonian(query, limit, out_dir):
    """Smithsonian Open Access (api.si.edu): CHỈ nhận media 3D có `usage.access == "CC0"` ghi trên từng media.
    Khoá API: SI_API_KEY (api.data.gov, miễn phí); không có thì dùng DEMO_KEY (giới hạn lượt/giờ)."""
    added, rejected = [], []
    api_key = os.environ.get("SI_API_KEY", "").strip() or "DEMO_KEY"
    q = urllib.parse.quote(f'{query or "skull"} AND "3d_package"')
    url = f"https://api.si.edu/openaccess/api/v1.0/search?q={q}&rows={max(1, min(int(limit), 100)) * 2}&api_key={api_key}"
    try:
        rows = ((_http_json(url).get("response") or {}).get("rows") or [])
    except Exception as ex:  # noqa: BLE001
        return {"source": "smithsonian", "ingested": 0, "rejected": [{"name": "smithsonian", "reason": str(ex)[:120]}],
                "items": []}
    for row in rows:
        if len(added) >= limit:
            break
        title = str(row.get("title") or row.get("id") or "si-item")
        dn = ((row.get("content") or {}).get("descriptiveNonRepeating") or {})
        media = [m for m in ((dn.get("online_media") or {}).get("media") or []) if "3d" in str(m.get("type", "")).lower()]
        if not media:
            rejected.append({"name": title, "reason": "no_3d_media"})
            continue
        m = media[0]
        ok, norm_lic, reason = validate_license(str((m.get("usage") or {}).get("access") or ""))
        if not ok:
            rejected.append({"name": title, "reason": reason})
            continue
        glb_url = _si_pick_glb(m.get("resources"))
        if not glb_url:
            rejected.append({"name": title, "reason": "no_plain_glb_resource"})
            continue
        slug = "si-" + _safe_slug(title)[:42]
        sub = os.path.join(out_dir, slug)
        os.makedirs(sub, exist_ok=True)
        raw = os.path.join(sub, f"{slug}.src.glb")
        dst = os.path.join(sub, f"{slug}.glb")
        try:
            with open(raw, "wb") as fh:
                fh.write(_http_bytes(glb_url, timeout=180))
            norm = asset_norm.normalize_to_glb(raw, dst, name=slug)
        except Exception as ex:  # noqa: BLE001
            rejected.append({"name": slug, "reason": str(ex)[:100]})
            continue
        finally:
            if os.path.exists(raw):
                os.remove(raw)
        if not norm.get("ok"):
            rejected.append({"name": slug, "reason": norm.get("reject_reason") or "normalize_failed"})
            continue
        added.append({
            "name": slug, "pack": "smithsonian", "file": A.rel(dst), "url": glb_url, "license": norm_lic,
            "look": "pbr", "group": "prop", "author": "Smithsonian Institution",
            "attribution": SOURCE_META["smithsonian"]["attribution"], "dims": norm["dims"], "tris": norm["tris"],
            "bbox": norm["bbox"], "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 0.25, 3),
            "keywords": A.tokens(title), "tags": ["smithsonian", "pbr", "specimen"], "render": norm["render"],
            "sha256": A.sha256_file(dst),
        })
    if added:
        _upsert_index("smithsonian", SOURCE_META["smithsonian"], added)
    return {"source": "smithsonian", "ingested": len(added), "rejected": rejected, "items": added}


def _upsert_index(pack_id, pack_meta, items):
    idx = load_json(A.INDEX, {}) or {}
    packs = idx.setdefault("packs", {})
    if pack_id not in packs:
        packs[pack_id] = {
            "title": pack_meta.get("title", pack_id),
            "license": pack_meta.get("license", "CC0-1.0"),
            "look": pack_meta.get("look", "pbr"),
            "attribution": pack_meta.get("attribution", ""),
            "no_redistribute": bool(pack_meta.get("no_redistribute", False)),
            "checked": time.strftime("%Y-%m-%d"),
            "page": pack_meta.get("api_url", ""),
        }
    models = idx.setdefault("models", {})
    for it in items:
        nm = it["name"]
        models[nm] = {k: v for k, v in it.items() if k != "name"}
    save_json(A.INDEX, idx)
    semantic_index.build_index(models, packs)


def ingest_all(limit=10, query=None, sources=None):
    """PHẦN X4 (`studio.py assets ingest all --limit <n>`): nạp hàng loạt từ các nguồn B0, build semantic index,
    và trả thống kê số model theo nguồn/giấy phép, số từ chối + lý do và tổng dung lượng."""
    src_list = list(sources) if sources else ["polyhaven", "smithsonian", "gso", "bodyparts3d", "mixamo"]
    if not sources and os.environ.get("SKETCHFAB_API_TOKEN"):
        src_list.append("sketchfab")
    per_source = {}
    by_license = {}
    all_rejected = []
    total_ingested = 0
    for src in src_list:
        try:
            res = ingest_mixamo_local(limit=limit) if src == "mixamo" else ingest_remote(src, query=query, limit=limit)
        except Exception as ex:  # noqa: BLE001
            res = {"source": src, "ingested": 0, "rejected": [{"name": src, "reason": str(ex)[:120]}], "items": []}
        per_source[src] = {"ingested": int(res.get("ingested") or 0), "rejected": len(res.get("rejected") or [])}
        total_ingested += per_source[src]["ingested"]
        for it in res.get("items") or []:
            lic = str(it.get("license") or "unknown")
            by_license[lic] = by_license.get(lic, 0) + 1
        for rj in res.get("rejected") or []:
            all_rejected.append({"source": src, **rj})

    idx = load_json(A.INDEX, {}) or {}
    models = idx.get("models") or {}
    packs = idx.get("packs") or {}
    semantic_index.build_index(models, packs)
    s = A.summary()
    return {
        "total_ingested": total_ingested,
        "per_source": per_source,
        "by_license": by_license,
        "rejected": all_rejected,
        "library_models": s.get("models", len(models)),
        "library_mb": round(float(s.get("bytes", 0)) / 1e6, 2),
    }


def _meshy_http(method, url, api_key, body=None, timeout=60):
    headers = {"Authorization": f"Bearer {api_key}", "User-Agent": "forward_studio/1.0"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def generate_3d_asset(
    prompt,
    slug,
    provider=None,
    budget_usd=None,
    cost_estimate_usd=0.25,
    flags=None,
    http_fn=None,
    download_fn=None,
    poll_interval_sec=3.0,
    timeout_sec=300.0,
):
    """PHẦN X3: Tạo model 3D mới khi kho không có (cờ asset_generate, mặc định false, trần ngân sách mặc định 0).
    Meshy API v2 chính thức:
      1. POST https://api.meshy.ai/openapi/v2/text-to-3d
      2. GET  https://api.meshy.ai/openapi/v2/tasks/{task_id} (poll có timeout)
      3. Tải GLB từ output.model_urls.glb → chuẩn hoá asset_norm → ghi license + cost_usd, chờ approve (B9).
    """
    ms = flags if isinstance(flags, dict) else (load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {})
    if not ms.get("asset_generate", False):
        return {"ok": False, "reason": "flag_asset_generate_disabled"}
    cfg = (A.index().get("generate") or {})
    prov = str(provider or cfg.get("provider") or "meshy").lower()
    if prov in set(cfg.get("rejected_providers") or ["hunyuan3d"]):
        return {"ok": False, "reason": f"provider_disallowed ({prov})"}
    cap = float(cfg.get("max_usd_per_video", 0.0) if budget_usd is None else budget_usd)
    if cap <= 0.0 or float(cost_estimate_usd) > cap:
        return {"ok": False, "reason": f"budget_exceeded (need ${cost_estimate_usd:.2f} > cap ${cap:.2f})"}
    if prov == "meshy":
        api_key = os.environ.get("MESHY_API_KEY", "").strip()
        if not api_key:
            return {"ok": False, "reason": "missing_MESHY_API_KEY"}
        paid = os.environ.get("MESHY_TIER", "free").lower() == "paid"
        out_lic = "Commercial-Owned" if paid else "CC-BY-4.0"
        call_http = http_fn or _meshy_http
        call_dl = download_fn or (lambda u: _http_bytes(u, timeout=180))
        create_url = "https://api.meshy.ai/openapi/v2/text-to-3d"
        payload = {"prompt": str(prompt), "ai_model": os.environ.get("MESHY_MODEL", "meshy-7.5"), "should_texture": True}
        try:
            created = call_http("POST", create_url, api_key, body=payload, timeout=60) or {}
        except Exception as ex:  # noqa: BLE001
            return {"ok": False, "reason": f"meshy_create_failed: {str(ex)[:140]}"}
        task_id = created.get("id") or created.get("result")
        if not task_id:
            return {"ok": False, "reason": "meshy_missing_task_id"}

        deadline = time.monotonic() + float(timeout_sec)
        poll_url = f"https://api.meshy.ai/openapi/v2/tasks/{urllib.parse.quote(str(task_id))}"
        task_data = None
        while time.monotonic() <= deadline:
            try:
                task_data = call_http("GET", poll_url, api_key, body=None, timeout=60) or {}
            except Exception as ex:  # noqa: BLE001
                return {"ok": False, "reason": f"meshy_poll_failed: {str(ex)[:140]}"}
            status = str(task_data.get("status") or "").upper()
            if status == "SUCCEEDED":
                break
            if status in ("FAILED", "EXPIRED", "CANCELED"):
                return {"ok": False, "reason": f"meshy_task_{status.lower()}"}
            if http_fn is None:
                time.sleep(max(0.1, float(poll_interval_sec)))
        else:
            return {"ok": False, "reason": f"meshy_timeout ({timeout_sec}s)"}

        model_urls = ((task_data or {}).get("output") or {}).get("model_urls") or (task_data or {}).get("model_urls") or {}
        glb_url = model_urls.get("glb")
        if not glb_url or not str(glb_url).startswith("https://"):
            return {"ok": False, "reason": "meshy_missing_https_glb_url"}

        name = "meshy-" + _safe_slug(slug)
        out_dir = os.path.join(A.LIB3D, "generated", name)
        os.makedirs(out_dir, exist_ok=True)
        raw_glb = os.path.join(out_dir, f"{name}.raw.glb")
        dst_glb = os.path.join(out_dir, f"{name}.glb")
        try:
            with open(raw_glb, "wb") as fh:
                fh.write(call_dl(glb_url))
            norm = asset_norm.normalize_to_glb(raw_glb, dst_glb, name=name)
        except Exception as ex:  # noqa: BLE001
            return {"ok": False, "reason": f"meshy_download_or_norm_failed: {str(ex)[:140]}"}
        finally:
            if os.path.exists(raw_glb):
                os.remove(raw_glb)
        if not norm.get("ok"):
            return {"ok": False, "reason": f"normalize_rejected: {norm.get('reject_reason')}"}

        entry = {
            "name": name,
            "pack": "meshy-generated",
            "file": A.rel(dst_glb),
            "url": glb_url,
            "license": out_lic,
            "look": "pbr",
            "group": "prop",
            "author": "Meshy AI (pending_approve)",
            "attribution": f"Generated via Meshy ({out_lic})",
            "cost_usd": float(cost_estimate_usd),
            "pending_approve": True,
            "dims": norm["dims"],
            "tris": norm["tris"],
            "bbox": norm["bbox"],
            "h": round(norm["dims"][1] if len(norm["dims"]) > 1 and norm["dims"][1] > 0 else 0.3, 3),
            "keywords": A.tokens(f"{slug} {prompt}"),
            "tags": ["meshy", "generated", "pending_approve"],
            "sha256": A.sha256_file(dst_glb),
        }
        _upsert_index(
            "meshy-generated",
            {"title": "Meshy Generated Assets", "license": out_lic, "look": "pbr", "attribution": f"Meshy ({out_lic})"},
            [entry],
        )
        return {
            "ok": True,
            "name": name,
            "file": dst_glb,
            "provider": "meshy",
            "license": out_lic,
            "output_license": out_lic,
            "cost_usd": float(cost_estimate_usd),
            "pending_approve": True,
            "task_id": task_id,
        }
    if prov == "trellis2":
        return {
            "ok": False,
            "reason": "local_gpu_24gb_required (xem scripts/trellis2_local.py)",
            "provider": "trellis2",
            "output_license": "MIT",
            "status": "pending_approve",
        }
    return {"ok": False, "reason": f"unknown_provider ({prov})"}
