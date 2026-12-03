# Repackaged from the upstream .deb. The launcher's own files are shipped
# unmodified, except that the binary is installed as /usr/bin/egl-bin so that
# /usr/bin/EpicGamesLauncher (what the desktop entry runs) is the umu wrapper.
%global debug_package %{nil}
%global __os_install_post %{nil}
%global __arch_install_post %{nil}
%global _build_id_links none
%global __strip /bin/true
# Private bundled library: don't advertise it, don't require it via soname
%global __provides_exclude_from ^%{_prefix}/lib/epic-games-launcher/.*$
%global __requires_exclude ^libEOSSDK-Linux-Shipping\\.so.*$

# Epic's versioned download location (the launcher.epicgames.com link
# redirects here). The + in the version has to be sent as %2B.
%define vbase %(echo %{version} | cut -d+ -f1)
%define vgit %(echo %{version} | cut -d+ -f2)

# umu-launcher zipapp, used when the system has no /usr/bin/umu-run
%global umuver 1.4.4

# Proton build umu uses unless EGL_PROTON_PIN says otherwise; downloaded from
# its GitHub release into ~/.local/share/Steam/compatibilitytools.d if missing
%global protonpin UMU-Proton-11.0-2e
%global umusha256 eb590691841f7fad3fc3ad8fd5db4ccb87849fe7948e62b28ece7a4ee48cc851

Name:           epic-games-launcher
Version:        0.126.0+gcd2ec5e
Release:        4
Summary:        Epic Games Launcher
# The launcher is proprietary. The bundled umu-launcher zipapp is GPL-3.0-only
# and carries urllib3, six, truststore (MIT) and python-xlib (LGPL-2.1-or-later).
License:        LicenseRef-Proprietary AND GPL-3.0-only AND MIT AND LGPL-2.1-or-later
URL:            https://store.epicgames.com/
ExclusiveArch:  x86_64

Source0:        https://content-download-egs.distro.on.epicgames.com/Builds/EGLv2/%{vbase}%%2B%{vgit}/Linux/EpicGamesLauncher-x86_64.deb
# Runs Windows games through umu-run with the pinned Proton (PROTONPATH,
# EGL_PROTON_PIN or the protonpin default) instead of the launcher's pinned GE-Proton
Source1:        umu-proton-shim
Source2:        umu-proton-hook
Source3:        epic-games-launcher.sh
# Copied to ~/.local/share/epicgameslauncher/zipapp/ for each user and used
# when there is no /usr/bin/umu-run
Source4:        https://github.com/Open-Wine-Components/umu-launcher/releases/download/%{umuver}/umu-launcher-%{umuver}-zipapp.tar
# Finds or downloads the pinned Proton build
Source5:        umu-proton-fetch
# Keeps a per-user copy of a newer launcher release from launcher.epicgames.com
Source6:        egl-update

BuildRequires:  binutils
BuildRequires:  tar
BuildRequires:  gzip
BuildRequires:  xz
BuildRequires:  sed
BuildRequires:  coreutils
BuildRequires:  grep

# Fedora equivalents of the .deb Depends (libwebkit2gtk-4.1-0, libgtk-3-0).
# Soname deps are also auto-generated.
Requires:       webkit2gtk4.1
Requires:       gtk3
Requires:       hicolor-icon-theme
# umu: /usr/bin/umu-run from umu-launcher when installed, else the bundled
# zipapp, which needs only Python
Suggests:       umu-launcher
Requires:       python3 >= 3.10
Provides:       bundled(umu-launcher) = %{umuver}
Requires:       bash
Requires:       coreutils
Requires:       diffutils
Requires:       grep
Requires:       sed
Recommends:     inotify-tools
# downloading the pinned Proton build
Requires:       curl
Requires:       tar
Requires:       gzip
Requires:       gawk
Requires:       /usr/bin/flock
# launcher updates: unpacking and checking the .deb
Requires:       binutils
Requires:       xz
Requires:       /usr/bin/setsid
Requires:       findutils
Recommends:     libnotify

