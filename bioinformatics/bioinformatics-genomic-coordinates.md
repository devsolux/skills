---
name: bioinformatics-genomic-coordinates
description: "Converts genomic intervals between coordinate conventions, normalises and compares variant representations, and detects assembly or contig-naming mismatches before they corrupt an analysis. Used whenever coordinates cross a format, tool, or assembly boundary - converting between BED, GFF/GTF, VCF, SAM/BAM, WIG, PSL, genePred, Picard interval_list, or region strings; reconciling 0-based half-open with 1-based inclusive; left-aligning or trimming indels; checking whether two variant records describe the same change; mapping genomic to transcript, CDS, or protein positions; auditing a BED/GTF/VCF for convention violations; or diagnosing GRCh37 vs hg19 vs GRCh38 vs T2T, chr-prefix, and liftover problems. Triggers include \"off by one\", \"0-based\", \"1-based\", \"half-open\", \"coordinate system\", \"left-align\", \"normalize variant\", \"bcftools norm\", \"chr prefix\", \"wrong genome build\", \"liftover\", \"REF mismatch\", and \"HGVS\"."
relations: "bioinformatics-alphagenome, bioinformatics-biopython, bioinformatics-geniml, bioinformatics-genomic-intelligence, bioinformatics-gtars, bioinformatics-onekgpd, bioinformatics-pathogen-variant-surveillance, bioinformatics-phylogenetics, bioinformatics-polars-bio, bioinformatics-primer-design, bioinformatics-pysam, bioinformatics-tiledbvcf"
metadata:
  category: "bioinformatics"
  display-name: "Genomic Coordinates"
  source-file: "bioinformatics/bioinformatics-genomic-coordinates.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Converts genomic intervals between coordinate conventions, normalises and compares variant representations, and detects assembly or contig-naming mismatches before they corrupt an analysis."
---

# Genomic Coordinates

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-genomic-coordinates --output /tmp/bioinformatics-genomic-coordinates-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Any time a coordinate crosses a boundary: between two file formats, between two
tools, between two assemblies, or between the genome and a transcript.

## The rule

**A coordinate is three facts, not one: the number, the convention it is written
in, and the assembly it was measured against.** Carry all three or the number is
not interpretable.

Coordinate errors are the quietest class of bug in genomics. An off-by-one BED
file parses, sorts, and intersects without complaint. A GRCh37 VCF joined against
a GRCh38 annotation returns rows. A right-shifted indel simply fails to match its
entry in ClinVar, and the result is a variant reported as novel. Nothing raises
an error; the answer is just wrong, and it is wrong in a direction that looks
plausible.

So: convert with the table, not from memory, and verify against the reference
whenever a reference is available.

## The two conversions

```
1-based inclusive  ->  0-based half-open :  start - 1,  end
0-based half-open  ->  1-based inclusive :  start + 1,  end
```

These formulas apply to nonempty spans on the same reference and strand. They do
not encode insertions, circular wraparound, liftover, or transcript mapping.

## Which format is which

| 0-based, half-open | 1-based, inclusive |
| --- | --- |
| BED, bedGraph, bigWig, narrowPeak | GFF3, GTF, VCF |
| BAM (binary POS), BCF (binary POS) | SAM text POS, CRAM absolute alignment start |
| PSL, genePred, refFlat | WIG, Picard interval_list |
| MAF (UCSC multiple alignment) | MAF (TCGA mutation annotation) |
| PyRanges, pybedtools | GRanges/IRanges, samtools & UCSC & Ensembl region strings |

Both "MAF" formats exist, they mean different things, and they disagree. UCSC
serves 0-based files through a 1-based browser box. `references/format-conventions.md`
has the full table with per-format detail.

```bash
cd scripts

python3 convert_coords.py --list                          # the table
python3 convert_coords.py --from bed --to gff chr1 999 1000
python3 convert_coords.py --from ucsc --to bed "chr7:5,530,601-5,530,625"
python3 convert_coords.py --from granges --to pyranges --input regions.tsv
```

```
contig  input                 output           length  status  detail
chr7    chr7:5530601-5530625  5530600-5530625  25      ok
```

Zero-length BED features (`chromStart == chromEnd`, a legal insertion point) are
reported as `unrepresentable` for an inclusive target because the converter lacks
feature semantics. GFF3 can encode insertion sites with equal endpoints and a
feature type; that is different from an ordinary single-base interval. Exit code
is 1 for invalid or unrepresentable output; valid zero-length half-open output
exits 0. Output is a diagnostic TSV/JSON table, not a rewritten GFF/VCF.

`--input` parses BED/bedGraph, GFF/GTF, literal-allele VCF REF spans, explicit
region strings, and three-column GRanges/PyRanges/Python TSVs. Other table rows
are conventions only: extract an interval with a native parser and pass a triple.
All bundled text readers expect uncompressed files.

## Variants are not intervals

For a simple VCF indel, `POS` normally identifies the unchanged padding base
before the event. At contig position 1 the padding can follow the event. Complex
substitutions need not have an unchanged anchor. And the same change can be written many ways:
`chr1:7:CAC:C`, `chr1:3:CAC:C` and `chr1:2:GCA:G` are one deletion. Joining,
deduplicating, or looking up variants before normalising loses real matches
silently, and it loses them preferentially in repeats, where indels concentrate.

Normalise — trim to parsimony, then left-align against the reference — before any
comparison:

```bash
python3 normalize_variant.py --fasta ref.fa chr1 7 CAC C
python3 normalize_variant.py --fasta ref.fa --split --input cohort.vcf
python3 normalize_variant.py --fasta ref.fa --compare chr1:7:CAC:C chr1:2:GCA:G
```

```
input         normalized    type      pos_shift  ref_check  changed
chr1:7:CAC:C  chr1:2:GCA:G  deletion  5          ok         yes
```

Literal alleles are checked against the FASTA using exact contig names. A
`MISMATCH` can indicate an assembly, sequence, strand, or coordinate error; stop
and investigate with `check_contigs.py` and sequence provenance. The helper
rejects unsplit ALT lists: use `--split` for independently normalized allele keys.
Its TSV discards genotypes and annotations; use `bcftools norm` for production
VCF rewriting. Symbolic/breakend/missing/spanning-deletion alleles are passed
through as `skipped`, without REF or structural validation.

The default left-shift window is 1,000 bp. If it prevents completion, the helper
returns `incomplete`, exits 1, and refuses an equivalence verdict. Increase
`--window` and rerun. Matching normalized keys tests individual literal alleles,
not haplotype equivalence across multiple records.

