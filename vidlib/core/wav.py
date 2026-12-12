"""Ghi file WAV stereo 16-bit PCM từ mảng numpy float [-1, 1]."""
import os
import wave

import numpy as np


def write_wav(path, stereo, sr=48000):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    data = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as wv:
        wv.setnchannels(2)
        wv.setsampwidth(2)
        wv.setframerate(sr)
        wv.writeframes(data.tobytes())
    return path
