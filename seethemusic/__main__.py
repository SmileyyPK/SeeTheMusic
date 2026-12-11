"""python -m seethemusic            – okno aplikacji
python -m seethemusic utwor.mp3  – plakat z terminala (opcje: python -m seethemusic --help)"""
import sys


def main() -> int:
    from .hub import parse

    hub = parse(sys.argv[1:])  # SmileyyHub: --settings, --language en|pl (zawsze okno, nie terminal)
    if hub.language:
        from .settings import Settings

        settings = Settings.load()
        settings.language = hub.language
        settings.save()
    args = hub.rest
    if args and (args[0].startswith("-") or len(args) > 1 or not getattr(sys, "frozen", False)):
        from .cli import main as cli
        return cli(args)
    from .app import run
    return run(open_settings=hub.settings)


if __name__ == "__main__":
    sys.exit(main())
