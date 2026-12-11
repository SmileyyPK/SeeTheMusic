"""Plakat: „krajobraz” utworu.

Oś czasu utworu biegnie od lewej do prawej. Warstwy gór budują pasma częstotliwości: z tyłu wysokie tony
(ostre, poszarpane), z przodu bas (ciężki i szeroki). Kolory wynikają z tonacji (koło kwintowe → odcień)
i nastroju (radość rozjaśnia, energia nasyca), słońce stoi w najgłośniejszym momencie, a jego wielkość
zależy od tempa. Na dole są tytuł, wykonawca i dane utworu.

Plakat jest najpierw opisany jako lista prostych kształtów (Scene), a potem rysowany dwa razy:
do obrazu (Pillow → PNG/PDF) i do wektorowego SVG. Dzięki temu oba wyglądają tak samo.
"""

from __future__ import annotations

import base64
import colorsys
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Union

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .analysis import Analysis
from .i18n import t as tr  # „t” to w tym pliku zmienna (0–1)

FONTS = Path(__file__).resolve().parent / "assets" / "fonts"
FONT_FILES = {"bold": "SpaceGrotesk-Bold.ttf", "medium": "SpaceGrotesk-Medium.ttf", "mono": "JetBrainsMono-Medium.ttf"}
FONT_FAMILIES = {"bold": ("Space Grotesk", 700), "medium": ("Space Grotesk", 500), "mono": ("JetBrains Mono", 500)}

FORMATS = {  # nazwa → (szerokość, wysokość) w mm
    "A4": (210, 297),
    "A3": (297, 420),
    "A2": (420, 594),
    "50×70": (500, 700),
}
STYLES = ("auto", "noc", "papier", "neon")  # nazwy: i18n "style.<klucz>"
DPI = 300


# ---------- kształty ----------

Color = tuple[int, int, int]


@dataclass
class Gradient:
    x: float
    y: float
    w: float
    h: float
    top: Color
    bottom: Color


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float
    fill: Color


@dataclass
class Polygon:
    points: list[tuple[float, float]]
    fill: Color
    opacity: float = 1.0


@dataclass
class Circle:
    cx: float
    cy: float
    r: float
    fill: Optional[Color] = None
    stroke: Optional[Color] = None
    width: float = 0.0
    opacity: float = 1.0


@dataclass
class Line:
    points: list[tuple[float, float]]
    stroke: Color
    width: float
    opacity: float = 1.0


@dataclass
class Text:
    x: float
    y: float  # linia bazowa
    text: str
    font: str  # bold | medium | mono
    size: float
    fill: Color
    anchor: str = "start"  # start | end
    spacing: float = 0.0  # odstęp między literami (w ułamku rozmiaru)


Shape = Union[Gradient, Rect, Polygon, Circle, Line, Text]


@dataclass
class Scene:
    width: float
    height: float
    background: Color
    shapes: list[Shape] = field(default_factory=list)
    clip: Optional[tuple[float, float, float, float]] = None  # pole grafiki (x, y, w, h)

    def add(self, shape: Shape) -> Shape:
        self.shapes.append(shape)
        return shape


# ---------- kolory ----------

def hsl(h: float, s: float, l: float) -> Color:
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, min(max(l, 0), 1), min(max(s, 0), 1))
    return round(r * 255), round(g * 255), round(b * 255)


def mix(a: Color, b: Color, t: float) -> Color:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))  # type: ignore[return-value]


def hex_color(c: Color) -> str:
    return "#{:02x}{:02x}{:02x}".format(*c)


@dataclass
class Palette:
    sky_top: Color
    sky_bottom: Color
    sun: Color
    far: Color  # najdalsze góry
    near: Color  # najbliższe góry
    stars: Color
    paper: Color  # tło plakatu pod grafiką
    ink: Color  # główny tekst
    muted: Color  # drobny tekst
    accent: Color
    outline: Optional[Color] = None  # styl Neon: świecące krawędzie gór


def warm(hue: float, amount: float = 0.6) -> float:
    """Przesuwa odcień w stronę ciepłego pomarańczu (słońce zawsze ma wyglądać jak słońce)."""
    diff = ((30 - hue + 180) % 360) - 180
    return hue + diff * amount


