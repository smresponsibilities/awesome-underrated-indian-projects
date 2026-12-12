"""Regression contract for optional evidence, unknown fields and Markdown injection."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate import load, validate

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

    def test_markdown_link_and_label_escape_rejected(self):
        for field, value in [("description", "[unreviewed](https://example.net)"),
            ("description", "![tracking](https://example.net/pixel)"),
            ("name", "Trailing" + chr(92)), ("description", chr(96) + "unclosed")]:
            with self.subTest(field=field, value=value):
                entry = copy.deepcopy(self.entry)
                entry[field] = value
                with self.assertRaises(ValueError):
                    validate([entry], self.config)
