#!/usr/bin/env python3
"""Read-only installed-target audit draft. Not wired into any execution phase."""
from pathlib import Path
import re
import sys


def audit(root, username):
    root = Path(root)
    if root.is_symlink() or root.parent != Path('/tmp') or not root.name.startswith('calamares-root-'):
        raise ValueError('Only a direct temporary Calamares root is accepted.')
    root = root.resolve(strict=True)
    if not re.fullmatch(r'[a-z_][a-z0-9_-]{0,31}', username) or username in ('root', 'elto'):
        raise ValueError('Invalid installed username.')
    errors = []

    def path(relative):
        p = root / relative
        if not p.resolve(strict=False).is_relative_to(root):
            raise ValueError('Audit path escapes target root.')
        return p

    def text(relative):
        try:
            return path(relative).read_text()
        except FileNotFoundError:
            errors.append('Missing ' + relative)
            return ''

    accounts = [line.split(':') for line in text('etc/passwd').splitlines()]
    shadows = [line.split(':') for line in text('etc/shadow').splitlines()]
    if any(row[0] == 'elto' for row in accounts + shadows):
        errors.append('Live account still present.')
    users = [row for row in accounts if row[0] == username]
    if len(users) != 1 or len(users[0]) != 7 or users[0][2] == '0':
        errors.append('Installed user missing or invalid.')
    secrets = [row[1] for row in shadows if len(row) > 1 and row[0] == username]
    if len(secrets) != 1 or not secrets[0].startswith(('$y$', '$6$', '$2')):
        errors.append('Installed user password hash missing or unsupported.')
    roots = [row[1] for row in shadows if len(row) > 1 and row[0] == 'root']
    if len(roots) != 1 or not roots[0].startswith(('!', '*')):
        errors.append('Root account must be locked in this VM profile.')
    for relative in ('etc/sddm.conf.d/20-elto-live-autologin.conf', 'etc/sudoers.d/10-elto-live',
                     'etc/mkinitcpio.conf.d/archiso.conf', 'etc/systemd/system/elto-liveuser.service',
                     'etc/systemd/system/multi-user.target.wants/elto-liveuser.service',
                     'usr/local/bin/elto-live-setup'):
        p = root / relative
        if p.exists() or p.is_symlink():
            errors.append('Live-only entry remains: ' + relative)
    hooks = text('etc/mkinitcpio.conf')
    if 'archiso' in hooks or not re.search(r'^HOOKS=.*filesystems', hooks, re.M):
        errors.append('Installed initramfs hooks are invalid.')
    preset = text('etc/mkinitcpio.d/linux.preset')
    if '/boot/vmlinuz-linux' not in preset or '/boot/initramfs-linux.img' not in preset:
        errors.append('Kernel preset does not match reviewed boot paths.')
    for relative in ('boot/vmlinuz-linux', 'boot/initramfs-linux.img'):
        p = path(relative)
        if not p.is_file() or p.stat().st_size == 0:
            errors.append('Kernel boot file missing or empty: ' + relative)
    return errors


if __name__ == '__main__':
    try:
        if len(sys.argv) != 3:
            raise ValueError('Usage: target-audit.py /tmp/calamares-root-... username')
        failures = audit(*sys.argv[1:])
    except (OSError, ValueError) as error:
        failures = [str(error)]
    print('\n'.join(failures) if failures else 'Draft target audit passed. A boot test is still required.')
    sys.exit(bool(failures))
