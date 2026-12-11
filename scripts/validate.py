import json, re, sys
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))

def canonical(url):
    p = urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.fragment or p.query:
        raise ValueError('Expected canonical HTTPS URL: ' + url)
    return p.netloc.lower() + p.path.rstrip('/').lower() if p.hostname == 'github.com' else p.netloc.lower() + p.path.rstrip('/')

def validate(entries, config):
    seen, names = set(), set()
    required = set(config['required_fields'])
    for e in entries:
        if not required <= e.keys():
            raise ValueError('Missing fields: ' + str(required - e.keys()))
        if any(not isinstance(e[k], str) or not e[k].strip() for k in required - {'metadata'}):
            raise ValueError('Empty or invalid field')
        key = canonical(e['url'])
        if key in seen or e['name'].casefold() in names:
            raise ValueError('Duplicate URL or identity: ' + e['name'])
        seen.add(key); names.add(e['name'].casefold())
        if e['category'] not in config['categories']:
            raise ValueError('Unknown category')
        for k in ('primary_source', 'affiliation_source'):
            if urlsplit(e[k]).scheme != 'https' or not urlsplit(e[k]).hostname:
                raise ValueError('Missing evidence URL')
        if date.fromisoformat(e['verified_on']) > datetime.now(ZoneInfo('Asia/Kolkata')).date():
            raise ValueError('Future verification date')
        if e['status'] not in ('documented', 'graduated'):
            raise ValueError('Unqualified status')
        if not isinstance(e['metadata'], dict) or not set(config['metadata_fields']) <= e['metadata'].keys():
            raise ValueError('Missing category metadata')
        if config['kind'] == 'underrated':
            n = e['metadata']['stars_at_admission']
            if type(n) is not int or not 0 <= n < 100 or e['metadata']['license'] in ('NOASSERTION','not verified',''):
                raise ValueError('Admission threshold or license failed')
    return len(entries)

if __name__ == '__main__':
    print('Validated', validate(load('entries.json'), load('config.json')), 'entries')
