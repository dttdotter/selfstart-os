#!/bin/zsh
# Turn the automatic dashboard rebuild on or off.
#   zsh scripts/auto-rebuild.sh on
#   zsh scripts/auto-rebuild.sh off
# A macOS background job checks every 20 seconds and only rebuilds when a Markdown file changed.
# If you move or rename this folder, run "on" again from the new location.
label=com.selfstart-os.rebuild
plist=~/Library/LaunchAgents/$label.plist
root=${0:A:h:h}
domain=gui/$(id -u)

case $1 in
  on)
    mkdir -p ~/Library/LaunchAgents ~/Library/Logs
    cat > $plist <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key>
  <array><string>/bin/zsh</string><string>$root/scripts/rebuild-if-changed.sh</string></array>
  <key>StartInterval</key><integer>20</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/selfstart-os-rebuild.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/selfstart-os-rebuild.log</string>
</dict>
</plist>
PLIST
    launchctl bootout $domain/$label 2>/dev/null
    launchctl bootstrap $domain $plist && echo "Auto-rebuild is on for $root"
    ;;
  off)
    launchctl bootout $domain/$label 2>/dev/null
    rm -f $plist
    echo "Auto-rebuild is off"
    ;;
  *)
    echo "Usage: zsh scripts/auto-rebuild.sh on|off"
    ;;
esac
