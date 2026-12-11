import numpy as np
import pytest
import soundfile as sf

from seethemusic import i18n
from seethemusic.analysis import SR, AudioError, analyze_file, analyze_signal, read_tags, resample
from tests.conftest import clicks, tones


@pytest.mark.parametrize("bpm", [80, 100, 120, 140, 160])
def test_tempo(bpm):
    assert analyze_signal(clicks(bpm)).tempo == pytest.approx(bpm, rel=0.02)


@pytest.mark.parametrize("notes,english,polish", [
    ([261.6, 329.6, 392.0], "C major", "C-dur"),     # C E G
    ([220.0, 261.6, 329.6], "A minor", "a-moll"),    # A C E
    ([196.0, 246.9, 293.7], "G major", "G-dur"),     # G H D
    ([329.6, 392.0, 493.9], "E minor", "e-moll"),    # E G H
])
def test_key(notes, english, polish):
    a = analyze_signal(tones(notes) + clicks(100, amplitude=0.1))
    assert a.key_name == english
    i18n.set_language("pl")
    assert a.key_name == polish


def test_key_and_mood_names_follow_language():
    a = analyze_signal(tones([261.6, 329.6, 392.0]) + clicks(100, amplitude=0.1))
    a.key, a.minor, a.mood = 10, False, "calm"
    assert (a.key_name, a.mood_name, a.mood_description) == ("Bb major", "Calm", "gentle and bright")
    i18n.set_language("pl")
    assert (a.key_name, a.mood_name, a.mood_description) == ("B-dur", "Spokojny", "łagodny i jasny")


def test_energy_and_mood_follow_the_sound():
    rng = np.random.default_rng(1)
    loud = (rng.standard_normal(SR * 20) * 0.3).astype(np.float32) + clicks(150) + tones([110, 220], amplitude=0.3)
    quiet = tones([220.0, 261.6, 329.6], amplitude=0.03)
    a_loud, a_quiet = analyze_signal(loud), analyze_signal(quiet)
    assert a_loud.energy > a_quiet.energy + 0.3
    assert a_loud.arousal > a_quiet.arousal
    assert a_quiet.mood in ("calm", "melancholic")
    assert a_loud.mood in ("joyful", "tense")


def test_curves_and_duration():
    a = analyze_signal(np.concatenate([tones([440], 10, 0.02), tones([440], 10, 0.6)]))
    assert a.duration == pytest.approx(20, abs=0.1) and a.duration_text == "0:20"
    assert len(a.energy_curve) == 240 and set(a.bands) == {"low", "mid", "high"}
    assert np.mean(a.energy_curve[:100]) < np.mean(a.energy_curve[140:])  # druga połowa głośniejsza
    assert a.peak > 0.5


def test_resample_keeps_duration_and_pitch():
    t = np.arange(44100) / 44100
    out = resample(np.sin(2 * np.pi * 440 * t).astype(np.float32), 44100, SR)
    assert len(out) == SR
    spectrum = np.abs(np.fft.rfft(out))
    assert np.argmax(spectrum) == pytest.approx(440, abs=2)


def test_files_tags_and_errors(tmp_path):
    path = tmp_path / "Zespół - Piosenka.wav"
    sf.write(path, np.stack([tones([261.6, 329.6, 392.0], 5)] * 2, axis=1), SR)
    a = analyze_file(path)
    assert a.duration == pytest.approx(5, abs=0.1) and len(a.fingerprint) == 16
    assert analyze_file(path).fingerprint == a.fingerprint  # ten sam utwór → ten sam plakat
    tags = read_tags(path)
    assert (tags.artist, tags.title) == ("Zespół", "Piosenka")
    (tmp_path / "zepsuty.mp3").write_bytes(b"to nie jest muzyka")
    with pytest.raises(AudioError, match="Couldn't read the file"):
        analyze_file(tmp_path / "zepsuty.mp3")
    i18n.set_language("pl")
    with pytest.raises(AudioError, match="Nie udało się odczytać"):
        analyze_file(tmp_path / "zepsuty.mp3")
