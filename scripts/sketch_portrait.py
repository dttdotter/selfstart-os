#!/usr/bin/env python3
"""Turn a photo of one of your sketches into a People OS portrait: the ink on a transparent background, cropped, about
900 pixels tall, so it takes each theme's text color in SelfStart OS (is_line_art in the builder).

    python3 scripts/sketch_portrait.py <photo> <person id> [--keep-color] [--preview <file.jpg>]

Works with iPhone photos (HEIC too, through macOS sips). The paper is evened out first, so shadows and texture drop away.
By default only the dark ink line stays and colored accents (like orange shading) fade out, like the earlier portraits.
--keep-color keeps every mark. It writes scripts/assets/drawings/people/<id>.png and keeps the original photo next to it in
originals/. --preview also saves a copy on white to look at first, and writes nothing else."""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scripts" / "assets" / "drawings" / "people"


def load(photo):
    """Opens any photo, through sips when Pillow can't read it (HEIC from an iPhone)."""
    try:
        im = Image.open(photo)
        im.load()
    except Exception:
        tmp = Path(tempfile.mkdtemp()) / "photo.png"
        subprocess.run(["sips", "-s", "format", "png", str(photo), "--out", str(tmp)], check=True, capture_output=True)
        im = Image.open(tmp)
        im.load()
    return ImageOps.exif_transpose(im).convert("RGB")


def ink_box(ink):
    """The drawing's bounds, from rows and columns with real ink in them, so a few specks of grain or the paper's edge
    don't stretch the crop."""
    solid = ink.point(lambda v: 255 if v > 128 else 0)
    w, h = solid.size
    px = solid.load()
    rows = [sum(1 for x in range(0, w, 2) if px[x, y]) for y in range(h)]
    cols = [sum(1 for y in range(0, h, 2) if px[x, y]) for x in range(w)]
    need_r, need_c = max(3, w // 400), max(3, h // 400)
    ys = [y for y, n in enumerate(rows) if n >= need_r]
    xs = [x for x, n in enumerate(cols) if n >= need_c]
    if not ys or not xs:
        return None
    # A lone line far from the drawing (a table edge) is dropped: keep the longest run of rows with ink close together.
    runs, start = [], ys[0]
    for a, b in zip(ys, ys[1:]):
        if b - a > h // 20:
            runs.append((start, a)); start = b
    runs.append((start, ys[-1]))
    top, bottom = max(runs, key=lambda r: r[1] - r[0])
    return (xs[0], top, xs[-1] + 1, bottom + 1)


def portrait(photo, keep_color=False):
    im = load(photo)
    im.thumbnail((2000, 2000))
    r, g, b = im.split()
    # Dark ink is dark in every channel. Orange and other warm accents are light in red, so red alone drops them.
    gray = ImageOps.grayscale(im) if keep_color else r
    # Even out the paper: divide by a blurred copy, so shadows and paper texture go white.
    paper = gray.filter(ImageFilter.GaussianBlur(40))
    px, pp = gray.load(), paper.load()
    w, h = gray.size
    ink = Image.new("L", (w, h), 0)
    ik = ink.load()
    for y in range(h):
        for x in range(w):
            ratio = px[x, y] / max(pp[x, y], 1)          # 1 on clean paper, lower on ink
            a = (0.82 - ratio) / 0.32                     # soft edge: faint marks fade, dark lines stay solid
            ik[x, y] = 0 if a <= 0 else 255 if a >= 1 else int(a * 255)
    ink = ink.filter(ImageFilter.MedianFilter(3))       # specks of paper grain
    box = ink_box(ink)
    if not box:
        raise SystemExit("No ink found in that photo. Try a brighter photo, or --keep-color.")
    pad = int(max(box[2] - box[0], box[3] - box[1]) * 0.04)
    box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, w), min(box[3] + pad, h))
    ink = ink.crop(box)
    out = Image.new("RGBA", ink.size, (0, 0, 0, 0))
    out.putalpha(ink)
    scale = 900 / max(out.size)
    return out.resize((round(out.width * scale), round(out.height * scale)), Image.LANCZOS)


def main(args):
    if len(args) < 2:
        raise SystemExit(__doc__)
    photo, pid = Path(args[0]).expanduser(), args[1]
    keep = "--keep-color" in args
    art = portrait(photo, keep)
    if "--preview" in args:
        dest = Path(args[args.index("--preview") + 1])
        bg = Image.new("RGBA", art.size, (255, 255, 255, 255))
        bg.alpha_composite(art)
        bg.convert("RGB").save(dest, quality=90)
        print(f"Preview: {dest}")
        return
    if not (ROOT / "people" / pid / "_profile.md").exists():
        raise SystemExit(f"There's no people/{pid}/ card.")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "originals").mkdir(exist_ok=True)
    for old in OUT.glob(f"{pid}.*"):
        old.replace(OUT / "originals" / f"{pid}-before-{old.stat().st_mtime_ns}{old.suffix}")   # a redo keeps the old one
    art.save(OUT / f"{pid}.png", optimize=True)
    original = OUT / "originals" / f"{pid}{photo.suffix.lower() or '.jpg'}"
    original.write_bytes(photo.read_bytes())
    print(f"Saved {OUT / f'{pid}.png'} ({art.width}x{art.height}), original in {original}")


if __name__ == "__main__":
    main(sys.argv[1:])
