"""D-057 — chia card đồ hoạ cho nhiều việc chạy song song. Hệ điều hành giữ khoá: tiến trình tắt thì tự nhả.

Card có 3 chỗ: bản thật lấy chỗ 0–1, ảnh xem thử lấy chỗ 2; hết chỗ thì ảnh xem thử chạy bằng CPU (2 chỗ).
Đọc giọng cần cả card."""
import contextlib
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


@contextlib.contextmanager
def slot(kind):
    """kind: "render" | "still" | "all". Trả về biến môi trường cho Blender."""
    held, env = [], {}
    try:
        if kind == "all":
            held = [_wait([f"gpu{i}"]) for i in range(3)]
        elif kind == "render":
            held = [_wait(["gpu0", "gpu1"])]
        else:
            fh = _try("gpu2")
            if not fh:
                fh = _wait(["gpu2", "cpu0", "cpu1"])
                env = {} if fh.name.endswith("gpu2") else {"CLOSEUP_DEVICE": "CPU", "CLOSEUP_THREADS": "6"}
            held = [fh]
        yield env
    finally:
        for fh in held:
            fh.close()
