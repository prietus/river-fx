# Based on the river package of Fedora.

# river-fx needs zig 0.17.1, which only Fedora rawhide has (Fedora 44 and
# 45 have 0.16): it is built with the compiler of ziglang.org, a build
# tool that is not installed.
%global zig_ver 0.17.1

# The packages of build.zig.zon, by the name zig looks them up with.
%global zig_pixman_ver 0.3.0
%global zig_wayland_ver 0.7.0
%global zig_wlroots_ver 0.20.3
%global zig_xkbcommon_ver 0.5.0
%global zig_pixman pixman-0.3.0-LClMnz2VAAAs7QSCGwLimV5VUYx0JFnX5xWU6HwtMuDX
%global zig_wayland wayland-0.7.0-lQa1kuP8AQD5dW7_o-VKLVD_QbqXe7Zob78r2su7Pyex
%global zig_wlroots wlroots-0.20.3-jmOlcsh0BACce9rpfvzUI4V3AalGg9GE0QQkvRFoHo1c
%global zig_xkbcommon xkbcommon-0.5.0-VDqIe8y3AgDU-cGL02xZplwABH3WbpTimrrgbgTgD_3g

# The version of river this one is.
%global river_ver 0.5.2

# The version string is what `river -version` prints: rivermonad-setup
# reads it to know this is river-fx.
%global zig_flags %{shrink:
    --summary all
    --prefix %{_prefix}
    --search-prefix %{_prefix}
    --system %{_builddir}/%{name}-%{version}/zig-packages
    --build-id=sha1
    -Dcpu=baseline
    -Dpie
    -Doptimize=ReleaseSafe
    -Dxwayland
    -Dman-pages
    -Dversion-string=%{version}
}
%global zig %{_builddir}/%{name}-%{version}/zig-%{_arch}-linux-%{zig_ver}/zig

# zig writes its own debug information; rpm's tools do not always read it.
%global debug_package %{nil}

Name:           river-fx
Version:        0.5.2.fx8
Release:        1%{?dist}
Summary:        The river Wayland compositor drawn with SceneFX

License:        GPL-3.0-only AND 0BSD AND CC-BY-SA-4.0 AND HPND-sell-variant AND MIT
URL:            https://github.com/prietus/river-fx
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source4:        https://codeberg.org/ifreund/zig-pixman/archive/v%{zig_pixman_ver}.tar.gz#/zig-pixman-%{zig_pixman_ver}.tar.gz
Source5:        https://codeberg.org/ifreund/zig-wayland/archive/v%{zig_wayland_ver}.tar.gz#/zig-wayland-%{zig_wayland_ver}.tar.gz
Source6:        https://codeberg.org/ifreund/zig-wlroots/archive/v%{zig_wlroots_ver}.tar.gz#/zig-wlroots-%{zig_wlroots_ver}.tar.gz
Source7:        https://codeberg.org/ifreund/zig-xkbcommon/archive/v%{zig_xkbcommon_ver}.tar.gz#/zig-xkbcommon-%{zig_xkbcommon_ver}.tar.gz
Source10:       https://ziglang.org/download/%{zig_ver}/zig-x86_64-linux-%{zig_ver}.tar.xz
Source11:       https://ziglang.org/download/%{zig_ver}/zig-aarch64-linux-%{zig_ver}.tar.xz

ExclusiveArch:  x86_64 aarch64

BuildRequires:  chrpath
BuildRequires:  gcc
BuildRequires:  pkg-config
BuildRequires:  scdoc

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
%setup -q
%ifarch x86_64
tar -xf %{SOURCE10}
%else
tar -xf %{SOURCE11}
%endif
# The packages of build.zig.zon, where --system looks for them.
mkdir -p zig-packages/%{zig_pixman} zig-packages/%{zig_wayland} zig-packages/%{zig_wlroots} zig-packages/%{zig_xkbcommon}
tar -xf %{SOURCE4} -C zig-packages/%{zig_pixman} --strip-components=1
tar -xf %{SOURCE5} -C zig-packages/%{zig_wayland} --strip-components=1
tar -xf %{SOURCE6} -C zig-packages/%{zig_wlroots} --strip-components=1
tar -xf %{SOURCE7} -C zig-packages/%{zig_xkbcommon} --strip-components=1
# translate-c does not find the libraries of the headers it includes (the
# patch of Arch's river, with Fedora's library directory).
sed -i 's|^\( *\)translate_c.linkSystemLibrary("libinput", .{});|&\n\1translate_c.addCFlags(\&[_][]const u8{"-L", "%{_libdir}"});|' build.zig
grep -q 'translate_c.addCFlags' build.zig


%build
export ZIG_GLOBAL_CACHE_DIR=$PWD/zig-cache
DESTDIR=$PWD/out %{zig} build %{zig_flags}


%install
cp -a out/. %{buildroot}/
# --search-prefix leaves a run path to the system's libraries, where the
# loader looks anyway.
chrpath --delete %{buildroot}%{_bindir}/river
install -D -m644 -pv contrib/river.desktop %{buildroot}%{_datadir}/wayland-sessions/river.desktop
# The protocol files are those of river: Fedora's river-protocols-devel has them.
rm -rf %{buildroot}%{_datadir}/pkgconfig/river-protocols.pc %{buildroot}%{_datadir}/river-protocols


%check
export ZIG_GLOBAL_CACHE_DIR=$PWD/zig-cache
%{zig} build test %{zig_flags}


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
* Mon Dec 28 2026 Carlos Prieto Ortiz <prietus@live.com> - 0.5.2.fx8-1
- Touchscreens: the coordinates turn with the output (a panel mounted in
  portrait), and a touchscreen that is not mapped belongs to the built-in
  panel
- A touch on a client without wl_touch moves the pointer and clicks
- pointer-warp-v1

* Sun Dec 13 2026 Carlos Prieto Ortiz <prietus@live.com> - 0.5.2.fx7-1
- river no longer aborts when it exits (the listener of the system bell
  was not removed)

* Sat Dec 05 2026 Carlos Prieto Ortiz <prietus@live.com> - 0.5.2.fx6-1
- river-fx-v1 version 7: attention, a window whose client rang the system
  bell (xdg-system-bell-v1, now offered) or asked for it to be activated

* Fri Dec 04 2026 Carlos Prieto Ortiz <prietus@live.com> - 0.5.2.fx5-1
- First Fedora package
