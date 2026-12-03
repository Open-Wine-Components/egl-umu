# egl-umu

Run the Windows games of the native Linux **Epic Games Launcher** through
[umu-launcher](https://github.com/Open-Wine-Components/umu-launcher) and
[UMU-Proton](https://github.com/Open-Wine-Components/umu-proton) instead of
the GE-Proton build the launcher pins.

The launcher starts every Windows game by running
`<runtime>/proton waitforexitandrun game.exe` from its own GE-Proton download.
egl-umu puts itself in place of that `proton` script and hands the launch to
`umu-run`, so games run inside the Steam Linux Runtime with UMU-Proton and get
their umu-protonfixes:

- `GAMEID=umu-<Epic app id>` (the game's Epic namespace, looked up in the
  launcher's install records) and `STORE=egs`
- the game's existing prefix (`compat/compatdata/<game>`) is kept
- the latest UMU-Proton is used, and downloaded (with its SHA-512 checked) if
  it is not installed yet
- `umu-run` is the one installed on the system, or else the umu-launcher
  zipapp, downloaded from its latest release (with its SHA-256 checked)
- the launcher no longer needs to download its GE-Proton (~500 MB, 1.4 GB
  unpacked): a tiny stub runtime with that name is put in place first
- `PROTONPATH` can name a Proton build installed anywhere Steam or umu keep
  them (`GE-Proton11-16`, with or without `-x86_64`); keywords and paths go
  to umu as given

This repository has two ways to set this up:

| You have | Use |
| --- | --- |
| the launcher's `.deb` (Ubuntu, Debian, ...) or its AppImage | the [`egl-umu`](egl-umu) script |
| Fedora or another RPM distribution | the [RPM packaging](rpm/) |

This project is not affiliated with Epic Games. It does not contain or
redistribute the launcher.

## The egl-umu script (.deb or AppImage)

### Requirements

`bash`, `curl`, `python3`, `tar`, `gzip`, GNU coreutils/findutils/sed/grep and
util-linux (`flock`, `setsid`). These are present on practically every desktop
distribution. Optional:

- `inotify-tools`: notices new launcher runtimes immediately
- `notify-send` (`libnotify-bin` on Ubuntu): desktop notifications for
  downloads and problems
- `zenity`, `kdialog`, `yad` or Python's `tkinter`: the file dialog that asks
  where the AppImage is, if it cannot be found
- `umu-launcher` from your distribution; if it is not installed, the zipapp
  is downloaded instead

### Install

```sh
curl -LO https://raw.githubusercontent.com/Open-Wine-Components/egl-umu/main/egl-umu
chmod +x egl-umu
./egl-umu --umu-install
```

For an AppImage you can pass its path, otherwise it is searched for (see
below) or asked for:

```sh
./egl-umu --umu-install ~/Applications/EpicGamesLauncher-x86_64.AppImage
```

`--umu-install`:

- copies the script to `~/.local/share/epicgameslauncher/egl-umu` and links it
  as `~/.local/bin/egl-umu`
- adds an "Epic Games Launcher" menu entry for your user that starts the
  launcher through egl-umu, and makes it the handler for
  `com.epicgames.launcher://` links (sign-in and store links). For the `.deb`
  it has the same name as the system entry, so it replaces it for your user.
- replaces a GE-Proton runtime the launcher already downloaded with a stub
- downloads the umu zipapp (if there is no `umu-run`) and the latest
  UMU-Proton (~500 MB), so the first game starts without waiting

Then start **Epic Games Launcher** from the menu as usual (or run `egl-umu`).
Games you start from the launcher run through umu.

### Finding the launcher

In this order:

1. `EGL_LAUNCHER`, or the path remembered in `~/.config/egl-umu.conf`
2. `/usr/bin/EpicGamesLauncher` (the `.deb`)
3. the newest `EpicGamesLauncher*.AppImage` in your home folder, `~/Downloads`,
   `~/Applications`, `~/AppImages`, `~/Desktop`, `~/.local/bin` or `/opt`
4. otherwise a dialog asks you to select it

The answer is remembered. When the AppImage's own updater renames it, the
search finds the new file.

### Settings

Set these in the environment you start the launcher from, or as `NAME=value`
lines in `~/.config/egl-umu.conf` (the environment wins):

| Setting | Effect |
| --- | --- |
| `PROTONPATH=...` | Proton for umu; takes precedence over everything else. A build name (`GE-Proton11-16` or `GE-Proton11-16-x86_64`, the suffix is optional) is looked up in umu's and Steam's `compatibilitytools.d`, Steam's `steamapps/common` (native and Flatpak Steam) and `/usr/share/steam/compatibilitytools.d`, and umu gets the path of the build found. A umu keyword (`UMU-Latest`, `UMU-Proton`, `GE-Latest`, `GE-Proton`), a path, or a name that is not found is passed to `umu-run` as given. Nothing is downloaded for it beyond what umu itself does. |
| `EGL_PROTON_PIN=...` | A specific `UMU-Proton-*` or `GE-Proton*` release (downloaded if missing), a umu keyword, or an absolute path. |
| `EGL_UMU_ZIPAPP=1` | Use the zipapp even if `umu-run` is installed. |
| `EGL_UMU_DISABLE=1` | Leave games to the launcher's own GE-Proton. The stubs are removed so that it downloads the real one. |
| `EGL_LAUNCHER=PATH` | The launcher binary or AppImage to run. |
| `GAMEID=umu-...` | Force a umu game id. |
| `UMU_FOLDERS_PATH=...` | umu's own setting: where it keeps its runtime and Proton builds (`Steam/compatibilitytools.d` under it). UMU-Proton is downloaded there too. |

Without `PROTONPATH` or `EGL_PROTON_PIN`, the latest UMU-Proton release is
used (checked at most every 6 hours). When it cannot be downloaded, the newest
UMU-Proton already installed is used.

Note: a relative `PROTONPATH` such as `x/proton` is resolved by umu against
the game's folder (the launcher starts games there), not your shell's
folder. Use a build name or an absolute or `~/` path.

### Commands

| Command | |
| --- | --- |
| `egl-umu [launcher arguments]` | start the launcher |
| `egl-umu --umu-install [APPIMAGE]` | install (see above) |
| `egl-umu --umu-status` | show the launcher, umu-run, Proton and runtimes in use |
| `egl-umu --umu-reclaim` | replace GE-Proton runtimes the launcher downloaded with stubs (frees ~1.4 GB each) |
| `egl-umu --umu-uninstall` | restore the launcher's own Proton, remove the stubs, the menu entry and the script (the downloaded umu and Proton builds are kept) |
| `egl-umu --umu-help` | built-in help |

### Files

| Path | |
| --- | --- |
| `~/.config/egl-umu.conf` | settings and the remembered launcher path |
| `~/.local/share/epicgameslauncher/egl-umu` | the installed script |
| `~/.local/share/epicgameslauncher/zipapp/` | the umu-launcher zipapp |
| `~/.local/share/Steam/compatibilitytools.d/` | UMU-Proton builds (shared with umu and Steam) |
| `~/.local/share/com.epicgames.eglv2/compat/runtime/` | the launcher's runtimes; stubs are marked with `.egl-umu-stub`, patched runtimes keep the original as `proton.ge-orig` |
| `~/.cache/com.epicgames.eglv2/umu-shim.log` | what the last game launch did |
| `~/.cache/epicgameslauncher/egl-umu.log` | downloads and problems |

## How it works

1. When the launcher starts through egl-umu, a background watcher stays
   alive with it.
2. The launcher refuses to start a game until its pinned GE-Proton runtime
   (`compat/runtime/GE-Proton10-34` for launcher 0.126) is "installed", then
   offers to download it. egl-umu creates a stub runtime under the names the
   launcher may ask for before it looks:
   - its current pin from Epic (`pin-cache.json`)
   - the pin built into the launcher binary
   - a `GE-Proton*` `EGL_PROTON_PIN`

   The stub holds only the egl-umu script as `proton` and the small metadata
   files.
3. Runtimes the launcher did download get the script as `proton`. The original
   is kept as `proton.ge-orig` and used when umu is disabled or unavailable.
4. At game launch the script, now acting as `proton`, works out `GAMEID`,
   `STORE`, `WINEPREFIX` and `PROTONPATH` and `exec`s `umu-run`. The launcher
   does not pass its environment to games, so settings are also read from
   the launcher's process environment.
5. The zipapp is run as `python3 -S` so a system's `cbor2`/`xxhash` cannot
   make umu 1.4.4 attempt a delta update that the zipapp cannot perform.

The stub approach relies on the launcher treating a runtime folder with a
`proton` entry point as installed, which is how launcher 0.126 behaves. If a
future launcher asks to download Proton anyway, run `egl-umu --umu-status` and
open an issue with the newest log from `~/.local/share/com.epicgames.eglv2/logs/`.

## RPM packaging (Fedora)

[`rpm/`](rpm/) repackages Epic's `.deb` as an RPM with the same umu
integration built in, plus:

- the launcher binary is installed as `/usr/bin/egl-bin`;
  `/usr/bin/EpicGamesLauncher` (and the `epic-games-launcher` symlink) is the
  wrapper the menu entry runs
- the launcher's own self-updater is turned off (it only handles `.deb` and
  AppImage installs). Instead the wrapper checks
  <https://launcher.epicgames.com/> at most every 6 hours, and keeps a checked
  per-user copy of a newer release in `~/.local/share/epicgameslauncher/egl/`
  until a newer RPM is installed. `EGL_UPDATE_DISABLE=1` turns this off;
  `/usr/libexec/epic-games-launcher/egl-update --status|--force|--remove`.
- the default umu Proton is pinned (`%global protonpin`, `UMU-Proton-11.0-2e`)
  rather than "latest"
- the umu-launcher zipapp is bundled, so nothing but Proton is downloaded

Build:

```sh
sudo dnf install rpm-build rpmdevtools
rpmdev-setuptree
cp rpm/* ~/rpmbuild/SOURCES/
spectool -g -R ~/rpmbuild/SOURCES/epic-games-launcher.spec   # the .deb and the umu zipapp
rpmbuild -ba ~/rpmbuild/SOURCES/epic-games-launcher.spec
sudo dnf install ~/rpmbuild/RPMS/x86_64/epic-games-launcher-*.rpm
```

To package a newer launcher, update `Version:` in the spec to the version in
the download URL that <https://launcher.epicgames.com/>'s `.deb` link
redirects to (`.../Builds/EGLv2/<version>/Linux/...`).

The RPM's settings are the same as the script's (`PROTONPATH`,
`EGL_PROTON_PIN`, `EGL_UMU_ZIPAPP`, `EGL_UMU_DISABLE`, `GAMEID`).
`umu-proton-hook --reclaim` replaces downloaded runtimes with stubs.

## License

egl-umu and the RPM packaging files are released under the
[GNU General Public License v3.0](LICENSE).

The Epic Games Launcher is proprietary software by Epic Games and is not part
of this repository. umu-launcher is GPL-3.0 licensed; the RPM bundles its
zipapp unmodified.
