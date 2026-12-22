"""PHẦN U4 (cờ `shot_cache`) — nhớ kết quả soi chữ trên hình của từng shot (work/code/<SID>/audit.npz).

QA chạy lại chỉ cho shot bẩn: job (kèm `engine_rev`) và các khung cần soi không đổi thì dùng lại, không mở trình duyệt.
"""
import json
import os

import numpy as np
from PIL import Image

from ..common import load_json
from . import shotdeps

FORMAT = 1


def _key(job, frames):
    from .coderender import job_hash  # noqa: PLC0415
    return json.dumps([FORMAT, job_hash(job), [int(f) for f in frames]])


def text_audit(job_path, frames, fn):
    """`fn(job_path, frames)` có nhớ. Job không mang `engine_rev` (cờ tắt) → luôn soi lại."""
    job = load_json(job_path)
    if not shotdeps.enabled() or not job.get("engine_rev"):
        return fn(job_path, frames)
    path, key = os.path.join(os.path.dirname(job_path), "audit.npz"), _key(job, frames)
    if os.path.exists(path):
        with np.load(path, allow_pickle=False) as z:
            meta = json.loads(z["meta"].tobytes().decode())
            if meta["key"] == key:
                img = {k: Image.fromarray(z[k]) for k in z.files if k != "meta"}
                return {**meta["rest"], "crops": [(f, t, img[f"c{i}"], img.get(f"t{i}"))
                                                  for i, (f, t) in enumerate(meta["crops"])]}
    res = fn(job_path, frames)
    arrays = {}
    for i, (_f, _t, im, tex) in enumerate(res["crops"]):
        arrays[f"c{i}"] = np.asarray(im)
        if tex is not None:
            arrays[f"t{i}"] = np.asarray(tex)
    meta = {"key": key, "crops": [[int(f), t] for f, t, _, _ in res["crops"]],
            "rest": {k: v for k, v in res.items() if k != "crops"}}
    np.savez_compressed(path, meta=np.frombuffer(json.dumps(meta, ensure_ascii=False).encode(), np.uint8), **arrays)
    return res
