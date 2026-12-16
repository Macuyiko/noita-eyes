# N663: native negative for all remaining Boolean parity-routing rules

**Scoped native INFEASIBLE; no independent target proof certificate yet.**
The joint model of all four canonical nonlinear routing gates returned
INFEASIBLE on the Eyes after2.501 total/2.132 native seconds,145,998 branches
and704 conflicts. It used16 workers, seed663, no hints, first-solution stopping
and a600-second nominal budget. Model size:36,442 variables/39,279 constraints.

Together with N662 this covers all sixteen Boolean destinations of source
bank and rank parity at the level of tested scopes. However, only the affine
half has independent certificates. This native result does not by itself
constitute an independently proved exclusion of the entire16-rule family.
No cipher key, plaintext, language or historical mechanism is established.

## Exact family and gauge

Input(b,r) emits the unique card at zero-based rank r in pile b and moves it
to the front of destination g(b,r mod2). A Boolean function of two bits has
four truth-table entries. The eight non-affine functions have either one or
three1 entries. Global bank-name exchange converts the latter to the former.
The joint canonical model therefore uses unknown bits u,v and:

```text
destination = 1 iff (source bank = u AND rank parity = v)
```

The four corners are AND/NOR/negated-input variants. Their bank-name mates
cover all eight non-affine functions, truth-table masks1,2,4,7,8,11,13,14
in order(bank0/even,bank0/odd,bank1/even,bank1/odd). Classification and every
bank-name transformation are checked exhaustively. These are equivalent
representations, not independent replications.

Initial card-to-pile membership is common across panels; initial orders may
vary independently. There is no alphabet cap, known pile length or language.
Valid realized ranks are required. Input and state determine the output, and
ciphertext plus a known state determines input(b,r). The known-input inverse
takes the destination front and restores source rank r. Operations are partial,
not total on all hypothetical pile lengths.

The canonicalization already chooses the rare output pile. Initial card0 is
therefore allowed in EITHER pile: additionally imposing N659's bank0 gauge
would wrongly discard possible states. No such extra gauge is present.

## Corpus and equality/reset assumptions

All1036 cells of data/corpus.json are emitted starting at raw0. The only
input-word hypotheses are offsets1 onward in E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). Raw coordinates are zero-based,
header-inclusive and half-open. These are hypotheses, not observed plaintext.
No extra stutter or Caboose ties, supplied key, numeric chart, crib or language.

The exact physical rank model uses resident-card recency counts for repeats
and the sufficient first-appearance order bounds from N659. Initial orders
are reverse-reconstructed, rather than guessed after replay. Routing is one
global fixed gate shared by all steps. Equal inputs impose equal source piles,
integer ranks and destinations. No alphabet-support restriction is used.

Other retained starts, different initial membership, different readouts,
non-parity routing and extra card movement remain outside this run. All
target data were already exposed and fitted. There is no untouched prediction.

## Fresh feasibility gate

Fresh663003 uses the AND gate(u,v)=(1,1), a random41/42 initial split, full
target lengths, the same copied words and fixed random ranks1..8. Source-only
bank flow constraints keep both piles at size>=17. Generation uses16 workers,
10 seconds, first feasible assignment and bank hints. No retries/resampling.

The UNKNOWN-GATE source fit gets no planted route, bank trajectory, input
alphabet or key hint. It returns OPTIMAL in0.457 total/0.366 native seconds,
40,304 branches and78 conflicts on10,199 variables/12,555 constraints.
Its first frozen witness has gate(1,1), physically replays all1036 symbols and
obeys every exact word tie. It uses17 input codes versus8 planted codes, so
this is feasibility, not original-input recovery by bijective renaming. Correct
two-bit gate alone is not mechanism identification. The first witness was not
selected using truth, prediction or language scores.

The source and target fits use the same registered600-second configuration.
Their timings are descriptive, not a controlled speed comparison. No alternate
gate, framing, cap or word policy was tried after target evaluation.

## Independent audit

Before target evaluation,33,312 exhaustive three-step traces cover3/4 cards,
all ordered two-pile splits and all four canonical gates. They check known-input
inversion, exact rank decoding and reverse first-appearance order reconstruction.
Six tiny feasibility cases (four positives/two mismatched-word negatives)
match full gate/partition/order enumeration. The negatives are correctness
oracles, not statistical nulls preserving the target's isomorphs.

The independent audit imports no producer. It enumerates6,557 candidate key/gate
tuples, including both orientations of initial card0. It repeats all33,312 traces
with a different assignment/order/input-choice enumeration and verifies the
complete nonlinear truth-table gauge classification. It independently regenerates
source decks/ranks, checks all1036 source outputs and all1036 fitted witness
outputs by card positions, verifies forward/inverse/ciphertext-to-input replay,
common partitions, support, valid source sizes, copied words, output isomorphs,
freeze/input/key hashes and admission. Forty tiny fitted cells also replay.

Audit PASS. It does not independently certify the large target INFEASIBLE
status, and no such claim follows from the positive controls.

## Next boundary

The remaining task for this finite family is a checkable contradiction for
the nonlinear gates. For example, rare-corner routing adds Boolean gate
conditions to the exact repeat-rank equations; those could support a smaller
logical certificate. N662's XOR-only recognizer does not encode these gates,
so it must not be silently applied as if it covered them. Automatic extension
to larger rank moduli or arbitrary tables is not justified by this result.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/nonlinear_rank_routing/run.py
uv.exe run --no-project python -B experiments/nonlinear_rank_routing/audit.py
```

Receipt SHA256:
f4a8e7b13d993f78538d6f5f055e61123ce3befbb01140676c64953c256512b8.
Independent audit SHA256:
38f3fe6943f95eb6ca7365e8ba1b94d894aa3d185baf5f28d9acdb2ed5586f37.
Exact corpus, source/input/gate/key, code/plan and native model hashes are in
the JSON artifacts.

Later follow-up: [N664](../pile_rank_relaxation/RESULTS.md) independently proves
a routing-free two-pile rank contradiction under the same raw0/shared-membership/
three-word assumptions. It therefore certifies this nonlinear scope through
a weaker necessary model. This original native record remains unchanged.
