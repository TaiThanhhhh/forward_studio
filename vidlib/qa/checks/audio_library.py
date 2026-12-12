"""Kiểm QA Mục 5.7 — tỉ lệ âm thanh thư viện thật vs tổng hợp và đối chiếu sổ quyền rights/ledger.json."""
import json
import os

from ...common import ROOT
from ..types import Check


def check_audio_library_share(sfx_used, ledger_path=None):
    """sfx_used: danh sách dict {cue, path, synthesized: bool}.
    - ĐỎ nếu có file thật (synthesized=False) mà không có dòng trong rights/ledger.json.
    - VÀNG nếu > 20% cue dùng âm tổng hợp.
    - XANH nếu ≤ 20% tổng hợp và mọi file thật đều có quyền trong ledger.
    """
    ledger_path = ledger_path or os.path.join(ROOT, "rights", "ledger.json")
    ledger_ids, ledger_paths = set(), set()
    if os.path.exists(ledger_path):
        with open(ledger_path, encoding="utf-8") as fh:
            data = json.load(fh)
        for a in data.get("assets") or []:
            if a.get("id"):
                ledger_ids.add(str(a["id"]))
            if a.get("path"):
                ledger_paths.add(str(a["path"]).replace("\\", "/"))

    items = list(sfx_used or [])
    if not items:
        return Check(
            id="audio_library_share",
            label_vi="tỉ lệ âm thanh thư viện",
            severity="green",
            value="0 cue",
            limit="≤ 20% tổng hợp",
            ok=True,
        )

    unlicensed = []
    synth_n = 0
    for it in items:
        if it.get("synthesized"):
            synth_n += 1
        else:
            cue = it.get("cue", "")
            rel = str(it.get("path") or "").replace("\\", "/")
            if f"sfx:{cue}" not in ledger_ids and rel not in ledger_paths:
                unlicensed.append(cue or rel)

    if unlicensed:
        return Check(
            id="audio_library_share",
            label_vi="tỉ lệ âm thanh thư viện",
            severity="red",
            value=f"thiếu sổ quyền rights/ledger.json: {', '.join(unlicensed[:5])}",
            limit="100% file thật có quyền",
            ok=False,
        )

    synth_pct = synth_n / len(items)
    if synth_pct > 0.20:
        return Check(
            id="audio_library_share",
            label_vi="tỉ lệ âm thanh thư viện",
            severity="yellow",
            value=f"{synth_n}/{len(items)} ({synth_pct * 100:.0f}%) dùng âm tổng hợp (> 20%)",
            limit="≤ 20% tổng hợp",
            ok=None,
        )

    return Check(
        id="audio_library_share",
        label_vi="tỉ lệ âm thanh thư viện",
        severity="green",
        value=f"{len(items) - synth_n}/{len(items)} dùng thư viện thật",
        limit="≤ 20% tổng hợp",
        ok=True,
    )
