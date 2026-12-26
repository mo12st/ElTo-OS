#!/usr/bin/env python3
"""Parser and read-only sampling tests; not target-VM evidence."""
import importlib.util
import pathlib
import sys
import tempfile
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / 'elto-monitor/src/elto_monitor.py'
spec = importlib.util.spec_from_file_location('monitor', path)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)


def stat(pid=42, name='name with ) spaces', ticks=12, start=123, rss=8):
    fields = ['0'] * 22
    fields[0] = 'S'
    fields[11] = str(ticks)
    fields[12] = '2'
    fields[19] = str(start)
    fields[21] = str(rss)
    return f'{pid} ({name}) ' + ' '.join(fields)


class Tests(unittest.TestCase):
    def test_cpu_guest_not_counted_twice(self):
        self.assertEqual(m.cpu_times('cpu 10 1 4 80 5 0 0 0 3 1'), (100, 85))

    def test_cpu_delta(self):
        self.assertEqual(m.cpu_percent((100, 70), (200, 130)), 40)

    def test_first_and_reset_cpu(self):
        for old, new in ((None, (100, 80)), ((100, 80), (100, 80)),
                         ((100, 80), (50, 40)), ((100, 80), (110, 100))):
            self.assertIsNone(m.cpu_percent(old, new))

    def test_memory(self):
        self.assertEqual(m.memory_info('MemTotal: 1000 kB\nMemAvailable: 300 kB'),
                         (700 * 1024, 1000 * 1024))

    def test_memory_missing_not_fake_free(self):
        with self.assertRaises(ValueError):
            m.memory_info('MemTotal: 1000 kB\nMemFree: 200 kB')

    def test_process_parens_and_fields(self):
        p = m.process_info(stat(), 1000, 4096)
        self.assertEqual((p.pid, p.start_ticks, p.name, p.uid, p.ticks, p.rss_bytes),
                         (42, 123, 'name with ) spaces', 1000, 14, 32768))

    def test_cpu_reused_pid(self):
        p = m.process_info(stat())
        changed = m.process_info(stat(ticks=112, start=124))
        self.assertIsNone(m.process_cpu(p, changed, 1, 100))

    def test_process_cpu_and_first_sample(self):
        p = m.process_info(stat())
        q = m.process_info(stat(ticks=212))
        self.assertEqual(m.process_cpu(p, q, 1, 100), 200)
        self.assertIsNone(m.process_cpu(None, q, 1, 100))
        self.assertIsNone(m.process_cpu(q, p, 1, 100))

    def test_short_process(self):
        with self.assertRaises((ValueError, IndexError)):
            m.process_info('42 (bad) S 0')

    def test_fixture_missing_and_corrupt_processes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            for pid, data in ((42, stat()), (43, 'corrupt')):
                (root / str(pid)).mkdir()
                (root / str(pid) / 'stat').write_text(data)
            (root / '44').mkdir()
            (root / 'not-a-pid').mkdir()
            processes, skipped = m.Reader(root, root / 'thermal').processes()
            self.assertEqual(list(processes), [42])
            self.assertEqual(skipped, 2)

    def test_temperatures_missing_and_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            reader = m.Reader(root, root)
            self.assertEqual(reader.temperatures(), [])
            for n, value in enumerate(('45000', 'not-a-temp', '999999')):
                zone = root / f'thermal_zone{n}'
                zone.mkdir()
                (zone / 'temp').write_text(value)
                (zone / 'type').write_text('fixture')
            self.assertEqual(reader.temperatures(), [('fixture', 45.0)])

    def test_live_read_only_sample(self):
        reader = m.Reader()
        self.assertGreater(reader.cpu()[0], 0)
        used, total = reader.memory()
        self.assertTrue(0 <= used <= total)
        processes, _ = reader.processes()
        self.assertIn(__import__('os').getpid(), processes)


unittest.main()
