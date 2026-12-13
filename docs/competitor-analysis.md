# Competitor register — initial batch

Snapshot 2026-12-12. GitHub star and push values are API observations where available; unknown is not zero. No historical growth or entry count estimate.

| Resource | Stars | Last push | Scope / gap |
|---|---:|---|---|
| https://www.fossradar.dev/ | unknown | unknown | India FOSS index, broad topical discovery; verify each original source. |
| https://github.com/collections/made-in-india | unknown | unknown | GitHub editorial selection, not low-star admission. |
| https://fossunited.org/grants/projects | unknown | unknown | 35 grant recipients reported; funding criteria differ. |
| https://fossunited.org/grants/directory | unknown | unknown | Maintainer and project directory; not a low-star admission list. |

Differentiation: Find working, licensed open-source software from India's developer community before it becomes widely known. Require a documented implementation, explicit open-source license and fewer than 100 stars at admission. Preserve historical count and mark graduated after reaching 100. Existing resources demonstrate discovery activity, not measured search volume. Need 20 competitor inspections, count and policy audit before launch.

## 2026-12-13 — FOSSRadar source comparison

Inspected [wbfoss/fossradar](https://github.com/wbfoss/fossradar), MIT, 11 stars observed, source tree `8164f75529ce6c753f0729377c9bc7062a05fa9f`. The tree contains 72 files under `data/projects/` (raw file count, not a verified live listing count). No entries imported.

| Dimension | FOSSRadar source observation | Our directory decision |
|---|---|---|
| Validation | TOML schema, duplicate slug/repository checks, category/tag/license allowlists | Keep offline JSON validation; add exact primary-repository duplicate detection |
| Submission | Form/manual PR and required fossradar repository topic | No mandatory topic, external contact or submission without owner approval |
| Affiliation | PR author ownership, membership, write permission or contributor checks | Repository relationship is not proof of Indian affiliation; independently document it |
| Search | Compact generated JSON index; size warning at 300 KB | Consider static index only after content/launch approval; no publication now |
| Ranking | Source explicitly places its own project first in index | Preserve neutral ordering and no preferential treatment |
| Installation | Manifest-based command suggestions | Require registry/release verification, not inferred install commands |

Sources: [schema](https://github.com/wbfoss/fossradar/blob/HEAD/lib/schema.ts), [project parser](https://github.com/wbfoss/fossradar/blob/HEAD/lib/projects.ts), [validator](https://github.com/wbfoss/fossradar/blob/HEAD/scripts/validate.ts), [author verification](https://github.com/wbfoss/fossradar/blob/HEAD/scripts/verify-pr-author.ts), [index builder](https://github.com/wbfoss/fossradar/blob/HEAD/scripts/build-index.ts), [GitHub helpers](https://github.com/wbfoss/fossradar/blob/HEAD/lib/github.ts).

The new offline duplicate check compares exact GitHub repository roots from listing URL and primary source, including normalized case and .git/trailing slash aliases. It does not infer identity from arbitrary subpages, detect repository transfers, identify all product families, or prove ownership. Shared monorepos need separate explicit policy review. No competitor code copied and no external repo changes.
