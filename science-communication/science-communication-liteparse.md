---
name: science-communication-liteparse
description: "Local document and PDF parsing that returns spatial text with bounding boxes. Use for extracting text from PDFs, DOCX, Office files, and images; running OCR on scans; producing layout-preserved JSON for RAG; batch-ingesting folders of papers; or rendering pages to PNG for multimodal agents. Distinguishing capabilities are spatial text boxes, Markdown, page raster output, and local parsing with optional custom HTTP OCR."
relations: "engineering-universal-document-compiler, science-communication-markitdown, science-communication-paperclip"
metadata:
  category: "science-communication"
  display-name: "LiteParse — Local Document Parsing"
  source-file: "science-communication/science-communication-liteparse.md"
  updated: "2026-10-20"
  color: "#0F766E"
  vibe: "Local document and PDF parsing that returns spatial text with bounding boxes."
---

# LiteParse — Local Document Parsing

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize science-communication-liteparse --output /tmp/science-communication-liteparse-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

LiteParse is an open-source document parser (Rust core, Python/Node bindings) for **local, layout-aware text extraction**. It produces layout text, structured JSON, or heuristic Markdown. Spatial text items may span several words; Python `emit_word_boxes=True` adds word boxes when needed.

**Verified release:** Python **liteparse 2.15.0** (September 29, 2026); CLI and synthetic local PDF/image fixtures tested on Python 3.13. Node/Rust examples below are source-checked and illustrative. Images convert through bundled Rust libraries, not ImageMagick. No cloud account is needed, but missing Tesseract language data can download from GitHub and an explicitly configured HTTP OCR service receives document images.

For parser selection vs MarkItDown, PDF manipulation libraries, or LlamaParse, see `references/choosing_a_parser.md`.

## When to Use This Skill

Use LiteParse when you need:

- **Fast local parsing** of PDFs or converted Office/image files without cloud dependencies
- **Spatial text** with bounding boxes for layout-aware RAG, citation grounding, or figure/table region logic
- **OCR** on scanned PDFs or images (bundled Tesseract, or a user-run HTTP OCR server)
- **Page screenshots** (PNG) for multimodal agents that must see charts, figures, or handwriting
- **Batch ingestion** of literature folders, supplementary PDFs, or protocol libraries
- **Page subsets** or **password-protected** PDFs

## When Not to Use

