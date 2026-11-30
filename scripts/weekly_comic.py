#!/usr/bin/env python3
"""Turn a photo of your Monday comic into clean line work for the Week Zine's cover.

    python3 scripts/weekly_comic.py <photo> [--week YYYY-MM-DD] [--alt "what the comic shows and says"] [--keep-color]

Keeps only the dark ink on a transparent background, so it prints in black or in the vibe's color: the paper is evened
out first, so shadows, paper texture, and marks pressed through from the other side drop away, and warm accents like
orange shading fade out (--keep-color keeps every mark). Saves scripts/assets/comics/<Monday>.png, the original next to it
in originals/, and the alt text in <Monday>.txt. The week comes from --week, else a date in the file name like 112326,
else this week's Monday."""
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sketch_portrait import load, ink_box  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scripts" / "assets" / "comics"


def monday_of(d):
    return d - timedelta(days=d.weekday())


def week_for(photo, given):
    if given:
        return monday_of(date.fromisoformat(given))
    m = re.search(r"(\d{2})(\d{2})(\d{2})(?!\d)", Path(photo).stem)
    if m:
        try:
            return monday_of(date(2000 + int(m.group(3)), int(m.group(1)), int(m.group(2))))
        except ValueError:
            pass
    return monday_of(date.today())


def drop_edges(ink):
    """Dark shapes touching the photo's edge are the table or the page's shadow beyond the paper, not the drawing: clear them.
    The comic's own frames sit inside the paper, so they stay."""
    from PIL import ImageDraw
    solid = ink.point(lambda v: 255 if v > 12 else 0)   # faint shading at the photo's edge counts too
    w, h = solid.size
    px = solid.load()
    edge = [(x, 0) for x in range(0, w, 3)] + [(x, h - 1) for x in range(0, w, 3)] + [(0, y) for y in range(0, h, 3)] + [(w - 1, y) for y in range(0, h, 3)]
    for xy in edge:
        if px[xy] == 255:
            ImageDraw.floodfill(solid, xy, 128)
    mask = solid.point(lambda v: 0 if v == 128 else 255)
    return Image.composite(ink, Image.new("L", ink.size, 0), mask)


def line_work(photo, keep_color=False):
    im = load(photo).convert("RGB")
    im.thumbnail((2400, 2400))
    r, _, _ = im.split()
    gray = ImageOps.grayscale(im) if keep_color else r   # red alone drops orange and other warm accents
    paper = gray.filter(ImageFilter.GaussianBlur(40))
    px, pp = gray.load(), paper.load()
    w, h = gray.size
    ink = Image.new("L", (w, h), 0)
    ik = ink.load()
    for y in range(h):
        for x in range(w):
            ratio = px[x, y] / max(pp[x, y], 1)
            a = (0.74 - ratio) / 0.28           # a little stricter than portraits: pressed-through marks stay out
            ik[x, y] = 0 if a <= 0 else 255 if a >= 1 else int(a * 255)
    ink = ink.filter(ImageFilter.MedianFilter(3))
    ink = drop_edges(ink)
    ink = ink.point(lambda v: 0 if v < 40 else v)   # a whisper of gray isn't a line
    box = ink_box(ink)
    if not box:
        raise SystemExit("No ink found in that photo. Try a brighter photo, or --keep-color.")
    pad = int(max(box[2] - box[0], box[3] - box[1]) * 0.02)
    box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, w), min(box[3] + pad, h))
    ink = ink.crop(box)
    out = Image.new("RGBA", ink.size, (0, 0, 0, 0))
    out.putalpha(ink)
    if out.width > 1600:
        out = out.resize((1600, round(out.height * 1600 / out.width)), Image.LANCZOS)
    return out


def main(args):
    if not args or args[0].startswith("-"):
        raise SystemExit(__doc__)
    photo = args[0]
    opt = lambda k: args[args.index(k) + 1] if k in args and args.index(k) + 1 < len(args) else None
    week = week_for(photo, opt("--week"))
    art = line_work(photo, "--keep-color" in args)
    (OUT / "originals").mkdir(parents=True, exist_ok=True)
    dest = OUT / f"{week.isoformat()}.png"
    art.save(dest)
    keep = OUT / "originals" / f"{week.isoformat()}{Path(photo).suffix.lower()}"
    if Path(photo).resolve() != keep.resolve():   # rerunning on the kept original is fine
        shutil.copy2(photo, keep)
    if opt("--alt"):
        (OUT / f"{week.isoformat()}.txt").write_text(opt("--alt").strip() + "\n", encoding="utf-8")
    print(f"Saved the comic for the week of {week.isoformat()}: {dest.relative_to(ROOT)} ({art.width} x {art.height})")


if __name__ == "__main__":
    main(sys.argv[1:])
