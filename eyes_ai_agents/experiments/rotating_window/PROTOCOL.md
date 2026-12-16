# N27 — arbitrary-order rotating wheel with a contiguous plaintext window

## Source and model, frozen before target constraints

A bounded3-query public-decoder lookup inspected four source files/documents;
no full-corpus decoder or authenticated authoring code was obtained. The
Azertinv/noita_eyes_cipher community proposal supplies a distinct exact model:
`multi_ring` rotates an arbitrary83label field right by step*position, takes
its first Lentries, and uses a plaintext index to select one entry. Pin commit
359a5162d76bbc51f8fc5cc30e777eb16a829091; cache cipher.py/scheduler.py/README.md
as inert text with hashes. NEVER import or execute downloaded code. This is a
community construction hypothesis, not a Noita solution/developer attribution.

Test the following bounded FAMILY, not only the source's seed42/step40example:

    q(raw_i) + step*i mod83 = plaintext_index_i in[0:L)

q is ANY permutation of0..82. Each panel resets position i=0; every first
symbol is included as ordinary plaintext. step ranges exhaustively0..82.
Common initial phase is absorbed into q. L<=41; it suffices to test L=41,
since every smaller allowed window is a subset. Any assignment of characters
to these Lpositions is allowed, including repeated characters. No arbitrary
noncontiguous plaintext support, panel-specific phase/order, nonlinear clock,
omission, header exception or alignment/crib is allowed.

This is not N21retuning: N21used numeric order/step1and an arbitrary83entry
homophonic map, whereas N27permits arbitrary q/all83steps but demands a
contiguous active plaintext window of at most41positions. Neither result
replaces the other. It is also not N22Wadsworth: that clock advances according
to plaintext; this schedule advances by a fixed step per character.

## Exact constraint, falsifier and split

Sole analysis input data/corpus.json; all1036canonical symbols loaded unchanged.
Coordinates zero-based, header-inclusive, half-open. Constrain ONLY the first
floor(2*n/3)cells per panel (688total); freeze any selected q before scoring
348suffix cells. Target values were previously exposed, so retrospective.

For each raw label c and step s, intersect these allowed q(c)sets across its
training occurrences at positions i:

    D_c = intersection_i { (p-s*i)mod83 : p=0..40 }

AllDifferent q becomes a bipartite perfect-matching problem between83labels
and83wheel positions. Empty D_c is an immediate exclusion certificate. If
none is empty, deterministic augmenting-path maximum matching either returns
a compatible full q or a Hall set S with |union(D_c,c in S)|<|S|. No timeout/
heuristic UNSAT: an implementation exception is incomplete, not an exclusion.
Verify every actual certificate with an independent literal rotating-wheel
domain construction. A matching witnesses compatibility, never historical key
recovery. If any step survives, report q and frozen suffix active-window counts,
not plaintext or a broader family rejection; do NOT add a translation search.

## Gates, controls and fixed budget

Before target tests:
- 64deterministic tiny n5cases: exhaustive all120qpermutations must agree with
  matching existence/nonexistence and every Hall/empty certificate. Cases
  include known witnesses and arbitrary impossible streams.
- 32small rich-coverage plants: n7/L3or n11/L4, random q/nonzero step; Lpanels
  with2*nconstant-prefix positions followed by nrandom suffix positions.
  Known-step training domains must uniquely recover ALLqentries; freeze q
  before predicting every suffix index exactly. No target inference from these
  designed high-information plants.
- 16full1036cell plants with random83wheel orders: eight L26/step40and eight
  L41/step41. Both choices guarantee no raw doubles. Fit known step at its true
  cap, verify known qin domains and a returned witness, and record (without
  using for selection) frozen suffix-window coverage. Full qrecovery is NOT
  asserted; a domain exclusion test does not identify unique keys generally.

16global raw-label permutations preserve every copy/equality/isomorph, length,
histogram shape and no doubles. This family is EXACTLY invariant to global
renaming when qis free; run the same83steps/perfect-matching budget on controls
and label agreement an invariance/mechanics check, NOT statistical significance.
No posthoc stronger/null replacement or claim of an enriched target signal.

Base seed2026102726; tiny RNGbase; rich plants base+100+i; fullplants base+200+i;
control permutations base+400+i. Fixed budget:83steps x17datasets=1411target/
control checks, plus64tiny/32rich/16fullgates. No changed cap/phase, source text,
language model, repeated window assumption, optional step subset or extra run.
The test needs no language resource or optimizer. Record all code/source/corpus/
planted/returned-key hashes, exact coordinates, certificates and gate outcomes.

Independent checker imports no runner or matcher: literal wheel rotation for
domains/forward replay, exhaustive tiny oracle, direct certificate/witness
verification, rich-plant qand frozen predictions, full-plant compatibility,
source hashes, raw-control regeneration and all results. Preserve original
reports. Append concise ledger entry and run python -B verify.py.

An exact exclusion must name ONLY the bounded contiguous-window family. No
meaningful complete plaintext or authenticated historical mechanism follows
from a survived step, certificate, source analogy or green checks. The full
nine-panel solution/meaning/independent prediction objective remains active.
