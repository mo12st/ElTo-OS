#!/usr/bin/env python3
"""Verify that ordinary source initially matches the preserved original archive.
Run against the import commit. Later intentional edits should be reviewed in Git,
not forced back to the old original drop.
"""
import base64, hashlib, json, zlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
encoded=''.join(p.read_text().strip() for p in sorted((root/'source-parts').glob('part*.b64')))
entries,blobs=json.loads(zlib.decompress(base64.b64decode(encoded)))
for name,digest,mode in entries:
    target=(root/'source'/name).resolve()
    assert target.is_relative_to((root/'source').resolve()), name
    assert target.is_file(), name
    assert hashlib.sha256(target.read_bytes()).hexdigest()==digest, name
    assert target.stat().st_mode & 0o111 == mode & 0o111, name
print(f'{len(entries)} original files match their archive digests and executable bits.')
