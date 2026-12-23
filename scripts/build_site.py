#!/usr/bin/env python3
"""Assembles the published site (api.niu-life.app) into _site/.

Layout, versioned so a format change never breaks an installed app:
  /v1/calendar/index.json, /v1/calendar/years/<學年度>.json
  /v1/courses/index.json,  /v1/courses/terms/<學年期>.json
  /v1/announcements.json
  /v1/campus-map/index.json, /v1/campus-map/<building>.json
  /v1/status/school.json   (from the school monitor, when present)
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
V1 = OUT / 'v1'

shutil.rmtree(OUT, ignore_errors=True)
(V1 / 'calendar/years').mkdir(parents=True)
(V1 / 'courses/terms').mkdir(parents=True)
(V1 / 'campus-map').mkdir(parents=True)
(V1 / 'status').mkdir(parents=True)


def copy(source, target):
    shutil.copyfile(ROOT / source, V1 / target)


copy('calendar/index.json', 'calendar/index.json')
for year in sorted((ROOT / 'calendar/years').glob('*.json')):
    copy(year.relative_to(ROOT), f'calendar/years/{year.name}')
copy('courses/index.json', 'courses/index.json')
for term in sorted((ROOT / 'courses/terms').glob('*.json')):
    copy(term.relative_to(ROOT), f'courses/terms/{term.name}')
copy('announcements/announcements.json', 'announcements.json')
for building in sorted((ROOT / 'campus-map').glob('*.json')):
    copy(building.relative_to(ROOT), f'campus-map/{building.name}')
status = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if status and status.is_file():
    shutil.copyfile(status, V1 / 'status/school.json')

(OUT / '.nojekyll').write_text('')
(OUT / 'index.html').write_text(
    '<!doctype html><meta charset="utf-8"><title>NIU-Life data</title>'
    '<p>NIU-Life 的公開資料（校曆、選課、公告、校園地圖）。'
    '<a href="https://github.com/NIU-Life/data">github.com/NIU-Life/data</a></p>\n',
    encoding='utf-8',
)
print(f'{sum(1 for _ in OUT.rglob("*.json"))} JSON files in {OUT.relative_to(ROOT)}')