| Task | Use instead |
|------|-------------|
| Markdown for LLM ingestion (EPUB, audio, YouTube, HTML) | `markitdown` skill |
| Merge/split PDFs, forms, watermarks, rotation | A PDF manipulation library such as `pypdf` |
| Dense tables, handwriting, production cloud pipelines | [LlamaParse](https://developers.llamaindex.ai/llamaparse/parse/) (cloud; sign up separately) |

## Installation

```bash
uv pip install "liteparse==2.15.0"
```

This installs the Python bindings and the **`lit`** CLI. Verify:

```bash
lit --help
python -c "import liteparse; print(liteparse.__version__)"
```

**Optional system tool** (for Office inputs):

- **LibreOffice** — Word, Excel, PowerPoint, OpenDocument, CSV/TSV

PNG, JPEG, TIFF, WebP, SVG and other supported images convert natively.

Install commands are in `references/ocr_and_formats.md`.

**Node.js / TypeScript** (optional): `npm i @llamaindex/liteparse@2.15.0` — see `references/api_reference.md`.

---

## Quick Start

### Python

```python
from liteparse import LiteParse

parser = LiteParse(quiet=True)
result = parser.parse("paper.pdf")
print(result.text)

for page in result.pages:
    print(f"Page {page.page_num}: {len(page.text_items)} items")
```

### CLI

```bash
# Layout-preserved text (default)
lit parse paper.pdf

# Structured JSON with bounding boxes
lit parse paper.pdf --format json -o paper.json

# Heuristic Markdown, including headings, tables and links
lit parse paper.pdf --format markdown -o paper.md

# Disable OCR on text-native PDFs (faster)
lit parse paper.pdf --no-ocr
```

---

## Core Workflows

### 1. Parse to layout-preserved text

Best for quick full-document text or feeding chunkers that do not need coordinates.

```python
parser = LiteParse(ocr_enabled=True, quiet=True)
result = parser.parse("document.pdf")
full_text = result.text
```

```bash
lit parse document.pdf -o output.txt
```

### 2. Parse to structured JSON (bounding boxes)

Use when building layout-aware RAG, highlighting source regions, or joining text with screenshots.

```python
from liteparse import LiteParse

parser = LiteParse(output_format="json", quiet=True)
result = parser.parse("document.pdf")

# Programmatic access
for page in result.pages:
    for item in page.text_items:
        bbox = (item.x, item.y, item.width, item.height)
        # item.text, item.confidence, item.font_name, item.font_size
```

```bash
lit parse document.pdf --format json -o document.json
```

JSON field layout: `references/output_formats.md`.

### 3. Parse specific pages

```python
parser = LiteParse(target_pages="1-5,10,15-20", quiet=True)
result = parser.parse("long_paper.pdf")
```

```bash
lit parse long_paper.pdf --target-pages "1-5,10"
```

### 4. Parse from bytes or stdin

Useful for uploads, S3 downloads, or piping remote PDFs.

```python
with open("document.pdf", "rb") as f:
    result = parser.parse(f.read())
```

```bash
curl -sL https://example.com/report.pdf | lit parse -
```

### 5. Page screenshots for multimodal agents

Screenshots capture visual content that text extraction alone misses (figures, complex tables, handwriting).

```python
from pathlib import Path

parser = LiteParse(dpi=150, quiet=True)
shots = parser.screenshot("document.pdf", page_numbers=[1, 2, 3])
out = Path("screenshots")
out.mkdir(exist_ok=True)
for s in shots:
    (out / f"page_{s.page_num}.png").write_bytes(s.image_bytes)
```

```bash
lit screenshot document.pdf --target-pages "1,3,5" -o ./screenshots
lit screenshot document.pdf --dpi 300 -o ./screenshots
```

Combine **JSON parse + screenshots** when an agent needs both coordinates and pixels for the same pages.

### 6. Batch-parse a directory

Use the CLI or bundled script. OCR workers parallelize OCR tasks; they do not parallelize whole-document PDFium parsing. Python worker pools provide process-level parallelism and hard parse timeouts; see the API reference.

```bash
lit batch-parse ./papers ./parsed --format json --recursive
lit batch-parse ./papers ./parsed --extension .pdf --no-ocr
```

```bash
python scripts/batch_parse_dir.py ./papers ./parsed --format json --recursive
```

The wrapper mirrors subdirectories, preserves source suffixes (`paper.pdf.json`), and rejects existing outputs or partial-page results. It emits a documented Python JSON subset, not the native CLI schema. Native `lit batch-parse` uses `paper.json`, so same-stem inputs in one directory can collide; restrict the input extension or use the wrapper.

### 7. OCR configuration

OCR is **on by default**. Tesseract is bundled; missing `.traineddata` files are downloaded on demand, including when a custom tessdata directory is set.

```python
parser = LiteParse(
    ocr_enabled=True,
    ocr_language="eng",       # Tesseract codes: fra, deu, etc.
    num_workers=4,            # parallel OCR (default: CPU cores - 1)
    dpi=150,                  # higher DPI → better OCR, slower
)
```

```bash
lit parse scan.pdf --ocr-language fra
lit parse scan.pdf --no-ocr
lit parse scan.pdf --ocr-server-url http://localhost:8080/ocr
```

**Offline / air-gapped:** pre-populate every requested `.traineddata` file, then set `TESSDATA_PREFIX` or pass `--tessdata-path`. A directory setting alone does not prohibit downloads. Details: `references/ocr_and_formats.md`.

### 8. Encrypted PDFs

```python
parser = LiteParse(password="secret", quiet=True)
result = parser.parse("protected.pdf")
```

```bash
lit parse protected.pdf --password secret
```

### 9. Search text items by phrase

Merge adjacent items and return combined bounding boxes for a phrase (e.g. section titles).

```python
from liteparse import search_items

page = result.get_page(1)
matches = search_items(page.text_items, "Materials and Methods", case_sensitive=False) if page else []
```

---

## Multi-Format Inputs

| Category | Extensions (examples) | Requirement |
|----------|----------------------|-------------|
| PDF | `.pdf` | Native |
| Office | `.docx`, `.xlsx`, `.pptx`, `.doc`, `.odt`, … | LibreOffice |
| Images | `.png`, `.jpg`, `.tiff`, `.webp`, `.svg`, … | Built-in conversion |

Non-PDF inputs convert to PDF internally. Office conversion depends on LibreOffice and available fonts. Inspect representative converted pages; formulas, layout, and scientific symbols can change during conversion.

---

## Performance Tips

- **`--no-ocr`** on born-digital PDFs — largest speedup
- **`target_pages`** — parse only methods/supplement sections
- **`num_workers`** — scale OCR across CPU cores
- **`max_pages`** — cap parsed pages (default 1000); compare `result.total_pages`, selected page numbers, and `result.page_errors` before declaring ingestion complete
- **`lit batch-parse`** — directory-scale jobs with `--recursive` and `--extension`
- Lower **`dpi`** (e.g. 100) when OCR quality is already sufficient

---

## Validate extraction

- Confirm requested page numbers and total source pages; page caps and `target_pages` intentionally omit content. `continue_on_page_error=True` permits partial results, so inspect `page_errors`.
- Compare a rendered page with text/Markdown for columns, tables, subscripts, units and references. Markdown is heuristic and does not recover chart data or guarantee mathematical transcription.
- Native CLI JSON uses `pages[].page`, while Python uses `page.page_num`; native CLI confidence defaults to 1.0 for native text. Do not treat confidence as proof of correctness or OCR provenance.
- Store page dimensions with boxes and scale coordinates to screenshot dimensions; screenshot pixels are not PDF points.

## Reference Files

| File | Read when |
|------|-----------|
| `references/choosing_a_parser.md` | Unsure whether to use LiteParse, MarkItDown, pdf, or LlamaParse |
| `references/api_reference.md` | Python/TypeScript API, types, `search_items` |
| `references/cli_reference.md` | Full `lit` command flags |
| `references/output_formats.md` | JSON schema, bboxes, confidence scores |
| `references/ocr_and_formats.md` | Tesseract, HTTP OCR, LibreOffice, native images |

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Office file fails | Install LibreOffice; ensure `soffice` is on PATH (Windows: add LibreOffice `program` dir) |
| Image fails | Check format/decoding and image integrity; 2.15.0 does not require ImageMagick |
| OCR poor quality | Increase `--dpi`; try `--ocr-language`; or HTTP OCR server |
| OCR slow | `--no-ocr` if not needed; reduce pages; increase `num_workers` |
| Air-gapped OCR | Populate all language files first, then set `TESSDATA_PREFIX` or `--tessdata-path` |
| `ParseError` on bytes | Use valid PDF bytes; format detection also handles supported binary formats, but a named path is clearer for conversion failures |

---

## Resources

- **GitHub**: https://github.com/run-llama/liteparse
- **Docs**: https://developers.llamaindex.ai/liteparse/
- **PyPI**: https://pypi.org/project/liteparse/2.15.0/
- **npm**: https://www.npmjs.com/package/@llamaindex/liteparse
- **OCR API spec**: https://github.com/run-llama/liteparse/blob/main/OCR_API_SPEC.md


## Runtime notes

### Environment and dependencies

Python 3.10+ with liteparse 2.15.0. LibreOffice required for Office formats; images convert natively. Tesseract is bundled but missing language data downloads on first use. Optional HTTP OCR requires network access and server-specific authentication.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "2.15.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/choosing_a_parser.md`](#resource-cb4023dc116c455f)
- [`references/cli_reference.md`](#resource-519ee9d08a7b1651)
- [`references/ocr_and_formats.md`](#resource-16680716bb55d2d2)
- [`references/output_formats.md`](#resource-90873d5dfd910fbe)
- [`scripts/batch_parse_dir.py`](#resource-bc64873d9809a3f7)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":8514,"sha256":"2aa143daf3423f460a73c37d36441af782819d3aeae0bcf61023f8d340364973"} -->
````markdown
# LiteParse API Reference

Targets **liteparse 2.15.0** (Python), **@llamaindex/liteparse 2.15.0** (Node 18+), and Rust crate `liteparse = "2.15.0"`. Reviewed 2026-10-01. Python examples were exercised with synthetic PDF/PNG fixtures; Node/Rust snippets are illustrative and source-checked, not executed.

## Python: `LiteParse`

```python
from liteparse import LiteParse, ParseResult, ParsedPage, TextItem, ScreenshotResult, search_items
```

### Constructor options

| Python parameter | Type | Default | Description |
|------------------|------|---------|-------------|
| `ocr_enabled` | bool | `True` | Run OCR on regions needing it |
| `ocr_language` | str | `"eng"` | Tesseract language code |
| `ocr_server_url` | str \| None | `None` | Complete HTTP OCR endpoint; no suffix appended |
| `ocr_server_headers` | dict[str, str] \| None | `None` | Server-specific headers, including authentication |
| `tessdata_path` | str \| None | `None` | Path to tessdata directory |
| `max_pages` | int | `1000` | Maximum pages to parse |
| `target_pages` | str \| None | `None` | e.g. `"1-5,10,15-20"` |
| `dpi` | float | `150` | Render DPI (OCR / screenshots) |
| `output_format` | str | `"json"` | `"json"`, `"text"` or `"markdown"`; Markdown is returned in `result.text` |
| `preserve_very_small_text` | bool | `False` | Keep very small text runs |
| `password` | str \| None | `None` | Encrypted PDF password |
| `quiet` | bool | `False` | Suppress progress output |
| `num_workers` | int | CPU−1 | Concurrent OCR workers |

Other useful constructor options:

| Parameter | Default | Meaning |
|---|---|---|
| `image_mode` | `"placeholder"` | Markdown image presentation: `placeholder`, `off`, `embed` |
| `extract_images` | `False` | Extract embedded image bytes/metadata |
| `image_output_dir` | `None` | Save extracted images; requires `extract_images=True` |
| `extract_links` | `True` | Markdown hyperlink syntax |
| `keep_headers_footers` | `False` | Retain repeated headers/footers in Markdown |
| `extract_screenshots` | `False` | Return PNG bytes for parsed pages |
| `continue_on_page_error` | `False` | Return partial pages and `page_errors` after page-level errors |
| `extract_blocks` | `False` | Reading-order layout blocks with boxes |
| `emit_word_boxes` | `False` | Populate `TextItem.words` with word boxes |
| `ocr_failure_fatal` | `True` | Fail when all OCR fails and a sparse page depends on it |
| `pool_size` | `None` | Persistent subprocess count for whole-document parsing |
| `parse_timeout` | `None` | Hard deadline in seconds; requires `pool_size` |

`extract_annotations`, `extract_form_fields`, `extract_structure_tree`,
`extract_vector_graphics`, `extract_text_metadata`, and `include_complexity`
are opt-in booleans, all false by default. Use the
[released constructor](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/packages/python/liteparse/parser.py)
for advanced crop/orientation/document metadata options; do not assume every
API option has a CLI flag.

### `parse(file_data)`

**Input:** file path (`str` / `Path`) or raw document bytes (`bytes`). PDF bytes are the simplest path; supported binary formats are detected for conversion. Named files are preferable when a format is ambiguous.

**Returns:** `ParseResult`

```python
@dataclass
class ParseResult:
    pages: List[ParsedPage]
    text: str              # document text, or Markdown in markdown mode
    total_pages: int       # source count before page selection/cap
    page_errors: List[PageError]  # page_number, message; inspect for partial output

    @property
    def num_pages(self) -> int: ...  # len(pages), not source total

    def get_page(self, page_num: int) -> Optional[ParsedPage]: ...  # 1-indexed
```

```python
@dataclass
class ParsedPage:
    page_num: int
    width: float
    height: float
    text: str
    text_items: List[TextItem]
    markdown: str
    page_label: Optional[str]
```

```python
@dataclass
class TextItem:
    text: str
    x: float
    y: float
    width: float
    height: float
    font_name: Optional[str]
    font_size: Optional[float]
    confidence: Optional[float]   # 0.0–1.0 when from OCR
```

The type sketches show commonly used fields, not complete constructors.

**Raises:** `FileNotFoundError`, `ParseError`, and `ParseTimeoutError` in pool mode.

### `screenshot(file_path, *, page_numbers=None)`

**Input:** path to document (PDF or convertible format).

**Returns:** `List[ScreenshotResult]` with PNG bytes.

```python
@dataclass
class ScreenshotResult:
    page_num: int
    width: int
    height: int
    image_bytes: bytes
```

Non-PDF formats convert through LibreOffice (Office) or bundled image converters. Screenshots return pixel dimensions; text boxes use page coordinates. See `output_formats.md` before overlaying them.

### `get_config()`

Returns resolved `LiteParseConfig` dataclass.

### `search_items(items, phrase, *, case_sensitive=False)`

Search a list of `TextItem` for a phrase that may span multiple items. Returns merged `TextItem` objects with combined bounding boxes.

```python
from liteparse import search_items

matches = search_items(page.text_items, "Figure 1", case_sensitive=False)
```

---

## Process pools and page integrity

In-process PDFium parsing serializes under a process-global lock. `num_workers`
controls OCR concurrency, not parallel PDF parses. A pool provides separate
processes and `parse_timeout` kills/replaces a timed-out worker:

```python
from liteparse import LiteParse

with LiteParse(ocr_enabled=False, pool_size=2, parse_timeout=30, quiet=True) as parser:
    result = parser.parse("document.pdf")
    if result.page_errors:
        raise RuntimeError(f"Partial document: {result.page_errors}")
```

A page cap or explicit `target_pages` is an intentional subset: compare actual
page numbers with the requested range and `result.total_pages`. A nonempty
result is not proof every page was ingested. `is_complex(path_or_bytes)` returns
per-page `needs_ocr`/`reasons` heuristics; it does not certify transcription quality.

---

## TypeScript / Node.js

```typescript
import { LiteParse } from '@llamaindex/liteparse';

const parser = new LiteParse();
const result = await parser.parse('document.pdf');
console.log(result.text);

for (const page of result.pages) {
  console.log(`Page ${page.pageNum}: ${page.textItems.length} items`);
}
```

### Constructor options (camelCase)

| TypeScript | Python equivalent |
|------------|-------------------|
| `ocrEnabled` | `ocr_enabled` |
| `ocrLanguage` | `ocr_language` |
| `ocrServerUrl` | `ocr_server_url` |
| `ocrServerHeaders` | `ocr_server_headers` |
| `outputFormat` | `output_format` |
| `extractImages` / `imageOutputDir` | `extract_images` / `image_output_dir` |
| `poolSize` | `pool_size` |
| `parseTimeoutMs` | `parse_timeout` (Node milliseconds, Python seconds) |
| `tessdataPath` | `tessdata_path` |
| `maxPages` | `max_pages` |
| `targetPages` | `target_pages` |
| `dpi` | `dpi` |
| `preserveVerySmallText` | `preserve_very_small_text` |
| `password` | `password` |
| `quiet` | `quiet` |
| `numWorkers` | `num_workers` |

### Parse from bytes

```typescript
import { readFile } from 'fs/promises';

const pdfBytes = await readFile('document.pdf');
const result = await parser.parse(pdfBytes);
```

### Screenshots

```typescript
const screenshots = parser.screenshot('document.pdf', [1, 2, 3]);
for (const s of screenshots) {
  // s.pageNum, s.width, s.height, s.imageBuffer (PNG)
}
```

Install: `npm i @llamaindex/liteparse@2.15.0` (includes `lit` CLI).

Browser/edge uses the separate `@llamaindex/liteparse-wasm` package; native examples are not browser APIs. Consult its [WASM README](https://github.com/run-llama/liteparse/tree/main/packages/wasm) for runtime-specific requirements (not exercised here).

---

## Rust (library)

```rust
use liteparse::{LiteParse, LiteParseConfig};

let parser = LiteParse::new(LiteParseConfig::default());
let result = parser.parse("document.pdf").await?;
```

Custom OCR: implement `OcrEngine` trait and `.with_ocr_engine(Arc::new(engine))`.

CLI: `cargo install liteparse`

Sources: [Python API](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/packages/python/README.md), [Node API](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/packages/node/README.md), [Rust API](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/crates/liteparse/README.md).

````

<a id="resource-cb4023dc116c455f"></a>

### `references/choosing_a_parser.md`

<!-- embedded-resource: {"path":"references/choosing_a_parser.md","encoding":"utf-8","bytes":1878,"sha256":"12a2c9259fd057b7d981e8941a94f1331a78f38c42eae6bde6d8f1f8c4f75c5a"} -->
````markdown
# Choosing a Document Parser

LiteParse **2.15.0** supports text, JSON and Markdown locally. Do not route away
from it solely because the consumer wants Markdown.

| Need | Suitable path |
|---|---|
| Text boxes, page PNGs, local PDF/Office/image parsing | LiteParse |
| Heuristic Markdown from PDFs or converted Office files | LiteParse; visually inspect complex layouts |
| HTML, EPUB, audio or other formats outside LiteParse's supported inputs | Review the `markitdown` skill and its converter dependencies |
| Merge/split/rotate, watermark or fill PDF forms | A PDF manipulation library such as `pypdf` |
| Local extraction fails on dense tables, handwriting or hard scans | Review LlamaParse cloud capabilities, document-sharing authorization and pricing separately |

LiteParse's HTTP OCR is optional and may send rasterized pages to a remote
server. Its bundled Tesseract can download missing language files. A local
parser therefore does not imply a network-free first run.

For layout-aware RAG, store page number, page dimensions and bounding boxes
alongside text; pair the same pages/settings with screenshots. For Markdown,
use `output_format="markdown"` directly and inspect headings, tables, equations,
units and references. No local heuristic parser guarantees faithful scientific
transcription or chart-data recovery.

The general comparison does not certify another parser's current format matrix
or output fidelity. See its own skill/docs before execution. LlamaParse is a
separate cloud service, not an endpoint or drop-in credential for LiteParse's
HTTP OCR contract.

Reviewed 2026-10-01:
[LiteParse overview](https://developers.llamaindex.ai/liteparse/),
[released LiteParse README](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/README.md),
[LlamaParse overview](https://developers.llamaindex.ai/llamaparse/parse/).

````

<a id="resource-519ee9d08a7b1651"></a>

### `references/cli_reference.md`

<!-- embedded-resource: {"path":"references/cli_reference.md","encoding":"utf-8","bytes":5164,"sha256":"29ea20076e374045d6bbc2219f6c5c946cc322dc43e5c60fa6d9f83a1efce158"} -->
````markdown
# LiteParse CLI Reference (`lit`)

The **`lit`** command ships with `liteparse` (Python), `@llamaindex/liteparse` (npm), and `cargo install liteparse` (Rust). This reference covers the Python-provided 2.15.0 CLI (`lit ... --help` was executed). Node/Rust releases target the same commands, but inspect the installed CLI before copying version-specific flags.

```bash
lit --help
lit parse --help
lit batch-parse --help
lit screenshot --help
```

---

## `lit parse`

Parse a single file or stdin.

```
lit parse [OPTIONS] <file>
```

| Option | Description |
|--------|-------------|
| `-o, --output <file>` | Write output to file (default: stdout) |
| `--format <format>` | `json`, `text`, or `markdown` (default: `text`) |
| `--no-ocr` | Disable OCR |
| `--ocr-language <lang>` | Tesseract language (default: `eng`) |
| `--ocr-server-url <url>` | Complete HTTP OCR endpoint URL (no `/ocr` appended) |
| `--ocr-server-header <header>` | Repeatable `Name: Value` header for HTTP OCR |
| `--tessdata-path <path>` | Tessdata directory; missing files still download |
| `--max-pages <n>` | Max pages (default: 1000) |
| `--target-pages <pages>` | e.g. `1-5,10,15-20` |
| `--dpi <dpi>` | Rendering DPI (default: 150) |
| `--preserve-small-text` | Keep very small text |
| `--password <password>` | Encrypted document password |
| `--num-workers <n>` | Concurrent OCR workers |
| `-q, --quiet` | Suppress progress |
| `-h, --help` | Help |

### Examples

```bash
lit parse document.pdf
lit parse document.pdf --format json -o output.json
lit parse document.pdf --format markdown -o output.md
lit parse document.pdf --target-pages "1-5,10" --no-ocr
lit parse scan.pdf --ocr-language fra --dpi 200
lit parse protected.pdf --password secret
curl -sL https://example.com/paper.pdf | lit parse - -o paper.txt
```

---

Optional parse flags verified from 2.15.0 `--help`:

- `--continue-on-page-error`: report page extraction failures while retaining
  successful pages. Check JSON `page_errors`; text/Markdown errors go to stderr.
- `--image-mode off|placeholder|embed`: Markdown presentation; use
  `--extract-images --image-output-dir images` for actual image files.
- `--no-links`, `--keep-headers-footers`: control Markdown rendering.
- `--extract-blocks`, `--extract-annotations`, `--extract-form-fields`,
  `--extract-structure-tree`, `--extract-vector-graphics`,
  `--extract-text-metadata`, `--extract-xfa-packets`, `--extract-content-bounds`,
  `--complexity`: include optional structured fields in JSON.

These optional extraction flags were source/help-checked; representative block,
image and metadata behavior was smoke-tested, not every document feature.

## `lit batch-parse`

Parse every supported file in a directory.

```
lit batch-parse [OPTIONS] <input-dir> <output-dir>
```

| Option | Description |
|--------|-------------|
| `--format <format>` | `json`, `text`, or `markdown` (default: `text`) |
| `--no-ocr` | Disable OCR |
| `--ocr-language <lang>` | Tesseract language (default: `eng`) |
| `--ocr-server-url <url>` | Complete HTTP OCR endpoint URL |
| `--ocr-server-header <header>` | Repeatable `Name: Value` header for HTTP OCR |
| `--tessdata-path <path>` | Tessdata directory; missing files still download |
| `--max-pages <n>` | Max pages per file (default: 1000) |
| `--dpi <dpi>` | Rendering DPI (default: 150) |
| `--recursive` | Recurse into subdirectories |
| `--extension <ext>` | Only files with extension (e.g. `.pdf`) |
| `--password <password>` | Password for encrypted documents |
| `--num-workers <n>` | Concurrent OCR workers |
| `-q, --quiet` | Suppress progress |
| `-h, --help` | Help |

### Examples

```bash
lit batch-parse ./papers ./parsed
lit batch-parse ./papers ./parsed --format json --recursive
lit batch-parse ./pdfs ./out --extension .pdf --no-ocr
```

Output paths mirror relative input directories with `.txt`, `.json`, or `.md` replacing the input extension. Same-stem files in the same directory can overwrite each other; restrict `--extension .pdf` or use the bundled wrapper, which preserves source suffixes and refuses existing outputs.

---

## `lit screenshot`

Render pages to PNG files.

```
lit screenshot [OPTIONS] <file>
```

| Option | Description |
|--------|-------------|
| `-o, --output-dir <dir>` | Output directory (default: `./screenshots`) |
| `--target-pages <pages>` | Pages to render (e.g. `1,3,5` or `1-5`) |
| `--dpi <dpi>` | Rendering DPI (default: 150) |
| `--password <password>` | Encrypted document password |
| `-q, --quiet` | Suppress progress |
| `-h, --help` | Help |

### Examples

```bash
lit screenshot document.pdf -o ./screenshots
lit screenshot document.pdf --target-pages "1,3,5" --dpi 300
```

---

## Environment variables

| Variable | Description |
|----------|-------------|
| `TESSDATA_PREFIX` | Directory containing Tesseract `.traineddata` files (offline/air-gapped) |

Reviewed 2026-10-01 against [2.15.0 Python CLI source](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/crates/liteparse-python/src/cli.rs) and installed help/output. Native CLI JSON uses `pages[].page` and has no top-level `text`; see `output_formats.md`.

````

<a id="resource-16680716bb55d2d2"></a>

### `references/ocr_and_formats.md`

<!-- embedded-resource: {"path":"references/ocr_and_formats.md","encoding":"utf-8","bytes":6190,"sha256":"406cefd0f561e6a42ec6f7851333edae07f39367498e8b099e05b93140e3d667"} -->
````markdown
# OCR and Supported Input Formats (2.15.0)

## Built-in Tesseract

OCR is enabled by default and runs selectively on sparse pages and embedded
images. `--no-ocr` / `ocr_enabled=False` bypasses it. Tesseract itself is bundled,
but a missing language file triggers a download, even if `tessdata_path` or
`TESSDATA_PREFIX` names a directory. The client performs an unauthenticated GET
of `https://github.com/tesseract-ocr/tessdata_best/raw/main/<code>.traineddata`.

For offline operation, populate **every** requested file before parsing and use
an explicit directory; merely setting that directory does not disable downloads.
`ocr_language="eng+fra"` requires both files. Standard Tesseract codes include
`eng`, `fra`, `deu`, `spa`, `chi_sim`; common two-letter aliases are normalized
by the built-in engine. Language data and download permissions are separate
from installing the package.

```bash
lit parse scan.pdf --ocr-language eng --tessdata-path ./tessdata
lit parse document.pdf --no-ocr
```

Check that `./tessdata/eng.traineddata` exists before the first command. These
commands assume caller-supplied input files; local English OCR was exercised
with already-installed language data, not a network download.

## Optional HTTP OCR

Pass the **complete endpoint URL**, including its path. LiteParse POSTs to the
URL unchanged; it does **not** append `/ocr`:

```bash
lit parse scan.pdf --ocr-server-url http://localhost:8080/ocr --ocr-language en
```

This sends rendered document images to that server. There is no built-in cloud
account, fixed hosted endpoint, or universal auth scheme. A server requiring
credentials can be configured through Python without embedding a secret:

```python
import os
from liteparse import LiteParse

parser = LiteParse(
    ocr_server_url=os.environ["OCR_SERVER_URL"],
    ocr_server_headers={"Authorization": "Bearer " + os.environ["OCR_API_KEY"]},
    ocr_language="en",
    quiet=True,
)
result = parser.parse("scan.pdf")
```

This authentication example is illustrative; configure the header scheme your
server requires. CLI `--ocr-server-header "Name: Value"` is repeatable. Do not
log credentials; command arguments may be visible in process lists.

### Wire contract

- Method: **POST** to the exact configured URL (commonly `/ocr`). No pagination,
  jobs, polling, or separate upload endpoint: each call processes one raster.
- Request: `multipart/form-data`; `file` is PNG bytes named `image.png`, and
  `language` is a string.
- **Language is forwarded unchanged to HTTP OCR.** The standalone API spec
  suggests ISO 639-1 (`en`, `fr`), while LiteParse's default is `eng`. Set a code
  accepted by the server; the HTTP client does not perform the Tesseract alias mapping.
- Response: HTTP 200, `application/json`, with `results` entries containing
  `text`, `bbox` and `confidence`. Empty results are valid.

```json
{
  "results": [{
    "text": "recognized text",
    "bbox": [10, 20, 130, 40],
    "confidence": 0.95
  }]
}
```

Coordinates are top-left-origin image pixels; `[x1,y1,x2,y2]` must have positive
width/height. Optional `polygon` is four `[x,y]` points ordered TL, TR, BR, BL in
the glyphs' upright reading frame, to preserve rotation information.

The client also accepts a worker-style `result` array of `[polygon,text,confidence]`
tuples, but use the standard `results` contract for new servers. Non-2xx HTTP
responses fail. In 2.15.0, transient failures can trigger up to 10 attempts with
60-second per-request timeouts and backoff; 400/401/404 are not retried.
`ocr_failure_fatal=True` (default) fails the parse if all OCR tasks fail and at
least one sparse page depends on OCR. Partial OCR failures may still leave an
incomplete document: compare source pages and extracted content. Python
`pool_size` plus `parse_timeout` can enforce a whole-parse deadline. Request
hedging is opt-in and creates duplicate server work; leave it unset normally.

A loopback test verified exact URL, multipart PNG, language, auth header,
successful result decoding and non-retried 401 handling. This verifies client
transport, not any production OCR service or its recognition quality.

## File conversion

| Input | Examples | Requirement |
|---|---|---|
| PDF | `.pdf` | Native PDFium |
| Word | `.doc`, `.docx`, `.docm`, `.odt`, `.rtf`, `.pages` | LibreOffice |
| Presentations | `.ppt`, `.pptx`, `.pptm`, `.odp`, `.key` | LibreOffice |
| Spreadsheets | `.xls`, `.xlsx`, `.xlsm`, `.xlsb`, `.ods`, `.csv`, `.tsv`, `.numbers` | LibreOffice |
| Images | `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.tif`, `.webp`, `.svg` | Built-in Rust image/resvg/usvg conversion |

Office and image inputs convert to PDF first. **ImageMagick is not required in
2.15.0**, despite stale internal enum names in source. Plain `.txt`/`.md` are not
supported page-layout inputs and cannot be screenshot-rendered. A supported
extension is not a promise that every file or animation/frame is preserved;
check page count and rendering, especially for multi-frame images and Office formats.

LibreOffice must be discoverable by the platform. Typical installation commands
(illustrative; not run as part of this review):

```bash
# macOS
brew install --cask libreoffice
# Ubuntu/Debian
sudo apt-get install libreoffice
# Windows / Chocolatey
choco install libreoffice-fresh
```

On Windows, put LibreOffice's `program` directory on PATH. Font availability,
print areas, pagination and formula caches affect converted output. Validate
scientific symbols and sheet coverage visually rather than equating a successful
conversion with complete extraction.

Sources reviewed 2026-10-01:

- [OCR API specification](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/OCR_API_SPEC.md)
- [HTTP client](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/crates/liteparse/src/ocr/http_simple.rs)
- [Language downloads](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/crates/liteparse/src/ocr/tesseract.rs)
- [Conversion implementation](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/crates/liteparse/src/conversion.rs)

````

<a id="resource-90873d5dfd910fbe"></a>

### `references/output_formats.md`

<!-- embedded-resource: {"path":"references/output_formats.md","encoding":"utf-8","bytes":4744,"sha256":"69478a672bc8312322f6a10484be98029f7ced378b5863be3b12696f2732d97f"} -->
````markdown
# LiteParse 2.15.0 Output Formats

## Text and Markdown

`lit parse document.pdf --format text` produces layout-preserved plain text;
`--format markdown` reconstructs headings, lists, tables and links heuristically.
Python `result.text` contains the selected document output, while each page has
`text` and `markdown` fields. Text items remain available in every output mode.

Markdown's default `image_mode="placeholder"` emits image references, not image
files. Use `extract_images=True, image_output_dir="images"` (CLI
`--extract-images --image-output-dir images`) to save bytes; `image_mode="off"`
removes Markdown references. JSON carries image metadata, never image bytes.

## Native CLI JSON is not the Python object schema

```bash
lit parse document.pdf --format json --no-ocr -o document.json
```

A minimal 2.15.0 native-text result has this shape (illustrative values):

```json
{
  "total_pages": 1,
  "pages": [{
    "page": 1,
    "width": 612.0,
    "height": 792.0,
    "text": "Materials and Methods",
    "text_items": [{
      "text": "Materials and Methods",
      "x": 72.0,
      "y": 120.28,
      "width": 242.76,
      "height": 26.78,
      "font_name": "Helvetica",
      "font_size": 24.0,
      "confidence": 1.0
    }]
  }]
}
```

There is **no top-level `text`** and the page-number key is **`page`**, not
`page_num`. Optional fields may be absent. `total_pages` counts source pages
before selection/capping, not `len(pages)`. When present, CLI `page_errors`
entries use `page` and `message`. Python uses `PageError.page_number`.

`--extract-blocks`, `--extract-annotations`, `--extract-form-fields`,
`--extract-structure-tree`, `--extract-vector-graphics`, and `--complexity` add
opt-in page fields. These can enlarge output substantially. `--extract-text-metadata`
adds rotation and richer glyph/font metadata. Read the
[released serializer](https://github.com/run-llama/liteparse/blob/d3a79177b9e9e570f8c2d9878ace601445fdaf76/crates/liteparse/src/output/json.rs)
for the full schema. npm's CLI also uses snake_case; Node library objects use camelCase.

## Python and the bundled batch wrapper

Python exposes `result.text`, `result.total_pages`, `result.pages`,
`result.page_errors`; page objects expose `page_num`, `text_items`, `text`,
`markdown`, dimensions and optional metadata. `result.num_pages == len(result.pages)`.
`result.get_page(1)` returns `None` if page 1 was not parsed.

The bundled `scripts/batch_parse_dir.py` deliberately emits a compact custom
JSON subset: `text`, `total_pages`, `page_errors`, and pages with `page_num`,
`width`, `height`, `text`, `markdown`, `page_label`, and basic `text_items`.
It excludes image bytes and optional rich metadata. Use native CLI JSON when
that schema or advanced extraction fields are required. The wrapper rejects
partial-page results, page-count truncation and existing output files, reports failures
and exits nonzero. For more than the default 1000 pages, use the native CLI/API
with an explicit `max_pages` and reconcile the returned pages.
It mirrors input subdirectories and appends the output extension to the whole
source name, e.g. `supplement/paper.pdf.json`.

## Boxes, confidence, and validation

- Text-item boxes are `(x, y, width, height)` in top-left page viewport coordinates,
  at 72 units per inch; right/down are positive. Store each page's dimensions.
- For a screenshot of width `Wpx` and height `Hpx`, scale x/width by
  `Wpx / page.width` and y/height by `Hpx / page.height`. Rotations/crops must use
  the same parser settings. Never overlay raw PDF coordinates onto a 150-DPI image.
- HTTP OCR returns `[x1, y1, x2, y2]` in uploaded-image pixels. LiteParse maps
  these into page coordinates and merges native/OCR text.
- A text item may be a multiword span; Python `emit_word_boxes=True` opts into
  `item.words`. The default does not promise per-token boxes.
- Python native-text `confidence` may be `None`; **CLI JSON substitutes 1.0**.
  OCR scores are normalized to 0–1, but are not calibrated probabilities or a
  guarantee of a correct scientific transcription. Confidence alone cannot
  identify OCR provenance.
- Compare requested page numbers with returned pages and inspect `page_errors`.
  Review tables, units, equations and multi-column reading order against PNGs.
  Keep low-confidence source evidence available for review rather than silently
  discarding it from an allegedly complete corpus.

```python
from liteparse import search_items

page = result.get_page(1)
hits = search_items(page.text_items, "Supplementary Table 1") if page else []
for hit in hits:
    print(hit.text, hit.x, hit.y, hit.width, hit.height)
```

Reviewed 2026-10-01 against 2.15.0 source and synthetic PDF/PNG runtime fixtures.

````

<a id="resource-bc64873d9809a3f7"></a>

### `scripts/batch_parse_dir.py`

<!-- embedded-resource: {"path":"scripts/batch_parse_dir.py","encoding":"utf-8","bytes":5710,"sha256":"e6250a342cd756eaf3da155cbfa3684f88cf8eedc476275e62466e299f726b93"} -->
````python
#!/usr/bin/env python3
"""
Batch-parse documents with LiteParse; missing OCR language data may be downloaded.

Usage:
    python batch_parse_dir.py INPUT_DIR OUTPUT_DIR [--format json|text|markdown] [--no-ocr] [--recursive] [--extension .pdf]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, List, Optional

from liteparse import LiteParse, ParseResult

DEFAULT_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".docm",
    ".odt",
    ".rtf",
    ".ppt",
    ".pptx",
    ".pptm",
    ".odp",
    ".xls",
    ".xlsx",
    ".xlsm",
    ".ods",
    ".csv",
    ".tsv",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".tiff",
    ".tif",
    ".webp",
    ".svg",
}


def _text_item_dict(item) -> dict:
    return {
        "text": item.text,
        "x": item.x,
        "y": item.y,
        "width": item.width,
        "height": item.height,
        "font_name": item.font_name,
        "font_size": item.font_size,
        "confidence": item.confidence,
    }


def _result_to_dict(result: ParseResult) -> dict:
    return {
        "text": result.text,
        "total_pages": result.total_pages,
        "page_errors": [
            {"page_number": e.page_number, "message": e.message}
            for e in result.page_errors
        ],
        "pages": [
            {
                "page_num": p.page_num,
                "width": p.width,
                "height": p.height,
                "text": p.text,
                "markdown": p.markdown,
                "page_label": p.page_label,
                "text_items": [_text_item_dict(i) for i in p.text_items],
            }
            for p in result.pages
        ],
    }


def iter_files(
    input_dir: Path,
    *,
    recursive: bool,
    extension: Optional[str],
) -> Iterable[Path]:
    ext_filter = {extension.lower()} if extension else DEFAULT_EXTENSIONS
    pattern = "**/*" if recursive else "*"
    for path in sorted(input_dir.glob(pattern)):
        if path.is_file() and path.suffix.lower() in ext_filter:
            yield path


def parse_one(
    parser: LiteParse,
    file_path: Path,
    output_dir: Path,
    fmt: str,
) -> tuple[bool, str, str]:
    try:
        extensions = {"json": "json", "text": "txt", "markdown": "md"}
        if fmt not in extensions:
            raise ValueError(f"Unsupported output format: {fmt}")
        # Retain the source suffix so report.pdf and report.docx cannot collide.
        out_name = f"{file_path.name}.{extensions[fmt]}"
        out_path = output_dir / out_name
        if out_path.exists():
            raise FileExistsError(f"Output already exists: {out_path}")
        result = parser.parse(file_path)
        if result.page_errors:
            failures = "; ".join(
                f"page {error.page_number}: {error.message}" for error in result.page_errors
            )
            raise ValueError(f"Incomplete extraction: {failures}")
        if len(result.pages) != result.total_pages:
            raise ValueError(
                f"Incomplete extraction: returned {len(result.pages)} of "
                f"{result.total_pages} source pages; check the parser page cap"
            )
        if fmt == "json":
            content = json.dumps(_result_to_dict(result), indent=2, ensure_ascii=False)
        else:
            content = result.text
        output_dir.mkdir(parents=True, exist_ok=True)
        # Exclusive creation also protects against collisions between concurrent runs.
        with out_path.open("x", encoding="utf-8") as output:
            output.write(content)
        return True, str(file_path), f"OK -> {out_name}"
    except Exception as exc:
        return False, str(file_path), str(exc)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Batch-parse documents with LiteParse")
    p.add_argument("input_dir", type=Path, help="Directory of input files")
    p.add_argument("output_dir", type=Path, help="Directory for parsed output")
    p.add_argument(
        "--format",
        choices=("json", "text", "markdown"),
        default="text",
        help="Output format (default: text)",
    )
    p.add_argument("--no-ocr", action="store_true", help="Disable OCR")
    p.add_argument("--recursive", action="store_true", help="Search subdirectories")
    p.add_argument(
        "--extension",
        help="Only process this extension (e.g. .pdf); default: common document/image types",
    )
    p.add_argument("-q", "--quiet", action="store_true", help="Less console output")
    args = p.parse_args(argv)

    if not args.input_dir.is_dir():
        print(f"Input directory not found: {args.input_dir}", file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)

    parser = LiteParse(
        ocr_enabled=not args.no_ocr,
        output_format=args.format,
        quiet=args.quiet,
    )

    files = list(iter_files(args.input_dir, recursive=args.recursive, extension=args.extension))
    if not files:
        print("No matching files found.", file=sys.stderr)
        return 1

    ok, fail = 0, 0
    for fp in files:
        destination = args.output_dir / fp.relative_to(args.input_dir).parent
        success, path, msg = parse_one(parser, fp, destination, args.format)
        if success:
            ok += 1
            if not args.quiet:
                print(f"[OK] {path}: {msg}")
        else:
            fail += 1
            print(f"[FAIL] {path}: {msg}", file=sys.stderr)

    print(f"Done: {ok} succeeded, {fail} failed, {len(files)} total")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

````
