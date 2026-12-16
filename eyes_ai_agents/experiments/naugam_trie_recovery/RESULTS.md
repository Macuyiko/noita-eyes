# N665: folded model implemented; low-coverage calibration aborted

**No target fit, key recovery or exclusion.** The large source solve was
deliberately interrupted before any native status/key was returned because
the source fixture did not test the intended83-label/41-head recovery problem.
It is ABORTED_INVALID_CALIBRATION, not UNKNOWN or INFEASIBLE. The confirmed
worker37156 was stopped; the exec session then exited1. No target/control
result file exists. Source and code remain frozen with an abort receipt.

The new exact model folds identical ciphertext prefixes into common physical
states, couples all partner swaps and adds live-card AllDifferent occupancy
constraints. It differs from N501's separate native histories and N503's
tree-based heuristic. Fixed parameters remain83 cards,D33,S8,K41; raw0 external,
common arbitrary initial key, three primary trimmed head-word hypotheses.
The fixed41-slot no-double window was already known and is not new evidence.

Training uses667 retained cells in E1,W1,E2,E4,W4,E5; reserve360 cells in
W2,E3,W3. All1036 target cells were loaded; retained t means raw t+1.
Everything in the target was historically exposed. No reserve prediction
was reached and no corpus data were substituted.

The source generator drew random head values as solver HINTS, with only
word/prefix consistency and sibling-distinctness enforced. It did not fix
the random head draws. The returned assignment used14 heads overall,11 in
training, and only40 eye labels overall/38 in training. Unconstrained head
values were left to the solver. This is a physically valid but poorly matched
recovery fixture, not an83-symbol identifying control. No low coverage was
silently repaired or counted as a failed cipher recovery.

The interrupted native model had27,755 variables,53,867 constraints,577 distinct
training tree edges and13,501 live-card states. It was configured for16 workers,
seed665,600 nominal seconds, first solution and no hints. No final timing,
branch count or solver verdict is invented after interruption.

Independent audit PASS:12 tiny complete-key oracle cases,15,955 enumerated
candidate keys and112 returned tiny cells; all1027 source outputs/heads and
copied words/prefix-tree topology replay physically. A separate explicit
transition-relation arc-consistency algorithm recomputes the training domains:
13,501 states,1,069,829 remaining slots, all literal known-source positions
retained. Producer's initial domain profile83:36,74:1,41:1 is confirmed.
This validates mechanics/domain safety on controls, not recovery capability.

A corrected experiment must assign random head values directly, subject to
the sparse sibling-coloring constraints, rather than rely on unconstrained
integer hints. It needs a separately fixed source/plan, appropriate coverage
and the same frozen training-only predictive gate. This original abort remains
recorded; it cannot be retrospectively called successful or a cipher exclusion.

Recheck preserved records:

```text
uv.exe run --no-project python -B experiments/naugam_trie_recovery/audit.py
```

Abort receipt SHA256:
a0db6074e4a244180fa65a3d85c5fc572f2d9ad89a51cc52deaac915af11f73d.
Independent audit SHA256:
ac7bbd42f081756a37e5954029a1726ca0c7fe2152f82a10a89a053822916db4.
Exact corpus, source/input/key, plan and code hashes are preserved in artifacts.
