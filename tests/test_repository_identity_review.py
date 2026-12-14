"""Offline identity review regressions; synthetic evidence except separate manual audit."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from review_repository_ids import review


def entry(url, source=None):
    return {"url": url, "primary_source": source or url}


def observation(url, repo_id):
    return {"url": url, "repository_id": repo_id}


A = "https://github.com/example/old"
B = "https://github.com/other/new"


class RepositoryIdentityReviewTests(unittest.TestCase):
    def test_renamed_or_transferred_repository(self):
        report = review([entry(A), entry(B)], [observation(A, "123"), observation(B, "123")])
        self.assertEqual(report["collisions"], [{"repository_id": "123", "entry_indices": [0, 1]}])
        self.assertTrue(report["requires_review"])

    def test_same_entry_two_aliases_not_collision(self):
        report = review([entry(A, B)], [observation(A, "123"), observation(B, "123")])
        self.assertFalse(report["requires_review"])

    def test_distinct_ids(self):
        self.assertFalse(review([entry(A), entry(B)], [observation(A, "123"), observation(B, "456")])["requires_review"])

    def test_missing_observation_not_clear(self):
        report = review([entry(A, B)], [observation(A, "123")])
        self.assertEqual(report["unresolved"][0]["missing_roots"], ["github.com/other/new"])
        self.assertTrue(report["requires_review"])

    def test_non_github_or_subpage_not_inferred(self):
        report = review([entry("https://example.org/project"), entry(A + "/tree/main")], [])
        self.assertEqual(len(report["unresolved"]), 2)
        self.assertTrue(report["requires_review"])

    def test_normalized_aliases(self):
        self.assertFalse(review([entry(A)], [observation("https://GITHUB.com:443/Example/Old.git/", "123")])["requires_review"])

    def test_conflicting_evidence(self):
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            review([entry(A)], [observation(A, "123"), observation(A.upper().replace("HTTPS:", "https:"), "456")])

    def test_invalid_ids_and_roots(self):
        for invalid in (True, 123, "0", "001", "-1", "1.0", "1e2", ""):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                review([entry(A)], [observation(A, invalid)])
        for root in (A + "/tree/main", "https://gitlab.com/example/old"):
            with self.subTest(root=root), self.assertRaises(ValueError):
                review([entry(A)], [observation(root, "123")])

    def test_collision_even_with_unresolved_root(self):
        report = review([entry(A, "https://github.com/example/unknown"), entry(B)],
                        [observation(A, "123"), observation(B, "123")])
        self.assertEqual(len(report["collisions"]), 1)
        self.assertEqual(len(report["unresolved"]), 1)

    def test_invalid_shapes(self):
        for entries, observations in (({}, []), ([], {}), ([None], []), ([], [{}])):
            with self.subTest(entries=entries, observations=observations), self.assertRaises(ValueError):
                review(entries, observations)


if __name__ == "__main__":
    unittest.main()
