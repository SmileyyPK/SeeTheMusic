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
    assert main([str(path), "-o", str(out), "--format", "A4", "--style", "papier"]) == 0
    assert out.exists() and "A minor" in capsys.readouterr().out
    assert main([str(path)]) == 0
    assert (tmp_path / "Wykonawca - Utwór – poster.png").exists()


def test_cli_polish_language_and_old_options(tmp_path, capsys):
    path = song(tmp_path / "Wykonawca - Utwór.wav")
    out = tmp_path / "plakat.svg"
    assert main([str(path), "--wyjscie", str(out), "--styl", "noc", "--tytul", "T"], language="pl") == 0
    printed = capsys.readouterr().out
    assert out.exists() and "a-moll" in printed and "tonacja" in printed and "Zapisano" in printed
    assert main([str(path)], language="pl") == 0
    assert (tmp_path / "Wykonawca - Utwór – plakat.png").exists()


def test_cli_uses_saved_language(tmp_path, capsys):
    from seethemusic.settings import Settings
    (tmp_path / "zly.mp3").write_bytes(b"x")
    Settings(language="pl").save()
    try:
        assert main([str(tmp_path / "zly.mp3")]) == 1
        assert "Błąd" in capsys.readouterr().err
    finally:
        Settings().save()


def test_cli_reports_bad_file(tmp_path, capsys):
    (tmp_path / "zly.mp3").write_bytes(b"x")
    assert main([str(tmp_path / "zly.mp3")]) == 1
    assert "Error" in capsys.readouterr().err


def test_window(qapp, tmp_path):
    from seethemusic.analysis import analyze_file, read_tags
    from seethemusic.app import MainWindow
    path = song(tmp_path / "Utwór.wav")
    window = MainWindow()
    window.show()
    assert not window.save_buttons[0].isEnabled()
    window._analyzed(path, analyze_file(path), read_tags(path))
    assert window.stats["key"].text() == "A minor" and window.save_buttons[0].isEnabled()
    assert window.preview.image is not None
    window._next_variant()
    window._set_style("neon")
    window._set_format("A2")
    assert window.variant == 1 and window.scene().width == 4961
    window.close()


def test_window_switches_language_and_keeps_the_poster(qapp, tmp_path):
    from seethemusic import i18n
    from seethemusic.analysis import analyze_file, read_tags
    from seethemusic.app import MainWindow
    from seethemusic.settings import Settings
    path = song(tmp_path / "Utwór.wav")
    settings = Settings()  # zapis trafia do folderu testowego (SEETHEMUSIC_CONFIG_DIR z conftest.py)
    window = MainWindow(settings)
    assert window.windowTitle().endswith("posters from music") and window.status.text() == "Ready"
    window._analyzed(path, analyze_file(path), read_tags(path))
    window.title_field.setText("Mój tytuł")
    window._next_variant()
    window.language_box.setCurrentIndex(window.language_box.findData("pl"))
    assert i18n.get_language() == "pl" and settings.language == "pl"
    assert Settings.load().language == "pl"
    assert window.windowTitle().endswith("plakat z muzyki")
    assert window.stats["key"].text() == "a-moll" and window.title_field.text() == "Mój tytuł"
    assert window.variant_label.text() == "Wariant 2" and window.save_buttons[2].text() == "Zapisz PNG 300 dpi"
    assert window.save_buttons[0].isEnabled() and window.preview.image is not None
    window.set_language("en")
    assert window.stats["key"].text() == "A minor" and window.save_buttons[2].text() == "Save PNG 300 dpi"
    assert Settings.load().language == "en"
    window.close()


def test_window_shows_settings(qapp):
    from seethemusic.app import MainWindow
    from seethemusic.theme import LINE, RED
    window = MainWindow()
    window.show()
    window.show_settings()
    assert f"solid {RED};" in window.settings_section.card.styleSheet()
    window._blink_settings(0)
    assert f"solid {LINE};" in window.settings_section.card.styleSheet()
    window.close()


def test_hub_arguments_open_the_window(monkeypatch):
    from seethemusic import __main__ as entry
    from seethemusic.settings import Settings
    calls = []
    monkeypatch.setattr("sys.argv", ["seethemusic", "--language", "pl", "--settings"])
    monkeypatch.setattr("seethemusic.app.run", lambda open_settings=False: calls.append(open_settings) or 0)
    monkeypatch.setattr("seethemusic.cli.main", lambda args: calls.append(("cli", args)) or 0)
    try:
        assert entry.main() == 0
        assert calls == [True] and Settings.load().language == "pl"
    finally:
        Settings(language="en").save()
