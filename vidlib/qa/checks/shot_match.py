"""PHẦN F1 (cờ `shot_match`) — kiểm hình khớp lời TỪNG shot.

Mỗi shot lấy 3 khung (đầu/giữa/cuối, bỏ dải phụ đề Zone C 66–82% chiều cao) rồi chấm:
  (a) caption của các id manifest mà shot dùng, (b) danh từ trong câu đọc của shot,
  (c) danh sách "không được thấy" theo shell của nơi chốn (config/shot_match_rules.json).

Hai đường chấm:
  - OpenCLIP cục bộ (B0, bật bằng OPENCLIP_ENABLED=1 và có cài open_clip): độ giống ảnh ↔ chữ thật.
  - Dự phòng tất định khi không có OpenCLIP: độ trùng nghĩa (nhúng chữ của B0) giữa lời + caption và thứ shot khai báo;
    phần "thấy được" do bộ dò thị giác đảm nhận (lưới ô cửa sổ vàng trên nền tối trong cảnh trong cơ thể).
Điểm < ngưỡng → VÀNG; riêng shot hook → ĐỎ; khớp mạnh thứ cấm → ĐỎ (ok=False, id nằm trong danh sách chặn).
"""
import json
import os
import subprocess

import numpy as np

from ...core.common import ROOT
from ...core.semantic_index import DEFAULT_THRESHOLD, _hashed_embed, _stem, _tokens
from ..types import Check

LABEL = "hình khớp lời từng shot (shot_match)"
_CFG = {}


def load_rules():
    if not _CFG:
        with open(os.path.join(ROOT, "config", "shot_match_rules.json"), encoding="utf-8") as fh:
            _CFG.update(json.load(fh))
    return _CFG


def min_score(rules=None):
    rules = rules or load_rules()
    if rules.get("min_score") is not None:
        return float(rules["min_score"])
    try:
        with open(os.path.join(ROOT, "config", "assets3d.json"), encoding="utf-8") as fh:
            return float(((json.load(fh).get("semantic") or {}).get("threshold")) or DEFAULT_THRESHOLD)
    except (OSError, ValueError):
        return DEFAULT_THRESHOLD


# ------------------------------------------------------------------ shell & chữ mong đợi
def _params(shot):
    return ((shot or {}).get("code") or {}).get("params") or {}


def _props(shot):
    return [p for p in (_params(shot).get("props") or []) if isinstance(p, dict)]


def shot_shell(shot, manifest=None, rules=None):
    """Shell nơi chốn của shot: params.shell → location manifest → suy từ prop cơ quan / inside_view."""
    rules = rules or load_rules()
    prm = _params(shot)
    if prm.get("shell"):
        return str(prm["shell"]).lower()
    loc = shot.get("location") or prm.get("location")
    if loc and isinstance(manifest, dict):
        lid = str(loc).split(":", 1)[-1]
        for lc in manifest.get("locations") or []:
            if lc.get("id") == lid and lc.get("shell"):
                return str(lc["shell"]).lower()
    hints = rules.get("shell_hints") or {}
    organ = set(hints.get("inside_body_prop_types") or [])
    if any(str(p.get("type") or "").lower() in organ or str(p.get("organ") or "").lower() in organ for p in _props(shot)):
        return "inside_body"
    if any(prm.get(k) for k in hints.get("inside_body_params") or []):
        return "inside_body"
    return None


def vo_nouns(text, rules=None):
    rules = rules or load_rules()
    stop = set(rules.get("stopwords") or [])
    out = []
    for t in _tokens(text):
        if t in stop or len(t) < 3:
            continue
        if t not in out:
            out.append(t)
    return out


