<p align="center">
  <img src="docs/icon.svg" width="128" height="128" alt="Ikona See The Music">
</p>

<h1 align="center">See The Music</h1>

<p align="center">
  <b>Utwór muzyczny jako abstrakcyjny plakat do druku.</b><br>
  See The Music słucha piosenki, liczy jej tempo, tonację, energię i nastrój, i rysuje z nich krajobraz: góry z dźwięku, słońce w najgłośniejszym momencie.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/SeeTheMusic/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/SeeTheMusic?label=wydanie&color=ff2a3d" alt="Najnowsze wydanie"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 i 11">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/numpy-analiza-013243?logo=numpy&logoColor=white" alt="numpy">
  <img src="https://img.shields.io/badge/druk-300%20dpi%20%2B%20SVG-ff2a3d" alt="300 dpi i SVG">
  <img src="https://img.shields.io/badge/internet-niepotrzebny-2ea043" alt="Działa offline">
  <a href="https://github.com/SmileyyPK/SeeTheMusic/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/SeeTheMusic/actions/workflows/tests.yml/badge.svg" alt="Testy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-blue" alt="Licencja MIT"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · wszystkie moje aplikacje w jednym miejscu<br>
  <sub>Dawniej „Pejzaż”.</sub>
</p>

<p align="center">
  <img src="docs/styles.png" alt="Ten sam utwór w czterech stylach: Auto, Noc, Papier i Neon">
</p>

---

## W skrócie

| Krok | Co się dzieje |
|:---:|---|
| **1** | Przeciągasz utwór (MP3, WAV, FLAC, OGG, AIFF) do okna. Tytuł i wykonawca same się wczytują z tagów. |
| **2** | See The Music w kilka sekund liczy **tempo, tonację, energię, jasność, dynamikę i nastrój** i pokazuje plakat. |
| **3** | Wybierasz styl (Auto, Noc, Papier, Neon), format (A4–A2, 50×70 cm) i wariant. |
| **4** | Zapisujesz **PNG albo PDF w 300 dpi** do drukarni albo **SVG**, który da się powiększyć do dowolnego rozmiaru. |

Ten sam utwór zawsze daje ten sam plakat. Wszystko liczy się na Twoim komputerze, bez internetu.
O nowej wersji aplikacja powie sama: nad ustawieniami pojawi się pasek z przyciskiem **Pobierz**.

## Spis treści

