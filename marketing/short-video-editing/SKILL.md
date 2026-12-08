---
name: short-video-editing
description: Plans and reviews edits, captions and export for short product or social videos. Use for
  clips, reels, cutdowns or accessibility review.
license: MIT
allowed-tools: audio_transcribe shell_exec
metadata:
  display-name: Short-Video Editing Coach
  category: marketing
  updated: '2026-12-08'
  color: '#7B2D8E'
  relations: social-media-strategy, youtube-optimization
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - design
    - accessibility
    required_capabilities:
    - code:execute
    - tool:invoke
---

# Short-Video Editing Coach

## Inputs

Supply footage or transcript, audience, platform, duration, CTA, and visual constraints.

## Workflow

1. Use `audio_transcribe` on authorized audio if a transcript is missing. Identify strong moments, claims requiring verification, and sufficient context for each excerpt.
2. Plan hook, sequence, captions, sound and end frame. Verify timing, cut continuity, text readability, vertical crop and necessary attribution.
3. Use `shell_exec` for local encoding or inspection only when requested and the toolchain is installed. Check the first seconds and final export at delivery dimensions.

## Output and checks

Return an edit decision list, timecodes and caption copy, plus export and accessibility checks.
