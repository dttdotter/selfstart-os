#!/usr/bin/env python3
"""Retake the screenshots in docs/images/ for the README and ACCESSIBILITY.md, after a design change.

    python3 scripts/sample_data.py --force      load the made-up example first (Airyka Acorn)
    python3 scripts/make_screenshots.py         rebuild the pages, then take every screenshot

It only runs with the made-up example loaded, so it never photographs real notes. Needs Google Chrome and Pillow
(pip3 install pillow). Pages are opened as files in headless Chrome, with the boot screen, the printer, and the
welcome skipped, except for the welcome's own screenshot.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
VIBES = ("breton", "garden", "asawa", "lavender", "terminal")


def chrome():
    for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome"),
              shutil.which("chromium"), shutil.which("chrome")):
        if c and Path(c).exists():
            return c
    raise SystemExit("Couldn't find Google Chrome. Install it, then run this again.")


def example_loaded():
    """True only when the notes are the made-up example, so real notes are never photographed."""
    try:
        ex = json.loads((ROOT / "me" / ".example.json").read_text(encoding="utf-8"))
        prof = (ROOT / "me" / "_profile.md").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return False
    m = re.search(r"^- Name:[ \t]*(.+)$", prof, re.M)
    return bool(m and ex.get("name") and m.group(1).strip() == ex["name"])


def main():
    if not example_loaded():
        raise SystemExit("These screenshots go on GitHub, so they only use the made-up example. "
                         "Load it with: python3 scripts/sample_data.py --force")
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    print("Building the pages...")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True)
    browser, tmp = chrome(), Path(tempfile.mkdtemp())

    def shot(name, page, vibe="breton", theme="light", w=1280, h=900, hash_="", store=None, js="", wait=3000, save=True):
        """One screenshot: the page in a vibe and theme, with optional saved settings and a script to run first."""
        t = (ROOT / page).read_text(encoding="utf-8")
        t = re.sub(r'(<input[^>]*name="vibe"[^>]*?) checked', r"\1", t).replace(f'id="vibe-{vibe}"', f'id="vibe-{vibe}" checked')
        t = re.sub(r'(<input[^>]*name="theme"[^>]*?) checked', r"\1", t).replace(f'id="theme-{theme}"', f'id="theme-{theme}" checked')
        keep = {"selfstart-welcomed": "1", **(store or {})}
        pre = ('<script>sessionStorage.setItem("selfstart-booted","1");sessionStorage.setItem("selfstart-printed","1");'
               + "".join(f'try{{localStorage.setItem("{k}","{v}")}}catch(e){{}}' for k, v in keep.items()) + "</script>")
        post = f'<script>addEventListener("load",function(){{setTimeout(function(){{{js}}},300)}})</script>' if js else ""
        copy = (ROOT / page).with_name(".shot-" + Path(page).name)   # beside the page, so its links and pictures still load
        copy.write_text(t.replace("<head>", "<head>" + pre, 1).replace("</body>", post + "</body>", 1), encoding="utf-8")
        png = tmp / f"{name}.png"
        try:
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                            f"--virtual-time-budget={wait}", f"--screenshot={png}", copy.as_uri() + hash_], capture_output=True, timeout=90)
        finally:
            copy.unlink(missing_ok=True)
        im = Image.open(png).convert("RGB")
        if save:
            im.save(OUT / f"{name}.png", optimize=True)
        print(f"  {name}.png")
        return im

    print("Taking screenshots...")
    # The README's tour
    shot("dashboard", "dashboard.html")
    shot("dashboard-dark", "dashboard.html", theme="dark")
    shot("welcome", "dashboard.html", hash_="#welcome", store={"selfstart-welcomed": ""}, wait=9000)
    shot("growing-guide", "pages/getting-started.html", h=1000, js='document.querySelector(".gs-letter").remove()')   # the steps, not the letter
    shot("weekly-digest", "pages/me/weekly-digest.html", h=1000)
    shot("job-tracker", "pages/job-tracker.html", w=1600, store={"selfstart-jobs-view": "full"})   # Full cards, wide enough for all six columns
    shot("people", "pages/people.html")
    shot("goals", "pages/goals.html", h=1000)
    shot("onboarding", "pages/onboarding.html", h=800, store={"selfstart-motion": "off"}, wait=5000)
    shot("print-week", "pages/weekly-summary.html", h=1000)
    shot("profile", "pages/me/profile.html", h=1000)
    shot("logo", "pages/logo.html")
    shot("tools", "pages/tools.html")
    # The five vibes, side by side
    tiles = [shot(f"vibe-{v}", "dashboard.html", vibe=v, w=1100, h=760, save=False) for v in VIBES]
    row = Image.new("RGB", (5 * 440 + 4 * 12, 304), "white")
    for k, im in enumerate(tiles):
        row.paste(im.resize((440, 304)), (k * 452, 0))
    row.save(OUT / "vibes.png", optimize=True)
    # ACCESSIBILITY.md
    shot("settings", "dashboard.html", h=1000, js='document.querySelector("details.display").open=true')
    shot("high-contrast", "dashboard.html", h=860, store={"selfstart-contrast": "more"})
    shot("focus", "dashboard.html", h=760, js='var b=document.querySelector(".hs-tile summary, .hs-link");b.focus();b.scrollIntoView({block:"center"})')
    shot("phone", "dashboard.html", w=500, h=1000)   # headless Chrome lays pages out no narrower than 500 pixels
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Saved {len(list(OUT.glob('*.png')))} screenshots in docs/images/. Look them over before you commit them.")


if __name__ == "__main__":
    main()
