---
name: science-communication-paperzilla
description: "Reads projects, searches project feeds, and retrieves recommendations and canonical papers in Paperzilla through the pz CLI. Supports recent recommendations, paper details, markdown-based summaries, recommendation feedback, JSON export, and Atom feed URLs."
relations: "science-communication-bgpt-paper-search, science-communication-literature-review, science-communication-paper-lookup"
metadata:
  category: "science-communication"
  display-name: "Paperzilla"
  source-file: "science-communication/science-communication-paperzilla.md"
  updated: "2026-10-20"
  color: "#0F766E"
  vibe: "Reads projects, searches project feeds, and retrieves recommendations and canonical papers in Paperzilla through the pz CLI."
---

# Paperzilla

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize science-communication-paperzilla --output /tmp/science-communication-paperzilla-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use this skill when you want to chat with your agent about projects, recommendations, and canonical papers in Paperzilla.

## What you can ask

- "Give me the latest recommendations from project X."
- "Open recommendation Y and explain why it matters."
- "Fetch canonical paper Z as markdown and summarize it."
- "Tell me how this paper is relevant to my research."
- "Show me the feed for project X."
- "Leave feedback on a recommendation."
- "Export this paper, recommendation, or feed as JSON."

This is the core Paperzilla skill. It gives your agent direct access to Paperzilla data, but it does not impose a workflow or external delivery integration.

## Access method

Use the official `pz` CLI. This skill targets **0.7.1**, checked against the
official release source and binary. Command examples use placeholder IDs; replace
them with records returned by your account. CLI behavior was tested against a
local mock server, not an authenticated Paperzilla account.

Start with `pz --version`, then list projects, select a project, browse or search
its feed, and inspect selected recommendations. Keep project recommendations
separate from the underlying canonical paper when summarizing or exporting.

## Install

### macOS
```bash
brew install paperzilla-ai/tap/pz
```

If Homebrew 6 or later rejects this formula as untrusted, the official guide uses
`brew trust --formula paperzilla-ai/tap/pz`, then retries installation. Trust only
that formula. Installation and upgrade commands were documentation-checked, not
executed during this review.

### Windows (Scoop)
```bash
scoop bucket add paperzilla-ai https://github.com/paperzilla-ai/scoop-bucket
scoop install pz
```

### Linux
Use the official Linux install guide:

- https://docs.paperzilla.ai/guides/cli-getting-started

### Build from source (Go 1.23+)
See the CLI repository for source builds:

- https://github.com/paperzilla-ai/pz

## Update

Check whether your CLI is up to date and get install-specific upgrade steps:

```bash
pz update
```

If detection is ambiguous, override it explicitly:

```bash
pz update --install-method homebrew
pz update --install-method scoop
pz update --install-method release
pz update --install-method source
```

Supported values are `auto`, `homebrew`, `scoop`, `release`, and `source`.

## Authentication

```bash
pz login
```

Login sends a one-time code to the account email and saves the session locally.
Complete it interactively before running JSON exports: missing or expired
credentials can trigger login prompts on stdout. The CLI checks account access
and refreshes tokens automatically; report access/upgrade errors rather than
treating them as an empty feed.

**Version-specific discrepancy:** the online guides describe anonymous canonical
paper access, but the 0.7.1 binary requires login and a CLI-access check even for
`pz paper`. Its subsequent canonical-paper HTTP request uses a public route. Do
not promise an anonymous CLI workflow for this release.

## CLI reference

If the current profile uses `pz`, these are the core commands.

### List projects
```bash
pz project list
pz project list --json
```

### Show one project
```bash
pz project <project-id>
pz project <project-id> --json
```

The list JSON is an array containing `id`, `name`, `mode`, and `visibility`.
The single-project JSON also includes keywords, watched sources, and categories.

### Browse project feed
```bash
pz feed <project-id>
```

Useful flags:
- `--must-read`
- `--since YYYY-MM-DD`
- `--limit N`
- `--offset N` (zero-based results to skip)
- `--json`
- `--atom`

Examples:
```bash
pz feed <project-id> --must-read --since 2026-03-01 --limit 5
pz feed <project-id> --limit 20 --offset 20 --json
pz feed <project-id> --json
pz feed <project-id> --atom
```

