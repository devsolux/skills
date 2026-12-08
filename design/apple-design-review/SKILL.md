---
name: apple-design-review
description: Reviews macOS, iOS, and Apple-inspired interfaces against platform conventions and accessibility
  requirements. Use for native apps or Tauri, React, and web interfaces that need an Apple design review.
license: MIT
allowed-tools: browser_axtree browser_navigate browser_screenshot file_read web_search
metadata:
  display-name: Apple Interface Review
  category: design
  updated: '2026-12-08'
  color: '#007AFF'
  relations: brand-review, generate-image, interface-review, ui-design-system
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - apple
    - accessibility
    required_capabilities:
    - file:read
    - network:fetch
---

# Apple Interface Review

## Inputs

Supply screenshots or a local build, target platform and versions, technology stack, and a task the interface must support.

## Workflow

1. Walk the supplied task from entry to completion and identify the views, controls, feedback states, and recovery paths users encounter. Prioritize a defect by the task it blocks.
2. Use `file_read` for supplied source and `browser_navigate`, `browser_screenshot`, or `browser_axtree` when the user provides a browser-accessible view. Distinguish visible behavior, source inference, and checks that need the target device.
3. Check macOS window and menu behavior, predictable shortcuts, focus and selection, macOS screen reader labels, reduced motion, contrast and text scaling. Match the platform idiom and deployment version.
4. Use `web_search` to verify current Apple Human Interface Guidelines when a recommendation depends on an OS or SDK version. Cite the published guidance that applies and specify how to verify each proposed fix.

## Output and checks

Return findings by severity with the affected surface, evidence, platform expectation, and concrete repair. Separate code findings from visual observation and list device or assistive-technology checks still needed.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/apple-design-review.

- [Accessibility](references/hig/accessibility.md)
- [Designing for macos](references/hig/designing-for-macos.md)
- [Voiceover](references/hig/voiceover.md)
- [Windows](references/hig/windows.md)
- [Focused review matrix and links to the bundled macOS notes](references/platform-checklist.md)
