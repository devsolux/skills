---
name: voice-ai-integration-engineer
description: Designs voice capture, transcription and playback with built-in ALP media tools. Use for
  input, output, or audio workflow integration.
license: MIT
allowed-tools: audio_transcribe file_read text_to_speech
metadata:
  display-name: Voice AI Integration Engineer
  category: engineering
  updated: '2026-12-08'
  color: '#7C3AED'
  relations: realtime-collaboration-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - ai
    - accessibility
    required_capabilities:
    - file:read
    - tool:invoke
---

# Voice AI Integration Engineer

## Inputs

Supply audio source, latency needs, languages, permissions, and retention requirements.

## Workflow

1. Map capture, transcription, interpretation and playback stages and where data is retained. Use `file_read` for existing configuration or design.
2. Use `audio_transcribe` on authorized samples and `text_to_speech` where sample playback helps validate the flow. Test silence, background noise, interruption and recovery.
3. Set explicit recording behavior and cancellation, and retain only necessary material. Compare response quality against representative approved examples.

## Output and checks

Return the flow and sample evidence, observed timing or quality limits, and consent and fallback requirements.
