"""PHẦN U4 — kho phiên bản từng shot: work/shots/<SID>/v001.mkv, v002.mkv… + shot.json (hash, trạng thái, ghi chú).

Trạng thái: draft (mới dựng, chưa ai duyệt) | needs_fix (có lỗi ghi trong notes) | approved. Nội dung mới → quay về draft.
"""
import glob
import os
import re
import time

from ..common import CONFIG_DIR, load_json, save_json

STATUSES = ("draft", "needs_fix", "approved")


def cfg():
    return load_json(os.path.join(CONFIG_DIR, "shot_cache.json"), {}) or {}


def root(work):
    return os.path.join(work, "shots")


def shot_dir(work, sid):
    return os.path.join(root(work), sid)


def cuts_dir(work):
    return os.path.join(root(work), "_cuts")


def load(work, sid):
    d = load_json(os.path.join(shot_dir(work, sid), "shot.json"), {}) or {}
    return {"sid": sid, "status": "draft", "notes": [], "current": None, "versions": [], **d}


def save(work, rec):
    os.makedirs(shot_dir(work, rec["sid"]), exist_ok=True)
    save_json(os.path.join(shot_dir(work, rec["sid"]), "shot.json"), rec)


def all_shots(work):
    return {os.path.basename(os.path.dirname(p)): load(work, os.path.basename(os.path.dirname(p)))
            for p in sorted(glob.glob(os.path.join(root(work), "*", "shot.json")))}


def clip(work, sid, v):
    return os.path.join(shot_dir(work, sid), f"{v}.mkv")


def find(work, sid, h):
    """Phiên bản đã dựng có đúng hash này và còn đủ file → tên phiên bản, không thì None."""
    for ver in load(work, sid)["versions"]:
        p = clip(work, sid, ver["v"])
        if ver["hash"] == h and os.path.exists(p) and os.path.exists(p[:-4] + ".npz"):
            return ver["v"]
    return None


def next_version(work, sid):
    used = [int(m.group(1)) for v in load(work, sid)["versions"] if (m := re.match(r"v(\d+)$", v["v"]))]
    return f"v{max(used, default=0) + 1:03d}"


def _enter(rec, v, job):
    """Đổi sang phiên bản v. Duyệt đi theo nội dung: đã duyệt đúng job này (vd duyệt bản nháp) thì vẫn là approved."""
    if rec["current"] != v:
        rec["current"] = v
        if rec["status"] != "approved" or rec.get("approved_job") != job:
            rec["status"] = "draft"


def commit(work, sid, v, h, sec=None, compose_rev=None, job=None):
    """Ghi nhận bản vừa dựng là bản hiện tại, xoá bản cũ nhất khi quá `keep_versions`."""
    rec = load(work, sid)
    rec["versions"] = [x for x in rec["versions"] if x["v"] != v] + [
        {"v": v, "hash": h, "compose_rev": compose_rev, "sec": round(sec or 0.0, 2),
         "created": time.strftime("%Y-%m-%d %H:%M:%S")}]
    _enter(rec, v, job)
    keep = max(1, int(cfg().get("keep_versions", 5)))
    while len(rec["versions"]) > keep:
        old = next(x for x in rec["versions"] if x["v"] != rec["current"])
        rec["versions"].remove(old)
        for f in (clip(work, sid, old["v"]), clip(work, sid, old["v"])[:-4] + ".npz"):
            if os.path.exists(f):
                os.remove(f)
    save(work, rec)
    return rec


def use(work, sid, v, job=None):
    """Quay lại một phiên bản đã có (nội dung giống hệt lần trước → không dựng lại)."""
    rec = load(work, sid)
    if rec["current"] != v:
        _enter(rec, v, job)
        save(work, rec)
    return rec


def mark(work, sid, status=None, note=None, job=None):
    rec = load(work, sid)
    if status:
        if status not in STATUSES:
            raise ValueError(f"trạng thái '{status}' không có (dùng: {', '.join(STATUSES)})")
        rec["status"] = status
        if status == "approved":
            rec["approved_job"] = job
    if note:
        rec["notes"].append({"at": time.strftime("%Y-%m-%d %H:%M"), "v": rec["current"], "text": str(note)})
    save(work, rec)
    return rec


def unapproved(work, sids):
    """Shot có bản nháp nhưng chưa được duyệt, hoặc đang ghi lỗi (U6: bản cuối chỉ làm shot đã duyệt)."""
    out = []
    for sid in sids:
        rec = load(work, sid)
        if rec["status"] == "needs_fix" or (rec["status"] == "draft" and os.path.exists(
                os.path.join(shot_dir(work, sid), "draft.mp4"))):
            out.append(sid)
    return out


# ------------------------------------------------------------------------------------------------ U3 --keep-others
def pins(work):
    """{sid: {engine_rev, compose_rev}} — shot đã duyệt giữ bản dựng bằng mã cũ."""
    return {sid: r["pinned"] for sid, r in all_shots(work).items() if r.get("pinned")}


def pin(work, sid, engine_rev, compose_rev):
    rec = load(work, sid)
    rec["pinned"] = {"engine_rev": engine_rev, "compose_rev": compose_rev, "at": time.strftime("%Y-%m-%d %H:%M")}
    save(work, rec)


def unpin(work, sid):
    rec = load(work, sid)
    if rec.pop("pinned", None):
        save(work, rec)
        return True
    return False
