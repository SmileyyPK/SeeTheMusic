<p align="center">
  <img src="docs/icon.svg" width="128" height="128" alt="See The Music icon">
</p>

<h1 align="center">See The Music</h1>

<p align="center">
  <b>A music track as an abstract poster to print.</b><br>
  See The Music listens to a song, works out its tempo, key, energy and mood, and draws a landscape from them: mountains made of sound, the sun over the loudest moment.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/SeeTheMusic/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/SeeTheMusic?label=release&color=ff2a3d" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/numpy-analysis-013243?logo=numpy&logoColor=white" alt="numpy">
  <img src="https://img.shields.io/badge/print-300%20dpi%20%2B%20SVG-ff2a3d" alt="300 dpi and SVG">
  <img src="https://img.shields.io/badge/languages-English%20%7C%20Polski-555" alt="English and Polish">
  <img src="https://img.shields.io/badge/internet-not%20needed-2ea043" alt="Works offline">
  <a href="https://github.com/SmileyyPK/SeeTheMusic/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/SeeTheMusic/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · all my apps in one place<br>
  <sub>Formerly “Pejzaż”.</sub>
</p>

<p align="center">
  <img src="docs/styles.png" alt="The same track in four styles: Auto, Night, Paper and Neon">
</p>

---

## At a glance

| Step | What happens |
|:---:|---|
| **1** | Drop a track (MP3, WAV, FLAC, OGG, AIFF) onto the window. Title and artist are read from the tags. |
| **2** | In a few seconds See The Music works out the **tempo, key, energy, brightness, dynamics and mood** and shows the poster. |
| **3** | Pick a style (Auto, Night, Paper, Neon), a format (A4–A2, 50×70 cm) and a variant. |
| **4** | Save a **300 dpi PNG or PDF** for the print shop, or an **SVG** that scales to any size. |

The same track always gives the same poster. Everything is computed on your computer, without the internet.
The app tells you about new versions itself: a bar with an **Update now** button appears above the settings. One click downloads the new version, checks it, replaces the app and opens it again.
The interface is in **English** by default; **Polski** can be chosen in **04 Settings**.

## Contents

