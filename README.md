# Agents Skills

**462 single-file skills · 37 categories · 852 reciprocal relation pairs**

The collection combines 461 primary definitions and one clearly labeled, optional backend-memory integration example. Each skill has exactly one canonical Markdown file. Existing short categories are retained; `engineering`, `gis`, and `research` are shared rather than duplicated.

## Layout and ownership

```text
agents-skills/
├── academic/academic-anthropologist.md
├── bioinformatics/bioinformatics-anndata.md
├── healthcare/healthcare-innovation-strategist.md
├── engineering/engineering-backend-architect.md
├── ...                                  # 37 category folders
├── catalogs.json                     # Generated header catalog and hashes
├── catalogs.schema.json              # Catalog JSON Schema
├── CATALOG.md                           # Generated browsing index
├── collection.sh                        # Offline maintenance entry point
├── validation-report.json               # Recorded checks and actual test environment
├── tools/collection.py
├── tools/schema.sql                     # skills.db schema (version 1)
├── dist/skills.db                       # Generated SQLite artifact; ignored, never committed
└── tests/test_collection.py
```

There is **no parallel bundle directory, no duplicate canonical copy, and no source ZIP hidden inside the collection**. Category folders contain only direct Markdown files. A filename and `name` must match, and both must start with the exact category prefix.

The Markdown files are the source of truth. `catalogs.json` and `CATALOG.md` are derived outputs; do not edit them independently. `metadata.source-file` means the current canonical collection path, not an upstream source path.

## Exact header contract

Every skill uses precisely these top-level fields, these metadata fields, and this order:

```yaml
---
name: healthcare-innovation-strategist
description: "Strategic narrative architect for healthcare founders operating at the intersection of clinical credibility, healthcare finance, and complex deployment contexts. Maintains narrative coherence across investor, regulatory, sovereign, and clinical audiences. Built for founders who need to translate complex clinical and financial realities into language that moves capital, changes policy, and builds trust with doctors and patients simultaneously."
relations: "healthcare-clinical-evidence-agent, healthcare-sovereign-health-systems-agent"
metadata:
  category: "healthcare"
  display-name: "Healthcare Innovation Strategist"
  source-file: "healthcare/healthcare-innovation-strategist.md"
  updated: "2026-10-20"
  color: "#1B4F72"
  vibe: "Holds the narrative together when the team is heads-down building."
---
```

This is a strict YAML subset: the `name` is a lowercase kebab-case identifier; every other value is a JSON-style double-quoted string. Escape embedded quotes as `\"`. Do not use aliases, tags, block scalars, YAML lists, duplicate keys, or extra fields. Colors are uppercase six-digit hex values. Descriptions are nonempty and at most 1,024 characters; names are at most 64 characters.

`updated` records the skill-content/header update date, not a scientific review or certification. Change it deliberately when you change that skill. Catalog regeneration does not silently rewrite all dates. Existing descriptive copy and display names are retained where available; scientific display names come from their main headings. Missing colors/vibes are presentation metadata, not claims of capability.

## Relations: precise references, not automatic orchestration

`relations` is one comma-and-space-separated string of **final skill IDs**, sorted alphabetically. Every referenced ID must exist. Self-relations and duplicate IDs are rejected. Relations are reciprocal: when A lists B, B must list A.

The initial graph covers every skill. It combines curated workflow associations with explicit skill mentions, including relationships across genomics, single-cell data, chemistry, protein design, imaging, physiology, clinical evidence, laboratory work, regulatory preparation, statistics, and research methods. Relations connect relevant capabilities; they do not imply all skills in a category are interchangeable. They are not an exhaustive biological knowledge graph, clinical inference, a dependency list, an execution order, or a requirement to invoke additional agents.

For example, AnnData connects to Scanpy, scvi-tools, scVelo, cellxgene-census, data storage, and biological curation. The header is authoritative. The maintenance tool validates links; it does not guess new semantic relationships or overwrite your choices. A genuinely independent new skill may have `relations: ""` rather than fabricated associations.

## Fully contained resources

**1,998 functional resources are embedded in their owning Markdown files** as complete UTF-8 fenced blocks: reference documents, Python and shell helpers, JSON/CSV data, templates, and configuration. Each embedded block carries its resource path, byte length, and SHA-256 checksum. Main-document links to resources point to local inline anchors.

