#!/usr/bin/env python3
"""Open SelfStart OS, ready to save: builds the pages, starts the helper if it isn't running, and opens the dashboard.

    python3 scripts/open.py          start (or reuse) the helper and open the dashboard in your browser
    python3 scripts/open.py stop     stop the helper this started

The helper listens only on this computer, on port 8765 (or "- Helper port:" in settings.md). It keeps running after
this exits, until you stop it or restart your computer. For a helper that starts on its own at login, on a Mac, use
zsh scripts/move-helper.sh on instead.
"""

import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "settings.md"
TOKEN = ROOT / ".helper-token"
PID = ROOT / "scripts" / ".cache" / "helper.pid"
SAVE_BOX = "Let the dashboard move cards"


def port():
    try:
        m = re.search(r"^- Helper port:[ \t]*(\d{4,5})[ \t]*$", SETTINGS.read_text(encoding="utf-8"), re.M)
    except OSError:
        m = None
    return int(m.group(1)) if m else 8765


def running(p):
    try:
        with urllib.request.urlopen(f"http://localhost:{p}/helper/ping", timeout=2) as r:
            return json.loads(r.read() or b"{}")
    except Exception:
        return None


def saving_on():
    try:
        return bool(re.search(rf"^- \[x\] {SAVE_BOX}", SETTINGS.read_text(encoding="utf-8"), re.M | re.I))
    except OSError:
        return False


def stop():
    try:
        pid = int(PID.read_text().strip())
        os.kill(pid, signal.SIGTERM)
        PID.unlink()
        print("Stopped SelfStart OS's helper. Pages still open as files, and Save buttons say how to start it again.")
    except (OSError, ValueError):
        print("No helper started by open.py is running.")


def main():
    if sys.argv[1:] == ["stop"]:
        return stop()
    p = port()
    if not TOKEN.exists():
        TOKEN.write_text(secrets.token_urlsafe(32), encoding="utf-8")
        os.chmod(TOKEN, 0o600)
    print("Building your pages...")
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "build_dashboard.py")], cwd=ROOT, check=True, capture_output=True)
    if running(p) is None:
        log = open(ROOT / "scripts" / ".cache" / "helper.log", "a") if (ROOT / "scripts" / ".cache").is_dir() else subprocess.DEVNULL
        proc = subprocess.Popen([sys.executable, "-I", str(ROOT / "scripts" / "move_helper.py")], cwd=ROOT, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        PID.parent.mkdir(parents=True, exist_ok=True)
        PID.write_text(str(proc.pid))
        for _ in range(30):
            if running(p) is not None:
                break
            time.sleep(0.2)
        else:
            print(f"The helper didn't start. Something else may be using port {p}: set another with a line like "
                  f"\"- Helper port: 8766\" in settings.md, then run this again.")
            return 1
    url = f"http://localhost:{p}/dashboard.html"
    webbrowser.open(url)
    print(f"SelfStart OS is open at {url}")
    if not saving_on():
        print(f"Saving from the page is off. To turn it on, tick \"{SAVE_BOX}\" in settings.md.")
    print("To stop it: python3 scripts/open.py stop")
    return 0


if __name__ == "__main__":
    sys.exit(main())