def manifest_captions(shot, manifest):
    """Caption của các id manifest shot dùng (char/obj/loc)."""
    if not isinstance(manifest, dict):
        return []
    refs = {str(p.get("manifest_ref") or p.get("ref") or "") for p in _props(shot)}
    loc = shot.get("location") or _params(shot).get("location")
    if loc:
        refs.add(loc if str(loc).startswith("loc:") else f"loc:{loc}")
    caps = []
    for ch in manifest.get("characters") or []:
        if f"char:{ch.get('id')}" in refs:
            caps.append(" ".join(str(x) for x in (ch.get("role"), ch.get("species"), ch.get("signature_mark")) if x))
    for ob in manifest.get("objects") or []:
        if f"obj:{ob.get('id')}" in refs:
            caps.append(str(ob.get("caption") or ob.get("shape_desc") or ob.get("id")))
    for lc in manifest.get("locations") or []:
        if f"loc:{lc.get('id')}" in refs:
            caps.append(" ".join(str(x) for x in (lc.get("preset"), lc.get("shell"), lc.get("id")) if x))
    return caps


def declared_text(shot, actors=False):
    """Thứ shot khai báo sẽ hiện: loại prop, id, recipe, nhãn/thẻ chữ, nơi chốn. actors=True (story_film): cả diễn viên
    của cảnh 2D html (id + icon "rig:casual:tickle_self" → "casual tickle self") và phông — cảnh 2D không có `props`
    nên trước đây hook "Why can't you tickle yourself?" chấm 0 dù hình đúng là người tự cù."""
    prm = _params(shot)
    bits = [str(prm.get("set") or ""), str(prm.get("location") or ""), str(prm.get("scene") or "")]
    if actors:
        bd = prm.get("backdrop")
        bits.append(str((bd or {}).get("kind") if isinstance(bd, dict) else (bd or "")))
        for k in ("headline", "title", "label", "text", "em", "tag", "shell_icon", "core_icon",
                  "callout_label", "icon", "sub", "result"):
            v = prm.get(k)
            if isinstance(v, str):
                bits.append(v.replace("rig:", "").replace(":", " "))
        for side in ("left", "right"):
            s = prm.get(side)
            if isinstance(s, dict):
                for sk in ("icon", "label", "text"):
                    if isinstance(s.get(sk), str):
                        bits.append(s[sk].replace("rig:", "").replace(":", " "))
        for st in prm.get("steps") or []:
            if isinstance(st, dict):
                for sk in ("icon", "label", "text"):
                    if isinstance(st.get(sk), str):
                        bits.append(st[sk].replace("rig:", "").replace(":", " "))
        for ev in prm.get("evidence") or []:
            if isinstance(ev, dict):
                bits.append(f"{ev.get('k', '')} {ev.get('v', '')}")
        for a in prm.get("actors") or []:
            if isinstance(a, dict):
                bits.append(str(a.get("id") or ""))
                if isinstance(a.get("icon"), str):
                    bits.append(a["icon"].replace("rig:", "").replace(":", " "))
    for p in _props(shot):
        for k in ("type", "id", "organ", "recipe_name", "text", "label", "title", "caption", "species", "role"):
            v = p.get(k)
            if isinstance(v, str):
                bits.append(v)
        rc = p.get("recipe")
        if isinstance(rc, dict):
            bits.extend(str(pt.get("name") or "") for pt in rc.get("parts") or [] if isinstance(pt, dict))
    for lb in (prm.get("labels") or []) + (prm.get("overlay2d") or []):    # overlay2d: nhãn chữ thật trên hình
        if isinstance(lb, dict):
            bits.append(str(lb.get("text") or ""))
    return " ".join(b for b in bits if b).replace("_", " ")


def _expand(words, rules):
    syn = rules.get("synonyms") or {}
    out = list(words)
    for w in words:
        for s in syn.get(w) or syn.get(_stem(w)) or []:
            out.append(s)
    return out