Reference Markdown inside a resource block is literal source text; its relative paths identify other resources in the same file. Open the corresponding inline section rather than looking for a separate reference directory. No hidden sidecar files are needed to read a skill. Cross-skill links are navigation, not permission to execute another capability.

To run a helper after reviewing its code, materialize the chosen skill into a **new external scratch directory**:

```bash
./collection.sh materialize bioinformatics-anndata \
  --output /tmp/bioinformatics-anndata-work
```

Run reviewed helper commands from the materialized directory. Runtime dependencies and external services still have to be provided intentionally; a single-file package cannot make a remote service, scientific Python environment, hardware device, or dataset available. The optional memory variant likewise does not create or activate a memory server.

**Size tradeoff:** preserving full resources makes some files large; the largest is approximately 1.2 MB. Use the catalog for discovery and load only the selected instructions/resources. Do not load the whole collection or expand every relation into one agent context.

The root `NOTICE` requirement and the centralized legal-prefix mechanism were removed on 2026-10-20 by owner decision; resource markers carry only `path`, `encoding`, `bytes` and `sha256`. Attribution for imported third-party material is handled outside this collection and is not restored by `materialize`.

## SQLite artifact (`skills.db`)

`./collection.sh db` writes `dist/skills.db`, a single-file, read-only SQLite database derived from the Markdown skills, together with `dist/skills.provenance.json`. Like `catalogs.json`, it is a generated output: never edit it, never commit it (`dist/` and `*.db` are ignored), and rebuild it only after `update` and `check` pass. The consumer project (`devsolux/agents`) serves its tools from an operator-pinned copy of this file instead of fetching Markdown.

```bash
./collection.sh update && ./collection.sh check
./collection.sh db                           # writes dist/skills.db and prints the provenance record
./collection.sh db --verify dist/skills.db   # re-reads an artifact and compares it with the Markdown tree
```

`skills-db.sh` wraps the day-to-day artifact work on macOS (Apple Silicon or Intel, `/bin/bash` 3.2) and Linux, offline and without touching the consumer's `sources.json`:

```bash
./skills-db.sh status            # quick report: tree, artifact, provenance and a verdict
./skills-db.sh check             # ./collection.sh check + artifact verification + freshness; exit 1 when stale
./skills-db.sh update            # rebuild dist/skills.db from a clean commit, verify, print the candidate entry
./skills-db.sh install DIR       # copy the verified artifact into DIR as skills-<digest12>.db and print the entry
./skills-db.sh entry             # print the candidate sources.json reviewed[] entry
```

The verdict is `CURRENT` when the artifact records the current HEAD, was built from a clean tree and the tree is still clean; `STALE` when HEAD moved since the build; `UNCOMMITTED` when the tree has changes the artifact cannot contain; `DIRTY_BUILD` or `NO_GIT` when the artifact carries no usable provenance. `update` and `install` refuse dirty or unversioned states unless `--allow-dirty` is passed for a development build, which is never production-eligible. `make db-status`, `make db-check` and `make db-update` are equivalent shortcuts; `SKILLS_DB` or `--db PATH` selects another artifact path.