- [How to read the poster](#how-to-read-the-poster)
- [Download](#-download)
- [First launch](#first-launch)
- [How to use](#how-to-use)
- [Settings](#settings)
- [In the terminal](#in-the-terminal)
- [Printing](#printing)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Build from source](#build-from-source)
- [Architecture](#architecture)
- [Releasing a new version](#releasing-a-new-version)
- [Uninstall](#uninstall)
- [License](#license)

## How to read the poster

| On the poster | What it means |
|---|---|
| ⏱️ **Horizontal axis** | The track's time, left to right. Under the artwork there are minutes and a tick for every bar. |
| ⛰️ **Mountain layers** | Frequency bands: high tones at the back (sharp peaks), bass at the front (heavy hills). The height of the mountains at a point is how loud that band is at that moment. |
| ☀️ **Sun** | Stands over the loudest moment of the track. The faster the tempo, the bigger the sun. |
| ⭕ **Rings around the sun** | Dynamics: the bigger the differences in loudness, the more rings. |
| ✨ **Stars** | Brightness of the sound: the more high tones, the more stars. |
| 🎨 **Colours** (Auto style) | The key picks a hue from the circle of fifths, so related keys get similar colours. A joyful mood lightens the sky, energy saturates the colours and a minor key darkens them. |
| 🔤 **Data at the bottom** | Tempo, key, energy, mood and length, plus a description of the mood in the footer. |

The **mood** comes from two axes: arousal (energy and tempo) and positivity (major/minor, brightness, tempo).

| | bright | dark |
|---|---|---|
| **aroused** | Joyful | Tense |
| **calm** | Calm | Melancholic |

## 📥 Download

Ready-made builds, no Python needed, are in [Releases](https://github.com/SmileyyPK/SeeTheMusic/releases/latest)
and on [smileyypk.github.io](https://smileyypk.github.io):

| System | File |
|---|---|
| macOS – Apple Silicon (M1 and newer) | [SeeTheMusic-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/SeeTheMusic/releases/latest/download/SeeTheMusic-macOS-AppleSilicon.zip) |
| macOS – Intel | [SeeTheMusic-macOS-Intel.zip](https://github.com/SmileyyPK/SeeTheMusic/releases/latest/download/SeeTheMusic-macOS-Intel.zip) |
| Windows 10 and 11 | [SeeTheMusic-Windows.exe](https://github.com/SmileyyPK/SeeTheMusic/releases/latest/download/SeeTheMusic-Windows.exe) |

## First launch

1. **System warning.** The app isn't signed with a paid certificate, so the first time:
   on macOS **System Settings → Privacy & Security → Open Anyway**, on Windows
   **More info → Run anyway**.
2. **macOS:** unzip and drag `SeeTheMusic.app` to **Applications**. **Windows:** run `SeeTheMusic-Windows.exe`
   (a single file, no installer).
3. Drop a track onto the window or click **Choose file…**.

## How to use

<p align="center">
  <img src="docs/screenshot.jpg" alt="See The Music window: the track, settings and data on the left, poster preview on the right">
</p>

| Section | What you set |
|---|---|
| **01 On the poster** | Title and artist (from tags or from a `Artist - Title.mp3` file name); you can change them. |
| **02 Look** | Style: **Auto** (colours from the track), **Night** (black and red), **Paper** (light, like print on cream paper), **Neon** (glowing outlines). Format: A4, A3, A2, 50×70 cm. **Another variant** changes the stars and mountain texture; the data stays the same. |
| **03 What's in the track** | Tempo, key, energy, brightness, dynamics, mood and how confident the key detection is. |
| **04 Settings** | Interface language. |

| macOS | Windows | Action |
|---|---|---|
| `⌘O` | `Ctrl+O` | choose a track |
| `⌘S` | `Ctrl+S` | save PNG |

At the bottom of the window: **SVG (vector)**, **PDF** and **Save PNG 300 dpi**.

## Settings

| Setting | Options | Default |
|---|---|---|
| **Language** (section 04) | English, Polski | English |

The language changes immediately, without a restart: the window is rebuilt and keeps the loaded track, title,
style, format and variant. Texts on the poster (labels, key and mood names) and in the terminal follow the same
choice. The choice is saved in `settings.json`:

| System | Location |
|---|---|
| macOS | `~/Library/Application Support/SeeTheMusic/settings.json` |
| Windows | `%APPDATA%\SeeTheMusic\settings.json` |

**Started from [SmileyyHub](https://github.com/SmileyyPK/SmileyyHub).** The hub passes `--language en|pl`
(saved like the switch in section 04) and, for **Open full settings**, `--settings`: the side panel scrolls to
**Settings** and the card flashes red. These two always open the window, never the terminal mode.

## In the terminal

```bash
python -m seethemusic song.mp3                                   # A3 PNG next to the track
python -m seethemusic song.mp3 -o poster.pdf --format A2 --style noc
python -m seethemusic song.mp3 -o poster.svg --variant 3 --title "Another title"
```

| Option | Default | Meaning |
|---|---|---|
| `-o`, `--output` | `<track> – poster.png` | output file: `.png`, `.pdf` or `.svg` |
| `--format` | `A3` | `A4`, `A3`, `A2`, `50×70` |
| `--style` | `auto` | `auto`, `noc` (Night), `papier` (Paper), `neon` |
| `--variant` | `0` | different stars and mountain texture |
| `--title`, `--artist` | from tags | text on the poster |

The older Polish option names (`--wyjscie`, `--styl`, `--wariant`, `--tytul`, `--wykonawca`) still work.
Output is in the language chosen in the app.

## Printing

| Format | Size | PNG / PDF at 300 dpi |
|---|---|---|
| A4 | 210 × 297 mm | 2480 × 3508 px |
| A3 | 297 × 420 mm | 3508 × 4961 px |
| A2 | 420 × 594 mm | 4961 × 7016 px |
| 50×70 | 500 × 700 mm | 5906 × 8268 px |

- **PNG and PDF** carry a 300 dpi resolution, so the print shop gets the right size straight away.
- **SVG** is vector (fonts are embedded in the file): good for prints of any size and for further editing,
  e.g. in Inkscape or Illustrator.
- The artwork has a margin, so the poster needs no bleed for ordinary printing.

## Privacy

- 🎵 **The track never leaves your computer.** It is analysed locally and not sent anywhere.
- 🌐 **The only connection: the update check** at startup. It's a single request to `api.github.com`
  for the latest release, with none of your data. Clicking the version number next to the name checks right away.
  Turn off the automatic check with the environment variable `SMILEYY_NO_UPDATE_CHECK=1`.
- 📂 See The Music keeps no history. The only thing it stores is your language choice in `settings.json`;
  apart from that, only the files you save yourself are created.

## Troubleshooting

**“Couldn't read the file”**
- MP3, WAV, FLAC, OGG and AIFF are supported. **M4A/AAC** files (e.g. from Apple Music) can't be read;
  convert them to another format first. DRM-protected tracks aren't supported.

**The key seems different from the sheet music**
- Relative keys (e.g. F major and D minor) share the same notes, so they can be confused. See The Music shows
  **how confident the detection is**. When it's low, treat the key as an approximation.

**The tempo came out twice as fast or half as fast**
- With very slow and very fast tracks the method can pick half or double the tempo. The algorithm prefers
  tempos around 120 BPM, like most music-analysis software.

**The app is in the wrong language**
- Change it in **04 Settings → Language**. Without a saved choice the app starts in English.

## Build from source

**Requirements:** Python 3.12.

```bash
git clone https://github.com/SmileyyPK/SeeTheMusic.git
cd SeeTheMusic
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m seethemusic              # window
python -m pytest                   # tests
pip install pyinstaller
python packaging/build.py          # dist/upload/SeeTheMusic-…
```

The tests (127) generate synthetic recordings and check: metronome tempo 80–160 BPM (within 2%), chord keys
(C major, A minor, G major, E minor) in both languages, that a loud track has more energy and arousal than a quiet
one, the energy curve over time, reading files and tags, a readable error for a broken file, that the same track
gives the same poster, every style, long titles fitting, valid SVG, size and 300 dpi in PNG and PDF, the terminal
version and the app window, the update check, and the languages (English by default, switching to Polish rebuilds
the window and keeps the poster, the choice is saved, every text exists in both languages with the same
placeholders). Tests use a temporary settings folder, so they never touch your real settings. The build ends
with a test of the packaged app (including writing and reading MP3).

## Architecture

```
seethemusic/
├── analysis.py    // loading audio, spectrum, tempo, key, energy, bands, mood
├── poster.py      // poster as a list of shapes + drawing to PNG/PDF (Pillow) and SVG
├── app.py         // window (PySide6): drag and drop, preview, settings, saving
├── cli.py         // terminal version
├── i18n.py        // all interface texts in English and Polish, t() and set_language()
├── settings.py    // settings.json (language)
├── theme.py       // black-and-red window theme (as in my other apps)
├── updates.py     // update check (GitHub Releases)
├── selfupdate.py  // one-click update: verified download, swap after quitting, restart
└── assets/        // icon, Space Grotesk and JetBrains Mono fonts (OFL)
```

**Languages.** Every text shown to the user lives in `i18n.py` (`STRINGS["en"]` and `STRINGS["pl"]`) and is fetched
with `t("key", ...)`. Changing the language in the window saves `settings.json` and rebuilds the window's contents.

**Updates.** `updates.py` fetches `releases/latest` from the GitHub API in a separate thread and compares the version
number with the tag the app was built from. Run from source, it only checks when you click the version number.

**Loading.** [soundfile](https://github.com/bastibe/python-soundfile) (libsndfile) reads MP3, WAV, FLAC, OGG
and AIFF. The audio is converted to mono 22,050 Hz and split into frames of 2048 samples every 512 (about 43 frames
per second). The spectrum of every frame comes from `numpy.fft`.

**Tempo.** The spectrum gives an onset envelope (*spectral flux*: how much the energy grew in each band). Its
autocorrelation shows how many frames apart the beats repeat. Among tempos of 50–210 BPM the strongest wins,
with a slight preference for around 120 BPM, which prevents half and double mistakes.

**Key.** The energy of each spectrum band goes to one of the 12 pitch classes (chroma). That profile is compared
with the Krumhansl-Kessler major and minor key profiles in all 12 transpositions. The best correlated one wins,
and the gap to the second result gives the confidence.

**Energy and mood.** Energy combines average loudness (RMS) with beat density. Brightness is the spectral
centroid. Arousal = 0.6 · energy + 0.4 · tempo, positivity = 0.45 · major + 0.3 · brightness + 0.25 · tempo.

**Poster.** `poster.py` builds the poster as a list of simple shapes (gradient, mountain polygons, circles, lines,
texts) and then draws it twice: with Pillow (supersampled for smooth edges) and as SVG. That's why PNG, PDF and
SVG look the same. Randomness (stars, mountain texture) is seeded with the track's fingerprint, so the same track
always gives the same poster, and “Another variant” only changes the seed.

## Releasing a new version

The [`release.yml`](.github/workflows/release.yml) workflow builds macOS (Apple Silicon and Intel)
and Windows versions, tests the packaged app and publishes the files in Releases:

```bash
git tag v1.3.0
git push --tags
```

## Uninstall

Delete `SeeTheMusic.app` from **Applications** or the `SeeTheMusic-Windows.exe` file. To remove the language
setting too, delete the `SeeTheMusic` folder from `~/Library/Application Support` (macOS) or `%APPDATA%` (Windows).
See The Music leaves nothing else behind except the posters you save.

## License

[MIT](LICENSE): you may use, change and distribute this code as long as you keep the author notice.

The [Space Grotesk](https://github.com/floriankarsten/space-grotesk) and
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) fonts are under the SIL Open Font License
(license files in `seethemusic/assets/fonts`).

---

<p align="center">Made by <a href="https://smileyypk.github.io">Smileyy</a> · more apps at <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
