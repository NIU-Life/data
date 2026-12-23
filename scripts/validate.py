#!/usr/bin/env python3
"""Check every published file before it reaches the apps.

Both NIU-Life apps (Android and iOS) read these files; a malformed one is
ignored by the apps, which keep their last good copy, but CI should catch it
first. Standard library only. The calendar has its own validator
(calendar/scripts/validate.py), run separately.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []


def fail(where, message):
    errors.append(f'{where}: {message}')


def load(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except Exception as error:  # noqa: BLE001 - report any parse failure
        fail(path.relative_to(ROOT), f'not valid JSON ({error})')
        return None


DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
VERSION = re.compile(r'^\d+\.\d+\.\d+$')


def announcements():
    path = ROOT / 'announcements/announcements.json'
    data = load(path)
    if data is None:
        return
    where = path.relative_to(ROOT)
    if data.get('schemaVersion') != 1:
        fail(where, 'schemaVersion must be 1')
    if not isinstance(data.get('revision'), int) or data['revision'] < 1:
        fail(where, 'revision must be a positive integer')
    items = data.get('announcements')
    if not isinstance(items, list):
        fail(where, 'announcements must be a list')
        return
    seen = set()
    for i, item in enumerate(items):
        at = f'{where} #{i}'
        if not isinstance(item, dict):
            fail(at, 'must be an object')
            continue
        for key, limit in (('id', 100), ('title', 100), ('body', 2000)):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip():
                fail(at, f'{key} is required')
            elif len(value) > limit:
                fail(at, f'{key} longer than {limit}')
        if item.get('id') in seen:
            fail(at, f'duplicate id {item.get("id")}')
        seen.add(item.get('id'))
        if item.get('level', 'info') not in ('info', 'warning'):
            fail(at, 'level must be info or warning')
        for key in ('start', 'end'):
            if key in item and not (isinstance(item[key], str) and DATE.match(item[key])):
                fail(at, f'{key} must be YYYY-MM-DD')
        for key in ('minVersion', 'maxVersion'):
            if key in item and not (isinstance(item[key], str) and VERSION.match(item[key])):
                fail(at, f'{key} must look like 1.2.3')
        if 'url' in item and not str(item['url']).startswith('https://'):
            fail(at, 'url must be https')
        for key in ('popup', 'push'):
            if key in item and not isinstance(item[key], bool):
                fail(at, f'{key} must be true or false')


def courses():
    index_path = ROOT / 'courses/index.json'
    index = load(index_path)
    if index is None:
        return
    where = index_path.relative_to(ROOT)
    if index.get('schemaVersion') != 1 or not isinstance(index.get('terms'), list):
        fail(where, 'needs schemaVersion 1 and a terms list')
        return
    for entry in index['terms']:
        term_path = ROOT / 'courses' / str(entry.get('path', ''))
        if not re.fullmatch(r'terms/\d{4}\.json', str(entry.get('path', ''))) or not term_path.is_file():
            fail(where, f'term {entry.get("term")} points at a missing file')
            continue
        term = load(term_path)
        if term is None:
            continue
        courses = term.get('courses')
        if not isinstance(courses, list) or not courses:
            fail(term_path.relative_to(ROOT), 'courses must be a non-empty list')
        elif entry.get('courses') != len(courses):
            fail(where, f'term {entry.get("term")} says {entry.get("courses")} courses, file has {len(courses)}')


def campus_map():
    manifest_path = ROOT / 'campus-map/index.json'
    manifest = load(manifest_path)
    if manifest is None:
        return
    listed = {b['id'] for b in manifest.get('buildings', [])}
    files = {p.stem for p in (ROOT / 'campus-map').glob('*.json')} - {'index'}
    for missing in sorted(listed - files):
        fail('campus-map/index.json', f'{missing}.json is listed but missing')
    for extra in sorted(files - listed):
        fail('campus-map/index.json', f'{extra}.json exists but is not listed')
    for building in manifest.get('buildings', []):
        path = ROOT / 'campus-map' / f'{building["id"]}.json'
        if path.is_file() and load(path) is not None:
            if hashlib.sha256(path.read_bytes()).hexdigest() != building.get('sha256'):
                fail('campus-map/index.json', f'{building["id"]} hash is stale; run campus-map/update_index.py')


announcements()
courses()
campus_map()
for error in errors:
    print(error, file=sys.stderr)
if errors:
    sys.exit(1)
print('data: ok')
