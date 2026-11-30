"""Printer paper's 1980s Mac layer. Everything here shows only on printer paper (Terminal + Light), through the selectors the builder
passes in. The icons, trash, bomb, wristwatch, Happy Mac, and banner clip art are the actual 1984 icons from your sheet,
for your own local use (see MAC). The arrow and hand pointers are drawn for SelfStart OS.

1. Mac icons: the actual 1984 icons (MAC, from your sheet), at true size where there's room, swapped in with a CSS mask.
2. Mac menus and windows: the menu inverts like a pulled-down menu, cards wear a striped title bar with a close box,
   dialogs get the double border of a Mac alert.
3. Pointers: the 1984 Mac arrow and a pointing hand on links, both at twice size, the hand wearing the 1984 watch icon
   across its wrist with its hands at the real time (redrawn each minute), and the Mac's wristwatch while something saves.
4. MacPaint pattern: every pile wears the same dotted fill across its top.
5. About SelfStart OS: under More, an About box with the Happy Mac and the signatures inside the case.
6. Trash: Done summary is Empty Trash, with the Mac's trash can, and a crumple on Done.
7. Alerts: when the helper can't save, a Mac alert with a bomb says so kindly. Form errors wear the bomb too.
8. Startup: the Happy Mac shows before the print screen, and Reboot plays a startup chord.
9. Banner: You're ON can print as a Print Shop style banner across connected sheets.
"""
import html
import json
from pathlib import Path

# ---------------------------------------------------------------------------------------------------------------- icons
# The actual 1984 Macintosh icons (Susan Kare's, Apple's), read from your sheet by scripts/make_mac_icons.py into
# scripts/assets/mac-icons/icons.json: 32 by 32 one-bit grids, for your own local use, gitignored, never published.
# you, 2026-11-21: icons drawn for SelfStart OS weren't it; use the real ones and make it feel authentic. So they only show
# where there's room for them at their true size (32 px, or 64 on the piles, never squeezed), and small icons in
# buttons and pills keep SelfStart OS's own line icons. Without the cache, everything keeps the line icons.
try:
    MAC = json.loads((Path(__file__).resolve().parent / "assets" / "mac-icons" / "icons.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    MAC = {}

# SelfStart OS icon name to the Mac icon that stands in for it, where there's room.
MAC_MAP = {
    "briefcase": "briefcase", "coffee": "apple-link", "people": "apple-link", "person": "apple-link",
    "feather": "new-text", "brush": "bucket", "heart": "mail-wings", "message": "mail-wings",
    "piles": "mac-happy", "sun": "mac-happy", "signpost": "hierarchy-stairs", "newspaper": "newspaper",
    "book": "library", "file": "file-text", "globe": "global", "timer": "watch", "checklist": "link-addresses",
    "review": "bulletin-board", "search": "view", "question": "prompt", "sketchbook": "new-graphic",
    "terminal": "mac-working", "settings": "command", "cog": "command",
}
# Where a Mac icon shows, and how big: true size only.
MAC_PLACES = {
    ".pile-icon > svg": 64,
    # Page headers (Weekly digest, Job search, People, Goals OS, ...) at 2x, like a big Finder icon beside the big title:
    # at 32 they looked broken next to it. Small marks and the dashboard's ringed greeting stay at 32.
    ".page-mark:not(.page-mark--ring) > svg": 64,
    ":is(.page-mark--ring, .focus-row .page-mark, .paper-desk-head .page-mark) > svg": 32,
    ".gh-ic > svg": 32, ".gh-ring-ic > svg": 32, ".day-tile > svg": 32,
}

# The size box in a window's bottom-right corner, and the rainbow Apple that starts the menu bar.
GROW = [
    "..........",
    ".#####....",
    ".#...#....",
    ".#...#####",
    ".#####...#",
    "....#....#",
    "....#....#",
    "....######",
    ".........."]
APPLE = ["....1..", "...1...", ".11.11.", "222222.", "33333..", "44444..", "555555.", ".66.66."]
APPLE_INKS = {"1": "#61bb46", "2": "#fdb827", "3": "#f5821f", "4": "#e03a3e", "5": "#963d97", "6": "#009ddc"}


def apple_menu():
    """The rainbow Apple as the menu bar's first item, a button that opens About SelfStart OS (printer paper only). Each stripe
    is its own row of pixels with --r, its place in the rainbow, so the stripes can cycle colors when pointed at."""
    rects = []
    for y, r in enumerate(APPLE):
        for x, c in enumerate(r):
            if c in APPLE_INKS:
                # The leaf (rows 0 and 1) stays still; each stripe row below gets its place, so the colors scroll down.
                style = f' style="--r: {y - 2}"' if y >= 2 else ""
                rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{APPLE_INKS[c]}"{style}/>')
    svg = (f'<svg viewBox="0 0 7 8" shape-rendering="crispEdges" aria-hidden="true" focusable="false">{"".join(rects)}</svg>')
    return f'<li class="paper-only apple-menu"><button type="button" class="apple-btn about-open" aria-label="About SelfStart OS">{svg}</button></li>'


def _color_svg(rows, inks, scale=1):
    h, w = len(rows), max(len(r) for r in rows)
    rects = "".join(f"<rect x='{x}' y='{y}' width='1' height='1' fill='{inks[c]}'/>" for y, r in enumerate(rows) for x, c in enumerate(r) if c in inks)
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w * scale}' height='{h * scale}' shape-rendering='crispEdges'>{rects}</svg>"
    return "data:image/svg+xml," + svg.replace("<", "%3C").replace(">", "%3E").replace("#", "%23")


# ------------------------------------------------------------------------------------------------------------- pointers
# '#' black, 'o' white, else clear. Drawn like the classic Mac pointers: black with a white edge.
# The 1984 Macintosh arrow (your mac-cursor.png): this exact black bitmap with a one-pixel white edge around it.
_ARROW_INK = [
    "#.......",
    "##......",
    "###.....",
    "####....",
    "#####...",
    "######..",
    "#######.",
    "########",
    "#####...",
    "##.##...",
    "#...##..",
    "....##..",
    ".....##.",
    ".....##.",
]


def _outline(ink):
    """Pad by one and draw a white ('o') edge around the black ('#'), like the Mac's cursor masks."""
    w, h = len(ink[0]) + 2, len(ink) + 2
    g = [["."] * w for _ in range(h)]
    for y, r in enumerate(ink):
        for x, c in enumerate(r):
            if c == "#":
                g[y + 1][x + 1] = "#"
    for y in range(h):
        for x in range(w):
            if g[y][x] == "." and any(0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx] == "#"
                                      for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                g[y][x] = "o"
    return ["".join(r) for r in g]


ARROW = _outline(_ARROW_INK)
# A big pointing hand for links: a fuller, more lifelike hand, black outline and white inside,
# wearing the Mac's own 1984 watch icon on its wrist, an analog face with no numbers. The page turns its hands to the real
# time (handRows in PAPER_JS). Digits on a flat digital watch and an Apple Watch shape were tried first and weren't it.
HAND_TOP = [
    ".........###..............",
    "........#ooo#.............",
    "........#ooo#.............",
    "........#ooo#.............",
    "........#ooo#.............",
    "........#ooo#.............",
    "........#ooo#.............",
    "........#ooo#####.........",
    "........#ooo#ooo#.........",
    "........#ooo#ooo#####.....",
    "........#ooo#ooo#ooo#.....",
    "...###..#ooo#ooo#ooo####..",
    "..#ooo#.#ooo#ooo#ooo#oo#..",
    "..#oooo#ooooooooooooooo#..",
    "...#ooooooooooooooooooo#..",
    "....#oooooooooooooooooo#..",
    ".....#ooooooooooooooooo#..",
    ".....#oooooooooooooooo#...",
    "......#ooooooooooooooo#...",
    "......#oooooooooooooo#....",
    ".......#ooooooooooooo#....",
]
def _hand_with_watch():
    """The hand, its wrist, and the Mac's own 1984 watch icon on the wrist at true pixel size, turned a quarter turn so its strap wraps across the wrist and its crown
    points up toward the hand, the way a watch looks from above. Returns the rows and the face: its center and the
    cells inside it (the icon's own hands included), so the page can clear them and draw the real time, 12 at the top."""
    wrist = ".......#ooooooooooooo#...."
    rows = HAND_TOP + [wrist, wrist]
    icon = MAC.get("watch")
    face = {"cx": 0, "cy": 0, "cells": []}
    if icon:
        ys = [y for y, r in enumerate(icon) if "#" in r]
        xs = [x for r in icon for x, c in enumerate(r) if c == "#"]
        part = [r[min(xs):max(xs) + 1] for r in icon[min(ys):max(ys) + 1]]  # 11 wide, 16 tall: strap, face, crown, strap
        pw = len(part[0])
        # Inside the face, upright: between the rim's two sides on each face row (the crown adds a second pixel on the right).
        inner = set()
        for y in range(4, 12):
            ink = [x for x, c in enumerate(part[y]) if c == "#"]
            right = ink[-2] if part[y].rstrip(".").endswith("##") else ink[-1]
            inner.update((x, y) for x in range(ink[0] + 1, right))
        # A quarter turn counterclockwise: (x, y) upright lands at (y, pw - 1 - x).
        turned = [["."] * len(part) for _ in range(pw)]
        for y, r in enumerate(part):
            for x, c in enumerate(r):
                turned[pw - 1 - x][y] = c
        inner = {(y, pw - 1 - x) for x, y in inner}
        ox, oy = 14 - len(part) // 2, len(rows)
        for ty, r in enumerate(turned):
            row = list(wrist)
            for tx, c in enumerate(r):
                if c == "#":
                    row[ox + tx] = "#"
                elif (tx, ty) in inner:
                    row[ox + tx] = "o"
            rows.append("".join(row))
        face["cx"], face["cy"] = ox + 8, oy + 5  # where the icon's hands met
        face["cells"] = sorted([ox + x, oy + y] for x, y in inner)
    rows += [wrist, wrist, ".......###############...."]
    return rows, face


HAND, FACE = _hand_with_watch()
BUSY_WATCH = [
    "....######......",
    "....######......",
    "...oooooooo.....",
    "..o###o###oo....",
    ".o####o####o....",
    ".o####o####oo...",
    ".o####o####o#...",
    ".o####ooo##oo...",
    ".o#########o....",
    "..o#######o.....",
    "...oooooooo.....",
    "....######......",
    "....######......"]
# The watch's face is white with black hands: swap so the dial reads as paper.
BUSY_WATCH = [r.replace("#", "w").replace("o", "#").replace("w", "o") for r in BUSY_WATCH]

# ------------------------------------------------------------------------------------------------------- MacPaint fills
PATTERNS = {
    "job-search": ["########", "#.......", "#.......", "#.......", "########", "....#...", "....#...", "....#..."],  # bricks
    "portfolio": ["#.......", ".#......", "..#.....", "...#....", "....#...", ".....#..", "......#.", ".......#"],   # diagonal
    "writing": ["#......#", ".#....#.", "..####..", "........", "#......#", ".#....#.", "..####..", "........"],     # waves
    "people": ["#...#...", "........", "..#...#.", "........", "#...#...", "........", "..#...#.", "........"],       # dots
    "other": ["#.#.#.#.", ".#.#.#.#", "#.#.#.#.", ".#.#.#.#", "#.#.#.#.", ".#.#.#.#", "#.#.#.#.", ".#.#.#.#"],    # 50% gray
}


def _svg(rows, ink="#000", white=None, scale=1):
    """One-bit grid to an SVG data URL (rows merged into runs), drawn at scale times its pixel size."""
    h, w = len(rows), max(len(r) for r in rows)
    rects = []
    for y, row in enumerate(rows):
        for ch, fill in (("#", ink), ("o", white)):
            if not fill:
                continue
            x = 0
            while x < len(row):
                if row[x] == ch:
                    e = x
                    while e + 1 < len(row) and row[e + 1] == ch:
                        e += 1
                    rects.append(f"<rect x='{x}' y='{y}' width='{e - x + 1}' height='1' fill='{fill}'/>")
                    x = e + 1
                else:
                    x += 1
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w * scale}' height='{h * scale}' shape-rendering='crispEdges'>{''.join(rects)}</svg>"
    return "data:image/svg+xml," + svg.replace("<", "%3C").replace(">", "%3E").replace("#", "%23")


