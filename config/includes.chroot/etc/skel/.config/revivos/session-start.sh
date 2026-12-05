#!/bin/sh
# Started by Openbox. Everything is backgrounded so the desktop appears fast.
CONF="$HOME/.config/revivos/settings"
[ -f "$CONF" ] && . "$CONF"

xsetroot -solid "#1b1e2b" &

# Desktop style can be picked from the boot menu (revivos.style=seven|classic) on first login
if [ -z "$STYLE" ]; then
  for w in $(cat /proc/cmdline); do
    case "$w" in revivos.style=*) REVIVE_STYLE_NO_APPLY=1 revive-style "${w#revivos.style=}" >/dev/null; . "$CONF"; openbox --reconfigure;; esac
  done
fi
xsettingsd &
lxpolkit &
numlockx on 2>/dev/null &
xdg-user-dirs-update &

# Desktop (wallpaper + icons) and panel
pcmanfm --desktop --profile default &
tint2 &
for f in "$HOME"/.config/tint2/extra-*.tint2rc; do [ -f "$f" ] && tint2 -c "$f" & done

# Optional compositor (shadows/transparency) - off by default for speed
if [ "${COMPOSITOR:-off}" = "on" ]; then picom --config "$HOME/.config/picom/picom.conf" -b; fi

# Tray apps
sleep 1
nm-applet &
volumeicon &
xfce4-power-manager &
dunst &
light-locker --lock-on-suspend &
blueman-applet 2>/dev/null &

# Live session: put the installer on the desktop
if [ -d /run/live/medium ]; then
  mkdir -p "$HOME/Desktop"
  cp /usr/share/applications/install-revivos.desktop "$HOME/Desktop/" 2>/dev/null
  chmod +x "$HOME/Desktop/install-revivos.desktop" 2>/dev/null
  # pcmanfm asks before running desktop launchers unless they are marked trusted
  gio set "$HOME/Desktop/install-revivos.desktop" metadata::trusted true 2>/dev/null
fi

# Welcome screen on first login
if [ ! -f "$HOME/.config/revivos/welcomed" ]; then
  sleep 2
  revive-center --welcome &
fi
