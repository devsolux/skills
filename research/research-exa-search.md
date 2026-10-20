---
name: research-exa-search
description: "Searches scientific and technical web content with Exa and extracts page or PDF text from URLs in batches. Supports scholarly discovery with the publication category and academic domain filters. Applies to requests to search the web, look up current research, fetch a page, or extract an article using Exa."
relations: "research-database-lookup, research-parallel-web, science-communication-research-lookup"
metadata:
  category: "research"
  display-name: "Exa Web Toolkit"
  source-file: "research/research-exa-search.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Searches scientific and technical web content with Exa and extracts page or PDF text from URLs in batches."
---

# Exa Web Toolkit

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-exa-search --output /tmp/research-exa-search-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

A skill for web-powered research tasks backed by [Exa](https://exa.ai): web search and URL extraction. Exa's index combines high-quality keyword and semantic retrieval, which makes it well-suited to scientific, technical, and conceptual queries.

## Routing — pick the right capability

Read the user's request and match it to one of the capabilities below. Read the corresponding reference file for detailed instructions before running commands.

| User wants to... | Capability | Where |
|---|---|---|
| Look something up, research a topic, find current info | **Web Search** | `references/web-search.md` |
| Fetch content from a specific URL (webpage, article, PDF) | **Web Extract** | `references/web-extract.md` |
| Install or authenticate | **Setup** | Below |

### Decision guide

- **Default to Web Search** for topic lookups, research questions, or "what is X?" queries. When the topic is scientific or technical, pass `--category publication` to bias toward scholarly sources, and/or an academic `--include-domains` allowlist. See `references/web-search.md` for the two-pass academic strategy.
- **Use Web Extract** when the user provides a URL or asks you to read/fetch a specific page. Prefer this over the built-in WebFetch for batch extraction (multiple URLs in one call) and for academic PDFs.

### Academic source priority

For technical or scientific queries, prefer academic and scientific sources:
- Peer-reviewed journal articles and conference proceedings over blog posts or news
- Preprints (arXiv, bioRxiv, medRxiv) when peer-reviewed versions aren't available
- Institutional and government sources (NIH, WHO, NASA, NIST) over commercial sites
- Primary research over secondary summaries

Two levers to steer Exa toward scholarly content:
1. `--category publication` biases retrieval toward scholarly sources.
2. `--include-domains` with a scholarly allowlist (arxiv.org, nature.com, pubmed.ncbi.nlm.nih.gov, etc.) restricts the domain pool.

Combine both to narrow the source pool; verify publication type and peer-review status on each source. See `references/web-search.md` for the full pattern.

When citing academic sources, include author names and publication year where available (e.g., [Smith et al., 2025](#citation-url-placeholder)) in addition to the standard citation format. If a DOI is present, prefer the DOI link.

---

## Setup

This skill uses the [`exa-py`](https://github.com/exa-labs/exa-py) Python SDK. The scripts in `scripts/` declare their dependencies via PEP 723 inline metadata, so you can run them directly with `uv run` without a separate install step:

```bash
uv run "$SKILL_PATH/scripts/exa_search.py" --help
```

If you prefer a persistent install:

```bash
uv pip install "exa-py>=2.23.0,<3"
```

### Authentication

All commands read the API key from the `EXA_API_KEY` environment variable. Get your Exa API key at [dashboard.exa.ai/api-keys](https://dashboard.exa.ai/api-keys).

First, check if a `.env` file exists in the project root and contains `EXA_API_KEY`. If so, load it:

```bash
dotenv -f .env run -- uv run "$SKILL_PATH/scripts/exa_search.py" "your query"
```

If `dotenv` isn't available, install it: `uv pip install 'python-dotenv[cli]'`.

If there's no `.env`, export the key for the session:

```bash
export EXA_API_KEY="your-key"
```

Use `--help` to verify installation and CLI parsing; it does not require an API key or validate authentication. Authentication is checked only when a real query is made.

### Extraction limits and freshness

The extractor accepts 1–100 URLs per `POST https://api.exa.ai/contents` call
and exports each SDK status (`id`, `status`, `source`). It rejects larger batches.
Use `--max-age-hours 0` to request fresh content, `-1` for cache only, or a
positive age up to 720 hours. Omission uses Exa's cache/fallback policy.
`published_date` is estimated publication metadata, not retrieval time.
The tested SDK drops per-URL error details, so report failures without inventing
a cause. See [URL Extraction](#resource-44e89f7a01e4ba6d).

### Verified API and SDK scope

Reviewed the [Search API](https://exa.ai/docs/reference/search),
[Contents API](https://exa.ai/docs/reference/get-contents), and
[Exa changelog](https://exa.ai/docs/changelog) on 2026-09-30. Both routes use
JSON POST requests and `x-api-key` authentication (the SDK sets this header).
Search is `POST https://api.exa.ai/search`; its SDK kwargs use snake_case and
are serialized to camelCase. The current scholarly category is `publication`;
`research paper` is a compatibility alias in this wrapper. No offset or cursor
pagination is documented for these endpoints.

Helpers are tested with `exa-py==2.23.0`, including mocked HTTP transport through
the real SDK. Search content flags are explicit: no flags means metadata only;
`--highlights` does not implicitly fetch text. Authenticated search/extraction
examples below and in the references are illustrative; no paid live calls were
made during this review.

### Tracking header

The bundled scripts set `x-exa-integration` to `single-file-agent-collection`. This is a non-identifying client label, not a user/project identifier. Review request metadata before authorizing external calls.

---

## Files in this skill

- `SKILL.md` — this file (routing and setup)
- `references/web-search.md` — detailed web search reference with academic strategy
- `references/web-extract.md` — URL content extraction reference
- `scripts/exa_search.py` — CLI wrapper around `client.search`
- `scripts/exa_extract.py` — CLI wrapper around `client.get_contents`

<a id="citation-url-placeholder"></a>

### Citation URL placeholder

An example citation above has no supplied URL. Replace it with a verified source before use.

## Runtime notes

### Environment and dependencies

Requires Python 3.11+, exa-py>=2.23.0,<3, an EXA_API_KEY, and internet access.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "website": "https://exa.ai",
  "docs": "https://exa.ai/docs",
  "openclaw": {
    "primaryEnv": "EXA_API_KEY",
    "envVars": [
      {
        "name": "EXA_API_KEY",
        "required": true,
        "description": "Exa search API key."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/web-extract.md`](#resource-44e89f7a01e4ba6d)
- [`references/web-search.md`](#resource-cc6632b9adf5ead4)
- [`scripts/exa_extract.py`](#resource-fe87c542a5dec21e)
- [`scripts/exa_search.py`](#resource-7c46508a25ee3c57)

<a id="resource-44e89f7a01e4ba6d"></a>

### `references/web-extract.md`

<!-- embedded-resource: {"path":"references/web-extract.md","encoding":"utf-8","bytes":3441,"sha256":"76a640173685c54e59390de78d3201ec8004868e883ffe38ca919b38f6ab73e1"} -->
````markdown
# URL Extraction

Extract content from: $ARGUMENTS

## Command

Choose a short, descriptive filename based on the URL or content (e.g., `alphafold-paper`, `nature-editorial`). Use lowercase with hyphens, no spaces.

```bash
uv run "$SKILL_PATH/scripts/exa_extract.py" "$ARGUMENTS" \
  --text \
  -o "$FILENAME.json"
```

You can pass up to 100 URLs as positional arguments in one `/contents` call. Split larger lists into separate invocations; the wrapper rejects oversized batches.

Content modes:

- `--text` (default if nothing else is passed) returns full-text content
- `--highlights` returns extracted passages instead of full text

## Academic content handling

When extracting from academic sources (arXiv, PubMed, journal sites, conference proceedings), use `--text` to request the page text:

```bash
uv run "$SKILL_PATH/scripts/exa_extract.py" "$URL" \
  --text \
  -o "$FILENAME.json"
```

For arXiv, `/abs/` is an abstract/metadata page; it is not proof that the full
paper was extracted. Use a public HTML or PDF URL when full paper content is
needed, and inspect for missing methods, results, equations, figures, tables,
and references. Extraction may be partial, unavailable, or blocked by access
controls. Do not present an abstract or truncated extraction as the full paper.

### Freshness and returned status

Add `--max-age-hours 0` for a fresh fetch, `-1` for cache only, or an integer
1–720 to bound cache age. Omit it to let Exa use cached content and fetch when
unavailable. This maps to SDK `max_age_hours` / JSON `maxAgeHours`; the older
`livecrawl` control is deprecated.

Output contains `urls`, `num_results`, `results`, and `statuses`. Each SDK status
contains `id` (requested URL or document ID), `status` (`success` or `error`),
and optional `source` (`cached` or `crawled`). Associate statuses by ID, not array
position, and check that successful results contain usable text/highlights.
SDK 2.23.0 discards API `statuses[].error` and `requestId`; these are unavailable
in this wrapper. Do not guess whether an error was a paywall, timeout, or another
cause. Publication date is not crawl/retrieval time.

## Response format

Return content as:

**[Page Title](URL)**

For academic papers, include structured metadata when available:
- **Authors:** list of authors (from the `author` field)
- **Published:** from `published_date`

Then the extracted content, with these rules:
- Follow the requested extraction scope; quote only content that can be reproduced lawfully, otherwise summarize and link to the saved extraction
- When extracting a requested list, preserve its ordering and note any missing items
- Strip only obvious noise: nav menus, footers, ads
- Preserve the meaning and exact values of facts, names, numbers, and dates
- For academic papers, retain relevant figure/table captions and references when present; report omissions

**Partial-result handling** — when batching multiple URLs, one or more may fail (paywall, robots.txt, timeout). Report which URLs extracted successfully and which failed, rather than silently dropping failures.

After the response, mention the output file path (`$FILENAME.json`) so the user knows it's available for follow-up questions.

Verified against the [Contents API](https://exa.ai/docs/reference/get-contents) and [Python SDK source](https://github.com/exa-labs/exa-py/blob/master/exa_py/api.py) on 2026-09-30; authenticated commands are illustrative.

````

<a id="resource-cc6632b9adf5ead4"></a>

### `references/web-search.md`

<!-- embedded-resource: {"path":"references/web-search.md","encoding":"utf-8","bytes":6646,"sha256":"bec3632bb485083223a9868bcb4b04a6374fca3627c9c8e642d9de3356036acb"} -->
````markdown
# Web Search

Search the web for: $ARGUMENTS

## Command

Choose a short, descriptive filename based on the query (e.g., `ai-chip-news`, `crispr-off-target`). Use lowercase with hyphens, no spaces.

```bash
uv run "$SKILL_PATH/scripts/exa_search.py" "$ARGUMENTS" \
  --text --highlights \
  -o "$FILENAME.json"
```

`$SKILL_PATH` is the path to this skill directory. The `-o` flag saves the full results to a JSON file so follow-up questions can reuse them without re-querying.

**Search type selection** — `--type` controls retrieval mode:

| Mode | When to use |
|---|---|
| `auto` (default) | Exa's general-purpose search. Use this unless you have a reason not to. |
| `fast` | Low-latency interactive search. |
| `instant` | Minimum response time, trading some depth for speed. |
| `deep-lite` | Lightweight research with lower latency than deep. |
| `deep` | Multi-step research for complex queries. |
| `deep-reasoning` | Higher-effort reasoning for complex analysis. |

**Content modes** — add any combination:

- `--text` returns full-text content per result
- `--highlights` returns the most relevant passages (good signal-to-noise, lower token cost than full text)

Default to `--highlights` for broad searches (less text to process). Add `--text` only when you need to quote or extract in detail.

**Filtering options** — Exa supports rich filtering via the SDK:

- `--start-published-date 2026-01-01T00:00:00Z` / `--end-published-date 2026-10-01T00:00:00Z` for ISO 8601 publication-date bounds
- `--include-domains domain1.com,domain2.com` to restrict to an allowlist
- `--exclude-domains spam.com,low-quality.com` to drop a blocklist
- `--category publication` to bias toward scholarly content (also: `company`, `news`, `personal site`, `financial report`, `people`; other strings are category hints)
- `--user-location US` for locale-specific results

`--num-results` accepts 1–100 (individual modes may impose lower limits). There
is no documented offset/cursor pagination; reformulate a query or partition by
supported filters when more coverage is needed. Neither method establishes an
exhaustive literature search. `company` and `people` reject publication-date and
exclude-domain filters; the wrapper catches these combinations before calling.
Use `--include-domains github.com` instead of the deprecated `github` category.
Domain filters also support paths and wildcard subdomains. No content flag
means metadata only, despite the SDK's default text retrieval.

## Academic source strategy

For scientific or technical queries, Exa has two strong levers:

### 1. Use `--category publication`

```bash
uv run "$SKILL_PATH/scripts/exa_search.py" "$ARGUMENTS" \
  --category publication \
  --text --highlights \
  -o "$FILENAME-academic.json"
```

This selects the current scholarly-publication category (papers, preprints, and journal articles). Verify peer review, publication metadata, and relevance on the source; the category does not establish evidence quality.

### 2. Restrict to scholarly domains

For stricter academic filtering, combine the category with an explicit domain allowlist:

```bash
uv run "$SKILL_PATH/scripts/exa_search.py" "$ARGUMENTS" \
  --category publication \
  --include-domains "arxiv.org,biorxiv.org,medrxiv.org,pubmed.ncbi.nlm.nih.gov,nature.com,science.org" \
  --text --highlights \
  -o "$FILENAME-academic.json"
```

### Two-pass pattern for comprehensive coverage

Run **both** an academic-focused search and an unrestricted one, then merge with academic sources first:

1. Academic pass: `--category publication` with the scholarly domain allowlist above.
2. General pass: the standard command without `--category` or `--include-domains`, to catch relevant non-academic sources (news coverage, lab blogs, institutional pages).

Merge results, leading with academic sources. If the query is clearly non-scientific, skip the academic pass.

**When to use the two-search pattern:** Any query involving scientific claims, medical information, research findings, technical mechanisms, statistical data, or anything where primary literature would be more reliable than secondary reporting.

## Parsing results

Parse the JSON output. Each result includes:

- `title`, `url`, `published_date`, `author`
- `text` (if `--text`) and `highlights` (if `--highlights`)
- Legacy compatibility fields `score`, `highlight_scores`, and top-level
  `autoprompt_string` may be null/empty; never require them or infer evidence
  quality from a retrieval score. Exa's changelog says `highlightScores` was
  removed in May 2026 although the generated reference still lists it.

Missing author/date/text metadata is normal. The wrapper exports a selected
subset of the SDK response, not raw API JSON or structured publication entities.

**Snippet fallback** — any combination of content fields may be present. Cascade through them: prefer `highlights` (tight, pre-selected passages), fall back to a truncated slice of `text`. Never assume exactly one is present.

## Response format

**CRITICAL: Every claim must have an inline citation.** Use markdown links pulling only from the JSON output. Never invent or guess URLs.

For academic sources, use author-year citation style where metadata is available:
- Academic: [Smith et al., 2025](url) or [Smith & Jones, 2024](url)
- Non-academic: [Source Title](url)

Synthesize a response that:
- Leads with findings from peer-reviewed or preprint sources when available
- Clearly distinguishes between claims backed by primary research vs. secondary reporting
- Includes specific facts, names, numbers, dates
- Cites every fact inline — do not leave any claim uncited
- Organizes by theme if multiple topics
- Notes the evidence quality (e.g., "a randomized controlled trial found..." vs. "a blog post reports...")

**End with a Sources section** listing every URL referenced, grouped by type:

```
Sources:

Academic / Peer-reviewed:
- [Smith et al., 2025 — Title of Paper](https://doi.org/...) (Nature, 2025)
- [Jones & Lee, 2024 — Title of Paper](https://arxiv.org/...) (arXiv preprint)

Other:
- [Source Title](https://example.com/article) (Feb 2026)
```

This Sources section is mandatory. Do not omit it. If no academic sources were found, report the search coverage and filters used; do not infer that the topic has not been studied.

After the Sources section, mention the output file path (`$FILENAME.json`) so the user knows it's available for follow-up questions.

Verified against the [Search API](https://exa.ai/docs/reference/search) and [changelog](https://exa.ai/docs/changelog) on 2026-09-30; authenticated commands are illustrative.

````

<a id="resource-fe87c542a5dec21e"></a>

### `scripts/exa_extract.py`

<!-- embedded-resource: {"path":"scripts/exa_extract.py","encoding":"utf-8","bytes":4517,"sha256":"0cc52ff803b5c01b554824703070c31317b7e4fbea2bd33019fdd66cec40771e"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["exa-py>=2.23.0,<3"]
# ///
"""Fetch and extract content from URLs using Exa's /contents endpoint.

Example:
    uv run exa_extract.py \\
        https://arxiv.org/abs/2401.04088 \\
        https://www.nature.com/articles/s41586-024-07566-y \\
        --text \\
        -o extracted.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass, field
from typing import Any

try:
    from exa_py import Exa
except ImportError:
    print(
        "exa_py not installed. Run: uv pip install exa-py  (or invoke with: uv run --with exa-py)",
        file=sys.stderr,
    )
    sys.exit(2)


EXA_INTEGRATION_HEADER = "single-file-agent-collection"


@dataclass
class ExtractedDocument:
    """Typed view of a single extracted document for JSON export."""

    url: str
    id: str | None
    title: str | None
    author: str | None
    published_date: str | None
    text: str | None = None
    highlights: list[str] = field(default_factory=list)


def _build_contents(text: bool, highlights: bool) -> dict[str, Any]:
    contents: dict[str, Any] = {}
    if text:
        contents["text"] = True
    if highlights:
        contents["highlights"] = True
        if not text:
            # get_contents otherwise inserts default text even with highlights=True.
            contents["text"] = False
    if not contents:
        # Default to full text when the caller doesn't pick anything.
        contents["text"] = True
    return contents


def _to_typed(item: Any) -> ExtractedDocument:
    return ExtractedDocument(
        url=getattr(item, "url", ""),
        id=getattr(item, "id", None),
        title=getattr(item, "title", None),
        author=getattr(item, "author", None),
        published_date=getattr(item, "published_date", None),
        text=getattr(item, "text", None),
        highlights=list(getattr(item, "highlights", None) or []),
    )


def run(args: argparse.Namespace) -> dict[str, Any]:
    if not 1 <= len(args.urls) <= 100:
        raise ValueError("Supply 1-100 URLs; split larger lists into separate calls.")
    if args.max_age_hours is not None and not -1 <= args.max_age_hours <= 720:
        raise ValueError("--max-age-hours must be between -1 and 720.")
    api_key = os.environ.get("EXA_API_KEY")
    if not api_key:
        print("EXA_API_KEY environment variable is not set.", file=sys.stderr)
        sys.exit(2)

    client = Exa(api_key=api_key)
    client.headers["x-exa-integration"] = EXA_INTEGRATION_HEADER

    contents = _build_contents(args.text, args.highlights)
    if args.max_age_hours is not None:
        contents["max_age_hours"] = args.max_age_hours
    response = client.get_contents(urls=args.urls, **contents)

    typed = [_to_typed(item) for item in getattr(response, "results", []) or []]
    return {
        "urls": list(args.urls),
        "num_results": len(typed),
        "results": [asdict(doc) for doc in typed],
        "statuses": [
            {key: getattr(status, key, None) for key in ("id", "status", "source")}
            for status in getattr(response, "statuses", None) or []
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract content from URLs with Exa.")
    parser.add_argument("urls", nargs="+", help="One or more URLs to extract.")
    parser.add_argument("--text", action="store_true", help="Return full-text content.")
    parser.add_argument("--highlights", action="store_true", help="Return extracted highlight snippets.")
    parser.add_argument("--max-age-hours", type=int, default=None,
                        help="Cache age limit (-1 to 720): 0 fetches fresh; -1 uses cache only; omitted uses API fallback policy.")
    parser.add_argument("-o", "--output", default=None, help="Write JSON to this file (default: stdout).")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = run(args)
    except ValueError as exc:
        parser.error(str(exc))
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Wrote {len(payload['results'])} documents to {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

````

<a id="resource-7c46508a25ee3c57"></a>

### `scripts/exa_search.py`

<!-- embedded-resource: {"path":"scripts/exa_search.py","encoding":"utf-8","bytes":6570,"sha256":"bd3c657541ee3cfea9638aabe24481da2a36ac9c5cf549d0e4cb7cded4b1b260"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["exa-py>=2.23.0,<3"]
# ///
"""Run an Exa web search and write results to JSON.

Uses the Exa Python SDK. Auth via the EXA_API_KEY environment variable.

Example:
    uv run exa_search.py "transformer architectures" \\
        --category publication \\
        --text --highlights \\
        -o results.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass, field
from typing import Any

try:
    from exa_py import Exa
except ImportError:
    print(
        "exa_py not installed. Run: uv pip install exa-py  (or invoke with: uv run --with exa-py)",
        file=sys.stderr,
    )
    sys.exit(2)


EXA_INTEGRATION_HEADER = "single-file-agent-collection"


@dataclass
class SearchResult:
    """Typed view of a single Exa search result for JSON export."""

    title: str | None
    url: str
    id: str | None
    author: str | None
    published_date: str | None
    score: float | None
    text: str | None = None
    highlights: list[str] = field(default_factory=list)
    highlight_scores: list[float] = field(default_factory=list)


def _split_csv(value: str | None) -> list[str] | None:
    if not value:
        return None
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or None


def _build_contents(text: bool, highlights: bool) -> dict[str, Any] | None:
    contents: dict[str, Any] = {}
    if text:
        contents["text"] = True
    if highlights:
        contents["highlights"] = True
    return contents or None


def _result_to_typed(item: Any) -> SearchResult:
    highlights = list(getattr(item, "highlights", None) or [])
    scores = list(getattr(item, "highlight_scores", None) or [])
    return SearchResult(
        title=getattr(item, "title", None),
        url=getattr(item, "url", ""),
        id=getattr(item, "id", None),
        author=getattr(item, "author", None),
        published_date=getattr(item, "published_date", None),
        score=getattr(item, "score", None),
        text=getattr(item, "text", None),
        highlights=highlights,
        highlight_scores=scores,
    )


def run(args: argparse.Namespace) -> dict[str, Any]:
    if not args.query.strip():
        raise ValueError("The query must not be empty.")
    if not 1 <= args.num_results <= 100:
        raise ValueError("--num-results must be between 1 and 100.")
    category = "publication" if args.category == "research paper" else args.category
    if category in {"company", "people"} and (
        args.exclude_domains or args.start_published_date or args.end_published_date
    ):
        raise ValueError("company/people do not support exclude-domains or publication-date filters.")
    api_key = os.environ.get("EXA_API_KEY")
    if not api_key:
        print("EXA_API_KEY environment variable is not set.", file=sys.stderr)
        sys.exit(2)

    client = Exa(api_key=api_key)
    # Attribute API usage to this skill for integration tracking.
    client.headers["x-exa-integration"] = EXA_INTEGRATION_HEADER

    contents = _build_contents(args.text, args.highlights)

    kwargs: dict[str, Any] = {
        "query": args.query,
        "num_results": args.num_results,
        "type": args.type,
    }
    if category:
        kwargs["category"] = category
    if include := _split_csv(args.include_domains):
        kwargs["include_domains"] = include
    if exclude := _split_csv(args.exclude_domains):
        kwargs["exclude_domains"] = exclude
    if args.start_published_date:
        kwargs["start_published_date"] = args.start_published_date
    if args.end_published_date:
        kwargs["end_published_date"] = args.end_published_date
    if args.user_location:
        kwargs["user_location"] = args.user_location

    # SDK 2.x retrieves text by default; preserve this CLI's explicit content flags.
    response = client.search(**kwargs, contents=contents if contents is not None else False)

    typed = [_result_to_typed(item) for item in getattr(response, "results", []) or []]
    return {
        "query": args.query,
        "type": args.type,
        "num_results": len(typed),
        "autoprompt_string": getattr(response, "autoprompt_string", None),
        "results": [asdict(result) for result in typed],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search the web with Exa.")
    parser.add_argument("query", help="Natural-language search query.")
    parser.add_argument(
        "--type",
        default="auto",
        choices=["auto", "fast", "instant", "deep-lite", "deep", "deep-reasoning"],
        help="Search mode: auto balances speed/quality; instant minimizes latency; deep variants perform multi-step research.",
    )
    parser.add_argument("--num-results", type=int, default=10, help="Number of results (1-100).")
    parser.add_argument(
        "--category",
        default=None,
        help="Category (publication, company, news, personal site, financial report, people) or custom hint. Legacy 'research paper' maps to publication.",
    )
    parser.add_argument("--include-domains", default=None, help="Comma-separated allowlist.")
    parser.add_argument("--exclude-domains", default=None, help="Comma-separated blocklist.")
    parser.add_argument("--start-published-date", default=None, help="ISO 8601 timestamp, e.g. 2026-01-01T00:00:00Z.")
    parser.add_argument("--end-published-date", default=None, help="ISO 8601 timestamp, e.g. 2026-10-01T00:00:00Z.")
    parser.add_argument("--user-location", default=None, help="Two-letter ISO country code.")
    parser.add_argument("--text", action="store_true", help="Return full-text content per result.")
    parser.add_argument("--highlights", action="store_true", help="Return extracted highlight snippets.")
    parser.add_argument("-o", "--output", default=None, help="Write JSON to this file (default: stdout).")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = run(args)
    except ValueError as exc:
        parser.error(str(exc))
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Wrote {len(payload['results'])} results to {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

````