def pixel_svg(rows, cls=""):
    """Inline one-bit SVG for markup (the trash can, the bomb), drawn in currentColor."""
    h, w = len(rows), max(len(r) for r in rows)
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if row[x] == "#":
                e = x
                while e + 1 < len(row) and row[e + 1] == "#":
                    e += 1
                rects.append(f'<rect x="{x}" y="{y}" width="{e - x + 1}" height="1"/>')
                x = e + 1
            else:
                x += 1
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" fill="currentColor" shape-rendering="crispEdges" aria-hidden="true" '
            f'focusable="false">{"".join(rects)}</svg>')


def has_pixel(name):
    return MAC_MAP.get(name) in MAC


def mac_svg(name, cls=""):
    """One of the 1984 icons inline, in currentColor, or "" without the cache."""
    return pixel_svg(MAC[name], cls) if name in MAC else ""


# Global, not tied to printer paper: just the mask images, keyed by icon name, as custom properties.
GLOBAL_CSS = (
    "".join(f'svg[data-ic="{n}"] {{ --px: url("{_svg(MAC[m])}"); }}\n' for n, m in MAC_MAP.items() if m in MAC)
    + f'.pile {{ --pat: url("{_svg(PATTERNS["people"])}"); }}\n'
    + ".paper-only, .mac-close, .mac-folder, .mac-info { display: none !important; }\n"
    + ".mac-alert, .banner-box { display: none; }\n"
    + "@keyframes apple-cycle { 0%, 16.6% { fill: #61bb46; } 16.7%, 33.3% { fill: #009ddc; } 33.4%, 50% { fill: #963d97; } 50.1%, 66.6% { fill: #e03a3e; } 66.7%, 83.3% { fill: #f5821f; } 83.4%, 100% { fill: #fdb827; } }\n"
)

# Twice the pixel size, so a pointer pixel is two screen pixels, like the Mac's own at 2x.
CURSOR_ARROW = f'url("{_svg(ARROW, "#000", "#fff", 2)}") 2 2, auto'
CURSOR_HAND = f'url("{_svg(HAND, "#000", "#fff", 2)}") 21 1, pointer'  # twice, like the arrow
CURSOR_WATCH = f'url("{_svg(MAC["watch"])}") 16 16, wait' if "watch" in MAC else f'url("{_svg(BUSY_WATCH, "#000", "#fff")}") 7 7, wait'
BOMB_URL = _svg(MAC["bomb"]) if "bomb" in MAC else ""


