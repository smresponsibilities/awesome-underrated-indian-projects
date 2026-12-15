"""Offline admission checks. Human reviewers still establish evidence and license scope."""
import ipaddress
import json
import re
import unicodedata
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
# Deliberately conservative single-license admission set. New IDs or expressions
# require explicit policy review, not automatic acceptance of arbitrary labels.
OPEN_LICENSES = frozenset({
    'MIT', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', '0BSD',
    'MPL-2.0', 'GPL-2.0', 'GPL-3.0', 'GPL-2.0-only', 'GPL-2.0-or-later',
    'GPL-3.0-only', 'GPL-3.0-or-later', 'AGPL-3.0', 'AGPL-3.0-only',
    'AGPL-3.0-or-later', 'LGPL-2.1', 'LGPL-3.0', 'LGPL-2.1-only',
    'LGPL-2.1-or-later', 'LGPL-3.0-only', 'LGPL-3.0-or-later',
    'Unlicense', 'Zlib', 'BSL-1.0', 'EPL-2.0', 'Artistic-2.0',
    'PostgreSQL', 'WTFPL', 'NCSA', 'UPL-1.0'
})

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key: ' + key)
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError('Nonstandard JSON constant: ' + value)

def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'),
                      object_pairs_hook=unique_keys, parse_constant=reject_constant)

def safe_url(url, canonical_only=False):
    if not isinstance(url, str) or not url or any(
        c.isspace() or unicodedata.category(c).startswith('C') or c in '\\<>()'
        for c in url
    ):
        raise ValueError('Invalid URL characters')
    p = urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username is not None or p.password is not None or p.port not in (None, 443):
        raise ValueError('Expected credential-free HTTPS URL on port 443')
    if canonical_only and ('?' in url or '#' in url):
        raise ValueError('Canonical URL must not contain query or fragment')
    host = p.hostname.rstrip('.').encode('idna').decode('ascii').lower()
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if '.' not in host or not re.fullmatch(r'[a-z0-9.-]+', host) or any(
            not label or label.startswith('-') or label.endswith('-') or len(label) > 63
            for label in host.split('.')
        ) or host.endswith(('.local', '.localhost', '.internal', '.test', '.invalid')):
            raise ValueError('Expected public hostname')
        if not re.search(r'[a-z]', host.rsplit('.', 1)[-1]):
            raise ValueError('Ambiguous numeric hostname')
    else:
        if not address.is_global or address.is_multicast:
            raise ValueError('Non-public IP literal')
    return p, host

def canonical(url):
    p, host = safe_url(url, canonical_only=True)
    path = p.path.rstrip('/')
    if re.search(r'%(?![0-9a-fA-F]{2})', path):
        raise ValueError('Malformed URL encoding')
    def normalize(match):
        ch = chr(int(match.group()[1:], 16))
        return ch if re.fullmatch(r'[A-Za-z0-9._~-]', ch) else match.group().upper()
    path = re.sub(r'%[0-9a-fA-F]{2}', normalize, path)
    if any(x in ('.', '..') for x in path.split('/')):
        raise ValueError('Ambiguous dot segment')
    if host == 'github.com':
        path = path.lower()
        if len(path.strip('/').split('/')) == 2 and path.endswith('.git'):
            path = path[:-4]
    return host + path

def repository_root(url):
    """Recognize exact GitHub repository roots only; never infer from subpages."""
    p, host = safe_url(url)
    if host != 'github.com':
        return None
    key = canonical('https://github.com' + p.path)
    if re.fullmatch(r'github\.com/[a-z0-9-]+/[a-z0-9_.-]+', key):
        return key
    return None

def identity(name):
    return ' '.join(unicodedata.normalize('NFKC', name).casefold().split())

def valid_text(value):
    return isinstance(value, str) and bool(value.strip()) and not any(
        unicodedata.category(c).startswith('C') for c in value
    )

def validate(entries, config):
    if not isinstance(entries, list):
        raise ValueError('Expected array of entries')
    seen, names, repositories = set(), set(), set()
    required = set(config['required_fields'])
    for e in entries:
        if not isinstance(e, dict):
            raise ValueError('Expected entry object')
        if not required <= e.keys():
            raise ValueError('Missing fields: ' + str(required - e.keys()))
        if e.keys() - required - {'sources'}:
            raise ValueError('Unexpected entry fields: ' + str(sorted(e.keys() - required - {'sources'})))
        if any(not valid_text(e[k]) for k in required - {'metadata'}):
            raise ValueError('Empty or invalid field')
        if any(re.search(r'@|#\d|https?://|www\.', e[k], re.IGNORECASE)
               for k in ('name', 'description')):
            raise ValueError('Unreviewed link or notification-like entry text')
        key, name = canonical(e['url']), identity(e['name'])
        if key in seen or name in names:
            raise ValueError('Duplicate URL or identity: ' + e['name'])
        seen.add(key); names.add(name)
        if e['category'] not in config['categories']:
            raise ValueError('Unknown category')
        for k in ('primary_source', 'affiliation_source'):
            safe_url(e[k])
        if config['kind'] == 'underrated':
            # A homepage and a repository URL may describe the same project.
            # Distinct products in one monorepo need explicit policy review.
            roots = {repository_root(e[k]) for k in ('url', 'primary_source')} - {None}
            if roots & repositories:
                raise ValueError('Duplicate primary repository requires review')
            repositories.update(roots)
        if 'sources' in e:
            if not isinstance(e['sources'], list) or not e['sources']:
                raise ValueError('Expected evidence source list')
            for url in e['sources']:
                safe_url(url)
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', e['verified_on']) or date.fromisoformat(e['verified_on']) > datetime.now(ZoneInfo('Asia/Kolkata')).date():
            raise ValueError('Invalid or future verification date')
        if e['status'] not in ('documented', 'graduated'):
            raise ValueError('Unqualified status')
        metadata = e['metadata']
        if not isinstance(metadata, dict) or not set(config['metadata_fields']) <= metadata.keys():
            raise ValueError('Missing category metadata')
        for k in config['metadata_fields']:
            v = metadata[k]
            if k in ('stars_at_admission', 'stars_observed'):
                if type(v) is not int or v < 0:
                    raise ValueError('Invalid star count')
            elif isinstance(v, list):
                if not v or not all(valid_text(x) for x in v):
                    raise ValueError('Empty or invalid metadata list: ' + k)
            elif not valid_text(v):
                raise ValueError('Empty or invalid metadata: ' + k)
        if config['kind'] == 'underrated':
            n = metadata['stars_at_admission']
            if n >= 100 or metadata['license'] not in OPEN_LICENSES:
                raise ValueError('Admission threshold or license requires review')
            if metadata['stars_observed'] >= 100 and e['status'] != 'graduated':
                raise ValueError('Graduation required')
        elif e['status'] == 'graduated':
            raise ValueError('Graduation applies only to underrated projects')
    return len(entries)

if __name__ == '__main__':
    print('Validated', validate(load('entries.json'), load('config.json')), 'entries')