def key_hue(a: Analysis) -> float:
    """Koło kwintowe: sąsiednie tonacje mają podobne kolory (C = czerwień, G = pomarańcz…)."""
    fifths = (a.key * 7) % 12
    return fifths * 30 + (-18 if a.minor else 0)


def palette(a: Analysis, style: str) -> Palette:
    hue = key_hue(a)
    if style == "noc":
        return Palette(sky_top=(7, 7, 8), sky_bottom=(38, 9, 12), sun=(255, 42, 61), far=(74, 18, 26),
                       near=(10, 10, 12), stars=(255, 214, 200), paper=(7, 7, 8), ink=(245, 245, 246),
                       muted=(161, 161, 170), accent=(255, 42, 61))
    if style == "papier":
        sat = 0.25 + 0.3 * a.arousal
        return Palette(sky_top=(243, 237, 225), sky_bottom=hsl(hue + 15, sat, 0.84), sun=hsl(warm(hue + 25), 0.8, 0.56),
                       far=hsl(hue, sat * 0.8, 0.72), near=hsl(hue - 10, sat, 0.18), stars=hsl(hue, 0.3, 0.6),
                       paper=(243, 237, 225), ink=(28, 28, 31), muted=(110, 106, 98), accent=hsl(warm(hue + 25), 0.8, 0.45))
    if style == "neon":
        return Palette(sky_top=(5, 6, 15), sky_bottom=hsl(hue + 200, 0.6, 0.16), sun=hsl(hue + 300, 0.95, 0.62),
                       far=hsl(hue + 200, 0.55, 0.22), near=(6, 7, 16), stars=(200, 240, 255), paper=(5, 6, 15),
                       ink=(232, 246, 255), muted=(140, 160, 190), accent=hsl(hue + 300, 0.95, 0.62),
                       outline=hsl(hue + 180, 0.95, 0.6))
    # Auto: radość rozjaśnia niebo, energia nasyca kolory, moll przyciemnia.
    sat = 0.3 + 0.45 * a.arousal
    light = 0.12 + 0.28 * a.valence
    return Palette(sky_top=hsl(hue + 200, sat * 0.6, light * 0.45), sky_bottom=hsl(hue + 15, sat, light + 0.25),
                   sun=hsl(warm(hue + 35), 0.88, 0.6 + 0.12 * a.valence), far=hsl(hue, sat * 0.85, light + 0.12),
                   near=hsl(hue - 20, sat * 0.7, 0.05 + 0.06 * a.valence), stars=hsl(hue + 40, 0.5, 0.88),
                   paper=hsl(hue - 20, sat * 0.5, 0.05 + 0.04 * a.valence), ink=(245, 245, 246),
                   muted=hsl(hue, 0.15, 0.68), accent=hsl(warm(hue + 35), 0.88, 0.62))


# ---------- czcionki i pomiar tekstu ----------

_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(kind: str, size: float) -> ImageFont.FreeTypeFont:
    key = (kind, max(1, round(size)))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(str(FONTS / FONT_FILES[kind]), key[1])
    return _font_cache[key]


def text_width(text: str, kind: str, size: float, spacing: float = 0.0) -> float:
    return font(kind, size).getlength(text) + spacing * size * max(0, len(text) - 1)


def fit_size(text: str, kind: str, size: float, max_width: float) -> float:
    while size > 8 and text_width(text, kind, size) > max_width:
        size *= 0.94
    return size


def ellipsize(text: str, kind: str, size: float, max_width: float) -> str:
    if text_width(text, kind, size) <= max_width:
        return text
    while text and text_width(text + "…", kind, size) > max_width:
        text = text[:-1]
    return text.rstrip() + "…"


# ---------- budowanie plakatu ----------

def _curve(values: list[float], points: int) -> np.ndarray:
    v = np.asarray(values or [0.5], dtype=float)
    return np.interp(np.linspace(0, len(v) - 1, points), np.arange(len(v)), v)


