#!/usr/bin/env python3
"""Read the newest jobs from the job boards in me/job-boards.md, for the dashboard's Job board panel.

    python3 scripts/fetch_jobs.py           reads each board at most once a day
    python3 scripts/fetch_jobs.py --force   reads them again now

Each board is a feed: RSS, Atom, or JSON (a JSON Feed, or a list of jobs like Remotive's API). Many job boards offer
one, often linked as RSS at the bottom of a search page. This reads only those feeds, one request a second, says who
it is in its User-Agent, follows each site's robots.txt, and skips a site that refuses. Nothing is ever sent back.
The jobs land in scripts/.cache/jobs.json (never committed), and the next rebuild shows them.
"""

import html
import json
import re
import sys
import time
import urllib.request
import urllib.robotparser
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
BOARDS = ROOT / "me" / "job-boards.md"
CACHE = ROOT / "scripts" / ".cache" / "jobs.json"
UA = "SelfStartOS/1.0 (a personal dashboard that reads public job feeds once a day)"


def boards():
    """Each board as (name, url), from lines like "- [We Work Remotely, Design](https://...rss)" under ## Boards."""
    try:
        text = BOARDS.read_text(encoding="utf-8")
    except OSError:
        return []
    part = re.split(r"^## ", text, flags=re.M)
    sec = next((p for p in part if p.lower().startswith("boards")), "")
    return re.findall(r"^\s*-\s*\[([^\]]+)\]\((https?://[^)\s]+)\)", sec, re.M)


def allowed(url):
    parts = urlsplit(url)
    rp = urllib.robotparser.RobotFileParser(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        req = urllib.request.Request(rp.url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as r:
            rp.parse(r.read().decode("utf-8", "replace").splitlines())
    except Exception:
        return True   # no robots.txt to follow
    return rp.can_fetch(UA, url)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/json, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def when(s):
    """A feed's date as YYYY-MM-DD, or ""."""
    s = (s or "").strip()
    if not s:
        return ""
    try:
        return parsedate_to_datetime(s).date().isoformat()
    except (TypeError, ValueError):
        pass
    m = re.match(r"\d{4}-\d\d-\d\d", s)
    return m.group(0) if m else ""


def split_title(title):
    """Many feeds write "Company: Role" or "Role at Company"."""
    m = re.match(r"^(.{2,60}?):\s+(.+)$", title)
    if m:
        return m.group(1), m.group(2)
    m = re.match(r"^(.+?)\s+at\s+(.{2,60})$", title)
    if m:
        return m.group(2), m.group(1)
    return "", title


def parse(text, board):
    jobs = []
    t = text.lstrip()
    if t.startswith("{") or t.startswith("["):
        data = json.loads(t)
        items = data if isinstance(data, list) else data.get("items") or data.get("jobs") or []
        for it in items:
            if not isinstance(it, dict):
                continue
            title = clean(it.get("title") or it.get("position") or "")
            company = clean(it.get("company_name") or it.get("company") or "")
            if not company and isinstance(it.get("author"), dict):
                company = clean(it["author"].get("name", ""))
            if not company:
                company, title = split_title(title)
            url = it.get("url") or it.get("external_url") or it.get("link") or ""
            place = clean(it.get("candidate_required_location") or it.get("location") or "")
            jobs.append(dict(title=title, company=company, place=place, url=url, posted=when(it.get("date_published") or it.get("publication_date") or it.get("date") or "")))
    else:
        root = ElementTree.fromstring(text)
        tag = lambda e: e.tag.rsplit("}", 1)[-1]
        for item in (e for e in root.iter() if tag(e) in ("item", "entry")):
            kids = {tag(k): k for k in item}
            title = clean(kids["title"].text if "title" in kids else "")
            link = kids.get("link")
            url = (link.get("href") or link.text or "").strip() if link is not None else ""
            company = ""
            for k in item:
                if tag(k) in ("company", "company_name", "author") and (k.text or "").strip():
                    company = clean(k.text)
            if not company:
                company, title = split_title(title)
            place = next((clean(k.text) for k in item if tag(k) in ("region", "location") and k.text), "")
            posted = when(next((k.text for k in item if tag(k) in ("pubDate", "published", "updated", "date")), ""))
            jobs.append(dict(title=title, company=company, place=place, url=url, posted=posted))
    return [dict(j, board=board) for j in jobs if j["title"] and j["url"].startswith("http")]


def main():
    force = "--force" in sys.argv
    try:
        old = json.loads(CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    if not force and old.get("read_on") == date.today().isoformat():
        print("Already read today. Use --force to read again.")
        return
    found, notes = [], []
    for name, url in boards():
        if not allowed(url):
            notes.append(f"{name}: its robots.txt asks readers like this one not to, so it's skipped")
            continue
        try:
            found += parse(get(url), name)
        except Exception as e:
            notes.append(f"{name}: couldn't read it ({e.__class__.__name__})")
        time.sleep(1)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(dict(read_on=date.today().isoformat(), read_at=datetime.now(timezone.utc).isoformat(timespec="minutes"),
                                     jobs=found, notes=notes), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Read {len(found)} jobs from {len(boards())} boards." + ("".join(f"\n  {n}" for n in notes)))


if __name__ == "__main__":
    main()
