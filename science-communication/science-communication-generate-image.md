---
name: science-communication-generate-image
description: "Generates or edits images with AI models through the OpenRouter Image API (Gemini, Seedream, Recraft, GPT-Image, Riverflow). Use for photos, illustrations, artwork, concept art, visual assets, logos, and image editing or compositing from reference images. For flowcharts, circuits, pathways, and other technical diagrams, use the scientific-schematics skill instead."
relations: "design-image-prompt-engineer, science-communication-infographics, science-communication-latex-posters, science-communication-scientific-schematics, science-communication-scientific-slides"
metadata:
  category: "science-communication"
  display-name: "Generate Image"
  source-file: "science-communication/science-communication-generate-image.md"
  updated: "2026-10-20"
  color: "#0F766E"
  vibe: "Generates or edits images with AI models through the OpenRouter Image API (Gemini, Seedream, Recraft, GPT-Image, Riverflow)."
---

# Generate Image

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize science-communication-generate-image --output /tmp/science-communication-generate-image-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Generate and edit images through OpenRouter's Image API, which reaches Gemini, Seedream, Recraft,
GPT-Image, Riverflow, and other models behind one request shape.

## When to use

**Use this skill for:** photos and photorealistic images, illustrations and artwork, concept art,
presentation and poster visuals, logos and vector marks, image editing, and compositing from
reference images.

**Use `scientific-schematics` instead for:** flowcharts, circuit diagrams, biological pathways,
system architecture diagrams, CONSORT diagrams, and other technical schematics.

## API key

Generation requires an OpenRouter key. The script resolves it in this order:

1. `--api-key`
2. the `OPENROUTER_API_KEY` environment variable
3. `OPENROUTER_API_KEY=` in a `.env` file, searching the working directory upward, then the
   script's own directory

If none is present the script exits with setup instructions. Keys: https://openrouter.ai/keys

`--list-models`, `--model-info`, and `--dry-run` need no key.

## Quick start

```bash
# Generate
python scripts/generate_image.py "A beautiful sunset over mountains"

# Edit an existing image
python scripts/generate_image.py "Make the sky purple" -i photo.jpg -o edited.png
```

Run these commands from the skill directory; input and output paths resolve from the working
directory. Output defaults to `generated_image.<ext>`, using each image's returned media type
(or `.bin` when unknown). An explicit output suffix is kept, with a warning on mismatch; the
script does not transcode. OpenRouter and upstream costs are printed separately when supplied.

**Then look at the image.** Read the file back and check it before using it anywhere: composition,
aspect ratio, and any text are all things models get wrong silently.

## Choosing a model

Default: `google/gemini-3.1-flash-image`.

| Need | Model |
| --- | --- |
| General quality, prompt adherence | `google/gemini-3.1-flash-image` |
| Highest Gemini tier | `google/gemini-3-pro-image` |
| Cheap iteration | `google/gemini-3.1-flash-lite-image` (1K only), `openai/gpt-image-1-mini` |
| Photoreal control, seeded generation | `bytedance-seed/seedream-4.5` |
| Several images per request | `bytedance-seed/seedream-4.5`, `openai/gpt-image-2` (up to 10) |
| Vector / SVG output | `recraft/recraft-v4.1-vector` |
| Transparent background | `openai/gpt-image-1` with `--background transparent` |
| Legible text inside the image | `recraft/recraft-v4.1`, `sourceful/riverflow-v2.5-pro` — see the caveat below |

