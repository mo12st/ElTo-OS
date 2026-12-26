#!/usr/bin/env python3
"""Palette-state tests. No live Plasma or user configuration needed."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('manager', ROOT/'elto-theme-manager/src/elto_theme_manager.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class PaletteTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ, {'XDG_CONFIG_HOME':self.tmp.name+'/config','XDG_STATE_HOME':self.tmp.name+'/state'})
        self.env.start()
        self.config,self.state=m.paths()
        self.config.parent.mkdir(); self.config.write_text('[General]\nColorScheme=BreezeLight\n')
    def tearDown(self):
        self.env.stop(); self.tmp.cleanup()
    def test_read_current(self):
        self.assertEqual(m.current_scheme(self.config),'BreezeLight')
    def test_xdg_default_without_user_file(self):
        defaults=Path(self.tmp.name)/'defaults';defaults.mkdir()
        (defaults/'kdeglobals').write_text('[General]\nColorScheme=ElToClassic\n')
        self.config.unlink()
        with patch.dict(os.environ, XDG_CONFIG_DIRS=str(defaults)), patch.object(m,'change'):
            self.assertEqual(m.current_scheme(self.config),'ElToClassic')
            m.apply('Dark fallback')
        self.assertEqual(json.loads((self.state/'previous.json').read_text())['scheme'],'ElToClassic')
        self.assertTrue((self.state/'kdeglobals.before').exists())

    def test_missing_current_blocks(self):
        self.config.write_text('')
        with patch.object(m,'change') as change:
            with self.assertRaises(RuntimeError):m.apply('Classic')
            change.assert_not_called()
    def test_missing_tool_blocks(self):
        with patch.object(m.shutil,'which',return_value=None):
            with self.assertRaises(RuntimeError):m.change('ElToClassic')
    def test_backup_preserved_across_apply(self):
        with patch.object(m,'change'):
            m.apply('Classic'); self.config.write_text('[General]\nColorScheme=ElToClassic\n'); m.apply('Dark fallback')
        self.assertEqual(json.loads((self.state/'previous.json').read_text())['scheme'],'BreezeLight')
        self.assertEqual((self.state/'previous.json').stat().st_mode & 0o777,0o600)
    def test_failure_keeps_restore(self):
        with patch.object(m,'change',side_effect=RuntimeError('failed')):
            with self.assertRaises(RuntimeError):m.apply('Classic')
        self.assertTrue((self.state/'previous.json').exists())
    def test_restore_uses_palette_not_whole_config(self):
        with patch.object(m,'change'):m.apply('Classic')
        self.config.write_text('[General]\nColorScheme=ElToClassic\nUnrelated=keep\n')
        with patch.object(m,'change') as change:
            m.restore(); change.assert_called_once_with('BreezeLight')
        self.assertIn('Unrelated=keep',self.config.read_text())
        self.assertFalse((self.state/'previous.json').exists())
    def test_failure_does_not_clear_restore(self):
        with patch.object(m,'change'):m.apply('Classic')
        with patch.object(m,'change',side_effect=RuntimeError('failed')):
            with self.assertRaises(RuntimeError):m.restore()
        self.assertTrue((self.state/'previous.json').exists())
    def test_no_saved_restore(self):
        with self.assertRaises(RuntimeError):m.restore()
    def test_unconfirmed_write_blocks(self):
        from subprocess import CompletedProcess
        with patch.object(m.shutil,'which',return_value='/mock/tool'):
            with self.assertRaises(RuntimeError):m.change('ElToClassic', lambda *a,**kw:CompletedProcess(a,0,'',''))
    def test_invalid_restore_name(self):
        with patch.object(m.shutil,'which',return_value='/mock/tool'):
            with self.assertRaises(RuntimeError):m.change('../invalid')

if __name__=='__main__':unittest.main()
