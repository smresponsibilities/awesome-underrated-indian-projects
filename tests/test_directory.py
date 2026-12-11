import unittest, sys, copy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate import validate, load, canonical
from generate import render

class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.config=load('config.json')
        self.entries=load('entries.json')
    def test_real_entries(self):
        self.assertEqual(validate(self.entries,self.config),len(self.entries))
    def test_canonical(self):
        self.assertEqual(canonical('https://github.com/A/B/'),canonical('https://github.com/a/b'))
        for bad in ('http://example.org','https://example.org/#foo','https://example.org/?q=1'):
            with self.assertRaises(ValueError): canonical(bad)
    def test_missing_fields(self):
        with self.assertRaises(ValueError): validate([{}],self.config)
    def test_duplicates(self):
        if self.entries:
            with self.assertRaises(ValueError): validate([self.entries[0],self.entries[0]],self.config)
    def test_render_deterministic(self):
        self.assertEqual(render(self.entries,self.config),render(list(reversed(self.entries)),self.config))
if __name__=='__main__': unittest.main()
