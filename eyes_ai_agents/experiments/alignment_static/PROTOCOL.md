# N19 — exact consequences of three repeated-plaintext hypotheses

## Question and model

Noita remains unsolved. N06/N18 found no meaningful direct static homophonic
decode; that does not exclude their models. C02 warns that homophones inferred
from dependent alignments were previously promoted without valid evidence.
Here audit a narrower, exact consequence, without language fitting or cribs.

Model: a single static character map F from raw ciphertext labels 0..82 to
an otherwise arbitrary plaintext alphabet. Three optional hypotheses assert
that aligned cells have equal plaintext, NOT that this is a ciphertext fact:

1. E2[39:71] = E2[74:106] in plaintext.
2. E4[57:90] = E5[58:91] in plaintext.
3. E4[68:102] = W4[71:105] in plaintext.

These are exactly N01's three previously exposed window relations. Do not add
the extra seam or reinterpret disrupted motifs after seeing the result. Raw
equality patterns are observations; equal plaintext in these windows is not.
F may map multiple symbols to the same character. No injectivity, bijective
letter assignment, language, meaningfulness, key recovery or historical cipher
is assumed. All 1036 symbols of data/corpus.json are loaded unchanged.

Each asserted aligned pair (a,b) forces F(a)=F(b). Therefore connected
components of the undirected label graph are the finest possible distinguishable
plaintext classes. Every valid map is exactly a function of these components;
the number of components bounds the number of distinct plaintext characters.
Forced equality of two cells means their labels share a component. Distinct
components MAY still decode alike; there is no inferred inequality.

## Frozen computation and falsifier

Enumerate all 8 subsets of these 3 hypotheses, no fitted parameters/search.
For every subset report components including isolated labels, class sizes,
canonical full-panel class streams, per-panel number of forced adjacent equal
pairs, and exact component-assignment bounds. Freeze subset7 as the joint
hypothesis; other subsets are diagnostics, not post-evaluation replacements.
For every nontrivial component retain a source-coordinate spanning tree.
Any incorrect graph component, forced pair, or coordinate-derived edge
falsifies the implementation. No numerical threshold will be chosen later to
call text impossible. A small alphabet/run structure is a conditional constraint,
not by itself an exclusion of all languages, codes, static maps or alignments.

Training/evaluation: edges whose two positions are each within their panel's
first floor(2*n/3) cells form TRAIN. All other edges are frozen EVALUATION.
Compute training closure before reading evaluation edges into that closure;
report evaluation label pairs already forced equal versus new merges. This is
a prospective-closure check on retrospective exposed ciphertext, NOT a blind
plaintext prediction. Full closure is a separately labeled exact deduction.
No suffix is fitted to a language model and no character assignment is chosen.
Coordinates everywhere zero-based, header-inclusive, half-open.

## Budget, capability, controls and independent verification

One exact pass per subset and split, over 83 vertices and at most99coordinate
pairs. No time-limited heuristic, language/model sweep or key selection.
Before target computation:

- 64 small random graph cases, alphabet size4: exhaustive enumeration of all
  binary character maps checks that valid assignments are exactly functions of
  the computed components, including counts 2^component_count.
- 16 dense planted homophone partitions on all83labels: chain edges within each
  group must recover the exact partition. A cross-group negative edge must
  merge precisely those two groups and contradict the frozen planted assignment.
- 16 global random label-renaming controls must preserve class sizes, complete
  forced-equality patterns, evaluation closure counts and all adjacent-pair
  counts. They are mathematical invariance controls, NOT a significance null.
- Known-context-preserving controls are also uninformative if they fix all
  these relation cells. Do NOT compare this invariant quantity as evidence of
  a distinctive signal, or destroy the relations just to obtain a lower rank.

Independent checker imports no runner: build exact transitive closure with
bitsets, reconstruct every edge from canonical source coordinates, compare
all subset/split partitions and class streams, verify every spanning-tree
certificate, frozen evaluation counts and invariant controls. It will not
identify any class ID as a letter. Record exact corpus/protocol/code/key hashes
(key is null: no key fitted), append ledger entry, run python -B verify.py.
Only the conditional deductions are claimed; the full solving goal is unchanged.