def paper_css(sel):
    """Printer paper's Mac layer for one selector (Terminal + Light, chosen or by the system)."""
    s = sel
    return f"""
{s} {{ --paper: 1; }}
{s} .paper-only {{ display: revert !important; }}
{s} .btn.paper-only {{ display: inline-flex !important; }}
{s} .mac-close {{ display: block !important; }}
{s} .mac-folder:not([hidden]) {{ display: inline-grid !important; }}
{s} .paper-hide {{ display: none !important; }}
/* 1. The 1984 Mac icons, where there's room for them at true size: the line drawing hides and the Mac icon shows
   through a mask in the same color. */
""" + "".join(f"""{s} {p}[data-px] {{ width: {n}px !important; height: {n}px !important; background: currentColor; stroke: none;
  -webkit-mask: var(--px) center / {n}px {n}px no-repeat; mask: var(--px) center / {n}px {n}px no-repeat; }}
{s} {p}[data-px] > * {{ visibility: hidden; }}
""" for p, n in MAC_PLACES.items()) + f"""
{s} .gh-ic {{ width: 2.6rem; height: 2.6rem; background: none; border-radius: 0; }}
{s} .gh-ring-ic {{ background: var(--bg) !important; }}
{s} .day-tile > svg[data-px] {{ padding: 0 !important; border-radius: 0 !important; box-shadow: none !important; background: currentColor !important; }}
/* the done day's check has no Mac icon: keep the line check, ink on paper (a solid fill there read as a black box, 2026-11-23) */
{s} .day-tile > svg:not([data-px]) {{ background: none !important; color: var(--text); stroke: currentColor; stroke-width: 2.2; box-shadow: none !important; padding: 0 !important; width: 4.4rem !important; height: 4.4rem !important; }}
/* the burst already frames it, so no circle: just the check */
{s} .day-tile > svg:not([data-px]) circle {{ display: none; }}
{s} .day-tile {{ color: var(--text); }}
{s} .page-mark {{ background: none !important; }}
/* the greeting's toggle while You're ON is open: inverted, like a selected Mac icon (the plain-paper rule above left it white on white) */
{s} .home-on-toggle[aria-expanded="true"] {{ background: var(--text) !important; color: var(--bg) !important; border-radius: 50%; }}
/* 2. Menus like the Mac's: the current page and the one under the pointer invert. */
{s} .site-nav a, {s} .site-nav .nav-more > summary {{ border-radius: 0; }}
{s} .site-nav a[aria-current="page"], {s} .site-nav .nav-more--here > summary {{ background: var(--text); color: var(--bg); border-bottom-color: var(--text); }}
{s} .site-nav a:hover, {s} .site-nav .nav-more > summary:hover {{ background: var(--text); color: var(--bg); }}
{s} :is(.nav-more ul, .qa-list) {{ border-radius: 0 !important; border: 1.5px solid var(--text) !important; box-shadow: 3px 3px 0 var(--text) !important; }}
{s} :is(.nav-more ul, .qa-list) a:hover {{ background: var(--text); color: var(--bg); }}
/* Windows, after a real 1984 Finder window (your mac-window.png): a thin frame with a hard one-pixel shadow right and
   below, a title bar of fine stripes with the window's own heading centered in a white gap and the close box in its own
   gap on the left, and the size box in the bottom-right corner. Without scripts, cards just get the striped bar. */
{s} :is(.card, .goals-home) {{ position: relative; padding-top: 2.1rem !important; }}
{s} .mac-win {{ padding-top: 2.55rem !important; border: 1.5px solid var(--text) !important; border-radius: 0 !important; box-shadow: 2px 2px 0 var(--text) !important; }}
{s} .mac-win::before {{ content: none !important; }}
{s} .mac-titlebar {{ position: absolute; left: 0; right: 0; top: 0; height: 1.6rem; display: flex; align-items: center; justify-content: center;
  border-bottom: 1.5px solid var(--text); background: repeating-linear-gradient(to bottom, var(--text) 0 1.5px, transparent 1.5px 3px) 3px 0.3rem / calc(100% - 6px) 1.05rem no-repeat; }}
{s} .mac-titlebar > :is(h2, h3) {{ margin: 0; padding: 0 0.6rem; max-width: calc(100% - 4.5rem); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  background: var(--bg); font-family: var(--text-family); font-size: 1rem; font-weight: 700; line-height: 1.6rem; letter-spacing: 0; text-transform: none; }}
{s} .mac-titlebar > :is(h2, h3) * {{ font-size: inherit; }}
{s} .mac-titlebar > :is(h2, h3) svg {{ display: none; }}
{s} .mac-titlebar .mac-close {{ left: 0.6rem; top: 50%; translate: 0 -50%; }}
{s} .mac-win::after {{ content: ""; position: absolute; right: 0; bottom: 0; width: 20px; height: 18px; pointer-events: none;
  border-left: 1.5px solid var(--text); border-top: 1.5px solid var(--text); background: var(--bg) url("{_svg(GROW, "#000", None, 2)}") center / 20px 18px no-repeat; }}
{s} .mac-info {{ display: flex !important; justify-content: space-between; gap: 1rem; flex-wrap: wrap; margin: -0.95rem -1.25rem 1rem; padding: 0.2rem 1.25rem;
  border-bottom: 4px double var(--text); font-size: 0.9rem; font-weight: 700; }}
/* The menu bar starts with the rainbow Apple, a real button like the Mac's Apple menu: it opens About SelfStart OS
  . Pointing at it or focusing it scrolls its rainbow stripes, one band a step, while Animations
   is on. Only the rainbow moves: the leaf stays green and nothing else changes. */
{s} .apple-menu {{ display: flex !important; align-items: center; }}
{s} .apple-btn {{ display: grid; place-items: center; width: 2.4rem; min-height: 44px; padding: 0; margin: 0 0.25rem 0 0; background: none; border: 0;
  border-radius: 0; cursor: var(--cursor-hand, {CURSOR_HAND}); }}
{s} .apple-btn svg {{ width: 21px; height: 24px; }}
:root:has(#motion:checked){s[5:]} .apple-btn:is(:hover, :focus-visible) rect[style] {{ animation: apple-cycle 0.9s linear infinite; animation-delay: calc(var(--r) * 0.15s - 0.9s); }}
/* A selected folder: its label inverts, as in the Finder. */
{s} :is(.card, .goals-home):not(.mac-win)::before {{ content: ""; position: absolute; left: 3px; right: 3px; top: 3px; height: 1.15rem; pointer-events: none;
  background: repeating-linear-gradient(to bottom, var(--text) 0 1.5px, transparent 1.5px 3.5px) 0 2px / 100% calc(100% - 3px) no-repeat;
  border-bottom: 1.5px solid var(--text); }}
{s} .mac-close {{ display: block; position: absolute; left: 0.9rem; top: 0.32rem; z-index: 1; width: 0.95rem; height: 0.95rem; min-height: 0; padding: 0; margin: 0;
  background: var(--bg); border: 1.5px solid var(--text); border-radius: 0; box-shadow: 0 0 0 3px var(--bg); color: var(--text); cursor: var(--cursor-hand, {CURSOR_HAND}); }}
/* Pressed, the close box shows the little burst it had on the Mac. */
{s} .mac-close:active {{ background: conic-gradient(from 0deg, var(--text) 0 4%, transparent 0 21%, var(--text) 0 29%, transparent 0 46%, var(--text) 0 54%, transparent 0 71%, var(--text) 0 79%, transparent 0 96%, var(--text) 0) center / 100% 100%, var(--bg); }}
{s} .mac-close::after {{ content: ""; position: absolute; inset: -0.6rem; }} /* a bigger target than the drawn box */
{s} .mac-folder {{ display: inline-grid; justify-items: center; gap: 0.25rem; margin: 0 0 1.5rem; padding: 0.4rem 0.6rem; background: none; border: 0;
  color: var(--text); font: inherit; cursor: var(--cursor-hand, {CURSOR_HAND}); }}
{s} .mac-folder svg {{ width: 32px; height: 32px; }}
{s} .mac-folder span {{ padding: 0 0.3rem; font-size: 0.95rem; background: var(--bg); }}
{s} .mac-folder:is(:hover, :focus-visible) span {{ background: var(--text); color: var(--bg); }}
{s} .mac-folder:focus-visible {{ outline: 3px solid var(--focus); outline-offset: 2px; }}
{s} .mac-folder:not([hidden]) + [data-mac-closed] {{ display: none !important; }}
/* Dialogs: the double border of a Mac alert. */
{s} :is(.qa-dialog, .about-box, .mac-alert) {{ border-radius: 0 !important; border: 2px solid var(--text) !important; outline: 1.5px solid var(--text); outline-offset: -7px;
  box-shadow: 5px 5px 0 var(--text) !important; background: var(--bg); }}
/* 3. Pointers: the arrow, the pointing hand, the wristwatch while something saves. Mouse only; nothing changes by keyboard. */
{s} body {{ cursor: {CURSOR_ARROW}; }}
{s} :is(a[href], button, summary, label, select, [role="button"], input[type="checkbox"], input[type="radio"]) {{ cursor: var(--cursor-hand, {CURSOR_HAND}); }}
{s} :is(input:not([type="checkbox"]):not([type="radio"]), textarea) {{ cursor: text; }}
{s}.is-busy, {s}.is-busy * {{ cursor: {CURSOR_WATCH} !important; }}
/* 4. MacPaint fills: each area's pattern on its pile, in the ink (green with the spot color). */
{s} .pile {{ padding-top: 1.75rem; }}
{s} .pile::before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 0.95rem; pointer-events: none; border-bottom: 1.5px solid var(--text);
  background: var(--dot); -webkit-mask: var(--pat) 0 0 / 8px 8px repeat; mask: var(--pat) 0 0 / 8px 8px repeat; }}
{s} .pile::after {{ content: ""; position: absolute; left: 0; right: 0; top: 0.95rem; height: 1.5px; background: var(--text); pointer-events: none; }}
/* Project logos print in ink like the Mac icons beside them:
   the colored or black tile turns to paper, the letters to solid ink, in a thin ink frame with square corners. */
{s} img[data-project] {{ filter: grayscale(1) invert(1) contrast(8) !important; border-radius: 0 !important; background: #fff;
  clip-path: inset(2px); box-shadow: none !important; outline: none; }}
/* A thin ink frame whose bottom edge is a fine perforation, like a sheet torn off the printer. The logo's own edge is clipped off so only this frame shows. */
{s} :is(.page-mark:has(> img[data-project]), .pile-logo-wrap) {{ box-sizing: border-box; border: 1.5px solid var(--text); border-bottom: 0;
  border-radius: 0 !important; box-shadow: none !important; overflow: visible; padding-bottom: 1.5px;
  background: repeating-linear-gradient(to right, var(--text) 0 3px, transparent 3px 6px) left bottom / 100% 1.5px no-repeat !important; }}
{s} .pile-logo[data-project] {{ padding: 0; clip-path: inset(3px); }}
{s} .pile-logo-wrap {{ display: inline-block; justify-self: start; line-height: 0; }}
/* 6. Trash */
{s} .done-trash {{ width: 32px; height: 32px; margin: -0.4rem 0; }}
/* 7. Form errors wear the bomb. */
{s} .capture-error:not([hidden]) {{ display: flex; gap: 0.5rem; align-items: center; }}
{s} .capture-error:not([hidden])::before {{ content: ""; flex: none; width: 32px; height: 32px; background: currentColor;
  -webkit-mask: url("{BOMB_URL}") center / 32px 32px no-repeat; mask: url("{BOMB_URL}") center / 32px 32px no-repeat; {"" if BOMB_URL else "display: none;"} }}
{s} .about-box[open], {s} .mac-alert[open] {{ display: block; }}
{s} .about-item > .about-px, {s} .about-item > .about-anim {{ display: block; }}
{s} .about-line {{ display: none; }}
{s} .mac-default {{ min-width: 6rem; min-height: 2.1rem; padding: 0.25rem 1.4rem; justify-content: center; text-align: center; border-radius: 0.55rem !important; border: 1.5px solid var(--text) !important;
  background: var(--bg) !important; color: var(--text) !important; font-weight: 700; box-shadow: 0 0 0 2.5px var(--bg), 0 0 0 6px var(--text) !important; }}
{s} .mac-default:hover {{ background: var(--bg) !important; }}  /* no hover, like the classic Mac; only pressing inverts */
{s} .mac-default:active {{ background: var(--text) !important; color: var(--bg) !important; }}
{s} .mac-default:focus-visible {{ outline: 2px dotted var(--text); outline-offset: 10px; }} /* light, so the default ring still reads as the button */
{s} .banner-box[open] {{ display: grid; }}
"""


