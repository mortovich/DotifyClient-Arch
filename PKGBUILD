pkgname=dotify-arch
pkgver=2.4.1
pkgrel=1
pkgdesc='Community launcher and local patches for Dotify 2.4.1'
arch=(x86_64)
url='https://github.com/mortovich/DotifyClient-Arch'
license=('LicenseRef-Proprietary')
depends=(python curl libarchive brotli wmctrl xdotool webkit2gtk-4.1 gtk3 libsoup3
         libayatana-appindicator gst-plugins-base gst-plugins-good gst-plugins-bad
         gst-plugins-ugly gst-libav)
optdepends=('xorg-xwayland: X11 window placement under Wayland')
options=('!strip' '!debug')
source=("dotify-arch-$pkgver.tar.gz")
sha256sums=('SKIP')

package() {
    cd "dotify-arch-$pkgver"
    install -Dm755 AppRun "$pkgdir/usr/lib/dotify-arch/AppRun"
    install -Dm644 -t "$pkgdir/usr/lib/dotify-arch/src" src/*
    install -Dm644 dotify-arch.desktop "$pkgdir/usr/share/applications/dotify-arch.desktop"
    install -Dm644 dotify-arch.svg "$pkgdir/usr/share/icons/hicolor/scalable/apps/dotify-arch.svg"
    install -d "$pkgdir/usr/bin"
    ln -s ../lib/dotify-arch/AppRun "$pkgdir/usr/bin/dotify-arch"
}
