#!/usr/bin/env python3
"""Dry-run questionnaire model. Returns data only, never invokes package/disk tools."""
from pathlib import Path
import json

CATALOG = Path(__file__).with_name('catalog.json')


def plan(selection, catalog=None):
    catalog = catalog or json.loads(CATALOG.read_text())
    groups = {g['id']: g for g in catalog['groups']}
    chosen = selection.get('groups', [])
    if not isinstance(chosen, list) or any(g not in groups for g in chosen):
        raise ValueError('Unknown optional group')
    for field, choices, default in [('mode', catalog['modes'], 'normal'),
                                    ('language', catalog['languages'], 'en'),
                                    ('theme', catalog['themes_available'], 'classic')]:
        if selection.get(field, default) not in choices:
            raise ValueError(f'Unsupported {field}')
    online = selection.get('online', False)
    if not isinstance(online, bool):
        raise ValueError('online must be boolean')
    selected = sorted(set(chosen))
    additions = sorted({p for g in selected for p in groups[g]['packages']}
                       - set(catalog['protected_base']))
    deferred = [g for g in selected if groups[g]['network_required'] and not online]
    return {'dry_run': True, 'backend': 'dummy',
            'language': selection.get('language', 'en'),
            'mode': selection.get('mode', 'normal'),
            'theme': selection.get('theme', 'classic'),
            'base_candidates': catalog['protected_base'],
            'optional_groups': selected, 'package_additions': additions,
            'services_to_enable': [], 'removals': [],
            'download_bytes': None, 'installed_bytes': None,
            'unavailable_offline_groups': deferred,
            'can_fulfill_requested_optional_selection': not deferred,
            'remaining_base_gates': [catalog['browser_gate'], catalog['accessibility_gate']],
            'boundary': 'No installation. No partitions, package transactions, tuning or service changes. Sizes unknown until dependency resolution. Base composition is not complete.'}


if __name__ == '__main__':
    import sys
    print(json.dumps(plan(json.loads(sys.stdin.read())), indent=2, ensure_ascii=False))
