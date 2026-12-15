import argparse
from validate import ROOT, load, validate

def literal_text(value):
    """Escape inline syntax; validation separately rejects notification/link patterns."""
    return ''.join('\\' + ch if ch in "\\`*_{}[]<>~|!&$#" else ch for ch in value)

def link_destination(url):
    # Preserve literal ampersands through Markdown entity decoding.
    return url.replace('&', '&amp;')

def render(entries, config):
    validate(entries, config)
    lines = ['# ' + config['title'], '', config['purpose'], '',
             '## Browse', '', 'Only categories with documented entries appear below. [Research queue](data/candidates.json) is not a published listing.', '']
    for cat in config['categories']:
        group = sorted((e for e in entries if e['category'] == cat), key=lambda e: e['name'].casefold())
        if not group:
            continue
        lines += ['## ' + cat, '']
        for e in group:
            lines.append('- [' + literal_text(e['name']) + '](' + link_destination(e['url']) + ') — ' + literal_text(e['description']) + ' [Evidence](' + link_destination(e['affiliation_source']) + ').')
        lines.append('')
    if not entries:
        lines += ['No entries have cleared all admission gates yet. This is a review branch, not a launch-ready directory.', '']
    lines += ['## Contribute', '', 'Read [contribution guidelines](contributing.md), [inclusion criteria](docs/inclusion-criteria.md) and [research methodology](docs/research-methodology.md).', '',
              '## Related resources', '', '[Competitor and discovery register](docs/competitor-analysis.md).', '',
              '## License', '', 'Original directory metadata and editorial descriptions: [CC0-1.0](LICENSE). Linked resources retain their own licenses.', '']
    return '\n'.join(lines)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); args = p.parse_args()
    expected = render(load('entries.json'), load('config.json'))
    path = ROOT / 'README.md'
    if args.check:
        if path.read_text(encoding='utf-8') != expected:
            raise SystemExit('README is stale; run python scripts/generate.py')
    else:
        path.write_text(expected, encoding='utf-8')
