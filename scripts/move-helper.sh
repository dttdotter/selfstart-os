#!/bin/zsh
# Turn the move helper on or off. It lets the dashboard move Do next cards by writing dates into your notes.
#   zsh scripts/move-helper.sh on
#   zsh scripts/move-helper.sh off
# When it's on, open the dashboard at http://localhost:8765 (or the port set by "- Helper port:" in settings.md)
# A macOS background job keeps it running. It only listens on this Mac.
# If you move or rename this folder, run "on" again from the new location.
label=com.selfstart-os.move-helper
plist=~/Library/LaunchAgents/$label.plist
root=${0:A:h:h}
domain=gui/$(id -u)

case $1 in
  on)
    mkdir -p ~/Library/LaunchAgents ~/Library/Logs
    # The secret that only your dashboard pages know. Made once, readable only by you.
    if [[ ! -s $root/.helper-token ]]; then
      (umask 077; /usr/bin/python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > $root/.helper-token)
    fi
    cat > $plist <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key>
  <array><string>/usr/bin/python3</string><string>-I</string><string>$root/scripts/move_helper.py</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/selfstart-os-move-helper.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/selfstart-os-move-helper.log</string>
</dict>
</plist>
PLIST
    launchctl bootout $domain/$label 2>/dev/null
    launchctl bootstrap $domain $plist || exit 1
    (cd $root && /usr/bin/python3 -I scripts/build_dashboard.py >/dev/null)
    port=$(sed -nE 's/^- Helper port:[[:space:]]*([0-9]{4,5})[[:space:]]*$/\1/p' $root/settings.md 2>/dev/null)
    echo "The move helper is on. Open http://localhost:${port:-8765}/dashboard.html"
    ;;
  off)
    launchctl bootout $domain/$label 2>/dev/null
    rm -f $plist
    (cd $root && /usr/bin/python3 -I scripts/build_dashboard.py >/dev/null)
    echo "The move helper is off. Move buttons copy a prompt for Claude instead."
    ;;
  *)
    echo "Usage: zsh scripts/move-helper.sh on|off"
    ;;
esac
