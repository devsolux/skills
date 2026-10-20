---
name: science-communication-infographics
description: "Creates and reviews infographics with Nano Banana 2 via OpenRouter. Use for statistical summaries, timelines, comparisons, processes, and visual explanations with supplied data or optional Sonar research. Supports ten layouts, eight style presets, reference images, and accessible palette starting points."
relations: "design-image-prompt-engineer, science-communication-generate-image, science-communication-scientific-schematics"
metadata:
  category: "science-communication"
  display-name: "Infographics"
  source-file: "science-communication/science-communication-infographics.md"
  updated: "2026-10-20"
  color: "#0F766E"
  vibe: "Creates and reviews infographics with Nano Banana 2 via OpenRouter."
---

# Infographics

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize science-communication-infographics --output /tmp/science-communication-infographics-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Infographics are visual representations of information, data, or knowledge designed to present complex content quickly and clearly. **This skill uses Nano Banana 2 AI for infographic generation with Gemini 3.7 Flash quality review and Perplexity Sonar for research.**

**How it works:**
- (Optional) **Research phase**: Gather candidate facts and source records using Perplexity Sonar Pro
- Describe your infographic in natural language
- Nano Banana 2 generates raster drafts from your content
- **Gemini 3.7 Flash reviews quality** against document-type thresholds
- **Smart iteration**: Regenerates when review requests improvements, within the iteration budget
- Inspect every final image at its intended display size and check claims against sources

**Quality Thresholds by Document Type:**
| Document Type | Threshold | Description |
|---------------|-----------|-------------|
| marketing | 8.5/10 | Marketing materials - must be compelling |
| report | 8.0/10 | Business reports - professional quality |
| presentation | 7.5/10 | Slides, talks - clear and engaging |
| social | 7.0/10 | Social media content |
| internal | 7.0/10 | Internal use |
| draft | 6.5/10 | Working drafts |
| default | 7.5/10 | General purpose |

**Simply describe what you want, and Nano Banana 2 creates it.**

## Quick Start

Install the only runtime dependency in your chosen Python environment (`python -m pip install requests`),
then set `OPENROUTER_API_KEY`. Examples below illustrate CLI usage; paid generation was not
executed during this review. Scripts accept PNG output paths only.

Generate a draft by describing it:

```bash
# Generate a list infographic (default threshold 7.5/10)
python scripts/generate_infographic.py \
  "5 benefits of regular exercise" \
  -o figures/exercise_benefits.png --type list

# Generate for marketing (highest threshold: 8.5/10)
python scripts/generate_infographic.py \
  "Product features comparison" \
  -o figures/product_comparison.png --type comparison --doc-type marketing

# Generate with corporate style
python scripts/generate_infographic.py \
  "Company milestones 2010-2025" \
  -o figures/timeline.png --type timeline --style corporate

# Generate with colorblind-safe palette
python scripts/generate_infographic.py \
  "Heart disease statistics worldwide" \
  -o figures/health_stats.png --type statistical --palette wong

# Generate WITH RESEARCH for accurate, up-to-date data
python scripts/generate_infographic.py \
  "Global AI market size and growth projections" \
  -o figures/ai_market.png --type statistical --research
```

**What happens behind the scenes:**
1. **(Optional) Research**: Perplexity Sonar Pro gathers candidate facts with source annotations
2. **Generation 1**: Nano Banana 2 creates initial infographic following design best practices
3. **Review 1**: **Gemini 3.7 Flash** evaluates quality against document-type threshold
4. **Decision**: Stop when the scored review meets threshold and requests no further changes
5. **If improvements are requested**: Retain content and source context, refine the prompt, regenerate
6. **Repeat**: Until quality meets threshold or the iteration budget is reached; stop on API failure and keep the latest saved draft

**Smart Iteration Benefits:**
- ✅ Saves API calls if first generation is good enough
- ✅ Higher quality standards for marketing materials
- ✅ Faster turnaround for drafts/internal use
- ✅ Appropriate quality for each use case

**Output**: Versioned PNGs plus a review log with models, scores, `quality_met`, and `termination_reason`. A saved image (`success: true`) can still be unreviewed or below threshold. Human factual and visual checks remain required.

## When to Use This Skill

Use the **infographics** skill when:
- Presenting data or statistics in a visual format
- Creating timeline visualizations for project milestones or history
- Explaining processes, workflows, or step-by-step guides
- Comparing options, products, or concepts side-by-side
- Summarizing key points in an engaging visual format
- Creating geographic or map-based data visualizations
- Building hierarchical or organizational charts
- Designing social media content or marketing materials

**Use scientific-schematics instead for:**
- Technical flowcharts and circuit diagrams
- Biological pathways and molecular diagrams
- Neural network architecture diagrams
- CONSORT/PRISMA methodology diagrams

---

## Research Integration

### Automatic Data Gathering (`--research`)

When creating infographics that require accurate, up-to-date data, use the `--research` flag to gather candidate facts and statistics using **Perplexity Sonar Pro**. The script preserves source annotations; it does not independently verify claims or source relevance. For scientific or medical publication, verify primary sources before including the resulting numbers.

```bash
# Research and generate statistical infographic
python scripts/generate_infographic.py \
  "Global renewable energy adoption rates by country" \
  -o figures/renewable_energy.png --type statistical --research

# Research for timeline infographic
python scripts/generate_infographic.py \
  "History of artificial intelligence breakthroughs" \
  -o figures/ai_history.png --type timeline --research

# Research for comparison infographic
python scripts/generate_infographic.py \
  "Electric vehicles vs hydrogen vehicles comparison" \
  -o figures/ev_hydrogen.png --type comparison --research
```

### What Research Provides

The research phase automatically:

1. **Gathers Key Facts**: 5-8 relevant facts and statistics about the topic
2. **Provides Context**: Background information for accurate representation
3. **Requests Data Points**: Numbers with units, populations, denominators, and dates
4. **Preserves Sources**: OpenRouter URL-citation annotations, plus optional provider citation fields
5. **Dates the Request**: Uses the current date while preserving historical event dates

### When to Use Research

**Enable research (`--research`) for:**
- Statistical infographics requiring accurate numbers
- Market data, industry statistics, or trends
- Scientific or medical information
- Current events or recent developments
- Any topic where accuracy is critical

**Skip research for:**
- Simple conceptual infographics
- Internal process documentation
- Topics where you provide all the data in the prompt
- Speed-critical generation

### Research Output

When research is enabled, additional files are created:
- `{name}_research.json` - Research answer and returned source records (when research succeeds)
- Research content and source records remain in generation, review, and refinement prompts
- Failed research is recorded in the review log; generation continues with the supplied prompt

---

## Infographic Types

