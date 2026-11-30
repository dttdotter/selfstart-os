#!/usr/bin/env python3
"""Find a company's logo on its own website and save it for the job tracker.

  python3 scripts/fetch_logo.py "Acme" [https://link-to-the-posting]
  python3 scripts/fetch_logo.py --missing     every company in Applications without a logo yet

What it does, and nothing else:
- Works out the company's website from the posting link (unless it's a job board), or tries <name>.com.
- Reads that site's own icon links and keeps the sharpest: an SVG icon, then the largest PNG, then favicon.ico.
  If every icon is tiny, it uses the site's share image, cropped to a centered square.
- Saves it to scripts/assets/logos/<company>.svg|png. Never replaces a logo that's already there.
- Identifies itself honestly and respects a site that refuses it. Never tries to get around a block.
- Talks only to the company's own website. No logo services, so nobody else learns which companies you're looking at.
- A company it can't find is remembered for a week in scripts/assets/logos/.misses, so it doesn't keep asking.
"""

import html
import re
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
LOGOS = ROOT / "scripts" / "assets" / "logos"
MISSES = LOGOS / ".misses"
DIGEST = ROOT / "workstreams" / "job-search" / "digest.md"
# Says plainly what it is. A site that turns it away keeps its choice, and the company gets its letter instead.
UA = "SelfStartOS-logo-fetcher/1.0 (personal job tracker, fetches one icon)"
MAX_BYTES = 600_000
# Links to these sites are job boards, not the company's own website.
BOARDS = ("linkedin.com", "greenhouse.io", "lever.co", "myworkdayjobs.com", "workday.com", "ashbyhq.com", "smartrecruiters.com",
          "indeed.com", "glassdoor.com", "jobvite.com", "icims.com", "wellfound.com", "builtin.com", "dice.com", "ziprecruiter.com",
          "workable.com", "bamboohr.com", "recruitee.com", "breezy.hr", "rippling.com", "teamtailor.com", "google.com",
          "jibeapply.com", "taleo.net", "successfactors.com", "oraclecloud.com", "paylocity.com", "ultipro.com")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def have(company):
    return any((LOGOS / f"{slug(company)}.{ext}").exists() for ext in ("svg", "png", "jpg", "webp"))


def missed_recently(company):
    if not MISSES.exists():
        return False
    for line in MISSES.read_text(encoding="utf-8").splitlines():
        name, _, day = line.rpartition(" ")
        if name == slug(company):
            try:
                return date.today() - date.fromisoformat(day) < timedelta(days=7)
            except ValueError:
                return False
    return False


def remember_miss(company):
    lines = [l for l in (MISSES.read_text(encoding="utf-8").splitlines() if MISSES.exists() else [])
             if l.rpartition(" ")[0] != slug(company)]
    MISSES.write_text("\n".join(lines + [f"{slug(company)} {date.today().isoformat()}"]) + "\n", encoding="utf-8")


def get(url, limit=MAX_BYTES):
    """(final url, content type, bytes), or None."""
    try:
        with urlopen(Request(url, headers={"User-Agent": UA, "Accept": "*/*"}), timeout=12) as r:
            if urlsplit(r.geturl()).scheme != "https":
                return None
            data = r.read(limit + 1)
            if len(data) > limit:
                return None
            return r.geturl(), r.headers.get("Content-Type", "").split(";")[0].strip().lower(), data
    except Exception:
        return None


def sites(company, link):
    """Websites to try, most likely first."""
    out = []
    host = urlsplit(link).hostname or "" if link else ""
    name = re.sub(r"[^a-z0-9]", "", company.lower())
    if host and not any(host == b or host.endswith("." + b) for b in BOARDS):
        parts = host.split(".")
        base = ".".join(parts[-3:]) if len(parts) > 2 and parts[-2] in ("co", "com", "org", "ac") else ".".join(parts[-2:])
        # Trust the link only when the site's own name carries the company's name, like careers.acme.com for Acme.
        # githubinc.jibeapply.com is a job board, even though "github" is in it.
        if name and name in base.split(".")[0].replace("-", ""):
            out.append(f"https://www.{base}/")
    for tld in ("com", "io", "org", "ai", "co"):
        out.append(f"https://www.{name}.{tld}/")
    return list(dict.fromkeys(out))


class Icons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

        self.share = ""

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "meta" and a.get("property", a.get("name", "")).lower() in ("og:image", "twitter:image") and not self.share:
            self.share = a.get("content", "")
        rel = a.get("rel", "").lower()
        if tag == "link" and a.get("href") and ("icon" in rel) and "mask-icon" not in rel:
            sizes = [int(n) for n in re.findall(r"(\d+)x\d+", a.get("sizes", ""))]
            kind = "svg" if a.get("type", "").endswith("svg") or a["href"].split("?")[0].endswith(".svg") else ""
            self.found.append((a["href"], max(sizes) if sizes else (180 if "apple-touch" in rel else 0), kind))


def safe_svg(data):
    text = data.decode("utf-8", "ignore")
    return "<svg" in text[:2000] and not re.search(r"<script|\son\w+\s*=|<foreignObject|javascript:", text, re.I)


