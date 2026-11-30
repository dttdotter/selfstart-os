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


# Screenshots always show a morning, 9:30, so the greeting says Good morning whenever they're taken
MORNING = '(function(){var R=Date,t=new R();t.setHours(9,30,0,0);var off=t-R.now();function D(){var a=[].slice.call(arguments);return a.length?new (Function.prototype.bind.apply(R,[null].concat(a)))():new R(R.now()+off)}D.prototype=R.prototype;D.now=function(){return R.now()+off};D.UTC=R.UTC;D.parse=R.parse;window.Date=D})();'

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


def social(browser, tmp):
    """docs/images/social-preview.png: the logo, "This OS is yours to grow." with its seeds and seedling, the description,
    and the dashboard screenshot as a tilted window, in Breton's colors."""
    import base64
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_dashboard as b
    logo = b.logo_svg().replace('class="logo"', 'class="logo" width="100%"', 1)
    badge = b.os_badge_inline("os-inline")
    sprout = (ROOT / "scripts" / "assets" / "guide" / "grid.svg").read_text(encoding="utf-8")
    shot = base64.b64encode((tmp / "dashboard-2x.png").read_bytes()).decode()
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400..700&family=Instrument+Serif&display=swap">
<style>
html, body {{ margin: 0; width: 1280px; height: 640px; overflow: hidden; }}
body {{ background: #f3f5fa; color: #101a33; font-family: "Instrument Sans", system-ui, sans-serif; position: relative; }}
.glow {{ position: absolute; inset: 0; background: radial-gradient(circle at 78% 55%, #dfe6fb 0, #f3f5fa 60%); }}
.left {{ position: absolute; left: 72px; top: 70px; width: 560px; }}
.logo-wrap {{ width: 250px; color: #1d46c4; }}
.visually-hidden {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }}
h1 {{ font-family: "Instrument Serif", Georgia, serif; font-weight: 400; font-size: 84px; line-height: 0.98; margin: 54px 0 0; letter-spacing: -0.01em; }}
.os-inline {{ white-space: nowrap; }}
.os-inline svg {{ display: inline-block; height: 0.7em; width: auto; vertical-align: baseline; margin: 0 0.04em; color: #1d46c4; }}
.l2 {{ display: flex; align-items: baseline; }}
.dots {{ display: flex; justify-content: space-between; width: 190px; color: #1d46c4; margin: 0 6px 0 2px; }}
.dots i {{ font-style: normal; }}
.plant {{ position: relative; width: 96px; height: 0; align-self: baseline; }}
.plant svg {{ position: absolute; left: -50px; bottom: -17px; width: 130px; height: 104px; color: #1d46c4; }}
.plant svg path:nth-of-type(2) {{ display: none; }}
p {{ font-size: 25px; line-height: 1.4; margin: 34px 0 0; color: #2a3352; max-width: 520px; }}
.win {{ position: absolute; left: 690px; top: 92px; width: 700px; border-radius: 18px; overflow: hidden; background: #fff; transform: rotate(-3deg);
  box-shadow: 0 30px 60px rgba(16, 26, 51, .22), 0 0 0 1px rgba(16, 26, 51, .08); }}
.win .chrome {{ height: 30px; background: #e6eaf5; display: flex; align-items: center; gap: 8px; padding-left: 14px; }}
.win .chrome b {{ width: 11px; height: 11px; border-radius: 50%; background: #c3cbe0; }}
.win img {{ display: block; width: 100%; }}
</style></head><body><div class="glow"></div>
<div class="left"><div class="logo-wrap">{logo}</div>
<h1>This {badge} is yours<br><span class="l2">to grow<span class="dots">{"<i>.</i>" * 11}</span><span class="plant">{sprout}</span></span></h1>
<p>A self-starting OS to jumpstart your job search, creative projects, and anything you want to grow in your life.</p></div>
<div class="win"><div class="chrome"><b></b><b></b><b></b></div><img src="data:image/png;base64,{shot}" alt=""></div></body></html>"""
    src = tmp / "social.html"
    src.write_text(page, encoding="utf-8")
    png = tmp / "social.png"
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1280,640", "--force-device-scale-factor=2", "--virtual-time-budget=4000",
                    f"--screenshot={png}", src.as_uri()], capture_output=True, timeout=90)
    from PIL import Image
    im = Image.open(png).convert("RGB")   # 2560 x 1280, sharp on Retina screens. GitHub takes up to 1 MB
    out = OUT / "social-preview.png"
    im.save(out, optimize=True)
    if out.stat().st_size > 950_000:   # too big as a PNG: a high-quality JPEG instead
        out.unlink()
        out = OUT / "social-preview.jpg"
        for q in (92, 88, 84, 80):
            im.save(out, quality=q, optimize=True, progressive=True, subsampling=0)
            if out.stat().st_size <= 950_000:
                break
    else:
        (OUT / "social-preview.jpg").unlink(missing_ok=True)
    print(f"  {out.name} ({im.width} x {im.height}, {out.stat().st_size // 1000} KB)")


def main():
    if not example_loaded():
        raise SystemExit("These screenshots go on GitHub, so they only use the made-up example. "
                         "Load it with: python3 scripts/sample_data.py --force")
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    print("Building the pages...")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True)
    browser, tmp = chrome(), Path(tempfile.mkdtemp())

    def shot(name, page, vibe="breton", theme="light", w=1280, h=900, hash_="", store=None, js="", wait=3000, save=True, scale=1):
        """One screenshot: the page in a vibe and theme, with optional saved settings and a script to run first."""
        t = (ROOT / page).read_text(encoding="utf-8")
        t = re.sub(r'(<input[^>]*name="vibe"[^>]*?) checked', r"\1", t).replace(f'id="vibe-{vibe}"', f'id="vibe-{vibe}" checked')
        t = re.sub(r'(<input[^>]*name="theme"[^>]*?) checked', r"\1", t).replace(f'id="theme-{theme}"', f'id="theme-{theme}" checked')
        keep = {"selfstart-welcomed": "1", **(store or {})}
        pre = ('<script>' + MORNING + 'sessionStorage.setItem("selfstart-booted","1");sessionStorage.setItem("selfstart-printed","1");'
               + "".join(f'try{{localStorage.setItem("{k}","{v}")}}catch(e){{}}' for k, v in keep.items()) + "</script>")
        post = f'<script>addEventListener("load",function(){{setTimeout(function(){{{js}}},300)}})</script>' if js else ""
        copy = (ROOT / page).with_name(".shot-" + Path(page).name)   # beside the page, so its links and pictures still load
        copy.write_text(t.replace("<head>", "<head>" + pre, 1).replace("</body>", post + "</body>", 1), encoding="utf-8")
        png = tmp / f"{name}.png"
        try:
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}", f"--force-device-scale-factor={scale}",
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
    shot("resume-editor", "pages/applications/greenway-energy-co-op-education-program-manager/resume.html", h=1000,   # a tailored resume in edit mode
         js='document.getElementById("doc-edit").click();document.activeElement.blur();scrollTo(0,0)')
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
    # The social preview: what people see when the repository's link is shared (Settings, General, Social preview, 1280 x 640)
    sharp = shot("dashboard-2x", "dashboard.html", save=False, scale=2)   # a sharper dashboard for the social preview's window
    sharp.save(tmp / "dashboard-2x.png")
    social(browser, tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Saved {len(list(OUT.glob('*.png')))} screenshots in docs/images/. Look them over before you commit them.")


if __name__ == "__main__":
    main()
