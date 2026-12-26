#!/usr/bin/env python3
"""Availability guard tests. No settings or tools are launched."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

path = Path(__file__).resolve().parents[1] / 'elto-control-center/src/elto_control_center.py'
spec = importlib.util.spec_from_file_location('control', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Tests(unittest.TestCase):
    @patch.object(m.shutil, 'which', return_value='/bin/tool')
    def test_kcm_needs_exact_verified_module(self, _):
        self.assertFalse(m.available(['systemsettings', 'kcm_colors']))
        self.assertFalse(m.available(['systemsettings', 'kcm_colors'], {'kcm_icons'}))
        self.assertTrue(m.available(['systemsettings', 'kcm_colors'], {'kcm_colors'}))

    @patch.object(m.shutil, 'which', return_value=None)
    def test_missing_executable(self, _):
        self.assertFalse(m.available(['systemsettings', 'kcm_colors'], {'kcm_colors'}))

    def test_python_target_must_exist(self):
        self.assertFalse(m.available([sys.executable, '/nonexistent/elto.py']))
        self.assertTrue(m.available([sys.executable, str(path)]))

    @patch.object(m.shutil, 'which', return_value='/bin/tool')
    @patch.object(m.subprocess, 'run')
    def test_parse_module_list(self, run, _):
        run.return_value = SimpleNamespace(returncode=0, stdout='Available modules:\n kcm_colors   - Colors\nkcm_icons - Icons\nnot a module\n')
        self.assertEqual(m.discover_modules(), {'kcm_colors', 'kcm_icons'})

    @patch.object(m.shutil, 'which', return_value='/bin/tool')
    @patch.object(m.subprocess, 'run', side_effect=OSError)
    def test_failure_does_not_assume_modules(self, *_):
        self.assertIsNone(m.discover_modules())

if __name__ == '__main__':
    unittest.main()
