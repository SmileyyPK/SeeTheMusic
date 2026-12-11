"""See The Music: analizuje utwór i rysuje jego „krajobraz” (tempo, tonacja, energia) jako plakat do druku."""

try:  # plik dopisuje packaging/build.py na podstawie tagu wersji
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.3.0"

REPO = "SeeTheMusic"  # github.com/SmileyyPK/<REPO>: stąd sprawdzanie aktualizacji
APP_NAME = "SeeTheMusic"  # nazwa plików w Releases
