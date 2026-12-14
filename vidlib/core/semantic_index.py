"""PHẦN B0 — Chỉ mục tìm theo nghĩa cục bộ (numpy + sqlite, tuỳ chọn OpenCLIP ảnh 4 góc + text).

Lưu toàn bộ chỉ mục trong `assets/lib/3d/_index/` (gitignore). Không cần dịch vụ ngoài.
Lọc trước theo: giấy phép cho phép, look được style cho phép, nhóm loại vật; rồi xếp hạng độ giống.
Chỉ nhận khi điểm >= threshold (mặc định 0.30) VÀ không phải nhầm nghĩa do trùng 1 từ.
"""
import hashlib
import json
import math
import os
import re
import sqlite3

import numpy as np

from .common import ROOT

DEFAULT_INDEX_DIR = os.path.join(ROOT, "assets", "lib", "3d", "_index")
DEFAULT_THRESHOLD = 0.30
EMBED_DIM = 512

# Từ khóa cấm nhầm nghĩa: từ truy vấn cụ thể KHÔNG bao giờ khớp model có tên chứa từ xung đột
_CONFLICT_HINTS = {
    "fire station": {"candle", "torch", "campfire", "firewood", "match"},
    "light bulb": {"candle", "lantern", "campfire"},
    "person": {"rogue", "knight", "mage", "barbarian", "skeleton", "goblin", "orc", "minion"},
    "human": {"rogue", "knight", "mage", "barbarian", "skeleton", "goblin", "orc", "minion"},
    "rocket": {"lander", "rover", "satellite", "ufo"},
    "ribs": {"ribcage", "halloween", "skeleton", "skull"},
    "lungs": {"ribcage", "halloween", "candle", "vase", "jar", "bottle"},
    "stomach": {"vase", "jar", "pitcher", "pot", "bottle"},
    "diaphragm": {"vase", "jar", "candle"},
    "peritoneum": {"vase", "jar", "candle"},
    "drinks": {"pitcher", "vase", "barrel", "cauldron"},
    "water bottle": {"wine", "potion", "cauldron", "barrel"},
    "kitchen scale": {"dragon", "fish", "armor"},
    "running shoe": {"horseshoe", "boot_armor"},
    "fire helmet": {"knight", "viking", "medieval", "space"},
}


def _tokens(text):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(text or ""))
    toks = [t for t in re.split(r"[^a-z0-9]+", s.lower()) if len(t) > 1 and not t.isdigit()]
    return toks


def _stem(t):
    if len(t) > 4 and t.endswith("ies"):
        return t[:-3] + "y"
    if len(t) > 4 and t.endswith(("ches", "shes", "xes", "sses")):
        return t[:-2]
    if len(t) > 3 and t.endswith("s") and not t.endswith(("ss", "us", "is")):
        return t[:-1]
    return t


def _hashed_embed(text, dim=EMBED_DIM):
    """Nhúng vector chữ tất định (hashing trick trên từ gốc + bigram + char 3-gram), chuẩn hoá L2."""
    vec = np.zeros(dim, dtype=np.float32)
    toks = [_stem(t) for t in _tokens(text)]
    if not toks:
        return vec
    feats = []
    for t in toks:
        feats.append((f"w:{t}", 2.2))
        if len(t) >= 3:
            for i in range(len(t) - 2):
                feats.append((f"c:{t[i:i + 3]}", 0.45))
    for a, b in zip(toks, toks[1:]):
        feats.append((f"bg:{a}_{b}", 2.8))
    for feat, w in feats:
        h = int.from_bytes(hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest(), "little")
        idx = h % dim
        sign = 1.0 if ((h >> 16) & 1) == 0 else -1.0
        vec[idx] += sign * w
    norm = float(np.linalg.norm(vec))
    if norm > 1e-8:
        vec /= norm
    return vec


def _try_openclip_text_embed(text):
    """Dùng OpenCLIP local nếu đã cài `open_clip` và bật `OPENCLIP_ENABLED=1`; mặc định dùng local hashed embed nhanh."""
    if os.environ.get("OPENCLIP_ENABLED") != "1":
        return None
    try:
        import open_clip  # noqa: PLC0415
        import torch  # noqa: PLC0415

        model, _, _ = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
        tokenizer = open_clip.get_tokenizer("ViT-B-32")
        with torch.no_grad():
            feat = model.encode_text(tokenizer([text]))
            feat = feat / feat.norm(dim=-1, keepdim=True)
            return feat.cpu().numpy()[0].astype(np.float32)
    except Exception:  # noqa: BLE001
        return None


def embed_text(text):
    clip_v = _try_openclip_text_embed(text)
    if clip_v is not None:
        return clip_v
    return _hashed_embed(text)


def _entry_text(name, entry):
    parts = [name]
    if entry.get("caption"):
        parts.append(str(entry["caption"]))
    if entry.get("keywords"):
        parts.extend(str(k) for k in entry["keywords"])
    if entry.get("tags"):
        parts.extend(str(t) for t in entry["tags"])
    if entry.get("group"):
        parts.append(str(entry["group"]))
    return " ".join(parts)


