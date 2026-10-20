---
name: bioinformatics-etetoolkit
description: "Analyzes, manipulates, compares, annotates, and visualizes phylogenetic or other hierarchical trees with ETE 4. Supports Newick/Nexus tree I/O, topology edits and pattern matching, Robinson-Foulds comparisons, gene-tree evolutionary events and reconciliation, NCBI/GTDB taxonomy, SmartView exploration, and publication rendering. Applies to existing trees after alignment and phylogenetic inference, rather than inferring trees from raw sequences."
relations: "bioinformatics-biopython, bioinformatics-phylogenetics, bioinformatics-scikit-bio"
metadata:
  category: "bioinformatics"
  display-name: "ETE Toolkit 4"
  source-file: "bioinformatics/bioinformatics-etetoolkit.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Analyzes, manipulates, compares, annotates, and visualizes phylogenetic or other hierarchical trees with ETE 4."
---

# ETE Toolkit 4

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-etetoolkit --output /tmp/bioinformatics-etetoolkit-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Scope

Use ETE 4 to work with an existing tree:

- Read Newick/Nexus, then inspect, annotate, transform, root, prune, and write
  Newick trees
- Compare topologies and calculate phylogenetic distances
- Find repeated subtree topologies with `TreePattern`
- Analyze gene trees with `PhyloTree`
- Query local NCBI or GTDB taxonomy databases
- Explore large trees interactively with SmartView
- Render PNG with SmartView or PNG/PDF/SVG with the optional Qt treeview

ETE does not replace sequence alignment or phylogenetic inference software. For
raw sequences, first use MAFFT or another aligner and IQ-TREE 2, FastTree, or
another inference tool; then load the resulting tree into ETE.

## Current Target

