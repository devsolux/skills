---
name: science-communication-latex-posters
description: "Creates research posters in LaTeX using beamerposter, tikzposter, or baposter. Use for conference posters, academic presentations, multi-column scientific layouts, figure integration, typography, compilation, and PDF preflight."
relations: "data-science-scientific-visualization, science-communication-generate-image, science-communication-pptx-posters, science-communication-scientific-slides"
metadata:
  category: "science-communication"
  display-name: "LaTeX Research Posters"
  source-file: "science-communication/science-communication-latex-posters.md"
  updated: "2026-10-20"
  color: "#0F766E"
  vibe: "Creates research posters in LaTeX using beamerposter, tikzposter, or baposter."
---

# LaTeX Research Posters

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize science-communication-latex-posters --output /tmp/science-communication-latex-posters-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Create a conference-sized PDF from scientific content, editable LaTeX, and verified
figures. Use for new posters, paper-to-poster adaptation, institutional templates,
and poster compilation or print preflight.

## Choose the poster package

| Package | Use when | Reviewed target |
| --- | --- | --- |
| beamerposter | Beamer blocks or institutional Beamer themes fit the project | CTAN 1.13 |
| tikzposter | TikZ styling and automatically stacked blocks are useful | CTAN 2.0 |
| baposter | A supplied project uses its named, relative-positioned boxes | Archived class v2.0, 2011/11/26; upstream site unavailable at review |

