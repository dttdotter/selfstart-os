#!/usr/bin/env python3
"""The move helper: lets the dashboard move Do next cards by writing a date into your notes.

Turn it on or off with: zsh scripts/move-helper.sh on|off
Then open the dashboard at http://localhost:8765 (or the port set by "- Helper port:" in settings.md)

What it does, and nothing else:
- Listens only on this Mac (127.0.0.1), unless the phone box in settings.md is ticked.
- Serves the dashboard pages so they can talk to it.
- Phone view: with that box ticked, a phone on the same Wi-Fi can read the pages, but only with the key in .phone-key
  (the link with ?key= sets a cookie). The phone can't move cards or change anything, and never gets .helper-token.
  Nothing goes to the internet.
- Adds a new person card in people/ from the dashboard's Add a person form.
- Marks any Do next card done, decided, or not needed, with an optional note (me/done-log.md, see mark_done).
- Accepts three kinds of change: a card's planned date, written into the line that card comes from,
  the order of cards in a column, written to me/do-next-order.md, and the job tracker (add a job or change
  its status), written to the Applications table and a dated line in the job search log. Adding a job also looks
  for the company's logo on its own website, in the background (scripts/fetch_logo.py).
- Refuses every move unless the request carries the secret in .helper-token, the switch in settings.md is ticked,
  and the file hasn't changed since the page was built.
- Never deletes anything, except a company logo when you ask to look for it again. Then it rebuilds the pages.
"""

import hashlib
import json
import re
import secrets
import shutil
import subprocess
import tempfile
import sys
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:   # shared modules like pilot_message, even under python3 -I
    sys.path.insert(0, str(ROOT / "scripts"))
def _port():
    """8765, unless settings.md has a line like "- Helper port: 8766" (handy for running two at once)."""
    try:
        m = re.search(r"^- Helper port:[ \t]*(\d{4,5})[ \t]*$", (ROOT / "settings.md").read_text(encoding="utf-8"), re.M)
    except OSError:
        m = None
    return int(m.group(1)) if m else 8765


PORT = _port()
TOKEN_FILE = ROOT / ".helper-token"
PHONE_KEY = ROOT / ".phone-key"
COOKIE = "selfstart_key"
APP_KEY = ROOT / ".app-key"
MOBILE = ROOT / "mobile"
LOOPBACK = {"127.0.0.1", "::1", "::ffff:127.0.0.1"}
DIGEST = "me/weekly-digest.md"
FILES = {"commit": DIGEST, "decide": DIGEST, "confirm": DIGEST, "targets": "workstreams/job-search/digest.md"}
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
ORIGINS = {f"http://{h}" for h in HOSTS}
SERVED = [ROOT / "pages", ROOT / "scripts" / "assets"]
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".json": "application/json", ".pdf": "application/pdf"}
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ORDER = ROOT / "me" / "do-next-order.md"
CARD_ID = re.compile(r"^act-[a-z0-9-]{1,80}$")
ORDER_HEAD = """# Do next order

The order of cards in each Do next column, top first. The dashboard writes this when you move a card up or down, or drag it within a column. Cards not listed here follow by date.

"""


class MoveError(Exception):
    """A move that can't be made. The message is shown to you."""


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"[`*]", "", text).strip()


def switch_on():
    p = ROOT / "settings.md"
    s = p.read_text(encoding="utf-8") if p.exists() else ""
    return bool(re.search(r"^- \[x\] Let the dashboard move cards", s, re.M | re.I))


def phone_on():
    p = ROOT / "settings.md"
    s = p.read_text(encoding="utf-8") if p.exists() else ""
    return bool(re.search(r"^- \[x\] Let my phone open the dashboard", s, re.M | re.I))


def phone_key():
    """The phone's secret, made once and readable only by you."""
    if not PHONE_KEY.exists() or not PHONE_KEY.read_text(encoding="utf-8").strip():
        PHONE_KEY.touch(mode=0o600)
        PHONE_KEY.write_text(secrets.token_urlsafe(24) + "\n", encoding="utf-8")
    return PHONE_KEY.read_text(encoding="utf-8").strip()


def version(text):
    """Must match file_version() in build_dashboard.py."""
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


# ---------- Edits. Each finds one line by its text and changes only the date on it. ----------

def span(lines, heading):
    """Line range of a section's body, found by its heading text."""
    for i, line in enumerate(lines):
        m = re.match(r"^(#+)\s+(.+?)\s*$", line)
        if m and m.group(2).lower() == heading.lower():
            level = len(m.group(1))
            for j in range(i + 1, len(lines)):
                n = re.match(r"^(#+)\s", lines[j])
                if n and len(n.group(1)) <= level:
                    return i + 1, j
            return i + 1, len(lines)
    raise MoveError(f'Couldn\'t find the "{heading}" section in your notes.')


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def set_cell(lines, heading, key_col, key, col, change):
    """Change one cell in the row of a section's table whose key_col reads key."""
    a, b = span(lines, heading)
    header = None
    for i in range(a, b):
        if not lines[i].strip().startswith("|"):
            if header:
                break
            continue
        row = cells(lines[i])
        if header is None:
            header = [c.lower() for c in row]
            continue
        if all(re.match(r"^:?-+:?$", c) for c in row if c):
            continue
        if plain(dict(zip(header, row)).get(key_col, "")) == key and col in header:
            k = header.index(col)
            row[k] = change(row[k])
            lines[i] = "| " + " | ".join(row) + " |"
            return
    raise MoveError("Couldn't find that card in your notes. Reload and try again.")


def commitment_cell(d):
    """Planned date goes in front, any due date or checkpoint stays. A move never overwrites a deadline."""
    def change(cell):
        rest = re.sub(r"^Planned:? \d{4}-\d{2}-\d{2}(?:, due |\. |$)", "", cell).strip()
        if not d:
            return rest or "Not set"
        if rest.lower() in ("", "not set"):
            return f"Planned {d}"
        return f"Planned {d}, due {rest}" if ISO.match(rest) else f"Planned {d}. {rest}"
    return change


def move_decision(lines, key, d):
    a, b = span(lines, "Needed")
    for i in range(a, b):
        m = re.match(r"^- (.*)$", lines[i])
        if not m:
            continue
        text = re.sub(r" ?Planned: \d{4}-\d{2}-\d{2}\.", "", m.group(1))
        if plain(text).partition(". ")[0] != key:
            continue
        if d:
            head, sep, rest = text.partition(". ")
            text = f"{head}. Planned: {d}." + (f" {rest}" if sep else "")
        lines[i] = "- " + text
        return
    raise MoveError("Couldn't find that decision in your notes. Reload and try again.")


def move_targets(lines, d):
    a, b = span(lines, "Target companies")
    for i in range(b - 1, a - 1, -1):
        if re.match(r"^- Planned: ", lines[i]):
            del lines[i]
            if i < len(lines) and not lines[i].strip():
                del lines[i]
    if d:
        a, b = span(lines, "Target companies")
        at = next((i for i in range(a, b) if lines[i].strip().startswith("|")), b)
        lines[at:at] = [f"- Planned: {d}", ""]


def move(kind, key, ver, d):
    path = ROOT / FILES[kind]
    text = path.read_text(encoding="utf-8")
    if version(text) != ver:
        raise MoveError("Your notes changed since this page was built. Reload and try again.")
    lines = text.split("\n")
    if kind == "commit":
        set_cell(lines, "Commitments", "commitment", key, "due or checkpoint", commitment_cell(d))
    elif kind == "decide":
        move_decision(lines, key, d)
    elif kind == "confirm":
        set_cell(lines, "Open plans", "person", key, "follow-up date", lambda cell: d or "Not set")
    else:
        move_targets(lines, d)
    tmp = path.parent / f".{path.name}.tmp"
    tmp.write_text("\n".join(lines), encoding="utf-8")
    tmp.replace(path)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)


# ---------- Job tracker ----------

JOB_FILE = "workstreams/job-search/digest.md"
JOB_LOG = ROOT / "workstreams" / "job-search" / "log.md"
JOB_STATUSES = {"saved": "Saved", "progress": "In progress", "applied": "Applied", "interview": "Interview", "declined": "Declined", "archived": "Archived"}
JOB_HEADER = ["Company", "Role", "Link", "Status", "Applied", "Next step", "Notes", "Source"]


def clean(value, limit):
    """One table cell: no pipes or line breaks, trimmed to a sensible length."""
    if not isinstance(value, str):
        return ""
    value = re.sub(r"\s+", " ", value.replace("|", "/")).strip()
    return value[:limit]


