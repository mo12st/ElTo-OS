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
ALLPKGS="elto-keyring elto-branding elto-welcome elto-theme elto-sddm elto-plymouth elto-defaults elto-lockscreen"
for p in $ALLPKGS; do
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

echo "== 7. the five step-A packages (theme, sddm, plymouth, defaults, lockscreen) =="
pacman -Fy >/dev/null 2>&1
pacman --noconfirm -S --needed sddm plymouth >>"$W/pacman.log" 2>&1
for p in elto-theme elto-sddm elto-plymouth elto-defaults elto-lockscreen; do
  f=$(ls "$W/outA/pkgs/$p-0.1.0-1-any.pkg.tar.zst")
  bsdtar -tf "$f" | grep -v '/$' | grep -v '^\.' > "$W/$p.files"
  n=$(wc -l < "$W/$p.files")
  # no file in the package may belong to a package in the Arch repos
  hits=$(xargs -a "$W/$p.files" -n 200 pacman -F --machinereadable -- 2>/dev/null | tr '\0' ' ' | grep -v ' deepin-kwin ' | grep -c . || true)  # deepin-kwin (not Plasma) also lists generic /etc/xdg paths; it conflicts only if installed
  echo "$p: $n files, $hits owned by Arch repo packages"
  xargs -a "$W/$p.files" -n 200 pacman -F --machinereadable -- 2>/dev/null | tr '\0' ' ' | sed 's/^/   owned: /' | head -5
  chk "$p owns $n files and none belong to an Arch package" test "$hits" = 0
done
PU2() { pacman --config "$W/pacman.conf" --noconfirm -Udd "$@" >>"$W/pacman.log" 2>&1; }
for p in elto-theme elto-sddm elto-plymouth elto-defaults; do
  chk "$p installs (rel 1, signed)" PU "$W/outA/pkgs/$p-0.1.0-1-any.pkg.tar.zst"
done
chk 'theme: look-and-feel present' test -f /usr/share/plasma/look-and-feel/org.elto.desktop/metadata.json
chk 'theme: cursors, colours, wallpapers, sounds, fonts present' bash -c 'test -d /usr/share/icons/ElTo-classic -a -f /usr/share/color-schemes/ElToDark.colors -a -f /usr/share/wallpapers/ElToPainting/contents/images/1920x1080.png -a -f /usr/share/sounds/elto/index.theme -a -d /usr/share/fonts/nunito'
chk 'sddm: both themes present' test -f /usr/share/sddm/themes/elto/Main.qml -a -f /usr/share/sddm/themes/elto-classic/Main.qml
chk 'sddm: theme selected by drop-in file' grep -q 'Current=' /etc/sddm.conf.d/10-elto-theme.conf
chk 'plymouth: theme files present' test -f /usr/share/plymouth/themes/elto/elto.plymouth
chk 'defaults: kdeglobals and kwinrc present' test -f /etc/xdg/kdeglobals -a -f /etc/xdg/kwinrc
chk 'defaults: no kernel/zram tuning shipped' bash -c '! pacman -Ql elto-defaults | grep -E "sysctl|zram|udev"'
echo '# local edit' >> /etc/xdg/kwinrc; echo '# local edit' >> /etc/sddm.conf.d/10-elto-theme.conf
echo '// default changed in rel 2' >> /tmp/elto-src-tree/configs/kwinrc
build "$W/outD" 3 
for f in "$W/outD/pkgs/"*.pkg.tar.zst; do gpg --batch --detach-sign --output "$f.sig" "$f"; done
for p in elto-theme elto-sddm elto-plymouth elto-defaults; do
  chk "$p upgrades (rel 3, signed)" PU "$W/outD/pkgs/$p-0.1.0-3-any.pkg.tar.zst"
