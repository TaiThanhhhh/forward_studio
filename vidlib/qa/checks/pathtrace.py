"""PHẦN E7 — QA VÀNG `pathtrace_fallback`: shot hero đánh dấu path tracer đã phải rơi về render WebGL thường."""

from ..types import Check


def check_pathtrace_fallback(code_stats):
    """code_stats = {sid: {..., pathtrace_frames, pathtrace_fallback, pathtrace_reason}} (work/code_stats.json)."""
    rows = {sid: st for sid, st in (code_stats or {}).items() if isinstance(st, dict) and (
        "pathtrace_fallback" in st or "pathtrace_frames" in st)}
    fb = {sid: st.get("pathtrace_reason") or "?" for sid, st in rows.items() if st.get("pathtrace_fallback")}
    ok = not fb
    if not rows:
        val = "không có shot path tracer"
    elif ok:
        val = f"đạt ({sum(int(st.get('pathtrace_frames') or 0) for st in rows.values())} frame path tracer)"
    else:
        val = f"{len(fb)} shot rơi về render thường: " + ", ".join(f"{k} ({v})" for k, v in list(fb.items())[:4])
    return Check(
        id="pathtrace_fallback",
        label_vi="path tracer dự phòng",
        severity="green" if ok else "yellow",
        value=val,
        limit="shot hero path tracer render đủ mẫu trong pathtrace_timeout_sec",
        ok=ok,
        detail="; ".join(f"{k}: {v}" for k, v in fb.items()),
    )
