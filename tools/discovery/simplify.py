"""Incremental, deterministic Simplify Summer 2027 listing discovery."""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

URL = 'https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/dev/README.md'
STATE = Path(os.environ.get('TEMP_DISCOVERY_STATE_DIR', '.state/discovery')) / 'simplify.json'
ROW = re.compile(r'<tr[^>]*>(.*?)</tr>', re.I | re.S)
CELL = re.compile(r'<td[^>]*>(.*?)</td>', re.I | re.S)
LINK = re.compile(r'href="([^"]+)"', re.I)
TAG = re.compile(r'<[^>]+>')

def clean(s):
    return re.sub(r'\s+', ' ', TAG.sub(' ', s)).strip()

def parse(markdown):
    leads = []
    for row in ROW.findall(markdown):
        cells = CELL.findall(row)
        if len(cells) < 5:
            continue
        company, role, location, application, age = cells[:5]
        links = LINK.findall(application)
        if not links:
            continue
        age_text = clean(age)
        match = re.search(r'(\d+)\s*(d|day|days|h|hour|hours|mo|month|months)', age_text, re.I)
        if not match:
            continue
        n, unit = int(match.group(1)), match.group(2).lower()
        age_days = n / 24 if unit.startswith('h') else n * 30 if unit.startswith('mo') else n
        leads.append({'company': clean(company), 'role': clean(role), 'location': clean(location), 'url': links[0], 'age_days': age_days, 'source': 'Simplify'})
    if not leads:
        raise ValueError('No dated listings parsed; refusing to advance discovery state')
    return leads

def run(now=None, fetch=None, state=STATE):
    now = now or datetime.now(timezone.utc)
    fetch = fetch or (lambda: urllib.request.urlopen(URL, timeout=30).read().decode())
    old = json.loads(state.read_text()) if state.exists() else {}
    previous = datetime.fromisoformat(old['successful_at']) if old.get('successful_at') else now - timedelta(days=3)
    leads = parse(fetch())
    seen = set(old.get('seen', []))
    window = max(0, (now - previous).total_seconds() / 86400)
    selected = [x for x in leads if x['url'] not in seen and x['age_days'] <= window + 0.1]
    state.parent.mkdir(parents=True, exist_ok=True)
    temp = state.with_suffix('.tmp')
    temp.write_text(json.dumps({'successful_at': now.isoformat(), 'seen': sorted(seen | {x['url'] for x in leads})}, indent=2))
    temp.replace(state)
    return selected

if __name__ == '__main__':
    try:
        print(json.dumps(run(), indent=2))
    except Exception as exc:
        print(f'Simplify discovery failed: {exc}', file=sys.stderr)
        sys.exit(1)
