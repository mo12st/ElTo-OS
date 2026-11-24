#!/usr/bin/env python3
"""Pure input tests, never touches any block device."""
import copy
import importlib.util
from pathlib import Path
import unittest
path = Path(__file__).resolve().parents[1] / 'installer/calamares/vm-install/guard.py'
spec = importlib.util.spec_from_file_location('guard', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Tests(unittest.TestCase):
    def setUp(self):
        self.d = {'name': 'vda', 'type': 'disk', 'serial': m.EXPECTED_SERIAL,
                  'size': 32 * 1024 ** 3, 'ro': False, 'mountpoints': [None]}
    def check(self, disks=None, **kwargs):
        values = dict(cmdline='quiet archisobasedir=elto', vendor='QEMU',
                      product='Standard PC (QEMU + ICH9, 2009)', uefi=True,
                      devices=disks if disks is not None else [self.d], source_exists=True)
        values.update(kwargs)
        return m.validate(**values)
    def test_expected_blank(self):
        self.assertEqual(self.check(), [])
    def test_q35_identity(self):
        self.assertEqual(self.check(product='Standard PC (Q35 + ICH9, 2009)'), [])
    def test_no_or_many_disks(self):
        self.assertTrue(self.check([]))
        self.assertTrue(self.check([self.d, copy.deepcopy(self.d)]))
    def test_bad_serial(self):
        self.d['serial'] = 'PHYSICAL'
        self.assertTrue(self.check())
    def test_bad_node(self):
        self.d['name'] = 'sda'
        self.assertTrue(self.check())
    def test_size(self):
        for size in (0, 1000 * 1024 ** 3):
            self.d['size'] = size
            self.assertTrue(self.check())
    def test_mounted(self):
        self.d['mountpoints'] = ['/data']
        self.assertTrue(self.check())
    def test_partitions_even_if_unmounted(self):
        self.d['children'] = [{'name': 'vda1', 'mountpoints': [None]}]
        self.assertTrue(self.check())
    def test_host_identity(self):
        for values in ({'vendor': 'Dell Inc.'}, {'product': 'physical'},
                       {'cmdline': 'root=/dev/vda1'}, {'uefi': False},
                       {'source_exists': False}):
            self.assertTrue(self.check(**values))
    def test_readonly(self):
        self.d['ro'] = True
        self.assertTrue(self.check())
if __name__ == '__main__':
    unittest.main()
