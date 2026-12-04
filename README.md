<p align="center"><img src="config/includes.chroot/usr/share/revivos/logo.png" width="120"></p>

<h1 align="center">RevivOS</h1>
<p align="center"><b>A fast, friendly Linux that brings old computers back to life.</b><br>
Built on Debian 12 · 64-bit <i>and</i> 32-bit · boots from USB · installs in minutes</p>

<p align="center"><img src="docs/screenshot.jpg" width="720"></p>

---

## What it is

RevivOS is a lightweight desktop operating system made for the laptops and PCs that
Windows left behind. It runs comfortably on **1 GB of RAM** (it boots on 512 MB) and on CPUs as old
as a **Pentium 4 / Pentium M**.

| | |
|---|---|
| **Base** | Debian 12 "bookworm": stable, with security updates until 2028 |
| **Desktop** | Openbox + tint2 panel + jgmenu start menu. Three themes: the default, a flat **Classic** look (Windows 2000-style), and a glossy **Aero** look (Windows 7-style glass). No heavy desktop environment |
| **Apps** | Firefox, file manager, text editor, AbiWord, Gnumeric, PDF viewer, image viewer, mpv, calculator, screenshots, Synaptic, GParted |
| **Revive Center** | Welcome screen, PC info (incl. battery health), Speed Boost tweaks, themes and wallpapers, and a one-click **App Shelf** |
| **Made for old hardware** | zram compressed swap, earlyoom (stops freezes), compositor off by default, trimmed services, lots of Wi-Fi/GPU firmware included |
| **Installer** | Calamares graphical installer that works **without internet** |

### Which ISO?

| File | For |
|---|---|
| `revivos-*-amd64.hybrid.iso` | Most computers from ~2007 on (Core 2, Athlon 64 and newer). BIOS **and** UEFI |
| `revivos-*-i386.hybrid.iso` | 32-bit-only machines: Pentium 4/M, Athlon XP, early Atom netbooks. Classic BIOS |

Not sure? Try the amd64 one first. If it says the CPU isn't supported, use i386.

## Getting it running

1. Download an ISO from **[Releases](../../releases/latest)**: `revivos-amd64.iso` or `revivos-i386.iso`.
2. Write it to a USB stick (2 GB+) with [balenaEtcher](https://etcher.balena.io/), or [Rufus](https://rufus.ie/) in **DD image** mode.
3. Plug it into the old computer and pick the USB stick from the boot menu
   (usually **F12**, **F9**, **F10** or **Esc** right after power-on).
4. RevivOS starts straight to the desktop. Nothing on the computer is changed yet.
5. Double-click **Install RevivOS** on the desktop to put it on the hard drive.

> **Live session password:** `live` (you'll rarely need it).
> **UEFI machines:** if it won't boot, turn off *Secure Boot* in the firmware settings.

## Keyboard shortcuts

| Keys | Does |
|---|---|
| Super (Windows key) | Start menu (just start typing to search) |
| Super + E / W / T | Files / Web / Terminal |
| Super + R | Revive Center |
| Super + ← / → / ↑ | Snap left / right / maximize |
| Ctrl + Shift + Esc | Task manager |
| Print Screen | Screenshot |

## Building it yourself

Every push to `main` builds both ISOs on GitHub Actions (about 30–45 min).
When both ISOs pass the automatic boot test, they are published to the **latest** release.

To build locally on a Debian 12 machine:

```bash
sudo apt install live-build
sudo ./build.sh amd64     # or: sudo ./build.sh i386
```

### Project layout

```
build.sh                              # live-build configuration + build
config/package-lists/                 # what goes into the system
config/hooks/normal/                  # setup scripts run inside the image
config/includes.chroot/               # files copied straight into the OS
  etc/skel/.config/                   #   default desktop config (openbox, tint2, jgmenu...)
  usr/local/bin/revive-center         #   Revive Center app (Python + GTK3)
  usr/local/sbin/revive-helper        #   admin actions used by Revive Center
  usr/share/themes/RevivOS*/          #   window themes (default, Classic, Aero)
  usr/share/backgrounds/revivos/      #   wallpapers
tools/make_art.py                     # regenerates the wallpapers
```

## Credits

RevivOS is built from Debian and many free-software projects (Openbox, tint2, jgmenu, PCManFM,
Calamares, Arc theme, Papirus icons, and more), each under its own license.
