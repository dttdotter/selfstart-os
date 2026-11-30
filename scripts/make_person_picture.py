#!/usr/bin/env python3
"""A picture of someone in your People, from a photo.

    python3 scripts/make_person_picture.py <photo> <person id> photo      the photo as it is, cropped square
    python3 scripts/make_person_picture.py <photo> <person id> sketched   the photo turned into a line drawing
    python3 scripts/make_person_picture.py <photo> <person id> sketch     a photo of your own sketch, cleaned up
    python3 scripts/make_person_picture.py --reset <person id>            back to their initials

It's saved as scripts/assets/drawings/people/<id>.jpg (a photo) or .png (a drawing, transparent, so its lines take the
theme's ink). An older picture is kept in originals/. Reads iPhone photos (HEIC too) on a Mac. Needs Pillow. Pictures of
people are never committed.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scripts" / "assets" / "drawings" / "people"


def keep_old(pid):
    for old in OUT.glob(f"{pid}.*"):
        (OUT / "originals").mkdir(parents=True, exist_ok=True)
        old.replace(OUT / "originals" / f"{pid}-before-{old.stat().st_mtime_ns}{old.suffix}")


def square(im):
    side = min(im.size)
    left, top = (im.width - side) // 2, max(0, (im.height - side) // 3)
    return im.crop((left, top, left + side, top + side))


def sketched(im):
    """A pencil-style line drawing from a photo: dark lines where the photo has edges and shadows, paper everywhere else,
    as ink on a transparent background."""
    from PIL import Image, ImageFilter, ImageOps, ImageChops
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=1)
    inv = ImageOps.invert(g).filter(ImageFilter.GaussianBlur(18))
    # color dodge: g / (1 - inv), the classic pencil sketch
    gp, ip = g.load(), inv.load()
    w, h = g.size
    out = Image.new("L", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            b = ip[x, y]
            op[x, y] = 255 if b >= 255 else min(255, gp[x, y] * 255 // (255 - b))
    ink = ImageOps.invert(out)
    ink = ink.point(lambda v: 0 if v < 28 else min(255, int((v - 28) * 2.4)))   # quiet the paper, deepen the lines
    ink = ImageChops.lighter(ink.filter(ImageFilter.MinFilter(1)), ink)
    art = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    art.putalpha(ink)
    return art


def main(args):
    if args[:1] == ["--reset"] and len(args) == 2:
        keep_old(args[1])
        print("Back to their initials.")
        return
    if len(args) != 3 or args[2] not in ("photo", "sketched", "sketch"):
        raise SystemExit(__doc__)
    photo, pid, mode = Path(args[0]).expanduser(), args[1], args[2]
    if not re.fullmatch(r"[a-z0-9-]{1,80}", pid) or not (ROOT / "people" / pid / "_profile.md").exists():
        raise SystemExit(f"There's no people/{pid}/ card.")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from sketch_portrait import load, portrait
    OUT.mkdir(parents=True, exist_ok=True)
    if mode == "sketch":
        art = portrait(photo)
        keep_old(pid)
        art.save(OUT / f"{pid}.png", optimize=True)
    else:
        im = square(load(photo)).resize((600, 600))
        keep_old(pid)
        if mode == "photo":
            im.save(OUT / f"{pid}.jpg", quality=88)
        else:
            sketched(im).save(OUT / f"{pid}.png", optimize=True)
    print("Saved their picture.")


if __name__ == "__main__":
    main(sys.argv[1:])