Conflicts:      eglv2
Conflicts:      eg-lv2
Obsoletes:      eglv2 < %{version}-%{release}
Obsoletes:      eg-lv2 < %{version}-%{release}

%description
Download, install, and play games from the Epic Games Store.

Converted from the upstream Debian package
(epic-games-launcher %{version}, amd64).

This build starts the launcher through %{_bindir}/EpicGamesLauncher (also
reachable as epic-games-launcher), a wrapper around %{_bindir}/egl-bin that
makes Windows games run through umu-run (GAMEID=umu-<Epic app_id>, STORE=egs)
with %{protonpin} instead of the launcher's pinned GE-Proton, downloading
it from its GitHub release when it is not installed. Set EGL_PROTON_PIN to
choose a different Proton for umu, or PROTONPATH, which takes precedence
over EGL_PROTON_PIN: a build name (e.g. GE-Proton11-16, with or without
-x86_64) is looked up in umu's and Steam's Proton folders, and anything else
is passed to umu-run as given.

The launcher's own self-updater is disabled (EGL_DISABLE_SELF_UPDATE=1).
Instead, the wrapper checks https://launcher.epicgames.com/ for a newer .deb
at most every 6 hours and unpacks it into
~/.local/share/epicgameslauncher/egl/<version>/, which is then run instead
of %{_bindir}/egl-bin until a newer RPM is installed. EGL_UPDATE_DISABLE=1
turns this off; %{_libexecdir}/epic-games-launcher/egl-update --status,
--force and --remove show, check and undo it.

The launcher is not left to download its own GE-Proton (about 500 MB): a
stub runtime under that name, holding only the umu shim, is put in place
first. %{_libexecdir}/epic-games-launcher/umu-proton-hook --reclaim replaces
runtimes it already downloaded with stubs. EGL_UMU_DISABLE=1 removes the
stubs so that the launcher downloads and uses its real GE-Proton.

umu-run is %{_bindir}/umu-run when it exists. Otherwise it is the bundled
umu-launcher %{umuver} zipapp, which is installed for each user in
~/.local/share/epicgameslauncher/zipapp/.

%prep
%setup -q -c -T
ar x %{SOURCE0}
mkdir payload control
tar -xf data.tar.* -C payload --no-same-owner
tar -xf control.tar.* -C control --no-same-owner
(cd payload && md5sum -c ../control/md5sums)
echo "%{umusha256}  %{SOURCE4}" | sha256sum -c
mkdir zipapp
tar -xf %{SOURCE4} -C zipapp --no-same-owner

%build

%install
mkdir -p %{buildroot}
cp -a payload/usr %{buildroot}/
install -Dpm 0755 %{SOURCE1} %{buildroot}%{_libexecdir}/epic-games-launcher/umu-proton-shim
install -Dpm 0755 %{SOURCE2} %{buildroot}%{_libexecdir}/epic-games-launcher/umu-proton-hook
mv %{buildroot}%{_bindir}/EpicGamesLauncher %{buildroot}%{_bindir}/egl-bin
install -Dpm 0755 %{SOURCE3} %{buildroot}%{_bindir}/EpicGamesLauncher
ln -s EpicGamesLauncher %{buildroot}%{_bindir}/epic-games-launcher
install -Dpm 0755 %{SOURCE5} %{buildroot}%{_libexecdir}/epic-games-launcher/umu-proton-fetch
install -Dpm 0755 %{SOURCE6} %{buildroot}%{_libexecdir}/epic-games-launcher/egl-update
# What egl-update compares newer releases against
install -d %{buildroot}%{_datadir}/epic-games-launcher
sed -n 's/^Version: //p' control/control > %{buildroot}%{_datadir}/epic-games-launcher/version
test "$(cat %{buildroot}%{_datadir}/epic-games-launcher/version)" = %{version}
sed -n 's/^Depends: //p' control/control > %{buildroot}%{_datadir}/epic-games-launcher/deb-depends
# The GE-Proton build the launcher falls back to; umu-proton-hook puts a stub
# runtime of that name in place so the launcher does not download it
grep -aoE -m1 'proton-ge-custom/releases/download/GE-Proton[0-9A-Za-z.-]+/' payload/usr/bin/EpicGamesLauncher \
    | head -n1 | cut -d/ -f4 > %{buildroot}%{_datadir}/epic-games-launcher/proton-runtime-pin