def fallback_score(shot, manifest=None, rules=None, actors=False):
    """Điểm tất định 0..1: danh từ (kèm đồng nghĩa) so với khai báo + caption manifest; trung bình 2 điểm cao nhất."""
    rules = rules or load_rules()
    nouns = vo_nouns(shot.get("vo") or shot.get("text") or "", rules)
    target = declared_text(shot, actors) + " " + " ".join(manifest_captions(shot, manifest))
    if not nouns:
        return 1.0, []
    tv = _hashed_embed(target)
    tstems = {_stem(t) for t in _tokens(target)}
    scored = []
    for n in nouns:
        cand = _expand([n], rules)
        if any(_stem(c) in tstems for c in cand):
            scored.append((1.0, n))
            continue
        best = max(float(np.dot(_hashed_embed(c), tv)) for c in cand)
        scored.append((max(0.0, best), n))
    scored.sort(reverse=True)
    top = [s for s, _n in scored[:2]]
    return round(sum(top) / len(top), 3), [n for _s, n in scored[:3]]


# ------------------------------------------------------------------ khung hình
def crop_zone_c(img, rules=None):
    """Bôi đen dải phụ đề Zone C (66–82% chiều cao) để chữ phụ đề không làm lệch điểm."""
    rules = rules or load_rules()
    a = np.asarray(img.convert("RGB")).copy()
    h = a.shape[0]
    z0, z1 = rules.get("zone_c") or [0.66, 0.82]
    a[int(h * z0):int(h * z1)] = 0
    from PIL import Image  # noqa: PLC0415
    return Image.fromarray(a)