Ten types are supported via `--type`: `statistical`, `timeline`, `process`, `comparison`,
`list`, `geographic`, `hierarchical`, `anatomical`, `resume`, and `social`. What each is
for, the data shape it expects, and worked prompts are in
[references/infographic_type_catalog.md](#resource-7727b8922b7f2c68) and
[references/infographic_types.md](#resource-a85fbf7d26758049).

## Style Presets

### Industry Styles (`--style`)

| Style | Colors | Best For |
|-------|--------|----------|
| `corporate` | Navy, steel blue, gold | Business reports, finance |
| `healthcare` | Medical blue, cyan, light cyan | Medical, wellness |
| `technology` | Tech blue, slate, violet | Software, data, AI |
| `nature` | Forest green, mint, earth brown | Environmental, organic |
| `education` | Academic blue, light blue, coral | Learning, academic |
| `marketing` | Coral, teal, yellow | Social media, campaigns |
| `finance` | Navy, gold, green/red | Investment, banking |
| `nonprofit` | Warm orange, sage, sand | Social causes, charities |

```bash
# Corporate style
python scripts/generate_infographic.py \
  "Q4 Results" -o q4.png --type statistical --style corporate

# Healthcare style
python scripts/generate_infographic.py \
  "Patient Journey" -o journey.png --type process --style healthcare
```

---

## Colorblind-Safe Palettes

### Available Palettes (`--palette`)

| Palette | Colors | Description |
|---------|--------|-------------|
| `wong` | Seven chromatic colors plus black | Okabe-Ito palette popularized by Wong |
| `ibm` | Ultramarine, indigo, magenta, orange, gold | Legacy five-color preset |
| `tol` | Nine-color muted palette | Categorical data; pale gray reserved for missing data |

```bash
# Wong's colorblind-safe palette
python scripts/generate_infographic.py \
  "Survey results by category" -o survey.png --type statistical --palette wong
```

---

## Smart Iterative Refinement and CLI

The generate-review-refine loop, every command-line option, and configuration are in
[references/iterative_refinement.md](#resource-d8040224fcf35977).

## Prompt Engineering Tips

### Be Specific About Content

✓ **Good prompts** (specific, detailed):
```
"5 benefits of meditation: reduces stress, improves focus, 
better sleep, lower blood pressure, emotional balance"
```

✗ **Avoid vague prompts**:
```
"meditation infographic"
```

### Include Data Points

✓ **Good**:
```
"Synthetic example: market grows from USD 10B (2020) to USD 45B (2025), CAGR 35.1%; label illustrative"
```

✗ **Vague**:
```
"market is growing"
```

### Specify Visual Elements

✓ **Good**:
```
"Timeline showing 5 milestones with icons for each event"
```

---

## API and model contract

Reviewed against OpenRouter documentation and its public model catalogs on 2026-10-01:

- Generation: `google/gemini-3.1-flash-image` (Nano Banana 2), `POST /api/v1/images`,
  `prompt`, `n: 1`, optional `input_references`; reads `data[0].b64_json` and validates
  `media_type`/PNG signature. Gemini endpoints do not advertise `output_format`, so
  the script checks the returned format rather than sending that option.
- Review: `google/gemini-3.7-flash`, `POST /api/v1/chat/completions`, text followed by
  an `image_url` data URL; reads `choices[0].message.content`.
- Research and the Python `web_search()` helper: `perplexity/sonar-pro`, same chat
  endpoint; uses `web_search_options.search_context_size` and preserves
  `message.annotations[].url_citation`. No separate search API or academic-mode
  guarantee is implied.
- All paid calls use bearer authentication with `OPENROUTER_API_KEY`; no automatic
  retries or pagination. Public discovery uses `GET /api/v1/models`,
  `GET /api/v1/images/models`, and each image model's `/endpoints` records.

See the [Image API guide](https://openrouter.ai/docs/guides/overview/multimodal/image-generation),
[image input contract](https://openrouter.ai/docs/guides/overview/multimodal/image-understanding),
[web-search options and citations](https://openrouter.ai/docs/guides/features/plugins/web-search),
and [authentication guide](https://openrouter.ai/docs/api_reference/authentication).
Offline tests cover these payloads and failure paths; catalog availability is not proof of
an authenticated generation or of factual accuracy. Use code-based plotting or GIS when
exact numerical geometry, reproducibility, or map boundaries are essential.

## Reference Files

For detailed guidance, load these reference files:

- **`references/infographic_types.md`**: Extended templates for all 10+ types
- **`references/design_principles.md`**: Visual hierarchy, layout, typography
- **`references/color_palettes.md`**: Full palette specifications

---

## Troubleshooting

### Common Issues

**Problem**: Text in infographic is unreadable
- **Solution**: Reduce text content; use --type to specify layout type

**Problem**: Colors clash or are inaccessible
- **Solution**: Use `--palette wong` for colorblind-safe colors

**Problem**: Quality score too low
- **Solution**: Inspect the critique and retained draft; improve the prompt, then explicitly choose an iteration budget with `--iterations N` (default 3)

**Problem**: Wrong infographic type generated
- **Solution**: Always specify `--type` flag for consistent results

---

## Integration with Other Skills

This skill works synergistically with:

- **scientific-schematics**: For technical diagrams and flowcharts
- **market-research-reports**: Infographics for business reports
- **scientific-slides**: Infographic elements for presentations
- **generate-image**: For non-infographic visual content

---

## Quick Reference Checklist

Before generating:
- [ ] Clear, specific content description
- [ ] Infographic type selected (`--type`)
- [ ] Style appropriate for audience (`--style`)
- [ ] Output path specified (`-o`)
- [ ] API key configured

After generating:
- [ ] Review the generated image
- [ ] Check the review log for scores
- [ ] Compare every number, unit, label, and source in the image against the
  verified input; an AI quality score is not a factual check
- [ ] Supply a short alt description plus a readable data table or long
  description covering the key values and relationships, following
  [W3C guidance for complex images](https://www.w3.org/WAI/tutorials/images/complex/)
- [ ] Regenerate with more specific prompt if needed

---

Use this skill to create professional, accessible, and visually compelling infographics using the power of Nano Banana 2 AI with intelligent quality review.


## Runtime notes

### Environment and dependencies

Requires Python 3.10+ with requests installed, network access, and OPENROUTER_API_KEY for generation, review, or research.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "openclaw": {
    "primaryEnv": "OPENROUTER_API_KEY",
    "envVars": [
      {
        "name": "OPENROUTER_API_KEY",
        "required": false,
        "description": "OpenRouter API key for the skill's LLM-powered steps."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/color_palettes.md`](#resource-8f4dbe25dbb83721)
- [`references/design_principles.md`](#resource-33cba9dc01577eef)
- [`references/infographic_type_catalog.md`](#resource-7727b8922b7f2c68)
- [`references/infographic_types.md`](#resource-a85fbf7d26758049)
- [`references/iterative_refinement.md`](#resource-d8040224fcf35977)
- [`scripts/generate_infographic.py`](#resource-a11619d502170840)
- [`scripts/generate_infographic_ai.py`](#resource-10100de3c676baa4)

<a id="resource-8f4dbe25dbb83721"></a>

### `references/color_palettes.md`

<!-- embedded-resource: {"path":"references/color_palettes.md","encoding":"utf-8","bytes":15030,"sha256":"69046b6d3e2845859d0ecf4fd2f83366bf1d7f929ebb5800b32a5e7ae8c14efb"} -->
````markdown
# Infographic Color Palettes Reference

This reference provides comprehensive color palette options for creating accessible, professional infographics.

---

## Colorblind-Safe Palettes

These palettes are designed to be distinguishable by people with various forms of color vision deficiency.

### Okabe-Ito / Wong Palette (7 Chromatic Colors Plus Black)

The [Okabe-Ito palette](https://jfly.uni-koeln.de/color/), popularized by [Bang Wong](https://doi.org/10.1038/nmeth.1618), provides seven chromatic colors and black. It does not guarantee contrast between every pair.

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Black | `#000000` | 0, 0, 0 | Text, outlines |
| Orange | `#E69F00` | 230, 159, 0 | Primary accent |
| Sky Blue | `#56B4E9` | 86, 180, 233 | Primary data |
| Bluish Green | `#009E73` | 0, 158, 115 | Secondary data |
| Yellow | `#F0E442` | 240, 228, 66 | Highlight |
| Blue | `#0072B2` | 0, 114, 178 | Primary category |
| Vermillion | `#D55E00` | 213, 94, 0 | Alert, emphasis |
| Reddish Purple | `#CC79A7` | 204, 121, 167 | Tertiary data |

**Prompt usage:**
```
"Use Wong's colorblind-safe palette: orange (#E69F00), sky blue (#56B4E9), 
bluish green (#009E73), and blue (#0072B2) for data categories"
```

---

### Legacy IBM Preset (5 Data Colors Plus Optional Neutrals)

The `ibm` CLI preset retains the five historical data colors below. Black, white, and gray are supporting neutrals, not additional categorical colors. Treat this as a legacy preset rather than a current IBM design-system specification.

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Ultramarine | `#648FFF` | 100, 143, 255 | Primary blue |
| Indigo | `#785EF0` | 120, 94, 240 | Secondary |
| Magenta | `#DC267F` | 220, 38, 127 | Accent/Alert |
| Orange | `#FE6100` | 254, 97, 0 | Warning/Highlight |
| Gold | `#FFB000` | 255, 176, 0 | Positive/Success |
| Black | `#000000` | 0, 0, 0 | Text |
| White | `#FFFFFF` | 255, 255, 255 | Background |
| Gray | `#808080` | 128, 128, 128 | Neutral |

**Prompt usage:**
```
"Use IBM colorblind-safe colors: ultramarine (#648FFF), indigo (#785EF0),
magenta (#DC267F), and gold (#FFB000) for visual elements"
```

---

### Okabe-Ito Palette (8 Colors)

Developed by Masataka Okabe and Kei Ito, widely used in scientific publications.

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Black | `#000000` | 0, 0, 0 | Text, primary |
| Orange | `#E69F00` | 230, 159, 0 | Category 1 |
| Sky Blue | `#56B4E9` | 86, 180, 233 | Category 2 |
| Bluish Green | `#009E73` | 0, 158, 115 | Category 3 |
| Yellow | `#F0E442` | 240, 228, 66 | Category 4 |
| Blue | `#0072B2` | 0, 114, 178 | Category 5 |
| Vermillion | `#D55E00` | 213, 94, 0 | Category 6 |
| Reddish Purple | `#CC79A7` | 204, 121, 167 | Category 7 |

**Note:** Identical to Wong's palette - both are industry standards.

---

### Tol's Muted Qualitative Palette (9 Colors)

[Paul Tol's muted scheme](https://sronpersonalpages.nl/~pault/#fig:scheme_muted) contains nine categorical colors; pale gray is reserved for missing data. Gray and black are not extra categories in this scheme.

| Name | Hex | RGB |
|------|-----|-----|
| Indigo | `#332288` | 51, 34, 136 |
| Cyan | `#88CCEE` | 136, 204, 238 |
| Teal | `#44AA99` | 68, 170, 153 |
| Green | `#117733` | 17, 119, 51 |
| Olive | `#999933` | 153, 153, 51 |
| Sand | `#DDCC77` | 221, 204, 119 |
| Rose | `#CC6677` | 204, 102, 119 |
| Wine | `#882255` | 136, 34, 85 |
| Purple | `#AA4499` | 170, 68, 153 |
| Pale Gray (missing data only) | `#DDDDDD` | 221, 221, 221 |

---

## Industry-Specific Palettes

### Corporate/Business

Classic, professional appearance suitable for business reports and presentations.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Navy | `#1E3A5F` | 30, 58, 95 |
| Secondary | Steel Blue | `#4A90A4` | 74, 144, 164 |
| Tertiary | Light Blue | `#A8D5E2` | 168, 213, 226 |
| Accent | Gold | `#F5A623` | 245, 166, 35 |
| Background | Light Gray | `#F5F5F5` | 245, 245, 245 |
| Text | Charcoal | `#333333` | 51, 51, 51 |

**Prompt usage:**
```
"Corporate business color scheme: navy blue (#1E3A5F) primary, 
steel blue (#4A90A4) secondary, gold (#F5A623) accent, 
light gray background, professional clean design"
```

---

### Healthcare/Medical

Trust-inducing, clinical colors appropriate for health-related content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Medical Blue | `#0077B6` | 0, 119, 182 |
| Secondary | Cyan | `#00B4D8` | 0, 180, 216 |
| Tertiary | Light Cyan | `#90E0EF` | 144, 224, 239 |
| Accent | Coral | `#FF6B6B` | 255, 107, 107 |
| Background | White | `#FFFFFF` | 255, 255, 255 |
| Text | Dark Blue | `#023E8A` | 2, 62, 138 |

**Prompt usage:**
```
"Healthcare medical color scheme: medical blue (#0077B6), 
cyan (#00B4D8) accents, coral (#FF6B6B) for emphasis, 
clean clinical white background, professional medical design"
```

---

### Technology/Data

Modern, tech-forward appearance, works well with dark mode.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary Dark | Deep Navy | `#1A1A2E` | 26, 26, 46 |
| Secondary | Navy | `#16213E` | 22, 33, 62 |
| Tertiary | Blue | `#0F3460` | 15, 52, 96 |
| Accent | Electric Blue | `#00D9FF` | 0, 217, 255 |
| Accent 2 | Neon Purple | `#7B2CBF` | 123, 44, 191 |
| Text | White | `#FFFFFF` | 255, 255, 255 |

**Light Mode Alternative:**

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Tech Blue | `#2563EB` | 37, 99, 235 |
| Secondary | Slate | `#475569` | 71, 85, 105 |
| Accent | Violet | `#7C3AED` | 124, 58, 237 |
| Background | Light Gray | `#F8FAFC` | 248, 250, 252 |

**Prompt usage:**
```
"Technology data visualization colors: deep navy (#1A1A2E) background,
electric blue (#00D9FF) and neon purple (#7B2CBF) accents,
modern tech aesthetic, futuristic design"
```

---

### Nature/Environmental

Earth tones and greens for sustainability and environmental topics.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Forest | `#2D6A4F` | 45, 106, 79 |
| Secondary | Green | `#40916C` | 64, 145, 108 |
| Tertiary | Mint | `#95D5B2` | 149, 213, 178 |
| Accent | Earth Brown | `#8B4513` | 139, 69, 19 |
| Background | Cream | `#FAF3E0` | 250, 243, 224 |
| Text | Dark Green | `#1B4332` | 27, 67, 50 |

**Prompt usage:**
```
"Environmental nature color scheme: forest green (#2D6A4F),
mint (#95D5B2), earth brown (#8B4513) accents,
cream background, organic natural design feel"
```

---

### Education/Academic

Friendly yet professional colors for learning content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Academic Blue | `#3D5A80` | 61, 90, 128 |
| Secondary | Light Blue | `#98C1D9` | 152, 193, 217 |
| Tertiary | Cream | `#E0FBFC` | 224, 251, 252 |
| Accent | Coral | `#EE6C4D` | 238, 108, 77 |
| Background | Warm White | `#FEFEFE` | 254, 254, 254 |
| Text | Dark Gray | `#293241` | 41, 50, 65 |

**Prompt usage:**
```
"Education academic color scheme: academic blue (#3D5A80),
light blue (#98C1D9), coral (#EE6C4D) highlights,
warm white background, friendly educational design"
```

---

### Marketing/Creative

Bold, vibrant colors for attention-grabbing content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Coral | `#FF6B6B` | 255, 107, 107 |
| Secondary | Teal | `#4ECDC4` | 78, 205, 196 |
| Tertiary | Yellow | `#FFE66D` | 255, 230, 109 |
| Accent | Purple | `#9B59B6` | 155, 89, 182 |
| Background | White | `#FFFFFF` | 255, 255, 255 |
| Text | Charcoal | `#2C3E50` | 44, 62, 80 |

**Prompt usage:**
```
"Marketing creative colors: vibrant coral (#FF6B6B), teal (#4ECDC4),
yellow (#FFE66D) accents, bold eye-catching design,
modern and energetic feel"
```

---

### Finance/Investment

Conservative, trustworthy appearance for financial content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Navy | `#14213D` | 20, 33, 61 |
| Secondary | Gold | `#FCA311` | 252, 163, 17 |
| Tertiary | Light Gray | `#E5E5E5` | 229, 229, 229 |
| Accent | Green | `#2ECC71` | 46, 204, 113 |
| Accent Negative | Red | `#E74C3C` | 231, 76, 60 |
| Background | White | `#FFFFFF` | 255, 255, 255 |
| Text | Black | `#000000` | 0, 0, 0 |

**Prompt usage:**
```
"Finance investment color scheme: navy (#14213D), gold (#FCA311),
green (#2ECC71) for positive, red (#E74C3C) for negative,
conservative professional design, trustworthy appearance"
```

---

### Creative/Design

Artistic, gradient-friendly palette for creative content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Purple | `#7400B8` | 116, 0, 184 |
| Secondary | Indigo | `#5E60CE` | 94, 96, 206 |
| Tertiary | Blue | `#4EA8DE` | 78, 168, 222 |
| Accent | Cyan | `#48BFE3` | 72, 191, 227 |
| Accent 2 | Pink | `#F72585` | 247, 37, 133 |
| Background | Dark | `#1A1A2E` | 26, 26, 46 |

**Prompt usage:**
```
"Creative design colors: purple (#7400B8) to cyan (#48BFE3) gradient,
pink (#F72585) accents, artistic modern style,
dark background, bold creative aesthetic"
```

---

### Government/Policy

Formal, accessible colors for public sector content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Navy | `#003366` | 0, 51, 102 |
| Secondary | Red | `#CC0000` | 204, 0, 0 |
| Tertiary | Light Blue | `#6699CC` | 102, 153, 204 |
| Neutral | Gray | `#666666` | 102, 102, 102 |
| Background | White | `#FFFFFF` | 255, 255, 255 |
| Text | Black | `#000000` | 0, 0, 0 |

**Prompt usage:**
```
"Government policy colors: navy blue (#003366), red (#CC0000) accents,
light blue (#6699CC) secondary, formal accessible design,
high contrast for readability"
```

---

### Nonprofit/Cause

Warm, human-centered colors for social impact content.

| Role | Name | Hex | RGB |
|------|------|-----|-----|
| Primary | Warm Orange | `#E07A5F` | 224, 122, 95 |
| Secondary | Sage | `#81B29A` | 129, 178, 154 |
| Tertiary | Sand | `#F2CC8F` | 242, 204, 143 |
| Accent | Deep Blue | `#3D405B` | 61, 64, 91 |
| Background | Cream | `#F4F1DE` | 244, 241, 222 |
| Text | Dark | `#333333` | 51, 51, 51 |

**Prompt usage:**
```
"Nonprofit cause colors: warm orange (#E07A5F), sage green (#81B29A),
sand (#F2CC8F), human-centered warm design,
cream background, impactful and welcoming"
```

---

## Gradient Combinations

Pre-defined gradient combinations for modern infographics.

### Sunset Gradient
```
Start: #FF6B6B (Coral)
Middle: #FFA07A (Light Salmon)
End: #FFD93D (Yellow)
Direction: Top to bottom or left to right
```

### Ocean Gradient
```
Start: #0077B6 (Blue)
Middle: #00B4D8 (Cyan)
End: #90E0EF (Light Cyan)
Direction: Top to bottom
```

### Forest Gradient
```
Start: #1B4332 (Dark Green)
Middle: #40916C (Green)
End: #95D5B2 (Mint)
Direction: Bottom to top
```

### Purple Dream Gradient
```
Start: #7400B8 (Purple)
Middle: #5E60CE (Indigo)
End: #48BFE3 (Cyan)
Direction: Left to right
```

### Warm Gold Gradient
```
Start: #F5A623 (Gold)
Middle: #FFC857 (Light Gold)
End: #FFE8A8 (Pale Yellow)
Direction: Top to bottom
```

### Cool Steel Gradient
```
Start: #1E3A5F (Navy)
Middle: #4A90A4 (Steel Blue)
End: #A8D5E2 (Light Blue)
Direction: Left to right
```

**Prompt usage for gradients:**
```
"Use ocean gradient background from blue (#0077B6) to light cyan (#90E0EF),
flowing top to bottom, modern clean design"
```

---

## Contrast Checking

### WCAG 2.2 Requirements

See [text contrast](https://www.w3.org/TR/WCAG22/#contrast-minimum) and
[non-text contrast](https://www.w3.org/TR/WCAG22/#non-text-contrast). Ratios below
are computed from the stated sRGB hex colors; actual rendered colors must be checked.

| Contrast Ratio | Requirement |
|----------------|-------------|
| 4.5:1 | Normal text (under 18pt) |
| 3:1 | Large text (18pt+ or 14pt bold) |
| 3:1 | Essential graphical objects and UI components against adjacent colors, subject to WCAG exceptions |

### Common Safe Combinations

**On White Background (#FFFFFF):**
| Text Color | Hex | Contrast Ratio |
|------------|-----|----------------|
| Black | `#000000` | 21.0:1 ✓ |
| Dark Gray | `#333333` | 12.6:1 ✓ |
| Navy | `#1E3A5F` | 11.5:1 ✓ |
| Dark Green | `#1B4332` | 11.1:1 ✓ |
| Dark Blue | `#0072B2` | 5.2:1 ✓ |
| Medium Gray | `#666666` | 5.7:1 ✓ |
| Red | `#CC0000` | 5.9:1 ✓ |

**On Dark Background (#1A1A2E):**
| Text Color | Hex | Contrast Ratio |
|------------|-----|----------------|
| White | `#FFFFFF` | 17.1:1 ✓ |
| Light Gray | `#E5E5E5` | 13.5:1 ✓ |
| Light Cyan | `#90E0EF` | 11.4:1 ✓ |
| Yellow | `#F0E442` | 12.9:1 ✓ |
| Light Blue | `#56B4E9` | 7.4:1 ✓ |

### Colors to Avoid Together

These combinations have poor contrast or are problematic for colorblind users:

- Red and Green (most common colorblindness)
- Blue and Purple (hard to distinguish)
- Light green and Yellow (low contrast)
- Red and Orange (similar hues)
- Blue and Gray (can be confused)
- Pink and Gray (similar values)

---

## Quick Reference: Color Prompt Phrases

Copy-paste these phrases into your prompts:

### By Mood

```
"Warm and inviting color palette with oranges, yellows, and cream"
"Cool professional color palette with blues, grays, and navy"
"Bold and energetic colors with bright accents on white background"
"Soft and calming pastel color scheme"
"High contrast black and white with single accent color"
"Earth tones with greens, browns, and natural colors"
```

### By Industry

```
"Corporate business colors: navy, gray, gold accents"
"Healthcare professional colors: blue, teal, white, clean clinical feel"
"Technology modern colors: dark background with neon blue accents"
"Environmental green color scheme with natural earth tones"
"Educational friendly colors: blue, coral, cream, approachable design"
"Financial conservative colors: navy, gold, high trust appearance"
```

### By Accessibility

```
"Colorblind-safe palette using Wong's recommended colors"
"High contrast color scheme meeting WCAG accessibility standards"
"Distinct colors that work in grayscale"
"IBM colorblind-safe palette for data visualization"
"Colors with patterns and labels for accessibility"
```

---

## Testing Your Colors

### Online Tools

1. **Contrast Checkers:**
   - WebAIM Contrast Checker: https://webaim.org/resources/contrastchecker/
   - Coolors Contrast Checker: https://coolors.co/contrast-checker

2. **Colorblind Simulators:**
   - Coblis: https://www.color-blindness.com/coblis-color-blindness-simulator/
   - Sim Daltonism (Mac app)
   - Color Oracle (Desktop app)

3. **Palette Generators:**
   - Coolors: https://coolors.co/
   - Adobe Color: https://color.adobe.com/
   - Paletton: https://paletton.com/

### Quick Grayscale Test

Convert the infographic to grayscale as one diagnostic. Distinguishability alone does not establish accessibility: check color-vision simulations, actual contrast, direct labels, and a complete text alternative. An image model may not reproduce the requested hex colors exactly.

---

Use these palettes as starting points, adjusting as needed for your specific content and brand requirements. Always test for accessibility before finalizing.

````

<a id="resource-33cba9dc01577eef"></a>

### `references/design_principles.md`

<!-- embedded-resource: {"path":"references/design_principles.md","encoding":"utf-8","bytes":19483,"sha256":"0dc8a21eac0a524eeac8c0d9e503949a19c922a37cbbb70350801e2e5e2c5f82"} -->
````markdown
# Infographic Design Principles

This reference covers the fundamental design principles for creating effective, professional infographics.

---

## Visual Hierarchy

Visual hierarchy guides the viewer's eye through your infographic in a deliberate order, ensuring key information is seen first.

### The Hierarchy Pyramid

1. **Primary Elements** (Seen First)
   - Headlines and titles
   - Large numbers or key statistics
   - Hero images or main illustrations
   - Call-to-action elements

2. **Secondary Elements** (Seen Second)
   - Subheadings and section titles
   - Charts and graphs
   - Icons and visual markers
   - Key supporting text

3. **Tertiary Elements** (Seen Last)
   - Body text and descriptions
   - Legends and labels
   - Source citations
   - Fine print and footnotes

### Creating Hierarchy

**Size**: Larger elements attract attention first
- Headlines: 200-300% larger than body text
- Key stats: Make numbers 2-4x larger than labels
- Important icons: 1.5-2x larger than supporting icons

**Color**: Bright and contrasting colors draw the eye
- Use accent colors sparingly for emphasis
- Reserve the brightest color for the most important element
- Use muted colors for supporting information

**Position**: Top-left and center are seen first
- Place most important content at top or center
- Supporting details toward bottom or edges
- Reading flow: top-to-bottom, left-to-right (in Western cultures)

**Contrast**: High contrast elements stand out
- Dark on light or light on dark for key text
- Colored elements against neutral backgrounds
- Borders and shadows to lift key elements

**White Space**: Isolation draws attention
- Surround important elements with space
- Don't crowd key information
- Use spacing to group related items

---

## Layout Patterns

### F-Pattern Layout

Best for: Text-heavy infographics, lists, articles

```
┌─────────────────────────────────────┐
│ ████████████████████████████████████│  ← Top horizontal scan
├─────────────────────────────────────┤
│ █████████████████                   │  ← Second horizontal scan
├─────────────────────────────────────┤
│ █████                               │
│ █████                               │  ← Vertical scan down left
│ █████                               │
│ █████                               │
└─────────────────────────────────────┘
```

**Application:**
- Place headline across full width at top
- Important subhead on second line
- Key content aligned to left
- Less critical content on right

### Z-Pattern Layout

Best for: Minimal content, landing pages, single-message infographics

```
┌─────────────────────────────────────┐
│ ●────────────────────────────────→ ●│  ← Start top-left, scan right
├─────────────────────────────────────┤
│      ╲                              │
│        ╲                            │  ← Diagonal scan
│          ╲                          │
├─────────────────────────────────────┤
│ ●────────────────────────────────→ ●│  ← Bottom left to right
└─────────────────────────────────────┘
```

**Application:**
- Logo/headline top-left
- Key visual top-right
- Diagonal eye movement through center
- Call-to-action bottom-right

### Single Column Layout

Best for: Mobile-friendly, scrolling content, process infographics

```
┌───────────────┐
│    HEADER     │
├───────────────┤
│   Section 1   │
├───────────────┤
│   Section 2   │
├───────────────┤
│   Section 3   │
├───────────────┤
│   Section 4   │
├───────────────┤
│    FOOTER     │
└───────────────┘
```

**Application:**
- Vertical scrolling content
- Step-by-step processes
- Timeline infographics
- Mobile-first design

### Multi-Column Layout

Best for: Comparisons, feature lists, complex data

```
┌─────────────────────────────────────┐
│           HEADER/TITLE              │
├──────────────┬──────────────────────┤
│   Column 1   │      Column 2        │
│   --------   │      --------        │
│   Content    │      Content         │
│   Content    │      Content         │
│   Content    │      Content         │
├──────────────┴──────────────────────┤
│            FOOTER                   │
└─────────────────────────────────────┘
```

**Application:**
- Side-by-side comparisons
- Pros and cons lists
- Feature matrices
- Two categories of information

### Grid Layout

Best for: Multiple equal-weight items, statistics, icon grids

```
┌─────────────────────────────────────┐
│           HEADER/TITLE              │
├───────────┬───────────┬─────────────┤
│   Item 1  │   Item 2  │   Item 3    │
├───────────┼───────────┼─────────────┤
│   Item 4  │   Item 5  │   Item 6    │
├───────────┼───────────┼─────────────┤
│   Item 7  │   Item 8  │   Item 9    │
├───────────┴───────────┴─────────────┤
│            FOOTER                   │
└─────────────────────────────────────┘
```

**Application:**
- Multiple statistics (2x2, 3x3, 2x3 grids)
- Icon collections
- Feature highlights
- Team member displays

### Modular/Card Layout

Best for: Varied content types, flexible information, modern designs

```
┌─────────────────────────────────────┐
│           HEADER/TITLE              │
├───────────────────┬─────────────────┤
│                   │      Card 2     │
│     Card 1        ├─────────────────┤
│     (large)       │      Card 3     │
├───────────────────┼─────────────────┤
│      Card 4       │      Card 5     │
└───────────────────┴─────────────────┘
```

**Application:**
- Mixed content types
- Varied importance levels
- Modern dashboard style
- Magazine-style layouts

---

## The 60-40 Heuristic

An optional composition starting point, not a scientific optimum or accessibility criterion:

- **60% Visual Elements**: Icons, charts, illustrations, images, shapes
- **40% Text Content**: Headlines, labels, descriptions, data

### Why This Matters

- Too much text: Feels like a document, not an infographic
- Too many visuals: Lacks substance and clarity
- Right balance: Engaging AND informative

### Applying the Rule

**Visual Elements (60%)**
- Charts and graphs
- Icons and symbols
- Illustrations
- Photos
- Decorative shapes
- Color blocks
- Lines and connectors

**Text Elements (40%)**
- Headlines and titles
- Subheadings
- Data labels
- Brief descriptions
- Source citations
- Calls to action

---

## White Space (Negative Space)

White space is the empty area between and around elements. It's not wasted space—it's a design tool.

### Functions of White Space

1. **Improves Readability**: Gives eyes rest between content
2. **Creates Focus**: Isolated elements attract attention
3. **Groups Content**: Related items appear connected
4. **Adds Elegance**: Premium feel to design
5. **Reduces Clutter**: Prevents overwhelming viewers

### White Space Guidelines

**Margins**: Space around the entire infographic
- Minimum 5-10% of width/height
- More margin = more premium feel
- Consistent on all sides

**Padding**: Space inside elements (boxes, cards)
- Minimum equal to text line height
- More padding for important elements
- Consistent within similar elements

**Gaps**: Space between elements
- Related items: Small gaps (8-16px)
- Unrelated items: Large gaps (24-48px)
- Sections: Largest gaps (48-72px)

**Line Spacing**: Space between lines of text
- Body text: 1.4-1.6x font size
- Headlines: 1.1-1.3x font size
- Lists: 1.5-2x font size

---

## Typography

### Font Selection

**Sans-Serif Fonts** (Recommended for Infographics)
- Clean, modern appearance
- Better screen readability
- Professional feel
- Examples: Arial, Helvetica, Open Sans, Roboto, Montserrat

**Serif Fonts** (Use Sparingly)
- Traditional, authoritative feel
- Good for headlines in formal contexts
- Examples: Georgia, Times New Roman, Playfair Display

**Display Fonts** (Headlines Only)
- High impact for titles
- NOT for body text
- Examples: Impact, Bebas Neue, Oswald

### Font Pairing Rules

1. **Maximum 2-3 fonts** per infographic
2. **Contrast is key**: Pair different styles (serif + sans-serif)
3. **Establish roles**: One for headlines, one for body, one for accents
4. **Maintain consistency**: Same font for same purpose throughout

**Safe Pairings:**
- Montserrat (headlines) + Open Sans (body)
- Playfair Display (headlines) + Roboto (body)
- Bebas Neue (headlines) + Lato (body)
- Oswald (headlines) + Source Sans Pro (body)

### Font Sizes

| Element | Size Range | Weight |
|---------|------------|--------|
| Main Title | 36-72pt | Bold |
| Section Headers | 24-36pt | Bold/Semi-bold |
| Subheadings | 18-24pt | Semi-bold |
| Body Text | 12-16pt | Regular |
| Captions/Labels | 10-14pt | Regular/Light |
| Fine Print | 8-10pt | Light |

### Typography Best Practices

1. **Left-align body text** (easier to read than centered)
2. **Center-align headlines** (for impact)
3. **Limit line length** to 45-75 characters
4. **Use bold sparingly** for emphasis
5. **Avoid all caps** for body text (hard to read)
6. **ALL CAPS acceptable** for short headlines/labels
7. **Maintain contrast** between text and background (4.5:1 minimum)

---

## Story Structure

Every effective infographic tells a story with three parts:

### 1. Introduction (Hook)

**Purpose**: Grab attention, establish topic

**Elements:**
- Compelling headline
- Eye-catching hero visual
- Key statistic or question
- Topic introduction

**Best Practices:**
- Make it impossible to ignore
- Promise value ("Learn how to...")
- Create curiosity
- 10-15% of total space

### 2. Body (Content)

**Purpose**: Deliver the main information

**Elements:**
- Data and statistics
- Step-by-step content
- Comparisons and analysis
- Supporting visuals

**Best Practices:**
- Logical flow (chronological, importance, or categorical)
- Clear section breaks
- Balance visuals and text
- 70-80% of total space

### 3. Conclusion (Takeaway)

**Purpose**: Summarize, call to action

**Elements:**
- Key takeaway or summary
- Call to action
- Source citations
- Branding/attribution

**Best Practices:**
- Reinforce main message
- Clear next step for viewer
- Don't introduce new information
- 10-15% of total space

---

## Alignment and Grids

### Grid Systems

Use invisible grids to align elements consistently:

**Column Grid** (Most Common)
- 2, 3, 4, or 6 columns
- Elements span one or more columns
- Gutters (gaps) between columns
- Creates orderly, professional look

**Modular Grid**
- Columns + rows = modules
- More flexibility for varied content
- Good for complex layouts
- Dashboard-style designs

### Alignment Types

**Left Alignment**
- Most common for text
- Creates strong left edge
- Easy to scan
- Professional appearance

**Center Alignment**
- Good for headlines
- Creates symmetry
- Use sparingly for text
- Works for single elements

**Right Alignment**
- Rarely used for primary content
- Good for numbers in tables
- Can feel unusual in Western design
- Use intentionally

### Alignment Best Practices

1. **Pick one primary alignment** and stick to it
2. **Align related elements** to the same edge or center
3. **Use invisible grid lines** for consistency
4. **Avoid random placement**—everything should align to something
5. **Create visual connections** through alignment

---

## Color Usage

### Color Functions in Infographics

1. **Establish hierarchy**: Bright colors for important items
2. **Group related items**: Same color = same category
3. **Create contrast**: Distinguish between elements
4. **Evoke emotions**: Colors carry psychological meaning
5. **Reinforce brand**: Consistent with brand identity

### Color Distribution

**60-30-10 Rule:**
- **60%** Dominant color (background, large areas)
- **30%** Secondary color (supporting elements)
- **10%** Accent color (highlights, CTAs)

### Color Psychology

| Color | Association | Best For |
|-------|-------------|----------|
| Blue | Trust, professionalism, calm | Corporate, tech, healthcare |
| Green | Growth, nature, money | Environmental, finance, health |
| Red | Urgency, energy, passion | Alerts, sales, food |
| Orange | Friendly, confident, creative | CTAs, youth brands |
| Yellow | Optimism, caution, attention | Highlights, warnings |
| Purple | Luxury, creativity, wisdom | Premium brands, education |
| Black | Sophistication, power, elegance | Luxury, formal |
| White | Clean, simple, space | Backgrounds, breathing room |

### Contrast Requirements

For accessibility ([WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/)):
- **Normal text**: 4.5:1 contrast ratio minimum
- **Large text** (18pt+ or 14pt+ bold): 3:1 contrast ratio minimum
- **Meaningful graphical objects and UI components**: 3:1 against adjacent colors (see WCAG exceptions)

Tools to check contrast:
- WebAIM Contrast Checker
- Coolors Contrast Checker
- Adobe Color Accessibility Tools

---

## Icon Usage

### Icon Styles

**Line Icons** (Outline)
- Clean, modern look
- Work well at small sizes
- Best for minimal designs
- Consistent line weight important

**Filled Icons** (Solid)
- Bolder visual impact
- Good for quick recognition
- Work well as focal points
- More accessible at small sizes

**Illustrated Icons**
- More personality and uniqueness
- Higher visual weight
- Best for playful designs
- May not scale well

### Icon Best Practices

1. **Use one style consistently** throughout the infographic
2. **Ensure recognizability**—icons should be immediately understood
3. **Maintain consistent size** for icons at the same hierarchy level
4. **Add labels** when icon meaning isn't 100% clear
5. **Match visual weight** of icons to surrounding elements
6. **Consider color** carefully—single color often cleaner
7. **Avoid icon overload**—not everything needs an icon

### Icon Size Guidelines

| Context | Recommended Size |
|---------|------------------|
| Hero/Feature icon | 64-128px |
| Section icon | 32-48px |
| List item icon | 24-32px |
| Inline icon | 16-24px |

---

## Data Visualization Best Practices

### Choosing Chart Types

| Data Type | Best Chart |
|-----------|------------|
| Comparison (few items) | Bar chart |
| Comparison (many items) | Horizontal bar |
| Parts of a whole | Pie/donut chart |
| Trend over time | Line chart |
| Distribution | Histogram |
| Relationship | Scatter plot |
| Geographic | Map/choropleth |
| Hierarchy | Treemap |
| Quantitative flows | Sankey diagram |
| Sequential process | Labeled steps and arrows |

### Chart Best Practices

1. **Label everything**: Axes, data points, legends
2. **Start Y-axis at zero** for bar charts (avoid misleading)
3. **Limit pie slices** to 5-7 maximum
4. **Use consistent colors** for same categories across charts
5. **Remove chart junk**: No 3D effects, minimal gridlines
6. **Highlight key data**: Use color to emphasize important points

### Number Presentation

- **Large numbers**: Use abbreviations (1.2M, not 1,200,000)
- **Percentages**: Include % symbol, one decimal max
- **Comparisons**: Use consistent units and precision
- **Context**: Always provide reference points ("2x industry average")

---

## Accessibility Considerations

### Visual Accessibility

1. **Color alone shouldn't convey meaning**
   - Add patterns, labels, or shapes
   - Works for colorblind users

2. **Sufficient contrast**
   - 4.5:1 for normal text
   - 3:1 for large text and graphics

3. **Text size**
   - Inspect at the intended print or display size
   - Font-size requests in image prompts do not guarantee rendered size or readability

4. **Don't rely on color legends**
   - Label data directly when possible

### Colorblind-Safe Design

- Use colorblind-safe palettes (see color_palettes.md)
- Test with colorblindness simulators
- Add patterns or textures for differentiation
- Use labels and direct annotation

### Reading Accessibility

- Clear hierarchy and flow
- Concise text
- Simple language
- Adequate spacing
- Logical reading order

---

## Quality Checklist

Before finalizing your infographic, verify:

### Layout
- [ ] Clear visual hierarchy
- [ ] Consistent alignment (grid-based)
- [ ] Adequate white space
- [ ] Logical reading flow
- [ ] Balanced composition

### Typography
- [ ] Maximum 2-3 fonts used
- [ ] Readable font sizes
- [ ] Sufficient text contrast
- [ ] Consistent styling for same elements
- [ ] Left-aligned body text

### Color
- [ ] Color distribution supports the message
- [ ] Colorblind-safe palette
- [ ] Sufficient contrast (4.5:1 text)
- [ ] Consistent color meanings
- [ ] Not overwhelming

### Content
- [ ] Clear story structure (intro, body, conclusion)
- [ ] Visual/text balance supports comprehension
- [ ] Key message is prominent
- [ ] Data is accurate and sourced
- [ ] Call to action included

### Icons and Graphics
- [ ] Consistent icon style
- [ ] Appropriate sizes
- [ ] Recognizable meanings
- [ ] Not overused

### Accessibility
- [ ] Works in grayscale
- [ ] Patterns/labels supplement color
- [ ] Readable at intended size
- [ ] Logical flow without visual cues
- [ ] Short alt text plus a data table or long description with all essential values and relationships

---

Use these principles as a foundation, adapting as needed for your specific content and audience.

````

<a id="resource-7727b8922b7f2c68"></a>

### `references/infographic_type_catalog.md`

<!-- embedded-resource: {"path":"references/infographic_type_catalog.md","encoding":"utf-8","bytes":5123,"sha256":"29e69e7a827b3d51de18de1199636192af2cd7d42a2916a7ff7043073cf2360a"} -->
````markdown
# Infographic Type Catalog

All ten types with their `--type` value, what each is for, the data shape it expects, and
worked prompts: statistical, timeline, process, comparison, list, geographic,
hierarchical, anatomical, resume, and social.

Commands below are illustrative and were not sent to paid APIs during review.
Replace sample numerical claims with verified, dated sources and units. Supply exact
charts/maps as references when scientific geometry matters.

## Infographic Types

### 1. Statistical/Data-Driven (`--type statistical`)

Best for: Presenting numbers, percentages, survey results, and quantitative data.

**Key Elements:** Charts (bar, pie, line, donut), large numerical callouts, data comparisons, trend indicators.

```bash
python scripts/generate_infographic.py \
  "Synthetic survey of 1000 respondents: 680 use the internet (68%), \
   respondent regions A 53%, B 15%, C 20%, D 12%; label all data synthetic" \
  -o figures/internet_stats.png --type statistical --style technology
```

---

### 2. Timeline (`--type timeline`)

Best for: Historical events, project milestones, company history, evolution of concepts.

**Key Elements:** Chronological flow, date markers, event nodes, connecting lines.

```bash
python scripts/generate_infographic.py \
  "History of AI: 1950 Turing Test, 1956 Dartmouth Conference, \
   1997 Deep Blue, 2016 AlphaGo, 2022 ChatGPT" \
  -o figures/ai_history.png --type timeline --style technology
```

---

### 3. Process/How-To (`--type process`)

Best for: Step-by-step instructions, workflows, procedures, tutorials.

**Key Elements:** Numbered steps, directional arrows, action icons, clear flow.

```bash
python scripts/generate_infographic.py \
  "How to start a podcast: 1. Choose your niche, 2. Plan content, \
   3. Set up equipment, 4. Record episodes, 5. Publish and promote" \
  -o figures/podcast_process.png --type process --style marketing
```

---

### 4. Comparison (`--type comparison`)

Best for: Product comparisons, pros/cons, before/after, option evaluation.

**Key Elements:** Side-by-side layout, matching categories, check/cross indicators.

```bash
python scripts/generate_infographic.py \
  "Electric vs Gas Cars: Fuel cost (lower vs higher), \
   Maintenance (less vs more), Range (improving vs established)" \
  -o figures/ev_comparison.png --type comparison --style nature
```

---

### 5. List/Informational (`--type list`)

Best for: Tips, facts, key points, summaries, quick reference guides.

**Key Elements:** Numbered or bulleted points, icons, clear hierarchy.

```bash
python scripts/generate_infographic.py \
  "7 Habits of Highly Effective People: Be Proactive, \
   Begin with End in Mind, Put First Things First, Think Win-Win, \
   Seek First to Understand, Synergize, Sharpen the Saw" \
  -o figures/habits.png --type list --style corporate
```

---

### 6. Geographic (`--type geographic`)

Best for: Regional data, demographics, location-based statistics, global trends.

**Key Elements:** Map visualization, color coding, data overlays, legend.

```bash
python scripts/generate_infographic.py \
  "Synthetic renewable electricity shares: fictional Region A 80%, Region B 60%, \
   Region C 40%, Region D 20%; percent of annual generation; label hypothetical" \
  -o figures/renewable_map.png --type geographic --style nature
```

---

### 7. Hierarchical/Pyramid (`--type hierarchical`)

Best for: Organizational structures, priority levels, importance ranking.

**Key Elements:** Pyramid or tree structure, distinct levels, size progression.

```bash
python scripts/generate_infographic.py \
  "Maslow's Hierarchy: Physiological, Safety, Love/Belonging, \
   Esteem, Self-Actualization" \
  -o figures/maslow.png --type hierarchical --style education
```

---

### 8. Anatomical/Visual Metaphor (`--type anatomical`)

Best for: Explaining complex systems using familiar visual metaphors.

**Key Elements:** Central metaphor image, labeled parts, connection lines.

```bash
python scripts/generate_infographic.py \
  "Business as a human body: Brain=Leadership, Heart=Culture, \
   Arms=Sales, Legs=Operations, Skeleton=Systems" \
  -o figures/business_body.png --type anatomical --style corporate
```

---

### 9. Resume/Professional (`--type resume`)

Best for: Personal branding, CVs, portfolio highlights, professional achievements.

**Key Elements:** Photo area, skills visualization, timeline, contact info.

```bash
python scripts/generate_infographic.py \
  "UX Designer resume: Skills - User Research 95%, Wireframing 90%, \
   Prototyping 85%. Experience - 2020-2022 Junior, 2022-2025 Senior" \
  -o figures/resume.png --type resume --style technology
```

---

### 10. Social Media (`--type social`)

Best for: Instagram, LinkedIn, Twitter/X posts, shareable graphics.

**Key Elements:** Bold headline, minimal text, maximum impact, vibrant colors.

```bash
python scripts/generate_infographic.py \
  "Save Water: Fix leaks, monitor use, and follow local conservation guidance. \
   Tips: shorter showers, fix leaks, full loads only" \
  -o figures/water_social.png --type social --style marketing
```

---

````

<a id="resource-a85fbf7d26758049"></a>

### `references/infographic_types.md`

<!-- embedded-resource: {"path":"references/infographic_types.md","encoding":"utf-8","bytes":28943,"sha256":"8c299327c6868b7df8eda6dc76d36d41deca873b284ca6e4daca34af3a44975a"} -->
````markdown
# Infographic Types Reference Guide

This reference provides extended templates, examples, and prompt patterns for each infographic type.
All example commands are illustrative and were not sent to paid generation APIs during review.
Numerical samples are layout inputs, not verified current facts: replace them with sourced
values, units, denominators, geography, and dates before producing a factual infographic.
For exact plots or maps, render with plotting/GIS tools and use the result as reference.

---

## 1. Statistical/Data-Driven Infographics

### Purpose
Present quantitative data, statistics, survey results, and numerical comparisons in an engaging visual format.

### Visual Elements
- **Bar charts**: Horizontal or vertical for comparisons
- **Pie/donut charts**: For proportions and percentages
- **Line charts**: For trends over time
- **Large number callouts**: Highlight key statistics
- **Icons**: Represent categories visually
- **Progress bars**: Show percentages or completion

### Layout Patterns
- **Single-stat hero**: One large number with supporting context
- **Multi-stat grid**: 3-6 statistics in a grid layout
- **Chart-centric**: Large visualization with supporting text
- **Comparison bars**: Side-by-side bar comparisons

### Prompt Templates

**Single Statistic Hero:**
```
Statistical infographic featuring one key statistic about [TOPIC]:
Main stat: [LARGE NUMBER] [UNIT/CONTEXT]
Supporting context: [2-3 sentences explaining the significance]
Large bold number in center, supporting text below,
relevant icon or illustration, [COLOR] accent color,
clean minimal design, white background.
```

**Multi-Statistic Grid:**
```
Statistical infographic presenting [TOPIC] data:
Stat 1: [NUMBER] [LABEL] (icon: [ICON])
Stat 2: [NUMBER] [LABEL] (icon: [ICON])
Stat 3: [NUMBER] [LABEL] (icon: [ICON])
Stat 4: [NUMBER] [LABEL] (icon: [ICON])
2x2 grid layout, large bold numbers, small icons above each,
[COLOR SCHEME], modern clean typography, white background.
```

**Chart-Focused:**
```
Statistical infographic with [CHART TYPE] showing [TOPIC]:
Data points: [VALUE 1], [VALUE 2], [VALUE 3], [VALUE 4]
Labels: [LABEL 1], [LABEL 2], [LABEL 3], [LABEL 4]
Large [bar/pie/donut] chart as main element,
title at top, legend below chart, [COLOR SCHEME],
data labels on chart, clean professional design.
```

### Example Prompts

**Synthetic Clinic Operations (layout example):**
```bash
python scripts/generate_infographic.py \
  "Illustrative clinic operations, synthetic data: 100 scheduled visits; \
   80 completed, 15 rescheduled, 5 canceled. Show counts and percentages, \
   label denominator 100 scheduled visits, label data synthetic, \
   blue and gray medical design, white background" \
  --output figures/clinic_operations.png --type statistical
```

**Business Metrics:**
```bash
python scripts/generate_infographic.py \
  "Statistical infographic for Q4 business results: \
   Revenue: USD 2.4M (+15% YoY), Customers: 12,500 (+22%), \
   NPS Score: 78 (+8 points), Retention: 94%. \
   4-stat grid with upward arrow indicators for growth, \
   bar chart showing quarterly trend, \
   navy blue and gold corporate color scheme, \
   professional business design, white background" \
  --output figures/q4_metrics.png --type statistical
```

---

## 2. Timeline Infographics

### Purpose
Display events, milestones, or developments in chronological order.

### Visual Elements
- **Timeline axis**: Horizontal or vertical line
- **Date markers**: Years, months, or specific dates
- **Event nodes**: Circles, icons, or images at each point
- **Description boxes**: Brief text for each event
- **Connecting elements**: Lines, arrows, or paths

### Layout Patterns
- **Horizontal timeline**: Left-to-right progression
- **Vertical timeline**: Top-to-bottom progression
- **Winding/snake timeline**: S-curve for many events
- **Circular timeline**: For cyclical or repeating events

### Prompt Templates

**Horizontal Timeline:**
```
Horizontal timeline infographic showing [TOPIC] from [START YEAR] to [END YEAR]:
[YEAR 1]: [EVENT 1] - [brief description]
[YEAR 2]: [EVENT 2] - [brief description]
[YEAR 3]: [EVENT 3] - [brief description]
[YEAR 4]: [EVENT 4] - [brief description]
Left-to-right timeline with circular nodes for each event,
connecting line between nodes, icons above each node,
[COLOR] gradient from past to present, date labels below,
clean modern design, white background.
```

**Vertical Timeline:**
```
Vertical timeline infographic showing [TOPIC]:
Top (earliest): [YEAR] - [EVENT]
Middle events: [YEAR] - [EVENT], [YEAR] - [EVENT]
Bottom (latest): [YEAR] - [EVENT]
Top-to-bottom flow, alternating left-right event boxes,
central vertical line connecting all events,
circular nodes with dates, [COLOR SCHEME],
professional clean design, white background.
```

**Project Milestone Timeline:**
```
Project timeline infographic for [PROJECT NAME]:
Phase 1: [DATES] - [MILESTONE] (status: complete)
Phase 2: [DATES] - [MILESTONE] (status: in progress)
Phase 3: [DATES] - [MILESTONE] (status: upcoming)
Phase 4: [DATES] - [MILESTONE] (status: planned)
Gantt-style horizontal bars, color-coded by status,
green for complete, yellow for in progress, gray for upcoming,
project name header, clean professional design.
```

### Example Prompts

**Technology Evolution:**
```bash
python scripts/generate_infographic.py \
  "Horizontal timeline infographic: Evolution of Mobile Phones \
   1983: First mobile phone (Motorola DynaTAC), \
   1992: First smartphone (IBM Simon), \
   2007: iPhone launches touchscreen era, \
   2010: First 4G networks, \
   2019: First 5G phones, \
   2023: Foldable phones mainstream. \
   Phone icons evolving at each node, gradient from gray (old) to blue (new), \
   connecting timeline arrow, year labels, clean tech design" \
  --output figures/mobile_evolution.png --type timeline
```

**Company History:**
```bash
python scripts/generate_infographic.py \
  "Vertical timeline infographic: Our Company Journey \
   2010: Founded in garage with 2 employees, \
   2012: First major client signed, \
   2015: Reached 100 employees, \
   2018: IPO on NASDAQ, \
   2022: Expanded to 30 countries, \
   2025: 10,000 employees worldwide. \
   Milestone icons for each event, alternating left-right layout, \
   blue and gold corporate colors, growth trajectory feel, \
   professional business design" \
  --output figures/company_history.png --type timeline
```

---

## 3. Process/How-To Infographics

### Purpose
Explain step-by-step procedures, workflows, instructions, or methodologies.

### Visual Elements
- **Numbered steps**: Clear sequence indicators
- **Arrows/connectors**: Show flow and direction
- **Action icons**: Illustrate each step
- **Brief descriptions**: Concise action text
- **Start/end indicators**: Clear beginning and conclusion

### Layout Patterns
- **Vertical cascade**: Steps flow top-to-bottom
- **Horizontal flow**: Left-to-right progression
- **Circular process**: Steps form a cycle
- **Branching flow**: Decision points with alternatives

### Prompt Templates

**Linear Process:**
```
Process infographic: How to [ACCOMPLISH GOAL]
Step 1: [ACTION] - [brief explanation] (icon: [ICON])
Step 2: [ACTION] - [brief explanation] (icon: [ICON])
Step 3: [ACTION] - [brief explanation] (icon: [ICON])
Step 4: [ACTION] - [brief explanation] (icon: [ICON])
Step 5: [ACTION] - [brief explanation] (icon: [ICON])
Numbered circles connected by arrows, icons for each step,
[VERTICAL/HORIZONTAL] flow, [COLOR SCHEME],
clear step labels, clean instructional design, white background.
```

**Circular Process:**
```
Circular process infographic showing [CYCLE NAME]:
Step 1: [ACTION] leads to
Step 2: [ACTION] leads to
Step 3: [ACTION] leads to
Step 4: [ACTION] returns to Step 1
Circular arrangement with arrows forming a cycle,
icons at each point, step numbers, [COLOR SCHEME],
continuous flow design, white background.
```

**Decision Flowchart:**
```
Decision flowchart infographic for [SCENARIO]:
Start: [INITIAL QUESTION]
If Yes: [PATH A] → [OUTCOME A]
If No: [PATH B] → [OUTCOME B]
Diamond shapes for decisions, rectangles for actions,
arrows connecting all elements, [COLOR SCHEME],
clear yes/no labels, flowchart style, white background.
```

### Example Prompts

**Recipe Process:**
```bash
python scripts/generate_infographic.py \
  "Process infographic: How to Make Perfect Coffee \
   Step 1: Grind fresh beans (coffee grinder icon), \
   Step 2: Heat water to 200°F (thermometer icon), \
   Step 3: Add 2 tablespoons per 6 oz water (measuring spoon icon), \
   Step 4: Brew for 4 minutes (timer icon), \
   Step 5: Serve and enjoy (coffee cup icon). \
   Vertical flow with large numbered circles, \
   brown and cream coffee color scheme, \
   arrows between steps, cozy design feel" \
  --output figures/coffee_process.png --type process
```

**Onboarding Workflow:**
```bash
python scripts/generate_infographic.py \
  "Process infographic: New Employee Onboarding \
   Day 1: Welcome orientation and paperwork (clipboard icon), \
   Week 1: Meet your team and set up workspace (people icon), \
   Week 2: Training and system access (laptop icon), \
   Week 3: Shadow senior colleagues (handshake icon), \
   Week 4: First independent project (checkmark icon). \
   Horizontal timeline flow with milestones, \
   teal and coral corporate colors, \
   professional HR design style" \
  --output figures/onboarding_process.png --type process
```

---

## 4. Comparison Infographics

### Purpose
Compare two or more options, products, concepts, or choices side by side.

### Visual Elements
- **Split layout**: Clear division between options
- **Matching rows**: Same categories for fair comparison
- **Check/cross marks**: Quick visual indicators
- **Rating systems**: Stars, bars, or numbers
- **Headers**: Clear identification of each option

### Layout Patterns
- **Two-column split**: Left vs Right
- **Table format**: Rows and columns
- **Venn diagram**: Overlapping comparisons
- **Feature matrix**: Multi-option comparison grid

### Prompt Templates

**Two-Option Comparison:**
```
Comparison infographic: [OPTION A] vs [OPTION B]
Header: [OPTION A] on left | [OPTION B] on right
Row 1 - [CATEGORY 1]: [A VALUE] | [B VALUE]
Row 2 - [CATEGORY 2]: [A VALUE] | [B VALUE]
Row 3 - [CATEGORY 3]: [A VALUE] | [B VALUE]
Row 4 - [CATEGORY 4]: [A VALUE] | [B VALUE]
Row 5 - [CATEGORY 5]: [A VALUE] | [B VALUE]
Split layout with [COLOR A] for left, [COLOR B] for right,
icons for each option header, checkmarks for advantages,
clean symmetrical design, white background.
```

**Multi-Option Matrix:**
```
Comparison matrix infographic: [TOPIC]
Options: [OPTION 1], [OPTION 2], [OPTION 3]
Feature 1: [✓/✗ for each]
Feature 2: [✓/✗ for each]
Feature 3: [✓/✗ for each]
Feature 4: [✓/✗ for each]
Table layout with colored headers for each option,
checkmarks and X marks in cells, [COLOR SCHEME],
clean grid design, white background.
```

**Pros and Cons:**
```
Pros and Cons infographic for [TOPIC]:
Pros (left side, green):
- [PRO 1]
- [PRO 2]
- [PRO 3]
Cons (right side, red):
- [CON 1]
- [CON 2]
- [CON 3]
Split layout with green left side, red right side,
thumbs up icon for pros, thumbs down for cons,
balanced visual weight, white background.
```

### Example Prompts

**Software Comparison:**
```bash
python scripts/generate_infographic.py \
  "Comparison infographic: Hypothetical Tool A vs Tool B \
   Pricing: A costs USD 10/month, B costs USD 20/month, \
   Integrations: A supports 3 example tools, B supports 5, \
   Video calls: A unavailable, B available, \
   File storage: A 5GB, B 10GB, \
   Label all features and prices fictional. \
   Purple left side (A), blue right side (B), \
   logos at top, feature comparison rows, \
   checkmarks for strengths, modern tech design" \
  --output figures/slack_vs_teams.png --type comparison
```

**Study Design Comparison:**
```bash
python scripts/generate_infographic.py \
  "Comparison infographic: Two illustrative study plans. \
   Plan A: 4 sites, 200 participants, 12-week follow-up. \
   Plan B: 2 sites, 100 participants, 24-week follow-up. \
   Label all values hypothetical; show identical comparison rows, \
   blue and orange colors, clear units, no efficacy claims" \
  --output figures/study_comparison.png --type comparison
```

---

## 5. List/Informational Infographics

### Purpose
Present tips, facts, key points, or information in an organized, scannable format.

### Visual Elements
- **Numbers or bullets**: Clear list indicators
- **Icons**: Visual representation of each point
- **Brief text**: Concise descriptions
- **Header**: Topic introduction
- **Consistent styling**: Uniform treatment of all items

### Layout Patterns
- **Vertical list**: Standard top-to-bottom
- **Two-column list**: For longer lists
- **Icon grid**: Icons with labels below
- **Cards**: Each point in a card/box

### Prompt Templates

**Numbered List:**
```
List infographic: [NUMBER] [TOPIC]
1. [POINT 1] - [brief explanation] (icon: [ICON])
2. [POINT 2] - [brief explanation] (icon: [ICON])
3. [POINT 3] - [brief explanation] (icon: [ICON])
4. [POINT 4] - [brief explanation] (icon: [ICON])
5. [POINT 5] - [brief explanation] (icon: [ICON])
Large numbers in circles, icons next to each point,
brief text descriptions, [COLOR SCHEME],
vertical layout with spacing, white background.
```

**Tips Format:**
```
Tips infographic: [NUMBER] Tips for [TOPIC]
Tip 1: [TIP] (lightbulb icon)
Tip 2: [TIP] (star icon)
Tip 3: [TIP] (checkmark icon)
Tip 4: [TIP] (target icon)
Tip 5: [TIP] (rocket icon)
Colorful tip boxes or cards, icons for each tip,
[COLOR SCHEME], engaging friendly design,
header at top, white background.
```

**Facts Format:**
```
Facts infographic: [NUMBER] Facts About [TOPIC]
Fact 1: [INTERESTING FACT]
Fact 2: [INTERESTING FACT]
Fact 3: [INTERESTING FACT]
Fact 4: [INTERESTING FACT]
Fact 5: [INTERESTING FACT]
Speech bubble or card style for each fact,
relevant icons, [COLOR SCHEME],
educational engaging design, white background.
```

### Example Prompts

**Productivity Tips:**
```bash
python scripts/generate_infographic.py \
  "List infographic: 7 Productivity Tips for Remote Workers \
   1. Create a dedicated workspace (desk icon), \
   2. Set regular working hours (clock icon), \
   3. Take scheduled breaks (coffee icon), \
   4. Use noise-canceling headphones (headphones icon), \
   5. Batch similar tasks together (stack icon), \
   6. Limit social media during work (phone icon), \
   7. End each day with tomorrow's plan (checklist icon). \
   Large colorful numbers, icons beside each tip, \
   teal and orange color scheme, friendly modern design" \
  --output figures/remote_work_tips.png --type list
```

**Project Checklist:**
```bash
python scripts/generate_infographic.py \
  "List infographic: Five checks before sharing a research figure. \
   1. Verify values, 2. Label units, 3. Cite sources, \
   4. Inspect readability, 5. Add an accessible text description. \
   Numbered cards, teal and orange accents, white background" \
  --output figures/figure_checklist.png --type list
```

---

## 6. Geographic/Map-Based Infographics

### Purpose
Display location-based data, regional statistics, or geographic trends.

### Visual Elements
- **Map visualization**: World, country, or region
- **Color coding**: Data intensity by region
- **Data callouts**: Key statistics for regions
- **Legend**: Color scale explanation
- **Labels**: Region or country names

### Layout Patterns
- **Full map**: Map as primary element
- **Map with sidebar**: Data summary alongside
- **Regional focus**: Zoomed map section
- **Multi-map**: Several maps showing different data

### Prompt Templates

**World Map Data:**
```
Geographic infographic showing [TOPIC] globally:
Highest: [REGION/COUNTRY] - [VALUE]
Medium: [REGIONS] - [VALUE RANGE]
Lowest: [REGION/COUNTRY] - [VALUE]
World map with color-coded countries,
[DARK COLOR] for highest values, [LIGHT COLOR] for lowest,
legend showing color scale, key statistics callout,
clean cartographic design, light gray background.
```

**Country/Region Focus:**
```
Geographic infographic showing [TOPIC] in [COUNTRY/REGION]:
Region 1: [VALUE]
Region 2: [VALUE]
Region 3: [VALUE]
Map of [COUNTRY/REGION] with color-coded areas,
data labels for key regions, [COLOR] gradient,
legend with value scale, clean map design.
```

### Example Prompts

**Global Data:**
```bash
python scripts/generate_infographic.py \
  "Geographic infographic: Hypothetical Renewable Electricity Share (synthetic data) \
   Region A 80%, Region B 60%, Region C 40%, \
   Region D 30%, Region E 20%, Region F 10%, \
   Percent of annual electricity generation; all regions fictional. \
   Schematic fictional region map with green gradient coloring, \
   darker green for higher adoption, \
   legend showing percentage scale, \
   key country callouts with percentages, \
   clean modern cartographic style" \
  --output figures/renewable_map.png --type geographic
```

**US Regional:**
```bash
python scripts/generate_infographic.py \
  "Geographic infographic: Hypothetical Jobs Survey by Region (synthetic data) \
   Region A: 35% of 1000 surveyed jobs, \
   Region B: 25%, \
   Region C: 22%, \
   Region D: 18%; label all data hypothetical. \
   Schematic map of four fictional regions, \
   percentage labels on each region, \
   blue and purple tech color scheme, \
   legend showing job concentration, \
   professional business design" \
  --output figures/tech_jobs_map.png --type geographic
```

---

## 7. Hierarchical/Pyramid Infographics

### Purpose
Show levels of importance, organizational structures, or ranked information.

### Visual Elements
- **Pyramid shape**: Triangle with levels
- **Level labels**: Clear tier identification
- **Size progression**: Larger at base, smaller at top
- **Color progression**: Gradient or distinct colors per level
- **Icons**: Optional for each level

### Layout Patterns
- **Traditional pyramid**: Wide base, narrow top
- **Inverted pyramid**: Narrow base, wide top
- **Org chart**: Tree structure
- **Stacked blocks**: Square levels

### Prompt Templates

**Classic Pyramid:**
```
Hierarchical pyramid infographic: [TOPIC]
Top (Level 1 - most important/rare): [ITEM]
Level 2: [ITEM]
Level 3: [ITEM]
Level 4: [ITEM]
Base (Level 5 - foundation/most common): [ITEM]
Triangle pyramid with 5 horizontal sections,
[COLOR] gradient from [TOP COLOR] to [BASE COLOR],
labels on each tier, icons optional,
clean geometric design, white background.
```

**Organizational Hierarchy:**
```
Organizational chart infographic for [ORGANIZATION]:
Top: [CEO/LEADER]
Level 2: [VPs/DIRECTORS] (3-4 boxes)
Level 3: [MANAGERS] (6-8 boxes)
Level 4: [TEAM LEADS] (multiple boxes)
Tree structure flowing down, connecting lines between levels,
[COLOR SCHEME], professional corporate design,
role titles in boxes, white background.
```

### Example Prompts

**Project Hierarchy:**
```bash
python scripts/generate_infographic.py \
  "Hierarchical infographic: A hypothetical research project. \
   Top: Research question. Middle: Three work packages. \
   Base: Data collection, analysis, and validation tasks. \
   Show containment and labels; areas do not encode quantities. \
   Blue and orange palette, clear hierarchy, white background" \
  --output figures/project_hierarchy.png --type hierarchical
```

**Energy Pyramid:**
```bash
python scripts/generate_infographic.py \
  "Hierarchical pyramid infographic: Ecological Energy Pyramid \
   Top: Apex predators (eagles, wolves) - smallest, \
   Level 2: Secondary consumers (snakes, foxes), \
   Level 3: Primary consumers (rabbits, deer), \
   Base: Producers (plants, algae) - largest. \
   Triangle pyramid with animal silhouettes, \
   green gradient from base to top, \
   energy flow arrows on side, \
   scientific educational design" \
  --output figures/energy_pyramid.png --type hierarchical
```

---

## 8. Anatomical/Visual Metaphor Infographics

### Purpose
Explain complex systems using familiar visual metaphors (bodies, machines, trees, etc.).

### Visual Elements
- **Central metaphor image**: The main visual (body, tree, machine)
- **Labeled parts**: Components identified
- **Callout lines**: Connecting labels to parts
- **Descriptions**: Explanations for each part
- **Color coding**: Different parts in different colors

### Layout Patterns
- **Central image with callouts**: Labels pointing to parts
- **Exploded view**: Parts separated but arranged
- **Cross-section**: Inside view of metaphor
- **Before/after**: Metaphor in different states

### Prompt Templates

**Body Metaphor:**
```
Anatomical infographic using human body to explain [TOPIC]:
Brain represents [CONCEPT] - [explanation]
Heart represents [CONCEPT] - [explanation]
Hands represent [CONCEPT] - [explanation]
Feet represent [CONCEPT] - [explanation]
Human body silhouette with labeled callouts,
[COLOR SCHEME], clean medical illustration style,
connecting lines to descriptions, white background.
```

**Machine Metaphor:**
```
Anatomical infographic using machine/engine to explain [TOPIC]:
Fuel tank represents [CONCEPT]
Engine represents [CONCEPT]
Wheels represent [CONCEPT]
Steering represents [CONCEPT]
Machine illustration with labeled components,
callout lines and descriptions, [COLOR SCHEME],
technical illustration style, white background.
```

### Example Prompts

**Business as Body:**
```bash
python scripts/generate_infographic.py \
  "Anatomical infographic: A Business is Like a Human Body \
   Brain = Leadership and strategy (makes decisions), \
   Heart = Company culture (pumps energy), \
   Arms = Sales and marketing (reaches out), \
   Legs = Operations (keeps moving forward), \
   Skeleton = Systems and processes (provides structure). \
   Human body silhouette in blue, \
   labeled callout boxes for each part, \
   professional corporate design, white background" \
  --output figures/business_body.png --type anatomical
```

**Computer as House:**
```bash
python scripts/generate_infographic.py \
  "Anatomical infographic: Computer as a House \
   CPU = The brain/office (processes information), \
   RAM = The desk (temporary workspace), \
   Hard Drive = The filing cabinet (long-term storage), \
   GPU = The entertainment room (handles visuals), \
   Motherboard = The foundation (connects everything). \
   House illustration with cutaway view, \
   labeled rooms matching computer parts, \
   blue and gray tech colors, educational style" \
  --output figures/computer_house.png --type anatomical
```

---

## 9. Resume/Professional Infographics

### Purpose
Present professional information, skills, experience, and achievements visually.

### Visual Elements
- **Photo/avatar section**: Personal branding
- **Skills visualization**: Bars, charts, ratings
- **Timeline**: Career progression
- **Contact icons**: Email, phone, social
- **Achievement badges**: Certifications, awards

### Layout Patterns
- **Single column**: Vertical flow
- **Two column**: Info left, skills right
- **Header focus**: Large header with photo
- **Modular**: Distinct sections/cards

### Prompt Templates

**Professional Resume:**
```
Resume infographic for [NAME], [PROFESSION]:
Photo area: Circular avatar placeholder
Skills: [SKILL 1] 90%, [SKILL 2] 85%, [SKILL 3] 75%
Experience: [YEAR-YEAR] [ROLE] at [COMPANY], [YEAR-YEAR] [ROLE] at [COMPANY]
Education: [DEGREE] from [INSTITUTION]
Contact: Email, LinkedIn, Portfolio icons
Professional photo area at top, horizontal skill bars,
timeline for experience, [COLOR SCHEME],
modern professional design, white background.
```

### Example Prompts

**Designer Resume:**
```bash
python scripts/generate_infographic.py \
  "Resume infographic for a Graphic Designer: \
   Circular avatar placeholder at top, \
   Skills with colored bars: Adobe Suite 95%, UI/UX 90%, Branding 85%, Motion 75%. \
   Experience timeline: 2018-2020 Junior Designer at Agency X, \
   2020-2023 Senior Designer at Studio Y, 2023-Present Creative Director at Company Z. \
   Education: BFA Graphic Design. \
   Contact icons row at bottom. \
   Coral and teal color scheme, creative modern design" \
  --output figures/designer_resume.png --type resume
```

---

## 10. Social Media/Interactive Infographics

### Purpose
Create shareable, engaging content optimized for social media platforms.

### Visual Elements
- **Bold headlines**: Attention-grabbing text
- **Minimal text**: Quick to read
- **Vibrant colors**: Stand out in feeds
- **Central visual**: Eye-catching image or icon
- **Call to action**: Engagement prompt

### Layout Patterns
- **Square format**: Instagram, Facebook
- **Vertical format**: Pinterest, Stories
- **Carousel**: Multi-slide series
- **Quote card**: Impactful statement focus

### Illustrative Canvas Sizes (not API guarantees)

These are common layout examples, not a statement of current platform upload rules.
Check the destination platform before delivery; the script does not enforce pixel dimensions.
- **Instagram Square**: 1080x1080px
- **Instagram Portrait**: 1080x1350px
- **Twitter/X**: 1200x675px
- **LinkedIn**: 1200x627px
- **Pinterest**: 1000x1500px

### Prompt Templates

**Social Quote Card:**
```
Social media infographic: Inspirational quote
Quote: "[QUOTE TEXT]"
Attribution: - [AUTHOR]
Large quotation marks, centered quote text,
author name below, [COLOR SCHEME],
Instagram square format, bold typography,
solid gradient background.
```

**Quick Stats Social:**
```
Social media infographic: [TOPIC] in Numbers
Headline: [ATTENTION-GRABBING HEADLINE]
Stat 1: [BIG NUMBER] [CONTEXT]
Stat 2: [BIG NUMBER] [CONTEXT]
Call to action: [CTA]
Bold numbers, minimal text, [COLOR SCHEME],
vibrant engaging design, social media optimized,
Instagram square format.
```

### Example Prompts

**Inspirational Quote:**
```bash
python scripts/generate_infographic.py \
  "Social media infographic quote card: \
   Quote: 'The best time to plant a tree was 20 years ago. \
   The second best time is now.' \
   Attribution: Chinese Proverb. \
   Large decorative quotation marks, centered text, \
   gradient background from deep green to teal, \
   tree silhouette illustration, Instagram square format, \
   modern inspirational design" \
  --output figures/tree_quote.png --type social
```

**Engagement Stats:**
```bash
python scripts/generate_infographic.py \
  "Social media infographic: Email Marketing Stats \
   Headline: Example Campaign (Synthetic Data) \
   Stat 1: 40% open rate in a hypothetical test, \
   Stat 2: 5% click rate among 1000 synthetic delivered messages, \
   Call to action: Double tap if you're an email marketer! \
   Bold colorful numbers, envelope icons, \
   purple and yellow vibrant colors, \
   Instagram square format, engaging design" \
  --output figures/email_stats_social.png --type social
```

---

## Style Variations by Industry

### Corporate/Business Style
- Colors: Navy, gray, gold accents
- Typography: Clean sans-serif (Arial, Helvetica)
- Design: Minimal, professional, structured
- Elements: Charts, icons, clean lines

### Healthcare/Medical Style
- Colors: Blue, teal, green, white
- Typography: Clear, readable
- Design: Trust-inducing, clean, clinical
- Elements: Medical icons, anatomy, research imagery

### Technology/Data Style
- Colors: Dark backgrounds, neon accents, blue/purple
- Typography: Modern sans-serif, monospace for data
- Design: Futuristic, clean, dark mode friendly
- Elements: Circuit patterns, data visualizations, glows

### Education/Academic Style
- Colors: Neutral tones, soft blues, warm accents
- Typography: Readable, slightly traditional
- Design: Organized, clear hierarchy, accessible
- Elements: Books, lightbulbs, graduation icons

### Marketing/Creative Style
- Colors: Bold, vibrant, trendy combinations
- Typography: Mix of display and body fonts
- Design: Eye-catching, dynamic, playful
- Elements: Abstract shapes, gradients, illustrations

---

## Prompt Modifiers Reference

Add these modifiers to any prompt to adjust style:

### Design Style
- "clean minimal design"
- "modern professional design"
- "flat design with bold colors"
- "hand-drawn illustration style"
- "3D isometric style"
- "vintage retro style"
- "corporate business style"
- "playful friendly design"

### Color Instructions
- "[color] and [color] color scheme"
- "monochromatic [color] palette"
- "colorblind-safe palette"
- "warm/cool color tones"
- "high contrast design"
- "muted pastel colors"
- "bold vibrant colors"

### Layout Instructions
- "vertical layout"
- "horizontal layout"
- "centered composition"
- "asymmetrical balance"
- "grid-based layout"
- "flowing organic layout"

### Background Options
- "white background"
- "light gray background"
- "dark background"
- "gradient background from [color] to [color]"
- "subtle pattern background"
- "solid [color] background"

---

Use these templates and examples as starting points, then customize for your specific needs.

````

<a id="resource-d8040224fcf35977"></a>

### `references/iterative_refinement.md`

<!-- embedded-resource: {"path":"references/iterative_refinement.md","encoding":"utf-8","bytes":4078,"sha256":"aae2adf75c60419323792f8b7f19dcc24695aa3aeaff04084416e0ccfa22ef31"} -->
````markdown
# Smart Iterative Refinement

The generate-review-refine loop, the command-line reference, and configuration.

## Smart Iterative Refinement

The diagram below shows the successful review path. If generation fails, the loop stops
without replaying the paid call; the latest saved draft is retained. If review produces
no usable score or verdict, the loop stops with quality unverified. A verdict requesting
changes can trigger refinement even without a score. A saved PNG is not a factual check.

### How It Works

```text
Generate PNG with Nano Banana 2
    -> Review with Gemini 3.7 Flash
    -> Score meets target AND no improvements requested?
       YES: retain PNG, quality_met=true
       NO: refine prompt while budget remains
           (otherwise retain draft, quality_met=false)
```

### Quality Review Criteria

Gemini 3.7 Flash evaluates each infographic on:

1. **Visual Hierarchy & Layout** (0-2 points)
   - Clear visual hierarchy
   - Logical reading flow
   - Balanced composition

2. **Typography & Readability** (0-2 points)
   - Readable text
   - Bold headlines
   - No overlapping

3. **Data Visualization** (0-2 points)
   - Prominent numbers
   - Clear charts/icons
   - Proper labels

4. **Color & Accessibility** (0-2 points)
   - Professional colors
   - Sufficient contrast
   - Colorblind-friendly

5. **Overall Impact** (0-2 points)
   - Professional appearance
   - Free of visual bugs
   - Achieves communication goal

### Review Log

Each generation produces a JSON review log:
```json
{
  "user_prompt": "5 benefits of exercise...",
  "infographic_type": "list",
  "style": "healthcare",
  "doc_type": "marketing",
  "quality_threshold": 8.5,
  "iterations": [
    {
      "iteration": 1,
      "image_path": "figures/exercise_v1.png",
      "score": 8.7,
      "needs_improvement": false,
      "critique": "SCORE: 8.7\nSTRENGTHS:..."
    }
  ],
  "final_score": 8.7,
  "quality_met": true,
  "termination_reason": "quality_met",
  "image_model": "google/gemini-3.1-flash-image",
  "review_model": "google/gemini-3.7-flash",
  "early_stop": true,
  "early_stop_reason": "Quality score 8.7 meets threshold 8.5"
}
```

---

## Command-Line Reference

```bash
python scripts/generate_infographic.py [OPTIONS] PROMPT

Arguments:
  PROMPT                    Description of the infographic content

Options:
  -o, --output PATH         Output .png path (required)
  -t, --type TYPE           Infographic type preset
  -s, --style STYLE         Industry style preset
  -p, --palette PALETTE     Colorblind-safe palette
  -b, --background COLOR    Background color (default: white)
  --doc-type TYPE           Document type for quality threshold
  --iterations N            Positive generation-attempt budget (default: 3)
  -r, --research           Gather candidate facts with Sonar Pro
  --context-image PATH     Reference image; repeat up to 14 times
  --api-key KEY             OpenRouter API key
  -v, --verbose             Verbose output
  --list-options            List all available options
```

`success` means a draft was saved. `quality_met` is true only for a usable score at or
above the target with no requested improvements. `termination_reason` is `quality_met`,
`review_unavailable`, `max_iterations`, or `generation_failed`. Even a passing score
requires source, spelling, number, geometry, contrast, and accessibility checks.

`--context-image` supports local PNG, JPEG, GIF, and WebP references, sent as base64
`input_references` to the Image API. Up to 14 references are supported by the currently
reviewed Gemini providers; the script sends one output request per iteration. Generated
PNG dimensions are provider-selected: a requested pixel size written in a prompt is not
an API-enforced size. Inspect the actual artifact before print or platform delivery.

### List All Options

```bash
python scripts/generate_infographic.py --list-options
```

---

## Configuration

### API Key Setup

Set your OpenRouter API key:
```bash
export OPENROUTER_API_KEY='your_api_key_here'
```

Get an API key at: https://openrouter.ai/keys

---

````

<a id="resource-a11619d502170840"></a>

### `scripts/generate_infographic.py`

<!-- embedded-resource: {"path":"scripts/generate_infographic.py","encoding":"utf-8","bytes":12059,"sha256":"c70c52ee56921bf941edd17168cb90aa57373fa7c34ff7f8360fc8fa9df21b99"} -->
````python
#!/usr/bin/env python3
"""
Generate professional infographics using Nano Banana 2.

This script generates infographics with smart iterative refinement:
- Uses Nano Banana 2 (Gemini 3.1 Flash Image) for generation
- Uses Gemini 3.7 Flash for quality review
- Only regenerates if quality is below threshold
- Supports 10 infographic types and industry style presets

Usage:
    python generate_infographic.py "5 benefits of exercise" -o benefits.png --type list
    python generate_infographic.py "Company history 2010-2025" -o timeline.png --type timeline --style corporate
    python generate_infographic.py --list-options
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


# Available options for quick reference
INFOGRAPHIC_TYPES = [
    "statistical", "timeline", "process", "comparison", "list",
    "geographic", "hierarchical", "anatomical", "resume", "social"
]

STYLE_PRESETS = [
    "corporate", "healthcare", "technology", "nature", "education",
    "marketing", "finance", "nonprofit"
]

PALETTE_PRESETS = ["wong", "ibm", "tol"]

DOC_TYPES = [
    "marketing", "report", "presentation", "social", "internal", "draft", "default"
]

# Variables forwarded to the generation subprocess. The child needs the
# OpenRouter credential; the rest keep networking, TLS, and locale working.
# Copying the whole parent environment instead would hand the child every
# unrelated secret that happens to be exported in the calling shell.
FORWARDED_ENV_VARS = (
    "PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "PYTHONPATH",
    "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY",
    "http_proxy", "https_proxy", "no_proxy",
    "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE",
    # Windows needs these for sockets, temp files, and interpreter startup.
    "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT",
    "APPDATA", "LOCALAPPDATA", "USERPROFILE", "TEMP", "TMP",
)


def resolve_api_key(explicit=None):
    """Resolve the OpenRouter key from --api-key, the environment, then any .env file.

    The .env scan walks up from the working directory and finally checks the
    script's own directory, so running from anywhere inside a project picks up
    the key at its root. The child process is handed the resolved value through
    build_subprocess_env, so it never has to repeat this search.
    """
    if explicit:
        return explicit

    from_env = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if from_env:
        return from_env

    cwd = Path.cwd()
    for directory in [cwd, *cwd.parents, Path(__file__).resolve().parent]:
        env_file = directory / ".env"
        if not env_file.is_file():
            continue
        try:
            content = env_file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for raw in content.splitlines():
            line = raw.strip()
            if line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.partition("=")
            if name.strip() == "OPENROUTER_API_KEY":
                value = value.strip().strip('"').strip("'")
                if value:
                    return value

    return None


def build_subprocess_env(api_key):
    """Return a minimal environment for the AI generation subprocess."""
    env = {name: os.environ[name] for name in FORWARDED_ENV_VARS if name in os.environ}
    if api_key:
        env["OPENROUTER_API_KEY"] = api_key
    return env


def list_options():
    """Print available types, styles, and palettes."""
    print("""
+==============================================================================+
|                    INFOGRAPHIC GENERATION OPTIONS                             |
+==============================================================================+

INFOGRAPHIC TYPES (--type):
------------------------------------------------------------------------------
  statistical   Data-driven infographic with charts, numbers, and statistics
  timeline      Chronological events or milestones
  process       Step-by-step instructions or workflow
  comparison    Side-by-side comparison of options
  list          Tips, facts, or key points in list format
  geographic    Map-based data visualization
  hierarchical  Pyramid or organizational structure
  anatomical    Visual metaphor explaining a system
  resume        Professional skills and experience visualization
  social        Social media optimized content

STYLE PRESETS (--style):
------------------------------------------------------------------------------
  corporate     Navy/gold, professional business style
  healthcare    Blue/cyan, trust-inducing medical style
  technology    Blue/violet, modern tech style
  nature        Green/brown, environmental organic style
  education     Blue/coral, friendly academic style
  marketing     Coral/teal/yellow, bold vibrant style
  finance       Navy/gold, conservative professional style
  nonprofit     Orange/sage/sand, warm human-centered style

COLORBLIND-SAFE PALETTES (--palette):
------------------------------------------------------------------------------
  wong          Okabe-Ito/Wong (7 chromatic colors plus black)
  ibm           Legacy IBM preset (5 data colors)
  tol           Tol's muted qualitative (9 data colors)

DOCUMENT TYPES (--doc-type):
------------------------------------------------------------------------------
  marketing     8.5/10 threshold - Marketing materials (highest quality)
  report        8.0/10 threshold - Business reports
  presentation  7.5/10 threshold - Slides and talks
  social        7.0/10 threshold - Social media content
  internal      7.0/10 threshold - Internal use
  draft         6.5/10 threshold - Working drafts (lowest quality)
  default       7.5/10 threshold - General purpose

------------------------------------------------------------------------------
Examples:
  python generate_infographic.py "5 benefits of exercise" -o benefits.png --type list
  python generate_infographic.py "AI adoption 2020-2025" -o timeline.png --type timeline --style technology
  python generate_infographic.py "Product comparison" -o compare.png --type comparison --palette wong

""")


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description="Generate infographics using Nano Banana 2 with smart iterative refinement",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
How it works:
  1. (Optional) Research phase - gather facts using Perplexity Sonar
  2. Describe your infographic in natural language
  3. Nano Banana 2 generates it automatically with:
     - Smart iteration (only regenerates if quality is below threshold)
     - Quality review by Gemini 3.7 Flash
     - Document-type aware quality thresholds
     - Professional-quality output

Examples:
  # Simple list infographic
  python generate_infographic.py "5 benefits of meditation" -o benefits.png --type list
  
  # Corporate timeline
  python generate_infographic.py "Company history 2010-2025" -o timeline.png --type timeline --style corporate
  
  # Healthcare statistics with colorblind-safe colors
  python generate_infographic.py "Heart disease statistics" -o stats.png --type statistical --style healthcare --palette wong
  
  # Statistical infographic WITH RESEARCH for accurate data
  python generate_infographic.py "Global AI market size and growth" -o ai_market.png --type statistical --research
  
  # Social media infographic
  python generate_infographic.py "Save water tips" -o water.png --type social --style marketing

  # List all available options
  python generate_infographic.py --list-options

Environment Variables:
  OPENROUTER_API_KEY    Required for AI generation
        """
    )
    
    parser.add_argument("prompt", nargs="?",
                       help="Description of the infographic content")
    parser.add_argument("-o", "--output",
                       help="Output file path")
    parser.add_argument("--type", "-t", choices=INFOGRAPHIC_TYPES,
                       help="Infographic type preset")
    parser.add_argument("--style", "-s", choices=STYLE_PRESETS,
                       help="Industry style preset")
    parser.add_argument("--palette", "-p", choices=PALETTE_PRESETS,
                       help="Colorblind-safe palette")
    parser.add_argument("--background", "-b", default="white",
                       help="Background color (default: white)")
    parser.add_argument("--doc-type", default="default", choices=DOC_TYPES,
                       help="Document type for quality threshold (default: default)")
    parser.add_argument("--iterations", type=int, default=3,
                       help="Maximum refinement iterations (default: 3)")
    parser.add_argument("--api-key",
                       help="OpenRouter API key (or use OPENROUTER_API_KEY env var)")
    parser.add_argument("-v", "--verbose", action="store_true",
                       help="Verbose output")
    parser.add_argument("--research", "-r", action="store_true",
                       help="Research the topic first using Perplexity Sonar for accurate data")
    parser.add_argument("--context-image", action="append", default=[],
                       help="Reference image path; repeat for up to 14 images")
    parser.add_argument("--list-options", action="store_true",
                       help="List all available types, styles, and palettes")
    
    args = parser.parse_args()
    
    # Handle --list-options
    if args.list_options:
        list_options()
        return
    
    # Validate required arguments
    if not args.prompt:
        parser.error("prompt is required unless using --list-options")
    if not args.output:
        parser.error("--output is required")
    
    if args.iterations < 1:
        parser.error("--iterations must be at least 1")
    if Path(args.output).suffix.lower() != ".png":
        parser.error("--output must end in .png")
    if len(args.context_image) > 14:
        parser.error("--context-image accepts at most 14 references")

    # Check for API key — resolves --api-key, the environment, then any .env file
    api_key = resolve_api_key(args.api_key)
    if not api_key:
        print("Error: OPENROUTER_API_KEY not found")
        print("\nFor AI generation, you need an OpenRouter API key.")
        print("Get one at: https://openrouter.ai/keys")
        print("\nSet it with:")
        print("  export OPENROUTER_API_KEY='your_api_key'")
        print("\nOr add OPENROUTER_API_KEY=your_api_key to a .env file")
        print("Or use --api-key flag")
        sys.exit(1)
    
    # Find AI generation script
    script_dir = Path(__file__).parent
    ai_script = script_dir / "generate_infographic_ai.py"
    
    if not ai_script.exists():
        print(f"Error: AI generation script not found: {ai_script}")
        sys.exit(1)
    
    # Build command
    cmd = [sys.executable, str(ai_script), args.prompt, "-o", args.output]
    
    if args.type:
        cmd.extend(["--type", args.type])
    
    if args.style:
        cmd.extend(["--style", args.style])
    
    if args.palette:
        cmd.extend(["--palette", args.palette])
    
    if args.background != "white":
        cmd.extend(["--background", args.background])
    
    if args.doc_type != "default":
        cmd.extend(["--doc-type", args.doc_type])
    
    if args.iterations != 3:
        cmd.extend(["--iterations", str(args.iterations)])
    
    if args.verbose:
        cmd.append("-v")
    
    if args.research:
        cmd.append("--research")
    
    for image_path in args.context_image:
        cmd.extend(["--context-image", image_path])

    # Execute — pass API key via environment to avoid exposure in process listings
    try:
        result = subprocess.run(cmd, check=False, env=build_subprocess_env(api_key))
        sys.exit(result.returncode)
    except Exception as e:
        print(f"Error executing AI generation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

````

<a id="resource-10100de3c676baa4"></a>

### `scripts/generate_infographic_ai.py`

<!-- embedded-resource: {"path":"scripts/generate_infographic_ai.py","encoding":"utf-8","bytes":57066,"sha256":"edb5abe887af7cd24cc85f4440006a19f4dde5d1d9564cb22031e40712faa338"} -->
````python
#!/usr/bin/env python3
"""
AI-powered infographic generation using Nano Banana 2.

This script uses a smart iterative refinement approach:
1. (Optional) Research phase - gather facts and data using Perplexity Sonar
2. Generate initial infographic with Nano Banana 2
3. AI quality review using Gemini 3.7 Flash for infographic critique
4. Only regenerate if quality is below threshold for document type
5. Repeat until quality meets standards (max iterations)

Requirements:
    - OPENROUTER_API_KEY environment variable
    - requests library

Usage:
    python generate_infographic_ai.py "5 benefits of exercise" -o benefits.png --type list
    python generate_infographic_ai.py "Global AI market size" -o ai_market.png --type statistical --research
    python generate_infographic_ai.py "Company history 2010-2025" -o timeline.png --type timeline --style corporate
"""

import argparse
import base64
import json
import os
import re
import sys
import time
from pathlib import Path
from datetime import date
from typing import Optional, Dict, Any, List, NamedTuple

try:
    import requests
except ImportError:
    print("Error: requests library not found. Install with: uv pip install requests")
    sys.exit(1)


class ReviewResult(NamedTuple):
    """The outcome of one quality review.

    A named tuple rather than a bare tuple because the review has several
    failure modes -- the model returns no choices, the request raises, the
    answer arrives in an unexpected shape -- and each of them used to be a
    chance to return the wrong number of values to the caller.

    `score` is None whenever no usable number was parsed, and `reviewed` is
    False whenever the review never produced an answer at all. Neither case
    invents a score: an infographic whose quality was not measured is reported
    as unmeasured, not as passing.
    """

    critique: str
    score: Optional[float]
    needs_improvement: bool
    reviewed: bool
    error: Optional[str] = None


# Markdown decoration the reviewer routinely wraps its answer in. Gemini writes
# "**SCORE:** 8.5" far more often than the bare "SCORE: 8.5" the rubric asks
# for, and a pattern that does not allow for it silently scores every image
# at whatever the default happens to be.
_MARKUP = re.compile(r"[*_`#]")

_SCORE_PATTERN = re.compile(r"\bSCORE\s*:?\s*(\d+(?:\.\d+)?)", re.IGNORECASE)
_LOOSE_SCORE_PATTERN = re.compile(
    r"(?:score|rating|quality)\s*[:\s]\s*(\d+(?:\.\d+)?)\s*(?:/\s*10)?", re.IGNORECASE
)
# The underscore is optional because normalization strips it out of
# NEEDS_IMPROVEMENT along with the surrounding markdown.
_VERDICT_PATTERN = re.compile(
    r"^\s*VERDICT\s*:?\s*(ACCEPTABLE|NEEDS[_ ]?IMPROVEMENT)", re.IGNORECASE | re.MULTILINE
)


def _normalize_review_text(text: str) -> str:
    """Strip markdown decoration so the rubric's fields can be found."""
    return _MARKUP.sub("", text or "")


def _parse_score(text: str) -> Optional[float]:
    """Return the reviewer's 0-10 score, or None when there isn't a usable one.

    None rather than a default: a fabricated score is indistinguishable from a
    real one once it reaches the review log, and a default near the middle of
    the range quietly passes lenient document types while failing strict ones.
    """
    normalized = _normalize_review_text(text)
    match = _SCORE_PATTERN.search(normalized) or _LOOSE_SCORE_PATTERN.search(normalized)
    if not match:
        return None
    score = float(match.group(1))
    # A number outside the rubric's range means something other than the score
    # was matched -- a figure count, a percentage, an iteration number.
    return score if 0.0 <= score <= 10.0 else None


def _parse_verdict(text: str) -> Optional[str]:
    """Return ACCEPTABLE / NEEDS_IMPROVEMENT from the verdict line, or None.

    Anchored to the start of a line. The rubric prompt spells out both tokens
    when it explains the response format, so a reviewer that echoes those
    instructions back would fail a perfectly good image under a plain
    substring search.
    """
    match = _VERDICT_PATTERN.search(_normalize_review_text(text))
    if not match:
        return None
    verdict = match.group(1).upper().replace(" ", "").replace("_", "")
    return "NEEDS_IMPROVEMENT" if verdict == "NEEDSIMPROVEMENT" else "ACCEPTABLE"


def _resolve_api_key(explicit: Optional[str] = None) -> Optional[str]:
    """Resolve the OpenRouter key from --api-key, the environment, then any .env file.

    The .env scan walks up from the working directory and finally checks the
    script's own directory, so running from anywhere inside a project picks up
    the key at its root. Only the standard library is used: python-dotenv is a
    common omission, and a missing optional dependency should not read as a
    missing credential.
    """
    if explicit:
        return explicit

    from_env = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if from_env:
        return from_env

    cwd = Path.cwd()
    for directory in [cwd, *cwd.parents, Path(__file__).resolve().parent]:
        env_file = directory / ".env"
        if not env_file.is_file():
            continue
        try:
            content = env_file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for raw in content.splitlines():
            line = raw.strip()
            if line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.partition("=")
            if name.strip() == "OPENROUTER_API_KEY":
                value = value.strip().strip('"').strip("'")
                if value:
                    return value

    return None


# Infographic type configurations with detailed prompting
INFOGRAPHIC_TYPES = {
    "statistical": {
        "name": "Statistical/Data-Driven",
        "guidelines": """
STATISTICAL INFOGRAPHIC REQUIREMENTS:
- Large, bold numbers that are immediately readable
- Clear data visualization (bar charts, pie charts, or donut charts)
- Data callouts with context (e.g., "15% increase")
- Trend indicators (arrows, growth symbols)
- Legend if multiple data series
- Source attribution area at bottom
- Clean grid or alignment for data elements
"""
    },
    "timeline": {
        "name": "Timeline/Chronological",
        "guidelines": """
TIMELINE INFOGRAPHIC REQUIREMENTS:
- Clear chronological flow (horizontal or vertical)
- Prominent date/year markers
- Connecting line or path between events
- Event nodes (circles, icons, or markers)
- Brief event descriptions
- Consistent spacing between events
- Visual progression indicating time direction
- Start and end points clearly marked
"""
    },
    "process": {
        "name": "Process/How-To",
        "guidelines": """
PROCESS INFOGRAPHIC REQUIREMENTS:
- Numbered steps (1, 2, 3, etc.) clearly visible
- Directional arrows between steps
- Action-oriented icons for each step
- Brief action text for each step
- Clear start and end indicators
- Logical flow direction (top-to-bottom or left-to-right)
- Visual connection between sequential steps
"""
    },
    "comparison": {
        "name": "Comparison",
        "guidelines": """
COMPARISON INFOGRAPHIC REQUIREMENTS:
- Symmetrical side-by-side layout
- Clear headers for each option being compared
- Matching rows/categories for fair comparison
- Visual indicators (checkmarks, X marks, ratings)
- Balanced visual weight on both sides
- Color differentiation between options
- Summary or verdict section if applicable
"""
    },
    "list": {
        "name": "List/Informational",
        "guidelines": """
LIST INFOGRAPHIC REQUIREMENTS:
- Large, clear numbers or bullet points
- Icons representing each list item
- Brief, scannable text descriptions
- Consistent visual treatment for all items
- Clear hierarchy (title, items, details)
- Adequate spacing between items
- Visual variety to prevent monotony
"""
    },
    "geographic": {
        "name": "Geographic/Map-Based",
        "guidelines": """
GEOGRAPHIC INFOGRAPHIC REQUIREMENTS:
- Accurate map representation
- Color-coded regions based on data
- Clear legend explaining color scale
- Data callouts for key regions
- Region labels where space permits
- Scale or context indicator
- Clean cartographic style
"""
    },
    "hierarchical": {
        "name": "Hierarchical/Pyramid",
        "guidelines": """
HIERARCHICAL INFOGRAPHIC REQUIREMENTS:
- Clear pyramid or tree structure
- Distinct levels with visual separation
- Size progression (larger at base, smaller at top)
- Labels for each tier
- Color gradient or distinct colors per level
- Clear top-to-bottom or bottom-to-top hierarchy
- Balanced, centered composition
"""
    },
    "anatomical": {
        "name": "Anatomical/Visual Metaphor",
        "guidelines": """
ANATOMICAL INFOGRAPHIC REQUIREMENTS:
- Central metaphor image (body, tree, machine, etc.)
- Labeled components with callout lines
- Clear connection between labels and parts
- Explanatory text for each labeled part
- Consistent callout style throughout
- Educational, diagram-like appearance
"""
    },
    "resume": {
        "name": "Resume/Professional",
        "guidelines": """
RESUME INFOGRAPHIC REQUIREMENTS:
- Professional photo/avatar placeholder area
- Skill visualization (bars, charts, ratings)
- Experience timeline or list
- Contact information section with icons
- Achievement or certification badges
- Clean, professional layout
- Personal branding colors
"""
    },
    "social": {
        "name": "Social Media",
        "guidelines": """
SOCIAL MEDIA INFOGRAPHIC REQUIREMENTS:
- Bold, attention-grabbing headline
- Large, impactful central statistic or visual
- Minimal text, maximum visual impact
- Platform-appropriate format (square for Instagram)
- Vibrant, eye-catching colors
- Call-to-action element
- Brand/logo placement area
"""
    },
}

# Industry style configurations
STYLE_PRESETS = {
    "corporate": {
        "name": "Corporate/Business",
        "colors": "navy blue (#1E3A5F), steel blue (#4A90A4), gold (#F5A623) accents",
        "description": "Clean, professional, minimal design with structured layout",
    },
    "healthcare": {
        "name": "Healthcare/Medical",
        "colors": "medical blue (#0077B6), cyan (#00B4D8), light cyan (#90E0EF)",
        "description": "Trust-inducing, clinical, clean design",
    },
    "technology": {
        "name": "Technology/Data",
        "colors": "tech blue (#2563EB), slate gray (#475569), violet (#7C3AED) accents",
        "description": "Modern, innovative, futuristic design",
    },
    "nature": {
        "name": "Nature/Environmental",
        "colors": "forest green (#2D6A4F), mint (#95D5B2), earth brown (#8B4513)",
        "description": "Organic, natural, earth-toned design",
    },
    "education": {
        "name": "Education/Academic",
        "colors": "academic blue (#3D5A80), light blue (#98C1D9), coral (#EE6C4D) accents",
        "description": "Friendly, approachable, educational design",
    },
    "marketing": {
        "name": "Marketing/Creative",
        "colors": "coral (#FF6B6B), teal (#4ECDC4), yellow (#FFE66D)",
        "description": "Bold, vibrant, eye-catching design",
    },
    "finance": {
        "name": "Finance/Investment",
        "colors": "navy (#14213D), gold (#FCA311), green (#2ECC71) for positive",
        "description": "Conservative, trustworthy, professional design",
    },
    "nonprofit": {
        "name": "Nonprofit/Cause",
        "colors": "warm orange (#E07A5F), sage green (#81B29A), sand (#F2CC8F)",
        "description": "Warm, human-centered, impactful design",
    },
}

# Colorblind-safe palette options
PALETTE_PRESETS = {
    "wong": {
        "name": "Wong's Palette",
        "colors": "orange (#E69F00), sky blue (#56B4E9), bluish green (#009E73), yellow (#F0E442), blue (#0072B2), vermillion (#D55E00), reddish purple (#CC79A7), black (#000000)",
    },
    "ibm": {
        "name": "IBM Colorblind-Safe",
        "colors": "ultramarine (#648FFF), indigo (#785EF0), magenta (#DC267F), orange (#FE6100), gold (#FFB000)",
    },
    "tol": {
        "name": "Tol's Muted Qualitative",
        "colors": "rose (#CC6677), indigo (#332288), sand (#DDCC77), green (#117733), cyan (#88CCEE), wine (#882255), teal (#44AA99), olive (#999933), purple (#AA4499); pale gray (#DDDDDD) only for missing data",
    },
}


class InfographicGenerator:
    """Generate infographics using AI with smart iterative refinement.
    
    Uses Gemini 3.7 Flash for quality review to determine if regeneration is needed.
    Multiple passes only occur if the generated infographic doesn't meet the
    quality threshold for the target document type.
    """
    
    # Quality thresholds by document type (score out of 10)
    QUALITY_THRESHOLDS = {
        "marketing": 8.5,     # Marketing materials - must be compelling
        "report": 8.0,        # Business reports - professional quality
        "presentation": 7.5,  # Slides/talks - clear and engaging
        "social": 7.0,        # Social media - eye-catching
        "internal": 7.0,      # Internal use - good quality
        "draft": 6.5,         # Draft/working - acceptable
        "default": 7.5,       # Default threshold
    }
    
    # Base infographic design guidelines
    INFOGRAPHIC_GUIDELINES = """
Create a high-quality professional infographic with these requirements:

VISUAL QUALITY:
- Clean white or light solid color background (no busy textures)
- High contrast for readability
- Professional, polished appearance
- Sharp, clear graphics and text
- Adequate spacing to prevent crowding
- Balanced composition

TYPOGRAPHY:
- Bold, attention-grabbing headline
- Clear, readable sans-serif fonts
- Minimum 12pt font size for body text
- Larger text for key statistics and headlines
- Consistent font hierarchy throughout
- No overlapping text

LAYOUT:
- Clear visual hierarchy (most important info largest/first)
- Logical reading flow (top-to-bottom or left-to-right)
- 60% visual elements, 40% text (approximately)
- Adequate white space between sections
- Balanced left-right composition
- Clear section divisions

DATA VISUALIZATION:
- Large, bold numbers for key statistics
- Clear, accurate charts and graphs
- Labeled axes and data points
- Legend where needed
- Icons that clearly represent concepts

ACCESSIBILITY:
- Colorblind-friendly color choices
- High contrast between text and background
- Shapes and labels, not just colors, to convey meaning
- Works in grayscale

IMPORTANT - NO META CONTENT:
- Do NOT include the prompt, instructions, or metadata in the image
- Do NOT include layout descriptions like "left panel", "right panel"
- Do NOT include font or color specifications
- Only include the actual infographic content
"""

    def __init__(self, api_key: Optional[str] = None, verbose: bool = False):
        """Initialize the generator."""
        self.api_key = _resolve_api_key(api_key)

        if not self.api_key:
            raise ValueError(
                "OPENROUTER_API_KEY not found. Please either:\n"
                "  1. Set the OPENROUTER_API_KEY environment variable\n"
                "  2. Add OPENROUTER_API_KEY to your .env file\n"
                "  3. Pass api_key parameter to the constructor\n"
                "Get your API key from: https://openrouter.ai/keys"
            )
        
        self.verbose = verbose
        self._last_error = None
        self.base_url = "https://openrouter.ai/api/v1"
        # Nano Banana 2 for image generation. The slug must be an image-output
        # model; a text-only chat model is rejected with "No endpoints found that
        # support the requested output modalities".
        # https://openrouter.ai/google/gemini-3.1-flash-image
        self.image_model = "google/gemini-3.1-flash-image"
        # Gemini 3.7 Flash for quality review - reads the image, answers in text
        self.review_model = "google/gemini-3.7-flash"
        self.research_model = "perplexity/sonar-pro"
        
    def _log(self, message: str):
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[{time.strftime('%H:%M:%S')}] {message}")
    
    # ========== RESEARCH METHODS ==========
    
    def research_topic(self, topic: str, infographic_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Research a topic using Perplexity Sonar Pro to gather facts and data.
        
        Args:
            topic: The topic to research
            infographic_type: Type of infographic to tailor the research
            
        Returns:
            Dictionary with research results including facts, statistics, and sources
        """
        self._log(f"Researching topic: {topic}")
        
        # Build research query based on infographic type
        type_context = ""
        if infographic_type:
            if infographic_type == "statistical":
                type_context = "Focus on statistics, numbers, percentages, and quantitative data."
            elif infographic_type == "timeline":
                type_context = "Focus on key dates, milestones, and chronological events."
            elif infographic_type == "process":
                type_context = "Focus on steps, procedures, and sequential information."
            elif infographic_type == "comparison":
                type_context = "Focus on comparing different options, pros/cons, and differences."
            elif infographic_type == "list":
                type_context = "Focus on key points, tips, facts, and organized information."
            elif infographic_type == "geographic":
                type_context = "Focus on regional data, location-based statistics, and geographic distribution."
            elif infographic_type == "hierarchical":
                type_context = "Focus on levels, rankings, and hierarchical relationships."
        
        research_prompt = f"""You are a research assistant gathering information for an infographic.

TOPIC: {topic}

{type_context}

Please provide:
1. KEY FACTS: 5-8 key facts or statistics about this topic (with specific numbers where possible)
2. CONTEXT: Brief background context (2-3 sentences)
3. SOURCES: Provide primary-source URLs, publication dates, and which claims they support
4. DATA POINTS: Any specific data points that would make good visualizations

Format your response as structured data that can be easily incorporated into an infographic.
Be specific with numbers, percentages, and dates.
As of {date.today().isoformat()}, prioritize relevant recent evidence; retain original dates for historical events.
Do not invent missing numbers. Include units, populations, denominators, and source URLs."""

        messages = [
            {
                "role": "system",
                "content": "You are an expert research assistant. Provide accurate, well-sourced information formatted for infographic creation. Include numbers, dates, and statistics only when supported by cited evidence."
            },
            {"role": "user", "content": research_prompt}
        ]
        
        return self._research_request(messages, max_tokens=2000, search_context="high")

    @staticmethod
    def _text_content(message: Dict[str, Any]) -> str:
        """Read returned answer text without treating internal reasoning as an answer."""
        content = message.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "\n".join(
                block["text"] for block in content
                if isinstance(block, dict) and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            )
        return ""

    def _research_request(self, messages: List[Dict[str, Any]], max_tokens: int,
                          search_context: str = "medium") -> Dict[str, Any]:
        """Preserve normalized citations from OpenRouter's Sonar response."""
        try:
            result = self._post_request("chat/completions", {
                "model": self.research_model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.1,
                "web_search_options": {"search_context_size": search_context},
            })
            choices = result.get("choices", [])
            if not choices:
                raise RuntimeError("No response from research model")
            message = choices[0].get("message", {})
            content = self._text_content(message)
            if not content.strip():
                raise RuntimeError("Research response contained no answer text")
            annotations = message.get("annotations") or []
            sources = [
                item["url_citation"] for item in annotations
                if isinstance(item, dict) and item.get("type") == "url_citation"
                and isinstance(item.get("url_citation"), dict)
            ]
            return {
                "success": True, "content": content, "sources": sources,
                "annotations": annotations,
                # Preserve provider fields if present; normalized citations above
                # are the documented OpenRouter response contract.
                "search_results": result.get("search_results", []),
                "citations": result.get("citations", []),
                "model": self.research_model,
                "retrieved_on": date.today().isoformat(),
            }
        except Exception as exc:
            detail = str(exc).replace(self.api_key, "[redacted]")
            self._log(f"Research failed: {detail}")
            return {"success": False, "error": detail, "model": self.research_model}

    def web_search(self, query: str) -> Dict[str, Any]:
        """
        Perform a quick web search for current information.
        
        Args:
            query: Search query
            
        Returns:
            Dictionary with search results
        """
        self._log(f"Web search: {query}")
        
        search_prompt = f"""Search for current information about: {query}

Provide:
1. The most relevant and recent facts
2. Any statistics or numbers
3. Key dates if applicable
4. Brief source attribution

Be concise and factual. Focus on information useful for an infographic."""

        messages = [
            {
                "role": "system",
                "content": "You are a web search assistant. Provide accurate, current information with sources."
            },
            {"role": "user", "content": search_prompt}
        ]
        
        return self._research_request(messages, max_tokens=1000)

    def _enhance_prompt_with_research(self, user_prompt: str, research_data: Dict[str, Any]) -> str:
        """
        Enhance the user prompt with researched information.
        
        Args:
            user_prompt: Original user prompt
            research_data: Research results dictionary
            
        Returns:
            Enhanced prompt with research data
        """
        if not research_data.get("success") or not research_data.get("content"):
            return user_prompt
        
        enhanced = f"""{user_prompt}

RESEARCH CANDIDATES (check cited evidence before publication; do not invent additional claims):
{research_data['content']}

SOURCE RECORDS:
{json.dumps(research_data.get('sources', []), ensure_ascii=False)}

Use the above researched facts, statistics, and data points to create an accurate, informative infographic.
Incorporate specific numbers, percentages, and dates from the research."""
        
        return enhanced
    
    # ========== END RESEARCH METHODS ==========
    
    def _post_request(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Send one non-streaming request; never automatically replay a paid call."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-OpenRouter-Title": "Infographic Generator",
        }
        self._log(f"POST {endpoint} using {payload['model']}")
        try:
            response = requests.post(
                f"{self.base_url}/{endpoint}", headers=headers,
                json=payload, timeout=120,
            )
            try:
                response_json = response.json()
            except ValueError:
                raise RuntimeError(
                    f"API returned non-JSON data (HTTP {response.status_code})"
                ) from None
            if not isinstance(response_json, dict):
                raise RuntimeError("API response must be a JSON object")
            if response.status_code != 200 or "error" in response_json:
                error = response_json.get("error", {})
                detail = error.get("message", "request rejected") if isinstance(error, dict) else str(error)
                # Providers occasionally echo input; do not dump whole bodies or credentials.
                detail = str(detail).replace(self.api_key, "[redacted]")[:500]
                raise RuntimeError(f"API request failed (HTTP {response.status_code}): {detail}")
            return response_json
        except requests.exceptions.Timeout:
            raise RuntimeError("API request timed out after 120 seconds") from None
        except requests.exceptions.RequestException as exc:
            detail = str(exc).replace(self.api_key, "[redacted]")
            raise RuntimeError(f"API request failed: {detail}") from None

    def _make_request(self, model: str, messages: List[Dict[str, Any]],
                      modalities: Optional[List[str]] = None) -> Dict[str, Any]:
        """Use chat completions for the text-and-image vision review."""
        payload = {"model": model, "messages": messages}
        if modalities:
            payload["modalities"] = modalities
        return self._post_request("chat/completions", payload)

    def _extract_image_from_response(self, response: Dict[str, Any]) -> bytes:
        """Decode the dedicated Image API response and enforce this helper's PNG contract.

        The provider may omit media_type; the PNG signature still has to match.
        This is a format check, not a full image-decoder or scientific-content check.
        """
        data = response.get("data")
        if not isinstance(data, list) or not data or not isinstance(data[0], dict):
            raise RuntimeError("Image API returned no data[0] image")
        item = data[0]
        if item.get("media_type") not in (None, "image/png"):
            raise RuntimeError(f"Expected PNG output; received {item['media_type']}")
        encoded = item.get("b64_json")
        if not isinstance(encoded, str) or not encoded:
            raise RuntimeError("Image API returned no b64_json image")
        try:
            image_data = base64.b64decode(encoded, validate=True)
        except ValueError:
            raise RuntimeError("Image API returned invalid base64 image data") from None
        if not image_data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise RuntimeError("Image API output does not have a PNG signature")
        return image_data

    def _image_to_base64(self, image_path: str) -> str:
        """Convert image file to base64 data URL."""
        ext = Path(image_path).suffix.lower()
        if ext not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            raise ValueError("Reference images must be PNG, JPEG, GIF, or WebP")
        with open(image_path, "rb") as f:
            image_data = f.read()
        mime_type = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".webp": "image/webp"
        }.get(ext, "image/png")
        
        base64_data = base64.b64encode(image_data).decode("utf-8")
        return f"data:{mime_type};base64,{base64_data}"
    
    def _build_generation_prompt(self, user_prompt: str, 
                                  infographic_type: Optional[str] = None,
                                  style: Optional[str] = None,
                                  palette: Optional[str] = None,
                                  background: str = "white",
                                  context_image_count: int = 0) -> str:
        """Build the full generation prompt with all enhancements."""
        parts = [self.INFOGRAPHIC_GUIDELINES]
        
        # Add type-specific guidelines
        if infographic_type and infographic_type in INFOGRAPHIC_TYPES:
            type_config = INFOGRAPHIC_TYPES[infographic_type]
            parts.append(f"\nINFOGRAPHIC TYPE: {type_config['name']}")
            parts.append(type_config['guidelines'])
        
        # Add style preset
        if style and style in STYLE_PRESETS:
            style_config = STYLE_PRESETS[style]
            parts.append(f"\nSTYLE: {style_config['name']}")
            parts.append(f"Colors: {style_config['colors']}")
            parts.append(f"Design: {style_config['description']}")
        
        # Add colorblind-safe palette
        if palette and palette in PALETTE_PRESETS:
            palette_config = PALETTE_PRESETS[palette]
            parts.append(f"\nCOLORBLIND-SAFE PALETTE: {palette_config['name']}")
            parts.append(f"Use these colors: {palette_config['colors']}")
        
        # Add user request
        parts.append(f"\nUSER REQUEST: {user_prompt}")
        
        if context_image_count:
            plural = "image" if context_image_count == 1 else "images"
            parts.append(
                f"\nREFERENCE CONTEXT: {context_image_count} reference {plural} attached. "
                "Use them as visual/content context for the infographic while following the user request."
            )
        
        # Add background
        parts.append(f"\nBackground: {background} background")
        
        # Final instruction
        parts.append("\nGenerate a professional, publication-quality infographic that meets all the guidelines above.")
        
        return "\n".join(parts)
    
    def generate_image(self, prompt: str, context_images: Optional[List[str]] = None) -> Optional[bytes]:
        """Generate a PNG with the dedicated Image API and optional references."""
        self._last_error = None
        context_images = context_images or []
        if len(context_images) > 14:
            raise ValueError("Gemini 3.1 Flash Image accepts at most 14 reference images")
        payload = {"model": self.image_model, "prompt": prompt, "n": 1}
        if context_images:
            payload["input_references"] = [
                {"type": "image_url", "image_url": {"url": self._image_to_base64(path)}}
                for path in context_images
            ]
        try:
            # Current Gemini endpoints do not advertise output_format. Accept
            # their default only after checking the returned PNG MIME/signature.
            response = self._post_request("images", payload)
            image_data = self._extract_image_from_response(response)
            self._log(f"[OK] Generated PNG ({len(image_data)} bytes)")
            return image_data
        except RuntimeError as exc:
            self._last_error = str(exc)
            self._log(f"[FAIL] Generation failed: {self._last_error}")
            return None

    def review_image(self, image_path: str, original_prompt: str,
                    infographic_type: Optional[str],
                    iteration: int, doc_type: str = "default",
                    max_iterations: int = 3) -> ReviewResult:
        """
        Review generated infographic using Gemini 3.7 Flash for quality analysis.
        
        Evaluates the infographic on multiple criteria specific to good
        infographic design and determines if regeneration is needed.
        """
        image_data_url = self._image_to_base64(image_path)
        
        threshold = self.QUALITY_THRESHOLDS.get(doc_type.lower(), 
                                                 self.QUALITY_THRESHOLDS["default"])
        
        type_name = "general"
        if infographic_type and infographic_type in INFOGRAPHIC_TYPES:
            type_name = INFOGRAPHIC_TYPES[infographic_type]["name"]
        
        review_prompt = f"""You are an expert infographic designer reviewing a generated infographic for quality.

ORIGINAL REQUEST: {original_prompt}

INFOGRAPHIC TYPE: {type_name}
QUALITY THRESHOLD: {threshold}/10
ITERATION: {iteration}/{max_iterations}

Carefully evaluate this infographic on these criteria:

1. **Visual Hierarchy & Layout** (0-2 points)
   - Clear visual hierarchy (most important elements prominent)
   - Logical reading flow
   - Balanced composition
   - Adequate white space

2. **Typography & Readability** (0-2 points)
   - Text is readable and appropriately sized
   - Headlines are bold and attention-grabbing
   - No overlapping or cramped text
   - Consistent font usage

3. **Data Visualization** (0-2 points)
   - Numbers and statistics are prominent
   - Charts/icons are clear and accurate
   - Data is easy to understand at a glance
   - Labels are present where needed

4. **Color & Accessibility** (0-2 points)
   - Colors are harmonious and professional
   - Sufficient contrast for readability
   - Works for colorblind viewers
   - Colors support the content hierarchy

5. **Overall Impact & Professionalism** (0-2 points)
   - Looks professional and polished
   - Engaging and visually appealing
   - Free of visual bugs or artifacts
   - Achieves its communication goal

RESPOND IN THIS EXACT FORMAT:
SCORE: [total score 0-10]

STRENGTHS:
- [strength 1]
- [strength 2]

ISSUES:
- [issue 1 if any]
- [issue 2 if any]

SPECIFIC_IMPROVEMENTS:
- [specific improvement 1]
- [specific improvement 2]

VERDICT: [ACCEPTABLE or NEEDS_IMPROVEMENT]

If score >= {threshold}, the infographic is ACCEPTABLE.
If score < {threshold}, mark as NEEDS_IMPROVEMENT with specific suggestions."""

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": review_prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_data_url
                        }
                    }
                ]
            }
        ]
        
        try:
            response = self._make_request(
                model=self.review_model,
                messages=messages
            )
            
            choices = response.get("choices", [])
            if not choices:
                # A normal enough outcome -- a rate limit, a content filter, a
                # provider hiccup. The image itself is fine; only its review is
                # missing, and saying so beats inventing a score.
                reason = "the review model returned no choices"
                self._log(f"[WARN] Review unavailable: {reason}")
                return ReviewResult(
                    f"Review unavailable: {reason}.",
                    None, False, reviewed=False, error=reason,
                )

            message = choices[0].get("message", {})
            content = self._text_content(message)

            score = _parse_score(content)
            verdict = _parse_verdict(content)

            if score is None and verdict is None:
                reason = "no score or verdict found in the review"
                self._log(f"[WARN] Review unusable: {reason}")
                return ReviewResult(
                    content if content else f"Review unusable: {reason}.",
                    None, False, reviewed=True, error=reason,
                )

            needs_improvement = verdict == "NEEDS_IMPROVEMENT" or (
                score is not None and score < threshold
            )

            shown = f"{score}/10" if score is not None else "not stated"
            self._log(f"[OK] Review complete (Score: {shown}, Threshold: {threshold}/10)")
            self._log(f"  Verdict: {'Needs improvement' if needs_improvement else 'Acceptable'}")

            return ReviewResult(
                content if content else "Review returned no text",
                score,
                needs_improvement,
                reviewed=True,
                error=None if score is not None else "no score found in the review",
            )
        except Exception as e:
            # A failed review must not fail the run -- the image is already
            # generated and saved -- but it must not read as a pass either.
            self._log(f"[WARN] Review failed: {str(e)}")
            return ReviewResult(
                f"Review failed: {str(e)}",
                None, False, reviewed=False, error=str(e),
            )
    
    def improve_prompt(self, original_prompt: str, critique: str, 
                      infographic_type: Optional[str],
                      style: Optional[str],
                      palette: Optional[str],
                      background: str,
                      iteration: int,
                      context_image_count: int = 0) -> str:
        """Improve the generation prompt based on critique."""
        
        parts = [self.INFOGRAPHIC_GUIDELINES]
        
        # Add type-specific guidelines
        if infographic_type and infographic_type in INFOGRAPHIC_TYPES:
            type_config = INFOGRAPHIC_TYPES[infographic_type]
            parts.append(f"\nINFOGRAPHIC TYPE: {type_config['name']}")
            parts.append(type_config['guidelines'])
        
        # Add style preset
        if style and style in STYLE_PRESETS:
            style_config = STYLE_PRESETS[style]
            parts.append(f"\nSTYLE: {style_config['name']}")
            parts.append(f"Colors: {style_config['colors']}")
            parts.append(f"Design: {style_config['description']}")
        
        # Add palette
        if palette and palette in PALETTE_PRESETS:
            palette_config = PALETTE_PRESETS[palette]
            parts.append(f"\nCOLORBLIND-SAFE PALETTE: {palette_config['name']}")
            parts.append(f"Use these colors: {palette_config['colors']}")
        
        # Add original request
        parts.append(f"\nUSER REQUEST: {original_prompt}")
        
        if context_image_count:
            plural = "image" if context_image_count == 1 else "images"
            parts.append(
                f"\nREFERENCE CONTEXT: {context_image_count} reference {plural} attached. "
                "Continue using them as visual/content context while addressing the review feedback."
            )
        
        parts.append(f"\nBackground: {background} background")
        
        # Add improvement instructions
        parts.append(f"""
ITERATION {iteration}: Based on previous review, address these specific improvements:
{critique}

Generate an improved version that:
1. Fixes ALL the issues mentioned in the review
2. Maintains the requested infographic type and style
3. Ensures professional, publication-ready quality
4. Has no visual bugs, overlapping elements, or readability issues
""")
        
        return "\n".join(parts)
    
    def generate_iterative(self, user_prompt: str, output_path: str,
                          infographic_type: Optional[str] = None,
                          style: Optional[str] = None,
                          palette: Optional[str] = None,
                          background: str = "white",
                          iterations: int = 3,
                          doc_type: str = "default",
                          research: bool = False,
                          context_images: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Generate infographic with smart iterative refinement.
        
        Only regenerates if the quality score is below the threshold.
        
        Args:
            user_prompt: Description of the infographic content
            output_path: Path to save final image
            infographic_type: Type preset (statistical, timeline, etc.)
            style: Industry style preset
            palette: Colorblind-safe palette
            background: Background color
            iterations: Maximum refinement iterations
            doc_type: Document type for quality threshold
            research: If True, research the topic first for better data
            context_images: Optional image paths to attach as generation context
        """
        if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
            raise ValueError("iterations must be a positive integer")
        if doc_type not in self.QUALITY_THRESHOLDS:
            raise ValueError(f"Unknown document type: {doc_type}")
        for name, value, choices in (("type", infographic_type, INFOGRAPHIC_TYPES),
                                     ("style", style, STYLE_PRESETS),
                                     ("palette", palette, PALETTE_PRESETS)):
            if value is not None and value not in choices:
                raise ValueError(f"Unknown {name}: {value}")
        output_path = Path(output_path)
        if output_path.suffix.lower() != ".png":
            raise ValueError("Output path must end in .png")
        if len(context_images or []) > 14:
            raise ValueError("Gemini 3.1 Flash Image accepts at most 14 reference images")
        output_dir = output_path.parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        context_images = [str(Path(image_path)) for image_path in (context_images or [])]
        for image_path in context_images:
            if not Path(image_path).is_file():
                raise FileNotFoundError(f"Context image not found: {image_path}")
            if Path(image_path).suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
                raise ValueError("Reference images must be PNG, JPEG, GIF, or WebP")
        
        base_name = output_path.stem
        extension = output_path.suffix or ".png"
        
        threshold = self.QUALITY_THRESHOLDS.get(doc_type.lower(), 
                                                 self.QUALITY_THRESHOLDS["default"])
        
        type_name = infographic_type if infographic_type else "general"
        style_name = style if style else "default"
        
        results = {
            "user_prompt": user_prompt,
            "infographic_type": infographic_type,
            "style": style,
            "palette": palette,
            "doc_type": doc_type,
            "quality_threshold": threshold,
            "research_enabled": research,
            "image_model": self.image_model,
            "review_model": self.review_model,
            "research_model": self.research_model if research else None,
            "quality_met": False,
            "termination_reason": None,
            "research_data": None,
            "context_images": context_images,
            "iterations": [],
            "final_image": None,
            # None, not 0.0 -- a run whose review never completed has no score,
            # and a number here would be read as one the reviewer gave.
            "final_score": None,
            "final_reviewed": False,
            "success": False,
            "early_stop": False,
            "early_stop_reason": None
        }
        
        print(f"\n{'='*60}")
        print(f"Generating Infographic with Nano Banana 2")
        print(f"{'='*60}")
        print(f"Content: {user_prompt}")
        print(f"Type: {type_name}")
        print(f"Style: {style_name}")
        print(f"Research: {'Enabled' if research else 'Disabled'}")
        print(f"Context Images: {len(context_images)}")
        print(f"Quality Threshold: {threshold}/10")
        print(f"Max Iterations: {iterations}")
        print(f"Output: {output_path}")
        print(f"{'='*60}\n")
        
        # ===== RESEARCH PHASE =====
        enhanced_prompt = user_prompt
        if research:
            print(f"\n[Research Phase]")
            print("-" * 40)
            print(f"Researching topic for accurate data...")
            
            research_result = self.research_topic(user_prompt, infographic_type)
            results["research_data"] = research_result
            
            if research_result.get("success"):
                print(f"[OK] Research complete - gathered facts and statistics")
                
                # Enhance the prompt with researched data
                enhanced_prompt = self._enhance_prompt_with_research(user_prompt, research_result)
                
                # Save research data to file
                research_path = output_dir / f"{base_name}_research.json"
                with open(research_path, "w", encoding="utf-8") as f:
                    json.dump(research_result, f, indent=2)
                print(f"[OK] Research saved: {research_path}")
            else:
                print(f"[WARN] Research failed: {research_result.get('error', 'Unknown error')}")
                print(f"  Proceeding with original prompt...")
        
        # Build initial prompt (using enhanced prompt if research was done)
        current_prompt = self._build_generation_prompt(
            enhanced_prompt, infographic_type, style, palette, background, len(context_images)
        )
        
        for i in range(1, iterations + 1):
            print(f"\n[Iteration {i}/{iterations}]")
            print("-" * 40)
            
            # Generate image
            print(f"Generating infographic with Nano Banana 2...")
            image_data = self.generate_image(current_prompt, context_images)
            
            if not image_data:
                error_msg = getattr(self, '_last_error', 'Generation failed')
                print(f"[FAIL] Generation failed: {error_msg}")
                results["iterations"].append({
                    "iteration": i,
                    "success": False,
                    "error": error_msg
                })
                results["termination_reason"] = "generation_failed"
                break
            
            # Save iteration image
            iter_path = output_dir / f"{base_name}_v{i}{extension}"
            with open(iter_path, "wb") as f:
                f.write(image_data)
            print(f"[OK] Saved: {iter_path}")
            
            # Review the image with the vision review model
            print(f"Reviewing with {self.review_model}...")
            review = self.review_image(
                str(iter_path), enhanced_prompt, infographic_type, i, doc_type, iterations
            )
            if review.score is not None:
                print(f"[OK] Score: {review.score}/10 (threshold: {threshold}/10)")
            else:
                print(f"[WARN] Review unavailable - image kept, quality not verified")
                print(f"  Reason: {review.error}")

            # Save iteration results
            iteration_result = {
                "iteration": i,
                "image_path": str(iter_path),
                "prompt_length": len(current_prompt),
                "critique": review.critique,
                "score": review.score,
                "reviewed": review.reviewed,
                "review_error": review.error,
                "needs_improvement": review.needs_improvement,
                "success": True
            }
            results["iterations"].append(iteration_result)
            # Retain each saved draft if a later generation fails.
            results["final_image"] = str(iter_path)
            results["final_score"] = review.score
            results["final_reviewed"] = review.reviewed and review.score is not None
            results["success"] = True
            results["quality_met"] = (
                results["final_reviewed"] and review.score >= threshold
                and not review.needs_improvement
            )

            # Check if quality is acceptable
            if not review.needs_improvement:
                if results["quality_met"]:
                    print(f"\n[OK] Quality meets threshold ({review.score} >= {threshold})")
                    print(f"  No further iterations needed!")
                    reason = f"Quality score {review.score} meets threshold {threshold}"
                else:
                    # Regenerating cannot fix a reviewer that did not answer.
                    print(f"\n[WARN] Stopping without a verified score - review the image yourself")
                    reason = f"Review did not produce a score: {review.error}"
                results["final_image"] = str(iter_path)
                results["final_score"] = review.score
                results["final_reviewed"] = review.reviewed and review.score is not None
                results["success"] = True
                results["early_stop"] = True
                results["early_stop_reason"] = reason
                results["termination_reason"] = "quality_met" if results["quality_met"] else "review_unavailable"
                break

            # If this is the last iteration, keep the draft without claiming a pass.
            if i == iterations:
                results["termination_reason"] = "max_iterations"
                print(f"\n[WARN] Maximum iterations reached")
                results["final_image"] = str(iter_path)
                results["final_score"] = review.score
                results["final_reviewed"] = review.reviewed and review.score is not None
                results["success"] = True
                break

            # Quality below threshold - improve prompt
            print("\n[WARN] Reviewer requested improvements")
            print(f"Improving prompt based on feedback...")
            current_prompt = self.improve_prompt(
                enhanced_prompt, review.critique, infographic_type, style, palette, background, i + 1,
                len(context_images)
            )
        
        # Copy final version to output path
        if results["success"] and results["final_image"]:
            final_iter_path = Path(results["final_image"])
            if final_iter_path != output_path:
                import shutil
                shutil.copy(final_iter_path, output_path)
                print(f"\n[OK] Final image: {output_path}")
        
        # Save review log
        log_path = output_dir / f"{base_name}_review_log.json"
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"[OK] Review log: {log_path}")
        
        print(f"\n{'='*60}")
        print(f"Generation Complete!")
        if results["final_score"] is not None:
            print(f"Final Score: {results['final_score']}/10")
        else:
            print(f"Final Score: unavailable (the review did not produce one)")
        if results["early_stop"]:
            iterations_used = len([r for r in results['iterations'] if r.get('success')])
            print(f"Iterations Used: {iterations_used}/{iterations} (early stop)")
        print(f"{'='*60}\n")
        
        return results


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description="Generate infographics using Nano Banana 2 with smart iterative refinement",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a list infographic
  python generate_infographic_ai.py "5 benefits of meditation" -o benefits.png --type list
  
  # Generate a timeline with corporate style
  python generate_infographic_ai.py "Company history 2010-2025" -o timeline.png --type timeline --style corporate
  
  # Generate with colorblind-safe palette
  python generate_infographic_ai.py "Heart disease stats" -o stats.png --type statistical --palette wong
  
  # Generate with RESEARCH for accurate data (uses Perplexity Sonar)
  python generate_infographic_ai.py "Global AI market 2025" -o ai_market.png --type statistical --research
  
  # Generate using reference images as visual/content context
  python generate_infographic_ai.py "Create a branded hiring infographic" -o hiring.png --context-image logo.png --context-image brand_chart.png
  
  # Verbose output
  python generate_infographic_ai.py "Process diagram" -o process.png --type process -v

Infographic Types:
  statistical   - Data-driven with charts and numbers
  timeline      - Chronological events
  process       - Step-by-step instructions
  comparison    - Side-by-side comparison
  list          - Tips, facts, key points
  geographic    - Map-based visualization
  hierarchical  - Pyramid or tree structure
  anatomical    - Visual metaphor
  resume        - Professional/CV style
  social        - Social media optimized

Style Presets:
  corporate, healthcare, technology, nature, education, marketing, finance, nonprofit

Colorblind-Safe Palettes:
  wong, ibm, tol

Document Types (quality thresholds):
  marketing     8.5/10  - Marketing materials
  report        8.0/10  - Business reports
  presentation  7.5/10  - Slides/talks
  social        7.0/10  - Social media
  internal      7.0/10  - Internal use
  draft         6.5/10  - Working drafts
  default       7.5/10  - General purpose

Environment:
  OPENROUTER_API_KEY    OpenRouter API key (required)
        """
    )
    
    parser.add_argument("prompt", help="Description of the infographic content")
    parser.add_argument("-o", "--output", required=True, 
                       help="Output image path (e.g., infographic.png)")
    parser.add_argument("--type", "-t", choices=list(INFOGRAPHIC_TYPES.keys()),
                       help="Infographic type preset")
    parser.add_argument("--style", "-s", choices=list(STYLE_PRESETS.keys()),
                       help="Industry style preset")
    parser.add_argument("--palette", "-p", choices=list(PALETTE_PRESETS.keys()),
                       help="Colorblind-safe palette")
    parser.add_argument("--background", "-b", default="white",
                       help="Background color (default: white)")
    parser.add_argument("--iterations", type=int, default=3,
                       help="Maximum refinement iterations (default: 3)")
    parser.add_argument("--doc-type", default="default",
                       choices=["marketing", "report", "presentation", "social", 
                               "internal", "draft", "default"],
                       help="Document type for quality threshold (default: default)")
    parser.add_argument("--api-key", help="OpenRouter API key (or set OPENROUTER_API_KEY)")
    parser.add_argument("-v", "--verbose", action="store_true",
                       help="Verbose output")
    parser.add_argument("--research", "-r", action="store_true",
                       help="Research the topic first using Perplexity Sonar for accurate data")
    parser.add_argument("--context-image", action="append", default=[],
                       help="Reference image path to include as Nano Banana 2 context; repeat for multiple images")
    
    args = parser.parse_args()
    
    if args.iterations < 1:
        parser.error("--iterations must be at least 1")
    if Path(args.output).suffix.lower() != ".png":
        parser.error("--output must end in .png")

    # Check for API key - resolves --api-key, the environment, then any .env file
    api_key = _resolve_api_key(args.api_key)
    if not api_key:
        print("Error: OPENROUTER_API_KEY not found")
        print("\nSet it with:")
        print("  export OPENROUTER_API_KEY='your_api_key'")
        print("\nOr add OPENROUTER_API_KEY=your_api_key to a .env file")
        print("Or provide via --api-key flag")
        sys.exit(1)
    
    try:
        generator = InfographicGenerator(api_key=api_key, verbose=args.verbose)
        results = generator.generate_iterative(
            user_prompt=args.prompt,
            output_path=args.output,
            infographic_type=args.type,
            style=args.style,
            palette=args.palette,
            background=args.background,
            iterations=args.iterations,
            doc_type=args.doc_type,
            research=args.research,
            context_images=args.context_image
        )
        
        if results["success"]:
            print(f"\n[OK] Success! Infographic saved to: {args.output}")
            if results.get("quality_met"):
                iterations_used = len([r for r in results['iterations'] if r.get('success')])
                print(f"  (Completed in {iterations_used} iteration(s) - quality threshold met)")
            else:
                print(f"  [WARN] Draft retained; quality not verified as passing ({results['termination_reason']})")
            sys.exit(0)
        else:
            print(f"\n[FAIL] Generation failed. Check review log for details.")
            sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

````
