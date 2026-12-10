import os
import sys

import numpy as np
import pytest

if sys.platform != "darwin":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # CI: okna bez ekranu

from seethemusic.analysis import SR


def tones(freqs, seconds=20, amplitude=0.5):
    t = np.arange(int(SR * seconds)) / SR
    return (sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs) * amplitude).astype(np.float32)


def clicks(bpm, seconds=20, amplitude=0.8, seed=0):
    rng = np.random.default_rng(seed)
    signal = np.zeros(int(SR * seconds), dtype=np.float32)
    step = int(SR * 60 / bpm)
    for i in range(0, len(signal) - 300, step):
        signal[i:i + 300] += (np.exp(-np.arange(300) / 40) * rng.standard_normal(300) * amplitude).astype(np.float32)
    return signal


@pytest.fixture(scope="session")
def qapp():
    from PySide6.QtWidgets import QApplication

    from seethemusic import theme
    app = QApplication.instance() or QApplication([])
    theme.apply(app)
    return app