def job_table(lines):
    """(header, first row line, end line) of the Applications table. Adds the table if it's missing."""
    a, b = span(lines, "Applications")
    rows = [i for i in range(a, b) if lines[i].strip().startswith("|")]
    if not rows:
        at = b
        while at > a and not lines[at - 1].strip():
            at -= 1
        lines[at:at] = ["", "| " + " | ".join(JOB_HEADER) + " |", "|" + " --- |" * len(JOB_HEADER)]
        return job_table(lines)
    start = rows[0]
    end = start
    while end < len(lines) and lines[end].strip().startswith("|"):
        end += 1
    return [c.lower() for c in cells(lines[start])], start, end


def job_log(text):
    old = JOB_LOG.read_text(encoding="utf-8") if JOB_LOG.exists() else "# Job search log\n\nDated entries, append only. Newest at the bottom.\n"
    JOB_LOG.write_text(old.rstrip("\n") + f"\n\n- {date.today().isoformat()}: {text} Source: job tracker.\n", encoding="utf-8")


def fetch_logo_later(company, link):
    """Look for the company's logo on its own website after the job is saved, then rebuild so it shows on reload."""
    import threading

    def run():
        script = ROOT / "scripts" / "fetch_logo.py"
        try:
            out = subprocess.run([sys.executable, "-I", str(script), company] + ([link] if link else []),
                                 cwd=ROOT, capture_output=True, text=True, timeout=120).stdout.strip()
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} logo: {out}", flush=True)
            if "saved" in out:
                subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                               cwd=ROOT, check=True, capture_output=True, timeout=120)
        except (OSError, subprocess.SubprocessError):
            pass

    threading.Thread(target=run, daemon=True).start()


def job_change(req):
    path = ROOT / JOB_FILE
    text = path.read_text(encoding="utf-8")
    if version(text) != req.get("version"):
        raise MoveError("Your job search notes changed since this page was built. Reload and try again.")
    lines = text.split("\n")
    header, start, end = job_table(lines)
    company, role = clean(req.get("company"), 80), clean(req.get("role"), 120)
    st = req.get("status")
    if not company or not role or st not in JOB_STATUSES:
        raise MoveError("A job needs a company, a role, and a status.")
    today = date.today().isoformat()
    link = clean(req.get("link"), 500)
    if link and not re.match(r"^https?://\S+$", link):
        raise MoveError("The link needs to start with http:// or https://.")
    applied = clean(req.get("applied"), 10)
    if applied and not ISO.match(applied):
        raise MoveError("That applied date doesn't look right.")
    if not applied and st in ("applied", "interview"):
        applied = today
    if req.get("action") == "edit":
        old_company, old_role = clean(req.get("from_company"), 80), clean(req.get("from_role"), 120)
        rows = [(i, dict(zip(header, cells(lines[i])))) for i in range(start + 1, end)]
        at, old = next(((i, d) for i, d in rows if plain(d.get("company", "")) == old_company and plain(d.get("role", "")) == old_role),
                       (None, None))
        if at is None:
            raise MoveError("Couldn't find that job in your notes. Reload and try again.")
        if any(i != at and plain(d.get("company", "")).lower() == company.lower() and plain(d.get("role", "")).lower() == role.lower()
               for i, d in rows):
            raise MoveError(f"{company}, {role} is already in the tracker.")
        values = {"company": company, "role": role, "link": f"[Posting]({link})" if link else "", "status": JOB_STATUSES[st],
                  "applied": applied, "next step": clean(req.get("next"), 200), "notes": clean(req.get("notes"), 300)}
        row = cells(lines[at]) + [""] * len(header)
        changed = []
        for h in header:
            # A link compares exactly: as plain text every link reads "Posting", so a new URL would look unchanged.
            before, after = (old.get(h, "").strip(), values.get(h, "")) if h == "link" else (plain(old.get(h, "")), plain(values.get(h, "")))
            if h in values and before != after:
                changed.append(h)
                row[header.index(h)] = values[h]
        lines[at] = "| " + " | ".join(row[:len(header)]) + " |"
        what = ", ".join(changed) or "nothing"
        note = f"Edited {role} at {company}: changed {what}."
    elif req.get("action") == "add":
        for i in range(start + 1, end):
            row = dict(zip(header, cells(lines[i])))
            if plain(row.get("company", "")).lower() == company.lower() and plain(row.get("role", "")).lower() == role.lower():
                raise MoveError(f"{company}, {role} is already in the tracker.")
        values = {"company": company, "role": role, "link": f"[Posting]({link})" if link else "", "status": JOB_STATUSES[st],
                  "applied": applied, "next step": clean(req.get("next"), 200), "notes": clean(req.get("notes"), 300),
                  "source": f"Job tracker, {today}"}
        lines.insert(end, "| " + " | ".join(values.get(h, "") for h in header) + " |")
        note = f"Added {role} at {company} to the tracker as {JOB_STATUSES[st]}."
    else:
        for i in range(start + 1, end):
            row = cells(lines[i])
            d = dict(zip(header, row))
            if plain(d.get("company", "")) == company and plain(d.get("role", "")) == role:
                break
        else:
            raise MoveError("Couldn't find that job in your notes. Reload and try again.")
        old = plain(d.get("status", ""))
        row += [""] * (len(header) - len(row))
        row[header.index("status")] = JOB_STATUSES[st]
        if st in ("applied", "interview") and "applied" in header and plain(row[header.index("applied")]) in ("", "-", "\u2014"):
            row[header.index("applied")] = today
        lines[i] = "| " + " | ".join(row) + " |"
        note = f"Moved {role} at {company} from {old or 'no status'} to {JOB_STATUSES[st]}."
    lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
    tmp = path.parent / f".{path.name}.tmp"
    tmp.write_text("\n".join(lines), encoding="utf-8")
    tmp.replace(path)
    if req.get("action") != "edit" or changed:
        job_log(note)
    if req.get("action") == "edit" and req.get("refetch") is True:
        # you asked for a fresh logo, so the old one goes first.
        for old_logo in (ROOT / "scripts" / "assets" / "logos").glob(f"{re.sub(r'[^a-z0-9]+', '-', company.lower()).strip('-')}.*"):
            old_logo.unlink()
        misses = ROOT / "scripts" / "assets" / "logos" / ".misses"
        if misses.exists():
            key = re.sub(r"[^a-z0-9]+", "-", company.lower()).strip("-")
            misses.write_text("".join(l + "\n" for l in misses.read_text(encoding="utf-8").splitlines() if l.rpartition(" ")[0] != key), encoding="utf-8")
    if req.get("action") in ("add", "edit"):
        fetch_logo_later(company, link)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return note


# ---------- People ----------

PERSON_CARD = """# {name}

{facts}
## Status

- Added {today}. No conversations yet.

## Follow-ups

- None yet.

## Boundaries

- Professional context only. No health, family, or anything said in confidence.
- History lives in `conversation-log.md`.
"""


DONE_LOG = "me/done-log.md"
DONE_HEAD = """# Done log

Every Do next card marked done or not needed, with what you said about it. Newest at the bottom. Append only.
The dashboard and ONboarding show these as done, and the weekly review reads them.
"""


def _write(rel, lines):
    path = ROOT / rel
    tmp = path.parent / f".{path.name}.tmp"
    tmp.write_text("\n".join(lines), encoding="utf-8")
    tmp.replace(path)


