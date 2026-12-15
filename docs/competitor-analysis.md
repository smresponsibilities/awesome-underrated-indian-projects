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

## 2026-12-13 — Admission-policy and discovery comparison (batch 38)

Nine additional resources inspected; five via authenticated GitHub metadata and actual repository documentation, four via their published policy pages. These are comparison resources, not imported listings or approved outreach targets.

| Resource | Observed repository stars | Admission/discovery distinction | Implication |
|---|---:|---|---|
| [Awesome Made by Indians](https://github.com/jeswinsimon/awesome-made-by-indians) | 135 | README requires more than 100 stars and Indian creator affiliation | Complementary early-stage focus; preserve our under-100 admission and graduation policy |
| [Made in India](https://github.com/IonicaBizau/made-in-india) | 89 | Broad project list with stars and historical entries | Treat as leads only; independently verify current status and licenses |
| [Awesome Selfhosted Data](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/master/CONTRIBUTING.md) | 1274 | Working installation, active maintenance, first release older than four months; prohibits machine/LLM-generated contributions | Respect submission prohibition; no automated PRs or outreach; retain separate release-age evidence |
| [CodeTriage](https://github.com/codetriage/codetriage) | 1480 | Issue-triage and repository contribution workflow | Different user intent; do not conflate project discovery with contribution availability |
| [Open Source Radar](https://github.com/TanbirRamim/open-source-radar) | 77 | README describes 500-star minimum, 60-day activity window, 12-hour refresh and policy detection | Explicitly different threshold; verify project contribution policies directly, not inferred badges |
| [OpenAlternative](https://openalternative.co/about) | n/a | Alternatives to proprietary products; maintainers' verified listings get a ranking boost | Keep independent evidence and neutral ordering |
| [Open Source Alternative](https://opensourcealternative.dev/submit/) | n/a | Public-source alternatives; collects license, activity, releases and packages | Separate release/registry evidence from source inspection |
| [Open SaaS Directory](https://opensaas.directory/guidelines) | n/a | Manual review and runnable self-hosted deployment criteria | Record installation evidence separately; do not require all projects to be SaaS |
| [Good First Issue](https://www.goodfirstissue.org/for-maintainers) | n/a | Indexes public repositories and issues; prioritizes active maintenance and actionable issue context | Useful contributor-readiness dimension, not low-star or India eligibility proof |

GitHub observations: checked 2026-12-13; stars above are stars on comparator repositories, not listed projects or traffic counts. Original register had four resource rows; these nine bring the register to 13 resource rows (including adjacent discovery resources), short of the 20-inspection pre-launch target. No complete live listing counts, runtime tests, or exhaustive competitor coverage claimed. India's FOSS event showcases are another discovery source: [IndiaFOSS 2024 booths](https://www.fossunited.org/indiafoss/2024/booths), [2025 booths](https://fossunited.org/indiafoss/2025/booths). Do not import entire event or grant lists. No paid services, mandatory badges, submissions, tags or contacts authorized by this analysis.

## 2026-12-13 — Product identity and review policies (batch 39)

Seven further published policy/methodology pages examined. These are comparison resources, including adjacent discovery services, not seven direct India-specific competitors. No listing content copied.

| Resource | Published policy observation | Directory implication |
|---|---|---|
| [FindOpenSource.dev](https://findopensource.dev/submit) | At least 100 stars; recent commits within six months; manual review | Direct threshold contrast: our under-100 admission covers an earlier lifecycle |
| [FOSS Index](https://fossindex.org/submit/) | At least 90 days old, updated within six months, FOSS-only; asks for edition and telemetry disclosure | Track edition-specific licensing and dependencies; do not imply a hosted service is independent software |
| [Valters IT Projects](https://www.valtersit.com/it-projects/it-submission-terms-v4/) | Maintainer-only opt-in, mandatory badge, explicit cross-host ownership confirmation; 92-day activity window | Repository migration needs evidence; no mandatory badge, automated submissions or maintainer contact |
| [Linux Association of Canada OSS Library](https://linuxassociation.ca/library-guidelines.php) | Public repository and OSI license; separate Canadian category; distinct verification/archived statuses | Geographic affiliation, source review and maintenance are separate evidence; no runtime certification inferred |
| [OpenSourceStack](https://opensourcestack.ink/methodology) | Quarterly review, documented removal criteria, separates editorial review from production use | Record verification depth and re-review dates rather than unsupported security scores |
| [AlternativeTo](https://alternativeto.net/faq/) | Normally combines editions of a product, allows materially different use cases as exceptions; paid review does not buy rank | Product-family review should be distinct from repository-root matching; never automatically merge monorepo products |
| [Up For Grabs](https://up-for-grabs.net/) | Curated newcomer tasks; encourages reading project guidelines and running locally | Contributor readiness is separate from project eligibility; no external task claims or contacts |

Register arithmetic: 13 prior resource rows + 7 new distinct resources = 20 resource rows. This meets the numerical comparison target only, not an exhaustive market, live listing-count or launch-readiness audit. Source pages were read on 2026-12-13; operator claims are not independently certified. LibHunt about page was inaccessible and is not counted. No star or traffic figures inferred.

### Identity review rule (proposal, not implemented)

Keep exact repository-root duplicate validation as a hard gate. Treat repository moves, multiple hosting platforms, editions, ports and monorepo products as manual review cases. Evidence may include stable forge repository IDs for same-host moves, official migration statements, linked release/package identifiers and maintainer-authored documentation. A redirect, name match or shared owner alone is not enough. Preserve source provenance and require explicit approval before changing catalog entries. No external modifications or submissions.

## 2026-12-14 — Count and ranking evidence (batches 42–43)

| Resource | Observed count | Meaning / source |
|---|---:|---|
| FOSSRadar | 72 | Publicly displayed projects; consistent with earlier raw source inventory, not independent unique enumeration ([directory](https://www.fossradar.dev/)) |
| FindOpenSource.dev | 544 | Site-reported indexed projects; 159 projects welcoming newcomers, a subset ([index](https://findopensource.dev/explore)) |
| FOSS United | 35 | Reported total project grantees, not a software catalog size ([project grants](https://fossunited.org/grants/projects)) |
| OpenAlternative | unknown | Inspected home/about pages; no verified total located; conflicting third-party figures deliberately omitted ([about](https://openalternative.co/about)) |

These are snapshots of differing measures, not traffic, unique product counts or market shares. OpenAlternative describes a 5% ranking bonus for maintainer-verified listings and age/activity adjustment. Retain neutral ordering, explicit evidence and no preferential owner treatment. A grant listing is discovery evidence, not proof that a project satisfies our admission threshold, license or affiliation checks. No competitor entries copied.
