# N22 — Wadsworth short-return bound before wheel-key recovery

## Source and exact model

The cached Analytical Overview, Misc/Isomorphisms in select ciphers section,
describes a Wadsworth device with unequal plain/cipher alphabets advancing
together. This is an independent classical mechanism lead, NOT authenticated
Noita construction. It is not N21's evaluated fixed +1 clock with a fitted
map, and supplies no license to repair N21's outputs/plant failure.

Freeze this family: one fixed83-position cipher wheel with83distinct raw labels
in ANY unknown order; a plaintext wheel of Lpositions,1<=L<=41,in ANY order.
Advance both wheels forward by the same amount to the next target plaintext
position, at most ONE plaintext revolution per emission. Zero advance or a
full L-step turn on a matching current character may be allowed. No extra
turns, wheel rewiring, changed output map, reversing, variable cipher-wheel
size or hidden emissions. Initial wheel phases may be arbitrary per panel.
Repeated labels/blank positions on the plain wheel cannot increase this bound.

For distinct consecutive observed raw labels, movement is necessarily positive
and <=L<83. A return x->y->x with x!=y requires the two positive movements to
sum to83 (less than166), impossible when2L<=82. This holds for EVERY unknown
cipher order/initial phase, without fitting or any plaintext-alignment claim.
An observed return therefore forces L>=ceil(83/2)=42 IF this family is used.
This does not exclude Wadsworth devices with larger/spacer-filled plain wheels,
extra turns, changed output mappings or general clock/cipher families.

## Falsifier, coordinates and evaluation

Load ALL1036symbols from data/corpus.json, sole analysis corpus, unchanged.
Coordinates zero-based, header-inclusive, half-open. No header removed.
No key/letter/source-language fitting or reinterpretation of isomorphs.

Training is the first floor(2*n/3)positions per panel. Select the first return
triple x,y,x fully contained in training, ordered by canonical panel then start.
If present, it is a complete three-coordinate exclusion certificate for the
whole named family; no suffix key/prediction is claimed. If absent, report
UNKNOWN_TRAINING, not compatibility. Count all full-panel return triples only
as a separately labeled diagnostic. Additionally list reciprocal directed
bigram pairs and exact occurrence coordinates, including across panels: with
one fixed cipher order, these give the same obstruction. Never compare pairs
across a panel join. Primary result remains the training triple test.

The general no-double fact and published short-lag observations were already
exposed; this is a retrospective mechanism falsifier, not discovery significance.
Do not change Lbound, window, origin or model after evaluation to call success.

## Capability, controls, budget and verification

No substantial search of real keys: one exact pass over the corpus. Before
target evaluation, exhaustively check all120cipher orders on a5-position wheel
for every directed two-edge return and bounds L1..4; existence must match2L>=5.
64additional random directed-graph tiny cases compare this one-sided return
falsifier with all120orders. An exclusion must have no feasible order; UNKNOWN
is allowed even for other infeasible graphs, never called compatibility.

16full1036-cell random-plaintext mechanical plants, four each L26,27,29,30,
with fresh arbitrary83-wheel keys must replay exactly and have NO reciprocals
or two-step returns. This checks mechanism/soundness, NOT language/key recovery.
16positive boundary controls L42 use first plaintext targets[1,0,0], strict
forward advances1,41,42; their first three emitted cells MUST form x,y,x.
They demonstrate why the precise41limit matters and why a larger-wheel family
is not excluded. They are not alternate Noita models selected after evaluation.

16global raw-label permutation controls preserve all original equality/copy/
motif patterns, lengths, histogram shapes, coverage and no doubles; all return
and training-certificate coordinates must remain identical. These are theorem
invariance checks, NOT informative null ranks/p-values. Same zero fitting budget.

Seed2026102721. No retries or enlarged budgets if a check fails. Independent
checker imports no runner or old code: physically rotate both wheels rather
than use index-difference arithmetic, regenerate all plants/controls, exhaust
tiny orders, and check every certificate directly against canonical cells.
Include proof in RESULTS.md, exact corpus/protocol/code/source/key hashes,
key=null for target (no key fitted), ledger entry and python -B verify.py.
Scope is an exact conditional mechanism exclusion if a witness exists, not
plaintext recovery, an overall goal blocker or a puzzle solution.

## Implementation preflight note, before target evaluation

The first implementation added an unplanned assertion that each synthetic walk
must VISIT all83labels. One fixed1036-cell walk fails it. Neither the model nor
the preregistered soundness checks require visiting every wheel position; the
cipher wheel still contains83distinct labels. Correct only this extra test:
report observed/missing labels and check range/full1036length instead. Keep
ALL keys,seeds,phases,targets,walks and required return/replay checks unchanged.
No resampling, new fit, changed model/bound or target-data evaluation preceded
this correction. The baseline analysis corpus remains the complete1036cells.