def card_slug(text):
    """The same slug the builder uses for card ids."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def commitment_for_card(card):
    """The Commitments row whose card id is `card` (act-commit-<slug of the commitment, 40 characters>), as its exact
    Commitment cell text, or None."""
    text = (ROOT / "me" / "weekly-digest.md").read_text(encoding="utf-8")
    m = re.search(r"^## Commitments\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    for line in (m.group(1).splitlines() if m else []):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or set(cells[1]) <= set("-: ") or cells[1].lower() == "commitment":
            continue
        if f"act-commit-{card_slug(plain(cells[1]))[:40]}" == card:
            return cells[1]
    return None


def mark_done(req):
    """Marks any Do next card done, decided, or not needed, with an optional note.
    Always appends to me/done-log.md. A commitment also gets Done or Dropped in its Status. A decision leaves
    Needed: decided goes to Confirmed this week and the decisions log (the note is the decision, else its proposal).
    A plan with someone that's let go (Not needed or Decided) leaves Open plans. Other cards rest until next week, and the
    dashboard brings them back only if they still apply."""
    card = clean(req.get("cardId"), 100)
    title = clean(req.get("title"), 200)
    outcome = req.get("outcome") if req.get("outcome") in ("done", "decided", "dropped", "update", "reopened") else "done"
    note = clean(req.get("note"), 1000)
    why = clean(req.get("why"), 1000)  # what tipped a decision: the decisions log's rationale
    focus = req.get("focus")   # minutes spent on it, typed in or from a timer. Optional.
    focus = int(focus) if isinstance(focus, (int, float)) or (isinstance(focus, str) and focus.isdigit()) else 0
    if not 0 <= focus <= 720:
        raise MoveError("Focus time needs to be between 1 minute and 12 hours.")
    if outcome == "update" and focus and not note:
        note = f"Focused {focus} min."
    move_kind, key = req.get("moveKind"), req.get("key")
    # A commitment's card id alone is enough to find its row, so a done request without moveKind and key (from Claude,
    # an older app, or a prompt) still sets the row's Status. On 2026-11-20 one didn't, the row stayed Open, and the
    # card came back as today's task.
    if not move_kind and isinstance(card, str) and card.startswith("act-commit-"):
        row = commitment_for_card(card)
        if row:
            move_kind, key = "commit", row
    via = clean(req.get("via"), 40) or "dashboard"
    if not title:
        raise MoveError("That card didn't say what it was.")
    today = date.today().isoformat()
    said = {"done": "Done", "decided": "Decided", "dropped": "Not needed", "update": "Update", "reopened": "Reopened"}[outcome]
    if outcome == "update" and not note:
        raise MoveError("An update needs a few words about what's new.")

    if outcome == "decided" and move_kind != "decide" and not note:
        raise MoveError("Say what you decided.")

    if outcome == "update":
        pass  # an update keeps the card open; it only goes in the done log, and the card shows it
    elif outcome == "reopened":
        # Undo a Done (from the watch or the phone). The Reopened entry cancels the earlier ones for this card,
        # and a commitment marked Done or Dropped goes back to Open. Decisions can't be undone this way.
        if move_kind == "decide":
            raise MoveError("A decision can't be undone from here. Reopen it on the dashboard.")
        if move_kind == "commit" and isinstance(key, str):
            lines = (ROOT / DIGEST).read_text(encoding="utf-8").split("\n")
            set_cell(lines, "Commitments", "commitment", key, "status",
                     lambda c: "Open" if re.match(r"^(Done|Dropped) \d{4}-\d{2}-\d{2}", plain(c)) else c)
            lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
            _write(DIGEST, lines)
            for link in WORKSPACE_LINKS:
                if link["commitment"] == key:
                    _set_step(link["folder"], link["section"], link["step"], False)
    elif move_kind == "commit" and isinstance(key, str):
        lines = (ROOT / DIGEST).read_text(encoding="utf-8").split("\n")
        set_cell(lines, "Commitments", "commitment", key, "status", lambda c: f"{'Dropped' if outcome == 'dropped' else 'Done'} {today}")
        lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
        _write(DIGEST, lines)
        for link in WORKSPACE_LINKS:   # the same work on a checklist, so it ticks too. Not needed doesn't mean it got done.
            if link["commitment"] == key and outcome == "done":
                _set_step(link["folder"], link["section"], link["step"], True)
    elif move_kind == "confirm" and isinstance(key, str) and outcome in ("dropped", "decided"):
        # Letting a plan go ends it (otherwise a "Not confirmed" row keeps making the card again). The row leaves
        # Open plans; the done log, and for a decision the decisions log, keep what happened and why.
        lines = (ROOT / DIGEST).read_text(encoding="utf-8").split("\n")
        a, b = span(lines, "Open plans")
        hit = next((i for i in range(a, b) if lines[i].strip().startswith("|") and cells(lines[i]) and plain(cells(lines[i])[0]) == key), None)
        if hit is not None:
            lines.pop(hit)
            lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
            _write(DIGEST, lines)
    elif move_kind == "decide" and isinstance(key, str):
        lines = (ROOT / DIGEST).read_text(encoding="utf-8").split("\n")
        a, b = span(lines, "Needed")
        hit = None
        for i in range(a, b):
            m = re.match(r"^- (.*)$", lines[i])
            if m and plain(re.sub(r" ?Planned: \d{4}-\d{2}-\d{2}\.", "", m.group(1))).partition(". ")[0] == key:
                hit = i
                break
        if hit is None:
            raise MoveError("Couldn't find that decision in your notes. Reload and try again.")
        item = lines.pop(hit)
        if not any(re.match(r"^- ", lines[i]) for i in range(a, b - 1)):
            lines.insert(a + 1 if a < len(lines) and lines[a].strip() == "" else a, "- None right now.")
        if outcome != "dropped":
            proposal = re.search(r"Proposal: ([^.]+)\.", item)
            source = re.search(r"Source: (.+)$", item)
            decision = (note or (f"Went with the proposal: {proposal.group(1)}" if proposal else "Decided")).rstrip(". ")
            c, d = span(lines, "Confirmed this week")
            ins = max((i for i in range(c, d) if lines[i].startswith("- ")), default=c)
            lines = [l for l in lines]
            if ins < len(lines) and lines[ins].startswith("- None"):
                lines[ins] = f"- {key}: {decision}. Source: `decisions-log.md`, {today}"
            else:
                lines.insert(ins + 1, f"- {key}: {decision}. Source: `decisions-log.md`, {today}")
            log = (ROOT / "me" / "decisions-log.md").read_text(encoding="utf-8").split("\n")
            rows = [i for i, l in enumerate(log) if l.startswith("|")]
            if rows:
                src = (source.group(1).strip().rstrip(".") if source else "Do next") + f", {today}"
                log.insert(rows[-1] + 1, f"| {today} | {key}: {decision} | you | {why or note or 'Decided from Do next.'} | {src} | |")
                _write("me/decisions-log.md", log)
        lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
        _write(DIGEST, lines)

    if outcome == "decided" and move_kind != "decide":
        # Any task can end in a decision, not only the ones written as one. It goes where every other decision goes.
        lines = (ROOT / DIGEST).read_text(encoding="utf-8").split("\n")
        c, d = span(lines, "Confirmed this week")
        ins = max((i for i in range(c, d) if lines[i].startswith("- ")), default=c)
        entry_line = f"- {title}: {note.rstrip('. ')}. Source: `decisions-log.md`, {today}"
        if ins < len(lines) and lines[ins].startswith("- None"):
            lines[ins] = entry_line
        else:
            lines.insert(ins + 1, entry_line)
        lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
        _write(DIGEST, lines)
        log = (ROOT / "me" / "decisions-log.md").read_text(encoding="utf-8").split("\n")
        rows = [i for i, l in enumerate(log) if l.startswith("|")]
        if rows:
            log.insert(rows[-1] + 1, f"| {today} | {title}: {note.rstrip('. ')} | you | {why or note} | Do next, {today} | |")
            _write("me/decisions-log.md", log)

    path = ROOT / DONE_LOG
    text = path.read_text(encoding="utf-8") if path.exists() else DONE_HEAD
    entry = (f"\n## {today} · {title}\n\n- Card: `{card or 'none'}`\n- Outcome: {said}\n" + (f"- Note: {note}\n" if note else "")
             + (f"- Why: {why}\n" if why else "") + (f"- Focus: {focus} min\n" if focus else "") + f"- From: {via}\n")
    tmp = path.parent / f".{path.name}.tmp"
    tmp.write_text(text.rstrip("\n") + "\n" + entry, encoding="utf-8")
    tmp.replace(path)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Update saved: {title}" if outcome == "update" else f"{said}: {title}"


FOCUS = "workstreams/job-search/focus-companies.md"


def focus_change(req):
    """The focus list: put companies in your own order, remove one (it keeps its ratings, marked - Focus: no),
    or add one, either a removed one back or a new one from Target companies, unrated until you and Claude rate it."""
    path = ROOT / FOCUS
    text = path.read_text(encoding="utf-8")
    head, *parts = re.split(r"(?m)^(?=## )", text)
    sections = {re.match(r"## (.+)", p).group(1).strip(): p for p in parts}
    off = lambda sec: re.search(r"(?m)^- Focus: no\s*$", sec) is not None
    action = req.get("action")
    if action == "order":
        names = req.get("names")
        if not isinstance(names, list) or not all(isinstance(n, str) and n in sections for n in names):
            raise MoveError("That order didn't match your focus list. Reload and try again.")
        rest = [n for n in sections if n not in names]
        order = names + rest
        note = "Saved your order"
    elif action == "remove":
        name = req.get("name")
        if name not in sections:
            raise MoveError("That company isn't on your focus list.")
        sec = sections[name]
        if not off(sec):
            sections[name] = re.sub(r"^(## .+\n)", r"\1\n- Focus: no", sec, count=1).replace("- Focus: no\n\n", "- Focus: no\n", 1)
        order = [n for n in sections if n != name] + [name]
        note = f"Removed {name} from your focus list. Its ratings are kept, so you can add it back"
    elif action == "add":
        name = clean(req.get("name"), 80)
        if not name:
            raise MoveError("Which company?")
        if name in sections:
            sections[name] = re.sub(r"(?m)^- Focus: no\s*\n", "", sections[name])
        else:
            job = (ROOT / "workstreams" / "job-search" / "digest.md").read_text(encoding="utf-8").split("\n")
            row = {}
            a, b = span(job, "Target companies")
            header = None
            for i in range(a, b):
                if not job[i].strip().startswith("|"):
                    continue
                cs = cells(job[i])
                if header is None:
                    header = [c.lower() for c in cs]
                    continue
                if all(re.match(r"^:?-+:?$", c) for c in cs if c):
                    continue
                r = dict(zip(header, cs))
                if plain(r.get("company", "")).lower() == name.lower():
                    row = r
                    break
            why = plain(row.get("why it fits", "")) or ("Added from Target companies" if row else "")
            if not row:
                # Not in Target companies: the job tracker's newest row for it, else a company you typed in
                a, b = span(job, "Applications")
                header = None
                for i in range(a, b):
                    if not job[i].strip().startswith("|"):
                        continue
                    cs = cells(job[i])
                    if header is None:
                        header = [c.lower() for c in cs]
                        continue
                    if all(re.match(r"^:?-+:?$", c) for c in cs if c):
                        continue
                    r = dict(zip(header, cs))
                    if plain(r.get("company", "")).lower() == name.lower():
                        row = r
                        why = f"Added from the job tracker: {plain(r.get('role', ''))}"
                why = why or "Added by you"
            stage = plain(row.get("status", "")) or "Researching"
            sections[name] = (f"## {name}\n\n- Stage: {stage}\n- Confidence: Not rated yet. Ask Claude to rate it\n"
                              f"- Why: {why}\n"
                              f"- Next step: {plain(row.get('next step', ''))}\n\n### Scores\n\n### Prepare\n\n### Questions to ask\n\n")
        active = [n for n in sections if not off(sections[n]) and n != name]
        order = active + [name] + [n for n in sections if off(sections[n]) and n != name]
        note = f"Added {name} to your focus list"
    else:
        raise MoveError("Couldn't read that change.")
    body = head + "".join(sections[n] if sections[n].endswith("\n\n") else sections[n].rstrip("\n") + "\n\n" for n in order)
    body = re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {date.today().isoformat()}", body, count=1, flags=re.M)
    tmp = path.parent / f".{path.name}.tmp"
    tmp.write_text(body.rstrip("\n") + "\n", encoding="utf-8")
    tmp.replace(path)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return note


# Tables a working page can add to: (file, section). Each new row lands at the end, and Added gets today's date.
WORKSPACE_TABLES = {"links": ("me/links.md", "Links")}


def workspace_add(req):
    """Adds one row to a table on a working page, and never changes the rows already there."""
    if req.get("table") not in WORKSPACE_TABLES:
        raise MoveError("That table isn't one a page can add to.")
    rel, heading = WORKSPACE_TABLES[req["table"]]
    values = req.get("values") if isinstance(req.get("values"), dict) else {}
    lines = (ROOT / rel).read_text(encoding="utf-8").split("\n")
    a, b = span(lines, heading)
    rows = [i for i in range(a, b) if lines[i].strip().startswith("|")]
    if not rows:
        raise MoveError(f"Couldn't find the {heading} table.")
    header = [c.lower() for c in cells(lines[rows[0]])]
    if header[0] == "date" and not clean(values.get("date"), 20):
        values = dict(values, date=date.today().isoformat())   # a dated log row with no date is from today
    first = clean(values.get(header[0]), 160)
    if not first:
        raise MoveError(f"Add the {header[0]} first.")
    if req["table"] == "links" and not clean(values.get("link"), 400):
        raise MoveError("Add the link first.")
    today = date.today().isoformat()
    row = []
    for h in header:
        v = clean(values.get(h), 400)
        if h == "added":
            v = today
        elif h == "link" and v:
            if not re.match(r"^https?://\S+$", v):
                raise MoveError("The link needs to start with http:// or https://.")
            v = f"[Read it]({v})"
        elif h == "status" and not v:
            v = "Seed" if req["table"] == "writing-ideas" else "To check"
        row.append(v)
    lines.insert(rows[-1] + 1, "| " + " | ".join(row) + " |")
    lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
    _write(rel, lines)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Added {first} to {heading}"


def _rebuild():
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)


def comic_upload(req):
    """The week's comic from the Print this week page: saves the photo, runs scripts/weekly_comic.py
    (line work, the original kept, the alt text saved), and rebuilds. Returns a message."""
    import base64
    week = str(req.get("week", ""))
    if not ISO.match(week):
        raise MoveError("That week doesn't look right.")
    alt = clean(req.get("alt"), 900)
    if not alt:
        raise MoveError("Add a short description of the comic first, for the alt text.")
    ext = str(req.get("ext", "")).lower().lstrip(".")
    if ext not in ("png", "jpg", "jpeg", "heic", "heif", "webp"):
        raise MoveError("That kind of picture isn't one this can read. Try a PNG, JPEG, or iPhone photo.")
    try:
        data = base64.b64decode(str(req.get("data", "")), validate=True)
    except ValueError:
        raise MoveError("Couldn't read that picture. Try choosing it again.")
    if not data or len(data) > 20 * 1024 * 1024:
        raise MoveError("That picture is too big. Try one under 20 MB.")
    tmp = ROOT / "scripts" / ".cache" / f"comic-upload-{week}.{ext}"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(data)
    # Not -I here: the comic cleanup needs Pillow, which lives in the user's own site-packages
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "weekly_comic.py"), str(tmp), "--week", week, "--alt", alt],
                         cwd=ROOT, capture_output=True, text=True, timeout=240)
    tmp.unlink(missing_ok=True)
    if out.returncode != 0:
        raise MoveError((out.stderr.strip().splitlines() or ["Couldn't clean up that picture."])[-1][:200])
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Saved the comic for the week of {week}"


def logo_change(req):
    """Your logo from the Your logo page: a photo of your signature through scripts/make_logo.py, or back to the default."""
    import base64
    if req.get("action") == "reset":
        args = ["--reset"]
    elif req.get("action") == "upload":
        ext = str(req.get("ext", "")).lower().lstrip(".")
        if ext not in ("png", "jpg", "jpeg", "heic", "heif", "webp"):
            raise MoveError("That kind of picture isn't one this can read. Try a PNG, JPEG, or iPhone photo.")
        try:
            data = base64.b64decode(str(req.get("data", "")), validate=True)
        except ValueError:
            raise MoveError("Couldn't read that picture. Try choosing it again.")
        if not data or len(data) > 20 * 1024 * 1024:
            raise MoveError("That picture is too big. Try one under 20 MB.")
        tmp = ROOT / "scripts" / ".cache" / f"logo-upload.{ext}"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(data)
        args = [str(tmp)]
    else:
        raise MoveError("Couldn't read that change.")
    # Not -I here: the cleanup needs Pillow, which lives in your own site-packages
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "make_logo.py")] + args, cwd=ROOT, capture_output=True, text=True, timeout=240)
    if args[0] != "--reset":
        Path(args[0]).unlink(missing_ok=True)
    if out.returncode != 0:
        raise MoveError((out.stderr.strip().splitlines() or out.stdout.strip().splitlines() or ["Couldn't clean up that picture."])[-1][:200])
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return "Back to the default logo" if args[0] == "--reset" else "Your signature is your logo now"


def photo_change(req):
    """Your profile photo from the profile page: any photo through scripts/make_photo.py, or taken away."""
    import base64
    if req.get("action") == "reset":
        args = ["--reset"]
    elif req.get("action") == "upload":
        ext = str(req.get("ext", "")).lower().lstrip(".")
        if ext not in ("png", "jpg", "jpeg", "heic", "heif", "webp"):
            raise MoveError("That kind of picture isn't one this can read. Try a PNG, JPEG, or iPhone photo.")
        try:
            data = base64.b64decode(str(req.get("data", "")), validate=True)
        except ValueError:
            raise MoveError("Couldn't read that photo. Try choosing it again.")
        if not data or len(data) > 20 * 1024 * 1024:
            raise MoveError("That photo is too big. Try one under 20 MB.")
        tmp = ROOT / "scripts" / ".cache" / f"photo-upload.{ext}"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(data)
        args = [str(tmp)]
    else:
        raise MoveError("Couldn't read that change.")
    # Not -I here: the photo needs Pillow, which lives in your own site-packages
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "make_photo.py")] + args, cwd=ROOT, capture_output=True, text=True, timeout=120)
    if args[0] != "--reset":
        Path(args[0]).unlink(missing_ok=True)
    if out.returncode != 0:
        raise MoveError((out.stderr.strip().splitlines() or out.stdout.strip().splitlines() or ["Couldn't use that photo."])[-1][:200])
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return "Took your photo away" if args[0] == "--reset" else "Saved your profile photo"


PEOPLE_SETTINGS_FILE = "me/people-settings.md"
WARMTH_SET_NAMES = ("Temperature", "Garden", "Closeness", "Rhythm")
PICTURE_KEYS = {"letters": "Letters", "photos": "Photos", "sketched": "Photos turned into sketches", "my-sketches": "My own sketches"}


DOC_PATH = re.compile(r"^(me/resume\.md|workstreams/job-search/applications/[a-z0-9-]{1,160}/(cover-letter|resume)\.md)$")


def doc_save(req):
    """A resume or cover letter edited on its own page, saved back as Markdown. Only your resume (me/resume.md) and
    the cover letters and resumes in workstreams/job-search/applications/ can be written, and only as text."""
    path, text = str(req.get("path", "")), req.get("markdown")
    if not DOC_PATH.match(path) or ".." in path:
        raise MoveError("That isn't a resume or cover letter SelfStart OS can save.")
    if not isinstance(text, str) or not text.lstrip().startswith("# ") or len(text) > 60_000:
        raise MoveError("Couldn't read that document.")
    f = ROOT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text.replace("\r\n", "\n").rstrip() + "\n", encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return "Saved your changes"


def tools_save(req):
    """Your tools, from the Your tools page: the AI assistant, where prompts get pasted, and the notes app, in settings.md."""
    vals = []
    for k in ("ai", "app", "notes"):
        v = re.sub(r"[:#\n\r]", "", clean(req.get(k), 40)).strip()
        if not v:
            raise MoveError("Give each tool a name first.")
        vals.append(v)
    path = ROOT / "settings.md"
    try:
        md = path.read_text(encoding="utf-8")
    except OSError:
        md = "# SelfStart OS settings\n"
    lines = (("AI assistant", vals[0]), ("Where I paste prompts", vals[1]), ("Notes app", vals[2]))
    if "## Your tools" not in md:
        md = md.rstrip("\n") + "\n\n## Your tools\n\n" + "".join(f"- {k}: {v}\n" for k, v in lines)
    else:
        for k, v in lines:
            if re.search(rf"^- {k}:.*$", md, re.M):
                md = re.sub(rf"^- {k}:.*$", lambda m: f"- {k}: {v}", md, count=1, flags=re.M)
            else:
                md = md.replace("## Your tools\n", f"## Your tools\n\n- {k}: {v}", 1)
    path.write_text(md, encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return "Saved your tools"


def people_settings_save(req):
    """People's settings from the People page: warmth words, pictures, and the filters to show."""
    words, pics, filters = req.get("words"), req.get("pictures"), req.get("filters")
    if words not in WARMTH_SET_NAMES or pics not in PICTURE_KEYS or not isinstance(filters, list) or len(filters) > 24:
        raise MoveError("Couldn't read those settings.")
    names = []
    for f in filters:
        n = re.sub(r"[:,\n]", "", clean(f, 40)).strip()
        if n and n.lower() not in {x.lower() for x in names}:
            names.append(n)
    body = ("# People settings\n\nSet on the People page's Settings tab.\n\n"
            f"- Warmth words: {words}\n- Pictures: {PICTURE_KEYS[pics]}\n\n## Filters\n\n" + "".join(f"- {n}\n" for n in names))
    (ROOT / PEOPLE_SETTINGS_FILE).write_text(body, encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return "Saved your people settings"


def person_photo_change(req):
    """A picture of someone in your People, from their page: a photo, a photo made into a sketch, or your own sketch,
    following the Pictures choice in People settings. Or back to their initials."""
    import base64
    pid = str(req.get("id", ""))
    if not re.fullmatch(r"[a-z0-9-]{1,80}", pid) or not (ROOT / "people" / pid / "_profile.md").exists():
        raise MoveError("Couldn't find that person.")
    try:
        pics = re.search(r"^- Pictures:\s*(.+)$", (ROOT / PEOPLE_SETTINGS_FILE).read_text(encoding="utf-8"), re.M).group(1).strip().lower()
    except (OSError, AttributeError):
        pics = "letters"
    mode = {"photos": "photo", "photos turned into sketches": "sketched", "my own sketches": "sketch"}.get(pics)
    if req.get("action") == "reset":
        args = ["--reset", pid]
    elif req.get("action") == "upload":
        if not mode:
            raise MoveError("Pictures are set to Letters. Choose a picture style in People settings first.")
        ext = str(req.get("ext", "")).lower().lstrip(".")
        if ext not in ("png", "jpg", "jpeg", "heic", "heif", "webp"):
            raise MoveError("That kind of picture isn't one this can read. Try a PNG, JPEG, or iPhone photo.")
        try:
            data = base64.b64decode(str(req.get("data", "")), validate=True)
        except ValueError:
            raise MoveError("Couldn't read that photo. Try choosing it again.")
        if not data or len(data) > 20 * 1024 * 1024:
            raise MoveError("That photo is too big. Try one under 20 MB.")
        tmp = ROOT / "scripts" / ".cache" / f"person-upload.{ext}"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(data)
        args = [str(tmp), pid, mode]
    else:
        raise MoveError("Couldn't read that change.")
    # Not -I here: the picture needs Pillow, which lives in your own site-packages
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "make_person_picture.py")] + args, cwd=ROOT, capture_output=True, text=True, timeout=180)
    if args[0] != "--reset":
        Path(args[0]).unlink(missing_ok=True)
    if out.returncode != 0:
        raise MoveError((out.stderr.strip().splitlines() or out.stdout.strip().splitlines() or ["Couldn't use that photo."])[-1][:200])
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True, timeout=120)
    return "Back to their initials" if args[0] == "--reset" else "Saved their picture"


