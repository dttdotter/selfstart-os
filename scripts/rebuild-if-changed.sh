#!/bin/zsh
# Rebuild the dashboard and pages when any Markdown file changed, or once a new day starts.
# Run every 20 seconds by the background job that scripts/auto-rebuild.sh installs.
cd "${0:A:h}/.." || exit 1
out=dashboard.html
# Daily snapshot: once a day, save any changed notes to the local git history so they can be undone later.
# Nothing is uploaded. Skips when the box in settings.md is unticked, when today already has a commit,
# or when git is in the middle of something.
if [[ -f settings.md ]] && grep -qiE '^- \[x\] Save a daily snapshot' settings.md \
  && [[ -d .git && ! -e .git/index.lock && ! -e .git/MERGE_HEAD && ! -d .git/rebase-merge && ! -d .git/rebase-apply ]] \
  && [[ $(git log -1 --format=%cd --date=format:%Y-%m-%d 2>/dev/null) != $(date +%Y-%m-%d) ]] \
  && [[ -n $(git status --porcelain 2>/dev/null) ]]; then
  git add -A && git commit -q -m "Daily snapshot $(date +%Y-%m-%d)" && echo "$(date '+%Y-%m-%d %H:%M:%S') snapshot saved"
fi
# settings.md has the on/off checkbox. When it's off, rebuild once so the dashboard shows "Paused", then do nothing.
if [[ -f settings.md ]] && ! grep -qiE '^- \[x\] Auto-rebuild' settings.md; then
  [[ settings.md -nt $out ]] && /usr/bin/python3 -I scripts/build_dashboard.py >/dev/null && echo "$(date '+%Y-%m-%d %H:%M:%S') paused"
  exit 0
fi
if [[ ! -f $out ]] \
  || [[ settings.md -nt $out ]] \
  || [[ ~/Library/LaunchAgents/com.selfstart-os.rebuild.plist -nt $out ]] \
  || [[ -n $(find me people workstreams -newer $out -print -quit 2>/dev/null) ]] \
  || [[ -n $(find scripts -type f -newer $out -print -quit 2>/dev/null) ]] \
  || [[ $(stat -f %Sm -t %Y-%m-%d $out) != $(date +%Y-%m-%d) ]]; then
  /usr/bin/python3 -I scripts/build_dashboard.py && echo "$(date '+%Y-%m-%d %H:%M:%S') rebuilt"
  # New links get a picture in the background. Anything it saves counts as a change, so the next run shows it.
  ( /usr/bin/python3 -I scripts/fetch_thumbs.py --missing >/dev/null 2>&1 & )
  # Job board: the newest jobs from the boards in me/job-boards.md, read at most once a day. Saving them counts as a change, so the next run shows them.
  ( /usr/bin/python3 -I scripts/fetch_jobs.py >/dev/null 2>&1 & )
fi
