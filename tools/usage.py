"""Local usage ledger for Temp. Never stores prompts or credentials."""
import argparse
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from .config import ROOT

PROVIDERS = ('codex', 'claude')

def connect():
    path = Path(os.environ.get('TEMP_USAGE_DB', str(ROOT / '.state/usage.sqlite3')))
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE IF NOT EXISTS balances (provider TEXT, bucket TEXT, remaining REAL, unit TEXT, reset TEXT, observed TEXT, PRIMARY KEY(provider,bucket))')
    db.execute('CREATE TABLE IF NOT EXISTS runs (provider TEXT, agent TEXT, observed TEXT, exit_code INTEGER, usage TEXT, exhausted INTEGER)')
    return db

def now():
    return datetime.now(timezone.utc).isoformat()

def record_run(provider, agent, output, exit_code):
    if provider not in PROVIDERS:
        return
    try:
        data = json.loads(output)
    except (ValueError, TypeError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    raw = data.get('usage', {})
    keys = ('input_tokens', 'output_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens', 'cached_input_tokens')
    usage = {k: v for k, v in raw.items() if k in keys and type(v) is int and v >= 0} if isinstance(raw, dict) else {}
    exhausted = any(term in str(data.get('error', '')).lower() for term in ('rate limit', 'usage limit', 'insufficient credits'))
    with connect() as db:
        db.execute('INSERT INTO runs VALUES (?,?,?,?,?,?)', (provider, agent, now(), exit_code, json.dumps(usage), int(exhausted)))

def refresh_codex(db):
    """Read the latest structured rate limits from local Codex session logs."""
    base = Path.home() / '.codex' / 'sessions'
    files = sorted(base.rglob('*.jsonl'), key=lambda p: p.stat().st_mtime, reverse=True)
    best = None
    for path in files[:30]:
        try:
            with path.open(errors='ignore') as stream:
                for line in stream:
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    payload = row.get('payload') or {}
                    limits = payload.get('rate_limits') if payload.get('type') == 'token_count' else None
                    if isinstance(limits, dict) and (limits.get('primary') or limits.get('secondary')):
                        stamp = row.get('timestamp') or ''
                        if best is None or stamp > best[0]:
                            best = (stamp, limits)
        except OSError:
            continue
    if best is None:
        return False
    stamp, limits = best
    for key, bucket in (('primary', 'session'), ('secondary', 'weekly')):
        item = limits.get(key)
        if not isinstance(item, dict) or not isinstance(item.get('used_percent'), (int, float)):
            continue
        reset = item.get('resets_at')
        reset_text = datetime.fromtimestamp(reset, timezone.utc).isoformat() if isinstance(reset, (int, float)) else None
        db.execute('INSERT OR REPLACE INTO balances VALUES (?,?,?,?,?,?)',
                   ('codex', bucket, max(0, 100 - item['used_percent']), 'percent', reset_text, stamp))
    return True

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action')
    p = sub.add_parser('set', help='Record a provider balance observed in its usage screen')
    p.add_argument('provider', choices=PROVIDERS)
    p.add_argument('--bucket', default='plan')
    p.add_argument('--remaining', required=True, type=float)
    p.add_argument('--unit', required=True, choices=['percent', 'credits', 'USD', 'tokens'])
    p.add_argument('--reset', help='ISO timestamp including timezone')
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    with connect() as db:
        if args.refresh:
            refresh_codex(db)
        if args.action == 'set':
            if args.remaining < 0 or (args.unit == 'percent' and args.remaining > 100):
                parser.error('invalid remaining value')
            if args.reset and datetime.fromisoformat(args.reset).tzinfo is None:
                parser.error('reset requires timezone')
            db.execute('INSERT OR REPLACE INTO balances VALUES (?,?,?,?,?,?)', (args.provider, args.bucket, args.remaining, args.unit, args.reset, now()))
        for provider in PROVIDERS:
            print(provider.upper())
            rows = db.execute('SELECT bucket,remaining,unit,reset,observed FROM balances WHERE provider=?', (provider,)).fetchall()
            if not rows:
                print('  Remaining allowance unknown')
            for bucket, remaining, unit, reset, observed in rows:
                print(f'  {bucket}: {remaining:g} {unit} remaining, observed {observed}, reset {reset or "unknown"}')
            count, failures = db.execute('SELECT COUNT(*),SUM(exhausted) FROM runs WHERE provider=?', (provider,)).fetchone()
            print(f'  Temp runs: {count}; credit failures: {failures or 0}')
        print('Provider balances are dated snapshots. Unknown means no supported balance reading is available.')

if __name__ == '__main__':
    main()