ZINES_FILE = "me/zines.md"
ZINES_HEAD = "# Week Zine\n\nIssues printed, newest first, one line each. Written by the Printed stamp on the dashboard, or by Claude.\n\n"


def zine_printed(req):
    """The dashboard's Printed stamp: records that the week's zine was printed, or takes it back.
    One line per issue in me/zines.md: `- No. N, week of YYYY-MM-DD: Printed YYYY-MM-DD`."""
    week = str(req.get("week", ""))
    if not ISO.match(week):
        raise MoveError("That week doesn't look right.")
    no = int(req.get("no") or 0)
    if no < 1:
        raise MoveError("That issue number doesn't look right.")
    path = ROOT / ZINES_FILE
    text = path.read_text(encoding="utf-8") if path.exists() else ZINES_HEAD
    lines = [l for l in text.splitlines() if not re.match(rf"- No\. \d+, week of {week}:", l)]
    body = "\n".join(lines).rstrip("\n") + "\n"
    if req.get("printed"):
        line = f"- No. {no}, week of {week}: Printed {date.today().isoformat()}"
        head, _, rest = body.partition("\n- ")
        body = (head.rstrip("\n") + "\n\n" + line + "\n" + ("- " + rest if rest else "")).rstrip("\n") + "\n"
    tmp = path.parent / f".{path.name}.tmp"
    tmp.write_text(body, encoding="utf-8")
    tmp.replace(path)
    subprocess.Popen([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return f"Zine No. {no} marked {'printed' if req.get('printed') else 'not printed yet'}"


COS_FILE = "me/focus-cards.md"
COS_HEAD = ("# Card OS focus\n\nThe cards picked as monthly focus areas in Card OS, on the profile page. Newest month first. "
            "One line per card: `- Title (card id, style): why`, where the style and why are optional.\n")


COS_STYLES = {"tarot", "creature", "spell"}


def card_focus(req):
    """Sets one month's focus cards in me/focus-cards.md (up to 3). Other months stay as they are, newest first."""
    month = str(req.get("month", ""))
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise MoveError("That month doesn't look right.")
    cards = req.get("cards")
    if not isinstance(cards, list) or len(cards) > 3:
        raise MoveError("Pick up to 3 cards.")
    items = []
    for c in cards:
        cid = str((c or {}).get("id", "")) if isinstance(c, dict) else ""
        t = clean(c.get("title"), 80).replace("(", "").replace(")", "") if isinstance(c, dict) else ""
        if not re.fullmatch(r"card-[a-z0-9-]{1,90}", cid) or not t:
            raise MoveError("Couldn't read one of the cards.")
        style = str(c.get("style", ""))
        if style and style not in COS_STYLES:
            raise MoveError("That card style isn't one Card OS knows.")
        why = clean(c.get("why"), 200)
        items.append(f"- {t} ({cid}{', ' + style if style else ''})" + (f": {why}" if why else ""))
    path = ROOT / COS_FILE
    text = path.read_text(encoding="utf-8") if path.exists() else COS_HEAD
    first = re.search(r"^## ", text, re.M)
    head = text[:first.start()] if first else text
    months = {m.group(1): m.group(2).strip() for m in re.finditer(r"^## (\d{4}-\d{2})\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)}
    if items:
        months[month] = "\n".join(items)
    else:
        months.pop(month, None)
    out = head.rstrip() + "\n\n" + "\n\n".join(f"## {k}\n\n{v}" for k, v in sorted(months.items(), reverse=True))
    _write(COS_FILE, (out.rstrip() + "\n").split("\n"))
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Saved {len(items)} focus cards for {month}"


# Any `- [ ]` checklist in a project's digest can be ticked from its page.
WORKSPACE_FILES = {}
WORKSPACE_LINKS = []


def _set_step(folder, heading, text, on):
    """Ticks or unticks one `- [ ]` item and settles its big item. Writes the file, and doesn't rebuild. False if it isn't there."""
    rel = WORKSPACE_FILES.get((folder, heading), f"workstreams/{folder}/digest.md")
    lines = (ROOT / rel).read_text(encoding="utf-8").split("\n")
    a, b = span(lines, heading)
    mark = "[x]" if on else "[ ]"
    for i in range(a, b):
        m = re.match(r"^(\s*)- \[[ xX]\] (.*)$", lines[i])
        if m and plain(m.group(2)) == text:
            lines[i] = f"{m.group(1)}- {mark} {m.group(2)}"
            # A big item with steps is settled exactly when all its steps are done
            top = None
            for j in range(a, b + 1):
                row = lines[j] if j < b else "- end"
                if re.match(r"^- ", row):
                    if top is not None and kids:
                        lines[top] = re.sub(r"\[[ xX]\]", "[x]" if all(kids) else "[ ]", lines[top], count=1)
                    top, kids = (j, []) if j < b and re.match(r"^- \[", row) else (None, [])
                elif top is not None and re.match(r"^\s+- \[([ xX])\]", row):
                    kids.append(bool(re.match(r"^\s+- \[[xX]\]", row)))
            today = date.today().isoformat()
            lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
            _write(rel, lines)
            return True
    return False


def _commitment_status(text):
    for line in (ROOT / DIGEST).read_text(encoding="utf-8").split("\n"):
        row = cells(line) if line.strip().startswith("|") else []
        if len(row) > 3 and plain(row[1]) == text:
            return plain(row[3])
    return None


def workspace_check(req):
    """Ticks or unticks one `- [ ]` item on a working page. The item's words stay as they are.
    A linked step carries its commitment along, through mark_done, so it lands in the done log."""
    folder, heading, text = req.get("folder"), req.get("section"), req.get("text")
    if not (isinstance(folder, str) and re.fullmatch(r"[a-z0-9-]{1,60}", folder) and (ROOT / "workstreams" / folder / "digest.md").exists()
            and isinstance(heading, str) and heading and isinstance(text, str) and text):
        raise MoveError("That isn't a checklist a page can change.")
    on = bool(req.get("checked"))
    if not _set_step(folder, heading, text, on):
        raise MoveError("Couldn't find that item. Reload and try again.")
    link = next((l for l in WORKSPACE_LINKS if (l["folder"], l["section"], l["step"]) == (folder, heading, text)), None)
    status = _commitment_status(link["commitment"]) if link else None
    if status and status.startswith("Done") != on and not status.startswith("Dropped"):
        mark_done(dict(cardId=link["card"], title=link["commitment"], moveKind="commit", key=link["commitment"],
                       outcome="done" if on else "reopened", via=clean(req.get("via"), 40) or "working page"))
    else:
        subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                       cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"{'Checked' if on else 'Unchecked'}: {text}"


PREP_SECTIONS = ("Open promises", "Questions to ask", "You can offer", "After the call, capture", "After coffee, capture")


def prep_change(req):
    """Ticks a checkbox in a coffee prep (people/<id>/prep.md), or adds a dated bullet to its My notes.
    Only those two edits, and only in a prep that's already there. Coffee capture reads both, then removes the prep."""
    pid = req.get("person")
    if not isinstance(pid, str) or not re.match(r"^[a-z0-9-]{1,80}$", pid):
        raise MoveError("That prep didn't say who it's for.")
    f = ROOT / "people" / pid / "prep.md"
    if not f.exists():
        raise MoveError("There's no prep for that person anymore. Reload the page.")
    lines = f.read_text(encoding="utf-8").split("\n")
    if req.get("action") == "note":
        text = req.get("text")
        if not isinstance(text, str) or not text.strip():
            raise MoveError("A note needs a few words.")
        text = " ".join(text.split())[:2000]
        if not any(l.strip() == "## My notes" for l in lines):
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", "## My notes", ""]
        a, b = span(lines, "My notes")
        end = b
        while end > a and not lines[end - 1].strip():
            end -= 1
        now = datetime.now()
        entry = f"- {now:%Y-%m-%d}, {now.strftime('%I:%M%p').lstrip('0').lower()}: {text}"
        lines[end:end] = ([""] if end == a + 1 or not lines[end - 1].startswith("-") else []) + [entry]
        msg = "Note saved"
    elif req.get("action") == "check":
        heading, text = req.get("section"), req.get("text")
        if heading not in PREP_SECTIONS or not isinstance(text, str) or not text:
            raise MoveError("That isn't a checklist in the prep.")
        a, b = span(lines, heading)
        for i in range(a, b):
            m = re.match(r"^(\s*)- \[[ xX]\] (.*)$", lines[i])
            if m and plain(m.group(2)) == text:
                lines[i] = f"{m.group(1)}- {'[x]' if req.get('checked') else '[ ]'} {m.group(2)}"
                break
        else:
            raise MoveError("Couldn't find that item. Reload and try again.")
        msg = f"{'Checked' if req.get('checked') else 'Unchecked'}: {text[:60]}"
    else:
        raise MoveError("That isn't a change a prep can take.")
    tmp = f.parent / ".prep.md.tmp"
    tmp.write_text("\n".join(lines), encoding="utf-8")
    tmp.replace(f)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return msg


TIMER_FILE = ROOT / "scripts" / ".cache" / "timer.json"


def timer_state():
    """The one running timer, shared by web, iPhone, and watch: {"run": {...} or null, "updated": milliseconds}."""
    try:
        return json.loads(TIMER_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"run": None, "updated": 0}


def timer_set(req):
    """Saves a device's change. The latest action wins, so an older change arriving late is ignored."""
    updated, run = req.get("updated"), req.get("run")
    if not isinstance(updated, (int, float)) or (run is not None and not isinstance(run, dict)):
        raise MoveError("That timer change didn't look right.")
    now = timer_state()
    if updated <= now.get("updated", 0):
        return now
    keep = None
    if run:
        keep = {k: clean(run.get(k), 300) for k in ("id", "title", "kind", "key", "area")}
        keep.update(mode="down" if run.get("mode") == "down" else "up", target=float(run.get("target") or 1500),
                    spent=float(run.get("spent") or 0), **{"from": run.get("from") if isinstance(run.get("from"), (int, float)) else None})
    state = {"run": keep, "updated": updated}
    MOBILE.mkdir(exist_ok=True)
    tmp = MOBILE / ".timer.json.tmp"
    tmp.write_text(json.dumps(state), encoding="utf-8")
    tmp.replace(TIMER_FILE)
    return state


def add_task_note(req):
    """Adds a dated note to the end of a task's notes (me/tasks/<card id>.md), creating the file if needed.
    Never rewrites what's there, so a note from the phone can't overwrite edits made in Obsidian."""
    card = req.get("cardId")
    if not isinstance(card, str) or not re.match(r"^act-[a-z0-9-]{1,80}$", card):
        raise MoveError("That note didn't say which task.")
    text = req.get("text")
    if not isinstance(text, str) or not text.strip():
        raise MoveError("A note needs a few words.")
    text = text.strip()[:4000]
    title = clean(req.get("title"), 200) or card
    via = clean(req.get("via"), 40) or "dashboard"
    folder = ROOT / "me" / "tasks"
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / f"{card}.md"
    old = f.read_text(encoding="utf-8") if f.exists() else f"# {title}\n\nNotes for the task.\n"
    d = date.today()
    entry = f"\n## Note, {d.strftime('%b')} {d.day} ({via})\n\n{text}\n"
    tmp = folder / f".{card}.md.tmp"
    tmp.write_text(old.rstrip("\n") + "\n" + entry, encoding="utf-8")
    tmp.replace(f)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Note added to {title}"


def _goal_areas():
    """Job search, People, and each project's name (the title of its digest)."""
    names = ["Job search", "People"]
    for f in sorted((ROOT / "workstreams").glob("*/digest.md")):
        if f.parent.name != "job-search":
            m = re.search(r"^# (.+)$", f.read_text(encoding="utf-8"), re.M)
            names.append(m.group(1).strip() if m else f.parent.name.replace("-", " ").capitalize())
    return tuple(names)


GOAL_AREA_NAMES = _goal_areas()


def goals_save(req):
    """One week's goals from Goals OS, written to me/goals.md as its `## Week of YYYY-MM-DD` section, newest week first.
    Only you set these. Counted kinds are a number and a unit, words are a `- [ ]` line."""
    week = req.get("week")
    if not isinstance(week, str) or not ISO.match(week) or date.fromisoformat(week).weekday() != 0:
        raise MoveError("Goals need a week that starts on a Monday.")
    goals = req.get("goals")
    if not isinstance(goals, list) or len(goals) > 24:
        raise MoveError("Couldn't read those goals.")
    units = {"applications": ("application", "applications"), "people": ("person", "people"), "hours": ("hour", "hours"), "events": ("event", "events")}
    lines = []
    def number(v, lo, hi, what):
        try:
            n = float(v)
        except (TypeError, ValueError):
            raise MoveError(f"A goal's {what} didn't come through.")
        if not lo <= n <= hi:
            raise MoveError(f"Pick a {what} between {lo:g} and {hi:g}.")
        return n
    for g in goals:
        if not isinstance(g, dict):
            raise MoveError("Couldn't read those goals.")
        area = clean(g.get("area"), 60).replace(":", "").strip()
        own = area not in GOAL_AREA_NAMES
        if not area:
            raise MoveError("Give each of your own goals a name.")
        kind = g.get("kind")
        if kind == "words":
            text = clean(g.get("text"), 200)
            if text:
                box = "x" if g.get("done") else " "
                lines.append(f"- [{box}] {text}" if own else f"- [{box}] {area}: {text}")
        elif kind in units and not own:
            n = number(g.get("target"), 0.5, 40, "number")
            lines.append(f"- {area}: {n:g} {units[kind][0] if n == 1 else units[kind][1]}")
        elif kind == "tally":
            n = number(g.get("target"), 1, 999, "number")
            unit = re.sub(r"[^A-Za-z' -]", "", clean(g.get("unit"), 30)).strip() or "times"
            have = number(g.get("have") or 0, 0, 999, "count done")
            lines.append(f"- {area}: {n:g} {unit}" + (f" ({have:g} done)" if have else ""))
        else:
            raise MoveError("That kind of goal isn't one Goals OS knows.")
    if len(lines) > 16:
        raise MoveError("That's a lot of goals for one week. Try a few less.")
    f = ROOT / "me" / "goals.md"
    text = f.read_text(encoding="utf-8") if f.exists() else "# Goals OS\n"
    block = f"## Week of {week}\n\n" + ("\n".join(lines) if lines else "- No goals this week.") + "\n"
    pat = re.compile(rf"^## Week of {week}\s*\n.*?(?=^## |\Z)", re.M | re.S)
    if pat.search(text):
        text = pat.sub(block + "\n", text, count=1).rstrip("\n") + "\n"
    else:
        first = re.search(r"^## Week of ", text, re.M)
        text = (text[:first.start()] + block + "\n" + text[first.start():]) if first else text.rstrip("\n") + "\n\n" + block
    f.write_text(text, encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Goals saved for the week of {week}"


def review_note(req):
    """your note on a question from a weekly review. It goes in that review's ## My notes, at the end of the file,
    as a dated sub-bullet under the question. The review itself is never rewritten."""
    day = req.get("review")
    if not isinstance(day, str) or not ISO.match(day):
        raise MoveError("That note didn't say which review.")
    f = ROOT / "me" / "reviews" / f"{day}.md"
    if not f.exists():
        raise MoveError("Couldn't find that review.")
    q = clean(req.get("question"), 400)
    text = req.get("text")
    if not q:
        raise MoveError("That note didn't say which question.")
    if not isinstance(text, str) or not text.strip():
        raise MoveError("A note needs a few words.")
    text = " ".join(text.split())[:2000]
    lines = f.read_text(encoding="utf-8").rstrip("\n").split("\n")
    if not any(l.strip() == "## My notes" for l in lines):
        lines += ["", "## My notes", ""]
    start = next(i for i, l in enumerate(lines) if l.strip() == "## My notes")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    entry = f"  - {date.today().isoformat()}: {text}"
    top = next((i for i in range(start + 1, end) if lines[i] == f"- {q}"), None)
    if top is None:
        at = end
        while at > start + 1 and not lines[at - 1].strip():
            at -= 1
        lines[at:at] = [f"- {q}", entry]
    else:
        at = top + 1
        while at < end and lines[at].startswith("  - "):
            at += 1
        lines.insert(at, entry)
    tmp = f.with_suffix(".md.tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp.replace(f)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return f"Note added to the review of {day}"


def add_commitment(req):
    """A new row at the end of Commitments in the weekly digest, so it shows on Do next. A picked day is a plan
    (Planned YYYY-MM-DD) unless you say it's a deadline. No day means Not set, which lands in Anytime."""
    what = clean(req.get("text"), 200)
    if not what:
        raise MoveError("A card needs something to do.")
    d = req.get("date")
    if d is not None and not (isinstance(d, str) and ISO.match(d)):
        raise MoveError("That date didn't look right.")
    when = "Not set" if not d else (d if req.get("deadline") is True else f"Planned {d}")
    today = date.today().isoformat()
    digest = ROOT / DIGEST
    lines = digest.read_text(encoding="utf-8").split("\n")
    a, b = span(lines, "Commitments")
    rows = [i for i in range(a, b) if lines[i].strip().startswith("|")]
    if len(rows) < 2:
        raise MoveError("Couldn't find the Commitments table in your weekly digest.")
    header = [c.lower() for c in cells(lines[rows[0]])]
    for i in rows[2:]:
        row = dict(zip(header, cells(lines[i])))
        if plain(row.get("commitment", "")).lower() == what.lower() and not row.get("status", "").lower().startswith("done"):
            raise MoveError(f"\"{what}\" is already on Do next.")
    values = {"owner": "you", "commitment": what, "due or checkpoint": when, "status": "Open", "source": f"{clean(req.get('via'), 40) or 'iPhone app'}, {today}"}
    lines.insert(rows[-1] + 1, "| " + " | ".join(values.get(h, "") for h in header) + " |")
    lines = [re.sub(r"^- Last updated: \d{4}-\d{2}-\d{2}$", f"- Last updated: {today}", l) for l in lines]
    tmp = digest.parent / f".{digest.name}.tmp"
    tmp.write_text("\n".join(lines), encoding="utf-8")
    tmp.replace(digest)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return what


def add_person(req):
    """A new card in people/, in the same shape as the others. Never replaces someone already there."""
    name, conn, role = clean(req.get("name"), 80), clean(req.get("connection"), 200), clean(req.get("role"), 120)
    if not name or not conn:
        raise MoveError("A person needs a name and how you know them.")
    weeks = str(req.get("weeks") or "").strip()
    if weeks and not (weeks.isdigit() and 1 <= int(weeks) <= 52):
        raise MoveError("Check in every 1 to 52 weeks, or leave it blank.")
    pid = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    folder = ROOT / "people" / pid
    if not pid or folder.exists():
        raise MoveError(f"There's already a card for {name}.")
    today = date.today().isoformat()
    # Work contact details, for example from a business card scanned in the iPhone app
    contact = [("Email", clean(req.get("email"), 120)), ("Phone", clean(req.get("phone"), 40)), ("Website", clean(req.get("website"), 200))]
    tags = clean(req.get("tags"), 120)  # the People page's filters
    facts = "".join(f"- {k}: {v}\n" for k, v in [("Role", role), ("Connection", conn), ("Tags", tags)] + contact + [("Last reviewed", today)] if v)
    if weeks:
        facts += f"- Keep in touch: every {weeks} weeks\n"
    folder.mkdir(parents=True)
    (folder / "_profile.md").write_text(PERSON_CARD.format(name=name, facts=facts, today=today), encoding="utf-8")
    (folder / "conversation-log.md").write_text(f"# {name} conversation log\n\nSelective log, not a transcript. Append new entries below.\n", encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)
    return name


def save_order(ver, column, board):
    """The column's cards go first, in their new order. Other columns keep theirs. Cards no longer on the board drop off."""
    text = ORDER.read_text(encoding="utf-8") if ORDER.exists() else ""
    if version(text) != ver:
        raise MoveError("The order changed since this page was built. Reload and try again.")
    old = [m.group(1) for m in re.finditer(r"^- `?(act-[a-z0-9-]+)`?\s*$", text, re.M)]
    ids = column + [i for i in old if i in board and i not in column]
    tmp = ORDER.parent / f".{ORDER.name}.tmp"
    tmp.write_text(ORDER_HEAD + "".join(f"- {i}\n" for i in ids), encoding="utf-8")
    tmp.replace(ORDER)
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")],
                   cwd=ROOT, check=True, capture_output=True, timeout=120)


# ---------- Server ----------

class Handler(BaseHTTPRequestHandler):
    server_version = "SelfStartOSMoveHelper"

    def log_message(self, fmt, *args):
        pass  # moves are logged in do_POST, page loads aren't worth logging

    def send(self, code, body, ctype="application/json", headers=None):
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        return self.client_address[0] in LOOPBACK

    def phone_ok(self, query):
        """A phone request is allowed only with the box ticked and the right key, in the link or the cookie."""
        if not phone_on():
            return False, False
        key = phone_key()
        given = dict(p.split("=", 1) for p in query.split("&") if "=" in p).get("key", "")
        if given and secrets.compare_digest(given, key):
            return True, True
        cookies = dict(c.strip().split("=", 1) for c in self.headers.get("Cookie", "").split(";") if "=" in c)
        return secrets.compare_digest(cookies.get(COOKIE, ""), key), False


    def do_GET(self):
        url = urlsplit(self.path)
        path = url.path
        # Anything that isn't this Mac at localhost is treated as the phone, even the phone link opened on this Mac.
        phone = not self.local() or self.headers.get("Host", "") not in HOSTS
        if phone and not phone_on():
            return self.send(403, {"message": f"Open the dashboard at http://localhost:{PORT}"})
        if phone:
            ok, from_link = self.phone_ok(url.query)
            if not ok:
                return self.send
            if from_link:
                # Remember the key so links between pages keep working, then drop it from the address bar.
                cookie = f"{COOKIE}={phone_key()}; Max-Age=31536000; Path=/; HttpOnly; SameSite=Strict"
                return self.send(302, b"", "text/plain", {"Location": path if path != "/" else "/dashboard.html", "Set-Cookie": cookie})
        if path == "/":
            return self.send(302, b"", "text/plain", {"Location": "/dashboard.html"})
        if path == "/helper/ping":
            return self.send(200, {"ok": True, "on": switch_on() and not phone})
        if path == "/helper/timer" and not phone:
            return self.send(200, timer_state())
        target = (ROOT / unquote(path).lstrip("/")).resolve()
        allowed = target == ROOT / "dashboard.html" or any(target.is_relative_to(d) for d in SERVED)
        if not allowed or not target.is_file() or target.suffix not in TYPES:
            return self.send(404, {"message": "Not found."})
        body = target.read_bytes()
        if phone and target.suffix == ".html":
            # The phone reads only. Take out the secret that lets a page move cards.
            body = re.sub(rb'<meta name="selfstart-helper" content="[^"]*">', b"", body)
        return self.send(200, body, TYPES[target.suffix])

    def do_POST(self):
        if not self.local() or self.headers.get("Host", "") not in HOSTS or self.headers.get("Origin") not in ORIGINS:
            return self.send(403, {"message": "Moves only come from the dashboard on this Mac."})
        path = urlsplit(self.path).path
        if path not in ("/helper/move", "/helper/order", "/helper/job", "/helper/person", "/helper/workspace", "/helper/workspace-check", "/helper/commit", "/helper/timer", "/helper/done", "/helper/focus", "/helper/note", "/helper/cards", "/helper/prep", "/helper/review-note", "/helper/goals", "/helper/comic", "/helper/zine", "/helper/logo", "/helper/photo", "/helper/people-settings", "/helper/person-photo", "/helper/tools", "/helper/doc"):
            return self.send(404, {"message": "Not found."})
        if not switch_on():
            return self.send(403, {"message": "Moving cards is off in settings.md. Nothing changed."})
        length = int(self.headers.get("Content-Length") or 0)
        # Most changes are small. The week's comic is bigger.
        if length > {"/helper/comic": 28 * 1024 * 1024, "/helper/logo": 28 * 1024 * 1024, "/helper/photo": 28 * 1024 * 1024, "/helper/person-photo": 28 * 1024 * 1024}.get(path, 16384):
            return self.send(413, {"message": "Too much data."})
        try:
            req = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            return self.send(400, {"message": "Couldn't read that move."})
        token = TOKEN_FILE.read_text(encoding="utf-8").strip() if TOKEN_FILE.exists() else ""
        if not token or not secrets.compare_digest(str(req.get("token", "")), token):
            return self.send(403, {"message": "This page is out of date. Reload and try again."})
        if path == "/helper/order":
            return self.order(req)
        if path == "/helper/job":
            return self.job(req)
        if path == "/helper/person":
            return self.person(req)
        if path == "/helper/note":
            try:
                note = add_task_note(dict(req, via="dashboard"))
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/goals":
            try:
                note = goals_save(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/review-note":
            try:
                note = review_note(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/prep":
            try:
                note = prep_change(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} prep: {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/timer":
            try:
                return self.send(200, timer_set(req))
            except MoveError as e:
                return self.send(409, {"message": str(e)})
        if path == "/helper/commit":
            try:
                note = add_commitment(dict(req, via="Dashboard"))
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} added task: {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/workspace-check":
            try:
                note = workspace_check(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/zine":
            try:
                note = zine_printed(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/comic":
            try:
                note = comic_upload(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/person-photo":
            try:
                note = person_photo_change(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/doc":
            try:
                note = doc_save(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/tools":
            try:
                note = tools_save(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/people-settings":
            try:
                note = people_settings_save(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/photo":
            try:
                note = photo_change(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/logo":
            try:
                note = logo_change(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/workspace":
            try:
                note = workspace_add(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/cards":
            try:
                note = card_focus(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/focus":
            try:
                note = focus_change(req)
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} focus: {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        if path == "/helper/done":
            try:
                note = mark_done(dict(req, via="dashboard"))
            except MoveError as e:
                return self.send(409, {"message": str(e)})
            except subprocess.SubprocessError:
                return self.send(500, {"message": "Saved to your notes, but the rebuild failed. Run the rebuild command."})
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {note}", flush=True)
            return self.send(200, {"ok": True, "message": note})
        kind, key, ver, d = req.get("kind"), req.get("key"), req.get("version"), req.get("date")
        if kind not in FILES or not isinstance(key, str) or not isinstance(ver, str):
            return self.send(400, {"message": "Couldn't read that move."})
        if d is not None:
            try:
                ok = isinstance(d, str) and ISO.match(d) and abs(date.fromisoformat(d) - date.today()) < timedelta(days=730)
            except ValueError:
                ok = False
            if not ok:
                return self.send(400, {"message": "That date doesn't look right."})
        try:
            move(kind, key, ver, d)
        except MoveError as e:
            return self.send(409, {"message": str(e)})
        except subprocess.SubprocessError:
            return self.send(500, {"message": "Saved to your notes, but the rebuild failed. Run the rebuild command."})
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} moved {kind} {key!r} to {d or 'Anytime'}", flush=True)
        return self.send(200, {"ok": True})

    def person(self, req):
        try:
            name = add_person(req)
        except MoveError as e:
            return self.send(409, {"message": str(e)})
        except subprocess.SubprocessError:
            return self.send(500, {"message": "Added the card, but the rebuild failed. Run the rebuild command."})
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} person: added {name}", flush=True)
        return self.send(200, {"ok": True})

    def job(self, req):
        if req.get("action") not in ("add", "edit", "status") or not isinstance(req.get("version"), str):
            return self.send(400, {"message": "Couldn't read that change."})
        try:
            note = job_change(req)
        except MoveError as e:
            return self.send(409, {"message": str(e)})
        except subprocess.SubprocessError:
            return self.send(500, {"message": "Saved to your notes, but the rebuild failed. Run the rebuild command."})
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} job: {note}", flush=True)
        return self.send(200, {"ok": True})

    def order(self, req):
        ver, column, board = req.get("version"), req.get("column"), req.get("board")
        ok = (isinstance(ver, str) and isinstance(column, list) and isinstance(board, list)
              and 0 < len(column) <= len(board) <= 100 and len(set(column)) == len(column)
              and all(isinstance(i, str) and CARD_ID.match(i) for i in column + board) and set(column) <= set(board))
        if not ok:
            return self.send(400, {"message": "Couldn't read that order."})
        try:
            save_order(ver, column, board)
        except MoveError as e:
            return self.send(409, {"message": str(e)})
        except subprocess.SubprocessError:
            return self.send(500, {"message": "Saved the order, but the rebuild failed. Run the rebuild command."})
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} ordered {', '.join(column)}", flush=True)
        return self.send(200, {"ok": True})


if __name__ == "__main__":
    # The phone box decides where the helper listens. When it changes, or this file changes, the helper quits
    # and macOS starts it again with the new setting or code, within about 10 seconds.
    import os
    import threading
    import time
    phone = phone_on()
    code = Path(__file__).stat().st_mtime

    def watch():
        while True:
            time.sleep(10)
            if phone_on() != phone or Path(__file__).stat().st_mtime != code:
                os._exit(0)

    threading.Thread(target=watch, daemon=True).start()
    if phone:
        phone_key()
    print(f"Move helper on http://localhost:{PORT}" + (", phone view on" if phone else ""), flush=True)
    if phone:
        import socket

        class DualStack(ThreadingHTTPServer):
            # Phones may reach the Mac by its IPv6 or IPv4 address, so listen on both.
            address_family = socket.AF_INET6

            def server_bind(self):
                self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
                super().server_bind()

        DualStack(("::", PORT), Handler).serve_forever()
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
