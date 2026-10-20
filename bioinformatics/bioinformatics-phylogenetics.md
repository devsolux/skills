---
name: bioinformatics-phylogenetics
description: "Builds and analyzes phylogenetic trees using MAFFT multiple sequence alignment, IQ-TREE maximum likelihood with ModelFinder and branch support, and FastTree approximate inference. Uses ETE3 for tree summaries and visualization. Applies to homologous nucleotide or protein sequences, microbial gene trees, protein families, and cautiously interpreted dated phylogenies."
relations: "bioinformatics-biopython, bioinformatics-etetoolkit, bioinformatics-genomic-coordinates, bioinformatics-pathogen-variant-surveillance, bioinformatics-qiime2-amplicon, bioinformatics-scikit-bio, data-science-statistical-analysis"
metadata:
  category: "bioinformatics"
  display-name: "Phylogenetics"
  source-file: "bioinformatics/bioinformatics-phylogenetics.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Builds and analyzes phylogenetic trees using MAFFT multiple sequence alignment, IQ-TREE maximum likelihood with ModelFinder and branch support, and FastTree approximate inference."
---

# Phylogenetics

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-phylogenetics --output /tmp/bioinformatics-phylogenetics-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use this workflow for an alignment of homologous loci or proteins, a gene tree,
branch support, and an interpretable tree figure. Multi-locus partitioning,
concordance factors, ancestral states and dating are covered in
[IQ-TREE reference](#resource-687685fe7bb47761).

A gene tree does not establish a species tree, transmission direction, or horizontal
transfer by itself. Sampling dates alone do not justify a molecular clock.

## Versions and installation

Reviewed against current official documentation on 2026-10-01. The executed
smoke workflow used MAFFT **7.526**, IQ-TREE **3.1.4**, FastTree **2.2.0** and
ETE3 **3.1.3** on Python 3.12. ETE3 remains deliberate for this helper; ETE4 is a
separate API and is not a drop-in replacement. ETE3 imports `cgi`, removed in
Python 3.13. The native executables are not Python packages.

Illustrative installation commands; verify executable versions after installation:

```bash
conda create -n phylo -c conda-forge -c bioconda mafft iqtree fasttree trimal
conda activate phylo
uv venv --python 3.12 .venv-phylo
uv pip install --python .venv-phylo/bin/python ete3==3.1.3 numpy six
# Optional rendering backend; it can require a working Qt platform plugin.
uv pip install --python .venv-phylo/bin/python PyQt5
```

The helper defaults to `iqtree3` and `FastTree`; use `--iqtree-bin iqtree2` for an
existing IQ-TREE 2 installation, or `--fasttree-bin fasttree` if that is the
installed name. Version 2 compatibility is source-checked, not runtime-tested
in this refresh. All analyses are local; this skill invokes no HTTP API or remote
inference endpoint.

## Workflow

### 1. Establish the biological input

- Select homologs with appropriate taxon coverage; investigate paralogs,
  contamination and recombination before assuming one history describes all sites.
- Use unique, whitespace-free FASTA IDs and keep a separate sample metadata table.
  The helper rejects empty/all-missing records and Newick punctuation in IDs.
- Specify `--type nt` or `--type aa`. The helper sends `-st DNA` or `-st AA` to
  IQ-TREE and selects nucleotide/protein FastTree flags explicitly.
- Coding DNA needs codon-aware alignment if using a codon model. Ordinary MAFFT
  nucleotide alignment does not preserve reading frames automatically.
- Keep the original sequences, accession versions, filters, alignment and exact
  commands. Inspect alignment lengths, gaps, composition and taxon identities.

### 2. Align and inspect

These MAFFT commands were exercised on small synthetic FASTA data:

```bash
mafft --auto --thread 1 --inputorder sequences.fasta > aligned.fasta
# L-INS-i: locally alignable homologs, typically small datasets.
mafft --localpair --maxiterate 1000 --thread 1 --inputorder sequences.fasta > linsi.fasta
# E-INS-i: homologs with large internal gaps.
mafft --genafpair --maxiterate 1000 --thread 1 --inputorder sequences.fasta > einsi.fasta
# FFT-NS-i (two refinement cycles), then FFT-NS-2 (progressive).
mafft --retree 2 --maxiterate 2 --thread 1 --inputorder sequences.fasta > fftnsi.fasta
mafft --retree 2 --maxiterate 0 --thread 1 --inputorder sequences.fasta > fftns.fasta
```

`auto` delegates the choice to MAFFT. Sequence count alone is not an accuracy
criterion. Single-thread runs simplify reproducibility; MAFFT iterative refinement
with multiple threads can produce different results between runs.

Trimming is optional and must be justified by alignment quality, not assumed to
improve every tree. The following trimAl command is documentation-checked and
illustrative; trimAl was not installed for this review:

```bash
trimal -in aligned.fasta -out trimmed.fasta -automated1 -fasta
```

Record retained columns/taxa and compare sensitivity to trimming. A failed trim
must stop the trimming step; do not silently copy the untrimmed input under a
“trimmed” filename. The bundled helper does not trim automatically.

### 3. Infer a tree

Use the maintained helper instead of recreating subprocess wrappers. From the
skill directory, with the executable names on `PATH`:

```bash
python scripts/phylogenetic_analysis.py sequences.fasta --type nt --threads 1 \
  --bootstrap 1000 --seed 42 --output-dir results --no-visualization
# Use a reviewed alignment (including any explicit trimming) without realigning.
python scripts/phylogenetic_analysis.py aligned.fasta --aligned --type nt \
  --threads 1 --output-dir reviewed --no-visualization
# Protein FastTree alternative; --threads applies to MAFFT/IQ-TREE, not FastTree.
python scripts/phylogenetic_analysis.py proteins.fasta --type aa --fasttree \
  --threads 1 --output-dir fast_protein --no-visualization
```

The standard IQ-TREE command uses `-m MFP` (ModelFinder including FreeRate
models), `-B 1000` (UFBoot) and `--alrt 1000`. `-m TEST` remains supported but
searches a narrower model set. Use `--model` for a scientifically justified fixed
model. IQ-TREE checkpoints are preserved; `--redo` explicitly restarts and
replaces results. Use a new output prefix when data or model assumptions change.

FastTree uses `-nt -gtr -gamma` for DNA and `-lg -gamma` for proteins. Its search
uses the CAT approximation before Gamma20 rescaling; it is not a full Gamma-model
ML search. JTT is FastTree's protein default (no `-jtt` flag); nucleotide JC is
selected by `-nt` without `-gtr`. FastTree defaults to **SH-like local support**
in the **0–1** range, not UFBoot percentages. Use workload-based benchmarking,
not a universal taxon threshold, to decide between inference tools.

### 4. Interpret support, rooting and outputs

Read `.iqtree` and `.log`, not only the image. In the default combined test,
IQ-TREE writes slash-delimited SH-aLRT/UFBoot labels; verify their order in the
report. UFBoot >=95 and SH-aLRT >=80 are common screening thresholds, not proof
of correctness or posterior probabilities. Do not apply a standard-bootstrap
70% rule to UFBoot. Model misspecification, alignment error and sampling can
produce strongly supported wrong branches; consider `-bnni` when assessing
model violations and UFBoot overestimation.

Reversible substitution models do not infer the evolutionary root. The helper
preserves the supplied tree orientation unless an explicit `--outgroup` or
`--midpoint` display choice is made. Select outgroups biologically; midpoint
rooting assumes sufficiently clock-like path lengths and is only a heuristic.
`--outgroup` passes one taxon to IQ-TREE and verifies that it exists. Display
rerooting preserves support labels on their splits. Neither display option
creates a dated phylogeny or overwrites the original inferred tree.

Primary outputs are `<prefix>.treefile` (IQ-TREE) or `<prefix>.tree` (FastTree),
the alignment, and IQ-TREE's `.iqtree`, `.log`, `.ckp.gz`, plus optional support
files. `.model.gz` caches model-selection work; it is not an estimated model
parameter report. Keep these artifacts together.

### 5. Summarize and visualize

ETE must read combined IQ-TREE labels as internal **names** with `format=1`;
its default numeric-support parser cannot parse `95.2/99`. The helper renders
the original text labels, not ETE's default support value. Branch statistics
use all original non-root edges, including zero-length edges, without rerooting.

```python
# Run from the skill directory in the ETE3 environment.
import sys
sys.path.insert(0, "scripts")
from phylogenetic_analysis import load_tree, tree_summary

tree = load_tree("results/sequences.treefile")
print(tree.get_leaf_names())
print(tree_summary("results/sequences.treefile"))
```

To request rendering, omit `--no-visualization`. ETE3 needs PyQt5; on a headless
host the appropriate Qt platform plugin must be available. Missing rendering
support leaves the inferred tree intact and is reported explicitly. Qt rendering
was not exercised in this review. FigTree or iTOL can also display Newick; verify
that a viewer retains the support labels and branch-length scale.

## Official references

- [MAFFT manual](https://mafft.cbrc.jp/alignment/software/manual/manual.html) and [threading](https://mafft.cbrc.jp/alignment/software/multithreading.html)
- [IQ-TREE quickstart](https://iqtree.github.io/doc/Quickstart), [current releases](https://github.com/iqtree/iqtree3/releases), [model assumptions](https://iqtree.github.io/doc/Assessing-Phylogenetic-Assumptions)
- [FastTree manual](https://morgannprice.github.io/fasttree/)
- [ETE3 tree parsing](https://etetoolkit.org/docs/latest/tutorial/tutorial_trees.html) and [drawing](https://etetoolkit.org/docs/latest/tutorial/tutorial_drawing.html)
- [trimAl manual](https://vicfero.github.io/trimal/)

## Runtime notes

### Environment and dependencies

Requires MAFFT and IQ-TREE 3 or FastTree executables. Optional tree summaries use Python 3.12 and ete3 3.1.3; rendering also needs PyQt5. Optional trimming needs trimAl. Network access is required for installation, not local inference.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/iqtree_inference.md`](#resource-687685fe7bb47761)
- [`scripts/phylogenetic_analysis.py`](#resource-b9eed8138caea759)

<a id="resource-687685fe7bb47761"></a>

### `references/iqtree_inference.md`

<!-- embedded-resource: {"path":"references/iqtree_inference.md","encoding":"utf-8","bytes":7330,"sha256":"a7631d76a61fbb425b0e9c9a51c26419730e985f0e88e7fbc485f70fd1eaa61e"} -->
````markdown
# IQ-TREE inference reference

Reviewed 2026-10-01 against IQ-TREE 3.1.4 official documentation, release source
and executable help. Commands below use `iqtree3`; use the actual installed
binary name. Basic DNA/protein inference, ancestral reconstruction, gCF and
partition commands were exercised on small synthetic inputs. Codon inference,
LSD2 dating, sCF, standard bootstrap and `-bnni` examples are **illustrative,
documentation/source-checked**, not executed validation on biological datasets.

## Basic inference and models

```bash
iqtree3 -s aligned.fasta -st DNA --prefix dna -m MFP -B 1000 --alrt 1000 -T 1 --seed 42
iqtree3 -s protein_aligned.fasta -st AA --prefix protein -m LG+G4 -B 1000 --alrt 1000 -T 1 --seed 42
```

| Option | Meaning |
|---|---|
| `-s FILE` | Alignment (FASTA, PHYLIP, NEXUS, CLUSTAL or MSF) |
| `-st DNA` / `-st AA` | Explicit sequence alphabet |
| `--prefix NAME` | Prefix for results and checkpoints |
| `-m MFP` | ModelFinder Plus and tree search; includes FreeRate models |
| `-m MF` | Model selection only |
| `-m TEST` | Legacy narrower model selection and tree search |
| `-B 1000` | UFBoot, at least 1000 replicates |
| `--alrt 1000` | SH-aLRT, at least 1000 replicates |
| `-T 1` / `-T AUTO` | Fixed threads / data-dependent thread selection |
| `--seed 42` | Record the random seed, executable version and thread count |
| `-o TAXON` | Orient output using an outgroup; does not establish a biological root |
| `--redo` | Explicitly restart, overwriting prior results; not a routine default |

ModelFinder is the current default, but specify `-m` for clarity. The general
command-reference page retains some historical defaults: consult installed
`iqtree3 -h` and the resulting `.iqtree` report before relying on defaults.
DNA options include `JC`, `HKY+G4`, `TN+G4` and `GTR+G4`; protein options include
`LG+G4`, `WAG+G4`, `JTT+G4` and `Q.pfam+G4`. No protein model is universally best.
`Q.bird` was estimated for birds, not vertebrates generally.

Codon models require `-st CODON` (or `CODON` plus the genetic-code number),
verified reading frames, no internal stop codons and a codon-aware alignment:

```bash
iqtree3 -s codon_aligned.fasta -st CODON -m GY+F3X4 --prefix codon -T 1 --seed 42
```

## Support is method-specific

```bash
# Illustrative standard nonparametric bootstrap, distinct from UFBoot.
iqtree3 -s aligned.fasta -st DNA -m GTR+G4 -b 100 --prefix standard -T 1 --seed 42
# Illustrative UFBoot refinement to reduce overestimation under model violations.
iqtree3 -s aligned.fasta -st DNA -m MFP -B 1000 -bnni --prefix bnni -T 1 --seed 42
```

Check UFBoot convergence in the log. >=95 UFBoot and >=80 SH-aLRT are common
screening thresholds, conditional on the analysis assumptions. Neither threshold
makes a branch “reliable” automatically. Do not combine different methods into
one universal support table. Combined labels are slash-separated; their order
is stated in `.iqtree`. ETE3 must use `Tree(path, format=1)` to preserve them.

## Files and resumption

- `.treefile`: inferred ML tree and requested branch labels.
- `.iqtree`: readable model, likelihood and support report; inspect warning sections.
- `.log`: execution log; `.ckp.gz`: resumable analysis checkpoint.
- `.model.gz`: model-selection checkpoint/cache, present when model selection runs.
- `.contree` and `.splits.nex`: support/consensus outputs when bootstrapping requests them.

Rerunning an identical interrupted command resumes from the checkpoint. A completed
run is not restarted unless requested. Use a fresh prefix for changed inputs.
Do not parse every numerical field from `.log` by a fixed `split(':')`: content
and trailing uncertainty text vary. Preserve the original `.iqtree` report.

## Multi-locus partitions and concordance

An example partition file for a 1000-column concatenated DNA alignment:

```text
DNA, gene1 = 1-500
DNA, gene2 = 501-1000
```

```bash
iqtree3 -s concat_alignment.fasta -p partitions.txt -m MFP \
  -B 1000 --prefix partition_tree -T 1 --seed 42
# Gene trees must be inferred independently for the intended loci.
iqtree3 -t main_tree.treefile --gcf gene_trees.nwk --cf-verbose --prefix cf_analysis
# Illustrative likelihood-based site concordance; -te fixes the reference tree.
iqtree3 -te main_tree.treefile -s concat_alignment.fasta --scfl 100 \
  --prefix scf_analysis -T 1 --seed 42
```

`-p` uses an edge-linked proportional partition model. gCF expects a set of
Newick **gene trees**, not gene alignments; it measures agreement among decisive
gene trees. `--scfl` is the current likelihood-based sCF implementation, whereas
`--scf` is the original parsimony version. Concordance is not bootstrap support.
Results include `.cf.tree`, `.cf.branch` and `.cf.stat`; preserve branch IDs to
join the table with the tree. Account for gene-tree uncertainty, missing taxa,
recombination and locus definitions before interpreting discordance.

## Ancestral reconstruction

```bash
iqtree3 -s protein_aligned.fasta -st AA -m LG+G4 --ancestral \
  --prefix ancestral -T 1 --seed 42
```

`--ancestral` (alias `-asr`) writes `.state`, with node/site/state and posterior
probabilities. `-te TREE` reconstructs on a supplied fixed tree. Retain the
probabilities and node mapping; point estimates are uncertain and conditioned
on topology, alignment and model. Reversible models do not recover the root.

## Dating with LSD2

Illustrative dated analysis after establishing temporal signal and choosing a
biologically defensible root. A date file has a taxon and date per line, separated
by whitespace; dates can be decimal years or `YYYY-MM-DD`:

```text
sample_A 2020-01-29
sample_B 2020-03-06
```

```bash
iqtree3 -s aligned.fasta -st DNA -m GTR+G4 --date dates.tsv \
  --date-ci 100 --prefix dated_tree -T 1 --seed 42
```

`--date-ci 100` means **100 resampling replicates**, not a confidence percentage.
The option is lowercase. `--clock-test` is not a supported IQ-TREE 3.1.4 flag;
do not use it as evidence of clock validation. Inspect the LSD2 diagnostics,
calibrations, temporal-signal assessment, root choice and sensitivity to outliers.
Dating does not prove who infected whom. A relaxed-clock parameter and narrow
conditional interval cannot repair absent temporal signal.

## Scientific checks

Check taxon sampling, orthology, orientation, gaps, composition and recombination.
Identical sequences may be biologically meaningful: IQ-TREE normally removes
redundant copies during computation and restores them afterward. Keep the original
sample mapping rather than silently deleting observations. A long branch is a
reason to investigate biology and data quality, not an instruction to trim until
it vanishes. For SNP-only alignments, assess ascertainment bias and the appropriate
`+ASC` model; do not combine an ascertainment correction with retained constant
sites without checking its assumptions.

## Primary sources

- [Quickstart](https://iqtree.github.io/doc/Quickstart)
- [Command reference](https://iqtree.github.io/doc/Command-Reference)
- [Substitution models](https://iqtree.github.io/doc/Substitution-Models)
- [Concordance factors](https://iqtree.github.io/doc/Concordance-Factor)
- [Dating](https://iqtree.github.io/doc/Dating)
- [IQ-TREE 3.1.4 CLI parser and help](https://github.com/iqtree/iqtree3/blob/v3.1.4/utils/tools.cpp)

````

<a id="resource-b9eed8138caea759"></a>

### `scripts/phylogenetic_analysis.py`

<!-- embedded-resource: {"path":"scripts/phylogenetic_analysis.py","encoding":"utf-8","bytes":12971,"sha256":"78d120ad163eed7bf7f1fd936942dd4bd650ca52fbad0e2e61f5cdbcbf0f53fd"} -->
````python
"""MAFFT alignment, IQ-TREE 3 / FastTree inference, optional ETE3 rendering.

Python 3.12 with ete3==3.1.3 for tree summaries; PyQt5 for rendering.
External executables: mafft plus iqtree3 (or --iqtree-bin iqtree2) / FastTree.
"""

import argparse
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


MAFFT_METHODS = {
    "auto": ["--auto"],
    "linsi": ["--localpair", "--maxiterate", "1000"],
    "einsi": ["--genafpair", "--maxiterate", "1000"],
    "fftnsi": ["--retree", "2", "--maxiterate", "2"],
    "fftns": ["--retree", "2", "--maxiterate", "0"],
}


def check_dependencies(use_fasttree=False, iqtree_bin="iqtree3", fasttree_bin="FastTree"):
    """Check only the selected inference backend, portably."""
    required = ["mafft", fasttree_bin if use_fasttree else iqtree_bin]
    missing = [tool for tool in required if shutil.which(tool) is None]
    if missing:
        raise RuntimeError("Missing executables on PATH: " + ", ".join(missing))
    print("[OK] All dependencies found.")


def count_sequences(fasta_file: str) -> int:
    with open(fasta_file) as handle:
        return sum(line.startswith(">") for line in handle)


def validate_fasta(path, seq_type="nt", aligned=False, min_taxa=4):
    """Reject ambiguous identifiers, empty records, wrong alphabets and ragged MSAs."""
    alphabets = {"nt": set("ACGTURYSWKMBDHVN?-"),
                 "aa": set("ACDEFGHIKLMNPQRSTVWYBXZ?-")}
    if seq_type not in alphabets:
        raise ValueError("Sequence type must be nt or aa")
    records = {}
    name = None
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                name = line[1:]
                if (not name or any(c.isspace() or c in "():,;[]'\"" for c in name)):
                    raise ValueError("Use unique FASTA IDs without whitespace or Newick punctuation")
                if name in records:
                    raise ValueError(f"Duplicate FASTA ID: {name}")
                records[name] = ""
            elif name is None:
                raise ValueError("Sequence before the first FASTA header")
            else:
                records[name] += line.upper()
    if len(records) < min_taxa:
        raise ValueError(f"Need at least {min_taxa} taxa")
    for name, sequence in records.items():
        missing = set("?-") | ({"N"} if seq_type == "nt" else {"X"})
        if not sequence or not (set(sequence) - missing):
            raise ValueError(f"Empty or entirely missing sequence: {name}")
        invalid = set(sequence) - alphabets[seq_type]
        if invalid:
            raise ValueError(f"Invalid {seq_type} symbols in {name}: {sorted(invalid)}")
    if aligned and len({len(sequence) for sequence in records.values()}) != 1:
        raise ValueError("Aligned FASTA sequences must have equal lengths")
    return records


def _run_to_file(command, output, label):
    """Keep any previous output intact when an executable fails or emits nothing."""
    output = Path(output)
    with tempfile.NamedTemporaryFile(mode="w", dir=output.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            result = subprocess.run(command, stdout=handle, stderr=subprocess.PIPE, text=True)
            handle.flush()
            if result.returncode != 0:
                raise RuntimeError(f"{label} failed:\n{result.stderr[-2000:]}")
            if temporary.stat().st_size == 0:
                raise RuntimeError(f"{label} produced an empty output")
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)
    return str(output)


def run_mafft(input_fasta: str, output_fasta: str, n_threads=4, method="auto") -> str:
    """Use documented MAFFT options; auto delegates strategy selection to MAFFT."""
    if method not in MAFFT_METHODS:
        raise ValueError(f"Unsupported MAFFT method: {method}")
    if n_threads < 1:
        raise ValueError("Threads must be positive")
    if Path(input_fasta).resolve() == Path(output_fasta).resolve():
        raise ValueError("Alignment output must differ from input")
    command = ["mafft", *MAFFT_METHODS[method], "--thread", str(n_threads),
               "--inputorder", str(Path(input_fasta).resolve())]
    return _run_to_file(command, output_fasta, "MAFFT")


def run_iqtree(aligned_fasta: str, prefix: str, seq_type="nt", bootstrap=1000,
               n_threads=4, outgroup=None, executable="iqtree3", model="MFP",
               seed=42, redo=False) -> str:
    """Infer an ML tree with SH-aLRT/UFBoot labels; preserve checkpoints by default."""
    if seq_type not in {"nt", "aa"}:
        raise ValueError("Sequence type must be nt or aa")
    if bootstrap < 1000:
        raise ValueError("Ultrafast bootstrap requires at least 1000 replicates")
    if n_threads < 1:
        raise ValueError("Threads must be positive")
    command = [executable, "-s", str(Path(aligned_fasta).resolve()),
               "--prefix", str(Path(prefix).resolve()), "-st", "DNA" if seq_type == "nt" else "AA",
               "-m", model, "-B", str(bootstrap), "-T", str(n_threads),
               "--alrt", "1000", "--seed", str(seed)]
    if outgroup:
        command += ["-o", outgroup]
    if redo:
        command.append("--redo")
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"IQ-TREE failed:\n{result.stderr[-2000:]}\n{result.stdout[-2000:]}")
    tree_file = f"{prefix}.treefile"
    if not Path(tree_file).is_file() or Path(tree_file).stat().st_size == 0:
        raise RuntimeError("IQ-TREE did not produce a nonempty .treefile")
    print(f"[OK] IQ-TREE tree: {tree_file}; inspect {prefix}.iqtree for model and support order")
    return tree_file


def run_fasttree(aligned_fasta: str, output_tree: str, seq_type="nt", executable="FastTree") -> str:
    """CAT topology/length optimization followed by Gamma20 rescaling; SH-like support."""
    if seq_type not in {"nt", "aa"}:
        raise ValueError("Sequence type must be nt or aa")
    if Path(aligned_fasta).resolve() == Path(output_tree).resolve():
        raise ValueError("Tree output must differ from input")
    options = ["-nt", "-gtr"] if seq_type == "nt" else ["-lg"]
    return _run_to_file([executable, *options, "-gamma", str(Path(aligned_fasta).resolve())],
                        output_tree, "FastTree")


def load_tree(tree_file):
    """Read slash-delimited IQ-TREE support as labels, never as invented support=1."""
    from ete3 import Tree
    tree = Tree(str(tree_file), format=1)
    names = tree.get_leaf_names()
    if len(names) != len(set(names)):
        raise ValueError("Duplicate tree leaf names")
    for node in tree.iter_descendants():
        if not math.isfinite(node.dist) or node.dist < 0:
            raise ValueError("Branch lengths must be finite and nonnegative")
    return tree


def root_for_display(tree, outgroup=None, midpoint=False):
    """Root explicitly while retaining internal labels on their unrooted splits."""
    if outgroup and midpoint:
        raise ValueError("Choose outgroup or midpoint rooting, not both")
    if not outgroup and not midpoint:
        return tree
    all_names = frozenset(tree.get_leaf_names())
    if outgroup and outgroup not in all_names:
        raise ValueError(f"Outgroup not found: {outgroup}")

    def split_key(node):
        side = frozenset(node.get_leaf_names())
        return min(tuple(sorted(side)), tuple(sorted(all_names - side)))

    labels = {}
    for node in tree.iter_descendants():
        if not node.is_leaf() and node.name:
            key = split_key(node)
            if key in labels and labels[key] != node.name:
                raise ValueError("Conflicting labels on the same root split")
            labels[key] = node.name
    target = outgroup if outgroup else tree.get_midpoint_outgroup()
    if target is None:
        raise ValueError("Cannot midpoint-root this tree")
    tree.set_outgroup(target)
    for node in tree.traverse():
        if not node.is_leaf():
            node.name = "" if node.is_root() else labels.get(split_key(node), "")
    return tree


def visualize_tree(tree_file: str, output_png: str, outgroup=None, midpoint=False):
    """Render labels verbatim; return the image path only on successful rendering."""
    try:
        from ete3 import TreeStyle, TextFace
    except ImportError as exc:
        print(f"ETE3 rendering unavailable ({exc}). Skipping visualization.")
        print("Install in Python 3.12: uv pip install ete3==3.1.3 PyQt5")
        return None
    tree = root_for_display(load_tree(tree_file), outgroup, midpoint)
    style = TreeStyle()
    style.show_leaf_name = True
    style.show_branch_support = False
    style.mode = "r"
    for node in tree.iter_descendants():
        if not node.is_leaf() and node.name:
            node.add_face(TextFace(node.name), column=0, position="branch-top")
    try:
        tree.render(output_png, tree_style=style, w=800, units="px")
    except Exception as exc:
        print(f"Visualization failed: {exc}")
        return None
    print(f"[OK] Visualization: {output_png}")
    return output_png


def tree_summary(tree_file: str) -> dict:
    """Summarize original non-root branches, including zero-length edges."""
    try:
        tree = load_tree(tree_file)
        lengths = [node.dist for node in tree.iter_descendants()]
        stats = {"n_taxa": len(tree), "total_branch_length": sum(lengths),
                 "mean_branch_length": sum(lengths) / len(lengths) if lengths else 0,
                 "max_branch_length": max(lengths, default=0)}
        print(f"Tree summary (original topology): {stats}")
        return stats
    except (ImportError, ValueError, OSError) as exc:
        print(f"Could not compute tree stats: {exc}")
        return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="FASTA with unique whitespace-free taxon IDs")
    parser.add_argument("--type", choices=["nt", "aa"], default="nt")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--bootstrap", type=int, default=1000, help="UFBoot replicates, >=1000")
    parser.add_argument("--fasttree", action="store_true")
    parser.add_argument("--iqtree-bin", default="iqtree3")
    parser.add_argument("--fasttree-bin", default="FastTree")
    parser.add_argument("--model", default="MFP", help="IQ-TREE model or ModelFinder Plus")
    parser.add_argument("--seed", type=int, default=42, help="IQ-TREE random seed")
    parser.add_argument("--redo", action="store_true", help="Explicitly overwrite IQ-TREE results")
    root = parser.add_mutually_exclusive_group()
    root.add_argument("--outgroup", help="One taxon ID; validate its biological suitability")
    root.add_argument("--midpoint", action="store_true", help="Midpoint-root the display only")
    parser.add_argument("--mafft-method", default="auto", choices=list(MAFFT_METHODS))
    parser.add_argument("--aligned", action="store_true", help="Use a reviewed MSA without realignment")
    parser.add_argument("--no-visualization", action="store_true")
    parser.add_argument("--output-dir", default="phylo_results")
    args = parser.parse_args()
    if args.threads < 1 or (not args.fasttree and args.bootstrap < 1000):
        parser.error("Threads must be positive; IQ-TREE UFBoot requires >=1000 replicates")
    try:
        records = validate_fasta(args.input, args.type, aligned=args.aligned)
        if args.outgroup and args.outgroup not in records:
            raise ValueError(f"Outgroup not found: {args.outgroup}")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    prefix = str(Path(args.output_dir) / Path(args.input).stem)
    aligned = args.input if args.aligned else run_mafft(
        args.input, f"{prefix}_aligned.fasta", args.threads, args.mafft_method)
    validated = validate_fasta(aligned, args.type, aligned=True)
    if set(validated) != set(records):
        raise RuntimeError("Alignment changed the taxon IDs")
    if args.fasttree:
        tree_file = run_fasttree(aligned, f"{prefix}.tree", args.type, args.fasttree_bin)
    else:
        tree_file = run_iqtree(aligned, prefix, args.type, args.bootstrap, args.threads,
                              args.outgroup, args.iqtree_bin, args.model, args.seed, args.redo)
    if not args.no_visualization:
        visualize_tree(tree_file, f"{prefix}_tree.png", outgroup=args.outgroup, midpoint=args.midpoint)
    tree_summary(tree_file)
    print(f"[OK] Alignment: {aligned}\n[OK] Inferred tree: {tree_file}")
    print("Retain the original tree, tool logs, model, support method, seed and alignment provenance.")


if __name__ == "__main__":
    main()

````
