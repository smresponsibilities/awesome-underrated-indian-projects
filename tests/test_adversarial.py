"""Adversarial regression cases; no network, no installer execution."""
import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate import canonical, load, validate, safe_url, unique_keys, reject_constant
from generate import render
from check_links import public_endpoint, check

CONFIG = {'kind': 'underrated', 'title': 'Fixture', 'purpose': 'Test',
          'categories': ['Libraries'],
          'required_fields': ['name','category','url','primary_source','affiliation_source',
                              'affiliation_evidence','description','verified_on','status','metadata'],
          'metadata_fields': ['license','stars_at_admission','stars_observed','implementation']}
ENTRY = {'name': 'Fixture', 'category':'Libraries','url':'https://github.com/example/fixture',
         'primary_source':'https://github.com/example/fixture',
         'affiliation_source':'https://example.org/about?lang=en',
         'affiliation_evidence':'Synthetic evidence only','description':'A synthetic fixture.',
         'verified_on':'2020-01-01','status':'documented',
         'metadata':{'license':'MIT','stars_at_admission':99,'stars_observed':99,'implementation':'Fixture'}}

class AdversarialTests(unittest.TestCase):
    def setUp(self):
        self.entry=copy.deepcopy(ENTRY)
    def test_valid_and_boundary(self):
        self.assertEqual(validate([self.entry],CONFIG),1)
        self.entry['metadata']['stars_observed']=100
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
        self.entry['status']='graduated'
        self.assertEqual(validate([self.entry],CONFIG),1)
    def test_invalid_star_values(self):
        for n in (100,-1,True,1.5,'99'):
            with self.subTest(n=n):
                self.entry['metadata']['stars_at_admission']=n
                with self.assertRaises(ValueError): validate([self.entry],CONFIG)
    def test_invalid_licenses(self):
        for lic in ('CC-BY-NC-4.0','proprietary','made up','MIT-ish','NOASSERTION',''):
            with self.subTest(lic=lic):
                self.entry['metadata']['license']=lic
                with self.assertRaises(ValueError): validate([self.entry],CONFIG)
    def test_invalid_urls(self):
        for u in ('https://user:pass@example.org','https://localhost/a','https://127.0.0.1/a',
                  'https://[::1]/a','https://example.org:8443/a','https://example.org/a\nb',
                  'https://example.org/a\\b','https://example.org/%2e%2e/b',
                  'https://example.org/a?q=1','https://example.org/a#x','https://2130706433/a'):
            with self.subTest(url=u):
                with self.assertRaises(ValueError): canonical(u)
    def test_canonical_aliases(self):
        self.assertEqual(canonical('https://GITHUB.com:443/Example/Fixture.git/'),
                         canonical('https://github.com/example/fixture'))
        self.assertEqual(canonical('https://example.org/%41'),canonical('https://example.org/A'))
        self.assertNotEqual(canonical('https://example.org/A'),canonical('https://example.org/a'))
    def test_duplicate_alias(self):
        other=copy.deepcopy(self.entry)
        other.update(name='Other',url='https://GITHUB.com:443/Example/Fixture.git/')
        with self.assertRaises(ValueError): validate([self.entry,other],CONFIG)
    def test_duplicate_primary_repository(self):
        first = copy.deepcopy(self.entry)
        first['url'] = 'https://one.example.org'
        second = copy.deepcopy(first)
        second.update(name='Other', url='https://two.example.org',
                      primary_source='https://GITHUB.com:443/Example/Fixture.git/?ref=main')
        with self.assertRaisesRegex(ValueError, 'Duplicate primary repository'):
            validate([first, second], CONFIG)

    def test_repository_cross_field_duplicate(self):
        other = copy.deepcopy(self.entry)
        other.update(name='Other', url='https://example.org/other')
        self.entry['primary_source'] = 'https://example.org/source'
        with self.assertRaisesRegex(ValueError, 'Duplicate primary repository'):
            validate([self.entry, other], CONFIG)

    def test_distinct_repository_roots(self):
        other = copy.deepcopy(self.entry)
        other.update(name='Other', url='https://example.org/other',
                     primary_source='https://github.com/example/other')
        self.assertEqual(validate([self.entry, other], CONFIG), 2)

    def test_subpage_not_inferred_as_repository_identity(self):
        other = copy.deepcopy(self.entry)
        other.update(name='Other', url='https://example.org/other',
                     primary_source='https://github.com/example/fixture/tree/main/other')
        self.assertEqual(validate([self.entry, other], CONFIG), 2)

    def test_nonproject_kind_keeps_existing_identity_policy(self):
        other = copy.deepcopy(self.entry)
        other.update(name='Other', url='https://example.org/other')
        config = dict(CONFIG, kind='portfolio')
        self.assertEqual(validate([self.entry, other], config), 2)

    def test_unicode_identity(self):
        other=copy.deepcopy(self.entry)
        other.update(name=' Ｆixture ',url='https://example.org/other')
        with self.assertRaises(ValueError): validate([self.entry,other],CONFIG)
    def test_evidence_credentials(self):
        self.entry['affiliation_source']='https://user@example.org/about'
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
    def test_evidence_query_allowed(self):
        safe_url('https://example.org/about?lang=en')
    def test_bad_shape_and_metadata(self):
        for invalid in ({},[None],[[]]):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError): validate(invalid,CONFIG)
        self.entry['metadata']['implementation']=' '
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
    def test_unqualified_and_future(self):
        self.entry['verified_on']='9999-01-01'
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
        self.entry['verified_on']='2020-01-01'
        self.entry['status']='candidate'
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
    def test_markdown_injection(self):
        self.entry['name']='fake](https://example.org)'
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
        self.entry['name']='Fixture'
        self.entry['description']='first\n- injected entry'
        with self.assertRaises(ValueError): validate([self.entry],CONFIG)
    def test_strict_json(self):
        for bad in ('{"a":1,"a":2}','{"a":NaN}','{"a":Infinity}'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    json.loads(bad,object_pairs_hook=unique_keys,parse_constant=reject_constant)
    @patch('check_links.socket.getaddrinfo')
    def test_dns_rejects_mixed_public_private(self,dns):
        dns.return_value=[(0,0,0,'',('8.8.8.8',443)),(0,0,0,'',('127.0.0.1',443))]
        with self.assertRaises(ValueError): public_endpoint('https://example.org')
    @patch('check_links.PinnedHTTPS')
    @patch('check_links.socket.getaddrinfo')
    def test_no_redirect_follow(self,dns,conn):
        dns.return_value=[(0,0,0,'',('8.8.8.8',443))]
        conn.return_value.getresponse.return_value.status=302
        self.assertEqual(check('https://example.org/a')['review'],'redirect-manual-review')
        conn.return_value.request.assert_called_once()
        conn.return_value.close.assert_called_once()
    @patch('check_links.PinnedHTTPS')
    @patch('check_links.socket.getaddrinfo')
    def test_link_status_and_timeout(self,dns,conn):
        dns.return_value=[(0,0,0,'',('8.8.8.8',443))]
        for code,expected in ((200,'reachable'),(404,'possible-broken'),(429,'manual-review'),(503,'manual-review')):
            conn.return_value.getresponse.return_value.status=code
            self.assertEqual(check('https://example.org')['review'],expected)
        conn.return_value.request.side_effect=TimeoutError
        self.assertEqual(check('https://example.org')['review'],'temporary-or-network')
    def test_real_catalog_and_determinism(self):
        entries,config=load('entries.json'),load('config.json')
        self.assertEqual(validate(entries,config),len(entries))
        self.assertEqual(render(entries,config),render(list(reversed(entries)),config))

if __name__=='__main__': unittest.main()
