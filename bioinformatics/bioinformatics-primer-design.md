---
name: bioinformatics-primer-design
description: "Designs and audits PCR and RT-qPCR primers with Primer3, explicit thermodynamic conditions, reference-based off-target amplification searches, and traceable sequence coordinates. Use for designing primer pairs, checking existing primers, exon-junction or isoform-specific assays, variant masking, cloning tails, multiplex compatibility, and interpreting Primer-BLAST results. Includes bounded local in-silico PCR and BLAST screening; distinguishes computational candidates from experimentally validated assays."
relations: "bioinformatics-biopython, bioinformatics-genomic-coordinates, bioinformatics-pysam"
metadata:
  category: "bioinformatics"
  display-name: "Primer design and specificity"
  source-file: "bioinformatics/bioinformatics-primer-design.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Designs and audits PCR and RT-qPCR primers with Primer3, explicit thermodynamic conditions, reference-based off-target amplification searches, and traceable sequence coordinates."
---

# Primer design and specificity

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-primer-design --output /tmp/bioinformatics-primer-design-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Produce candidate oligos in 5-prime-to-3-prime orientation, with the exact template,
chemistry, intended products, and search scope behind each conclusion. Calculate
sequence-dependent quantities with the supplied tools. A familiar gene name, good
Primer3 penalty, or a single BLAST alignment cannot establish primer specificity.

## Choose the workflow