def png_size(data):
    return int.from_bytes(data[16:20], "big") if data[:8] == b"\x89PNG\r\n\x1a\n" else 0


def ico_to_png(data):
    """macOS sips turns a favicon.ico into a PNG of its largest image."""
    with tempfile.TemporaryDirectory() as d:
        src, dst = Path(d) / "i.ico", Path(d) / "i.png"
        src.write_bytes(data)
        try:
            subprocess.run(["sips", "-s", "format", "png", str(src), "--out", str(dst)], check=True, capture_output=True, timeout=20)
            return dst.read_bytes()
        except (OSError, subprocess.SubprocessError):
            return None


def square_from_share(data):
    """A site's share image, cropped to a centered square and sized to 256. Used only when every icon is too small."""
    with tempfile.TemporaryDirectory() as d:
        src, png, out = Path(d) / "s.img", Path(d) / "s.png", Path(d) / "o.png"
        src.write_bytes(data)
        try:
            subprocess.run(["sips", "-s", "format", "png", str(src), "--out", str(png)], check=True, capture_output=True, timeout=20)
            dims = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(png)], capture_output=True, text=True, timeout=20).stdout
            w, h = (int(n) for n in re.findall(r"pixel(?:Width|Height): (\d+)", dims))
            side = min(w, h)
            if side < 128:
                return None
            subprocess.run(["sips", "-c", str(side), str(side), str(png), "--out", str(out)], check=True, capture_output=True, timeout=20)
            subprocess.run(["sips", "-z", "256", "256", str(out)], check=True, capture_output=True, timeout=20)
            return out.read_bytes()
        except (OSError, subprocess.SubprocessError, ValueError):
            return None


def best_icon(site):
    """(extension, bytes, pixel width) of the sharpest icon on a site, or None."""
    page = get(site, 2_000_000)
    if not page or "html" not in page[1]:
        return None
    base = page[0]
    p = Icons()
    try:
        p.feed(page[2].decode("utf-8", "ignore"))
    except Exception:
        pass
    # Many sites have an Apple icon at the usual address without linking it, so always try those too.
    found = sorted(p.found, key=lambda f: (f[2] == "svg", f[1]), reverse=True)
    found += [("/apple-touch-icon.png", 180, ""), ("/apple-touch-icon-precomposed.png", 180, ""), ("/favicon.ico", 0, "")]
    best = None
    for href, _, _ in found:
        got = get(urljoin(base, html.unescape(href)))
        if not got:
            continue
        _, ctype, data = got
        if "svg" in ctype or data.lstrip()[:5] in (b"<svg ", b"<?xml"):
            if safe_svg(data):
                return "svg", data, 999
            continue
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            icon = ("png", data, png_size(data))
        elif data[:4] == b"\x00\x00\x01\x00" or "icon" in ctype:
            png = ico_to_png(data)
            icon = ("png", png, png_size(png)) if png else None
        else:
            icon = None
        if icon and (not best or icon[2] > best[2]):
            best = icon
        if best and best[2] >= 128:
            break  # sharp enough
    if (not best or best[2] < 64) and p.share:
        got = get(urljoin(base, html.unescape(p.share)), 3_000_000)
        png = square_from_share(got[2]) if got and got[1].startswith("image/") else None
        if png:
            best = ("png", png, 256)
    return best


def fetch(company, link=""):
    """Save a logo for company. Returns the saved path, or None."""
    company = company.strip()
    if not company or have(company):
        return None
    # A careers site may only have a tiny icon while the main site has a sharp one, so keep the best across sites.
    best = None
    for site in sites(company, link):
        icon = best_icon(site)
        if icon and (not best or icon[2] > best[2]):
            best = icon
        if best and best[2] >= 128:
            break
    if not best:
        remember_miss(company)
        return None
    ext, data, _ = best
    LOGOS.mkdir(parents=True, exist_ok=True)
    path = LOGOS / f"{slug(company)}.{ext}"
    path.write_bytes(data)
    return path


def missing():
    """(company, link) for each job in Applications without a logo."""
    text = DIGEST.read_text(encoding="utf-8") if DIGEST.exists() else ""
    m = re.search(r"^## Applications\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in (m.group(1) if m else "").splitlines() if l.strip().startswith("|")]
    if len(rows) < 3:
        return []
    head = [h.lower() for h in rows[0]]
    out = []
    for r in rows[2:]:
        d = dict(zip(head, r))
        company = re.sub(r"[`*]", "", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", d.get("company", ""))).strip()
        link = (re.search(r"https?://[^\s)]+", d.get("link", "")) or [""])[0]
        if company and not have(company) and not missed_recently(company):
            out.append((company, link))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    todo = missing() if args[:1] == ["--missing"] else [(args[0], args[1] if len(args) > 1 else "")] if args else []
    if not todo:
        print("Nothing to fetch." if args else __doc__)
    for company, link in todo:
        path = fetch(company, link)
        print(f"{company}: {'saved ' + str(path.relative_to(ROOT)) if path else 'no logo found'}")
