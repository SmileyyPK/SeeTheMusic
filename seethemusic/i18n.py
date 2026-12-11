"""Interface texts in English (default) and Polish.

    from .i18n import t
    t("status.saved", name="poster.png", format="A3")

English is used when nothing else is chosen; the choice is saved in settings.py and applied with set_language().
"""

from __future__ import annotations

DEFAULT_LANGUAGE = "en"
LANGUAGES = {"en": "English", "pl": "Polski"}  # code → name shown in the language switch

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # window
        "window.title": "See The Music – posters from music",
        "page.title": "Poster from music",
        "page.subtitle": "A track's tempo, key and energy as a landscape to print.",
        "drop.title": "Drop a track here",
        "drop.hint": "MP3, WAV, FLAC, OGG or AIFF",
        "drop.pick": "Choose file…",
        "preview.empty": "Your poster will appear here",
        "section.poster": "On the poster",
        "field.title": "Track title",
        "field.artist": "Artist",
        "section.look": "Look",
        "row.format": "Format",
        "variant.next": "🎲  Another variant",
        "variant.label": "Variant {n}",
        "section.sound": "What's in the track",
        "section.settings": "Settings",
        "row.language": "Language",
        "note.empty": "Choose a track and See The Music will work out its tempo, key, energy and mood.",
        "note.analysis": "{mood}: {description}. Length {duration}. Key confidence {confidence}%.",
        "save.svg": "SVG (vector)",
        "save.pdf": "PDF",
        "save.png": "Save PNG 300 dpi",
        # stats (window, poster, terminal)
        "stat.tempo": "Tempo",
        "stat.key": "Key",
        "stat.energy": "Energy",
        "stat.brightness": "Brightness",
        "stat.dynamics": "Dynamics",
        "stat.mood": "Mood",
        "stat.time": "Length",
        # status bar and dialogs
        "status.ready": "Ready",
        "status.analyzing": "Analyzing {name}…",
        "status.saving": "Saving {name}…",
        "status.saved": "Saved {name} ({format}, 300 dpi)",
        "status.saved_vector": "Saved {name} (vector)",
        "error.analysis": "Couldn't analyze the file ({error}).",
        "error.save": "Couldn't save: {error}",
        "dialog.pick": "Choose a track",
        "dialog.music_filter": "Music ({patterns});;All files (*)",
        "dialog.save": "Save poster",
        "filter.png": "PNG image (*.png)",
        "filter.pdf": "PDF document (*.pdf)",
        "filter.svg": "SVG vector graphic (*.svg)",
        "file.poster": "poster",
        # updates
        "update.checking": "Checking for updates…",
        "update.banner": "Version {version} is ready",
        "update.available": "Version {version} is available",
        "update.latest": "You have the latest version ({version})",
        "update.download": "Download",
        "update.later": "Later",
        "update.err.none": "There are no releases on GitHub yet.",
        "update.err.rate": "GitHub is limiting requests right now. Try again later.",
        "update.err.http": "GitHub responded with error {code}.",
        "update.err.offline": "No connection to GitHub. Check your internet.",
        "update.err.no_version": "GitHub returned a release without a version number.",
        "update.err.unknown": "Couldn't check for updates ({error}).",
        # analysis
        "key.major": "{note} major",
        "key.minor": "{note} minor",
        "mood.joyful": "Joyful",
        "mood.joyful.text": "bright, fast, energetic",
        "mood.tense": "Tense",
        "mood.tense.text": "energetic but dark",
        "mood.calm": "Calm",
        "mood.calm.text": "gentle and bright",
        "mood.melancholic": "Melancholic",
        "mood.melancholic.text": "slow and dark",
        "audio.unreadable": "Couldn't read the file. Supported formats: MP3, WAV, FLAC, OGG, AIFF.",
        "audio.silent": "The file contains no sound.",
        # poster
        "poster.untitled": "Untitled",
        "poster.footer": "SEE THE MUSIC · POSTER FROM MUSIC",
        "style.auto": "Auto (from the track)",
        "style.noc": "Night",
        "style.papier": "Paper",
        "style.neon": "Neon",
        # terminal
        "cli.description": "A poster from a music track: tempo, key, energy.",
        "cli.help.track": "MP3, WAV, FLAC, OGG or AIFF file",
        "cli.help.output": "output file: .png, .pdf or .svg",
        "cli.help.format": "poster size (default A3)",
        "cli.help.style": "colours (default: from the track)",
        "cli.help.variant": "different stars and mountain texture, same data",
        "cli.help.title": "title on the poster (default: from tags or the file name)",
        "cli.help.artist": "artist on the poster (default: from tags)",
        "cli.error": "Error: {error}",
        "cli.saved": "Saved: {path}",
    },
    "pl": {
        "window.title": "See The Music – plakat z muzyki",
        "page.title": "Plakat z muzyki",
        "page.subtitle": "Tempo, tonacja i energia utworu jako krajobraz do druku.",
        "drop.title": "Przeciągnij tu utwór",
        "drop.hint": "MP3, WAV, FLAC, OGG albo AIFF",
        "drop.pick": "Wybierz plik…",
        "preview.empty": "Tu pojawi się plakat",
        "section.poster": "Na plakacie",
        "field.title": "Tytuł utworu",
        "field.artist": "Wykonawca",
        "section.look": "Wygląd",
        "row.format": "Format",
        "variant.next": "🎲  Inny wariant",
        "variant.label": "Wariant {n}",
        "section.sound": "Co słychać w utworze",
        "section.settings": "Ustawienia",
        "row.language": "Język",
        "note.empty": "Wybierz utwór, a See The Music policzy jego tempo, tonację, energię i nastrój.",
        "note.analysis": "{mood}: {description}. Czas {duration}. Pewność tonacji {confidence}%.",
        "save.svg": "SVG (wektor)",
        "save.pdf": "PDF",
        "save.png": "Zapisz PNG 300 dpi",
        "stat.tempo": "Tempo",
        "stat.key": "Tonacja",
        "stat.energy": "Energia",
        "stat.brightness": "Jasność",
        "stat.dynamics": "Dynamika",
        "stat.mood": "Nastrój",
        "stat.time": "Czas",
        "status.ready": "Gotowy",
        "status.analyzing": "Analizuję {name}…",
        "status.saving": "Zapisuję {name}…",
        "status.saved": "Zapisano {name} ({format}, 300 dpi)",
        "status.saved_vector": "Zapisano {name} (wektor)",
        "error.analysis": "Nie udało się przeanalizować pliku ({error}).",
        "error.save": "Nie udało się zapisać: {error}",
        "dialog.pick": "Wybierz utwór",
        "dialog.music_filter": "Muzyka ({patterns});;Wszystkie pliki (*)",
        "dialog.save": "Zapisz plakat",
        "filter.png": "Obraz PNG (*.png)",
        "filter.pdf": "Dokument PDF (*.pdf)",
        "filter.svg": "Grafika wektorowa SVG (*.svg)",
        "file.poster": "plakat",
        "update.checking": "Sprawdzam aktualizacje…",
        "update.banner": "Nowa wersja {version} jest gotowa",
        "update.available": "Jest nowa wersja {version}",
        "update.latest": "Masz najnowszą wersję ({version})",
        "update.download": "Pobierz",
        "update.later": "Później",
        "update.err.none": "Na GitHubie nie ma jeszcze żadnego wydania.",
        "update.err.rate": "GitHub chwilowo ograniczył liczbę zapytań. Spróbuj później.",
        "update.err.http": "GitHub odpowiedział błędem {code}.",
        "update.err.offline": "Brak połączenia z GitHubem. Sprawdź internet.",
        "update.err.no_version": "GitHub zwrócił wydanie bez numeru wersji.",
        "update.err.unknown": "Nie udało się sprawdzić aktualizacji ({error}).",
        "key.major": "{note}-dur",
        "key.minor": "{note}-moll",
        "mood.joyful": "Radosny",
        "mood.joyful.text": "jasny, szybki, energiczny",
        "mood.tense": "Napięty",
        "mood.tense.text": "energiczny, ale ciemny",
        "mood.calm": "Spokojny",
        "mood.calm.text": "łagodny i jasny",
        "mood.melancholic": "Melancholijny",
        "mood.melancholic.text": "powolny i ciemny",
        "audio.unreadable": "Nie udało się odczytać pliku. Obsługiwane formaty: MP3, WAV, FLAC, OGG, AIFF.",
        "audio.silent": "Plik nie zawiera dźwięku.",
        "poster.untitled": "Bez tytułu",
        "poster.footer": "SEE THE MUSIC · PLAKAT Z MUZYKI",
        "style.auto": "Auto (z utworu)",
        "style.noc": "Noc",
        "style.papier": "Papier",
        "style.neon": "Neon",
        "cli.description": "Plakat z utworu muzycznego: tempo, tonacja, energia.",
        "cli.help.track": "plik MP3, WAV, FLAC, OGG albo AIFF",
        "cli.help.output": "plik wynikowy: .png, .pdf albo .svg",
        "cli.help.format": "rozmiar plakatu (domyślnie A3)",
        "cli.help.style": "kolory (domyślnie z utworu)",
        "cli.help.variant": "inne gwiazdy i faktura gór, te same dane",
        "cli.help.title": "tytuł na plakacie (domyślnie z tagów albo nazwy pliku)",
        "cli.help.artist": "wykonawca na plakacie (domyślnie z tagów)",
        "cli.error": "Błąd: {error}",
        "cli.saved": "Zapisano: {path}",
    },
}

_language = DEFAULT_LANGUAGE


def get_language() -> str:
    return _language


def set_language(code: str) -> str:
    """Switches the language; an unknown code falls back to English. Returns the language in use."""
    global _language
    _language = code if code in STRINGS else DEFAULT_LANGUAGE
    return _language


def t(key: str, **values) -> str:
    """Text for `key` in the current language (English if a translation is missing), formatted with `values`."""
    text = STRINGS[_language].get(key)
    if text is None:
        text = STRINGS[DEFAULT_LANGUAGE][key]
    return text.format(**values) if values else text
