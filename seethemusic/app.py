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

from . import APP_NAME, REPO, __version__, i18n, selfupdate, theme, updates
from .analysis import Analysis, AudioError, analyze_file, read_tags
from .i18n import t
from .poster import FORMATS, STYLES, build, export, render_image, size_px
from .settings import Settings
from .theme import BG, BG_2, DIM, ERROR_TEXT, LINE, LINE_2, MUTED, PANEL, RED, TEXT, Section, Segments

AUDIO = "*.mp3 *.wav *.flac *.ogg *.oga *.aif *.aiff"


class Bridge(QObject):
    """Wyniki z wątku w tle wracają do okna jako sygnały Qt."""
    analyzed = Signal(object, object, object)  # ścieżka, Analysis, TrackInfo
    failed = Signal(str)
    saved = Signal(str)
    update_checked = Signal(object, object, bool)  # Release | None, błąd | None, ręcznie?
    self_update = Signal(str, str)  # "status" / "failed" / "quit", tekst


class DropZone(QFrame):
    def __init__(self, on_pick) -> None:
        super().__init__()
        self.setObjectName("drop")
        self.set_active(False)
        col = QVBoxLayout(self)
        col.setContentsMargins(18, 18, 18, 18)
        col.setSpacing(8)
        self.title = QLabel(t("drop.title"))
        self.title.setFont(theme.sans(17, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        col.addWidget(self.title)
        hint = QLabel(t("drop.hint"))
        hint.setFont(theme.mono(11))
        hint.setStyleSheet(f"color: {DIM};")
        hint.setAlignment(Qt.AlignCenter)
        col.addWidget(hint)
        button = theme.ghost_button(t("drop.pick"), on_pick)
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
    def __init__(self, settings: Optional[Settings] = None) -> None:
        super().__init__()
        # bez podanych ustawień okno nie czyta ani nie zapisuje pliku (np. w testach)
        self.settings = settings or Settings(language=i18n.get_language())
        self.save_settings = settings is not None
        self.setWindowTitle(t("window.title"))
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
        self.bridge.self_update.connect(self._self_update_event)
        selfupdate.language = i18n.get_language
        self.update_release: Optional[updates.Release] = None

        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(0, 0, 0, 0)
        self.root.setSpacing(0)
        self.content: Optional[QWidget] = None
        self._build()
        for key, action in (("Ctrl+O", self.pick_file), ("Ctrl+S", lambda: self.save("png"))):
            QShortcut(QKeySequence(key), self, activated=action)
        self._update_controls()
        if updates.auto_check_allowed():
            QTimer.singleShot(3000, self.check_updates)

    def _build(self) -> None:
        """Buduje całą zawartość okna w bieżącym języku (po zmianie języka – od nowa)."""
        self.content = QWidget()
        col = QVBoxLayout(self.content)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        body = QHBoxLayout()
        body.setSpacing(0)
        body.addWidget(self._side())
        self.preview = Preview()
        self.preview.setText(t("preview.empty"))
        self.preview.setFont(theme.sans(15))
        body.addWidget(self.preview, 1)
        col.addLayout(body, 1)
        col.addWidget(self._footer())
        self.root.addWidget(self.content)

    # ---------- SmileyyHub: --settings ----------

    def show_settings(self) -> None:
        """Ustawienia są w panelu bocznym (sekcja 04): przewijamy do niej i na chwilę podświetlamy kartę."""
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.side_scroll.ensureWidgetVisible(self.settings_section)
        self._blink_settings(6)

    def _blink_settings(self, left: int) -> None:
        card = self.settings_section.card
        border = RED if left % 2 == 0 and left > 0 else LINE
        card.setStyleSheet(card.styleSheet().replace(f"solid {LINE};", f"solid {border};")
                           .replace(f"solid {RED};", f"solid {border};"))
        if left > 0:
            QTimer.singleShot(260, lambda: self._blink_settings(left - 1))

    # ---------- język ----------

    def set_language(self, code: str) -> None:
        """Przełącza język, zapisuje wybór i od razu przebudowuje okno, zachowując utwór i ustawienia plakatu."""
        if code == i18n.get_language():
            return
        i18n.set_language(code)
        self.settings.language = i18n.get_language()
        if self.save_settings:
            self.settings.save()
        title, artist = self.title_field.text(), self.artist_field.text()
        banner = self.update_banner.isVisible()
        old = self.content
        self.root.removeWidget(old)
        old.hide()
        old.deleteLater()
        self._build()
        self.setWindowTitle(t("window.title"))
        for field, text in ((self.title_field, title), (self.artist_field, artist)):
            field.blockSignals(True)
            field.setText(text)
            field.blockSignals(False)
        if self.variant:
            self.variant_label.setText(t("variant.label", n=self.variant + 1))
        if self.update_release and banner:
            self.update_banner.label.setText(t("update.banner", version=self.update_release.version))
            self.update_banner.show()
        if self.analysis is not None and self.path is not None:
            self.drop.title.setText(self.path.name)
            self._show_stats(self.analysis)
            self._status(f"{self.path.name} · {self.analysis.duration_text}")
        self._update_controls()
        self.render_preview()

    # ---------- aktualizacje ----------

    def check_updates(self, manual: bool = False) -> None:
        if manual:
            self._status(t("update.checking"))
        updates.check_in_background(REPO, APP_NAME, __version__,
                                    lambda found, error: self.bridge.update_checked.emit(found, error, manual))

    def _update_checked(self, found: Optional[updates.Release], error: Optional[str], manual: bool) -> None:
        if found:
            self.update_release = found
            self.update_banner.label.setText(t("update.banner", version=found.version))
            self.update_banner.show()
        if manual:
            if found:
                self._status(t("update.available", version=found.version))
            else:
                self._status(error or t("update.latest", version=__version__), error=bool(error))

    def _download_update(self) -> None:
        """Pobiera nową wersję, podmienia aplikację i uruchamia ją ponownie (bez możliwości: przeglądarka)."""
        if not self.update_release:
            return
        emit = self.bridge.self_update.emit
        started = selfupdate.update_or_open(self.update_release, lambda url: QDesktopServices.openUrl(QUrl(url)),
                                            lambda text: emit("status", text), lambda: emit("quit", ""),
                                            on_failed=lambda text: emit("failed", text))
        if started:
            self.update_banner.button.setEnabled(False)
        else:
            self.update_banner.hide()

    def _self_update_event(self, kind: str, text: str) -> None:
        if kind == "quit":
            QApplication.quit()
            return
        self.update_banner.label.setText(text)
        if kind == "failed":
            self.update_banner.button.setEnabled(True)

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
        col.addWidget(theme.page_title(t("page.title"), t("page.subtitle")))
        self.drop = DropZone(self.pick_file)
        col.addWidget(self.drop)

        s = Section("01", t("section.poster"))
        self.title_field = theme.text_field("", t("field.title"), lambda _v: self.render_preview())
        self.artist_field = theme.text_field("", t("field.artist"), lambda _v: self.render_preview())
        s.add(theme.padded(self.title_field, 10, 6))
        s.add(theme.padded(self.artist_field, 6, 10))
        col.addWidget(s)

        s = Section("02", t("section.look"))
        self.style_segments = Segments([(k, t(f"style.{k}").split(" ")[0]) for k in STYLES], self.style, fill=True)
        self.style_segments.changed.connect(self._set_style)
        s.add(theme.padded(self.style_segments, 10, 10))
        self.format_box = theme.menu_field([(k, f"{k}  ({w}×{h} mm)") for k, (w, h) in FORMATS.items()],
                                           self.format, self._set_format)
        s.add_row(t("row.format"), self.format_box)
        self.variant_button = theme.ghost_button(t("variant.next"), self._next_variant, compact=True)
        self.variant_label = theme.mono_label(t("variant.label", n=1), DIM)
        box = QWidget()
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.variant_label)
        lay.addStretch(1)
        lay.addWidget(self.variant_button)
        s.add(theme.padded(box, 10, 10))
        col.addWidget(s)

        s = Section("03", t("section.sound"))
        grid_box = QWidget()
        grid = QGridLayout(grid_box)
        grid.setContentsMargins(0, 10, 0, 10)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)
        self.stats: dict[str, QLabel] = {}
        for i, (key, label) in enumerate([(k, t(f"stat.{k}")) for k in
                                          ("tempo", "key", "energy", "brightness", "dynamics", "mood")]):
            cell = QVBoxLayout()
            cell.setSpacing(2)
            cell.addWidget(theme.mono_label(label, DIM, 10))
            value = QLabel("–")
            value.setFont(theme.sans(16, QFont.Bold))
            cell.addWidget(value)
            self.stats[key] = value
            grid.addLayout(cell, i // 2, i % 2)
        s.add(grid_box)
        self.mood_note = theme.note(t("note.empty"))
        s.add(theme.padded(self.mood_note, 10, 10))
        col.addWidget(s)

        s = Section("04", t("section.settings"))
        self.settings_section = s
        self.language_box = theme.menu_field(list(i18n.LANGUAGES.items()), i18n.get_language(), self.set_language)
        s.add_row(t("row.language"), self.language_box)
        col.addWidget(s)
        col.addStretch(1)
        scroll.setWidget(inner)
        self.side_scroll = scroll
        outer = QVBoxLayout(pane)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        return pane

    def _footer(self) -> QWidget:
        bar, lay = theme.footer_bar()
        lay.addWidget(theme.dot())
        self.status = QLabel(t("status.ready"))
        self.status.setFont(theme.mono(11))
        self.status.setStyleSheet(f"color: {MUTED};")
        lay.addWidget(self.status, 1)
        self.save_buttons = [theme.ghost_button(t("save.svg"), lambda: self.save("svg")),
                             theme.ghost_button(t("save.pdf"), lambda: self.save("pdf")),
                             theme.primary_button(t("save.png"), lambda: self.save("png"))]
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
        path, _ = QFileDialog.getOpenFileName(self, t("dialog.pick"), "", t("dialog.music_filter", patterns=AUDIO))
        if path:
            self.open(Path(path))

    def open(self, path: Path) -> None:
        self._status(t("status.analyzing", name=path.name))
        self.drop.title.setText(path.name)

        def work() -> None:
            try:
                analysis = analyze_file(path)
                self.bridge.analyzed.emit(path, analysis, read_tags(path))
            except AudioError as error:
                self.bridge.failed.emit(str(error))
            except Exception as error:  # nie chcemy, żeby nietypowy plik zamknął program
                self.bridge.failed.emit(t("error.analysis", error=type(error).__name__))
        threading.Thread(target=work, daemon=True).start()

    def _analyzed(self, path, analysis: Analysis, tags) -> None:
        self.path, self.analysis, self.variant = path, analysis, 0
        self.title_field.blockSignals(True)
        self.artist_field.blockSignals(True)
        self.title_field.setText(tags.title)
        self.artist_field.setText(tags.artist)
        self.title_field.blockSignals(False)
        self.artist_field.blockSignals(False)
        self._show_stats(analysis)
        self._status(f"{path.name} · {analysis.duration_text}")
        self._update_controls()
        self.render_preview()

    def _show_stats(self, a: Analysis) -> None:
        self.stats["tempo"].setText(f"{a.tempo:.0f} BPM")
        self.stats["key"].setText(a.key_name)
        self.stats["energy"].setText(f"{round(a.energy * 100)}%")
        self.stats["brightness"].setText(f"{round(a.brightness * 100)}%")
        self.stats["dynamics"].setText(f"{round(a.dynamics * 100)}%")
        self.stats["mood"].setText(a.mood_name)
        self.mood_note.setText(t("note.analysis", mood=a.mood_name, description=a.mood_description,
                                 duration=a.duration_text, confidence=round(a.key_confidence * 100)))

    def _failed(self, message: str) -> None:
        self.drop.title.setText(t("drop.title"))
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
        self.variant_label.setText(t("variant.label", n=self.variant + 1))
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
        poster = t("file.poster")
        title = self.title_field.text().strip() or (self.path.stem if self.path else poster)
        safe = "".join(c for c in title if c not in '\\/:*?"<>|').strip() or poster
        start = str((self.path.parent if self.path else Path.home()) / f"{safe} – {poster}.{kind}")
        path, _ = QFileDialog.getSaveFileName(self, t("dialog.save"), start, t(f"filter.{kind}"))
        if not path:
            return
        target = Path(path)
        if target.suffix.lower() != f".{kind}":
            target = target.with_suffix(f".{kind}")
        scene, fmt = self.scene(), self.format
        self._status(t("status.saving", name=target.name))

        def work() -> None:
            try:
                export(scene, target, fmt)
                self.bridge.saved.emit(t("status.saved", name=target.name, format=fmt) if kind != "svg"
                                       else t("status.saved_vector", name=target.name))
            except OSError as error:
                self.bridge.failed.emit(t("error.save", error=error))
        threading.Thread(target=work, daemon=True).start()

    # ---------- drobiazgi ----------

    def _update_controls(self) -> None:
        ready = self.analysis is not None
        for widget in self.save_buttons + [self.variant_button, self.style_segments, self.format_box]:
            widget.setEnabled(ready)

    def _status(self, text: str, error: bool = False) -> None:
        self.status.setText(text)
        self.status.setStyleSheet(f"color: {ERROR_TEXT if error else MUTED};")


def run(argv: Optional[list[str]] = None, open_settings: bool = False) -> int:
    qt = QApplication.instance() or QApplication(sys.argv if argv is None else argv)
    qt.setApplicationName("See The Music")
    settings = Settings.load()  # bez zapisanego wyboru: angielski
    i18n.set_language(settings.language)
    theme.apply(qt)
    qt.setWindowIcon(theme.app_icon())
    window = MainWindow(settings)
    window.show()
    files = [a for a in (argv or sys.argv)[1:] if Path(a).is_file()]
    if files:  # np. „Otwórz za pomocą” albo przeciągnięcie na ikonę
        window.open(Path(files[0]))
    if open_settings:
        QTimer.singleShot(300, window.show_settings)
    return qt.exec()
