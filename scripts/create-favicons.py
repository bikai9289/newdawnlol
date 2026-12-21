"""Optional asset maintenance only. Normal builds need Node, not Python/Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent.parent
BG = '#0c1214'
GOLD = '#d5b779'


def render_mark(size: int, rounded: bool = True, stroke_units: float = 3.0) -> Image.Image:
    oversample = 8
    canvas_size = size * oversample
    scale = canvas_size / 64.0
    im = Image.new('RGBA', (canvas_size, canvas_size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if rounded:
        d.rounded_rectangle(
            (0, 0, canvas_size - 1, canvas_size - 1),
            radius=round(14 * scale),
            fill=BG,
        )
    else:
        d.rectangle((0, 0, canvas_size - 1, canvas_size - 1), fill=BG)

    sw = max(1, round(stroke_units * scale))
    cx, cy, r = 32 * scale, 30 * scale, 18 * scale
    half_sw = sw / 2.0
    d.ellipse(
        (cx - r - half_sw, cy - r - half_sw, cx + r + half_sw, cy + r + half_sw),
        outline=GOLD,
        width=sw,
    )
    d.rectangle(
        (round(9 * scale), round(39 * scale), round(55 * scale), round(52 * scale)),
        fill=BG,
    )
    d.rectangle(
        (
            round(11 * scale),
            round(39 * scale - half_sw),
            round(53 * scale),
            round(39 * scale + half_sw),
        ),
        fill=GOLD,
    )

    return im.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    public = root / 'public'
    assets = public / 'assets'
    assets.mkdir(parents=True, exist_ok=True)

    favicon_48 = render_mark(48, rounded=True, stroke_units=3.2)
    favicon_48_path = assets / 'favicon-48.png'
    favicon_48.save(favicon_48_path, format='PNG', optimize=True)

    apple_touch = render_mark(180, rounded=False, stroke_units=3.0)
    apple_touch_path = assets / 'apple-touch-icon.png'
    apple_touch.convert('RGB').save(apple_touch_path, format='PNG', optimize=True)

    ico_images = [
        render_mark(48, rounded=True, stroke_units=3.2),
        render_mark(32, rounded=True, stroke_units=3.5),
        render_mark(16, rounded=True, stroke_units=4.2),
    ]
    ico_path = public / 'favicon.ico'
    ico_images[0].save(
        ico_path,
        format='ICO',
        sizes=[(48, 48), (32, 32), (16, 16)],
        append_images=ico_images[1:],
    )

    for target in (ico_path, favicon_48_path, apple_touch_path):
        print(f'{target} ({target.stat().st_size} bytes)')


if __name__ == '__main__':
    main()
