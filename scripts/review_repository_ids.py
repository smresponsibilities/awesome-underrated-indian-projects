"""Offline GitHub repository-ID review; does not certify evidence or admit entries.

Supply a reviewer-collected JSON array of {"url": ..., "repository_id": "..."}.
IDs are scoped to public github.com. No network or catalog writes.
Exit 0 = all roots covered, no collisions; 1 = manual review; 2 = bad input.
"""
import argparse
import json
import re
from pathlib import Path

from validate import repository_root, unique_keys, reject_constant


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique_keys, parse_constant=reject_constant)


def review(entries, observations):
    if not isinstance(entries, list) or not isinstance(observations, list):
        raise ValueError("Expected arrays of entries and observations")
    mapping = {}
    for row in observations:
        if not isinstance(row, dict) or set(row) != {"url", "repository_id"}:
            raise ValueError("Expected URL and repository ID observation")
        root = repository_root(row["url"])
        repo_id = row["repository_id"]
        if not root or not isinstance(repo_id, str) or not re.fullmatch(r"[1-9][0-9]{0,29}", repo_id):
            raise ValueError("Expected exact GitHub root and positive decimal string ID")
        if root in mapping and mapping[root] != repo_id:
            raise ValueError("Conflicting repository IDs for one normalized root")
        mapping[root] = repo_id

    by_id = {}
    unresolved = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or not all(k in entry for k in ("url", "primary_source")):
            raise ValueError("Expected entry URL and primary source")
        roots = {repository_root(entry[k]) for k in ("url", "primary_source")} - {None}
        missing = sorted(roots - mapping.keys())
        if not roots or missing:
            unresolved.append({"entry_index": index, "missing_roots": missing,
                               "reason": "missing-observation" if roots else "no-exact-github-root"})
        for repo_id in {mapping[root] for root in roots if root in mapping}:
            by_id.setdefault(repo_id, []).append(index)
    collisions = [{"repository_id": repo_id, "entry_indices": indices}
                  for repo_id, indices in sorted(by_id.items()) if len(indices) > 1]
    return {"entry_count": len(entries), "collisions": collisions, "unresolved": unresolved,
            "requires_review": bool(collisions or unresolved)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entries")
    parser.add_argument("observations")
    args = parser.parse_args()
    try:
        report = review(read_json(args.entries), read_json(args.observations))
    except (ValueError, OSError, TypeError, UnicodeError) as exc:
        parser.exit(2, f"Invalid review input: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(report["requires_review"])


if __name__ == "__main__":
    raise SystemExit(main())