`--since` filters when recommendations were ready, not paper publication date.
Browse JSON contains `items`, `total`, `limit`, and `offset`. A command fetches
one page; it does not export the entire feed automatically. Retain the same
filters, advance from the returned offset by the number of items received, and
stop on an empty page or when the returned total is reached. Deduplicate by
recommendation ID if the live feed changes while paging.

Feed output can include existing recommendation feedback markers:

- `[↑]` upvote
- `[↓]` downvote
- `[★]` star

### Search the full project feed

```bash
pz feed search --project-id <project-id> --query "latent retrieval" --json
pz feed search --project-id <project-id> --query "retrieval" --feedback-filter starred --must-read --limit 20 --offset 20 --json
```

Search ranks results across the whole project feed. Use a trimmed query of
3–200 characters and a positive `--limit` up to 100. `--offset` must be
nonnegative. Feedback filters are `all`, `unrated`, `liked`, `disliked`, `starred`,
`not-relevant`, and `low-quality`; these hyphenated filters differ from the
underscored downvote reasons below. Search does not accept `--since`.

Search JSON contains `items`, `limit`, `offset`, `has_more`, and `query`, with no
exact total. Request the next offset only while `has_more` is true, keeping the
query and filters unchanged. Stop and report an inconsistent empty page rather
than looping indefinitely. The second example illustrates a subsequent page.

### Read a canonical paper
```bash
pz paper <paper-id>
pz paper <paper-id> --json
pz paper <paper-id> --markdown
pz paper <paper-id> --project <project-id>
```

### Open a recommendation from one of your projects
```bash
pz rec <project-paper-id>
pz rec <project-paper-id> --json
pz rec <project-paper-id> --markdown
```

### Leave recommendation feedback
```bash
pz feedback <project-paper-id> upvote
pz feedback <project-paper-id> star
pz feedback <project-paper-id> downvote --reason not_relevant
pz feedback clear <project-paper-id>
```

Feedback changes account data; use it when the user requests that change.
Downvote reasons are `not_relevant` or `low_quality`, and `--reason` applies only
to a downvote. Add `--json` to get the feedback object; clearing returns
`{"project_paper_ref": "...", "cleared": true}`. `clear` is a subcommand before
the recommendation ID.

## Keep paper and recommendation identities separate