def frames_from_video(video, segments, out_dir, fps=30, rules=None):
    """Rút 3 khung mỗi shot từ video theo timeline (segments có sid/start_f/n) → {sid: [đường dẫn jpg]}."""
    rules = rules or load_rules()
    w, h = rules.get("sample_size") or [270, 480]
    os.makedirs(out_dir, exist_ok=True)
    out = {}
    for seg in segments or []:
        sid = seg.get("sid")
        if not sid or sid == "OUTRO":
            continue
        paths = []
        for k, u in enumerate(rules.get("frames_per_shot") or [0.15, 0.5, 0.85]):
            t = (float(seg.get("start_f", 0)) + u * float(seg.get("n", 1))) / float(fps)
            p = os.path.join(out_dir, f"{sid}_{k}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                            "-vf", f"scale={w}:{h}", p], check=False)
            if os.path.exists(p):
                paths.append(p)
        out[sid] = paths
    return out


def window_grid(img, spec=None):
    """Bộ dò lưới ô cửa sổ vàng: trả (số thanh, số hàng đủ thanh). Khung nên ở cỡ 270×480 (ngưỡng tương đối)."""
    from scipy import ndimage  # noqa: PLC0415
    spec = spec or (load_rules().get("visual_detectors") or {}).get("window_grid") or {}
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    H, W = a.shape[:2]
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    rmin, gmin = spec.get("rgb_min", [0.6, 0.5])
    m = ((R > rmin) & (G > gmin) & (B < spec.get("b_max", 0.8)) & (R - B > spec.get("r_minus_b_min", 0.12))
         & (np.abs(R - G) < spec.get("rg_diff_max", 0.3)))
    lab, n = ndimage.label(m)
    if not n:
        return 0, 0
    objs = ndimage.find_objects(lab)
    areas = ndimage.sum(m, lab, range(1, n + 1))
    a0, a1 = spec.get("area_share", [1.5e-5, 2e-3])
    bars = []
    for i, sl in enumerate(objs):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        share = areas[i] / (H * W)
        solid = areas[i] / (h * w)
        if not (a0 <= share <= a1 and h >= spec.get("aspect_min", 1.3) * w and solid >= spec.get("solidity_min", 0.55)):
            continue
        if h < spec.get("bar_h_min", 0.013) * H or w < spec.get("bar_w_min", 0.0075) * W:
            continue
        c = a[sl][lab[sl] == i + 1].mean(0)
        r0 = max(c[0], 1e-3)
        if c[1] / r0 < spec.get("g_over_r_min", 0.88) or c[2] / r0 > spec.get("b_over_r_max", 0.82):
            continue
        bars.append((sl[0].start, h))
    if len(bars) < 3:
        return len(bars), 0
    tol = max(2.0, float(np.median([b[1] for b in bars])) * 0.6)
    ys = sorted(b[0] for b in bars)
    rows, cur = [], [ys[0]]
    for y in ys[1:]:
        if y - cur[-1] <= tol:
            cur.append(y)
        else:
            rows.append(cur)
            cur = [y]
    rows.append(cur)
    return len(bars), sum(1 for r in rows if len(r) >= spec.get("row_min_bars", 3))


def window_grid_hit(img, spec=None):
    spec = spec or (load_rules().get("visual_detectors") or {}).get("window_grid") or {}
    nb, nr = window_grid(img, spec)
    return nb >= spec.get("min_bars", 12) and nr >= spec.get("min_rows", 2), nb, nr


# ------------------------------------------------------------------ OpenCLIP (tuỳ chọn)
_CLIP = {}


def _openclip():
    """(model, preprocess, tokenizer) nếu OpenCLIP cục bộ dùng được, ngược lại None. Dùng cùng công tắc với B0."""
    if os.environ.get("OPENCLIP_ENABLED") != "1":
        return None
    if "m" not in _CLIP:
        try:
            import open_clip  # noqa: PLC0415
            model, _, prep = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
            _CLIP["m"] = (model.eval(), prep, open_clip.get_tokenizer("ViT-B-32"))
        except Exception:  # noqa: BLE001
            _CLIP["m"] = None
    return _CLIP["m"]


def clip_scores(images, texts):
    """Ma trận độ giống [ảnh × chữ] bằng OpenCLIP; None nếu không có."""
    m = _openclip()
    if not m or not images or not texts:
        return None
    import torch  # noqa: PLC0415
    model, prep, tok = m
    with torch.no_grad():
        iv = model.encode_image(torch.stack([prep(im.convert("RGB")) for im in images]))
        tv = model.encode_text(tok(list(texts)))
        iv = iv / iv.norm(dim=-1, keepdim=True)
        tv = tv / tv.norm(dim=-1, keepdim=True)
        return (iv @ tv.T).cpu().numpy()


# ------------------------------------------------------------------ kiểm chính
def _is_hook(i, shot, rules):
    return i == 0 or str(shot.get("beat") or "").lower() in set(rules.get("hook_beats") or ["hook"])


def score_shots(csb, frames_by_shot, manifest=None, rules=None, scorer=None):
    """Bảng điểm từng shot. `scorer(images, texts)` thay OpenCLIP khi test; None → tự chọn OpenCLIP hoặc dự phòng."""
    from PIL import Image  # noqa: PLC0415
    rules = rules or load_rules()
    scorer = scorer or clip_scores
    thr_clip = min_score(rules)
    thr_fb = float((rules.get("fallback") or {}).get("min_score", 0.12))
    forb_thr = float(rules.get("forbidden_threshold", 0.27))
    margin = float(rules.get("forbidden_margin", 0.02))
    det = (rules.get("visual_detectors") or {}).get("window_grid") or {}
    rows = []
    for i, sh in enumerate((csb or {}).get("shots") or []):
        sid = sh.get("id")
        paths = (frames_by_shot or {}).get(sid) or []
        if not paths:
            continue
        ims = [crop_zone_c(Image.open(p), rules) for p in paths]
        shell = shot_shell(sh, manifest, rules)
        forbidden = list((rules.get("forbidden_by_shell") or {}).get(shell or "", []))
        expected = vo_nouns(sh.get("vo") or "", rules) + manifest_captions(sh, manifest)
        row = {"sid": sid, "hook": _is_hook(i, sh, rules), "shell": shell, "frames": paths, "hits": []}
        sims = scorer(ims, expected + forbidden) if expected else None
        if sims is not None:
            ne = len(expected)
            per_frame = sims[:, :ne].max(axis=1)
            row.update(backend="openclip", score=round(float(per_frame.mean()), 3), threshold=thr_clip,
                       worst=paths[int(per_frame.argmin())])
            if forbidden:
                fb = sims[:, ne:]
                k = np.unravel_index(int(fb.argmax()), fb.shape)
                fval = float(fb[k])
                if fval >= forb_thr and fval >= float(per_frame[k[0]]) + margin:
                    row["hits"].append({"what": forbidden[k[1]], "score": round(fval, 3), "frame": paths[k[0]]})
        else:
            sc, top = fallback_score(sh, manifest, rules, actors=bool((csb or {}).get("story_film")))
            row.update(backend="khai báo + bộ dò hình", score=sc, threshold=thr_fb, matched=top,
                       worst=paths[len(paths) // 2])
        if shell and shell in set(det.get("shells") or []):
            for p, im in zip(paths, ims):
                hit, nb, nr = window_grid_hit(im, det)
                if hit:
                    row["hits"].append({"what": det.get("label", "yellow window grid"), "bars": nb, "rows": nr, "frame": p})
                    row["worst"] = p
                    break
        low = row["score"] < row["threshold"]
        row["level"] = "red" if (row["hits"] or (low and row["hook"])) else ("yellow" if low else "green")
        rows.append(row)
    return rows


def check_shot_match(csb, frames_by_shot, manifest=None, work_dir=None, rules=None, scorer=None):
    """QA `shot_match`: ĐỎ (ok=False) khi hook lệch lời hoặc thấy thứ cấm; VÀNG (ok=None) khi shot khác lệch lời."""
    rules = rules or load_rules()
    rows = score_shots(csb, frames_by_shot, manifest, rules, scorer)
    if work_dir:
        os.makedirs(work_dir, exist_ok=True)
        with open(os.path.join(work_dir, "shot_match.json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"rows": rows}, fh, ensure_ascii=False, indent=1)
    reds = [r for r in rows if r["level"] == "red"]
    yel = [r for r in rows if r["level"] == "yellow"]

    def _why(r):
        if r["hits"]:
            h0 = r["hits"][0]
            return f"{r['sid']} thấy '{h0['what']}' trong cảnh {r['shell']} ({os.path.basename(h0['frame'])})"
        return f"{r['sid']} hook lệch lời {r['score']:.2f} < {r['threshold']:.2f}"

    if reds:
        val = "; ".join(_why(r) for r in reds[:3])
        ok = False
    elif yel:
        val = f"{len(yel)} shot lệch lời: " + ", ".join(f"{r['sid']} {r['score']:.2f}" for r in yel[:5])
        ok = None
    else:
        val = f"đạt ({len(rows)} shot)"
        ok = True
    backend = rows[0]["backend"] if rows else "—"
    detail = " | ".join(f"{r['sid']}:{r['score']:.2f}{'!' if r['hits'] else ''} tệ nhất {os.path.basename(r['worst'])}"
                        for r in rows)
    return Check(id="shot_match", label_vi=LABEL, severity="green" if ok else ("red" if ok is False else "yellow"),
                 value=val, limit=f"điểm ≥ ngưỡng ({backend}); hook & thứ cấm theo shell → ĐỎ", detail=detail, ok=ok)


def report_md(rows):
    """Bảng markdown điểm từng shot + khung tệ nhất (cho qa/report.md)."""
    out = ["| shot | shell | điểm | ngưỡng | mức | thứ cấm thấy | khung tệ nhất |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        hit = ", ".join(h["what"] for h in r["hits"]) or "—"
        out.append(f"| {r['sid']}{' (hook)' if r['hook'] else ''} | {r['shell'] or '—'} | {r['score']:.2f} | "
                   f"{r['threshold']:.2f} | {r['level']} | {hit} | {r['worst']} |")
    return "\n".join(out)


def enabled(csb, ms_cfg):
    return bool(
        (csb or {}).get("shot_match")
        or (ms_cfg or {}).get("shot_match")
        or (csb or {}).get("line_illustration")
        or (ms_cfg or {}).get("line_illustration")
    )

