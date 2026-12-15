"""Subprocess acceptance tests for the offline identity-review CLI."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "review_repository_ids.py"
A = "https://github.com/example/old"
B = "https://github.com/other/new"


class RepositoryIdentityCLITests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.entries = self.directory / "entries.json"
        self.observations = self.directory / "observations.json"
        self.entries.write_text(json.dumps([{"url": A, "primary_source": A},
                                           {"url": B, "primary_source": B}]), encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              cwd=self.directory, capture_output=True, text=True,
                              encoding="utf-8", timeout=10, check=False)

    def write_observations(self, ids):
        self.observations.write_text(json.dumps([
            {"url": url, "repository_id": repo_id} for url, repo_id in zip((A, B), ids)
        ]), encoding="utf-8")

    def test_clear_exit_zero_and_input_immutability(self):
        self.write_observations(["123", "456"])
        paths = [self.entries, self.observations, ROOT / "data" / "entries.json"]
        before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
        result = self.run_cli(self.entries, self.observations)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout), {
            "entry_count": 2, "collisions": [], "unresolved": [], "requires_review": False})
        self.assertEqual(before, [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths])

    def test_alias_collision_exit_one(self):
        self.write_observations(["123", "123"])
        result = self.run_cli(self.entries, self.observations)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["collisions"],
                         [{"repository_id": "123", "entry_indices": [0, 1]}])

    def test_missing_evidence_exit_one(self):
        self.write_observations(["123"])
        result = self.run_cli(self.entries, self.observations)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["unresolved"][0]["entry_index"], 1)

    def test_bad_json_exit_two(self):
        for invalid in ('[', '[{"url":"a","url":"b","repository_id":"1"}]', '[NaN]'):
            with self.subTest(invalid=invalid):
                self.observations.write_text(invalid, encoding="utf-8")
                result = self.run_cli(self.entries, self.observations)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("Invalid review input", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_invalid_observation_exit_two(self):
        self.write_observations(["001", "456"])
        result = self.run_cli(self.entries, self.observations)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Invalid review input", result.stderr)

    def test_missing_file_exit_two(self):
        result = self.run_cli(self.entries, self.observations)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_help_and_missing_arguments(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("observations", result.stdout)
        self.assertEqual(self.run_cli().returncode, 2)

    def test_real_catalog_snapshot(self):
        # Historical API observations from checkpoint 41; no live network in CI.
        observations = [
            {"url": "https://github.com/keshavbhatt/red", "repository_id": "249958228"},
            {"url": "https://github.com/Abbhiishek/claudeclip", "repository_id": "1273586533"},
            {"url": "https://github.com/varnamproject/varnam-macOS", "repository_id": "427569392"},
        ]
        # Use an explicit historical fixture, not a permanent gate on new admissions.
        self.entries.write_text(json.dumps([{"url": o["url"], "primary_source": o["url"]}
                                           for o in observations]), encoding="utf-8")
        self.observations.write_text(json.dumps(observations), encoding="utf-8")
        result = self.run_cli(self.entries, self.observations)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["entry_count"], 3)


if __name__ == "__main__":
    unittest.main()
