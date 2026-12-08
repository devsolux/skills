---
name: generate-image
description: Generates or revises images with ALP image generation. Use for illustration, product imagery,
  or an infographic based on user-supplied facts and visual requirements.
license: MIT
allowed-tools: file_read image_generate
metadata:
  display-name: Generate Image
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: apple-design-review, brand-review, content-strategy, i18n-engineer, visual-storytelling
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - science-communication
    - design
    - accessibility
    required_capabilities:
    - file:read
    - tool:invoke
---

# Generate Image

## Inputs

Supply purpose, audience, format, visual references, rights and accessibility constraints, and any text or data to preserve.

## Workflow

1. write the prompt around subject, composition, palette, context and output size. Specify which visual details are required and which may vary.
2. Use `image_generate` with approved inputs. For infographics, verify every value and label against the source and use a separable editable text or chart layer when exactness is required.
3. Compare the result to the brief for recognizability, representation, readability, and accessibility. Iterate on a specific defect.

## Output and checks

Deliver the image or revision plan, caption or alt text if needed, and any unresolved accuracy or format gaps.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/generate-image.

- [Color palettes](references/color_palettes.md)
- [Design principles](references/design_principles.md)