grep -qE '^GE-Proton[0-9]' %{buildroot}%{_datadir}/epic-games-launcher/proton-runtime-pin
sed -i 's/@EGL_DEFAULT_PIN@/%{protonpin}/g' \
    %{buildroot}%{_libexecdir}/epic-games-launcher/umu-proton-shim \
    %{buildroot}%{_libexecdir}/epic-games-launcher/umu-proton-hook
! grep -r '@EGL_DEFAULT_PIN@' %{buildroot}%{_libexecdir}/epic-games-launcher
grep -q '^default_pin=%{protonpin}$' %{buildroot}%{_libexecdir}/epic-games-launcher/umu-proton-shim
install -Dpm 0755 zipapp/umu/umu-run %{buildroot}%{_datadir}/epic-games-launcher/zipapp/umu-run
ln -s umu-run %{buildroot}%{_datadir}/epic-games-launcher/zipapp/umu_run.py
# The upstream entry already runs EpicGamesLauncher, which is now the wrapper.
grep -q '^Exec=EpicGamesLauncher %u$' %{buildroot}%{_datadir}/applications/epic-games-launcher.desktop

%files
%{_bindir}/egl-bin
%{_bindir}/EpicGamesLauncher
%{_bindir}/epic-games-launcher
%dir %{_libexecdir}/epic-games-launcher
%{_libexecdir}/epic-games-launcher/umu-proton-shim
%{_libexecdir}/epic-games-launcher/umu-proton-hook
%{_libexecdir}/epic-games-launcher/umu-proton-fetch
%{_libexecdir}/epic-games-launcher/egl-update
%dir %{_datadir}/epic-games-launcher
%{_datadir}/epic-games-launcher/version
%{_datadir}/epic-games-launcher/deb-depends
%{_datadir}/epic-games-launcher/proton-runtime-pin
%dir %{_datadir}/epic-games-launcher/zipapp
%{_datadir}/epic-games-launcher/zipapp/umu-run
%{_datadir}/epic-games-launcher/zipapp/umu_run.py
%dir %{_prefix}/lib/epic-games-launcher
%{_prefix}/lib/epic-games-launcher/libEOSSDK-Linux-Shipping.so
%dir %{_prefix}/lib/epic-games-launcher/resources
%{_prefix}/lib/epic-games-launcher/resources/ThirdPartyNotices.txt
%{_datadir}/applications/epic-games-launcher.desktop
%{_datadir}/icons/hicolor/32x32/apps/EpicGamesLauncher.png
%{_datadir}/icons/hicolor/128x128/apps/EpicGamesLauncher.png
%{_datadir}/icons/hicolor/256x256/apps/EpicGamesLauncher.png
%dir %{_datadir}/doc/epic-games-launcher
%doc %{_datadir}/doc/epic-games-launcher/README.Debian

%changelog
* Thu Dec 03 2026 Local repackage <nobody@localhost> - 0.126.0+gcd2ec5e-4
- A PROTONPATH build name (GE-Proton11-16 or GE-Proton11-16-x86_64, the
  suffix is optional) is looked up in umu's compatibilitytools.d, Steam's
  compatibilitytools.d and steamapps/common (native and Flatpak Steam) and
  /usr/share/steam/compatibilitytools.d; umu gets the path of the build
  found. Keywords, paths and names not found are passed on as given.
- EGL_PROTON_PIN uses the same lookup before downloading
- The shim and the fetcher follow UMU_FOLDERS_PATH, like umu does
- The hook reads the launcher binary's built-in pin once instead of on
  every poll