- [Jak czytać plakat](#jak-czytać-plakat)
- [Pobierz](#-pobierz)
- [Pierwsze uruchomienie](#pierwsze-uruchomienie)
- [Jak używać](#jak-używać)
- [W terminalu](#w-terminalu)
- [Druk](#druk)
- [Prywatność](#prywatność)
- [Rozwiązywanie problemów](#rozwiązywanie-problemów)
- [Budowanie ze źródeł](#budowanie-ze-źródeł)
- [Jak to działa (architektura)](#jak-to-działa-architektura)
- [Wydawanie nowej wersji](#wydawanie-nowej-wersji)
- [Odinstalowanie](#odinstalowanie)
- [Licencja](#licencja)

## Jak czytać plakat

| Na plakacie | Co znaczy |
|---|---|
| ⏱️ **Oś pozioma** | Czas utworu, od lewej do prawej. Pod grafiką są minuty i kreski co takt. |
| ⛰️ **Warstwy gór** | Pasma częstotliwości: z tyłu wysokie tony (ostre szczyty), z przodu bas (ciężkie wzgórza). Wysokość gór w danym miejscu to głośność tego pasma w tej chwili. |
| ☀️ **Słońce** | Stoi nad najgłośniejszym momentem utworu. Im szybsze tempo, tym większe słońce. |
| ⭕ **Pierścienie wokół słońca** | Dynamika: im większe różnice głośności, tym więcej pierścieni. |
| ✨ **Gwiazdy** | Jasność brzmienia: im więcej wysokich tonów, tym więcej gwiazd. |
| 🎨 **Kolory** (styl Auto) | Tonacja wybiera odcień z koła kwintowego, więc pokrewne tonacje mają podobne kolory. Radosny nastrój rozjaśnia niebo, energia nasyca kolory, a moll przyciemnia. |
| 🔤 **Dane na dole** | Tempo, tonacja, energia, nastrój i czas, a w stopce opis nastroju. |

**Nastrój** wynika z dwóch osi: pobudzenie (energia i tempo) oraz pozytywność (dur/moll, jasność, tempo).

| | jasny | ciemny |
|---|---|---|
| **pobudzony** | Radosny | Napięty |
| **spokojny** | Spokojny | Melancholijny |

## 📥 Pobierz

Gotowe wersje, bez instalowania Pythona, są w [Releases](https://github.com/SmileyyPK/SeeTheMusic/releases/latest)
i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [SeeTheMusic-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/SeeTheMusic/releases/latest/download/SeeTheMusic-macOS-AppleSilicon.zip) |
| macOS – Intel | [SeeTheMusic-macOS-Intel.zip](https://github.com/SmileyyPK/SeeTheMusic/releases/latest/download/SeeTheMusic-macOS-Intel.zip) |
| Windows 10 i 11 | [SeeTheMusic-Windows.exe](https://github.com/SmileyyPK/SeeTheMusic/releases/latest/download/SeeTheMusic-Windows.exe) |

## Pierwsze uruchomienie

1. **Ostrzeżenie systemu.** Aplikacja nie jest podpisana płatnym certyfikatem, więc za pierwszym razem:
   na macOS **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, na Windowsie
   **Więcej informacji → Uruchom mimo to**.
2. **macOS:** rozpakuj i przeciągnij `SeeTheMusic.app` do **Aplikacji**. **Windows:** uruchom `SeeTheMusic-Windows.exe`
   (jeden plik, bez instalatora).
3. Przeciągnij utwór do okna albo kliknij **Wybierz plik…**.

## Jak używać

<p align="center">
  <img src="docs/screenshot.jpg" alt="Okno See The Music: po lewej utwór, ustawienia i dane, po prawej podgląd plakatu">
</p>

| Sekcja | Co ustawiasz |
|---|---|
| **01 Na plakacie** | Tytuł i wykonawca (z tagów albo z nazwy pliku `Wykonawca - Tytuł.mp3`), możesz je zmienić. |
| **02 Wygląd** | Styl: **Auto** (kolory z utworu), **Noc** (czerń i czerwień), **Papier** (jasny, jak druk na kremowym papierze), **Neon** (świecące kontury). Format: A4, A3, A2, 50×70 cm. **Inny wariant** zmienia gwiazdy i fakturę gór, a dane zostają te same. |
| **03 Co słychać w utworze** | Tempo, tonacja, energia, jasność, dynamika, nastrój i pewność rozpoznania tonacji. |

| macOS | Windows | Akcja |
|---|---|---|
| `⌘O` | `Ctrl+O` | wybierz utwór |
| `⌘S` | `Ctrl+S` | zapisz PNG |

Na dole okna: **SVG (wektor)**, **PDF** i **Zapisz PNG 300 dpi**.

## W terminalu

```bash
python -m seethemusic utwor.mp3                                  # PNG A3 obok utworu
python -m seethemusic utwor.mp3 -o plakat.pdf --format A2 --styl noc
python -m seethemusic utwor.mp3 -o plakat.svg --wariant 3 --tytul "Inny tytuł"
```

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `-o`, `--wyjscie` | `<utwór> – plakat.png` | plik wynikowy: `.png`, `.pdf` albo `.svg` |
| `--format` | `A3` | `A4`, `A3`, `A2`, `50×70` |
| `--styl` | `auto` | `auto`, `noc`, `papier`, `neon` |
| `--wariant` | `0` | inne gwiazdy i faktura gór |
| `--tytul`, `--wykonawca` | z tagów | napisy na plakacie |

## Druk

| Format | Wymiary | PNG / PDF w 300 dpi |
|---|---|---|
| A4 | 210 × 297 mm | 2480 × 3508 px |
| A3 | 297 × 420 mm | 3508 × 4961 px |
| A2 | 420 × 594 mm | 4961 × 7016 px |
| 50×70 | 500 × 700 mm | 5906 × 8268 px |

- **PNG i PDF** mają zapisaną rozdzielczość 300 dpi, więc drukarnia od razu dostaje właściwy rozmiar.
- **SVG** jest wektorowy (czcionki są osadzone w pliku): nadaje się do dowolnie dużego wydruku i do dalszej
  edycji, np. w Inkscape albo Illustratorze.
- Grafika ma margines, więc plakat nie wymaga spadów przy zwykłym druku.

## Prywatność

- 🎵 **Utwór nie opuszcza komputera.** Jest analizowany lokalnie i nigdzie nie jest wysyłany.
- 🌐 **Jedyne połączenie: sprawdzenie aktualizacji** przy starcie. To jedno zapytanie do `api.github.com`
  o najnowsze wydanie, bez żadnych Twoich danych. Kliknięcie numeru wersji obok nazwy sprawdza od razu.
  Automatyczne sprawdzanie wyłączysz zmienną środowiskową `SMILEYY_NO_UPDATE_CHECK=1`.
- 📂 See The Music nie zapisuje ustawień ani historii. Powstają tylko pliki, które sam zapiszesz.

## Rozwiązywanie problemów

**„Nie udało się odczytać pliku”**
- Obsługiwane są MP3, WAV, FLAC, OGG i AIFF. Plików **M4A/AAC** (np. z Apple Music) nie da się odczytać,
  przekonwertuj je najpierw do innego formatu. Utwory chronione DRM nie są obsługiwane.

**Tonacja wydaje się inna, niż podaje nuty**
- Tonacje równoległe (np. F-dur i d-moll) mają te same dźwięki, więc bywają mylone. See The Music pokazuje
  **pewność rozpoznania**. Przy niskiej warto traktować tonację jako przybliżenie.

**Tempo wyszło dwa razy większe albo mniejsze**
- Przy bardzo wolnych i bardzo szybkich utworach metoda może wskazać połowę albo dwukrotność tempa. Algorytm woli
  tempa w okolicy 120 BPM, jak większość programów do analizy muzyki.

## Budowanie ze źródeł

**Wymagania:** Python 3.12.

```bash
git clone https://github.com/SmileyyPK/SeeTheMusic.git
cd SeeTheMusic
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m seethemusic                   # okno
python -m pytest                   # testy
pip install pyinstaller
python packaging/build.py          # dist/upload/SeeTheMusic-…
```

Testy (24) generują sztuczne nagrania i sprawdzają: tempo metronomu 80–160 BPM (z dokładnością 2%), tonacje
akordów (C-dur, a-moll, G-dur, e-moll), że głośny utwór ma większą energię i pobudzenie niż cichy, przebieg
energii w czasie, odczyt plików i tagów, czytelny błąd dla zepsutego pliku, powtarzalność plakatu dla tego
samego utworu, wszystkie style, mieszczenie się długich tytułów, poprawność SVG, rozmiar i 300 dpi w PNG, PDF,
wersję w terminalu i okno aplikacji. Budowanie kończy się testem spakowanej aplikacji (także zapisu i odczytu MP3).

## Jak to działa (architektura)

```
seethemusic/
├── analysis.py    // wczytanie dźwięku, widmo, tempo, tonacja, energia, pasma, nastrój
├── poster.py      // plakat jako lista kształtów + rysowanie do PNG/PDF (Pillow) i SVG
├── app.py         // okno (PySide6): przeciąganie, podgląd, ustawienia, zapis
├── cli.py         // wersja w terminalu
├── theme.py       // czarno-czerwony motyw okna (jak w innych moich aplikacjach)
├── updates.py     // sprawdzanie aktualizacji (GitHub Releases)
└── assets/        // ikona, czcionki Space Grotesk i JetBrains Mono (OFL)
```

**Aktualizacje.** `updates.py` w osobnym wątku pobiera `releases/latest` z API GitHuba i porównuje numer wersji
z tagiem, z którego zbudowano aplikację. Uruchomiona ze źródeł sprawdza tylko po kliknięciu numeru wersji.

**Wczytanie.** [soundfile](https://github.com/bastibe/python-soundfile) (libsndfile) czyta MP3, WAV, FLAC, OGG
i AIFF. Dźwięk jest zamieniany na mono 22 050 Hz i dzielony na ramki po 2048 próbek co 512 (ok. 43 ramki na
sekundę). Widmo każdej ramki liczy `numpy.fft`.

**Tempo.** Z widma powstaje obwiednia uderzeń (*spectral flux*: o ile wzrosła energia w każdym paśmie). Jej
autokorelacja pokazuje, co ile ramek uderzenia się powtarzają. Spośród temp 50–210 BPM wygrywa najsilniejsze,
z lekką preferencją okolic 120 BPM, co zapobiega pomyłkom o połowę i dwa razy.

**Tonacja.** Energia każdego pasma widma trafia do jednego z 12 dźwięków (chroma). Ten profil jest porównywany
z profilami tonacji dur i moll Krumhansla-Kesslera we wszystkich 12 transpozycjach. Wygrywa najlepiej
skorelowany, a różnica do drugiego wyniku daje pewność.

**Energia i nastrój.** Energia łączy średnią głośność (RMS) z gęstością uderzeń. Jasność to środek ciężkości
widma. Pobudzenie = 0,6 · energia + 0,4 · tempo, pozytywność = 0,45 · dur + 0,3 · jasność + 0,25 · tempo.

**Plakat.** `poster.py` buduje plakat jako listę prostych kształtów (gradient, wielokąty gór, koła, linie,
teksty), a potem rysuje go dwa razy: przez Pillow (z nadpróbkowaniem, żeby krawędzie były gładkie) i jako SVG.
Dzięki temu PNG, PDF i SVG wyglądają tak samo. Losowość (gwiazdy, faktura gór) ma ziarno z odcisku utworu,
więc ten sam utwór zawsze daje ten sam plakat, a „Inny wariant” zmienia tylko ziarno.

## Wydawanie nowej wersji

Workflow [`release.yml`](.github/workflows/release.yml) buduje wersje na macOS (Apple Silicon i Intel)
i Windows, testuje spakowaną aplikację i publikuje pliki w Releases:

```bash
git tag v1.1.1
git push --tags
```

## Odinstalowanie

Usuń `SeeTheMusic.app` z **Aplikacji** albo plik `SeeTheMusic-Windows.exe`. See The Music nie zostawia ustawień ani plików
poza plakatami, które zapiszesz.

## Licencja

[MIT](LICENSE): możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze.

Czcionki [Space Grotesk](https://github.com/floriankarsten/space-grotesk) i
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) są na licencji SIL Open Font License
(pliki licencji w `seethemusic/assets/fonts`).

---

<p align="center">Zrobione przez <a href="https://smileyypk.github.io">Smileyy</a> · więcej aplikacji na <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