# --------------------------------------------------------------------------------------------- About, alert, and banner
ABOUT_CSS = """
.about-box { width: min(38rem, calc(100vw - 2rem)); max-height: calc(100dvh - 2rem); overflow: auto; padding: 1.6rem 1.6rem 1.25rem; color: var(--text);
  background: var(--surface); border: 1.5px solid var(--rule); border-radius: 1rem; }
.about-item > .about-px, .about-item > .about-anim { display: none; }
.about-line { display: grid; place-items: center; width: 32px; height: 32px; margin-bottom: 0.2rem; color: var(--accent); }
.about-line svg { width: 26px; height: 26px; }
.about-box::backdrop, .mac-alert::backdrop, .banner-box::backdrop { background: rgb(0 0 0 / 0.35); }
.about-top { display: flex; gap: 1rem; align-items: center; }
.about-top svg { width: 64px; height: 64px; flex: none; }
.about-box h2 { margin: 0; font-family: var(--display-family); font-size: 1.6rem; }
.about-ver { margin: 0.1rem 0 0; color: var(--muted); }
.about-thanks { margin: 1rem 0 0; text-align: center; font-size: 0.92rem; line-height: 1.45; }
.about-thanks a { color: inherit; text-decoration: underline; text-underline-offset: 0.18em; }
.about-items { list-style: none; margin: 1.1rem 0 0; padding: 0.9rem 0.5rem; display: grid; grid-template-columns: repeat(auto-fill, minmax(6.5rem, 1fr));
  gap: 0.9rem 0.5rem; border-top: 1.5px solid var(--text); border-bottom: 1.5px solid var(--text); }
.about-item { display: grid; grid-template-rows: 32px auto auto; align-content: start; justify-items: center; text-align: center; gap: 0.1rem; }
.about-item::before { content: none; }
.about-item svg { width: 32px; height: 32px; margin-bottom: 0.2rem; }
.about-n { font-weight: 700; font-size: 1.25rem; line-height: 1.1; }
/* Each icon's own pixel animation plays when pointed at: see ANIM_CSS. */
.about-l { font-size: 0.85rem; line-height: 1.25; color: var(--muted); }
.about-mem { margin: 1rem 0 0; }
.about-bar { display: block; height: 0.9rem; border: 1.5px solid var(--text); margin-top: 0.3rem;
  background: repeating-conic-gradient(var(--dot, var(--text)) 0 25%, transparent 0 50%) 0 0 / 2px 2px no-repeat; background-size: 2px 2px; }
.about-bar > i { display: block; height: 100%; width: var(--used); background: var(--text); }
.about-case { margin-top: 1rem; }
.about-case summary { cursor: inherit; }
.about-sigs { margin: 0.6rem 0 0; font-family: var(--display-family); font-style: italic; line-height: 1.7; columns: 2; font-size: 0.95rem; }
.about-acts, .alert-acts { display: flex; justify-content: flex-end; margin-top: 1.1rem; padding: 6px; }
.about-acts { justify-content: space-between; align-items: center; gap: 0.75rem; flex-wrap: wrap; }
.about-ok, .mac-alert-ok { min-width: 6rem; min-height: 2.6rem; justify-content: center; }
/* A classic Mac dialog button (your mac-dialog.png): a rounded rectangle with a thin black edge, black words on white,
   and the default one wrapped in a thick black ring with a white gap. Pressed, it inverts. */
.mac-alert { width: min(28rem, calc(100vw - 2rem)); padding: 1.4rem 1.5rem 1.1rem; color: var(--text); }
.alert-body { display: flex; gap: 1rem; align-items: flex-start; }
.alert-body svg { flex: none; width: 64px; height: 64px; }
.alert-body h2 { margin: 0 0 0.3rem; font-size: 1.15rem; font-family: var(--display-family); }
.alert-body p { margin: 0; }
.banner-box { position: fixed; inset: 0; width: 100vw; height: 100dvh; max-width: none; max-height: none; margin: 0; padding: 0; border: 0; background: var(--bg);
  grid-template-rows: auto 1fr auto; color: var(--text); }
.banner-head, .banner-foot { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 0.75rem var(--gutter, 1rem); }
.banner-head h2 { margin: 0; font-family: "Silkscreen", ui-monospace, monospace; font-size: 1rem; text-transform: uppercase; }
.banner-view { overflow-x: auto; overflow-y: hidden; display: flex; align-items: center; outline-offset: -4px; }
.banner-strip { --h: min(62vh, 30rem); position: relative; display: flex; height: var(--h); padding: 0 6vw; }
.banner-sheet { position: relative; flex: none; width: calc(var(--h) * 0.78); height: 100%; display: grid; place-items: center;
  border-left: 2px dashed var(--text); overflow: hidden; }
.banner-sheet:first-child { border-left: 0; }
.banner-sheet::before, .banner-sheet::after { content: ""; position: absolute; left: 0; right: 0; height: 1.6rem;
  background: radial-gradient(circle, transparent 0 0.3rem, var(--text) 0.3rem 0.42rem, transparent 0.42rem) 0 0 / 1.6rem 1.6rem repeat-x; }
.banner-sheet::before { top: 0.3rem; } .banner-sheet::after { bottom: 0.3rem; }
.banner-letter { font-family: "Silkscreen", ui-monospace, monospace; font-size: calc(var(--h) * 0.56); line-height: 1; text-transform: uppercase; }
.banner-art { position: absolute; left: 0.75rem; right: 0.75rem; height: 64px; display: flex; justify-content: space-evenly; }
.banner-art::before, .banner-art::after { content: ""; width: 64px; height: 64px; background: center / contain no-repeat; }
/* each sheet shows two of the word's icons, taking turns down the banner */
.banner-art--top::before { background-image: var(--a0, none); } .banner-art--top::after { background-image: var(--a1, var(--a0, none)); }
.banner-art--bot::before { background-image: var(--a2, var(--a0, none)); } .banner-art--bot::after { background-image: var(--a3, var(--a1, var(--a0, none))); }
.banner-sheet:nth-child(even) .banner-art--top::before { background-image: var(--a4, var(--a2, var(--a0, none))); }
.banner-sheet:nth-child(even) .banner-art--bot::after { background-image: var(--a0, none); }
.banner-words { margin: 0 var(--gutter, 1rem); padding: 0.6rem 0 0.2rem; border: 0; min-width: 0; }
.banner-words legend { padding: 0; margin-bottom: 0.4rem; font-weight: 700; }
.banner-picks { display: inline-flex; flex-wrap: wrap; gap: 0.4rem; vertical-align: bottom; margin: 0 1.25rem 0.4rem 0; }
.banner-pick { position: relative; cursor: pointer; }
.banner-pick input { position: absolute; opacity: 0; width: 1px; height: 1px; }
.banner-pick span { display: inline-flex; align-items: center; min-height: 2.5rem; padding: 0 0.9rem; border: 1.5px solid var(--text); border-radius: 0;
  font-family: "Silkscreen", ui-monospace, monospace; font-size: 0.85rem; text-transform: uppercase; }
.banner-pick input:checked + span { background: var(--text); color: var(--bg); }
.banner-pick input:focus-visible + span { outline: 3px solid var(--accent); outline-offset: 2px; }
.banner-own { display: inline-grid; gap: 0.25rem; font-weight: 600; vertical-align: bottom; margin-bottom: 0.4rem; }
.banner-own input { min-height: 2.5rem; width: 13rem; padding: 0 0.7rem; border: 1.5px solid var(--text); border-radius: 0; background: var(--bg); color: var(--text);
  font-family: "Silkscreen", ui-monospace, monospace; font-size: 0.9rem; text-transform: uppercase; }
.banner-art--top { top: 2.2rem; } .banner-art--bot { bottom: 2.2rem; }

:root:has(#motion:checked) .banner-box[open] .banner-strip { animation: banner-feed 3.4s steps(28, end) both; }
@keyframes banner-feed { from { translate: 100vw 0; } }
.boot-happy { display: none; }
"""


def about_html(stats, happy_mac, logo):
    """The About box: the Happy Mac and version, then what SelfStart OS holds as a Finder-style
    icon view, one 1984 Mac icon a number, the People OS sketch meter, Look inside the case, and an OK button drawn like
    a classic Mac dialog's default button. stats: version, built, people, sketched, names, items (icon, number, label)."""
    sigs = "".join(f"<li>{n}</li>" for n in stats["names"])
    used = round(100 * stats["sketched"] / stats["people"]) if stats["people"] else 0
    # each item has its 1984 icon (printer paper) and SelfStart's own line icon (every other vibe)
    tiles = "".join(f'<li class="about-item" data-ic="{it[0]}">{mac_svg(it[0], "about-px")}<span class="about-line" aria-hidden="true">{it[3] if len(it) > 3 else ""}</span>'
                    f'<span class="about-n">{it[1]}</span><span class="about-l">{it[2]}</span></li>' for it in stats["items"])
    sketch = stats.get("sketching", True)
    return f"""<dialog class="about-box" id="about-box" aria-labelledby="about-h">
  <div class="about-top">{happy_mac}<div><h2 id="about-h" aria-live="polite">SelfStart OS</h2><p class="about-ver">Version {stats["version"]} · Built {stats["built"]}</p></div></div>
  <ul class="about-items" aria-label="What SelfStart OS holds">{tiles}</ul>
  {f'''<p class="about-mem">People OS: {stats["sketched"]} of {stats["people"]} sketched<span class="about-bar" aria-hidden="true"><i style="--used: {used}%"></i></span></p>
  <details class="about-case"><summary>Look inside the case</summary>
    <p class="about-ver">Like the original Mac team signing the inside of the case, everyone you've sketched.</p>
    <ul class="about-sigs">{sigs}</ul></details>''' if sketch else ""}
  <p class="about-thanks">Grown from <a href="https://github.com/alliethu/leadership-os-starter">Leadership OS starter</a> by <a href="https://alliethu.com/tinkering/leadership-os">Allie Thu</a>. Thank you, Allie.</p>
  <div class="about-acts"><a class="btn about-guide" href="pages/getting-started.html">Growing guide</a><button type="button" class="btn btn--primary mac-default about-ok" autofocus>OK</button></div>
</dialog>"""


def alert_html():
    return f"""<dialog class="mac-alert" id="mac-alert" aria-labelledby="mac-alert-h" aria-describedby="mac-alert-p">
  <div class="alert-body">{mac_svg("bomb")}<div><h2 id="mac-alert-h">Sorry, that didn't save.</h2><p id="mac-alert-p">Nothing was lost.</p></div></div>
  <div class="alert-acts"><button type="button" class="btn btn--primary mac-default mac-alert-ok" autofocus>OK</button></div>
</dialog>"""


def banner_strip(names):
    """The banner's clip art as one strip image, drawn once and shared by every sheet (inline copies on every sheet
    made the dashboard about 350KB heavier)."""
    grids = [MAC[n] for n in names if n in MAC]
    if not grids:
        return ""
    gap = "." * 10
    rows = [gap.join(g[y] for g in grids) for y in range(32)]
    return _svg(rows, "#000", None, 2)


# Mac icons for the note's stamps that MAC_MAP doesn't cover, for the banner's clip art
BANNER_MAC = {"video": "portrait", "phone": "fax", "week": "threaded-board", "star": "new", "leaf": "new", "bulb": "view", "message": "mail-wings"}


def banner_mac(stamp_icon):
    return MAC_MAP.get(stamp_icon) or BANNER_MAC.get(stamp_icon)