This skill targets **ETE 4.4.0**, released September 3, 2025 and verified as the
current PyPI release on September 30, 2026.
Core, phylogeny, local synthetic taxonomy and helper checks target this released
package, not unreleased upstream changes. See
[`references/review.md`](#resource-00e67b048597c58b) for executed coverage and limitations.

Use `https://etetoolkit.github.io/ete/` for ETE 4 documentation. The
`etetoolkit.org/docs/latest` pages are legacy ETE 3 documentation despite the
URL name.

Do not silently translate these examples back to ETE 3:

- Package and import: `ete4`, not `ete3`
- File input: pass an open file object; use strings for Newick text and do not
  rely on path-string heuristics retained in ETE 4.4.0
- Newick selection: `parser=`, not `format=`
- Node metadata: `props`, `add_prop()`, and `add_props()`
- Iteration: `leaves()`, `descendants()`, and related methods return iterators
- Predicates: `node.is_leaf` and `node.is_root` are properties, not methods
- Node lookup: `tree["name"]`, not `tree & "name"`

For porting older code, load
[`references/migration-ete3-to-ete4.md`](#resource-95ef88b9e22fc103).

## Installation

Install the pinned base package:

```bash
uv pip install "ete4==4.4.0"
```

Add only the visualization extra required by the workflow:

```bash
# SmartView static PNG screenshots
uv pip install "ete4[render-sm]==4.4.0"

# Legacy Qt renderer for PNG, PDF, and SVG
uv pip install "ete4[treeview]==4.4.0"
```

Confirm the active environment:

```bash
uv run --no-project --isolated --with "ete4==4.4.0" python -c "import ete4; print(ete4.__version__)"
```

No credentials are required. NCBI and GTDB workflows download public taxonomy
data and can consume substantial disk space; see
[`references/taxonomy.md`](#resource-6c4c0c08e656636e) before the first update.

## Quick Start

```python
from pathlib import Path

from ete4 import Tree

# Use an open file object for files; reserve strings for Newick text.
with Path("tree.nw").open(encoding="utf-8") as handle:
    tree = Tree(handle, parser=1)  # parser 1: internal node names

print(tree.to_str(props=["name", "dist"], compact=True))
print("Leaves:", list(tree.leaf_names()))

# Search and annotate.
focal = tree["species1"]
focal.add_props(host="human", status="focal")

# Keep selected tips while preserving pairwise branch-length distances.
tree.prune(
    ["species1", "species2", "species3"],
    preserve_branch_length=True,
)

# Root and serialize explicitly.
tree.set_midpoint_outgroup()
tree.write(
    outfile="processed.nw",
    parser=1,
    props=["host", "status"],
)
```

Choose the parser deliberately. A parser mismatch is the most common cause of
`NewickError`, lost internal labels, or support values being read as names.
See [`references/api_reference.md`](#resource-e29aeacd294b7670).

## Core Workflows

### Inspect and transform a tree

```python
from ete4 import Tree

tree = Tree("((A:1,B:1)CladeAB:0.4,C:2)Root;", parser=1)

for node in tree.traverse("preorder"):
    label = node.name if node.name is not None else node.id
    print(label, node.level, node.is_leaf, node.dist)

tree["A"].add_prop("group", "case")
tree["B"].add_prop("group", "control")

mrca = tree.common_ancestor("A", "B")
print(mrca.name)

tree.write(
    outfile="annotated.nhx",
    parser=1,
    props=["group"],
    format_root_node=True,
)
```

Node names need not be unique. `tree["A"]` returns the first match; use
`list(tree.search_nodes(name="A"))` and validate the count when duplicates are
possible.

### Compare two topologies

```python
from ete4 import Tree

tree_a = Tree("((A,B),(C,D));")
tree_b = Tree("((A,C),(B,D));")

(
    rf,
    max_rf,
    common_leaves,
    edges_a,
    edges_b,
    discarded_a,
    discarded_b,
) = tree_a.robinson_foulds(tree_b)

normalized_rf = rf / max_rf if max_rf > 0 else None
print(rf, max_rf, normalized_rf, sorted(common_leaves))
```

RF comparison uses shared leaf labels and requires meaningful, preferably
unique names. A zero maximum means no comparable splits; normalized RF is
undefined (`None`), not evidence of agreement. Decide explicitly whether rooted or unrooted comparison is
scientifically appropriate.

### Detect duplication and speciation events

```python
from ete4 import PhyloTree

gene_tree = PhyloTree(
    "((Hsa|g1,Ptr|g1),(Hsa|g2,Mmu|g1));",
    sp_naming_function=lambda name: name.split("|", 1)[0],
)

for event in gene_tree.get_descendant_evol_events(sos_thr=0.0):
    relationship = "speciation/orthology" if event.etype == "S" else "duplication/paralogy"
    print(relationship, sorted(event.in_seqs), sorted(event.out_seqs))
```

Species-overlap calls are inferences from the supplied topology and naming
function, not independent evidence of orthology. Pass the naming function
explicitly, and use a rooted, fully bifurcating gene tree. For strict
reconciliation, use a curated species tree and
`gene_tree.reconcile(species_tree)`.

### Query taxonomy

Name lookups can return several TaxIDs. Resolve ambiguity using rank and lineage
before selecting a match. The guard below was checked with synthetic mappings;
the database-dependent workflow is illustrative until run against your snapshot.

```python
from ete4 import NCBITaxa

ncbi = NCBITaxa()
names = ["Homo sapiens", "Pan troglodytes", "Mus musculus"]
name_to_taxids = ncbi.get_name_translator(names)

unresolved = {
    name: name_to_taxids.get(name, [])
    for name in names if len(name_to_taxids.get(name, [])) != 1
}
if unresolved:
    raise ValueError(f"Names need NCBI taxonomy disambiguation: {unresolved}")

taxids = [name_to_taxids[name][0] for name in names]
taxonomy_tree = ncbi.get_topology(taxids)
print(taxonomy_tree.to_str(props=["sci_name", "rank"]))
```

ETE 4 also provides `GTDBTaxa` for genome-centric bacterial and archaeal
taxonomy. Do not mix NCBI numeric TaxIDs and GTDB string identifiers.

### Visualize

Interactive SmartView:

```python
from ete4 import Tree

tree = Tree("((A:1,B:1)90:0.2,C:1);", parser="support")
tree.explore()
```

Static SmartView screenshot:

```python
tree.render_sm("tree.png", w=1200, h=800)
```

`render_sm()` produces PNG screenshot data; use the Qt treeview renderer when
the deliverable must be vector PDF or SVG. Load
[`references/visualization.md`](#resource-00df5cf15abd2f31) for layouts,
faces, remote exploration, and renderer selection.

## Bundled Scripts

Run from this skill directory. The commands below use a pinned, isolated ETE 4
runtime through `uv run --no-project --isolated --with`.

### Tree operations

```bash
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/tree_operations.py \
  stats tree.nw --parser 1
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/tree_operations.py \
  ascii tree.nw --parser 1 --props name,dist
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/tree_operations.py \
  convert tree.nw output.nw \
  --input-parser 1 --output-parser 1
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/tree_operations.py \
  reroot tree.nw rooted.nw \
  --parser 1 --midpoint
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/tree_operations.py \
  prune tree.nw pruned.nw \
  --parser 1 --keep species1 species2 species3
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/tree_operations.py \
  compare tree_a.nw tree_b.nw
```

Use `--keep-file taxa.txt` instead of `--keep ...` for one taxon per line.
The script refuses ambiguous or missing requested leaf names and selects actual
leaf objects even if an internal node shares a tip name. `--output-parser 0` is
honored explicitly. RF needs at least two shared tips and reports JSON `null`
for normalized RF when there are no comparable splits.

### Visualization

```bash
# Interactive SmartView
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/quick_visualize.py \
  tree.nw --parser 1

# SmartView PNG (requires ete4[render-sm])
uv run --no-project --isolated --with "ete4[render-sm]==4.4.0" python scripts/quick_visualize.py \
  tree.nw tree.png \
  --parser support --mode circular --show-support --color-by-support --support-scale percent

# Vector output via Qt treeview (requires ete4[treeview])
uv run --no-project --isolated --with "ete4[treeview]==4.4.0" python scripts/quick_visualize.py \
  tree.nw tree.svg \
  --parser 1 --engine treeview --title "Species phylogeny"
```

Support coloring requires the source convention: `--support-scale percent` for
0–100 values or `fraction` for 0–1. A value of 1 means 1% in the former and
full support in the latter; do not infer the scale from individual nodes.
Version 3.0 changes the helper contract: support coloring requires this flag,
and undefined normalized RF is JSON `null` instead of zero.

## Quality and Interpretation Checks

Before reporting a result:

1. Confirm the parser preserves the intended internal names, support, and
   branch lengths.
2. Check for empty and duplicate leaf names before name-based lookup or RF
   comparison.
3. State whether the tree is treated as rooted or unrooted.
4. Preserve branch lengths when pruning only if retained pairwise distances
   should remain unchanged.
5. Treat arbitrary polytomy resolution as a display/algorithmic convenience,
   not evolutionary evidence.
6. Record ETE version, parser, rooting method, pruning set, and taxonomy
   database snapshot in reproducible analyses.
7. Prefer iterators for large trees and `get_cached_content()` for repeated
   descendant-content queries.

## Reference Map

Load only the reference needed for the task:

- [`references/api_reference.md`](#resource-e29aeacd294b7670) — ETE 4 core
  classes, parsers, properties, traversal, I/O, topology, and comparison
- [`references/workflows.md`](#resource-87638ec0985efc91) — complete analysis
  patterns, validation, reconciliation, batching, and large-tree work
- [`references/visualization.md`](#resource-00df5cf15abd2f31) — SmartView,
  layouts/faces, PNG screenshots, and Qt vector rendering
- [`references/taxonomy.md`](#resource-6c4c0c08e656636e) — NCBI and GTDB setup,
  translation, topology, annotation, and reproducibility
- [`references/migration-ete3-to-ete4.md`](#resource-95ef88b9e22fc103)
  — breaking API changes and porting checklist

## Authoritative Upstream Sources

- Documentation: https://etetoolkit.github.io/ete/
- ETE 3 to ETE 4 migration: https://etetoolkit.github.io/ete/3to4.html
- Releases: https://github.com/etetoolkit/ete/releases
- PyPI: https://pypi.org/project/ete4/
- Source: https://github.com/etetoolkit/ete
- Visualization gallery: https://github.com/etetoolkit/ete-gallery


## Runtime notes

### Environment and dependencies

Bundled scripts require Python 3.10+ and ete4 4.4.0 (upstream metadata requires Python >=3.7). Public taxonomy acquisition needs internet access. SmartView uses a local browser/server; static PNG rendering needs ete4[render-sm] and Chrome/Chromium, and Qt PDF/SVG rendering needs ete4[treeview].

### Declared tool interfaces

`Read Write Edit Bash Python`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/migration-ete3-to-ete4.md`](#resource-95ef88b9e22fc103)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/taxonomy.md`](#resource-6c4c0c08e656636e)
- [`references/visualization.md`](#resource-00df5cf15abd2f31)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/quick_visualize.py`](#resource-29c20f23f8240f6b)
- [`scripts/tree_operations.py`](#resource-ffe3ee75e280c046)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":15124,"sha256":"162589999885f0a8cf9c1f58b5a732fc0f390960c51ff0d8ecdcdcf53d091e44"} -->
````markdown
# ETE 4 API Reference

This is a task-oriented reference for **ETE 4.4.0**. It was checked against the
official ETE 4 documentation and an installed `ete4==4.4.0` package on
September 30, 2026. Use the upstream API reference for less common parameters.

## Imports and Public Classes

```python
from ete4 import (
    EvolTree,
    GTDBTaxa,
    NCBITaxa,
    PhyloTree,
    SeqGroup,
    Tree,
)
```

Frequently used classes:

- `Tree`: general rooted or unrooted tree data structure
- `PhyloTree`: `Tree` subclass with species, alignment, event, and
  reconciliation methods
- `NCBITaxa`: local NCBI taxonomy database interface
- `GTDBTaxa`: local Genome Taxonomy Database interface
- `SeqGroup`: sequence/alignment container
- `EvolTree`: evolutionary-model support, including external PAML workflows

`ClusterTree` is not exported by ETE 4.4.0. Do not port ETE 3 clustering
examples by changing only the import. Use a normal `Tree` for dendrogram
topology and calculate matrix/cluster statistics with a maintained numerical
library.

## Constructing and Parsing Trees

### Empty node or node properties

```python
from ete4 import Tree

empty = Tree()
root = Tree({"name": "root", "dist": 0.0, "study": "trial-7"})
```

ETE 4 nodes do not automatically have a non-null name, distance, or support.
`node.name`, `node.dist`, and `node.support` can therefore be `None`.

### Newick string

```python
tree = Tree("((A:1,B:2)CladeAB:0.5,C:3)Root;", parser=1)
```

Use Python strings for Newick text. ETE 4.4.0 retains a path-like string
heuristic internally, but the documented and reproducible file form is an open
file object; do not depend on the heuristic.

### Newick file

```python
from pathlib import Path

with Path("tree.nw").open(encoding="utf-8") as handle:
    tree = Tree(handle, parser=1)
```

Pass an open text file object. This distinction removes the ETE 3 ambiguity
between file names and Newick strings.

### Common Newick parsers

- `parser="support"` or `parser=0`: flexible branch lengths; internal field is
  support
- `parser="name"` or `parser=1`: flexible branch lengths; internal field is a
  name
- `parser=8`: all node names, no branch lengths required
- `parser=9`: leaf names only
- `parser=100`: topology only

Other numeric parsers encode stricter combinations of names and branch
lengths. Prefer the parser that matches the actual producer's Newick schema.
Inspect a round trip before processing a large collection:

```python
tree = Tree("((A:1,B:1)95:0.2,C:1);", parser="support")
assert tree.write(parser="support", props=[]) == "((A:1,B:1)95:0.2,C:1);"
```

### Nexus files

ETE's Nexus parser returns a dictionary of tree names to `Tree` objects and
applies any Nexus translation table:

```python
from pathlib import Path

from ete4.parser import nexus

with Path("trees.nex").open(encoding="utf-8") as handle:
    trees = nexus.load(handle, parser=9)

for tree_name, tree in trees.items():
    print(tree_name, list(tree.leaf_names()))
```

Use the parser expected by the Newick strings inside the Nexus `TREES` block.
The current Nexus module is a reader; serialize processed trees explicitly as
Newick unless another library is responsible for writing Nexus.

## Node Structure and Properties

Core structural attributes:

```python
node.up           # parent or None
node.children     # child list
node.root         # absolute root
node.is_leaf      # bool property
node.is_root      # bool property
node.level        # edges between node and root
node.id           # positional tuple, such as (0, 1, 0)
```

Biological or user metadata belongs in `props`:

```python
node.add_prop("habitat", "marine")
node.add_props(sample_count=12, qc_pass=True)

habitat = node.get_prop("habitat", "unknown")
same_value = node.props.get("habitat", "unknown")

node.del_prop("qc_pass")
```

`name`, `dist`, and `support` are special property-backed conveniences:

```python
assert node.name == node.props.get("name")
```

Use `add_prop()` rather than assigning arbitrary Python attributes if the value
must participate in search, serialization, or visualization.

## Traversal and Navigation

ETE 4's collection-like methods return iterators.

```python
# Includes the current node.
for node in tree.traverse("preorder"):
    ...

# Excludes the current node.
for node in tree.descendants("postorder"):
    ...

for leaf in tree.leaves():
    ...

leaves = list(tree.leaves())
names = list(tree.leaf_names())
ancestors = list(node.ancestors())
```

Valid traversal strategies are `"levelorder"` (default), `"preorder"`, and
`"postorder"`.

### Dynamic leaf criteria

```python
def stop_at_named_clade(node):
    return node.name in {"Mammalia", "Aves"}

for visible_node in tree.traverse(is_leaf_fn=stop_at_named_clade):
    ...
```

This presents selected internal nodes as terminal during that operation
without changing the topology.

## Search and Lookup

```python
first_a = tree["A"]
by_position = tree[0, 1, 0]

all_a = list(tree.search_nodes(name="A"))
long_branches = [n for n in tree.traverse() if (n.dist or 0) > 1]
leaf_a = next(tree.search_leaves_by_name("A"))

mrca = tree.common_ancestor("A", "B")
mrca_from_list = tree.common_ancestor(["A", "B"])
```

Name lookup returns the first match. Validate uniqueness when names are
identifiers:

```python
from collections import Counter

leaf_names = list(tree.leaf_names())
duplicates = sorted(name for name, count in Counter(leaf_names).items() if count > 1)
if duplicates:
    raise ValueError(f"Duplicate leaf names: {duplicates}")
```

## Topology Modification

### Add and remove nodes

```python
child = tree.add_child(name="A", dist=0.5)
sister = child.add_sister(name="B", dist=0.7)

subtree = child.detach()  # remove child plus all descendants
tree.add_child(subtree)   # attach it elsewhere

internal.delete(preserve_branch_length=True)  # remove node, retain children
```

`detach()` cuts a complete subtree. `delete()` eliminates only the selected
node and reconnects its children.

### Prune

```python
tree.prune(
    ["A", "B", "C"],
    preserve_branch_length=True,
)
```

`preserve_branch_length=True` transfers deleted branch lengths so distances
among retained nodes remain unchanged.

### Root and unroot

```python
tree.set_outgroup(tree["Outgroup"])
tree.set_midpoint_outgroup()
tree.unroot()
```

For inspection without immediately modifying the tree:

```python
midpoint_node = tree.get_midpoint_outgroup()
print(midpoint_node.id)
tree.set_midpoint_outgroup()  # exact midpoint placement
```

`set_outgroup(get_midpoint_outgroup())` cuts the selected edge at its default
position, which need not be the diameter midpoint. Prefer the direct method.

### Other operations

```python
tree.resolve_polytomy(descendants=True)
tree.ladderize()
tree.to_ultrametric(topological=False)
tree.standardize(delete_orphan=True, preserve_branch_length=True)
```

Polytomy resolution is arbitrary. Never report the generated branching order
as biological evidence.

## Distances and Cached Content

```python
a = tree["A"]
b = tree["B"]

branch_distance = tree.get_distance(a, b)
edge_distance = tree.get_distance(a, b, topological=True)

farthest_leaf, distance = tree.get_farthest_leaf()
closest_leaf, distance = tree.get_closest_leaf()
```

ETE 4.4 adds `distance_matrix()` and supersedes the older
`cophenetic_matrix()` for new code:

```python
names = list(tree.leaf_names())  # same order as the matrix rows/columns
matrix = tree.distance_matrix(squared=True)
distance_a_b = matrix[names.index("A")][names.index("B")]
```

`distance_matrix()` returns a list of lists, without labels. `squared=True`
means a square symmetric matrix, not squared distances. The default returns
only the ragged upper triangle. Preserve leaf order alongside the matrix.

For repeated descendant lookups:

```python
node_to_leaf_names = tree.get_cached_content(prop="name")
for node in tree.traverse():
    names_below = node_to_leaf_names[node]
```

## Monophyly

```python
is_mono, clade_type, extra = tree.check_monophyly(
    values={"A", "B", "C"},
    prop="name",
    unrooted=False,
)

for clade in tree.get_monophyletic(values={"case"}, prop="group"):
    print(clade.id)
```

Interpret `"monophyletic"`, `"paraphyletic"`, and `"polyphyletic"` in the
context of the tree's rooting.

## Newick and Text Output

### Newick

```python
# No extended NHX properties.
plain_newick = tree.write(parser=1, props=[])

# Selected properties in NHX fields.
annotated_newick = tree.write(parser=1, props=["species", "group"])

# All available properties. Use only when that disclosure is intentional.
all_properties = tree.write(parser=1, props=None)

tree.write(
    outfile="tree.nw",
    parser=1,
    props=["group"],
    format_root_node=True,
)
```

Important `props` behavior:

- `props=[]` or the default empty tuple: write no extended properties
- `props=["x", "y"]`: write selected properties
- `props=None`: write all available properties

Use an explicit list in shared or external output so internal metadata is not
exported accidentally.

Also use keyword arguments. The first positional argument of `write()` is
`outfile` in ETE 4, whereas older ETE 3 code may have treated its first
positional argument as a feature selection.

### Terminal representation

```python
print(tree)
print(tree.to_str(props=["name", "dist", "support"], compact=True))
```

`to_str()` replaces ETE 3's `get_ascii()`.

## Copying

```python
exact = tree.copy()                    # cpickle; recommended full copy
topology = tree.copy("newick")         # fast; standard Newick fields
text_props = tree.copy("newick-extended")
deep = tree.copy("deepcopy")           # slowest; complex Python objects
```

The extended-Newick path converts custom values to text and is not a
type-preserving clone.

## Tree Comparison

### Raw Robinson-Foulds result

```python
(
    rf,
    max_rf,
    common_leaves,
    edges_self,
    edges_other,
    discarded_self,
    discarded_other,
) = tree.robinson_foulds(
    other,
    prop_t1="name",
    prop_t2="name",
    unrooted_trees=False,
)
```

ETE 4 returns seven values. Older examples that unpack five values are wrong.

### Summary dictionary

```python
result = tree.compare(
    other,
    ref_tree_attr="name",
    source_tree_attr="name",
    unrooted=False,
)

print(result["rf"], result["max_rf"], result["norm_rf"])
```

Comparison is only meaningful if the selected property has the intended
identity semantics. Report filtering by common leaves, support thresholds,
rooting, polytomy expansion, and duplication handling.

For unique tip labels, prefer `Tree.robinson_foulds()` or the normal
`Tree.compare()` path. Do not rely on `Tree.compare(has_duplications=True)` in
ETE 4.4.0: upstream source marks that TreeKO branch as likely broken. The
packaged `ete4 compare` CLI also still passes the removed `format=` constructor
argument and fails at runtime; use the Python methods or the bundled
`scripts/tree_operations.py compare` command.

## PhyloTree

Constructor:

```python
from ete4 import PhyloTree

tree = PhyloTree(
    "((Hsa|g1,Ptr|g1),Mmu|g1);",
    alignment=None,
    alg_format="fasta",
    sp_naming_function=lambda name: name.split("|", 1)[0],
    parser=None,
)
```

Always provide `sp_naming_function` when species-aware methods are needed. The
ETE 4.4.0 source default is `None`; older documentation that implies an
automatic first-three-character rule is not reliable.

Alignment:

```python
tree.link_to_alignment("alignment.fasta", alg_format="fasta")
for leaf in tree.leaves():
    print(leaf.name, leaf.props.get("sequence"))
```

Alignment sequences are stored in `props["sequence"]`, not a `leaf.sequence`
attribute. Missing alignment names leave that property unset; verify coverage
and equal sequence lengths before downstream alignment analysis.

Species handling:

```python
tree.set_species_naming_function(lambda name: name.split("|", 1)[0])
species = {leaf.species for leaf in tree.leaves()}
```

Evolutionary events:

```python
events = tree.get_descendant_evol_events(sos_thr=0.0)
for event in events:
    print(event.etype, event.in_seqs, event.out_seqs)
```

Species-overlap event detection expects a rooted, fully bifurcating gene tree.
It annotates `node.props["evoltype"]`; it does not restore ETE 3's `dup`
feature.

Reconciliation:

```python
reconciled_tree, events = gene_tree.reconcile(species_tree)
```

Gene-family operations:

```python
tree_count, duplication_count, speciation_trees = tree.get_speciation_trees(
    autodetect_duplications=True,
    newick_only=False,
    prop="species",
)
for speciation_tree in speciation_trees:
    process(speciation_tree)

subfamilies = tree.split_by_dups(autodetect_duplications=True)
collapsed_copy = tree.collapse_lineage_specific_expansions(return_copy=True)
```

Species overlap and reconciliation answer different questions. Species overlap
uses label overlap between child clades; reconciliation requires a species
tree and can infer losses.

## TreePattern

ETE 4 can search for repeated subtree shapes:

```python
from ete4 import Tree
from ete4.treematcher import TreePattern

tree = Tree("((K,((A,B),C),D),(E,F));")
three_way_split = TreePattern("(,,)", safer=True)

matches = list(three_way_split.search(tree))
print([node.id for node in matches])
```

Child order is not significant during topology matching. `TreePattern` also
supports Python conditions embedded in pattern nodes, but those conditions
must be static, trusted code. Never construct an expression-bearing pattern
from user input, file content, model output, or other untrusted text; use
topology-only patterns or ordinary Python traversal predicates instead.

## Visualization Entry Points

```python
tree.explore()                              # SmartView browser
tree.render_sm("tree.png", w=1200, h=800) # SmartView PNG screenshot
tree.render("tree.svg")                    # Qt treeview extra
```

For custom imports and renderer requirements, see `visualization.md`.

## Error Handling

Catch narrow exceptions at an application boundary and retain context:

```python
from pathlib import Path

from ete4 import Tree

path = Path("tree.nw")
try:
    with path.open(encoding="utf-8") as handle:
        tree = Tree(handle, parser=1)
except (OSError, ValueError) as exc:
    raise RuntimeError(f"Could not parse {path} with parser 1") from exc
```

Do not use a bare `except:` around parsing or topology edits; it hides schema
mistakes and missing-node errors.

## Upstream References

- Tree tutorial: https://etetoolkit.github.io/ete/tutorial/tutorial_trees.html
- Tree API: https://etetoolkit.github.io/ete/reference/reference_tree.html
- PhyloTree tutorial: https://etetoolkit.github.io/ete/tutorial/tutorial_phylogeny.html
- PhyloTree API: https://etetoolkit.github.io/ete/reference/reference_phylo.html
- Parsers: https://etetoolkit.github.io/ete/reference/reference_parsers.html
- Tree matcher tutorial:
  https://etetoolkit.github.io/ete/tutorial/tutorial_treematcher.html
- Tree matcher API:
  https://etetoolkit.github.io/ete/reference/reference_treematcher.html
- Migration: https://etetoolkit.github.io/ete/3to4.html

````

<a id="resource-95ef88b9e22fc103"></a>

### `references/migration-ete3-to-ete4.md`

<!-- embedded-resource: {"path":"references/migration-ete3-to-ete4.md","encoding":"utf-8","bytes":11848,"sha256":"a15f52185e64ab3d4ff6b0addf77e99c3007241b9288d2d6bbc93b0eca517b1a"} -->
````markdown
# Migrating ETE 3 Code to ETE 4

ETE 4 is a breaking API revision, not an import-only upgrade. This guide targets
ETE 4.4.0 and summarizes the official migration guide plus behavior verified
against the installed release.

## Release Baseline

- ETE 4.0.0 and 4.1.1 were released March 28, 2025.
- ETE 4.1.1 marked ETE 4 as out of beta and available on PyPI.
- ETE 4.4.0 was released September 3, 2025.
- Package name and primary import are `ete4`.

Install side by side only when a legacy project genuinely requires ETE 3:

```bash
uv pip install "ete4==4.4.0"
```

Do not leave both APIs implicit in one code path. Name compatibility boundaries
and test them separately.

## Import Changes

ETE 3:

```python
from ete3 import NCBITaxa, PhyloTree, Tree
```

ETE 4:

```python
from ete4 import GTDBTaxa, NCBITaxa, PhyloTree, Tree
```

ETE 3 exposed equivalent `TreeNode` and `Tree` classes. ETE 4 uses `Tree`.

Qt visualization imports moved:

```python
# ETE 3
from ete3 import NodeStyle, TextFace, TreeStyle

# ETE 4
from ete4.treeview import NodeStyle, TextFace, TreeStyle
```

Current web visualization uses:

```python
from ete4.smartview import Layout, PropFace, TextFace
```

SmartView and treeview `TextFace` classes are different types.

## Construction and File Input

### File path ambiguity was removed

ETE 3:

```python
tree = Tree("tree.nw", format=1)
```

ETE 4:

```python
from pathlib import Path

with Path("tree.nw").open(encoding="utf-8") as handle:
    tree = Tree(handle, parser=1)
```

Use strings for Newick text and pass an open file object for file input. ETE
4.4.0 still contains a path-like string heuristic internally, but relying on it
conflicts with the documented contract and makes input behavior ambiguous.

### New nodes with properties

ETE 3:

```python
tree = Tree(name="root", dist=0, support=1)
```

ETE 4:

```python
tree = Tree({"name": "root", "dist": 0, "support": 1})
```

ETE 4 accepts arbitrary initial properties through the dictionary.

## Property Model

ETE 3 required name, distance, and support defaults. In ETE 4 these properties
can be absent, and their convenience accessors can return `None`.

ETE 3:

```python
node.add_feature("habitat", "marine")
node.add_features(group="case", score=0.8)
print(node.features)
```

ETE 4:

```python
node.add_prop("habitat", "marine")
node.add_props(group="case", score=0.8)
print(node.props)
```

General argument renames:

- `feature` / `features` → `prop` / `props`
- `attribute` / `attributes` → `prop` / `props`
- `property` / `properties` → `prop` / `props`

Replace `hasattr(node, "x")` tests for custom metadata with:

```python
if "x" in node.props:
    value = node.props["x"]
```

## Lookup, Predicates, and Relatives

| ETE 3 | ETE 4 |
|---|---|
| `tree & "A"` | `tree["A"]` |
| `tree.get_tree_root()` | `tree.root` |
| `node.is_leaf()` | `node.is_leaf` |
| `node.is_root()` | `node.is_root` |
| `tree.get_common_ancestor(a, b)` | `tree.common_ancestor(a, b)` |
| `node.get_ancestors()` | `node.ancestors()` |
| `tree.get_leaves_by_name("A")` | `tree.search_leaves_by_name("A")` |

ETE 4 also supports positional IDs:

```python
node = tree[0, 1, 0]
print(node.id, node.level)
```

Name lookup returns the first match in both practical patterns. Validate
uniqueness when names are identifiers.

## Iterator Renames

| ETE 3 | ETE 4 |
|---|---|
| `get_leaves()` / `iter_leaves()` | `leaves()` |
| `get_descendants()` / `iter_descendants()` | `descendants()` |
| `get_edges()` / `iter_edges()` | `edges()` |
| `get_leaf_names()` | `leaf_names()` |
| `get_ancestors()` | `ancestors()` |

ETE 4 returns iterators:

```python
leaves = list(tree.leaves())
names = list(tree.leaf_names())
```

Do not call `len(tree.leaves())` or index the result without first creating a
list.

## Text and Newick I/O

### Parser rename

ETE 3:

```python
tree = Tree(newick, format=1)
newick = tree.write(format=1)
```

ETE 4:

```python
tree = Tree(newick, parser=1)
newick = tree.write(parser=1)
```

Named parser aliases include `"name"` and `"support"`.

### ASCII rename

ETE 3:

```python
print(tree.get_ascii(show_internal=True))
```

ETE 4:

```python
print(tree.to_str(show_internal=True, props=["name", "dist"]))
```

### Extended-property semantics

ETE 3 `features=[]` meant all available features. In ETE 4:

```python
tree.write(props=[])                  # no extended properties
tree.write(props=["species", "host"]) # selected properties
tree.write(props=None)                # all available properties
```

This reversal is important. Use an explicit selected list for external output.

Use keyword arguments with `write()`. Its first positional argument is
`outfile` in ETE 4, not the ETE 3 feature selection.

### Custom formatters

ETE 3:

```python
newick = tree.write(
    format=1,
    dist_formatter="%0.1f",
    name_formatter="TEST-%s",
)
```

ETE 4:

```python
from ete4.parser import newick

parser = newick.make_parser(
    1,
    dist="%0.1f",
    name="TEST-%s",
)
text = tree.write(parser=parser)
```

## Distances and Topology

| ETE 3 | ETE 4 |
|---|---|
| `A.get_distance(B)` | `tree.get_distance(A, B)` |
| `topology_only=True` | `topological=True` |
| `convert_to_ultrametric()` | `to_ultrametric()` |
| `resolve_polytomy(recursive=True)` | `resolve_polytomy(descendants=True)` |

ETE 4 adds a direct midpoint convenience:

```python
tree.set_midpoint_outgroup()
```

`get_midpoint_outgroup()` identifies the edge containing the midpoint, but
`set_outgroup()` defaults to a different cut position on that edge. Use
`set_midpoint_outgroup()` when exact placement is required.

ETE 4.4.0 adds `distance_matrix()`, which supersedes
`cophenetic_matrix()` for new code.

## Random Tree Generation

ETE 3:

```python
tree.populate(
    size,
    names_library=names,
    random_branches=True,
    dist_range=(0, 1),
)
```

ETE 4:

```python
import random

tree.populate(
    size,
    names=names,
    model="yule",
    dist_fn=random.random,
    support_fn=lambda: 1,
)
```

Set the random seed when generated topology or distances must be reproducible.

## Robinson-Foulds Unpacking

ETE 4.4.0 returns seven values:

```python
(
    rf,
    max_rf,
    common,
    edges_self,
    edges_other,
    discarded_self,
    discarded_other,
) = tree.robinson_foulds(other)
```

ETE 3 examples that unpack only five values must be updated.

Argument names also use `prop_t1` and `prop_t2` rather than feature-oriented
names.

## PhyloTree Changes and Traps

The central ETE 3 methods remain, but use ETE 4 property and iterator syntax:

```python
from ete4 import PhyloTree

tree = PhyloTree(
    "((Hsa|g1,Ptr|g1),Mmu|g1);",
    sp_naming_function=lambda name: name.split("|", 1)[0],
)

events = tree.get_descendant_evol_events(sos_thr=0.0)
for leaf in tree.leaves():
    print(leaf.name, leaf.species)
```

Pass `sp_naming_function` explicitly for species-aware methods. The current
source defaults it to `None`, despite older documentation describing an
automatic first-three-character rule. Species-overlap event detection also
requires a rooted, fully bifurcating gene tree.

Do not pass a species tree to `get_descendant_evol_events()`. In ETE 4.4.0 its
signature accepts only `sos_thr`. Use reconciliation:

```python
reconciled_tree, events = gene_tree.reconcile(species_tree)
```

After event detection, inspect:

```python
node.props.get("evoltype")
```

rather than relying on ETE 3 feature helpers.

## Taxonomy Changes

ETE 3 examples commonly refer to:

```text
~/.etetoolkit/taxa.sqlite
```

ETE 4 stores taxonomy data under:

```text
~/.local/share/ete/
```

The current documentation's approximately 600 MB NCBI and 72 MB GTDB figures
are better treated as local first-use footprint estimates, not compressed
network download sizes. Archive sizes vary by release and can be much smaller;
allow extra space for parsed SQLite and temporary conversion files.

ETE 4 adds first-class GTDB support:

```python
from ete4 import GTDBTaxa
```

NCBI numeric TaxIDs and GTDB string identifiers are not interchangeable.

## Visualization Migration

### Preferred ETE 4 SmartView

```python
from ete4 import Tree

tree = Tree("((A,B),C);")
tree.explore()
tree.render_sm("tree.png")
```

Custom SmartView:

```python
from ete4.smartview import Layout, PropFace


def draw_node(node):
    if node.is_leaf:
        return PropFace("name", position="right")


layout = Layout("labels", draw_node=draw_node)
tree.explore(layouts=[layout])
```

SmartView style dictionaries and faces are not compatible with `TreeStyle` or
`NodeStyle`.

### Retained Qt treeview

ETE 3:

```python
from ete3 import NodeStyle, TreeStyle
```

ETE 4:

```python
from ete4.treeview import NodeStyle, TreeStyle
```

Install:

```bash
uv pip install "ete4[treeview]==4.4.0"
```

Qt treeview remains the option for vector PDF/SVG. SmartView's `render_sm()` in
ETE 4.4.0 creates PNG screenshot data.

## Clustering

ETE 3:

```python
from ete3 import ClusterTree
```

ETE 4.4.0:

```text
ImportError: cannot import name 'ClusterTree' from 'ete4'
```

Do not document `ClusterTree`, linked matrix profiles, silhouette, or Dunn
methods as ETE 4 capabilities. Use a maintained clustering library for those
calculations and a normal ETE `Tree` for topology display.

## Command-Line Caveat

The `ete4 compare` command shipped in ETE 4.4.0 still calls `Tree(...,
format=...)` internally and fails with the removed keyword. Use
`Tree.robinson_foulds()`, `Tree.compare()` for unique labels, or this skill's
`scripts/tree_operations.py compare` helper. Avoid the duplication-aware
`Tree.compare(has_duplications=True)` path as well; upstream source labels that
branch as likely broken.

## Porting Example

ETE 3:

```python
from ete3 import Tree

tree = Tree("tree.nw", format=1)
node = tree & "A"
node.add_feature("group", "case")

for leaf in tree.iter_leaves():
    if leaf.is_leaf():
        print(leaf.name)

tree.write(
    outfile="out.nhx",
    format=1,
    features=["group"],
)
```

ETE 4:

```python
from pathlib import Path

from ete4 import Tree

with Path("tree.nw").open(encoding="utf-8") as handle:
    tree = Tree(handle, parser=1)

node = tree["A"]
node.add_prop("group", "case")

for leaf in tree.leaves():
    if leaf.is_leaf:
        print(leaf.name)

tree.write(
    outfile="out.nhx",
    parser=1,
    props=["group"],
)
```

## Mechanical Porting Checklist

Search legacy code for:

```text
from ete3
TreeNode
format=
features=
feature=
attributes=
attribute=
add_feature
add_features
.features
get_ascii
get_tree_root
get_common_ancestor
get_leaves
iter_leaves
get_descendants
iter_descendants
get_leaf_names
get_leaves_by_name
convert_to_ultrametric
topology_only
is_leaf()
is_root()
 & "
ClusterTree
TreeStyle
NodeStyle
```

Then:

1. Replace each symbol using this guide.
2. Review every Newick read/write parser.
3. Convert iterator consumers deliberately.
4. Validate property export semantics.
5. Separate SmartView and treeview layouts.
6. Remove or redesign `ClusterTree` workflows.
7. Test representative trees with names, support, branch lengths, NHX
   properties, duplicate tips, and polytomies.
8. Compare scientific outputs, not just successful execution.

## Verification Snippet

```python
import ete4
from ete4 import Tree

assert ete4.__version__ == "4.4.0"

tree = Tree("((A:1,B:1)95:0.2,C:1);", parser="support")
assert list(tree.leaf_names()) == ["A", "B", "C"]
assert tree["A"].is_leaf

round_trip = tree.write(parser="support", props=[])
assert round_trip == "((A:1,B:1)95:0.2,C:1);"
```

## Upstream References

- Current migration guide: https://etetoolkit.github.io/ete/3to4.html
- Migration wiki: https://github.com/etetoolkit/ete/wiki/3to4
- ETE 4 release notes: https://github.com/etetoolkit/ete/releases
- ETE 4 documentation: https://etetoolkit.github.io/ete/
- ETE 4 PyPI: https://pypi.org/project/ete4/

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":5486,"sha256":"300fb2cf971d2fa384b68ea9a6cd45f4473d35c066f3fc159659acd3d1b3c4c3"} -->
````markdown
# ETE 4.4.0 review — September 30, 2026

PyPI and the official GitHub release catalogue still identify **4.4.0** as the
current release. This skill targets that package. The installed core-tree,
NCBI, GTDB, and PhyloTree source files were byte-identical to the official
`4.4.0` tag during this review. The current documentation can disagree with
released defaults; runtime behavior and tagged source resolve those differences.

## Checked behavior

The isolated Python 3.13 suite exercises the bundled CLIs and synthetic
scientific examples: parser selection, Newick/NHX/Nexus round trips, leaf
identity, pruning with pairwise-distance preservation, rooting, RF, property
caches, monophyly, ultrametric conversion, species-overlap events,
reconciliation, alignment linkage, duplication splitting, and topology-only
patterns. Tiny synthetic NCBI and converted-GTDB archives exercise actual
SQLite construction, names/ranks/lineages, descendants, topology and annotation.
The taxonomy fixtures reject unexpected `requests.get()` downloads.

Standalone runs also execute the documented preprocessing, metadata-join,
midpoint, RF and offline-taxonomy examples. Qt SVG/PDF and SmartView PNG were
rendered locally with their optional extras. These are small functional
fixtures, not evidence of scientific accuracy for a real inferred tree.

## Contracts that need particular care

- `parser=0` is a valid explicit output choice. Never use a truthiness fallback
  when forwarding parser IDs.
- `prune()` accepts node objects. Resolve actual tips when internal labels can
  collide with leaf names; validating tip names and then passing strings still
  allows ambiguous resolution elsewhere in the tree.
- A zero maximum RF means normalization is undefined. The CLI emits JSON
  `null`, and rejects fewer than two common tips.
- `set_midpoint_outgroup()` computes the exact diameter midpoint. Selecting
  its containing edge with `get_midpoint_outgroup()` and using default
  `set_outgroup()` placement can produce a different root position.
- Support scale belongs to the input source. One percent and fractional one
  are different values; the color helper now requires a declared scale.
- Both CLI loaders reject nonfinite branch lengths and support. The released
  Newick parser accepts `nan`, `inf`, and overflowing exponents; these must not
  reach distance calculations, rendering, or JSON statistics.
- `distance_matrix(squared=True)` returns a square list of lists ordered by
  leaf iteration; it does not return labels or squared distances.
- `render_sm()` warns and returns if Selenium is absent. The helper checks
  dependencies and actual PNG bytes before reporting a saved artifact.
- The Qt PDF renderer selects A4 paper; drawing dimensions do not specify
  cropped page bounds. SmartView's narrow aligned panel can clip long titles.
  Inspect final artifacts rather than equating a successful write with layout QA.
- `NCBITaxa(update=False)` can still download when the database is missing.
  Pass the local archive during construction, or check that the pinned database
  exists before opening it offline. Retain its trusted traversal cache.
- A GTDB genome's `sci_name` may be its parent species. Use the original
  accession for genome identity.
- Alignment sequences are stored in `leaf.props["sequence"]`, not a
  `leaf.sequence` attribute; check that all intended alignment names matched.

## Public data access

These interfaces query local SQLite, not remote paginated JSON APIs. The
released updater fetches public archives without credentials:

- NCBI: `https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump.tar.gz`; its `.md5`
  sidecar returned a valid digest record during the review. ETE consults it for
  freshness of an existing archive, without verifying a fresh download. Its
  requests also lack timeouts and HTTP status checks.
- GTDB conversion:
  `https://github.com/etetoolkit/ete-data/raw/main/gtdb_taxonomy/gtdblatest/gtdb_latest_dump.tar.gz`.
  The official directory listing contained this archive but no `.md5` sidecar;
  the sidecar returned 404. Pin an explicitly acquired release archive instead
  of treating this moving converted dump as a dated GTDB release.

No full public taxonomy database was downloaded. Real taxon-name examples
remain illustrative until checked against the selected snapshot. External PAML
models, large-tree performance, and remote SmartView deployments were not run.
SmartView uses an unauthenticated local viewer; keep its loopback default.

## Official sources

- [Release 4.4.0](https://github.com/etetoolkit/ete/releases/tag/4.4.0)
- [PyPI release metadata](https://pypi.org/pypi/ete4/json)
- [Tree API](https://etetoolkit.github.io/ete/reference/reference_tree.html)
- [Parser API](https://etetoolkit.github.io/ete/reference/reference_parsers.html)
- [PhyloTree API](https://etetoolkit.github.io/ete/reference/reference_phylo.html)
- [SmartView API](https://etetoolkit.github.io/ete/reference/reference_smartview.html)
- [Taxonomy tutorial](https://etetoolkit.github.io/ete/tutorial/tutorial_taxonomy.html)
- [Released core source](https://github.com/etetoolkit/ete/blob/4.4.0/ete4/core/tree.pyx)
- [Released NCBI source](https://github.com/etetoolkit/ete/blob/4.4.0/ete4/ncbi_taxonomy/ncbiquery.py)
- [Released GTDB source](https://github.com/etetoolkit/ete/blob/4.4.0/ete4/gtdb_taxonomy/gtdbquery.py)
- [Converted GTDB archive directory](https://github.com/etetoolkit/ete-data/tree/main/gtdb_taxonomy/gtdblatest)

````

<a id="resource-6c4c0c08e656636e"></a>

### `references/taxonomy.md`

<!-- embedded-resource: {"path":"references/taxonomy.md","encoding":"utf-8","bytes":10847,"sha256":"f24319c3b20eb96875b9fe82803dc1e94ffc922618578fd646623744b4cc4b57"} -->
````markdown
# NCBI and GTDB Taxonomy with ETE 4

ETE 4.4.0 provides local SQLite-backed interfaces for:

- **NCBI Taxonomy** through `NCBITaxa`
- **Genome Taxonomy Database (GTDB)** through `GTDBTaxa`

Both can translate identifiers, retrieve ranks and lineages, find descendants,
construct minimal connecting topologies, and annotate `PhyloTree` objects.

## Storage and First Use

The official tutorial's approximate **600 MB NCBI** and **72 MB GTDB** figures
should be treated as local first-use footprint estimates, not compressed
network download sizes. Archives vary by release and can be much smaller.

Parsed databases are stored under `~/.local/share/ete/` by default. Allow space
for the downloaded archive, parsed SQLite database, traversal cache, and
temporary conversion files. Do not create or refresh a database unexpectedly
in a constrained or offline job.

No API key or credential is required.

## Constructors

```python
from ete4 import GTDBTaxa, NCBITaxa

ncbi = NCBITaxa(
    dbfile=None,
    taxdump_file=None,
    memory=False,
    update=True,
)

gtdb = GTDBTaxa(
    dbfile=None,
    taxdump_file=None,
    memory=False,
)
```

Important controls:

- `dbfile`: explicit parsed SQLite path
- `taxdump_file`: local taxonomy archive used to create/update a database
- `memory=True`: load the database into memory for repeated queries
- `update=False` on `NCBITaxa`: disable the constructor's schema-update path

When the database is absent, construction creates/downloads it. An existing
database is not refreshed to newer taxonomy content merely because
`update=True`; call `update_taxonomy_database()` explicitly when a content
refresh is intended.

For a reproducible or offline analysis, provide an explicit `dbfile` and use
the same file across runs.

## Explicit Updates

Latest NCBI taxonomy:

```python
from ete4 import NCBITaxa

ncbi = NCBITaxa(update=False)
ncbi.update_taxonomy_database()
```

Latest GTDB taxonomy:

```python
from ete4 import GTDBTaxa

gtdb = GTDBTaxa()
gtdb.update_taxonomy_database()
```

From an already acquired local archive:

```python
ncbi.update_taxonomy_database("taxdump.tar.gz")
gtdb.update_taxonomy_database("gtdb_taxdump.tar.gz")
```

For production provenance, record:

- Source database (NCBI or GTDB)
- Acquisition date and upstream release when available
- Archive and parsed-database checksums
- ETE version
- Any filtering or rank limit

Do not replace a shared database in the middle of a multi-step analysis.

### ETE 4.4.0 updater caveats

- NCBI refreshes use `https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump.tar.gz`.
  ETE checks the `.md5` sidecar only to decide whether an existing archive is
  current; it does **not** verify newly downloaded bytes against the checksum.
  The released downloader also lacks request timeouts and HTTP status checks.
  Acquire and validate a dated archive separately for reproducible production
  use, then pass that local archive to the constructor.
- GTDB refreshes use ETE's converted NCBI-like dump, not a direct GTDB
  database file.
- The ETE 4.4.0 GTDB freshness check requests an MD5 sidecar that was absent
  from the ETE-data location at this review, so a nominal update can redownload data
  instead of reporting it current.
- Taxonomy conversion creates temporary files in the process working
  directory. Run updates in a controlled, writable workspace and remove
  leftovers if an interrupted update fails.

## NCBI Translation

### Scientific names to TaxIDs

```python
from ete4 import NCBITaxa

ncbi = NCBITaxa()
queries = ["Homo sapiens", "Pan troglodytes", "Mus musculus"]
name_to_taxids = ncbi.get_name_translator(queries)

for query in queries:
    candidates = name_to_taxids.get(query, [])
    if not candidates:
        print("unresolved:", query)
    elif len(candidates) > 1:
        print("ambiguous:", query, candidates)
    else:
        print(query, candidates[0])
```

The translator returns a list because a name can map to multiple taxonomy
records. Do not blindly select index zero without checking ambiguity.

### TaxIDs to names

```python
taxid_to_name = ncbi.get_taxid_translator([9606, 9598, 10090])
print(taxid_to_name)
```

### Ranks and lineage

```python
taxid = 9606
lineage = ncbi.get_lineage(taxid)
names = ncbi.get_taxid_translator(lineage)
ranks = ncbi.get_rank(lineage)

for ancestor in lineage:
    print(ancestor, names.get(ancestor), ranks.get(ancestor, "no rank"))
```

Use `.get()` because not every taxonomy node is guaranteed to have every
requested annotation.

## Descendant Taxa

```python
descendants = ncbi.get_descendant_taxa("Homo")
print(ncbi.translate_to_names(descendants))
```

Collapse below the species level:

```python
species = ncbi.get_descendant_taxa(
    "Homo",
    collapse_subspecies=True,
)
```

Return an ETE tree:

```python
tree = ncbi.get_descendant_taxa(
    "Homo",
    collapse_subspecies=True,
    return_tree=True,
)
print(tree.to_str(props=["sci_name", "taxid", "rank"]))
```

Large internal taxa can have many descendants. Estimate scope before
materializing or printing the complete result.

## NCBI Topology

```python
taxids = [9606, 9598, 10090, 7707, 8782]
tree = ncbi.get_topology(
    taxids,
    intermediate_nodes=False,
    collapse_subspecies=False,
    annotate=True,
)
print(tree.to_str(props=["sci_name", "rank", "taxid"]))
```

Retain every intermediate taxonomy node:

```python
tree = ncbi.get_topology(
    [2, 33208],
    intermediate_nodes=True,
    annotate=True,
)
```

Taxonomy topology is a classification hierarchy. Do not treat branch lengths
or omitted intermediate ranks as a molecular phylogeny.

## GTDB Queries

GTDB identifiers are strings such as:

- `d__Bacteria`
- `p__Firmicutes_B`
- `f__Korarchaeaceae`
- `GB_GCA_020833055.1`
- `RS_GCF_000019605.1`

Do not pass them to `NCBITaxa`, and do not pass NCBI numeric TaxIDs to
`GTDBTaxa`.

### Descendants

```python
from ete4 import GTDBTaxa

gtdb = GTDBTaxa()
descendants = gtdb.get_descendant_taxa("f__Thorarchaeaceae")
print(descendants)
```

### GTDB topology

```python
queries = [
    "p__Huberarchaeota",
    "o__Peptococcales",
    "f__Korarchaeaceae",
]

tree = gtdb.get_topology(
    queries,
    intermediate_nodes=True,
    collapse_subspecies=True,
    annotate=True,
)
print(tree.to_str(props=["sci_name", "rank"]))
```

GTDB and NCBI classifications can disagree because they use different data,
release cycles, nomenclature, and taxonomic frameworks. State which one was
used rather than combining labels without a mapping policy.

## Annotate a PhyloTree with NCBI

### Leaf names are TaxIDs

```python
from ete4 import PhyloTree

tree = PhyloTree("((9606,9598),10090);")
taxid_to_name, taxid_to_lineage, taxid_to_rank = tree.annotate_ncbi_taxa(
    taxid_attr="name",
)

print(tree.to_str(props=["name", "sci_name", "taxid", "rank"]))
```

### Extract TaxIDs from compound names

```python
tree = PhyloTree(
    "((9606|protA,9598|protA),10090|protB);",
    sp_naming_function=lambda name: name.split("|", 1)[0],
)

tree.annotate_ncbi_taxa(taxid_attr="species")
```

### Explicit custom property

```python
tree = PhyloTree("((protA,protB),protC);")

taxids = {
    "protA": 9606,
    "protB": 9598,
    "protC": 10090,
}
for leaf in tree.leaves():
    leaf.add_prop("ncbi_taxid", taxids[leaf.name])

tree.annotate_ncbi_taxa(taxid_attr="ncbi_taxid")
```

Prefer an explicit mapping when names are not stable taxonomy identifiers.

## Annotate a PhyloTree with GTDB

```python
from ete4 import PhyloTree

tree = PhyloTree(
    "((GB_GCA_020833055.1|protA,GB_GCA_003344655.1|protB),"
    "RS_GCF_000019605.1|protC);",
    sp_naming_function=lambda name: name.split("|", 1)[0],
)

tree.annotate_gtdb_taxa(taxid_attr="species")
print(tree.to_str(props=["name", "sci_name", "rank"]))
```

For genome accessions represented at GTDB subspecies rank, ETE sets
`sci_name` to the parent species while preserving the accession in the leaf
name/TaxID. Do not use `sci_name` as a unique genome identifier.

The annotation methods infer internal-node taxonomy from descendants when
possible and return the translators they used. Preserve those mappings when
the analysis needs an auditable record.

## Cache and Offline Pattern

Prepare the database in a controlled networked step:

```python
import os
import tempfile
from pathlib import Path
from ete4 import NCBITaxa

# Paths are resolved before entering a disposable, writable conversion directory.
db_path = Path("taxonomy/ncbi_taxa.sqlite").resolve()
archive = Path("taxonomy/taxdump.tar.gz").resolve()
if not archive.is_file():
    raise FileNotFoundError(archive)
previous_dir = Path.cwd()
with tempfile.TemporaryDirectory() as conversion_dir:
    try:
        os.chdir(conversion_dir)  # run this setup in its own process
        ncbi = NCBITaxa(
            dbfile=str(db_path), taxdump_file=str(archive), update=False,
        )
    finally:
        os.chdir(previous_dir)
```

Use the pinned database without constructor schema updates in analysis jobs:

```python
from pathlib import Path
from ete4 import NCBITaxa

db_path = Path("taxonomy/ncbi_taxa.sqlite")
if not db_path.is_file():
    raise FileNotFoundError(db_path)  # update=False alone does not prevent download
ncbi = NCBITaxa(dbfile=str(db_path), update=False)
```

For a read-only container or cluster job, mount the database at an explicit
path. Avoid relying on an unwritable home-directory default.

Preserve the adjacent `<dbfile>.traverse.pkl` as well: descendant queries use
this traversal cache. It is a Python pickle; use only the cache generated from
your trusted archive, not an untrusted downloaded pickle. GTDB has no
`update=False` constructor argument, so also ensure its existing database schema
matches the installed ETE release before an offline run.

These queries were exercised with tiny synthetic local NCBI and converted-GTDB
archives. The real taxonomy-name examples are illustrative and depend on the
chosen full snapshot; no full database was downloaded during this review.

## Validation Checklist

Before using taxonomy annotations:

1. Confirm whether identifiers are NCBI or GTDB.
2. Detect unresolved and multiply resolved names.
3. Check that accession prefixes and release conventions match the GTDB
   snapshot.
4. Record database provenance and checksum.
5. Distinguish classification topology from inferred sequence phylogeny.
6. Review rank and scientific-name changes when updating a database.
7. Export only the annotation properties required downstream.

## Upstream References

- Taxonomy tutorial:
  https://etetoolkit.github.io/ete/tutorial/tutorial_taxonomy.html
- Taxonomy API:
  https://etetoolkit.github.io/ete/reference/reference_taxonomy.html
- ETE data repository: https://github.com/etetoolkit/ete-data
- NCBI Taxonomy: https://www.ncbi.nlm.nih.gov/taxonomy
- GTDB: https://gtdb.ecogenomic.org/

````

<a id="resource-00df5cf15abd2f31"></a>

### `references/visualization.md`

<!-- embedded-resource: {"path":"references/visualization.md","encoding":"utf-8","bytes":13193,"sha256":"5fb56a198d5b0cfda8698c5f67d946324ac32284de58f772b190eebdf7718884"} -->
````markdown
# ETE 4 Visualization

ETE 4 has two drawing systems:

- **SmartView**: current web-based explorer and adaptive renderer; best for
  interactive work and very large trees
- **Treeview**: optional Qt renderer retained for static PNG, PDF, and SVG

Do not mix their layout or face classes. SmartView classes live under
`ete4.smartview`; Qt classes live under `ete4.treeview`.

## Renderer Decision

Use SmartView when:

- Exploring, searching, collapsing, or editing interactively
- Serving a tree locally or through an SSH tunnel
- Exploring from a long-lived Jupyter kernel through the browser
- Creating a raster PNG screenshot
- Manually downloading the current browser view as SVG or PNG
- Working with a tree too large to draw fully expanded

Use Qt treeview when:

- Programmatic or headless output must be PDF or SVG
- Physical drawing dimensions or raster DPI matter
- Maintaining an existing ETE treeview layout

## Installation

Interactive SmartView is included in the base package:

```bash
uv pip install "ete4==4.4.0"
```

Static SmartView screenshots use Selenium:

```bash
uv pip install "ete4[render-sm]==4.4.0"
```

Qt rendering uses PyQt6:

```bash
uv pip install "ete4[treeview]==4.4.0"
```

## Interactive SmartView

### Python

```python
from pathlib import Path

from ete4 import Tree

with Path("tree.nw").open(encoding="utf-8") as handle:
    tree = Tree(handle, parser=1)

tree.explore()
```

With no `layouts` argument, ETE applies `BASIC_LAYOUT`, which displays leaf
names, branch lengths, and support.

`explore()` returns immediately. A standalone script must keep the process
alive, for example with `input()`, or use `keep_server=True`. The bundled
visualization helper waits and stops the server cleanly.

In Jupyter/IPython, SmartView is still browser-based; the current documentation
does not provide an inline SmartView widget. Keep the kernel alive and open the
served URL.

### Command line

```bash
ete4 explore -t tree.nw --src_tree_format 1
```

Inspect the active release's full options:

```bash
ete4 explore --help
```

The CLI supports basic source-tree selection and parser options. Although ETE
4.4.0 help exposes `--face`, its handler does not apply that argument; use
Python `Layout` objects for customization.

### Control the server

```python
tree.explore(
    host="127.0.0.1",
    port=5000,
    open_browser=False,
)
```

Keep the default loopback binding unless remote access is intentionally
secured. For a remote host, tunnel the loopback port:

```bash
ssh -L 5000:localhost:5000 user@remote-host
```

Then open `http://localhost:5000` locally. Do not expose an unauthenticated
explorer on `0.0.0.0` to an untrusted network.

## SmartView Layouts

A SmartView `Layout` combines:

- `draw_tree(tree)`: tree-wide style and header/legend faces
- `draw_node(node[, collapsed])`: styles and faces for individual nodes
- `name`: GUI identifier
- `cache_size`: memoization control for node drawing

### Circular tree with labels and support

```python
from ete4 import Tree
from ete4.smartview import Layout, PropFace, TextFace

tree = Tree("((A:1,B:1)95:0.2,C:1);", parser="support")


def draw_tree(_tree):
    yield {
        "shape": "circular",
        "node-height-min": 8,
        "content-height-min": 4,
    }
    yield TextFace(
        "Example phylogeny",
        fs_min=8,
        fs_max=22,
        position="header",
    )


def draw_node(node):
    if node.is_leaf:
        yield PropFace(
            "name",
            fs_min=4,
            fs_max=16,
            position="right",
        )
        return

    if node.support is not None:
        yield TextFace(
            f"{node.support:g}",
            fs_min=3,
            fs_max=12,
            style={"fill": "#555"},
            position="top",
        )


layout = Layout(
    "circular labels and support",
    draw_tree=draw_tree,
    draw_node=draw_node,
)

tree.explore(layouts=[layout])
```

### Conditional node styling

Support values may be fractions or percentages. Set one explicit convention
for the entire source; a value of 1 cannot disambiguate them:

```python
import math
from ete4 import Tree
from ete4.smartview import Layout, PropFace

tree = Tree("((A:1,B:1)95:0.2,C:1);", parser="support")
SUPPORT_MAX = 100  # use 1 only for a verified fractional source


def support_fraction(value):
    if value is None:
        return None
    if not math.isfinite(value) or not 0 <= value <= SUPPORT_MAX:
        raise ValueError("Support is outside the declared source range")
    return value / SUPPORT_MAX


def draw_node(node):
    if node.is_leaf:
        yield PropFace("name", position="right")

    support = support_fraction(node.support)
    if support is None:
        color = "#888"
    elif support >= 0.9:
        color = "#1b7837"
    elif support >= 0.7:
        color = "#e08214"
    else:
        color = "#b2182b"

    yield {
        "dot": {
            "shape": "circle",
            "radius": 5,
            "fill": color,
        }
    }


layout = Layout("support colors", draw_node=draw_node)
tree.explore(layouts=[layout])
```

### Tree style keys

Common tree-wide keys:

- `shape`: `"rectangular"` or `"circular"`
- `radius`: circular layout radius
- `angle-start`, `angle-end`, `angle-span`: circular extent
- `node-height-min`: collapse threshold in pixels
- `content-height-min`: minimum height before faces appear
- `collapsed`: collapsed-node style
- `show-popup-props`, `hide-popup-props`: property disclosure
- `is-leaf-fn`: dynamic terminal-node rule
- `box`, `dot`, `hz-line`, `vt-line`: default CSS-like styles

Example:

```python
tree_style = {
    "shape": "circular",
    "angle-start": -180,
    "angle-span": 180,
    "node-height-min": 10,
    "collapsed": {
        "shape": "outline",
        "fill-opacity": 0.6,
    },
    "show-popup-props": ["name", "dist", "support", "group"],
}

layout = Layout("semicircle", draw_tree=tree_style)
tree.explore(layouts=[layout])
```

Limit popup properties when nodes contain sensitive or irrelevant metadata.

## SmartView Faces

Common classes from `ete4.smartview`:

- `TextFace`: literal text
- `PropFace`: one node property with optional formatting
- `EvalTextFace`: expression-derived text
- `CircleFace`, `RectFace`, `BoxFace`: shapes
- `ImageFace`: image
- `SeqFace`: molecular sequence
- `LegendFace`: legend

Positions include `top`, `bottom`, `left`, `right`, and `aligned`; tree-level
text can also use `header`.

### Aligned metadata columns

```python
from ete4.smartview import Layout, PropFace


def draw_node(node):
    if not node.is_leaf:
        return
    yield PropFace("name", position="aligned", column=0)
    yield PropFace("host", position="aligned", column=1)
    yield PropFace("location", position="aligned", column=2)


layout = Layout("sample metadata", draw_node=draw_node)
tree.explore(layouts=[layout])
```

### Collapsed-node behavior

For a special collapsed representation, accept a second argument:

```python
from ete4.smartview import Layout, TextFace


def draw_node(node, collapsed):
    if node.name != "large_clade":
        return
    text = "large_clade (collapsed)" if collapsed else "large_clade"
    return TextFace(text, position="right")


layout = Layout("collapsed label", draw_node=draw_node)
tree.explore(layouts=[layout])
```

Use collapse thresholds instead of trying to render every face for tens of
thousands of leaves.

## SmartView Static PNG

```python
from ete4 import Tree
from ete4.smartview import Layout, PropFace

tree = Tree("((A:1,B:1),C:1);")


def draw_node(node):
    if node.is_leaf:
        return PropFace("name", position="right")


layout = Layout("leaf labels", draw_node=draw_node)
tree.render_sm(
    "tree.png",
    layouts=[layout],
    w=1200,
    h=800,
)
```

In ETE 4.4.0, `render_sm()` captures PNG screenshot data. Give the output a
`.png` suffix. Supplying `.svg` or `.pdf` does not convert the screenshot to a
vector format.

ETE 4.4.0 warns and returns without creating a file when Selenium is absent;
that return is not successful rendering. The bundled helper checks the
dependency and requires a PNG signature before replacing the destination.

SmartView header faces occupy the aligned panel; a long title at a narrow
viewport can be clipped. Shorten the title or increase the width, then inspect
the image at its final size.

Static SmartView rendering needs a browser usable by Selenium. If browser
discovery fails, install a compatible Chrome/Chromium browser or use Qt
treeview.

The interactive SmartView browser can download its current view as SVG or PNG
and export Newick. That browser action is distinct from `render_sm()`, which is
PNG-only and has no PDF mode.

## Qt Treeview for PNG/PDF/SVG

Treeview classes are not top-level ETE 4 imports.

```python
from ete4 import Tree
from ete4.treeview import NodeStyle, TextFace, TreeStyle

tree = Tree("((A:1,B:1)95:0.2,C:1);", parser="support")

for node in tree.traverse():
    style = NodeStyle()
    style["size"] = 6 if node.is_leaf else 4
    style["fgcolor"] = "navy" if node.is_leaf else "gray"
    node.set_style(style)

tree_style = TreeStyle()
tree_style.show_leaf_name = True
tree_style.show_branch_support = True
tree_style.show_scale = True
tree_style.title.add_face(
    TextFace("Example phylogeny", fsize=18, bold=True),
    column=0,
)

tree.render(
    "tree.svg",
    w=180,
    units="mm",
    tree_style=tree_style,
)
tree.render(
    "tree.pdf",
    w=180,
    units="mm",
    tree_style=tree_style,
)
tree.render(
    "tree.png",
    w=2400,
    units="px",
    dpi=300,
    tree_style=tree_style,
)
```

ETE 4.4.0's Qt PDF path selects A4 paper. Width/height control the drawing;
they do not set a tightly cropped PDF page. Inspect the PDF page bounds and
crop in a separate graphics/PDF tool if needed, or use SVG for a tight vector
canvas. The local PDF smoke confirmed the A4 page and its surrounding whitespace.

Qt treeview still uses `TreeStyle`, `NodeStyle`, and Qt face classes, but ETE 4
predicates remain properties:

```python
if node.is_leaf:
    ...
```

not:

```python
if node.is_leaf():
    ...
```

### Circular Qt output

```python
tree_style = TreeStyle()
tree_style.mode = "c"
tree_style.arc_start = -180
tree_style.arc_span = 180
tree.render("semicircle.svg", tree_style=tree_style)
```

### Headless Qt

On a headless Linux host, a common first attempt is:

```bash
QT_QPA_PLATFORM=offscreen python render_tree.py
```

If the platform plugin or required shared libraries are unavailable, use
SmartView PNG, a container with the Qt runtime, or render on a workstation.

## Bundled Visualization Script

Interactive SmartView:

```bash
uv run --no-project --isolated --with "ete4==4.4.0" python scripts/quick_visualize.py \
  tree.nw --parser 1
```

SmartView PNG:

```bash
uv run --no-project --isolated --with "ete4[render-sm]==4.4.0" python scripts/quick_visualize.py \
  tree.nw tree.png \
  --parser support \
  --mode circular \
  --show-support \
  --color-by-support --support-scale percent \
  --title "Maximum-likelihood tree"
```

Qt SVG or PDF:

```bash
uv run --no-project --isolated --with "ete4[treeview]==4.4.0" python scripts/quick_visualize.py \
  tree.nw tree.svg \
  --parser 1 \
  --engine treeview \
  --mode rectangular \
  --title "Species tree"
```

Support coloring requires `--support-scale percent` (0–100) or `fraction`
(0–1). Thresholds remain fractions in both cases. Invalid or nonfinite support
values fail before rendering.

The script's `auto` engine chooses SmartView for interactive use and PNG,
and Qt treeview for PDF/SVG.

## Publication Checklist

- Prefer SVG/PDF for line art that will be resized or edited.
- Use explicit physical width for journal figures.
- Check support scale before mapping colors or labels.
- Use a colorblind-safe palette and do not rely on color alone.
- Keep tip labels legible at final print size.
- State rooting, branch-length units, and support statistic in the caption.
- Export only intended node properties.
- Test the exact artifact, not just the interactive explorer.

## Troubleshooting

### `ImportError` for SmartView static rendering

```bash
uv pip install "ete4[render-sm]==4.4.0"
```

### `ImportError` for Qt classes

Use:

```python
from ete4.treeview import NodeStyle, TreeStyle
```

after:

```bash
uv pip install "ete4[treeview]==4.4.0"
```

### Tree renders without expected names or support

The likely cause is the parser. Re-read using `parser="name"` or
`parser="support"` as appropriate and inspect:

```python
print(tree.to_str(props=["name", "dist", "support"], compact=True))
```

### Large tree appears collapsed

SmartView adaptively collapses branches below `node-height-min`. Zoom in or
lower the threshold in a layout.

## Upstream References

- SmartView tutorial:
  https://etetoolkit.github.io/ete/tutorial/tutorial_smartview.html
- SmartView API:
  https://etetoolkit.github.io/ete/reference/reference_smartview.html
- Qt treeview tutorial:
  https://etetoolkit.github.io/ete/tutorial/tutorial_treeview.html
- Qt treeview API:
  https://etetoolkit.github.io/ete/reference/reference_treeview.html
- ETE Gallery: https://github.com/etetoolkit/ete-gallery

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":16169,"sha256":"181322aa607b43065328f84883bc72d2f33ed525ed4495114276b9ddbcd086a8"} -->
````markdown
---
title: ETE 4 Workflows
description: Markdown guide to validated tree-analysis patterns with ETE 4.4.0.
---

# ETE 4 Workflows

Complete patterns for common ETE 4.4.0 tasks. Adapt parsers and biological
assumptions to the actual data source.

## Guide Map

- Validate names, branch lengths, and support before analysis
- Preprocess and root an existing tree reproducibly
- Compare rooted or unrooted topologies
- Join metadata without silently dropping records
- Detect evolutionary events or reconcile against a species tree
- Split duplicated gene families
- Query NCBI or GTDB taxonomy
- Batch-process and cache large trees
- Hand off clustering and tree inference to the right upstream tools
- Match trusted topology patterns

The fenced Python snippets are examples within this Markdown guide, not a
single executable program. Run only the section needed for the current task.

## 1. Validate Before Analysis

Name-based operations and tree comparisons become unreliable when labels are
empty or duplicated.

```python
from collections import Counter
from pathlib import Path

from ete4 import Tree


def load_and_validate(path: Path, parser=1) -> Tree:
    with path.open(encoding="utf-8") as handle:
        tree = Tree(handle, parser=parser)

    names = list(tree.leaf_names())
    empty = [leaf.id for leaf in tree.leaves() if not leaf.name]
    duplicate_counts = {
        name: count
        for name, count in Counter(names).items()
        if name and count > 1
    }

    if empty:
        raise ValueError(f"{path}: unnamed leaves at positions {empty[:10]}")
    if duplicate_counts:
        raise ValueError(f"{path}: duplicate leaf names {duplicate_counts}")
    if len(names) < 2:
        raise ValueError(f"{path}: expected at least two leaves")

    return tree


tree = load_and_validate(Path("tree.nw"), parser=1)
```

Also verify that the parsed support and branch-length ranges are plausible for
the program that produced the tree:

```python
supports = [
    node.support
    for node in tree.traverse()
    if not node.is_leaf and node.support is not None
]
distances = [
    node.dist
    for node in tree.traverse()
    if not node.is_root and node.dist is not None
]

if any(distance < 0 for distance in distances):
    raise ValueError("Negative branch length detected")

print("support range:", (min(supports), max(supports)) if supports else None)
print("distance range:", (min(distances), max(distances)) if distances else None)
```

Support may be represented as fractions or percentages. Do not apply a
threshold before checking its scale.

## 2. Reproducible Tree Preprocessing

```python
from collections import Counter
from pathlib import Path

from ete4 import Tree

input_path = Path("inferred_tree.nw")
output_path = Path("processed_tree.nw")

with input_path.open(encoding="utf-8") as handle:
    tree = Tree(handle, parser="support")

# Keep a known sample set and preserve retained pairwise distances.
keep = ["sample_A", "sample_B", "sample_C", "outgroup"]
counts = Counter(tree.leaf_names())
invalid = {name: counts[name] for name in keep if counts[name] != 1}
if invalid:
    raise ValueError(f"Requested tips must exist exactly once: {invalid}")
tips = {leaf.name: leaf for leaf in tree.leaves()}
tree.prune([tips[name] for name in keep], preserve_branch_length=True)

# Prefer a biological outgroup when justified.
tree.set_outgroup(tips["outgroup"])

# Stable presentation order only; this does not alter clade membership.
tree.ladderize()

tree.write(
    outfile=str(output_path),
    parser="support",
    props=[],
)
```

Record the original input checksum, ETE version, parser, retained sample set,
rooting rule, and output parser in an analysis manifest.

## 3. Midpoint Rooting

Midpoint rooting is useful when a defensible biological outgroup is not
available, but it assumes the longest leaf-to-leaf path can approximate a
clock-like split.

```python
from ete4 import Tree

tree = Tree("((A:1,B:1):1,(C:2,D:2):1);")
tree.set_midpoint_outgroup()
print(tree.write(props=[]))
```

For auditability:

```python
tree = Tree("((A:1,B:1):1,(C:2,D:2):1);")
candidate = tree.get_midpoint_outgroup()
candidate_id = candidate.id
tree.set_midpoint_outgroup()
print("midpoint candidate:", candidate_id)
```

The candidate identifies an edge. Calling `set_outgroup(candidate)` instead
uses the default cut along that edge and can miss the exact diameter midpoint.

Do not describe midpoint rooting as evidence for the direction of evolution.

## 4. Compare Two Trees

```python
from collections import Counter
from pathlib import Path

from ete4 import Tree


def load(path: Path, parser=1) -> Tree:
    with path.open(encoding="utf-8") as handle:
        return Tree(handle, parser=parser)


def assert_unique_leaf_names(tree: Tree, label: str) -> None:
    counts = Counter(tree.leaf_names())
    if any(not name for name in counts):
        raise ValueError(f"{label} has unnamed leaves")
    duplicates = sorted(name for name, count in counts.items() if count > 1)
    if duplicates:
        raise ValueError(f"{label} has duplicate leaves: {duplicates}")


tree_a = load(Path("method_a.nw"))
tree_b = load(Path("method_b.nw"))
assert_unique_leaf_names(tree_a, "method_a")
assert_unique_leaf_names(tree_b, "method_b")

(
    rf,
    max_rf,
    common,
    edges_a,
    edges_b,
    discarded_a,
    discarded_b,
) = tree_a.robinson_foulds(
    tree_b,
    unrooted_trees=True,
)

print(
    {
        "rf": rf,
        "max_rf": max_rf,
        "normalized_rf": rf / max_rf if max_rf > 0 else None,
        "common_leaf_count": len(common),
        "discarded_edges_a": len(discarded_a),
        "discarded_edges_b": len(discarded_b),
    }
)
```

Checklist:

- Rooted and unrooted RF answer different questions.
- ETE compares the intersection when leaf sets differ; report its size.
- Require at least two shared tips. With no eligible splits (`max_rf <= 0`),
  normalized RF is undefined, not zero.
- Duplicate labels violate the usual tip-identity assumption.
- Support filtering and polytomy expansion materially change results.
- A high RF distance does not explain which biological split is preferable.

For a higher-level result:

```python
summary = tree_a.compare(tree_b, unrooted=True)
print(summary["rf"], summary["max_rf"], summary["norm_rf"])
```

Keep labels unique. Do not use `Tree.compare(has_duplications=True)` in ETE
4.4.0; upstream marks that TreeKO branch as likely broken. The packaged
`ete4 compare` CLI also fails because it still passes the removed `format=`
keyword, so use the methods above or `scripts/tree_operations.py compare`.

## 5. Annotate a Tree from a Metadata Table

Keep parsing and schema validation explicit.

```python
import csv
from pathlib import Path

from ete4 import Tree

tree = Tree("((sample_1,sample_2),sample_3);")

metadata: dict[str, dict[str, str]] = {}
with Path("metadata.tsv").open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle, delimiter="\t")
    required = {"sample", "host", "location"}
    if not reader.fieldnames or not required.issubset(reader.fieldnames):
        raise ValueError(f"metadata.tsv must contain columns {sorted(required)}")
    if len(reader.fieldnames) != len(set(reader.fieldnames)):
        raise ValueError("metadata.tsv has duplicate column names")
    for row in reader:
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"metadata.tsv has a malformed row at line {reader.line_num}")
        sample = row["sample"].strip()
        if not sample or sample in metadata:
            raise ValueError(f"Empty or duplicate metadata key: {sample!r}")
        metadata[sample] = {
            "host": row["host"].strip(),
            "location": row["location"].strip(),
        }

unmatched_tree = []
for leaf in tree.leaves():
    values = metadata.get(leaf.name)
    if values is None:
        unmatched_tree.append(leaf.name)
        continue
    leaf.add_props(**values)

unmatched_metadata = sorted(set(metadata) - set(tree.leaf_names()))
if unmatched_tree or unmatched_metadata:
    raise ValueError(
        f"Unmatched tree leaves={unmatched_tree}; "
        f"unmatched metadata rows={unmatched_metadata}"
    )

tree.write(
    outfile="annotated.nhx",
    props=["host", "location"],
)
```

Use an explicit `props` list when exporting. `props=None` writes every
available property and may disclose internal annotations unintentionally.

## 6. Species-Overlap Event Detection

```python
from ete4 import PhyloTree

gene_tree = PhyloTree(
    "((Hsa|gene1,Ptr|gene1),(Hsa|gene2,Mmu|gene1));",
    sp_naming_function=lambda name: name.split("|", 1)[0],
)

events = gene_tree.get_descendant_evol_events(sos_thr=0.0)
for event in events:
    relationship = {
        "S": "orthology",
        "D": "paralogy",
    }[event.etype]
    print(
        relationship,
        sorted(event.in_seqs),
        sorted(event.out_seqs),
    )

for node in gene_tree.traverse():
    event_type = node.props.get("evoltype")
    if event_type:
        print(node.id, event_type)
```

Interpretation limits:

- The gene tree must be rooted and fully bifurcating.
- Pass the species naming function explicitly; ETE 4.4.0 defaults it to `None`.
- Results depend on the topology and the species naming function.
- A single shared species triggers duplication at `sos_thr=0.0`.
- Gene loss, incomplete lineage sorting, horizontal transfer, and tree error
  can violate a simple species-overlap interpretation.
- Keep inferred events separate from curated orthology evidence.

## 7. Gene-Tree/Species-Tree Reconciliation

```python
from ete4 import PhyloTree

gene_newick = (
    "((Dme_001,Dme_002),"
    "(((Cfa_001,Mms_001),((Hsa_001,Ptr_001),Mmu_001)),"
    "(Ptr_002,(Hsa_002,Mmu_002))));"
)
species_newick = "((((Hsa,Ptr),Mmu),(Mms,Cfa)),Dme);"

species_from_gene = lambda name: name.split("_", 1)[0]

gene_tree = PhyloTree(
    gene_newick,
    sp_naming_function=species_from_gene,
)
species_tree = PhyloTree(
    species_newick,
    sp_naming_function=lambda name: name,
)

gene_species = {leaf.species for leaf in gene_tree.leaves()}
species_tree_tips = set(species_tree.leaf_names())
missing = sorted(gene_species - species_tree_tips)
if missing:
    raise ValueError(f"Species absent from species tree: {missing}")

reconciled_tree, events = gene_tree.reconcile(species_tree)

for event in events:
    if event.etype == "S":
        print("orthology", event.inparalogs, event.orthologs)
    elif event.etype == "D":
        print("paralogy", event.inparalogs, event.outparalogs)

reconciled_tree.write(
    outfile="reconciled.nhx",
    props=["evoltype"],
)
```

Reconciliation assumes the species tree and species mapping are correct. State
the species-tree source and treatment of uncertain branches.

## 8. Split Duplicated Gene Families

```python
from pathlib import Path

from ete4 import PhyloTree

tree = PhyloTree(
    "((Human_1,Chimp_1),(Human_2,(Chimp_2,Mouse_1)));",
    sp_naming_function=lambda name: name.split("_", 1)[0],
)

output_dir = Path("subfamilies")
output_dir.mkdir(parents=True, exist_ok=True)

for index, subtree in enumerate(tree.split_by_dups(), start=1):
    subtree.write(
        outfile=str(output_dir / f"subfamily_{index:03d}.nw"),
        props=[],
    )
```

For TreeKO-style enumeration, `get_speciation_trees()` can generate very many
topologies. Consider `newick_only=True`, monitor output size, and define a
scientifically justified limit before materializing results.

```python
tree_count, duplication_count, newicks = tree.get_speciation_trees(
    newick_only=True,
)
for newick in newicks:
    process(newick)
```

## 9. NCBI and GTDB Taxonomy

NCBI topology:

```python
from ete4 import NCBITaxa

ncbi = NCBITaxa()
taxids = [9606, 9598, 10090]
tree = ncbi.get_topology(taxids, intermediate_nodes=False, annotate=True)
print(tree.to_str(props=["sci_name", "rank", "taxid"]))
```

GTDB topology:

```python
from ete4 import GTDBTaxa

gtdb = GTDBTaxa()
taxa = ["p__Huberarchaeota", "o__Peptococcales", "f__Korarchaeaceae"]
tree = gtdb.get_topology(taxa, intermediate_nodes=True, annotate=True)
print(tree.to_str(props=["sci_name", "rank"]))
```

See `taxonomy.md` before downloading, updating, or annotating production data.

## 10. Batch Processing

```python
from pathlib import Path

from ete4 import Tree

input_dir = Path("trees")
output_dir = Path("processed")
output_dir.mkdir(parents=True, exist_ok=True)

for input_path in sorted(input_dir.glob("*.nw")):
    with input_path.open(encoding="utf-8") as handle:
        tree = Tree(handle, parser="support")

    names = list(tree.leaf_names())
    if len(names) != len(set(names)):
        raise ValueError(f"{input_path}: duplicate leaf names")

    tree.set_midpoint_outgroup()
    tree.ladderize()

    output_path = output_dir / input_path.name
    tree.write(
        outfile=str(output_path),
        parser="support",
        props=[],
    )
```

Do not catch and discard parse exceptions in a batch. Fail with the source
path, or record failures in a structured report and return a nonzero status.

## 11. Large Trees

Prefer generators:

```python
for leaf in tree.leaves():
    process(leaf)
```

Materialize only when indexing, sorting, or repeated traversal requires it:

```python
leaves = list(tree.leaves())
```

Cache descendant content for repeated clade calculations:

```python
leaf_cache = tree.get_cached_content(prop="name")
for node in tree.traverse("postorder"):
    descendant_names = leaf_cache[node]
    summarize(node, descendant_names)
```

Use SmartView for adaptive exploration. Static rendering of every label on a
very large tree is usually unreadable and expensive; use collapsed-node layouts
or render selected subtrees.

## 12. Clustering Dendrograms

ETE 4.4.0 does not export ETE 3's `ClusterTree`. For a clustering workflow:

1. Compute linkage and validation metrics with SciPy or another maintained
   clustering package.
2. Convert the resulting hierarchy to Newick or construct an ETE `Tree`.
3. Store cluster labels or statistics as node properties.
4. Use SmartView layouts to display those properties.

Do not claim that ETE 4 calculated silhouette, Dunn, or matrix-linked
`ClusterTree` metrics unless another library actually performed those steps.

## 13. End-to-End Phylogenomic Handoff

A defensible division of labor is:

1. Perform sequence quality control outside ETE.
2. Align sequences with MAFFT or a domain-appropriate aligner.
3. Infer topology/support with IQ-TREE 2, FastTree, or another explicit method.
4. Load the inferred Newick into ETE with the correct parser.
5. Validate tip identity and support scale.
6. Root, prune, annotate, compare, or reconcile in ETE.
7. Render and export with explicit properties.
8. Report both inference-tool settings and ETE transformation settings.

ETE manipulates and interprets the supplied topology; it does not make upstream
model choice, alignment quality, or sampling bias disappear.

## 14. Match Repeated Topologies

Use a topology-only `TreePattern` when the structural pattern is easier to
state as a small tree:

```python
from ete4 import Tree
from ete4.treematcher import TreePattern

tree = Tree("((K,((A,B),C),D),(E,F));")
pattern = TreePattern("(,,)", safer=True)

for match in pattern.search(tree):
    print("three-child node:", match.id, match.name)
```

The matcher tries child permutations, so sibling order does not prevent a
topological match. Expression-bearing patterns are executable conditions:
never construct them from user input, imported data, model output, or other
untrusted text. Prefer topology-only patterns or explicit traversal predicates
for dynamic criteria.

## Upstream References

- Tree tutorial: https://etetoolkit.github.io/ete/tutorial/tutorial_trees.html
- Phylogenetic tutorial: https://etetoolkit.github.io/ete/tutorial/tutorial_phylogeny.html
- Taxonomy tutorial: https://etetoolkit.github.io/ete/tutorial/tutorial_taxonomy.html
- Tree matcher tutorial:
  https://etetoolkit.github.io/ete/tutorial/tutorial_treematcher.html
- Tree API: https://etetoolkit.github.io/ete/reference/reference_tree.html

````

<a id="resource-29c20f23f8240f6b"></a>

### `scripts/quick_visualize.py`

<!-- embedded-resource: {"path":"scripts/quick_visualize.py","encoding":"utf-8","bytes":16791,"sha256":"0a717a87b9e48f74fda6a1212cde2802bc73df43bc9b8463b49870cd82abda57"} -->
````python
#!/usr/bin/env python3
"""Interactive or static ETE 4 tree visualization."""

from __future__ import annotations

import argparse
import ipaddress
import math
import sys
import tempfile
from pathlib import Path

try:
    import ete4
    from ete4 import Tree
    from ete4.parser.newick import NewickError
except ImportError as exc:
    raise SystemExit(
        'ETE 4 is required. Install it with: uv pip install "ete4==4.4.0"'
    ) from exc


ParserSpec = int | str


class UserInputError(ValueError):
    """An actionable problem with command-line input."""


def parser_spec(value: str) -> ParserSpec:
    """Parse numeric Newick parser IDs while retaining named aliases."""
    text = value.strip()
    try:
        return int(text)
    except ValueError:
        if not text:
            raise argparse.ArgumentTypeError("parser cannot be empty")
        return text


def mode_spec(value: str) -> str:
    """Normalize short and long layout mode names."""
    aliases = {
        "r": "rectangular",
        "rectangular": "rectangular",
        "c": "circular",
        "circular": "circular",
    }
    try:
        return aliases[value.lower()]
    except KeyError as exc:
        raise argparse.ArgumentTypeError(
            "mode must be rectangular/r or circular/c"
        ) from exc


def load_tree(path: Path, parser: ParserSpec) -> Tree:
    """Load a Newick tree from a UTF-8 file."""
    if not path.is_file():
        raise UserInputError(f"input tree does not exist or is not a file: {path}")
    try:
        with path.open(encoding="utf-8") as handle:
            tree = Tree(handle, parser=parser)
        for node in tree.traverse():
            for prop in ("dist", "support"):
                value = node.props.get(prop)
                if value is not None and not math.isfinite(float(value)):
                    raise ValueError(f"nonfinite {prop} on node {node.name!r}")
        return tree
    except (OSError, ValueError, TypeError, NewickError) as exc:
        raise UserInputError(
            f"could not parse {path} with Newick parser {parser!r}: {exc}"
        ) from exc


def support_fraction(value: float | None, scale: str) -> float | None:
    """Normalize a declared support convention; never guess per node."""
    if value is None:
        return None
    if scale not in {"fraction", "percent"}:
        raise UserInputError("support coloring requires --support-scale fraction or percent")
    numeric = float(value)
    maximum = 1 if scale == "fraction" else 100
    if not math.isfinite(numeric) or not 0 <= numeric <= maximum:
        raise UserInputError(f"support {value!r} is outside the {scale} range 0..{maximum}")
    return numeric / maximum


def support_color(node: Tree, args: argparse.Namespace) -> str:
    """Map support to a color after normalization."""
    support = support_fraction(node.support, args.support_scale)
    if support is None:
        return args.missing_support_color
    if support >= args.high_support:
        return args.high_support_color
    if support >= args.moderate_support:
        return args.moderate_support_color
    return args.low_support_color


def create_smartview_layout(args: argparse.Namespace):
    """Create a current SmartView layout."""
    try:
        from ete4.smartview import Layout, PropFace, TextFace
    except ImportError as exc:
        raise UserInputError(
            'SmartView is unavailable; reinstall with: uv pip install "ete4==4.4.0"'
        ) from exc

    def draw_tree(_tree):
        tree_style = {
            "shape": args.mode,
            "node-height-min": args.collapse_pixels,
            "content-height-min": args.content_pixels,
            "show-popup-props": ["name", "dist", "support"],
        }
        if args.mode == "circular":
            tree_style.update(
                {
                    "angle-start": args.arc_start,
                    "angle-span": args.arc_span,
                }
            )
        yield tree_style
        if args.title:
            yield TextFace(
                args.title,
                fs_min=8,
                fs_max=22,
                position="header",
            )

    def draw_node(node):
        fill = (
            support_color(node, args)
            if args.color_by_support and not node.is_leaf
            else args.leaf_color
            if node.is_leaf
            else args.internal_color
        )
        radius = args.leaf_size if node.is_leaf else args.internal_size
        yield {
            "dot": {
                "shape": "circle",
                "radius": radius,
                "fill": fill,
            }
        }

        if node.is_leaf and args.show_names:
            yield PropFace(
                "name",
                fs_min=4,
                fs_max=args.label_size,
                position="right",
            )

        if args.show_support and not node.is_leaf and node.support is not None:
            yield TextFace(
                f"{node.support:g}",
                fs_min=3,
                fs_max=args.label_size,
                style={"fill": "#555555"},
                position="top",
            )

        if args.show_lengths and not node.is_root and node.dist is not None:
            yield TextFace(
                f"{node.dist:g}",
                fs_min=3,
                fs_max=args.label_size,
                style={"fill": "#777777"},
                position="bottom",
            )

    return Layout(
        "quick visualization",
        draw_tree=draw_tree,
        draw_node=draw_node,
    )


def validate_bind_address(host: str, allow_remote: bool) -> None:
    """Require explicit consent before binding beyond loopback."""
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if host.lower() == "localhost":
            return
        if not allow_remote:
            raise UserInputError("non-loopback host names require --allow-remote-bind")
        return

    if not address.is_loopback and not allow_remote:
        raise UserInputError(
            "refusing a non-loopback SmartView bind without --allow-remote-bind"
        )


def run_interactive_smartview(
    tree: Tree,
    layout,
    args: argparse.Namespace,
) -> None:
    """Run the SmartView server until the user exits."""
    validate_bind_address(args.host, args.allow_remote_bind)
    try:
        from ete4.smartview import explorer
    except ImportError as exc:
        raise UserInputError("could not import the SmartView explorer") from exc

    tree.explore(
        layouts=[layout],
        host=args.host,
        port=args.port,
        open_browser=not args.no_browser,
    )
    print("SmartView is running. Press Enter or Ctrl-C to stop it.")
    try:
        input()
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        explorer.stop_server()


def render_smartview(
    tree: Tree,
    layout,
    output: Path,
    args: argparse.Namespace,
) -> None:
    """Render a SmartView PNG screenshot."""
    if output.suffix.lower() != ".png":
        raise UserInputError(
            "SmartView static output is PNG screenshot data; use a .png path "
            "or select --engine treeview for PDF/SVG"
        )
    if not output.parent.is_dir():
        raise UserInputError(f"output directory does not exist: {output.parent}")

    try:
        # ETE 4.4 warns and returns without output when selenium is absent.
        from selenium import webdriver  # noqa: F401
    except (ImportError, ModuleNotFoundError) as exc:
        raise UserInputError(
            "SmartView static rendering needs the render-sm extra: "
            'uv pip install "ete4[render-sm]==4.4.0"'
        ) from exc
    with tempfile.TemporaryDirectory(prefix="ete-render-", dir=output.parent) as temp:
        temporary_output = Path(temp) / "tree.png"
        tree.render_sm(
            str(temporary_output), layouts=[layout], w=args.width, h=args.height,
        )
        if not temporary_output.is_file():
            raise UserInputError("SmartView did not create a PNG output")
        with temporary_output.open("rb") as handle:
            if handle.read(8) != b"\x89PNG\r\n\x1a\n":
                raise UserInputError("SmartView output is not a PNG image")
        temporary_output.replace(output)
    print(f"Wrote SmartView PNG: {output}")


def create_treeview_style(tree: Tree, args: argparse.Namespace):
    """Create a Qt treeview style and apply node styles."""
    try:
        from ete4.treeview import NodeStyle, TextFace, TreeStyle
    except ImportError as exc:
        raise UserInputError(
            "Qt treeview output needs the treeview extra: "
            'uv pip install "ete4[treeview]==4.4.0"'
        ) from exc

    for node in tree.traverse():
        style = NodeStyle()
        style["size"] = args.leaf_size if node.is_leaf else args.internal_size
        style["fgcolor"] = (
            support_color(node, args)
            if args.color_by_support and not node.is_leaf
            else args.leaf_color
            if node.is_leaf
            else args.internal_color
        )
        node.set_style(style)

    tree_style = TreeStyle()
    tree_style.mode = "c" if args.mode == "circular" else "r"
    tree_style.show_leaf_name = args.show_names
    tree_style.show_branch_support = args.show_support
    tree_style.show_branch_length = args.show_lengths
    tree_style.show_scale = args.show_scale

    if args.mode == "circular":
        tree_style.arc_start = args.arc_start
        tree_style.arc_span = args.arc_span

    if args.title:
        tree_style.title.add_face(
            TextFace(args.title, fsize=max(args.label_size, 12), bold=True),
            column=0,
        )
    return tree_style


def render_treeview(
    tree: Tree,
    output: Path,
    args: argparse.Namespace,
) -> None:
    """Render PNG, PDF, or SVG through Qt treeview."""
    if output.suffix.lower() not in {".png", ".pdf", ".svg"}:
        raise UserInputError("Qt treeview output must end in .png, .pdf, or .svg")
    if not output.parent.is_dir():
        raise UserInputError(f"output directory does not exist: {output.parent}")

    tree_style = create_treeview_style(tree, args)
    render_args = {
        "tree_style": tree_style,
        "units": args.units,
        "dpi": args.dpi,
    }
    if args.width is not None:
        render_args["w"] = args.width
    if args.height is not None:
        render_args["h"] = args.height

    tree.render(str(output), **render_args)
    print(f"Wrote Qt treeview output: {output}")


def choose_engine(args: argparse.Namespace) -> str:
    """Choose a renderer from the requested engine and output suffix."""
    if args.engine != "auto":
        return args.engine
    if args.output is None or args.output.suffix.lower() == ".png":
        return "smartview"
    if args.output.suffix.lower() in {".pdf", ".svg"}:
        return "treeview"
    raise UserInputError(
        "cannot infer renderer from output suffix; use .png, .pdf, or .svg"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Explore a tree with ETE 4 SmartView or render it with "
            "SmartView/Qt treeview"
        )
    )
    parser.add_argument("input", type=Path, help="Newick tree file")
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="optional .png, .pdf, or .svg output; omit for SmartView",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s (ETE {ete4.__version__})",
    )
    parser.add_argument("--parser", type=parser_spec, default=0)
    parser.add_argument(
        "--engine",
        choices=["auto", "smartview", "treeview"],
        default="auto",
    )
    parser.add_argument("--mode", type=mode_spec, default="rectangular")
    parser.add_argument("--title")

    display = parser.add_argument_group("display")
    display.add_argument(
        "--show-names",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    display.add_argument("--show-support", action="store_true")
    display.add_argument("--show-lengths", action="store_true")
    display.add_argument("--show-scale", action="store_true")
    display.add_argument("--color-by-support", action="store_true")
    display.add_argument("--label-size", type=int, default=12)
    display.add_argument("--leaf-size", type=int, default=5)
    display.add_argument("--internal-size", type=int, default=4)
    display.add_argument("--leaf-color", default="#2166ac")
    display.add_argument("--internal-color", default="#777777")

    support = parser.add_argument_group("support colors")
    support.add_argument(
        "--support-scale", choices=["fraction", "percent"],
        help="source support units; required with --color-by-support",
    )
    support.add_argument("--high-support", type=float, default=0.9)
    support.add_argument("--moderate-support", type=float, default=0.7)
    support.add_argument("--high-support-color", default="#1b7837")
    support.add_argument("--moderate-support-color", default="#e08214")
    support.add_argument("--low-support-color", default="#b2182b")
    support.add_argument("--missing-support-color", default="#999999")

    smartview = parser.add_argument_group("SmartView")
    smartview.add_argument("--collapse-pixels", type=float, default=8)
    smartview.add_argument("--content-pixels", type=float, default=4)
    smartview.add_argument("--host", default="127.0.0.1")
    smartview.add_argument("--port", type=int)
    smartview.add_argument("--no-browser", action="store_true")
    smartview.add_argument(
        "--allow-remote-bind",
        action="store_true",
        help="allow SmartView to bind beyond loopback",
    )

    output = parser.add_argument_group("static output")
    output.add_argument("--width", type=int)
    output.add_argument("--height", type=int)
    output.add_argument("--units", choices=["px", "mm", "in"], default="px")
    output.add_argument("--dpi", type=int, default=300)
    output.add_argument("--arc-start", type=int, default=0)
    output.add_argument("--arc-span", type=int, default=360)
    return parser


def validate_args(args: argparse.Namespace) -> None:
    """Validate numerical and renderer-specific options."""
    if not 0 <= args.moderate_support <= args.high_support <= 1:
        raise UserInputError(
            "support thresholds must satisfy 0 <= moderate-support <= high-support <= 1"
        )
    if args.color_by_support and args.support_scale is None:
        raise UserInputError("--color-by-support requires --support-scale fraction or percent")
    for name in (
        "label_size",
        "leaf_size",
        "internal_size",
        "collapse_pixels",
        "content_pixels",
    ):
        if getattr(args, name) < 0:
            raise UserInputError(f"{name.replace('_', '-')} cannot be negative")
    for name in ("width", "height", "dpi"):
        value = getattr(args, name)
        if value is not None and value <= 0:
            raise UserInputError(f"{name} must be positive")
    if args.port is not None and not 1 <= args.port <= 65535:
        raise UserInputError("port must be between 1 and 65535")
    if not -360 <= args.arc_start <= 360:
        raise UserInputError("arc-start must be between -360 and 360 degrees")
    if not 0 < args.arc_span <= 360:
        raise UserInputError("arc-span must be greater than 0 and at most 360 degrees")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        validate_args(args)
        tree = load_tree(args.input, args.parser)
        if args.color_by_support:
            for node in tree.traverse():
                if not node.is_leaf:
                    support_fraction(node.support, args.support_scale)
        engine = choose_engine(args)

        if engine == "smartview":
            layout = create_smartview_layout(args)
            if args.output is None:
                run_interactive_smartview(tree, layout, args)
            else:
                render_smartview(tree, layout, args.output, args)
        else:
            if args.output is None:
                raise UserInputError("Qt treeview mode requires an output path")
            render_treeview(tree, args.output, args)
    except UserInputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # Preserve unexpected ETE/renderer details.
        print(
            f"unexpected visualization error: {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-ffe3ee75e280c046"></a>

### `scripts/tree_operations.py`

<!-- embedded-resource: {"path":"scripts/tree_operations.py","encoding":"utf-8","bytes":16635,"sha256":"fc85104b201a51fc61365c37a97decb0ae9af7a033ade374b5dcb14b30015486"} -->
````python
#!/usr/bin/env python3
"""Validated command-line tree operations for ETE 4."""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any

try:
    import ete4
    from ete4 import Tree
    from ete4.parser.newick import NewickError
except ImportError as exc:
    raise SystemExit(
        'ETE 4 is required. Install it with: uv pip install "ete4==4.4.0"'
    ) from exc


ParserSpec = int | str


class UserInputError(ValueError):
    """An actionable problem with command-line input or tree content."""


def parser_spec(value: str) -> ParserSpec:
    """Parse numeric Newick parser IDs while retaining named aliases."""
    text = value.strip()
    try:
        return int(text)
    except ValueError:
        if not text:
            raise argparse.ArgumentTypeError("parser cannot be empty")
        return text


def comma_separated(value: str) -> list[str]:
    """Parse a comma-separated property list."""
    return [item.strip() for item in value.split(",") if item.strip()]


def load_tree(path: Path, parser: ParserSpec) -> Tree:
    """Load one Newick tree from a UTF-8 text file."""
    if not path.is_file():
        raise UserInputError(f"input tree does not exist or is not a file: {path}")

    try:
        with path.open(encoding="utf-8") as handle:
            tree = Tree(handle, parser=parser)
        for node in tree.traverse():
            for prop in ("dist", "support"):
                value = node.props.get(prop)
                if value is not None and not math.isfinite(float(value)):
                    raise ValueError(f"nonfinite {prop} on node {node.name!r}")
        return tree
    except (OSError, ValueError, TypeError, NewickError) as exc:
        raise UserInputError(
            f"could not parse {path} with Newick parser {parser!r}: {exc}"
        ) from exc


def save_tree(
    tree: Tree,
    path: Path,
    parser: ParserSpec,
    props: list[str],
) -> None:
    """Serialize a tree after validating its destination directory."""
    if not path.parent.is_dir():
        raise UserInputError(f"output directory does not exist: {path.parent}")

    try:
        newick = tree.write(
            parser=parser,
            props=props,
            format_root_node=True,
        )
        path.write_text(newick.rstrip("\n") + "\n", encoding="utf-8")
    except (OSError, ValueError, TypeError, NewickError) as exc:
        raise UserInputError(
            f"could not write {path} with Newick parser {parser!r}: {exc}"
        ) from exc


def numeric_summary(values: list[float]) -> dict[str, float] | None:
    """Return basic descriptive statistics for a numeric list."""
    if not values:
        return None
    return {
        "minimum": min(values),
        "maximum": max(values),
        "mean": statistics.fmean(values),
        "median": statistics.median(values),
    }


def tree_stats(tree: Tree, source: Path) -> dict[str, Any]:
    """Calculate structural, branch-length, and support diagnostics."""
    nodes = list(tree.traverse())
    leaves = list(tree.leaves())
    internal = [node for node in nodes if not node.is_leaf]
    names = [leaf.name for leaf in leaves]
    duplicate_names = sorted(
        name for name, count in Counter(names).items() if name is not None and count > 1
    )
    unnamed_leaf_ids = [list(leaf.id) for leaf in leaves if not leaf.name]

    branch_lengths = [
        float(node.dist) for node in nodes if not node.is_root and node.dist is not None
    ]
    support_values = [
        float(node.support)
        for node in internal
        if not node.is_root and node.support is not None
    ]

    farthest_leaf, farthest_distance = tree.get_farthest_leaf()

    return {
        "source": str(source),
        "ete_version": ete4.__version__,
        "leaf_count": len(leaves),
        "internal_node_count": len(internal),
        "total_node_count": len(nodes),
        "root_child_count": len(tree.children),
        "polytomy_count": sum(len(node.children) > 2 for node in internal),
        "unary_node_count": sum(len(node.children) == 1 for node in internal),
        "duplicate_leaf_names": duplicate_names,
        "unnamed_leaf_ids": unnamed_leaf_ids,
        "branch_lengths": numeric_summary(branch_lengths),
        "internal_support": numeric_summary(support_values),
        "farthest_leaf": farthest_leaf.name,
        "farthest_leaf_distance": float(farthest_distance),
    }


def print_stats(stats: dict[str, Any], as_json: bool) -> None:
    """Print statistics as JSON or readable text."""
    if as_json:
        print(json.dumps(stats, indent=2, sort_keys=True))
        return

    print(f"File: {stats['source']}")
    print(f"ETE version: {stats['ete_version']}")
    print(f"Leaves: {stats['leaf_count']}")
    print(f"Internal nodes: {stats['internal_node_count']}")
    print(f"Total nodes: {stats['total_node_count']}")
    print(f"Root children: {stats['root_child_count']}")
    print(f"Polytomies: {stats['polytomy_count']}")
    print(f"Unary nodes: {stats['unary_node_count']}")
    print(f"Farthest leaf: {stats['farthest_leaf']!r}")
    print(f"Farthest distance: {stats['farthest_leaf_distance']:.6g}")

    for label, key in (
        ("Branch lengths", "branch_lengths"),
        ("Internal support", "internal_support"),
    ):
        summary = stats[key]
        if summary is None:
            print(f"{label}: none")
        else:
            print(
                f"{label}: min={summary['minimum']:.6g}, "
                f"median={summary['median']:.6g}, "
                f"mean={summary['mean']:.6g}, "
                f"max={summary['maximum']:.6g}"
            )

    print(f"Duplicate leaf names: {stats['duplicate_leaf_names'] or 'none'}")
    print(f"Unnamed leaf IDs: {stats['unnamed_leaf_ids'] or 'none'}")


def resolve_unique_node(tree: Tree, name: str) -> Tree:
    """Resolve exactly one named node."""
    matches = list(tree.search_nodes(name=name))
    if not matches:
        raise UserInputError(f"node not found: {name!r}")
    if len(matches) > 1:
        raise UserInputError(
            f"node name is ambiguous ({len(matches)} matches): {name!r}"
        )
    return matches[0]


def read_keep_names(values: list[str] | None, file_path: Path | None) -> list[str]:
    """Read requested names from arguments or a one-name-per-line file."""
    if file_path is not None:
        if not file_path.is_file():
            raise UserInputError(f"taxon file does not exist: {file_path}")
        try:
            names = [
                line.strip()
                for line in file_path.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            ]
        except OSError as exc:
            raise UserInputError(
                f"could not read taxon file {file_path}: {exc}"
            ) from exc
    else:
        names = values or []

    duplicates = sorted(name for name, count in Counter(names).items() if count > 1)
    if not names:
        raise UserInputError("at least one taxon must be requested")
    if duplicates:
        raise UserInputError(f"duplicate requested taxa: {duplicates}")
    return names


def validate_requested_names(tree: Tree, requested: list[str]) -> None:
    """Require every requested name to resolve to exactly one tree node."""
    counts = Counter(tree.leaf_names())
    missing = sorted(name for name in requested if counts[name] == 0)
    ambiguous = sorted(name for name in requested if counts[name] > 1)
    if missing:
        raise UserInputError(f"requested leaves are absent: {missing}")
    if ambiguous:
        raise UserInputError(f"requested leaf names are duplicated: {ambiguous}")


def command_stats(args: argparse.Namespace) -> None:
    tree = load_tree(args.input, args.parser)
    print_stats(tree_stats(tree, args.input), args.json)


def command_ascii(args: argparse.Namespace) -> None:
    tree = load_tree(args.input, args.parser)
    print(
        tree.to_str(
            show_internal=not args.no_internal,
            compact=args.compact,
            props=args.props,
        )
    )


def command_leaves(args: argparse.Namespace) -> None:
    tree = load_tree(args.input, args.parser)
    for name in tree.leaf_names():
        print("" if name is None else name)


def command_convert(args: argparse.Namespace) -> None:
    tree = load_tree(args.input, args.input_parser)
    save_tree(tree, args.output, args.output_parser, args.props)
    print(f"Wrote {args.output}")


def command_reroot(args: argparse.Namespace) -> None:
    tree = load_tree(args.input, args.parser)
    if args.midpoint:
        tree.set_midpoint_outgroup(topological=args.topological)
        method = (
            "topological midpoint" if args.topological else "branch-length midpoint"
        )
    else:
        if args.topological:
            raise UserInputError("--topological applies only to --midpoint")
        outgroup = resolve_unique_node(tree, args.outgroup)
        tree.set_outgroup(outgroup)
        method = f"outgroup {args.outgroup!r}"

    output_parser = args.parser if args.output_parser is None else args.output_parser
    save_tree(tree, args.output, output_parser, args.props)
    print(f"Rerooted with {method}; wrote {args.output}")


def command_prune(args: argparse.Namespace) -> None:
    tree = load_tree(args.input, args.parser)
    names = read_keep_names(args.keep, args.keep_file)
    validate_requested_names(tree, names)
    # Resolve leaves, not arbitrary nodes sharing a leaf's name.
    leaves_by_name = {leaf.name: leaf for leaf in tree.leaves()}
    tree.prune(
        [leaves_by_name[name] for name in names],
        preserve_branch_length=args.preserve_branch_length,
    )
    output_parser = args.parser if args.output_parser is None else args.output_parser
    save_tree(tree, args.output, output_parser, args.props)
    print(f"Retained {len(names)} leaves; wrote {args.output}")


def command_compare(args: argparse.Namespace) -> None:
    tree_a = load_tree(args.tree_a, args.parser_a)
    tree_b = load_tree(args.tree_b, args.parser_b)

    for label, tree in (("tree_a", tree_a), ("tree_b", tree_b)):
        names = list(tree.leaf_names())
        unnamed_count = sum(not name for name in names)
        if unnamed_count:
            raise UserInputError(f"{label} has {unnamed_count} unnamed leaves")
        counts = Counter(names)
        duplicates = sorted(
            name for name, count in counts.items() if name is not None and count > 1
        )
        if duplicates:
            raise UserInputError(f"{label} has duplicate leaf names: {duplicates}")

    if len(set(tree_a.leaf_names()) & set(tree_b.leaf_names())) < 2:
        raise UserInputError("RF comparison requires at least two shared leaves")

    (
        rf,
        max_rf,
        common,
        _edges_a,
        _edges_b,
        discarded_a,
        discarded_b,
    ) = tree_a.robinson_foulds(
        tree_b,
        unrooted_trees=args.unrooted,
        min_support_t1=args.min_support_a,
        min_support_t2=args.min_support_b,
    )

    result = {
        "tree_a": str(args.tree_a),
        "tree_b": str(args.tree_b),
        "unrooted": args.unrooted,
        "rf": rf,
        "max_rf": max_rf,
        # With no eligible splits there is no denominator, not perfect agreement.
        "normalized_rf": rf / max_rf if max_rf > 0 else None,
        "common_leaf_count": len(common),
        "common_leaves": sorted(common),
        "discarded_edge_count_a": len(discarded_a),
        "discarded_edge_count_b": len(discarded_b),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validated ETE 4 tree operations",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s (ETE {ete4.__version__})",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    stats = subparsers.add_parser("stats", help="report tree diagnostics")
    stats.add_argument("input", type=Path)
    stats.add_argument("--parser", type=parser_spec, default=0)
    stats.add_argument("--json", action="store_true")
    stats.set_defaults(handler=command_stats)

    ascii_parser = subparsers.add_parser("ascii", help="print a terminal tree")
    ascii_parser.add_argument("input", type=Path)
    ascii_parser.add_argument("--parser", type=parser_spec, default=0)
    ascii_parser.add_argument(
        "--props",
        type=comma_separated,
        default=["name"],
        help="comma-separated node properties to display (default: name)",
    )
    ascii_parser.add_argument("--compact", action="store_true")
    ascii_parser.add_argument("--no-internal", action="store_true")
    ascii_parser.set_defaults(handler=command_ascii)

    leaves = subparsers.add_parser("leaves", help="print leaf names")
    leaves.add_argument("input", type=Path)
    leaves.add_argument("--parser", type=parser_spec, default=0)
    leaves.set_defaults(handler=command_leaves)

    convert = subparsers.add_parser("convert", help="convert Newick parsers")
    convert.add_argument("input", type=Path)
    convert.add_argument("output", type=Path)
    convert.add_argument("--input-parser", type=parser_spec, default=0)
    convert.add_argument("--output-parser", type=parser_spec, default=1)
    convert.add_argument(
        "--props",
        type=comma_separated,
        default=[],
        help="comma-separated NHX properties to retain (default: none)",
    )
    convert.set_defaults(handler=command_convert)

    reroot = subparsers.add_parser("reroot", help="reroot by outgroup or midpoint")
    reroot.add_argument("input", type=Path)
    reroot.add_argument("output", type=Path)
    reroot.add_argument("--parser", type=parser_spec, default=0)
    reroot.add_argument("--output-parser", type=parser_spec)
    rooting = reroot.add_mutually_exclusive_group(required=True)
    rooting.add_argument("--outgroup", help="unique node name to use as outgroup")
    rooting.add_argument("--midpoint", action="store_true")
    reroot.add_argument(
        "--topological",
        action="store_true",
        help="use edge counts instead of branch lengths for midpoint rooting",
    )
    reroot.add_argument(
        "--props",
        type=comma_separated,
        default=[],
        help="comma-separated NHX properties to write (default: none)",
    )
    reroot.set_defaults(handler=command_reroot)

    prune = subparsers.add_parser("prune", help="retain selected leaves")
    prune.add_argument("input", type=Path)
    prune.add_argument("output", type=Path)
    prune.add_argument("--parser", type=parser_spec, default=0)
    prune.add_argument("--output-parser", type=parser_spec)
    selection = prune.add_mutually_exclusive_group(required=True)
    selection.add_argument("--keep", nargs="+", help="leaf names to retain")
    selection.add_argument(
        "--keep-file",
        type=Path,
        help="UTF-8 file with one leaf name per line",
    )
    prune.add_argument(
        "--preserve-branch-length",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    prune.add_argument(
        "--props",
        type=comma_separated,
        default=[],
        help="comma-separated NHX properties to write (default: none)",
    )
    prune.set_defaults(handler=command_prune)

    compare = subparsers.add_parser(
        "compare",
        help="calculate Robinson-Foulds distance",
    )
    compare.add_argument("tree_a", type=Path)
    compare.add_argument("tree_b", type=Path)
    compare.add_argument("--parser-a", type=parser_spec, default=0)
    compare.add_argument("--parser-b", type=parser_spec, default=0)
    compare.add_argument("--unrooted", action="store_true")
    compare.add_argument("--min-support-a", type=float, default=0.0)
    compare.add_argument("--min-support-b", type=float, default=0.0)
    compare.set_defaults(handler=command_compare)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        args.handler(args)
    except UserInputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # Preserve unexpected ETE failures for CLI users.
        print(f"unexpected ETE error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````
