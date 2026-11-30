#!/bin/zsh
# Text contrast check: every piece of text on a page against its real background, in every vibe and
# light and dark, in headless Chrome. Flags anything under 4.5:1 (3:1 for large text). Prints one line per run.
# Usage: zsh scripts/check_contrast.sh [page.html ...]   (default: the main pages)
cd "${0:A:h}/.."
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if (( $# )); then pages=($@); else
  pages=(dashboard.html pages/workstreams/job-search.html pages/me/weekly-digest.html pages/people.html pages/events.html pages/links.html pages/goals.html pages/activity.html pages/weekly-summary.html pages/zine-archive.html pages/card-os.html pages/empty-states.html)
fi
for page in $pages; do for v in breton garden asawa lavender terminal; do for t in light dark; do
  d=${page:h}
  /usr/bin/python3 - "$page" "$v" "$t" <<'PY'
import sys, os
page, v, t = sys.argv[1:]
h = open(page).read()
js = open("scripts/contrast_audit.js").read()
pre = '<script>sessionStorage.setItem("dott-os-booted","1");sessionStorage.setItem("dott-os-printed","1");</script>'
post = ('<script>addEventListener("load",function(){setTimeout(function(){try{var a=document.getElementById("vibe-' + v + '");if(a)a.checked=true;'
        'var b=document.getElementById("theme-' + t + '");if(b)b.checked=true;document.querySelectorAll(".ws-panel").forEach(function(p){p.hidden=false});'
        + js + '}catch(e){document.title="ERR "+e.message}},600)})</script>')
open(os.path.join(os.path.dirname(page), ".audit.html"), "w").write(h.replace("<head>", "<head>" + pre, 1).replace("</body>", post + "</body>", 1))
PY
  echo "${page:t} $v $t: $("$C" --headless=new --disable-gpu --window-size=1300,1000 --virtual-time-budget=15000 --dump-dom "file://$PWD/$d/.audit.html" 2>/dev/null | grep -o '<title>[^<]*' | head -1 | sed 's#<title>AUDIT ##')"
  rm -f "$d/.audit.html"
done; done; done
