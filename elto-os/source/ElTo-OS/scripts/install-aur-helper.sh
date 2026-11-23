#!/usr/bin/env bash
# Install an AUR helper (paru) for the user, from the AUR, AFTER
# installation. Interactive and explicit: AUR content is user territory.
# Run as the normal user, not root.
set -euo pipefail
(( EUID != 0 )) || { echo 'Run as your normal user, not root.' >&2; exit 1; }
command -v git >/dev/null || { echo 'git missing' >&2; exit 1; }
sudo pacman -S --needed --noconfirm base-devel
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone --depth 1 https://aur.archlinux.org/paru-bin.git "$tmp/paru-bin"
(cd "$tmp/paru-bin" && makepkg -si --noconfirm)
echo 'paru installed. Remember: AUR packages are user-built; read PKGBUILDs.'
