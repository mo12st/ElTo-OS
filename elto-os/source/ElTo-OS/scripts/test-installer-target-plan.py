#!/usr/bin/env python3
"""Dry-run target path tests. No account, mount, partition or chroot actions."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
path = Path(__file__).resolve().parents[1] / 'installer/calamares/vm-install/target-cleanup.py'
spec = importlib.util.spec_from_file_location('cleanup', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Tests(unittest.TestCase):
    def test_host_refused(self):
        with self.assertRaises(ValueError):
            m.inspect('/')
    def test_wrong_prefix_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                m.inspect(d)
    def test_plan_does_not_delete(self):
        with tempfile.TemporaryDirectory(prefix='calamares-root-') as d:
            root = Path(d)
            (root/'etc/sddm.conf.d').mkdir(parents=True)
            (root/'etc/os-release').write_text('ID=elto\n')
            file = root/'etc/sddm.conf.d/20-elto-live-autologin.conf'
            file.write_text('fixture')
            paths = m.inspect(d)
            self.assertIn(str(file), paths)
            self.assertEqual(file.read_text(), 'fixture')
    def test_symlink_parent_escape_refused(self):
        with tempfile.TemporaryDirectory(prefix='calamares-root-') as d:
            root = Path(d)
            (root/'etc').mkdir()
            (root/'etc/os-release').write_text('ID=elto\n')
            (root/'etc/sddm.conf.d').symlink_to('/etc')
            with self.assertRaises(ValueError):
                m.inspect(d)
    def test_leaf_symlink_not_followed(self):
        with tempfile.TemporaryDirectory(prefix='calamares-root-') as d:
            root = Path(d)
            (root/'etc/systemd/system').mkdir(parents=True)
            (root/'etc/os-release').write_text('ID=elto\n')
            leaf = root/'etc/systemd/system/systemd-firstboot.service'
            leaf.symlink_to('/dev/null')
            self.assertIn(str(leaf), m.inspect(d))
            self.assertTrue(leaf.is_symlink())
if __name__ == '__main__':
    unittest.main()