[HGVS applies the 3'-most rule](https://hgvs-nomenclature.org/stable/recommendations/general/)
to the reference sequence being described. For transcript `c.`/`n.` notation,
this means increasing genomic coordinates on a plus-strand gene and decreasing
coordinates on a minus-strand gene. The minus-strand direction can therefore
agree with VCF left-alignment; genomic `g.` notation shifts toward the contig
end. Details and exceptions: `references/variant-representation.md`.

## Check the assembly before trusting a join

```bash
python3 check_contigs.py --identify unknown.fa.fai
python3 check_contigs.py variants.vcf annotation.gtf --genome GRCh38.fa.fai
```

```
file          kind    contigs  naming        assembly  detail
ref.fa.fai    sizes   25       plain         GRCh37    24/24 primary chromosome lengths match;
                                                       chrM is 16569 bp, i.e. GRCh37/38 (rCRS MT)
```

The script reads `.fai`, `.chrom.sizes`, VCF headers, SAM headers, FASTA, BED,
and GTF/GFF, identifies the assembly from primary-chromosome lengths, and reports
detectable conflicts: naming mismatch, length
conflict, coordinates past a contig end, contigs present in one file only. Exit
code 1 on a detected conflict. `unknown`/`ambiguous` with exit 0 is not proof of
compatibility; lengths cannot detect same-length sequence changes or masking.
Reference contig supersets are expected. VCF header and record extents are both
checked when comparing; SV/gVCF spans require a native validator.

**GRCh37 and hg19 share primary nuclear coordinates, but differ in mitochondrial reference** — 16,569 bp (rCRS) versus
16,571 bp. Nuclear coordinates are identical, so a mixed pipeline runs fine and
only the mtDNA results are wrong. `check_contigs.py` reports which one it found.
Builds, naming schemes, ALT contigs, and liftover pitfalls:
`references/reference-builds.md`.

## Audit a file against its own format

```bash
python3 audit_intervals.py peaks.bed
python3 audit_intervals.py gencode.gtf --genome hg38.chrom.sizes
python3 audit_intervals.py cohort.vcf --genome GRCh38.fa.fai
```

Looks for the evidence that a coordinate mistake leaves behind:

| Finding | Interpretation |
| --- | --- |
| `start_below_one` in GFF/GTF | Invalid start; a convention error is one possible cause |
| `many_zero_length` in BED | Could be insertion sites or misencoded single-base features |
| `past_contig_end` | wrong assembly, or an off-by-one at the contig edge |
| `mixed_contig_naming` | Review exact names against the intended reference |
| `first_block_offset` | BED12 `blockStarts` written as absolute coordinates |
| `not_parsimonious` | untrimmed alleles; normalise before joining |
| `bad_alt_allele` | Ensembl/VEP `-` notation in a VCF, which has no anchor base |

Exit code 1 on any fatal finding. This is a targeted coordinate audit, not a full
format validator. Special VCF alleles produce `structural_extent_unchecked`;
circular GFF3 spans need feature-aware validation. The narrowPeak/broadPeak
readers do not interpret signal columns as BED thickStart/thickEnd.

## Transcript, CDS, and protein positions

`c.742` and `chr17:7,674,220` are both "position", and neither converts to the
other by arithmetic. Transcript coordinates count spliced bases in transcription
order — decreasing genomic coordinate on the minus strand — and `c.1` is the `A`
of the initiator `ATG`, not the start of the transcript.

The rules that get mis-remembered: there is no `c.0`; 5' UTR positions are
negative and 3' UTR positions take a `*`; GFF phase counts bases to skip when locating the next
complete codon within a CDS segment (retain them when joining coding exons), not `start % 3`; and a `c.` description is meaningless
without a versioned transcript accession, because the same variant numbers
differently in each transcript. `references/transcript-coordinates.md` has the
conversion procedure and the boundary cases.

Use VEP, Mutalyzer, or the `hgvs` package with the matching transcript model
for HGVS conversion. `bcftools csq` annotates haplotype-aware coding effects; it
is not a general genomic-to-HGVS converter.

## Reporting results

State the assembly next to the coordinates, every time.
`chr7:5,530,601-5,530,625` is not a location; `chr7:5,530,601-5,530,625 (GRCh38)`
is. Say which convention a coordinate column is in, in the column header or the
file's documentation. When a conversion produced a result, say which direction it
went.

## Verified scope

Reviewed the current VCF 4.5, SAM/BAM, CRAM 3, GFF3, UCSC, HGVS, Ensembl REST,
and bcftools manuals on 2026-10-01. Bundled standard-library helpers are tested
on synthetic fixtures; normalization is cross-checked against bcftools 1.24.
Transcript annotation and liftover tools are documented alternatives, not
executed whole-genome workflows. Source links are in the references below.

## References

- `references/format-conventions.md` — every format's convention, with per-format
  detail, BED12 block rules, region-string syntax, and tool behaviour.
- `references/variant-representation.md` — VCF allele conventions, the
  normalisation algorithm, equivalence checking, multi-allelic splitting, and how
  HGVS disagrees with VCF.
- `references/reference-builds.md` — build signatures, GRCh37 vs hg19, ALT
  contigs, naming schemes, and liftover failure modes.
- `references/transcript-coordinates.md` — genomic ↔ transcript ↔ CDS ↔ protein,
  HGVS numbering, phase, and transcript choice.


## Runtime notes

### Environment and dependencies

Requires Python 3.11+. Scripts use only the standard library - no third-party packages and no network access. Variant normalisation needs an uncompressed reference FASTA with exact contig names; .fai enables indexed access. Without .fai the entire FASTA is loaded into memory.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/format-conventions.md`](#resource-037261af271cc295)
- [`references/reference-builds.md`](#resource-70f5cc652623c4e1)
- [`references/transcript-coordinates.md`](#resource-909fb0f854dd2ddb)
- [`references/variant-representation.md`](#resource-c7625a16ef26fba5)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/audit_intervals.py`](#resource-5c959ac9b82bca80)
- [`scripts/check_contigs.py`](#resource-5b610024ccfe5f09)
- [`scripts/convert_coords.py`](#resource-4afb43988b2124ae)
- [`scripts/normalize_variant.py`](#resource-add9da486cd80d6d)

<a id="resource-037261af271cc295"></a>

### `references/format-conventions.md`

<!-- embedded-resource: {"path":"references/format-conventions.md","encoding":"utf-8","bytes":12325,"sha256":"d51bd8ab5156055f94c9e9bae02cd65fd1dd4e289c7c39dc9b445367f56de79d"} -->
````markdown
# Coordinate conventions, format by format

Two independent choices define a convention, and formats mix them freely:

- **Base**: is the first base of a contig called 0 or 1?
- **Closure**: is the end coordinate part of the interval (inclusive) or one past
  it (half-open)?

There is no correlation between a format's age, its authorship, or its purpose and
which pair it picked. UCSC alone ships both.

## The table

| Format | Convention | Length | Notes |
| --- | --- | --- | --- |
| BED (3/6/12) | 0-based half-open | `end - start` | `chromStart` may be 0 |
| bedGraph | 0-based half-open | `end - start` | despite sitting next to WIG |
| bigWig / bigBed | 0-based half-open | `end - start` | binary; matches BED |
| narrowPeak / broadPeak | 0-based half-open | `end - start` | BED6+4 and BED6+3 |
| WIG (fixedStep, variableStep) | 1-based inclusive | `end - start + 1` | the trap next to bedGraph |
| GFF3 | 1-based inclusive | `end - start + 1` | `start <= end` always |
| GTF / GFF2 | 1-based inclusive | `end - start + 1` | GENCODE, Ensembl |
| VCF text | 1-based POS | `len(REF)` for literal REF span | event span can differ; BCF binary POS is 0-based |
| SAM (text) | 1-based inclusive | from CIGAR | `POS` is the leftmost mapped base |
| BAM (binary) | 0-based | from CIGAR | encoded alignment start |
| CRAM | 1-based absolute alignment start | from alignment | AP can be delta encoded; do not treat it as BAM |
| genePred / refFlat | 0-based half-open | `end - start` | `exonEnds` are exclusive |
| PSL (BLAT) | 0-based half-open | `end - start` | see the minus-strand note below |
| Picard interval_list | 1-based inclusive | `end - start + 1` | GATK targets, bait sets |
| MAF — Mutation Annotation | 1-based inclusive | `End - Start + 1` | TCGA somatic calls |
| MAF — Multiple Alignment | 0-based half-open | `size` field | UCSC whole-genome alignments |
| samtools / tabix region string | 1-based inclusive | `end - start + 1` | `chr3:1000-2000` is 1001 bp |
| UCSC browser position box | 1-based inclusive | `end - start + 1` | 1-based UI over 0-based files |
| Ensembl REST region string | 1-based inclusive | `end - start + 1` | `chr:start..end:strand` |
| IGV locus box | 1-based inclusive | `end - start + 1` | matches the UCSC box |
| Bioconductor GRanges / IRanges | 1-based inclusive | `width()` | R ecosystem default |
| PyRanges / pybedtools | 0-based half-open | `End - Start` | Python ecosystem default |

`scripts/convert_coords.py --list` prints its supported convention names. It
converts explicit interval triples; its limited file readers are listed in
`../SKILL.md`. It is not a native parser for every format in this table.

## The conversions worth memorising

For ordinary nonempty spans, these two transformations cover the base/closure change:

```
1-based inclusive  ->  0-based half-open :  start - 1,  end
0-based half-open  ->  1-based inclusive :  start + 1,  end
```

For these nonempty spans on one reference, only the start changes. This rule
does not describe strand reversal, insertions, circular features, or liftover.

## Per-format detail

### BED

`chromStart` is 0-based, `chromEnd` is exclusive. The first base of a chromosome
is `0 1`. A single base at 1-based position 100 is `99 100`.

`chromStart == chromEnd` is a **legal zero-length feature** — an insertion point
between two bases, used by some variant tracks. Converting it requires feature
semantics. GFF3 represents an insertion after base N with start=end=N; the same
numbers can also denote a one-base feature. The generic converter reports
`unrepresentable` for inclusive targets instead of guessing the feature meaning.

BED12 block fields have exact rules that hand-written files routinely break:

- `blockStarts` are offsets **from `chromStart`**, not absolute coordinates.
- `blockStarts[0]` must be `0`.
- `chromStart + blockStarts[-1] + blockSizes[-1]` must equal `chromEnd`.
- `blockCount` must equal the length of both lists.

`thickStart`/`thickEnd` delimit the CDS and must lie within `chromStart`/`chromEnd`;
`thickStart == thickEnd` marks a non-coding transcript.

narrowPeak's tenth column, `peak`, is an offset **from `chromStart`**, or `-1` when
no summit was called. Adding it to `chromStart` gives the summit; treating it as an
absolute coordinate puts the summit on the wrong chromosome arm.

### GFF3 and GTF

Both are 1-based inclusive across nine tab-separated columns. `start <= end` is
required **regardless of strand** — a minus-strand exon is still written with the
smaller coordinate first, and orientation lives only in column 7. A GFF file with
`start > end` is corrupt, not reverse-stranded.

`start == 0` violates the format; inspect provenance before deciding that an
entire file needs a shift. GFF3 circular features may have end larger than the
landmark length to encode crossing its origin. The `##FASTA` directive terminates
feature rows and introduces an optional sequence section.

Column 8 is **phase** in GFF3 and **frame** in GTF, and they mean the same thing:
the bases to skip from the transcriptional start of this segment to find the
next complete codon. Retain those bases when concatenating CDS segments: they
complete the codon begun in the preceding exon. Values are `0`, `1`, `2`, or `.`. It is not the reading
frame of the feature's start position, and it is not `start % 3`. Every CDS
feature should declare it; a missing phase requires annotation-specific review.

Attribute syntax differs and parsers key on it:

```
GFF3   ID=exon1;Parent=transcript1;gene_name=TP53
GTF    gene_id "ENSG00000141510"; transcript_id "ENST00000269305";
```

A `.gtf` file containing GFF3 attributes may fail or lose attributes in readers
that choose a parser from the extension.

`exon_number` in GTF counts in **transcription order**, so on the minus strand
exon 1 has the largest genomic coordinate. Sorting exons by coordinate and
numbering them reproduces the right answer only on the plus strand.

### VCF

`POS` is 1-based and refers to the first base of `REF`. The interval a record
occupies is `POS` to `POS + len(REF) - 1`.

For a simple indel, the unchanged padding base normally precedes the event;
at the beginning of a contig, it follows it. Complex substitutions need not have
an unchanged padding base.

```
reference   ...  A  C  G  T  T  T  A  ...
positions        4  5  6  7  8  9 10

deletion of TT at 8-9    POS=7  REF=TTT   ALT=T
insertion of AA after 7  POS=7  REF=T     ALT=TAA
SNV at 7                POS=7  REF=T     ALT=G
```

This illustrates padding before normalization; the deletion shifts left in its
T repeat. `-` is not a VCF allele. `POS=0` and `POS=N+1` can occur in telomeric
breakend records, whose REF/ALT need structural interpretation. `*` is a spanning
deletion allele. Symbolic alleles and gVCF reference blocks cannot be reduced to
`len(REF)`: VCF 4.5 uses allele-specific `SVLEN` and reference-block `FORMAT/LEN`,
with legacy `INFO/END` retained for compatibility. Read the declared version.

Allele representation has its own reference: `variant-representation.md`.

### SAM, BAM, CRAM

SAM text `POS` is 1-based; BAM stores a 0-based position. CRAM absolute
alignment starts are 1-based and may be delta encoded. The library interface
is a separate contract from the physical format:

- `pysam`'s `AlignedSegment.reference_start` is **0-based**.
- `pysam`'s `.pos` is the same 0-based number.
- The `POS` you see in `samtools view` output is **1-based**.

`reference_end` in pysam is 0-based exclusive, and is `None` for unmapped reads.
`pysam.AlignmentFile.fetch(contig, start, end)` takes **0-based half-open**
coordinates, but `fetch(region="chr1:100-200")` takes a **1-based inclusive**
region string. The same method, two conventions, chosen by which argument you pass.

### Region strings

`RNAME[:STARTPOS[-ENDPOS]]`, 1-based, both endpoints included, so `chr3:1000-2000`
spans 1001 bases.

Omitting the end does **not** mean a single base. `chr2:1000000` means position
1,000,000 to the end of the chromosome. `scripts/convert_coords.py` refuses a
region string without an explicit end rather than guessing which reading was meant.

GRCh38 contig names can contain colons — `HLA-DRB1*12:17` is a real contig — so a
region string is ambiguous without escaping. htslib resolves this with braces:

```
{HLA-DRB1*12:17}          the whole contig
{HLA-DRB1*12:17}:100-200  a region on it
```

Commas as thousands separators are accepted by htslib with
`HTS_PARSE_THOUSANDS_SEP` and by the UCSC and IGV boxes, so `chr1:1,000,000-2,000,000`
is valid input in most places and invalid in most file formats.

### The UCSC split

The UCSC Genome Browser displays and accepts 1-based inclusive coordinates in its
position box, while the BED files it serves and consumes are 0-based half-open.
Both are correct; they are different interfaces to the same data. A coordinate
copied out of the browser window into a BED file is one base too far right.

The UCSC Table Browser applies the same split per output format: BED output is
0-based, "all fields from selected table" output of a genePred table is 0-based,
and the position column shown in the browser is 1-based.

### PSL

PSL uses 0-based half-open coordinates. For DNA query alignments, `qStart` and
`qEnd` remain on the **forward query**, even when the query strand is minus.
The per-block `qStarts` list instead uses reverse-complement coordinates on a
minus query. Convert a reverse-coordinate block `[q, q + size)` to the forward
query as `[qSize - q - size, qSize - q)`. Translated PSL may carry a second strand
character for the target and uses different block-size units; use a PSL parser.

## Tool behaviour

`bedtools` interprets recognized BED, GFF, and VCF inputs in their own
conventions. Do not shift GFF columns and still label the result GFF. Output
depends on the subcommand and options: `intersect -wa/-wb` preserves original
records, and BAM input can produce BAM output. Do not assume all output is BED.
Sorting is required for `-sorted` and indexing, not every bedtools operation.

`bedtools slop` and `flank` require `-g` with chromosome sizes and clip to those
bounds; omitting it is a usage error, not permission to emit negative starts.

`rtracklayer::import()` converts BED coordinates to GRanges on read and export
converts back. When manually constructing GRanges from BED numbers, adjust the
start explicitly. Library accessors should be checked independently of file
encodings (for example pysam `VariantRecord.pos` versus `.start`).

## Official sources reviewed 2026-10-01

- [UCSC format specifications](https://genome.ucsc.edu/FAQ/FAQformat.html): BED,
  PSL, genePred, WIG, MAF and BED-derived formats.
- [GENCODE GTF format](https://www.gencodegenes.org/pages/data_format.html).
- [GFF3 specification](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md):
  insertion sites, circular landmarks, phase and embedded FASTA.
- [VCF 4.5 and BCF](https://samtools.github.io/hts-specs/VCFv4.5.pdf),
  [SAM/BAM](https://samtools.github.io/hts-specs/SAMv1.pdf),
  [CRAM 3](https://samtools.github.io/hts-specs/CRAMv3.pdf).
- [pysam API](https://pysam.readthedocs.io/en/latest/api.html).
- [Ensembl sequence-region endpoint](https://rest.ensembl.org/documentation/info/sequence_region):
  use `X:1000000..1000100:1` or `:-1`, not a `+`/`-` REST strand. The converter
  accepts those signs as input convenience and emits numeric Ensembl strands.
  Public GET, no key; at most 10 Mb per request, no pagination. A 101-base
  plus/minus pair was fetched and reverse-complement checked during this review.
- [bedtools intersect](https://bedtools.readthedocs.io/en/latest/content/tools/intersect.html),
  [slop](https://bedtools.readthedocs.io/en/latest/content/tools/slop.html),
  [flank](https://bedtools.readthedocs.io/en/latest/content/tools/flank.html).

- [GenomicRanges introduction](https://bioconductor.org/packages/release/bioc/vignettes/GenomicRanges/inst/doc/GenomicRangesIntroduction.html),
  [pybedtools interval accessors](https://daler.github.io/pybedtools/intervals.html),
  [PyRanges coordinate operations](https://pyranges1.readthedocs.io/en/latest/how_to_genomic_ops.html).
  These library conventions were documentation-checked, not separately installed
  for this standard-library helper suite.

````

<a id="resource-70f5cc652623c4e1"></a>

### `references/reference-builds.md`

<!-- embedded-resource: {"path":"references/reference-builds.md","encoding":"utf-8","bytes":7993,"sha256":"4c114bbb18b2c01b99f89ddd7b792a69090d39473d45df1cdff054ef6773be43"} -->
````markdown
# Reference builds, contig naming, and liftover

A coordinate is meaningless without the assembly it was measured against. Two
files can share contig names, share a coordinate range, join cleanly, and refer
to different parts of the genome.

All lengths below were read from the UCSC `bigZips` `chrom.sizes` for each
assembly; all 24 nuclear lengths in the bundled tables were rechecked against
those downloads on 2026-10-01. GRCh37 mitochondrial context is documented by UCSC. `scripts/check_contigs.py` carries the same table and
matches files against it.

## Discriminating lengths

| Contig | GRCh37 / hg19 | GRCh38 / hg38 | T2T-CHM13v2.0 / hs1 |
| --- | --- | --- | --- |
| chr1 | 249,250,621 | 248,956,422 | 248,387,328 |
| chr2 | 243,199,373 | 242,193,529 | 242,696,752 |
| chrX | 155,270,560 | 156,040,895 | 154,259,566 |
| chrY | 59,373,566 | 57,227,415 | 62,460,029 |
| chrM / MT | 16,571 *(hg19)* / 16,569 *(GRCh37)* | 16,569 | 16,569 |

```bash
python3 check_contigs.py --identify unknown.fa.fai
```

## GRCh37 is not hg19

They are the same assembly for every primary chromosome except the
mitochondrion. UCSC's hg19 kept the older `NC_001807` sequence at **16,571 bp**;
GRCh37 adopted the revised Cambridge Reference Sequence (rCRS, `NC_012920`) at
**16,569 bp**. GRCh38 also uses rCRS, so chrM length distinguishes hg19 from
everything else but does not distinguish GRCh37 from GRCh38.

Consequences:

- Mitochondrial coordinates and alleles cannot be compared by renaming alone;
  some positions agree while others shift or refer to different bases.
- Use reference-aware sequence mapping and allele checks, or re-call from reads,
  before comparing mtDNA calls. Re-calling is not the only possible conversion.

The two also differ in naming and in alternate-haplotype handling:

| | GRCh37 (Ensembl/NCBI) | hg19 (UCSC) |
| --- | --- | --- |
| Autosomes | `1`, `2`, … | `chr1`, `chr2`, … |
| Mitochondrion | `MT` (16,569) | `chrM` (16,571) |
| Alt haplotypes | `GL000250.1`-style | 9 `chr6_cox_hap2`-style contigs |
| Unplaced | `GL000191.1`-style | `chrUn_gl000191` |

### The b37 family

`b37` (Broad) is GRCh37 with plain naming and rCRS `MT`. `hs37d5` (1000 Genomes
phase 2) is b37 plus a decoy contig (`hs37d5`) and the EBV genome. Shared primary
sequences can use an audited name map without liftover. Whole files are not
equivalent: decoy/EBV records have no counterpart in a smaller reference, and
reads may map elsewhere or remain unmapped when decoys are removed.

## GRCh38 and its ALT contigs

The base UCSC `hg38.chrom.sizes` download checked in this review has 455
sequences: 25 primary/mitochondrial, **261 `_alt`**, 42 `_random`, and 127 `chrUn_`.
These counts describe that download, not every GRCh38 patch or analysis set. The ALT contigs are alternate representations of
regions that are genuinely polymorphic — mostly MHC, and the HLA haplotypes.

ALT sequence can affect multi-mapping, MAPQ and downstream coverage. The
outcome depends on the aligner and its ALT handling; equal alignments do not
universally receive MAPQ 0. Use the reference bundle and ALT-aware alignment
procedure documented for the chosen pipeline. A no-ALT set is a distinct
analysis choice, not a universal default.

Some analysis sets mask duplicated regions such as chrY PARs. Contig lengths
cannot reveal masking or same-length substitutions. Record the exact FASTA
checksum and sequence dictionary, not just a build label.

Patch releases (`GRCh38.p13`, `p14`) add `_fix` and new `_alt` contigs but never
move a coordinate on a primary chromosome. Shared unchanged sequences keep their coordinates; patch-contig availability differs.

## T2T-CHM13

CHM13v2.0/hs1 is a different assembly, not a GRCh38 patch. Many coordinates
shift and newly resolved sequence may lack a GRCh38 counterpart. The v2.0
bundle includes chromosome Y from HG002, not the CHM13 cell line. Choose
annotations explicitly released for the target assembly and treat unresolved
or multi-mapped liftover regions as such.

## Contig naming

Four naming schemes are in circulation for the same chromosome:

```
chr1            UCSC
1               Ensembl, NCBI, GATK b37
NC_000001.11    RefSeq accession (GRCh38); NC_000001.10 is GRCh37
CM000663.2      GenBank accession (GRCh38); CM000663.1 is GRCh37
```

Note that the accession's version suffix, not the base accession, carries the
build. `NC_000001.10` and `NC_000001.11` differ only in the last character and
are different assemblies.

When sequences are proven identical, renaming is the fix; `bcftools annotate --rename-chrs`, `samtools reheader`,
and a two-column mapping file all do it. Two rules:

- Rename the **smaller, cheaper** file, and rename it to match the reference —
  never rename the reference.
- `chrM` ↔ `MT` is safe only after confirming the mitochondrial sequences match.
  GRCh37/GRCh38 commonly use rCRS, while hg19 uses a different chrM. This says
  nothing about nuclear compatibility between GRCh37 and GRCh38.

An ordinary text join across naming schemes may not error. It returns the rows that happen to
match — often zero, sometimes a misleading subset when one file is partly
renamed. `check_contigs.py` reports style and exact-name conflicts, but alias folding
is diagnostic only. The normalizer requires exact FASTA names and does not
silently map `chrM` to `MT` or a case variant.

## Liftover

`liftOver` (UCSC, with a `.chain` file) and `CrossMap` (which also handles BAM,
VCF, and BigWig) are the working tools. Both depend on a specific source-to-target chain and supported format semantics:

- **Coordinates can vanish.** A region deleted from the newer assembly has no
  target. liftOver writes these to its unmapped file, which is easy to ignore and
  should be counted every time.
- **Mappings can be one-to-many.** A region duplicated in the target maps to
  several places; taking the first is a silent choice.
- **Strand can flip.** Inverted segments between builds mean a plus-strand
  feature lifts to the minus strand. Interval files carry this fine; anything
  where sequence orientation matters (primer sites, guide RNAs, motif hits) does
  not.
- **Interval endpoints can lift independently.** A long feature can lift to a
  different length, or split.
- **Variants need more than coordinates.** After lifting a VCF, `REF` may no
  longer match the new reference, and if the segment inverted, `REF` and `ALT`
  need reverse-complementing. CrossMap has VCF-specific handling and rejected-record output; inspect both
  mapped and unmapped files. Support varies by variant type, and a successful
  coordinate mapping alone does not establish allele or genotype correctness. Always re-run `normalize_variant.py` against the *target* reference
  afterwards and count the `MISMATCH` rows.

Lifting twice — 37 → 38 → 37 — does not reliably return the original
coordinates. Reprocessing reads against the target build can avoid some liftover losses,
but accuracy still depends on the pipeline; it is not a universal guarantee.

## A note on what to record

Coordinates in a results table, a figure, or a supplementary file should say
which build they are in, next to the numbers. "chr7:5,530,601-5,530,625" is not a
location. "chr7:5,530,601-5,530,625 (GRCh38)" is.


## Official sources reviewed 2026-10-01

- UCSC size tables: [hg19](https://hgdownload.soe.ucsc.edu/goldenPath/hg19/bigZips/hg19.chrom.sizes),
  [hg38](https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.chrom.sizes),
  [hs1](https://hgdownload.soe.ucsc.edu/goldenPath/hs1/bigZips/hs1.chrom.sizes).
- [UCSC assembly FAQ](https://genome.ucsc.edu/FAQ/FAQreleases.html): mitochondrial
  reference and naming differences. Sizes are signatures, not sequence checksums.
- [T2T CHM13 release notes](https://github.com/marbl/CHM13): v2.0 and HG002 Y.
- [CrossMap documentation](https://crossmap.readthedocs.io/en/latest/): format-specific
  mapping and VCF limitations. No whole-genome liftover was executed in this review.

````

<a id="resource-909fb0f854dd2ddb"></a>

### `references/transcript-coordinates.md`

<!-- embedded-resource: {"path":"references/transcript-coordinates.md","encoding":"utf-8","bytes":8385,"sha256":"5a4d68fa2bce75c945b933cf980ddb1c91f6279dfded64afa4e1f700173836ac"} -->
````markdown
# Transcript, CDS, and protein coordinates

Four coordinate spaces describe the same locus, and a position number is
meaningless without saying which one it is in.

| Space | Prefix | Origin | Counts |
| --- | --- | --- | --- |
| Genomic | `g.` | contig base 1 | every base, introns included |
| Transcript | `n.` | transcript base 1 | spliced bases, UTRs included |
| Coding | `c.` | the `A` of the initiator `ATG` | spliced coding bases |
| Protein | `p.` | initiator methionine | residues |

"Position 250" in a paper, a spreadsheet column, or a variant list is ambiguous
between all four, and the four differ by hundreds of bases.

## Genomic to transcript

The transcript is the concatenation of its exons in **transcription order**.
Introns are not numbered. On the minus strand, transcription order is decreasing
genomic coordinate, and the transcript sequence is the reverse complement.

Synthetic worked example of a two-exon minus-strand transcript (not a real
GRCh38 annotation):

```
exon 2:  chr1:1,000-1,099   (100 bp)   transcribed second
exon 1:  chr1:2,000-2,199   (200 bp)   transcribed first
```

Transcript position 1 is genomic 2,199 — the *highest* coordinate. Positions
1–200 walk down exon 1 to genomic 2,000; position 201 jumps to genomic 1,099;
positions 201–300 walk down exon 2 to genomic 1,000.

Converting a genomic position to a transcript position:

1. Confirm the position falls inside an exon. If it does not, it is intronic and
   has no plain transcript coordinate — see the intronic notation below.
2. Sum the lengths of all exons before it in transcription order.
3. Add its offset within its own exon, counted in transcription order:
   `pos - exon_start + 1` on the plus strand, `exon_end - pos + 1` on the minus.

Getting step 3's strand handling wrong is the single most common error here, and
it fails silently: the number produced is a valid transcript coordinate, just the
wrong one, mirrored within the exon.

## Transcript to coding

`c.1` is the first base of the initiator codon, not the first base of the
transcript. If the 5' UTR is 150 bases long, transcript position 151 is `c.1`.

HGVS coding numbering has no zero and uses four distinct forms:

| Region | Notation | Example |
| --- | --- | --- |
| 5' UTR | negative, counting back from `c.1` | `c.-15` |
| CDS | positive | `c.742` |
| 3' UTR | `*`, counting from the base after the stop codon | `c.*23` |
| Intron | nearest exonic base, then offset | `c.742+3`, `c.743-12` |

Intronic offsets are relative to the nearest exon boundary: `+` counts forward
from the last base of the preceding exon, `-` counts back from the first base of
the following exon. Bases in the 5' half of an intron take the `+` form, those in
the 3' half take the `-` form. `c.742+1` and `c.742+2` are the donor
dinucleotide; `c.743-2` and `c.743-1` are the acceptor positions. For an odd-length intron,
the midpoint uses the upstream `+` form. An intronic HGVS description needs a
genomic reference with the versioned transcript model; a spliced transcript
accession alone does not contain those intronic bases.

There is no `c.0`. A tool that emits one has an off-by-one at the UTR boundary.

## Coding to protein

```
codon      = (c_pos - 1) // 3 + 1
in_codon   = (c_pos - 1) %  3 + 1     # 1, 2 or 3
```

`p.1` is the initiator methionine. `c.1`, `c.2` and `c.3` all map to `p.1`, so
protein coordinates lose information — three different nucleotide variants share
one protein position, and two of them may be synonymous.

This formula maps a positive coding-base position to a codon index. Predicting
a protein change additionally needs alleles, transcript sequence, phase, splice
effects and the genetic code; it is not an arithmetic conversion of a variant. A protein
position corresponds to three nucleotide positions, and a protein *change*
usually corresponds to several possible nucleotide changes. Back-translating a
`p.` description into a genomic coordinate requires the transcript sequence and
still may be ambiguous. Never do it arithmetically.

## Phase, and why it is not frame

GFF3 column 8 (`phase`, called `frame` in GTF) locates the next complete codon
from the transcriptional start of this CDS segment. Do not remove phase bases
from each exon before concatenation: they can complete the preceding codon.
It takes the values 0, 1, and 2.

It is not `start % 3`, and it is not a property of the genomic position. It is
determined by how many coding bases precede this feature in the transcript:

```
phase = (3 - (coding_bases_before_this_CDS % 3)) % 3
```

A complete CDS beginning at its initiation codon starts at phase 0. Partial
CDSs can start with nonzero phase; special translation annotations can break
the simple cumulative-length rule. On the minus strand, "start of
the feature" means the end with the **higher** genomic coordinate, because that is
where translation reaches first.

Concatenating CDS features in genomic order and translating produces protein for
plus-strand genes and nonsense for minus-strand genes. On the minus strand, either reverse-complement the concatenated genomic-order
segments once, or reverse-complement each segment and join in transcription
order. Doing both reversals of segment order gives the wrong sequence.

Check whether the annotation includes the stop codon in CDS rows. GENCODE GTF
uses separate stop_codon features; blindly treating the CDS end as the end of
the HGVS coding reference can move the c.* boundary by three bases.

## Which transcript

A gene has many transcripts and the same variant gets a different `c.` and `p.`
in each. A `c.` description without a versioned transcript accession is not
actionable.

| Source | Default choice |
| --- | --- |
| MANE Select | one transcript per protein-coding gene, identical in RefSeq and Ensembl |
| Ensembl canonical | MANE Select where one exists, otherwise Ensembl's own rule |
| RefSeq Select | one per gene, not always the same as Ensembl canonical |
| UCSC canonical | track-dependent; inspect the actual selection and release |
| VEP output | transcript consequences depend on options and format; VCF CSQ can contain several in one row |

MANE Select provides a matched RefSeq/Ensembl transcript pair for supported
human genes. It is a useful reporting baseline, not proof that other isoforms
are irrelevant; MANE Plus Clinical adds transcripts needed for some clinically
relevant variants. Preserve the transcript used by the original evidence.

The version suffix matters. `ENST00000269305.9` and `ENST00000269305.8` can differ
in exon boundaries, UTR or CDS sequence. Which coordinates change depends on
where the annotation differs; UTR length alone does not shift every c. number. Record the version; a bare `ENST00000269305` is under-specified.

## Two traps at boundaries

**Exon edges.** A variant at the last base of an exon is exonic in one transcript
and intronic in another whose exon is two bases shorter. Its consequence changes
from missense to splice-region accordingly. This is a real disagreement between
annotation sources, not a bug in either.

**Indels near boundaries.** HGVS shifts indels 3'-most along the *transcript*;
VCF left-aligns along the *genome*. On a minus-strand transcript, 3' shifting runs toward decreasing genomic
coordinates and can agree with VCF left-alignment. On the plus strand the
directions oppose. Exon-junction exceptions constrain HGVS shifting, so do not
move an event across a splice boundary by repeat arithmetic alone. See `variant-representation.md`.

Both are reasons to convert with a tool that holds the transcript model — VEP,
Mutalyzer, or the `hgvs` Python package — rather than by
arithmetic on exon coordinates.


## Official sources reviewed 2026-10-01

- [HGVS numbering](https://hgvs-nomenclature.org/stable/background/numbering/) and
  [general recommendations](https://hgvs-nomenclature.org/stable/recommendations/general/).
- [GENCODE GTF format](https://www.gencodegenes.org/pages/data_format.html).
- [GFF3 phase](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md).
- [NCBI MANE](https://www.ncbi.nlm.nih.gov/refseq/MANE/).
- [VEP output documentation](https://github.com/Ensembl/ensembl-vep): use the
  documented output-format and transcript-selection options for the installed
  release. No clinical transcript conversion was executed for this refresh.

````

<a id="resource-c7625a16ef26fba5"></a>

### `references/variant-representation.md`

<!-- embedded-resource: {"path":"references/variant-representation.md","encoding":"utf-8","bytes":8103,"sha256":"98656413c9f412a3c0749b6f2309762318593d3d670e6a1f39b90259998fa34a"} -->
````markdown
# Variant representation and normalisation

The same change to a genome can be written many ways. Two records that share no
field values can describe one variant, and two records with identical `POS` can
describe different ones. Comparisons, joins, deduplication, or annotation lookups can lose real matches
when equivalent alleles are represented differently. Normalizing literal alleles
reduces that problem; it does not solve every form of haplotype equivalence.

## Why one variant has many spellings

Take this reference:

```
position    1  2  3  4  5  6  7  8  9 10
base        G  G  C  A  C  A  C  A  C  T
```

Deleting `AC` from the `CACACAC` run yields `GGCACACT` no matter which adjacent
`AC` you remove. All of these are the same variant:

```
POS=7  REF=CAC  ALT=C
POS=5  REF=CAC  ALT=C
POS=3  REF=CAC  ALT=C
POS=2  REF=GCA  ALT=G
```

Any caller may emit any of them. Repeat regions, which is where indels
concentrate, are exactly where the ambiguity is worst.

Redundant flanking bases add a second axis. `POS=3 REF=CA ALT=CT` and
`POS=4 REF=A ALT=T` are the same SNV; the first just carries a base that does not
change.

## The normalisation rule

A variant is normalised when it is **parsimonious** (as few bases as possible,
while keeping at least one) and **left-aligned** (shifted as far towards the
start of the contig as it can go without changing the sequence it describes).
This is the definition from Tan, Abecasis & Kang, *Unified representation of
genetic variants*, Bioinformatics 31(13):2202–2204, 2015, and it is what
`bcftools norm` and `vt normalize` implement.

The procedure:

1. While the alleles all end with the same base: if any allele is down to one
   base, extend every allele one base to the left using the reference and
   decrement `POS`; then drop the last base of every allele.
2. While every allele has at least two bases and they all start with the same
   base: drop the first base of every allele and increment `POS`.

Step 1 walks the variant left through a repeat. Step 2 strips redundant padding.
At the contig start, do not extend past base 1. The helper bounds left-extension
with `--window` and reports `incomplete` if that limit stops normalization:

```bash
python3 normalize_variant.py --fasta ref.fa chr1 7 CAC C
# chr1:7:CAC:C  ->  chr1:2:GCA:G   pos_shift 5
```

`pos_shift` is positive when left-alignment moved the anchor left through a
repeat, negative when trimming moved it right onto a shorter, equivalent record.

## Checking equivalence

Normalise both and compare the four fields:

```bash
python3 normalize_variant.py --fasta ref.fa \
    --compare chr1:7:CAC:C chr1:3:CAC:C chr1:2:GCA:G
# verdict: identical -- all 3 records normalise to chr1:2:GCA:G
```

The verdict goes to stderr so the per-record table on stdout stays parseable.

## Normalisation needs the right reference

Left-alignment reads reference bases. Handed the wrong assembly it will produce a
confident, wrong answer, so the `REF` field is checked against the FASTA first and
a mismatch stops that record:

```
ref_check  MISMATCH   REF says A but the reference has C at chr1:3
```

A `REF` mismatch is evidence of inconsistent inputs, not a diagnosis of the
cause. Check assembly, exact contig names, strand, sequence versions, and
coordinates. Sequence masking and reference errors can also matter. A matching
REF at a few sites does not prove that the whole assembly matches.

## Multi-allelic records

`ALT=G,GG` contains two alternatives sharing a record. Normalization can operate
on a multiallelic site jointly; its shared representation is not necessarily the
same as the independently normalized biallelic keys. Choose the representation
needed for comparison. This helper only normalizes one literal ALT at a time
and rejects unsplit lists:

```bash
python3 normalize_variant.py --fasta ref.fa --split --input cohort.vcf
```

This produces allele-key TSV/JSON and **does not preserve INFO, FORMAT, GT, or
sample identity**. For a VCF workflow use the native tool, for example:

```bash
bcftools norm -m -any -f ref.fa -c e --old-rec-tag ORIG cohort.vcf -Ov -o normalized.vcf
```

`bcftools norm` handles splitting and reference-based normalization in one
command. Field handling depends on declared `Number=A/R/G`, ploidy and options;
it is not a blanket duplication of non-A fields. Review genotype projection
(`--multi-overlaps 0|.`), allele depths (`--keep-sum AD`), and provenance before
using the split output for frequency or dosage calculations. Tested with a tiny
multiallelic GT/AD/PL fixture under bcftools 1.24.

## The other direction: HGVS shifts right

VCF normalization conventionally left-aligns on the genome. HGVS instead uses
the 3'-most position on the described reference: *"in the case of ambiguity, the most 3'
position possible of the reference sequence is arbitrarily assigned to have been
changed."* The shift can differ between genomic and transcript descriptions of one
variant; it is not always opposite in genomic direction.

Worse, HGVS's "3'" is relative to **the reference sequence being described**:

| Description | Shifted towards | On a plus-strand gene | On a minus-strand gene |
| --- | --- | --- | --- |
| VCF `POS` | contig start | leftmost genomic | leftmost genomic |
| HGVS `g.` | contig end | rightmost genomic | rightmost genomic |
| HGVS `c.` / `n.` / `p.` | transcript 3' end | rightmost genomic | **leftmost** genomic |

So for a minus-strand gene, an HGVS `c.` description and a left-aligned VCF
record can coincide. On the plus strand, they can differ in repeats.
Never convert between the two by adjusting coordinates; round-trip through a
tool that knows the transcript model (VEP, Mutalyzer, `hgvs` in Python).
The HGVS exon-junction exceptions also apply; a blind transcript shift is unsafe.
`bcftools norm --gff-annot` supports transcript-aware right-alignment on forward
transcripts, but does not create a general HGVS description.

## Symbolic and structural alleles

Symbolic alleles (`<DEL>`, `<DUP>`, etc.), breakend replacement strings, missing
ALT `.`, and spanning-deletion ALT `*` are outside this helper's literal-allele
normalization. Breakends can include local inserted sequence, and their REF
need not always be a single base. They pass through unchanged with `ref_check =
skipped`; this does not validate their REF, structural syntax, or event extent.

In VCF 4.5, symbolic structural alleles use per-ALT positive `SVLEN`; legacy
`END` and negative deletion lengths have backward-compatibility rules. gVCF
reference blocks use `FORMAT/LEN` in the current specification. Follow the file's
declared version and use a native structural-variant validator/comparator.

`*` represents sequence absent due to an overlapping deletion. It may occur in
sample genotypes, but should not be counted as a separate newly discovered
sequence-change event at that position. Frequency handling is analysis-specific.

## What to run before comparing two variant sets

```bash
# 1. same assembly, same contig naming?
python3 check_contigs.py setA.vcf setB.vcf --genome ref.fa.fai

# 2. structural conventions intact?
python3 audit_intervals.py setA.vcf --genome ref.fa.fai

# 3. split, check REF, trim, left-align -- both sets, same reference
python3 normalize_variant.py --fasta ref.fa --split --input setA.vcf -o A.norm.tsv
python3 normalize_variant.py --fasta ref.fa --split --input setB.vcf -o B.norm.tsv
```

Join only successful literal-allele keys. Stop on mismatches, errors, or
`incomplete` normalization; skipped rows need a different comparison. Even fully
normalized alleles do not establish equivalence of phased haplotypes represented
as multiple SNVs versus one MNV, complex variants, or structural events.

## Official sources reviewed 2026-10-01

- [bcftools norm manual](https://samtools.github.io/bcftools/bcftools.html#norm).
- [VCF 4.5 specification](https://samtools.github.io/hts-specs/VCFv4.5.pdf).
- [HGVS general recommendations](https://hgvs-nomenclature.org/stable/recommendations/general/)
  and [numbering](https://hgvs-nomenclature.org/stable/background/numbering/).

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":14742,"sha256":"a777f11f9377c3db892af41012ad2fe12b33bae45f031ec1accae02fe4c24fc5"} -->
````python
"""Shared helpers for the genomic-coordinates scripts.

Everything here is standard library only. The single organising idea is that all
intervals are converted to one canonical form on the way in and back out again on
the way out, so no script ever has to reason about two conventions at once.

Canonical form: ``(start0, end_exclusive)`` -- 0-based, half-open, the same
convention BED and Python slices use. ``end0 - start0`` is always the length, and
a zero-length interval (an insertion point between two bases) is representable.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# --------------------------------------------------------------------------
# coordinate conventions
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Convention:
    """How one file format or API writes an interval down."""

    name: str
    base: int  # 0 or 1: what the first base of a contig is called
    half_open: bool  # True: end is exclusive. False: end is inclusive.
    note: str = ""

    @property
    def label(self) -> str:
        closure = "half-open" if self.half_open else "inclusive"
        return f"{self.base}-based {closure}"


# Every entry is sourced from the format's own specification; see
# references/format-conventions.md for the citation behind each one.
CONVENTIONS: dict[str, Convention] = {
    "bed": Convention("bed", 0, True, "BED3/6/12, narrowPeak, broadPeak"),
    "bedgraph": Convention("bedgraph", 0, True, "bedGraph, and bigWig internals"),
    "gff": Convention("gff", 1, False, "GFF3"),
    "gff3": Convention("gff3", 1, False, "GFF3"),
    "gtf": Convention("gtf", 1, False, "GTF/GFF2, GENCODE, Ensembl"),
    "vcf": Convention("vcf", 1, False, "POS..POS+len(REF)-1"),
    "sam": Convention("sam", 1, False, "SAM text POS (BAM stores it 0-based)"),
    "wig": Convention("wig", 1, False, "fixedStep/variableStep"),
    "psl": Convention("psl", 0, True, "BLAT"),
    "genepred": Convention("genepred", 0, True, "genePred, refFlat, UCSC tables"),
    "interval-list": Convention("interval-list", 1, False, "Picard/GATK"),
    "maf-tcga": Convention("maf-tcga", 1, False, "Mutation Annotation Format"),
    "maf-ucsc": Convention("maf-ucsc", 0, True, "Multiple Alignment Format"),
    "ucsc": Convention("ucsc", 1, False, "browser position box, region string"),
    "ensembl": Convention("ensembl", 1, False, "REST region string"),
    "samtools": Convention("samtools", 1, False, "samtools/tabix region string"),
    "igv": Convention("igv", 1, False, "IGV locus box"),
    "granges": Convention("granges", 1, False, "Bioconductor GRanges/IRanges"),
    "pyranges": Convention("pyranges", 0, True, "PyRanges, pybedtools"),
    "python": Convention("python", 0, True, "list/str slice semantics"),
}

# Formats whose canonical text form is "contig:start-end" rather than columns.
REGION_STRING_FORMATS = {"ucsc", "ensembl", "samtools", "igv"}


def get_convention(name: str) -> Convention:
    key = name.strip().lower()
    if key not in CONVENTIONS:
        known = ", ".join(sorted(CONVENTIONS))
        raise ValueError(f"unknown coordinate format {name!r}; known formats: {known}")
    return CONVENTIONS[key]


def to_canonical(conv: Convention, start: int, end: int) -> tuple[int, int]:
    """Convert an interval written in ``conv`` to 0-based half-open."""
    start0 = start - conv.base
    end0 = end if conv.half_open else end - conv.base + 1
    return start0, end0


def from_canonical(conv: Convention, start0: int, end0: int) -> tuple[int, int]:
    """Convert a 0-based half-open interval into ``conv``.

    A zero-length interval yields ``end < start`` in every inclusive convention.
    That is arithmetically correct and usually means the interval should not have
    been converted at all; callers are expected to surface it rather than hide it.
    """
    start = start0 + conv.base
    end = end0 if conv.half_open else end0 + conv.base - 1
    return start, end


# --------------------------------------------------------------------------
# region strings
# --------------------------------------------------------------------------

# A contig name is either brace-quoted -- htslib's escape for GRCh38 names that
# contain a colon, such as HLA-DRB1*12:17 -- or runs up to the first colon.
_REGION_RE = re.compile(
    r"^\s*(?:\{(?P<braced>[^}]+)\}|(?P<contig>[^\s:]+))"
    r"(?::(?P<start>[\d,_]+)"
    r"(?:\s*(?:-|\.\.)\s*(?P<end>[\d,_]+))?)?"
    r"(?::(?P<strand>-1|1|[-+.]))?\s*$"
)


def parse_region(text: str, conv: Convention) -> tuple[str, int, int, str | None]:
    """Parse ``chr1:1,000-2,000`` into ``(contig, start, end, strand)``.

    Numbers come back in the convention's own coordinates, unconverted.

    Neither a bare contig nor a bare ``contig:start`` is accepted. Both mean
    "to the end of the contig" in samtools, which cannot be converted without a
    genome file, and inventing an end is exactly the class of bug this skill
    exists to stop.
    """
    stripped = text.strip()
    ambiguous = ValueError(
        f"contig name in {text!r} is ambiguous: GRCh38 ALT contigs such as "
        "HLA-DRB1*12:17 contain colons, so there is no way to tell the name from "
        "the coordinates. Brace-quote it, as htslib does: {HLA-DRB1*12:17}:100-200"
    )
    # Checked before parsing: a '*' in an unbraced name means the split point
    # cannot be inferred, whether or not the rest happens to parse.
    if not stripped.startswith("{") and "*" in stripped:
        raise ambiguous

    m = _REGION_RE.match(text)
    if not m:
        if stripped.count(":") > 1:
            raise ambiguous
        raise ValueError(f"cannot parse region string {text!r}")
    contig = m.group("braced") or m.group("contig")
    if not m.group("braced"):
        allowed = 2 if m.group("strand") else 1
        if stripped.count(":") > allowed:
            raise ambiguous
    if m.group("start") is None:
        raise ValueError(
            f"region {text!r} names a whole contig; give contig:start-end"
        )
    start = int(m.group("start").replace(",", "").replace("_", ""))
    if m.group("end") is None:
        raise ValueError(
            f"region {text!r} has a start but no end. In samtools and tabix that "
            "means 'from here to the end of the contig', not a single base -- "
            "write the end explicitly"
        )
    end = int(m.group("end").replace(",", "").replace("_", ""))
    strand = m.group("strand")
    if conv.name == "ensembl" and strand not in {None, "1", "-1", "+", "-"}:
        raise ValueError("Ensembl REST strand must be 1 or -1")
    return contig, start, end, strand


def format_region(contig: str, start: int, end: int, strand: str | None = None,
                  convention: str = "samtools") -> str:
    """Render a region string, brace-quoting names that would otherwise be
    ambiguous (GRCh38 HLA contigs contain colons)."""
    if convention == "ensembl":
        direction = {"+": "1", "-": "-1", "1": "1", "-1": "-1"}.get(strand)
        text = f"{contig}:{start}..{end}"
        return f"{text}:{direction}" if direction else text
    name = f"{{{contig}}}" if ":" in contig else contig
    text = f"{name}:{start}-{end}"
    return f"{text}:{strand}" if strand else text


# --------------------------------------------------------------------------
# contig naming
# --------------------------------------------------------------------------

_ROMAN = re.compile(r"^(chr)?([IVXL]+)$", re.IGNORECASE)


def naming_style(names: list[str]) -> str:
    """Classify a set of contig names: how a join against another file will fail."""
    if not names:
        return "empty"
    if any(re.match(r"^(NC|NT|NW|GL|KI|CM|GCA|GCF)_?\d", n) for n in names):
        return "accession"
    prefixed = sum(1 for n in names if n.startswith("chr"))
    if prefixed == len(names):
        return "chr-prefixed"
    if prefixed == 0:
        return "plain"
    return "mixed"


def strip_chr(name: str) -> str:
    return name[3:] if name.startswith("chr") else name


def canonical_contig(name: str) -> str:
    """Fold ``chr1``/``1`` and ``chrM``/``MT``/``chrMT`` onto one key.

    For comparing contig *sets* across files only. Never write the result into a
    data file -- the naming style of the file you are writing has to be preserved.
    """
    bare = strip_chr(name).upper()
    if bare in {"M", "MT"}:
        return "M"
    return bare


# --------------------------------------------------------------------------
# reference sequence
# --------------------------------------------------------------------------


class ReferenceError(Exception):
    """The reference FASTA could not answer the question that was asked."""


class Reference:
    """Random access to a FASTA, through its ``.fai`` index when one exists.

    Supports uncompressed FASTA only. With an index, only the requested bases
    are read. Without one the whole FASTA is loaded into memory at construction.
    Contig names must match exactly; a naming alias is not sequence identity.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if not self.path.exists():
            raise ReferenceError(f"reference not found: {self.path}")
        self._index: dict[str, tuple[int, int, int, int]] = {}
        self._cache: dict[str, str] = {}
        with self.path.open("rb") as handle:
            if handle.read(2) == b"\x1f\x8b":
                raise ReferenceError("compressed FASTA is unsupported; use an uncompressed FASTA")
        fai = Path(str(self.path) + ".fai")
        if fai.exists():
            self._load_fai(fai)
        else:
            self._load_all()

    def _load_fai(self, fai: Path) -> None:
        for line in fai.read_text().splitlines():
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 5:
                raise ReferenceError(f"malformed .fai line: {line!r}")
            name, length, offset, linebases, linewidth = parts[:5]
            try:
                meta = tuple(map(int, (length, offset, linebases, linewidth)))
            except ValueError as exc:
                raise ReferenceError(f"non-integer .fai fields for {name}") from exc
            if name in self._index or meta[0] <= 0 or meta[1] < 0 or meta[2] <= 0 or meta[3] < meta[2]:
                raise ReferenceError(f"duplicate name or invalid .fai geometry for {name}")
            self._index[name] = meta

    def _load_all(self) -> None:
        name = None
        chunks: list[str] = []
        with self.path.open() as handle:
            for line in handle:
                if line.startswith(">"):
                    if name is not None:
                        self._cache[name] = "".join(chunks)
                    names = line[1:].split()
                    if not names or names[0] in self._cache:
                        raise ReferenceError("empty or duplicate FASTA sequence name")
                    name = names[0]
                    chunks = []
                elif name is not None:
                    chunks.append(line.strip())
        if name is not None:
            self._cache[name] = "".join(chunks)
        if not self._cache:
            raise ReferenceError("FASTA contains no sequences")

    def _resolve(self, contig: str) -> str:
        if contig in self._index or contig in self._cache:
            return contig
        available = sorted(set(self._index) | set(self._cache))
        shown = ", ".join(available[:8]) + ("..." if len(available) > 8 else "")
        raise ReferenceError(
            f"contig {contig!r} is not in {self.path.name} (has: {shown}). "
            "Exact names are required. Check aliases and assembly with check_contigs.py "
            "before explicitly renaming inputs."
        )

    @property
    def contigs(self) -> dict[str, int]:
        if self._index:
            return {name: meta[0] for name, meta in self._index.items()}
        return {name: len(seq) for name, seq in self._cache.items()}

    def length(self, contig: str) -> int:
        return self.contigs[self._resolve(contig)]

    def fetch(self, contig: str, start0: int, end0: int) -> str:
        """Return ``[start0, end0)`` in upper case. Out-of-range is an error."""
        name = self._resolve(contig)
        if start0 < 0:
            raise ReferenceError(f"negative start {start0} on {contig}")
        size = self.length(name)
        if end0 > size:
            raise ReferenceError(
                f"{contig}:{start0}-{end0} runs past the end of {name} (length {size}); "
                "the coordinates and this reference are not the same assembly"
            )
        if end0 <= start0:
            return ""
        if name in self._cache:
            return self._cache[name][start0:end0].upper()
        _, offset, linebases, linewidth = self._index[name]
        with self.path.open("rb") as handle:
            begin = offset + (start0 // linebases) * linewidth + (start0 % linebases)
            stop = offset + (end0 // linebases) * linewidth + (end0 % linebases)
            handle.seek(begin)
            raw = handle.read(stop - begin)
        sequence = re.sub(rb"\s", b"", raw).decode("ascii").upper()
        if len(sequence) != end0 - start0 or set(sequence) - set("ACGTRYSWKMBDHVN"):
            raise ReferenceError("FASTA/index disagree; rebuild the .fai from this FASTA")
        return sequence


# --------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------


def emit(rows: list[dict], columns: list[str], fmt: str, out: str | None) -> None:
    """Write ``rows`` as TSV or JSON to a path or stdout."""
    if fmt == "json":
        text = json.dumps(rows, indent=2)
    else:
        lines = ["\t".join(columns)]
        for row in rows:
            lines.append("\t".join(str(row.get(col, "")) for col in columns))
        text = "\n".join(lines)
    if out:
        Path(out).write_text(text + "\n")
    else:
        sys.stdout.write(text + "\n")


def iter_data_lines(path: str | Path):
    """Yield ``(lineno, line)`` for non-blank, non-comment lines of a text file."""
    with Path(path).open() as handle:
        for lineno, line in enumerate(handle, start=1):
            stripped = line.rstrip("\n\r")
            if stripped == "##FASTA":
                break
            if not stripped.strip():
                continue
            if stripped.startswith(("#", "track ", "browser ", "@")):
                continue
            yield lineno, stripped

````

<a id="resource-5c959ac9b82bca80"></a>

### `scripts/audit_intervals.py`

<!-- embedded-resource: {"path":"scripts/audit_intervals.py","encoding":"utf-8","bytes":21201,"sha256":"fe28ca2f17546e4c11c9578d24fdb02db12cc2f9719a41d36e0358b9c1b3278a"} -->
````python
#!/usr/bin/env python3
"""Check an interval or variant file against its own format's conventions.

A BED file holding 1-based coordinates parses cleanly, sorts cleanly, and
intersects cleanly. Nothing downstream complains; every result is shifted by one
base. These checks look for the evidence that survives that kind of mistake --
coordinates a format cannot legally hold, features whose length contradicts
their intent, positions past the end of the contig.

    python3 audit_intervals.py peaks.bed
    python3 audit_intervals.py gencode.gtf --genome hg38.chrom.sizes
    python3 audit_intervals.py cohort.vcf --genome GRCh38.fa.fai

Exit codes: 0 clean or warnings only, 1 at least one fatal finding,
2 usage error.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import canonical_contig, emit, naming_style  # noqa: E402
from normalize_variant import special_alt  # noqa: E402

COLUMNS = ["severity", "rule", "line", "detail"]
VALID_BASES = set("ACGTNacgtn")


class Findings:
    """Collected findings, capped per rule so one broken file cannot flood stdout."""

    def __init__(self, max_examples: int) -> None:
        self.rows: list[dict] = []
        self.counts: Counter = Counter()
        self.by_severity: Counter = Counter()
        self.max_examples = max_examples

    def add(self, severity: str, rule: str, line: int | str, detail: str) -> None:
        self.counts[rule] += 1
        self.by_severity[severity] += 1
        if self.counts[rule] <= self.max_examples:
            self.rows.append(
                {"severity": severity, "rule": rule, "line": line, "detail": detail}
            )
        elif self.counts[rule] == self.max_examples + 1:
            self.rows.append(
                {
                    "severity": severity,
                    "rule": rule,
                    "line": "...",
                    "detail": "further occurrences suppressed (--max-examples)",
                }
            )

    @property
    def fatal(self) -> int:
        """Every fatal occurrence, including those suppressed from the table."""
        return self.by_severity["fatal"]


def detect_format(path: Path) -> str:
    suffixes = [s.lower() for s in path.suffixes]
    for suffix, fmt in (
        (".bed", "bed"), (".narrowpeak", "narrowpeak"), (".broadpeak", "broadpeak"),
        (".bedgraph", "bedgraph"), (".gtf", "gtf"), (".gff3", "gff3"), (".gff", "gff3"),
        (".vcf", "vcf"),
    ):
        if suffix in suffixes:
            return fmt
    raise SystemExit(
        f"error: cannot infer the format of {path.name}; pass --format "
        "bed|gtf|gff3|vcf"
    )


def load_genome(path: Path | None) -> dict[str, int]:
    if path is None:
        return {}
    sizes = {}
    for line in path.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t") if "\t" in line else line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            sizes[canonical_contig(parts[0])] = int(parts[1])
    return sizes


def check_bounds(
    find: Findings,
    genome: dict[str, int],
    lineno: int,
    contig: str,
    far: int,
    source: str = "the genome file",
) -> None:
    """``far`` is the largest 1-based position the record touches."""
    if not genome:
        return
    key = canonical_contig(contig)
    if key not in genome:
        find.add(
            "fatal", "contig_not_in_genome", lineno,
            f"{contig} is not in {source}, even ignoring the chr prefix",
        )
    elif far > genome[key]:
        find.add(
            "fatal", "past_contig_end", lineno,
            f"{contig}:{far} is past the end of {contig} ({genome[key]} bp per "
            f"{source}); wrong assembly, or an off-by-one",
        )


class SortState:
    """Tracks the ordering rule that actually matters: no interleaved contigs,
    ascending positions within each one."""

    def __init__(self) -> None:
        self.seen: set[str] = set()
        self.current: str | None = None
        self.position = -1

    def check(self, find: Findings, lineno: int, contig: str, pos: int, why: str) -> None:
        if contig != self.current:
            if contig in self.seen:
                find.add(
                    "warn", "interleaved_contigs", lineno,
                    f"{contig} reappears after {self.current}; records for one contig "
                    f"must be contiguous. {why}",
                )
            self.seen.add(contig)
            self.current = contig
            self.position = pos
            return
        if pos < self.position:
            find.add(
                "warn", "unsorted", lineno,
                f"{contig}:{pos} follows {contig}:{self.position}. {why}",
            )
        self.position = pos


# --------------------------------------------------------------------------
# per-format checks
# --------------------------------------------------------------------------


def audit_bed(path: Path, find: Findings, genome: dict[str, int], flavour: str = "bed") -> None:
    contigs: list[str] = []
    widths: Counter = Counter()
    total = zero_length = starts_at_zero = 0
    order = SortState()

    for lineno, raw in enumerate(path.read_text().splitlines(), start=1):
        if not raw.strip() or raw.startswith(("#", "track ", "browser ")):
            continue
        fields = raw.split("\t")
        widths[len(fields)] += 1
        if len(fields) < 3:
            if len(raw.split()) >= 3:
                find.add(
                    "fatal", "space_separated", lineno,
                    "fields are separated by spaces, not tabs. BED is tab-delimited; "
                    "a contig name containing a space would be unparseable, and some "
                    "readers take the whole line as one field",
                )
            else:
                find.add(
                    "fatal", "too_few_columns", lineno,
                    "BED needs at least 3 columns",
                )
            continue
        contig = fields[0]
        contigs.append(contig)
        try:
            start, end = int(fields[1]), int(fields[2])
        except ValueError:
            find.add(
                "fatal", "non_integer_coordinate", lineno,
                f"chromStart/chromEnd are {fields[1]!r}/{fields[2]!r}",
            )
            continue
        total += 1

        if start < 0:
            find.add("fatal", "negative_start", lineno, f"chromStart is {start}")
        if end < start:
            find.add(
                "fatal", "end_before_start", lineno,
                f"chromEnd {end} < chromStart {start}",
            )
        if start == 0:
            starts_at_zero += 1
        if end == start:
            zero_length += 1

        if len(fields) >= 6 and fields[5] not in {"+", "-", "."}:
            find.add(
                "fatal", "bad_strand", lineno,
                f"strand column is {fields[5]!r}; BED allows only +, - or .",
            )
        if flavour == "narrowpeak":
            try:
                summit = int(fields[9])
                if summit != -1 and not 0 <= summit < end - start:
                    find.add("fatal", "bad_peak_offset", lineno, "peak must be -1 or an offset inside the interval")
            except (IndexError, ValueError):
                find.add("fatal", "bad_peak_offset", lineno, "narrowPeak needs an integer tenth column")
        if flavour == "bed" and len(fields) >= 8:
            try:
                thick_start, thick_end = int(fields[6]), int(fields[7])
                if not start <= thick_start <= thick_end <= end:
                    find.add(
                        "warn", "thick_outside_feature", lineno,
                        f"thickStart/thickEnd {thick_start}-{thick_end} fall outside "
                        f"the feature {start}-{end}",
                    )
            except ValueError:
                find.add("fatal", "non_integer_coordinate", lineno, "thickStart/thickEnd")
        if flavour == "bed" and len(fields) >= 12:
            audit_bed12(find, lineno, fields, start, end)

        order.check(
            find, lineno, contig, start,
            "tabix and bedtools -sorted require coordinate-sorted input",
        )
        check_bounds(find, genome, lineno, contig, end)

    if len(widths) > 1:
        find.add(
            "warn", "ragged_columns", "file",
            "column count varies across the file ("
            + ", ".join(f"{n} cols x{c}" for n, c in sorted(widths.items()))
            + "); BED is positional, so parsers will misread the narrower rows",
        )
    if total and zero_length / total > 0.1:
        find.add(
            "warn", "many_zero_length", "file",
            f"{zero_length}/{total} features have chromEnd == chromStart. In BED "
            "that is a zero-length insertion point, not a single base. Single-base "
            "features need chromEnd = chromStart + 1 -- this looks like 1-based "
            "data written into a 0-based format",
        )
    if total >= 100 and starts_at_zero == 0:
        find.add(
            "info", "no_zero_start", "file",
            f"no feature starts at 0 across {total} features. Weak on its own, but "
            "consistent with 1-based coordinates; check one feature against the "
            "reference sequence before trusting the file",
        )
    audit_naming(find, contigs)


def audit_bed12(find: Findings, lineno: int, fields: list[str], start: int, end: int) -> None:
    """The BED12 block rules are exact and routinely broken by hand-written files."""
    try:
        count = int(fields[9])
        sizes = [int(v) for v in fields[10].rstrip(",").split(",") if v != ""]
        offsets = [int(v) for v in fields[11].rstrip(",").split(",") if v != ""]
    except (ValueError, IndexError):
        find.add("fatal", "bad_block_fields", lineno, "blockCount/Sizes/Starts unparseable")
        return
    if not (count == len(sizes) == len(offsets)):
        find.add(
            "fatal", "block_count_mismatch", lineno,
            f"blockCount {count} but {len(sizes)} sizes and {len(offsets)} starts",
        )
        return
    if count < 1 or any(s <= 0 for s in sizes) or any(o < 0 for o in offsets):
        find.add("fatal", "bad_block_geometry", lineno, "blocks need positive sizes/count and nonnegative offsets")
    if any(o + s > end - start for o, s in zip(offsets, sizes)) or any(
        a + s > b for a, s, b in zip(offsets, sizes, offsets[1:])
    ):
        find.add("fatal", "bad_block_geometry", lineno, "blocks must be ordered, nonoverlapping, and inside the feature")
    if offsets and offsets[0] != 0:
        find.add(
            "fatal", "first_block_offset", lineno,
            f"blockStarts[0] is {offsets[0]}; it must be 0, because block starts are "
            "offsets from chromStart, not absolute coordinates",
        )
    if offsets and start + offsets[-1] + sizes[-1] != end:
        find.add(
            "fatal", "last_block_end", lineno,
            f"chromStart + last blockStart + last blockSize = "
            f"{start + offsets[-1] + sizes[-1]}, but chromEnd is {end}; the spec "
            "requires them to be equal",
        )


def audit_gff(path: Path, find: Findings, genome: dict[str, int], flavour: str) -> None:
    contigs: list[str] = []
    gtf_attrs = gff3_attrs = 0
    circular: set[str] = set()

    for lineno, raw in enumerate(path.read_text().splitlines(), start=1):
        if raw == "##FASTA":
            break
        if not raw.strip() or raw.startswith("#"):
            continue
        fields = raw.split("\t")
        if len(fields) != 9:
            find.add(
                "fatal", "wrong_column_count", lineno,
                f"{len(fields)} columns; GFF/GTF is exactly 9, tab separated",
            )
            continue
        contig, _, feature, start_s, end_s, _, strand, phase, attrs = fields
        if flavour == "gff3" and "Is_circular=true" in attrs.split(";"):
            circular.add(canonical_contig(contig))
        contigs.append(contig)
        try:
            start, end = int(start_s), int(end_s)
        except ValueError:
            find.add("fatal", "non_integer_coordinate", lineno, f"{start_s!r}/{end_s!r}")
            continue

        if start < 1:
            find.add(
                "fatal", "start_below_one", lineno,
                f"start is {start}. GFF/GTF is 1-based; this may be a convention "
                "error. Verify the source before shifting any records",
            )
        if end < start:
            find.add(
                "fatal", "end_before_start", lineno,
                f"end {end} < start {start}. GFF/GTF always writes start <= end, "
                "including on the minus strand; strand lives in column 7",
            )
        if strand not in {"+", "-", ".", "?"}:
            find.add("fatal", "bad_strand", lineno, f"strand column is {strand!r}")
        if phase not in {"0", "1", "2", "."}:
            find.add(
                "fatal", "bad_phase", lineno,
                f"phase column is {phase!r}; allowed values are 0, 1, 2 and .",
            )
        if feature == "CDS" and phase == ".":
            find.add(
                "warn", "cds_without_phase", lineno,
                "CDS features must declare phase; without it the reading frame is "
                "undefined and translation will be wrong",
            )
        if "=" in attrs and '"' not in attrs:
            gff3_attrs += 1
        elif '"' in attrs:
            gtf_attrs += 1
        if canonical_contig(contig) in circular and genome.get(canonical_contig(contig), end) < end:
            find.add("warn", "circular_extent_unchecked", lineno,
                     "circular GFF3 can extend beyond the landmark length; unwrap and validate feature semantics separately")
        else:
            check_bounds(find, genome, lineno, contig, end)

    if flavour == "gtf" and gff3_attrs > gtf_attrs:
        find.add(
            "warn", "attribute_syntax", "file",
            'attributes use GFF3 syntax (key=value;) but the file is named .gtf, '
            'which expects key "value";. Parsers keyed on the extension will read '
            "no attributes at all",
        )
    if flavour == "gff3" and gtf_attrs > gff3_attrs:
        find.add(
            "warn", "attribute_syntax", "file",
            'attributes use GTF syntax (key "value";) but the file is named .gff3',
        )
    audit_naming(find, contigs)


def audit_vcf(path: Path, find: Findings, genome: dict[str, int]) -> None:
    contigs: list[str] = []
    header_seen = False
    order = SortState()
    declared: dict[str, int] = {}

    for lineno, raw in enumerate(path.read_text().splitlines(), start=1):
        if raw.startswith("##contig="):
            ident = re.search(r"ID=([^,>]+)", raw)
            length = re.search(r"length=(\d+)", raw)
            if ident and length:
                declared[canonical_contig(ident.group(1))] = int(length.group(1))
            continue
        if raw.startswith("#CHROM"):
            header_seen = True
            continue
        if raw.startswith("#") or not raw.strip():
            continue

        fields = raw.split("\t")
        if len(fields) < 8:
            find.add(
                "fatal", "too_few_columns", lineno,
                "VCF data lines need eight fixed fields: CHROM POS ID REF ALT QUAL FILTER INFO",
            )
            continue
        contig, pos_s, _, ref, alt = fields[:5]
        contigs.append(contig)
        if not pos_s.isdigit():
            find.add("fatal", "non_integer_position", lineno, f"POS is {pos_s!r}")
            continue
        pos = int(pos_s)

        nonliteral = any(special_alt(one) for one in alt.split(","))
        if pos < 1 and not nonliteral:
            find.add(
                "fatal", "pos_below_one", lineno,
                f"POS is {pos}. Ordinary literal variants require POS >= 1; "
                "telomeric breakends need separate structural validation",
            )
        if not ref or set(ref) - VALID_BASES:
            find.add(
                "fatal", "bad_ref_allele", lineno,
                f"REF is {ref!r}; it must be a non-empty ACGTN string. A '-' or an "
                "empty field is Ensembl/VEP notation, not VCF -- VCF represents "
                "indels with an anchor base shared by REF and ALT",
            )
        for one in alt.split(","):
            if not special_alt(one) and (not one or set(one) - VALID_BASES):
                find.add(
                    "fatal", "bad_alt_allele", lineno,
                    f"ALT {one!r} is not a literal ACGTN allele or recognized special allele",
                )
            elif one == ref:
                find.add("warn", "ref_equals_alt", lineno, f"REF and ALT are both {ref}")
            elif (
                not special_alt(one)
                and len(ref) > 1
                and len(one) > 1
                and (ref[-1].upper() == one[-1].upper() or ref[0].upper() == one[0].upper())
            ):
                find.add(
                    "warn", "not_parsimonious", lineno,
                    f"{ref}>{one} share a removable flanking base, so this record is not "
                    "trimmed. Run normalize_variant.py before comparing or joining "
                    "on these alleles",
                )
        if "," in alt:
            find.add(
                "info", "multiallelic", lineno,
                "multi-allelic record; split it before normalising or joining",
            )
        order.check(
            find, lineno, contig, pos,
            "tabix indexing requires coordinate-sorted input",
        )

        far = pos + max(len(ref) - 1, 0)
        if nonliteral:
            find.add("warn", "structural_extent_unchecked", lineno,
                     "nonliteral ALT: SV/gVCF extent, breakend syntax, and telomere bounds are not validated")
        else:
            check_bounds(
                find,
                genome or declared,
                lineno,
                contig,
                far,
                "the genome file" if genome else "the file's own ##contig headers",
            )

    if not header_seen:
        find.add(
            "warn", "missing_chrom_header", "file",
            "no #CHROM line; the file is not a valid VCF and column meanings are "
            "being guessed",
        )
    audit_naming(find, contigs)


def audit_naming(find: Findings, contigs: list[str]) -> None:
    style = naming_style(sorted(set(contigs)))
    if style == "mixed":
        prefixed = sorted({c for c in contigs if c.startswith("chr")})[:3]
        plain = sorted({c for c in contigs if not c.startswith("chr")})[:3]
        find.add(
            "warn", "mixed_contig_naming", "file",
            f"the file mixes chr-prefixed ({', '.join(prefixed)}) and plain "
            f"({', '.join(plain)}) contig names; this can be valid for custom references. "
            "Compare exact names with the intended sequence dictionary",
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit a BED/GTF/GFF3/VCF file against its format's conventions."
    )
    parser.add_argument("file", type=Path)
    parser.add_argument("--format", choices=("bed", "bedgraph", "narrowpeak", "broadpeak", "gtf", "gff3", "vcf"))
    parser.add_argument(
        "--genome", type=Path, help=".chrom.sizes or .fai to bounds-check against"
    )
    parser.add_argument("--max-examples", type=int, default=5)
    parser.add_argument("--output-format", choices=("tsv", "json"), default="tsv")
    parser.add_argument("-o", "--output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.file.exists():
        print(f"error: no such file: {args.file}", file=sys.stderr)
        return 2
    if args.genome and not args.genome.exists():
        print(f"error: no such file: {args.genome}", file=sys.stderr)
        return 2

    fmt = args.format or detect_format(args.file)
    genome = load_genome(args.genome)
    find = Findings(args.max_examples)

    if fmt in {"bed", "bedgraph", "narrowpeak", "broadpeak"}:
        audit_bed(args.file, find, genome, fmt)
    elif fmt in {"gtf", "gff3"}:
        audit_gff(args.file, find, genome, fmt)
    else:
        audit_vcf(args.file, find, genome)

    if find.rows:
        emit(find.rows, COLUMNS, args.output_format, args.output)
    else:
        print(f"{args.file.name}: no findings ({fmt} conventions)")
    sys.stdout.flush()

    if find.rows:
        summary = ", ".join(
            f"{count} {severity}"
            for severity in ("fatal", "warn", "info")
            if (count := find.by_severity[severity])
        )
        print(f"\n{args.file.name}: {summary}", file=sys.stderr)
    return 1 if find.fatal else 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-5b610024ccfe5f09"></a>

### `scripts/check_contigs.py`

<!-- embedded-resource: {"path":"scripts/check_contigs.py","encoding":"utf-8","bytes":17205,"sha256":"5f224c4d3e44281c8bb51c8a5bd2a921f2dab2c1714d5f5d11361a9f2d4cbb32"} -->
````python
#!/usr/bin/env python3
"""Identify the assembly behind a file, and check that two files can be joined.

Contig-name and declared-length conflicts can reveal incompatible inputs.
Matching lengths cannot establish sequence identity or rule out masking.

    python3 check_contigs.py --identify ref.fa.fai
    python3 check_contigs.py variants.vcf annotation.gtf ref.fa.fai
    python3 check_contigs.py peaks.bed --genome hg38.chrom.sizes

Exit codes: 0 no detected conflict (possibly unknown), 1 conflict, 2 usage error.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import canonical_contig, emit, naming_style  # noqa: E402

# Primary-chromosome lengths, read from the UCSC bigZips chrom.sizes for each
# assembly (hg19, hg38, hs1) and cross-checked against the NCBI assembly report
# for GRCh37.p13. UCSC tables rechecked 2026-10-01.
#
# GRCh37 and hg19 are the same assembly for every contig here except chrM: UCSC
# kept the older NC_001807 mitochondrion (16,571 bp) while GRCh37 adopted the
# rCRS (16,569 bp). That two-base difference is the only signal in the primary
# chromosomes that tells the two apart, and it is why an hg19 BAM and a GRCh37
# VCF can disagree about mitochondrial variants.
BUILDS: dict[str, dict[str, int]] = {
    "GRCh37/hg19": {
        "1": 249250621, "2": 243199373, "3": 198022430, "4": 191154276,
        "5": 180915260, "6": 171115067, "7": 159138663, "8": 146364022,
        "9": 141213431, "10": 135534747, "11": 135006516, "12": 133851895,
        "13": 115169878, "14": 107349540, "15": 102531392, "16": 90354753,
        "17": 81195210, "18": 78077248, "19": 59128983, "20": 63025520,
        "21": 48129895, "22": 51304566, "X": 155270560, "Y": 59373566,
    },
    "GRCh38/hg38": {
        "1": 248956422, "2": 242193529, "3": 198295559, "4": 190214555,
        "5": 181538259, "6": 170805979, "7": 159345973, "8": 145138636,
        "9": 138394717, "10": 133797422, "11": 135086622, "12": 133275309,
        "13": 114364328, "14": 107043718, "15": 101991189, "16": 90338345,
        "17": 83257441, "18": 80373285, "19": 58617616, "20": 64444167,
        "21": 46709983, "22": 50818468, "X": 156040895, "Y": 57227415,
    },
    "T2T-CHM13v2.0/hs1": {
        "1": 248387328, "2": 242696752, "3": 201105948, "4": 193574945,
        "5": 182045439, "6": 172126628, "7": 160567428, "8": 146259331,
        "9": 150617247, "10": 134758134, "11": 135127769, "12": 133324548,
        "13": 113566686, "14": 101161492, "15": 99753195, "16": 96330374,
        "17": 84276897, "18": 80542538, "19": 61707364, "20": 66210255,
        "21": 45090682, "22": 51324926, "X": 154259566, "Y": 62460029,
    },
}

MITO = {16571: "hg19 (UCSC NC_001807 chrM)", 16569: "GRCh37/38 (rCRS MT)"}

COLUMNS = ["file", "kind", "contigs", "naming", "assembly", "detail"]


# --------------------------------------------------------------------------
# readers
# --------------------------------------------------------------------------


def read_sizes(path: Path) -> tuple[dict[str, int], str]:
    """.fai, .chrom.sizes, or .genome -- name in column 1, length in column 2."""
    sizes = {}
    for line in path.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t") if "\t" in line else line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            sizes[parts[0]] = int(parts[1])
    return sizes, "sizes"


def read_fasta_names(path: Path) -> tuple[dict[str, int], str]:
    sizes: dict[str, int] = {}
    name, count = None, 0
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                if name is not None:
                    sizes[name] = count
                name, count = line[1:].split()[0], 0
            elif name is not None:
                count += len(line.strip())
    if name is not None:
        sizes[name] = count
    return sizes, "fasta"


def read_vcf(path: Path) -> tuple[dict[str, int], str]:
    """Prefer the ##contig header; fall back to the CHROM column."""
    header: dict[str, int] = {}
    seen: dict[str, int] = {}
    with path.open() as handle:
        for line in handle:
            if line.startswith("##contig="):
                ident = re.search(r"ID=([^,>]+)", line)
                length = re.search(r"length=(\d+)", line)
                if ident:
                    header[ident.group(1)] = int(length.group(1)) if length else 0
            elif not line.startswith("#") and line.strip():
                fields = line.split("\t")
                if len(fields) >= 2 and fields[1].isdigit():
                    pos = int(fields[1]) + (len(fields[3]) - 1 if len(fields) >= 4 else 0)
                    seen[fields[0]] = max(seen.get(fields[0], 0), pos)
    if header:
        return header, "vcf header"
    return seen, "vcf records (max REF end, not contig length)"


def read_vcf_record_extents(path: Path) -> dict[str, int]:
    """Check records even when a header exists; header lengths are not observations."""
    seen: dict[str, int] = {}
    with path.open() as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip().split("\t")
            if len(fields) >= 4 and fields[1].isdigit():
                far = int(fields[1]) + len(fields[3]) - 1
                seen[fields[0]] = max(seen.get(fields[0], 0), far)
    return seen


def read_sam_header(path: Path) -> tuple[dict[str, int], str]:
    sizes: dict[str, int] = {}
    with path.open() as handle:
        for line in handle:
            if not line.startswith("@"):
                break
            if line.startswith("@SQ"):
                ident = re.search(r"SN:(\S+)", line)
                length = re.search(r"LN:(\d+)", line)
                if ident and length:
                    sizes[ident.group(1)] = int(length.group(1))
    return sizes, "sam header"


def read_intervals(path: Path, start_col: int, end_col: int) -> tuple[dict[str, int], str]:
    """BED/GTF/GFF: names from column 1, plus the largest coordinate observed."""
    sizes: dict[str, int] = {}
    with path.open() as handle:
        for line in handle:
            if line.rstrip() == "##FASTA":
                break
            if not line.strip() or line.startswith(("#", "track", "browser")):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) <= end_col:
                continue
            try:
                far = max(int(fields[start_col]), int(fields[end_col]))
            except ValueError:
                continue
            sizes[fields[0]] = max(sizes.get(fields[0], 0), far)
    return sizes, "intervals (max coordinate, not contig length)"


def load(path: Path) -> tuple[dict[str, int], str]:
    suffixes = [s.lower() for s in path.suffixes]
    name = path.name.lower()
    if name.endswith((".fai", ".chrom.sizes", ".sizes", ".genome")):
        return read_sizes(path)
    if ".vcf" in suffixes:
        return read_vcf(path)
    if ".sam" in suffixes or name.endswith(".header") or name.endswith(".header.txt"):
        return read_sam_header(path)
    if ".gtf" in suffixes or ".gff" in suffixes or ".gff3" in suffixes:
        return read_intervals(path, 3, 4)
    if ".bed" in suffixes or ".narrowpeak" in suffixes or ".broadpeak" in suffixes:
        return read_intervals(path, 1, 2)
    if ".fa" in suffixes or ".fasta" in suffixes or ".fna" in suffixes:
        return read_fasta_names(path)
    raise SystemExit(
        f"error: cannot tell what kind of file {path.name} is. Supported: "
        ".fai, .chrom.sizes, .vcf, .sam (header), .bed, .gtf, .gff, .fasta"
    )


# --------------------------------------------------------------------------
# identification
# --------------------------------------------------------------------------


def identify(sizes: dict[str, int], exact: bool) -> tuple[str, str]:
    """Match observed contig lengths against the known assemblies.

    ``exact`` is False for interval files, where the numbers are the largest
    coordinate seen rather than the contig length -- there the useful question is
    only whether anything overflows a candidate assembly.
    """
    folded = {canonical_contig(n): length for n, length in sizes.items()}
    if len(folded) != len(sizes):
        return "CONFLICT", "multiple contig names collapse to the same comparison alias"
    if exact:
        folded = {name: length for name, length in folded.items() if length > 0}
    mito = folded.get("M")

    scores = []
    for build, lengths in BUILDS.items():
        shared = [c for c in lengths if c in folded]
        if not shared:
            continue
        if exact:
            agree = sum(1 for c in shared if folded[c] == lengths[c])
        else:
            agree = sum(1 for c in shared if 0 < folded[c] <= lengths[c])
        scores.append((agree / len(shared), agree, len(shared), build))
    if not scores:
        return "unknown", "no primary chromosomes to match against"
    scores.sort(reverse=True)
    fraction, agree, total, build = scores[0]

    if not exact:
        fits = [b for f, _, _, b in scores if f == 1.0]
        if len(fits) == 1:
            return f"consistent with {fits[0]}", "no coordinate overflows this assembly"
        if not fits:
            over = [c for c in folded if c in BUILDS[build] and folded[c] > BUILDS[build][c]]
            return "CONFLICT", (
                f"coordinates run past the end of every known assembly (closest is "
                f"{build}, overflowing on {', '.join(sorted(over)[:4])}); wrong "
                "assembly, or 1-based data written into a 0-based file"
            )
        return "ambiguous", f"coordinates fit any of: {', '.join(fits)}"

    if fraction < 0.9:
        return "unknown", (
            f"closest is {build} at {agree}/{total} chromosomes -- not a match"
        )
    detail = f"{agree}/{total} primary chromosome lengths match (length evidence only, not sequence identity)"
    if build == "GRCh37/hg19" and mito is not None:
        detail += f"; chrM is {mito} bp, i.e. {MITO.get(mito, 'a non-standard mitochondrion')}"
        build = "hg19" if mito == 16571 else "GRCh37" if mito == 16569 else build
    elif mito is not None and mito not in MITO:
        detail += f"; chrM length {mito} is not a standard human mitochondrion"
    if agree != total:
        wrong = [c for c in BUILDS[scores[0][3]] if c in folded and folded[c] != BUILDS[scores[0][3]][c]]
        detail += f"; disagrees on {', '.join(sorted(wrong))}"
        return "CONFLICT", f"closest is {build}; {detail}"
    return build, detail


# --------------------------------------------------------------------------
# comparison
# --------------------------------------------------------------------------


def compare(loaded: list[tuple[Path, dict[str, int], str, bool]]) -> list[str]:
    """Report detectable name, length, and observed-bound conflicts.

    Each entry carries ``exact``: True when its numbers are declared contig
    lengths, False when they are only the largest coordinate observed. Two exact
    files must agree exactly; an inexact one can only ever be caught overflowing.
    """
    problems: list[str] = []
    for i in range(len(loaded)):
        for j in range(i + 1, len(loaded)):
            path_a, sizes_a, _, exact_a = loaded[i]
            path_b, sizes_b, _, exact_b = loaded[j]
            fold_a = {canonical_contig(n): v for n, v in sizes_a.items()}
            fold_b = {canonical_contig(n): v for n, v in sizes_b.items()}
            shared = set(fold_a) & set(fold_b)
            aliases_a = {canonical_contig(n): n for n in sizes_a}
            aliases_b = {canonical_contig(n): n for n in sizes_b}
            renamed = sorted(c for c in shared if aliases_a[c] != aliases_b[c])
            if renamed:
                problems.append(f"contig naming differs: {path_a.name} and {path_b.name} use different exact names for {', '.join(renamed[:5])}; verify sequence identity before renaming")
            if not shared:
                problems.append(
                    f"{path_a.name} and {path_b.name} share no contigs at all, "
                    "even ignoring the chr prefix"
                )
                continue

            if exact_a and exact_b:
                clash = sorted(
                    c for c in shared
                    if fold_a[c] and fold_b[c] and fold_a[c] != fold_b[c]
                )
                if clash:
                    example = clash[0]
                    problems.append(
                        f"{path_a.name} and {path_b.name} disagree on contig length "
                        f"for {', '.join(clash[:5])}"
                        f"{'...' if len(clash) > 5 else ''} "
                        f"(e.g. {example}: {fold_a[example]} vs {fold_b[example]}) -- "
                        "these are different assemblies and their coordinates are "
                        "not comparable"
                    )
            else:
                # One side holds only the largest coordinate observed, so equality
                # proves nothing. Overflowing a declared contig length still does.
                pairs = []
                if exact_b and not exact_a:
                    pairs.append((path_a.name, fold_a, path_b.name, fold_b))
                if exact_a and not exact_b:
                    pairs.append((path_b.name, fold_b, path_a.name, fold_a))
                for name_hi, hi, name_lo, lo in pairs:
                    over = sorted(c for c in shared if lo[c] and hi[c] > lo[c])
                    if over:
                        example = over[0]
                        problems.append(
                            f"{name_hi} has coordinates past the end of {name_lo} on "
                            f"{', '.join(over[:5])}{'...' if len(over) > 5 else ''} "
                            f"(e.g. {example}: {hi[example]} > {lo[example]}) -- "
                            "wrong assembly, or an off-by-one from a 1-based source"
                        )

            for source, observed, source_exact, target, declared, target_exact in (
                (path_a, fold_a, exact_a, path_b, fold_b, exact_b),
                (path_b, fold_b, exact_b, path_a, fold_a, exact_a),
            ):
                missing = sorted(set(observed) - set(declared))
                # Reference supersets are normal. Observed record contigs must
                # exist in a supplied reference/header, in either file order.
                if target_exact and not source_exact and missing:
                    problems.append(f"{source.name} has contigs absent from {target.name}: {', '.join(missing[:5])}")
    return problems


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Identify assemblies and check contig compatibility between files."
    )
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument(
        "--identify",
        action="store_true",
        help="only report the assembly of each file, skipping the cross-file checks",
    )
    parser.add_argument(
        "--genome",
        type=Path,
        help="a .chrom.sizes/.fai to check every other file against",
    )
    parser.add_argument("--format", choices=("tsv", "json"), default="tsv")
    parser.add_argument("-o", "--output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    paths = list(args.files)
    if args.genome:
        paths.append(args.genome)
    for path in paths:
        if not path.exists():
            print(f"error: no such file: {path}", file=sys.stderr)
            return 2

    loaded = []
    rows = []
    for path in paths:
        sizes, kind = load(path)
        exact = kind in {"sizes", "fasta", "vcf header", "sam header"}
        loaded.append((path, sizes, kind, exact))
        if kind == "vcf header":
            loaded.append((path, read_vcf_record_extents(path), "vcf record extents", False))
        assembly, detail = identify(sizes, exact)
        rows.append(
            {
                "file": path.name,
                "kind": kind,
                "contigs": len(sizes),
                "naming": naming_style(list(sizes)),
                "assembly": assembly,
                "detail": detail,
            }
        )

    emit(rows, COLUMNS, args.format, args.output)
    sys.stdout.flush()

    failed = any(r["assembly"] == "CONFLICT" for r in rows)
    if not args.identify and len(loaded) > 1:
        problems = compare(loaded)
        if problems:
            failed = True
            print("\nincompatibilities:", file=sys.stderr)
            for problem in problems:
                print(f"  - {problem}", file=sys.stderr)
        else:
            print("\nno contig incompatibilities found", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-4afb43988b2124ae"></a>

### `scripts/convert_coords.py`

<!-- embedded-resource: {"path":"scripts/convert_coords.py","encoding":"utf-8","bytes":7609,"sha256":"190019868cd9ee2dc139ee838ae926ba2cd68dafc5f32b729769776d4201c6d2"} -->
````python
#!/usr/bin/env python3
"""Convert intervals between genomic coordinate conventions.

Every conversion goes through one canonical form (0-based half-open), so the
answer never depends on remembering which pair of formats is involved.

    python3 convert_coords.py --from bed --to gff chr1 999 1000
    python3 convert_coords.py --from ucsc --to bed "chr7:5,530,601-5,530,625"
    python3 convert_coords.py --from bed --to ensembl --input peaks.bed
    python3 convert_coords.py --list

Exit codes: 0 fine, 1 at least one interval is degenerate or invalid,
2 usage error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (  # noqa: E402
    CONVENTIONS,
    REGION_STRING_FORMATS,
    Convention,
    emit,
    format_region,
    from_canonical,
    get_convention,
    iter_data_lines,
    parse_region,
    to_canonical,
)

COLUMNS = ["contig", "input", "output", "length", "status", "detail"]


def convert_one(
    contig: str,
    start: int,
    end: int,
    src: Convention,
    dst: Convention,
    strand: str | None = None,
) -> dict:
    """Convert one interval and describe anything the caller should look at."""
    start0, end0 = to_canonical(src, start, end)
    length = end0 - start0

    status, detail = "ok", ""
    if start0 < 0:
        status, detail = "invalid", f"start {start} is below the origin of {src.label}"
    elif length < 0 or (not src.half_open and end < start):
        status = "invalid"
        detail = (
            f"end precedes start in {src.label} coordinates; "
            "an interval file with start > end is corrupt, not merely mis-converted"
        )
    elif length == 0:
        if dst.half_open:
            status = "zero_length"
            detail = "zero-length interval (an insertion point between two bases)"
        else:
            status = "unrepresentable"
            detail = (
                f"zero-length interval needs format-specific feature semantics in {dst.label}; "
                f"the arithmetic gives end = start - 1. Keep it in a half-open "
                "format, or record the insertion against its anchor base as VCF does"
            )

    out_start, out_end = from_canonical(dst, start0, end0)

    def render(conv: Convention, s: int, e: int) -> str:
        if conv.name in REGION_STRING_FORMATS:
            return format_region(contig, s, e, strand, conv.name)
        return f"{s}-{e}"

    return {
        "contig": contig,
        "input": render(src, start, end),
        "output": render(dst, out_start, out_end) if status not in {"invalid", "unrepresentable"} else "",
        "length": length,
        "status": status,
        "detail": detail,
        "start": out_start,
        "end": out_end,
        "from": src.name,
        "to": dst.name,
    }


def read_intervals(path: str, conv: Convention) -> list[tuple[str, int, int, str | None]]:
    """Read intervals from a file: columnar for file formats, one region per line
    for the region-string formats."""
    out: list[tuple[str, int, int, str | None]] = []
    supported = REGION_STRING_FORMATS | {"bed", "bedgraph", "gff", "gff3", "gtf", "vcf", "granges", "pyranges", "python"}
    if conv.name not in supported:
        raise SystemExit(f"--input does not parse {conv.name} files; extract contig/start/end and pass an explicit triple")
    for lineno, line in iter_data_lines(path):
        try:
            if conv.name in REGION_STRING_FORMATS:
                contig, start, end, strand = parse_region(line.split("\t")[0], conv)
            else:
                fields = line.split("\t")
                if len(fields) < 3:
                    raise ValueError("need at least contig, start, end columns")
                if conv.name == "gff" or conv.name == "gff3" or conv.name == "gtf":
                    contig, start, end = fields[0], int(fields[3]), int(fields[4])
                    strand = fields[6] if len(fields) > 6 else None
                elif conv.name == "vcf":
                    contig, pos, ref = fields[0], int(fields[1]), fields[3]
                    if len(fields) < 8 or not ref or set(ref.upper()) - set("ACGTN"):
                        raise ValueError("expected a VCF record with eight fixed fields and literal REF")
                    if any(not a or set(a.upper()) - set("ACGTN") for a in fields[4].split(",")):
                        raise ValueError("only literal VCF alleles have a simple REF-span conversion; handle SV/gVCF/breakends separately")
                    start, end, strand = pos, pos + len(ref) - 1, None
                else:
                    contig, start, end = fields[0], int(fields[1]), int(fields[2])
                    strand = fields[5] if len(fields) > 5 and fields[5] in "+-." else None
        except (ValueError, IndexError) as exc:
            raise SystemExit(f"{path}:{lineno}: {exc}") from exc
        out.append((contig, start, end, strand))
    return out


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert intervals between genomic coordinate conventions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("contig", nargs="?", help="contig name, or a region string")
    parser.add_argument("start", nargs="?", type=int)
    parser.add_argument("end", nargs="?", type=int)
    parser.add_argument("--from", dest="src", help="source convention")
    parser.add_argument("--to", dest="dst", help="target convention")
    parser.add_argument("--input", help="BED/bedGraph, GFF/GTF, literal-allele VCF, three-column TSV for granges/pyranges/python, or explicit region strings")
    parser.add_argument("--format", choices=("tsv", "json"), default="tsv")
    parser.add_argument("-o", "--output", help="write here instead of stdout")
    parser.add_argument(
        "--list", action="store_true", help="print the convention table and exit"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        width = max(len(name) for name in CONVENTIONS)
        print(f"{'format'.ljust(width)}  convention            notes")
        for name, conv in CONVENTIONS.items():
            print(f"{name.ljust(width)}  {conv.label.ljust(20)}  {conv.note}")
        return 0

    if not args.src or not args.dst:
        parser.error("--from and --to are both required")
    try:
        src = get_convention(args.src)
        dst = get_convention(args.dst)
    except ValueError as exc:
        parser.error(str(exc))

    intervals: list[tuple[str, int, int, str | None]] = []
    if args.input:
        intervals = read_intervals(args.input, src)
    elif args.contig is not None:
        if args.start is None:
            try:
                intervals = [parse_region(args.contig, src)]
            except ValueError as exc:
                parser.error(str(exc))
        else:
            end = args.end
            if end is None:
                end = args.start if not src.half_open else args.start + 1
            intervals = [(args.contig, args.start, end, None)]
    else:
        parser.error("give a region, a contig/start/end triple, or --input")

    rows = [convert_one(c, s, e, src, dst, strand) for c, s, e, strand in intervals]
    emit(rows, COLUMNS, args.format, args.output)
    return 1 if any(r["status"] in {"invalid", "unrepresentable"} for r in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-add9da486cd80d6d"></a>

### `scripts/normalize_variant.py`

<!-- embedded-resource: {"path":"scripts/normalize_variant.py","encoding":"utf-8","bytes":11307,"sha256":"c3652412549726b45bf954710ccf18b319c135092ef94768ecba20abfd9cd590"} -->
````python
#!/usr/bin/env python3
"""Normalise VCF-style variants: check REF, trim, and left-align.

Two variant records can describe exactly the same change to the genome and share
no field values at all. Comparing, joining, or deduplicating variants without
normalising first silently loses real matches. This implements the parsimony +
left-alignment procedure of Tan, Abecasis & Kang (2015), which is what
``bcftools norm`` and ``vt normalize`` implement.

    python3 normalize_variant.py --fasta ref.fa chr1 7 CAC C
    python3 normalize_variant.py --fasta ref.fa --input variants.vcf
    python3 normalize_variant.py --fasta ref.fa --compare chr1:7:CAC:C chr1:3:CAC:C

Exit codes: 0 no literal-allele failure (may include unvalidated nonliteral
pass-through rows), 1 mismatch, invalid/incomplete normalization, or an
unverifiable comparison, 2 usage or reference error. Inspect ref_check per row.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import Reference, ReferenceError, emit, iter_data_lines  # noqa: E402

COLUMNS = [
    "input",
    "normalized",
    "type",
    "pos_shift",
    "ref_check",
    "changed",
    "detail",
]

DEFAULT_WINDOW = 1000
BASES = set("ACGTN")


def special_alt(alt: str) -> bool:
    """Recognize nonliteral alleles; pass-through is not structural validation."""
    return (alt in {"*", "."}
            or re.fullmatch(r"<[^<>\s,]+>", alt) is not None
            or "[" in alt or "]" in alt
            or (len(alt) > 1 and (alt.startswith(".") or alt.endswith("."))))


class VariantError(ValueError):
    """The record cannot be normalised as written."""


def classify(ref: str, alt: str) -> str:
    if len(ref) == len(alt) == 1:
        return "snv"
    if len(ref) == len(alt):
        return "mnv"
    if len(ref) == 1 and len(alt) > 1 and (alt.startswith(ref) or alt.endswith(ref)):
        return "insertion"
    if len(alt) == 1 and len(ref) > 1 and (ref.startswith(alt) or ref.endswith(alt)):
        return "deletion"
    return "complex"


def normalize(
    reference: Reference,
    contig: str,
    pos: int,
    ref: str,
    alt: str,
    window: int = DEFAULT_WINDOW,
) -> dict:
    """Normalise a single bi-allelic record. ``pos`` is 1-based, as in VCF.

    Returns the normalised record plus how far it moved and whether the stated
    REF actually matched the reference sequence. ``shifted`` is positive when
    left-alignment walked the anchor left through a repeat, and negative when
    trimming redundant flanking bases moved it right onto a parsimonious
    representation (``3 CA>CT`` is really the SNV ``4 A>T``).
    """
    if pos < 1:
        raise VariantError(f"POS {pos} is not 1-based; VCF positions start at 1")
    if window < 1:
        raise VariantError("window must be a positive integer")
    if not ref or set(ref.upper()) - BASES:
        raise VariantError("REF must be a non-empty ACGTN sequence")
    if "," in alt:
        raise VariantError("multiple ALT alleles: use --split before allele-wise normalization")
    if special_alt(alt):
        return {
            "pos": pos,
            "ref": ref,
            "alt": alt,
            "shifted": 0,
            "ref_check": "skipped",
            "type": "symbolic",
            "detail": "nonliteral ALT: passed through without REF, structure, or equivalence validation",
        }
    if not alt or set(alt.upper()) - BASES:
        raise VariantError("ALT must be a non-empty ACGTN sequence or a supported nonliteral allele")

    ref, alt = ref.upper(), alt.upper()
    observed = reference.fetch(contig, pos - 1, pos - 1 + len(ref))
    if observed != ref:
        return {
            "pos": pos,
            "ref": ref,
            "alt": alt,
            "shifted": 0,
            "ref_check": "MISMATCH",
            "type": classify(ref, alt),
            "detail": (
                f"REF says {ref} but the reference has {observed or '(past contig end)'} "
                f"at {contig}:{pos}. Do not normalise this record -- the variants and "
                "the FASTA may differ in assembly, sequence, orientation, or coordinates"
            ),
        }
    if ref == alt:
        raise VariantError(f"REF and ALT are both {ref}; this record asserts no change")

    start_pos = pos
    limit = max(0, pos - 1 - window)
    incomplete = False

    # Right-trim and left-extend until the alleles no longer share a final base.
    while ref[-1] == alt[-1]:
        if len(ref) == 1 or len(alt) == 1:
            if pos - 1 <= limit:
                incomplete = pos > 1
                break
            base = reference.fetch(contig, pos - 2, pos - 1)
            if not base:
                break
            if base not in BASES:
                raise VariantError("left alignment reached an ambiguous reference base outside ACGTN")
            pos -= 1
            ref, alt = base + ref, base + alt
        ref, alt = ref[:-1], alt[:-1]

    # Left-trim any shared leading bases, keeping one anchor base for indels.
    while len(ref) > 1 and len(alt) > 1 and ref[0] == alt[0]:
        ref, alt = ref[1:], alt[1:]
        pos += 1

    shifted = start_pos - pos
    detail = ""
    if incomplete:
        detail = (
            f"left-alignment stopped at the {window} bp window; the repeat may extend "
            "further. Re-run with a larger --window to confirm"
        )
    return {
        "pos": pos,
        "ref": ref,
        "alt": alt,
        "shifted": shifted,
        "ref_check": "incomplete" if incomplete else "ok",
        "type": classify(ref, alt),
        "detail": detail,
    }


def parse_spec(text: str) -> tuple[str, int, str, str]:
    """Parse ``contig:pos:ref:alt``."""
    parts = text.rsplit(":", 3)
    if len(parts) != 4:
        raise VariantError(f"expected contig:pos:ref:alt, got {text!r}")
    contig, pos, ref, alt = parts
    if not pos.isdigit():
        raise VariantError(f"POS {pos!r} in {text!r} is not a number")
    return contig, int(pos), ref, alt


def read_records(path: str, split: bool) -> list[tuple[str, int, str, str]]:
    """Read CHROM/POS/REF/ALT from a VCF, or from a bare 4-column TSV.

    Five or more columns are read as VCF (CHROM POS ID REF ALT); exactly four as
    CHROM POS REF ALT.
    """
    records: list[tuple[str, int, str, str]] = []
    for lineno, line in iter_data_lines(path):
        fields = line.split("\t")
        if len(fields) >= 5:
            contig, pos, ref, alt = fields[0], fields[1], fields[3], fields[4]
        elif len(fields) == 4:
            contig, pos, ref, alt = fields[0], fields[1], fields[2], fields[3]
        else:
            raise SystemExit(f"{path}:{lineno}: need CHROM, POS, REF, ALT columns")
        if not pos.isdigit():
            raise SystemExit(f"{path}:{lineno}: POS {pos!r} is not a number")
        for one in alt.split(",") if split else [alt]:
            records.append((contig, int(pos), ref, one))
    return records


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check, trim, and left-align VCF-style variants."
    )
    parser.add_argument("contig", nargs="?")
    parser.add_argument("pos", nargs="?", type=int)
    parser.add_argument("ref", nargs="?")
    parser.add_argument("alt", nargs="?")
    parser.add_argument("--fasta", required=True, help="reference FASTA (.fai used if present)")
    parser.add_argument("--input", help="VCF, or a TSV of contig/pos/ref/alt")
    parser.add_argument(
        "--compare",
        nargs="+",
        metavar="CONTIG:POS:REF:ALT",
        help="normalise two or more records and report whether they are the same variant",
    )
    parser.add_argument(
        "--split",
        action="store_true",
        help="split comma-separated ALTs into one record each before normalising",
    )
    parser.add_argument("--window", type=int, default=DEFAULT_WINDOW,
                        help="maximum left shift (default 1000); hitting it is incomplete and exits 1")
    parser.add_argument("--format", choices=("tsv", "json"), default="tsv")
    parser.add_argument("-o", "--output")
    return parser


def run(records, reference, window) -> list[dict]:
    rows = []
    for contig, pos, ref, alt in records:
        label = f"{contig}:{pos}:{ref}:{alt}"
        try:
            result = normalize(reference, contig, pos, ref, alt, window)
        except (VariantError, ReferenceError) as exc:
            rows.append(
                {
                    "input": label,
                    "normalized": "",
                    "type": "",
                    "pos_shift": "",
                    "ref_check": "error",
                    "changed": "",
                    "detail": str(exc),
                }
            )
            continue
        norm = f"{contig}:{result['pos']}:{result['ref']}:{result['alt']}"
        rows.append(
            {
                "input": label,
                "normalized": norm,
                "type": result["type"],
                "pos_shift": result["shifted"],
                "ref_check": result["ref_check"],
                "changed": "yes" if norm != label else "no",
                "detail": result["detail"],
            }
        )
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.window < 1:
        parser.error("--window must be positive")
    if args.compare and len(args.compare) < 2:
        parser.error("--compare needs at least two records")

    try:
        reference = Reference(args.fasta)
    except ReferenceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    records: list[tuple[str, int, str, str]] = []
    if args.compare:
        try:
            records = [parse_spec(spec) for spec in args.compare]
        except VariantError as exc:
            parser.error(str(exc))
    elif args.input:
        records = read_records(args.input, args.split)
    elif args.contig and args.pos is not None and args.ref and args.alt:
        alts = args.alt.split(",") if args.split else [args.alt]
        records = [(args.contig, args.pos, args.ref, a) for a in alts]
    else:
        parser.error("give contig pos ref alt, or --input, or --compare")

    rows = run(records, reference, args.window)
    emit(rows, COLUMNS, args.format, args.output)
    sys.stdout.flush()

    if args.compare:
        if any(row["ref_check"] != "ok" for row in rows):
            print("\nverdict: cannot compare -- at least one record failed", file=sys.stderr)
            return 1
        keys = {row["normalized"] for row in rows}
        if len(keys) == 1:
            print(
                f"\nverdict: identical -- all {len(rows)} records normalise to "
                f"{keys.pop()}",
                file=sys.stderr,
            )
        else:
            print(
                f"\nverdict: distinct -- {len(keys)} different variants after "
                "normalisation",
                file=sys.stderr,
            )

    return 1 if any(row["ref_check"] in {"MISMATCH", "error", "incomplete"} for row in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())

````
