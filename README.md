# Devsolux Skills for ALP

An MIT-licensed collection of native skill packages for ALP, the local-first
agent framework. The collection covers software engineering, DevOps, security,
German and EU privacy, research, design, and small-business operations.

Browse the [skill catalog](CATALOG.md) for available categories and workflows.
Examples include [code review](engineering/code-reviewer/SKILL.md),
[DSGVO vendor reviews](dsgvo/avv-vendors/SKILL.md), and
[evidence-based web research](research/evidence-web-search/SKILL.md).

## Use with ALP

### Configure the source

Add the following to `config.toml` in your ALP configuration directory. You need
a working ALP installation and Git.

```toml
[[skills.sources]]
source = "github"
url = "https://github.com/devsolux/skills.git"
```

### Sync skills

```bash
alp skill sync
alp skill list
```

To sync one category, pass its catalog name to `--category`.

```bash
alp skill sync --category dsgvo
```

To limit this source on every sync, add
`filter = { category = ["engineering", "dsgvo"] }` to its configuration block.
The verified ALP checkout uses the configured GitHub URL when the sync command
omits the positional source. Use category filters for selection because
`--tag` currently has no effect.

### Install or update selected skills

ALP assigns GitHub imports the unreviewed trust tier. Review packages that
request capabilities such as code execution or file writes before installing
them with `--yes-dangerous`. For example, the code reviewer runs local checks
when the task calls for them.

```bash
alp skill install github:code-reviewer \
  --url https://github.com/devsolux/skills.git \
  --yes-dangerous
```

Use `--force` to replace previously installed copies. Use `--with-scripts` when
you also want ALP to copy optional executable helpers included by a package.

Ask your ALP agent to use an installed skill, for example, “Use code-reviewer
to review my staged diff.” ALP exposes these Markdown instructions through
agent tools. The `alp skill run` command is for ALP's structured pipelines.

## Package format

```text
engineering/
└── code-reviewer/
    ├── SKILL.md
    └── references/
        └── review-checklist.md
```

- Store each skill at `<category>/<name>/SKILL.md`. The unique lowercase, hyphenated
  skill ID matches the folder name and has a limit of 58 characters.
- Set `metadata.category` to the category folder. Keep the description focused on
  when to use the skill and the workflow self-contained within 500 body lines.
- Put optional material in `references/`, `assets/`, `templates/`, or
  `scripts/`. Link to resources within the package and use regular files.
  ALP installs GitHub packages under `<ALP config>/skills/github/<name>/`.
- Declare workflow tools in `allowed-tools` and capabilities in
  `metadata.alp.required_capabilities`. Give connector-dependent workflows a
  fallback for supplied data, and document the prerequisites for any helper.
- Use [ALP tool names](tools/alp-tools.txt) and [collection tags](tools/alp-tags.txt).
  Use `metadata.relations` for reciprocal cross-references and
  `metadata.alp.depends` for execution dependencies.

## Maintain the collection

Use a Python environment with ALP installed. The wrapper can find the virtual
environment in the sibling DevRust ALP checkout. For another installation, set
`ALP_REPO=/path/to/alp` or `ALP_PYTHON=/path/to/alp/.venv/bin/python`.

```bash
make catalog
make check
```

`make catalog` regenerates [CATALOG.md](CATALOG.md) and
[catalogs.json](catalogs.json) from the skill packages.
`make check` validates package layout, ALP parsing, tool references, relations,
links, catalog consistency, and resource integrity. It imports the packages
into temporary directories and runs the maintenance tests offline.
Run `make test` to run the regression tests on their own.

## Upgrading from the single-file collection

Version 2 packages each skill in its own directory, uses unique ALP skill IDs,
and stores resources as regular files. Update references to legacy skill paths
and names using the catalog. The SQLite export and resource materialization
commands were retired in favor of ALP's GitHub source.

## License

Devsolux's original material is available under the [MIT License](LICENSE).
Third-party materials remain under their original terms. See the
[DSGVO source notices](SOURCES-dsgvo.md) for attribution and license notices.
