import xml.etree.ElementTree as ET

import pytest
from PIL import Image

from seethemusic import poster
from seethemusic.analysis import analyze_signal
from tests.conftest import clicks, tones


@pytest.fixture(scope="module")
def analysis():
    a = analyze_signal(tones([261.6, 329.6, 392.0], 70) + clicks(120, 70, 0.3))
    a.fingerprint = "00ff00ff00ff00ff"
    return a


def test_formats():
    assert poster.size_px("A4") == (2480, 3508)
    assert poster.size_px("A3") == (3508, 4961)
    assert poster.size_px("A4", landscape=True) == (3508, 2480)


def test_same_song_same_poster_variants_differ(analysis):
    one = poster.build(analysis, "T", "A", 1000, 1414)
    two = poster.build(analysis, "T", "A", 1000, 1414)
    other = poster.build(analysis, "T", "A", 1000, 1414, variant=1)
    assert one.shapes == two.shapes
    assert one.shapes != other.shapes


@pytest.mark.parametrize("style", list(poster.STYLES))
def test_every_style_renders(analysis, style):
    scene = poster.build(analysis, "Bardzo długi tytuł utworu, który musi się zmieścić na plakacie", "Ktoś",
                         1000, 1414, style)
    image = poster.render_image(scene, scale=0.3)
    assert image.size == (300, 424)
    assert len(image.getcolors(maxcolors=100000)) > 50  # gradient, góry, tekst – nie jednolite tło
    texts = [s for s in scene.shapes if isinstance(s, poster.Text)]
    assert any("BPM" in t.text for t in texts) and any("C major" == t.text for t in texts)
    assert any("KEY" == t.text for t in texts)
    title = next(t for t in texts if t.font == "bold")
    assert poster.text_width(title.text, "bold", title.size) <= scene.clip[2] + 1


def test_poster_texts_in_polish(analysis):
    from seethemusic import i18n
    i18n.set_language("pl")
    texts = [s.text for s in poster.build(analysis, "", "", 1000, 1414).shapes if isinstance(s, poster.Text)]
    assert {"C-dur", "TONACJA", "Bez tytułu", "SEE THE MUSIC · PLAKAT Z MUZYKI"} <= set(texts)


def test_svg_is_valid_and_has_fonts(analysis):
    svg = poster.render_svg(poster.build(analysis, "Tytuł & <coś>", "Wykonawca", 1000, 1414), 210, 297)
    root = ET.fromstring(svg)
    assert root.get("width") == "210mm"
    assert "@font-face" in svg and "Tytuł &amp; &lt;coś&gt;" in svg


def test_export_png_pdf_svg(analysis, tmp_path):
    scene = poster.build(analysis, "Tytuł", "Wykonawca", *poster.size_px("A4"))
    png = poster.export(scene, tmp_path / "p.png", "A4")
    with Image.open(png) as img:
        assert img.size == (2480, 3508) and round(img.info["dpi"][0]) == 300
    assert poster.export(scene, tmp_path / "p.pdf", "A4").read_bytes().startswith(b"%PDF")
    assert poster.export(scene, tmp_path / "p.svg", "A4").read_text(encoding="utf-8").startswith("<svg")
