"""See The Music w terminalu: analiza utworu i zapis plakatu bez okna.

    python -m seethemusic song.mp3                       # plakat obok utworu (PNG, A3)
    python -m seethemusic song.mp3 -o poster.pdf --format A2 --style noc

Teksty są w języku wybranym w aplikacji (domyślnie angielski). Stare polskie opcje
(--wyjscie, --styl, --wariant, --tytul, --wykonawca) nadal działają.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import i18n
from .analysis import AudioError, analyze_file, read_tags
from .i18n import t
from .poster import FORMATS, STYLES, build, export, size_px
from .settings import Settings


def parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="seethemusic", description=t("cli.description"))
    parser.add_argument("track", type=Path, help=t("cli.help.track"))
    parser.add_argument("-o", "--output", "--wyjscie", dest="output", type=Path, help=t("cli.help.output"))
    parser.add_argument("--format", choices=list(FORMATS), default="A3", help=t("cli.help.format"))
    parser.add_argument("--style", "--styl", dest="style", choices=list(STYLES), default="auto",
                        help=t("cli.help.style"))
    parser.add_argument("--variant", "--wariant", dest="variant", type=int, default=0, help=t("cli.help.variant"))
    parser.add_argument("--title", "--tytul", dest="title", help=t("cli.help.title"))
    parser.add_argument("--artist", "--wykonawca", dest="artist", help=t("cli.help.artist"))
    return parser.parse_args(argv)


def main(argv: list[str], language: str | None = None) -> int:
    i18n.set_language(language or Settings.load().language)
    args = parse(argv)
    try:
        analysis = analyze_file(args.track)
    except AudioError as error:
        print(t("cli.error", error=error), file=sys.stderr)
        return 1
    tags = read_tags(args.track)
    title = args.title if args.title is not None else tags.title
    artist = args.artist if args.artist is not None else tags.artist
    out = args.output or args.track.with_name(f"{args.track.stem} – {t('file.poster')}.png")
    width, height = size_px(args.format)
    export(build(analysis, title, artist, width, height, args.style, args.variant), out, args.format)
    print(f"{title}{' – ' + artist if artist else ''}")
    rows = [("stat.tempo", f"{analysis.tempo:.0f} BPM"), ("stat.key", analysis.key_name),
            ("stat.energy", f"{round(analysis.energy * 100)}%"),
            ("stat.mood", f"{analysis.mood_name} ({analysis.mood_description})"),
            ("stat.time", analysis.duration_text)]
    for key, value in rows:
        print(f"  {t(key).lower():<11}{value}")
    print(t("cli.saved", path=out))
    return 0
