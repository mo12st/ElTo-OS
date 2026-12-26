#!/usr/bin/env python3
import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

r=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('elto',r/'elto-cli/elto.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

class Tests(unittest.TestCase):
    def test_memory(self):
        self.assertEqual(m.memory('MemTotal: 20 kB\nSwapTotal: 0 kB')['MemTotal'],20480)
    def test_missing_memory(self):
        self.assertIsNone(m.memory('broken')['MemTotal'])
    def test_missing_tool(self):
        with patch.object(m.shutil,'which',return_value=None):self.assertFalse(m.command(['missing'])['available'])
    def test_failure(self):
        with patch.object(m.shutil,'which',return_value='/tool'), patch.object(m.subprocess,'run',return_value=subprocess.CompletedProcess([],1,'','failed')):
            self.assertEqual(m.command(['tool'])['error'],'failed')
    def test_timeout(self):
        with patch.object(m.shutil,'which',return_value='/tool'), patch.object(m.subprocess,'run',side_effect=subprocess.TimeoutExpired('tool',8)):
            self.assertFalse(m.command(['tool'])['available'])
    def test_no_shell(self):
        with patch.object(m.shutil,'which',return_value='/tool'), patch.object(m.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'ok','')) as run:
            m.command(['tool','argument'])
            self.assertNotIn('shell',run.call_args.kwargs)
    def test_status_readonly(self):
        with patch.object(m,'read',return_value=''),patch.object(m,'command') as command:
            result=m.status();command.assert_not_called();self.assertFalse(result['live_session'])
    def test_kernel_packages_independent(self):
        with patch.object(m,'command',return_value={'available':True}) as command:
            result=m.diagnostics()
            self.assertEqual(len(result['kernel_packages']),4)
    def test_hardware_readonly(self):
        with patch.object(m,'command',return_value={}) as command:
            m.hardware();self.assertEqual([c.args[0][0] for c in command.call_args_list],['lspci','lsusb'])

if __name__=='__main__':unittest.main()