def banner_html(options):
    """Print Shop style banner, one letter per sheet, clip art along the top and bottom, tractor holes on every sheet.
    Personal: it can say any word from the week's note, or your own, and the clip art is the
    note's themes as 1984 Mac icons, the chosen word's own picture first. options: [{"word", "icons": [mac names]}], the
    first is the default. Each icon is drawn once, as a variable on the dialog, and each word only arranges them."""
    names = []
    for o in options:
        o["icons"] = [n for n in o["icons"] if n in MAC][:5]
        names += [n for n in o["icons"] if n not in names]
    pool = "".join(f"--px-{n}: url(&quot;{_svg(MAC[n], '#000', None, 2)}&quot;); " for n in names)
    first = options[0]
    def sheets(word):
        return "".join(f'<div class="banner-sheet" aria-hidden="true"><div class="banner-art banner-art--top"></div>'
                       f'<span class="banner-letter">{"&nbsp;" if ch == " " else html.escape(ch)}</span>'
                       f'<div class="banner-art banner-art--bot"></div></div>' for ch in word)
    def art_vars(icons):
        return "".join(f"--a{i}: var(--px-{n}); " for i, n in enumerate(icons))
    chips = "".join(f'<label class="banner-pick"><input type="radio" name="banner-word" value="{html.escape(o["word"])}" data-icons="{" ".join(o["icons"])}"'
                    f'{" checked" if i == 0 else ""}><span>{html.escape(o["word"])}</span></label>' for i, o in enumerate(options))
    word = html.escape(first["word"])
    return f"""<dialog class="banner-box" id="banner-box" aria-labelledby="banner-h" style="{pool}">
  <div class="banner-head"><h2 id="banner-h">Banner: <span class="banner-said">{word}</span></h2><button type="button" class="btn banner-close">Close</button></div>
  <fieldset class="banner-words"><legend>What should it say? Words from this week’s note</legend>
    <div class="banner-picks">{chips}</div>
    <label class="banner-own"><span>Or your own words</span><input type="text" maxlength="14" autocomplete="off" spellcheck="false" placeholder="Up to 14 letters"></label>
  </fieldset>
  <div class="banner-view" tabindex="0" role="img" aria-label="A banner across {len(first["word"])} sheets that reads {word}">
    <div class="banner-strip" style="{art_vars(first["icons"])}">{sheets(first["word"])}</div></div>
  <p class="banner-foot">Scroll sideways to read the whole banner.</p>
</dialog>
<script>
(function () {{
  // Changing the word redraws the sheets, and its own picture leads the clip art (from the note's stamps)
  var box = document.getElementById("banner-box"); if (!box) return;
  var strip = box.querySelector(".banner-strip"), view = box.querySelector(".banner-view"), said = box.querySelector(".banner-said");
  var own = box.querySelector(".banner-own input"), last = box.querySelector('input[name="banner-word"]:checked');
  var esc = function (c) {{ return c === " " ? "&nbsp;" : c.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }};
  function draw(word, icons) {{
    word = (word || "").trim() || "YOU'RE ON!";
    strip.innerHTML = Array.prototype.map.call(word, function (c) {{
      return '<div class="banner-sheet" aria-hidden="true"><div class="banner-art banner-art--top"></div><span class="banner-letter">' + esc(c) + '</span><div class="banner-art banner-art--bot"></div></div>';
    }}).join("");
    for (var i = 0; i < 5; i++) strip.style.setProperty("--a" + i, icons[i] ? "var(--px-" + icons[i] + ")" : "none");
    said.textContent = word;
    view.setAttribute("aria-label", "A banner across " + word.length + " sheets that reads " + word);
    strip.style.animation = "none"; void strip.offsetWidth; strip.style.animation = "";
  }}
  box.addEventListener("change", function (e) {{
    if (e.target.name !== "banner-word") return;
    last = e.target; own.value = "";
    draw(e.target.value, e.target.dataset.icons.split(" "));
  }});
  own.addEventListener("input", function () {{
    var r = box.querySelector('input[name="banner-word"]:checked');
    if (own.value.trim()) {{ if (r) r.checked = false; draw(own.value, (last ? last.dataset.icons : "mac-happy").split(" ")); }}
    else if (last) {{ last.checked = true; draw(last.value, last.dataset.icons.split(" ")); }}
  }});
}})();
</script>"""


PAPER_JS = r"""<script>
// Printer paper's Mac layer: the About box, alerts and the wristwatch for the helper, the crumple on Done, the banner.
(function () {
  var d = document.documentElement;
  function paper() { return getComputedStyle(d).getPropertyValue("--paper").trim() === "1"; }
  function soundOn() { var x = document.getElementById("sound"); return !x || x.checked; }
  function moving() { var m = document.getElementById("motion"); return (!m || m.checked) && !matchMedia("(prefers-reduced-motion: reduce)").matches; }
  // The About icons' pixel animations live in one shared file, pages/about-anim.js, loaded the first time About opens.
  // The page finds its way to it from the menu's Dashboard link, which every page has.
  function animate(dl) {
    function swap() {
      var A = window.SS_ABOUT_ANIM; if (!A) return;
      dl.querySelectorAll(".about-item[data-ic]").forEach(function (li) {
        var svg = A[li.dataset.ic], old = li.querySelector("svg");
        if (svg && old && !old.classList.contains("about-anim")) old.outerHTML = svg;
      });
      var top = dl.querySelector(".about-top > svg");
      if (A.__mac && top) top.outerHTML = A.__mac;
      var btn = dl.querySelector(".about-mac-btn"), mac = btn && btn.querySelector(".about-mac");
      if (mac && !btn.dataset.ready) {
        // Each click plays a new face once, never the same one twice in a row, and it stays until the next click.
        btn.dataset.ready = "1";
        var names = mac.dataset.names.split(","), last = "";
        btn.addEventListener("click", function () {
          var pick; do { pick = names[Math.floor(Math.random() * names.length)]; } while (pick === last && names.length > 1);
          last = pick;
          mac.removeAttribute("data-play"); void mac.getBoundingClientRect();  // restart cleanly
          mac.setAttribute("data-play", pick);
          // The box is retitled after the face: SelfStart OS: Sleepy Edition. The title is a live region, so it's heard too.
          try { var ed = JSON.parse(btn.dataset.editions)[pick]; } catch (e) { ed = ""; }
          var h = dl.querySelector("#about-h"); if (h && ed) h.textContent = "SelfStart OS: " + ed + " Edition";
        });
      }
    }
    if (window.SS_ABOUT_ANIM) return swap();
    if (document.getElementById("about-anim-js")) return;
    var home = document.querySelector('.site-nav a[href$="dashboard.html"]');
    var root = home ? home.getAttribute("href").replace(/dashboard\.html$/, "") : "";
    var sc = document.createElement("script"); sc.id = "about-anim-js"; sc.src = root + "pages/about-anim.js"; sc.onload = swap;
    document.head.appendChild(sc);
  }
  // Listens on the document, since this script runs before the page's buttons exist.
  var OPEN = {".about-open": "about-box", ".banner-open": "banner-box"};
  var SHUT = {".about-ok": "about-box", ".banner-close": "banner-box", ".mac-alert-ok": "mac-alert"};
  document.addEventListener("click", function (e) {
    for (var sel in OPEN) {
      var b = e.target.closest && e.target.closest(sel);
      if (b && (paper() || sel === ".about-open")) {   // About opens in every vibe; the banner only on printer paper
        var dl = document.getElementById(OPEN[sel]); if (!dl) return;
        e.preventDefault();
        // A dialog inside a closed panel (the banner lives in You're ON) can't show, so it moves to the top level first.
        if (dl.parentElement !== document.body) document.body.appendChild(dl);
        if (dl.id === "about-box") {
          animate(dl);
          // the guide's link works from any page, found from the menu's Dashboard link like the animations
          var home = document.querySelector('.site-nav a[href$="dashboard.html"]'), g = dl.querySelector(".about-guide");
          if (home && g) g.setAttribute("href", home.getAttribute("href").replace(/dashboard\.html$/, "") + "pages/getting-started.html");
        }
        dl.showModal(); return;
      }
    }
    for (var s in SHUT) {
      if (e.target.closest && e.target.closest(s)) { var x = document.getElementById(SHUT[s]); if (x) x.close(); return; }
    }
  });
  // A crumple of paper, made in the browser, when something lands in the Trash (marked done).
  function crumple() {
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC || !soundOn()) return;
    try {
      var a = new AC(), t0 = a.currentTime + 0.01, out = a.createGain(); out.gain.value = 0.5; out.connect(a.destination);
      for (var i = 0; i < 14; i++) {
        var t = t0 + Math.random() * 0.32, len = Math.floor(a.sampleRate * (0.008 + Math.random() * 0.02));
        var buf = a.createBuffer(1, len, a.sampleRate), x = buf.getChannelData(0);
        for (var k = 0; k < len; k++) x[k] = (Math.random() * 2 - 1) * (1 - k / len);
        var src = a.createBufferSource(), bp = a.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = 1800 + Math.random() * 4000; bp.Q.value = 0.8;
        src.buffer = buf; src.connect(bp); bp.connect(out); src.start(t);
      }
      setTimeout(function () { a.close(); }, 700);
    } catch (e) {}
  }
  // Every save goes through the move helper. On paper: the wristwatch while it's busy, a crumple for Done, and a Mac
  // alert with the bomb when it can't save (the page's own message still shows too).
  var busy = 0, real = window.fetch;
  if (real) window.fetch = function (url, opts) {
    var u = typeof url === "string" ? url : (url && url.url) || "";
    if (!paper() || !/\/helper\//.test(u) || !opts || !opts.method || opts.method === "GET") return real.apply(this, arguments);
    busy++; d.classList.add("is-busy");
    var done = /\/helper\/done/.test(u);
    if (done) crumple();
    var p = real.apply(this, arguments), wait = done && soundOn() ? new Promise(function (ok) { setTimeout(ok, 380); }) : null;
    function settle() { busy = Math.max(0, busy - 1); if (!busy) d.classList.remove("is-busy"); }
    function bomb(msg) {
      var dl = document.getElementById("mac-alert"); if (!dl || dl.open) return;
      if (msg) dl.querySelector("#mac-alert-p").textContent = msg + " Nothing was lost.";
      dl.showModal();
    }
    var q = p.then(function (r) {
      settle();
      if (!r.ok) r.clone().json().then(function (j) { bomb(j && j.message); }).catch(function () { bomb(""); });
      return r;
    }, function (e) { settle(); bomb("SelfStart OS couldn't reach the helper on this Mac."); throw e; });
    return wait ? Promise.all([q, wait]).then(function (v) { return v[0]; }) : q;
  };
  // Windows close into folders. Every card and Your goals wears a Mac title bar on paper; its
  // close box is a real button that tucks the window into a folder with the 1984 folder icon and the window's title, and
  // the folder opens it again. Remembered per browser and page. With Animations on, outlines zoom between the two, like
  // the Mac's own. Off paper nothing is hidden, so other vibes always show every window.
  function zoom(a, b) {
    if (!moving()) return;
    for (var i = 1; i <= 6; i++) (function (i) {
      var t = i / 7, r = document.createElement("div");
      r.className = "mac-zoom"; r.setAttribute("aria-hidden", "true");
      r.style.cssText = "position:fixed;z-index:200;pointer-events:none;border:1.5px dotted currentColor;color:" + getComputedStyle(d).getPropertyValue("--text") +
        ";left:" + (a.left + (b.left - a.left) * t) + "px;top:" + (a.top + (b.top - a.top) * t) + "px;width:" + (a.width + (b.width - a.width) * t) +
        "px;height:" + (a.height + (b.height - a.height) * t) + "px;opacity:0";
      document.body.appendChild(r);
      setTimeout(function () { r.style.opacity = "1"; }, i * 28);
      setTimeout(function () { r.remove(); }, i * 28 + 110);
    })(i);
  }
  function windows() {
    var tpl = document.getElementById("mac-folder-tpl");
    document.querySelectorAll("main .card, main .goals-home").forEach(function (w, n) {
      if (w.querySelector(":scope > .mac-close")) return;
      var h = w.querySelector("h2, h3"); if (!h) return;
      var title = h.textContent.replace(/\s+/g, " ").trim(); if (!title) return;
      var key = "selfstart-closed:" + location.pathname.split("/").slice(-2).join("/") + ":" + (w.id || title);
      var close = document.createElement("button");
      close.type = "button"; close.className = "mac-close"; close.setAttribute("aria-label", "Close the " + title + " window");
      var folder = document.createElement("button");
      folder.type = "button"; folder.className = "mac-folder"; folder.hidden = true;
      folder.setAttribute("aria-label", "Open the " + title + " folder");
      folder.innerHTML = (tpl ? tpl.innerHTML : "") + "<span></span>"; folder.querySelector("span").textContent = title;
      // The title bar holds the close box and the window's own heading, moved in (not copied), so it still reads as the
      // heading for screen readers.
      var bar = document.createElement("div"); bar.className = "mac-titlebar";
      bar.appendChild(close); bar.appendChild(h);
      w.insertBefore(bar, w.firstChild); w.classList.add("mac-win");
      if (w.classList.contains("goals-home")) {
        // The info strip under a Finder window's title, for Your goals: how many, how many met, how many to go.
        var all = w.querySelectorAll(".gh-goal").length, met = w.querySelectorAll(".gh-goal.is-met").length;
        if (all) {
          var info = document.createElement("div"); info.className = "mac-info"; info.setAttribute("aria-hidden", "true");
          info.innerHTML = "<span>" + all + " goals</span><span>" + met + " met</span><span>" + (all - met) + " to go</span>";
          bar.insertAdjacentElement("afterend", info);
        }
      }
      w.parentNode.insertBefore(folder, w);
      function set(closed, save) {
        folder.hidden = !closed;
        if (closed) w.setAttribute("data-mac-closed", ""); else w.removeAttribute("data-mac-closed");
        if (save) try { closed ? localStorage.setItem(key, "1") : localStorage.removeItem(key); } catch (e) {}
      }
      try { if (localStorage.getItem(key) === "1") set(true); } catch (e) {}
      close.addEventListener("click", function () {
        var from = w.getBoundingClientRect(); set(true, true);
        var to = folder.getBoundingClientRect(); zoom(from, to); folder.focus();
      });
      folder.addEventListener("click", function () {
        var from = folder.getBoundingClientRect(); set(false, true);
        zoom(from, w.getBoundingClientRect()); close.focus();
      });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", windows); else windows();
  // The pointing hand wears the Mac's own 1984 watch icon, and its two hands show the real
  // time, redrawn at the turn of every minute and when the tab comes back. Without scripts it keeps the icon's own hands.
  var HAND = %HAND%, FACE = %FACE%, DIGITS = {
    "0": ["###", "#.#", "#.#", "#.#", "###"], "1": ["..#", "..#", "..#", "..#", "..#"], "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"], "4": ["#.#", "#.#", "###", "..#", "..#"], "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"], "7": ["###", "..#", "..#", "..#", "..#"], "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"], ":": [".", "#", ".", "#", "."]};
  function handRows(now) {
    // The watch icon's face is cleared and its two hands drawn to the real time, as true as the pixels allow.
    var rows = HAND.map(function (r) { return r.split(""); });
    if (!FACE.cells.length) return HAND;
    FACE.cells.forEach(function (c) { rows[c[1]][c[0]] = "o"; });
    function hand(turn, len) {
      var a = turn * 2 * Math.PI, x1 = Math.round(FACE.cx + len * Math.sin(a)), y1 = Math.round(FACE.cy - len * Math.cos(a));
      var x = FACE.cx, y = FACE.cy, dx = Math.abs(x1 - x), dy = -Math.abs(y1 - y), sx = x < x1 ? 1 : -1, sy = y < y1 ? 1 : -1, e = dx + dy;
      for (;;) {
        if (FACE.cells.some(function (c) { return c[0] === x && c[1] === y; }) || (x === FACE.cx && y === FACE.cy)) rows[y][x] = "#";
        if (x === x1 && y === y1) break;
        var e2 = 2 * e; if (e2 >= dy) { e += dy; x += sx; } if (e2 <= dx) { e += dx; y += sy; }
      }
    }
    var m = now.getMinutes(), h = now.getHours() % 12 + m / 60;
    hand(m / 60, 3);
    hand(h / 12, 2);
    return rows.map(function (r) { return r.join(""); });
  }
  function svgUrl(rows, scale) {
    var h = rows.length, w = rows[0].length, out = [];
    rows.forEach(function (r, y) {
      [["#", "#000"], ["o", "#fff"]].forEach(function (p) {
        for (var x = 0; x < w; x++) if (r[x] === p[0]) { var e = x; while (r[e + 1] === p[0]) e++; out.push("<rect x='" + x + "' y='" + y + "' width='" + (e - x + 1) + "' height='1' fill='" + p[1] + "'/>"); x = e; }
      });
    });
    var svg = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 " + w + " " + h + "' width='" + w * scale + "' height='" + h * scale + "' shape-rendering='crispEdges'>" + out.join("") + "</svg>";
    return "url(\"data:image/svg+xml," + svg.replace(/</g, "%3C").replace(/>/g, "%3E").replace(/#/g, "%23") + "\")";
  }
  var tick = null;
  function wear() {
    var now = new Date();
    d.style.setProperty("--cursor-hand", svgUrl(handRows(now), 2) + " 21 1, pointer");
    clearTimeout(tick);
    tick = setTimeout(wear, 60000 - (now.getSeconds() * 1000 + now.getMilliseconds()) + 20);
  }
  wear();
  document.addEventListener("visibilitychange", function () { if (!document.hidden) wear(); });
  // Startup chord for Reboot (a click, so the browser lets it play): a bright major chord fading out, like 1987.
  window.ssChime = function () {
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC || !soundOn() || !paper()) return;
    try {
      var a = new AC(), t = a.currentTime + 0.02, out = a.createGain(), lp = a.createBiquadFilter();
      lp.type = "lowpass"; lp.frequency.value = 3200; out.gain.value = 0.22; out.connect(lp); lp.connect(a.destination);
      [261.63, 329.63, 392.0, 523.25, 659.25].forEach(function (f, i) {
        [0, 1.8].forEach(function (cents) {
          var o = a.createOscillator(), g = a.createGain();
          o.type = i % 2 ? "triangle" : "sawtooth"; o.frequency.value = f * Math.pow(2, cents / 1200);
          g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(i % 2 ? 0.5 : 0.18, t + 0.015);
          g.gain.exponentialRampToValueAtTime(0.0001, t + 1.9);
          o.connect(g); g.connect(out); o.start(t); o.stop(t + 2);
        });
      });
      setTimeout(function () { a.close(); }, 2300);
    } catch (e) {}
  };
})();
</script>"""