def build(a: Analysis, title: str, artist: str, width: float, height: float, style: str = "auto",
          variant: int = 0) -> Scene:
    """Plakat jako lista kształtów; `variant` zmienia szczegóły (gwiazdy, fakturę gór), nie dane."""
    p = palette(a, style)
    rng = np.random.default_rng(int(a.fingerprint or "0", 16) + 7919 * variant)
    W, H = width, height
    m = W * 0.065
    art_x, art_y, art_w = m, m, W - 2 * m
    art_h = H * 0.70 - m
    scene = Scene(W, H, p.paper, clip=(art_x, art_y, art_w, art_h))
    scene.add(Rect(0, 0, W, H, p.paper))
    scene.add(Gradient(art_x, art_y, art_w, art_h, p.sky_top, p.sky_bottom))

    # Gwiazdy: im jaśniejsze brzmienie, tym więcej (w Papierze – drobna faktura).
    stars = int(25 + 190 * a.brightness)
    for _ in range(stars):
        x = art_x + rng.random() * art_w
        y = art_y + rng.random() ** 1.6 * art_h * 0.55
        r = W * (0.0008 + rng.random() ** 3 * 0.0026)
        scene.add(Circle(x, y, r, fill=p.stars, opacity=float(0.35 + 0.6 * rng.random())))

    # Słońce w najgłośniejszym momencie; wielkość z tempa, pierścienie z dynamiki.
    tempo_norm = min(max((a.tempo - 60) / 110, 0), 1)
    sun_r = art_w * (0.07 + 0.09 * tempo_norm)
    sun_x = art_x + art_w * (0.12 + 0.76 * a.peak)
    sun_y = art_y + art_h * (0.36 - 0.12 * a.valence)
    rings = 1 + round(a.dynamics * 4)
    for i in range(rings, 0, -1):
        scene.add(Circle(sun_x, sun_y, sun_r * (1 + 0.32 * i), stroke=p.sun, width=W * 0.0016,
                         opacity=0.5 / (i + 0.6)))
    scene.add(Circle(sun_x, sun_y, sun_r, fill=p.sun))

    # Góry: 6 warstw od najdalszej. Z tyłu wysokie tony, z przodu bas; amplituda z energii.
    layers = 6
    n = 220
    xs = np.linspace(art_x, art_x + art_w, n)
    bands = a.bands or {}
    high, mid, low = (_curve(bands.get(k, a.energy_curve), n) for k in ("high", "mid", "low"))
    energy = _curve(a.energy_curve, n)
    for i in range(layers):
        t = i / (layers - 1)  # 0 = najdalej, 1 = najbliżej
        source = (1 - t) ** 2 * high + 2 * t * (1 - t) * mid + t ** 2 * low
        source = 0.65 * source + 0.35 * energy
        # Faktura: kilka fal o losowej fazie, ostrzejsza z tyłu.
        texture = np.zeros(n)
        for k in range(1, 6):
            phase = rng.random() * 2 * math.pi
            texture += np.sin(np.linspace(0, k * (3 + 6 * (1 - t)) * math.pi, n) + phase) / k
        texture /= 2.3
        amplitude = art_h * (0.12 + 0.24 * a.energy) * (0.75 + 0.25 * (1 - t))
        base = art_y + art_h * (0.5 + 0.09 * i)
        ys = base - amplitude * (0.75 * source + 0.25 * (texture * (0.35 + 0.65 * (1 - t)) + 0.5))
        ys = np.minimum(ys, art_y + art_h)
        points = [(float(x), float(y)) for x, y in zip(xs, ys)]
        color = mix(p.far, p.near, t ** 0.85)
        scene.add(Polygon(points + [(art_x + art_w, art_y + art_h), (art_x, art_y + art_h)], color))
        if p.outline:
            scene.add(Line(points, p.outline, W * (0.0012 + 0.0012 * t), opacity=0.35 + 0.55 * t))

    # Oś czasu pod grafiką: kreska na każdą minutę, drobne kreski co takt (4 uderzenia).
    axis_y = art_y + art_h + H * 0.018
    scene.add(Line([(art_x, axis_y), (art_x + art_w, axis_y)], p.muted, W * 0.0008, opacity=0.6))
    bar = 4 * 60 / max(a.tempo, 1)
    bars = int(a.duration / bar) if a.duration else 0
    if 0 < bars <= 400:
        for b in range(bars + 1):
            x = art_x + art_w * (b * bar / a.duration)
            scene.add(Line([(x, axis_y), (x, axis_y + H * 0.0035)], p.muted, W * 0.0005, opacity=0.45))
    minutes = int(a.duration // 60)
    for minute in range(minutes + 1):
        x = art_x + art_w * (minute * 60 / a.duration) if a.duration else art_x
        scene.add(Line([(x, axis_y - H * 0.004), (x, axis_y + H * 0.008)], p.muted, W * 0.0012))
        scene.add(Text(x + W * 0.004, axis_y + H * 0.02, f"{minute}:00", "mono", W * 0.0125, p.muted))
    scene.add(Text(art_x + art_w, axis_y + H * 0.02, a.duration_text, "mono", W * 0.0125, p.muted, anchor="end"))

    # Tytuł, wykonawca i dane.
    top = H * 0.70 + H * 0.06
    title_text = title or tr("poster.untitled")
    size = fit_size(title_text, "bold", W * 0.085, art_w)
    scene.add(Text(art_x, top + size * 0.8, ellipsize(title_text, "bold", size, art_w), "bold", size, p.ink))
    y = top + size * 0.8 + W * 0.05
    if artist:
        scene.add(Text(art_x, y, ellipsize(artist, "medium", W * 0.034, art_w), "medium", W * 0.034, p.muted))
    stats = [(tr("stat.tempo"), f"{a.tempo:.0f} BPM"), (tr("stat.key"), a.key_name),
             (tr("stat.energy"), f"{round(a.energy * 100)}%"), (tr("stat.mood"), a.mood_name),
             (tr("stat.time"), a.duration_text)]
    stat_y = H - m - H * 0.035
    col = art_w / len(stats)
    scene.add(Line([(art_x, stat_y - H * 0.05), (art_x + art_w, stat_y - H * 0.05)], p.accent, W * 0.0018))
    for i, (label, value) in enumerate(stats):
        x = art_x + i * col
        scene.add(Text(x, stat_y - H * 0.022, label.upper(), "mono", W * 0.0135, p.muted, spacing=0.12))
        vsize = fit_size(value, "bold", W * 0.03, col - W * 0.012)
        scene.add(Text(x, stat_y + H * 0.008, value, "bold", vsize, p.ink))
    scene.add(Text(art_x, H - m * 0.45, tr("poster.footer"), "mono", W * 0.0105, p.muted, spacing=0.14))
    scene.add(Text(art_x + art_w, H - m * 0.45, a.mood_description.upper(), "mono", W * 0.0105, p.accent,
                   anchor="end", spacing=0.14))
    return scene


def size_px(format_name: str, landscape: bool = False) -> tuple[int, int]:
    w_mm, h_mm = FORMATS[format_name]
    w, h = round(w_mm / 25.4 * DPI), round(h_mm / 25.4 * DPI)
    return (h, w) if landscape else (w, h)


# ---------- rysowanie: Pillow ----------

def render_image(scene: Scene, scale: float = 1.0, supersample: Optional[int] = None) -> Image.Image:
    """Obraz RGB. `supersample` rysuje większy obraz i zmniejsza go – gładkie krawędzie."""
    out_w, out_h = round(scene.width * scale), round(scene.height * scale)
    if supersample is None:
        supersample = 2 if out_w * out_h <= 20_000_000 else 1
    s = scale * supersample
    w, h = round(scene.width * s), round(scene.height * s)
    img = Image.new("RGB", (w, h), scene.background)
    clip_mask = None
    if scene.clip:
        cx, cy, cw, ch = scene.clip
        clip_mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(clip_mask).rectangle((cx * s, cy * s, (cx + cw) * s, (cy + ch) * s), fill=255)

    def layer(opacity: float, clipped: bool, painter) -> None:
        overlay = Image.new("L", (w, h), 0)
        painter(ImageDraw.Draw(overlay))
        if opacity < 1:
            overlay = overlay.point(lambda v: round(v * opacity))
        if clipped and clip_mask is not None:
            overlay = Image.composite(overlay, Image.new("L", (w, h), 0), clip_mask)
        return overlay

    for shape in scene.shapes:
        if isinstance(shape, Rect):
            ImageDraw.Draw(img).rectangle((shape.x * s, shape.y * s, (shape.x + shape.w) * s, (shape.y + shape.h) * s),
                                          fill=shape.fill)
        elif isinstance(shape, Gradient):
            draw = ImageDraw.Draw(img)
            y0, y1 = round(shape.y * s), round((shape.y + shape.h) * s)
            for y in range(y0, y1):
                c = mix(shape.top, shape.bottom, (y - y0) / max(1, y1 - y0 - 1))
                draw.line((shape.x * s, y, (shape.x + shape.w) * s, y), fill=c)
        elif isinstance(shape, Text):
            f = font(shape.font, shape.size * s)
            x = shape.x * s
            if shape.anchor == "end":
                x -= text_width(shape.text, shape.font, shape.size * s, shape.spacing)
            draw = ImageDraw.Draw(img)
            if shape.spacing:
                for ch_ in shape.text:
                    draw.text((x, shape.y * s), ch_, font=f, fill=shape.fill, anchor="ls")
                    x += f.getlength(ch_) + shape.spacing * shape.size * s
            else:
                draw.text((x, shape.y * s), shape.text, font=f, fill=shape.fill, anchor="ls")
        else:
            clipped = scene.clip is not None and not isinstance(shape, Line) or (
                isinstance(shape, Line) and len(shape.points) > 2)
            if isinstance(shape, Polygon):
                pts = [(x * s, y * s) for x, y in shape.points]
                mask = layer(shape.opacity, clipped, lambda d: d.polygon(pts, fill=255))
                fill = shape.fill
            elif isinstance(shape, Circle):
                box = ((shape.cx - shape.r) * s, (shape.cy - shape.r) * s,
                       (shape.cx + shape.r) * s, (shape.cy + shape.r) * s)
                if shape.fill is not None:
                    mask = layer(shape.opacity, clipped, lambda d: d.ellipse(box, fill=255))
                    fill = shape.fill
                else:
                    width = max(1, round(shape.width * s))
                    mask = layer(shape.opacity, clipped, lambda d: d.ellipse(box, outline=255, width=width))
                    fill = shape.stroke
            else:  # Line
                pts = [(x * s, y * s) for x, y in shape.points]
                width = max(1, round(shape.width * s))
                mask = layer(shape.opacity, clipped, lambda d: d.line(pts, fill=255, width=width, joint="curve"))
                fill = shape.stroke
            img.paste(Image.new("RGB", (w, h), fill), (0, 0), mask)
    if supersample > 1:
        img = img.resize((out_w, out_h), Image.LANCZOS)
    return img


# ---------- rysowanie: SVG ----------

def _font_faces() -> str:
    rules = []
    for kind, (family, weight) in FONT_FAMILIES.items():
        data = base64.b64encode((FONTS / FONT_FILES[kind]).read_bytes()).decode("ascii")
        rules.append(f"@font-face{{font-family:'{family}';font-weight:{weight};"
                     f"src:url(data:font/ttf;base64,{data}) format('truetype');}}")
    return "".join(rules)


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render_svg(scene: Scene, width_mm: Optional[float] = None, height_mm: Optional[float] = None) -> str:
    """Wektorowe SVG (czcionki osadzone w pliku) – do druku w dowolnym rozmiarze."""
    W, H = scene.width, scene.height
    size = (f'width="{width_mm}mm" height="{height_mm}mm"' if width_mm and height_mm
            else f'width="{W:.0f}" height="{H:.0f}"')
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" {size}>',
           f"<defs><style>{_font_faces()}</style>"]
    grads = 0
    for shape in scene.shapes:
        if isinstance(shape, Gradient):
            out.append(f'<linearGradient id="g{grads}" x1="0" y1="0" x2="0" y2="1">'
                       f'<stop offset="0" stop-color="{hex_color(shape.top)}"/>'
                       f'<stop offset="1" stop-color="{hex_color(shape.bottom)}"/></linearGradient>')
            grads += 1
    if scene.clip:
        cx, cy, cw, ch = scene.clip
        out.append(f'<clipPath id="art"><rect x="{cx:.2f}" y="{cy:.2f}" width="{cw:.2f}" height="{ch:.2f}"/></clipPath>')
    out.append("</defs>")
    grads = 0
    in_clip = False

    def clip_on(on: bool) -> None:
        nonlocal in_clip
        if on and not in_clip and scene.clip:
            out.append('<g clip-path="url(#art)">')
            in_clip = True
        elif not on and in_clip:
            out.append("</g>")
            in_clip = False

    for shape in scene.shapes:
        if isinstance(shape, Rect):
            clip_on(False)
            out.append(f'<rect x="{shape.x:.2f}" y="{shape.y:.2f}" width="{shape.w:.2f}" height="{shape.h:.2f}" '
                       f'fill="{hex_color(shape.fill)}"/>')
        elif isinstance(shape, Gradient):
            clip_on(False)
            out.append(f'<rect x="{shape.x:.2f}" y="{shape.y:.2f}" width="{shape.w:.2f}" height="{shape.h:.2f}" '
                       f'fill="url(#g{grads})"/>')
            grads += 1
        elif isinstance(shape, Polygon):
            clip_on(True)
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in shape.points)
            out.append(f'<polygon points="{pts}" fill="{hex_color(shape.fill)}" fill-opacity="{shape.opacity:.3f}"/>')
        elif isinstance(shape, Circle):
            clip_on(True)
            if shape.fill is not None:
                out.append(f'<circle cx="{shape.cx:.1f}" cy="{shape.cy:.1f}" r="{shape.r:.2f}" '
                           f'fill="{hex_color(shape.fill)}" fill-opacity="{shape.opacity:.3f}"/>')
            else:
                out.append(f'<circle cx="{shape.cx:.1f}" cy="{shape.cy:.1f}" r="{shape.r:.2f}" fill="none" '
                           f'stroke="{hex_color(shape.stroke)}" stroke-width="{shape.width:.2f}" '
                           f'stroke-opacity="{shape.opacity:.3f}"/>')
        elif isinstance(shape, Line):
            clip_on(len(shape.points) > 2)
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in shape.points)
            out.append(f'<polyline points="{pts}" fill="none" stroke="{hex_color(shape.stroke)}" '
                       f'stroke-width="{shape.width:.2f}" stroke-opacity="{shape.opacity:.3f}" '
                       f'stroke-linejoin="round" stroke-linecap="round"/>')
        elif isinstance(shape, Text):
            clip_on(False)
            family, weight = FONT_FAMILIES[shape.font]
            anchor = ' text-anchor="end"' if shape.anchor == "end" else ""
            spacing = f' letter-spacing="{shape.spacing * shape.size:.2f}"' if shape.spacing else ""
            out.append(f'<text x="{shape.x:.1f}" y="{shape.y:.1f}" font-family="{family}" font-weight="{weight}" '
                       f'font-size="{shape.size:.2f}" fill="{hex_color(shape.fill)}"{anchor}{spacing}>'
                       f"{_esc(shape.text)}</text>")
    clip_on(False)
    out.append("</svg>")
    return "\n".join(out)


# ---------- zapis ----------

def export(scene: Scene, path: Path, format_name: str, landscape: bool = False) -> Path:
    """PNG i PDF w 300 dpi albo SVG (wektorowo), zależnie od rozszerzenia pliku."""
    path = Path(path)
    suffix = path.suffix.lower()
    w_mm, h_mm = FORMATS[format_name]
    if landscape:
        w_mm, h_mm = h_mm, w_mm
    if suffix == ".svg":
        path.write_text(render_svg(scene, w_mm, h_mm), encoding="utf-8")
        return path
    img = render_image(scene)
    if suffix == ".pdf":
        img.save(path, "PDF", resolution=DPI)
    else:
        img.save(path.with_suffix(".png") if suffix != ".png" else path, "PNG", dpi=(DPI, DPI), optimize=False)
    return path
