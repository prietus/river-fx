# Based on the river package of Fedora.

%global zig_pixman_ver 0.3.0
%global zig_wayland_ver 0.7.0
%global zig_wlroots_ver 0.20.3
%global zig_xkbcommon_ver 0.5.0

# The version of river this one is.
%global river_ver 0.5.2

# llvm needs to be explicitly enabled because Zig's own ELF2 linker doesn't
# support build-id's yet. The version string is what `river -version`
# prints: rivermonad-setup reads it to know this is river-fx.
%global zig_build_options %{shrink:
    -Dpie
    -Dxwayland
    -Dllvm
    -Dversion-string=%{version}
}

Name:           river-fx
Version:        0.5.2.fx5
Release:        1%{?dist}
Summary:        The river Wayland compositor drawn with SceneFX

License:        GPL-3.0-only AND 0BSD AND CC-BY-SA-4.0 AND HPND-sell-variant AND MIT
URL:            https://github.com/prietus/river-fx
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source4:        https://codeberg.org/ifreund/zig-pixman/archive/v%{zig_pixman_ver}.tar.gz#/zig-pixman-%{zig_pixman_ver}.tar.gz
Source5:        https://codeberg.org/ifreund/zig-wayland/archive/v%{zig_wayland_ver}.tar.gz#/zig-wayland-%{zig_wayland_ver}.tar.gz
Source6:        https://codeberg.org/ifreund/zig-wlroots/archive/v%{zig_wlroots_ver}.tar.gz#/zig-wlroots-%{zig_wlroots_ver}.tar.gz
Source7:        https://codeberg.org/ifreund/zig-xkbcommon/archive/v%{zig_xkbcommon_ver}.tar.gz#/zig-xkbcommon-%{zig_xkbcommon_ver}.tar.gz

ExclusiveArch:  %{zig_arches}

BuildRequires:  gcc
BuildRequires:  pkg-config
BuildRequires:  scdoc
BuildRequires:  (zig >= 0.17.1 with zig < 0.18)
BuildRequires:  zig-rpm-macros

BuildRequires:  pkgconfig(libevdev)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(scenefx-0.5)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wlroots-0.20)
BuildRequires:  pkgconfig(xkbcommon) >= 1.12.0

Provides:       bundled(zig-pixman) = %{zig_pixman_ver}
Provides:       bundled(zig-wayland) = %{zig_wayland_ver}
Provides:       bundled(zig-wlroots) = %{zig_wlroots_ver}
Provides:       bundled(zig-xkbcommon) = %{zig_xkbcommon_ver}

# It is river, with one more protocol: it installs the same files.
Provides:       river = %{river_ver}
Conflicts:      river

Recommends:     mesa-dri-drivers
Recommends:     polkit
Recommends:     xorg-x11-server-Xwayland

%description
river-fx is river, the non-monolithic Wayland compositor, drawn with
SceneFX instead of the scene graph of wlroots. It adds the river-fx-v1
protocol, with which a window manager (rivermonad) gives windows and layer
surfaces opacity, rounded corners, blur, shadows and fades. A window
manager that does not use the protocol sees plain river.


%prep
%setup -q -a 4 -a 5 -a 6 -a 7

%zig_fetch zig-pixman
%zig_fetch zig-wayland
%zig_fetch zig-wlroots
%zig_fetch zig-xkbcommon


%build
%zig_build


%install
%zig_install
install -D -m644 -pv contrib/river.desktop %{buildroot}%{_datadir}/wayland-sessions/river.desktop
# The protocol files are those of river: Fedora's river-protocols-devel has them.
rm -rf %{buildroot}%{_datadir}/pkgconfig/river-protocols.pc %{buildroot}%{_datadir}/river-protocols


%check
%zig_test


%files
%license LICENSES/0BSD.txt
%license LICENSES/CC-BY-SA-4.0.txt
%license LICENSES/GPL-3.0-only.txt
%license LICENSES/MIT.txt
%doc README.md
%{_bindir}/river
%{_mandir}/man1/river.1*
%{_datadir}/wayland-sessions/river.desktop


%changelog
* Fri Dec 04 2026 Carlos Prieto Ortiz <prietus@live.com> - 0.5.2.fx5-1
- First Fedora package