The three bundled templates were compiled locally with pdfLaTeX (TeX Live 2025)
and inspected using Poppler 26.09.0. baposter was tested using the pinned archival
source described in [references/latex_poster_packages.md](#resource-9d00f75b1b3dfb13).
Do not interpret an old stable package version as proof of current tagged-PDF support.
Other reference snippets are illustrative building blocks unless explicitly tested;
they require the indicated class, packages, actual data, and figure files.

## Workflow

### 1. Establish the scientific content and output requirements

- Record exact paper width, height, orientation, venue rules, and printer requirements.
- Choose 1-3 main messages and the results needed to support them. A useful starting
  budget is 300-800 words with 3-5 figures; adjust to the audience and available space.
- Preserve study design, sample sizes, units, effect sizes, uncertainty, limitations,
  and data provenance. Include the relevant citations, contact, and acknowledgments.
- Use actual analysis outputs for plots and original research images for evidence.
  Do not use an image model to invent numerical charts, microscopy, spectra, or results.

### 2. Prepare and review figures

Prefer vector PDF for numerical plots, TikZ for precise diagrams, and suitable PNG/JPEG
for photographs or conceptual artwork. Convert SVG to PDF before ordinary
`\includegraphics`; SVG is not a directly supported pdfLaTeX image format.

Optional AI schematics can help explain a concept. Generate them only when useful;
there is no required AI-image quota. Keep titles, citations, numerical values, and QR
codes editable in LaTeX or a deterministic plotting tool. Use official logo assets.

```bash
# From the skill root; save project output outside the installed skill directory.
# Illustrative paid call, not executed during this review.
python scripts/generate_schematic.py \
  "Conceptual A0 poster diagram: three boxes SAMPLE, MEASURE, ANALYZE connected left to right. Large dark labels on white, generous margins, no numerical results." \
  -o /path/to/project/figures/methods.png --doc-type poster --iterations 1
```

The helper uses OpenRouter's `POST /api/v1/images` with Nano Banana 2
(`google/gemini-3.1-flash-image`) and reviews through `POST /api/v1/chat/completions`
with `google/gemini-3.7-flash`. It accepts PNG output paths and 1-2 iterations.
Generation and review both consume API credits. A saved image or an AI score does
not establish scientific correctness or final print quality. Check the image and
`*_review_log.json`, including `quality_met` and `termination_reason`.

Inspect every figure before assembly: relationships, labels, units, colors, license,
and accuracy. Check actual placed size, pixel dimensions, and raster PPI. A requested
“120 pt” font in an image prompt is not a physical typesetting guarantee. See
[references/ai_graphics_for_posters.md](#resource-721cd150c116b6ff).

### 3. Create the layout

Copy one of the three files in `assets/` into the project:

- `beamerposter_template.tex`
- `tikzposter_template.tex`
- `baposter_template.tex`

Each template compiles with visibly marked draft figure boxes when its assets are
missing. These are placeholders, not example research findings. Replace them,
example references, author details, logo boxes, and the example QR target before delivery.

Use 2-3 columns as a starting layout. Keep sufficient page margins and gaps between
blocks. Figure widths must fit the containing box; `0.85\linewidth` is a reasonable
starting point, not a universal maximum. Body text around 24-36 pt at final print
size is a starting range. Font commands vary with class and scale; verify the actual
rendered sizes rather than assuming that `\Large` is always a fixed size.

Package details, valid option keys, and layout caveats:
[references/latex_poster_packages.md](#resource-9d00f75b1b3dfb13).

### 4. Compile and inspect the actual PDF

Run these from the poster project directory:

```bash
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
pdfinfo poster.pdf
pdffonts poster.pdf
pdfimages -list poster.pdf
pdftoppm -scale-to 2000 -singlefile -png poster.pdf poster-preview
rg -n 'Overfull|Underfull|Warning|undefined' poster.log
```

Use LuaLaTeX/XeLaTeX if a project needs `fontspec` and installed OpenType fonts;
changing engines still requires compilation and visual verification. Run BibTeX
or Biber only when the bibliography setup calls for it.

Open the rendered page and inspect all edges, column boundaries, figure labels, and
footer. Overfull boxes require investigation; they do not always imply page clipping.
TikZ/baposter overlaps can occur without overfull warnings, so a clean log is insufficient.
An underfull box is a spacing diagnostic, not automatic evidence of clipped content.

Run the bundled read-only preflight using its absolute path:

```bash
bash /path/to/latex-posters/scripts/review_poster.sh poster.pdf
```

Exit status is 0 when automated checks pass, 1 for failures such as unreadable PDF,
multiple pages, or unembedded fonts, and 2 when required Poppler tools are absent.
The script reports all fonts and placed raster PPI. It does not certify accessibility,
PDF/X compliance, scientific accuracy, QR destinations, or absence of overlap.

### 5. Proof and deliver

- Compare exact PDF dimensions with the venue specification and confirm one page.
- Check all `emb` entries from `pdffonts`; rebuild offending fonts in the LaTeX or
  imported figure source. `-dEmbedAllFonts=true` is a Ghostscript option, not pdflatex.
- For raster artwork, calculate PPI at placed size; use the printer's requirements.
  A 300 PPI target is useful for close inspection, but vector figures have no raster PPI.
- A0-to-A4 is approximately 25% linear scale. A 36×48-inch poster becomes 9×12 inches
  at 25%, so it does not fit Letter paper at that scale. Judge reduced proofs from
  the same scale factor times the intended full-size viewing distance.
- Confirm color profile, bleed, and any PDF/X variant with the printer. Preserve the
  original when making a compressed or color-converted copy and recheck the result.
- Provide the PDF and its reproducible source/figure bundle. Add an accessible text
  summary if digital accessibility is required; a caption alone is not PDF tagging.

Use [assets/poster_quality_checklist.md](#resource-b689a0e56e81c6df) and
[references/compilation_and_quality_control.md](#resource-4e0ea68597fdd026)
for final checks.

## Installation

```bash
# On an existing supported TeX Live installation; distribution permissions vary.
tlmgr install beamerposter tikzposter qrcode graphics xcolor booktabs
# Check available classes before selecting a template.
kpsewhich beamerposter.sty
kpsewhich tikzposter.cls
kpsewhich baposter.cls
```

Do not assume `tlmgr install baposter` is available. Obtain a trusted `baposter.cls`
with its license and record its revision, or use a bundled TeX Live poster package.
MiKTeX may offer missing packages on demand, depending on its configuration.
Install Poppler (`pdfinfo`, `pdffonts`, `pdfimages`, `pdftoppm`) through the platform's
package manager. Optional schematic calls additionally need `requests` and the
`OPENROUTER_API_KEY` environment variable; never put credential values into poster sources.

## Supporting material

- [references/latex_poster_reference.md](#resource-5c13c43e606005a6): figures,
  sizes, typography, themes, and QR codes.
- [references/poster_layout_design.md](#resource-acf0750aa77940ba): grids,
  reading order, whitespace, and per-research-type layouts.
- [references/poster_design_principles.md](#resource-7c44d5c3d71cc3ee):
  contrast, accessible encoding, typography, and visual hierarchy.
- [references/poster_content_guide.md](#resource-2bb903b76f41bcf8): section
  content, statistical reporting, and adapting a manuscript.
- [references/poster_patterns_and_presentation.md](#resource-1ed6a63c8d4c061c):
  content patterns, accessibility, and presentation practice.


## Runtime notes

### Environment and dependencies

Requires a LaTeX distribution with the selected poster class and Poppler for PDF checks. Optional AI schematics require Python 3.10+, requests, network access, and OPENROUTER_API_KEY. baposter needs a separately supplied class file.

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
        "description": "OpenRouter API key for optional schematic generation and review."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/baposter_template.tex`](#resource-4abf61726b821abf)
- [`assets/beamerposter_template.tex`](#resource-599aa9d7b6735ab1)
- [`assets/poster_quality_checklist.md`](#resource-b689a0e56e81c6df)
- [`assets/tikzposter_template.tex`](#resource-aaf3ed1ee7d84ea7)
- [`references/README.md`](#resource-21f1a859500dad32)
- [`references/ai_graphics_for_posters.md`](#resource-721cd150c116b6ff)
- [`references/compilation_and_quality_control.md`](#resource-4e0ea68597fdd026)
- [`references/latex_poster_packages.md`](#resource-9d00f75b1b3dfb13)
- [`references/latex_poster_reference.md`](#resource-5c13c43e606005a6)
- [`references/poster_content_guide.md`](#resource-2bb903b76f41bcf8)
- [`references/poster_design_principles.md`](#resource-7c44d5c3d71cc3ee)
- [`references/poster_layout_design.md`](#resource-acf0750aa77940ba)
- [`references/poster_patterns_and_presentation.md`](#resource-1ed6a63c8d4c061c)
- [`scripts/generate_schematic.py`](#resource-35d69ac3429d8370)
- [`scripts/generate_schematic_ai.py`](#resource-4fab84c159bffdaf)
- [`scripts/review_poster.sh`](#resource-5e965a8e404c5b11)

<a id="resource-4abf61726b821abf"></a>

### `assets/baposter_template.tex`

<!-- embedded-resource: {"path":"assets/baposter_template.tex","encoding":"utf-8","bytes":8030,"sha256":"05d52aa0bcc7d704525a3c09edb72c478f3ed5de29e1d8d751c046aa69649045"} -->
````latex
% ==============================================================================
% Research Poster Template - baposter
% ==============================================================================
% A structured, professional poster template using baposter
% Excellent for multi-column layouts with automatic positioning
% ==============================================================================

\documentclass[a0paper,portrait,fontscale=0.285]{baposter}

% Packages
\usepackage{graphicx}

% Missing figures deliberately render as visible draft placeholders.
% Replace every placeholder and resolve these warnings before delivery.
\newcommand{\posterfigure}[2]{%
  \IfFileExists{#2}{\includegraphics[width=#1]{#2}}{%
    \PackageWarningNoLine{poster}{Draft placeholder: #2}%
    \fbox{\parbox[c][4cm][c]{\dimexpr#1-2\fboxsep-2\fboxrule\relax}{%
      \centering\small DRAFT FIGURE\\\texttt{\detokenize{#2}}}}}}

\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{multicol}
\usepackage{qrcode}
\usepackage{hyperref}
\usepackage{enumitem}

% Set list spacing
\setlist{nosep}

% ==============================================================================
% POSTER CONTENT - CUSTOMIZE BELOW
% ==============================================================================

\begin{document}

\begin{poster}{
  % ============================================================================
  % POSTER CONFIGURATION
  % ============================================================================
%
  % Grid and columns
  grid=false,                    % Set to true for debugging layout
  columns=3,                     % Number of columns
  colspacing=1.5em,              % Space between columns
%
  % Background
  background=plain,              % plain, shadetb, shadelr
  bgColorOne=white,
  bgColorTwo=white,
%
  % Borders
  borderColor=blue!50!black,
  linewidth=2pt,
%
  % Header
  headerColorOne=blue!70!black,
  headerColorTwo=blue!60!black,
  headerFontColor=white,
  headerheight=0.12\textheight,
  headershape=roundedright,      % See installed baposter class for supported values
  headershade=plain,             % plain, shadetb, shadelr
  headerborder=closed,           % open, closed
  headerfont=\Large\sffamily\bfseries,
%
  % Boxes
  boxColorOne=white,
  boxColorTwo=blue!10,
  boxshade=plain,
  textborder=roundedleft,        % none, rectangle, rounded, roundedleft, roundedsmall
%
  % Eye catcher
  eyecatcher=true
}
% ============================================================================
% HEADER CONTENT
% ============================================================================
% Eye Catcher (Left Logo)
{
  \IfFileExists{logo1.pdf}{\includegraphics[height=6em]{logo1.pdf}}{\fbox{Logo}}
}
% Title
{
  \sffamily\bfseries Your Research Title: Concise and Descriptive
}
% Authors
{
  \vspace{0.3em}
  Author One\textsuperscript{1}, Author Two\textsuperscript{2}, \underline{Presenting Author}\textsuperscript{1}\\[0.3em]
  {\small
  \textsuperscript{1}Department, University Name, City, Country\\
  \textsuperscript{2}Research Institute Name, City, Country}
}
% University Logo (Right)
{
  \IfFileExists{logo2.pdf}{\includegraphics[height=6em]{logo2.pdf}}{\fbox{Logo}}
}

% ==============================================================================
% LEFT COLUMN
% ==============================================================================

\headerbox{Introduction}{name=intro,column=0,row=0}{
  \textbf{Background}
  
  Brief context establishing the importance of your research area (1-2 sentences).
  
  \vspace{0.3cm}
  
  \textbf{Problem Statement}
  
  What gap or challenge does your work address? (1-2 sentences)
  
  \vspace{0.3cm}
  
  \textbf{Objective}
  
  Clear statement of your research goal (1 sentence).
}

\headerbox{Methods}{name=methods,column=0,below=intro}{
  \textbf{Study Design}
  \begin{itemize}
    \item Experimental approach or study type
    \item Sample: n = X participants/samples
    \item Key procedures
  \end{itemize}
  
  \vspace{0.3cm}
  
  \textbf{Analysis}
  \begin{itemize}
    \item Statistical methods
    \item Software: [software and versions used]
    \item Significance: p < 0.05
  \end{itemize}
  
  \vspace{0.3cm}
  
  \begin{center}
    \posterfigure{0.9\linewidth}{methods_flowchart.pdf}
  \end{center}
}

% ==============================================================================
% MIDDLE COLUMN (SPANS 2 COLUMNS FOR LARGE RESULT)
% ==============================================================================

\headerbox{Results: Main Finding}{name=results1,column=1,row=0,span=2}{
  Brief description of your primary result. What is the key observation?
  
  \vspace{0.3cm}
  
  \begin{center}
    \posterfigure{0.95\linewidth}{figure1.pdf}
  \end{center}
  
  \textbf{Figure 1:} Descriptive caption explaining the main result. Include statistics (Mean $\pm$ SD, n=X, **p<0.01).
}

% ==============================================================================
% MIDDLE COLUMN (CONTINUES BELOW)
% ==============================================================================

\headerbox{Results: Finding 2}{name=results2,column=1,below=results1}{
  Brief description of second key result.
  
  \begin{center}
    \posterfigure{0.9\linewidth}{figure2.pdf}
  \end{center}
  
  \textbf{Figure 2:} Supporting result or comparison.
}

% ==============================================================================
% RIGHT COLUMN
% ==============================================================================

\headerbox{Results: Finding 3}{name=results3,column=2,below=results1}{
  Brief description of third result or validation.
  
  \begin{center}
    \posterfigure{0.9\linewidth}{figure3.pdf}
  \end{center}
  
  \textbf{Figure 3:} Additional finding.
}

% ==============================================================================
% BOTTOM ROW (SPANS ALL COLUMNS)
% ==============================================================================

\headerbox{}{name=footer,column=0,span=3,above=bottom}{
  \footnotesize
  \begin{multicols}{2}
    \textbf{References}
    \begin{enumerate}
      \item Author A et al. (2023). Title. \textit{Journal}, 10(2), 123-145.
      \item Author B et al. (2024). Title. \textit{Conference}.
      \item Author C et al. (2022). Title. \textit{Journal}, 15(3), 456-478.
    \end{enumerate}

    \columnbreak

    \textbf{Acknowledgments}

    Funded by Grant Agency (Grant \#12345). Thanks to collaborators at Institution X.

    \vspace{0.3cm}

    \textbf{Contact:} presenter.email@university.edu | labname.university.edu
  \end{multicols}
}


% row positions the upper edge; above=footer alone would stretch from row=0.
\headerbox{Conclusions}{name=conclusions,column=0,span=2,row=0.72,above=footer}{
  \begin{multicols}{2}
    \textbf{Key Findings}
    \begin{itemize}
      \item Main conclusion 1 with significance
      \item Main conclusion 2 with impact
      \item Main conclusion 3 with implications
    \end{itemize}
    
    \vspace{0.3cm}
    
    \textbf{Limitations}
    \begin{itemize}
      \item Study constraints
      \item Interpretation context
    \end{itemize}
    
    \columnbreak
    
    \textbf{Future Directions}
    \begin{itemize}
      \item Ongoing studies
      \item Broader applications
      \item Next research questions
    \end{itemize}
    
    \vspace{0.3cm}
    
    \textbf{Clinical/Practical Implications}
    \begin{itemize}
      \item Real-world applications
      \item Impact on practice
    \end{itemize}
  \end{multicols}
}

\headerbox{Scan for More}{name=qr,column=2,row=0.72,above=footer}{
  \begin{center}
    \qrcode[height=4cm,nolink]{https://example.org/replace-with-paper}\\
    \vspace{0.3cm}
    \small Full paper, code \& data
  \end{center}
}

% ==============================================================================
% Footer is defined before the boxes that refer to it above.
% ==============================================================================

\end{poster}

\end{document}


````

<a id="resource-599aa9d7b6735ab1"></a>

### `assets/beamerposter_template.tex`

<!-- embedded-resource: {"path":"assets/beamerposter_template.tex","encoding":"utf-8","bytes":8280,"sha256":"79df337979df21b20c6852ada7860a6fe186d7189550bfe831db9a27513c0dbb"} -->
````latex
% ==============================================================================
% Research Poster Template - beamerposter
% ==============================================================================
% A professional academic poster template using beamerposter
% Customize colors, content, and layout as needed
% ==============================================================================

\documentclass[final,t]{beamer}
\usepackage[size=a0,scale=1.4,orientation=portrait]{beamerposter}
\usetheme{default}
\usecolortheme{beaver}

% Remove default margins for full page coverage
\setbeamersize{text margin left=5mm, text margin right=5mm}
% Beamer already loads geometry; avoid a package option clash.
\geometry{margin=10mm}

% Remove navigation symbols
\setbeamertemplate{navigation symbols}{}

% Packages
\usepackage{graphicx}

% Missing figures deliberately render as visible draft placeholders.
% Replace every placeholder and resolve these warnings before delivery.
\newcommand{\posterfigure}[2]{%
  \IfFileExists{#2}{\includegraphics[width=#1]{#2}}{%
    \PackageWarningNoLine{poster}{Draft placeholder: #2}%
    \fbox{\parbox[c][4cm][c]{\dimexpr#1-2\fboxsep-2\fboxrule\relax}{%
      \centering\small DRAFT FIGURE\\\texttt{\detokenize{#2}}}}}}

\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{multicol}
\usepackage{qrcode}
\usepackage{hyperref}

% Font configuration
\setbeamerfont{title}{size=\fontsize{72}{82}\selectfont,series=\bfseries}
\setbeamerfont{author}{size=\Large}
\setbeamerfont{institute}{size=\normalsize}
\setbeamerfont{block title}{size=\fontsize{40}{46}\selectfont,series=\bfseries}
\setbeamerfont{block body}{size=\fontsize{28}{34}\selectfont}

% Custom colors (customize to match your institution)
\definecolor{primarycolor}{RGB}{0,51,102}      % Dark blue
\definecolor{secondarycolor}{RGB}{204,0,0}     % Red
\definecolor{accentcolor}{RGB}{255,204,0}      % Gold

\setbeamercolor{structure}{fg=primarycolor}
\setbeamercolor{block title}{bg=primarycolor,fg=white}
\setbeamercolor{block body}{bg=primarycolor!10,fg=black}

% ==============================================================================
% POSTER CONTENT - CUSTOMIZE BELOW
% ==============================================================================

\title{Your Research Title: Concise and Descriptive}
\author{Author One\textsuperscript{1}, Author Two\textsuperscript{2}, \underline{Presenting Author}\textsuperscript{1}}
\institute{
  \textsuperscript{1}Department, University Name\\
  \textsuperscript{2}Research Institute Name
}

\begin{document}

\begin{frame}[t]
  
  % ============================================================================
  % HEADER
  % ============================================================================
  \begin{block}{}
    \begin{columns}[T,onlytextwidth]
      \begin{column}{.12\linewidth}
        % Left logo
        \IfFileExists{logo1.pdf}{\includegraphics[width=0.9\linewidth]{logo1.pdf}}{\fbox{Logo}}
      \end{column}
      
      \begin{column}{.72\linewidth}
        \centering
        \usebeamerfont{title}\inserttitle\\[0.5cm]
        \usebeamerfont{author}\insertauthor\\[0.3cm]
        \usebeamerfont{institute}\insertinstitute
      \end{column}
      
      \begin{column}{.12\linewidth}
        % Right logo
        \IfFileExists{logo2.pdf}{\includegraphics[width=0.9\linewidth]{logo2.pdf}}{\fbox{Logo}}
      \end{column}
    \end{columns}
  \end{block}
  
  \vspace{1cm}
  
  % ============================================================================
  % MAIN CONTENT - 3 COLUMN LAYOUT
  % ============================================================================
  
  \begin{columns}[t,onlytextwidth]
    
    % ==========================================================================
    % LEFT COLUMN
    % ==========================================================================
    \begin{column}{.3\linewidth}
      
      \begin{block}{Introduction}
        \textbf{Background:} Brief context about your research area (1-2 sentences).
        
        \vspace{0.5cm}
        
        \textbf{Problem:} What gap or challenge does your work address? (1-2 sentences)
        
        \vspace{0.5cm}
        
        \textbf{Objective:} Clear statement of your research goal (1 sentence).
      \end{block}
      
      \vspace{1cm}
      
      \begin{block}{Methods}
        \textbf{Study Design:}
        \begin{itemize}
          \item Experimental approach or design
          \item Sample size and population
          \item Key procedures
        \end{itemize}
        
        \vspace{0.5cm}
        
        \textbf{Analysis:}
        \begin{itemize}
          \item Statistical methods
          \item Software/tools used
          \item Validation approach
        \end{itemize}
        
        \vspace{0.5cm}
        
        % Optional: Methods flowchart
        \begin{center}
          \posterfigure{0.9\linewidth}{methods_flowchart.pdf}
        \end{center}
      \end{block}
      
    \end{column}
    
    % ==========================================================================
    % MIDDLE COLUMN
    % ==========================================================================
    \begin{column}{.3\linewidth}
      
      \begin{block}{Results}
        \textbf{Finding 1:} Brief description
        
        \begin{center}
          \posterfigure{0.95\linewidth}{figure1.pdf}
          \small Figure 1: Descriptive caption with key statistics (n=X, p<0.01).
        \end{center}
        
        \vspace{1cm}
        
        \textbf{Finding 2:} Brief description
        
        \begin{center}
          \posterfigure{0.95\linewidth}{figure2.pdf}
          \small Figure 2: Another key result showing comparison or trend.
        \end{center}
      \end{block}
      
    \end{column}
    
    % ==========================================================================
    % RIGHT COLUMN
    % ==========================================================================
    \begin{column}{.3\linewidth}
      
      \begin{block}{Results (continued)}
        \textbf{Finding 3:} Brief description
        
        \begin{center}
          \posterfigure{0.95\linewidth}{figure3.pdf}
          \small Figure 3: Additional important result or validation.
        \end{center}
      \end{block}
      
      \vspace{1cm}
      
      \begin{block}{Conclusions}
        \textbf{Key Findings:}
        \begin{itemize}
          \item Main conclusion 1 with impact
          \item Main conclusion 2 with significance
          \item Main conclusion 3 with implications
        \end{itemize}
        
        \vspace{0.5cm}
        
        \textbf{Limitations:}
        \begin{itemize}
          \item Brief acknowledgment of constraints
          \item Context for interpretation
        \end{itemize}
        
        \vspace{0.5cm}
        
        \textbf{Future Directions:}
        \begin{itemize}
          \item Next steps or ongoing work
          \item Broader applications
        \end{itemize}
      \end{block}
      
    \end{column}
    
  \end{columns}
  
  \vspace{1cm}
  
  % ============================================================================
  % FOOTER
  % ============================================================================
  
  \begin{block}{}
    \footnotesize
    \begin{columns}[T,onlytextwidth]
      \begin{column}{.75\linewidth}
        \textbf{References}
        \begin{enumerate}
          \item Author A et al. (2023). Title. \textit{Journal}, 10(2), 123-145.
          \item Author B et al. (2024). Title. \textit{Conference Proceedings}.
          \item Author C et al. (2022). Title. \textit{Journal}, 15(3), 456-478.
        \end{enumerate}
        
        \vspace{0.3cm}
        
        \textbf{Acknowledgments:} Funded by Grant Agency (Grant \#12345). Thanks to collaborators and facility staff.
        
        \vspace{0.3cm}
        
        \textbf{Contact:} presenter.email@university.edu | Lab Website: labname.university.edu
      \end{column}
      
      \begin{column}{.2\linewidth}
        \centering
        \qrcode[height=3.5cm]{https://example.org/replace-with-paper}\\
        \tiny Scan for full paper
      \end{column}
    \end{columns}
  \end{block}
  
\end{frame}

\end{document}


````

<a id="resource-b689a0e56e81c6df"></a>

### `assets/poster_quality_checklist.md`

<!-- embedded-resource: {"path":"assets/poster_quality_checklist.md","encoding":"utf-8","bytes":11606,"sha256":"1d6fb4875798aa349180e07919e0dd2ad8b8cb8357a0fb5106e9914bdd0ea4db"} -->
````markdown
# Research Poster Quality Checklist

Use this comprehensive checklist before printing or presenting your research poster.

## Pre-Compilation Checks

### Content Completeness
- [ ] Title is concise and descriptive (10-15 words)
- [ ] All author names spelled correctly
- [ ] Affiliations complete and accurate
- [ ] Contact email address included
- [ ] All sections present: Introduction, Methods, Results, Conclusions
- [ ] References cited (5-10 key citations)
- [ ] Acknowledgments included (funding, collaborators)
- [ ] No placeholder text remaining (TODO, Lorem ipsum, etc.)

### Visual Content
- [ ] All figures prepared and high resolution (300+ DPI)
- [ ] Figure captions written and descriptive
- [ ] Logos available (university, funding agencies)
- [ ] QR codes generated and tested
- [ ] Icons/graphics sourced (if used)

### LaTeX Configuration
- [ ] Correct paper size specified (A0, A1, 36×48", etc.)
- [ ] Correct orientation (portrait/landscape)
- [ ] Minimal margins configured (5-15mm)
- [ ] Font sizes appropriate (title 72pt+, body 24pt+)
- [ ] Color scheme defined
- [ ] All packages installed and working

## Compilation Checks

### Successful Compilation
- [ ] PDF compiles without errors
- [ ] No critical warnings in .log file
- [ ] All citations resolved (no [?] marks)
- [ ] All cross-references working
- [ ] Bibliography generated correctly (if using BibTeX)

### Warning Review
Run in terminal: `grep -i "warning\|overfull\|underfull" poster.log`

- [ ] No overfull hbox warnings (text too wide)
- [ ] Underfull spacing diagnostics inspected; unintended overfull boxes fixed
- [ ] No missing figure warnings
- [ ] No missing font warnings
- [ ] No undefined reference warnings

## PDF Quality Checks

### Automated Checks

Run: `./scripts/review_poster.sh poster.pdf` or manually verify:

#### Page Specifications
```bash
pdfinfo poster.pdf | grep "Page size"
```
- [ ] Page size matches requirements exactly
- [ ] Single page document (not multi-page)
- [ ] Correct orientation

#### Font Embedding
```bash
pdffonts poster.pdf
```
- [ ] All fonts show "yes" in "emb" column
- [ ] Font type and appearance checked; no unintended bitmap text

#### Image Quality
```bash
pdfimages -list poster.pdf
```
- [ ] Raster images meet printer requirements at placed size (check x-ppi/y-ppi); vectors are resolution independent
- [ ] No JPEG artifacts in figures
- [ ] Vector graphics used where possible

#### File Size
```bash
ls -lh poster.pdf
```
- [ ] File fits the actual submission limit
- [ ] Not too large for email (<50 MB) if sharing digitally
- [ ] Figure quality inspected; small vector PDFs can be correct

## Visual Inspection (100% Zoom)

### Layout and Spacing
- [ ] Content fills entire page (no excessive white margins)
- [ ] Consistent spacing between columns (1-2cm)
- [ ] Consistent spacing between blocks (1-2cm)
- [ ] All elements aligned to grid
- [ ] No overlapping text or figures
- [ ] White space evenly distributed (30-40% total)
- [ ] Visual balance across poster (no heavy/empty areas)

### Typography
- [ ] Title readable and prominent (72-120pt)
- [ ] Section headers clear (48-72pt)
- [ ] Body text large enough (24-36pt minimum, 30pt+ recommended)
- [ ] Captions readable (18-24pt)
- [ ] No text running off edges
- [ ] Consistent font usage throughout
- [ ] Line spacing adequate (1.2-1.5×)
- [ ] No awkward hyphenation or word breaks
- [ ] All special characters render correctly (Greek, math symbols)

### Visual Elements
- [ ] All figures display correctly
- [ ] No pixelated or blurry images
- [ ] Figure resolution high (zoom to 200% to verify)
- [ ] Figure labels large and clear
- [ ] Graph axes labeled with units
- [ ] Color schemes consistent across figures
- [ ] Legends readable and well-positioned
- [ ] Logos crisp and professional
- [ ] QR codes sharp and high-contrast (minimum 2×2cm)
- [ ] No visual artifacts or rendering errors

### Colors
- [ ] Colors render as intended (not washed out)
- [ ] High contrast between text and background (≥4.5:1)
- [ ] Color scheme harmonious
- [ ] Colors appropriate for printing (not too bright/neon)
- [ ] Institutional colors used correctly
- [ ] Color-blind friendly palette (avoid red-green only)

### Content
- [ ] Title complete and correctly positioned
- [ ] All author names and affiliations visible
- [ ] All sections present and labeled
- [ ] Results section has figures/data
- [ ] Conclusions clearly stated
- [ ] References formatted consistently
- [ ] Contact information clearly visible
- [ ] No missing content

## Reduced-Scale Print Test (CRITICAL)

### Test Print Preparation
Print poster at 25% scale:
- A0 poster → Print on A4 paper
- 36×48" poster → 9×12-inch paper at 25%; use about 23% to fit Letter
- A1 poster → Print on A5 paper

### Readability from Distance

The distances below refer to the full-size poster. For a 25% proof, divide each
viewing distance by four; arbitrary screen zoom does not calibrate physical size.

**From 6 feet (2 meters):**
- [ ] Title clearly readable
- [ ] Authors identifiable
- [ ] Main figures visible

**From 4 feet (1.2 meters):**
- [ ] Section headers readable
- [ ] Figure captions readable
- [ ] Key results visible

**From 2 feet (0.6 meters):**
- [ ] Body text readable
- [ ] References readable
- [ ] All details clear

### Print Quality
- [ ] Colors accurate (match screen expectations)
- [ ] No banding or color shifts
- [ ] Sharp edges (not blurry)
- [ ] Consistent print density
- [ ] No printer artifacts

## Content Proofreading

### Text Accuracy
- [ ] Spell-checked all text
- [ ] Grammar checked
- [ ] All author names spelled correctly
- [ ] All affiliations accurate
- [ ] Email address correct
- [ ] No typos in title or headers

### Scientific Accuracy
- [ ] All numbers and statistics verified
- [ ] Units included and correct
- [ ] Statistical significance correctly indicated
- [ ] Sample sizes (n=) reported
- [ ] Figure numbering consistent
- [ ] Citations accurate and complete
- [ ] Methodology accurately described
- [ ] Results match figures/data
- [ ] Conclusions supported by data

### Consistency
- [ ] Terminology consistent throughout
- [ ] Abbreviations defined at first use
- [ ] Consistent notation (italics for genes, etc.)
- [ ] Consistent units (don't mix metric/imperial)
- [ ] Consistent decimal places
- [ ] Consistent citation format

## Accessibility Checks

### Color Contrast
Test at: https://webaim.org/resources/contrastchecker/

- [ ] Title-background contrast ≥ 7:1
- [ ] Body text-background contrast ≥ 4.5:1
- [ ] Digital text contrast checked (4.5:1 normal, 3:1 large); this alone does not certify accessibility

### Color Blindness
Test with simulator: https://www.color-blindness.com/coblis-color-blindness-simulator/

- [ ] Information not lost with deuteranopia (red-green)
- [ ] Key distinctions visible with protanopia
- [ ] Patterns/shapes used in addition to color
- [ ] No critical info conveyed by color alone

### Visual Clarity
- [ ] Clear visual hierarchy (size, weight, position)
- [ ] Logical reading order
- [ ] Grouping of related elements obvious
- [ ] Important info emphasized appropriately

## Peer Review

### 30-Second Test
Show poster to colleague for 30 seconds, then ask:
- [ ] They can identify the research topic
- [ ] They can state the main finding
- [ ] They remember the key figure

### 5-Minute Review
Ask colleague to read poster (5 minutes), then ask:
- [ ] They understand the research question
- [ ] They can explain the approach
- [ ] They can summarize the conclusions
- [ ] They identify what makes it novel/important

### Feedback
- [ ] Noted any confusing elements
- [ ] Identified any unclear figures
- [ ] Checked for jargon that needs definition
- [ ] Verified logical flow

## Pre-Printing Final Checks

### Technical Specifications
- [ ] PDF size exactly matches conference requirements
- [ ] Orientation correct (portrait vs landscape)
- [ ] All fonts embedded (verified with pdffonts)
- [ ] Color space correct (RGB for screen, CMYK if printer requires)
- [ ] Resolution adequate (300+ DPI for all images)
- [ ] Bleed area added if required (typically 3-5mm)
- [ ] Crop marks visible if required
- [ ] File naming convention followed

### Printer Communication
- [ ] Confirmed paper type (matte vs glossy)
- [ ] Confirmed poster size
- [ ] Provided color profile if required
- [ ] Verified delivery deadline
- [ ] Confirmed shipping/pickup arrangements
- [ ] Discussed backup plan if issues arise

### Backup and Storage
- [ ] PDF saved with clear filename: `LastName_Conference_Poster.pdf`
- [ ] Source .tex file backed up
- [ ] All figure files backed up
- [ ] Copy saved to cloud storage
- [ ] Copy saved on USB drive for conference
- [ ] Digital version ready to email if requested

## Digital Presentation Checks

If presenting digitally or sharing online:

### File Optimization
- [ ] PDF compressed if >10MB (for email)
- [ ] Test opens in Adobe Reader
- [ ] Test opens in Preview (Mac)
- [ ] Test opens in browser PDF viewers
- [ ] Test on mobile devices

### Interactive Elements
- [ ] All QR codes tested and functional
- [ ] QR codes link to correct URLs
- [ ] Hyperlinks work (if included)
- [ ] Hyperlink annotations are correctly positioned and destinations verified

### Alternative Formats
- [ ] PNG version created for social media (if needed)
- [ ] Thumbnail image created
- [ ] Poster description/abstract prepared
- [ ] Hashtags and social media text ready

## Conference-Specific

### Requirements Verification
- [ ] Poster size matches conference specifications exactly
- [ ] Orientation matches requirements
- [ ] File format correct (usually PDF)
- [ ] Submission deadline met
- [ ] File naming convention followed
- [ ] Abstract/description submitted if required

### Physical Preparation
- [ ] Poster printed and inspected
- [ ] Backup printed copy prepared
- [ ] Push pins/mounting materials ready
- [ ] Poster tube or flat portfolio for transport
- [ ] Business cards/handouts prepared
- [ ] Digital backup on laptop/phone

### Presentation Preparation
- [ ] 30-second elevator pitch prepared
- [ ] 2-minute summary prepared
- [ ] 5-minute detailed explanation prepared
- [ ] Anticipated questions considered
- [ ] Follow-up materials ready (QR code to paper, etc.)

## Final Sign-Off

Date: ________________

Poster Title: _______________________________________________

Conference: _______________________________________________

Reviewed by: _______________________________________________

All critical items checked: [ ]

Ready for printing: [ ]

Ready for presentation: [ ]

Notes/Issues to address:
_________________________________________________________
_________________________________________________________
_________________________________________________________

---

## Quick Reference: Common Issues

| Issue | Quick Fix |
|-------|-----------|
| Large white margins | Reduce margin in documentclass: `margin=5mm` |
| Text too small | Increase scale: `scale=1.5` in beamerposter |
| Blurry figures | Use vector graphics (PDF) or higher resolution (600+ DPI) |
| Colors wrong | Check RGB vs CMYK, test print before final |
| Fonts not embedded | Rebuild the source with embeddable fonts, then check `pdffonts` |
| Content cut off | Check total width: columns + spacing + margins = pagewidth |
| QR codes don't scan | Increase size (min 2×2cm), ensure high contrast |
| File too large | Compress: `gs -sDEVICE=pdfwrite -dPDFSETTINGS=/printer ...` |

## Checklist Version
Reviewed 2026-09-30 - For use with LaTeX poster packages (beamerposter, tikzposter, baposter)


````

<a id="resource-aaf3ed1ee7d84ea7"></a>

### `assets/tikzposter_template.tex`

<!-- embedded-resource: {"path":"assets/tikzposter_template.tex","encoding":"utf-8","bytes":8396,"sha256":"39ef6e3dc99240481e56a439d23d438f84a264b53933d5b8d3c713d5bf918d04"} -->
````latex
% ==============================================================================
% Research Poster Template - tikzposter
% ==============================================================================
% A modern, colorful poster template using tikzposter
% Customize themes, colors, and content as needed
% ==============================================================================

\documentclass[
  25pt,                      % Font scaling
  a0paper,                   % Paper size
  portrait,                  % Orientation
  margin=10mm,               % Outer margins (minimal for full page)
  innermargin=15mm,          % Space inside blocks
  blockverticalspace=15mm,   % Space between blocks
  colspace=15mm,             % Space between columns
  subcolspace=8mm            % Space between subcolumns
]{tikzposter}

% Packages
\usepackage{graphicx}

% Missing figures deliberately render as visible draft placeholders.
% Replace every placeholder and resolve these warnings before delivery.
\newcommand{\posterfigure}[2]{%
  \IfFileExists{#2}{\includegraphics[width=#1]{#2}}{%
    \PackageWarningNoLine{poster}{Draft placeholder: #2}%
    \fbox{\parbox[c][4cm][c]{\dimexpr#1-2\fboxsep-2\fboxrule\relax}{%
      \centering\small DRAFT FIGURE\\\texttt{\detokenize{#2}}}}}}

\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{qrcode}
\usepackage{hyperref}

% Theme selection (uncomment your choice)
\usetheme{Rays}           % Modern with radiating background
% \usetheme{Wave}         % Clean with decorative wave
% \usetheme{Board}        % Board-style with texture
% \usetheme{Envelope}     % Minimal with envelope corners
% \usetheme{Default}      % Professional with lines

% Color style (uncomment your choice)
\usecolorstyle{Denmark}   % Built-in Denmark style
% \usecolorstyle{Australia} % Built-in Australia style
% \usecolorstyle{Sweden}    % Built-in Sweden style
% \usecolorstyle{Britain}   % Built-in Britain style

% Custom color scheme (optional - comment out if using built-in)
% \definecolorstyle{CustomStyle}{
%   \definecolor{colorOne}{RGB}{0,51,102}      % Dark blue
%   \definecolor{colorTwo}{RGB}{255,204,0}     % Gold
%   \definecolor{colorThree}{RGB}{204,0,0}     % Red
% }{
%   % Background Colors
%   \colorlet{backgroundcolor}{white}
%   \colorlet{framecolor}{colorOne}
%   % Title Colors
%   \colorlet{titlefgcolor}{white}
%   \colorlet{titlebgcolor}{colorOne}
%   % Block Colors
%   \colorlet{blocktitlebgcolor}{colorOne}
%   \colorlet{blocktitlefgcolor}{white}
%   \colorlet{blockbodybgcolor}{white}
%   \colorlet{blockbodyfgcolor}{black}
% }
% \usecolorstyle{CustomStyle}

% ==============================================================================
% POSTER CONTENT - CUSTOMIZE BELOW
% ==============================================================================

\title{Your Research Title: Concise and Descriptive}
\author{Author One\textsuperscript{1}, Author Two\textsuperscript{2}, \underline{Presenting Author}\textsuperscript{1}}
\institute{
  \textsuperscript{1}Department, University Name, City, Country\\
  \textsuperscript{2}Research Institute Name, City, Country
}

% Title matter (logos)
\titlegraphic{
  \IfFileExists{logo1.pdf}{\includegraphics[width=0.1\textwidth]{logo1.pdf}}{\fbox{Logo}}
  \hspace{3cm}
  \IfFileExists{logo2.pdf}{\includegraphics[width=0.1\textwidth]{logo2.pdf}}{\fbox{Logo}}
}

\begin{document}

\maketitle

% ==============================================================================
% MAIN CONTENT - 3 COLUMN LAYOUT
% ==============================================================================

\begin{columns}
  
  % ============================================================================
  % LEFT COLUMN
  % ============================================================================
  \column{0.33}
  
  \block{Introduction}{
    \textbf{Background}
    
    Brief context about your research area. One to two sentences establishing the importance of the topic.
    
    \vspace{0.5cm}
    
    \textbf{Problem Statement}
    
    What gap or challenge does your work address? Why is this important? One to two sentences.
    
    \vspace{0.5cm}
    
    \textbf{Research Objective}
    
    Clear, concise statement of what you set out to do in this study.
  }
  
  \block{Methods}{
    \textbf{Study Design}
    \begin{itemize}
      \item Experimental approach or study type
      \item Sample size: n = X participants/samples
      \item Key inclusion/exclusion criteria
    \end{itemize}
    
    \vspace{0.5cm}
    
    \textbf{Procedures}
    \begin{itemize}
      \item Main experimental steps
      \item Key measurements or interventions
      \item Data collection approach
    \end{itemize}
    
    \vspace{0.5cm}
    
    \textbf{Analysis}
    \begin{itemize}
      \item Statistical methods used
      \item Software/tools (e.g., R, Python; record versions used)
      \item Significance threshold (p < 0.05)
    \end{itemize}
    
    \vspace{0.5cm}
    
    % Optional: Methods flowchart
    \begin{tikzfigure}
      \posterfigure{0.9\linewidth}{methods_diagram.pdf}
    \end{tikzfigure}
  }
  
  % ============================================================================
  % MIDDLE COLUMN
  % ============================================================================
  \column{0.33}
  
  \block{Results: Finding 1}{
    Brief description of your first main result. What did you observe?
    
    \begin{tikzfigure}
      \posterfigure{0.95\linewidth}{figure1.pdf}
    \end{tikzfigure}
    
    \textbf{Figure 1:} Descriptive caption explaining the figure. Include key statistics (Mean $\pm$ SD, n=X, **p<0.01).
  }
  
  \block{Results: Finding 2}{
    Brief description of your second main result.
    
    \begin{tikzfigure}
      \posterfigure{0.95\linewidth}{figure2.pdf}
    \end{tikzfigure}
    
    \textbf{Figure 2:} Another key result showing comparison, trend, or correlation.
  }
  
  % ============================================================================
  % RIGHT COLUMN
  % ============================================================================
  \column{0.33}
  
  \block{Results: Finding 3}{
    Brief description of your third main result or validation.
    
    \begin{tikzfigure}
      \posterfigure{0.95\linewidth}{figure3.pdf}
    \end{tikzfigure}
    
    \textbf{Figure 3:} Additional important finding or supporting data.
  }
  
  \block{Conclusions}{
    \textbf{Key Findings}
    \begin{itemize}
      \item \textbf{Main conclusion 1:} Impact and significance
      \item \textbf{Main conclusion 2:} Novel contribution
      \item \textbf{Main conclusion 3:} Practical implications
    \end{itemize}
    
    \vspace{0.5cm}
    
    \textbf{Limitations}
    \begin{itemize}
      \item Brief acknowledgment of study constraints
      \item Context for result interpretation
    \end{itemize}
    
    \vspace{0.5cm}
    
    \textbf{Future Directions}
    \begin{itemize}
      \item Ongoing or planned follow-up studies
      \item Broader applications of findings
    \end{itemize}
  }
  
  \block{Scan for More}{
    \begin{center}
      \qrcode[height=5cm]{https://example.org/replace-with-paper}\\
      \vspace{0.5cm}
      \large Full paper, code, and data
    \end{center}
  }
  
\end{columns}

% ==============================================================================
% FOOTER (Full Width)
% ==============================================================================

\block{}{
  \footnotesize
  \begin{minipage}{0.7\linewidth}
    \textbf{References}
    \begin{enumerate}
      \item Author A et al. (2023). Title of paper. \textit{Journal Name}, 10(2), 123-145. doi:10.xxxx/xxxxx
      \item Author B et al. (2024). Title of paper. \textit{Conference Proceedings}.
      \item Author C et al. (2022). Title of paper. \textit{Journal Name}, 15(3), 456-478.
    \end{enumerate}
    
    \vspace{0.3cm}
    
    \textbf{Acknowledgments:} This work was supported by Funding Agency (Grant \#12345). We thank collaborators at Institution X and the Core Facility for technical support.
    
    \vspace{0.3cm}
    
    \textbf{Contact:} presenter.email@university.edu | Twitter: @labname | Website: labname.university.edu
  \end{minipage}%
  \hfill
  \begin{minipage}{0.25\linewidth}
    \raggedleft
    Conference Name 2024\\
    Location, Dates\\
    Poster \#XXX
  \end{minipage}
}

\end{document}


````

<a id="resource-21f1a859500dad32"></a>

### `references/README.md`

<!-- embedded-resource: {"path":"references/README.md","encoding":"utf-8","bytes":3026,"sha256":"c468139388159d4333d1118504d46df1518c6f9ae5051309f7207e24aa4d44ac"} -->
````markdown
# LaTeX Poster Reference Index

Reviewed 2026-09-30. Start with `SKILL.md` at the skill root for the complete workflow
and tested version limits. Paths below are relative to the skill root. Supporting
snippets are illustrative; the three asset templates were compiled and rendered
with pdfLaTeX (TeX Live 2025) and Poppler 26.09.0.

## Choose a template

- `assets/beamerposter_template.tex`: Beamer blocks and configurable colors.
- `assets/tikzposter_template.tex`: TikZ-based columns and theme styling.
- `assets/baposter_template.tex`: named boxes and a spanning results area; requires
  a separately supplied class. The original upstream site was unavailable at review;
  the tested archival v2.0 source is documented in `latex_poster_packages.md`.

Missing figures appear as explicit draft placeholders so the templates can compile.
Replace all example content, citations, contact details, QR targets, and logo boxes
before delivery. Real figure dimensions change layout, so compile and inspect again.

## Reference map

| File | Consult for |
| --- | --- |
| `latex_poster_packages.md` | Package versions, valid option keys, themes, installation limitations |
| `latex_poster_reference.md` | Poster sizes, figure inclusion, typography, QR codes |
| `poster_layout_design.md` | Grids, column layouts, whitespace, reading-order heuristics |
| `poster_design_principles.md` | Contrast, font sizing, redundant color encoding, accessibility limits |
| `poster_content_guide.md` | Scientific content, statistics, section drafts, manuscript adaptation |
| `ai_graphics_for_posters.md` | Optional conceptual art, exact helper API contract, visual review |
| `compilation_and_quality_control.md` | Compilation, log triage, dimensions, all-font checks, placed PPI, proofs |
| `poster_patterns_and_presentation.md` | Section patterns, accessible presentation, discussion preparation |

## Compile and check

From the project directory after copying a template:

```bash
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
pdfinfo poster.pdf
pdffonts poster.pdf
pdfimages -list poster.pdf
pdftoppm -scale-to 2000 -singlefile -png poster.pdf poster-preview
```

Run `bash /path/to/latex-posters/scripts/review_poster.sh poster.pdf` for read-only
preflight. Exit 0 means automated checks passed, 1 means a failure, and 2 means a
required inspector is absent. Manual visual and scientific review remains required.
Use `assets/poster_quality_checklist.md` for the remaining checks.

Scientific results should come from verified analysis outputs. The optional image
helper creates conceptual diagrams; it does not establish values, statistical
findings, physical font sizes, or accessibility. There is no required AI-image quota.

For proofing, A0-to-A4 is about 25% linear scale. A 36×48-inch poster requires
9×12-inch paper at 25%; use a smaller factor to fit Letter. Judge a reduced proof
from the same scale factor times the intended full-size viewing distance.

````

<a id="resource-721cd150c116b6ff"></a>

### `references/ai_graphics_for_posters.md`

<!-- embedded-resource: {"path":"references/ai_graphics_for_posters.md","encoding":"utf-8","bytes":6613,"sha256":"a8090976bc9d195fac6e4ed115e64ab28a6a8c93412d5cd3185e5a73a5dc1d5a"} -->
````markdown
# AI Graphics for Posters

AI generation is optional and appropriate for conceptual illustrations. Scientific
results come from analysis code and original observations. Use the scientific-schematics
skill for detailed diagram authoring when available, or the helpers shipped here.

## Choose the correct visual source

| Visual | Recommended source | Required checks |
| --- | --- | --- |
| Numerical plot, statistical summary | Analysis code and verified data | Values, units, scales, uncertainty, sample size, provenance |
| Microscopy, spectra, instrument data | Original research output | Faithful processing, scale bars, provenance |
| Exact pathway, workflow, architecture | TikZ/vector editor or reviewed AI draft | Nodes, edges, labels, omitted steps, scientific meaning |
| Conceptual illustration | Optional AI image generation | Accuracy, misleading implications, rights, visual clarity |
| Title, metric callout, citation, QR code | LaTeX, plotting code, `qrcode` | Exact text/value/URL and final-size legibility |
| Institution/company logo | Official asset | Correct identity, permission, print resolution |

Do not choose or suppress comparison methods solely to fit a graphic. Simplify the
presentation while preserving information needed to interpret the finding. Axes,
units, legends, baselines, denominators, and uncertainty must remain where needed.

## Before generation

1. State the single idea and intended final printed width/height.
2. Identify the essential components and labels. Three or four large components is
   often a useful starting point, not a scientific constraint.
3. Split crowded diagrams without removing necessary qualifications or making a
   hypothesis look like an established result.
4. Use exact short labels, strong contrast, ample spacing, and simple shapes. Put
   longer explanations into editable LaTeX captions.
5. Ensure the prompt contains only information appropriate to send to the service.

## Helper contract (reviewed 2026-09-30)

`generate_schematic.py` delegates to `generate_schematic_ai.py`. Requirements are
Python 3.10+, `requests`, network access, and `OPENROUTER_API_KEY`. The scripts resolve
the key from the environment or a project `.env`; prefer those over command-line keys.

- Generation: `POST https://openrouter.ai/api/v1/images`, Bearer authentication,
  JSON `model`, `prompt`, `n: 1`; non-streaming response `data[0].b64_json` and optional
  `media_type`. The helper verifies PNG signature and requires a `.png` output path.
- Model: `google/gemini-3.1-flash-image` (Nano Banana 2). Current endpoint records
  allow one image per call; `output_format` is absent from those provider capability
  maps, so the helper relies on the provider default and validates the bytes.
- Review: `POST https://openrouter.ai/api/v1/chat/completions`, the same auth, model
  `google/gemini-3.7-flash`, a user message with text and an `image_url` PNG data URL.
  Review text is read from `choices[0].message.content`.
- `--doc-type poster` selects the helper's 7/10 review heuristic. It is not an
  externally validated quality standard. Maximum `--iterations` is 1 or 2; a failed
  refinement keeps the preceding saved draft. No automatic paid-request retries.
- The helper writes the PNG, versioned drafts, and `*_review_log.json`. Review failure,
  score below threshold, or generation failure is recorded. Check `quality_met`,
  `final_reviewed`, and `termination_reason` rather than treating exit 0 as approval.

The official API contracts and public model/provider catalogues were checked; no
paid calls through the bundled schematic helpers were executed for this refresh.
There is no pagination in these two inference calls. Model discovery is a separate
read operation, not a prerequisite automatically performed by the helper.

## Illustrative call

Run from the skill root, using an output path in the poster project. This costs API
credits and was not executed in the refresh:

```bash
python scripts/generate_schematic.py \
  "Conceptual A0 poster workflow. Three large boxes: SAMPLE, MEASURE, ANALYZE. Clear left-to-right arrows, generous white space, dark readable labels. No numerical data, extra claims, or figure caption." \
  -o /path/to/project/figures/methods.png --doc-type poster --iterations 1
```

A request for “80 pt” or “300 DPI” is a visual cue, not a guaranteed physical font
size or resolution. The helper does not expose a resolution option. Determine
actual pixels and placed width before deciding whether the image is suitable.
For example, a 2048-pixel-wide image placed at 12 inches has about 171 PPI regardless
of the file's nominal DPI metadata. Prefer vector artwork or regenerate at a suitable
resolution with a capable tool when the available raster image is insufficient.

## Review before assembly

Open the generated image and verify each node, arrow, label, symbol, and implication
against the intended scientific content. An automated vision review can miss errors.
Check spelling, contrast, visibility of labels, and space around the edges. If changes
are necessary, correct editable vector elements or regenerate and inspect again.

After inclusion, inspect a rendered poster at its intended size and viewing distance.
“25% zoom” on an arbitrary display is not a calibrated physical-size test. For a
25% printed proof, viewing from 1 foot approximates a full-size viewing distance
of 4 feet. Check an actual-size crop for image sharpness and QR scanning.

## Assembly

These are illustrative fragments inside the appropriate poster class:

```latex
% tikzposter: a precise caption remains editable
\block{Methods}{
  \begin{tikzfigure}[Conceptual overview; see the text for study details.]
    \includegraphics[width=0.85\linewidth]{figures/methods.png}
  \end{tikzfigure}
}

% baposter: the named box is positioned relative to an existing intro box
\headerbox{Methods}{name=methods,column=0,below=intro}{
  \centering
  \includegraphics[width=0.85\linewidth]{figures/methods.png}
}
```

Do not delete the scripts/data needed to regenerate quantitative figures. Preserve
image-generation prompt/model metadata with the project if AI artwork is included.

## Official sources

- [OpenRouter image generation](https://openrouter.ai/docs/guides/overview/multimodal/image-generation)
- [OpenRouter image inputs for vision review](https://openrouter.ai/docs/guides/overview/multimodal/image-understanding)
- [Current image-provider capabilities](https://openrouter.ai/api/v1/images/models/google/gemini-3.1-flash-image/endpoints)
- [General model catalogue](https://openrouter.ai/api/v1/models)

````

<a id="resource-4e0ea68597fdd026"></a>

### `references/compilation_and_quality_control.md`

<!-- embedded-resource: {"path":"references/compilation_and_quality_control.md","encoding":"utf-8","bytes":8283,"sha256":"2fdeabd760c2e56ee26be771a373cb5809655831a5a82d60010bbe3a22993fc6"} -->
````markdown
# Compilation and Quality Control

Reviewed 2026-09-30 with pdfLaTeX (TeX Live 2025), beamerposter 1.13,
tikzposter 2.0, archived baposter v2.0, and Poppler 26.09.0. The three asset
templates were compiled, rendered, and visually inspected. Examples involving
custom figures, fonts, bibliography, or conversion are illustrative and need
project-specific verification.

## Compile from the project directory

```bash
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
```

The second run resolves QR caching and cross-references. If the project uses a
BibTeX bibliography, run `bibtex poster` between LaTeX runs; for biblatex/Biber,
follow that project's backend configuration. LuaLaTeX/XeLaTeX support `fontspec`
with installed fonts but require their own compilation and visual checks.

Do not add `-shell-escape` merely to compile a poster. Convert SVG artwork to PDF
separately or use a known project workflow if external processing is required.

## Class-specific layout controls

- **beamerposter:** set paper dimensions with the package's `size` and `orientation`,
  or `size=custom,width=...,height=...` in centimetres. Beamer already loads geometry;
  use `\geometry{...}` for adjustments instead of loading it again with new options.
  `\setbeamersize{text margin left=...,text margin right=...}` controls content margins.
- **tikzposter:** choose the class's paper size and margins. A full-width block outside
  `columns` is simply `\block{Title}{Content}`. Use `titlewidthscale` and `bodywidthscale`
  for scaling; `width`, `x`, and `y` are not block option keys in version 2.0. `\vfill`
  between TikZ blocks does not distribute the poster's positioned blocks like ordinary
  vertical LaTeX text; use `blockverticalspace` and inspect the rendered layout.
- **baposter:** named boxes can reference only boxes already declared. Define a footer
  before a box referencing it. `above=footer` sets the bottom edge and may create an
  unexpectedly tall box unless its top is also positioned. Avoid blank paragraphs
  inside the option list. Existing class forks can differ; record the revision.

Keep margins appropriate for the printer's safe area. Increasing a margin decreases
usable space and can worsen overflow; first reduce content or correct the offending
box dimensions. Treat `0.85\linewidth` as a starting figure width, not a package rule.

## Read-only automated preflight

```bash
bash /path/to/latex-posters/scripts/review_poster.sh poster.pdf
```

The helper requires Bash, standard `awk`/`wc`, and Poppler. Exit 0 means its automated
checks passed; 1 means a detected failure, and 2 means a required Poppler inspector
is missing. It continues through independent checks and always prints the manual
checklist. It does not alter or compress the PDF.

The script inspects PDF readability, one-page output, approximate recognized sizes,
all font rows, and effective raster PPI. It does not enforce a venue-specific size,
parse all LaTeX warnings, certify PDF/X/accessibility, detect all overlap, or verify
scientific content. Low raster PPI is advisory because final requirements vary.

### Dimensions and page count

```bash
pdfinfo poster.pdf
```

PDF dimensions are in points (72 points/inch), which differ from TeX's 72.27 pt/inch.
Approximate portrait sizes:

| Paper | PDF width × height (points) | Physical size |
| --- | --- | --- |
| A0 | 2383.94 × 3370.39 | 841 × 1189 mm |
| A1 | 1683.78 × 2383.94 | 594 × 841 mm |
| 36 × 48 inches | 2592 × 3456 | 914.4 × 1219.2 mm |

Landscape swaps width and height. Compare the actual output to the venue's exact
specification; a recognized name is not evidence of compliance. Confirm `Pages: 1`.

### Font embedding

```bash
pdffonts poster.pdf
```

Inspect the `emb` column for every font, not just the first page of terminal output.
Font type names can contain spaces, so fixed whitespace column numbers are unreliable.
The bundled script locates the stable trailing fields. If no fonts are listed, the
PDF may contain outlines or rasterized text; that is not evidence of accessibility.

If `emb` is `no`, locate whether the font came from LaTeX or an imported figure and
rebuild that source with an embeddable font. `-dEmbedAllFonts=true` belongs to
Ghostscript, not `pdflatex`. It does not recover a missing font by itself.

### Raster resolution

```bash
pdfimages -list poster.pdf
```

`x-ppi` and `y-ppi` report resolution at the placed size. A raster image 3000 pixels
wide placed at 10 inches has 300 PPI. A small image does not need enough pixels to
cover the entire A0 sheet. Vector artwork has no raster resolution; check its labels
and line widths at final size. Soft masks are separate records, not extra photographs.
Use the printer's requirements; 300 PPI is a starting target for close inspection.

## Log and visual review

```bash
rg -n 'Overfull|Underfull|Warning|undefined' poster.log
pdftoppm -scale-to 2000 -singlefile -png poster.pdf poster-preview
```

Open `poster-preview.png`, then inspect the PDF or higher-resolution crops as needed.
A scaled preview detects layout defects but cannot prove print sharpness.

- Inspect title, all four edges, each column boundary, footer, and QR area.
- Overfull hboxes/vboxes mean material exceeded its intended box. Investigate and
  fix unintended overflow; the warning alone does not prove it was clipped by the page.
- Underfull boxes indicate spacing quality. A clean log does not detect overlapping
  TikZ/baposter boxes, missing scientific context, or unreadable text baked into a raster.
- Resolve missing figures, fonts, citations, and references. Draft figure-box warnings
  in the supplied templates are intentional until real artwork is supplied.
- Verify every number, statistical annotation, unit, legend, and caption against the
  analysis. Keep method details needed to interpret results and acknowledge limitations.

## Proof at physical size

A0 to A4 is approximately 25% linear scale. A 36×48-inch poster becomes 9×12 inches
at 25%, so Letter needs a smaller factor (about 23%, before printer margins).
A1 to A5 is approximately 25%.

For a proof scaled by factor `s`, use a viewing distance `s` times the intended
full-size distance: a 25% proof viewed at 1 foot approximates a full poster at 4 feet.
“25% zoom” on an unknown display is not calibrated. Print an actual-size crop to
check figure sharpness, captions, QR code size, and line weights. Test QR codes with
a device and verify their destination, not merely their visible pattern.

Use [WCAG contrast criteria](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
as digital palette guidance (4.5:1 normal text, 3:1 large text). Print conditions and
paper still need proofing. Caption text does not automatically create PDF tags or
screen-reader reading order; provide an accessible text alternative when necessary.

## Derived PDFs and printer requirements

Confirm the exact PDF/X variant, output profile, safe margins, bleed, and crop-mark
requirements with the printer. Plain pdfLaTeX output is not automatically PDF/X.
Do not assume every printer requires a CMYK conversion or PDF/X-1a.

Optional digital-sharing conversion, illustrative and not needed for the tested
small template PDFs:

```bash
gs -sDEVICE=pdfwrite -dPDFSETTINGS=/printer \
   -dNOPAUSE -dQUIET -dBATCH \
   -sOutputFile=poster-sharing.pdf poster.pdf
```

[Ghostscript creates a new PDF](https://ghostscript.readthedocs.io/en/latest/VectorDevices.html)
and can change content such as links, annotations, transparency, colors, and images.
Preserve the original, measure the resulting size, rerun preflight, and visually
compare the output. A small file can be a perfectly good vector poster; size alone
is not a quality metric.

## Primary documentation

- [beamerposter documentation and source](https://ctan.org/pkg/beamerposter)
- [tikzposter manual](https://mirrors.ctan.org/graphics/pgf/contrib/tikzposter/tikzposter.pdf)
- [Poppler project and current releases](https://poppler.freedesktop.org/); installed
  `man pdfinfo`, `man pdffonts`, and `man pdfimages` document the local command contracts.
- [Ghostscript PDF conversion](https://ghostscript.readthedocs.io/en/latest/VectorDevices.html)

````

<a id="resource-9d00f75b1b3dfb13"></a>

### `references/latex_poster_packages.md`

<!-- embedded-resource: {"path":"references/latex_poster_packages.md","encoding":"utf-8","bytes":19908,"sha256":"d120828344c56093a5c71fe91d821c38e3768dcfd9e149c5412c6ff0af71eda6"} -->
````markdown
# LaTeX Poster Packages: Comprehensive Comparison

## Verified versions and installation

Reviewed 2026-09-30 against [CTAN beamerposter 1.13](https://ctan.org/pkg/beamerposter),
[CTAN tikzposter 2.0](https://ctan.org/pkg/tikzposter), their distributed source and
[tikzposter manual](https://mirrors.ctan.org/graphics/pgf/contrib/tikzposter/tikzposter.pdf).
All three bundled asset templates were compiled with pdfLaTeX (TeX Live 2025).
The snippets below are illustrative fragments, not independently runnable documents;
provide their packages, figures, styles, and containing environments.

baposter is not supplied by the tested TeX Live installation. Its original author
site `http://www.brian-amberg.de/uni/poster/` returned 404 and HTTPS refused connections
at review. No current upstream release was verified. The template was tested with
the authored class v2.0 (2011/11/26) preserved in this
[pinned archival source mirror](https://github.com/mloesch/baposter/blob/eabd151901a0f005faf0ff06e1f3ab88773a287f/baposter.cls).
This is a bounded compatibility target, not a new official release. Supply a trusted
`baposter.cls` beside the project, retain its GPL notice, and record the revision.
Do not assume `tlmgr install baposter` exists or silently substitute a different class.

## Overview

Three major LaTeX packages dominate research poster creation: beamerposter, tikzposter, and baposter. Each has distinct strengths, syntax, and use cases. This guide provides detailed comparisons and practical examples.

## Package Comparison Matrix

| Feature | beamerposter | tikzposter | baposter |
|---------|--------------|------------|----------|
| **Learning Curve** | Easy (if familiar with Beamer) | Moderate | Moderate |
| **Flexibility** | Moderate | High | Moderate-High |
| **Default Aesthetics** | Traditional/Academic | Modern/Colorful | Professional/Clean |
| **Theme Support** | Extensive (Beamer themes) | Built-in + Custom | Limited built-in |
| **Customization** | Moderate effort | Easy with TikZ | Structured approach |
| **Layout System** | Frame-based | Block-based | Box-based with grid |
| **Multi-column** | Manual | Automatic | Automatic |
| **Graphics Integration** | Standard includegraphics | TikZ + includegraphics | Standard + advanced |
| **Primary documentation** | Beamer + beamerposter docs | tikzposter manual | Legacy class source |
| **Best For** | Traditional academic, institutional branding | Creative designs, custom graphics | Structured multi-column layouts |
| **File Size** | Small | Medium-Large (TikZ overhead) | Medium |
| **Compilation Speed** | Fast | Slower (TikZ processing) | Fast-Medium |

## 1. beamerposter

### Overview

beamerposter extends the popular Beamer presentation class for poster-sized documents. It inherits all Beamer functionality, themes, and customization options.

### Advantages

- **Familiar syntax**: If you know Beamer, you know beamerposter
- **Extensive themes**: Access to all Beamer themes and color schemes
- **Institutional branding**: Easy to match university templates
- **Stable and mature**: Well-tested, extensive documentation
- **Block structure**: Clear organizational units
- **Good for traditional posters**: Academic conferences, thesis defenses

### Disadvantages

- **Less flexible layouts**: Column-based system can be restrictive
- **Manual positioning**: Requires careful spacing adjustments
- **Traditional aesthetics**: Can look dated compared to modern designs
- **Limited built-in styling**: Requires theme customization for unique looks

### Basic Template

```latex
\documentclass[final,t]{beamer}
\usepackage[size=a0,scale=1.4,orientation=portrait]{beamerposter}
\usetheme{Berlin}
\usecolortheme{beaver}

% Configure fonts
\setbeamerfont{title}{size=\VeryHuge,series=\bfseries}
\setbeamerfont{author}{size=\Large}
\setbeamerfont{block title}{size=\large,series=\bfseries}

\title{Your Research Title}
\author{Author Names}
\institute{Institution}

\begin{document}
\begin{frame}[t]
  
  % Title block
  \begin{block}{}
    \maketitle
  \end{block}
  
  \begin{columns}[t]
    \begin{column}{.45\linewidth}
      
      \begin{block}{Introduction}
        Your introduction text here...
      \end{block}
      
      \begin{block}{Methods}
        Your methods text here...
      \end{block}
      
    \end{column}
    
    \begin{column}{.45\linewidth}
      
      \begin{block}{Results}
        Your results text here...
        \includegraphics[width=\linewidth]{figure.pdf}
      \end{block}
      
      \begin{block}{Conclusions}
        Your conclusions here...
      \end{block}
      
    \end{column}
  \end{columns}
  
\end{frame}
\end{document}
```

### Popular Themes

```latex
% Traditional academic
\usetheme{Berlin}
\usecolortheme{beaver}

% Modern minimal
\usetheme{Madrid}
\usecolortheme{whale}

% Blue professional
\usetheme{Singapore}
\usecolortheme{dolphin}

% Dark theme
\usetheme{Warsaw}
\usecolortheme{seahorse}
```

### Custom Colors

```latex
% Define custom colors
\definecolor{primarycolor}{RGB}{0,51,102}      % Dark blue
\definecolor{secondarycolor}{RGB}{204,0,0}     % Red
\definecolor{accentcolor}{RGB}{255,204,0}      % Gold

% Apply to beamer elements
\setbeamercolor{structure}{fg=primarycolor}
\setbeamercolor{block title}{bg=primarycolor,fg=white}
\setbeamercolor{block body}{bg=primarycolor!10,fg=black}
```

### Advanced Customization

```latex
% Remove navigation symbols
\setbeamertemplate{navigation symbols}{}

% Custom title formatting
\setbeamertemplate{title page}{
  \begin{center}
    {\usebeamerfont{title}\usebeamercolor[fg]{title}\inserttitle}\\[1cm]
    {\usebeamerfont{author}\insertauthor}\\[0.5cm]
    {\usebeamerfont{institute}\insertinstitute}
  \end{center}
}

% Custom block style
\setbeamertemplate{block begin}{
  \par\vskip\medskipamount
  \begin{beamercolorbox}[colsep*=.75ex,rounded=true]{block title}
    \usebeamerfont*{block title}\insertblocktitle
  \end{beamercolorbox}
  {\parskip0pt\par}
  \usebeamerfont{block body}
  \begin{beamercolorbox}[colsep*=.75ex,vmode,rounded=true]{block body}
}
\setbeamertemplate{block end}{\end{beamercolorbox}\vskip\smallskipamount}
```

### Three-Column Layout

```latex
\begin{columns}[t]
  \begin{column}{.3\linewidth}
    % Left column content
  \end{column}
  \begin{column}{.3\linewidth}
    % Middle column content
  \end{column}
  \begin{column}{.3\linewidth}
    % Right column content
  \end{column}
\end{columns}
```

## 2. tikzposter

### Overview

tikzposter is built on the powerful TikZ graphics package, offering modern designs with extensive customization through TikZ commands.

### Advantages

- **Modern aesthetics**: Contemporary, colorful designs out-of-the-box
- **Flexible block placement**: Easy positioning anywhere on poster
- **Beautiful themes**: Multiple professionally designed themes included
- **TikZ integration**: Seamless graphics and custom drawings
- **Color customization**: Easy to create custom color palettes
- **Automatic spacing**: Intelligent block spacing and alignment

### Disadvantages

- **Compilation time**: TikZ processing can be slow for large posters
- **File size**: PDFs can be larger due to TikZ elements
- **Learning curve**: TikZ syntax can be complex for advanced customization
- **Less institutional theme support**: Requires more work to match branding

### Basic Template

```latex
\documentclass[25pt, a0paper, portrait, margin=0mm, innermargin=15mm,
     blockverticalspace=15mm, colspace=15mm, subcolspace=8mm]{tikzposter}

\title{Your Research Title}
\author{Author Names}
\institute{Institution}

% Choose theme and color style
\usetheme{Rays}
\usecolorstyle{Denmark}

\begin{document}

\maketitle

% First column
\begin{columns}
  \column{0.5}
  
  \block{Introduction}{
    Your introduction text here...
  }
  
  \block{Methods}{
    Your methods text here...
  }
  
  % Second column
  \column{0.5}
  
  \block{Results}{
    Your results text here...
    \begin{tikzfigure}
      \includegraphics[width=0.9\linewidth]{figure.pdf}
    \end{tikzfigure}
  }
  
  \block{Conclusions}{
    Your conclusions here...
  }
  
\end{columns}

\end{document}
```

### Available Themes

```latex
% Modern with radiating background
\usetheme{Rays}

% Clean with decorative wave
\usetheme{Wave}

% Minimal with envelope corners
\usetheme{Envelope}

% Traditional academic
\usetheme{Basic}

% Board-style with texture
\usetheme{Board}

% Clean minimal
\usetheme{Simple}

% Professional with lines
\usetheme{Default}

% Autumn color scheme
\usetheme{Autumn}

% Desert color palette
\usetheme{Desert}
```

### Color Styles

```latex
% Built-in Denmark style
\usecolorstyle{Denmark}

% Built-in Australia style
\usecolorstyle{Australia}

% Built-in Sweden style
\usecolorstyle{Sweden}

% Built-in Britain style
\usecolorstyle{Britain}

% Default color scheme
\usecolorstyle{Default}
```

### Custom Color Definition

```latex
\definecolorstyle{CustomStyle}{
  \definecolor{colorOne}{RGB}{0,51,102}      % Dark blue
  \definecolor{colorTwo}{RGB}{255,204,0}     % Gold
  \definecolor{colorThree}{RGB}{204,0,0}     % Red
}{
  % Background Colors
  \colorlet{backgroundcolor}{white}
  \colorlet{framecolor}{colorOne}
  % Title Colors
  \colorlet{titlefgcolor}{white}
  \colorlet{titlebgcolor}{colorOne}
  % Block Colors
  \colorlet{blocktitlebgcolor}{colorOne}
  \colorlet{blocktitlefgcolor}{white}
  \colorlet{blockbodybgcolor}{white}
  \colorlet{blockbodyfgcolor}{black}
  % Innerblock Colors
  \colorlet{innerblocktitlebgcolor}{colorTwo}
  \colorlet{innerblocktitlefgcolor}{black}
  \colorlet{innerblockbodybgcolor}{colorTwo!10}
  \colorlet{innerblockbodyfgcolor}{black}
  % Note colors
  \colorlet{notefgcolor}{black}
  \colorlet{notebgcolor}{colorThree!20}
}

\usecolorstyle{CustomStyle}
```

### Block Placement and Sizing

```latex
% Full-width block
\block{Title}{Content}

% Specify width
\block[titlewidthscale=0.8,bodywidthscale=0.8]{Title}{Content}

% Offset title and body together; values are TeX dimensions
\block[titleoffsetx=10mm,bodyoffsetx=10mm]{Title}{Content}

% Inner blocks (nested, different styling)
\block{Outer Title}{
  \innerblock{Inner Title}{
    Highlighted content
  }
}

% Note blocks (for emphasis)
\note[width=0.4\linewidth]{
  Important note text
}
```

### Advanced Features

```latex
% QR codes with tikzposter styling
\block{Scan for More}{
  \begin{center}
    \qrcode[height=5cm]{https://github.com/project}\\
    \vspace{0.5cm}
    Visit our GitHub repository
  \end{center}
}

% Multi-column within block
\block{Results}{
  \begin{tabular}{cc}
    \includegraphics[width=0.45\linewidth]{fig1.pdf} &
    \includegraphics[width=0.45\linewidth]{fig2.pdf}
  \end{tabular}
}

% Preamble: \usetikzlibrary{positioning}
% Custom TikZ graphics
\block{Methodology}{
  \begin{tikzpicture}
    \node[draw, rectangle, fill=blue!20] (A) {Step 1};
    \node[draw, rectangle, fill=green!20, right=of A] (B) {Step 2};
    \draw[->, thick] (A) -- (B);
  \end{tikzpicture}
}
```

## 3. baposter

### Overview

baposter (Box Area Poster) uses a box-based layout system with automatic positioning and spacing. Excellent for structured, professional multi-column layouts.

### Advantages

- **Automatic layout**: Intelligent box positioning and spacing
- **Professional defaults**: Clean, polished appearance out-of-the-box
- **Multi-column excellence**: Best-in-class column-based layouts
- **Header/footer boxes**: Easy institutional branding
- **Consistent spacing**: Automatic vertical and horizontal alignment
- **Print preparation**: Colors can be defined with xcolor; the printer still determines profile and PDF/X requirements

### Disadvantages

- **Less flexible**: Box-based system can be constraining
- **Fewer themes**: Limited built-in theme options
- **Learning curve**: Unique syntax requires time to master
- **Less active development**: Smaller community compared to others

### Basic Template

```latex
\documentclass[a0paper,portrait]{baposter}

\usepackage{graphicx}
\usepackage{multicol}

\begin{document}

\begin{poster}{
  % Options
  grid=false,
  columns=3,
  colspacing=1em,
  bgColorOne=white,
  bgColorTwo=white,
  borderColor=blue!50,
  headerColorOne=blue!80,
  headerColorTwo=blue!70,
  headerFontColor=white,
  boxColorOne=white,
  boxColorTwo=blue!10,
  textborder=roundedleft,
  eyecatcher=true,
  headerborder=open,
  headerheight=0.12\textheight,
  headershape=roundedright,
  headershade=plain,
  headerfont=\Large\sf\bf,
  linewidth=2pt
}
% Eye Catcher (Logo)
{
  \includegraphics[height=6em]{logo.pdf}
}
% Title
{
  Your Research Title
}
% Authors
{
  Author Names\\
  Institution Name
}
% University Logo
{
  \includegraphics[height=6em]{university-logo.pdf}
}

% First column boxes
\headerbox{Introduction}{name=intro,column=0,row=0}{
  Your introduction text here...
}

\headerbox{Methods}{name=methods,column=0,below=intro}{
  Your methods text here...
}

% Second column boxes
\headerbox{Results}{name=results,column=1,row=0,span=2}{
  Your results here...
  \includegraphics[width=0.9\linewidth]{results.pdf}
}

\headerbox{Analysis}{name=analysis,column=1,below=results}{
  Analysis details...
}

\headerbox{Validation}{name=validation,column=2,below=results}{
  Validation results...
}

% Bottom spanning box
\headerbox{Conclusions}{name=conclusions,column=0,span=3,above=bottom}{
  Your conclusions here...
}

\end{poster}
\end{document}
```

### Box Positioning

Declare every referenced box first. `above=bottom` alone anchors a box by its
content height. `above=anotherbox` sets the lower edge but does not automatically
move the upper edge; provide `row`, `below`, or `aligned` as needed and inspect for
overlap. The asset template defines its footer before the row positioned above it.
Blank lines inside the `poster` option list can break xkeyval parsing; use `%` lines.


```latex
% Position by column and row
\headerbox{Title}{name=box1, column=0, row=0}{Content}

% Position relative to other boxes
\headerbox{Title}{name=box2, column=0, below=box1}{Content}

% Above another box
\headerbox{Title}{name=box3, column=1, above=bottom}{Content}

% Span multiple columns
\headerbox{Title}{name=box4, column=0, span=2, row=0}{Content}

% Between two boxes vertically
\headerbox{Title}{name=box5, column=0, below=box1, above=box3}{Content}

% Aligned with another box
\headerbox{Title}{name=box6, column=1, aligned=box1}{Content}
```

### Styling Options

```latex
\begin{poster}{
  % Grid and layout
  grid=false,                    % Show layout grid (debug)
  columns=3,                     % Number of columns
  colspacing=1em,                % Space between columns
  
  % Background
  background=plain,              % plain, shadetb, shadelr, user
  bgColorOne=white,
  bgColorTwo=lightgray,
  
  % Borders
  borderColor=blue!50,
  linewidth=2pt,
  
  % Header
  headerColorOne=blue!80,
  headerColorTwo=blue!70,
  headerFontColor=white,
  headerheight=0.12\textheight,
  headershape=roundedright,      % rectangle, rounded, roundedright, roundedleft
  headershade=plain,             % plain, shadetb, shadelr
  headerborder=open,             % open, closed
  
  % Boxes
  boxColorOne=white,
  boxColorTwo=blue!10,
  boxshade=plain,                % plain, shadetb, shadelr
  textborder=roundedleft,        % none, rectangle, rounded, roundedleft, roundedsmall
  
  % Eye catcher
  eyecatcher=true
}
```

### Color Schemes

```latex
% Built-in Denmark style
\begin{poster}{
  headerColorOne=blue!80,
  headerColorTwo=blue!70,
  boxColorTwo=blue!10,
  borderColor=blue!50
}

% Academic green
\begin{poster}{
  headerColorOne=green!70!black,
  headerColorTwo=green!60!black,
  boxColorTwo=green!10,
  borderColor=green!50
}

% Corporate gray
\begin{poster}{
  headerColorOne=gray!60,
  headerColorTwo=gray!50,
  boxColorTwo=gray!10,
  borderColor=gray!40
}
```

## Package Selection Guide

### Choose beamerposter if:
- ✅ You're already familiar with Beamer
- ✅ You need to match institutional Beamer themes
- ✅ You prefer traditional academic aesthetics
- ✅ You want extensive theme options
- ✅ You need fast compilation times
- ✅ You're creating posters for conservative academic conferences

### Choose tikzposter if:
- ✅ You want modern, colorful designs
- ✅ You plan to create custom graphics with TikZ
- ✅ You value aesthetic flexibility
- ✅ You want built-in professional themes
- ✅ You don't mind slightly longer compilation
- ✅ You're presenting at design-conscious or public-facing events

### Choose baposter if:
- ✅ You need structured multi-column layouts
- ✅ You want automatic box positioning
- ✅ You prefer clean, professional defaults
- ✅ You need precise control over box relationships
- ✅ You're creating posters with many sections
- ✅ You value consistent spacing and alignment

## Conversion Between Packages

### From beamerposter to tikzposter

```latex
% beamerposter
\begin{block}{Title}
  Content
\end{block}

% tikzposter equivalent
\block{Title}{
  Content
}
```

### From beamerposter to baposter

```latex
% beamerposter
\begin{block}{Introduction}
  Content
\end{block}

% baposter equivalent
\headerbox{Introduction}{name=intro, column=0, row=0}{
  Content
}
```

### From tikzposter to baposter

```latex
% tikzposter
\block{Methods}{
  Content
}

% baposter equivalent
\headerbox{Methods}{name=methods, column=0, row=0}{
  Content
}
```

## Compilation Tips

### Compilation and fonts

```bash
pdflatex -interaction=nonstopmode -halt-on-error poster.tex
pdffonts poster.pdf
```

Check `emb` for every listed font. If one is missing, rebuild the responsible LaTeX
or imported figure with an embeddable font. `-dEmbedAllFonts=true` belongs to
Ghostscript, not pdfLaTeX. See
[Ghostscript's conversion documentation](https://ghostscript.readthedocs.io/en/latest/VectorDevices.html)
before making a separate derived PDF; conversion can alter links and other content.

For expensive TikZ graphics, precompile individual figures to PDF. Do not enable
externalization blindly in a class that uses one large TikZ picture for the entire
poster. `\pdfminorversion` and `\pdfobjcompresslevel` control PDF format/compression,
not TeX memory. They are pdfTeX-specific, not portable memory fixes.

## Hybrid Approaches

You can combine strengths of different packages:

### beamerposter with TikZ Graphics

```latex
\documentclass[final]{beamer}
\usepackage[size=a0]{beamerposter}
\usepackage{tikz}

\begin{block}{Flowchart}
  \begin{tikzpicture}
    % Custom TikZ graphics within beamerposter
  \end{tikzpicture}
\end{block}
```

### tikzposter with Beamer Themes

```latex
\documentclass{tikzposter}

% Import specific Beamer color definitions
\definecolor{beamerblue}{RGB}{0,51,102}
\colorlet{blocktitlebgcolor}{beamerblue}
```

## Recommended Packages for All Systems

```latex
% Essential packages for any poster
\usepackage{graphicx}        % Images
\usepackage{amsmath,amssymb} % Math symbols
\usepackage{booktabs}        % Professional tables
\usepackage{multicol}        % Multiple columns in text
\usepackage{qrcode}          % QR codes
\usepackage{hyperref}        % Hyperlinks
\usepackage{caption}         % Caption customization
\usepackage{subcaption}      % Subfigures
```

## Performance

Compile time and PDF size depend mostly on figure complexity, embedded fonts,
compression, and the machine. No comparative timing benchmark was run for this
refresh; measure the actual project if performance matters.

## Conclusion

All three packages are excellent choices for different scenarios:

- **beamerposter**: Best for traditional academic settings and Beamer users
- **tikzposter**: Best for modern, visually striking presentations
- **baposter**: Best for structured, professional multi-section posters

Choose based on your specific needs, aesthetic preferences, and time constraints. When in doubt, start with tikzposter for modern conferences or beamerposter for traditional academic venues.


````

<a id="resource-5c13c43e606005a6"></a>

### `references/latex_poster_reference.md`

<!-- embedded-resource: {"path":"references/latex_poster_reference.md","encoding":"utf-8","bytes":7693,"sha256":"beef5f9e5d931d43ebf41233e42413f07bf2bb235b19cc952e52e23227595ee1"} -->
````markdown
# LaTeX Poster Reference

Reviewed 2026-09-30. Design numbers are starting points, not measured guarantees.
Code fragments are illustrative; use the bundled tested templates as the executable
starting point. Replace example names, statistics, citations, URLs, and assets with
verified project content.

Package selection, layout, design principles, standard sizes, templates, figures,
color, typography, and QR codes. See also `latex_poster_packages.md`,
`poster_layout_design.md`, and `poster_design_principles.md` for the deeper
per-topic guides.

## Core Capabilities

### 1. LaTeX Poster Packages

Support for three major LaTeX poster packages, each with distinct advantages. For detailed comparison and package-specific guidance, refer to `references/latex_poster_packages.md`.

**beamerposter**:
- Extension of the Beamer presentation class
- Familiar syntax for Beamer users
- Excellent theme support and customization
- Best for: Traditional academic posters, institutional branding

**tikzposter**:
- Modern, flexible design with TikZ integration
- Built-in color themes and layout templates
- Extensive customization through TikZ commands
- Best for: Colorful, modern designs, custom graphics

**baposter**:
- Box-based layout system
- Automatic spacing and positioning
- Professional-looking default styles
- Best for: Multi-column layouts, consistent spacing

### 2. Poster Layout and Structure

Create effective poster layouts following visual communication principles. For comprehensive layout guidance, refer to `references/poster_layout_design.md`.

**Common Poster Sections**:
- **Header/Title**: Title, authors, affiliations, logos
- **Introduction/Background**: Research context and motivation
- **Methods/Approach**: Methodology and experimental design
- **Results**: Key findings with figures and data visualizations
- **Conclusions**: Main takeaways and implications
- **References**: Key citations (typically abbreviated)
- **Acknowledgments**: Funding, collaborators, institutions

**Layout Strategies**:
- **Column-based layouts**: 2-column, 3-column, or 4-column grids
- **Block-based layouts**: Flexible arrangement of content blocks
- **Z-pattern flow**: Guide readers through content logically
- **Visual hierarchy**: Use size, color, and spacing to emphasize key points

### 3. Design Principles for Research Posters

Apply evidence-based design principles for maximum impact. For detailed design guidance, refer to `references/poster_design_principles.md`.

**Typography**:
- Title: 72-120pt for visibility from distance
- Section headers: 48-72pt
- Body text: 24-36pt minimum for readability from 4-6 feet
- Use sans-serif fonts (Arial, Helvetica, Calibri) for clarity
- Limit to 2-3 font families maximum

**Color and Contrast**:
- Use high-contrast color schemes for readability
- Institutional color palettes for branding
- Color-blind friendly palettes (avoid red-green combinations)
- White space is active space—don't overcrowd

**Visual Elements**:
- High-resolution figures (300 DPI minimum for print)
- Large, clear labels on all figures
- Consistent figure styling throughout
- Strategic use of icons and graphics
- Balance text with visual content (40-50% visual recommended)

**Content Guidelines**:
- **Less is more**: 300-800 words total recommended
- Bullet points over paragraphs for scannability
- Clear, concise messaging
- Self-explanatory figures with minimal text explanation
- QR codes for supplementary materials or online resources

### 4. Standard Poster Sizes

Support for international and conference-specific poster dimensions:

**International Standards**:
- A0 (841 × 1189 mm / 33.1 × 46.8 inches) - Most common European standard
- A1 (594 × 841 mm / 23.4 × 33.1 inches) - Smaller format
- A2 (420 × 594 mm / 16.5 × 23.4 inches) - Compact posters

**North American Standards**:
- 36 × 48 inches (914 × 1219 mm) - Common US conference size
- 42 × 56 inches (1067 × 1422 mm) - Large format
- 48 × 72 inches (1219 × 1829 mm) - Extra large

**Orientation**:
- Portrait (vertical) - Most common, traditional
- Landscape (horizontal) - Better for wide content, timelines

### 5. Package-Specific Templates

Provide ready-to-use templates for each major package. Templates available in `assets/` directory.

**beamerposter Templates**:
- `beamerposter_template.tex` - Customizable beamerposter template

**tikzposter Templates**:
- `tikzposter_template.tex` - Customizable tikzposter template

**baposter Templates**:
- `baposter_template.tex` - Customizable baposter template

### 6. Figure and Image Integration

Optimize visual content for poster presentations:

**Best Practices**:
- Use vector graphics (PDF; convert SVG to PDF before inclusion) when possible for scalability
- Raster images: minimum 300 DPI at final print size
- Consistent image styling (borders, captions, sizes)
- Group related figures together
- Use subfigures for comparisons

**LaTeX Figure Commands**:
```latex
% Include graphics package
\usepackage{graphicx}

% Simple figure
\includegraphics[width=0.8\linewidth]{figure.pdf}

% Figure with caption in tikzposter
\block{Results}{
  \begin{tikzfigure}
    \includegraphics[width=0.9\linewidth]{results.png}
  \end{tikzfigure}
}

% Multiple subfigures
\usepackage{subcaption}
\begin{figure}
  \begin{subfigure}{0.48\linewidth}
    \includegraphics[width=\linewidth]{fig1.pdf}
    \caption{Condition A}
  \end{subfigure}
  \begin{subfigure}{0.48\linewidth}
    \includegraphics[width=\linewidth]{fig2.pdf}
    \caption{Condition B}
  \end{subfigure}
\end{figure}
```

### 7. Color Schemes and Themes

Provide professional color palettes for various contexts:

**Academic Institution Colors**:
- Match university or department branding
- Use official color codes (RGB, CMYK, or LaTeX color definitions)

**Scientific Color Palettes** (color-blind friendly):
- Viridis: Professional gradient from purple to yellow
- ColorBrewer: Research-tested palettes for data visualization
- IBM Color Blind Safe: Accessible corporate palette

**Package-Specific Theme Selection**:

**beamerposter**:
```latex
\usetheme{Berlin}
\usecolortheme{beaver}
```

**tikzposter**:
```latex
\usetheme{Rays}
\usecolorstyle{Denmark}
```

**baposter**:
```latex
\begin{poster}{
  background=plain,
  bgColorOne=white,
  headerColorOne=blue!70,
  textborder=rounded
}
```

### 8. Typography and Text Formatting

Ensure readability and visual appeal:

**Font Selection**:
```latex
% Sans-serif fonts recommended for posters
\usepackage{helvet}      % Helvetica
\usepackage{avant}       % Avant Garde
\usepackage{sfmath}      % Sans-serif math fonts

% Set default to sans-serif
\renewcommand{\familydefault}{\sfdefault}
```

**Text Sizing**:
```latex
% Adjust text sizes for visibility
\setbeamerfont{title}{size=\VeryHuge}
\setbeamerfont{author}{size=\Large}
\setbeamerfont{institute}{size=\normalsize}
```

**Emphasis and Highlighting**:
- Use bold for key terms: `\textbf{important}`
- Color highlights sparingly: `\textcolor{blue}{highlight}`
- Boxes for critical information
- Avoid italics (harder to read from distance)

### 9. QR Codes and Interactive Elements

Enhance poster interactivity for modern conferences:

**QR Code Integration**:
```latex
\usepackage{qrcode}

% Link to paper, code repository, or supplementary materials
\qrcode[height=2cm]{https://github.com/username/project}

% QR code with caption
\begin{center}
  \qrcode[height=3cm]{https://doi.org/10.1234/paper}\\
  \small Scan for full paper
\end{center}
```

**Digital Enhancements**:
- Link to GitHub repositories for code
- Link to video presentations or demos
- Link to interactive web visualizations
- Link to supplementary data or appendices

````

<a id="resource-2bb903b76f41bcf8"></a>

### `references/poster_content_guide.md`

<!-- embedded-resource: {"path":"references/poster_content_guide.md","encoding":"utf-8","bytes":21156,"sha256":"047f27c34c6a31673ce96dd0a08ca0ac8934ee7d4374da4b244782690e96d224"} -->
````markdown
# Research Poster Content Guide

Reviewed 2026-09-30. Design numbers are starting points, not measured guarantees.
Code fragments are illustrative; use the bundled tested templates as the executable
starting point. Replace example names, statistics, citations, URLs, and assets with
verified project content.

## Overview

Content is king in research posters. This guide covers writing strategies, section-specific guidance, visual-text balance, and best practices for communicating research effectively in poster format.

## Core Content Principles

### 1. The 3-5 Minute Rule

**Planning assumption**: Design a brief overview that can be read in 3-5 minutes
- **1 minute**: Scanning from distance (title, figures)
- **2-4 minutes**: Reading key points up close
- **5+ minutes**: Engaged conversation (if interested)

**Design Implication**: Poster must work at three levels:
1. **Distance view** (6-10 feet): Title and main figure visible
2. **Browse view** (3-6 feet): Section headers and key results readable
3. **Detail view** (1-3 feet): Full content accessible

### 2. Tell a Story, Not a Paper

**Poster ≠ Condensed Paper**

**Paper approach** (❌):
- Comprehensive literature review
- Detailed methodology
- All results presented
- Lengthy discussion
- 50+ references

**Poster approach** (✅):
- One sentence background
- Visual methods diagram
- 3-5 key results
- 3-4 bullet point conclusions
- 5-10 key references

**Story Arc for Posters**:
```
Hook (Problem) → Approach → Discovery → Impact
```

**Example**:
- **Hook**: "Antibiotic resistance threatens millions of lives annually"
- **Approach**: "We developed an AI system to predict resistance patterns"
- **Discovery**: "Our model achieves 87% accuracy, 20% better than existing methods"
- **Impact**: "Could reduce treatment failures by identifying resistance earlier"

### 3. The 800-Word Maximum

**Word Count Guidelines**:
- **Ideal**: 300-500 words
- **Maximum**: 800 words
- **Hard limit**: 1000 words (beyond this, poster is unreadable)

**Word Budget by Section**:
| Section | Word Count | % of Total |
|---------|-----------|------------|
| Introduction/Background | 50-100 | 15% |
| Methods | 100-150 | 25% |
| Results (text) | 100-200 | 25% |
| Discussion/Conclusions | 100-150 | 25% |
| References/Acknowledgments | 50-100 | 10% |

**Counting Tool**:
```bash
# TeXcount is a Perl command-line program, not a LaTeX package.
texcount -inc -sum poster.tex
```

[TeXcount](https://ctan.org/pkg/texcount) may need macro rules for poster-class
commands. Cross-check visible text and captions; text inside images is not counted.

### 4. Visual-to-Text Ratio

**Optimal Balance**: 40-50% visual content, 50-60% text+white space

**Visual Content Includes**:
- Figures and graphs
- Photos and images
- Diagrams and flowcharts
- Icons and symbols
- Color blocks and design elements

**Too Text-Heavy** (❌):
- Wall of text
- Small figures
- Intimidating to viewers
- Low engagement

**Well-Balanced** (✅):
- Clear figures dominate
- Text supports visuals
- Easy to scan
- Inviting appearance

## Section-Specific Content Guidance

### Title

**Purpose**: Capture attention, convey topic, establish credibility

**Characteristics of Effective Titles**:
- **Concise**: 10-15 words maximum
- **Descriptive**: Clearly states research topic
- **Active**: Uses strong verbs when possible
- **Specific**: Avoids vague terms
- **Jargon-aware**: Balances field-specific terms with accessibility

**Title Formulas**:

**1. Descriptive**:
```
[Method/Approach] for [Problem/Application]

Example: "Deep Learning for Early Detection of Alzheimer's Disease"
```

**2. Question**:
```
[Research Question]?

Example: "Can Microbiome Diversity Predict Treatment Response?"
```

**3. Assertion**:
```
[Finding] in [Context]

Example: "Novel Mechanism Identified in Drug Resistance Pathways"
```

**4. Colon Format**:
```
[Topic]: [Specific Approach/Finding]

Example: "Urban Heat Islands: A Machine Learning Framework for Mitigation"
```

**Avoid**:
- ❌ Generic titles: "A Study of X"
- ❌ Overly cute or clever wordplay (confuses message)
- ❌ Excessive jargon: "Utilization of CRISPR-Cas9..."
- ❌ Unnecessarily long: "Investigation of the potential role of..."

**LaTeX Title Formatting**:
```latex
% Emphasize key words with bold
\title{Deep Learning for \textbf{Early Detection} of Alzheimer's Disease}

% Two-line titles for long names
\title{Machine Learning Framework for\\Urban Heat Island Mitigation}

% Avoid ALL CAPS (harder to read)
```

### Authors and Affiliations

**Best Practices**:
- **Presenting author**: Bold, underline, or asterisk
- **Corresponding author**: Include email
- **Affiliations**: Superscript numbers or symbols
- **Institutional logos**: 2-4 maximum

**Format Examples**:
```latex
% Simple format
\author{\textbf{Jane Smith}\textsuperscript{1}, John Doe\textsuperscript{2}}
\institute{
  \textsuperscript{1}University of Example, 
  \textsuperscript{2}Research Institute
}

% With contact
\author{Jane Smith\textsuperscript{1,*}}
\institute{
  \textsuperscript{1}Department, University\\
  \textsuperscript{*}jane.smith@university.edu
}
```

### Introduction/Background

**Purpose**: Establish context, motivate research, state objective

**Structure** (50-100 words):
1. **Problem statement** (1-2 sentences): What's the issue?
2. **Knowledge gap** (1-2 sentences): What's unknown/unsolved?
3. **Research objective** (1 sentence): What did you do?

**Illustrative wording** (replace bracketed facts with current cited evidence):
```
Antibiotic resistance causes a substantial burden [cite current estimate].
The relevant diagnostic workflow requires [measured turnaround time],
delaying appropriate treatment. Machine learning offers potential for 
rapid resistance prediction, but existing models lack generalizability 
across bacterial species. 

We developed a transformer-based deep learning model to predict antibiotic 
resistance from genomic sequences across multiple pathogen species. Our 
approach integrates evolutionary information and protein structure to 
improve cross-species accuracy.
```

**Visual Support**:
- Conceptual diagram showing problem
- Infographic with statistics
- Image of application context

**Common Mistakes**:
- ❌ Extensive literature review
- ❌ Too much background detail
- ❌ Undefined acronyms at first use
- ❌ Missing clear objective statement

### Methods

**Purpose**: Describe approach sufficiently for understanding (not replication)

**Key Question**: "How did you do it?" not "How could someone else replicate it?"

**Content Strategy**:
- **Prioritize**: Visual methods diagram > text description
- **Include**: Study design, key procedures, analysis approach
- **Omit**: Detailed protocols, routine procedures, specific reagent details

**Visual Methods (Highly Recommended)**:
```latex
% Flowchart of study design
\begin{tikzpicture}[node distance=3cm,
  box/.style={draw,rectangle,align=center},arrow/.style={->,thick}]
  \node (start) [box] {Data Collection\\n=1,000 samples};
  \node (process) [box, below of=start] {Preprocessing\\Quality Control};
  \node (analysis) [box, below of=process] {Statistical Analysis\\Mixed Models};
  \node (end) [box, below of=analysis] {Validation\\Independent Cohort};
  
  \draw [arrow] (start) -- (process);
  \draw [arrow] (process) -- (analysis);
  \draw [arrow] (analysis) -- (end);
\end{tikzpicture}
```

**Text Methods** (50-150 words):

**For Experimental Studies**:
```
Methods
• Study design: Randomized controlled trial (n=200)
• Participants: Adults aged 18-65 with Type 2 diabetes
• Intervention: 12-week exercise program vs. standard care
• Outcomes: HbA1c (primary), insulin sensitivity (secondary)
• Analysis: Linear mixed models, intention-to-treat
```

**For Computational Studies**:
```
Methods
• Dataset: 10,000 labeled images from ImageNet
• Architecture: ResNet-50 with custom attention mechanism
• Training: 100 epochs, Adam optimizer, learning rate 0.001
• Validation: 5-fold cross-validation
• Comparison: Baseline CNN, VGG-16, Inception-v3
```

**Format Options**:
- **Bullet points**: Quick scanning (recommended)
- **Numbered list**: Sequential procedures
- **Diagram + brief text**: Ideal combination
- **Table**: Multiple conditions or parameters

### Results

**Purpose**: Present key findings visually and clearly

**Golden Rule**: Show, don't tell

**Content Allocation**:
- **Figures**: 70-80% of Results section
- **Text**: 20-30% (brief descriptions, statistics)

**How Many Results**:
- **Ideal**: 3-5 main findings
- **Maximum**: 6-7 distinct results
- **Focus**: Primary outcomes, most impactful findings

**Figure Selection Criteria**:
1. Does it support the main message?
2. Is it self-explanatory with caption?
3. Can it be understood in 10 seconds?
4. Does it add information beyond text?

**Figure Captions**:
- **Descriptive**: Explain what is shown
- **Standalone**: Understandable without reading full poster
- **Statistical**: Include significance indicators, sample sizes
- **Concise**: 1-3 sentences

**Example Caption**:
```latex
\caption{Treatment significantly improved outcomes. 
Mean±SD shown for control (blue, n=45) and treatment (orange, n=47) groups. 
**p<0.01, ***p<0.001 (two-tailed t-test).}
```

**Text Support for Results** (100-200 words):
- State main finding per figure
- Include key statistics
- Note trends or patterns
- Avoid detailed interpretation (save for Discussion)

**Example Results Text**:
```
Key Findings
• Model achieved 87% accuracy on test set (vs. 73% baseline)
• Performance consistent across 5 bacterial species (p<0.001)
• Prediction speed: <30 seconds per isolate
• Feature importance: protein structure (42%), sequence (35%), 
  evolutionary conservation (23%)
```

**Data Presentation Formats**:

**1. Bar Charts**: Comparing categories
```latex
% Preamble: \usepackage{pgfplots} and \pgfplotsset{compat=1.18}
% Illustrative values only; replace with verified analysis output.
\begin{tikzpicture}
  \begin{axis}[
    ybar,
    ylabel=Accuracy (\%),
    symbolic x coords={Baseline, Model A, Our Method},
    xtick=data,
    nodes near coords
  ]
  \addplot coordinates {(Baseline,73) (Model A,81) (Our Method,87)};
  \end{axis}
\end{tikzpicture}
```

**2. Line Graphs**: Trends over time
**3. Scatter Plots**: Correlations
**4. Heatmaps**: Matrix data, clustering
**5. Box Plots**: Distributions, comparisons
**6. ROC Curves**: Classification performance

### Discussion/Conclusions

**Purpose**: Interpret findings, state implications, acknowledge limitations

**Structure** (100-150 words):

**1. Main Conclusions** (50-75 words):
- 3-5 bullet points
- Clear, specific takeaways
- Linked to research objectives

**Example**:
```
Conclusions
• First cross-species model for antibiotic resistance prediction 
  achieving >85% accuracy
• Protein structure integration critical for generalizability 
  (improved accuracy by 14%)
• Prediction speed enables clinical decision support within 
  consultation timeframe
• Potential to reduce inappropriate antibiotic use by 20-30%
```

**2. Limitations** (25-50 words, optional but recommended):
- Acknowledge key constraints
- Brief, honest
- Shows scientific rigor

**Example**:
```
Limitations
• Training data limited to 5 bacterial species
• Requires genomic sequencing (not widely available)
• Validation needed in prospective clinical trials
```

**3. Future Directions** (25-50 words, optional):
- Next steps
- Broader implications
- Call to action

**Example**:
```
Next Steps
• Expand to 20+ additional species
• Develop point-of-care sequencing integration
• Plan prospective multi-center clinical validation
```

**Avoid**:
- ❌ Overstating findings: "This revolutionary breakthrough..."
- ❌ Extensive comparison to other work
- ❌ New results in Discussion
- ❌ Vague conclusions: "Further research is needed"

### References

**How Many**: 5-10 key citations

**Selection Criteria**:
- Include seminal work in the field
- Recent relevant studies (last 5 years)
- Methods cited in your poster
- Controversial claims that need support

**Format**: Abbreviated, consistent style

**Examples**:

**Numbered (Vancouver)**:
```
References
1. Smith et al. (2023). Nature. 615:234-240.
2. Jones & Lee (2024). Science. 383:112-118.
3. Chen et al. (2022). Cell. 185:456-470.
```

**Author-Year (APA)**:
```
References
Smith, J. et al. (2023). Title. Nature, 615, 234-240.
Jones, A., & Lee, B. (2024). Title. Science, 383, 112-118.
```

**Minimal (For Space Constraints)**:
```
Key References: Smith (Nature 2023), Jones (Science 2024), 
Chen (Cell 2022). Full bibliography: [QR Code]
```

**Alternative**: QR code linking to full reference list

### Acknowledgments

**Include**:
- Funding sources (with grant numbers)
- Major collaborators
- Core facilities used
- Dataset sources

**Format** (25-50 words):
```
Acknowledgments
Funded by NIH Grant R01-123456 and NSF Award 7890123. 
We thank Dr. X for data access, the Y Core Facility for 
sequencing, and Z for helpful discussions.
```

### Contact Information

**Essential Elements**:
- Name of presenting/corresponding author
- Email address
- Optional: Lab website, Twitter/X, LinkedIn, ORCID

**Format**:
```
Contact: Jane Smith, jane.smith@university.edu
Lab: smithlab.university.edu | Twitter: @smithlab
```

**QR Code Alternative**:
- Link to personal/lab website
- Link to paper preprint/publication
- Link to code repository (GitHub)
- Link to supplementary materials

## Writing Style for Posters

### Active vs. Passive Voice

**Prefer Active Voice** (more engaging, clearer):
- ✅ "We developed a model..."
- ✅ "The treatment reduced symptoms..."

**Passive Voice** (when appropriate):
- ✅ "Samples were collected from..."
- ✅ "Data were analyzed using..."

### Sentence Length

**Keep Sentences Short**:
- **Ideal**: 10-15 words per sentence
- **Maximum**: 20-25 words
- **Avoid**: >30 words (hard to follow)

**Example Revision**:
- ❌ Long: "We performed a comprehensive analysis of gene expression data from 500 patients with colorectal cancer using RNA sequencing and identified 47 differentially expressed genes associated with treatment response." (31 words)
- ✅ Short: "We analyzed RNA sequencing data from 500 colorectal cancer patients. We identified 47 genes associated with treatment response." (19 words total, two sentences)

### Bullet Points vs. Paragraphs

**Use Bullet Points For**:
- ✅ Lists of items or findings
- ✅ Key conclusions
- ✅ Methods steps
- ✅ Study characteristics

**Use Short Paragraphs For**:
- ✅ Narrative flow (Introduction)
- ✅ Complex explanations
- ✅ Connected ideas

**Bullet Point Best Practices**:
- Start with action verbs or nouns
- Parallel structure throughout list
- 3-7 bullets per list (not too many)
- Brief (1-2 lines each)

**Example**:
```
Methods
• Participants: 200 adults (18-65 years)
• Design: Double-blind RCT (12 weeks)
• Intervention: Daily 30-min exercise
• Control: Standard care
• Analysis: Mixed models (SPSS v.28)
```

### Acronyms and Jargon

**First Use Rule**: Define at first appearance
```
We used machine learning (ML) to analyze... Later, ML predicted...
```

**Common Acronyms**: May not need definition if universal to field
- DNA, RNA, MRI, CT, PCR (in biomedical context)
- AI, ML, CNN (in computer science context)

**Avoid Excessive Jargon**:
- ❌ "Utilized" → ✅ "Used"
- ❌ "Implement utilization of" → ✅ "Use"
- ❌ "A majority of" → ✅ "Most"

### Numbers and Statistics

**Present Statistics Clearly**:
- Include the appropriate uncertainty or variability measure; distinguish SD, SE, and CI
- Report sample sizes: n=50
- Report effect sizes and uncertainty; report exact p-values when appropriate, plus multiplicity handling
- Use symbols consistently: * for p<0.05, ** for p<0.01

**Format Numbers**:
- Round appropriately (avoid false precision)
- Use consistent decimal places
- Include units: 25 mg/dL, 37°C
- Large numbers: 1,000 or 1000 (be consistent)

**Example**:
```
Treatment increased response by 23.5% (95% CI: 18.2-28.8%, p<0.001, n=150)
```

## Visual-Text Integration

### Figure-Text Relationship

**Figure First, Text Second**:
1. Design poster around key figures
2. Add text to support and explain visuals
3. Ensure figures can stand alone

**Text Placement Relative to Figures**:
- **Above**: Context, "What you're about to see"
- **Below**: Explanation, statistics, caption
- **Beside**: Comparison, interpretation

### Callouts and Annotations

**On-Figure Annotations**:
```latex
\begin{tikzpicture}
  \node[inner sep=0] (img) {\includegraphics[width=10cm]{figure.pdf}};
  \draw[->, thick, red] (8,5) -- (6,3) node[left] {Key region};
  \draw[red, thick] (3,2) circle (1cm) node[above=1.2cm] {Anomaly};
\end{tikzpicture}
```

**Callout Boxes**:
```latex
\begin{tcolorbox}[colback=yellow!10, colframe=orange!80, 
                  title=Key Finding]
Our method reduces errors by 34\% compared to state-of-the-art.
\end{tcolorbox}
```

### Icons for Section Headers

**Visual Section Markers**:
```latex
\usepackage{fontawesome5}

\block{\faFlask~Introduction}{...}
\block{\faCog~Methods}{...}
\block{\faChartBar~Results}{...}
\block{\faLightbulb~Conclusions}{...}
```

## Content Adaptation Strategies

### From Paper to Poster

**Condensation Process**:

**1. Identify Core Message** (The Elevator Pitch):
- What's the one thing you want people to remember?
- If you had 30 seconds, what would you say?

**2. Select Key Results**:
- Choose 3-5 most impactful findings
- Omit supporting/secondary results
- Focus on figures with strong visual impact

**3. Simplify Methods**:
- Visual flowchart > text description
- Omit routine procedures
- Include only essential parameters

**4. Trim Literature Review**:
- One sentence background
- One sentence gap/motivation
- One sentence your contribution

**5. Condense Discussion**:
- Main conclusions only
- Brief limitations
- One sentence future direction

### For Different Audiences

**Specialist Audience** (Same Field):
- Can use field-specific jargon
- Less background needed
- Focus on novel methodology
- Emphasize nuanced findings

**General Scientific Audience**:
- Define key terms
- More context/background
- Broader implications
- Visual metaphors helpful

**Public/Lay Audience**:
- Minimal jargon, all defined
- Extensive context
- Real-world applications
- Analogies and simple language

**Example Adaptation**:

**Specialist**: "CRISPR-Cas9 knockout of BRCA1 induced synthetic lethality with PARP inhibitors"

**General**: "We used gene editing to make cancer cells vulnerable to existing drugs"

**Public**: "We found a way to make cancer treatments work better by targeting specific genetic weaknesses"

## Quality Control Checklist

### Content Review

**Clarity**:
- [ ] Main message immediately clear
- [ ] All acronyms defined
- [ ] Sentences short and direct
- [ ] No unnecessary jargon

**Completeness**:
- [ ] Research question/objective stated
- [ ] Methods sufficiently described
- [ ] Key results presented
- [ ] Conclusions drawn
- [ ] Limitations acknowledged

**Accuracy**:
- [ ] All statistics correct
- [ ] Figure captions accurate
- [ ] References properly cited
- [ ] No overstated claims

**Engagement**:
- [ ] Compelling title
- [ ] Visual interest
- [ ] Clear take-home message
- [ ] Conversation starters

### Readability Testing

**Distance Test**:
- Print at 25% scale
- View from 2-3 feet (simulates 8-12 feet for full poster)
- Can you read: Title? Section headers? Body text?

**Scan Test**:
- Give poster to colleague for 30 seconds
- Ask: "What is this poster about?"
- They should identify: Topic, approach, main finding

**Detail Test**:
- Ask colleague to read poster thoroughly (5 min)
- Ask: "What are the key conclusions?"
- Verify understanding matches your intent

## Common Content Mistakes

**1. Too Much Text**
- ❌ >1000 words
- ❌ Long paragraphs
- ❌ Full paper condensed
- ✅ 300-800 words, bullet points, key findings only

**2. Unclear Message**
- ❌ Multiple unrelated findings
- ❌ No clear conclusion
- ❌ Vague implications
- ✅ 1-3 main points, explicit conclusions

**3. Methods Overkill**
- ❌ Detailed protocols
- ❌ All parameters listed
- ❌ Routine procedures described
- ✅ Visual flowchart, key details only

**4. Poor Figure Integration**
- ❌ Figures without context
- ❌ Unclear captions
- ❌ Text doesn't reference figures
- ✅ Figures central, well-captioned, text integrated

**5. Missing Context**
- ❌ No background
- ❌ Undefined acronyms
- ❌ Assumes expert knowledge
- ✅ Brief context, definitions, accessible to broader audience

## Conclusion

Effective poster content:
- **Concise**: 300-800 words maximum
- **Visual**: 40-50% figures and graphics
- **Clear**: One main message, 3-5 key findings
- **Engaging**: Compelling story, not just facts
- **Accessible**: Appropriate for target audience
- **Actionable**: Clear implications and next steps

Remember: Your poster is a conversation starter, not a comprehensive treatise. Design content to intrigue, engage, and invite discussion.


````

<a id="resource-7c44d5c3d71cc3ee"></a>

### `references/poster_design_principles.md`

<!-- embedded-resource: {"path":"references/poster_design_principles.md","encoding":"utf-8","bytes":22881,"sha256":"53a1e16ddf7eb3f1e9e5cb47af02327b3ed21986334f8c7f7a3bb612da0324ad"} -->
````markdown
# Research Poster Design Principles

Reviewed 2026-09-30. Design numbers are starting points, not measured guarantees.
Code fragments are illustrative; use the bundled tested templates as the executable
starting point. Replace example names, statistics, citations, URLs, and assets with
verified project content.

## Overview

Effective poster design balances visual appeal, readability, and scientific content. This guide covers typography, color theory, visual hierarchy, accessibility, and practical design starting points for research posters.

## Core Design Principles

### 1. Visual Hierarchy

Guide viewers through content in logical order using size, color, position, and contrast.

**Hierarchy Levels**:

1. **Primary (Title)**: Largest, most prominent
   - Size: 72-120pt
   - Position: Top center or top spanning
   - Weight: Bold
   - Purpose: Capture attention from 20+ feet

2. **Secondary (Section Headers)**: Organize content
   - Size: 48-72pt
   - Weight: Bold or semi-bold
   - Purpose: Section navigation, readable from 10 feet

3. **Tertiary (Body Text)**: Main content
   - Size: 24-36pt minimum
   - Weight: Regular
   - Purpose: Detailed information, readable from 4-6 feet

4. **Quaternary (Captions, References)**: Supporting info
   - Size: 18-24pt
   - Weight: Regular or light
   - Purpose: Context and attribution

**Implementation**:
```latex
% Illustrative Beamer font settings; sizes depend on class and poster scale.
\setbeamerfont{title}{size=\VeryHuge,series=\bfseries}
\setbeamerfont{block title}{size=\Huge,series=\bfseries}
\setbeamerfont{block body}{size=\LARGE}
\setbeamerfont{caption}{size=\large}
```

### 2. White Space (Negative Space)

Empty space is not wasted space—it enhances readability and guides attention.

**White Space Functions**:
- **Breathing room**: Prevents overwhelming viewers
- **Grouping**: Shows which elements belong together
- **Focus**: Draws attention to important elements
- **Flow**: Creates visual pathways through content

**Guidelines**:
- Keep a safe margin required by the printer, then choose padding for readability
- Consistent spacing between blocks (1-2cm)
- Space around figures equal to or greater than border width
- Group related items closely, separate unrelated items
- Don't fill every inch—aim for 40-60% text coverage

**LaTeX Implementation**:
```latex
% beamerposter spacing
\setbeamertemplate{block begin}{
  \vskip2ex  % Space before block
  ...
}

% tikzposter spacing
\documentclass[..., blockverticalspace=15mm, colspace=15mm]{tikzposter}

% Manual spacing
\vspace{2cm}  % Vertical space
\hspace{1cm}  % Horizontal space
```

### 3. Alignment and Grid Systems

Proper alignment creates professional, organized appearance.

**Alignment Types**:
- **Left-aligned text**: Most readable for body text (Western audiences)
- **Center-aligned**: Headers, titles, symmetric layouts
- **Right-aligned**: Rarely used, special cases only
- **Justified**: Avoid (creates uneven spacing)

**Grid Systems**:
- **2-column**: Simple, traditional, good for narrative flow
- **3-column**: Most common, balanced, versatile
- **4-column**: Complex, information-dense, requires careful design
- **Asymmetric**: Creative, modern, requires expertise

**Best Practices**:
- Align block edges to invisible grid lines
- Keep consistent column widths (unless intentionally asymmetric)
- Align similar elements (all figures, all text blocks)
- Use consistent margins throughout

### 4. Visual Flow and Reading Patterns

Design for natural eye movement and logical content progression.

**Common Reading Patterns**:

**Z-Pattern (Landscape posters)**:
```
Start → → → Top Right
  ↓
Middle Left → → Middle
  ↓
Bottom Left → → → End
```

**F-Pattern (Portrait posters)**:
```
Title → → → →
↓
Section 1 → →
↓
Section 2 → →
↓
Section 3 → →
↓
Conclusion → →
```

**Gutenberg Diagram**:
```
Primary Area     Strong Fallow
(top-left)       (top-right)
        ↓              ↓
Weak Fallow      Terminal Area
(bottom-left)    (bottom-right)
```

**Implementation Strategy**:
1. Place most important content in "hot zones" (top-left, center)
2. Create visual paths with arrows, lines, or color
3. Use numbering for sequential information (Methods steps)
4. Design left-to-right, top-to-bottom flow (Western audiences)
5. Position conclusions prominently (bottom-right is natural endpoint)

## Typography

### Font Selection

**Recommended Fonts**:

**Sans-Serif (Recommended for posters)**:
- **Helvetica**: Clean, professional, widely available
- **Arial**: Similar to Helvetica, universal compatibility
- **Calibri**: Modern, friendly, good readability
- **Open Sans**: Contemporary, excellent web and print
- **Roboto**: Modern, Google design, highly readable
- **Lato**: Warm, professional, works at all sizes

**Serif (Use sparingly)**:
- **Times New Roman**: Traditional, formal
- **Garamond**: Elegant, good for humanities
- **Georgia**: Designed for screens, readable

**Avoid**:
- ❌ Comic Sans (unprofessional)
- ❌ Decorative or script fonts (illegible from distance)
- ❌ Mixing more than 2-3 font families

**LaTeX Implementation**:
```latex
% Helvetica (sans-serif)
\usepackage{helvet}
\renewcommand{\familydefault}{\sfdefault}

% Avant Garde (not Arial)
\usepackage{avant}
\renewcommand{\familydefault}{\sfdefault}

% Modern fonts with fontspec (requires LuaLaTeX/XeLaTeX)
\usepackage{fontspec}
\setmainfont{Helvetica Neue}
\setsansfont{Open Sans}
```

### Font Sizing

**Absolute Minimum Sizes** (readable from 4-6 feet):
- Title: 72pt+ (85-120pt recommended)
- Section headers: 48-72pt
- Body text: 24-36pt (30pt+ recommended)
- Captions/small text: 18-24pt
- References: 16-20pt minimum

**Testing Readability**:
- Print at 25% scale
- Read from 2-3 feet distance
- If legible, full-scale poster will be readable from 8-12 feet

**Font commands are class-dependent.** `\Large`, `\Huge`, and related commands
change with the document class and poster scale; there is no universal point-size
conversion table. `\VeryHuge` is provided by beamerposter, not ordinary LaTeX.
For explicit control, use `\fontsize{30}{36}\selectfont` in the appropriate scope
and verify the rendered PDF at final size.

### Text Formatting Best Practices

**Use**:
- ✅ **Bold** for emphasis and headers
- ✅ Short paragraphs (3-5 lines maximum)
- ✅ Bullet points for lists
- ✅ Adequate line spacing (1.2-1.5)
- ✅ High contrast (dark text on light background)

**Avoid**:
- ❌ Italics from distance (hard to read)
- ❌ ALL CAPS FOR LONG TEXT (SLOW TO READ)
- ❌ Underlines (old-fashioned, interferes with descenders)
- ❌ Long paragraphs (> 6 lines)
- ❌ Light text on light backgrounds

**Line Spacing**:
```latex
% Increase line spacing for readability
\usepackage{setspace}
\setstretch{1.3}  % 1.3x normal spacing

% Or in specific blocks
\begin{spacing}{1.5}
  Your text here with extra spacing
\end{spacing}
```

## Color Theory for Posters

### Color Psychology and Meaning

Colors convey meaning and affect viewer perception:

| Color | Associations | Use Cases |
|-------|--------------|-----------|
| **Blue** | Trust, professionalism, science | Academic, medical, technology |
| **Green** | Nature, health, growth | Environmental, biology, health |
| **Red** | Energy, urgency, passion | Attention, warnings, bold statements |
| **Orange** | Creativity, enthusiasm | Innovative research, friendly approach |
| **Purple** | Wisdom, creativity, luxury | Humanities, arts, premium research |
| **Gray** | Neutral, professional, modern | Technology, minimal designs |
| **Yellow** | Optimism, attention, caution | Highlights, energy, caution areas |

### Color Scheme Types

**1. Monochromatic**: Variations of single hue
- **Pros**: Harmonious, professional, easy to execute
- **Cons**: Can be boring, less visual interest
- **Use**: Conservative conferences, institutional branding

```latex
% Monochromatic blue scheme
\definecolor{darkblue}{RGB}{0,51,102}
\definecolor{medblue}{RGB}{51,102,153}
\definecolor{lightblue}{RGB}{204,229,255}
```

**2. Analogous**: Adjacent colors on color wheel
- **Pros**: Harmonious, visually comfortable
- **Cons**: Low contrast, may lack excitement
- **Use**: Nature/biology topics, smooth gradients

```latex
% Analogous blue-green scheme
\definecolor{blue}{RGB}{0,102,204}
\definecolor{teal}{RGB}{0,153,153}
\definecolor{green}{RGB}{51,153,102}
```

**3. Complementary**: Opposite colors on wheel
- **Pros**: High contrast, vibrant, energetic
- **Cons**: Can be overwhelming if intense
- **Use**: Drawing attention, modern designs

```latex
% Complementary blue-orange scheme
\definecolor{primary}{RGB}{0,71,171}     % Blue
\definecolor{accent}{RGB}{255,127,0}     % Orange
```

**4. Triadic**: Three evenly spaced colors
- **Pros**: Balanced, vibrant, visually rich
- **Cons**: Can appear busy if not balanced
- **Use**: Multi-topic posters, creative fields

```latex
% Triadic scheme
\definecolor{blue}{RGB}{0,102,204}
\definecolor{red}{RGB}{204,0,51}
\definecolor{yellow}{RGB}{255,204,0}
```

**5. Split-Complementary**: Base + two adjacent to complement
- **Pros**: High contrast but less tense than complementary
- **Cons**: Complex to balance
- **Use**: Sophisticated designs, experienced designers

### High-Contrast Combinations

Ensure readability with sufficient contrast:

**Excellent Contrast (Use these)**:
- Dark blue on white
- Black on white
- White on dark blue/green/purple
- Dark gray on light yellow
- Black on light cyan

**Poor Contrast (Avoid)**:
- ❌ Red on green (color-blind issue)
- ❌ Yellow on white
- ❌ Light gray on white
- ❌ Blue on black (hard to read)
- ❌ Any pure colors on each other

**Conservative Contrast Targets**:
- Aim for at least 4.5:1 for text, with 7:1 where practical
- WCAG AA permits 3:1 for large text; print conditions also need evaluation
- Test at: https://webaim.org/resources/contrastchecker/

**LaTeX Color Contrast**:
```latex
% High contrast header
\setbeamercolor{block title}{bg=black, fg=white}

% Medium contrast body
\setbeamercolor{block body}{bg=gray!10, fg=black}

% Check contrast manually or use online tools
```

### Color-Blind Friendly Palettes

Color-vision differences vary across people and populations; test distinctions with redundant encoding.

**Safe Color Combinations**:
- Blue + Orange (most universally distinguishable)
- Blue + Yellow
- Blue + Red
- Purple + Green (use with caution)

**Avoid**:
- ❌ Red + Green (indistinguishable to most common color blindness)
- ❌ Green + Brown
- ❌ Blue + Purple (can be problematic)
- ❌ Light green + Yellow

**Recommended Palettes**:

**Okabe-Ito Palette** (use redundant shapes/labels as well):
```latex
\definecolor{okorange}{RGB}{230,159,0}
\definecolor{okskyblue}{RGB}{86,180,233}
\definecolor{okgreen}{RGB}{0,158,115}
\definecolor{okyellow}{RGB}{240,228,66}
\definecolor{okblue}{RGB}{0,114,178}
\definecolor{okvermillion}{RGB}{213,94,0}
\definecolor{okpurple}{RGB}{204,121,167}
```

**Paul Tol's Bright Palette**:
```latex
\definecolor{tolblue}{RGB}{68,119,170}
\definecolor{tolred}{RGB}{204,102,119}
\definecolor{tolgreen}{RGB}{34,136,51}
\definecolor{tolyellow}{RGB}{238,221,136}
\definecolor{tolcyan}{RGB}{102,204,238}
```

### Institutional Branding

Obtain current colors and logo assets from the institution's official brand guide.
Do not infer official identity from an example palette or regenerate a logo with AI.
Use xcolor RGB/HTML/CMYK values as specified by that guide and the printer.

## Accessibility Considerations

### Universal Design Principles

Design posters usable by the widest range of people:

**1. Visual Accessibility**:
- High contrast text (minimum 4.5:1 ratio)
- Large font sizes (24pt+ body text)
- Color-blind safe palettes
- Clear visual hierarchy
- Avoid relying solely on color to convey information

**2. Cognitive Accessibility**:
- Clear, simple language
- Logical organization
- Consistent layout
- Visual cues for navigation (arrows, numbers)
- Avoid clutter and information overload

**3. Physical Accessibility**:
- Position critical content at wheelchair-accessible height (3-5 feet)
- Include QR codes to digital versions
- Provide printed handouts for detail viewing
- Consider lighting and reflection in poster material choice

### Alternative Text and Descriptions

A visible caption is useful but does not create a tagged PDF or figure alternative
text. [CTAN currently marks beamerposter tagging unsupported](https://ctan.org/pkg/beamerposter).
Do not claim accessible PDF conformance from successful compilation or a comment
beside `\includegraphics`. Inspect reading order/tags using appropriate validators;
provide a separate accessible text/HTML summary when the chosen class cannot meet
the accessibility requirement.

### Multi-Modal Information

Don't rely on single sensory channel:

**Use Redundant Encoding**:
- Color + Shape (not just color for categories)
- Color + Pattern (hatching, stippling)
- Color + Label (text labels on graph elements)
- Text + Icons (visual + verbal)

**Example**:
```latex
% Good: Color + shape + label
\begin{tikzpicture}
  \draw[fill=blue, circle] (0,0) circle (0.3) node[right] {Male: 45\%};
  \draw[fill=red, rectangle] (0,-1) rectangle (0.6,-0.4) node[right] {Female: 55\%};
\end{tikzpicture}
```

## Layout Composition

### Rule of Thirds

Divide poster into 3×3 grid; place key elements at intersections:

```
+-----+-----+-----+
|  ×  |     |  ×  |  ← Top third (title, logos)
+-----+-----+-----+
|     |  ×  |     |  ← Middle third (main content)
+-----+-----+-----+
|  ×  |     |  ×  |  ← Bottom third (conclusions)
+-----+-----+-----+
  ↑           ↑
Left        Right
```

**Power Points** (intersections):
- Top-left: Primary section start
- Top-right: Logos, QR codes
- Center: Key figure or main result
- Bottom-right: Conclusions, contact

### Balance and Symmetry

**Symmetric Layouts**:
- Formal, traditional, stable
- Easy to design
- Can appear static or boring
- Good for conservative audiences

**Asymmetric Layouts**:
- Dynamic, modern, interesting
- Harder to execute well
- More visually engaging
- Good for creative fields

**Visual Weight Balance**:
- Large elements = heavy weight
- Dark colors = heavy weight
- Dense text = heavy weight
- Distribute weight evenly across poster

### Proximity and Grouping

**Gestalt Principles**:

**Proximity**: Items close together are perceived as related
```
[Introduction]  [Methods]

[Results]       [Discussion]
```

**Similarity**: Similar items are perceived as grouped
- Use consistent colors for related sections
- Same border styles for similar content types

**Continuity**: Eyes follow lines and paths
- Use arrows to guide through methods
- Align elements to create invisible lines

**Closure**: Mind completes incomplete shapes
- Use partial borders to group without boxing in

## Visual Elements

### Icons and Graphics

Strategic use of icons enhances comprehension:

**Benefits**:
- Universal language (crosses linguistic barriers)
- Faster processing than text
- Adds visual interest
- Clarifies concepts

**Best Practices**:
- Use consistent style (all line, all filled, all flat)
- Appropriate size (1-3cm typical)
- Label ambiguous icons
- Source: Font Awesome, Noun Project, academic icon sets

**LaTeX Implementation**:
```latex
% Font Awesome icons
\usepackage{fontawesome5}
\faFlask{} Methods \quad \faChartBar{} Results

% Custom icons with TikZ
\begin{tikzpicture}
  \node[circle, draw, thick, minimum size=1cm] {\Huge \faAtom};
\end{tikzpicture}
```

### Borders and Dividers

**Use Borders To**:
- Define sections
- Group related content
- Add visual interest
- Match institutional branding

**Border Styles**:
- Solid lines: Traditional, formal
- Dashed lines: Informal, secondary info
- Rounded corners: Friendly, modern
- Drop shadows: Depth, modern (use sparingly)

**Guidelines**:
- Keep consistent width (2-5pt typical)
- Use sparingly (not every element needs a border)
- Match border color to content or theme
- Ensure sufficient padding inside borders

```latex
% tikzposter borders
\usecolorstyle{Denmark}
\tikzposterlatexaffectionproofoff  % Remove bottom-right logo

% Custom border style
\defineblockstyle{CustomBlock}{
  titlewidthscale=1, bodywidthscale=1, titleleft,
  titleoffsetx=0pt, titleoffsety=0pt, bodyoffsetx=0pt, bodyoffsety=0pt,
  bodyverticalshift=0pt, roundedcorners=10, linewidth=2pt,
  titleinnersep=8mm, bodyinnersep=8mm
}{
  \draw[draw=blocktitlebgcolor, fill=blockbodybgcolor, 
        rounded corners=\blockroundedcorners, line width=\blocklinewidth]
       (blockbody.south west) rectangle (blocktitle.north east);
}
```

### Background and Texture

**Background Options**:

**Plain (Recommended)**:
- White or very light color
- Maximum readability
- Professional
- Print-friendly

**Gradient**:
- Subtle gradients acceptable
- Top-to-bottom or radial
- Avoid strong contrasts that interfere with text

**Textured**:
- Very subtle textures only
- Watermarks of logos/molecules (5-10% opacity)
- Avoid patterns that create visual noise

**Avoid**:
- ❌ Busy backgrounds
- ❌ Images behind text
- ❌ High contrast backgrounds
- ❌ Repeating patterns that cause visual artifacts

```latex
% Gradient background in tikzposter
\documentclass{tikzposter}
\definecolorstyle{GradientStyle}{
  % ...color definitions...
}{
  \colorlet{backgroundcolor}{white!90!blue}
  \colorlet{framecolor}{white!70!blue}
}

% Watermark
\usepackage{tikz}
\usepackage{eso-pic}
\AddToShipoutPictureBG{%
  \begin{tikzpicture}[remember picture,overlay]
    \node[opacity=0.05] at (current page.center)
      {\includegraphics[width=0.5\paperwidth]{university-seal.pdf}};
  \end{tikzpicture}%
}
```

## Common Design Mistakes

### Critical Errors

**1. Too Much Text** (Most common mistake)
- ❌ More than 1000 words
- ❌ Long paragraphs (>5 lines)
- ❌ Small font sizes to fit more content
- ✅ Solution: Cut ruthlessly, use bullet points, focus on key messages

**2. Poor Contrast**
- ❌ Light text on light background
- ❌ Colored text on colored background
- ✅ Solution: Dark on light or light on dark, test contrast ratio

**3. Font Size Too Small**
- ❌ Body text under 24pt
- ❌ Trying to fit full paper content
- ✅ Solution: 30pt+ body text, prioritize key findings

**4. Cluttered Layout**
- ❌ No white space
- ❌ Elements touching edges
- ❌ Random placement
- ✅ Solution: Generous margins, grid alignment, intentional white space

**5. Inconsistent Styling**
- ❌ Multiple font families
- ❌ Varying header styles
- ❌ Misaligned elements
- ✅ Solution: Define style guide, use templates, align to grid

### Moderate Issues

**6. Poor Figure Quality**
- ❌ Pixelated images (<300 DPI)
- ❌ Tiny axis labels
- ❌ Unreadable legends
- ✅ Solution: Vector graphics (PDF (convert SVG first)), large labels, clear legends

**7. Color Overload**
- ❌ Too many colors (>5 distinct hues)
- ❌ Neon or overly saturated colors
- ✅ Solution: Limit to 2-3 main colors, use tints/shades for variation

**8. Ignoring Visual Hierarchy**
- ❌ All text same size
- ❌ No clear entry point
- ✅ Solution: Vary sizes significantly, clear title, visual flow

**9. Information Overload**
- ❌ Trying to show everything
- ❌ Too many figures
- ✅ Solution: Show 3-5 key results, link to full paper via QR code

**10. Poor Typography**
- ❌ Justified text (uneven spacing)
- ❌ All caps body text
- ❌ Mixing serif and sans-serif randomly
- ✅ Solution: Left-align body, sentence case, consistent fonts

## Design Checklist

### Before Printing

- [ ] Title visible and readable from 20+ feet
- [ ] Body text minimum 24pt, ideally 30pt+
- [ ] High contrast (4.5:1 minimum) throughout
- [ ] Color-blind friendly palette
- [ ] Less than 800 words total
- [ ] White space around all elements
- [ ] Consistent alignment and spacing
- [ ] All figures high resolution (300+ DPI)
- [ ] Figure labels readable (18pt+ minimum)
- [ ] No orphaned text or awkward breaks
- [ ] Contact information included
- [ ] QR codes tested and functional
- [ ] Consistent font usage (2-3 families max)
- [ ] All acronyms defined
- [ ] Proper institutional branding/logos
- [ ] Print test at 25% scale for readability check

### Content Review

- [ ] Clear narrative arc (problem → approach → findings → impact)
- [ ] 1-3 main messages clearly communicated
- [ ] Methods concise but reproducible
- [ ] Results visually presented (not just text)
- [ ] Conclusions actionable and clear
- [ ] References cited appropriately
- [ ] No typos or grammatical errors
- [ ] Figures have descriptive captions
- [ ] Data visualizations are clear and honest
- [ ] Statistical significance properly indicated

## Validate design with readers

Treat word budgets, column counts, and viewing distances as starting assumptions.
Test the actual poster with representative readers: can they identify the question,
main result, uncertainty, and limitations? Do not attach numerical claims about
processing speed, recall, comprehension, or engagement without primary evidence.

For digital contrast targets, [WCAG 2.2 SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
sets 4.5:1 for ordinary text and 3:1 for large text. These web criteria inform the
palette; a printed proof is still required for lighting, paper, and color shifts.
Meeting contrast alone does not establish WCAG or PDF accessibility conformance.

## Resources and Tools

### Color Tools
- **Coolors.co**: Generate color palettes
- **Adobe Color**: Color wheel and accessibility checker
- **ColorBrewer**: Scientific visualization palettes
- **WebAIM Contrast Checker**: Test contrast ratios

### Design Resources
- **Canva**: Poster mockups and inspiration
- **Figma**: Design prototypes before LaTeX
- **Noun Project**: Icons and graphics
- **Font Awesome**: Icon fonts for LaTeX

### Testing Tools
- **Coblis**: Color blindness simulator
- **Vischeck**: Another color blindness checker
- **Accessibility Checker**: WCAG compliance

### LaTeX Packages
- `xcolor`: Extended color support
- `tcolorbox`: Colored boxes and frames
- `fontawesome5`: Icon fonts
- `qrcode`: QR code generation
- `tikz`: Custom graphics

## Conclusion

Effective poster design requires balancing aesthetics, readability, and scientific content. Follow these core principles:

1. **Less is more**: Prioritize key messages over comprehensive detail
2. **Size matters**: Make text large enough to read from distance
3. **Contrast is critical**: Ensure all text is highly readable
4. **Accessibility first**: Design for diverse audiences
5. **Visual hierarchy**: Guide viewers through content logically
6. **Test early**: Print at reduced scale and gather feedback

Remember: A poster is an advertisement for your research and a conversation starter—not a substitute for reading the full paper.


````

<a id="resource-acf0750aa77940ba"></a>

### `references/poster_layout_design.md`

<!-- embedded-resource: {"path":"references/poster_layout_design.md","encoding":"utf-8","bytes":22863,"sha256":"c7ef85b5620ea58cdf985bca99313a41a2cb762437209dad6333e0dd15fe018e"} -->
````markdown
# Poster Layout and Design Guide

Reviewed 2026-09-30. Design numbers are starting points, not measured guarantees.
Code fragments are illustrative; use the bundled tested templates as the executable
starting point. Replace example names, statistics, citations, URLs, and assets with
verified project content.

## Overview

Effective poster layout organizes content for maximum impact and comprehension. This guide covers grid systems, spatial organization, visual flow, and layout patterns for research posters.

## Grid Systems and Column Layouts

### Common Grid Patterns

#### 1. Two-Column Layout

**Characteristics**:
- Simple, traditional structure
- Easy to design and execute
- Clear narrative flow
- Good for text-heavy content
- Best for A1 size or smaller

**Content Organization**:
```
+-------------------------+
|       Title/Header      |
+-------------------------+
| Column 1  | Column 2    |
|           |             |
| Intro     | Results     |
|           |             |
| Methods   | Discussion  |
|           |             |
|           | Conclusions |
+-------------------------+
|    References/Contact   |
+-------------------------+
```

**LaTeX Implementation (beamerposter)**:
```latex
\begin{columns}[t]
  \begin{column}{.48\linewidth}
    \begin{block}{Introduction}
      % Content
    \end{block}
    \begin{block}{Methods}
      % Content
    \end{block}
  \end{column}
  
  \begin{column}{.48\linewidth}
    \begin{block}{Results}
      % Content
    \end{block}
    \begin{block}{Conclusions}
      % Content
    \end{block}
  \end{column}
\end{columns}
```

**Best For**:
- Small posters (A1, A2)
- Narrative-heavy content
- Simple comparisons (before/after, control/treatment)
- Linear storytelling

**Limitations**:
- Limited space for multiple results
- Can appear basic or dated
- Less visual variety

#### 2. Three-Column Layout (Most Popular)

**Characteristics**:
- Balanced, professional appearance
- Optimal for A0 posters
- Versatile content distribution
- Natural visual rhythm
- Industry standard

**Content Organization**:
```
+--------------------------------+
|          Title/Header          |
+--------------------------------+
| Column 1  | Column 2 | Column 3|
|           |          |         |
| Intro     | Results  | Results |
|           | (Fig 1)  | (Fig 2) |
| Methods   |          |         |
|           | Results  | Discuss |
| Methods   | (Fig 3)  |         |
| (cont.)   |          | Concl.  |
+--------------------------------+
|     Acknowledgments/Refs       |
+--------------------------------+
```

**LaTeX Implementation (tikzposter)**:
```latex
\begin{columns}
  \column{0.33}
  \block{Introduction}{...}
  \block{Methods}{...}
  
  \column{0.33}
  \block{Results Part 1}{...}
  \block{Results Part 2}{...}
  
  \column{0.33}
  \block{Results Part 3}{...}
  \block{Discussion}{...}
  \block{Conclusions}{...}
\end{columns}
```

**Best For**:
- Standard A0 conference posters
- Multiple results/figures (4-6)
- Balanced content distribution
- Professional academic presentations

**Strengths**:
- Visual balance and symmetry
- Adequate space for text and figures
- Clear section delineation
- Easy to scan left-to-right

#### 3. Four-Column Layout

**Characteristics**:
- Information-dense
- Modern, structured appearance
- Best for large posters (>A0)
- Requires careful design
- More complex to balance

**Content Organization**:
```
+----------------------------------------+
|             Title/Header               |
+----------------------------------------+
| Col 1  | Col 2  | Col 3    | Col 4    |
|        |        |          |          |
| Intro  | Method | Results  | Results  |
|        | (Flow) | (Fig 1)  | (Fig 3)  |
| Motiv. |        |          |          |
|        | Method | Results  | Discuss. |
| Hypoth.| (Stats)| (Fig 2)  |          |
|        |        |          | Concl.   |
+----------------------------------------+
|          References/Contact            |
+----------------------------------------+
```

**LaTeX Implementation (baposter)**:
```latex
\begin{poster}{columns=4, colspacing=1em, ...}
  
  \headerbox{Intro}{name=intro, column=0, row=0}{...}
  \headerbox{Methods}{name=methods, column=1, row=0}{...}
  \headerbox{Results 1}{name=res1, column=2, row=0}{...}
  \headerbox{Results 2}{name=res2, column=3, row=0}{...}
  
  % Continue with below=... for stacking
  
\end{poster}
```

**Best For**:
- Large format posters (48×72")
- Data-heavy presentations
- Comparison studies (multiple conditions)
- Engineering/technical posters

**Challenges**:
- Can appear crowded
- Requires more white space management
- Harder to achieve visual balance
- Risk of overwhelming viewers

#### 4. Asymmetric Layouts

**Characteristics**:
- Dynamic, modern appearance
- Flexible content arrangement
- Emphasizes hierarchy
- Requires design expertise
- Best for creative fields

**Example Pattern**:
```
+--------------------------------+
|          Title/Header          |
+--------------------------------+
| Wide Column  | Narrow Column   |
| (66%)        | (33%)           |
|              |                 |
| Intro +      | Key             |
| Methods      | Figure          |
| (narrative)  | (emphasized)    |
|              |                 |
+--------------------------------+
| Results (spanning full width)  |
+--------------------------------+
| Discussion   | Conclusions     |
| (50%)        | (50%)           |
+--------------------------------+
```

**LaTeX Implementation (tikzposter)**:
```latex
\begin{columns}
  \column{0.65}
  \block{Introduction and Methods}{
    % Combined narrative section
  }
  
  \column{0.35}
  \block{}{
    % Key figure with minimal text
    \includegraphics[width=\linewidth]{key-figure.pdf}
  }
\end{columns}

\block{Results}{
  % Full-width results section
}
```

**Best For**:
- Design-oriented conferences
- Single key finding with supporting content
- Modern, non-traditional fields
- Experienced poster designers

### Grid Alignment Principles

**Baseline Grid**:
- Establish invisible horizontal lines
- Align all text blocks to grid
- Typical spacing: 5mm or 10mm increments
- Creates visual rhythm and professionalism

**Column Grid**:
- Divide width into equal units (12, 16, or 24 units common)
- Elements span multiple units
- Allows flexible but structured layouts

**Example 12-Column Grid**:
```
| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |10 |11 |12 |
|-------|-------|-------|-------|-------|-------|
| Block spanning 6 units| Block spanning 6 units|
|               Block spanning 12 units          |
| 4 units  | 8 units (emphasized)               |
```

**LaTeX Grid Helper**:
```latex
% Debug grid overlay (remove for final version)
\usepackage{tikz}
\usepackage{eso-pic}
\AddToShipoutPictureBG{
  \begin{tikzpicture}[remember picture, overlay]
    \draw[help lines, step=5cm, very thin, gray!30] 
      (current page.south west) grid (current page.north east);
  \end{tikzpicture}
}
```

## Visual Flow and Reading Patterns

### Z-Pattern (Landscape Posters)

A Z-shaped reading path is one possible layout convention; verify it with readers:

```
START → → → → → → → → → → → → → → TOP RIGHT
  ↓                                    ↓
  ↓                                    ↓
MIDDLE LEFT → → → → → → → → → MIDDLE RIGHT
  ↓                                    ↓
  ↓                                    ↓
BOTTOM LEFT → → → → → → → → → → → → END
```

**Design Strategy**:
1. **Top-left**: Title and introduction (entry point)
2. **Top-right**: Institution logo, QR code
3. **Center**: Key result or main figure
4. **Bottom-right**: Conclusions and contact (exit point)

**Content Placement**:
- Critical information at corners and center
- Support information along diagonal paths
- Use arrows or visual cues to reinforce flow

### F-Pattern (Portrait Posters)

An F-shaped scan path can be a useful planning heuristic, not a universal viewer behavior:

```
TITLE → → → → → → → → → → → →
  ↓
INTRO → → → →
  ↓
METHODS
  ↓
RESULTS → → →
  ↓
RESULTS (cont.)
  ↓
DISCUSSION
  ↓
CONCLUSIONS → → → → → → → → →
```

**Design Strategy**:
1. Place engaging content at top-left
2. Use section headers to create horizontal scan points
3. Most important figures in upper-middle area
4. Conclusions visible without scrolling (if digital) or from distance

### Gutenberg Diagram

Classic newspaper layout principle:

```
+------------------+------------------+
| PRIMARY AREA     | STRONG FALLOW    |
| (most attention) | (moderate attn)  |
|   ↓              |        ↓         |
+------------------+------------------+
| WEAK FALLOW      | TERMINAL AREA    |
| (least attention)| (final resting)  |
|                  |        ↑         |
+------------------+------------------+
```

**Optimization**:
- **Primary Area** (top-left): Introduction, problem statement
- **Strong Fallow** (top-right): Supporting figure, logo
- **Weak Fallow** (bottom-left): Methods details, references
- **Terminal Area** (bottom-right): Conclusions, take-home message

### Directional Cues

Guide viewers explicitly through content:

**Numerical Ordering**:
```latex
\block{1. Introduction}{...}
\block{2. Methods}{...}
\block{3. Results}{...}
\block{4. Conclusions}{...}
```

**Arrows and Lines**:
```latex
% Preamble: \usetikzlibrary{positioning}
\begin{tikzpicture}[block/.style={draw,rounded corners,align=center}]
  \node[block] (intro) {Introduction};
  \node[block, right=of intro] (methods) {Methods};
  \node[block, right=of methods] (results) {Results};
  \draw[->, thick, blue] (intro) -- (methods);
  \draw[->, thick, blue] (methods) -- (results);
\end{tikzpicture}
```

**Color Progression**:
- Light to dark shades indicating progression
- Cool to warm colors showing importance increase
- Consistent color for related sections

## Spatial Organization Strategies

### Header/Title Area

**Typical Size**: 10-15% of total poster height

**Essential Elements**:
- **Title**: Concise, descriptive (10-15 words max)
- **Authors**: Full names, presenting author emphasized
- **Affiliations**: Institutions, departments
- **Logos**: University, funding agencies (2-4 max)
- **Conference info** (optional): Name, date, location

**Layout Options**:

**Centered**:
```
+----------------------------------------+
|  [Logo]    POSTER TITLE HERE    [Logo]|
|         Authors and Affiliations       |
|           email@university.edu         |
+----------------------------------------+
```

**Left-aligned**:
```
+----------------------------------------+
| POSTER TITLE HERE            [Logo]   |
| Authors and Affiliations     [Logo]   |
+----------------------------------------+
```

**Split**:
```
+----------------------------------------+
| [Logo]           | Authors & Affil.    |
| POSTER TITLE     | email@edu          |
|                  | [QR Code]          |
+----------------------------------------+
```

**LaTeX Header (beamerposter)**:
```latex
\begin{columns}[T]
  \begin{column}{.15\linewidth}
    \includegraphics[width=\linewidth]{logo1.pdf}
  \end{column}
  
  \begin{column}{.7\linewidth}
    \centering
    {\VeryHuge\textbf{Your Research Title Here}}\\[0.5cm]
    {\Large Author One\textsuperscript{1}, Author Two\textsuperscript{2}}\\[0.3cm]
    {\normalsize \textsuperscript{1}University A, \textsuperscript{2}University B}
  \end{column}
  
  \begin{column}{.15\linewidth}
    \includegraphics[width=\linewidth]{logo2.pdf}
  \end{column}
\end{columns}
```

### Main Content Area

**Typical Size**: 70-80% of total poster

**Organization Principles**:

**1. Top-to-Bottom Flow**:
```
Introduction/Background
        ↓
Methods/Approach
        ↓
Results (Multiple panels)
        ↓
Discussion/Conclusions
```

**2. Left-to-Right, Top-to-Bottom**:
```
[Intro] [Results 1] [Results 3]
[Methods] [Results 2] [Discussion]
```

**3. Centralized Main Figure**:
```
[Intro]  [Main Figure]  [Discussion]
[Methods]   (center)    [Conclusions]
```

**Section Sizing**:
- Introduction: 10-15% of content area
- Methods: 15-20%
- Results: 40-50% (largest section)
- Discussion/Conclusions: 15-20%

### Footer Area

**Typical Size**: 5-10% of total poster height

**Common Elements**:
- References (abbreviated, 5-10 key citations)
- Acknowledgments (funding, collaborators)
- Contact information
- QR codes (paper, code, data)
- Social media handles (optional)
- Conference hashtags

**Layout**:
```
+----------------------------------------+
| References: 1. Author (2023) ... |  📱  |
| Acknowledgments: Funded by ...   | QR   |
| Contact: name@email.edu          | Code |
+----------------------------------------+
```

**LaTeX Footer**:
```latex
\begin{block}{}
  \footnotesize
  \begin{columns}[T]
    \begin{column}{0.7\linewidth}
      \textbf{References}
      \begin{enumerate}
        \item Author A et al. (2023). Journal. doi:...
        \item Author B et al. (2024). Conference.
      \end{enumerate}
      
      \textbf{Acknowledgments}
      This work was supported by Grant XYZ.
      
      \textbf{Contact}: firstname.lastname@university.edu
    \end{column}
    
    \begin{column}{0.25\linewidth}
      \centering
      \qrcode[height=3cm]{https://doi.org/10.1234/paper}\\
      \tiny Scan for full paper
    \end{column}
  \end{columns}
\end{block}
```

## White Space Management

### Margins and Padding

**Outer Margins**:
- Minimum: 2-3cm (0.75-1 inch)
- Recommended: 3-5cm (1-2 inches)
- Prevents edge trimming issues in printing
- Provides visual breathing room

**Inner Spacing**:
- Between columns: 1-2cm
- Between blocks: 1-2cm
- Inside blocks (padding): 0.5-1.5cm
- Around figures: 0.5-1cm

**LaTeX Margin Control**:
```latex
% beamerposter
\usepackage[size=a0, scale=1.4]{beamerposter}
\setbeamersize{text margin left=3cm, text margin right=3cm}

% tikzposter
\documentclass[..., margin=30mm, innermargin=15mm]{tikzposter}

% baposter
\begin{poster}{
  colspacing=1.5em,  % Horizontal spacing
  ...
}
```

### Active White Space vs. Passive White Space

**Active White Space**: Intentionally placed for specific purpose
- Around key figures (draws attention)
- Between major sections (creates clear separation)
- Above/below titles (emphasizes hierarchy)

**Passive White Space**: Natural result of layout
- Margins and borders
- Line spacing
- Gaps between elements

**Balance**: Aim for 30-40% white space overall

### Visual Breathing Room

**Avoid**:
- ❌ Elements touching edges
- ❌ Text blocks directly adjacent
- ❌ Figures without surrounding space
- ❌ Cramped, claustrophobic feel

**Implement**:
- ✅ Clear separation between sections
- ✅ Space around focal points
- ✅ Generous padding inside boxes
- ✅ Balanced distribution of content

## Block and Box Design

### Block Types and Functions

**Title Block**: Poster header
- Full width, top position
- High visual weight
- Contains identifying information

**Content Blocks**: Main sections
- Column-based or free-floating
- Hierarchical sizing (larger = more important)
- Clear headers and structure

**Callout Blocks**: Emphasized information
- Key findings or quotes
- Different color or style
- Visually distinct

**Reference Blocks**: Supporting info
- Footer position
- Smaller, less prominent
- Informational, not critical

### Block Styling Options

**Border Styles**:
```latex
% Rounded corners (friendly, modern)
\begin{block}{Title}
  % beamerposter with rounded
  \setbeamertemplate{block begin}[rounded]
  
% Sharp corners (formal, traditional)
  \setbeamertemplate{block begin}[default]

% No border (minimal, clean)
  \setbeamercolor{block title}{bg=white, fg=black}
  \setbeamercolor{block body}{bg=white, fg=black}
```

**Shadow and Depth**:
```latex
% For individual TikZ nodes, load \usetikzlibrary{shadows} and set
% drop shadow on that node. tikzposter blocks require a custom block style;
% appending a TikZ style named "block" does not restyle tikzposter blocks.

% tcolorbox drop shadow
\usepackage[most]{tcolorbox}
\begin{tcolorbox}[enhanced, drop shadow]
  Content with shadow
\end{tcolorbox}
```

**Background Shading**:
- **Solid**: Clean, professional
- **Gradient**: Modern, dynamic
- **Transparent**: Layered, sophisticated

### Relationship and Grouping

**Visual Grouping Techniques**:

**1. Proximity**: Place related items close
```
[Intro Text]
[Related Figure]
    ↓ grouped
[Methods Text]
[Methods Diagram]
```

**2. Color Coding**: Use color to show relationships
- All "Methods" blocks in blue
- All "Results" blocks in green
- Conclusions in orange

**3. Borders**: Enclose related elements
```latex
\begin{tcolorbox}[title=Experimental Pipeline]
  \begin{enumerate}
    \item Sample preparation
    \item Data collection
    \item Analysis
  \end{enumerate}
\end{tcolorbox}
```

**4. Alignment**: Aligned elements appear related
```
[Block A Left-aligned]
[Block B Left-aligned]
    vs.
[Block C Centered]
```

## Responsive and Adaptive Layouts

### Designing for Different Poster Sizes

**Scaling Strategy**:
- Design for target size (e.g., A0)
- Test at other common sizes (A1, 36×48")
- Use relative sizing (percentages, not absolute)

**Font Scaling**:
```latex
% Scale fonts proportionally
\usepackage[size=a0, scale=1.4]{beamerposter}  % A0 at 140%
\usepackage[size=a1, scale=1.0]{beamerposter}  % A1 at 100%

% Or define sizes relatively
\newcommand{\titlesize}{\fontsize{96}{110}\selectfont}
\newcommand{\headersize}{\fontsize{60}{72}\selectfont}
```

**Content Adaptation**:
- **A0 (full)**: All content, 5-6 figures
- **A1 (reduced)**: Condense to 3-4 main figures
- **A2 (compact)**: Key finding only, 1-2 figures

### Portrait vs. Landscape Orientation

**Portrait (Vertical)**:
- **Pros**: Traditional, more common stands, natural reading flow
- **Cons**: Less width for figures, can feel cramped
- **Best for**: Text-heavy posters, multi-section flow, conferences

**Landscape (Horizontal)**:
- **Pros**: Wide figures, natural for timelines, modern feel
- **Cons**: Harder to read from distance, less common
- **Best for**: Timelines, wide data visualizations, non-traditional venues

**LaTeX Orientation**:
```latex
% Portrait
\usepackage[size=a0, orientation=portrait]{beamerposter}
\documentclass[..., portrait]{tikzposter}

% Landscape
\usepackage[size=a0, orientation=landscape]{beamerposter}
\documentclass[..., landscape]{tikzposter}
```

## Layout Patterns by Research Type

### Experimental Research

**Typical Flow**:
```
[Title and Authors]
+---------------------------+
| Background | Methods      |
| Problem    | (Diagram)    |
+---------------------------+
| Results (Figure 1)        |
| Results (Figure 2)        |
+---------------------------+
| Discussion | Conclusions  |
| Limitations| Future Work  |
+---------------------------+
[References and Contact]
```

**Emphasis**: Visual results, clear methodology

### Computational/Modeling

**Typical Flow**:
```
[Title and Authors]
+---------------------------+
| Motivation | Algorithm    |
|            | (Flowchart)  |
+---------------------------+
| Implementation Details    |
+---------------------------+
| Results    | Results      |
| (Benchmark)| (Comparison) |
+---------------------------+
| Conclusions| Code QR      |
+---------------------------+
[GitHub, Docker, Documentation]
```

**Emphasis**: Algorithm clarity, reproducibility

### Clinical/Medical

**Typical Flow**:
```
[Title and Authors]
+---------------------------+
| Background | Methods      |
| Clinical   | - Design     |
| Need       | - Population |
|            | - Outcomes   |
+---------------------------+
| Results               |    |
| (Primary Outcome)     | Key|
|                       | Fig|
+---------------------------+
| Discussion | Clinical     |
|            | Implications |
+---------------------------+
[Trial Registration, Ethics, Funding]
```

**Emphasis**: Patient outcomes, clinical relevance

### Review/Meta-Analysis

**Typical Flow**:
```
[Title and Authors]
+---------------------------+
| Research  | Search        |
| Question  | Strategy      |
|           | (PRISMA Flow) |
+---------------------------+
| Included Studies Overview |
+---------------------------+
| Findings  | Findings      |
| (Theme 1) | (Theme 2)     |
+---------------------------+
| Synthesis | Gaps &        |
|           | Future Needs  |
+---------------------------+
[Systematic Review Registration]
```

**Emphasis**: Comprehensive coverage, synthesis

## Layout Testing and Iteration

### Design Iteration Process

**1. Sketch Phase**:
- Hand-draw rough layout
- Experiment with different arrangements
- Mark primary, secondary, tertiary content

**2. Digital Mockup**:
- Create low-fidelity version in LaTeX
- Use placeholder text/figures
- Test different grid systems

**3. Content Integration**:
- Replace placeholders with actual content
- Adjust spacing and sizing
- Refine visual hierarchy

**4. Refinement**:
- Fine-tune alignment
- Balance visual weight
- Optimize white space

**5. Testing**:
- Print at reduced scale (25%)
- View from distance
- Get colleague feedback

### Feedback Checklist

**Visual Balance**:
- [ ] No single area feels too heavy or too light
- [ ] Color distributed evenly across poster
- [ ] Text and figures balanced
- [ ] White space well-distributed

**Hierarchy and Flow**:
- [ ] Clear entry point (title visible)
- [ ] Logical reading path
- [ ] Section relationships clear
- [ ] Conclusions easy to find

**Technical Execution**:
- [ ] Consistent alignment
- [ ] Uniform spacing
- [ ] Professional appearance
- [ ] No awkward breaks or orphans

## Common Layout Mistakes

**1. Unbalanced Visual Weight**
- ❌ All content on left, empty right side
- ❌ Large figure dominating, tiny text elsewhere
- ✅ Distribute content evenly across poster

**2. Inconsistent Spacing**
- ❌ Random gaps between blocks
- ❌ Elements touching in some places, spaced in others
- ✅ Use consistent spacing values throughout

**3. Poor Column Width**
- ❌ Extremely narrow columns (hard to read)
- ❌ Very wide columns (eye tracking difficult)
- ✅ Optimal: 40-80 characters per line

**4. Ignoring Grid**
- ❌ Random placement of elements
- ❌ Misaligned blocks
- ✅ Align to invisible grid, consistent positioning

**5. Overcrowding**
- ❌ No white space, cramped feel
- ❌ Trying to fit too much content
- ✅ Generous margins, clear separation

## Conclusion

Effective layout design:
- Uses appropriate grid systems (2, 3, or 4 columns)
- Follows natural eye movement patterns
- Maintains visual balance and hierarchy
- Provides adequate white space
- Groups related content clearly
- Adapts to different poster sizes and orientations

Remember: Layout should support content, not compete with it. When viewers focus on your research rather than your design, you've succeeded.


````

<a id="resource-1ed6a63c8d4c061c"></a>

### `references/poster_patterns_and_presentation.md`

<!-- embedded-resource: {"path":"references/poster_patterns_and_presentation.md","encoding":"utf-8","bytes":2998,"sha256":"b465767303ddcd4d2e720dd82722bcafbb6d4948e9b614307cd3608b23e3f593"} -->
````markdown
# Poster Patterns, Accessibility, and Presentation

Reviewed 2026-09-30. Design numbers are starting points, not measured guarantees.
Code fragments are illustrative; use the bundled tested templates as the executable
starting point. Replace example names, statistics, citations, URLs, and assets with
verified project content.

Reusable content patterns per poster section, accessibility and inclusive-design
requirements, and how to present the poster on the day.

### 11. Common Poster Content Patterns

Effective content organization for different research types:

**Experimental Research Poster**:
1. Title and authors
2. Introduction: Problem and hypothesis
3. Methods: Experimental design (with diagram)
4. Results: Key findings (2-4 main figures)
5. Conclusions: Main takeaways (3-5 bullet points)
6. Future work (optional)
7. References and acknowledgments

**Computational/Modeling Poster**:
1. Title and authors
2. Motivation: Problem statement
3. Approach: Algorithm or model (with flowchart)
4. Implementation: Technical details
5. Results: Performance metrics and comparisons
6. Applications: Use cases
7. Code availability (QR code to GitHub)
8. References

**Review/Survey Poster**:
1. Title and authors
2. Scope: Topic overview
3. Methods: Literature search strategy
4. Key findings: Main themes (organized by category)
5. Trends: Visualizations of publication patterns
6. Gaps: Identified research needs
7. Conclusions: Summary and implications
8. References

### 12. Accessibility and Inclusive Design

Design posters that are accessible to diverse audiences:

**Color Blindness Considerations**:
- Avoid red-green combinations (most common color blindness)
- Use patterns or shapes in addition to color
- Test with color-blindness simulators
- Use strong contrast; WCAG AA digital targets are 4.5:1 for normal text and 3:1 for large text. Print proofing remains necessary.

**Visual Impairment Accommodations**:
- Large, clear fonts (minimum 24pt body text)
- High contrast text and background
- Clear visual hierarchy
- Avoid complex textures or patterns in backgrounds

**Language and Content**:
- Clear, concise language
- Define acronyms and jargon
- International audience considerations
- Consider multilingual QR code options for global conferences

### 13. Poster Presentation Best Practices

Guidance beyond LaTeX for effective poster sessions:

**Content Strategy**:
- Tell a story, don't just list facts
- Focus on 1-3 main messages
- Use visual abstract or graphical summary
- Leave room for conversation (don't over-explain)

**Physical Presentation Tips**:
- Bring printed handouts or business cards with QR code
- Prepare 30-second, 2-minute, and 5-minute verbal summaries
- Stand to the side, not blocking the poster
- Engage viewers with open-ended questions

**Digital Backups**:
- Save poster as PDF on mobile device
- Prepare digital version for email sharing
- Create social media-friendly image version
- Have backup printed copy or digital display option

````

<a id="resource-35d69ac3429d8370"></a>

### `scripts/generate_schematic.py`

<!-- embedded-resource: {"path":"scripts/generate_schematic.py","encoding":"utf-8","bytes":7782,"sha256":"0c81ce099d5ab9aa3d3c486aa9bd3e81ee1117e18a54db14bb0a68de61eaa4bc"} -->
````python
#!/usr/bin/env python3
"""
Scientific schematic generation using Nano Banana 2.

Generate any scientific diagram by describing it in natural language.
Nano Banana 2 handles everything automatically with smart iterative refinement.

Smart iteration: Only regenerates if quality is below threshold for your document type.
Quality review: Uses Gemini 3.7 Flash for professional scientific evaluation.

Usage:
    # Generate for journal paper (highest quality threshold)
    python generate_schematic.py "CONSORT flowchart" -o flowchart.png --doc-type journal
    
    # Generate for presentation (lower threshold, faster)
    python generate_schematic.py "Transformer architecture" -o transformer.png --doc-type presentation
    
    # Generate for poster
    python generate_schematic.py "MAPK signaling pathway" -o pathway.png --doc-type poster
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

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


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description="Generate scientific schematics using AI with smart iterative refinement",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
How it works:
  Simply describe your diagram in natural language
  Nano Banana 2 generates it automatically with:
  - Smart iteration (only regenerates if quality is below threshold)
  - Quality review by Gemini 3.7 Flash
  - Document-type aware quality thresholds
  - PNG draft for visual and scientific verification

Document Types (quality thresholds):
  journal      8.5/10  - Nature, Science, peer-reviewed journals
  conference   8.0/10  - Conference papers
  thesis       8.0/10  - Dissertations, theses
  grant        8.0/10  - Grant proposals
  preprint     7.5/10  - arXiv, bioRxiv, etc.
  report       7.5/10  - Technical reports
  poster       7.0/10  - Academic posters
  presentation 6.5/10  - Slides, talks
  default      7.5/10  - General purpose

Examples:
  # Generate for journal paper (strict quality)
  python generate_schematic.py "CONSORT participant flow" -o flowchart.png --doc-type journal
  
  # Generate for poster (moderate quality)
  python generate_schematic.py "Transformer architecture" -o arch.png --doc-type poster
  
  # Generate for slides (faster, lower threshold)
  python generate_schematic.py "System diagram" -o system.png --doc-type presentation
  
  # Custom max iterations
  python generate_schematic.py "Complex pathway" -o pathway.png --iterations 2
  
  # Verbose output
  python generate_schematic.py "Circuit diagram" -o circuit.png -v

Environment Variables:
  OPENROUTER_API_KEY    Required for AI generation
        """
    )
    
    parser.add_argument("prompt", 
                       help="Description of the diagram to generate")
    parser.add_argument("-o", "--output", required=True,
                       help="Output PNG file path (.png required)")
    parser.add_argument("--doc-type", default="default",
                       choices=["journal", "conference", "poster", "presentation",
                               "report", "grant", "thesis", "preprint", "default"],
                       help="Document type for quality threshold (default: default)")
    parser.add_argument("--iterations", type=int, default=2,
                       help="Maximum refinement iterations (default: 2, max: 2)")
    parser.add_argument("--api-key", 
                       help="OpenRouter API key (or use OPENROUTER_API_KEY env var)")
    parser.add_argument("-v", "--verbose", action="store_true",
                       help="Verbose output")
    
    args = parser.parse_args()

    # Validated here rather than clamped silently, and before the credential
    # lookup so an out-of-range value reports itself rather than an absent key.
    if not 1 <= args.iterations <= 2:
        parser.error("--iterations must be 1 or 2")

    if Path(args.output).suffix.lower() != ".png":
        parser.error("--output must end in .png; format conversion is not supported")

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
    ai_script = script_dir / "generate_schematic_ai.py"
    
    if not ai_script.exists():
        print(f"Error: AI generation script not found: {ai_script}")
        sys.exit(1)
    
    # Build command
    cmd = [sys.executable, str(ai_script), args.prompt, "-o", args.output]
    
    if args.doc_type != "default":
        cmd.extend(["--doc-type", args.doc_type])

    cmd.extend(["--iterations", str(args.iterations)])

    if args.verbose:
        cmd.append("-v")
    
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

<a id="resource-4fab84c159bffdaf"></a>

### `scripts/generate_schematic_ai.py`

<!-- embedded-resource: {"path":"scripts/generate_schematic_ai.py","encoding":"utf-8","bytes":35684,"sha256":"7316f2df92f442b8c60a5dd2bd8b504e17449d4be89352e5af24be2239700046"} -->
````python
#!/usr/bin/env python3
"""
AI-powered scientific schematic generation using Nano Banana 2.

This script uses a smart iterative refinement approach:
1. Generate initial image with Nano Banana 2
2. AI quality review using Gemini 3.7 Flash for scientific critique
3. Only regenerate if quality is below threshold for document type
4. Repeat until quality meets standards (max iterations)

Requirements:
    - OPENROUTER_API_KEY environment variable
    - requests library

Usage:
    python generate_schematic_ai.py "Create a flowchart showing CONSORT participant flow" -o flowchart.png
    python generate_schematic_ai.py "Neural network architecture diagram" -o architecture.png --iterations 2
    python generate_schematic_ai.py "Simple block diagram" -o diagram.png --doc-type poster
"""

import argparse
import base64
import json
import os
import re
import sys
import time
from pathlib import Path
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
    invents a score: a diagram whose quality was not measured is reported as
    unmeasured, not as passing.
    """

    critique: str
    score: Optional[float]
    needs_improvement: bool
    reviewed: bool
    error: Optional[str] = None


# Markdown decoration the reviewer routinely wraps its answer in. Gemini writes
# "**SCORE:** 8.5" far more often than the bare "SCORE: 8.5" the rubric asks
# for, and a pattern that does not allow for it silently scores every diagram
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
    instructions back would fail a perfectly good diagram under a plain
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


class ScientificSchematicGenerator:
    """Generate scientific schematics using AI with smart iterative refinement.
    
    Uses Gemini 3.7 Flash for quality review to determine if regeneration is needed.
    Multiple passes only occur if the generated schematic doesn't meet the
    quality threshold for the target document type.
    """
    
    # Quality thresholds by document type (score out of 10)
    # Higher thresholds for more formal publications
    QUALITY_THRESHOLDS = {
        "journal": 8.5,      # Nature, Science, etc. - highest standards
        "conference": 8.0,   # Conference papers - high standards
        "poster": 7.0,       # Academic posters - good quality
        "presentation": 6.5, # Slides/talks - clear but less formal
        "report": 7.5,       # Technical reports - professional
        "grant": 8.0,        # Grant proposals - must be compelling
        "thesis": 8.0,       # Dissertations - formal academic
        "preprint": 7.5,     # arXiv, etc. - good quality
        "default": 7.5,      # Default threshold
    }
    
    # Scientific diagram best practices prompt template
    SCIENTIFIC_DIAGRAM_GUIDELINES = """
Create a high-quality scientific diagram with these requirements:

VISUAL QUALITY:
- Clean white or light background (no textures or gradients)
- High contrast for readability and printing
- Professional, publication-ready appearance
- Sharp, clear lines and text
- Adequate spacing between elements to prevent crowding

TYPOGRAPHY:
- Clear, readable sans-serif fonts (Arial, Helvetica style)
- Minimum 10pt font size for all labels
- Consistent font sizes throughout
- All text horizontal or clearly readable
- No overlapping text

SCIENTIFIC STANDARDS:
- Accurate representation of concepts
- Clear labels for all components
- Include scale bars, legends, or axes where appropriate
- Use standard scientific notation and symbols
- Include units where applicable

ACCESSIBILITY:
- Colorblind-friendly color palette (use Okabe-Ito colors if using color)
- High contrast between elements
- Redundant encoding (shapes + colors, not just colors)
- Works well in grayscale

LAYOUT:
- Logical flow (left-to-right or top-to-bottom)
- Clear visual hierarchy
- Balanced composition
- Appropriate use of whitespace
- No clutter or unnecessary decorative elements

IMPORTANT - NO FIGURE NUMBERS:
- Do NOT include "Figure 1:", "Fig. 1", or any figure numbering in the image
- Do NOT add captions or titles like "Figure: ..." at the top or bottom
- Figure numbers and captions are added separately in the document/LaTeX
- The diagram should contain only the visual content itself
"""
    
    def __init__(self, api_key: Optional[str] = None, verbose: bool = False):
        """
        Initialize the generator.
        
        Args:
            api_key: OpenRouter API key (or use OPENROUTER_API_KEY env var)
            verbose: Print detailed progress information
        """
        # Priority: 1) explicit api_key param, 2) environment variable, 3) .env file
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
        self._last_error = None  # Track last error for better reporting
        self.base_url = "https://openrouter.ai/api/v1"
        # Nano Banana 2 - Google's advanced image generation model. The slug must
        # be an image-output model; a text-only chat model is rejected with
        # "No endpoints found that support the requested output modalities".
        # https://openrouter.ai/google/gemini-3.1-flash-image
        self.image_model = "google/gemini-3.1-flash-image"
        # Gemini 3.7 Flash for quality review - excellent vision and reasoning
        self.review_model = "google/gemini-3.7-flash"
        
    def _log(self, message: str):
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[{time.strftime('%H:%M:%S')}] {message}")
    
    def _post_request(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Send one non-streaming request; never automatically replay a paid call."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-Title": "Scientific Schematic Generator",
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
        """
        Convert image file to base64 data URL.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 data URL string
        """
        with open(image_path, "rb") as f:
            image_data = f.read()
        
        # Determine image type from extension
        ext = Path(image_path).suffix.lower()
        mime_type = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".webp": "image/webp"
        }.get(ext, "image/png")
        
        base64_data = base64.b64encode(image_data).decode("utf-8")
        return f"data:{mime_type};base64,{base64_data}"
    
    def generate_image(self, prompt: str) -> Optional[bytes]:
        """
        Generate an image using Nano Banana 2.
        
        Args:
            prompt: Description of the diagram to generate
            
        Returns:
            Image bytes or None if generation failed
        """
        self._last_error = None  # Reset error
        
        try:
            # Image generation has its own body and response, distinct from chat.
            # n=1 is supported by both current Gemini image-provider endpoints.
            # output_format is absent from their capability maps: use the default
            # and validate the returned MIME/signature rather than send that knob.
            response = self._post_request("images", {
                "model": self.image_model, "prompt": prompt, "n": 1,
            })
            image_data = self._extract_image_from_response(response)
            self._log(f"[OK] Generated PNG ({len(image_data)} bytes)")
            return image_data
        except RuntimeError as exc:
            self._last_error = str(exc)
            self._log(f"[FAIL] Generation failed: {self._last_error}")
            return None

    def review_image(self, image_path: str, original_prompt: str, 
                    iteration: int, doc_type: str = "default",
                    max_iterations: int = 2) -> ReviewResult:
        """
        Review the generated image for quality, using the vision review model.

        Args:
            image_path: Path to the generated image
            original_prompt: Original user prompt
            iteration: Current iteration number
            doc_type: Document type (journal, poster, presentation, etc.)
            max_iterations: Maximum iterations allowed

        Returns:
            A ReviewResult. When the review cannot be completed -- the request
            fails, or the model answers with nothing usable -- `reviewed` is
            False and `score` is None rather than a stand-in number, and
            `needs_improvement` is False: the fault is in the reviewer, not in
            the diagram, so regenerating would not help.
        """
        image_data_url = self._image_to_base64(image_path)
        
        # Get quality threshold for this document type
        threshold = self.QUALITY_THRESHOLDS.get(doc_type.lower(), 
                                                 self.QUALITY_THRESHOLDS["default"])
        
        review_prompt = f"""You are an expert reviewer evaluating a scientific diagram for publication quality.

ORIGINAL REQUEST: {original_prompt}

DOCUMENT TYPE: {doc_type} (quality threshold: {threshold}/10)
ITERATION: {iteration}/{max_iterations}

Carefully evaluate this diagram on these criteria:

1. **Scientific Accuracy** (0-2 points)
   - Correct representation of concepts
   - Proper notation and symbols
   - Accurate relationships shown

2. **Clarity and Readability** (0-2 points)
   - Easy to understand at a glance
   - Clear visual hierarchy
   - No ambiguous elements

3. **Label Quality** (0-2 points)
   - All important elements labeled
   - Labels are readable (appropriate font size)
   - Consistent labeling style

4. **Layout and Composition** (0-2 points)
   - Logical flow (top-to-bottom or left-to-right)
   - Balanced use of space
   - No overlapping elements

5. **Professional Appearance** (0-2 points)
   - Publication-ready quality
   - Clean, crisp lines and shapes
   - Appropriate colors/contrast

RESPOND IN THIS EXACT FORMAT:
SCORE: [total score 0-10]

STRENGTHS:
- [strength 1]
- [strength 2]

ISSUES:
- [issue 1 if any]
- [issue 2 if any]

VERDICT: [ACCEPTABLE or NEEDS_IMPROVEMENT]

If score >= {threshold}, the diagram is ACCEPTABLE for {doc_type} publication.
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

            # Extract text response
            choices = response.get("choices", [])
            if not choices:
                # A normal enough outcome -- a rate limit, a content filter, a
                # provider hiccup. The diagram itself is fine; only its review
                # is missing, and saying so beats inventing a score.
                reason = "the review model returned no choices"
                self._log(f"[WARN] Review unavailable: {reason}")
                return ReviewResult(
                    f"Review unavailable: {reason}.",
                    None, False, reviewed=False, error=reason,
                )

            message = choices[0].get("message", {})
            content = message.get("content", "")

            # Some models put their analysis in a separate reasoning field
            reasoning = message.get("reasoning", "")
            if reasoning and not content:
                content = reasoning

            if isinstance(content, list):
                # Extract text from content blocks
                text_parts = []
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        text_parts.append(block.get("text", ""))
                content = "\n".join(text_parts)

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
                      iteration: int) -> str:
        """
        Improve the generation prompt based on critique.
        
        Args:
            original_prompt: Original user prompt
            critique: Review critique from previous iteration
            iteration: Current iteration number
            
        Returns:
            Improved prompt for next generation
        """
        improved_prompt = f"""{self.SCIENTIFIC_DIAGRAM_GUIDELINES}

USER REQUEST: {original_prompt}

ITERATION {iteration}: Based on previous feedback, address these specific improvements:
{critique}

Generate an improved version that addresses all the critique points while maintaining scientific accuracy and professional quality."""
        
        return improved_prompt
    
    def generate_iterative(self, user_prompt: str, output_path: str,
                          iterations: int = 2, 
                          doc_type: str = "default") -> Dict[str, Any]:
        """
        Generate scientific schematic with smart iterative refinement.
        
        Only regenerates if the quality score is below the threshold for the
        specified document type. This saves API calls and time when the first
        generation is already good enough.
        
        Args:
            user_prompt: User's description of desired diagram
            output_path: Path to save final image
            iterations: Maximum refinement iterations (default: 2, max: 2)
            doc_type: Document type for quality threshold (journal, poster, etc.)
            
        Returns:
            Dictionary with generation results and metadata
        """
        if isinstance(iterations, bool) or not isinstance(iterations, int) or not 1 <= iterations <= 2:
            raise ValueError("iterations must be 1 or 2")
        if doc_type.lower() not in self.QUALITY_THRESHOLDS:
            raise ValueError(f"Unknown document type: {doc_type}")
        output_path = Path(output_path)
        if output_path.suffix.lower() != ".png":
            raise ValueError("Output path must end in .png; format conversion is not supported")
        output_dir = output_path.parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        base_name = output_path.stem
        extension = output_path.suffix or ".png"
        
        # Get quality threshold for this document type
        threshold = self.QUALITY_THRESHOLDS.get(doc_type.lower(), 
                                                 self.QUALITY_THRESHOLDS["default"])
        
        results = {
            "user_prompt": user_prompt,
            "doc_type": doc_type,
            "quality_threshold": threshold,
            "image_model": self.image_model,
            "review_model": self.review_model,
            "quality_met": False,
            "termination_reason": None,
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
        
        current_prompt = f"""{self.SCIENTIFIC_DIAGRAM_GUIDELINES}

USER REQUEST: {user_prompt}

Generate a publication-quality scientific diagram that meets all the guidelines above."""
        
        print(f"\n{'='*60}")
        print(f"Generating Scientific Schematic")
        print(f"{'='*60}")
        print(f"Description: {user_prompt}")
        print(f"Document Type: {doc_type}")
        print(f"Quality Threshold: {threshold}/10")
        print(f"Max Iterations: {iterations}")
        print(f"Output: {output_path}")
        print(f"{'='*60}\n")
        
        for i in range(1, iterations + 1):
            print(f"\n[Iteration {i}/{iterations}]")
            print("-" * 40)
            
            # Generate image
            print(f"Generating image...")
            image_data = self.generate_image(current_prompt)
            
            if not image_data:
                error_msg = getattr(self, '_last_error', 'Image generation failed - no image data returned')
                print(f"[FAIL] Generation failed: {error_msg}")
                results["iterations"].append({
                    "iteration": i,
                    "success": False,
                    "error": error_msg
                })
                # A failed refinement must not discard the earlier saved image.
                # Stop here rather than replay a request after an ambiguous timeout.
                results["termination_reason"] = "generation_failed"
                break

            # Save iteration image
            iter_path = output_dir / f"{base_name}_v{i}{extension}"
            with open(iter_path, "wb") as f:
                f.write(image_data)
            print(f"[OK] Saved: {iter_path}")
            
            # Review the image with the vision review model
            print(f"Reviewing image with {self.review_model}...")
            review = self.review_image(
                str(iter_path), user_prompt, i, doc_type, iterations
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
                "prompt": current_prompt,
                "critique": review.critique,
                "score": review.score,
                "reviewed": review.reviewed,
                "review_error": review.error,
                "needs_improvement": review.needs_improvement,
                "success": True
            }
            results["iterations"].append(iteration_result)
            # Preserve the latest successful image even if a later API call fails.
            results["final_image"] = str(iter_path)
            results["final_score"] = review.score
            results["final_reviewed"] = review.reviewed and review.score is not None
            results["success"] = True
            results["quality_met"] = (
                results["final_reviewed"] and review.score >= threshold
                and not review.needs_improvement
            )

            # Check if quality is acceptable - STOP EARLY if so
            if not review.needs_improvement:
                if review.score is not None:
                    print(f"\n[OK] Quality meets {doc_type} threshold ({review.score} >= {threshold})")
                    print(f"  No further iterations needed!")
                    reason = (f"Quality score {review.score} meets threshold "
                              f"{threshold} for {doc_type}")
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
                results["termination_reason"] = (
                    "quality_threshold_met" if results["quality_met"] else "review_unavailable"
                )
                break

            # If this is the last iteration, we're done regardless
            if i == iterations:
                print(f"\n[WARN] Maximum iterations reached")
                results["termination_reason"] = "max_iterations"
                results["final_image"] = str(iter_path)
                results["final_score"] = review.score
                results["final_reviewed"] = review.reviewed and review.score is not None
                results["success"] = True
                break

            # Quality below threshold - improve prompt for next iteration
            print(f"\n[WARN] Review requests improvement (score: {review.score}; threshold: {threshold})")
            print(f"Improving prompt based on feedback...")
            current_prompt = self.improve_prompt(user_prompt, review.critique, i + 1)
        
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
            print(f"Iterations Used: {len([r for r in results['iterations'] if r.get('success')])}/{iterations} (early stop)")
        print(f"{'='*60}\n")
        
        return results


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description="Generate scientific schematics using AI with smart iterative refinement",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a flowchart for a journal paper
  python generate_schematic_ai.py "CONSORT participant flow diagram" -o flowchart.png --doc-type journal
  
  # Generate neural network architecture for presentation (lower threshold)
  python generate_schematic_ai.py "Transformer encoder-decoder architecture" -o transformer.png --doc-type presentation
  
  # Generate with custom max iterations for poster
  python generate_schematic_ai.py "Biological signaling pathway" -o pathway.png --iterations 2 --doc-type poster
  
  # Verbose output
  python generate_schematic_ai.py "Circuit diagram" -o circuit.png -v

Document Types (quality thresholds):
  journal      8.5/10  - Nature, Science, peer-reviewed journals
  conference   8.0/10  - Conference papers
  thesis       8.0/10  - Dissertations, theses
  grant        8.0/10  - Grant proposals
  preprint     7.5/10  - arXiv, bioRxiv, etc.
  report       7.5/10  - Technical reports
  poster       7.0/10  - Academic posters
  presentation 6.5/10  - Slides, talks
  default      7.5/10  - General purpose

Note: Multiple iterations only occur if quality is BELOW the threshold.
      If the first generation meets the threshold, no extra API calls are made.

Environment:
  OPENROUTER_API_KEY    OpenRouter API key (required)
        """
    )
    
    parser.add_argument("prompt", help="Description of the diagram to generate")
    parser.add_argument("-o", "--output", required=True, 
                       help="Output image path (e.g., diagram.png)")
    parser.add_argument("--iterations", type=int, default=2,
                       help="Maximum refinement iterations (default: 2, max: 2)")
    parser.add_argument("--doc-type", default="default",
                       choices=["journal", "conference", "poster", "presentation", 
                               "report", "grant", "thesis", "preprint", "default"],
                       help="Document type for quality threshold (default: default)")
    parser.add_argument("--api-key", help="OpenRouter API key (or set OPENROUTER_API_KEY)")
    parser.add_argument("-v", "--verbose", action="store_true",
                       help="Verbose output")
    
    args = parser.parse_args()
    
    # Check for API key — resolves --api-key, the environment, then any .env file
    api_key = _resolve_api_key(args.api_key)
    if not api_key:
        print("Error: OPENROUTER_API_KEY not found")
        print("\nSet it with:")
        print("  export OPENROUTER_API_KEY='your_api_key'")
        print("\nOr add OPENROUTER_API_KEY=your_api_key to a .env file")
        print("Or provide via --api-key flag")
        sys.exit(1)
    
    # Validate iterations - enforce max of 2
    if args.iterations < 1 or args.iterations > 2:
        print("Error: Iterations must be between 1 and 2")
        sys.exit(1)
    
    try:
        generator = ScientificSchematicGenerator(api_key=api_key, verbose=args.verbose)
        results = generator.generate_iterative(
            user_prompt=args.prompt,
            output_path=args.output,
            iterations=args.iterations,
            doc_type=args.doc_type
        )
        
        if results["success"]:
            print(f"\n[OK] Success! Image saved to: {args.output}")
            used = len([r for r in results['iterations'] if r.get('success')])
            if results.get("final_reviewed"):
                if results.get("quality_met"):
                    print(f"  (Completed in {used} iteration(s) - quality threshold met)")
                else:
                    print("  (Image saved; review did not meet the quality criteria.)")
            else:
                # The image is real; the quality claim is not. Say which.
                print(f"  (Completed in {used} iteration(s) - quality NOT verified,"
                      f" the review produced no score. Check the image yourself.)")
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

<a id="resource-5e965a8e404c5b11"></a>

### `scripts/review_poster.sh`

<!-- embedded-resource: {"path":"scripts/review_poster.sh","encoding":"utf-8","bytes":6481,"sha256":"4bb2956a7920c58c5bdd9a20c3bd402c7b72432a7dbfeebe4d82f78250234bff"} -->
````bash
#!/bin/bash
# Read-only Poppler preflight. Exit 0: automated checks passed; 1: failure;
# 2: incomplete because a required inspector is missing. Visual review is always required.
export LC_ALL=C

usage() { printf 'Usage: %s <poster.pdf>\n' "$0"; }
if [ "${1:-}" = '--help' ] || [ "${1:-}" = '-h' ]; then usage; exit 0; fi
if [ "$#" -ne 1 ]; then usage; exit 1; fi
POSTER_FILE=$1
# A leading dash must not become an inspector option.
case "$POSTER_FILE" in /*) ;; *) POSTER_FILE="./$POSTER_FILE" ;; esac
if [ ! -f "$POSTER_FILE" ]; then
    printf '[FAIL] File not found: %s\n' "$POSTER_FILE"
    exit 1
fi
failed=0
incomplete=0
command_exists() { command -v "$1" >/dev/null 2>&1; }
missing() { printf '[WARN] %s not installed; check incomplete. Install Poppler.\n' "$1"; incomplete=1; }

printf 'Poster PDF Quality Check\nFile: %s\n\n' "$POSTER_FILE"
printf '[1] Page Dimensions:\n'
PDF_INFO=''
if command_exists pdfinfo; then
    if PDF_INFO=$(pdfinfo "$POSTER_FILE" 2>&1); then
        printf '%s\n' "$PDF_INFO" | awk '/^Page size:/ {print; found=1} END {if (!found) exit 1}' || failed=1
        printf '%s\n' "$PDF_INFO" | awk '
            function near(a,b) {return (a-b < 2 && b-a < 2)}
            /^Page size:/ {
                w=$3; h=$5
                if (near(w,2383.94) && near(h,3370.39)) label="A0 Portrait"
                else if (near(w,3370.39) && near(h,2383.94)) label="A0 Landscape"
                else if (near(w,1683.78) && near(h,2383.94)) label="A1 Portrait"
                else if (near(w,2383.94) && near(h,1683.78)) label="A1 Landscape"
                else if (near(w,2592) && near(h,3456)) label="36 x 48 inches Portrait"
                else if (near(w,3456) && near(h,2592)) label="36 x 48 inches Landscape"
                else label="Custom dimensions"
                print "[INFO] " label "; compare exact dimensions with venue requirements."
            }'
    else
        printf '[FAIL] pdfinfo could not read the PDF.\n%s\n' "$PDF_INFO"
        PDF_INFO=''
        failed=1
    fi
else
    missing pdfinfo
fi

printf '\n[2] Page Count:\n'
if [ -n "$PDF_INFO" ]; then
    PAGE_COUNT=$(printf '%s\n' "$PDF_INFO" | awk '/^Pages:/ {print $2}')
    if [ "$PAGE_COUNT" = 1 ]; then
        printf '[OK] Single page.\n'
    else
        printf '[FAIL] Expected one page; found: %s\n' "${PAGE_COUNT:-unknown}"
        failed=1
    fi
else
    printf '[WARN] Page count unavailable.\n'
fi

printf '\n[3] File Size:\n'
FILE_SIZE_BYTES=$(wc -c < "$POSTER_FILE")
printf '%s bytes. File size alone does not establish image quality.\n' "$FILE_SIZE_BYTES"
if [ "$FILE_SIZE_BYTES" -gt 52428800 ]; then
    printf '[WARN] Over 50 MiB; check the submission limit before creating a separate compressed copy.\n'
fi

printf '\n[4] Font Embedding:\n'
if command_exists pdffonts; then
    if FONT_OUTPUT=$(pdffonts "$POSTER_FILE" 2>&1); then
        printf '%s\n' "$FONT_OUTPUT"
        # Font type names contain spaces. The five rightmost fields are stable:
        # emb, sub, uni, object number, generation. Inspect ALL rows.
        if ! printf '%s\n' "$FONT_OUTPUT" | awk '
            NR==1 {if ($0 !~ /emb.*sub.*uni.*object ID/) invalid=1; next}
            NR>2 && NF {
                count++
                if (NF<8 || ($(NF-4)!="yes" && $(NF-4)!="no")) invalid=1
                else if ($(NF-4)=="no") bad++
            }
            END {
                if (invalid || NR<2) {print "[FAIL] Unrecognized pdffonts output."; exit 1}
                if (bad) {print "[FAIL] " bad " font(s) are NOT embedded."; exit 1}
                if (count) print "[OK] All " count " listed fonts are embedded."
                else print "[INFO] No PDF fonts listed; check for outlined or rasterized text."
            }'; then
            printf 'Rebuild the LaTeX or imported figure source with embeddable fonts.\n'
            failed=1
        fi
    else
        printf '[FAIL] pdffonts failed.\n%s\n' "$FONT_OUTPUT"
        failed=1
    fi
else
    missing pdffonts
fi

printf '\n[5] Image Quality:\n'
if command_exists pdfimages; then
    if IMAGE_OUTPUT=$(pdfimages -list "$POSTER_FILE" 2>&1); then
        printf '%s\n' "$IMAGE_OUTPUT"
        if ! printf '%s\n' "$IMAGE_OUTPUT" | awk '
            NR==1 {if ($0 !~ /x-ppi.*y-ppi/) invalid=1; next}
            NR>2 && NF {
                if (NF<16 || $13 !~ /^[0-9.]+$/ || $14 !~ /^[0-9.]+$/) invalid=1
                if ($3=="image") {count++; if ($13+0<300 || $14+0<300) low++}
            }
            END {
                if (invalid || NR<2) {print "[FAIL] Unrecognized pdfimages output."; exit 1}
                if (!count) print "[INFO] No raster images listed; vector artwork has no raster PPI."
                else if (low) print "[WARN] " low " raster image(s) below 300 PPI at placed size; confirm print needs."
                else print "[OK] Listed raster images are at least 300 PPI at placed size."
            }'; then
            failed=1
        fi
    else
        printf '[FAIL] pdfimages failed.\n%s\n' "$IMAGE_OUTPUT"
        failed=1
    fi
else
    missing pdfimages
fi

printf '\n[6] Manual Visual Inspection Required:\n'
printf '%s\n' \
    '  [ ] No clipping or overlap at any edge, column, title, or footer.' \
    '  [ ] Readable typography and figure labels at the intended viewing distance.' \
    '  [ ] Correct data, units, uncertainty, citations, authors, and affiliations.' \
    '  [ ] No draft placeholders; all figure captions and legends are accurate.' \
    '  [ ] Suitable contrast; categories use labels or shapes as well as color.' \
    '  [ ] QR codes scan and lead to the intended public resource.'
printf '\n[7] Recommended Next Steps:\n'
printf '%s\n' \
    '  - Inspect a rendered PDF and its LaTeX log; automated checks do not detect all overflow.' \
    '  - A0 to A4 is approximately 25% linear scale; 36 x 48 inches needs 9 x 12 inches at 25%.' \
    '  - View a reduced proof at the same scale factor times the full-size viewing distance.' \
    '  - Confirm exact dimensions, color profile, bleed, and any PDF/X requirement with the printer.' \
    '  - Use assets/poster_quality_checklist.md for the remaining checks.'
printf '\nQuality Check Complete\n'
if [ "$failed" -ne 0 ]; then printf '[FAIL] Automated checks found errors.\n'; exit 1; fi
if [ "$incomplete" -ne 0 ]; then printf '[WARN] Automated preflight incomplete.\n'; exit 2; fi
printf '[OK] Automated checks passed; manual visual and scientific review still required.\n'
exit 0

````
