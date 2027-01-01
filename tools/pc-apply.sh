#!/bin/sh
# Bring this PC to the repo's files without reinstalling: the home files, the system files,
# the lights program and the boot menu, then reload Sway (the bar restarts with it).
# The session keeps running, so a terminal (and anything in it) survives.
#   sh tools/pc-apply.sh      as the desktop user, on the installed PC
# A change to the session script, a service or the kernel options shows after a restart.
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
# yours stay: the git name and email, the pictures in ~/Pictures, and what you chose inside
# LocalSend, Thunar, LibreOffice and Transmission (its torrents too)
name=$(git config --global user.name || true)
email=$(git config --global user.email || true)
keep=$(mktemp -d)
own=".local/share/org.localsend.localsend_app .config/xfce4/xfconf .config/libreoffice .config/transmission"
(cd ~ && for d in $own; do [ ! -d "$d" ] || cp -a --parents "$d" "$keep"; done)
# the rail's files go over the rail's: the Taskbar's step aside meanwhile
taskbar=; [ ! -d ~/.local/state/look-rail ] || { taskbar=yes; ~/.local/bin/look rail; }
(cd "$here"/home && git ls-files -z -co --exclude-standard) | (cd "$here"/home && xargs -0 cp -a --parents -t ~)
cp -a "$keep"/.[!.]* ~/
rm -r "$keep"
[ -z "$name" ] || git config --global user.name "$name"
[ -z "$email" ] || git config --global user.email "$email"
~/.local/bin/render-levels
~/.local/bin/icons
~/.local/bin/pixel-fonts
fc-cache
[ -z "$taskbar" ] || ~/.local/bin/look taskbar
# the same steps as install/setup.sh, for the files that already exist
sudo sh -eu -c '
# the lights restart only when their program or service changed: a restart flashes them
lights=$(cat /usr/local/bin/lights /etc/sv/lights/* 2>/dev/null | md5sum)
cp -dR --preserve=mode,timestamps "$1/rootfs/." /
chmod 440 /etc/sudoers.d/20-power
visudo -cq
dconf update
make -s -C "$1/src/lights" install PREFIX=/usr/local
make -s -C "$1/src/lights" clean
[ "$(cat /usr/local/bin/lights /etc/sv/lights/* 2>/dev/null | md5sum)" = "$lights" ] || sv restart lights >/dev/null
grub-mkconfig -o /boot/grub/grub.cfg 2>/dev/null
/etc/kernel.d/post-install/60-quiet-boot
' sh "$here"
if [ -n "${SWAYSOCK:-}" ]; then
    swaymsg -q reload
    swaymsg -q 'exec ~/.local/bin/session'
else
    labwc --reconfigure
    setsid -f ~/.local/bin/session
fi
echo applied
