"""See The Music w terminalu: analiza utworu i zapis plakatu bez okna.

    python -m seethemusic utwor.mp3                      # plakat obok utworu (PNG, A3)
    python -m seethemusic utwor.mp3 -o plakat.pdf --format A2 --styl noc
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .analysis import AudioError, analyze_file, read_tags
from .poster import FORMATS, STYLES, build, export, size_px


def parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="seethemusic", description="Plakat z utworu muzycznego: tempo, tonacja, energia.")
    parser.add_argument("utwor", type=Path, help="plik MP3, WAV, FLAC, OGG albo AIFF")
    parser.add_argument("-o", "--wyjscie", type=Path, help="plik wynikowy: .png, .pdf albo .svg")
    parser.add_argument("--format", choices=list(FORMATS), default="A3", help="rozmiar plakatu (domyślnie A3)")
    parser.add_argument("--styl", choices=list(STYLES), default="auto", help="kolory (domyślnie z utworu)")
    parser.add_argument("--wariant", type=int, default=0, help="inne gwiazdy i faktura gór, te same dane")
    parser.add_argument("--tytul", help="tytuł na plakacie (domyślnie z tagów albo nazwy pliku)")
    parser.add_argument("--wykonawca", help="wykonawca na plakacie (domyślnie z tagów)")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse(argv)
    try:
        analysis = analyze_file(args.utwor)
    except AudioError as error:
        print(f"Błąd: {error}", file=sys.stderr)
        return 1
    tags = read_tags(args.utwor)
    title = args.tytul if args.tytul is not None else tags.title
    artist = args.wykonawca if args.wykonawca is not None else tags.artist
    out = args.wyjscie or args.utwor.with_name(f"{args.utwor.stem} – plakat.png")
    width, height = size_px(args.format)
    export(build(analysis, title, artist, width, height, args.styl, args.wariant), out, args.format)
    print(f"{title}{' – ' + artist if artist else ''}")
    print(f"  tempo    {analysis.tempo:.0f} BPM")
    print(f"  tonacja  {analysis.key_name}")
    print(f"  energia  {round(analysis.energy * 100)}%")
    print(f"  nastrój  {analysis.mood_name} ({analysis.mood_description})")
    print(f"  czas     {analysis.duration_text}")
    print(f"Zapisano: {out}")
    return 0
