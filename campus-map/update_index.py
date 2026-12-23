#!/usr/bin/env python3
"""Rewrites campus-map/index.json from the map files: run after a generator."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
buildings = []
for path in sorted(root.glob('*.json')):
    if path.stem == 'index':
        continue
    data = json.loads(path.read_text(encoding='utf-8'))
    buildings.append({
        'id': path.stem,
        'name': data.get('name') or '校園總覽',
        'path': path.name,
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
    })
(root / 'index.json').write_text(
    json.dumps({'schemaVersion': 1, 'buildings': buildings}, ensure_ascii=False, indent=2) + '\n',
    encoding='utf-8',
)
print(f'{len(buildings)} maps')
