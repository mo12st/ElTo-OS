# Zen packaging research, 2026-11-24

Status: researched only, not shipped or VM-verified. Firefox remains in the current ISO until the Zen integration passes.

Official documentation lists Flathub and direct tarball/AppImage distributions. Do not run remote install scripts or auto-install from AUR.

## Inspected release

Version: 1.24.3b
Asset: zen.linux-x86_64.tar.xz
Size: 114438524 bytes
SHA256: dde4b4e44002128c2ff3efc56074e671c24effe56fd192ab2eee3972541e1a2d
Download: https://github.com/zen-browser/desktop/releases/download/1.24.3b/zen.linux-x86_64.tar.xz

Downloaded bytes match the GitHub release API digest. The extracted application.ini identifies Zen1.24.3b and Firefox160.0.1. No binary execution or browser VM claim is made here. A digest on the same service is an integrity pin, not an independent publisher signature.

## Proposed path

Package the unmodified, pinned upstream tarball as an ElTo-maintained local Arch package, install into /opt/zen, ship a desktop launcher/icon and retain the upstream updater/security behavior. Preserve license notices and the corresponding source link. Build with makepkg as an unprivileged temporary user; never run a downloaded installer as root. Use a local build-only package repository with the reviewed pinned package, not an added live system third-party repository.

Before committing that path: review runtime library requirements against the built ISO, licensing/source availability and update ownership. Verify CLI version, normal launcher, default browser, navigation/security UI and shutdown in a no-disk VM. Keep personal profiles intact. No forced chrome CSS or hidden preference changes. A package installed to a root-owned path must have an explicit update route, not an unsupported promise that in-app updates work.

Official sources:
- https://docs.zen-browser.app/guides/install-linux
- https://github.com/zen-browser/desktop/releases/tag/1.24.3b
- https://api.github.com/repos/zen-browser/desktop/releases/tags/1.24.3b
- https://github.com/zen-browser/desktop/

AUR PKGBUILD fetch met a JS proof-of-work interstitial, so it was not reviewed or used. The official tarball remains the stronger direct lead.
