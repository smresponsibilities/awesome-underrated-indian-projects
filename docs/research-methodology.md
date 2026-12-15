# Research method

Checked 2026-12-12. Discover via topic search, independent directories, public institutional and project pages; inspect primary documentation and affiliation separately. Record evidence URLs and verification date, and distinguish documentation review from runtime testing. Candidate queue statuses: discovered, under-review, qualified, published, duplicate, rejected, unavailable, archived, requires-manual-verification. Preserve rejection reasons. No author contact information collected. No star or traffic estimates.

Require a documented implementation, explicit open-source license and fewer than 100 stars at admission. Preserve historical count and mark graduated after reaching 100.

This is a small initial batch, not the requested 200 candidates or 50–100 launch entries. No owner-affiliated entries included. Continue from data/candidates.json and do not treat leads as accepted.

## Proposed admission review sequence (2026-12-14)

This is a reviewer workflow proposal, not a new mandatory CI gate or authorization to add entries.

1. Reconcile the lead with prior research and the current catalog; record canonical project name, source and observed date.
2. Independently inspect implementation, license scope, India affiliation and current star count. Hold contradictory, stale or missing evidence; retain original sources and distinguish runtime from source review.
3. For exact public GitHub roots, retrieve authenticated repository IDs for the candidate and existing entries. Retain requested URL, canonical name, ID, timestamp and API provenance in the research ledger. Assemble the combined candidate/catalog and observations as temporary local JSON files. Run `python scripts/review_repository_ids.py /path/to/combined.json /path/to/observations.json`.
4. Exit 0 clears only the supplied same-host identity comparison; exit 1 holds for review; exit 2 requires corrected evidence. Non-GitHub projects, subpage-only evidence, reused repository names, cross-host mirrors and distinct products sharing one monorepo require manual identity review. Never treat the helper as proof of affiliation, licensing or ownership.
5. Record permissions, external data processing, release provenance and deployment caveats appropriate to the product. Separate eligibility from security certification. No untrusted software execution on a normal workstation.
6. Present the proposed entry and evidence in the existing draft PR or research ledger for explicit owner approval. Only after approval and a fresh evidence recheck may the catalog be changed and generated files regenerated. Run validation, generation check, tests and identity review; record exact commit and results. Do not merge, publish, contact maintainers or add external tags without specific approval.

The existing catalog remains unchanged. This proposed sequence does not change admission thresholds or force GitHub-only eligibility.
