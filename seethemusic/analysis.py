"""Analiza utworu: tempo, tonacja, energia, jasność brzmienia, pasma częstotliwości i nastrój.

Wszystko liczone w numpy, bez ciężkich bibliotek audio. Dźwięk jest sprowadzany do mono 22 050 Hz
i dzielony na ramki (2048 próbek co 512, czyli ok. 43 ramki na sekundę).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np

from .i18n import get_language, t

SR = 22050
N_FFT = 2048
HOP = 512
FPS = SR / HOP

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "H"]
NOTES_PL_MINOR = ["c", "cis", "d", "es", "e", "f", "fis", "g", "gis", "a", "b", "h"]
NOTES_PL_MAJOR = ["C", "Des", "D", "Es", "E", "F", "Fis", "G", "As", "A", "B", "H"]
NOTES_EN_MINOR = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]
NOTES_EN_MAJOR = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

# Profile tonacji Krumhansla-Kesslera (jak bardzo każdy dźwięk „pasuje” do tonacji C-dur / c-moll).
MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

MOODS = ("joyful", "tense", "calm", "melancholic")  # nazwy i opisy: i18n "mood.<klucz>" i "mood.<klucz>.text"


class AudioError(Exception):
    """Pliku nie da się odczytać (czytelny opis w języku interfejsu)."""


@dataclass
class Analysis:
    duration: float  # sekundy
    tempo: float  # uderzenia na minutę
    key: int  # 0 = C … 11 = H
    minor: bool
    key_confidence: float  # 0–1
    energy: float  # 0–1
    brightness: float  # 0–1 (ciemne → jasne brzmienie)
    dynamics: float  # 0–1 (równo → duże różnice głośności)
    valence: float  # 0–1 (smutny → radosny)
    arousal: float  # 0–1 (spokojny → pobudzony)
    mood: str  # klucz z MOODS
    energy_curve: list[float] = field(default_factory=list)  # 0–1, równe odstępy w czasie
    bands: dict[str, list[float]] = field(default_factory=dict)  # low/mid/high, 0–1
    peak: float = 0.5  # gdzie (0–1 długości utworu) jest najgłośniejszy moment
    fingerprint: str = ""  # stały identyfikator utworu (ziarno losowości plakatu)

    @property
    def key_name(self) -> str:
        polish = get_language() == "pl"
        if self.minor:
            return t("key.minor", note=(NOTES_PL_MINOR if polish else NOTES_EN_MINOR)[self.key])
        return t("key.major", note=(NOTES_PL_MAJOR if polish else NOTES_EN_MAJOR)[self.key])

    @property
    def mood_name(self) -> str:
        return t(f"mood.{self.mood}")

    @property
    def mood_description(self) -> str:
        return t(f"mood.{self.mood}.text")

    @property
    def duration_text(self) -> str:
        total = int(round(self.duration))
        return f"{total // 60}:{total % 60:02d}"


# ---------- wczytywanie ----------

def load(path: Path) -> np.ndarray:
    """Dźwięk jako mono float32 22 050 Hz."""
    import soundfile as sf
    try:
        data, sr = sf.read(str(path), dtype="float32", always_2d=True)
    except Exception as error:  # soundfile zgłasza różne wyjątki dla różnych formatów
        raise AudioError(t("audio.unreadable")) from error
    if data.size == 0:
        raise AudioError(t("audio.silent"))
    mono = data.mean(axis=1)
    return resample(mono, sr, SR)


def resample(signal: np.ndarray, sr: int, target: int) -> np.ndarray:
    if sr == target:
        return signal.astype(np.float32)
    if sr > target:  # prosty filtr dolnoprzepustowy (średnia krocząca) przed zmniejszeniem częstotliwości
        width = max(1, int(round(sr / target)))
        if width > 1:
            signal = np.convolve(signal, np.ones(width) / width, mode="same")
    duration = len(signal) / sr
    n = int(duration * target)
    x_old = np.linspace(0, duration, len(signal), endpoint=False)
    x_new = np.linspace(0, duration, n, endpoint=False)
    return np.interp(x_new, x_old, signal).astype(np.float32)


# ---------- widmo ----------

def spectrogram(signal: np.ndarray) -> np.ndarray:
    """Moduł widma ramek (ramki × 1025)."""
    if len(signal) < N_FFT:
        signal = np.pad(signal, (0, N_FFT - len(signal)))
    frames = 1 + (len(signal) - N_FFT) // HOP
    window = np.hanning(N_FFT).astype(np.float32)
    out = np.empty((frames, N_FFT // 2 + 1), dtype=np.float32)
    chunk = 2048
    for start in range(0, frames, chunk):  # kawałkami, żeby długie utwory nie zjadły pamięci
        stop = min(frames, start + chunk)
        idx = np.arange(start, stop)[:, None] * HOP + np.arange(N_FFT)[None, :]
        out[start:stop] = np.abs(np.fft.rfft(signal[idx] * window, axis=1))
    return out


def frame_rms(signal: np.ndarray, frames: int) -> np.ndarray:
    """Głośność (RMS) każdej ramki, liczona wprost z próbek."""
    squared = np.concatenate([[0.0], np.cumsum(signal.astype(np.float64) ** 2)])
    starts = np.arange(frames) * HOP
    stops = np.minimum(starts + N_FFT, len(signal))
    counts = np.maximum(1, stops - starts)
    return np.sqrt((squared[stops] - squared[starts]) / counts).astype(np.float32)


def smooth(values: np.ndarray, width: int) -> np.ndarray:
    if width <= 1 or len(values) < 2:
        return values
    kernel = np.hanning(width + 2)[1:-1]
    kernel /= kernel.sum()
    padded = np.pad(values, (width, width), mode="edge")
    return np.convolve(padded, kernel, mode="same")[width:-width]


def resample_curve(values: np.ndarray, points: int) -> list[float]:
    if len(values) == 0:
        return [0.0] * points
    x = np.linspace(0, len(values) - 1, points)
    return [round(float(v), 4) for v in np.interp(x, np.arange(len(values)), values)]


def normalize(values: np.ndarray) -> np.ndarray:
    low, high = np.percentile(values, 2), np.percentile(values, 98)
    if high - low < 1e-9:
        return np.zeros_like(values)
    return np.clip((values - low) / (high - low), 0, 1)


# ---------- cechy ----------

def estimate_tempo(onset: np.ndarray) -> float:
    """Tempo z autokorelacji obwiedni uderzeń, z preferencją ok. 120 BPM (unika pomyłek o połowę i dwa razy)."""
    env = onset - onset.mean()
    if len(env) < 8 or not np.any(env):
        return 120.0
    size = 1 << int(np.ceil(np.log2(2 * len(env))))
    spectrum = np.fft.rfft(env, size)
    ac = np.fft.irfft(spectrum * np.conj(spectrum), size)[: len(env)]
    lags = np.arange(len(ac))
    with np.errstate(divide="ignore"):
        bpm = 60 * FPS / lags
    valid = (bpm >= 50) & (bpm <= 210)
    if not np.any(valid):
        return 120.0
    prior = np.exp(-0.5 * (np.log2(np.where(valid, bpm, 1) / 120) / 0.9) ** 2)
    score = np.where(valid, ac * prior, -np.inf)
    lag = int(np.argmax(score))
    # Dokładniej: wierzchołek paraboli przez trzy sąsiednie punkty.
    if 1 <= lag < len(ac) - 1:
        a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
        denom = a - 2 * b + c
        if denom:
            lag = lag + 0.5 * (a - c) / denom
    return float(round(60 * FPS / lag, 1))


def estimate_key(spec: np.ndarray, weights: np.ndarray) -> tuple[int, bool, float]:
    """Tonacja z profilu chromy (ile energii ma każdy z 12 dźwięków) porównanego z profilami Krumhansla."""
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)
    use = (freqs >= 55) & (freqs <= 4200)
    pitch = np.round(12 * np.log2(freqs[use] / 440.0)).astype(int) + 69
    classes = pitch % 12
    energy = (spec[:, use] ** 2) * weights[:, None]
    chroma = np.zeros(12)
    np.add.at(chroma, classes, energy.sum(axis=0))
    if chroma.sum() <= 0:
        return 0, False, 0.0
    chroma = chroma / chroma.max()
    best = (-2.0, 0, False)
    scores = []
    for minor, profile in ((False, MAJOR_PROFILE), (True, MINOR_PROFILE)):
        for key in range(12):
            r = float(np.corrcoef(chroma, np.roll(profile, key))[0, 1])
            scores.append(r)
            if r > best[0]:
                best = (r, key, minor)
    ordered = sorted(scores, reverse=True)
    confidence = float(np.clip((ordered[0] - ordered[1]) * 5 + 0.4, 0, 1))
    return best[1], best[2], round(confidence, 3)


def analyze_signal(signal: np.ndarray, fingerprint: str = "") -> Analysis:
    duration = len(signal) / SR
    spec = spectrogram(signal)
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)

    rms = frame_rms(signal, len(spec))
    rms_db = 20 * np.log10(rms + 1e-9)
    loud = rms_db > (rms_db.max() - 45)  # cisza na początku i końcu się nie liczy
    loud_db = rms_db[loud] if np.any(loud) else rms_db

    log_spec = np.log1p(spec * 10)
    flux = np.maximum(0, np.diff(log_spec, axis=0)).sum(axis=1)
    onset = np.concatenate([[0], flux])
    tempo = estimate_tempo(onset)

    weights = (rms / (rms.max() + 1e-9)) ** 2
    key, minor, confidence = estimate_key(spec, weights)

    power = spec ** 2
    total = power.sum(axis=1) + 1e-12
    centroid = (power * freqs).sum(axis=1) / total
    centroid_mean = float(np.average(centroid, weights=weights + 1e-9))
    brightness = float(np.clip((np.log2(max(centroid_mean, 1)) - np.log2(400)) / (np.log2(4500) - np.log2(400)), 0, 1))

    level = float(np.clip((np.mean(loud_db) + 32) / 24, 0, 1))  # głośność względem pełnej skali
    density = float(np.clip(np.mean(onset[loud]) / (np.percentile(onset, 99) + 1e-9) * 2.2, 0, 1)) if np.any(loud) else 0
    energy = float(np.clip(0.65 * level + 0.35 * density, 0, 1))
    dynamics = float(np.clip(np.std(loud_db) / 12, 0, 1))

    tempo_norm = float(np.clip((tempo - 60) / 110, 0, 1))
    valence = float(np.clip(0.45 * (0 if minor else 1) + 0.3 * brightness + 0.25 * tempo_norm, 0, 1))
    arousal = float(np.clip(0.6 * energy + 0.4 * tempo_norm, 0, 1))
    if arousal >= 0.5:
        mood = "joyful" if valence >= 0.5 else "tense"
    else:
        mood = "calm" if valence >= 0.5 else "melancholic"

    window = max(1, int(FPS * 1.5))
    energy_curve = normalize(smooth(rms_db, window))
    bands = {}
    for name, low, high in (("low", 20, 250), ("mid", 250, 2000), ("high", 2000, SR / 2)):
        mask = (freqs >= low) & (freqs < high)
        band_db = 10 * np.log10(power[:, mask].sum(axis=1) + 1e-12)
        bands[name] = resample_curve(normalize(smooth(band_db, window)), 240)
    peak = float(np.argmax(smooth(rms_db, int(FPS * 4))) / max(1, len(rms_db) - 1))

    return Analysis(duration=round(duration, 2), tempo=tempo, key=key, minor=minor, key_confidence=confidence,
                    energy=round(energy, 3), brightness=round(brightness, 3), dynamics=round(dynamics, 3),
                    valence=round(valence, 3), arousal=round(arousal, 3), mood=mood,
                    energy_curve=resample_curve(energy_curve, 240), bands=bands, peak=round(peak, 4),
                    fingerprint=fingerprint)


def analyze_file(path: Path) -> Analysis:
    path = Path(path)
    signal = load(path)
    digest = hashlib.sha1(signal[:: max(1, len(signal) // 50000)].tobytes()).hexdigest()[:16]
    return analyze_signal(signal, digest)


@dataclass
class TrackInfo:
    title: str
    artist: str


def read_tags(path: Path) -> TrackInfo:
    """Tytuł i wykonawca z tagów pliku (ID3, Vorbis, MP4…); bez tagów – nazwa pliku."""
    title, artist = "", ""
    try:
        import mutagen
        tags = mutagen.File(str(path), easy=True)
        if tags is not None and tags.tags is not None:
            title = (tags.get("title") or [""])[0]
            artist = (tags.get("artist") or [""])[0]
    except Exception:  # uszkodzone tagi nie mogą zatrzymać analizy
        pass
    if not title:
        stem = Path(path).stem
        if " - " in stem and not artist:
            artist, title = (part.strip() for part in stem.split(" - ", 1))
        else:
            title = stem.replace("_", " ").strip()
    return TrackInfo(title=title.strip(), artist=artist.strip())
