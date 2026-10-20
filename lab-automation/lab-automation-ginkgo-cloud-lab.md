---
name: lab-automation-ginkgo-cloud-lab
description: "Guides protocol selection, input preparation, pricing checks, and browser ordering on Ginkgo Bioworks Cloud Lab (cloud.ginkgo.bio). Applies to cell-free, E. coli, and Pichia protein expression; HiBiT, A280, and LabChip readouts; IVT mRNA/circRNA synthesis; thermal shift assays; Echo-MS methods; SPR target onboarding; plate-reader assay onboarding; and fluorescent pixel art."
relations: "lab-automation-adaptyv, lab-automation-benchling-integration"
metadata:
  category: "lab-automation"
  display-name: "Ginkgo Cloud Lab"
  source-file: "lab-automation/lab-automation-ginkgo-cloud-lab.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Guides protocol selection, input preparation, pricing checks, and browser ordering on Ginkgo Bioworks Cloud Lab (cloud.ginkgo.bio)."
---

# Ginkgo Cloud Lab

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize lab-automation-ginkgo-cloud-lab --output /tmp/lab-automation-ginkgo-cloud-lab-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Ginkgo Cloud Lab (https://cloud.ginkgo.bio) provides remote access to Ginkgo Bioworks' autonomous lab infrastructure. Protocols use Reconfigurable Automation Carts (RACs), modular units with robotic arms and plate transport, across a catalog-advertised fleet of 70+ integrated instruments.

The platform also includes **EstiMate**, a compatibility and pricing assistant that accepts protocol descriptions, files, or links and returns preliminary estimates for custom workflows.

The catalog is organized into **Expression & Purification** (in vitro / cell-free / E. coli / Pichia), **Characterization & Assay**, **Method & Target Onboarding**, and **Specialty**. Pick a protocol below, then read its reference file for inputs, outputs, the automated workflow, and ordering details.

## Available Protocols

The following prices, availability labels, and turnaround text are a **2026-09-30
catalog snapshot**, not a configured quote. References link to the corresponding
service terms. Catalog and terms sometimes disagree on days versus business days,
input format, or readout scope; resolve those differences in the service order.

### Expression & Purification - In vitro

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [IVT mRNA/circRNA Synthesis](#resource-5676239899e79aa2) | qPCR (mRNA or circRNA, 384-well) | $99/sample | up to 12 business days | Certified |

### Expression & Purification - Cell-free (E. coli CFPS)

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [Validate sequence expression](#resource-565ac210f404c3da) | Go/no-go titer + purity (up to 1800 bp) | $39/sample | up to 10 days | Certified |
| [Optimize expression conditions](#resource-be5fe983ac176d8e) | DoE across 24 conditions | $199/sample | up to 11 days | Certified |
| [Express + quantify (HiBiT)](#resource-7664f4bbd00c8be9) | Luminescence, no purification | $39/sample | up to 11 days | Certified |
| [Express + purify (A280)](#resource-ece97b8163dc1908) | Strep-tag, A280 yield | $149/sample | up to 11 days | Certified |
| [Express + purify minibinder](#resource-53d0ba9b738f924c) | Strep-tag, A280; confirm LabChip separately | $149/sample | up to 11 days | Certified |
| [Express + purify (A280 + LabChip)](#resource-2b19fe9fd40560bf) | Strep-tag, A280 + purity/size | $159/sample | up to 12 days | Certified |

### Expression & Purification - E. coli

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [Express + quantify (HiBiT)](#resource-38a939313def5d32) | Luminescence (up to 384 constructs) | $79/sample | up to 3 weeks | Certified |
| [Express + purify (A280)](#resource-db8c9ce9acba96f1) | His-tag, A280 yield | $199/sample | up to 3 weeks | Certified |
| [Express + purify minibinder](#resource-ad831458b45da8d4) | His-tag, A280 yield | $199/sample | up to 3 weeks | Certified |
| [Express + purify (A280 + LabChip)](#resource-2d38c76daf4b8d48) | His-tag, A280 + purity/size | $209/sample | up to 3 weeks | Certified |

### Expression & Purification - Pichia

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [Express + quantify (LabChip)](#resource-c923cab00009dc63) | Secreted protein, size/purity (up to 96) | $89/sample | up to 4 weeks | Certified |

### Characterization & Assay

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [Express + thermal shift](#resource-6103306b7ef4339a) | SYPRO Orange Tm (Tonset, TM1-3) | $159/sample | up to 12 days | Certified |
| [Detect enzymatic products (Echo-MS)](#resource-81654d7029ed3169) | Substrate/product by Echo-MS | $44/sample | up to 13 days | Beta |

### Method & Target Onboarding

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [Onboard Echo-MS method](#resource-655255dfaa29a575) | Calibration curve, LOD/LOQ | $799/molecule | up to 3 weeks | Certified |
| [Onboard SPR target](#resource-cdba11addd41206b) | Validated SPR capture method | $1,399/target | up to 4 weeks | Beta |
| [Onboard plate-reader assay](#resource-c02fa31f2199f58f) | Qualification data; customer assesses performance | $399/assay | up to 4 weeks | Certified |

### Specialty

| Protocol | Readout | Price | Turnaround | Status |
|---|---|---|---|---|
| [Generate fluorescent pixel art](#resource-6c737b2269446241) | UV photo, 7-color E. coli palette | $25/plate | up to 7 days | Beta |

**Coming soon:** Protein Expression and Binding Affinity Characterization (express + purify, then screen binding affinity against a target).

## Choosing a Protocol

- **Quick expressibility screen?** Cell-free HiBiT ($39) or Validate sequence expression ($39).
- **Need purified protein + yield?** A280 tiers (cell-free or E. coli); add LabChip for purity/size.
- **Difficult / membrane / disulfide / cofactor targets?** Cell-free Optimize (24-condition DoE).
- **Secreted or eukaryotic targets?** Pichia expression.
- **Screening de novo binders/minibinders?** Expression tiers screen yield; SPR onboarding qualifies the target. Confirm availability of the separate downstream binding service before planning kinetics.
- **Enzyme activity / biocatalysis?** Echo-MS enzymatic detection (onboard the analyte method first).
- **Stability / developability ranking?** Thermal shift assay.
- **RNA (mRNA/circRNA)?** IVT synthesis + qPCR.
- **Transfer an existing plate-reader assay?** Plate-reader onboarding; check its single-factor, 96-well, fluorescence scope before preparing the intake.

## General Ordering Workflow

Treat the tables above as planning estimates. Recheck the selected protocol's
[current catalog page](https://cloud.ginkgo.bio/protocols) and configured quote
for the actual sample count, replicates, readout, and turnaround before ordering.
Save the protocol URL, downloaded input-template revision, submitted construct
manifest, replicate/plate map, quote identifier, and access date together. A
feasibility report or quote is not evidence that execution has started or that
results passed QC.

1. Select a protocol at https://cloud.ginkgo.bio/protocols
2. Configure parameters (number of proteins/samples/molecules/targets, replicates, plates)
3. Download the template linked on that protocol page and inspect its actual format and fields. Broad upload extensions do not define the intake schema. Keep construct IDs, sequence type, tag/linker, replicate count, and plate mapping explicit; distinguish technical replicates from independent expression reactions.
4. Add any special requirements in the Additional Details field
5. For an authorized order, provide the order email, complete required fields, review the service terms, and add the configured service to the cart. Preserve the configured total and order acknowledgment; an added cart item is not an accepted or executed run.

For custom workflows, use [EstiMate](https://cloud.ginkgo.bio/estimate). Its preliminary estimate is separate from ordering a catalog service. Do not report submission, payment, acceptance, execution, or QC success without the corresponding confirmation.

## Access and automation boundary

Use the public [catalog](https://cloud.ginkgo.bio/protocols) and the site's sign-in flow when account access is needed. For access or template discrepancies, use the official [contact page](https://www.ginkgo.bio/contact-us).

This skill covers the browser storefront. No public Cloud Lab submission API, SDK,
CLI, authentication-token contract, or pagination contract was identified in the
official material reviewed on 2026-09-30. The `/protocols`, `/estimate`, `/art`,
and `/gallery` URLs are web pages, not documented REST endpoints. Ginkgo's
[Catalyst software](https://www.ginkgo.bio/product/software) advertises REST
integration for installed automation systems; that is not a published Cloud Lab
ordering contract. Do not invent programmatic order calls.

## Interpreting results

- A280 concentration depends on the construct's extinction coefficient and eluate background; it does not establish purity or binding activity. Use the LabChip tier when size/purity data are required.
- HiBiT reports a tag-associated signal relative to a standard. Preserve background subtraction, calibration units, matrix controls, and QC flags when comparing constructs.
- Do not equate an expression, onboarding, or thermal-stability result with functional activity. Record the specific assay readout and its controls alongside any ranking.
- Keep RNA spectrophotometric concentration separate from relative or absolute RT-qPCR results; the calibration-standard requirement applies to absolute qPCR, and RNA integrity assessment is outside the IVT service scope.

## Key Infrastructure

- **[RACs (Reconfigurable Automation Carts)](https://www.ginkgo.bio/product/hardware):** Modular robotic units with dedicated arms and plate transport tracks
- **Catalyst Orchestrator:** Protocol orchestration, scheduling, parameterization, and real-time monitoring
- **70+ integrated instruments:** Agilent Bravo liquid handlers, Beckman/Labcyte Echo acoustic dispensers, BMG PHERAstar / Tecan Spark readers, Revvity LabChip, Bio-Rad CFX Opus, Nicoya Alto SPR, SciEx Echo-MS, Inheco/Cytomat incubators, and more
- **Nebula:** Ginkgo's autonomous lab facility in Boston, MA


## Runtime notes

### Environment and dependencies

Requires network access and a browser for Ginkgo Cloud Lab; account access may be needed for ordering and results.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/cell-free-protein-expression-hibit.md`](#resource-7664f4bbd00c8be9)
- [`references/cell-free-protein-expression-optimization.md`](#resource-be5fe983ac176d8e)
- [`references/cell-free-protein-expression-validation.md`](#resource-565ac210f404c3da)
- [`references/cfps-expression-purification-quantification.md`](#resource-2b19fe9fd40560bf)
- [`references/cfps-strep-purification-thermal-shift.md`](#resource-6103306b7ef4339a)
- [`references/cfps-strep-tag-purification-a280.md`](#resource-ece97b8163dc1908)
- [`references/echo-ms-cfps-detection.md`](#resource-81654d7029ed3169)
- [`references/echo-ms-method-onboarding.md`](#resource-655255dfaa29a575)
- [`references/ecoli-expression-purification-quantification.md`](#resource-2d38c76daf4b8d48)
- [`references/ecoli-minibinder-expression-histag-a280.md`](#resource-ad831458b45da8d4)
- [`references/ecoli-protein-expression-hibit.md`](#resource-38a939313def5d32)
- [`references/ecoli-protein-expression-histag-a280.md`](#resource-db8c9ce9acba96f1)
- [`references/fluorescent-pixel-art-generation.md`](#resource-6c737b2269446241)
- [`references/ivt-rna-synthesis-qpcr.md`](#resource-5676239899e79aa2)
- [`references/minibinder-strep-tag-a280.md`](#resource-53d0ba9b738f924c)
- [`references/pichia-protein-expression-labchip.md`](#resource-c923cab00009dc63)
- [`references/plate-reader-assay-onboarding.md`](#resource-c02fa31f2199f58f)
- [`references/spr-target-onboarding.md`](#resource-cdba11addd41206b)

<a id="resource-7664f4bbd00c8be9"></a>

### `references/cell-free-protein-expression-hibit.md`

<!-- embedded-resource: {"path":"references/cell-free-protein-expression-hibit.md","encoding":"utf-8","bytes":2497,"sha256":"27e33563c128db9572a60d2de0250afbe50a49111198198c7bcc62b230fc1e8b"} -->
````markdown
# Cell Free Protein Expression with HiBiT Quantification

**URL:** https://cloud.ginkgo.bio/protocols/cell-free-protein-expression-hibit
**Service terms:** https://cloud.ginkgo.bio/terms/cfps-hibit
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $39/sample
**Turnaround:** up to 11 days
**Throughput:** 384-well format

## Overview

Fastest path from a sequence to a protein yield metric. Uses a proprietary reconstituted E. coli transcription-translation (CFPS) system; reactions complete in 4-16 hours and can yield up to 3 mg/mL of target protein. Expressed proteins are quantified directly from the crude reaction mixture (no purification) using the Promega Nano-Glo HiBiT Lytic Detection System. Designed for early-stage screening, novel construct evaluation, and rapid, data-driven triage before committing to optimization or purification.

## Input

- **Sequence input:** The protocol page links a CFPS `.xlsx` template for linear DNA; service terms describe protein or DNA in CSV. Confirm the downloaded schema and synthesis format (linear DNA or clonal plasmid).
- **HiBiT Tag Orientation:** N-terminal or C-terminal fusion
- **Linker Sequence:** If unspecified, Ginkgo uses a standard GGGS linker

## Output

- **Expression Detection:** Confirmation of target protein expression via background-subtracted luminescence (bcRLU) relative to controls
- **Relative Yield Quantification:** Target protein concentration (reported in nM), interpolated from a standard curve
- **Assay Quality Metrics:** Z-prime scores, replicate CV%, and matrix-effect controls

## Automated Workflow

### Phase 1 - CFPS Reaction Setup & Incubation

1. Stamp DNA templates into CFPS reaction mix
2. Seal and incubate (4-16 h)

### Phase 2 - Detection Prep

1. Spin down plates
2. Transfer samples and standards (Echo)
3. Dispense PBS/buffer and prepare the HiBiT assay plate (MultiFlo / Bravo 384)

### Phase 3 - Detection & Quantification

1. Incubate (ambistore)
2. Luminescence read (BMG PHERAstar)
3. Seal & store (Agilent PlateLoc)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- High-throughput expressibility screening without purification
- Rapid relative-yield comparison across construct variants
- Early triage before A280/LabChip purification tiers

````

<a id="resource-be5fe983ac176d8e"></a>

### `references/cell-free-protein-expression-optimization.md`

<!-- embedded-resource: {"path":"references/cell-free-protein-expression-optimization.md","encoding":"utf-8","bytes":3026,"sha256":"359c9b9808d2cd71cd82dcbe374ff119b1bdfc726764b800a2877e96910e93c3"} -->
````markdown
# Cell Free Protein Expression Optimization

**URL:** https://cloud.ginkgo.bio/protocols/cell-free-protein-expression-optimization
**Service terms:** https://cloud.ginkgo.bio/terms/cfps-optimization
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $199/sample
**Turnaround:** up to 11 days

## Overview

Design of Experiment (DoE) approach to expressing protein targets in a proprietary reconstituted E. coli transcription-translation system. Each construct is evaluated in up to 24 reaction conditions per protein, including target-specific additives such as chaperones, disulfide-bond enhancers, and cofactors. Designed for difficult-to-express proteins including membrane proteins and targets with disulfide or cofactor requirements.

## Input

- **Sequence:** The protocol page currently links a CFPS `.xlsx` template for linear DNA; service terms request protein or DNA in FASTA. Confirm the current intake format before submitting.
- Specify replicates, linear DNA versus clonal plasmid synthesis, known expression difficulties, and desired additives.

## Output

- **Comparative Yield:** Titer data mapped across all tested variables (lysates, temps, additives)
- **Purity Profiling:** Target protein vs. background impurities to find highest quality yield
- **Best tested conditions:** Compare electropherograms and yield across the submitted matrix; this identifies candidates among the tested conditions, not a global optimum.

## Automated Workflow

### Phase 1 - Reagent Prep

1. Retrieve plates from 4 deg C
2. Thaw at room temperature
3. PBS backfill

### Phase 2 - CFPS Reaction Setup & Incubation

1. Retrieve plates from 4 deg C
2. Dispense lysate
3. QC plate read
4. Incubate (shaking or static, condition-dependent)

### Phase 3 - Quantification Prep & Read

1. Dispense PBS
2. Unseal plate
3. LabChip quantification
4. Seal plate
5. Store at 4 deg C

## Protocol Parameters

- Payloads & Reagents
- Bravo Stamp
- HiG Centrifuge
- Incubation & Storage

## Optimization Variables

The DoE matrix can span up to 24 conditions per protein, varying:

- **Lysate composition** (different E. coli extract formulations)
- **Temperature** (incubation temperature profiles)
- **Additives:**
  - Chaperones (for folding-challenged targets)
  - Disulfide-bond enhancers (for targets requiring disulfide bridges)
  - Cofactors (metal ions, coenzymes, prosthetic groups)
  - Other target-specific supplements

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Optimizing expression of difficult-to-express proteins
- Membrane protein expression screening
- Identifying optimal conditions for disulfide-bonded proteins
- Cofactor-dependent protein expression
- Systematic exploration of expression parameter space
- Finding the best formulation before scaling up production

````

<a id="resource-565ac210f404c3da"></a>

### `references/cell-free-protein-expression-validation.md`

<!-- embedded-resource: {"path":"references/cell-free-protein-expression-validation.md","encoding":"utf-8","bytes":2331,"sha256":"86118dd4d1646a401072549c655e3c37041a10d894f85ccde0da88382723657d"} -->
````markdown
# Cell Free Protein Expression Validation

**URL:** https://cloud.ginkgo.bio/protocols/cell-free-protein-expression-validation
**Service terms:** https://cloud.ginkgo.bio/terms/cfps-validation
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $39/sample
**Turnaround:** up to 10 days

## Overview

Fastest path from a protein sequence to a quantitative go/no-go readout on expression. Uses a proprietary reconstituted E. coli transcription-translation (cell-free protein synthesis, CFPS) system. Reactions complete in 4-16 hours. Designed for early-stage screening, novel construct evaluation, and rapid triage of candidate sequences before committing resources to downstream optimization or purification.

## Input

- **Sequence:** The protocol page currently links a CFPS `.xlsx` template for linear DNA; service terms request protein or DNA in FASTA. Download the current template and resolve the format with Ginkgo before submission.
- Sequences up to 1800 bp supported
- Specify replicates, linear DNA versus clonal plasmid synthesis, and known expression constraints.

## Output

- **Expression Confirmation:** Verification of target protein at expected molecular weight
- **Baseline Titer:** Initial quantitative yield measurement (mg/L)
- **Initial Purity:** Percentage of target protein vs. impurities, delivered with virtual gel images

## Automated Workflow

### Phase 1 - CFPS Reaction Setup & Incubation

1. Retrieve plates
2. Stamp DNA templates
3. Seal plate
4. Incubate shaking at 30 deg C

### Phase 2 - Quantification Prep

1. Dispense PBS diluent
2. Seal plate
3. Store at 4 deg C

### Phase 3 - LabChip Quantification

1. Unseal plate
2. LabChip quantification
3. Seal plate
4. Store at 4 deg C

## Protocol Parameters

- Payloads & Reagents
- Bravo Stamp
- HiG Centrifuge
- Incubation & Storage

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Screening candidate protein sequences for expressibility
- Go/no-go decisions before investing in optimization
- Evaluating novel constructs in a cell-free system
- Comparing expression levels across sequence variants

````

<a id="resource-2b19fe9fd40560bf"></a>

### `references/cfps-expression-purification-quantification.md`

<!-- embedded-resource: {"path":"references/cfps-expression-purification-quantification.md","encoding":"utf-8","bytes":2895,"sha256":"4dc1614008765cb6f1631ecf7d9152fc89caaa2d2bdd926a44d48dcc54d48f3e"} -->
````markdown
# Cell Free Protein Expression, Purification, and Quantification

**URL:** https://cloud.ginkgo.bio/protocols/cfps-expression-purification-quantification
**Service terms:** https://cloud.ginkgo.bio/terms/cfps-expression-purification
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $159/sample
**Turnaround:** up to 12 days
**Throughput:** Up to 88 constructs per run (1 column reserved for controls), 96-well format

## Overview

End-to-end automated cell-free expression, Strep-tag purification, and quantification of StrepII-tagged proteins, combining A280 yield with LabChip purity/size assessment. CFPS products are purified with magnetic beads on the Agilent Bravo, quantified by A280 on the BMG PHERAstar, then characterized on the Revvity LabChip. The catalog describes an 8-hour expression step while terms describe reactions typically completed within 20 hours; confirm the run-specific incubation rather than treating either as fixed.

## Input

- **DNA Input:** Linear DNA sequence (`.xlsx` template)
- **Tag Orientation:** N-terminal or C-terminal fusion (validated with C-terminal tags; success is protein-dependent)
- **Format:** Up to 88 constructs per run, 1 column of wells for controls

## Output

- **Expression Confirmation:** Verification of the target protein at the expected molecular weight
- **Baseline Titer:** Initial quantitative yield measurement (mg/L)
- **Initial Purity:** Percentage of target protein vs. impurities, delivered with virtual gel images
- **Purified concentration:** A280 eluate concentration in mg/mL with annotated CE-SDS data, QC report, and raw CSV files; do not conflate eluate concentration with reaction titer.

## Automated Workflow

### Phase 1 - CFPS Reaction Setup & Incubation

1. Retrieve plates from storage (HRB TundraStore)
2. Stamp DNA templates into CFPS reaction mix (Agilent Bravo 96)
3. Seal plate (Agilent PlateLoc)
4. Incubate shaking at 29-30 deg C (Thermo Cytomat)

### Phase 2 - Mag Bead Purification & Quantification

1. Dispense reagents and load samples (Biotek / Agilent)
2. Bind sample to beads (Bravo Shaker)
3. Wash beads (Agilent Bravo 96)
4. Elute purified protein (Agilent Bravo 96)
5. Transfer eluate to read plate (Agilent Bravo 96)
6. Read A280 & fluorescence (BMG PHERAstar)

### Phase 3 - LabChip Purity and Size Assessment

1. LabChip assessment (Revvity LabChip)
2. Seal plate (Agilent PlateLoc)
3. Store at 4 deg C (HRB TundraStore)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Purified yield plus purity/size profiling in one cell-free run
- Characterizing constructs before scale-up production
- Comparing titer and purity across sequence variants

````

<a id="resource-6103306b7ef4339a"></a>

### `references/cfps-strep-purification-thermal-shift.md`

<!-- embedded-resource: {"path":"references/cfps-strep-purification-thermal-shift.md","encoding":"utf-8","bytes":3084,"sha256":"b11588597a40786b872f67ea93a6e0068509172c53c99d1ea42247208080cd26"} -->
````markdown
# Protein Expression and Thermal Shift Assay

**URL:** https://cloud.ginkgo.bio/protocols/cfps-strep-purification-thermal-shift
**Service terms:** https://cloud.ginkgo.bio/terms/cfps-strep-purification-thermal-shift
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $159/sample
**Turnaround:** up to 12 days
**Throughput:** Up to 88 constructs per run (1 column reserved for controls)

## Overview

Combines cell-free protein expression, Strep-tag magnetic bead purification, and a Protein Thermal Shift Assay using SYPRO Orange into a single end-to-end workflow. Starting from a DNA template plate, the protocol expresses protein in a CFPS reaction, purifies the tagged product via Strep-Tactin magnetic beads, and characterizes thermal unfolding of the purified protein by extrinsic fluorimetry.

SYPRO Orange fluorescence tracks exposure of hydrophobic regions during a temperature ramp. The service reports **Tonset** and up to three apparent transitions (**TM1, TM2, TM3**) where callable. Compare variants under matched conditions and review thermograms and QC flags; multiple peaks alone do not establish which structural domains unfolded. This assay supports stability ranking, not binding-affinity measurement.

## Input

- **DNA Input:** Linear DNA sequence
- **Tag Orientation:** N-terminal or C-terminal fusion (validated with C-terminal tags; success is protein-dependent)
- **Format:** Up to 88 constructs per run, 1 column of wells for controls

## Output

- **Cell-Free Reaction:** 100 uL E. coli-based CFPS reaction per sample with process controls
- **Yield Quantification:** Absolute protein yield in eluate via A280, converted to mg/mL
- **Thermal Stability Measurement:** SYPRO Orange thermal shift in triplicate on purified eluate, reporting Tonset and up to three melting transitions (TM1, TM2, TM3) in deg C, where applicable
- **Reporting & Data:** PDF report with yield data, thermogram plots, called TM values, reaction condition metadata, and QC status

## Automated Workflow

### Phase 1 - CFPS Reaction Setup

1. Stamp DNA into CFPS mix (Agilent Bravo 96)
2. Incubate (Cytomat / Inheco)

### Phase 2 - Mag Bead Purification

1. Dispense reagents and load samples (Biotek / Agilent)
2. Bind sample to beads (Bravo Shaker)
3. Wash beads (Agilent Bravo 96)
4. Elute purified protein (Agilent Bravo 96)

### Phase 3 - Assay Plate Preparation

1. Transfer 1 uL SYPRO dye (Echo 525)
2. Stamp purified protein (Agilent Bravo 96)

### Phase 4 - Plate Sealing & Thermal Ramp

1. Seal plate (Agilent PlateLoc)
2. Execute melt-curve protocol (Bio-Rad CFX Opus thermal cycler)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Ranking protein variants by thermal stability (Tm/Tonset) directly from DNA
- Developability screening and stability-liability flagging
- Comparing domain unfolding across candidate libraries

````

<a id="resource-ece97b8163dc1908"></a>

### `references/cfps-strep-tag-purification-a280.md`

<!-- embedded-resource: {"path":"references/cfps-strep-tag-purification-a280.md","encoding":"utf-8","bytes":2458,"sha256":"a9be645bb2f5335d22b2e88b949e3d996a0292e87953f517831464fd3c121326"} -->
````markdown
# Cell Free Protein Expression with Strep-tag Purification and Yield via A280

**URL:** https://cloud.ginkgo.bio/protocols/cfps-strep-tag-purification-a280
**Service terms:** https://cloud.ginkgo.bio/terms/cfps-strep-tag-a280
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $149/sample
**Turnaround:** up to 11 days
**Throughput:** Up to 88 constructs per run (1 column reserved for controls), 96-well format

## Overview

End-to-end automated expression and purification of StrepII-tagged proteins in 100 uL CFPS reactions, followed by StreptactinXT magnetic bead purification and A280 quantification. The catalog mentions 20-hour expression and LabChip, but the service terms describe typical 4-16-hour reactions and promise A280 yield/reporting without a LabChip deliverable. Confirm incubation and readout scope in the order; choose the [A280 + LabChip tier](cfps-expression-purification-quantification.md) when purity/size data are required.

## Input

- **DNA Input:** Linear DNA sequence
- **Tag Orientation:** N-terminal or C-terminal Strep-II tag fusion (validated with C-terminal tags; success is protein-dependent)
- **Format:** Up to 88 constructs per run, 1 column of wells for controls

## Output

- **Yield Quantification:** A280 per well, converted to protein concentration (mg/mL) via the protein's molar extinction coefficient
- **Expression Confirmation:** Fluorescence signal relative to controls
- **Assay Quality Metrics:** Per-run quality summary with plate-level controls

## Automated Workflow

### Phase 1 - CFPS Reaction Setup

1. Stamp DNA into CFPS mix (Agilent Bravo 96)
2. Incubate (Cytomat / Inheco)

### Phase 2 - Mag Bead Purification

1. Dispense reagents and load samples (Biotek / Agilent)
2. Bind sample to beads (Bravo Shaker)
3. Wash beads (Agilent Bravo 96)
4. Elute purified protein (Agilent Bravo 96)

### Phase 3 - Detection & Quantification

1. Transfer eluate to read plate (Agilent Bravo 96)
2. Read A280 & fluorescence (BMG PHERAstar)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Purified-protein yield quantification from cell-free expression
- Screening Strep-tagged constructs before scale-up
- Comparing purified concentration across sequence variants

````

<a id="resource-81654d7029ed3169"></a>

### `references/echo-ms-cfps-detection.md`

<!-- embedded-resource: {"path":"references/echo-ms-cfps-detection.md","encoding":"utf-8","bytes":2245,"sha256":"135c9d326afb41116264d429ecdc8289322cd273c6a7770776ff1899c84345cf"} -->
````markdown
# Echo-MS Detection of Molecules from an Enzymatic Reaction (Cell Free)

**URL:** https://cloud.ginkgo.bio/protocols/echo-ms-cfps-detection
**Service terms:** https://cloud.ginkgo.bio/terms/echo-ms-cfps-detection
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Beta
**Price:** $44/sample
**Turnaround:** up to 13 days

## Overview

Fastest path from a protein sequence to a functional, quantitative readout on enzyme activity. Using a proprietary reconstituted E. coli transcription-translation (CFPS) system, Ginkgo expresses your enzyme of interest in 4-16 hours. A substrate or product is then added directly to the well and substrate conversion is measured by acoustic ejection mass spectrometry (Echo-MS), delivering a go/no-go signal without protein purification. Enzyme expression and Echo-MS are performed using the baseline Cell Free Protein Synthesis Master Mix.

To run this protocol, the relevant analyte/method must first be onboarded (see [echo-ms-method-onboarding.md](echo-ms-method-onboarding.md)).

## Input

- Enzyme DNA or AA sequence; contact Ginkgo for DNA sequences longer than 1800 bp
- Analyte CAS ID and expected substrate concentration
- Reaction timing/temperature constraints and per-well buffer, substrate, and cofactor conditions

## Output

- **Method summary**
- **Peak table** (substrate depletion and/or product formation)

## Automated Workflow

### Phase 1 - CFPS Expression

1. Express enzyme in CFPS master mix (4-16 h)

### Phase 2 - Enzymatic Reaction

1. Dispense molecule, buffers, reagents (Agilent Bravo 96)
2. Incubate under reaction conditions (Inheco)

### Phase 3 - Dilution and Echo-MS Detection

1. Prepare a standard curve in diluted CFPS matrix
2. Dilute reaction wells
3. Measure substrate/product by Echo-MS; interpret within the onboarded matrix and detection limits

## Ordering

- **Number of Samples:** configurable ($44/sample)
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Go/no-go enzyme activity screening without purification
- Detecting substrate depletion / product formation for biocatalysis
- High-throughput functional triage of enzyme variants

````

<a id="resource-655255dfaa29a575"></a>

### `references/echo-ms-method-onboarding.md`

<!-- embedded-resource: {"path":"references/echo-ms-method-onboarding.md","encoding":"utf-8","bytes":2820,"sha256":"d73d5e797dc8a70f45247514f1c6b26f37d7a24839e87ef88f61ff868f3d5a8a"} -->
````markdown
# Echo-MS Method Onboarding

**URL:** https://cloud.ginkgo.bio/protocols/echo-ms-method-onboarding
**Service terms:** https://cloud.ginkgo.bio/terms/echo-ms-onboarding
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $799/molecule
**Turnaround:** up to 3 weeks

## Overview

Echo-MS is an open-access, high-throughput mass spectrometry platform that eliminates the chromatography step. An acoustic liquid handler (Labcyte/Beckman Echo) ejects nanoliter droplets directly from a source plate into an open-port sampling interface connected to a mass spectrometer. Without a column to equilibrate, cycle times drop to 1-5 seconds per sample, enabling analysis of a full 384-well plate in ~2 hours (with replicates). Best suited for relative quantitation, screening, and titer assays where throughput matters more than chromatographic resolution.

This protocol onboards your analyte for future experiments: MS conditions (spray voltage, curtain gas, ion source settings) and ejection parameters (volume, interval, carrier solvent) are optimized, and a simple sample-prep protocol is established. Onboard a method here before running [echo-ms-cfps-detection.md](echo-ms-cfps-detection.md).

The terms scope this to relative quantitation in the CFPS matrix, not absolute
quantitation or analytes requiring chromatographic separation. A calibration curve
does not establish selectivity for unresolved interferents or a different matrix.

## Input

(Download Template)

- Molecule CAS ID
- Expected reaction and conversion amount
- Expected concentrations of substrates
- Reaction conditions (time sensitivities, buffers, pure/lysate)

## Output

For each molecule of interest:

- Echo-MS method and calibration curve in the Cell Free Protein Expression Matrix
- LOD + LOQ in the Cell Free Protein Expression Matrix
- Validation run and report
- Recommended next steps (e.g., sample-prep optimization) if method development was not successful

## Automated Workflow

### Phase 1 - In Silico Triage & Procurement

1. Intake and triage (Nebula Core)
2. Standard procurement (Nebula Core)

### Phase 2 - Method Development with CFPS Matrix

1. Establish standard solutions (Nebula Core)
2. Optimize MRM transitions (SciEx TripleQuad 6500+ / EchoMS)
3. Optimize EchoMS parameters (SciEx TripleQuad 6500+ / EchoMS)
4. Matrix validation (SciEx TripleQuad 6500+ / EchoMS)

## Ordering

- **Number of Molecules:** configurable ($799/molecule)
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Onboarding a small molecule/analyte for high-throughput Echo-MS screening
- Establishing calibration curves, LOD/LOQ in the CFPS matrix
- Prerequisite for Echo-MS enzymatic detection runs

````

<a id="resource-2d38c76daf4b8d48"></a>

### `references/ecoli-expression-purification-quantification.md`

<!-- embedded-resource: {"path":"references/ecoli-expression-purification-quantification.md","encoding":"utf-8","bytes":2676,"sha256":"dc5a3b7547860cbd56e47b01bc708bae79a1ad24f7ee07c141a570c1c5db494e"} -->
````markdown
# E. coli Protein Expression, Purification, and Quantification

**URL:** https://cloud.ginkgo.bio/protocols/ecoli-expression-purification-quantification
**Service terms:** https://cloud.ginkgo.bio/terms/ecoli-expression-purification-quantification
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $209/sample
**Turnaround:** up to 3 weeks
**Throughput:** Up to 96 constructs in parallel

The catalog says up to 3 weeks, while service terms state 15-20 business days from
DNA submission. Confirm scheduling in the accepted order.

## Overview

Fully automated, end-to-end service that takes DNA constructs from heat shock transformation through bacterial expression, cell lysis, magnetic His-tag (IMAC) bead purification, quantitative yield measurement by A280 absorbance, and LabChip-based purity and size assessment - all in a single unattended workflow. Instruments include the Agilent Bravo 96/384, BioTek MultiFlo, Inheco and Cytomat incubators, a Spark plate reader, and the Revvity LabChip.

## Input

- **Protein designs:** AA or DNA sequence submitted in CSV format
- **His-tag orientation:** N-terminal or C-terminal fusion; linker sequence (default GGGS if unspecified)
- **Known expression notes:** Disulfide bonds, cofactor requirements, toxicity concerns, or PTM needs

## Output

- **Yield Quantification:** A280 per well, converted to protein concentration (mg/mL) via the protein's molar extinction coefficient
- **Expression Confirmation:** Fluorescence signal relative to controls
- **Purity & Size Assessment:** LabChip-based purity percentage and apparent molecular weight per construct, with virtual gel images
- **OD culture growth data** reported per construct
- **Assay Quality Metrics:** Per-run quality summary with plate-level controls
- QC-flagged PDF results report plus downloadable raw CSV files

## Automated Workflow

Five phases coordinated across automated instruments:

1. **Transformation with LB recovery** (heat shock)
2. **Culture growth and harvest**
3. **Cell lysis**
4. **Magnetic bead IMAC purification with A280 yield readout** (BioTek MultiFlo, Agilent Bravo 96, Bioshake, Spark)
5. **LabChip purity / size assessment** (Revvity LabChip)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Bacterial expression with purified yield plus purity/size profiling in one run
- Characterizing up to 96 constructs before scale-up
- Producing and QC-ing His-tagged protein for downstream work

````

<a id="resource-ad831458b45da8d4"></a>

### `references/ecoli-minibinder-expression-histag-a280.md`

<!-- embedded-resource: {"path":"references/ecoli-minibinder-expression-histag-a280.md","encoding":"utf-8","bytes":2777,"sha256":"fc2c95d1cc06bde23649a5b04c83fb33ff7708fb53fd06e4d448a4e1114fdc6b"} -->
````markdown
# E. coli Minibinder Expression with His-tag Purification and Yield via A280

**URL:** https://cloud.ginkgo.bio/protocols/ecoli-minibinder-expression-histag-a280
**Service terms:** https://cloud.ginkgo.bio/terms/ecoli-minibinder-histag-a280
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $199/sample
**Turnaround:** up to 3 weeks
**Throughput:** Up to 96 constructs in parallel

## Overview

Fully automated, end-to-end service that takes designed minibinder candidates from heat shock transformation through bacterial expression, cell lysis, magnetic His-tag (IMAC) bead purification, and quantitative yield measurement by A280 absorbance - built to screen binder designs before scale-up. Instruments include the Agilent Bravo 96/384, BioTek MultiFlo, Inheco and Cytomat incubators, and a Spark plate reader.

## Input

- **Minibinder input:** AA or DNA sequence in CSV as specified by the intake text; the download is an E. coli `.xlsx` template. Inspect the current template and retain the requested fields when exporting.
- **His-tag orientation:** N-terminal or C-terminal fusion; linker sequence (default GGGS if unspecified)
- **Known expression notes:** Disulfide bonds, cofactor requirements, toxicity concerns, or PTM needs

## Output

- **Yield Quantification:** A280 per well, converted to protein concentration (mg/mL) via the protein's molar extinction coefficient
- **Expression Confirmation:** Fluorescence signal relative to controls
- **OD culture growth data** reported per construct
- **Assay Quality Metrics:** Per-run quality summary with plate-level controls
- QC-flagged PDF results report plus downloadable raw CSV files

## Automated Workflow

Four phases coordinated across automated instruments:

### Phase 1 - Transformation & Heat Shock Recovery

1. Pre-chill ATC (Inheco ATC 384)
2. Heat shock & cycle (Inheco ATC 384)
3. Add LB recovery media (Agilent Bravo 384)
4. Recovery incubation (Inheco)

### Phase 2 - Culture Growth & Harvest

### Phase 3 - Cell Lysis & Clarification

### Phase 4 - His-tag Purification & A280 Yield

1. Dispense PBS (BioTek MultiFlo)
2. Load sample onto beads (Agilent Bravo 96)
3. Binding incubation (Bioshake)
4. Wash beads (Agilent Bravo 96)
5. Elute protein (Agilent Bravo 96)
6. Read A280 (Agilent Bravo 96 + Spark)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Screening designed minibinder/binder candidates in E. coli before scale-up
- Parallel yield comparison across up to 96 binder designs
- Producing His-tagged binders for downstream characterization

````

<a id="resource-38a939313def5d32"></a>

### `references/ecoli-protein-expression-hibit.md`

<!-- embedded-resource: {"path":"references/ecoli-protein-expression-hibit.md","encoding":"utf-8","bytes":2427,"sha256":"17826f7f39150869830da647d6d4d3f8677f6f4de439f231389b1567c80fbfe2"} -->
````markdown
# E. coli Protein Expression with HiBiT Quantification

**URL:** https://cloud.ginkgo.bio/protocols/ecoli-protein-expression-hibit
**Service terms:** https://cloud.ginkgo.bio/terms/ecoli-hibit
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $79/sample
**Turnaround:** up to 3 weeks
**Throughput:** Up to 384 constructs per run

The catalog says up to 3 weeks, while service terms state 15-20 business days from
DNA submission. Confirm scheduling in the accepted order.

## Overview

Fully automated, end-to-end workflow for expressing and quantifying HiBiT-tagged proteins in E. coli. Heat shock transformation is followed by inoculation into lactose-based autoinduction media for target protein expression, then cell pelleting, detergent-based lysis, and HiBiT-based quantification. Results are reported as both raw and standard curve-normalized values, enabling quantitative comparison across up to 384 constructs per run.

## Input

- **Sequence input:** Protein or DNA in CSV, with HiBiT tag/linker and expression notes. The current page links a CFPS-named `.xlsx` file; verify that its fields cover this E. coli service before uploading.
- **HiBiT tag orientation:** N-terminal or C-terminal fusion (default GGGS linker if unspecified)

## Output

- **OD600 growth confirmation:** Per-well absorbance readings confirming bacterial growth prior to pelleting
- **HiBiT luminescence values:** Per-well bcRLU from BMG PHERAstar; preserve the supplied background-correction convention
- **Normalized expression estimate:** Semi-quantitative expression normalized to an on-plate HiBiT standard curve
- **QC report:** PDF with per-construct results, process control outcomes, and pass/fail status; raw CSV available

## Automated Workflow

1. **Transformation** (heat shock)
2. **Autoinduction expression** in lactose-based media
3. **Cell pelleting**
4. **Detergent-based lysis**
5. **HiBiT detection & luminescence read** (BMG PHERAstar)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Very high-throughput expressibility screening in E. coli (up to 384 constructs)
- Relative expression comparison across large construct sets
- Early triage before His-tag purification tiers

````

<a id="resource-db8c9ce9acba96f1"></a>

### `references/ecoli-protein-expression-histag-a280.md`

<!-- embedded-resource: {"path":"references/ecoli-protein-expression-histag-a280.md","encoding":"utf-8","bytes":2414,"sha256":"488070c9a4efd3ac227cbafb6dce84f443f505ef80211882581810af8941ba05"} -->
````markdown
# E. coli Protein Expression with His-tag Purification and Yield via A280

**URL:** https://cloud.ginkgo.bio/protocols/ecoli-protein-expression-histag-a280
**Service terms:** https://cloud.ginkgo.bio/terms/ecoli-histag-a280
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $199/sample
**Turnaround:** up to 3 weeks
**Throughput:** Up to 96 constructs in parallel

The catalog says up to 3 weeks, while service terms state 15-20 business days from
DNA submission. Confirm scheduling in the accepted order.

## Overview

Fully automated, end-to-end service that takes DNA constructs from heat shock transformation through bacterial expression, cell lysis, magnetic His-tag (IMAC) bead purification, and quantitative yield measurement by A280 absorbance - in a single unattended workflow. Instruments include the Agilent Bravo 96/384, BioTek MultiFlo, Inheco and Cytomat incubators, and a Spark plate reader.

## Input

- **Protein designs:** AA or DNA sequence submitted in CSV format
- **His-tag orientation:** N-terminal or C-terminal fusion; linker sequence (default GGGS if unspecified)
- **Known expression notes:** Disulfide bonds, cofactor requirements, toxicity concerns, or PTM needs

## Output

- **Yield Quantification:** A280 per well, converted to protein concentration (mg/mL) via the protein's molar extinction coefficient
- **Expression Confirmation:** Fluorescence signal relative to controls
- **OD culture growth data** reported per construct
- **Assay Quality Metrics:** Per-run quality summary with plate-level controls
- QC-flagged PDF results report plus downloadable raw CSV files

## Automated Workflow

Four phases coordinated across automated instruments:

1. **Transformation with LB recovery** (heat shock; Inheco ATC, Agilent Bravo 384)
2. **Culture growth and harvest**
3. **Cell lysis and clarification**
4. **Magnetic bead IMAC purification with A280 yield readout** (BioTek MultiFlo, Agilent Bravo 96, Bioshake, Spark)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Bacterial expression and purification of soluble proteins
- Parallel screening of up to 96 constructs for yield
- Producing His-tagged protein for downstream assays

````

<a id="resource-6c737b2269446241"></a>

### `references/fluorescent-pixel-art-generation.md`

<!-- embedded-resource: {"path":"references/fluorescent-pixel-art-generation.md","encoding":"utf-8","bytes":3305,"sha256":"4271120ebc561aae89805ab528d554f78a0131245eff93139f27e0d576148e05"} -->
````markdown
# Fluorescent Pixel Art Generation

**URL:** https://cloud.ginkgo.bio/protocols/fluorescent-pixel-art-generation
**Service terms:** https://cloud.ginkgo.bio/terms/pixel-art
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Beta
**Price:** $25/plate (Echo 1536 format)
**Turnaround:** up to 7 days

## Overview

Transforms a digital image into a living, fluorescent bacterial artwork printed on an agar omni-tray. Designs are created with the on-platform **Design Tool** (upload an image or paint freehand); the tool maps the artwork onto a curated palette of 7 fluorescent E. coli strains. Overnight cultures are prepared from frozen glycerol stocks, diluted, and dispensed onto selective LB-chloramphenicol agar plates via Echo acoustic liquid handling at 50 nL per spot. Plates are incubated at 30 deg C for 16 hours, then 4 deg C for 12 hours to stabilize colony morphology and fluorescence. High-resolution photographs are captured under UV illumination and delivered digitally via your Cloud Lab account.

## Input

- **Design:** Created in the Design Tool (upload an image or paint from scratch); the tool maps the artwork to the 7-color palette automatically
- Service terms specify PNG or SVG design files and plate orientation; the result is a digital photograph, not a promise to ship a living plate
- **Plate format:** Echo 1536 (32x48 wells, 1,536 dots). The catalog still labels Echo 6144 (64x96) as coming soon, although the Design Tool displays that format; confirm orderability and price before selecting it.
- **Mapping controls:** Adjust brightness, contrast, and saturation, or use the Enhance slider to optimize color mapping in one step

## Available Fluorescent E. coli Strains (7-color palette)

| Strain/Protein | Color |
|---|---|
| sfGFP | Green |
| mRFP1 | Red |
| mKO2 | Orange |
| Venus | Yellow-green |
| mTurquoise2 | Cyan |
| Electra2 | Blue |
| mScarlet-I | Scarlet |

## Output

- **Digital delivery:** High-resolution UV photographs (TIFF/JPEG) of the printed plate, delivered via your Cloud Lab account

## Automated Workflow

### Phase 1 - Source Plate Preparation

1. Shake source plate (Bioshake)
2. Centrifuge source plate (BioNex HiG)
3. Peel source plate (Azenta XPeel)

### Phase 2 - Acoustic Dispensing (per destination plate)

1. Peel destination seal (Azenta XPeel)
2. Echo hit-pick dispensing at 50 nL per spot (Beckman Echo 525)
3. Seal destination plate (Agilent PlateLoc)
4. Shake destination plate (Bioshake)
5. Centrifuge destination (BioNex HiG)
6. Store destination at 30 deg C (Thermo CytoMat, 16 hr incubation)

### Phase 3 - Source Storage

1. Seal source plate (Agilent PlateLoc)
2. Store source plate (Thermo CytoMat)

### Post-Processing

1. Transfer to 4 deg C for 12 hours (fluorescence stabilization)
2. UV illumination photography
3. Image processing and delivery

## Ordering

- Create or import your design in the [Design Tool](https://cloud.ginkgo.bio/art), then order directly from it ($25/plate, Echo 1536)
- Or start from a community design in the **Gallery** (https://cloud.ginkgo.bio/gallery)

## Use Cases

- Educational outreach and demonstrations
- Unique scientific art and gifts
- Conference displays and promotional materials
- Lab team celebrations
- Visualizing biological art concepts

````

<a id="resource-5676239899e79aa2"></a>

### `references/ivt-rna-synthesis-qpcr.md`

<!-- embedded-resource: {"path":"references/ivt-rna-synthesis-qpcr.md","encoding":"utf-8","bytes":2829,"sha256":"8090f8981168de25f489912b842a103d08c88cd14fdbdef9158f9b097cd7c288"} -->
````markdown
# IVT mRNA/circRNA Synthesis, SPRI Purification & qPCR Quantification

**URL:** https://cloud.ginkgo.bio/protocols/ivt-rna-synthesis-qpcr
**Service terms:** https://cloud.ginkgo.bio/terms/ivt-rna-synthesis-qpcr
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $99/sample
**Turnaround:** up to 12 business days (extended: up to 17 business days for longer or clonal DNA constructs)
**Throughput:** 384-well format throughout

## Overview

End-to-end automated RNA production and quantification pipeline ("data in / data out"). Submit DNA sequences via CSV; Ginkgo sources DNA synthesis from commercial providers (e.g., Twist), then runs PCR template prep, in vitro transcription (linear mRNA or circRNA), SPRI bead purification, and qPCR quantification.

**Note:** The circRNA pipeline is limited to Permuted Intron-Exon (PIE) with group I introns.
Other RNA classes such as guide RNA, siRNA, and tRNA are outside this service scope.

## Input

- **DNA Input:** Sequences submitted via the CSV template (select linear mRNA or circRNA mode)

## Output

- Purified RNA samples in 384-well format with qPCR quantification readout
- Spectrophotometric concentration and purity ratios (A260/A280, A260/A230) are available without a customer calibration standard
- RT-qPCR is relative by default; absolute **qPCR** quantification requires a customer-supplied standard with identity and concentration
- RNA integrity/fragmentation (including RIN-type assessment) is not measured

The turnaround clock begins at order acceptance after usable input is received;
commercial DNA synthesis lead time and shipping are excluded by the service terms.

## Automated Workflow

### Phase 1 - PCR Template Preparation

1. Transfer primers (Labcyte Echo)
2. Transfer templates (Labcyte Echo)
3. Stamp mastermix (Bravo 384)
4. PCR thermocycle (ATC384)

### Phase 2 - In Vitro Transcription

1. Stamp mastermix (Bravo 384)
2. IVT incubation (ATC384)
3. Stamp DNase mix (Bravo 384)
4. Circularization for circRNA (ATC384)

### Phase 3 - SPRI RNA Purification

1. Load decks with reagents (Bravo 384)
2. Magnetic bead purification (Bravo 384)
3. Unload decks (Bravo 384)

### Phase 4 - Quantify RNAs

1. Stamp RNAs (Bravo 384)
2. RNA yield / purity quantification (Lunatic)

### Phase 5 - Circularization Quantification

1. Echo qPCR setup (Labcyte Echo)
2. Stamp mastermix (Bravo 384)
3. Run RT-qPCR (CFX Opus)

## Ordering

- **Samples:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP (DNA sequences via CSV template)
- **Additional Details:** free-text field for special requirements

## Use Cases

- mRNA production for screening and assay development
- circRNA synthesis (PIE / group I intron designs)
- High-throughput RNA generation with purity/yield readouts

````

<a id="resource-53d0ba9b738f924c"></a>

### `references/minibinder-strep-tag-a280.md`

<!-- embedded-resource: {"path":"references/minibinder-strep-tag-a280.md","encoding":"utf-8","bytes":2229,"sha256":"59c1c3fdd85aa0a991b296749eeee74610d7a2b3544e35382ad0d4c0f1b029b1"} -->
````markdown
# Minibinder Expression with Strep-tag Purification and Yield via A280

**URL:** https://cloud.ginkgo.bio/protocols/minibinder-strep-tag-a280
**Service terms:** https://cloud.ginkgo.bio/terms/minibinder-strep-tag-a280
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $149/sample
**Turnaround:** up to 11 days
**Throughput:** Up to 88 constructs per run (1 column reserved for controls), 96-well format

## Overview

Automated cell-free expression of StrepII-tagged minibinders in 100 uL reactions, typically for 20 hours, followed by magnetic bead purification and A280 eluate quantification. The catalog also mentions LabChip, but the service terms list A280 yield and reporting without a LabChip deliverable. Confirm purity/size measurements separately; this service does not measure binding affinity.

## Input

- **DNA Input:** Linear DNA sequence
- **Tag Orientation:** N-terminal or C-terminal fusion (validated with C-terminal tags; success is protein-dependent)
- **Format:** Up to 88 constructs per run, 1 column of wells for controls

## Output

- **Yield Quantification:** A280 per well, converted to protein concentration (mg/mL) via the protein's molar extinction coefficient
- **Expression Confirmation:** Fluorescence signal relative to controls
- **Assay Quality Metrics:** Per-run quality summary with plate-level controls

## Automated Workflow

1. Express the tagged construct in CFPS.
2. Capture on Strep-tag affinity magnetic beads, wash, and elute.
3. Quantify purified eluate by A280 and review plate controls.

The catalog's instrument diagram instead shows CFPS, dilution, and LabChip without
the purification step. Use the confirmed service scope above for planning and ask
Ginkgo to resolve this diagram inconsistency before execution.

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Screening designed minibinder/binder candidates before scale-up
- Rapid purified-yield comparison across binder designs
- Cell-free triage of de novo designed proteins

````

<a id="resource-c923cab00009dc63"></a>

### `references/pichia-protein-expression-labchip.md`

<!-- embedded-resource: {"path":"references/pichia-protein-expression-labchip.md","encoding":"utf-8","bytes":2490,"sha256":"bf37a1088e996625079da968373c1f4707d77aa9508a88ff4a72aa72b18b05ab"} -->
````markdown
# Pichia Protein Expression Validation (LabChip)

**URL:** https://cloud.ginkgo.bio/protocols/pichia-protein-expression-labchip
**Service terms:** https://cloud.ginkgo.bio/terms/pichia-protein-expression-validation
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Ginkgo Certified
**Price:** $89/sample
**Turnaround:** up to 4 weeks
**Throughput:** Up to 96 constructs per run

## Overview

End-to-end automated workflow using Ginkgo's proprietary *Pichia pastoris* strains to express and characterize secreted proteins. Strains progress through three sequential preculture and production fermentation stages (multi-stage fed-batch-style growth). Secreted protein expression is quantified by size and purity via microfluidic capillary electrophoresis (LabChip). Useful for targets that express better in a eukaryotic secretion system than in E. coli or cell-free.

## Input

- **Sequence input:** AA or DNA in CSV per service terms, with known expression constraints. The page labels its template `.xlsx`, but its download URL ends in `.csv`; inspect the downloaded format rather than renaming the extension.

## Output

- **Expression Confirmation:** Verification of the target protein at the expected molecular weight
- **Yield estimate:** Reference-standard estimate (ug/mL) above the detection limit; absolute yield is not guaranteed
- **Initial Purity:** Percentage of target protein vs. impurities, delivered with virtual gel images
- Results reported as protein size (kDa), purity (%), and relative concentration, with growth/QC context; use these for comparative expression ranking

## Automated Workflow

1. **Transformation** using 384-well plates
2. **Multi-stage fermentation** (three sequential preculture and production stages, fed-batch-style growth)
3. **Supernatant harvest** by high-speed centrifugation
4. **Quantification Prep** - dispense PBS diluent (BioTek MultiFlo), seal (Agilent PlateLoc), store at 4 deg C (HRB TundraStore)
5. **LabChip protein quantification** (size, purity, relative concentration)

## Ordering

- **Number of Proteins:** configurable
- **Number of Replicates:** configurable
- **File Upload:** CSV, Excel, FASTA, TXT, PDF, ZIP
- **Additional Details:** free-text field for special requirements

## Use Cases

- Expressing secreted/eukaryotic proteins that are difficult in E. coli or cell-free
- Validating expressibility in *Pichia pastoris* before scale-up
- Size/purity profiling of secreted targets

````

<a id="resource-c02fa31f2199f58f"></a>

### `references/plate-reader-assay-onboarding.md`

<!-- embedded-resource: {"path":"references/plate-reader-assay-onboarding.md","encoding":"utf-8","bytes":1377,"sha256":"34e701fd5c279240e6b00d059579305afa758fc51584112b8133914291806d52"} -->
````markdown
# Plate Reader Assay Onboarding

**URL:** https://cloud.ginkgo.bio/protocols/plate-reader-assay-onboarding
**Service terms:** https://cloud.ginkgo.bio/terms/plate-reader-assay-onboarding
**Reviewed:** 2026-09-30
**Catalog estimate:** $399/assay; up to 4 weeks; Ginkgo Certified

## Scope

Transfers an existing assay through one development iteration and one qualification
run. The catalog mentions absorbance and luminescence, but the detailed workflow
and terms restrict the service to a single fluorescence readout. Confirm support
for the requested mode before ordering.

- 96-well format; Mix -> Incubate -> Read with one incubation condition.
- One varied factor, 2-6 levels, at least two replicates per level.
- Endpoint or kinetics up to one hour; no true time-zero measurement or inline injection.

## Input and output

Download the current intake workbook from the protocol page. Complete its
Conditions, Reaction Components, and Varied Levels tabs with optics, gain strategy,
volumes, buffer, incubation, reagent sources, standards, controls, and acceptance
criteria. Confirm reader compatibility and procurement lead time.

Ginkgo supplies raw RFU CSV data, per-level precision, control metrics, and execution
QC. The customer determines whether the assay meets its scientific acceptance
criteria; Ginkgo's execution QC is not a biological pass/fail certification.

````

<a id="resource-cdba11addd41206b"></a>

### `references/spr-target-onboarding.md`

<!-- embedded-resource: {"path":"references/spr-target-onboarding.md","encoding":"utf-8","bytes":2883,"sha256":"d14223aaf1e92f10333baec2356c43d02843493206e696999818288fc0e5453c"} -->
````markdown
# SPR Target Onboarding

**URL:** https://cloud.ginkgo.bio/protocols/spr-target-onboarding
**Service terms:** https://cloud.ginkgo.bio/terms/spr-target-onboarding
**Reviewed:** 2026-09-30; prices and turnaround below are catalog estimates.
**Status:** Beta
**Price:** $1,399/target
**Turnaround:** up to 4 weeks

> **Launch offer:** Terms restrict the credit to successful qualification and the first binding run against the same target lot; it expires 12 months after qualification. Confirm availability and the accepted order's terms.

## Overview

Qualifies a target on the Cloud Lab SPR (surface plasmon resonance) catalog for kinetic profiling against your binder candidates. Ginkgo procures the target and reference binder, selects capture chemistry, validates immobilization and surface activity on the Nicoya Alto, scouts regeneration conditions, and releases a qualified method to the catalog. Once onboarded, the target can be used in downstream kinetics/binding assay runs.

Onboarding does not screen the customer's binder library. Confirm the target's live
qualification status and availability of the separate binding service; a queued or
in-progress target is not qualified. The current launch scope uses commercial
target/reference-binder standards and starts downstream screening with minibinders.

## Input

(Use the provided `.xlsx` template; list each target on its own row for multi-target orders.)

- Target catalog number (vendor + SKU)
- Reference binder catalog number (vendor + SKU)
- Target metadata (MW, oligomeric state, sensitivities)
- Buffer preferences, if any
- Usable capture handle or amine-coupling requirement; reference-binder affinity if known
- Use approved vendors/SKUs or request vendor qualification; customer-supplied target/binder material is outside the launch scope

## Output

- Validated capture method and surface conditions
- Recommended assay parameters for downstream kinetics runs
- Qualification report with pass/fail call and remediation if needed

## Automated Workflow

### Phase 1 - Intake & Procurement

1. Catalog number intake (Nebula Core)
2. Vendor procurement (Nebula Core)

### Phase 2 - Surface Setup & Validation

1. Capture chemistry selection (project scientist)
2. Test immobilization (Nicoya Alto)
3. Surface activity check (Nicoya Alto)
4. Regeneration scouting (Nicoya Alto)

### Phase 3 - Qualification & Release

1. Qualification record (LIMS)
2. Release to catalog (project scientist)

## Ordering

- **Number of Targets:** configurable ($1,399/target)
- **File Upload:** `.xlsx` only (use the provided template)
- **Additional Details:** free-text field for special requirements

## Use Cases

- Preparing a target for SPR kinetic profiling of binder candidates
- Establishing capture/regeneration conditions before binding campaigns
- Onboarding a target ahead of antibody/minibinder affinity screening

````