# ------------------------------------------------------------------------------------------------ About icon animations
# Pixel-level animations for the About box's icons: each one is a
# sequence of one-bit frames worked out from the 1984 icon itself, shown in steps while pointed at. Frame 0 is always the
# icon as Susan Kare drew it. Frames are sets of (x, y) ink pixels; y may go above 0 (the Trash lid lifts off the top).
import math as _math


def _pix(name):
    g = MAC.get(name) or []
    return {(x, y) for y, r in enumerate(g) for x, c in enumerate(r) if c == "#"}


def _move(pts, dx, dy):
    return {(x + dx, y + dy) for x, y in pts}


def _anim_bin():
    """The lid lifts off with its own bottom edge, the can shows its rim the moment the lid leaves, the lid floats up
    level with a little drift, then settles back."""
    p = _pix("bin")
    lid = {q for q in p if q[1] <= 5}
    can = p - lid
    rim = {(x, 6) for x in range(7, 28)}  # the can's open top
    out = [set(p)]
    # The lid stays level (tipping it broke its lines into uneven steps) and drifts a pixel as it floats.
    for dy, dx in ((-2, 0), (-4, 0), (-6, 1), (-7, 1), (-7, 1), (-6, 1), (-4, 0), (-2, 0)):
        out.append(can | rim | _move(lid, dx, dy))
    return out


def _anim_wings():
    p = _pix("mail-wings")
    wings = {q for q in p if q[0] < 8 or q[0] > 24}
    body = p - wings
    out = []
    for f, bob in ((1, 0), (0.3, -1), (-0.6, -2), (0.3, -1)):
        w = {(x, round(12 + (y - 12) * f)) for x, y in wings}
        out.append(_move(body | w, 0, bob))
    return out


def _poly(pts):
    """Outline of a closed polygon."""
    edge = set()
    for i in range(len(pts)):
        edge |= _line(pts[i], pts[(i + 1) % len(pts)])
    return edge


def _inside(pt, poly):
    x, y = pt
    hit = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def _anim_briefcase():
    """The lid swings down on its hinge, drawn as a real panel in the icon's own oblique view: upright, then tipping
    forward, then lying exactly over the case, hiding the tray inside as it closes, and opening again."""
    p = _pix("briefcase")
    base = {q for q in p if q[1] >= 17}
    out = [set(p)]
    hinge_l, hinge_r = (9, 17), (31, 17)
    for deg in (72, 54, 36, 18, 0, 0, 18, 36, 54, 72):
        a = _math.radians(deg)
        ox, oy = -8 * _math.cos(a), 8 * _math.cos(a) - 15 * _math.sin(a)  # forward is down-left, up is up
        free_l = (round(hinge_l[0] + ox), round(hinge_l[1] + oy))
        free_r = (round(hinge_r[0] + ox), round(hinge_r[1] + oy))
        quad = [hinge_l, hinge_r, free_r, free_l]
        covered = {q for q in base if _inside((q[0] + 0.5, q[1] + 0.5), quad) and q[1] != 17}
        frame = (base - covered) | _poly(quad)
        # The lid's bevel: a second line just inside its free edge and sides, like the icon's own double edge.
        cx, cy = sum(q[0] for q in quad) / 4, sum(q[1] for q in quad) / 4
        inset = [(round(x + (cx - x) * 0.16), round(y + (cy - y) * 0.16)) for x, y in quad]
        # Drawn along the lid's own edges (not straight up and down, which left two stray strokes standing above the
        # case once it was shut), so a closed lid shows a neat inner border on top of the case.
        if deg >= 10:  # a shut lid is plain: an inner border there doubled the right edge
            frame |= _line(inset[2], inset[3]) | _line(inset[3], inset[0]) | _line(inset[2], inset[1])
        out.append(frame)
    return out


