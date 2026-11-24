#!/usr/bin/env python3
"""Welcome preferences test against a temporary HOME, not real settings."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / 'elto-welcome/src/elto_welcome.py'
spec = importlib.util.spec_from_file_location('welcome', source)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Tests(unittest.TestCase):
    def test_launch_default_makes_no_autostart(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, HOME=d):
            self.assertFalse(m.login_enabled())
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_explicit_opt_in_and_out(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, HOME=d):
            m.set_login_enabled(True)
            self.assertTrue(m.login_enabled())
            p = Path(d) / '.config/autostart/elto-welcome.desktop'
            self.assertIn('Hidden=false', p.read_text())
            m.set_login_enabled(False)
            self.assertFalse(m.login_enabled())
            self.assertIn('Hidden=true', p.read_text())

    def test_journal_assets(self):
        assets = m.asset_dir()
        for name in ('tokens.json', 'journal-light.png', 'journal-dark.png', 'fonts/Lora-Regular.ttf', 'fonts/SourceSans3-Regular.ttf', 'fonts/lora-OFL.txt', 'fonts/sourcesans3-OFL.txt'):
            self.assertTrue((assets / name).is_file(), name)


if __name__ == '__main__':
    unittest.main()
