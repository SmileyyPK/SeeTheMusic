"""Okno See The Music: przeciągasz utwór, oglądasz podgląd plakatu i zapisujesz go do druku."""

from __future__ import annotations

import sys
import threading
from pathlib import Path
from typing import Optional

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QObject, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QFont, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (QApplication, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QScrollArea,
                               QSizePolicy, QVBoxLayout, QWidget)

from . import APP_NAME, REPO, __version__, theme, updates
from .analysis import Analysis, AudioError, analyze_file, read_tags
from .poster import FORMATS, STYLES, build, export, render_image, size_px
from .theme import BG, BG_2, DIM, ERROR_TEXT, LINE, LINE_2, MUTED, PANEL, RED, TEXT, Section, Segments

AUDIO = "*.mp3 *.wav *.flac *.ogg *.oga *.aif *.aiff"


class Bridge(QObject):
    """Wyniki z wątku w tle wracają do okna jako sygnały Qt."""
    analyzed = Signal(object, object, object)  # ścieżka, Analysis, TrackInfo
    failed = Signal(str)
    saved = Signal(str)
    update_checked = Signal(object, object, bool)  # Release | None, błąd | None, ręcznie?


class DropZone(QFrame):
    def __init__(self, on_pick) -> None:
        super().__init__()
        self.setObjectName("drop")
        self.set_active(False)
        col = QVBoxLayout(self)
        col.setContentsMargins(18, 18, 18, 18)
        col.setSpacing(8)
        self.title = QLabel("Przeciągnij tu utwór")
        self.title.setFont(theme.sans(17, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        col.addWidget(self.title)
        hint = QLabel("MP3, WAV, FLAC, OGG albo AIFF")
        hint.setFont(theme.mono(11))
        hint.setStyleSheet(f"color: {DIM};")
        hint.setAlignment(Qt.AlignCenter)
        col.addWidget(hint)
        button = theme.ghost_button("Wybierz plik…", on_pick)
        col.addWidget(button, 0, Qt.AlignHCenter)

    def set_active(self, active: bool) -> None:
        border = RED if active else LINE_2
        self.setStyleSheet(f"QFrame#drop {{ background: {PANEL}; border: 1px dashed {border}; border-radius: 16px; }}"
                           f"QFrame#drop QLabel {{ background: transparent; }}")


class Preview(QLabel):
    """Podgląd plakatu dopasowany do miejsca (przelicza się przy zmianie rozmiaru okna)."""

    def __init__(self) -> None:
        super().__init__()
        self.setAlignment(Qt.AlignCenter)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.setMinimumSize(320, 420)
        self.image = None
        self.setStyleSheet(f"color: {DIM}; background: {BG};")

    def set_image(self, image) -> None:
        self.image = image
        self._fit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit()

    def _fit(self) -> None:
        if self.image is None:
            return
        ratio = self.devicePixelRatioF()
        pix = QPixmap.fromImage(ImageQt(self.image))
        pix.setDevicePixelRatio(ratio)
        target = self.size() * ratio
        self.setPixmap(pix.scaled(target.width() - 40, target.height() - 40, Qt.KeepAspectRatio,
                                  Qt.SmoothTransformation))


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("See The Music – plakat z muzyki")
        self.setWindowIcon(theme.app_icon())
        self.resize(1180, 820)
        self.setMinimumSize(980, 700)
        self.setAcceptDrops(True)
        self.path: Optional[Path] = None
        self.analysis: Optional[Analysis] = None
        self.style = "auto"
        self.format = "A3"
        self.variant = 0
        self.bridge = Bridge()
        self.bridge.analyzed.connect(self._analyzed)
        self.bridge.failed.connect(self._failed)
        self.bridge.saved.connect(lambda text: self._status(text))
        self.bridge.update_checked.connect(self._update_checked)
        self.update_release: Optional[updates.Release] = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        body = QHBoxLayout()
        body.setSpacing(0)
        body.addWidget(self._side())
        self.preview = Preview()
        self.preview.setText("Tu pojawi się plakat")
        self.preview.setFont(theme.sans(15))
        body.addWidget(self.preview, 1)
        root.addLayout(body, 1)
        root.addWidget(self._footer())
        for key, action in (("Ctrl+O", self.pick_file), ("Ctrl+S", lambda: self.save("png"))):
            QShortcut(QKeySequence(key), self, activated=action)
        self._update_controls()
        if updates.auto_check_allowed():
            QTimer.singleShot(3000, self.check_updates)

    # ---------- aktualizacje ----------

    def check_updates(self, manual: bool = False) -> None:
        if manual:
            self._status("Sprawdzam aktualizacje…")
        updates.check_in_background(REPO, APP_NAME, __version__,
                                    lambda found, error: self.bridge.update_checked.emit(found, error, manual))

    def _update_checked(self, found: Optional[updates.Release], error: Optional[str], manual: bool) -> None:
        if found:
            self.update_release = found
            self.update_banner.label.setText(f"Nowa wersja {found.version} jest gotowa")
            self.update_banner.show()
        if manual:
            if found:
                self._status(f"Jest nowa wersja {found.version}")
            else:
                self._status(error or f"Masz najnowszą wersję ({__version__})", error=bool(error))

    def _download_update(self) -> None:
        if self.update_release:
            QDesktopServices.openUrl(QUrl(self.update_release.download_url))
        self.update_banner.hide()

    # ---------- panel boczny ----------

    def _side(self) -> QWidget:
        pane = QFrame()
        pane.setObjectName("side")
        pane.setFixedWidth(380)
        pane.setStyleSheet(f"QFrame#side {{ background: {BG_2}; border-right: 1px solid {LINE}; }}"
                           f"QFrame#side QWidget {{ background: transparent; }}")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        col = QVBoxLayout(inner)
        col.setContentsMargins(24, 18, 24, 24)
        col.setSpacing(22)
        col.addWidget(theme.brand_bar("See The Music", f"v{__version__}",  # klik: sprawdź aktualizacje
                                      on_subtitle=lambda: self.check_updates(manual=True)))
        self.update_banner = theme.update_banner(self._download_update, lambda: self.update_banner.hide())
        col.addWidget(self.update_banner)
        col.addWidget(theme.page_title("Plakat z muzyki", "Tempo, tonacja i energia utworu jako krajobraz do druku."))
        self.drop = DropZone(self.pick_file)
        col.addWidget(self.drop)

        s = Section("01", "Na plakacie")
        self.title_field = theme.text_field("", "Tytuł utworu", lambda _v: self.render_preview())
        self.artist_field = theme.text_field("", "Wykonawca", lambda _v: self.render_preview())
        s.add(theme.padded(self.title_field, 10, 6))
        s.add(theme.padded(self.artist_field, 6, 10))
        col.addWidget(s)

        s = Section("02", "Wygląd")
        self.style_segments = Segments([(k, v.split(" ")[0]) for k, v in STYLES.items()], self.style, fill=True)
        self.style_segments.changed.connect(self._set_style)
        s.add(theme.padded(self.style_segments, 10, 10))
        self.format_box = theme.menu_field([(k, f"{k}  ({w}×{h} mm)") for k, (w, h) in FORMATS.items()],
                                           self.format, self._set_format)
        s.add_row("Format", self.format_box)
        self.variant_button = theme.ghost_button("🎲  Inny wariant", self._next_variant, compact=True)
        self.variant_label = theme.mono_label("Wariant 1", DIM)
        box = QWidget()
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.variant_label)
        lay.addStretch(1)
        lay.addWidget(self.variant_button)
        s.add(theme.padded(box, 10, 10))
        col.addWidget(s)

        s = Section("03", "Co słychać w utworze")
        grid_box = QWidget()
        grid = QGridLayout(grid_box)
        grid.setContentsMargins(0, 10, 0, 10)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)
        self.stats: dict[str, QLabel] = {}
        for i, (key, label) in enumerate([("tempo", "Tempo"), ("key", "Tonacja"), ("energy", "Energia"),
                                          ("brightness", "Jasność"), ("dynamics", "Dynamika"), ("mood", "Nastrój")]):
            cell = QVBoxLayout()
            cell.setSpacing(2)
            cell.addWidget(theme.mono_label(label, DIM, 10))
            value = QLabel("–")
            value.setFont(theme.sans(16, QFont.Bold))
            cell.addWidget(value)
            self.stats[key] = value
            grid.addLayout(cell, i // 2, i % 2)
        s.add(grid_box)
        self.mood_note = theme.note("Wybierz utwór, a See The Music policzy jego tempo, tonację, energię i nastrój.")
        s.add(theme.padded(self.mood_note, 10, 10))
        col.addWidget(s)
        col.addStretch(1)
        scroll.setWidget(inner)
        outer = QVBoxLayout(pane)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        return pane

    def _footer(self) -> QWidget:
        bar, lay = theme.footer_bar()
        lay.addWidget(theme.dot())
        self.status = QLabel("Gotowy")
        self.status.setFont(theme.mono(11))
        self.status.setStyleSheet(f"color: {MUTED};")
        lay.addWidget(self.status, 1)
        self.save_buttons = [theme.ghost_button("SVG (wektor)", lambda: self.save("svg")),
                             theme.ghost_button("PDF", lambda: self.save("pdf")),
                             theme.primary_button("Zapisz PNG 300 dpi", lambda: self.save("png"))]
        for button in self.save_buttons:
            lay.addWidget(button)
        return bar

    # ---------- pliki ----------

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.drop.set_active(True)

    def dragLeaveEvent(self, event) -> None:
        self.drop.set_active(False)

    def dropEvent(self, event) -> None:
        self.drop.set_active(False)
        urls = [u for u in event.mimeData().urls() if u.isLocalFile()]
        if urls:
            self.open(Path(urls[0].toLocalFile()))

    def pick_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Wybierz utwór", "", f"Muzyka ({AUDIO});;Wszystkie pliki (*)")
        if path:
            self.open(Path(path))

    def open(self, path: Path) -> None:
        self._status(f"Analizuję {path.name}…")
        self.drop.title.setText(path.name)

        def work() -> None:
            try:
                analysis = analyze_file(path)
                self.bridge.analyzed.emit(path, analysis, read_tags(path))
            except AudioError as error:
                self.bridge.failed.emit(str(error))
            except Exception as error:  # nie chcemy, żeby nietypowy plik zamknął program
                self.bridge.failed.emit(f"Nie udało się przeanalizować pliku ({type(error).__name__}).")
        threading.Thread(target=work, daemon=True).start()

    def _analyzed(self, path, analysis: Analysis, tags) -> None:
        self.path, self.analysis, self.variant = path, analysis, 0
        self.title_field.blockSignals(True)
        self.artist_field.blockSignals(True)
        self.title_field.setText(tags.title)
        self.artist_field.setText(tags.artist)
        self.title_field.blockSignals(False)
        self.artist_field.blockSignals(False)
        a = analysis
        self.stats["tempo"].setText(f"{a.tempo:.0f} BPM")
        self.stats["key"].setText(a.key_name)
        self.stats["energy"].setText(f"{round(a.energy * 100)}%")
        self.stats["brightness"].setText(f"{round(a.brightness * 100)}%")
        self.stats["dynamics"].setText(f"{round(a.dynamics * 100)}%")
        self.stats["mood"].setText(a.mood_name)
        self.mood_note.setText(f"{a.mood_name}: {a.mood_description}. Czas {a.duration_text}. "
                               f"Pewność tonacji {round(a.key_confidence * 100)}%.")
        self._status(f"{path.name} · {a.duration_text}")
        self._update_controls()
        self.render_preview()

    def _failed(self, message: str) -> None:
        self.drop.title.setText("Przeciągnij tu utwór")
        self._status(message, error=True)

    # ---------- plakat ----------

    def _set_style(self, style: str) -> None:
        self.style = style
        self.render_preview()

    def _set_format(self, name: str) -> None:
        self.format = name
        self.render_preview()

    def _next_variant(self) -> None:
        self.variant += 1
        self.variant_label.setText(f"Wariant {self.variant + 1}")
        self.render_preview()

    def scene(self):
        w, h = size_px(self.format)
        return build(self.analysis, self.title_field.text().strip(), self.artist_field.text().strip(), w, h,
                     self.style, self.variant)

    def render_preview(self) -> None:
        if self.analysis is None:
            return
        scene = self.scene()
        height = max(400, self.preview.height()) * self.devicePixelRatioF()
        self.preview.set_image(render_image(scene, scale=height / scene.height))

    def save(self, kind: str) -> None:
        if self.analysis is None:
            return
        title = self.title_field.text().strip() or (self.path.stem if self.path else "plakat")
        safe = "".join(c for c in title if c not in '\\/:*?"<>|').strip() or "plakat"
        start = str((self.path.parent if self.path else Path.home()) / f"{safe} – plakat.{kind}")
        filters = {"png": "Obraz PNG (*.png)", "pdf": "Dokument PDF (*.pdf)", "svg": "Grafika wektorowa SVG (*.svg)"}
        path, _ = QFileDialog.getSaveFileName(self, "Zapisz plakat", start, filters[kind])
        if not path:
            return
        target = Path(path)
        if target.suffix.lower() != f".{kind}":
            target = target.with_suffix(f".{kind}")
        scene, fmt = self.scene(), self.format
        self._status(f"Zapisuję {target.name}…")

        def work() -> None:
            try:
                export(scene, target, fmt)
                self.bridge.saved.emit(f"Zapisano {target.name} ({fmt}, 300 dpi)" if kind != "svg"
                                       else f"Zapisano {target.name} (wektor)")
            except OSError as error:
                self.bridge.failed.emit(f"Nie udało się zapisać: {error}")
        threading.Thread(target=work, daemon=True).start()

    # ---------- drobiazgi ----------

    def _update_controls(self) -> None:
        ready = self.analysis is not None
        for widget in self.save_buttons + [self.variant_button, self.style_segments, self.format_box]:
            widget.setEnabled(ready)

    def _status(self, text: str, error: bool = False) -> None:
        self.status.setText(text)
        self.status.setStyleSheet(f"color: {ERROR_TEXT if error else MUTED};")


def run(argv: Optional[list[str]] = None) -> int:
    qt = QApplication.instance() or QApplication(sys.argv if argv is None else argv)
    qt.setApplicationName("See The Music")
    theme.apply(qt)
    qt.setWindowIcon(theme.app_icon())
    window = MainWindow()
    window.show()
    files = [a for a in (argv or sys.argv)[1:] if Path(a).is_file()]
    if files:  # np. „Otwórz za pomocą” albo przeciągnięcie na ikonę
        window.open(Path(files[0]))
    return qt.exec()
