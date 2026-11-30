"""A shared post's LinkedIn numbers, in its notes (workstreams/writing/posts/<id>.md). Used by the builder (to read),
the move helper (Save numbers on the post page), and the importer (a LinkedIn Single Post Analytics export).

The ## Numbers table has one row a day: Date, then the columns in COLS. Durations like 7m 18s stay as written.
## Reactions by type has a line per LinkedIn reaction. ## Who's seeing it has LinkedIn's viewer demographics.
Updating a day rewrites only that day's row. Older rows stay as they were."""
import re
import xml.etree.ElementTree as ET
import zipfile
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "workstreams" / "writing" / "posts"

# (key, column label, LinkedIn's label in its export). The order is the table's.
COLS = [
    ("impressions", "Impressions", "Impressions"),
    ("reached", "Members reached", "Members reached"),
    ("video_views", "Video views", "Video views"),
    ("watch_time", "Watch time", "Watch time"),
    ("avg_watch", "Average watch time", "Average watch time"),
    ("reactions", "Reactions", "Reactions"),
    ("comments", "Comments", "Comments"),
    ("reposts", "Reposts", "Reposts"),
    ("saves", "Saves", "Saves"),
    ("sends", "Sends", "Sends on LinkedIn"),
    ("link_clicks", "Link clicks", "Link engagements"),
    ("profile_views", "Profile viewers", "Profile viewers from this post"),
    ("followers", "Followers gained", "Followers gained from this post"),
    ("coins", "Coin flips", None),
]
DURATIONS = {"watch_time", "avg_watch"}
KINDS = ["like", "celebrate", "support", "love", "insightful", "funny"]
DURATION = re.compile(r"^(?:\d+h ?)?(?:\d+m ?)?(?:\d+s)?$")


class StatsError(Exception):
    pass


def seconds(text):
    """'7m 18s' as 438. None when it isn't a duration."""
    m = re.fullmatch(r"\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?\s*", text or "")
    if not m or not any(m.groups()):
        return None
    h, mi, s = (int(g or 0) for g in m.groups())
    return h * 3600 + mi * 60 + s


def clean_value(key, v):
    """What a cell may hold: blank, a whole number, or for watch times a duration like 7m 18s."""
    v = "" if v is None else str(v).strip()
    if v == "":
        return ""
    if key in DURATIONS:
        if DURATION.fullmatch(v) or v.isdigit():
            return v if not v.isdigit() else f"{v}s"
        raise StatsError("Watch times look like 7m 18s.")
    v = v.replace(",", "")
    if v.isdigit() and int(v) <= 100_000_000:
        return str(int(v))
    raise StatsError("Numbers only, 0 or more.")


def _table(lines, start, end):
    """The Numbers table between two lines: its header labels and rows as dicts by label, lowercased."""
    rows, head = [], None
    for i in range(start, end):
        l = lines[i]
        if not l.startswith("|"):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if head is None:
            head = [c.lower() for c in cells]
        elif not set("".join(cells)) <= set("-: "):
            rows.append((i, dict(zip(head, cells))))
    return head, rows


