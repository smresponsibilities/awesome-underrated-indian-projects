"""Regression contract for optional evidence, unknown fields and Markdown injection."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate import load, validate
from generate import literal_text, link_destination, render

class SchemaContractTests(unittest.TestCase):
    def setUp(self):
        self.config = load("config.json")
        metadata = {k: "Synthetic evidence" for k in self.config["metadata_fields"]}
        if self.config["kind"] == "underrated":
            metadata.update(license="MIT", stars_at_admission=1, stars_observed=1)
        self.entry = dict(name="Synthetic fixture", category=self.config["categories"][0],
            url="https://example.org/project", primary_source="https://example.org/project",
            affiliation_source="https://example.org/about", affiliation_evidence="Synthetic only",
            description="Synthetic project.", verified_on="2020-01-01",
            status="documented", metadata=metadata)

    def test_unknown_fields_rejected(self):
        self.entry["unexpected"] = "not in schema"
        with self.assertRaises(ValueError):
            validate([self.entry], self.config)

    def test_optional_sources_schema_and_validator_agree(self):
        schema = load("schema.json")["items"]
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["properties"]["sources"]["minItems"], 1)
        self.entry["sources"] = ["https://example.org/evidence"]
        self.assertEqual(validate([self.entry], self.config), 1)
        self.entry["sources"] = []
        with self.assertRaises(ValueError):
            validate([self.entry], self.config)

    def test_literal_punctuation_accepted_and_escaped(self):
        pairs = [("[Beta]", chr(92)+"[Beta"+chr(92)+"]"),
                 (chr(96)+"code"+chr(96), chr(92)+chr(96)+"code"+chr(92)+chr(96)),
                 ("<em>x</em>", chr(92)+"<em"+chr(92)+">x"+chr(92)+"</em"+chr(92)+">"),
                 ("a & b", "a "+chr(92)+"& b"),
                 ("C#", "C"+chr(92)+"#"),
                 ("Trailing"+chr(92), "Trailing"+chr(92)*2),
                 ("हिन्दी ₹", "हिन्दी ₹")]
        for value, expected in pairs:
            for field in ("name", "description"):
                with self.subTest(value=value, field=field):
                    entry = copy.deepcopy(self.entry)
                    entry[field] = value
                    self.assertEqual(validate([entry], self.config), 1)
                    self.assertEqual(literal_text(value), expected)
                    self.assertIn(expected, render([entry], self.config))

    def test_unreviewed_links_and_notification_patterns_rejected(self):
        for value in ("[unreviewed](https://example.net)", "![tracking](https://example.net/pixel)",
                      "WWW.example.net", "HTTP://example.net", chr(64)+"example",
                      "person"+chr(64)+"example.net", "#123", "example/repo#123"):
            for field in ("name", "description"):
                with self.subTest(value=value, field=field):
                    entry = copy.deepcopy(self.entry)
                    entry[field] = value
                    with self.assertRaises(ValueError):
                        validate([entry], self.config)

    def test_link_destination_entities_preserved(self):
        self.entry["affiliation_source"] = "https://example.org/about?a=1&b=2"
        self.assertEqual(link_destination(self.entry["affiliation_source"]),
                         "https://example.org/about?a=1&amp;b=2")
        self.assertIn("[Evidence](https://example.org/about?a=1&amp;b=2)",
                      render([self.entry], self.config))