A canonical `paper-id` identifies the paper; a `project-paper-id` identifies its
recommendation within a project. Take both from returned records and retain the
project association when exporting results. Use the recommendation ID for `rec`
and feedback operations, even if the same paper appears in several projects.
In feed JSON, `items[].id`/`items[].short_id` are recommendation identifiers;
`items[].paper.id`/`items[].paper.short_id` are canonical paper identifiers.
Do not infer recommendation IDs from a DOI or canonical paper ID. See the
[official CLI documentation](https://github.com/paperzilla-ai/pz).

When markdown is still being prepared, report that state and summarize only the
metadata or abstract actually returned. A retry message is not full-text evidence.

## Output and automation

- Prefer `--json` for machine parsing after completing login. `paper` and `rec`
  reject combining `--json` with `--markdown`.
- `pz paper --markdown` only returns markdown when it is already prepared.
- `pz rec --markdown` and project-scoped `pz paper --project ... --markdown`
  can queue markdown generation. A pending message can exit successfully; check
  the content before treating stdout as full text. Avoid repeated immediate
  retries and report the pending state.
- `--atom` returns a personal feed URL for feed readers and can create a feed
  token. Anyone holding that URL can read the feed; keep its token out of logs,
  public reports, and repositories. It does not return Atom XML or page JSON,
  and browse filters are not applied to the generated URL.
- A relevance score expresses project matching, not scientific validity or an
  effect estimate. Label whether a summary used metadata, an abstract, or actual
  markdown. Missing PDF URLs do not imply that a source landing page is absent.

## Configuration

```bash
export PZ_API_URL="https://paperzilla.ai"
```

The default already points to Paperzilla; change it only for a trusted service
or a local test server. Authenticated requests send session credentials there.
`PZ_TOKENS_PATH` optionally selects a session file; by default the CLI uses
`~/.paperzilla/tokens.json`. Never export that file as research data.

See [the verified CLI contracts](#resource-d805668d561d4813) for request routes,
response shapes, pagination, and the documentation/source discrepancy.

## References

- Docs: https://docs.paperzilla.ai/guides/cli
- Quickstart: https://docs.paperzilla.ai/guides/cli-getting-started
- Repo: https://github.com/paperzilla-ai/pz

## Runtime notes

### Environment and dependencies

Requires the pz CLI, network access, and a Paperzilla account with CLI access. Source builds require Go 1.23 or later.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "pz 0.7.1"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/cli-contracts.md`](#resource-d805668d561d4813)

<a id="resource-d805668d561d4813"></a>

### `references/cli-contracts.md`

<!-- embedded-resource: {"path":"references/cli-contracts.md","encoding":"utf-8","bytes":7339,"sha256":"97a67f038e81f4fc7b65ab034e75103b16d8207692b080bbe8994072d5bead16"} -->
````markdown
# Paperzilla CLI contracts

Reviewed 2026-10-01 against `pz` **v0.7.1**, commit
`798a8c12c8aa8e18a8fbede4a2bfaaea2950ea5c`. These are the routes used by that
release, not a promise of a stable public REST SDK. Prefer the CLI for this skill;
the public API reference documents feed and MCP integration surfaces.

## Authentication and transport

`pz login` sends `POST /api/auth/otp` with JSON `email`, then
`POST /api/auth/verify` with `email` and `code`. Verification returns
`access_token`, `refresh_token`, and `expires_in`. Refresh uses
`POST /api/auth/refresh` with both existing tokens in the JSON body. Those three
requests do not use a bearer header. The session is stored in
`~/.paperzilla/tokens.json` unless `PZ_TOKENS_PATH` is set.

All data commands in v0.7.1 first load a session and call
`GET /api/auth/cli-access` with `Authorization: Bearer ...`; success requires
`allowed: true`. Commands also send `X-Paperzilla-Client: cli` and a versioned
`User-Agent`. Project, recommendation, feedback, and feed-token requests use
bearer authentication. Canonical public-paper requests omit the bearer header
**after** this authenticated preflight. The current guide's claim that
`pz paper` works without login conflicts with both this release's source and
local binary behavior. Treat login as required for the reviewed CLI.

The default base URL is `https://paperzilla.ai`. `PZ_API_URL` replaces it; do not
send account tokens to an arbitrary replacement host. Missing/expired sessions
can cause interactive login and contaminate stdout, including `--json` exports.
`CLI_UPGRADE_REQUIRED` and `CLI_ENTITLEMENT_UNAVAILABLE` describe access failures,
not zero search results. The CLI can retry a request after a 401 and token
refresh; other service failures are returned to the caller.

## Command-to-request mapping

Paths are relative to the configured base URL. Braced identifiers come from
returned records, never inferred from DOI or title.

| CLI operation | Request | Result or side effect |
| --- | --- | --- |
| `project list` | `GET /api/projects` | API project array; CLI `--json` emits only `id`, `name`, `mode`, `visibility`. No pagination flags in this release. |
| `project {project}` | `GET /api/projects/{project}` | Project record, including keyword/source/category arrays. |
| `feed {project}` | `GET /api/projects/{project}/feed` | `items`, `total`, `limit`, `offset`; query keys `must_read`, `since`, `limit`, `offset`. |
| `feed search --project-id {project}` | `GET /api/projects/{project}/feed/search` | Query `q`, `feedback_filter`, optional `must_read`, `limit`, `offset`; response `items`, `limit`, `offset`, `has_more`, `query`. |
| `paper {paper}` | `GET /api/public/papers/{paper}` | Canonical paper object. |
| `paper {paper} --markdown` | `GET /api/public/papers/{paper}/markdown` | Markdown text when available; `markdown_not_ready` means nothing was queued through this public route. |
| `paper {paper} --project {project}` | `GET /api/projects/{project}/papers/{paper}` | Project recommendation object containing its canonical `paper`. With `--markdown`, subsequently uses the recommendation markdown route. |
| `rec {recommendation}` | `GET /api/project-papers/{recommendation}` | Recommendation object containing canonical `paper`. |
| `rec {recommendation} --markdown` | `GET /api/project-papers/{recommendation}/markdown` | Text or a pending-generation response; this GET can queue generation. |
| `feedback {recommendation} {vote}` | `PUT /api/project-papers/{recommendation}/feedback` | JSON body `vote` and optional `downvote_reason`; returns `vote`, `downvote_reason`, `updated_at`. |
| `feedback clear {recommendation}` | `DELETE /api/project-papers/{recommendation}/feedback` | Backend 204; CLI `--json` supplies a `project_paper_ref`/`cleared` envelope. |
| `feed {project} --atom` | `POST /api/auth/feed-token` | Gets or creates a personal token; CLI constructs `/api/feed/atom/{project}?token=...`, without fetching its XML. |

For compatibility, canonical-paper 404s may cause v0.7.1 to try authenticated
`GET /api/papers/{ref}` or `/api/papers/{ref}/markdown`. A successful fallback
prints a deprecation warning for a recommendation ID. Do not build a new workflow
around these legacy routes; use `rec` with the returned recommendation ID.

## Pagination, identifiers, and output

- Browse accepts zero-based `offset`; positive `limit` is sent to the API, with
  no verified server maximum in the inspected CLI source. Use a modest page size
  and honor the returned values. `since` means recommendation readiness time.
- Search validates explicit `limit` in 1–100, nonnegative `offset`, and trimmed
  query length in 3–200. The Go implementation counts UTF-8 bytes, so multibyte
  queries may reach its limit before 200 visible characters. `has_more`, not a
  total or the text display's count, determines whether more results exist.
- Neither command automatically consumes all pages. Keep a finite page/request
  budget and stop on an empty/nonadvancing page; record a partial export if the
  budget is reached. A changing feed can shift offset-based pages.
- Recommendation `id`/`short_id` differ from nested canonical
  `paper.id`/`paper.short_id`. `paper --project --json` returns a recommendation,
  unlike canonical `paper --json`.
- `--markdown` is mutually exclusive with `--json` for `paper` and `rec`.
  `markdown_queued`/`markdown_already_queued` are rendered as friendly messages
  with successful exit status. Exit code zero alone does not prove full-text
  retrieval. Do not derive scientific claims from those status messages.
- The API documents nullable `pdf_url`; the CLI decodes string fields into Go
  strings, so a missing/null URL can appear as an empty string in CLI JSON.
- Atom output contains a credential, not an ordinary public paper link. Browse
  flags do not constrain this URL. Obtain it only for the requested feed-reader
  workflow, and do not publish it with citations.

## Verification and sources

The official darwin-arm64 v0.7.1 binary was downloaded and checked against its
release SHA-256 list. Version/help and 25 local mock-server cases exercised
project, browse/search, canonical/project-paper, markdown-ready/pending,
feedback/clear, Atom construction, input validation, OTP, refresh, and the
canonical auth preflight. The mock server held only synthetic data and tokens.
No live account login, email, generation job, feedback, or feed-token creation
was performed. Live service authorization, entitlements, and returned scientific
records remain untested. Install/build/update instructions were checked against
official documentation; only the release binary was executed.

- [CLI guide](https://docs.paperzilla.ai/guides/cli)
- [Quickstart](https://docs.paperzilla.ai/guides/cli-getting-started)
- [Public integration scope](https://docs.paperzilla.ai/api-reference/introduction)
- [Atom route and credential semantics](https://docs.paperzilla.ai/api-reference/rss-atom-feed)
- [v0.7.1 release](https://github.com/paperzilla-ai/pz/releases/tag/v0.7.1)
- [CLI command source](https://github.com/paperzilla-ai/pz/tree/v0.7.1/cmd)
- [HTTP client, auth, endpoints and schemas](https://github.com/paperzilla-ai/pz/tree/v0.7.1/internal/api)
- [Session storage](https://github.com/paperzilla-ai/pz/blob/v0.7.1/internal/config/tokens.go)

````
