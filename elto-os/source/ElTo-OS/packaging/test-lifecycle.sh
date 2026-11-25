#!/usr/bin/env bash
# Lifecycle test for elto-keyring, elto-branding, elto-welcome.
# Runs as root inside a DISPOSABLE Arch container (see .github/workflows/packages-lifecycle.yml).
# It makes a THROWAWAY test signing key. That key is NOT the ElTo key, is never committed
# and dies with the container. The real master key is held offline by the owner.
set -uo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
W=/tmp/pkgtest; rm -rf "$W"; mkdir -p "$W"; chmod 755 "$W"
PASS=0; FAIL=0
ok()  { echo "PASS: $*"; PASS=$((PASS+1)); }
bad() { echo "FAIL: $*"; FAIL=$((FAIL+1)); }
chk() { local d=$1; shift; if "$@"; then ok "$d"; else bad "$d"; fi; }
nochk() { local d=$1; shift; if "$@"; then bad "$d"; else ok "$d"; fi; }

echo "== setup =="
pacman-key --init >/dev/null 2>&1; pacman-key --populate archlinux >/dev/null 2>&1
pacman -Syu --noconfirm --needed base-devel python python-pyqt6 fastfetch >/dev/null 2>&1
useradd -m builder 2>/dev/null || true

echo "== throwaway test key =="
export GNUPGHOME=$W/gnupg; mkdir -p "$GNUPGHOME"; chmod 700 "$GNUPGHOME"
gpg --batch --quiet --passphrase '' --quick-generate-key 'ElTo CI TEST KEY (throwaway)' ed25519 sign never 2>&1 | tail -1
FPR=$(gpg --list-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')
KR=$W/keyring; mkdir -p "$KR"
gpg --export "$FPR" > "$KR/elto.gpg"
echo "$FPR:4:" > "$KR/elto-trusted"; : > "$KR/elto-revoked"
chk 'keyring export holds no private key' bash -c "! gpg --list-packets '$KR/elto.gpg' | grep -qi 'secret'"
echo "test key fingerprint: $FPR"

chown -R builder "$W"; cp -r "$ROOT" /tmp/elto-src-tree; chown -R builder /tmp/elto-src-tree
build() { # $1=result dir, $2=pkgrel. Always builds in the SAME path so build paths recorded in the package match.
  rm -rf /tmp/fixedbuild; mkdir -p /tmp/fixedbuild; chown builder /tmp/fixedbuild
  su builder -c "ELTO_KEYRING_DIR=$KR ELTO_PKGREL=$2 /tmp/elto-src-tree/packaging/build.sh /tmp/fixedbuild" >"$W/build-$2-$(basename "$1").log" 2>&1
  mkdir -p "$1"; cp -r /tmp/fixedbuild/pkgs "$1/"
}

echo "== 1. clean build, twice, reproducible =="
build "$W/outA" 1; chk 'build A' test -f "$W/outA/pkgs/elto-welcome-0.1.0-1-any.pkg.tar.zst"
build "$W/outB" 1; chk 'build B' test -f "$W/outB/pkgs/elto-welcome-0.1.0-1-any.pkg.tar.zst"
for p in elto-keyring elto-branding elto-welcome; do
  a=$(sha256sum "$W/outA/pkgs/$p-0.1.0-1-any.pkg.tar.zst" | cut -d' ' -f1)
  b=$(sha256sum "$W/outB/pkgs/$p-0.1.0-1-any.pkg.tar.zst" | cut -d' ' -f1)
  echo "$p A=$a B=$b"
  if [ "$a" = "$b" ]; then ok "$p byte-identical across two clean builds"; else
    bad "$p NOT byte-identical (compare payload below)"
    for n in .MTREE .BUILDINFO; do echo "--- $n A vs B"; diff <(bsdtar -xOf "$W/outA/pkgs/$p-0.1.0-1-any.pkg.tar.zst" $n | gzip -dc 2>/dev/null || bsdtar -xOf "$W/outA/pkgs/$p-0.1.0-1-any.pkg.tar.zst" $n) <(bsdtar -xOf "$W/outB/pkgs/$p-0.1.0-1-any.pkg.tar.zst" $n | gzip -dc 2>/dev/null || bsdtar -xOf "$W/outB/pkgs/$p-0.1.0-1-any.pkg.tar.zst" $n) | head -8; done
    diff <(bsdtar -tvf "$W/outA/pkgs/$p-0.1.0-1-any.pkg.tar.zst" | awk '{$1=$1};1') <(bsdtar -tvf "$W/outB/pkgs/$p-0.1.0-1-any.pkg.tar.zst" | awk '{$1=$1};1') | head -5
  fi
done
P=$W/outA/pkgs
namcheck() { namcap -h >/dev/null 2>&1; }

echo "== 2. signing with the throwaway key =="
for f in "$P"/*.pkg.tar.zst; do gpg --batch --detach-sign --output "$f.sig" "$f"; done
ls "$P"

echo "== 3. pacman enforces signatures =="
cat > "$W/pacman.conf" <<CONF
[options]
RootDir = /
DBPath = /var/lib/pacman/
CacheDir = /var/cache/pacman/pkg/
LogFile = /var/log/pacman.log
GPGDir = /etc/pacman.d/gnupg/
Architecture = auto
SigLevel = Required DatabaseOptional
LocalFileSigLevel = Required
CONF
sed 's/^LocalFileSigLevel.*/LocalFileSigLevel = Optional/' "$W/pacman.conf" > "$W/pacman-boot.conf"
# Bootstrap: the keyring is the FIRST thing installed, so no ElTo key is trusted yet. It is installed
# once from a copy WITHOUT its .sig (the same trust-on-first-install step the ISO build would do).
PB() { mkdir -p "$W/boot"; cp "$1" "$W/boot/"; pacman --config "$W/pacman-boot.conf" --noconfirm -U "$W/boot/$(basename "$1")" >>"$W/pacman.log" 2>&1; }
PU() { pacman --config "$W/pacman.conf" --noconfirm -U "$@" >>"$W/pacman.log" 2>&1; }
nochk 'unsigned keyring is refused (key not trusted yet)' PU "$P/elto-keyring-0.1.0-1-any.pkg.tar.zst"
# bootstrap: the keyring itself is installed once with signature checking relaxed, as Arch does for archlinux-keyring
PB "$P/elto-keyring-0.1.0-1-any.pkg.tar.zst"
chk 'keyring installed (bootstrap)' pacman -Q elto-keyring
chk 'key present in pacman keyring' pacman-key --list-keys "$FPR"
echo "$FPR" > "$W/fpr"
# trust level: populate marks it trusted by the elto-trusted file; sign-locally is not used
chk 'branding installs with valid signature' PU "$P/elto-branding-0.1.0-1-any.pkg.tar.zst"
chk 'welcome installs with valid signature' PU "$P/elto-welcome-0.1.0-1-any.pkg.tar.zst"
cp "$P/elto-welcome-0.1.0-1-any.pkg.tar.zst" "$W/tampered.pkg.tar.zst"; cp "$P/elto-welcome-0.1.0-1-any.pkg.tar.zst.sig" "$W/tampered.pkg.tar.zst.sig"
printf 'x' >> "$W/tampered.pkg.tar.zst"
pacman --noconfirm -Rns elto-welcome >>"$W/pacman.log" 2>&1
nochk 'TAMPERED package is refused' PU "$W/tampered.pkg.tar.zst"
cp "$P/elto-welcome-0.1.0-1-any.pkg.tar.zst" "$W/nosig.pkg.tar.zst"
nochk 'UNSIGNED package is refused' PU "$W/nosig.pkg.tar.zst"
chk 'welcome reinstalls with valid signature' PU "$P/elto-welcome-0.1.0-1-any.pkg.tar.zst"
chk 'welcome files present' test -f /usr/lib/elto/elto-welcome/elto_welcome.py -a -f /usr/share/applications/org.elto.Welcome.desktop
chk 'welcome python compiles' python -m py_compile /usr/lib/elto/elto-welcome/elto_welcome.py
chk 'branding files present' test -f /usr/share/icons/hicolor/256x256/apps/elto.png -a -f /etc/xdg/fastfetch/config.jsonc
chk 'no private key in any installed file' bash -c "! grep -rIl 'PRIVATE KEY' /usr/share/pacman/keyrings /usr/share/elto /etc/xdg/fastfetch 2>/dev/null | grep -q ."

echo "== 4. upgrade keeps user settings =="
mkdir -p /home/builder/.config/elto; echo 'user-setting=keep' > /home/builder/.config/elto/welcome.conf
echo '// local edit' >> /etc/xdg/fastfetch/config.jsonc
# rel 2 ships a changed default config (test copy of the tree only), so pacman must write a .pacnew
echo '// default changed in rel 2' >> /tmp/elto-src-tree/branding/fastfetch/config.jsonc
build "$W/outC" 2; chk 'build rel 2' test -f "$W/outC/pkgs/elto-branding-0.1.0-2-any.pkg.tar.zst"
for f in "$W/outC/pkgs/"*.pkg.tar.zst; do gpg --batch --detach-sign --output "$f.sig" "$f"; done
chk 'upgrade branding' PU "$W/outC/pkgs/elto-branding-0.1.0-2-any.pkg.tar.zst"
chk 'upgrade welcome'  PU "$W/outC/pkgs/elto-welcome-0.1.0-2-any.pkg.tar.zst"
chk 'upgrade keyring'  PU "$W/outC/pkgs/elto-keyring-0.1.0-2-any.pkg.tar.zst"
chk 'version is now 2' bash -c 'pacman -Q elto-welcome | grep -q "0.1.0-2"'
chk 'user ~/.config setting kept' grep -q 'user-setting=keep' /home/builder/.config/elto/welcome.conf
chk 'locally edited /etc file kept' grep -q 'local edit' /etc/xdg/fastfetch/config.jsonc
chk 'new default written as .pacnew' test -f /etc/xdg/fastfetch/config.jsonc.pacnew
chk 'key still trusted after upgrade' pacman-key --list-keys "$FPR"

echo "== 5. remove =="
pacman --noconfirm -R elto-welcome elto-branding >>"$W/pacman.log" 2>&1
nochk 'welcome files gone' test -e /usr/lib/elto/elto-welcome/elto_welcome.py
nochk 'branding icon gone' test -e /usr/share/icons/hicolor/256x256/apps/elto.png
chk 'user ~/.config setting survives removal' test -f /home/builder/.config/elto/welcome.conf
chk 'edited /etc file kept as .pacsave' test -f /etc/xdg/fastfetch/config.jsonc.pacsave
pacman --noconfirm -R elto-keyring >>"$W/pacman.log" 2>&1
nochk 'ElTo key removed with keyring' pacman-key --list-keys "$FPR"

echo "== 6. reinstall =="
chk 'keyring reinstall (bootstrap)' PB "$W/outC/pkgs/elto-keyring-0.1.0-2-any.pkg.tar.zst"
chk 'branding reinstall signed' PU "$W/outC/pkgs/elto-branding-0.1.0-2-any.pkg.tar.zst"
chk 'welcome reinstall signed' PU "$W/outC/pkgs/elto-welcome-0.1.0-2-any.pkg.tar.zst"
chk 'welcome files back' test -f /usr/lib/elto/elto-welcome/elto_welcome.py

echo "== summary =="
echo "--- pacman.log ---"; cat "$W/pacman.log"
echo "PASS=$PASS FAIL=$FAIL"
tail -5 "$W/pacman.log"
[ "$FAIL" -eq 0 ]