def _anim_hands():
    """A real handshake: the clasped hands pump up and down while both sleeves stay put, so the arms bend between them.
    Nothing moves sideways, so nothing is cropped."""
    p = _pix("apple-link")
    def bend(x):  # 0 at the sleeves, 1 where the hands clasp
        return max(0.0, min(1.0, (x - 5) / 10 if x < 16 else (28 - x) / 10))
    return [{(x, y + round(amp * bend(x))) for x, y in p} for amp in (0, -1, -2, -3, -2, -1, 0, 1, 2, 3, 2, 1)]


def _anim_globe():
    g = MAC.get("global") or []
    p = _pix("global")
    rim, inside = set(), {}
    for y, r in enumerate(g):
        ink = [x for x, c in enumerate(r) if c == "#"]
        if not ink:
            continue
        lo, hi = ink[0], ink[-1]
        rim |= {(lo, y), (hi, y)}
        if hi - lo > 2:
            inside[y] = (lo, hi)
    # The whole outline: every ink pixel that touches the space outside the globe (flood-filled from the corners).
    outside, todo = set(), [(-1, -1)]
    while todo:
        x, y = todo.pop()
        if (x, y) in outside or (x, y) in p or not (-1 <= x <= 32 and -1 <= y <= 32):
            continue
        outside.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    rim |= {q for q in p if any((q[0] + i, q[1] + j) in outside for i in (-1, 0, 1) for j in (-1, 0, 1))}
    inner = [q for q in p if q[1] in inside and inside[q[1]][0] < q[0] < inside[q[1]][1]]
    parity = 0 if sum((x + y) % 2 == 0 for x, y in inner) >= len(inner) / 2 else 1
    out = []
    for k in range(8):
        turn = k * _math.pi / 4
        frame = set(rim) | {q for q in p if q[1] not in inside}
        if k == 0:
            out.append(set(p))  # frame 0 is the icon exactly as drawn
            continue
        for y, (lo, hi) in inside.items():
            cx, rad = (lo + hi) / 2, (hi - lo) / 2
            for x in range(lo + 1, hi):
                lon = _math.asin(max(-1, min(1, (x - cx) / rad))) + turn
                lon = (lon + _math.pi) % (2 * _math.pi) - _math.pi
                if abs(lon) > _math.pi / 2:  # the far side: the near side's land, seen from behind
                    lon = (_math.pi - lon) if lon > 0 else (-_math.pi - lon)
                sx = round(cx + rad * _math.sin(lon))
                # The land is a 50% dither, so sampling one pixel breaks it up. Look at the land around the source spot
                # instead, and redraw it as the same checker, so continents stay whole as they turn.
                land = sum((sx + i, y + j) in p for i in (-1, 0, 1) for j in (-1, 0, 1) if lo < sx + i < hi)
                if land >= 3 and (x + y) % 2 == parity:
                    frame.add((x, y))
        out.append(frame)
    return out


