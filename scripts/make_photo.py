#!/usr/bin/env python3
"""Your profile photo, from any photo: cropped to a square around the middle and sized for the profile and the top bar.

    python3 scripts/make_photo.py <photo>     saves it as scripts/assets/me.jpg
    python3 scripts/make_photo.py --reset     takes it away (the old one is kept in scripts/assets/me-originals/)

Reads iPhone photos (HEIC too) on a Mac. Needs Pillow (pip3 install pillow). Your photo is never committed.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "scripts" / "assets"
OUT = ASSETS / "me.jpg"


def keep_old():
    for old in ASSETS.glob("me.*"):
        (ASSETS / "me-originals").mkdir(exist_ok=True)
        old.replace(ASSETS / "me-originals" / f"me-{old.stat().st_mtime_ns}{old.suffix}")


def main(args):
    if args[:1] == ["--reset"]:
        keep_old()
        print("Took your photo away.")
        return
    if not args:
        raise SystemExit(__doc__)
    photo = Path(args[0]).expanduser()
    if not photo.is_file():
        raise SystemExit(f"Couldn't find {photo}.")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from sketch_portrait import load   # opens any photo, HEIC too, the right way up
    im = load(photo)
    side = min(im.size)
    left, top = (im.width - side) // 2, max(0, (im.height - side) // 3)   # a little above the middle, where faces usually are
    im = im.crop((left, top, left + side, top + side)).resize((600, 600))
    keep_old()
    im.save(OUT, quality=88)
    print("Saved your profile photo.")


if __name__ == "__main__":
    main(sys.argv[1:])
