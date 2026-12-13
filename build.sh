#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
out="$root/dist"
mkdir -p "$out"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
base=dotify-arch-2.4.1
app="$temp/$base"
mkdir -p "$app/src"
cp AppRun dotify-arch.{desktop,svg} README.md "$app/"
cp src/*.{py,js} "$app/src/"
ln -s dotify-arch.svg "$app/.DirIcon"
tar --sort=name --owner=0 --group=0 -czf "$out/$base.tar.gz" -C "$temp" "$base"
cp PKGBUILD "$out/$base.tar.gz" "$temp/"
(
    cd "$temp"
    makepkg --noconfirm
    cp ./*.pkg.tar.zst "$out/"
)
ARCH=x86_64 "${APPIMAGETOOL:-appimagetool}" --runtime-file "${APPIMAGE_RUNTIME:?Set APPIMAGE_RUNTIME to the absolute path of runtime-x86_64}" "$app" "$out/$base-x86_64.AppImage"
cd "$out"
sha256sum "$base.tar.gz" "$base-x86_64.AppImage" "$base-1-x86_64.pkg.tar.zst" > SHA256SUMS