def save_day(slug, day, values, kinds=None, seen=None, note=None):
    """Write one day's numbers (and, if given, reaction types and who's seeing it) into the post's notes."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", slug or ""):
        raise StatsError("That didn't say which post.")
    f = POSTS / f"{slug}.md"
    if not f.exists():
        raise StatsError("Couldn't find that post's notes.")
    values = {k: clean_value(k, v) for k, v in (values or {}).items() if k in dict((c[0], 1) for c in COLS)}
    kinds = {k: clean_value("x", v) for k, v in (kinds or {}).items() if k in KINDS} if kinds else None
    if kinds:
        typed = sum(int(v) for v in kinds.values() if v)
        if typed and int(values.get("reactions") or 0) < typed:
            values["reactions"] = str(typed)
    lines = f.read_text(encoding="utf-8").rstrip("\n").split("\n")
    start = next((i for i, l in enumerate(lines) if l.strip() == "## Numbers"), None)
    if start is None:
        raise StatsError("That post's notes have no Numbers table.")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    head, rows = _table(lines, start + 1, end)
    # Every row, rewritten under the full header, so new columns join old rows without losing anything
    by_day = {}
    for _, r in rows:
        by_day[r.get("date", "")] = {k: r.get(label.lower(), "") for k, label, _ in COLS}
    today = by_day.get(day, {k: "" for k, _, _ in COLS})
    today.update({k: v for k, v in values.items()})
    by_day[day] = today
    header = "| Date | " + " | ".join(label for _, label, _ in COLS) + " |"
    rule = "| --- " * (len(COLS) + 1) + "|"
    body = [f"| {d} | " + " | ".join(by_day[d].get(k, "") for k, _, _ in COLS) + " |" for d in sorted(by_day)]
    first = next((i for i in range(start + 1, end) if lines[i].startswith("|")), None)
    last = max([i for i in range(start + 1, end) if lines[i].startswith("|")], default=None)
    if first is None:
        at = end
        while at > start + 1 and not lines[at - 1].strip():
            at -= 1
        lines[at:at] = [header, rule] + body
    else:
        lines[first:last + 1] = [header, rule] + body
    def put_section(name, block, before="## Reactions"):
        nonlocal lines
        b0 = next((i for i, l in enumerate(lines) if l.strip() == name), None)
        if b0 is not None:
            b1 = next((i for i in range(b0 + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
            lines[b0:b1] = block
        else:
            r0 = next((i for i, l in enumerate(lines) if l.strip() == before), len(lines))
            lines[r0:r0] = block
    if kinds is not None:
        put_section("## Reactions by type", ["## Reactions by type", "", "What LinkedIn shows for each reaction, as of the latest Numbers row.", ""]
                    + [f"- {k.capitalize()}: {kinds.get(k) or 0}" for k in KINDS] + [""])
    if seen:
        put_section("## Who's seeing it", ["## Who's seeing it", "", "LinkedIn's viewer demographics for the post" + (f", {note}" if note else "") + ".", ""]
                    + [f"- {cat}: {val}, {pct}" for cat, val, pct in seen] + [""])
    lines = [re.sub(r"^- Last updated: .*", f"- Last updated: {date.today().isoformat()}", l) for l in lines]
    tmp = f.with_suffix(".md.tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp.replace(f)


def read_xlsx(path):
    """LinkedIn's Single Post Analytics export as (label, value, extra) rows, from its one sheet. No extra packages."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(path) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(f"{ns}si"):
                strings.append("".join(t.text or "" for t in si.iter(f"{ns}t")))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        out = []
        for row in sheet.iter(f"{ns}row"):
            cells = []
            for c in row.findall(f"{ns}c"):
                v, t = c.find(f"{ns}v"), c.get("t")
                if t == "s" and v is not None:
                    cells.append(strings[int(v.text)])
                elif t == "inlineStr":
                    cells.append("".join(x.text or "" for x in c.iter(f"{ns}t")))
                else:
                    cells.append(v.text if v is not None else "")
            out.append([x.strip() for x in cells])
        return out


def import_export(path, day=None):
    """Read a LinkedIn export and save it to the post whose LinkedIn link has the same activity id (in the file name)."""
    path = Path(path)
    m = re.search(r"(\d{15,})", path.name)
    if not m:
        raise StatsError("That file name has no LinkedIn post id.")
    pid = m.group(1)
    slug = next((f.stem for f in POSTS.glob("*.md") if pid in f.read_text(encoding="utf-8")), None)
    if not slug:
        raise StatsError(f"No post's notes link to LinkedIn post {pid}.")
    rows = read_xlsx(path)
    by_label = {r[0].lower(): r[1] for r in rows if len(r) > 1 and r[0]}
    values = {k: by_label.get(src.lower(), "") for k, _, src in COLS if src and by_label.get(src.lower(), "") != ""}
    seen, in_demo = [], False
    for r in rows:
        if r and r[0].lower() == "category":
            in_demo = True
            continue
        if in_demo and len(r) >= 3 and r[0]:
            seen.append((r[0], r[1], r[2]))
    day = day or date.fromtimestamp(path.stat().st_mtime).isoformat()
    save_day(slug, day, values, seen=seen, note=f"from LinkedIn's export of {day}")
    return slug, day, values, seen


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        slug, day, values, seen = import_export(p)
        print(f"Imported {Path(p).name} into {slug} for {day}: {len(values)} numbers, {len(seen)} demographics")