`tools/schema.sql` is the schema (version 1): `manifest` (counts, content digest, Git provenance, builder and SQLite versions), `category`, `skill` (the exact header fields plus byte length, SHA-256, resource count and the SHA-256 of the consumer's instruction view), `skill_body` (the canonical file bytes), `relation` (undirected pairs with `a < b`, so reciprocity holds by construction; `relation_edge` is the two-way view) and `resource` (path, size, hash and line span of every embedded resource; payloads stay inside `skill_body`). STRICT tables and CHECK constraints enforce the header contract inside the database, and the builder asserts `integrity_check` and `foreign_key_check` before compacting the file with `VACUUM INTO` and replacing the output atomically.

The artifact's identity is `manifest.content_digest`: the SHA-256 of the catalog object (`catalogs.json` without `$schema`) serialized with sorted keys, no whitespace and raw UTF-8. It does not depend on the SQLite library version or page layout, so it is the value a consumer pins; `db_sha256` in the provenance record only protects the file transfer. `tests/fixtures/digest-vector.json` fixes that canonical form and is shared with the consumer's tests. `upstream_commit` and `build_dirty` come from the local Git checkout: a database built outside a clean commit reports `null`/`true` and must not be pinned in production. The build needs SQLite 3.37+ through Python's bundled `sqlite3` module; nothing is installed, no network is used and no skill payload is executed.

## macOS Apple Silicon maintenance

`collection.sh` uses syntax compatible with macOS `/bin/bash` 3.2 and has no architecture-specific binaries or GNU utility dependency. It requires an existing **Python 3.10+** interpreter and only its standard library. Nothing is downloaded or installed automatically. It also works with Bash on Linux. Actual verification for this delivery ran on Linux x86-64, not on a macOS ARM64 machine.

From the collection root:

```bash
# Default: read-only structure, syntax, lint, links, graph, catalog and regression checks.
./collection.sh check

# Individual check stages.
./collection.sh syntax
./collection.sh lint
./collection.sh test

# After editing skill headers/content: regenerate only the derived catalogs.
./collection.sh update
./collection.sh check

# Explicitly replace the saved validation report; ordinary checks do not write it.
./collection.sh check --report "$PWD/validation-report.json"
```

A specific installed interpreter can be selected without changing files:

```bash
PYTHON=/path/to/python3 ./collection.sh check
```

The script is shipped executable; `bash collection.sh check` is also supported when a ZIP extractor does not preserve executable permissions. It can be invoked from another directory because it locates its own collection root.

### What the checks cover

| Stage | Checked |
|---|---|
| Structure/header | Exact key contract and field order, UTF-8/LF, names, dates, hex colors, category prefixes, direct Markdown-only category layout, current source paths, no symlinks; Finder metadata is ignored |
| Relations | CSV shape, sorting, uniqueness, no self-links, existing targets, reciprocal relationships |
| Structural Markdown lint | Main headings, balanced fences, prose trailing whitespace, allowed hard breaks, no per-skill author fields or collection-citation blocks |
| Local navigation | Real local Markdown links and main-document heading/resource fragments; remote URLs are not fetched |
| Embedded resources | Safe unique paths, exact marker keys, literal payload length and SHA-256 |
| Syntax | Maintenance Python compilation (without execution), Bash `-n`, strict JSON; all 531 embedded Python files, 89 JSON files, and three shell files are also parsed without execution |
| Catalog | Exact deterministic regeneration of JSON/header entries, content hashes, category counts, relation counts, and browsing index |
| Tests | Maintenance regression tests only; no scientific helper, source installer, or original upstream test harness is run |

ShellCheck is additionally run when already installed, and is otherwise reported as **not installed**, not passed. It was unavailable in the delivery environment. The built-in Markdown lint intentionally does not impose line-length rules on imported technical prose or treat literal embedded templates/code as top-level skill headers. It is not a complete CommonMark implementation or a replacement for every language-specific linter. Embedded YAML, JavaScript, LaTeX, bibliography, and domain-specific files have integrity checks but not full language/compiler validation.

### Editing, adding, and removing skills

Edit the canonical Markdown. Keep `source-file`, category, filename and `name` consistent. Add/remove reverse relations in the other affected headers. Use the exact header contract and set the date to the intentional update date. New category folders are discovered automatically; category renames are never guessed. Remove references before deleting a skill. Then run `update` and `check`.

For a deliberately edited **embedded resource**, the checksum will first fail. Review the edit and preserve its fences/markers, then explicitly refresh its checksum:

```bash
./collection.sh reseal bioinformatics-anndata
./collection.sh update
./collection.sh check
```

`reseal` changes only resource lengths/hashes and that skill's update date, not the payload content. It is not an automatic repair or a substitute for reviewing the change. Catalog writes use temporary files and atomic replacement; if a multi-file update is interrupted, rerun `update` and then `check` to detect/reconcile partial derived output.

## Format interoperability and authority

This is the requested **custom single-file collection format**, not a claim of direct native Agent Skills installation compatibility. A native loader that requires a directory containing `SKILL.md` will not discover these category-prefixed files automatically; `relations` is also a collection-specific top-level field. A consumer must explicitly use this catalog/layout. No host configuration or installation has been changed.

Source instructions retain their substantive clinical, research-only, privacy, animal-welfare, regulatory, evidence, and human-review constraints. Packaging, a color, a category, or a relation cannot validate scientific claims or confer authority. Enforce permissions, risk limits, secrets access, data handling, state transitions, payment, device operation, deployment and other consequential-action boundaries outside probabilistic model output.

## License

Private, proprietary collection: Copyright (c) 2026 Devsolux - Baris Aydin - [devsolux.com](https://devsolux.com). All rights reserved; see `LICENSE`. Skill instructions and resources imported from third-party sources keep their original rights and are not relicensed by this collection.