* Wed Dec 02 2026 Local repackage <nobody@localhost> - 0.126.0+gcd2ec5e-3
- Put a stub runtime (just the umu shim) in place of the GE-Proton build the
  launcher wants (its pin from Epic, its built-in pin, or a GE-Proton
  EGL_PROTON_PIN), so the launcher no longer downloads GE-Proton10-34
- umu-proton-hook --reclaim replaces downloaded runtimes with stubs
- EGL_UMU_DISABLE=1 removes the stubs so the launcher gets its real GE-Proton
- In a stub runtime the shim always uses umu, and reports clearly when it
  cannot

* Wed Dec 02 2026 Local repackage <nobody@localhost> - 0.126.0+gcd2ec5e-2
- The wrapper sets EGL_DISABLE_SELF_UPDATE=1
- New egl-update: reads the .deb link from launcher.epicgames.com, learns the
  version from its redirect, and keeps a checked per-user copy of a newer
  release in ~/.local/share/epicgameslauncher/egl/, which the wrapper runs
  while it is newer than the package (EGL_UPDATE_DISABLE=1 turns it off)

* Wed Dec 02 2026 Local repackage <nobody@localhost> - 0.126.0+gcd2ec5e-1
- Update to upstream 0.126.0+gcd2ec5e (still pins GE-Proton10-34 and still
  starts games with <runtime>/proton waitforexitandrun, so the umu shim stays)
- Upstream .deb now uses xz-compressed tarballs
- 256x256 icon moved from 256x256@2 to 256x256
- Drop the libayatana-appindicator-gtk3 dependency, as upstream did; the
  launcher does not load it

* Wed Dec 02 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-8
- The launcher binary is now /usr/bin/egl-bin; /usr/bin/EpicGamesLauncher is
  the umu wrapper script, and epic-games-launcher is a symlink to it
- The desktop entry runs EpicGamesLauncher (the wrapper)

* Wed Dec 02 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-7
- PROTONPATH, when set, is passed to umu-run unchanged (umu resolves
  keywords, build names and paths) and takes precedence over EGL_PROTON_PIN
- The launch log records where the Proton choice came from

* Wed Dec 02 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-6
- Default Proton pin is now UMU-Proton-11.0-2e instead of UMU-Latest
- A pinned UMU-Proton or GE-Proton release that is not installed is
  downloaded from its GitHub release (SHA-512 checked, resumable) into
  ~/.local/share/Steam/compatibilitytools.d; the launcher wrapper starts the
  download in the background, and a game launch waits for it if needed
- A pin that is missing and cannot be downloaded falls back to UMU-Latest

* Tue Dec 01 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-5
- Bundle the umu-launcher 1.4.4 zipapp; it is installed for each user in
  ~/.local/share/epicgameslauncher/zipapp/ and used when there is no
  /usr/bin/umu-run (umu-launcher is no longer required)
- EGL_UMU_ZIPAPP=1 uses the zipapp even when /usr/bin/umu-run exists
- The shim refreshes itself and the zipapp from the installed package at each
  game launch, so updates apply however the launcher was started
- EGL_UMU_DISABLE is read from the launcher's environment, like EGL_PROTON_PIN

* Wed Nov 18 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-4
- Read EGL_PROTON_PIN from the launcher's environment; the launcher does not
  pass it on to the games it starts
- Record the last umu launch in ~/.cache/com.epicgames.eglv2/umu-shim.log

* Tue Nov 17 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-3
- Default to the latest UMU-Proton (umu's UMU-Latest)
- EGL_PROTON_PIN selects the Proton umu uses

* Tue Nov 17 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-2
- Run Windows games through umu-run with the latest GE-Proton
  (GAMEID=umu-<Epic app_id>, STORE=egs)
- Add epic-games-launcher wrapper and point the desktop entry at it

* Tue Nov 17 2026 Local repackage <nobody@localhost> - 0.117.0+g19cc56b-1
- Converted from EpicGamesLauncher-x86_64 .deb