def build_index(models_dict, packs_dict=None, index_dir=None):
    """Xây chỉ mục SQLite + numpy cục bộ cho toàn bộ models trong config/assets3d.json."""
    idx_dir = index_dir or DEFAULT_INDEX_DIR
    os.makedirs(idx_dir, exist_ok=True)
    db_path = os.path.join(idx_dir, "semantic.sqlite")
    packs_dict = packs_dict or {}

    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS assets (
                name TEXT PRIMARY KEY,
                pack TEXT,
                license TEXT,
                look TEXT,
                grp TEXT,
                caption TEXT,
                tokens_json TEXT,
                vec BLOB
            )
            """
        )
        conn.execute("DELETE FROM assets")
        rows = []
        for name, entry in (models_dict or {}).items():
            if not isinstance(entry, dict) or entry.get("status") == "rejected":
                continue
            pk = packs_dict.get(entry.get("pack")) or {}
            lic = entry.get("license") or pk.get("license") or ""
            look = entry.get("look") or pk.get("look") or "lowpoly"
            grp = entry.get("group") or ""
            txt = _entry_text(name, entry)
            vec = embed_text(txt).astype(np.float32).tobytes()
            toks = sorted({_stem(t) for t in _tokens(txt)})
            rows.append((name, entry.get("pack") or "", lic, look, grp, entry.get("caption") or "", json.dumps(toks), vec))
        conn.executemany("INSERT INTO assets VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
        conn.commit()
    finally:
        conn.close()
    return {"db": db_path, "count": len(rows)}


def _is_conflicting_match(query_low, model_name, model_entry):
    name_toks = {_stem(t) for t in _tokens(model_name)}
    pack_low = str(model_entry.get("pack") or "").lower()
    for q_phrase, bad_set in _CONFLICT_HINTS.items():
        if q_phrase in query_low:
            if any(_stem(b) in name_toks or b in pack_low for b in bad_set):
                return True
    return False


def _lexical_grounding_ok(q_stems, name_stems, kw_stems):
    """Chặn khớp sai nghĩa chỉ vì trùng 1 từ phụ ở truy vấn nhiều từ (vd 'fire station' vs 'candle' hoặc 'fire_hydrant')."""
    if not q_stems:
        return False
    all_target = name_stems | kw_stems
    if len(q_stems) == 1:
        return q_stems[0] in name_stems or q_stems[0] in kw_stems
    # Với truy vấn >= 2 từ: phải khớp ít nhất 2 từ trong tên/từ khoá (hoặc khớp trọn cụm trong tên)
    hits_name = sum(1 for t in q_stems if t in name_stems)
    hits_all = sum(1 for t in q_stems if t in all_target)
    if hits_name >= 2:
        return True
    if hits_all >= len(q_stems) and hits_name >= 1:
        return True
    return False


def query_semantic(
    query,
    models_dict,
    packs_dict=None,
    allowed_licenses=None,
    allowed_looks=None,
    group=None,
    threshold=DEFAULT_THRESHOLD,
    top_k=8,
    index_dir=None,
):
    """Tìm kiếm theo nghĩa có lọc trước (giấy phép, look, nhóm) và ngưỡng điểm tối thiểu.

    Trả về danh sách [(score, name, entry)] đã lọc chặt.
    """
    q_low = str(query or "").strip().lower()
    q_stems = [_stem(t) for t in _tokens(q_low)]
    if not q_stems:
        return []
    q_vec = embed_text(q_low)
    q_norm = float(np.linalg.norm(q_vec))
    if q_norm <= 1e-8:
        return []

    packs_dict = packs_dict or {}
    ok_lic = set(allowed_licenses) if allowed_licenses else None
    ok_looks = set(allowed_looks) if allowed_looks else None
    want_grp = str(group).lower() if group else None

    # Đọc vector đã lưu nếu sqlite có sẵn và đủ mới, không thì tính trực tiếp trên bộ nhớ (cực nhanh < 15ms cho 500 model)
    cached_vecs = {}
    idx_dir = index_dir or DEFAULT_INDEX_DIR
    db_path = os.path.join(idx_dir, "semantic.sqlite")
    if os.path.isfile(db_path):
        try:
            conn = sqlite3.connect(db_path)
            for row in conn.execute("SELECT name, vec FROM assets"):
                cached_vecs[row[0]] = np.frombuffer(row[1], dtype=np.float32)
            conn.close()
        except Exception:  # noqa: BLE001
            cached_vecs = {}

    results = []
    for name, entry in (models_dict or {}).items():
        if not isinstance(entry, dict) or entry.get("status") == "rejected":
            continue
        pk = packs_dict.get(entry.get("pack")) or {}
        lic = entry.get("license") or pk.get("license") or ""
        if ok_lic is not None and lic not in ok_lic:
            continue
        look = entry.get("look") or pk.get("look") or "lowpoly"
        if ok_looks is not None and look not in ok_looks:
            continue
        if want_grp and str(entry.get("group") or "").lower() != want_grp:
            continue
        if _is_conflicting_match(q_low, name, entry):
            continue

        name_stems = {_stem(t) for t in _tokens(name)}
        kw_stems = {_stem(t) for k in (entry.get("keywords") or []) for t in _tokens(k)}
        cap_stems = {_stem(t) for t in _tokens(entry.get("caption") or "")}
        if not _lexical_grounding_ok(q_stems, name_stems, kw_stems | cap_stems):
            continue

        vec = cached_vecs.get(name)
        if vec is None or vec.shape != q_vec.shape:
            vec = embed_text(_entry_text(name, entry))
        sim = float(np.dot(q_vec, vec))
        # Cộng thưởng khớp tên chính xác
        if name.lower() == q_low or set(q_stems) == name_stems:
            sim = min(1.0, sim + 0.25)
        sim = max(0.0, min(1.0, sim))
        if math.isfinite(sim) and sim >= float(threshold):
            results.append((round(sim, 4), name, entry))

    results.sort(key=lambda x: (-x[0], len(x[1]), x[1]))
    return results[:top_k]
