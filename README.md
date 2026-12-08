# Devsolux skills for ALP

This collection contains native ALP skill packages for software engineering,
German and EU privacy, research, productivity, design, and small-company
operations. Browse the [catalog](CATALOG.md) for skill names and categories.

## Use with ALP

Add this source to the ALP `config.toml` in your ALP configuration directory.
Git must already have read access to the private repository.

```toml
[[skills.sources]]
source = "github"
url = "https://github.com/devsolux/skills.git"
```

Sync the configured sources and list installed skills.

```bash
alp skill sync
alp skill list
```

For one category, run `alp skill sync --category dsgvo` or substitute a category
from the catalog. In the verified ALP checkout, passing the positional
`github` argument discards the configured URL and `--tag` has no effect. Use
configured-source sync and the working category filter. To limit this source
persistently, add `filter = { category = ["engineering", "dsgvo"] }` inside its
configuration block.

To install just the diff reviewer, use the URL explicitly.

```bash
alp skill install github:code-reviewer --url https://github.com/devsolux/skills.git --yes-dangerous
```

ALP treats GitHub imports as unreviewed. After reviewing packages that request
`code:execute` or `file:write`, use `--yes-dangerous` for the scoped sync or
install you approve, for example `alp skill sync --category dsgvo --yes-dangerous`. Add
`--force` when you intend to replace existing copies. ALP copies optional
`scripts/` only with `--with-scripts`.

Ask your ALP agent to use an installed skill to complete a task. ALP exposes
these Markdown-only packages as agent tools. `alp skill run` executes
structured skill pipelines.

## Package layout

```text
engineering/
  code-reviewer/
    SKILL.md
    references/
      review-checklist.md
```

Each entrypoint lives at `<category>/<name>/SKILL.md`. The folder name is the
unique skill ID, up to 58 lowercase ASCII letters, digits and hyphens, and
`metadata.category` matches the category folder. Use a short description that
says what the skill does and when it applies.

Keep the instructions self-contained and under 500 body lines. Put optional
material in `references/`, `assets/`, `templates/` or `scripts/` and link to it
relative to the package. At runtime, optional resources can be read from the
installed package at `<ALP config>/skills/github/<name>/`. Executable helpers
need documented prerequisites and a fallback in the entrypoint. Git imports
reject symlinked resources.

Document the actual tool calls under `allowed-tools` and the capabilities they
use under `metadata.alp.required_capabilities`. Tool availability still depends
on ALP configuration and permissions. If a capability needs a connector, give
the workflow a usable path for supplied data when the connector is unavailable.
Use [the tool vocabulary](tools/alp-tools.txt) and
[the tag vocabulary](tools/alp-tags.txt). Use `metadata.relations` for reciprocal
references and `metadata.alp.depends` only for execution dependencies.

## Maintain the collection

Use a Python environment that already has the ALP package installed.
`collection.sh` uses the sibling DevRust ALP checkout's virtual environment if
present. You can point it at another checkout or interpreter with
`ALP_REPO=/path/to/alp` or `ALP_PYTHON=/path/to/alp/.venv/bin/python`.

```bash
make catalog              # Regenerate CATALOG.md and catalogs.json
make check                # Validate packages, import with ALP, and run tests
make test                 # Run maintenance regression tests
```

`./collection.sh check` checks the package layout, ALP parser rules, filenames,
relations, capabilities, tool references, internal links, and deterministic
catalogs. It discovers all packages through ALP's GitHub resolver and verifies
their loader and importer behavior in temporary directories, including ALP's
confirmation gate. It checks copied resource hashes and fails on unexpected
warnings, tool translations or unresolved tool references. It runs offline
without executing skill instructions or helpers.

Edit the packages and regenerate the [Markdown catalog](CATALOG.md) and
[JSON catalog](catalogs.json) with the maintenance tool. The
[catalog schema](catalogs.schema.json) describes the generated browsing and
integrity data.

Devsolux's original material is available under the [MIT License](LICENSE).
Third-party materials remain under their original terms. See
[DSGVO source notices](SOURCES-dsgvo.md) for the legal and privacy material.