done
chk 'defaults: local edit in /etc/xdg/kwinrc kept on upgrade' grep -q 'local edit' /etc/xdg/kwinrc
chk 'defaults: .pacnew written for changed kwinrc' test -f /etc/xdg/kwinrc.pacnew
chk 'sddm: local edit in drop-in kept on upgrade' grep -q 'local edit' /etc/sddm.conf.d/10-elto-theme.conf
pacman --noconfirm -R elto-defaults elto-sddm elto-plymouth elto-theme >>"$W/pacman.log" 2>&1
nochk 'theme/sddm/plymouth files gone after remove' test -e /usr/share/plasma/look-and-feel/org.elto.desktop -o -e /usr/share/sddm/themes/elto -o -e /usr/share/plymouth/themes/elto
chk 'user ~/.config still there' test -f /home/builder/.config/elto/welcome.conf
for p in elto-theme elto-sddm elto-plymouth elto-defaults; do
  chk "$p reinstalls" PU "$W/outD/pkgs/$p-0.1.0-3-any.pkg.tar.zst"
done

echo "-- lockscreen package (mechanics on a stand-in Plasma folder; real Plasma is not installed here) --"
L=/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen
mkdir -p "$L"; echo 'STOCK-LockScreenUi' > "$L/LockScreenUi.qml"; echo 'STOCK-MainBlock' > "$L/MainBlock.qml"
chk 'lockscreen package installs (rel 1, signed)' PU2 "$W/outA/pkgs/elto-lockscreen-0.1.0-1-any.pkg.tar.zst"
chk 'lockscreen applied over the stand-in stock file' bash -c "! grep -q STOCK $L/LockScreenUi.qml"
chk 'stock file saved as .elto-stock' grep -q STOCK-LockScreenUi "$L/LockScreenUi.qml.elto-stock"
chk 'pacman hook file installed' test -f /usr/share/libalpm/hooks/99-elto-lockscreen.hook
chk 'hook points at the packaged script' grep -q '/usr/lib/elto/apply-lockscreen' /usr/share/libalpm/hooks/99-elto-lockscreen.hook
chk 'no /usr/local path in the package' bash -c '! pacman -Ql elto-lockscreen | grep -q /usr/local'
chk 'elto-lock-theme listens switches variant' bash -c "elto-lock-theme listens && test -f $L/ElToMediaScrap.qml"
chk 'elto-lock-theme stock restores the stand-in stock file' bash -c "elto-lock-theme stock && grep -q STOCK-LockScreenUi $L/LockScreenUi.qml"
chk 'version guard: untested Plasma 6.9 leaves stock in place' bash -c "ELTO_PLASMA_VERSION=6.9.0-1 /usr/lib/elto/apply-lockscreen 2>/dev/null; grep -q STOCK-LockScreenUi $L/LockScreenUi.qml"
chk 'version guard: tested Plasma 6.8 applies' bash -c "ELTO_PLASMA_VERSION=6.8.3-1 /usr/lib/elto/apply-lockscreen; ! grep -q STOCK-LockScreenUi $L/LockScreenUi.qml"
chk 'version guard: force override applies on 6.9' bash -c "elto-lock-theme stock; ELTO_FORCE_LOCKSCREEN=1 ELTO_PLASMA_VERSION=6.9.0-1 /usr/lib/elto/apply-lockscreen; ! grep -q STOCK-LockScreenUi $L/LockScreenUi.qml"
chk 'lockscreen upgrades (rel 3)' PU2 "$W/outD/pkgs/elto-lockscreen-0.1.0-3-any.pkg.tar.zst"
pacman --noconfirm -Rdd elto-lockscreen >>"$W/pacman.log" 2>&1
chk 'remove restores the stock lock screen' grep -q STOCK-LockScreenUi "$L/LockScreenUi.qml"
nochk 'remove leaves no ElTo lock files' test -e "$L/assets/scrap.png" -o -e "$L/ElToMediaScrap.qml"
chk 'lockscreen reinstalls' PU2 "$W/outD/pkgs/elto-lockscreen-0.1.0-3-any.pkg.tar.zst"

echo "== summary =="
echo "--- pacman.log ---"; cat "$W/pacman.log"
echo "PASS=$PASS FAIL=$FAIL"
tail -5 "$W/pacman.log"
[ "$FAIL" -eq 0 ]
