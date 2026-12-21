"""Optional asset maintenance only. Generates crisp 1280x720 source-led editorial diagrams as WebP."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent.parent
out_dir = root / 'public' / 'assets'
out_dir.mkdir(parents=True, exist_ok=True)

# 2x supersampled canvas -> downsampled with LANCZOS to 1280x720
W, H = 2560, 1440
OUT_W, OUT_H = 1280, 720

BG_TOP = (12, 18, 20)
BG_BOT = (19, 31, 34)
PANEL = '#172326'
PANEL_ALT = '#1d2b2e'
PANEL_DARK = '#121b1e'
LINE = '#324241'
LINE_STRONG = '#4c5f5a'
GOLD = '#d5b779'
GOLD_BRIGHT = '#f0dfbb'
GOLD_DIM = '#7a6946'
TEXT = '#edf0e9'
MUTED = '#b8c4bf'
SOFT = '#8c9c96'
TEAL = '#243a37'
TEAL_BRIGHT = '#47766e'
GREEN_BADGE_BG = '#21352d'
GREEN_BADGE_TX = '#b8d7bc'
AMBER_BADGE_BG = '#342c1d'
AMBER_BADGE_TX = '#f0d49a'
MUTED_BADGE_BG = '#222b2e'
MUTED_BADGE_TX = '#b0bcba'


def font(size: int, bold: bool = False, serif: bool = False) -> ImageFont.FreeTypeFont:
    win = Path('C:/Windows/Fonts')
    linux = Path('/usr/share/fonts/truetype/dejavu')
    if serif:
        candidates = [
            win / ('georgiab.ttf' if bold else 'georgia.ttf'),
            linux / ('DejaVuSerif-Bold.ttf' if bold else 'DejaVuSerif.ttf'),
        ]
    else:
        candidates = [
            win / ('arialbd.ttf' if bold else 'arial.ttf'),
            linux / ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),
        ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ''
    for word in words:
        test = (cur + ' ' + word).strip()
        if draw.textlength(test, font=fnt) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, fnt, fill, max_w: int, line_gap: int = 10) -> int:
    lines = wrap_text(draw, text, fnt, max_w)
    bbox = draw.textbbox((0, 0), 'Ag', font=fnt)
    lh = (bbox[3] - bbox[1]) + line_gap
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def new_canvas(eyebrow: str, title: str, footer_right: str):
    im = Image.new('RGB', (W, H), BG_TOP)
    d = ImageDraw.Draw(im)
    # Vertical subtle gradient
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t)
        d.line((0, y, W, y), fill=(r, g, b))
    # Subtle architectural vertical guides
    for x in range(120, W, 240):
        d.line((x, 0, x, H), fill='#152124', width=2)
    # Top accent bar
    d.rectangle((0, 0, W, 10), fill=GOLD)
    # Header block
    d.rectangle((110, 82, 166, 88), fill=GOLD)
    d.text((184, 68), eyebrow.upper(), font=font(28, bold=True), fill=GOLD)
    d.text((110, 118), title, font=font(68, bold=False, serif=True), fill=GOLD_BRIGHT)
    d.line((110, 224, W - 110, 224), fill=LINE, width=2)
    # Footer bar
    d.line((110, H - 108, W - 110, H - 108), fill=LINE, width=2)
    d.text((110, H - 82), 'NEW DAWN / LOL  ·  ORIGINAL SOURCE-LED DIAGRAM', font=font(24, bold=True), fill=SOFT)
    rw = d.textlength(footer_right, font=font(24))
    d.text((W - 110 - rw, H - 82), footer_right, font=font(24), fill=MUTED)
    return im, d


def pill(d: ImageDraw.ImageDraw, x: int, y: int, label: str, bg: str, fg: str, fnt=None) -> int:
    fnt = fnt or font(24, bold=True)
    tw = d.textlength(label, font=fnt)
    pad_x, pad_y = 22, 10
    d.rounded_rectangle((x, y, x + tw + pad_x * 2, y + 48), radius=8, fill=bg)
    d.text((x + pad_x, y + pad_y), label, font=fnt, fill=fg)
    return int(x + tw + pad_x * 2)


def save_webp(im: Image.Image, filename: str):
    target = out_dir / filename
    im.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS).save(target, format='WEBP', quality=90, method=6)
    print(f'{target} ({target.stat().st_size} bytes)')


# 1. Release Roadmap Diagram
def make_release_roadmap():
    im, d = new_canvas(
        'RELEASE TIMELINE / MILESTONES SEPARATED',
        'New Dawn: Reveal, Playtesting and 2027 Launch Window',
        'Sources: Riot League News & Season 1 2027 TL;DW',
    )
    # Callout strip
    d.rounded_rectangle((110, 260, W - 110, 344), radius=10, fill=PANEL_ALT, outline=GOLD_DIM, width=2)
    pill(d, 136, 278, 'KEY DISTINCTION', AMBER_BADGE_BG, AMBER_BADGE_TX)
    d.text(
        (416, 286),
        'January 2027 brings Season 1 gameplay changes and the New Dawn reveal — not the New Dawn launch.',
        font=font(30, bold=True),
        fill=TEXT,
    )

    # Rail
    rail_y = 456
    nodes_x = [380, 960, 1540, 2120]
    d.line((nodes_x[0], rail_y, nodes_x[-1], rail_y), fill=GOLD_DIM, width=6)
    d.line((nodes_x[0], rail_y, nodes_x[1], rail_y), fill=GOLD, width=6)

    stages = [
        (
            '2026-11-14',
            'First Look',
            'PUBLISHED',
            GREEN_BADGE_BG,
            GREEN_BADGE_TX,
            GOLD,
            'Official teaser drops in League news, setting a January reveal and later-2027 release window.',
        ),
        (
            'JANUARY 2027',
            'Full Reveal',
            'PLANNED',
            AMBER_BADGE_BG,
            AMBER_BADGE_TX,
            GOLD,
            'Early January reveal replaces the usual Season Start moment. No exact broadcast day given.',
        ),
        (
            'POST-REVEAL',
            'Playtesting',
            'RELATIVE WINDOW',
            MUTED_BADGE_BG,
            MUTED_BADGE_TX,
            LINE_STRONG,
            'Scheduled shortly after the reveal. Calendar date, region scope and access rules remain open.',
        ),
        (
            'LATER IN 2027',
            'Launch Window',
            'DAY UNANNOUNCED',
            AMBER_BADGE_BG,
            AMBER_BADGE_TX,
            GOLD,
            'Paired with the Season Start cinematic later in 2027. No exact launch month, patch or clock.',
        ),
    ]

    card_w = 530
    for i, (dt, heading, status, bg, fg, border, desc) in enumerate(stages):
        cx = nodes_x[i]
        # Node
        d.ellipse((cx - 32, rail_y - 32, cx + 32, rail_y + 32), fill=BG_TOP, outline=GOLD if i != 2 else LINE_STRONG, width=6)
        d.ellipse((cx - 14, rail_y - 14, cx + 14, rail_y + 14), fill=GOLD if i == 0 else (GOLD_BRIGHT if i in (1, 3) else SOFT))
        num_lbl = f'0{i + 1}'
        nw = d.textlength(num_lbl, font=font(28, bold=True))
        d.text((cx - nw / 2, rail_y - 82), num_lbl, font=font(28, bold=True), fill=GOLD)

        # Card below rail
        x0 = cx - card_w // 2
        y0 = 540
        x1 = x0 + card_w
        y1 = 1160
        d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=PANEL, outline=border, width=3)
        d.text((x0 + 36, y0 + 38), dt, font=font(28, bold=True), fill=GOLD)
        d.text((x0 + 36, y0 + 88), heading, font=font(48, serif=True), fill=TEXT)
        pill(d, x0 + 36, y0 + 168, status, bg, fg, font(23, bold=True))
        d.line((x0 + 36, y0 + 248, x1 - 36, y0 + 248), fill=LINE, width=2)
        draw_wrapped(d, x0 + 36, y0 + 282, desc, font(33), MUTED, card_w - 72, line_gap=16)

    save_webp(im, 'diagram-release-roadmap.webp')


# 2. Update vs Sequel Diagram
def make_update_vs_sequel():
    im, d = new_canvas(
        'NAME & CONTINUITY CHECK / UPDATE VS SEQUEL',
        'Is New Dawn "League of Legends 2"? Confirmed Facts vs Shorthand',
        'Source: Riot Meddler Clarification (Nov 16, 2026)',
    )
    left_x0, left_x1 = 110, 1245
    right_x0, right_x1 = 1315, W - 110
    top_y, bot_y = 266, 1270

    # Left card: Confirmed
    d.rounded_rectangle((left_x0, top_y, left_x1, bot_y), radius=16, fill=PANEL, outline=GOLD, width=3)
    pill(d, left_x0 + 42, top_y + 38, 'CONFIRMED BY RIOT', GREEN_BADGE_BG, GREEN_BADGE_TX)
    d.text((left_x0 + 42, top_y + 106), 'New Dawn: Major League Update', font=font(48, serif=True), fill=GOLD_BRIGHT)
    d.line((left_x0 + 42, top_y + 186, left_x1 - 42, top_y + 186), fill=LINE, width=2)

    confirmed_items = [
        ('Same Game, Update Label', 'New Dawn names the 2027 update — not a permanent rename of League of Legends.'),
        ('Champions & Skins Carry Over', 'Current champions and cosmetics remain usable after New Dawn launches.'),
        ('Upgraded Hextech Engine', 'Built on an upgraded version of League’s existing Hextech engine.'),
        ('Runes + Keystone Remain', 'Players still select runes and a Keystone while the system is streamlined.'),
    ]
    y = top_y + 220
    for head, desc in confirmed_items:
        d.rounded_rectangle((left_x0 + 42, y, left_x1 - 42, y + 170), radius=10, fill=PANEL_ALT, outline=LINE, width=2)
        d.ellipse((left_x0 + 68, y + 34, left_x0 + 114, y + 80), fill=GREEN_BADGE_BG, outline=GOLD, width=2)
        d.text((left_x0 + 80, y + 40), '+', font=font(32, bold=True), fill=GOLD_BRIGHT)
        d.text((left_x0 + 140, y + 24), head, font=font(32, bold=True), fill=TEXT)
        draw_wrapped(d, left_x0 + 140, y + 72, desc, font(26), MUTED, (left_x1 - left_x0) - 210, line_gap=8)
        y += 192

    # Right card: Not Announced
    d.rounded_rectangle((right_x0, top_y, right_x1, bot_y), radius=16, fill=PANEL_DARK, outline=LINE_STRONG, width=3)
    pill(d, right_x0 + 42, top_y + 38, 'NOT ANNOUNCED / SHORTHAND', MUTED_BADGE_BG, MUTED_BADGE_TX)
    d.text((right_x0 + 42, top_y + 106), 'Standalone "LoL 2" Sequel', font=font(48, serif=True), fill=TEXT)
    d.line((right_x0 + 42, top_y + 186, right_x1 - 42, top_y + 186), fill=LINE, width=2)

    not_items = [
        ('No Separate Game Announced', '"LoL 2" is community shorthand, not an announced standalone product name.'),
        ('No New Storefront or Preorder', 'No standalone installer, paid purchase, or early-access key has been announced.'),
        ('No Blank-Slate Account Reset', 'Continuity statements do not require rebuilding a champion or skin collection.'),
        ('No Confirmed Engine Switch', 'Claims of a move to a completely different engine conflict with Riot’s update.'),
    ]
    y = top_y + 220
    for head, desc in not_items:
        d.rounded_rectangle((right_x0 + 42, y, right_x1 - 42, y + 170), radius=10, fill='#151f22', outline='#283536', width=2)
        d.ellipse((right_x0 + 68, y + 34, right_x0 + 114, y + 80), fill='#262f31', outline=SOFT, width=2)
        d.text((right_x0 + 82, y + 36), '–', font=font(32, bold=True), fill=MUTED)
        d.text((right_x0 + 140, y + 24), head, font=font(32, bold=True), fill=TEXT)
        draw_wrapped(d, right_x0 + 140, y + 72, desc, font(26), SOFT, (right_x1 - right_x0) - 210, line_gap=8)
        y += 192

    save_webp(im, 'diagram-update-vs-sequel.webp')


# 3. Season 1 Plans vs New Dawn Update Diagram
def make_season1_vs_newdawn():
    im, d = new_canvas(
        'TWO SEPARATE MILESTONES / CHANGE SCOPE',
        'January 2027 Season 1 Plans vs Later New Dawn Launch',
        'Sources: Season 1 2027 TL;DW & Meddler Clarification',
    )
    # Left big container: January 2027 Season 1
    lx0, lx1 = 110, 1520
    rx0, rx1 = 1610, W - 110
    ty, by = 266, 1270

    d.rounded_rectangle((lx0, ty, lx1, by), radius=16, fill=PANEL, outline=TEAL_BRIGHT, width=3)
    pill(d, lx0 + 40, ty + 36, 'TRACK A · JANUARY 2027', GREEN_BADGE_BG, GREEN_BADGE_TX)
    d.text((lx0 + 40, ty + 104), 'Season 1 Gameplay Plans (Ahead of New Dawn)', font=font(44, serif=True), fill=TEXT)
    d.text((lx0 + 40, ty + 164), 'Intended to support League now and carry forward; announced plans, not final patch values.', font=font(26), fill=MUTED)

    sub_cards = [
        (
            'KEYSTONE RUNES',
            [
                'Kleptomancy — returns with a shop-discount loot reward.',
                'Titanborn — builds armor & MR in combat; max-stack shockwave.',
            ],
        ),
        (
            'ITEMS & RIFT SYSTEMS',
            [
                'On-hit overhaul — Terminus, Wit’s End, BotRK (loses slow) & Riftmaker.',
                'New items — Fatetaker, Lifebloom Crown & Gravescourge; Faelights removed.',
            ],
        ),
        (
            'RANKED & ARAM: MAYHEM',
            [
                'Ranked Rush — Iron IV visible reset (same MMR), Timeless Victorious skins.',
                'ARAM: Mayhem — overloaded Augments + community vote to bring back older ones.',
            ],
        ),
    ]
    sy = ty + 226
    for label, bullets in sub_cards:
        d.rounded_rectangle((lx0 + 40, sy, lx1 - 40, sy + 234), radius=12, fill=PANEL_ALT, outline=LINE, width=2)
        d.text((lx0 + 68, sy + 24), label, font=font(24, bold=True), fill=GOLD)
        by_cur = sy + 68
        for b in bullets:
            d.ellipse((lx0 + 70, by_cur + 12, lx0 + 84, by_cur + 26), fill=GOLD)
            by_cur = draw_wrapped(d, lx0 + 104, by_cur, b, font(27), TEXT, (lx1 - lx0) - 170, line_gap=8) + 12
        sy += 256

    # Bridge arrow between Track A and Track B
    mid_y = (ty + by) // 2
    d.polygon([(1532, mid_y - 24), (1596, mid_y), (1532, mid_y + 24)], fill=GOLD)

    # Right container: Later in 2027 New Dawn
    d.rounded_rectangle((rx0, ty, rx1, by), radius=16, fill=PANEL_DARK, outline=GOLD, width=3)
    pill(d, rx0 + 40, ty + 36, 'TRACK B · LATER IN 2027', AMBER_BADGE_BG, AMBER_BADGE_TX)
    d.text((rx0 + 40, ty + 104), 'New Dawn Update', font=font(44, serif=True), fill=GOLD_BRIGHT)
    d.text((rx0 + 40, ty + 164), 'Separate launch milestone paired with cinematic.', font=font(26), fill=MUTED)

    # Confirmed block
    d.rounded_rectangle((rx0 + 40, ty + 226, rx1 - 40, ty + 626), radius=12, fill=PANEL, outline=GOLD_DIM, width=2)
    d.text((rx0 + 68, ty + 252), 'CONFIRMED DIRECTION', font=font(24, bold=True), fill=GOLD)
    cy = ty + 300
    for item in [
        'Runes + Keystone remain (streamlined)',
        'Upgraded Hextech engine',
        'Current champions & skins stay usable',
        'Major update, not standalone LoL 2',
    ]:
        d.ellipse((rx0 + 70, cy + 12, rx0 + 84, cy + 26), fill=GOLD)
        cy = draw_wrapped(d, rx0 + 104, cy, item, font(28), TEXT, (rx1 - rx0) - 170, line_gap=8) + 18

    # Open block
    d.rounded_rectangle((rx0 + 40, ty + 654, rx1 - 40, by - 40), radius=12, fill='#141d20', outline=LINE, width=2)
    d.text((rx0 + 68, ty + 680), 'STILL UNANNOUNCED', font=font(24, bold=True), fill=SOFT)
    cy = ty + 728
    for item in [
        'Exact launch date & regional times',
        'Complete rune & champion numbers',
        'Final client specs & hardware targets',
    ]:
        d.ellipse((rx0 + 70, cy + 12, rx0 + 84, cy + 26), fill=SOFT)
        cy = draw_wrapped(d, rx0 + 104, cy, item, font(27), MUTED, (rx1 - rx0) - 170, line_gap=8) + 16

    save_webp(im, 'diagram-season1-vs-newdawn.webp')


# 4. Summoner's Rift Evidence Baseline Map Diagram
def make_rift_evidence():
    im, d = new_canvas(
        'MAP EVIDENCE BOUNDARIES / BASELINE VOCABULARY',
        'Summoner’s Rift: Current Baseline vs Unconfirmed New Dawn Rules',
        'Sources: Riot How to Play & Sheep Esports Preview Coverage',
    )
    # Left schematic square
    mx0, my0 = 110, 266
    msize = 1004
    mx1, my1 = mx0 + msize, my0 + msize
    d.rounded_rectangle((mx0, my0, mx1, my1), radius=18, fill='#121d1f', outline=LINE_STRONG, width=3)

    # Subtle internal map grid
    for step in range(1, 5):
        gx = mx0 + step * msize // 5
        gy = my0 + step * msize // 5
        d.line((gx, my0 + 24, gx, my1 - 24), fill='#1a282a', width=2)
        d.line((mx0 + 24, gy, mx1 - 24, gy), fill='#1a282a', width=2)

    pad_x = 104
    pad_top = 86
    pad_bot = 148
    left_l, right_l = mx0 + pad_x, mx1 - pad_x
    top_l, bot_l = my0 + pad_top, my1 - pad_bot

    # River diagonal (top-left to bottom-right)
    d.line((left_l + 44, top_l + 44, right_l - 44, bot_l - 44), fill='#1b393e', width=72)
    d.line((left_l + 44, top_l + 44, right_l - 44, bot_l - 44), fill='#29555c', width=18)

    # Outer lanes: Top lane & Bot lane
    lane_color = '#4a5a4e'
    d.line((left_l, bot_l, left_l, top_l, right_l, top_l), fill=lane_color, width=26, joint='curve')
    d.line((left_l, bot_l, right_l, bot_l, right_l, top_l), fill=lane_color, width=26, joint='curve')
    # Mid lane (bottom-left -> top-right)
    d.line((left_l, bot_l, right_l, top_l), fill=lane_color, width=26)

    # Jungle quadrant labels
    jf = font(23, bold=True)
    for jx, jy, txt in [
        (mx0 + 170, my0 + 440, 'JUNGLE'),
        (mx0 + 575, my0 + 190, 'JUNGLE'),
        (mx0 + 300, my0 + 705, 'JUNGLE'),
        (mx0 + 695, my0 + 515, 'JUNGLE'),
    ]:
        d.text((jx, jy), txt, font=jf, fill='#6d8a7e')

    # Lane labels
    d.rounded_rectangle((mx0 + 260, top_l - 28, mx0 + 460, top_l + 28), radius=8, fill=PANEL, outline=LINE, width=2)
    d.text((mx0 + 290, top_l - 15), 'TOP LANE', font=font(24, bold=True), fill=TEXT)

    mid_cx, mid_cy = (left_l + right_l) // 2, (top_l + bot_l) // 2
    d.rounded_rectangle((mid_cx - 100, mid_cy - 28, mid_cx + 100, mid_cy + 28), radius=8, fill=PANEL, outline=LINE, width=2)
    d.text((mid_cx - 68, mid_cy - 15), 'MID LANE', font=font(24, bold=True), fill=TEXT)

    d.rounded_rectangle((mx0 + 530, bot_l - 28, mx0 + 730, bot_l + 28), radius=8, fill=PANEL, outline=LINE, width=2)
    d.text((mx0 + 560, bot_l - 15), 'BOT LANE', font=font(24, bold=True), fill=TEXT)

    # Baron & Dragon pits
    bx, by_p = left_l + 230, top_l + 224
    d.ellipse((bx - 40, by_p - 40, bx + 40, by_p + 40), fill='#2c243b', outline=GOLD, width=4)
    d.text((bx - 15, by_p - 20), 'B', font=font(34, bold=True), fill=GOLD_BRIGHT)
    d.text((bx + 54, by_p - 15), 'BARON PIT', font=font(24, bold=True), fill=GOLD_BRIGHT)

    dx, dy_p = right_l - 230, bot_l - 224
    d.ellipse((dx - 40, dy_p - 40, dx + 40, dy_p + 40), fill='#3b2520', outline=GOLD, width=4)
    d.text((dx - 15, dy_p - 20), 'D', font=font(34, bold=True), fill=GOLD_BRIGHT)
    d.text((dx - 232, dy_p - 15), 'DRAGON PIT', font=font(24, bold=True), fill=GOLD_BRIGHT)

    # Blue / Red Nexus corners
    d.ellipse((left_l - 44, bot_l - 44, left_l + 44, bot_l + 44), fill='#1c3b4c', outline='#69a8c9', width=4)
    d.text((left_l - 29, bot_l - 14), 'BLUE', font=font(22, bold=True), fill=TEXT)
    d.ellipse((right_l - 44, top_l - 44, right_l + 44, top_l + 44), fill='#4a2323', outline='#c97369', width=4)
    d.text((right_l - 24, top_l - 14), 'RED', font=font(22, bold=True), fill=TEXT)

    # Explicit disclaimer ribbon inside schematic
    d.rounded_rectangle((mx0 + 28, my1 - 74, mx1 - 28, my1 - 22), radius=8, fill='#0d1517', outline=GOLD_DIM, width=2)
    note = 'CURRENT-GAME VOCABULARY SCHEMATIC · NOT MEASURED NEW DAWN GEOMETRY'
    nw = d.textlength(note, font=font(20, bold=True))
    d.text((mx0 + (msize - nw) / 2, my1 - 60), note, font=font(20, bold=True), fill=GOLD)

    # Right side cards
    rx0, rx1 = mx1 + 56, W - 110
    # Card 1: Reported
    d.rounded_rectangle((rx0, my0, rx1, my0 + 420), radius=16, fill=PANEL, outline=GOLD, width=3)
    pill(d, rx0 + 38, my0 + 36, 'PREVIEW REPORTING (ATTRIBUTED)', AMBER_BADGE_BG, AMBER_BADGE_TX)
    d.text((rx0 + 38, my0 + 102), 'Visual Elements Described', font=font(40, serif=True), fill=GOLD_BRIGHT)
    y = my0 + 174
    for line in [
        'Brighter, more detailed Summoner’s Rift scenery and lighting.',
        'Updated jungle areas and new-looking jungle creatures.',
        'Redesigned minion visual presentation across lanes.',
    ]:
        d.ellipse((rx0 + 42, y + 12, rx0 + 56, y + 26), fill=GOLD)
        y = draw_wrapped(d, rx0 + 76, y, line, font(28), TEXT, (rx1 - rx0) - 120, line_gap=8) + 18

    # Card 2: Unconfirmed
    c2y = my0 + 456
    d.rounded_rectangle((rx0, c2y, rx1, my1), radius=16, fill=PANEL_DARK, outline=LINE_STRONG, width=3)
    pill(d, rx0 + 38, c2y + 36, 'NOT YET CONFIRMED', MUTED_BADGE_BG, MUTED_BADGE_TX)
    d.text((rx0 + 38, c2y + 102), 'Playable Rules Still Open', font=font(40, serif=True), fill=TEXT)
    y = c2y + 174
    for line in [
        'Wall widths, dash clearances & terrain collision boundaries.',
        'Bush placement, vision edges & ward sightlines.',
        'Jungle camp layouts, spawn timers & monster XP/gold.',
        'Baron Nashor, Elemental Drake & Dragon Soul schedules.',
    ]:
        d.ellipse((rx0 + 42, y + 12, rx0 + 56, y + 26), fill=SOFT)
        y = draw_wrapped(d, rx0 + 76, y, line, font(28), MUTED, (rx1 - rx0) - 120, line_gap=8) + 18

    save_webp(im, 'diagram-rift-evidence.webp')


# 5. Evidence Ladder Diagram (Teaser / Countdowns / Rumors)
def make_evidence_ladder():
    im, d = new_canvas(
        'SOURCE VERIFICATION / READING TRAILERS & CLAIMS',
        'How to Weigh New Dawn Evidence: From Official Specs to Rumors',
        'Editorial standard: Facts first · Speculation labeled',
    )
    tiers = [
        (
            'TIER 1',
            'Official Riot News & Dev Updates',
            'STRONGEST',
            GREEN_BADGE_BG,
            GREEN_BADGE_TX,
            GOLD,
            PANEL_ALT,
            'Direct announcements on leagueoflegends.com (e.g., New Dawn hub, Season 1 TL;DW). Establishes official windows and named milestones.',
        ),
        (
            'TIER 2',
            'Named Developer Clarifications',
            'DIRECT CORRECTION',
            GREEN_BADGE_BG,
            GREEN_BADGE_TX,
            GOLD_DIM,
            PANEL,
            'Explicit statements from Riot leads (e.g., Meddler confirming runes stay, upgraded Hextech engine, skins usable, not LoL 2).',
        ),
        (
            'TIER 3',
            'Official Teaser Footage & Secondary Previews',
            'VISUAL CONTEXT ONLY',
            AMBER_BADGE_BG,
            AMBER_BADGE_TX,
            LINE_STRONG,
            '#152023',
            'Shows artistic direction and glimpses — never proves final patch values, collision walls, hardware specs or launch dates.',
        ),
        (
            'TIER 4',
            'Re-uploads, Unsourced Countdowns & Anonymous Leaks',
            'UNVERIFIED',
            MUTED_BADGE_BG,
            MUTED_BADGE_TX,
            LINE,
            PANEL_DARK,
            'Uploader headlines ("LoL 2", exact launch clocks, beta installers) belong to the uploader unless backed by Tier 1–2 proof.',
        ),
    ]

    x0, x1 = 110, W - 110
    y = 266
    row_h = 224
    gap = 32
    for idx, (tier, title, badge, bg, fg, border, fill, desc) in enumerate(tiers):
        # Subtle visual stepping indent on left bar width
        bar_w = 18
        d.rounded_rectangle((x0, y, x1, y + row_h), radius=14, fill=fill, outline=border, width=3)
        d.rounded_rectangle((x0, y, x0 + bar_w, y + row_h), radius=6, fill=GOLD if idx < 2 else (TEAL_BRIGHT if idx == 2 else SOFT))
        d.text((x0 + 52, y + 34), tier, font=font(26, bold=True), fill=GOLD if idx < 2 else SOFT)
        d.text((x0 + 210, y + 26), title, font=font(42, serif=True), fill=GOLD_BRIGHT if idx == 0 else TEXT)
        # Badge right-aligned
        bw = d.textlength(badge, font=font(22, bold=True)) + 44
        pill(d, int(x1 - 40 - bw), y + 30, badge, bg, fg, font(22, bold=True))
        d.line((x0 + 52, y + 98, x1 - 40, y + 98), fill=LINE, width=2)
        draw_wrapped(d, x0 + 52, y + 118, desc, font(28), MUTED, (x1 - x0) - 96, line_gap=8)
        y += row_h + gap

    save_webp(im, 'diagram-evidence-ladder.webp')


if __name__ == '__main__':
    make_release_roadmap()
    make_update_vs_sequel()
    make_season1_vs_newdawn()
    make_rift_evidence()
    make_evidence_ladder()