def _line(a, b):
    (x0, y0), (x1, y1) = a, b
    dx, dy, sx, sy = abs(x1 - x0), -abs(y1 - y0), 1 if x0 < x1 else -1, 1 if y0 < y1 else -1
    e, pts = dx + dy, set()
    while True:
        pts.add((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * e
        if e2 >= dy:
            e += dy; x0 += sx
        if e2 <= dx:
            e += dx; y0 += sy


def _anim_paper():
    """The newspaper opens: its inside sheets swing out from the fold in small, even steps, then close the same way."""
    p = _pix("newspaper")
    front = (0, 3, 27, 28)
    def sheet(deg):
        a = _math.radians(-deg)
        px, py = front[0], front[3]  # hinged at the bottom left, like pages fanning from the fold
        corners = [(front[0], front[1]), (front[2], front[1]), (front[2], front[3]), (front[0], front[3])]
        rot = [(round(px + (x - px) * _math.cos(a) - (y - py) * _math.sin(a)), round(py + (x - px) * _math.sin(a) + (y - py) * _math.cos(a))) for x, y in corners]
        return {q for q in _poly(rot) if not (front[0] <= q[0] <= front[2] and front[1] <= q[1] <= front[3])}
    out = []
    for t in (0, 0.17, 0.33, 0.5, 0.67, 0.83, 1, 1, 0.83, 0.67, 0.5, 0.33, 0.17):
        frame = set(p)
        for spread in (10, 20, 30):  # three sheets, each opening a little farther than the one before
            if t:
                frame |= sheet(spread * t)
        out.append(frame)
    return out


def _anim_page():
    p = _pix("link-addresses")
    lines = sorted({y for x, y in p if 8 <= x <= 21 and y not in (1, 31)})
    text = {q for q in p if 8 <= q[0] <= 21 and q[1] in lines}
    page = p - text
    rows = sorted(lines)
    out = [set(p), set(page)]
    for n in range(1, len(rows) + 1):
        out.append(page | {q for q in text if q[1] in rows[:n]})
    out.append(set(p))
    return out


def _anim_library():
    """The books drop in one after another, each landing overlapping the next one's fall: the lying stack fills from the
    bottom up, then the standing books slot down onto the shelf, and they rest a moment. The loop starts from the whole
    library sliding down out of the frame. The icon clips them, so they fall in from its top edge."""
    p = _pix("library")
    def band(x0, x1, y0, y1):
        return {q for q in p if x0 <= q[0] <= x1 and y0 <= q[1] <= y1}
    books = [band(0, 12, 27, 31), band(0, 12, 23, 27), band(0, 12, 20, 23), band(0, 12, 16, 20), band(0, 12, 13, 16),
             band(13, 18, 0, 31), band(18, 22, 0, 31), band(22, 27, 0, 31), band(27, 31, 0, 31)]
    fall = (-24, -14, -6, -1, 0)  # falling faster as it nears the shelf, then landing
    # Frame 0 is the whole library as drawn (the icon at rest); it slides down out of the frame, then the books fall in.
    frames = [set(p), _move(p, 0, 8), _move(p, 0, 20), set()]
    for f in range(2 * len(books) + len(fall)):
        frame = set()
        for i, b in enumerate(books):
            k = f - 2 * i
            if k >= 0:
                frame |= _move(b, 0, fall[min(k, len(fall) - 1)])
        frames.append(frame)
    frames += [set(p)] * 4
    return frames


ABOUT_ANIMS = {"bin": _anim_bin, "mail-wings": _anim_wings, "briefcase": _anim_briefcase, "apple-link": _anim_hands,
               "global": _anim_globe, "newspaper": _anim_paper, "link-addresses": _anim_page, "library": _anim_library}
ANIM_STEP = 0.13  # seconds a frame


def _path(pts):
    """Ink pixels as one compact SVG path, a run per row."""
    d, rows = [], {}
    for x, y in pts:
        rows.setdefault(y, []).append(x)
    for y in sorted(rows):
        xs = sorted(rows[y])
        i = 0
        while i < len(xs):
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
                j += 1
            d.append(f"M{xs[i]} {y}h{xs[j] - xs[i] + 1}v1h-{xs[j] - xs[i] + 1}z")
            i = j + 1
    return "".join(d)


def anim_svg(name):
    """An About icon with its animation frames, one path a frame; CSS shows frame 0 at rest and steps through on hover."""
    make = ABOUT_ANIMS.get(name)
    if not make or name not in MAC:
        return mac_svg(name)
    frames = make()
    paths = "".join(f'<path class="af" style="--i: {i}" d="{_path(f)}"/>' for i, f in enumerate(frames))
    clip = ' style="overflow: hidden"' if name == "library" else ""
    return (f'<svg class="about-anim"{clip} viewBox="0 0 32 32" fill="currentColor" shape-rendering="crispEdges" aria-hidden="true" '
            f'focusable="false" data-n="{len(frames)}">{paths}</svg>')



# ------------------------------------------------------------------------------------------------- the Happy Mac's faces
# The About box's Happy Mac makes a different face each time it's pointed at: sixteen little
# animations built from its own face, a pixel at a time, with the classic hooked nose and the Mac itself untouched.
# The screen's inside is x 9 to 21, y 4 to 16. Frame 0 of each is the Mac exactly as drawn.
def _g(*rows_at):
    """Pixels from (x, y, "##.#") strings: '#' is ink."""
    out = set()
    for x, y, row in rows_at:
        for i, c in enumerate(row):
            if c == "#":
                out.add((x + i, y))
    return out


EYES = {
    "open": _g((13, 7, "#"), (13, 8, "#"), (20, 7, "#"), (20, 8, "#")),
    "shut": _g((12, 8, "###"), (19, 8, "###")),
    "half": _g((13, 8, "#"), (20, 8, "#")),
    "left": _g((12, 7, "#"), (12, 8, "#"), (19, 7, "#"), (19, 8, "#")),
    "right": _g((14, 7, "#"), (14, 8, "#"), (21, 7, "#"), (21, 8, "#")),
    "up": _g((13, 6, "#"), (13, 7, "#"), (20, 6, "#"), (20, 7, "#")),
    "wide": _g((12, 6, "###"), (12, 7, "#.#"), (12, 8, "###"), (19, 6, "###"), (19, 7, "#.#"), (19, 8, "###")),
    "wink": _g((13, 7, "#"), (13, 8, "#"), (19, 8, "###")),
    "x": _g((12, 6, "#.#"), (13, 7, "#"), (12, 8, "#.#"), (19, 6, "#.#"), (20, 7, "#"), (19, 8, "#.#")),
    "happy": _g((12, 8, "#.#"), (13, 7, "#"), (19, 8, "#.#"), (20, 7, "#")),  # laughing ^ ^
}
NOSE = _g((17, 7, "#"), (17, 8, "#"), (17, 9, "#"), (17, 10, "#"), (16, 11, "##"))
MOUTHS = {
    "smile": _g((14, 13, "#....#"), (15, 14, "####")),
    "flat": _g((15, 14, "####")),
    "frown": _g((15, 13, "####"), (14, 14, "#....#")),
    "o": _g((15, 13, "####"), (15, 14, "#..#"), (15, 15, "####")),
    "grin": _g((14, 13, "######"), (14, 14, "#....#"), (15, 15, "####")),
    "tongue": _g((14, 13, "#....#"), (15, 14, "####"), (17, 15, "##")),
    "kiss": _g((16, 13, "##"), (16, 14, "##")),
    "wavy": _g((14, 14, "#.#.#."), (15, 13, "#.#.#")),
    "small": _g((16, 14, "##")),
}
BROWS = {"up": _g((12, 4, "###"), (19, 4, "###")), "down": _g((12, 5, "###"), (19, 5, "###"))}


def _face(eyes="open", mouth="smile", extra=frozenset(), nose=True):
    return EYES[eyes] | MOUTHS[mouth] | (NOSE if nose else set()) | set(extra)


def _faces():
    mac = _pix("mac-happy")
    face0 = _face()
    body = {q for q in mac if not (9 <= q[0] <= 21 and 4 <= q[1] <= 16)}
    sad = _pix("mac-unhappy")
    sad_face = {q for q in sad if 9 <= q[0] <= 21 and 4 <= q[1] <= 16}
    def z(x, y):
        return _g((x, y, "###"), (x + 1, y + 1, "#"), (x, y + 2, "###"))
    heart = _g((0, 0, "##.##"), (0, 1, "#####"), (1, 2, "###"), (2, 3, "#"))
    # An eighth note: a round filled head, a stem, and a curled flag.
    note = _g((2, 0, "##."), (2, 1, "#.#"), (2, 2, "#..#"), (2, 3, "#.."), (1, 4, "##"), (0, 5, "###"), (0, 6, "##"))
    def at(shape, dx, dy):
        return _move(shape, dx, dy)
    tear = lambda y: {(12, y), (12, y + 1)}
    dots = lambda n: {(11 + 3 * i, 5) for i in range(n)}
    A = {}  # name: list of (face pixels, body offset or None)
    A["blink"] = [_face(e) for e in ("open", "half", "shut", "half", "open", "open", "open")]
    A["wink"] = [_face("open", m) for m in ("smile",)] + [_face("wink", m) for m in ("smile", "grin", "grin", "smile")] + [face0]
    A["frown"] = [_face("open", m) for m in ("smile", "flat", "frown", "frown", "frown", "flat", "smile")]
    A["surprise"] = [face0, _face("wide", "small"), _face("wide", "o"), _face("wide", "o"), _face("wide", "o"), _face("open", "small"), face0]
    A["look"] = [_face(e) for e in ("open", "left", "left", "open", "right", "right", "open")]
    # The Z's and the note float up out of the Mac's top right corner, clear of the face.
    A["sleep"] = ([_face(e, "flat") for e in ("half", "shut")] + [_face("shut", "flat", z(26 + k, -1 - 3 * k)) for k in range(3)]
                  + [_face("shut", "small", z(28, -8) | z(25, -2)), _face("half", "flat"), face0])
    A["tongue"] = [face0, _face("open", "tongue"), _face("wink", "tongue"), _face("open", "tongue"), _face("wink", "tongue"), face0]
    A["dizzy"] = [face0, _face("x", "wavy"), _face("x", "flat"), _face("x", "wavy"), _face("x", "flat"), _face("half", "flat"), face0]
    A["cry"] = [_face("open", "frown"), _face("half", "frown")] + [_face("half", "frown", tear(9 + 2 * k)) for k in range(3)] + [_face("open", "flat"), face0]
    # The note drifts up the Mac's right side and stops inside its height, clear of the dialog's border.
    A["whistle"] = [face0] + [_face("open", "kiss", at(note, 29 + (k + 1) // 2, 11 - 3 * k)) for k in range(4)] + [face0]
    A["brows"] = [_face("open", "smile", BROWS[b]) for b in ("down", "up", "down", "up", "down")] + [face0]
    A["sadmac"] = [face0, _face("half", "flat"), sad_face, sad_face, sad_face, _face("half", "flat"), face0]
    A["think"] = [face0, _face("up", "flat"), _face("up", "flat", dots(1)), _face("up", "flat", dots(2)), _face("up", "flat", dots(3)), _face("open", "smile"), face0]
    # These move the whole Mac (a bounce, a hop, a heart that floats out above it): frames include the body.
    A["laugh"] = [(f, dy) for f, dy in ((face0, 0), (_face("happy", "grin"), -2), (_face("happy", "grin"), 0), (_face("happy", "grin"), -2), (_face("happy", "grin"), 0), (face0, 0))]
    A["hiccup"] = [(f, dy) for f, dy in ((face0, 0), (_face("wide", "small"), -3), (_face("open", "flat"), 0), (face0, 0), (_face("shut", "small"), -3), (face0, 0))]
    A["kiss"] = [(face0, 0), (_face("wink", "kiss"), 0)] + [(_face("wink", "kiss") | at(heart, 24, -1 - 3 * k), 0) for k in range(3)] + [(face0, 0)]
    # Each face plays once and holds its last frame, so it ends on the expression, not back on the smile. END is the frame each one stops on.
    END = {"blink": 2, "wink": 2, "frown": 3, "surprise": 2, "look": 4, "sleep": 5, "tongue": 2, "dizzy": 1, "cry": 4,
           "whistle": 4, "brows": 3, "sadmac": 2, "think": 4, "laugh": 4, "hiccup": 2, "kiss": 4}
    A = {name: frames[:END[name] + 1] for name, frames in A.items()}
    return body, face0, A


# Each click retitles the About box after the face: "SelfStart OS: Sleepy Edition".
EDITIONS = {"blink": "Blinky", "wink": "Winky", "frown": "Grumpy", "surprise": "Surprised", "look": "Curious",
            "sleep": "Sleepy", "tongue": "Cheeky", "dizzy": "Dizzy", "cry": "Teary", "whistle": "Whistling", "brows": "Sly",
            "sadmac": "Sad Mac", "think": "Thoughtful", "laugh": "Giggly", "hiccup": "Hiccupy", "kiss": "Lovey"}


def faces_svg():
    """The About box's Happy Mac with all its faces: the body, its resting face, and each animation's frames, every one
    a path. CSS plays one animation, picked at random by the page each time the Mac is pointed at (data-play)."""
    if "mac-happy" not in MAC:
        return ""
    body, face0, A = _faces()
    parts = [f'<path class="mb" d="{_path(body)}"/>', f'<path class="mf-rest" d="{_path(face0)}"/>']
    for name, frames in A.items():
        moving = isinstance(frames[0], tuple)
        for i, fr in enumerate(frames):
            if moving:
                pts = _move(body | fr[0], 0, fr[1])
            else:
                pts = fr
            last = " last" if i == len(frames) - 1 else ""
            parts.append(f'<path class="mf{last}" data-a="{name}" style="--i: {i}" d="{_path(pts)}"/>')
    names = ",".join(A)
    editions = html.escape(json.dumps(EDITIONS))
    return (f'<button type="button" class="about-mac-btn" aria-label="Make the Mac make a face" data-editions="{editions}">'
            f'<svg class="about-mac" viewBox="0 0 32 32" fill="currentColor" shape-rendering="crispEdges" aria-hidden="true" '
            f'focusable="false" data-names="{names}">{"".join(parts)}</svg></button>')


def faces_css():
    """Each face plays once on a click and holds its last frame. Without Animations, a click shows the last frame at once."""
    if "mac-happy" not in MAC:
        return ""
    _, _, A = _faces()
    css = [".about-mac-btn { display: block; flex: none; padding: 0; margin: 0; background: none; border: 0; line-height: 0; color: var(--text); }",
           ".about-mac { width: 64px; height: 64px; overflow: visible; } .about-mac .mf { visibility: hidden; }",
           ".about-mac[data-play] .mf-rest { visibility: hidden; }",
           "@keyframes af-blip { 0%, 99.9% { visibility: visible; } 100% { visibility: hidden; } }",
           "@keyframes af-stay { 0%, 100% { visibility: visible; } }"]
    for name, frames in A.items():
        n, sel = len(frames), f'.about-mac[data-play="{name}"]'
        css.append(f'{sel} .mf.last[data-a="{name}"] {{ visibility: visible; }}')
        css.append(f':root:has(#motion:checked) {sel} .mf.last[data-a="{name}"] {{ visibility: hidden; }}')
        css.append(f':root:has(#motion:checked) {sel} .mf[data-a="{name}"] {{ animation: af-blip {FACE_STEP}s linear 1 forwards; '
                   f'animation-delay: calc(var(--i) * {FACE_STEP}s); }}')
        css.append(f':root:has(#motion:checked) {sel} .mf.last[data-a="{name}"] {{ animation-name: af-stay; animation-duration: 0.01s; }}')
        if isinstance(frames[0], tuple):
            css.append(f'{sel} .mb {{ visibility: hidden; }}')
    return "\n".join(css) + "\n"


FACE_STEP = 0.18  # a touch slower than the icons, so each face reads

def anim_js():
    """pages/about-anim.js: every About icon's frames, in one shared file the About box loads the first time it opens,
    so each page doesn't carry them."""
    data = {n: anim_svg(n) for n in ABOUT_ANIMS if n in MAC}
    data["__mac"] = faces_svg()
    return "window.SS_ABOUT_ANIM = " + json.dumps(data) + ";\n"


ANIM_CSS = (".about-anim { overflow: visible; }\n.about-anim .af { visibility: hidden; }\n.about-anim .af:first-child { visibility: visible; }\n"
            # Written out per frame count, with plain numbers: a shorthand mixing var() left Chrome with a 0s duration, so
            # nothing played (2026-11-21).
            + "".join(f"@keyframes af-show-{n} {{ 0% {{ visibility: visible; }} {100 / n:.3f}%, 100% {{ visibility: hidden; }} }}\n"
                      f":root:has(#motion:checked) .about-item:hover .about-anim[data-n=\"{n}\"] .af {{ animation-name: af-show-{n}; "
                      f"animation-duration: {n * ANIM_STEP:.2f}s; animation-timing-function: linear; animation-iteration-count: infinite; "
                      f"animation-delay: calc(var(--i) * {ANIM_STEP}s - {n * ANIM_STEP + 0.005:.3f}s); }}\n"  # 5ms early, so two frames never meet
                      for n in sorted({len(f()) for f in ABOUT_ANIMS.values()} if MAC else [])))

PAPER_JS = PAPER_JS.replace("%HAND%", json.dumps(HAND)).replace("%FACE%", json.dumps(FACE))

BANNER_TEXT = "YOU'RE ON!"
BANNER_ART = ("mac-happy", "cow", "bucket", "mail-wings", "newspaper")
