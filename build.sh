#!/bin/bash
# RevivOS ISO builder
# Usage (as root, on Debian 12 with live-build installed):
#   sudo ./build.sh amd64     # 64-bit ISO (UEFI + BIOS)
#   sudo ./build.sh i386      # 32-bit ISO for really old PCs (BIOS, any i686 CPU)
set -euo pipefail

ARCH="${1:-amd64}"
VERSION="${REVIVOS_VERSION:-$(date +%Y.%m)}"
cd "$(dirname "$0")"

case "$ARCH" in
  amd64) FLAVOUR="amd64"; BOOTLOADERS="grub-efi,syslinux" ;;
  i386)  FLAVOUR="686";   BOOTLOADERS="syslinux" ;;   # non-PAE kernel: runs on Pentium M / early Atom too
  *) echo "Unknown arch: $ARCH (use amd64 or i386)"; exit 1 ;;
esac

echo "==> Building RevivOS $VERSION for $ARCH"
lb clean --purge || true

lb config \
  --mode debian \
  --distribution bookworm \
  --architectures "$ARCH" \
  --linux-flavours "$FLAVOUR" \
  --archive-areas "main contrib non-free non-free-firmware" \
  --firmware-chroot true \
  --firmware-binary false \
  --apt-recommends false \
  --apt-indices false \
  --security true \
  --updates true \
  --debian-installer none \
  --bootloaders "$BOOTLOADERS" \
  --binary-images iso-hybrid \
  --chroot-squashfs-compression-type xz \
  --iso-application "RevivOS" \
  --iso-publisher "RevivOS - https://github.com/Scouted444/revivos" \
  --iso-volume "REVIVOS" \
  --image-name "revivos-${VERSION}" \
  --memtest none \
  --bootappend-live "boot=live components quiet splash username=revivo user-fullname=RevivOS hostname=revivos locales=en_US.UTF-8 keyboard-layouts=us"

echo "$VERSION" > config/includes.chroot/usr/share/revivos/version

# ---- Boot menu branding (copy live-build's templates, then make them RevivOS) ----
TPL=/usr/share/live/build/bootloaders
for bl in syslinux_common isolinux grub-pc; do
  [ -d "$TPL/$bl" ] || continue
  rm -rf "config/bootloaders/$bl"
  mkdir -p config/bootloaders
  cp -rL "$TPL/$bl" "config/bootloaders/$bl"
  echo "Boot template $bl:"; ls config/bootloaders/$bl
  find "config/bootloaders/$bl" -type f \( -name '*.cfg' -o -name '*.cfg.in' -o -name '*.in' \) ! -name '*.svg.in' \
    -exec sed -i 's/Live system/Start RevivOS/g; s/Debian GNU\/Linux/RevivOS/g' {} +
  if [ -f "config/bootloaders/$bl/splash.svg.in" ]; then
    sed -e "s/@REVIVOS_VERSION@/$VERSION/" -e "s/@REVIVOS_ARCH@/$ARCH/" branding/splash.svg > "config/bootloaders/$bl/splash.svg.in"
  fi
done

lb build 2>&1 | tee "build-${ARCH}.log"

ISO=$(ls -1 revivos-*"${ARCH}"*.iso 2>/dev/null | head -n1 || true)
if [ -z "$ISO" ]; then
  echo "!! Build failed - no ISO produced. See build-${ARCH}.log"; exit 1
fi
sha256sum "$ISO" > "$ISO.sha256"
echo "==> Done: $ISO ($(du -h "$ISO" | cut -f1))"
