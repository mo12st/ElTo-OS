#!/usr/bin/env python3
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'installer/questionnaire/model.py'
spec = importlib.util.spec_from_file_location('questionnaire', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Tests(unittest.TestCase):
    def test_default_is_minimal(self):
        result = m.plan({})
        self.assertEqual(result['package_additions'], [])
        self.assertEqual(result['optional_groups'], [])
        self.assertEqual(result['removals'], [])
        self.assertTrue(result['dry_run'])

    def test_groups_deduplicated(self):
        result = m.plan({'groups': ['study', 'study', 'development'], 'online': True})
        self.assertEqual(result['optional_groups'], ['development', 'study'])
        self.assertEqual(result['package_additions'].count('git'), 1)

    def test_offline_never_claims_success(self):
        result = m.plan({'groups': ['media']})
        self.assertEqual(result['unavailable_offline_groups'], ['media'])
        self.assertFalse(result['can_fulfill_requested_optional_selection'])

    def test_online_optional(self):
        self.assertTrue(m.plan({'groups': ['media'], 'online': True})['can_fulfill_requested_optional_selection'])

    def test_unknown_group_rejected(self):
        for value in [['shell;rm'], ['custom'], 'study', [1]]:
            with self.assertRaises(ValueError):
                m.plan({'groups': value})

    def test_theme_unavailable_rejected(self):
        with self.assertRaises(ValueError):
            m.plan({'theme': 'aero'})

    def test_bad_mode_language_online(self):
        for value in [{'mode': 'turbo'}, {'language': 'bad'}, {'online': 'yes'}]:
            with self.assertRaises(ValueError):
                m.plan(value)

    def test_language_and_mode_recorded_only(self):
        result = m.plan({'language': 'ar_EG', 'mode': 'low-effects'})
        self.assertEqual((result['language'], result['mode']), ('ar_EG', 'low-effects'))
        self.assertEqual(result['services_to_enable'], [])

    def test_no_fake_sizes_or_base_completion(self):
        result = m.plan({})
        self.assertIsNone(result['download_bytes'])
        self.assertIsNone(result['installed_bytes'])
        self.assertEqual(len(result['remaining_base_gates']), 2)

    def test_all_groups_do_not_remove_essential(self):
        import json
        catalog = json.loads(m.CATALOG.read_text())
        result = m.plan({'groups': [g['id'] for g in catalog['groups']], 'online': True})
        self.assertIn('linux', result['base_candidates'])
        self.assertIn('networkmanager', result['base_candidates'])
        self.assertEqual(result['removals'], [])
        self.assertFalse(set(result['package_additions']) & set(result['base_candidates']))


unittest.main()
