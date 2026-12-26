"""D-057 — chia card đồ hoạ cho nhiều việc chạy song song. Hệ điều hành giữ khoá: tiến trình tắt thì tự nhả.

Card có 3 chỗ: bản thật lấy chỗ 0–1, ảnh xem thử lấy chỗ 2; hết chỗ thì ảnh xem thử chạy bằng CPU (2 chỗ).
Đọc giọng cần cả card và khoảng 11 GB RAM, nên lúc đó chỉ còn một chỗ CPU. Việc nào cũng chờ đủ RAM mới bắt đầu."""
import contextlib
import ctypes
import msvcrt
import os
import time

from ..common import ROOT

HOME = os.path.join(ROOT, "qa", "_fit", "_slots")


def _try(name):
    os.makedirs(HOME, exist_ok=True)
    fh = open(os.path.join(HOME, name), "a+b")  # noqa: SIM115 — giữ mở suốt thời gian giữ chỗ
    try:
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        return fh
    except OSError:
        fh.close()
        return None


def _wait(names, every=1.0):
    while True:
        for n in names:
            fh = _try(n)
            if fh:
                return fh
        time.sleep(every)


class _Memory(ctypes.Structure):
    _fields_ = [
        ("size", ctypes.c_ulong),
        ("load", ctypes.c_ulong),
        *((k, ctypes.c_ulonglong) for k in ("total", "free", "page", "pagefree", "virt", "virtfree", "ext")),
    ]


def free_ram():
    """RAM còn trống, tính bằng GB."""
    m = _Memory()
    m.size = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.free / 2**30


NEED = {"still": 6.0, "render": 7.0, "all": 10.0}


def _room(kind, limit=900, every=2.0):
    """Chờ đủ RAM, tối đa `limit` giây rồi vẫn chạy (thà chậm còn hơn kẹt mãi)."""
    end = time.monotonic() + limit
    while free_ram() < NEED[kind] and time.monotonic() < end:
        time.sleep(every)


@contextlib.contextmanager
def slot(kind):
    """kind: "render" | "still" | "all". Trả về biến môi trường cho Blender."""
    held, env = [], {}
    try:
        if kind == "all":
            held = [_wait([s]) for s in ("gpu0", "gpu1", "gpu2", "cpu1")]
        elif kind == "render":
            held = [_wait(["gpu0", "gpu1"])]
        else:
            fh = _try("gpu2")
            if not fh:
                fh = _wait(["gpu2", "cpu0", "cpu1"])
                env = {} if fh.name.endswith("gpu2") else {"CLOSEUP_DEVICE": "CPU", "CLOSEUP_THREADS": "6"}
            held = [fh]
        _room(kind)
        yield env
    finally:
        for fh in held:
            fh.close()
