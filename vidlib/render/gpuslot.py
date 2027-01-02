"""D-057 — chia card đồ hoạ cho nhiều việc chạy song song. Hệ điều hành giữ khoá: tiến trình tắt thì tự nhả.

Bản thật có 2 chỗ (0 và 3), ảnh xem thử có 2 chỗ (1 và 2), thêm chỗ 4 khi không có bản thật; hết chỗ thì xếp hàng.
Đo 30/12/2026: một tiến trình để card rảnh hai phần ba, hai tiến trình nhanh gần gấp đôi, ba thì chậm lại.
Đọc giọng cần cả card và khoảng 11 GB RAM, nên giữ hết các chỗ. Việc nào cũng chờ đủ RAM mới bắt đầu."""
import contextlib
import ctypes
import msvcrt
import os
import subprocess
import time

from ..common import ROOT

HOME = os.path.join(ROOT, "qa", "_fit", "_slots")
# D-060, đo lại 02/01/2027: một Blender ở chất lượng thật đã dùng 95 % card, cái thứ ba chỉ làm chậm cả lượt
RENDER_SLOTS = ("gpu0", "gpu3")
ALL_SLOTS = ("gpu0", "gpu1", "gpu2", "gpu3", "gpu4", "cpu1")
_VRAM_CACHE = [0.0, 8.0]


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
        for n in names() if callable(names) else names:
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


def free_vram():
    """VRAM còn trống trên GPU (GiB), cache 2 giây; không có nvidia-smi thì coi là dư để không chặn test."""
    now = time.monotonic()
    if now - _VRAM_CACHE[0] < 2.0:
        return _VRAM_CACHE[1]
    val = 8.0
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        if r.returncode == 0 and r.stdout.strip():
            val = float(r.stdout.strip().splitlines()[0]) / 1024.0
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    _VRAM_CACHE[0], _VRAM_CACHE[1] = now, val
    return val


NEED = {"still": 6.0, "render": 7.0, "all": 10.0}
NEED_VRAM = {"still": 0.9, "render": 1.2, "all": 5.5}
BESIDE = 8.0        # ảnh thử đi cạnh bản thật: mỗi Blender còn phình thêm 2–3 GB sau khi mở


def final_on():
    """Có bản thật đang giữ chỗ vẽ không."""
    for name in RENDER_SLOTS:
        fh = _try(name)
        if fh is None:
            return True
        fh.close()
    return False


def still_names():
    """Chỗ cho ảnh thử: hai chỗ trên card, thêm chỗ thứ ba khi không có bản thật. Nhiều hơn thì CPU nóng 94 °C, tự hạ xung.
    Không tràn sang CPU: 31/12/2026 lượt nháp vẽ bằng CPU chiếm hết nhân, card nằm chờ 0 %. `FILM_CPU=1` mở lại nếu cần."""
    return ["gpu2", "gpu1", *([] if final_on() else ["gpu4"]), *(["cpu0", "cpu1"] if os.environ.get("FILM_CPU") else [])]


def jobs(most, each=2.2, keep=6.0):
    """Số Blender đo dáng nên mở cùng lúc theo RAM đang trống; `FILM_JOBS` ép số khác."""
    if os.environ.get("FILM_JOBS"):
        return max(1, int(os.environ["FILM_JOBS"]))
    return max(1, min(most, int((free_ram() - keep) / each)))


def room(kind, limit=900, every=2.0):
    """Chờ đủ RAM và VRAM trống, tối đa `limit` giây rồi vẫn chạy (thà chậm còn hơn kẹt mãi)."""
    end = time.monotonic() + limit
    need = BESIDE if kind == "still" and final_on() else NEED[kind]
    need_v = NEED_VRAM[kind]
    while (free_ram() < need or free_vram() < need_v) and time.monotonic() < end:
        time.sleep(every)


@contextlib.contextmanager
def turn(name):
    """Việc đo bằng CPU (touch, aim) mỗi loại một lượt: nhiều phim làm song song thì xếp hàng, khỏi tràn RAM và nóng CPU."""
    fh = _wait([name])
    try:
        yield
    finally:
        fh.close()


@contextlib.contextmanager
def slot(kind):
    """kind: "render" | "still" | "all". Trả về biến môi trường cho Blender."""
    held, env = [], {}
    try:
        if kind == "all":
            held = [_wait([s]) for s in ALL_SLOTS]
        elif kind == "render":
            held = [_wait(RENDER_SLOTS)]
        else:
            fh = _wait(still_names)
            env = {} if "gpu" in os.path.basename(fh.name) else {"CLOSEUP_DEVICE": "CPU", "CLOSEUP_THREADS": "6"}
            held = [fh]
        room(kind)
        yield env
    finally:
        for fh in held:
            fh.close()
