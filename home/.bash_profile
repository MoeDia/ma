# login shell: on tty1, start the desktop; elsewhere, a normal shell
export PATH="$HOME/.local/bin:$PATH"
# shellcheck source=/dev/null
[ -f ~/.bashrc ] && . ~/.bashrc
export XDG_CURRENT_DESKTOP=sway XDG_SESSION_TYPE=wayland
# every GTK app dark, however it is started (directly, or by the session bus)
export GTK_THEME=Adwaita:dark
# and Qt apps (Syncplay) in the colours and font of the GTK ones
export QT_QPA_PLATFORMTHEME=gtk3
# games: keep up to 12 GB of compiled shaders (Mesa's default is 1 GB), so big games recompile less
export MESA_SHADER_CACHE_MAX_SIZE=12G
if [ -z "${WAYLAND_DISPLAY:-}" ] && [ "$(tty)" = /dev/tty1 ]; then
    state=${XDG_STATE_HOME:-$HOME/.local/state}
    mkdir -p "$state"
    # the session bus, PipeWire and mpd run as turnstile user services (~/.config/service)
    # the desktop chosen in the power menu: the rail (Sway) unless it says taskbar (labwc)
    if [ "$(cat "$state/desktop" 2>/dev/null)" = taskbar ]; then
        # until it is up, the next login is the rail's: a desktop that cannot start is never tried twice
        # (the session script writes taskbar back once the lock screen stands)
        echo rail > "$state/desktop"
        look taskbar
        XDG_CURRENT_DESKTOP=labwc GTK_THEME=Adwaita labwc >"$state/labwc.log" 2>&1
        exit
    fi
    look rail
    exec sway >"$state/sway.log" 2>&1
fi
