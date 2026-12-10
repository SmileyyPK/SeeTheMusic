import numpy as np
import soundfile as sf

from seethemusic.cli import main
from seethemusic.analysis import SR
from tests.conftest import clicks, tones


def song(path):
    signal = tones([220.0, 261.6, 329.6], 8) + clicks(96, 8, 0.4)
    sf.write(path, np.stack([signal] * 2, axis=1), SR)
    return path


def test_cli_writes_poster(tmp_path, capsys):
    path = song(tmp_path / "Wykonawca - Utwór.wav")
    out = tmp_path / "plakat.svg"
    assert main([str(path), "-o", str(out), "--format", "A4", "--styl", "papier"]) == 0
    assert out.exists() and "a-moll" in capsys.readouterr().out
    assert main([str(path)]) == 0
    assert (tmp_path / "Wykonawca - Utwór – plakat.png").exists()


def test_cli_reports_bad_file(tmp_path, capsys):
    (tmp_path / "zly.mp3").write_bytes(b"x")
    assert main([str(tmp_path / "zly.mp3")]) == 1
    assert "Błąd" in capsys.readouterr().err


def test_window(qapp, tmp_path):
    from seethemusic.analysis import analyze_file, read_tags
    from seethemusic.app import MainWindow
    path = song(tmp_path / "Utwór.wav")
    window = MainWindow()
    window.show()
    assert not window.save_buttons[0].isEnabled()
    window._analyzed(path, analyze_file(path), read_tags(path))
    assert window.stats["key"].text() == "a-moll" and window.save_buttons[0].isEnabled()
    assert window.preview.image is not None
    window._next_variant()
    window._set_style("neon")
    window._set_format("A2")
    assert window.variant == 1 and window.scene().width == 4961
    window.close()
