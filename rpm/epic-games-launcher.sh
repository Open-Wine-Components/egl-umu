#!/bin/bash
# Starts the Epic Games Launcher with the umu hook watching its Proton
# runtimes, so Windows games run through umu-run with the chosen UMU-Proton.
# The hook also installs the bundled umu-launcher zipapp for this user.
#
# The launcher's own self-updater is turned off (it cannot update an RPM
# install anyway). Instead egl-update checks https://launcher.epicgames.com/
# in the background (at most every 6 hours) and keeps a per-user copy of a
# newer release in ~/.local/share/epicgameslauncher/egl/; that copy is run
# instead of /usr/bin/egl-bin while it is newer than the package.
#
#   EGL_UPDATE_DISABLE=1   no update check, and always run /usr/bin/egl-bin
#
# argv[0] stays EpicGamesLauncher so the window class matches the desktop
# entry.
export EGL_DISABLE_SELF_UPDATE=1

lib=/usr/libexec/epic-games-launcher
bin=/usr/bin/egl-bin

if [ -z "$EGL_UPDATE_DISABLE" ]; then
    data=${XDG_DATA_HOME:-$HOME/.local/share}/epicgameslauncher/egl
    pkgver=$(cat /usr/share/epic-games-launcher/version 2>/dev/null)
    if usrver=$(readlink "$data/current" 2>/dev/null) &&
       [ -x "$data/$usrver/usr/bin/EpicGamesLauncher" ]; then
        a=${usrver%%+*} b=${pkgver%%+*}
        if [ "$a" != "$b" ] && [ "$(printf '%s\n%s\n' "$a" "$b" | sort -V | tail -n1)" = "$a" ]; then
            bin=$data/$usrver/usr/bin/EpicGamesLauncher
        fi
    fi
    setsid "$lib/egl-update" </dev/null >/dev/null 2>&1 &
fi

"$lib/umu-proton-hook" --watch $$ </dev/null >/dev/null 2>&1 &
exec -a EpicGamesLauncher "$bin" "$@"
