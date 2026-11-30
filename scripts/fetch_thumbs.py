#!/usr/bin/env python3
"""Find a preview image for each link on the Links page.

  python3 scripts/fetch_thumbs.py --missing     every link without a picture yet

What it does, and nothing else:
- Reads each link's own page once and takes the share image the site offers (og:image or twitter:image),
  or a YouTube video's public thumbnail. Tiny images are left out, since they're icons, not previews.
- Saves a small JPEG to scripts/assets/link-thumbs/<id>.jpg. Never replaces one that's already there.
- Skips links that already have a picture (a post's cover, a company's logo) and private ones.
- Identifies itself honestly and respects a site that refuses it. Never tries to get around a block.
- A link with no picture is remembered for a month in scripts/assets/link-thumbs/.misses, and the page shows its fallback.
"""

import fcntl
import html
import re
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dashboard as ss
import fetch_logo

THUMBS = ss.LINK_THUMBS
MISSES = THUMBS / ".misses"
fetch_logo.UA = "SelfStartOS-link-preview/1.0 (personal notes, fetches one preview image)"
PAGE_BYTES = 1_500_000
IMAGE_BYTES = 6_000_000
# Pages behind a login or shared privately. Nothing about these goes to the network from here.
PRIVATE = ("figma.com/board", "docs.google.com")
META = re.compile(r"<meta\b[^>]*>", re.I)


def missed_recently():
    if not MISSES.exists():
        return set()
    out = set()
    for line in MISSES.read_text(encoding="utf-8").splitlines():
        key, _, day = line.partition(" ")
        try:
            if date.today() - date.fromisoformat(day) < timedelta(days=30):
                out.add(key)
        except ValueError:
            pass
    return out


def share_image(page, base):
    for tag in META.findall(page):
        name = re.search(r"""(?:property|name)\s*=\s*["'](og:image(?::secure_url)?|twitter:image(?::src)?)["']""", tag, re.I)
        content = re.search(r"""content\s*=\s*["']([^"']+)["']""", tag, re.I)
        if name and content:
            return urljoin(base, html.unescape(content.group(1)))
    return None


def fetch(link, key):
    if not link.startswith("https://"):
        return False
    video = re.match(r"https://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)([\w-]+)", link)
    if video:   # YouTube's pages are huge, and every video has a public thumbnail at a known address
        image = f"https://i.ytimg.com/vi/{video.group(1)}/hqdefault.jpg"
    else:
        got = fetch_logo.get(link, PAGE_BYTES)
        if not got or "html" not in got[1]:
            return False
        image = share_image(got[2].decode("utf-8", "replace"), got[0])
    if not image or urlsplit(image).scheme != "https" or image.lower().split("?")[0].endswith(".svg"):
        return False
    pic = fetch_logo.get(image, IMAGE_BYTES)
    if not pic or not pic[1].startswith("image/") or pic[1] == "image/svg+xml":
        return False
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "picture"
        raw.write_bytes(pic[2])
        size = subprocess.run(["sips", "-g", "pixelWidth", str(raw)], capture_output=True, text=True).stdout
        wide = re.search(r"pixelWidth: (\d+)", size)
        if not wide or int(wide.group(1)) < 300:   # a tiny icon, like a site's generic logo, isn't a preview of the page
            return False
        out = THUMBS / f"{key}.jpg"
        done = subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", "-Z", "560", str(raw), "--out", str(out)], capture_output=True)
        return done.returncode == 0 and out.exists()


def main():
    THUMBS.mkdir(parents=True, exist_ok=True)
    with open(THUMBS / ".lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)   # the rebuild job may start this again while it's still going
        except OSError:
            return
        missed = missed_recently()
        new = []
        for link in ss.all_links():
            key = ss.link_key(link["url"])
            if ss.link_art(link) or key in missed or any(p in link["url"] for p in PRIVATE):
                continue
            ok = fetch(link["url"], key)
            print(("saved" if ok else "no picture"), link["title"])
            if not ok:
                new.append(key)
        if new:
            with open(MISSES, "a", encoding="utf-8") as f:
                f.writelines(f"{k} {date.today().isoformat()}\n" for k in new)


if __name__ == "__main__":
    main()
