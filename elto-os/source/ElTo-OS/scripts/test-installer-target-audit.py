#!/usr/bin/env python3
"""Synthetic read-only audit tests. No block devices, users or chroots."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

source = Path(__file__).resolve().parents[1] / 'installer/calamares/vm-install/target-audit.py'
spec = importlib.util.spec_from_file_location('audit', source)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='calamares-root-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name, value in {
            'etc/passwd': 'root:x:0:0:root:/root:/bin/bash\nvmuser:x:1000:1000:Test:/home/vmuser:/bin/bash\n',
            'etc/shadow': 'root:!:1:0:99999:7:::\nvmuser:$y$fixture:1:0:99999:7:::\n',
            'etc/mkinitcpio.conf': 'HOOKS=(base udev block filesystems)\n',
            'etc/mkinitcpio.d/linux.preset': "ALL_kver='/boot/vmlinuz-linux'\ndefault_image='/boot/initramfs-linux.img'\n",
            'boot/vmlinuz-linux': 'synthetic-kernel',
            'boot/initramfs-linux.img': 'synthetic-initramfs',
        }.items():
            self.write(name, value)

    def write(self, name, value):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(value)

    def test_valid_fixture(self):
        self.assertEqual(m.audit(self.root, 'vmuser'), [])

    def test_host_refused(self):
        with self.assertRaises(ValueError):
            m.audit('/', 'vmuser')

    def test_username_refused(self):
        for name in ('elto', 'root', '../etc', 'user;false'):
            with self.assertRaises(ValueError):
                m.audit(self.root, name)

    def test_live_account_refused(self):
        self.write('etc/passwd', (self.root / 'etc/passwd').read_text() + 'elto:x:1001:1001::/home/elto:/bin/bash\n')
        self.assertIn('Live account still present.', m.audit(self.root, 'vmuser'))

    def test_empty_password_refused(self):
        self.write('etc/shadow', 'root:!:1::::::\nvmuser::1::::::\n')
        self.assertTrue(m.audit(self.root, 'vmuser'))

    def test_live_hooks_refused(self):
        self.write('etc/mkinitcpio.conf', 'HOOKS=(base archiso filesystems)\n')
        self.assertTrue(m.audit(self.root, 'vmuser'))

    def test_live_symlink_refused(self):
        p = self.root / 'etc/systemd/system/elto-liveuser.service'
        p.parent.mkdir(parents=True)
        p.symlink_to('/dev/null')
        self.assertTrue(m.audit(self.root, 'vmuser'))
        self.assertTrue(p.is_symlink())

    def test_kernel_escape_refused(self):
        p = self.root / 'boot/vmlinuz-linux'
        p.unlink()
        p.symlink_to('/etc/passwd')
        with self.assertRaises(ValueError):
            m.audit(self.root, 'vmuser')

    def test_missing_initramfs_refused(self):
        (self.root / 'boot/initramfs-linux.img').unlink()
        self.assertTrue(m.audit(self.root, 'vmuser'))


if __name__ == '__main__':
    unittest.main()