| Request | Start here |
| --- | --- |
| New genomic PCR or RT-qPCR pair | Define the assay and reference; design; assess thermodynamics; screen products. |
| Check an existing pair | Prepare pair TSV; assess both full oligos and annealing cores; screen with explicit intended coordinates. |
| Exon junction, transcript isoform, allele discrimination | Read [design-workflows.md](#resource-faa1470c1248b46d); supply sequence annotation before imposing constraints. |
| Cloning/adaptor-tailed primers | Design annealing cores, append declared 5-prime tails, reassess full oligos, reconstruct the final product. |
| Multiplex panel | Enable `--multiplex` in both thermodynamics and specificity tools to assess oligo interactions and cross-pair products. |
| Degenerate, bisulfite, probe, or modified-base assay | Use the specialized workflow in [design-workflows.md](#resource-faa1470c1248b46d); the bundled ordinary-DNA model is insufficient. |

The local tooling supports paired primers with unambiguous ACGT cores. Advanced assay
types have substantive design and validation guidance, but are not silently reduced
to ordinary PCR. This skill designs assays; expression normalization, experimental
diagnostic validation, and guide-RNA design are separate tasks.

## Establish the assay contract

Obtain what changes the result; use explicit provisional assumptions for an exploratory
design, and identify them in the report:

- **Purpose and template:** genomic DNA, cDNA, plasmid, or another defined substrate;
  target organism, accession **with version**, assembly/transcript release, strand,
  desired isoforms, and product-size range. Name wanted and unwanted templates.
- **Sequence evidence:** local FASTA plus source/retrieval date and its SHA-256 hash.
  A locus excerpt uses local coordinates; record its mapping to the full reference.
  Include relevant paralogs, pseudogenes, alternate contigs, transcript isoforms,
  vector backbone, and host sequence in the appropriate screen.
- **Reaction conditions:** polymerase/buffer, monovalent salt, total divalent salt,
  total dNTP, and oligo concentrations. Primer3 uses mM for salts/dNTP and nM for DNA.
  Record the initial reaction concentration separately from Primer3's effective
  annealing-oligo concentration parameter. Engine defaults are assumptions.
- **Constraints:** target interval, allowed/excluded binding regions, junctions,
  variant exclusions and their source, fixed primers, tails, or multiplex membership.
  Do not guess exon boundaries or silently substitute another assembly.
- **Definition of an acceptable result:** relevant off-target references, amplicon
  lengths, mismatch search limits, controls, and experimental validation appropriate
  to the assay. There is no universal thermodynamic cutoff that validates all PCRs.

Use [input-contract.md](#resource-c90e988207c3cff4) for file schemas and coordinate
examples. Copy [assay-report-template.md](#resource-89ae18eb0e757ad0) into the
analysis directory to collect evidence. Reference retrieval may be manual or through
an established sequence API; preserve accession/version and verify the returned
sequence. The supplied scripts use local files and do not submit sequences online.

## Install and verify

Set `SKILL_DIR` to this skill's actual installed directory. Work in a separate analysis
directory so environments, reference databases, and results do not enter the skill.

```bash
uv venv --python 3.13 .venv-primer
uv pip install --python .venv-primer/bin/python -r "$SKILL_DIR/assets/requirements.txt"
.venv-primer/bin/python "$SKILL_DIR/scripts/design_primers.py" --help
```

Use the environment's `Scripts/python.exe` on Windows. The design/thermodynamic
examples target primer3-py **2.3.1**, tested with Python **3.13**. For the optional
BLAST engine, install NCBI BLAST+ from its official distribution and check:

```bash
blastn -version
makeblastdb -version
```

Local integration checks also exercise BLAST+ 2.17.0; other releases require checking
their output and search behavior before claiming equivalent coverage.

Read [sources.md](#resource-d7a433b4d70f9913) when updating dependencies or API assumptions.
The scripts record engine versions and effective settings in their JSON reports.

## 1. Design candidates

For an initial functional demonstration, use the bundled synthetic sequence. It is
nonbiological example input, not an experimentally validated assay:

```bash
.venv-primer/bin/python "$SKILL_DIR/scripts/design_primers.py" \
  --template "$SKILL_DIR/assets/demo-template.fasta" \
  --preset qpcr --config "$SKILL_DIR/assets/qpcr-config.json" \
  --output design.json --pairs-out pairs.tsv --expected-out expected.tsv
```

For actual work, substitute the reviewed target FASTA and constraints. A multi-record
FASTA requires `--record` with its exact ID. The `pcr` preset requests 100–1000 bp;
`qpcr` requests 70–200 bp. Override these starting ranges in the configuration.
The example overrides its range to 90–180 bp and includes a specific target interval.
Multiple `SEQUENCE_TARGET` intervals are alternatives: Primer3 flanks at least one.
To require coverage of every interval, supply one enclosing target and verify the
returned product; separate assays require separate design runs.

The tool:

- Passes validated `sequence_args` and `global_args` to Primer3. Unsupported or
  misspelled tags fail rather than silently changing the task.
- Converts ambiguous template positions to `N` and forbids ambiguous primer bases.
  It does not interpret lowercase sequence as a repeat mask; use explicit exclusions.
- Optionally imports `--mask-bed` exclusions in **the supplied template's coordinates**.
  Use BED intervals for variant/repeat masking only after validating the reference
  mapping; it does not infer allele frequencies or convert arbitrary VCFs.
- Verifies returned forward and reverse sequences against the template and checks
  product lengths. Primer3's right-primer position is converted into a half-open
  binding interval; the reverse primer is already in ordering orientation.
- Optionally appends `--forward-tail` and `--reverse-tail` to cores. The design score
  and core Tm do not include those tails; step 2 checks complete oligos.

Inspect `engine_explanations` when no candidates are found. Change a biologically
justified constraint and rerun; do not silently relax all constraints or return an
invented sequence. Preserve previous reports when comparing parameter choices.

`expected.tsv` describes intended products **on the design template**. If screening
another reference, map these coordinates to its exact record IDs and orientation.
A cDNA product cannot be relabeled as a genomic interval across introns.

## 2. Assess thermodynamics

Use the **same chemistry as the design**. The following explicit values match the
bundled design defaults; replace them together when the actual conditions differ:

```bash
.venv-primer/bin/python "$SKILL_DIR/scripts/check_thermodynamics.py" \
  --pairs pairs.tsv --mv-conc 50 --dv-conc 1.5 --dntp-conc 0.6 \
  --dna-conc 50 --temp-c 37 --output thermodynamics.json
```

The report contains core Tm, core and full-oligo hairpins/homodimers, full-oligo
heterodimers, self 3-prime end stability, and both directional inter-oligo 3-prime
end-stability calculations. Delta-G and
delta-H are reported in kcal/mol; delta-S in cal/(mol K). `--temp-c` controls the
temperature for delta-G, **not** a recommended PCR annealing temperature.

If design used different Tm/salt models, also set `--tm-method` and
`--salt-corrections-method` to match; see the mapping in the input contract.

For a panel, add `--multiplex` to examine all unordered oligo combinations, including
forward/forward and reverse/reverse between different pairs. Distinguish a panel to
be combined from alternative candidates that will be tested separately.

Read [thermodynamics.md](#resource-029d57a149f0b266) before interpreting these
values. Full oligos longer than 60 bases are reported as unresolved; they are never
silently truncated. Modified bases and degenerate mixtures require a suitable model.
Thermodynamic predictions support ranking and experimental planning, not a blanket
claim of primer quality.
Nonfinite Tm or a Tm at/below absolute zero is rejected as a calculation/input
failure; such a result must not be ranked as an ordinary low-Tm primer.

## 3. Screen amplification products

Read [specificity.md](#resource-de2e9252606e8e66) before making a specificity claim.
Search each primer on both strands and pair inward-facing binding sites. A binding
hit alone is not an amplicon; absence of a reported hit is not proof of absence.

### Exhaustive bounded local search

```bash
.venv-primer/bin/python "$SKILL_DIR/scripts/screen_specificity.py" \
  --pairs pairs.tsv --reference "$SKILL_DIR/assets/demo-template.fasta" \
  --expected expected.tsv --engine exhaustive \
  --min-product 40 --max-product 1000 --max-mismatches 2 \
  --three-prime-bases 5 --max-three-prime-mismatches 0 \
  --output specificity.json
```

This enumerates full-length, ungapped binding sites in a **bounded local reference**
and checks F/R, R/F, F/F, and R/R products for each pair. Reference ambiguity is
treated conservatively as unresolved sequence; it cannot establish a clean result.
The mismatch limits are a search model, not a validated polymerase discrimination
rule. Tight 3-prime thresholds can exclude amplifiable mismatched sites; broaden
the search when evaluating that uncertainty.

Use `--circular RECORD_ID` for a circular molecule. Wrapped products use canonical
start coordinates and unwrapped ends greater than the reference length; only
products spanning at most one molecule are considered. Caps on comparisons, hits,
and products prevent unbounded work; hitting a cap makes the result incomplete.

### BLAST-assisted local search

```bash
.venv-primer/bin/python "$SKILL_DIR/scripts/screen_specificity.py" \
  --pairs pairs.tsv --reference "$SKILL_DIR/assets/demo-template.fasta" \
  --expected expected.tsv --engine blast \
  --min-product 40 --max-product 1000 --max-mismatches 2 \
  --three-prime-bases 5 --max-three-prime-mismatches 0 \
  --output specificity-blast.json
```

The script builds a temporary local BLAST database, runs short-query alignment,
rechecks complete primer-length candidate sites, and records commands and versions.
It checks configured hit limits and tool failures. BLAST discovery is heuristic:
successful execution and unsaturated limits do not establish exhaustive coverage.
The reference is loaded in memory; plan memory and search bounds for large genomes.
The small example verifies execution, not human-genome sensitivity or scalability.

For broader public-reference screening, follow the official NCBI Primer-BLAST
workflow in [specificity.md](#resource-de2e9252606e8e66), choosing the organism,
database, intended templates, maximum product length, and mismatch policy deliberately.
Submitting a sequence sends it to NCBI; keep local-only work local. Primer-BLAST
is not a documented REST API implemented by these scripts.

### Interpret the result

- `potential_off_target`: inspect every unexpected product, including its orientation,
  length, mismatch positions, and reference identity; redesign or justify its relevance.
- `intended_target_not_found`: resolve mapping, reference, sequence, and search problems
  before drawing specificity conclusions.
- `no_expected_target`: results are a product inventory, without a target-specific
  conclusion. Supply all intended product intervals for the assay.
- `incomplete`: reference uncertainty, resource limits, or failed computation leaves
  the conclusion unresolved. Inspect the reported reason and repeat appropriately.
- `no_off_target_found_within_search_scope`: state the exact reference and search
  model. Check the report's exhaustive/heuristic flags; this is not empirical validation.

For a multiplex reaction, add `--multiplex` to the specificity command as well as
the thermodynamics command. The specificity tool then searches every cross-pair
oligo combination, retaining the original oligo identities and tails. It treats
cross-pair products as unintended; intentionally shared-primer designs require
explicit standalone combinations with reviewed expected products. The
`--max-panel-combinations` cap defaults to 10,000 and is checked before expansion.
Thermodynamic `--multiplex` checks structures; specificity `--multiplex` checks
reference products. Both are necessary for this panel assessment.

## 4. Validate the assay and deliver evidence

Select candidates using assay purpose, coverage, specificity evidence, and chemistry,
not just the lowest Primer3 penalty. Preserve multiple candidates when uncertainty
remains. Follow [design-workflows.md](#resource-faa1470c1248b46d) for the relevant
experimental checks: expected product identity/size, negative and no-template controls,
genomic contamination controls for RT-qPCR, and efficiency/dynamic-range assessment
when quantification is intended. A single melt peak alone does not prove identity.

Deliver the completed [report template](#resource-89ae18eb0e757ad0), pair TSV,
design/thermodynamic/specificity JSON, and source manifest. Include:

1. Exact ordering sequences, separated annealing cores and tails, primer lengths,
   intended product coordinates/size, and any relevant transcript/junction mapping.
2. Chemistry and model settings; engine versions; reference accession/release, source,
   retrieval date, and file hashes; explicit exclusions and rationale.
3. Intended and potential unintended products; uncertainty from unknown bases,
   incomplete references, heuristic searches, caps, and unsupported assay chemistry.
4. Experimental evidence actually obtained, outstanding validation, and the reason
   for each recommended candidate. Label untested candidates accurately.

## Validation and limits of this implementation

The repository suite at `tests/primer-design/` exercises actual Primer3 calculations,
orientation and coordinate reconstruction, masking, tails, concentration handling,
off-target product geometry, mismatch/ambiguity behavior, failure states, and local
BLAST integration when its executables are installed. Synthetic fixtures establish
software behavior; they do not validate a biological assay or prove genome-wide recall.

Tools return 0 when their computation completes, 1 for a completed design with no
candidates or incomplete long-oligo thermodynamics, and 2 for invalid input or tool
failure. Read the JSON scientific status even after exit 0: finding an off-target is
a successfully completed calculation. See the input contract for screen-specific exits.


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ and primer3-py 2.3.1 for design and thermodynamics. Local exhaustive screening uses the standard library; BLAST screening additionally needs blastn and makeblastdb on PATH. Network access is needed only for installation, reference retrieval, or external Primer-BLAST.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/assay-report-template.md`](#resource-89ae18eb0e757ad0)
- [`assets/demo-template.fasta`](#resource-ea45679191d899df)
- [`assets/qpcr-config.json`](#resource-18638afa1b365d79)
- [`assets/requirements.txt`](#resource-eb7353e466276466)
- [`references/design-workflows.md`](#resource-faa1470c1248b46d)
- [`references/input-contract.md`](#resource-c90e988207c3cff4)
- [`references/sources.md`](#resource-d7a433b4d70f9913)
- [`references/specificity.md`](#resource-de2e9252606e8e66)
- [`references/thermodynamics.md`](#resource-029d57a149f0b266)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/_specificity.py`](#resource-ef4e337de9066602)
- [`scripts/check_thermodynamics.py`](#resource-e7419c1d67236753)
- [`scripts/design_primers.py`](#resource-1a3af2f207ae54e2)
- [`scripts/screen_specificity.py`](#resource-12c5e0e03e9d622a)

<a id="resource-89ae18eb0e757ad0"></a>

### `assets/assay-report-template.md`

<!-- embedded-resource: {"path":"assets/assay-report-template.md","encoding":"utf-8","bytes":2440,"sha256":"62f3a9a292b7c176425a4a4c4ee10b45acd7bc1217bea33d6fd492f0cbd7bf1b"} -->
````markdown
# Primer design evidence report

## Assay and intended conclusion

- Purpose, template type, organism, and intended target/isoforms:
- Intended and explicitly excluded products:
- Product-size requirement and reason:
- Current evidence level: computational candidate / experimental results available:

## Reference manifest

| File | Source URL/accession.version | Assembly/transcript release | Retrieval date | SHA-256 | Scope and limitations |
| --- | --- | --- | --- | --- | --- |

Record local-to-reference coordinate mapping, strand, circularity, and annotation source.
Record variant/repeat mask source, release, thresholds, and coordinate transformation.

## Reaction and design assumptions

- Polymerase and buffer formulation:
- Monovalent / total divalent / total dNTP concentrations (mM):
- Initial reaction primer concentration (nM):
- Primer3 effective annealing-oligo concentration (nM) and rationale:
- Design constraints, engine versions, and report paths:
- Assumptions requiring confirmation:

## Candidate oligos

| Pair | Role | Annealing core 5′→3′ | 5′ tail | Full order sequence 5′→3′ | Core Tm / conditions | Binding interval |
| --- | --- | --- | --- | --- | --- | --- |

State coordinate convention and reference ID. Do not reverse-complement a returned
reverse-primer ordering sequence again. Include intended product sequence/length and,
for tailed assays, the separately reconstructed final product.

## Specificity evidence

| Pair | Intended products recovered | Potential unintended products | Search engine/reference | Search limits/completeness | Decision and reason |
| --- | --- | --- | --- | --- | --- |

Include FF/RR as well as FR products, 3′ mismatch positions, unknown-base regions,
cap saturation, and heuristic limitations. For multiplex, include cross-pair products.

## Thermodynamic evidence

Record core Tm, full-oligo hairpins and dimers, directional 3′ interactions, chemistry,
temperature for delta-G, unsupported calculations, and relevant panel interactions.
Explain assay-specific ranking; do not invent universal pass thresholds.

## Experimental checks and final recommendation

- Product identity/size evidence and relevant controls:
- Quantitative assay efficiency, dynamic range, and precision when applicable:
- Findings supporting each selected candidate:
- Unresolved questions and next validation steps:
- Output files, hashes, and upstream method citations:

````

<a id="resource-ea45679191d899df"></a>

### `assets/demo-template.fasta`

<!-- embedded-resource: {"path":"assets/demo-template.fasta","encoding":"utf-8","bytes":577,"sha256":"a0d8982da90dba6608b40c10d48b4380eae5d815c36583a546b3eeef01dfd40c"} -->
````text
>synthetic_target reproducible nonbiological demonstration; seed 717
CCCTCAAGAGTAGTCGTTATCACAACGCCACATTGATTTAGAAAGACAAGTCGGATATAGTCAACTTGCT
ATGCTATATAGTATTCACAAGGCATTGCTCCAGAGGCTATCGATTATAGTATAAGTCGCCGAAGAGTACC
TAGTTTGGTGCTAGAAAGGCGCTAAGCTGATGGGGAATCCTTCGCCTCCGTGACGCTAGATGCAACTATA
ATCACAAATAATCCATGCCCGATCATGGCAGGACCCCGAACTCTTGACACAGCCTGGACGCTCTTACGGA
ATATCGTTGAGGAATTAACCGAGCCATGCGGTAAGACATGGAACAAGACGCAGAGACCTCCTTAAATGGC
GACCTCAAAACCGCGAACGTAGTCCTAGGTGTGGTTTTGTATGGATCCAATCGCCGTGAACTGATTAAAA
CAACCTGGCAATCATAATAGGTAATCCGCTCCAACCTTGTCTTGGCACGAGGACTTGTCCCTGCCATGGT
GTTGATTACT

````

<a id="resource-18638afa1b365d79"></a>

### `assets/qpcr-config.json`

<!-- embedded-resource: {"path":"assets/qpcr-config.json","encoding":"utf-8","bytes":233,"sha256":"eba6ae9ab645501a429aaa2178d31bb81f6b0890061a6bcc3ea684f6d71bfe0e"} -->
````json
{
  "sequence_args": {
    "SEQUENCE_TARGET": [
      [
        235,
        30
      ]
    ]
  },
  "global_args": {
    "PRIMER_PRODUCT_SIZE_RANGE": [
      [
        90,
        180
      ]
    ],
    "PRIMER_NUM_RETURN": 3
  }
}

````

<a id="resource-eb7353e466276466"></a>

### `assets/requirements.txt`

<!-- embedded-resource: {"path":"assets/requirements.txt","encoding":"utf-8","bytes":18,"sha256":"869df4503af0601aab43e7c177486df03b249da308934ed4ccc656b611824bdf"} -->
````text
primer3-py==2.3.1

````

<a id="resource-faa1470c1248b46d"></a>

### `references/design-workflows.md`

<!-- embedded-resource: {"path":"references/design-workflows.md","encoding":"utf-8","bytes":10570,"sha256":"75057ee4eed7866f530ed342ae2fd8bdc8cf103447e8f618774d8d3ca22b27ba"} -->
````markdown
# Assay-specific design workflows

Documentation checked: 2026-10-01. These are design and review procedures. The
bundled tools automate ordinary DNA-primer design, thermodynamics, and bounded
local-reference screening; they do not implement every specialized assay below.

## Define success before choosing sequences

Write a design brief with:

- Assay purpose: genomic PCR, RT-PCR/RT-qPCR, cloning, genotyping, or another named
  assay; biological material and expected background DNA.
- Intended target set: one locus, one transcript, several named isoforms, or all
  members of an explicitly listed set. A gene symbol alone is insufficient.
- Reference identity: accession **with version**, assembly and annotation release,
  strand, extraction coordinates, FASTA checksum, and reference retrieval date.
- Desired product interval, region that must be contained in the product, regions
  primers must avoid, and any fixed primer or required junction.
- Polymerase/master mix, known reaction chemistry, available empirical validation,
  and constraints imposed by the downstream method.

Keep defaults provisional when chemistry is unknown. Do not translate a missing
reference or ambiguous target into a made-up sequence. Acquire the sequence or
provide the unfinished design specification and the missing inputs.

## Ordinary genomic PCR

1. Extract the target with enough flanking sequence for alternative binding sites.
   Retain its mapping to the full reference; template-local coordinates are not
   chromosome coordinates.
2. Mark low-confidence sequence, repeats, and relevant population/sample variants
   as exclusions when their avoidance is part of the assay specification.
3. Design several candidates with explicit product and primer constraints. Inspect
   rejection reasons if none return; relax one justified constraint at a time and
   record each change.
4. Verify both synthesized primer sequences against the template, their inward
   orientation, and the entire expected product. Include primer-binding sites in
   the product length.
5. Screen against the broader reference and expected background. A successful
   design on a small extracted window establishes no genome-wide specificity.
6. Retain at least one alternative pair at different sites when feasible. Rank
   acceptable candidates by assay priorities, not solely by Primer3 penalty.

Keep intended product size distinct from the maximum unintended-product size
screened. Search for plausible off-target products outside the intended design
range as well. See [specificity.md](specificity.md).

## RT-PCR and RT-qPCR

Choose **transcript-specific**, **gene-level**, or **explicit multi-transcript**
detection before designing. Enumerate intended and excluded transcript accessions;
check that the selected annotation actually contains the junction of interest.

An exon-junction primer can reduce genomic amplification, but its binding site must
be checked against genomic DNA and processed pseudogenes. A pair in different
exons instead relies on intervening genomic structure; short introns can still
produce genomic products. Test the annotated transcript sequence and corresponding
genomic context separately. NCBI Primer-BLAST supports these distinctions when
appropriate reference records are supplied. Its “allow splice variants” option
permits additional variants; it does **not** require coverage of all variants.
[Primer-BLAST guidance](https://www.ncbi.nlm.nih.gov/tools/primer-blast/).

For qPCR, select product dimensions appropriate to the chemistry, sample quality,
and assay purpose; no size or Tm range guarantees an efficient assay. Plan
experimental specificity checks, no-template controls, and a no-RT control where
genomic carryover matters. Estimate efficiency and usable quantitative range with
suitable material. A single melt peak is evidence to review with product identity,
not proof that the desired transcript was amplified. Report sequences, product
identity, chemistry, controls, and measured validation separately from predictions.
[MIQE 2.0](https://academic.oup.com/clinchem/article/71/6/634/8119148).

Primer design does not establish stable reference-gene expression, valid
normalization, or biological replication. Hydrolysis probes additionally require
probe-specific chemistry and modification-aware analysis; a Primer3 internal oligo
alone is not a validated probe assay.

## Variants and allele discrimination

For a general assay, intersect **both complete binding intervals** with variants
from the relevant assembly and population or sample. Inspect near-3′ variants
closely, but retain the position and identity of every overlapping variant.
Variant absence from a database is not evidence that a sample has no variation.

Use an explicit coordinate conversion before creating exclusions. For example, a
1-based SNP at reference position `p` occupies `[p-1, p)` in 0-based half-open
coordinates. If a plus-strand extracted template starts at offset `s`, its local
interval is `[p-1-s, p-s)`. For reverse-complement extraction, additionally transform
through the extracted sequence length. Confirm the reference allele after mapping.
Indels require their complete affected interval and attention to normalization;
do not treat every VCF record as a one-base exclusion.

For intended allele-specific PCR, state which allele each primer should recognize,
retain both allele sequences, and predict binding/product formation on both.
Deliberate 3′ discrimination needs validation with known positive and negative
genotypes. Neither a terminal mismatch nor a numerical mismatch budget proves
allele discrimination; this is a specialized assay, not an automatic “pass” from
the ordinary specificity screen. The need to consider polymorphic binding sites
is discussed in the [Primer-BLAST paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3412702/).

## Cloning primers and 5′ additions

Store three distinct sequences for each oligo: the **annealing core**, the **5′
tail**, and the **full ordered oligo** (`tail + core`, all 5′→3′). The reverse primer
is already supplied in synthesized orientation; do not reverse-complement its
entire ordered sequence again.

Use the core for initial template binding and reference specificity. Assess the
full oligo for hairpins and primer-primer interactions. Reconstruct the final
double-stranded product explicitly: in forward orientation its ends are the
forward tail and the reverse complement of the reverse tail. Verify every junction,
orientation, coding frame, and required downstream sequence.

For restriction cloning, check recognition-site placement, internal sites, and the
enzyme's current end-cleavage requirements. For overlap assembly, validate overlap
identity and order against the neighboring fragment, not the source template.
Assembly and PCR impose separate constraints; use the chosen reagent's current
instructions. [NEB assembly design guidance](https://www.neb.com/en-sg/tools-and-resources/video-library/primer-design-and-fragment-assembly-using-gibson-assembly?autoplay=1).

Very long tails may exceed the bundled thermodynamic engine's supported lengths.
Report that gap; do not silently truncate the oligo. Circular plasmids also require
an origin-aware product search rather than ordinary linear coordinates.

## Multiplex panels

Validate each pair independently first. Then enumerate interactions across **all**
oligos sharing a tube, including tails and cross-pair forward/reverse combinations.
Assess cross-pair amplification on the reference in addition to dimers. A dimer
matrix alone does not establish multiplex specificity.

Build a conflict table linking interacting oligo IDs, predicted structures, products,
and proposed pool assignments. Reconsider conflicting pairs or split pools, then
recompute the complete panel. Report omitted combinations and any analysis cap.
Validate performance in the final mixture: favorable singleplex results do not
establish multiplex efficiency or balanced yield. Pool assignment can be treated
as a separate optimization problem, as in
[PrimerPooler](https://pubmed.ncbi.nlm.nih.gov/32161789/).

## Degenerate and family-wide primers

Start from a curated multi-sequence alignment and an explicit coverage target.
Identify which variants each concrete oligo can bind. IUPAC codes describe mixtures;
they are not ordinary bases for the bundled thermodynamic/design routines. For
small, bounded mixtures, expand every concrete oligo and analyze all resulting
species and products; record the expansion size and the assumed concentration per
species. If expansion is capped, report incomplete coverage instead of selecting
one arbitrary realization.

For protein-guided family discovery, CODEHOP uses a degenerate core and consensus
clamp; it requires an appropriate alignment and specialized design procedure.
Do not substitute ordinary single-template Primer3 design and claim equivalent
family coverage. [CODEHOP primary description](https://pubmed.ncbi.nlm.nih.gov/12824413/).

## Bisulfite and other specialized chemistries

Distinguish methylation-specific amplification from methylation-independent
bisulfite sequencing. They have different requirements for CpGs in binding sites.
Design on the appropriate converted sequence states and screen the corresponding
converted reference strands; an untreated-reference search cannot establish
specificity after conversion. Conversion reduces sequence complexity and can alter
which strands are complementary. These workflows need dedicated conversion-aware
tools and validation, such as those described in
[MethPrimer](https://pubmed.ncbi.nlm.nih.gov/12424112/) and
[BiSearch](https://pubmed.ncbi.nlm.nih.gov/15653630/).

Modified oligos, LNA/PNA chemistries, nested PCR, long-range PCR, inverse PCR, and
site-directed mutagenesis each add requirements beyond this skill's automatic
ordinary-primer workflow. Retain the relevant chemistry or geometry explicitly,
use its specialist method, and report what the bundled tools could not establish.

## Candidate decision record

Deliver a ranked table with oligo IDs, 5′→3′ sequences, core/tail distinction,
reference coordinates and strand, expected product, chemistry-specific Tm,
structure flags, specificity evidence, and decision rationale. Include discarded
candidates with concrete failure reasons when useful. Label the state precisely:
**designed**, **computationally screened within stated limits**, or **empirically
validated under stated conditions**. These are different evidence levels.

````

<a id="resource-c90e988207c3cff4"></a>

### `references/input-contract.md`

<!-- embedded-resource: {"path":"references/input-contract.md","encoding":"utf-8","bytes":11910,"sha256":"de977bfb771a5fe8e56739cbdb86ba63d043d2bcd37cb9d96c64a43aa0dbaa5f"} -->
````markdown
# Files, coordinates, settings, and result contracts

Use local UTF-8 files. All scripts accept `--help` without contacting a service.
Generated JSON is evidence, not a command file. Keep results outside the skill.

## Template and screening FASTA

- The first whitespace-delimited token after `>` is the record ID. IDs must be unique.
- Sequence is case-normalized. Internal whitespace, digits, gaps, RNA U, and non-IUPAC
  symbols are rejected. Empty records and sequence before a header are rejected.
- Design uses one selected record; `--record` is required with multiple records.
- Design replaces ambiguity with N and excludes it from primers. Screen reference
  ambiguity uses possible-base sets and reports unresolved matching sites.
- Preserve full reference ID/version/source in a separate manifest. A user-written
  FASTA label is not verified evidence of an accession or assembly.
- Local files are hashed. Checksums identify the bytes used; they do not independently
  establish database currency, biological correctness, or adequate coverage.

The example FASTA in `../assets/demo-template.fasta` contains 500 deterministic
synthetic bases generated with Python `random.Random(717)`, choosing A/C/G/T uniformly.
It is reproducible demonstration input with no claimed biological function.

## Primer pair TSV

Required columns: `pair_id`, `forward`, `reverse`.
Optional columns: `forward_tail`, `reverse_tail` (empty means no tail).
Columns are tab-separated; unknown/duplicate columns and malformed rows are errors.

```text
pair_id	forward	reverse	forward_tail	reverse_tail
assay_1	ACGTCAGTACGATCGTACGA	TCGATGCACTGATCGTACGT	GGATCC	GAATTC
```

These illustrative oligos explain the schema; they are not recommended experimental
primers. Pair IDs use letters, digits, underscores, periods, and hyphens and must be
unique. Cores and tails are unambiguous ACGT DNA, written in ordering orientation
5′→3′. Modified bases and degenerate symbols are rejected, not stripped.

The full ordering sequence is `tail + core`. A reverse primer is already reverse-
complemented relative to its target; do not reverse-complement it again for ordering.
For an exact-match product oriented from the forward primer toward the reverse:

```text
final top strand = forward_tail + template_product + reverse_complement(reverse_tail)
```

For mismatched primers, late-cycle products incorporate primer bases; a reference
product hash does not identify that final synthesized molecule. The screen explicitly
names its hash `reference_product_sha256` and does not reconstruct such products.

## Design configuration JSON

Top-level keys are only `sequence_args` and `global_args`, both objects. Template,
record ID, paired-primer task, 0-based indexing, and unambiguous output are controlled
by the adapter. It rejects unsupported tags, including tags for another Primer3 task.

Example (JSON, not skill frontmatter):

```json
{
  "sequence_args": {
    "SEQUENCE_TARGET": [[235, 30]],
    "SEQUENCE_EXCLUDED_REGION": [[80, 5]]
  },
  "global_args": {
    "PRIMER_PRODUCT_SIZE_RANGE": [[90, 180]],
    "PRIMER_NUM_RETURN": 3,
    "PRIMER_SALT_MONOVALENT": 50.0,
    "PRIMER_SALT_DIVALENT": 1.5,
    "PRIMER_DNTP_CONC": 0.6,
    "PRIMER_DNA_CONC": 50.0
  }
}
```

### Sequence constraints supported by the adapter

| Tag | Value and meaning |
| --- | --- |
| `SEQUENCE_TARGET` | List of alternative `[start,length]` regions; a pair must flank at least one, not necessarily all |
| `SEQUENCE_INCLUDED_REGION` | One `[start,length]` design region within the selected template |
| `SEQUENCE_EXCLUDED_REGION` | List of `[start,length]` regions where primer binding is disallowed |
| `SEQUENCE_PRIMER_PAIR_OK_REGION_LIST` | List of `[left_start,left_length,right_start,right_length]`; `[-1,-1]` makes that side unconstrained |
| `SEQUENCE_OVERLAP_JUNCTION_LIST` | Indices of bases immediately left of internal junctions; verify returned overlap against transcript annotation |
| `SEQUENCE_PRIMER` | Fixed forward core in ordering orientation |
| `SEQUENCE_PRIMER_REVCOMP` | Fixed reverse core in ordering orientation |
| `SEQUENCE_QUALITY` | One nonnegative integer score per template base; pair with explicit quality thresholds or weights |

`SEQUENCE_OVERLAP_JUNCTION_LIST` uses the index of the base immediately **before**
the junction with this adapter's `PRIMER_FIRST_BASE_INDEX=0`. A junction between
bases at indices 99 and 100 is supplied as **99**. Use the minimum 5′/3′ overlap controls and verify the returned
binding interval, not just the command's exit status.

### Global controls supported by the adapter

- Candidate count (`PRIMER_NUM_RETURN`, 1–100).
- Primer size: `PRIMER_MIN_SIZE`, `PRIMER_OPT_SIZE`, `PRIMER_MAX_SIZE`; adapter range
  15–36 nt, ordered minimum ≤ optimum ≤ maximum.
- Tm: `PRIMER_MIN_TM`, `PRIMER_OPT_TM`, `PRIMER_MAX_TM`, `PRIMER_PAIR_MAX_DIFF_TM`.
- GC: `PRIMER_MIN_GC`, `PRIMER_OPT_GC_PERCENT`, `PRIMER_MAX_GC`, `PRIMER_GC_CLAMP`,
  `PRIMER_MAX_END_GC`; `PRIMER_MAX_POLY_X`, `PRIMER_MAX_END_STABILITY`.
- Thermodynamic structure limits: `PRIMER_MAX_SELF_ANY_TH`, `PRIMER_MAX_SELF_END_TH`,
  `PRIMER_MAX_HAIRPIN_TH`, `PRIMER_PAIR_MAX_COMPL_ANY_TH`, `PRIMER_PAIR_MAX_COMPL_END_TH`.
- Chemistry: `PRIMER_SALT_MONOVALENT`, `PRIMER_SALT_DIVALENT`, `PRIMER_DNTP_CONC`,
  `PRIMER_DNA_CONC`. Salt/dNTP units are mM; DNA concentration is nM.
- Core Tm model: `PRIMER_TM_FORMULA` is 0 Breslauer or 1 SantaLucia; salt correction
  `PRIMER_SALT_CORRECTIONS` is 0 Schildkraut, 1 SantaLucia, or 2 Owczarzy. Match these
  to `check_thermodynamics.py --tm-method` and `--salt-corrections-method` respectively.
  Defaults are SantaLucia for both. Structure calculations use libprimer3 defaults.
- `PRIMER_PRODUCT_SIZE_RANGE`: nonempty list of `[minimum,maximum]` inclusive ranges.
  Multiple ranges retain Primer3's preference ordering; no global optimum is implied.
- Junction overlap: `PRIMER_MIN_5_PRIME_OVERLAP_OF_JUNCTION` and
  `PRIMER_MIN_3_PRIME_OVERLAP_OF_JUNCTION`.
- Optional ranking weights: `PRIMER_WT_TM_GT`, `PRIMER_WT_TM_LT`, `PRIMER_WT_SIZE_GT`,
  `PRIMER_WT_SIZE_LT`, `PRIMER_PAIR_WT_DIFF_TM`, `PRIMER_PAIR_WT_PR_PENALTY`.
- Quality controls: `PRIMER_MIN_QUALITY`, `PRIMER_MIN_END_QUALITY`,
  `PRIMER_QUALITY_RANGE_MIN`, `PRIMER_QUALITY_RANGE_MAX`, `PRIMER_WT_SEQ_QUAL`,
  `PRIMER_WT_END_QUAL`; supply `SEQUENCE_QUALITY` and meaningful assay-specific values.
- `PRIMER_MAX_NS_ACCEPTED` must remain zero.

To cover multiple intervals with one product, provide their enclosing interval as
one `SEQUENCE_TARGET`, then verify both binding sites lie outside that interval.
Several separate targets do not request one primer pair per target.

All numeric inputs must be finite. For an unimplemented native tag or another task,
use the official Primer3 interface explicitly and retain the same coordinate,
provenance, and validation discipline. Do not disguise it as tested adapter behavior.

## BED masking

`--mask-bed` reads tab-separated `record_id start end` (extra BED columns are allowed).
Intervals are 0-based, half-open. Every record must occur in the input template FASTA;
every interval must fit its record. Exclusions for the selected record are combined
with configuration exclusions. A BED interval `[start,end)` becomes Primer3's
`[start,end-start]`.

For example, VCF POS 101 on a whole-chromosome template describes a single base at
BED `[100,101)`, **after confirming assembly, contig, and REF**. For an extracted
locus, subtract its genomic offset and transform strand where needed. Indels and
multiallelic loci need deliberate affected-interval definitions, not a universal
POS-only conversion. See [design-workflows.md](design-workflows.md).

## Expected product TSV

Exactly four columns: `pair_id`, `record_id`, `start`, `end`. Multiple rows may specify
multiple acceptable products for one pair. Match actual reference IDs; no record-name
allowlist or fuzzy coordinate matching is performed.

- Linear interval: `0 <= start < end <= record_length`.
- Circular interval: `0 <= start < record_length`, `start < end <= start+record_length`.
  Example: on a 500-base circular record, `[450,550)` describes a 100-base product.
- An expected product matches its exact outer interval and mixed primer roles (F/R
  or R/F). Same-primer products are flagged separately even at the same coordinates.
- Empty/missing expected targets produce an inventory, not a specificity clearance.
- Design export coordinates belong to the design FASTA. Translate them explicitly
  when switching reference; genomic and transcript coordinates are not interchangeable.

## Reports, flags, and exit codes

`design_primers.py` emits pairs, product/core/order sequences, binding/product
intervals, lengths, core Tm, penalties, engine explanations, effective input settings,
and SHA-256/version provenance. Empty results return `no_candidates`, not fake primers.

`check_thermodynamics.py` emits per-oligo core/full structures and per-interaction
directional results. `--multiplex` enumerates all unordered oligo pairs, not just
F/R. A requested panel exceeding `--max-interactions` errors before partial output.
Long full oligos return `unsupported_length`; no full-oligo assessment is implied.
Core Tm at/below absolute zero or nonfinite Tm is an error, even if Primer3 returned
a numeric value. Check chemistry units and model suitability before rerunning.

`screen_specificity.py` emits hits and products for each pair, expected/missing
products, status, limitations, settings, reference/pair/expected hashes, and executable
provenance. Binding hit indices are relative to the primer in 5′→3′ orientation;
explicit `*_from_three_prime_1based` fields count back from its 3′ end. Ambiguous bases
carry mismatch lower/upper bounds. A possible base match is not a confirmed match.

All product lengths include binding cores. `length_with_tails` adds the applicable
tails for that product's two primer roles. Product-size search bounds refer to the
reference product before tails. Only nonoverlapping inward-facing sites are modeled.

BLAST is never exhaustive. `complete_within_model=false` and `exhaustive=false`
remain false even when `discovery_completed=true`. Inspect `issues` and per-pair
statuses as well as top-level status. Aggregate status selects the most limiting
state and does not erase other pairs' findings.

For specificity `--multiplex`, the report includes original pairs and generated
cross-pair combinations, with `cross_pair` flags and source oligo identities. The
engine searches unique annealing cores once. With N input pairs, there are
`2*N*(N-1)` cross-pair oligo combinations, checked against `--max-panel-combinations`
before expansion. Same-primer products remain in the original pair inventory.
Every generated cross product is unintended in this mode; no-product cross
combinations receive the scoped no-off-target status. Expected TSV rows may name
only original pairs. Intentional shared-primer panels require explicit standalone
pair definitions and a reviewed set of acceptable products.

| Tool | Exit 0 | Exit 1 | Exit 2 |
| --- | --- | --- | --- |
| Design | Candidates produced | No candidates | Invalid input/engine failure |
| Thermodynamics | Supported calculations completed | Long full oligos remain unassessed | Invalid input/engine failure/cap |
| Specificity | Computation completed; read biological status | Not used | Incomplete search, uncertain matching sites, invalid input, or engine failure |

An observed off-target can accompany a successful exit 0. Missing intended products
also require action even when computation succeeds. Specificity failures write an
`incomplete` report where possible. Invalid design/thermodynamic inputs return an
error without creating a new report; do not reuse a stale output from an earlier run.
Output paths cannot overwrite input files; use distinct filenames for each analysis.

````

<a id="resource-d7a433b4d70f9913"></a>

### `references/sources.md`

<!-- embedded-resource: {"path":"references/sources.md","encoding":"utf-8","bytes":4552,"sha256":"4f4eb4d76141732e447c959b76d69f1c6f30ad5d6a77fd67a8467959c60a3268"} -->
````markdown
# Sources and maintenance notes

Checked 2026-10-01. Links below are upstream documentation or primary publications.
Their availability does not imply that remote services, specialized assays, or
every API option were exercised by the bundled test suite.

## Executable design and analysis

- [Primer3 manual](https://primer3.org/manual.html): authoritative Boulder-IO design
  tags, coordinates, constraint semantics, and output definitions. Distinguish
  template binding length from products that include overhangs.
- [primer3-py documentation](https://libnano.github.io/primer3-py/): documentation
  currently identifies release 2.3.1 and links the Primer3 2.6.1 manual. Package and
  embedded engine versions are distinct; record both at runtime.
- [Primary Python API](https://libnano.github.io/primer3-py/api/bindings.html):
  `design_primers`, Tm/structure functions, physical parameters, and length limits.
- [Thermodynamic result API](https://libnano.github.io/primer3-py/api/thermoanalysis.html):
  result units, structure flags, and `get_libprimer3_version`.
- [PyPI release metadata](https://pypi.org/pypi/primer3-py/json): current package
  release remains 2.3.1; the bundled pin is unchanged.

## Reference specificity

- [NCBI Primer-BLAST](https://www.ncbi.nlm.nih.gov/tools/primer-blast/): current
  assay-design/specificity interface and field-level help.
- [NCBI search tips](https://www.ncbi.nlm.nih.gov/tools/primer-blast/search_tips.html):
  accession-based inputs, target assignment, and search interpretation.
- [Ye et al. (2012), Primer-BLAST](https://pmc.ncbi.nlm.nih.gov/articles/PMC3412702/):
  combined design, alignment, and amplicon-level specificity workflow.
- [BLAST+ nucleotide options](https://www.ncbi.nlm.nih.gov/sites/books/NBK279684/table/appendices.T.blastn_application_options/):
  short-query tasks and search settings. Consult the installed executable's help
  because the Bookshelf table also contains historical release information.

The local Python contract remains `design_primers(seq_args, global_args)` returning
a result dictionary, and snake_case thermodynamic functions returning a float Tm
or `ThermoResult`. BLAST screening invokes local `makeblastdb` and `blastn`, parsing
declared tabular fields; it has no network API/authentication requirement. The
Primer-BLAST website was read for database and mismatch-field semantics; no public
sequence was submitted and no undocumented request/response endpoint is supported.

## Thermodynamic foundations

- [SantaLucia (1998)](https://pubmed.ncbi.nlm.nih.gov/9465037/): DNA nearest-neighbor
  parameter framework, DOI `10.1073/pnas.95.4.1460`.
- [Owczarzy et al. (2008)](https://pubmed.ncbi.nlm.nih.gov/18422348/): mixed-ion
  corrections, DOI `10.1021/bi702363u`.
- [Owczarzy et al. (2011)](https://pubmed.ncbi.nlm.nih.gov/21928795/): LNA-specific
  thermodynamics and mismatch behavior, DOI `10.1021/bi200904e`.

## Assay-specific evidence

- [Bustin et al. (2025), MIQE 2.0](https://academic.oup.com/clinchem/article/71/6/634/8119148):
  current qPCR assay reporting and validation guidance,
  DOI `10.1093/clinchem/hvaf043`.
- [NEB overlap-assembly primer guidance](https://www.neb.com/en-sg/tools-and-resources/video-library/primer-design-and-fragment-assembly-using-gibson-assembly?autoplay=1):
  connecting annealing regions to assembly overlaps.
- [Brown et al., PrimerPooler](https://pubmed.ncbi.nlm.nih.gov/32161789/): multiplex
  pool allocation; consult the linked erratum when reproducing published details.
- [Rose et al. (2003), CODEHOP](https://pubmed.ncbi.nlm.nih.gov/12824413/):
  protein-alignment-guided degenerate primers, DOI `10.1093/nar/gkg524`.
- [Li and Dahiya (2002), MethPrimer](https://pubmed.ncbi.nlm.nih.gov/12424112/):
  bisulfite-specific design constraints, DOI `10.1093/bioinformatics/18.11.1427`.
- [Tusnády et al. (2005), BiSearch](https://pubmed.ncbi.nlm.nih.gov/15653630/):
  converted-reference mispriming analysis, DOI `10.1093/nar/gni012`.

## When maintaining this skill

Check upstream parameter names, supported alphabets/lengths, concentrations, output
coordinates, and returned warnings before changing package pins. Re-run the
repository suite and documented examples. Test off-target products and negative
cases, not only whether a program returns primers. Preserve the distinction between
locally tested numerical behavior, external service documentation, and empirical
assay validation. A newer package or web interface does not justify upgrading old
assay claims without rerunning their evidence.

````

<a id="resource-de2e9252606e8e66"></a>

### `references/specificity.md`

<!-- embedded-resource: {"path":"references/specificity.md","encoding":"utf-8","bytes":10559,"sha256":"d081128b1764f40b4616a849701b3ece0f33bbd77e078f0fbeacdcd938139edc"} -->
````markdown
# Reference specificity and amplicon geometry

Documentation checked: 2026-10-01. Specificity is a claim about named sequences,
search settings, and assay conditions. A favorable thermodynamic score or a clean
search of an incomplete reference does not establish a unique biological product.

## Select the reference universe

Create a manifest before screening. Include reference source, accession/version or
assembly release, annotation release if relevant, date retrieved, checksums, record
IDs, lengths, topology, and which intended/expected background molecules it covers.

| Assay | References to consider |
| --- | --- |
| Genomic locus | Appropriate assembly; alternate/unplaced sequences and relevant haplotypes when required |
| Transcript assay | Intended and excluded isoforms; related genes/pseudogenes; genomic DNA as a separate check |
| Plasmid or cloning | Complete construct, parental vector, inserts, and plausible host background |
| Family-wide detection | Explicit intended sequence collection and near-neighbor negatives |
| Mixed sample | Target plus likely host and other background relevant to interpretation |

Document omitted components. Do not silently reduce a reference to the design
window to make screening faster. Preserve distinct sequence identifiers; duplicated
records and multiple genomic loci are different issues. Several loci with the same
amplicon sequence remain several loci.

## What the bundled local methods establish

`screen_specificity.py` supports two local search strategies. Their guarantees are
different; retain the method and all settings in the report.

- **Exhaustive ungapped search:** evaluate complete primer-length windows on both
  strands under the configured total and 3′ mismatch rules. Completeness is only
  for the supplied reference, implemented geometry, and bounded mismatch model.
  Insertions/deletions, longer permissible products, absent haplotypes, and unknown
  bases cannot be dismissed from biological consideration.
- **BLAST discovery with full-length verification:** use short-query alignment to
  locate candidate binding windows, then verify the full primer sequence at those
  windows. This avoids treating a short favorable local alignment as a complete
  primer match. BLAST remains a heuristic: realignment cannot recover sites that
  discovery never returned.

Inspect the script's current options and emitted limitations for size, hit, and
product caps and for supported topology. A cap reached during screening means the
analysis is incomplete. Missing expected amplification, unsupported input, or
truncated enumeration is not a specificity pass.

The exhaustive method is useful for constructs and bounded references. For large
genomes, use scalable search or Primer-BLAST, retain limitations, and avoid treating
the Python scanner as a whole-genome performance guarantee.

## Binding orientation and coordinates

Store oligos in **synthesized 5′→3′ orientation**. Relative to the supplied reference:

- A primer equal to the plus-strand window has a plus-direction binding hit and
  extends toward increasing reference coordinates.
- A primer equal to the reverse complement of that window has a minus-direction
  hit and extends toward decreasing reference coordinates.

“Forward” and “reverse” are design labels; either oligo can find hits in either
orientation elsewhere. For linear reference intervals, a plus-direction binding
site upstream and a minus-direction site downstream may form an inward-facing
product. The product extends from the upstream primer's outer 5′ boundary to the
downstream primer's outer 5′ boundary and includes both primers.

Enumerate the two-oligo reaction's **F/R, F/F, and R/R** possibilities, not just the
intended F/R orientation. For multiplex reactions, additionally evaluate
cross-assay pairs. Primer-BLAST checks same-primer as well as mixed-primer products;
this avoids overlooking inverted-repeat products.
[Primer-BLAST publication](https://pmc.ncbi.nlm.nih.gov/articles/PMC3412702/).

The bundled specificity CLI's `--multiplex` mode generates all cross-pair oligo
combinations under a declared cap and preserves their source identities. All
cross-pair products are classified as unintended in that mode. Assess intentional
shared-primer designs using explicit standalone combinations and expected intervals.

For circular templates, wrapped products cross coordinate zero. Use an explicitly
supported circular search and a documented maximum product length; preserve
original record length and wrapped coordinates. Doubling a reference without
deduplication and length constraints can create misleading duplicate or
multi-circumference products. Linear screening cannot clear origin-spanning risk.

## Expected versus unintended products

Supply intended **record and coordinate intervals**, not just a record-name
allowlist. A chromosome can contain the intended site and many unintended sites.
If several loci or isoforms are acceptable, list each explicitly with its rationale.

Classify every predicted product against that specification. Report binding
coordinates, primer identities, product length, total mismatches, and mismatch
positions counted from the synthesized primer's 3′ end. Review expected products
that are missing or mismatched separately from additional products.

For a whole-reference reverse-complement transformation, `[start, end)` becomes
`[L-end, L-start)` and the direction flips. This simple identity is useful for
testing coordinate handling. An oligo's last base is its 3′ end on either strand;
using the genomic window's last base unconditionally is wrong.

## Interpreting mismatch settings

A mismatch budget is a screening model, not a polymerase law. Mismatch identity,
position, reaction conditions, and template abundance affect whether amplification
occurs. Review especially plausible competing products even if they lie just
outside a chosen bound. Compare total mismatch counts with the positions near each
primer's 3′ end; do not summarize both as a single identity percentage.

Use a stricter discovery model only when justified by the assay. Raising required
3′ mismatches or decreasing a total-mismatch budget may reduce predicted products
by definition; it does not improve the oligo. Keep settings constant when ranking
candidates, or report the difference clearly.

Ambiguous reference bases represent unknown or multiple possibilities. A sequence
containing `N` should not be treated as strong evidence of an impossible binding
site. Retain ambiguity warnings or resolve the sequence. Indel-containing primer
alignments require an appropriate alignment method beyond a substitution-only
screen.

## NCBI Primer-BLAST review workflow

Use the [official interface](https://www.ncbi.nlm.nih.gov/tools/primer-blast/) to
review candidate primers when public-reference searching is appropriate.

1. Supply a versioned target record where available and both predesigned primers
   in synthesized orientation. Specify the intended organism and suitable database.
2. Set the maximum searched product length based on plausible competing products,
   not merely the desired product range.
3. Review specificity stringency, short-query sensitivity, and result/search caps.
   Save the actual settings rather than assuming current web defaults.
4. Review intended-target assignments and similar sequence matches manually. Do
   not accept an off-target solely because its description shares a gene symbol.
5. Save the complete report, retrieval date, database description, settings, and
   result interpretation. A transient job URL is insufficient provenance.

Current database help distinguishes `core_nt` (excludes assembled eukaryotic
chromosomes), RefSeq reference genomes (includes applicable alternate loci), and
selected-organism primary assemblies (excludes alternate loci). `core_nt` alone
cannot establish genome-wide eukaryotic specificity. In **Custom** mode, the
organism field is ignored; the supplied references determine scope. Verify the
current field help when choosing an assembly or database.

Primer-BLAST's minimum mismatches required for an unintended target to be accepted
as discriminated is different from the local CLI's maximum mismatches retained as
potential binding. Do not copy the same number between these controls and assume
equivalent sensitivity. Its separate ignore-target threshold excludes a target
when at least one primer reaches that total mismatch count.

NCBI distinguishes the cap on database sequences searched from output display
limits. Larger searches may reveal additional products. Exact reference accessions
help distinguish intended targets from redundant records.
[NCBI search tips](https://www.ncbi.nlm.nih.gov/tools/primer-blast/search_tips.html).

Do not invent a supported Primer-BLAST API or substitute the general BLAST URL API
for its pair-specific workflow. Any remote submission sends the submitted sequence
to that service; use a local reference workflow when sequences must stay local.
The linked Primer-BLAST URL returns an interactive HTML form/report workflow, not
a documented JSON job-submission or pagination contract. No remote submission is
implemented or required by the bundled scripts.

## Local BLAST review

The BLAST+ `blastn-short` task is optimized for short nucleotide queries; its
documented word size is seven. Query masking, scoring, E-value, subject/result
limits, and database composition affect retrieval. Record them alongside the
executable version and database metadata.
[BLAST+ options](https://www.ncbi.nlm.nih.gov/sites/books/NBK279684/table/appendices.T.blastn_application_options/).

For each discovery hit, retain the query ID, subject ID, orientation, query and
subject alignment endpoints, gaps, and aligned strings or an equivalent trace.
Recover the full-length window in the subject and check its complete alignment,
including the 3′ end. Pair verified hits using reference geometry. A BLAST table of
high-scoring single-primer matches is not an amplicon report.

Separate these statements in the final interpretation:

- No unintended products were **found** by this search.
- The search completed **within its declared model and caps**.
- The supplied references represent the required biological background.
- Wet-lab evidence supports specificity **under tested conditions**.

Only make the statements for which evidence exists. Even all four together apply
to the stated assay and sample universe, not every possible biological sequence.

````

<a id="resource-029d57a149f0b266"></a>

### `references/thermodynamics.md`

<!-- embedded-resource: {"path":"references/thermodynamics.md","encoding":"utf-8","bytes":7172,"sha256":"6f11bb0a6bffee3e2ba1058fc260567590b542e6e2de0bf7ea5aed03095015c4"} -->
````markdown
# Thermodynamic calculations and interpretation

Documentation checked: 2026-10-01 against primer3-py 2.3.1 documentation.
Use the version recorded by the actual run to describe tested behavior.

## Record the physical assumptions

Nearest-neighbor predictions use sequence context and specified solution
conditions. They do not make an oligo's Tm an invariant property. The unified DNA
parameter framework is described by
[SantaLucia (1998)](https://pubmed.ncbi.nlm.nih.gov/9465037/); mixed monovalent and
magnesium effects require appropriate correction, as studied by
[Owczarzy et al. (2008)](https://pubmed.ncbi.nlm.nih.gov/18422348/).

| Input | primer3-py unit | Reporting requirement |
| --- | --- | --- |
| Monovalent cations (`mv_conc`) | mM | State measured, manufacturer-supplied, or assumed value |
| Divalent cations (`dv_conc`) | mM | Record the supplied magnesium/cation value |
| dNTPs (`dntp_conc`) | mM | State concentration convention; avoid silently mixing total and per-nucleotide amounts |
| Oligo concentration (`dna_conc`) | nM | Use the model's concentration convention consistently |
| Free-energy evaluation (`temp_c`) | °C | Store with every ΔG comparison |
| DMSO, when modeled | percent | Tm correction is not a complete reaction model |
| Formamide, when modeled | mol/L | Do not enter a percentage as molarity |

These parameter units are documented in the
[primer3-py quickstart](https://libnano.github.io/primer3-py/quickstart.html).
For proprietary mixes with undisclosed composition, label chosen values as
assumptions and compare plausible conditions if necessary. Never back-fill exact
chemistry from the name of a kit.

`PRIMER_DNA_CONC` is an effective concentration of annealing oligos during PCR;
the Primer3 manual distinguishes it from initial reaction primer concentration.
Record both and explain the model choice. The supplied checker uses the entered
`dna_conc` for core Tm and structures, so comparisons share that assumption.
The native `calc_tm` API supports DMSO/formamide, but the bundled adapter does not
expose them; its results assume zero additive correction.
[Primer3 concentration convention](https://primer3.org/manual.html#PRIMER_DNA_CONC).

Native Primer3 can return a finite -273.15°C Tm at zero effective salt. The checker
rejects Tm at/below absolute zero as invalid, alongside NaN/infinite output; it does
not convert these to valid low-temperature candidates. This guard is not a complete
test that a buffer lies within the model's calibrated range.

## Calculate several distinct quantities

Use the snake_case APIs: `calc_tm`, `calc_hairpin`, `calc_homodimer`,
`calc_heterodimer`, and `calc_end_stability`. The end-stability calculation is
directional; examine both oligo orders when either primer's 3′ end matters.
Do not reverse-complement an oligo before passing synthesized sequences to the
structure routines. [API definitions](https://libnano.github.io/primer3-py/api/bindings.html).

For each oligo record its annealing-core Tm, GC fraction, and length, then review
hairpin and self-dimer results for the full ordered sequence. For each interacting
pair record heterodimer and both directional 3′-end assessments. Preserve predicted
structure alignments when available so the location of terminal complementarity
can be inspected.

`ThermoResult.dg` and `.dh` use **cal/mol**; `.ds` uses **cal/(mol·K)**; `.tm` uses
°C. Divide energy by 1000 before displaying kcal/mol. Store `structure_found`:
missing structures and zero-valued fields are not interchangeable evidence.
[ThermoResult documentation](https://libnano.github.io/primer3-py/api/thermoanalysis.html).

## Keep screening thresholds in context

- A low difference between primer Tm values supports compatible conditions but says
  nothing about reference specificity or amplification efficiency.
- A predicted favorable dimer ΔG does not by itself show that the polymerase can
  extend that alignment. Inspect 3′ placement as well as thermodynamic stability.
- Compare energies only at matched temperatures, concentrations, and model settings.
  Comparing one program's default ΔG with another's numeric cutoff is unreliable.
- A candidate close to a chosen limit deserves sensitivity analysis, not unwarranted
  numerical precision. Report useful decimals while retaining raw output.

Thresholds are selection criteria chosen for a particular assay. They are not
universal scientific pass/fail constants. Retain the assumptions, threshold
definition, observed value, and reason for any override.

Predicted Tm is not an automatic annealing temperature. Follow the selected
polymerase's current instructions and validate an appropriate condition range.
Even manufacturer protocols differ; for example, NEB's
[Q5 annealing-temperature study](https://media.neb.com/m/5ee45964c1bea954/original/AppNote_Q5_UniversalAnnealing_Temp.pdf)
and [Phusion Flash guidance](https://www.neb.com/en/protocols/guidelines-for-pcr-optimization-with-phusion-flash-high-fidelity-pcr-master-mix?pdf=true)
use product-specific recommendations. A temperature tested on one enzyme,
formulation, or target collection does not establish performance for another.

## Model and implementation boundaries

The documented `calc_tm` nearest-neighbor path applies up to its configured length
limit, normally 60 bases; longer sequences switch to an approximation. Structure
routines also have length limits. The bundled checker constrains ordinary oligos
instead of silently using unsupported long-tail calculations. Check runtime errors
and emitted limits rather than inferring successful analysis from a partial table.
[primer3-py API](https://libnano.github.io/primer3-py/api/bindings.html).

Do not substitute ambiguity symbols, RNA, inosine, or modified bases into an ACGT
DNA model and call the result validated. Modified chemistries require appropriate
parameters; for example, LNA substitutions affect both stability and
sequence-dependent mismatch discrimination.
[LNA thermodynamics study](https://pubmed.ncbi.nlm.nih.gov/21928795/).

For tailed primers, model the core's initial template interaction separately from
full-oligo structures. For degenerate mixtures, a single “consensus Tm” hides the
different species and effective concentrations. For multiplex panels, include
cross-pair interactions and disclose any capped enumeration.

## Reproducibility and implementation checks

Record Python, primer3-py, and underlying libprimer3 versions, full sequence inputs,
all chemistry/model settings, warnings, and raw results. Test that:

1. Tm changes appropriately when chemistry inputs change; values were not replaced
   by a fixed rule based only on GC count.
2. Displayed energy units match raw values and conversions.
3. Swapping oligos preserves symmetric dimer comparisons while directional end
   results retain their correct orientation.
4. An invalid or unsupported sequence is reported as unassessed, never silently
   shortened, stripped of modifications, or replaced with an arbitrary base.
5. Tails are included in full-oligo interaction analysis and excluded from the
   initial binding-core Tm and ordinary reference search.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":5626,"sha256":"35d1a9fa5f197e849ae65a69217fa2e337f715e2c6ae52d9fa1189e6a61e14eb"} -->
````python
"""Validated local inputs and provenance shared by primer-design tools."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import tempfile
from pathlib import Path

IUPAC = "ACGTRYSWKMBDHVN"
PAIR_FIELDS = ("pair_id", "forward", "reverse", "forward_tail", "reverse_tail")


def dna(value: str, label: str, *, ambiguous: bool = False, empty: bool = False) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{label}: sequence must be a string")
    seq = value.strip().upper()
    if (not seq and not empty) or any(c not in (IUPAC if ambiguous else "ACGT") for c in seq):
        raise ValueError(f"{label}: expected {'IUPAC' if ambiguous else 'ACGT'} DNA, 5-prime to 3-prime, without internal whitespace")
    return seq


def revcomp(seq: str) -> str:
    return seq.translate(str.maketrans(IUPAC, "TGCAYRSWMKVHDBN"))[::-1]


def read_fasta(path) -> dict[str, str]:
    records, chunks, current = {}, [], None
    with Path(path).open(encoding="utf-8-sig") as handle:
        for number, raw in enumerate(handle, 1):
            line = raw.strip()
            if not line:
                continue
            if line.startswith(">"):
                if current is not None:
                    records[current] = dna("".join(chunks), current, ambiguous=True)
                current = line[1:].split()[0] if line[1:].split() else ""
                if not current or current in records:
                    raise ValueError(f"FASTA line {number}: empty or duplicate record ID")
                chunks = []
            else:
                if current is None:
                    raise ValueError(f"FASTA line {number}: sequence before header")
                chunks.append(line)
    if current is not None:
        records[current] = dna("".join(chunks), current, ambiguous=True)
    if not records:
        raise ValueError("FASTA contains no records")
    return records


def read_pairs(path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not {"pair_id", "forward", "reverse"} <= set(header):
            raise ValueError("Pair TSV needs unique columns pair_id, forward, reverse; optional forward_tail, reverse_tail")
        if set(header) - set(PAIR_FIELDS):
            raise ValueError(f"Unknown pair TSV columns: {sorted(set(header) - set(PAIR_FIELDS))}")
        result, seen = [], set()
        for number, row in enumerate(reader, 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Pair TSV line {number}: wrong column count")
            pair_id = row["pair_id"].strip()
            if not re.fullmatch(r"[A-Za-z0-9_.-]+", pair_id) or pair_id in seen:
                raise ValueError(f"Pair TSV line {number}: duplicate or invalid pair_id")
            seen.add(pair_id)
            result.append({"pair_id": pair_id, **{
                field: dna(row.get(field, ""), f"{pair_id}.{field}", empty=field.endswith("_tail"))
                for field in PAIR_FIELDS[1:]
            }})
    if not result:
        raise ValueError("Pair TSV contains no primer pairs")
    return result


def sha256_file(path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_output_paths(inputs, outputs):
    sources = {Path(p).resolve() for p in inputs if p is not None}
    destinations = [Path(p).resolve() for p in outputs if p is not None]
    if len(set(destinations)) != len(destinations) or sources.intersection(destinations):
        raise ValueError("Output paths must be distinct from each other and all inputs")
    paths = list(sources) + destinations
    for index, path in enumerate(paths):
        if path.exists():
            for other in paths[index + 1:]:
                if other.exists() and path.samefile(other):
                    raise ValueError("Output paths must not be hardlink aliases of inputs or other outputs")


def write_json(path, data):
    """Replace a complete JSON document atomically, never serialize NaN/Infinity."""
    destination = Path(path)
    serialized = json.dumps(data, indent=2, allow_nan=False) + "\n"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(serialized)
    try:
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def load_primer3():
    try:
        import primer3
    except ImportError as exc:
        raise ValueError("primer3-py is not installed; install primer3-py==2.3.1 in an isolated environment") from exc
    return primer3


def finite_number(value, name, minimum=0, *, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if value < minimum or (positive and value == minimum):
        raise ValueError(f"{name} must be {'greater than' if positive else 'at least'} {minimum}")
    return value


def integer(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value

````

<a id="resource-ef4e337de9066602"></a>

### `scripts/_specificity.py`

<!-- embedded-resource: {"path":"scripts/_specificity.py","encoding":"utf-8","bytes":20595,"sha256":"bb3bba39018038b5c39ef21047cf7504aee01bbb96f3c178b3725638dac6d142"} -->
````python
"""Bounded, ungapped primer binding and inward-facing amplicon enumeration.

Coordinates are zero-based, half-open on the reference's forward strand.
For circular records, start is canonical and end may exceed the record length.
Neither this mismatch model nor BLAST models PCR chemistry or proves specificity.
"""

from __future__ import annotations

import csv
import hashlib
import shutil
import subprocess
import tempfile
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from _common import revcomp


IUPAC = {
    "A": "A", "C": "C", "G": "G", "T": "T", "R": "AG", "Y": "CT",
    "S": "GC", "W": "AT", "K": "GT", "M": "AC", "B": "CGT", "D": "AGT",
    "H": "ACT", "V": "ACG", "N": "ACGT",
}


class SearchIncomplete(ValueError):
    """The requested screen cannot support a completed-search result."""


def source_oligos(pair):
    """Retain the physical oligo identity behind each local F/R role."""
    return pair.get("source_oligos") or {
        role: {
            "oligo_id": f"{pair['pair_id']}:{role}", "pair_id": pair["pair_id"],
            "primer_role": role, "annealing_sequence": pair[key],
            "tail_5prime": pair.get(key + "_tail", ""),
        }
        for role, key in (("F", "forward"), ("R", "reverse"))
    }


def expand_panel_pairs(pairs, max_combinations):
    """Add all cross-pair oligo combinations without mutating original pairs."""
    count = 2 * len(pairs) * (len(pairs) - 1)
    if count > max_combinations:
        raise SearchIncomplete(
            f"Multiplex requires {count:,} cross-oligo combinations; cap is {max_combinations:,}. "
            "No panel expansion or truncated screen was accepted."
        )
    prefix = "multiplex-cross-"
    while any(pair["pair_id"].startswith(prefix) for pair in pairs):
        prefix = "_" + prefix
    generated = []
    for first, second in combinations(sorted(pairs, key=lambda pair: pair["pair_id"]), 2):
        for first_role in ("F", "R"):
            for second_role in ("F", "R"):
                first_oligo, second_oligo = source_oligos(first)[first_role], source_oligos(second)[second_role]
                generated.append({
                    "pair_id": f"{prefix}{len(generated) + 1:06d}",
                    "forward": first_oligo["annealing_sequence"],
                    "reverse": second_oligo["annealing_sequence"],
                    "forward_tail": first_oligo["tail_5prime"],
                    "reverse_tail": second_oligo["tail_5prime"],
                    "cross_pair": True, "source_oligos": {"F": first_oligo, "R": second_oligo},
                })
    return list(pairs) + generated


def read_expected(path, pairs, references, circular):
    """Read exact intended product intervals; reject unverifiable identifiers."""
    result = {pair["pair_id"]: [] for pair in pairs}
    if path is None:
        return result
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        required = {"pair_id", "record_id", "start", "end"}
        header = reader.fieldnames or []
        if set(header) != required or len(header) != len(required):
            raise ValueError("Expected-target TSV requires exactly pair_id, record_id, start, end")
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Wrong expected-target column count, line {line}")
            pair_id, record_id = row["pair_id"], row["record_id"]
            if pair_id not in result or record_id not in references:
                raise ValueError(f"Unknown pair_id or record_id in expected targets, line {line}")
            try:
                start, end = int(row["start"]), int(row["end"])
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Non-integer expected coordinates, line {line}") from exc
            length = len(references[record_id])
            if not (0 <= start < length and start < end):
                raise ValueError(f"Invalid expected interval, line {line}")
            if end > (start + length if record_id in circular else length):
                raise ValueError(f"Expected interval exceeds molecule, line {line}")
            interval = {"record_id": record_id, "start": start, "end": end}
            if interval in result[pair_id]:
                raise ValueError(f"Duplicate expected interval, line {line}")
            result[pair_id].append(interval)
    return result


def reference_window(sequence, start, length, circular=False):
    if circular:
        if length > len(sequence):
            return None
        start %= len(sequence)
        end = start + length
        return sequence[start:end] if end <= len(sequence) else sequence[start:] + sequence[:end - len(sequence)]
    if start < 0 or start + length > len(sequence):
        return None
    return sequence[start:start + length]


def score_window(primer, window, strand, settings):
    """Conservative mismatch lower bounds; ambiguity never certifies a base."""
    oriented = window if strand == "+" else revcomp(window)
    mismatches, ambiguous = [], []
    for index, (base, reference_base) in enumerate(zip(primer, oriented), 1):
        if reference_base not in "ACGT":
            ambiguous.append(index)
        if base not in IUPAC[reference_base]:
            mismatches.append(index)
    boundary = len(primer) - settings["three_prime_bases"]
    terminal = [index for index in mismatches if index > boundary]
    if (len(mismatches) > settings["max_mismatches"] or
            len(terminal) > settings["max_three_prime_mismatches"]):
        return None
    possible = sorted(set(mismatches) | set(ambiguous))
    return {
        "mismatches": len(mismatches),
        "mismatch_positions_1based": mismatches,
        "mismatch_positions_from_five_prime_1based": mismatches,
        "mismatch_positions_from_three_prime_1based": sorted(len(primer) - i + 1 for i in mismatches),
        "three_prime_mismatches": len(terminal),
        "three_prime_mismatch_positions_1based": terminal,
        "three_prime_mismatch_positions_from_three_prime_1based": sorted(len(primer) - i + 1 for i in terminal),
        "mismatches_upper_bound": len(possible),
        "three_prime_mismatches_upper_bound": sum(i > boundary for i in possible),
        "ambiguous_positions_1based": ambiguous,
        "ambiguous_positions_from_five_prime_1based": ambiguous,
        "ambiguous_positions_from_three_prime_1based": sorted(len(primer) - i + 1 for i in ambiguous),
        "unresolved_ambiguity": bool(ambiguous),
    }


def make_hit(primer, record_id, sequence, start, strand, circular, settings):
    window = reference_window(sequence, start, len(primer), circular)
    if window is None:
        return None
    score = score_window(primer, window, strand, settings)
    if score is None:
        return None
    start = start % len(sequence) if circular else start
    return {
        "record_id": record_id, "start": start, "end": start + len(primer),
        "strand": strand, "wraps_origin": start + len(primer) > len(sequence),
        **score,
    }


def exhaustive_hits(primers, references, circular, settings):
    """Search every full-length window on both strands within declared bounds."""
    comparisons = sum(
        (len(seq) if record in circular and len(primer) <= len(seq)
         else max(0, len(seq) - len(primer) + 1)) * len(primer) * 2
        for primer in primers for record, seq in references.items()
    )
    if comparisons > settings["max_comparisons"]:
        raise SearchIncomplete(
            f"Exhaustive search requires at most {comparisons:,} base comparisons; "
            f"cap is {settings['max_comparisons']:,}. Increase deliberately or use "
            "the explicitly heuristic BLAST engine. No truncated screen was accepted."
        )
    result = {primer: [] for primer in primers}
    total = 0
    for primer in primers:
        for record, sequence in references.items():
            is_circular = record in circular
            windows = len(sequence) if is_circular else len(sequence) - len(primer) + 1
            if len(primer) > len(sequence):
                continue
            for strand in ("+", "-"):
                for start in range(windows):
                    hit = make_hit(primer, record, sequence, start, strand, is_circular, settings)
                    if hit is not None:
                        total += 1
                        if total > settings["max_hits"]:
                            raise SearchIncomplete("Binding-hit cap exceeded; screen discarded, not truncated")
                        result[primer].append(hit)
    return result, {"base_comparisons_upper_bound": comparisons, "tools": {}}, []


def run_tool(command, timeout):
    try:
        completed = subprocess.run(
            command, check=True, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise SearchIncomplete(f"{Path(command[0]).name} timed out after {timeout}s") from exc
    except subprocess.CalledProcessError as exc:
        raise SearchIncomplete(
            f"{Path(command[0]).name} failed (exit {exc.returncode}): {exc.stderr[-2000:]}"
        ) from exc
    except OSError as exc:
        raise SearchIncomplete(f"Cannot execute {Path(command[0]).name}: {exc}") from exc
    return completed.stdout.strip()


def blast_hits(primers, references, circular, settings):
    """Use BLAST for candidate discovery, then recheck entire ungapped primers.

    Discovery is heuristic even with unsaturated reporting limits. Both ends of
    clipped HSPs are restored before mismatch counting on the original FASTA.
    Synthetic database IDs prevent pipe/accession conventions from changing IDs.
    """
    if any(len(primer) < 7 for primer in primers):
        raise SearchIncomplete("BLAST's configured 7-base seed requires annealing cores of at least 7 bases")
    program_paths = {}
    for name in ("blastn", "makeblastdb"):
        executable = shutil.which(settings[name])
        if not executable:
            raise SearchIncomplete(f"{name} executable not found: {settings[name]}")
        program_paths[name] = executable
    timeout = settings["blast_timeout"]
    tools = {name: {"executable": path, "version": run_tool([path, "-version"], timeout)}
             for name, path in program_paths.items()}
    primer_map = {f"q{i}": primer for i, primer in enumerate(primers)}
    record_map = {f"r{i}": record for i, record in enumerate(references)}
    hits = {primer: [] for primer in primers}
    seen, target_counts, hsp_counts = set(), defaultdict(set), Counter()
    total_hits, rows, comparisons = 0, 0, 0
    max_length = max(map(len, primers))
    with tempfile.TemporaryDirectory(prefix="primer-specificity-") as temporary:
        temporary = Path(temporary)
        database_fasta, query_fasta = temporary / "reference.fa", temporary / "queries.fa"
        database_path, output = temporary / "reference_db", temporary / "hits.tsv"
        with database_fasta.open("w", encoding="utf-8") as handle:
            for synthetic, record in record_map.items():
                sequence = references[record]
                if record in circular:
                    sequence += sequence[:max_length - 1]
                handle.write(f">{synthetic}\n{sequence}\n")
        with query_fasta.open("w", encoding="utf-8") as handle:
            for query, primer in primer_map.items():
                handle.write(f">{query}\n{primer}\n")
        make_command = [program_paths["makeblastdb"], "-in", str(database_fasta), "-dbtype", "nucl",
                        "-out", str(database_path), "-parse_seqids"]
        blast_command = [
            program_paths["blastn"], "-task", "blastn-short", "-query", str(query_fasta),
            "-db", str(database_path), "-out", str(output), "-strand", "both", "-ungapped",
            "-dust", "no", "-soft_masking", "false", "-word_size", "7", "-evalue", "1000",
            "-max_target_seqs", str(settings["blast_max_target_seqs"]),
            "-max_hsps", str(settings["blast_max_hsps"]),
            "-outfmt", "6 qseqid sseqid qstart qend sstart send gaps",
        ]
        run_tool(make_command, timeout)
        run_tool(blast_command, timeout)
        with output.open(encoding="utf-8") as handle:
            for line in handle:
                rows += 1
                if rows > settings["max_blast_rows"]:
                    raise SearchIncomplete("BLAST output-row cap exceeded; screen discarded")
                fields = line.rstrip("\n").split("\t")
                if len(fields) != 7:
                    raise SearchIncomplete("Unexpected BLAST output format")
                query, subject = fields[:2]
                # BLAST may decorate local identifiers when -parse_seqids is used.
                subject = subject.removeprefix("lcl|")
                if query not in primer_map or subject not in record_map:
                    raise SearchIncomplete("Unrecognized BLAST query/reference identifier")
                qstart, qend, sstart, send, gaps = map(int, fields[2:])
                primer, record = primer_map[query], record_map[subject]
                if gaps or not 1 <= qstart <= qend <= len(primer):
                    raise SearchIncomplete("Unsupported gapped/reversed-query BLAST alignment")
                target_counts[query].add(subject)
                hsp_counts[query, subject] += 1
                strand = "+" if send >= sstart else "-"
                start = sstart - qstart if strand == "+" else sstart + qstart - 1 - len(primer)
                if record in circular:
                    start %= len(references[record])
                key = (primer, record, start, strand)
                if key in seen:
                    continue
                seen.add(key)
                comparisons += len(primer)
                if comparisons > settings["max_comparisons"]:
                    raise SearchIncomplete("BLAST candidate realignment comparison cap exceeded")
                hit = make_hit(primer, record, references[record], start, strand,
                               record in circular, settings)
                if hit is not None:
                    total_hits += 1
                    if total_hits > settings["max_hits"]:
                        raise SearchIncomplete("Binding-hit cap exceeded; screen discarded")
                    hits[primer].append(hit)
        issues = []
        if any(len(records) >= settings["blast_max_target_seqs"] and
               len(records) < len(references) for records in target_counts.values()):
            issues.append("BLAST max_target_seqs reporting limit reached; targets may be omitted")
        if any(count >= settings["blast_max_hsps"] for count in hsp_counts.values()):
            issues.append("BLAST max_hsps reporting limit reached; binding sites may be omitted")
        provenance = {
            "tools": tools, "commands": [make_command, blast_command],
            "blast_rows": rows, "candidate_intervals": len(seen),
            "realignment_base_comparisons": comparisons,
        }
    return hits, provenance, issues


def enumerate_products(pair, hits_by_sequence, references, circular, settings, expected):
    cross_pair = pair.get("cross_pair", False)
    sources = source_oligos(pair)
    hits = []
    for role, key in (("F", "forward"), ("R", "reverse")):
        for hit in sorted(hits_by_sequence[pair[key]],
                          key=lambda h: (h["record_id"], h["start"], h["strand"])):
            hits.append({
                **hit, "primer_role": role, "hit_id": f"{pair['pair_id']}:h{len(hits) + 1}",
                "source_oligo_id": sources[role]["oligo_id"],
                "source_pair_id": sources[role]["pair_id"],
                "source_primer_role": sources[role]["primer_role"],
            })
    by_record = defaultdict(lambda: {"+": [], "-": []})
    for hit in hits:
        by_record[hit["record_id"]][hit["strand"]].append(hit)
    combinations = sum(len(group["+"]) * len(group["-"]) for group in by_record.values())
    if combinations > settings["max_product_combinations"]:
        raise SearchIncomplete(f"Pair {pair['pair_id']}: product-combination cap exceeded")
    products = []
    intended_coordinates = {(item["record_id"], item["start"], item["end"]) for item in expected}
    found_expected = set()
    for record, strands in by_record.items():
        sequence = references[record]
        for plus in strands["+"]:
            for minus in strands["-"]:
                if cross_pair and plus["primer_role"] == minus["primer_role"]:
                    continue  # Single-source-oligo products are already enumerated under its original pair.
                minus_start, end = minus["start"], minus["end"]
                if record in circular and minus_start < plus["end"]:
                    minus_start += len(sequence)
                    end += len(sequence)
                if minus_start < plus["end"]:
                    continue  # Overlapping primer sites are not accepted as PCR products.
                length = end - plus["start"]
                if record in circular and length > len(sequence):
                    continue
                if not settings["min_product"] <= length <= settings["max_product"]:
                    continue
                kind = plus["primer_role"] + "/" + minus["primer_role"]
                coordinates = (record, plus["start"], end)
                intended = not cross_pair and coordinates in intended_coordinates and kind in ("F/R", "R/F")
                if intended:
                    found_expected.add(coordinates)
                classification = "intended" if intended else ("potential_off_target" if expected or cross_pair else "unclassified")
                tails = {"F": pair.get("forward_tail", ""), "R": pair.get("reverse_tail", "")}
                product_sequence = reference_window(sequence, plus["start"], length, record in circular)
                products.append({
                    "product_id": f"{pair['pair_id']}:p{len(products) + 1}",
                    "record_id": record, "start": plus["start"], "end": end,
                    "length": length, "wraps_origin": end > len(sequence),
                    "primer_roles": kind, "left_hit_id": plus["hit_id"], "right_hit_id": minus["hit_id"],
                    "left_source_oligo_id": plus["source_oligo_id"], "right_source_oligo_id": minus["source_oligo_id"],
                    "source_primer_roles": plus["source_primer_role"] + "/" + minus["source_primer_role"],
                    "cross_pair": cross_pair,
                    "classification": classification,
                    "length_with_tails": length + len(tails[plus["primer_role"]]) + len(tails[minus["primer_role"]]),
                    "reference_product_sha256": hashlib.sha256(product_sequence.encode("ascii")).hexdigest(),
                    "unresolved_ambiguity": plus["unresolved_ambiguity"] or minus["unresolved_ambiguity"],
                })
                if len(products) > settings["max_products"]:
                    raise SearchIncomplete(f"Pair {pair['pair_id']}: product cap exceeded; screen discarded")
    missing = [item for item in expected if (item["record_id"], item["start"], item["end"]) not in found_expected]
    if cross_pair:
        status = "potential_off_target" if products else "no_off_target_found_within_search_scope"
    elif not expected:
        status = "no_expected_target"
    elif missing:
        status = "intended_target_not_found"
    elif any(item["classification"] == "potential_off_target" for item in products):
        status = "potential_off_target"
    else:
        status = "no_off_target_found_within_search_scope"
    unresolved = any(h["unresolved_ambiguity"] for h in hits)
    return {
        "pair_id": pair["pair_id"], "status": status,
        "cross_pair": cross_pair, "source_oligos": sources,
        "hit_count": len(hits), "product_count": len(products), "hits": hits,
        "products": products, "expected": expected, "missing_expected": missing,
        "potential_off_target_count": sum(p["classification"] == "potential_off_target" for p in products),
        "unresolved_ambiguity": unresolved,
        "product_combinations_checked": combinations,
        **({"status_before_incomplete": status, "status": "incomplete"} if unresolved else {}),
    }

````

<a id="resource-e7419c1d67236753"></a>

### `scripts/check_thermodynamics.py`

<!-- embedded-resource: {"path":"scripts/check_thermodynamics.py","encoding":"utf-8","bytes":8742,"sha256":"901ffe9850638686828408018ba9984bd6d91aaf01f9c6dc978163d849925b49"} -->
````python
#!/usr/bin/env python3
"""Assess annealing cores and full tailed oligos using explicit solution chemistry."""
from __future__ import annotations

import argparse
import itertools
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from _common import check_output_paths, finite_number, load_primer3, read_pairs, sha256_file, write_json


def structure(result):
    values = [result.tm, result.dg, result.dh, result.ds]
    if any(not math.isfinite(v) for v in values):
        raise ValueError("Thermodynamic engine returned nonfinite values")
    return {"structure_found": bool(result.structure_found), "tm_c": result.tm,
            "delta_g_kcal_per_mol": result.dg / 1000,
            "delta_h_kcal_per_mol": result.dh / 1000,
            "delta_s_cal_per_mol_k": result.ds,
            "ascii_structure": result.ascii_structure}


def assess(args):
    pairs = read_pairs(args.pairs)
    p3 = load_primer3()
    chemistry = {key: finite_number(getattr(args, key), key, positive=(key == "dna_conc"))
                 for key in ("mv_conc", "dv_conc", "dntp_conc", "dna_conc")}
    finite_number(args.temp_c, "temp_c", -20)
    if args.temp_c > 100:
        raise ValueError("temp_c must be between -20 and 100 Celsius")
    if args.max_interactions < 1:
        raise ValueError("max_interactions must be positive")
    count = 2 * len(pairs)
    interaction_count = count * (count - 1) // 2 if args.multiplex else len(pairs)
    if interaction_count > args.max_interactions:
        raise ValueError(f"{interaction_count} dimer comparisons exceed --max-interactions; partition deliberately or raise the limit")
    thermo_args = {**chemistry, "temp_c": args.temp_c}
    records, pair_summaries, warnings = [], [], []
    if chemistry["dntp_conc"] >= chemistry["dv_conc"] and chemistry["dv_conc"] > 0:
        warnings.append("Total dNTP is at least divalent concentration; verify the buffer/free-Mg assumptions used by the salt model.")
    for pair in pairs:
        entries = []
        for role in ("forward", "reverse"):
            core, tail = pair[role], pair[f"{role}_tail"]
            full = tail + core
            entry = {"oligo_id": f"{pair['pair_id']}:{role}", "pair_id": pair["pair_id"],
                     "role": role, "annealing_core": core, "tail": tail,
                     "order_sequence": full, "length": len(full), "core_length": len(core),
                     "core_gc_percent": 100 * sum(c in "GC" for c in core) / len(core)}
            if not 2 <= len(core) <= 60:
                raise ValueError(f"{entry['oligo_id']}: core length must be 2..60 for this nearest-neighbor workflow")
            entry["annealing_tm_c"] = p3.calc_tm(core, **chemistry, tm_method=args.tm_method, salt_corrections_method=args.salt_corrections_method)
            if not math.isfinite(entry["annealing_tm_c"]) or entry["annealing_tm_c"] <= -273.15:
                raise ValueError(
                    "Thermodynamic engine returned an invalid core Tm (nonfinite or at/below absolute zero); "
                    "check salt, dNTP and DNA concentrations and their units"
                )
            entry["core_hairpin"] = structure(p3.calc_hairpin(core, **thermo_args, output_structure=True))
            entry["core_homodimer"] = structure(p3.calc_homodimer(core, **thermo_args, output_structure=True))
            entry["core_self_three_prime"] = structure(p3.calc_end_stability(core, core, **thermo_args))
            if len(full) <= 60:
                entry["full_oligo_status"] = "computed"
                entry["full_hairpin"] = structure(p3.calc_hairpin(full, **thermo_args, output_structure=True))
                entry["full_homodimer"] = structure(p3.calc_homodimer(full, **thermo_args, output_structure=True))
                entry["full_self_three_prime"] = structure(p3.calc_end_stability(full, full, **thermo_args))
            else:
                entry["full_oligo_status"] = "unsupported_length"
                warnings.append(f"{entry['oligo_id']}: full oligo exceeds 60 nt; full-length secondary structure is unresolved, not truncated.")
            records.append(entry)
            entries.append(entry)
        pair_summaries.append({"pair_id": pair["pair_id"],
                               "core_tm_difference_c": abs(entries[0]["annealing_tm_c"] - entries[1]["annealing_tm_c"])})
    comparisons = itertools.combinations(records, 2) if args.multiplex else ((records[i], records[i + 1]) for i in range(0, len(records), 2))
    interactions = []
    for a, b in comparisons:
        interaction = {"oligo_a": a["oligo_id"], "oligo_b": b["oligo_id"],
                       "cross_pair": a["pair_id"] != b["pair_id"]}
        if max(a["length"], b["length"]) > 60:
            interaction["status"] = "unsupported_length"
        else:
            seq_a, seq_b = a["order_sequence"], b["order_sequence"]
            interaction.update(status="computed",
                heterodimer=structure(p3.calc_heterodimer(seq_a, seq_b, **thermo_args, output_structure=True)),
                a_three_prime_to_b=structure(p3.calc_end_stability(seq_a, seq_b, **thermo_args)),
                b_three_prime_to_a=structure(p3.calc_end_stability(seq_b, seq_a, **thermo_args)))
        interactions.append(interaction)
    complete = all(r["full_oligo_status"] == "computed" for r in records)
    report = {"schema_version": "1.0", "status": "computed" if complete else "incomplete",
              "provenance": {"pairs_file": str(args.pairs), "pairs_sha256": sha256_file(args.pairs),
                             "primer3_py_version": p3.__version__,
                             "libprimer3_version": p3.thermoanalysis.get_libprimer3_version(),
                             "python_version": sys.version.split()[0]},
              "settings": {**chemistry, "temp_c": args.temp_c, "multiplex": args.multiplex,
                           "tm_method": args.tm_method, "salt_corrections_method": args.salt_corrections_method,
                           "secondary_structure_model": "libprimer3 thermodynamic alignment defaults",
                           "max_interactions": args.max_interactions},
              "units": {"mv_conc": "mM monovalent cations", "dv_conc": "mM total divalent cations",
                        "dntp_conc": "mM total dNTPs", "dna_conc": "nM oligonucleotide concentration under Primer3 conventions",
                        "temp_c": "Celsius for delta-G; not annealing temperature selection"},
              "oligos": records, "pairs": pair_summaries, "interactions": interactions, "warnings": warnings,
              "limitations": ["Predictions do not establish PCR performance or a universal pass/fail cutoff.",
                              "Core Tm excludes untemplated tails; secondary structures use complete ordered oligos.",
                              "End-stability calculations are directional and are reported in both orders.",
                              "Modified bases, degenerate mixtures, unequal multiplex concentrations, and oligos >60 nt require a suitable external model.",
                              "Multiplex dimer checks do not screen cross-pair genomic amplification."]}
    write_json(args.output, report)
    return 0 if complete else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--mv-conc", type=float, default=50.0, help="Monovalent cations, mM")
    parser.add_argument("--dv-conc", type=float, default=1.5, help="Total divalent cations, mM")
    parser.add_argument("--dntp-conc", type=float, default=0.6, help="Total dNTPs, mM (sum of all four)")
    parser.add_argument("--dna-conc", type=float, default=50.0, help="Oligonucleotide concentration, nM")
    parser.add_argument("--temp-c", type=float, default=37.0, help="Temperature at which delta-G is calculated")
    parser.add_argument("--tm-method", choices=("breslauer", "santalucia"), default="santalucia")
    parser.add_argument("--salt-corrections-method", choices=("schildkraut", "santalucia", "owczarzy"), default="santalucia")
    parser.add_argument("--multiplex", action="store_true", help="Check all unordered oligo combinations, including between pairs")
    parser.add_argument("--max-interactions", type=int, default=10000)
    args = parser.parse_args(argv)
    try:
        check_output_paths([args.pairs], [args.output])
        return assess(args)
    except (ValueError, OSError, RuntimeError, TypeError, OverflowError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-1a3af2f207ae54e2"></a>

### `scripts/design_primers.py`

<!-- embedded-resource: {"path":"scripts/design_primers.py","encoding":"utf-8","bytes":15676,"sha256":"c09e7fe81f309d0ae2f3ce30721daf944fdfc976e23aa4ea98313a330f807c98"} -->
````python
#!/usr/bin/env python3
"""Design paired PCR primers with Primer3 and export auditable coordinates."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from _common import (PAIR_FIELDS, check_output_paths, dna, finite_number, integer,
                     load_primer3, read_fasta, revcomp, sha256_file, write_json)

# A deliberately explicit supported interface prevents misspelled tags being
# silently ignored by Primer3. More advanced Primer3 tasks use its native API.
GLOBAL_KEYS = set("""
PRIMER_NUM_RETURN PRIMER_MIN_SIZE PRIMER_OPT_SIZE PRIMER_MAX_SIZE
PRIMER_MIN_TM PRIMER_OPT_TM PRIMER_MAX_TM PRIMER_PAIR_MAX_DIFF_TM
PRIMER_MIN_GC PRIMER_OPT_GC_PERCENT PRIMER_MAX_GC PRIMER_MAX_POLY_X
PRIMER_GC_CLAMP PRIMER_MAX_END_GC PRIMER_MAX_END_STABILITY
PRIMER_MAX_SELF_ANY_TH PRIMER_MAX_SELF_END_TH PRIMER_MAX_HAIRPIN_TH
PRIMER_PAIR_MAX_COMPL_ANY_TH PRIMER_PAIR_MAX_COMPL_END_TH
PRIMER_SALT_MONOVALENT PRIMER_SALT_DIVALENT PRIMER_DNTP_CONC
PRIMER_DNA_CONC PRIMER_TM_FORMULA PRIMER_SALT_CORRECTIONS
PRIMER_PRODUCT_SIZE_RANGE PRIMER_MIN_5_PRIME_OVERLAP_OF_JUNCTION
PRIMER_MIN_3_PRIME_OVERLAP_OF_JUNCTION PRIMER_MAX_NS_ACCEPTED
PRIMER_WT_TM_GT PRIMER_WT_TM_LT PRIMER_WT_SIZE_GT PRIMER_WT_SIZE_LT
PRIMER_PAIR_WT_DIFF_TM PRIMER_PAIR_WT_PR_PENALTY
PRIMER_MIN_QUALITY PRIMER_MIN_END_QUALITY PRIMER_QUALITY_RANGE_MIN
PRIMER_QUALITY_RANGE_MAX PRIMER_WT_SEQ_QUAL PRIMER_WT_END_QUAL
""".split())
SEQUENCE_KEYS = set("""
SEQUENCE_TARGET SEQUENCE_INCLUDED_REGION SEQUENCE_EXCLUDED_REGION
SEQUENCE_PRIMER_PAIR_OK_REGION_LIST SEQUENCE_OVERLAP_JUNCTION_LIST
SEQUENCE_PRIMER SEQUENCE_PRIMER_REVCOMP SEQUENCE_QUALITY
""".split())


def region(value, length, name):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{name} requires [start, length]")
    start, size = value
    integer(start, name + ' start')
    integer(size, name + ' length', 1)
    if start + size > length:
        raise ValueError(f"{name} lies outside the selected FASTA record")


def validate_config(config, length):
    if not isinstance(config, dict) or set(config) - {"sequence_args", "global_args"}:
        raise ValueError("Config accepts only sequence_args and global_args mappings")
    sequence, global_args = config.get("sequence_args", {}), config.get("global_args", {})
    if not isinstance(sequence, dict) or not isinstance(global_args, dict):
        raise ValueError("sequence_args and global_args must be JSON objects")
    for values, allowed, label in [(sequence, SEQUENCE_KEYS, "sequence_args"), (global_args, GLOBAL_KEYS, "global_args")]:
        if set(values) - allowed:
            raise ValueError(f"Unsupported {label}: {sorted(set(values) - allowed)}; see input-contract.md")
    for key in ("SEQUENCE_TARGET", "SEQUENCE_EXCLUDED_REGION"):
        if key in sequence:
            if not isinstance(sequence[key], list):
                raise ValueError(f"{key} must be a list of [start, length] intervals")
            for value in sequence[key]:
                region(value, length, key)
    if "SEQUENCE_INCLUDED_REGION" in sequence:
        region(sequence["SEQUENCE_INCLUDED_REGION"], length, "SEQUENCE_INCLUDED_REGION")
    for key in ("SEQUENCE_PRIMER", "SEQUENCE_PRIMER_REVCOMP"):
        if key in sequence:
            sequence[key] = dna(sequence[key], key)
            if not 15 <= len(sequence[key]) <= 36:
                raise ValueError(f"{key}: supported annealing core length is 15..36")
    if "SEQUENCE_OVERLAP_JUNCTION_LIST" in sequence:
        junctions = sequence["SEQUENCE_OVERLAP_JUNCTION_LIST"]
        if not isinstance(junctions, list):
            raise ValueError("SEQUENCE_OVERLAP_JUNCTION_LIST must be a list")
        for value in junctions:
            integer(value, "junction")
            if value >= length - 1:
                raise ValueError("Junction must name the base immediately left of an internal template boundary")
    if "SEQUENCE_QUALITY" in sequence:
        quality = sequence["SEQUENCE_QUALITY"]
        if not isinstance(quality, list) or len(quality) != length:
            raise ValueError("SEQUENCE_QUALITY needs one integer per template base")
        for value in quality:
            integer(value, "quality")
    if "SEQUENCE_PRIMER_PAIR_OK_REGION_LIST" in sequence:
        rows = sequence["SEQUENCE_PRIMER_PAIR_OK_REGION_LIST"]
        if not isinstance(rows, list):
            raise ValueError("SEQUENCE_PRIMER_PAIR_OK_REGION_LIST must be a list")
        for row in rows:
            if not isinstance(row, list) or len(row) != 4:
                raise ValueError("OK region requires [left_start,left_length,right_start,right_length]")
            for value in (row[:2], row[2:]):
                if value != [-1, -1]:
                    region(value, length, "OK region")
    for key, value in global_args.items():
        if key == "PRIMER_PRODUCT_SIZE_RANGE":
            if not isinstance(value, list) or not value:
                raise ValueError("Product ranges must be a nonempty list of [minimum,maximum]")
            for limits in value:
                if not isinstance(limits, list) or len(limits) != 2:
                    raise ValueError("Product range requires [minimum,maximum]")
                integer(limits[0], "minimum product", 1)
                integer(limits[1], "maximum product", limits[0])
        else:
            finite_number(value, key)
    if global_args.get("PRIMER_MAX_NS_ACCEPTED", 0) != 0:
        raise ValueError("This workflow requires unambiguous primers; PRIMER_MAX_NS_ACCEPTED must be 0")
    return sequence, global_args


def bed_exclusions(path, records, record_id):
    exclusions = []
    with Path(path).open(encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            if not raw.strip() or raw.startswith(("#", "track ", "browser ")):
                continue
            parts = raw.rstrip().split("\t")
            if len(parts) < 3 or parts[0] not in records:
                raise ValueError(f"BED line {number}: unknown record or fewer than 3 tab-separated columns")
            start, end = int(parts[1]), int(parts[2])
            region([start, end - start], len(records[parts[0]]), "BED interval")
            if parts[0] == record_id:
                exclusions.append([start, end - start])
    return exclusions


def design(args):
    records = read_fasta(args.template)
    record_id = args.record or (next(iter(records)) if len(records) == 1 else None)
    if record_id not in records:
        raise ValueError("Choose --record from the FASTA IDs when the template has multiple records")
    original = records[record_id]
    # Primer3's sequence alphabet is narrower than IUPAC. Unknown positions are
    # made explicitly unavailable, never guessed into a concrete nucleotide.
    template = "".join(base if base in "ACGT" else "N" for base in original)
    config = json.loads(Path(args.config).read_text()) if args.config else {}
    sequence_args, overrides = validate_config(config, len(template))
    global_args = {
        "PRIMER_TASK": "generic", "PRIMER_PICK_LEFT_PRIMER": 1,
        "PRIMER_PICK_RIGHT_PRIMER": 1, "PRIMER_PICK_INTERNAL_OLIGO": 0,
        "PRIMER_FIRST_BASE_INDEX": 0, "PRIMER_EXPLAIN_FLAG": 1,
        "PRIMER_THERMODYNAMIC_OLIGO_ALIGNMENT": 1,
        "PRIMER_NUM_RETURN": 5, "PRIMER_MIN_SIZE": 18, "PRIMER_OPT_SIZE": 20,
        "PRIMER_MAX_SIZE": 25, "PRIMER_MIN_TM": 57.0, "PRIMER_OPT_TM": 60.0,
        "PRIMER_MAX_TM": 63.0, "PRIMER_PAIR_MAX_DIFF_TM": 3.0,
        "PRIMER_MIN_GC": 20.0, "PRIMER_MAX_GC": 80.0,
        "PRIMER_MAX_POLY_X": 4, "PRIMER_MAX_NS_ACCEPTED": 0,
        "PRIMER_SALT_MONOVALENT": 50.0, "PRIMER_SALT_DIVALENT": 1.5,
        "PRIMER_DNTP_CONC": 0.6, "PRIMER_DNA_CONC": 50.0,
        "PRIMER_TM_FORMULA": 1, "PRIMER_SALT_CORRECTIONS": 1,
        "PRIMER_PRODUCT_SIZE_RANGE": [[70, 200]] if args.preset == "qpcr" else [[100, 1000]],
    }
    global_args.update(overrides)
    for key in ("PRIMER_NUM_RETURN", "PRIMER_MIN_SIZE", "PRIMER_OPT_SIZE", "PRIMER_MAX_SIZE", "PRIMER_MAX_POLY_X", "PRIMER_GC_CLAMP", "PRIMER_MAX_END_GC", "PRIMER_TM_FORMULA", "PRIMER_SALT_CORRECTIONS", "PRIMER_MIN_5_PRIME_OVERLAP_OF_JUNCTION", "PRIMER_MIN_3_PRIME_OVERLAP_OF_JUNCTION", "PRIMER_MAX_NS_ACCEPTED", "PRIMER_MIN_QUALITY", "PRIMER_MIN_END_QUALITY", "PRIMER_QUALITY_RANGE_MIN", "PRIMER_QUALITY_RANGE_MAX"):
        if key in global_args:
            integer(global_args[key], key)
    if global_args["PRIMER_TM_FORMULA"] not in (0, 1):
        raise ValueError("PRIMER_TM_FORMULA must be 0 (Breslauer) or 1 (SantaLucia)")
    if global_args["PRIMER_SALT_CORRECTIONS"] not in (0, 1, 2):
        raise ValueError("PRIMER_SALT_CORRECTIONS must be 0 (Schildkraut), 1 (SantaLucia), or 2 (Owczarzy)")
    if not 1 <= global_args["PRIMER_NUM_RETURN"] <= 100:
        raise ValueError("PRIMER_NUM_RETURN must be 1..100")
    if not 15 <= global_args["PRIMER_MIN_SIZE"] <= global_args["PRIMER_OPT_SIZE"] <= global_args["PRIMER_MAX_SIZE"] <= 36:
        raise ValueError("Require 15 <= MIN_SIZE <= OPT_SIZE <= MAX_SIZE <= 36")
    if not global_args["PRIMER_MIN_TM"] <= global_args["PRIMER_OPT_TM"] <= global_args["PRIMER_MAX_TM"]:
        raise ValueError("Require MIN_TM <= OPT_TM <= MAX_TM")
    if not 0 <= global_args["PRIMER_MIN_GC"] <= global_args["PRIMER_MAX_GC"] <= 100:
        raise ValueError("Require 0 <= MIN_GC <= MAX_GC <= 100")
    finite_number(global_args["PRIMER_DNA_CONC"], "PRIMER_DNA_CONC", positive=True)
    if args.mask_bed:
        sequence_args.setdefault("SEQUENCE_EXCLUDED_REGION", []).extend(bed_exclusions(args.mask_bed, records, record_id))
    sequence_args.update(SEQUENCE_ID=record_id, SEQUENCE_TEMPLATE=template)
    tails = {name: dna(getattr(args, name), name, empty=True) for name in ("forward_tail", "reverse_tail")}
    p3 = load_primer3()
    result = p3.bindings.design_primers(sequence_args, global_args)
    if result.get("PRIMER_ERROR"):
        raise ValueError(result["PRIMER_ERROR"])
    pairs = []
    for i in range(result.get("PRIMER_PAIR_NUM_RETURNED", 0)):
        left, left_length = result[f"PRIMER_LEFT_{i}"]
        right, right_length = result[f"PRIMER_RIGHT_{i}"]
        forward, reverse = result[f"PRIMER_LEFT_{i}_SEQUENCE"], result[f"PRIMER_RIGHT_{i}_SEQUENCE"]
        if template[left:left + left_length] != forward or revcomp(template[right - right_length + 1:right + 1]) != reverse:
            raise ValueError("Primer3 output failed template/orientation verification")
        product = template[left:right + 1]
        if len(product) != result[f"PRIMER_PAIR_{i}_PRODUCT_SIZE"]:
            raise ValueError("Primer3 output failed product-length verification")
        pairs.append({
            "pair_id": f"pair_{i + 1}", "forward": forward, "reverse": reverse, **tails,
            "forward_order_sequence": tails["forward_tail"] + forward,
            "reverse_order_sequence": tails["reverse_tail"] + reverse,
            "record_id": record_id, "forward_interval": [left, left + left_length],
            "reverse_interval": [right - right_length + 1, right + 1],
            "product_interval": [left, right + 1], "product_size": len(product),
            "tailed_product_size": len(product) + sum(map(len, tails.values())),
            "product_sequence": product,
            "tailed_product_sequence": tails["forward_tail"] + product + revcomp(tails["reverse_tail"]),
            "forward_tm_c": result[f"PRIMER_LEFT_{i}_TM"],
            "reverse_tm_c": result[f"PRIMER_RIGHT_{i}_TM"],
            "penalty": result[f"PRIMER_PAIR_{i}_PENALTY"],
            "specificity_status": "not_screened",
        })
    report = {
        "schema_version": "1.0", "status": "candidates_generated" if pairs else "no_candidates",
        "coordinate_system": "0-based half-open on supplied FASTA record; reverse oligos are 5-prime to 3-prime",
        "provenance": {"template_file": str(args.template), "template_sha256": sha256_file(args.template),
                       "record_id": record_id, "template_length": len(template),
                       "primer3_py_version": p3.__version__,
                       "libprimer3_version": p3.thermoanalysis.get_libprimer3_version(),
                       "python_version": sys.version.split()[0],
                       "config_sha256": sha256_file(args.config) if args.config else None,
                       "mask_bed_sha256": sha256_file(args.mask_bed) if args.mask_bed else None},
        "settings": {"preset": args.preset, "sequence_args": sequence_args, "global_args": global_args, "tails": tails},
        "ambiguous_template_bases_masked": sum(c not in "ACGT" for c in original),
        "pairs": pairs,
        "engine_explanations": {key: value for key, value in result.items() if key.endswith("EXPLAIN") or key in ("PRIMER_WARNING", "PRIMER_ERROR")},
        "limitations": ["Primer3 penalty is a design ranking, not experimental validation or genomic specificity.",
                        "Coordinates refer to the supplied template, not a genome unless the FASTA itself is that reference.",
                        "Defaults are starting conditions; record the actual polymerase/buffer and validate experimentally.",
                        "Tails were appended after design; assess full oligos separately for secondary structures."],
    }
    write_json(args.output, report)
    for path in (args.pairs_out, args.expected_out):
        if path:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
    if args.pairs_out:
        with Path(args.pairs_out).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=PAIR_FIELDS, delimiter="\t", extrasaction="ignore")
            writer.writeheader()
            writer.writerows(pairs)
    if args.expected_out:
        with Path(args.expected_out).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, delimiter="\t")
            writer.writerow(["pair_id", "record_id", "start", "end"])
            writer.writerows([p["pair_id"], record_id, *p["product_interval"]] for p in pairs)
    return 0 if pairs else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", required=True, type=Path, help="Local FASTA; no remote retrieval")
    parser.add_argument("--record", help="Exact FASTA ID; required for multi-record input")
    parser.add_argument("--preset", choices=("pcr", "qpcr"), default="pcr")
    parser.add_argument("--config", type=Path, help="JSON sequence_args/global_args overrides")
    parser.add_argument("--mask-bed", type=Path, help="Exclude primer binding in BED intervals in template coordinates")
    parser.add_argument("--forward-tail", default="", help="5-prime tail appended to forward core")
    parser.add_argument("--reverse-tail", default="", help="5-prime tail appended to reverse core")
    parser.add_argument("--output", required=True, type=Path, help="JSON design report")
    parser.add_argument("--pairs-out", type=Path, help="TSV for downstream thermodynamics/screening")
    parser.add_argument("--expected-out", type=Path, help="TSV intended product coordinates on this template")
    args = parser.parse_args(argv)
    try:
        check_output_paths([args.template, args.config, args.mask_bed], [args.output, args.pairs_out, args.expected_out])
        return design(args)
    except (ValueError, OSError, RuntimeError, TypeError, OverflowError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-12c5e0e03e9d622a"></a>

### `scripts/screen_specificity.py`

<!-- embedded-resource: {"path":"scripts/screen_specificity.py","encoding":"utf-8","bytes":11007,"sha256":"3aff33dfd4d0cf6670005469ac29bec66de397b74a354dd092dccbc20900b85f"} -->
````python
#!/usr/bin/env python3
"""Screen primers against an explicit local FASTA with reproducible search bounds."""

from __future__ import annotations

import argparse
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True

from _common import check_output_paths, read_fasta, read_pairs, sha256_file, write_json
from _specificity import blast_hits, enumerate_products, exhaustive_hits, expand_panel_pairs, read_expected


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", required=True, type=Path, help="TSV: pair_id, forward, reverse; optional forward_tail, reverse_tail")
    parser.add_argument("--reference", required=True, type=Path, help="FASTA with unique record IDs")
    parser.add_argument("--output", required=True, type=Path, help="JSON report; incomplete runs exit 2")
    parser.add_argument("--expected", type=Path, help="TSV: pair_id, record_id, start, end (0-based half-open)")
    parser.add_argument("--engine", choices=("exhaustive", "blast"), default="exhaustive")
    parser.add_argument("--multiplex", action="store_true", help="Also screen every cross-pair oligo combination; all cross-pair products are potential off-targets")
    parser.add_argument("--max-panel-combinations", type=int, default=10_000, help="Cross-pair oligo combination cap, checked before panel expansion")
    parser.add_argument("--circular", action="append", default=[], metavar="RECORD_ID", help="Repeat for circular records; intervals can end beyond record length")
    parser.add_argument("--min-product", type=int, default=40)
    parser.add_argument("--max-product", type=int, default=2000)
    parser.add_argument("--max-mismatches", type=int, default=2)
    parser.add_argument("--three-prime-bases", type=int, default=5)
    parser.add_argument("--max-three-prime-mismatches", type=int, default=0)
    parser.add_argument("--max-comparisons", type=int, default=100_000_000, help="Base comparison cap; exceeding a cap fails closed")
    parser.add_argument("--max-hits", type=int, default=100_000)
    parser.add_argument("--max-products", type=int, default=100_000, help="Per-pair product cap")
    parser.add_argument("--max-product-combinations", type=int, default=1_000_000, help="Per-pair inward-facing candidate comparison cap")
    parser.add_argument("--max-blast-rows", type=int, default=1_000_000)
    parser.add_argument("--blastn", default="blastn", help="Local BLAST+ blastn executable")
    parser.add_argument("--makeblastdb", default="makeblastdb", help="Local BLAST+ makeblastdb executable")
    parser.add_argument("--blast-max-target-seqs", type=int, default=100_000)
    parser.add_argument("--blast-max-hsps", type=int, default=100_000)
    parser.add_argument("--blast-timeout", type=int, default=300, help="Seconds per BLAST+ invocation")
    return parser


def run(args):
    settings = {key: value for key, value in vars(args).items()
                if key not in {"pairs", "reference", "expected", "output"}}
    report = {
        "schema_version": "1.0", "analysis": "local_primer_specificity", "status": "incomplete",
        "complete_within_model": False, "exhaustive": False,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "coordinate_convention": "0-based half-open forward-reference; circular end may exceed record length",
        "strand_convention": "+ matches reference sequence and extends right; - matches its reverse complement and extends left",
        "settings": settings, "provenance": {"python": platform.python_version()},
        "limitations": [
            "Potential amplification under a bounded ungapped mismatch model; not experimental specificity.",
            "Only supplied reference records, mismatch thresholds, 3-prime window and product-size range are screened.",
            "Unrepresented variants, contaminants, insertions/deletions, and chemistry are not screened.",
            "Reference ambiguity is conservatively compatible when a primer base is possible; mismatches are lower bounds.",
            "Only annealing cores are searched. Tails affect final length but tail-created later-cycle binding is not searched.",
            "F/F, R/R and both F/R orientations are enumerated; overlapping binding sites are excluded.",
        ],
        "issues": [], "pairs": [],
    }
    report["limitations"].append(
        "Multiplex mode treats all cross-pair products as unintended; predeclared intentional cross-pair "
        "designs should be assessed as explicit standalone pairs. Same-oligo products remain in original-pair results."
        if args.multiplex else "Cross-pair multiplex products are not screened; enable --multiplex for a panel."
    )
    try:
        input_paths = [args.pairs, args.reference] + ([args.expected] if args.expected else [])
        check_output_paths(input_paths, [args.output])
        for key in ("min_product", "max_product", "three_prime_bases", "max_comparisons", "max_hits",
                    "max_products", "max_product_combinations", "max_blast_rows", "blast_max_target_seqs",
                    "blast_max_hsps", "blast_timeout", "max_panel_combinations"):
            if settings[key] <= 0:
                raise ValueError(f"{key} must be positive")
        if args.min_product > args.max_product:
            raise ValueError("min_product must not exceed max_product")
        if args.max_mismatches < 0 or args.max_three_prime_mismatches < 0:
            raise ValueError("Mismatch thresholds must be nonnegative")
        if args.max_three_prime_mismatches > args.three_prime_bases:
            raise ValueError("3-prime mismatch threshold exceeds its window")
        pairs, references = read_pairs(args.pairs), read_fasta(args.reference)
        circular = set(args.circular)
        if circular - set(references):
            raise ValueError("Unknown circular record IDs: " + ", ".join(sorted(circular - set(references))))
        primers = sorted({pair[key] for pair in pairs for key in ("forward", "reverse")})
        if not primers or not references:
            raise ValueError("Nonempty primer pairs and reference records are required")
        if any(args.three_prime_bases > len(primer) for primer in primers):
            raise ValueError("3-prime window exceeds a primer's annealing-core length")
        if any(set(primer) - set("ACGT") for primer in primers):
            raise ValueError("Only unambiguous ACGT annealing cores are supported")
        report["provenance"].update({
            "implementation_sha256": {
                name: sha256_file(Path(__file__).parent / name)
                for name in ("screen_specificity.py", "_specificity.py", "_common.py")
            },
            "pairs": {"path": str(args.pairs), "sha256": sha256_file(args.pairs)},
            "reference": {"path": str(args.reference), "sha256": sha256_file(args.reference),
                          "record_count": len(references), "total_bases": sum(map(len, references.values())),
                          "record_lengths": {key: len(value) for key, value in references.items()},
                          "ambiguous_base_count": sum(base not in "ACGT" for sequence in references.values() for base in sequence)},
            "expected": {"path": str(args.expected), "sha256": sha256_file(args.expected)} if args.expected else None,
        })
        expected = read_expected(args.expected, pairs, references, circular)
        original_pair_count = len(pairs)
        if args.multiplex:
            pairs = expand_panel_pairs(pairs, args.max_panel_combinations)
        report["provenance"]["panel"] = {
            "enabled": args.multiplex, "original_pair_count": original_pair_count,
            "source_oligo_count": original_pair_count * 2,
            "cross_pair_count": len(pairs) - original_pair_count,
            "unique_annealing_cores_searched": len(primers),
            "generated_pair_ids": [pair["pair_id"] for pair in pairs if pair.get("cross_pair")],
        }
        search = exhaustive_hits if args.engine == "exhaustive" else blast_hits
        if args.engine == "blast":
            report["limitations"].append(
                "BLAST discovery is heuristic, uses exact 7-base seeds and E-value 1000; full-length ungapped "
                "realignment validates only discovered sites. No-hit output never proves absence of binding sites."
            )
        hits, engine_provenance, issues = search(primers, references, circular, settings)
        report["provenance"].update(engine_provenance)
        report["issues"].extend(issues)
        for pair in pairs:
            result = enumerate_products(pair, hits, references, circular, settings, expected.get(pair["pair_id"], []))
            if result["unresolved_ambiguity"]:
                report["issues"].append(
                    f"Pair {pair['pair_id']}: ambiguous reference bases at potential binding sites; "
                    "binding and 3-prime mismatch counts remain unresolved"
                )
            if issues:
                result.setdefault("status_before_incomplete", result["status"])
                result["status"] = "incomplete"
            report["pairs"].append(result)
        report["complete_within_model"] = args.engine == "exhaustive" and not report["issues"]
        report["exhaustive"] = args.engine == "exhaustive" and not report["issues"]
        report["discovery_completed"] = not issues
        statuses = {pair["status"] for pair in report["pairs"]}
        report["status"] = next(status for status in (
            "incomplete", "intended_target_not_found", "potential_off_target", "no_expected_target",
            "no_off_target_found_within_search_scope",
        ) if status in statuses)
        return report, 2 if report["issues"] else 0
    except (ValueError, OSError, KeyError) as exc:
        report["issues"].append(str(exc))
        report["status"] = "incomplete"
        report["complete_within_model"] = False
        report["exhaustive"] = False
        report["discovery_completed"] = False
        for pair in report["pairs"]:
            pair.setdefault("status_before_incomplete", pair["status"])
            pair["status"] = "incomplete"
        return report, 2


def main(argv=None):
    args = build_parser().parse_args(argv)
    # Never replace an input with an error report, either.
    inputs = [args.pairs, args.reference] + ([args.expected] if args.expected else [])
    try:
        check_output_paths(inputs, [args.output])
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report, exit_code = run(args)
    try:
        write_json(args.output, report)
    except OSError as exc:
        print(f"Cannot write report: {exc}", file=sys.stderr)
        return 2
    print(f"{report['status']}: {args.output}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

````
