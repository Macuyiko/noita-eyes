# Next research lead — arbitrary fixed-output reserve permutation

**Model/encoding derivation, not a recovered mechanism.** N49's separately
frozen PROTOCOL.md authorizes finite equivalence/encoding/supplied-key validation
only. It authorizes no unknown-key fit or native solver call. A further frozen
protocol with verified budgets and recovery checks is required before searching.

## Why reassess a broader model

N47 excludes uniform reserve cycle types under its exact assumptions; N48
separately excludes reserve type1+81. Neither excludes arbitrary unequal reserve
partitions. Continuing one small cycle type at a time risks spending effort on
narrow negatives without a route to an actual key. The following equivalent
formulation would cover ALL reserve cycle partitions in one model and return
a concrete physical witness if satisfiable, rather than just an eight-row fit.

This does not establish that Noita uses the model, its alphabet or its language.
N31 is a DIFFERENT shared-keystream problem, not a historical general-deck test.
Its unenforced conflict budget is relevant only as a solver-engineering warning;
its INVALID_TEST result must not be reused as deck evidence or overwritten.

## Exact candidate model

One common unknown83card reset with top H. Each ordinary cell selects a nonzero
physical rank from one globally fixed set S of size<=26, swaps its card with
top, emits it, then applies ONEcommon permutation R fixing top0 and arbitrarily
permuting the82reserve positions. All panels reset to the same initial deck.
No header exception, extra update, per-panel key or supplied plaintext equality.

This includes all fixed reserve strides and arbitrary unequal reserve-cycle
types, but NOT a moving output position, selector0, multiple swaps, changing
bases or general unrelated operation permutations. The cap26 and this update
recipe remain hypotheses, not observed Noita facts.

## Absorb the initial reserve ordering into the unknown base

Fix H. Each other initial raw card labels one token b. Let q map these82tokens
bijectively to their initial physical reserve positions. Token ownership
transfers from selected card to old top on every swap. Thus the observed raw
prefix and H determine which token b is selected at time t, independent of q/R.
The token's physical position is R^t(q(b)), since swaps transfer ownership
without changing that token's slot and the base advances all reserve slots.

Define a permutation on TOKEN LABELS and an active initial-token set:

```text
F = q^-1 R q
A = q^-1(S).
```

Every observed token occurrence (b,t) then requires

```text
F^t(b) in A,    |A|<=26,    F a permutation of the82non-H tokens.
```

A is a set of labels of INITIAL positions, not a static ciphertext alphabet,
plaintext map or set of cards that can be emitted. Time includes every ordinary
raw cell and resets at0for each panel. Initial-top and body-adjacent repetitions
would require forbidden selector0 because R fixes top; retain their exact scope.

### Sufficiency, not merely a relaxation

Given H,F,A satisfying EVERY chosen observed token occurrence, choose a
canonical q by assigning the sorted non-H raw labels to physical ranks1..82.
Set the initial deck to `[H]+sorted(non-H labels)`, set
`R(q(b))=q(F(b))`, `R(0)=0`, and S=q(A).

Inductively, before each observed output, the raw card carrying token b occupies
R^t(q(b)). The constraint puts that nonzero position in S. Select that position,
emit the observed raw card, transfer its token to the old top and apply R. This
matches both physical and raw-derived ownership induction. Resetting per panel
repeats the same argument. Therefore any solution gives a full physical replay
of the CONSTRAINED cells, not just a necessary subset. Conversely any physical
key yields such F,A by the conjugation above.

The canonical q fixes a position-relabeling gauge; it does not recover an
author's historical numerical deck order. H,F,A would remain a compatibility
witness unless meaningful plaintext and independent distinguishing validation
support it. A prefix-compatible witness may still fail its frozen suffix.

## Compact Boolean membership recurrence

Let C[t,b] be the Boolean proposition F^t(b) in A. Then

```text
C[0,b] = (b in A)
C[t+1,b] = C[t,F(b)].
```

Each observed token occurrence adds only the positive unit C[t,b]. Because F
is bijective, every row of C has the same weight as row0; an at-most26condition
on row0 therefore suffices. Do not independently fit unrelated C rows.

A potential one-hot encoding uses P[b,j] for F(b)=j, exactly one true per row
AND column. For every t,b,j, enforce:

```text
not P[b,j] OR not C[t+1,b] OR C[t,j]
not P[b,j] OR     C[t+1,b] OR not C[t,j].
```

With t=0..90available in the already declared688cell prefix split, this would
have82^2permutation and91*82membership variables,14,186before auxiliaries.
Recurrence alone contributes2*90*82^2=1,210,320clauses, before permutation and
cardinality clauses. These are encoding-size calculations, NOT a solver result,
new corpus measurement, recovery claim or authorization to run74large fits.

## Required independent work before any substantial search

1. Audit the equivalence above independently: tiny complete physical keys,
   arbitrary mixed-cycle bases, all H hypotheses, exhaustive membership models,
   raw/token/gauge round trips and deliberately malformed matrices/witnesses.
2. Choose and FREEZE an actual search/proof method and hard budget. Establish
   that its runtime wrapper really enforces the chosen accounting on hard
   Boolean fixtures and reports actual work, including limit0/1/7edge cases.
   A requested native conflict cap alone is insufficient after N31's defect.
   UNKNOWN/timeout/budget noncompliance is not a cipher exclusion.
3. Require new domain-separated full-sized known-positive recovery/compatibility
   plants under the SAME method/budget before any Noita/control fit. State
   explicitly whether the gate is full physical compatibility, exact structural
   recovery, suffix prediction or character recovery. Never interchange them.
4. Freeze the exact data split and evaluation/selection rule; no target suffix
   choice, positive-source hint or post-evaluation key repair. All target data
   were previously exposed. Bind full canonical corpus/key/code/CNF/proof hashes.
5. Give unchanged N44context/count-preserving controls the SAMEwhole-H fitting/
   selection opportunity and budget. Overlapping observations are not independent
   replications. SAT needs a full independently reconstructed physical witness;
   UNSAT needs an independently checked proof for every H and exact encoding.
6. Even a full-corpus mechanical witness is not a solve: independently supported
   complete nine-panel meaning and distinguishing validation remain required.

The N49 validation protocol is separate from any future runtime/search test.
The active goal remains recovery of the actual mechanism/key, meaningful complete
plaintext and independent solution evidence, not production of negative models.
