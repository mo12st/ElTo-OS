#!/usr/bin/env python3
"""DRAFT target-only cleanup plan. Dry-run only until integration review passes."""
from pathlib import Path
import sys

LIVE_ONLY = (
    'etc/sddm.conf.d/20-elto-live-autologin.conf',
    'etc/sudoers.d/10-elto-live',
    'etc/xdg/autostart/elto-welcome-live.desktop',
    'etc/mkinitcpio.conf.d/archiso.conf',
    'etc/systemd/system/elto-liveuser.service',
    'etc/systemd/system/multi-user.target.wants/elto-liveuser.service',
    'etc/systemd/system/systemd-firstboot.service',
    'etc/systemd/system/etc-pacman.d-gnupg.mount',
    'etc/systemd/system/pacman-init.service',
    'etc/systemd/system/multi-user.target.wants/pacman-init.service',
    'usr/local/bin/elto-live-setup',
)


def inspect(root):
    root = Path(root).resolve(strict=True)
    if root == Path('/') or not str(root).startswith('/tmp/calamares-root-'):
        raise ValueError('Only a Calamares temporary target root is accepted.')
    if not (root / 'etc/os-release').is_file():
        raise ValueError('Expected unpacked target OS missing.')
    for relative in LIVE_ONLY:
        # Resolve parent, not final symlink: unlinking a target symlink must not
        # follow it to the live system. Never accept a parent symlink escape.
        parent = (root / relative).parent.resolve(strict=False)
        if not parent.is_relative_to(root):
            raise ValueError('Target path escapes temporary root.')
    return [str(root / relative) for relative in LIVE_ONLY]


def main():
    if len(sys.argv) != 2:
        print('Usage: target-cleanup.py /tmp/calamares-root-... (DRY RUN ONLY)')
        return 2
    try:
        paths = inspect(sys.argv[1])
    except (OSError, ValueError) as error:
        print('REFUSED: ' + str(error), file=sys.stderr)
        return 1
    print('DRAFT ONLY: would remove these target-only paths, no files changed:')
    print('\n'.join(paths))
    print('BLOCKED: account deletion, machine identity, initramfs and kernel checks remain.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
