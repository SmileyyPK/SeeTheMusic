"""Punkt startowy wersji do pobrania (PyInstaller)."""
import os
import sys

if os.environ.get("SMOKE_TEST"):  # CI: czy spakowana aplikacja ma moduły, czcionki i czyta dźwięk
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    import io

    import numpy as np
    import soundfile as sf
    from PySide6.QtWidgets import QApplication

    import certifi

    from seethemusic import __version__, theme, updates  # noqa: F401
    from seethemusic.analysis import SR, analyze_signal
    from seethemusic.poster import build, render_image

    if not os.path.exists(certifi.where()):
        sys.exit("Brak certyfikatów certifi (sprawdzanie aktualizacji)")
    t = np.arange(SR * 6) / SR
    signal = (np.sin(2 * np.pi * 261.6 * t) + np.sin(2 * np.pi * 329.6 * t)).astype(np.float32) * 0.3
    buffer = io.BytesIO()
    sf.write(buffer, signal, SR, format="MP3")  # libsndfile z obsługą MP3 jest w paczce
    buffer.seek(0)
    decoded, _ = sf.read(buffer, dtype="float32")
    analysis = analyze_signal(decoded, "0123456789abcdef")
    image = render_image(build(analysis, "Test", "See The Music", 600, 848), scale=0.5)
    app = QApplication([])
    theme.apply(app)
    if theme.FONT_SANS != "Space Grotesk":
        sys.exit("Brak czcionek strony")
    print("See The Music", __version__, analysis.key_name, image.size, "OK")
    sys.exit(0)

from seethemusic.__main__ import main  # noqa: E402

sys.exit(main())
