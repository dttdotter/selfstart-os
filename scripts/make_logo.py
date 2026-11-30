#!/usr/bin/env python3
"""Make your SelfStart OS logo from a photo of your signature, a logo, or any shape you draw on paper.

    python3 scripts/make_logo.py <photo>              saves it as your logo
    python3 scripts/make_logo.py <photo> --preview <file.jpg>   saves a copy on white to look at first, and nothing else
    python3 scripts/make_logo.py --reset              back to the default logo

The paper is evened out and only the ink stays, on a transparent background, so the logo takes each theme's ink
color. It's saved as scripts/assets/logo-signature.png, with the photo kept in scripts/assets/logo-originals/, and the
OS badge is added after it in the header. There's no need to write OS. Needs Pillow (pip3 install pillow). Reads iPhone photos (HEIC too) on a Mac.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "scripts" / "assets"
OUT = ASSETS / "logo-signature.png"


def signature(photo):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from sketch_portrait import portrait   # the same cleanup as People OS sketches: paper out, ink kept
    from PIL import Image
    art = portrait(photo, keep_color=True)
    scale = 360 / art.height   # a signature is wide: keep it about 360 pixels tall, crisp in the header
    return art.resize((max(1, round(art.width * scale)), 360), Image.LANCZOS)


def main(args):
    if args[:1] == ["--reset"]:
        if OUT.exists():
            (ASSETS / "logo-originals").mkdir(exist_ok=True)
            OUT.replace(ASSETS / "logo-originals" / f"logo-signature-{OUT.stat().st_mtime_ns}.png")
        print("Back to the default logo.")
        return
    if not args:
        raise SystemExit(__doc__)
    photo = Path(args[0]).expanduser()
    if not photo.is_file():
        raise SystemExit(f"Couldn't find {photo}.")
    art = signature(photo)
    if art.width / art.height > 9:
        raise SystemExit("That looks more like a line than a signature. Try a photo with just your first name, signed big.")
    if "--preview" in args:
        from PIL import Image
        dest = Path(args[args.index("--preview") + 1])
        bg = Image.new("RGBA", art.size, (255, 255, 255, 255))
        bg.alpha_composite(art)
        bg.convert("RGB").save(dest, quality=90)
        print(f"Preview: {dest}")
        return
    (ASSETS / "logo-originals").mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        OUT.replace(ASSETS / "logo-originals" / f"logo-signature-{OUT.stat().st_mtime_ns}.png")   # a redo keeps the old one
    art.save(OUT, optimize=True)
    (ASSETS / "logo-originals" / f"photo{photo.suffix.lower() or '.jpg'}").write_bytes(photo.read_bytes())
    print(f"Saved your logo ({art.width}x{art.height}).")


if __name__ == "__main__":
    main(sys.argv[1:])
