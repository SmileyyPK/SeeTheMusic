"""python -m seethemusic            – okno aplikacji
python -m seethemusic utwor.mp3  – plakat z terminala (opcje: python -m seethemusic --help)"""
import sys


def main() -> int:
    args = sys.argv[1:]
    if args and (args[0].startswith("-") or len(args) > 1 or not getattr(sys, "frozen", False)):
        from .cli import main as cli
        return cli(args)
    from .app import run
    return run()


if __name__ == "__main__":
    sys.exit(main())