[references/models.md](#resource-20c4cafe6e1faf59) carries the reviewed capability and pricing snapshot. The live listing is authoritative and free:

```bash
python scripts/generate_image.py --list-models            # every model and its allowed values
python scripts/generate_image.py --list-models gemini     # filtered by substring
python scripts/generate_image.py --model-info openai/gpt-image-1   # one model, plus pricing
```

## Parameter support varies by model

This is the main thing to get right. Models advertise different parameter sets **and different
allowed values**. The CLI conservatively rejects unadvertised options; individual providers may
ignore or normalize some fields. The generic guide can lag the discovery records.

The script checks the model catalogue and requires at least one provider endpoint to accept the
complete combination before generation. Model capabilities are a union across endpoints, not a
promise that every provider supports them. Unsupported requests fail locally with legal values:

```console
$ python scripts/generate_image.py "abstract pattern" -m openai/gpt-image-2 --background transparent
Error: Request rejected before billing (1 problem):
  - background=transparent is not allowed; this model accepts: auto, opaque
```

Current examples of capability differences (reviewed 2026-09-30):

- `--resolution`: Gemini 3.1 Flash accepts `512`, `1K`, `2K`, `4K`; Flash Lite and Krea
  accept only `1K`. Seedream 5.0 Lite accepts `2K`/`4K`, while 5.0 Pro accepts `1K`/`2K`.
- `--output-format`: Riverflow 2.5 Pro accepts `png`/`jpeg`/`webp`; its Fast variant accepts
  only `jpeg`. Recraft vector models accept `svg`. OpenAI models do not advertise this flag.
- `--quality`: GPT Image 2.5 Flare/Sunburst also accept `xhigh`/`max`; Grok 2.0 accepts
  only `low`/`medium`. Inspect the specific model before selecting a quality value.
- `--background transparent` is **not available** on `gpt-image-2` or `gpt-5.4-image-2`.
  It is advertised on GPT Image 1 and 2.5. Do not combine transparency with JPEG; when no
  output format is selectable, inspect the returned file for an actual alpha channel.
- `--aspect-ratio`: GPT-5 Image and Mini now accept `1:1`, `3:2`, `2:3`, `auto`;
  GPT-5.4 Image 2 also accepts wider ratios. None accept a resolution flag in this snapshot.
- `--n` is an upper bound, not a guarantee: providers may return fewer images. Seedream 4.5
  caps at 10, Seedream 5.0 Lite at 4, and 5.0 Pro at 1. Krea does not advertise `n`.
- `--seed` is available on Seedream, Krea, Qwen and FLUX, but not Gemini or OpenAI.
  Keep the model/provider, prompt and parameters fixed; a seed is not a cross-version guarantee.

`--dry-run` performs free discovery and prints the request without generating. If discovery
fails, the command stops; `--no-preflight` explicitly bypasses it. Combining both flags is an
offline payload inspection, **not** validation of provider support.

## Writing the prompt

Prompt quality decides output quality more than model choice does. Name, in one sentence each:

1. **Subject** — what is in frame, and how much of it. "A single pipette tip above a 96-well plate."
2. **Medium and style** — photograph, watercolour, 3D render, flat vector, scientific illustration.
3. **Lighting and palette** — "soft diffuse lighting, cool blue and white palette."
4. **Composition** — "wide shot, subject left of centre, empty space on the right for a title."
5. **What to avoid** — "no text, no labels, no watermark."

Asking for empty space where a caption or title will go is the single most useful compositional
instruction for posters and slides.

Iterate cheaply: draft on `gemini-3.1-flash-lite-image`, then regenerate the wording you settled on
with the model you actually want. To refine rather than restart, feed the last output back as a
reference (`-i out.png`) and describe only the change.

## Editing and reference images

`-i/--input` is repeatable and accepts local paths, HTTP(S) URLs, or data URLs. Local files are
base64-encoded and sent as `input_references`.

```bash
# Single-image edit
python scripts/generate_image.py "Add sunglasses to the person" -i portrait.png

# Composite several references
python scripts/generate_image.py "Blend these two styles" -i style_a.png -i style_b.jpg -o blend.png

# Reference an image already on the web
python scripts/generate_image.py "Restyle as a watercolor" -i https://example.com/photo.jpg
```

Reference ranges include both a minimum and a maximum: OpenAI accepts up to 16, Gemini 3 and
Seedream up to 14, Riverflow Pro up to 10, and MAI 2.6 up to 5. Recraft v4 Styles requires
1–10 references; its regular v4/v4.1 models accept 0–1. Ming Design Layer requires exactly one,
while Ming Design and Recraft Flash are text-only. The CLI checks required and zero-reference
limits too. Local formats supported by the helper: PNG, JPEG, GIF, WebP; provider decoding rules
still apply. Local files and data URLs send their bytes; URL references are fetched by the service.
Do not use private or credential-bearing URLs. Riverflow v2 bills $0.20 per reference image.

## Worked examples

The `-o` paths are destinations the script creates, not bundled files. These are generation
examples, not authenticated end-to-end results from this review. Their request parameters were
checked against public discovery, and local encoding/response handling was tested with mocks.

```bash
# Wide hero image for a poster, with space reserved for the title
python scripts/generate_image.py \
  "Laboratory with modern equipment, photorealistic, well-lit, wide shot, \
   equipment on the left, empty wall on the right, no text" \
  --aspect-ratio 21:9 --resolution 2K -o poster/hero.png

# Conceptual illustration for a manuscript — illustrative, never presented as data
python scripts/generate_image.py \
  "Stylised illustration of immune cells surrounding a tumour cell, scientific illustration, \
   cool palette, no text" \
  --resolution 2K -o figures/immunotherapy_concept.png

# Vector logo
python scripts/generate_image.py \
  "Minimal geometric fox logo, two colors" \
  -m recraft/recraft-v4.1-vector --output-format svg -o assets/logo.svg

# Slide background with a transparent alpha channel
python scripts/generate_image.py \
  "Abstract molecular pattern, subtle, blue and white, no text" \
  -m openai/gpt-image-1 --background transparent -o slides/bg.png

# Four variations in one request
python scripts/generate_image.py \
  "Stylized neuron network illustration" \
  -m bytedance-seed/seedream-4.5 --n 4 -o variations.png
# -> up to variations_1.png ... variations_4.png

# Seeded generation (repeatability depends on the provider/model version)
python scripts/generate_image.py "A cat astronaut" \
  -m bytedance-seed/seedream-4.5 --seed 42

# Check a request costs nothing to get wrong
python scripts/generate_image.py "A cat astronaut" --resolution 4K --dry-run
```

## Script parameters

| Flag | Purpose |
| --- | --- |
| `prompt` | Image description, or the edit to apply (required unless `--list-models` / `--model-info`) |
| `-m`, `--model` | Model slug (default `google/gemini-3.1-flash-image`) |
| `-o`, `--output` | Output path; extension defaults to the returned media type |
| `-i`, `--input` | Reference image — path, URL, or data URL. Repeatable |
| `--n` | Upper bound on returned images, 1–10 and model-capped |
| `--aspect-ratio` | `1:1`, `16:9`, `9:16`, `4:3`, `3:2`, `21:9`, … — enum differs per model |
| `--resolution` | `512`, `1K`, `2K`, `4K` — tiers differ per model |
| `--quality` | Model-specific quality; checked against live values |
| `--output-format` | `png`, `jpeg`, `webp`, `svg`; model-dependent |
| `--background` | `auto`, `transparent`, `opaque` |
| `--output-compression` | 0–100, OpenAI models |
| `--seed` | Seed for repeatability where supported |
| `--api-key` | Overrides the environment and `.env` |
| `--timeout` | Request timeout, seconds (default 300) |
| `--retries` | Retries for rate limits and 5xx responses (default 2) |
| `--no-preflight` | Skip the free capability check before the billed request |
| `--dry-run` | Validate and print the request, then exit without generating |
| `--list-models` | Print the catalogue with allowed values, optionally filtered, then exit |
| `--model-info` | Print one model's allowed values and pricing, then exit |

The bundled CLI has no `--size`; use `--aspect-ratio` and `--resolution` with it.
The [current Image API](https://openrouter.ai/docs/guides/overview/multimodal/image-generation)
also documents a `size` shorthand for direct requests. API support does not imply that
this CLI exposes the parameter; check live model and endpoint capabilities.

## API shape

For direct requests without the script:

```bash
curl -s https://openrouter.ai/api/v1/images \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "google/gemini-3.1-flash-image",
    "prompt": "A red bicycle against a white wall",
    "aspect_ratio": "16:9"
  }'
```

Illustrative response (token counts and cost are not a quote):

```json
{
  "created": 1748372400,
  "data": [{ "b64_json": "<base64>", "media_type": "image/png" }],
  "usage": {
    "prompt_tokens": 4,
    "completion_tokens": 1120,
    "total_tokens": 1124,
    "cost": 0.0672,
    "completion_tokens_details": { "image_tokens": 1120 }
  }
}
```

`b64_json` is raw base64, **not** a data URL. `media_type` describes the actual format when
identifiable; it may be absent. Vector outputs use `image/svg+xml`. Never infer a file's format
from the requested filename or assume every model returns PNG. The helper rejects invalid base64
and chooses an extension per returned image.

Streaming (`"stream": true`) emits `image_generation.partial_image`, `image_generation.completed`,
and `error` events, terminating with `data: [DONE]`. Use it only when the selected endpoint advertises `supports_streaming: true`;
the bundled script uses buffered responses and does not implement SSE.

Billing is all-or-nothing: a generation is either completed and billed in full, or it fails and is
not billed — so a rejected parameter costs nothing but time. Streaming preview frames are not
charged separately. For BYOK, `usage.cost` may include an OpenRouter fee while
`usage.cost_details.upstream_inference_cost` reports upstream inference. The helper prints both;
it does not assume that BYOK always has zero OpenRouter cost or sum potentially overlapping fields.

## Cost

Inspect `--model-info` for per-endpoint billable units, input charges and resolution variants.
A per-output-image rate is not necessarily the whole request cost. The reviewed snapshot includes
Seedream 4.5 at $0.04/output image and Recraft v4.1 Vector at $0.08/output image; see
[the model reference](#resource-20c4cafe6e1faf59) for the dated rates and caveats.

Do not estimate token-billed image cost from pixel area alone: the relation between resolution,
quality and token count depends on the model. Krea currently publishes no endpoint price; the
Ming entries report zero rates, which is discovery metadata, not a guarantee of free generation.
[BYOK fees](https://openrouter.ai/docs/guides/overview/auth/byok) can apply in addition to upstream
billing. Inspect actual usage for completed calls. No paid generation was run during this review.

## Notes and caveats

- **Models cannot be trusted with text.** Words inside a generated image come back misspelled,
  garbled, or invented. Ask for "no text" and overlay real type in LaTeX, PowerPoint, or HTML — or
  use `scientific-schematics` when labels are the point.
- **A generated image is an illustration, never evidence.** It shows nothing that was measured.
  Never present one as microscopy, imaging, gel, or instrument output, never let it stand in for a
  figure that reports results, and label it as an illustration in captions. Check the target venue's current generative-AI imagery and disclosure policy before submitting.
- Generation is a paid API call. Prefer a cheap model and low resolution while iterating on wording.
- Generation can take minutes; the CLI defaults to a 300-second request timeout.
- Reference images are uploaded to OpenRouter. Do not send unpublished or sensitive data, patient
  images, or anything under embargo.
- Never hardcode the API key. Keep it in the environment or an ignored `.env`.
- Prompt specifically when editing: "change the sky to sunset colours" beats "edit the sky".
- Inspect the returned error: 401 concerns credentials, 402 credits or spending limits, and 403
  may concern permissions, guardrails or moderation. Refusals need not all share one HTTP code.
- The helper retries HTTP 429 and selected 5xx responses, but not other HTTP errors. A temporary
  402 in-flight budget limit may include `Retry-After`; inspect it before manually retrying.
- Transport failures during generation are not automatically replayed: their outcome may be
  unknown. Check OpenRouter activity before resubmitting. GET discovery failures can be retried.

## Related skills

- `scientific-schematics` — technical diagrams, flowcharts, circuits, pathways
- `scientific-slides` — presentations that embed generated visuals
- `latex-posters` — posters that embed hero images


## Runtime notes

### Environment and dependencies

Requires Python 3.9+ and network access to openrouter.ai. The bundled script uses only the standard library. Image generation requires the OPENROUTER_API_KEY credential and bills per request; listing models, inspecting a model, and --dry-run do not. Targets the OpenRouter Image API (POST /api/v1/images) documentation and public discovery reviewed on 2026-09-30.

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
        "required": true,
        "description": "OpenRouter API key used for image generation."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/models.md`](#resource-20c4cafe6e1faf59)
- [`scripts/generate_image.py`](#resource-63bae805e9651394)

<a id="resource-20c4cafe6e1faf59"></a>

### `references/models.md`

<!-- embedded-resource: {"path":"references/models.md","encoding":"utf-8","bytes":15244,"sha256":"fcce8823d585de4274a6126dacd26c4591a3c4c07981c012c3c6354844bb3b23"} -->
````markdown
# OpenRouter image model reference

Reviewed 2026-09-30 using the public [image catalogue](https://openrouter.ai/api/v1/images/models)
and all 55 corresponding `/api/v1/images/models/{model_id}/endpoints` responses. These are
read-only metadata checks, not generation benchmarks or evidence that a paid request will succeed.

```bash
python scripts/generate_image.py --list-models
python scripts/generate_image.py --list-models gemini
python scripts/generate_image.py --model-info openai/gpt-image-2.5-sunburst
```

The first endpoint returns a `data` array and each model's capability **union**. Endpoint discovery
returns an object with `id` and `endpoints`; there is no documented pagination for either list.
The CLI additionally checks that at least one endpoint accepts the whole parameter combination.
Account access, provider availability, moderation and undeclared cross-parameter constraints still
require a real request. `--model-info` prints each provider's definitive capabilities and prices.

## Catalogue snapshot

`n` and `refs` are inclusive ranges. A dash is unsupported, not unlimited; omitting `n` uses the
provider default. `n` is an upper bound and can produce fewer images. A positive `refs` minimum
means text-only generation is not supported. Prices below are **output only**, not total cost.

| Model | n | refs | stream | Output rates |
| --- | --- | --- | --- | --- |
| `black-forest-labs/flux.2-flex` | 1–1 | 0–8 | no | $0.06/megapixel |
| `black-forest-labs/flux.2-klein-4b` | 1–1 | 0–4 | no | $0.014/megapixel |
| `black-forest-labs/flux.2-max` | 1–1 | 0–8 | no | $0.07/megapixel |
| `black-forest-labs/flux.2-pro` | 1–1 | 0–8 | no | $0.03/megapixel |
| `bytedance-seed/seedream-4.5` | 1–10 | 0–14 | no | $0.04/image |
| `bytedance-seed/seedream-5-0-lite` | 1–4 | 0–14 | no | $0.035/image |
| `bytedance-seed/seedream-5-0-pro` | 1–1 | 0–14 | no | $0.045/image; $0.09/image (high_resolution) |
| `google/gemini-2.5-flash-image` | 1–1 | 0–3 | no | $0.000054/token; $0.000015/token; $0.00003/token |
| `google/gemini-3-pro-image` | 1–1 | 0–14 | no | $0.00012/token |
| `google/gemini-3-pro-image-preview` | 1–1 | 0–14 | no | $0.00006/token; $0.00012/token |
| `google/gemini-3.1-flash-image` | 1–1 | 0–14 | no | $0.00006/token |
| `google/gemini-3.1-flash-image-preview` | 1–1 | 0–14 | no | $0.00006/token |
| `google/gemini-3.1-flash-lite-image` | 1–1 | 0–14 | no | $0.00003/token |
| `inclusionai/ming-image-0.1-design` | 1–1 | 0–0 | no | $0/token |
| `inclusionai/ming-image-0.1-design-layer` | 1–1 | 1–1 | no | $0/token |
| `krea/krea-2-large` | — | 0–1 | no | not published |
| `krea/krea-2-medium` | — | 0–1 | no | not published |
| `krea/krea-2-medium-turbo` | — | 0–1 | no | not published |
| `meta/muse-image` | — | — | no | not published |
| `microsoft/mai-image-2.5` | 1–1 | 0–1 | no | $0.000047/token |
| `microsoft/mai-image-2.5-pro` | 1–1 | 0–1 | no | $0.000108/token |
| `microsoft/mai-image-2.6` | 1–1 | 0–5 | no | $0.000038/token |
| `microsoft/mai-image-2.6-flash` | 1–1 | 0–5 | no | $0.000019/token |
| `openai/gpt-5-image` | 1–10 | 0–16 | yes | $0.00004/token |
| `openai/gpt-5-image-mini` | 1–10 | 0–16 | yes | $0.000008/token |
| `openai/gpt-5.4-image-2` | 1–10 | 0–16 | yes | $0.00003/token |
| `openai/gpt-image-1` | 1–10 | 0–16 | yes | $0.00004/token |
| `openai/gpt-image-1-mini` | 1–10 | 0–16 | yes | $0.000008/token |
| `openai/gpt-image-2` | 1–10 | 0–16 | yes | $0.00003/token |
| `openai/gpt-image-2.5-flare` | 1–10 | 0–16 | yes | $0.00003/token |
| `openai/gpt-image-2.5-sunburst` | 1–10 | 0–16 | yes | $0.00003/token |
| `qwen/qwen-image-3` | 1–6 | 0–4 | no | $0.03/image (1k); $0.03/image (2k) |
| `qwen/qwen-image-3-pro` | 1–6 | 0–4 | no | $0.04/image (1k); $0.075/image (2k) |
| `recraft/recraft-v3` | 1–6 | 0–1 | no | $0.04/image |
| `recraft/recraft-v4` | 1–6 | 0–1 | no | $0.04/image |
| `recraft/recraft-v4-pro` | 1–6 | 0–1 | no | $0.25/image |
| `recraft/recraft-v4-pro-vector` | 1–6 | 0–1 | no | $0.3/image |
| `recraft/recraft-v4-styles` | 1–6 | 1–10 | no | $0.035/image |
| `recraft/recraft-v4-styles-pro` | 1–6 | 1–10 | no | $0.1/image |
| `recraft/recraft-v4-styles-pro-vector` | 1–6 | 1–10 | no | $0.12/image |
| `recraft/recraft-v4-styles-vector` | 1–6 | 1–10 | no | $0.05/image |
| `recraft/recraft-v4-vector` | 1–6 | 0–1 | no | $0.08/image |
| `recraft/recraft-v4.1` | 1–6 | 0–1 | no | $0.035/image |
| `recraft/recraft-v4.1-flash` | 1–6 | — | no | $0.007/image |
| `recraft/recraft-v4.1-pro` | 1–6 | 0–1 | no | $0.21/image |
| `recraft/recraft-v4.1-pro-vector` | 1–6 | 0–1 | no | $0.3/image |
| `recraft/recraft-v4.1-utility` | 1–6 | 0–1 | no | $0.035/image |
| `recraft/recraft-v4.1-utility-pro` | 1–6 | 0–1 | no | $0.21/image |
| `recraft/recraft-v4.1-vector` | 1–6 | 0–1 | no | $0.08/image |
| `sourceful/riverflow-v2-fast` | 1–1 | 0–4 | no | $0.02/image; $0.04/image (2k) |
| `sourceful/riverflow-v2-pro` | 1–1 | 0–10 | no | $0.15/image; $0.15/image (2k); $0.33/image (4k) |
| `sourceful/riverflow-v2.5-fast` | 1–1 | 0–4 | no | $0.019/image; $0.021/image (2k) |
| `sourceful/riverflow-v2.5-pro` | 1–1 | 0–10 | no | $0.13/image; $0.15/image (2k); $0.17/image (4k) |
| `x-ai/grok-imagine-image-2.0` | 1–1 | 0–3 | no | $0.04/image (low_1k); $0.06/image (low_2k); $0.06/image (medium_1k); $0.08/image (medium_2k) |
| `x-ai/grok-imagine-image-quality` | 1–1 | 0–3 | no | $0.05/image (1k); $0.07/image (2k) |

`meta/muse-image` was listed but returned no provider endpoints: catalogue membership does not
establish availability. Krea returned empty pricing arrays. Ming's zero published rates are not a
promise of permanently free generation. Gemini 2.5 and Gemini 3 Pro Preview offer multiple
endpoints/tiers with different prices; inspect the endpoint and routing tag instead of assuming
the lowest rate. Gemini 3 Pro's Vertex endpoint advertises only 1K/2K although its model union
includes 4K through AI Studio.

Input charges matter: Riverflow v2 reports $0.20/reference and $0.03/font; Seedream 5.0 Pro
reports $0.003/input image; Grok reports $0.01/input image. OpenAI and MAI advertise input token
rates. Recraft Styles charges $0.005/request for the input-reference line. Inspect every pricing
line and its `billable`, `unit`, and optional `variant`; do not multiply a token or megapixel rate
as if it were per image. The discovery schema supplies variant labels but does not always explain
how they map to a particular request (for example Seedream Pro's `high_resolution`).

## Allowed values

This table records the full advertised value sets for the CLI's format, size-tier, quality and
background knobs. `seed` is supported when present in discovery; a boolean capability descriptor
means support, **not** that the seed request value should be boolean. Send an integer seed.

| Model | resolution | output_format | quality | background | seed |
| --- | --- | --- | --- | --- | --- |
| `black-forest-labs/flux.2-flex` | — | png, jpeg | — | — | yes |
| `black-forest-labs/flux.2-klein-4b` | — | png, jpeg | — | — | yes |
| `black-forest-labs/flux.2-max` | — | png, jpeg | — | — | yes |
| `black-forest-labs/flux.2-pro` | — | png, jpeg | — | — | yes |
| `bytedance-seed/seedream-4.5` | 1K, 2K, 4K | — | — | — | yes |
| `bytedance-seed/seedream-5-0-lite` | 2K, 4K | — | — | — | yes |
| `bytedance-seed/seedream-5-0-pro` | 1K, 2K | — | — | — | yes |
| `google/gemini-2.5-flash-image` | — | — | — | — | — |
| `google/gemini-3-pro-image` | 1K, 2K, 4K | — | — | — | — |
| `google/gemini-3-pro-image-preview` | 1K, 2K, 4K | — | — | — | — |
| `google/gemini-3.1-flash-image` | 512, 1K, 2K, 4K | — | — | — | — |
| `google/gemini-3.1-flash-image-preview` | 512, 1K, 2K, 4K | — | — | — | — |
| `google/gemini-3.1-flash-lite-image` | 1K | — | — | — | — |
| `inclusionai/ming-image-0.1-design` | — | png, jpeg, webp | — | — | — |
| `inclusionai/ming-image-0.1-design-layer` | — | png, webp | — | — | — |
| `krea/krea-2-large` | 1K | — | — | — | yes |
| `krea/krea-2-medium` | 1K | — | — | — | yes |
| `krea/krea-2-medium-turbo` | 1K | — | — | — | yes |
| `meta/muse-image` | — | — | — | — | — |
| `microsoft/mai-image-2.5` | — | — | — | — | — |
| `microsoft/mai-image-2.5-pro` | — | — | — | — | — |
| `microsoft/mai-image-2.6` | — | — | — | — | — |
| `microsoft/mai-image-2.6-flash` | — | — | — | — | — |
| `openai/gpt-5-image` | — | — | auto, low, medium, high | auto, transparent, opaque | — |
| `openai/gpt-5-image-mini` | — | — | auto, low, medium, high | auto, transparent, opaque | — |
| `openai/gpt-5.4-image-2` | — | — | auto, low, medium, high | auto, opaque | — |
| `openai/gpt-image-1` | — | — | auto, low, medium, high | auto, transparent, opaque | — |
| `openai/gpt-image-1-mini` | — | — | auto, low, medium, high | auto, transparent, opaque | — |
| `openai/gpt-image-2` | — | — | auto, low, medium, high | auto, opaque | — |
| `openai/gpt-image-2.5-flare` | — | — | auto, low, medium, high, xhigh, max | auto, transparent, opaque | — |
| `openai/gpt-image-2.5-sunburst` | — | — | auto, low, medium, high, xhigh, max | auto, transparent, opaque | — |
| `qwen/qwen-image-3` | 1K, 2K | — | — | — | yes |
| `qwen/qwen-image-3-pro` | 1K, 2K | — | — | — | yes |
| `recraft/recraft-v3` | — | — | — | — | — |
| `recraft/recraft-v4` | — | — | — | — | — |
| `recraft/recraft-v4-pro` | — | — | — | — | — |
| `recraft/recraft-v4-pro-vector` | — | svg | — | — | — |
| `recraft/recraft-v4-styles` | — | — | — | — | — |
| `recraft/recraft-v4-styles-pro` | — | — | — | — | — |
| `recraft/recraft-v4-styles-pro-vector` | — | svg | — | — | — |
| `recraft/recraft-v4-styles-vector` | — | svg | — | — | — |
| `recraft/recraft-v4-vector` | — | svg | — | — | — |
| `recraft/recraft-v4.1` | — | — | — | — | — |
| `recraft/recraft-v4.1-flash` | — | — | — | — | — |
| `recraft/recraft-v4.1-pro` | — | — | — | — | — |
| `recraft/recraft-v4.1-pro-vector` | — | svg | — | — | — |
| `recraft/recraft-v4.1-utility` | — | — | — | — | — |
| `recraft/recraft-v4.1-utility-pro` | — | — | — | — | — |
| `recraft/recraft-v4.1-vector` | — | svg | — | — | — |
| `sourceful/riverflow-v2-fast` | 1K, 2K, 4K | — | — | — | — |
| `sourceful/riverflow-v2-pro` | 1K, 2K, 4K | — | — | — | — |
| `sourceful/riverflow-v2.5-fast` | 1K, 2K | jpeg | — | auto, transparent, opaque | — |
| `sourceful/riverflow-v2.5-pro` | 1K, 2K, 4K | png, jpeg, webp | — | auto, transparent, opaque | — |
| `x-ai/grok-imagine-image-2.0` | 1K, 2K | — | low, medium | — | — |
| `x-ai/grok-imagine-image-quality` | 1K, 2K | — | — | — | — |

The generic guide's OpenAI example includes `output_format`, but current OpenAI endpoint discovery
does not advertise it. The helper follows discovery and rejects it unless preflight is explicitly
bypassed. Recraft vector models now advertise `output_format: svg`; use that value only where
listed. Riverflow Fast advertises both JPEG-only output and transparent backgrounds: the helper
rejects their explicit combination, because JPEG has no alpha channel. Validate actual output
when requesting transparency with an omitted format too.

### Aspect ratios

Read `--model-info` for the complete enum. Several important boundaries:

- GPT Image 1, 1 Mini, GPT-5 Image and Mini: `1:1`, `3:2`, `2:3`, `auto`.
- GPT Image 2, 2.5 Flare/Sunburst and GPT-5.4 Image 2 additionally accept `4:3`, `3:4`,
  `16:9`, `9:16`, `21:9`.
- Regular Recraft v3/v4/v4.1: `1:1`, `4:3`, `3:4`, `16:9`, `9:16`, `auto`.
  Recraft Styles also accepts `2:1`, `1:2`, `3:2`, `2:3`, `5:4`, `4:5`.
- Gemini 3.1 Flash/Flash Lite include extreme ratios `1:4`, `1:8`, `4:1`, `8:1`;
  Gemini 3 Pro and 2.5 Flash do not.
- Krea accepts `1:1`, `4:3`, `3:2`, `16:9`, `4:5`, `2:3`, `9:16` and no `auto`.

The CLI has no `--size` flag. Direct Image API requests can use `size` as a tier (`2K`) or explicit
pixels (`2048x2048`); explicit pixels override normalization, and contradictory resolution/aspect
settings cause 400 errors. A `resolution` tier is not a promise of exact pixel dimensions.

## Provider options and routing

[The Image API guide](https://openrouter.ai/docs/guides/overview/multimodal/image-generation)
documents `provider.only`, `order`, `ignore`, `sort` and `allow_fallbacks`. Use an endpoint's
`provider_tag` for routing; a null tag means provider-level routing is unavailable. Options use the
separate `provider_slug` key under `provider.options`. The helper prints both but does not expose
routing/options flags. Do not put passthrough options at the request top level.

Current passthrough sets differ even within a family:

- Regular Recraft: `style`, `controls`, `text_layout`; Flash: `controls` only;
  Styles: `style_id`, `style_match`, `controls`, `random_seed`.
- Krea: `styles`, `moodboards`, `image_style_references`, `creativity`, `intensity`, `complexity`,
  `movement`, `strength`.
- OpenAI: `moderation`; Gemini: `cachedContent`; Riverflow: `font_inputs`.
- MAI 2.6: `web_grounding`; FLUX: `steps`, `guidance`, `safety_tolerance`.

An allowed key does not validate nested types, option values, or model/provider restrictions.

## Response, streaming and billing

Generation uses authenticated `POST https://openrouter.ai/api/v1/images` with a Bearer API key and
JSON `model`/`prompt`. References use `input_references[].image_url.url` plus `type: image_url`,
with HTTP(S) or base64 data URLs. Buffered output is `data[].b64_json` (raw base64) with optional
`media_type` and `usage`. There is no task polling/pagination in this synchronous workflow.

Only use SSE when the endpoint advertises streaming. Its `data:` JSON has `type` equal to
`image_generation.partial_image`, `image_generation.completed`, or `error`; final `[DONE]` is not
itself an image or proof of success. Completed events carry `b64_json`, optional `media_type`,
`created` and `usage`. The CLI does not stream.

The Image API documents full billing for completed generations and none for failed/cancelled
ones. Preview frames are not separate billable images. A local timeout or malformed response does
not by itself establish server-side billing status; inspect activity before replaying a request.

[Usage accounting](https://openrouter.ai/docs/cookbook/administration/usage-accounting) defines
`usage.cost` as the OpenRouter charge and `usage.cost_details.upstream_inference_cost` as upstream
inference cost. [BYOK](https://openrouter.ai/docs/guides/overview/auth/byok) may incur an OpenRouter
fee after its plan allowance. Display both fields without blindly adding them, and do not assume
`cost: 0` means an upstream provider did no billable work. Pixel area alone does not determine
output token count; old claims that 4K always costs sixteen times 1K were unsupported.

````

<a id="resource-63bae805e9651394"></a>

### `scripts/generate_image.py`

<!-- embedded-resource: {"path":"scripts/generate_image.py","encoding":"utf-8","bytes":32385,"sha256":"977b40ddc398a6e62f13e61482237363251b5d4b17b9997e947e2ef87fb12a6a"} -->
````python
#!/usr/bin/env python3
"""
Generate and edit images through the OpenRouter Image API (POST /api/v1/images).

The Image API is model-agnostic: the same request shape reaches Gemini,
Seedream, Recraft, GPT-Image, Riverflow, and the rest of the image catalogue.
Responses carry base64 payloads in ``data[].b64_json`` alongside the concrete
``media_type``, so the output extension follows what the model actually
returned rather than an assumption.

Reference images (image-to-image and editing) go in ``input_references`` as
HTTP(S) URLs or base64 data URLs.

Parameter support differs by model and endpoint. Every generation is preceded
by free model and endpoint metadata lookups that validate advertised support
locally before anything is billed (``--no-preflight`` skips them). Only the
standard library is required.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import difflib
import http.client
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = "https://openrouter.ai/api/v1"
IMAGES_URL = f"{API_BASE}/images"
MODELS_URL = f"{API_BASE}/images/models"

DEFAULT_MODEL = "google/gemini-3.1-flash-image"

# media_type -> file extension. Vector-capable models return image/svg+xml.
EXTENSIONS = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/svg+xml": ".svg",
}

# Suffixes that name the same format, so `-o out.jpeg` for an image/jpeg
# response is not reported as a mismatch.
SUFFIX_ALIASES = {
    ".jpg": {".jpg", ".jpeg"},
    ".jpeg": {".jpg", ".jpeg"},
    ".svg": {".svg"},
}

# Local file extension -> MIME type, for encoding reference images.
INPUT_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
}

# Request parameters that carry a per-model capability spec. `model`, `prompt`,
# and `input_references` are handled separately.
VALIDATED_PARAMETERS = (
    "n",
    "aspect_ratio",
    "resolution",
    "quality",
    "output_format",
    "background",
    "output_compression",
    "seed",
)

RETRY_STATUS = frozenset({429, 500, 502, 503, 504})

# Ceiling for an image the response asks us to download rather than inlining.
# A 4K PNG is a few tens of megabytes; anything past this is not an image we want.
MAX_DOWNLOAD_BYTES = 64 * 1024 * 1024

class ApiError(RuntimeError):
    """An error surfaced by the OpenRouter API or the transport beneath it."""


class RequestRejected(ApiError):
    """The request cannot succeed as built, caught before it is billed."""


def find_api_key(explicit: str | None = None) -> str:
    """Resolve the API key from --api-key, the environment, then any .env file.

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
            if line.startswith("export "):
                line = line[len("export "):].strip()
            if line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.partition("=")
            if name.strip() == "OPENROUTER_API_KEY":
                value = value.strip().strip('"').strip("'")
                if value:
                    return value

    raise ApiError(
        "OPENROUTER_API_KEY not found.\n"
        "  export OPENROUTER_API_KEY=your-key\n"
        "  or add OPENROUTER_API_KEY=your-key to a .env file\n"
        "  or pass --api-key\n"
        "Keys: https://openrouter.ai/keys"
    )


def encode_reference(source: str) -> str:
    """Return an image reference as a URL the API accepts.

    HTTP(S) URLs and existing data URLs pass through; local paths are read and
    encoded as base64 data URLs.
    """
    if source.startswith(("http://", "https://", "data:")):
        return source

    path = Path(source)
    if not path.is_file():
        raise ApiError(f"Reference image not found: {source}")

    mime = INPUT_MIME.get(path.suffix.lower())
    if mime is None:
        supported = ", ".join(sorted(INPUT_MIME))
        raise ApiError(
            f"Unsupported reference image type '{path.suffix}' ({source}). "
            f"Supported: {supported}"
        )

    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def request_bytes(
    url: str,
    api_key: str | None,
    payload: dict | None,
    timeout: float,
    retries: int = 2,
    accept: str = "application/json",
    max_bytes: int | None = None,
) -> bytes:
    """POST (or GET when payload is None), retrying transient failures.

    Rate limits and selected 5xx responses retry with bounded backoff. Other
    HTTP errors are surfaced for inspection. Ambiguous transport failures only
    retry GET requests, never generation POSTs.
    """
    headers = {"Accept": accept}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    attempt = 0
    while True:
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if max_bytes is None:
                    return resp.read()
                body = resp.read(max_bytes + 1)
                if len(body) > max_bytes:
                    raise ApiError(f"Refusing a response larger than {max_bytes} bytes: {url}")
                return body
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            retryable = exc.code in RETRY_STATUS
            if retryable and attempt < retries:
                delay = retry_delay(exc.headers.get("Retry-After"), attempt)
                print(
                    f"HTTP {exc.code} from OpenRouter; retrying in {delay:.0f}s "
                    f"({attempt + 1}/{retries})",
                    file=sys.stderr,
                )
                time.sleep(delay)
                attempt += 1
                continue
            raise ApiError(f"OpenRouter returned HTTP {exc.code}: {error_detail(exc.code, body)}") from exc
        except (OSError, http.client.HTTPException) as exc:
            reason = getattr(exc, "reason", str(exc))
            # A dropped connection does not prove a POST was never processed.
            # Do not automatically submit another potentially billed generation.
            if payload is None and attempt < retries:
                delay = retry_delay(None, attempt)
                print(
                    f"Could not reach OpenRouter ({reason}); retrying in {delay:.0f}s "
                    f"({attempt + 1}/{retries})",
                    file=sys.stderr,
                )
                time.sleep(delay)
                attempt += 1
                continue
            hint = " Generation outcome is unknown; check activity before resubmitting." if payload is not None else ""
            raise ApiError(f"Could not reach OpenRouter: {reason}.{hint}") from exc


def retry_delay(retry_after: str | None, attempt: int) -> float:
    """Seconds to wait before the next attempt: Retry-After, else backoff."""
    if retry_after:
        try:
            return max(1.0, min(60.0, float(retry_after)))
        except ValueError:
            pass
    return float(2 ** min(attempt, 6)) if attempt < 6 else 60.0


def error_detail(status: int, body: str) -> str:
    """Extract the API's error message and add a hint for the usual causes."""
    detail = body
    try:
        parsed = json.loads(body)
        detail = parsed.get("error", {}).get("message") or body
    except (json.JSONDecodeError, AttributeError):
        pass

    hint = ""
    if status == 400:
        hint = (
            "\nParameter support and allowed values are per-model. Inspect this model:\n"
            "  python generate_image.py --model-info MODEL"
        )
    elif status == 402:
        hint = "\nCheck credits, key spending limits, and any in-flight budget Retry-After header."
    elif status in (401, 403):
        hint = (
            "\nCheck the key and its credit balance: https://openrouter.ai/keys\n"
            "A 403 can also reflect permissions, guardrails, or content policy; inspect the error."
        )
    return f"{detail}{hint}"


def request_json(url: str, api_key: str | None, payload: dict | None, timeout: float,
                 retries: int = 2) -> Any:
    """POST or GET and decode the JSON response."""
    raw = request_bytes(url, api_key, payload, timeout, retries)
    try:
        result = json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ApiError(f"OpenRouter returned a non-JSON response: {exc}") from exc
    if not isinstance(result, dict):
        raise ApiError("OpenRouter returned a JSON response that is not an object.")
    if result.get("error"):
        raise ApiError(f"OpenRouter returned an error: {error_detail(0, json.dumps(result))}")
    return result


def fetch_catalogue(timeout: float, retries: int = 2) -> dict[str, dict]:
    """Return the image catalogue keyed by model id. Needs no API key."""
    result = request_json(MODELS_URL, None, None, timeout, retries)
    data = result.get("data")
    if not isinstance(data, list) or any(not isinstance(m, dict) for m in data):
        raise ApiError("Image model discovery returned no valid data array.")
    return {m["id"]: m for m in data if m.get("id")}


def fetch_endpoints(model_id: str, timeout: float, retries: int = 2) -> list[dict]:
    """Public endpoint records contain definitive capabilities, unlike the union."""
    result = request_json(f"{MODELS_URL}/{model_id}/endpoints", None, None, timeout, retries)
    endpoints = result.get("endpoints")
    if not isinstance(endpoints, list) or any(not isinstance(e, dict) for e in endpoints):
        raise ApiError("Image endpoint discovery returned no endpoints array.")
    return endpoints


def describe_spec(spec: dict) -> str:
    """Render one capability spec as the values or range it permits."""
    if not isinstance(spec, dict):
        return "supported"
    if spec.get("type") == "enum":
        return ", ".join(str(v) for v in spec.get("values", []))
    if spec.get("type") == "range":
        return f"{spec.get('min', '?')}-{spec.get('max', '?')}"
    return "supported"


def spec_problem(name: str, value: Any, spec: dict) -> str | None:
    """Return a message if `value` violates `spec`, else None."""
    if not isinstance(spec, dict):
        return None
    kind = spec.get("type")
    if kind == "enum":
        allowed = [str(v) for v in spec.get("values", [])]
        if allowed and str(value) not in allowed:
            return f"{name}={value} is not allowed; this model accepts: {', '.join(allowed)}"
    elif kind == "range":
        low, high = spec.get("min"), spec.get("max")
        if isinstance(value, (int, float)):
            if low is not None and value < low:
                return f"{name}={value} is below this model's minimum of {low}"
            if high is not None and value > high:
                return f"{name}={value} exceeds this model's maximum of {high}"
    return None


def models_supporting(catalogue: dict[str, dict], parameter: str, value: Any = None) -> list[str]:
    """Model ids that accept `parameter`, and `value` for it when given."""
    matches = []
    for model_id, model in catalogue.items():
        spec = (model.get("supported_parameters") or {}).get(parameter)
        if spec is None:
            continue
        if value is not None and spec_problem(parameter, value, spec):
            continue
        matches.append(model_id)
    return sorted(matches)


def preflight(payload: dict, catalogue: dict[str, dict], endpoints: list[dict] | None = None) -> None:
    """Validate the request against the model's advertised capabilities.

    This is a conservative check of advertised metadata, not a guarantee of
    provider behavior or account access. Errors are collected so one run reports
    all parameter problems.
    """
    model_id = payload["model"]
    model = catalogue.get(model_id)
    if model is None:
        close = difflib.get_close_matches(model_id, sorted(catalogue), n=3, cutoff=0.4)
        suggestion = f" Did you mean: {', '.join(close)}?" if close else ""
        raise RequestRejected(
            f"'{model_id}' is not in the OpenRouter image catalogue.{suggestion}\n"
            "  python generate_image.py --list-models"
        )

    supported = model.get("supported_parameters") or {}
    problems: list[str] = []

    for name in VALIDATED_PARAMETERS:
        if name not in payload:
            continue
        spec = supported.get(name)
        if spec is None:
            others = models_supporting(catalogue, name, payload[name])
            alternatives = f"\n    Models that accept it: {', '.join(others[:6])}" if others else ""
            problems.append(
                f"{name} is not supported by {model_id}"
                f" (it accepts: {', '.join(sorted(supported)) or 'nothing but model and prompt'})"
                f"{alternatives}"
            )
            continue
        issue = spec_problem(name, payload[name], spec)
        if issue:
            problems.append(issue)

    references = payload.get("input_references") or []
    spec = supported.get("input_references")
    if spec is None:
        if references:
            problems.append(f"{model_id} does not accept reference images")
    elif isinstance(spec, dict):
        minimum, maximum = spec.get("min", 0), spec.get("max")
        if minimum is not None and len(references) < minimum:
            problems.append(f"{model_id} requires at least {minimum} reference images")
        if maximum is not None and len(references) > maximum:
            problems.append(f"{len(references)} reference images given; {model_id} accepts at most {maximum}")

    if payload.get("background") == "transparent" and payload.get("output_format") == "jpeg":
        problems.append("transparent background requires PNG or WebP, not JPEG")

    if not problems and endpoints is not None:
        # A union may advertise A and B even when no single endpoint accepts both.
        for endpoint in endpoints:
            try:
                preflight(payload, {model_id: {"supported_parameters": endpoint.get("supported_parameters", {})}})
            except RequestRejected:
                continue
            break
        else:
            problems.append("no advertised provider endpoint accepts this complete parameter combination")

    if problems:
        listed = "\n  - ".join(problems)
        raise RequestRejected(
            f"Request rejected before billing ({len(problems)} problem"
            f"{'s' if len(problems) > 1 else ''}):\n  - {listed}\n"
            f"Inspect the model: python generate_image.py --model-info {model_id}\n"
            "Bypass this check with --no-preflight."
        )


def build_payload(args: argparse.Namespace) -> dict:
    """Assemble the request body, omitting every parameter the caller left unset.

    Omission matters: providers advertise different parameter sets, and an
    unsupported field may be rejected or ignored.
    """
    payload: dict[str, Any] = {"model": args.model, "prompt": args.prompt}

    optional = {
        "n": args.n,
        "aspect_ratio": args.aspect_ratio,
        "resolution": args.resolution,
        "quality": args.quality,
        "output_format": args.output_format,
        "background": args.background,
        "output_compression": args.output_compression,
        "seed": args.seed,
    }
    payload.update({key: value for key, value in optional.items() if value is not None})

    if args.input:
        payload["input_references"] = [
            {"type": "image_url", "image_url": {"url": encode_reference(src)}}
            for src in args.input
        ]

    return payload


def redacted_payload(payload: dict) -> dict:
    """Copy the payload with base64 reference blobs shortened, for printing."""
    shown = dict(payload)
    references = shown.get("input_references")
    if references:
        trimmed = []
        for ref in references:
            url = ((ref.get("image_url") or {}).get("url")) or ""
            if url.startswith("data:") and len(url) > 80:
                head = url.split(",", 1)[0]
                url = f"{head},<{len(url)} chars of base64>"
            trimmed.append({"type": ref.get("type"), "image_url": {"url": url}})
        shown["input_references"] = trimmed
    return shown


def acceptable_suffixes(media_type: str) -> set[str]:
    """Suffixes that correctly name `media_type`, including spelling variants."""
    extension = EXTENSIONS.get(normalise_media_type(media_type), ".bin")
    return SUFFIX_ALIASES.get(extension, {extension})


def normalise_media_type(media_type: str) -> str:
    """Strip parameters and case from a media type: 'IMAGE/PNG; x=1' -> 'image/png'."""
    return media_type.split(";", 1)[0].strip().lower()


def output_paths(requested: str | None, media_type: str, count: int) -> list[Path]:
    """Choose filenames for the returned images.

    The extension follows the model's media_type unless the caller named a file
    explicitly, in which case their choice is kept and a real mismatch -- not a
    mere spelling variant -- is reported.
    """
    extension = EXTENSIONS.get(normalise_media_type(media_type), ".bin")

    if requested is None:
        stem, suffix = Path("generated_image"), extension
    else:
        given = Path(requested)
        stem, suffix = given.with_suffix(""), given.suffix or extension
        if given.suffix and given.suffix.lower() not in acceptable_suffixes(media_type):
            print(
                f"Note: model returned {media_type} but --output ends in "
                f"'{given.suffix}'; writing the returned bytes under that name.",
                file=sys.stderr,
            )

    if count == 1:
        return [stem.with_suffix(suffix)]
    return [stem.parent / f"{stem.name}_{i + 1}{suffix}" for i in range(count)]


def image_bytes(item: dict, timeout: float) -> bytes | None:
    """Decode one response entry, downloading it if it arrived as a URL."""
    payload = item.get("b64_json")
    if payload:
        if not isinstance(payload, str):
            raise ApiError("Image response b64_json must be a string.")
        if payload.startswith("data:") and "," in payload:
            payload = payload.split(",", 1)[1]
        try:
            content = base64.b64decode(payload, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ApiError("Image response contains invalid base64 data.") from exc
        if not content:
            raise ApiError("Image response contains empty image data.")
        return content

    url = item.get("url")
    if not url:
        return None

    # The documented response inlines base64, so this branch only runs if a
    # provider hands back a link instead. The URL comes from the response rather
    # than from the caller, so require HTTPS and cap what we are willing to read.
    if not url.startswith("https://"):
        raise ApiError(f"Refusing to fetch a non-HTTPS image URL from the response: {url}")
    return request_bytes(
        url, None, None, timeout, retries=1, accept="image/*", max_bytes=MAX_DOWNLOAD_BYTES
    )


def save_images(result: dict, requested_output: str | None, timeout: float = 60.0) -> list[Path]:
    """Decode data[] into files and return the paths written."""
    items = result.get("data")
    if not isinstance(items, list) or not items:
        raise ApiError(
            "Response contained no images.\n"
            f"Raw response: {json.dumps(result, indent=2)[:800]}"
        )

    decoded: list[tuple[dict, bytes]] = []
    for item in items:
        if not isinstance(item, dict):
            raise ApiError("Image response contains a non-object data entry.")
        content = image_bytes(item, timeout)
        if content is None:
            print(f"Skipping an entry with no image data: {list(item)}", file=sys.stderr)
            continue
        decoded.append((item, content))

    if not decoded:
        raise ApiError("Response carried image entries but none contained data.")

    # Numbering is assigned after skipping empty entries so the written files
    # are always _1.._n with no gaps.
    written: list[Path] = []

    for index, (item, content) in enumerate(decoded):
        media_type = item.get("media_type") or "application/octet-stream"
        path = output_paths(requested_output, media_type, len(decoded))[index]
        if media_type == "application/octet-stream":
            print("Note: response omitted media_type; verify the saved file's format.", file=sys.stderr)
        if str(path.parent) not in ("", "."):
            path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        written.append(path)

    return written


def format_cost(cost: Any) -> str:
    """Render a USD amount in decimal, never scientific notation."""
    if not isinstance(cost, (int, float)):
        return str(cost)
    return f"{cost:.8f}".rstrip("0").rstrip(".") or "0"


def format_pricing(pricing: list[dict] | None) -> list[str]:
    """Render an endpoint's pricing entries as readable lines."""
    if not pricing:
        return ["    pricing: not published for this model"]
    lines = []
    for entry in pricing:
        variant = f" ({entry['variant']})" if entry.get("variant") else ""
        lines.append(
            f"    pricing: ${format_cost(entry.get('cost_usd'))} per {entry.get('unit', '?')}"
            f" of {entry.get('billable', '?')}{variant}"
        )
    return lines


def cost_lines(usage: dict) -> list[str]:
    """Report OpenRouter charges and upstream cost separately, without double-counting."""
    cost = usage.get("cost")
    upstream = (usage.get("cost_details") or {}).get("upstream_inference_cost")

    lines = []
    if cost is not None:
        lines.append(f"OpenRouter cost: ${format_cost(cost)} reported")
    if upstream is not None:
        label = " (BYOK)" if usage.get("is_byok") else ""
        lines.append(f"Upstream inference cost{label}: ${format_cost(upstream)} reported")

    image_tokens = (usage.get("completion_tokens_details") or {}).get("image_tokens")
    if image_tokens:
        lines.append(f"Image tokens: {image_tokens}")
    return lines


def print_model(model: dict) -> None:
    """Print one catalogue entry with its per-parameter allowed values."""
    params = model.get("supported_parameters") or {}
    n_spec = params.get("n") or {}
    refs = params.get("input_references") or {}
    print(model.get("id", "?"))
    per_request = f"up to {n_spec.get('max', 1)}" if n_spec else "1 (n not accepted)"
    minimum_refs = refs.get("min", 0)
    print(
        f"    images/request: {per_request}"
        f" | reference images: {minimum_refs}-{refs.get('max', 0)}"
        f" | streaming: {'yes' if model.get('supports_streaming') else 'no'}"
    )
    for name in sorted(params):
        if name in ("n", "input_references"):
            continue
        print(f"    {name}: {describe_spec(params[name])}")


def list_models(timeout: float, substring: str = "") -> int:
    """Print the image catalogue with each model's parameters and their values."""
    catalogue = fetch_catalogue(timeout)
    if not catalogue:
        print("No models returned.", file=sys.stderr)
        return 1

    selected = [m for mid, m in sorted(catalogue.items()) if substring.lower() in mid.lower()]
    if not selected:
        print(f"No image model id contains '{substring}'.", file=sys.stderr)
        return 1

    scope = f" matching '{substring}'" if substring else ""
    print(f"{len(selected)} image models available{scope}\n")
    for model in selected:
        print_model(model)
    return 0


def model_info(model_id: str, timeout: float) -> int:
    """Print one model's allowed values, passthrough parameters, and pricing."""
    catalogue = fetch_catalogue(timeout)
    if model_id not in catalogue:
        close = difflib.get_close_matches(model_id, sorted(catalogue), n=3, cutoff=0.4)
        hint = f" Did you mean: {', '.join(close)}?" if close else ""
        print(f"'{model_id}' is not in the image catalogue.{hint}", file=sys.stderr)
        return 1

    print_model(catalogue[model_id])
    endpoints = fetch_endpoints(model_id, timeout)
    if not endpoints:
        print("    No provider endpoints currently advertised.")
    for endpoint in endpoints:
        print(f"    provider: {endpoint.get('provider_name', '?')}")
        print(f"    options key: {endpoint.get('provider_slug')} | routing tag: {endpoint.get('provider_tag')}")
        print(f"    endpoint streaming: {bool(endpoint.get('supports_streaming'))}")
        for name, spec in sorted((endpoint.get("supported_parameters") or {}).items()):
            print(f"    endpoint {name}: {describe_spec(spec)}")
        for line in format_pricing(endpoint.get("pricing")):
            print(line)
        passthrough = endpoint.get("allowed_passthrough_parameters") or []
        if passthrough:
            print(f"    passthrough (direct API only): {', '.join(passthrough)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate or edit images via the OpenRouter Image API.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate with the default model
  python generate_image.py "A beautiful sunset over mountains"

  # Pick a model and shape
  python generate_image.py "A cat in space" -m google/gemini-3-pro-image --aspect-ratio 16:9

  # Edit an existing image
  python generate_image.py "Make the sky purple" -i photo.jpg -o edited.png

  # Composite from several references (model-dependent limit)
  python generate_image.py "Blend these styles" -i a.png -i b.png -o blended.png

  # Vector output
  python generate_image.py "Minimal fox logo" -m recraft/recraft-v4-vector -o logo.svg

  # Validate the request and print the payload without generating or billing
  python generate_image.py "A cat astronaut" --resolution 4K --dry-run

  # Inspect the catalogue, or one model's allowed values and pricing
  python generate_image.py --list-models gemini
  python generate_image.py --model-info openai/gpt-image-1
""",
    )

    parser.add_argument("prompt", nargs="?", help="Description of the image, or the edit to apply")
    parser.add_argument("--model", "-m", default=DEFAULT_MODEL,
                        help=f"Model slug (default: {DEFAULT_MODEL})")
    parser.add_argument("--output", "-o",
                        help="Output path; extension defaults to the returned media type")
    parser.add_argument("--input", "-i", action="append", metavar="IMAGE",
                        help="Reference image: local path, HTTP(S) URL, or data URL. Repeatable.")
    parser.add_argument("--n", type=int, help="Number of images (model-dependent maximum)")
    parser.add_argument("--aspect-ratio", help="e.g. 1:1, 16:9, 9:16, 4:3 (enum differs per model)")
    parser.add_argument("--resolution", help="Tier: 512, 1K, 2K, 4K (support differs per model)")
    parser.add_argument("--quality", help="Quality value; validated against live model capabilities")
    parser.add_argument("--output-format", choices=["png", "jpeg", "webp", "svg"])
    parser.add_argument("--background", choices=["auto", "transparent", "opaque"])
    parser.add_argument("--output-compression", type=int, metavar="0-100",
                        help="Compression for webp/jpeg output")
    parser.add_argument("--seed", type=int, help="Seed for deterministic output, where supported")
    parser.add_argument("--api-key", help="Overrides OPENROUTER_API_KEY and any .env file")
    parser.add_argument("--timeout", type=float, default=300.0,
                        help="Request timeout in seconds (default: 300)")
    parser.add_argument("--retries", type=int, default=2, metavar="N",
                        help="Retries for rate limits and 5xx responses (default: 2)")
    parser.add_argument("--no-preflight", action="store_true",
                        help="Skip the free capability check before the billed request")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate and print the request, then exit without generating")
    parser.add_argument("--list-models", nargs="?", const="", metavar="SUBSTRING",
                        help="List image models and their allowed values, then exit")
    parser.add_argument("--model-info", metavar="MODEL",
                        help="Print one model's allowed values and pricing, then exit")

    args = parser.parse_args(argv)

    try:
        if not math.isfinite(args.timeout) or args.timeout <= 0:
            parser.error("--timeout must be a positive finite number")
        if args.retries < 0:
            parser.error("--retries must be nonnegative")
        if args.list_models is not None:
            return list_models(args.timeout, args.list_models)

        if args.model_info:
            return model_info(args.model_info, args.timeout)

        if not args.prompt:
            parser.error("a prompt is required unless --list-models or --model-info is given")

        if args.output_compression is not None and not 0 <= args.output_compression <= 100:
            parser.error("--output-compression must be between 0 and 100")
        if args.n is not None and not 1 <= args.n <= 10:
            parser.error("--n must be between 1 and 10")

        payload = build_payload(args)

        if not args.no_preflight:
            catalogue = fetch_catalogue(args.timeout, args.retries)
            preflight(payload, catalogue)
            endpoints = fetch_endpoints(args.model, args.timeout, args.retries)
            preflight(payload, catalogue, endpoints)

        if args.dry_run:
            print(f"POST {IMAGES_URL}")
            print(json.dumps(redacted_payload(payload), indent=2))
            print("Dry run: nothing generated, nothing billed.")
            return 0

        api_key = find_api_key(args.api_key)

        action = "Editing" if args.input else "Generating"
        print(f"{action} with {args.model}")
        print(f"Prompt: {args.prompt}")
        if args.input:
            print(f"References: {len(args.input)}")

        result = request_json(IMAGES_URL, api_key, payload, args.timeout, args.retries)
        written = save_images(result, args.output, args.timeout)
        if args.n is not None and len(written) < args.n:
            print(f"Note: requested up to {args.n} images; received {len(written)}.", file=sys.stderr)

        for path in written:
            print(f"Saved {path}")

        for line in cost_lines(result.get("usage") or {}):
            print(line)
        print("Open the image and check it before using it.")
        return 0

    except ApiError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Error reading or writing an image: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())

````
