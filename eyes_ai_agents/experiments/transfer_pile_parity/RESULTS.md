# N656: an eight-equation obstruction to two-pile transfer

**Conditional exclusion, not a decryption.** A card selected by pile and rank,
emitted, then transferred to the other pile cannot satisfy all three primary
trimmed repeated-word hypotheses with shared initial card-to-pile membership.
This holds without a plaintext-alphabet bound, rank bound, known pile lengths,
known within-pile orders or language. Orders may vary between panels.

This is a different rule from N629's independent move-to-front lists: cards
now leave their piles. The concrete rule inserts the selected card at the
front of the other pile. Given input(b,r), reverse it by removing the front
card of pile1-b and restoring it at rank r of pile b. Ranks must exist; these
are partial reversible operations, not total fixed-state permutations for
every possible pile length. The controls verify isomorphic output patterns
for their common input words. No historical construction is identified.

## The invariant and exact certificate

Each emitted card switches piles; no other card does. If x[c] is card c's
initial pile, its pile before output t is x[c] XOR the parity of its earlier
retained appearances. Equal inputs select the same source pile. Thus observed
aligned cards impose an XOR equation on their initial memberships.

Use only offsets1 onward in E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). These are assumed equal input
words, not ciphertext facts. All coordinates are raw zero-based,
header-inclusive, half-open; individual table positions are raw indices.

| Aligned outputs | Cards | Required initial-pile XOR |
|---|---|---:|
| E4[70], E5[71] |4,60|1|
| E2[63], E2[98] |60,54|1|
| E2[67], E2[102] |54,64|1|
| E2[47], E2[82] |64,57|0|
| E4[69], W4[72] |57,5|0|
| E4[71], E5[72] |56,5|1|
| E2[40], E2[75] |56,37|0|
| E4[70], W4[73] |4,37|1|

The cycle4→60→54→64→57→5→56→37→4 requires five pile changes.
Adding its equations cancels every x[c] and gives0=1. This is an explicit
finite contradiction; there is no native search, timeout or missing key.

The same cycle excludes the shared-membership model when retained output
starts at raw0, raw1 or raw2. These are related coordinate/reset cases, not
independent replications. In all three framings, every individual hypothesis
and every pair passes this necessary parity test. Only all three together
contradict it. Consistency of the subsets supplies no full key.

## Limits and deductions from the certificate

The contradiction depends only on three structural properties: initial
membership is shared, input determines source pile, and exactly the emitted
card changes piles at each output. Changing insertion depth, within-pile
reordering or alphabet size cannot affect it. These are deductions from the
same invariant, not additional fitted mechanisms.

An audit-only algebraic check shows that a per-panel global interchange of
pile names or an alternating source-pile clock cannot remove this certificate:
the associated panel-phase and time-parity terms each cancel around its cycle.
This is not a separate prospective discovery or key search.

Allowing independent initial membership for each panel makes the parity
relaxation consistent in all three framings. This is neither a physical
two-pile key witness nor evidence that independent resets were used. Other
escapes include unobserved transfers of additional cards, state-dependent
source-pile choice, a different readout, or dropping at least one repeated-word
interpretation. The result does not choose among these possibilities.

## Controls, generation correction and independent audit

The original random source generator failed before target evaluation at
seed656006/start0/E2/raw83 because a selected rank no longer existed. The
original code, original plan and abort record are preserved. No failed source
was replaced and no target conclusion was obtained from that aborted batch.

The prospective GENERATION_CORRECTION.md adds explicit source-validity
constraints before target evaluation. For each fixed seed and framing,
random ranks1..8 are preserved and bank choices satisfy a prefix balance
bound24. This guarantees both initial41/42-card piles keep at least17 cards.
The generator uses16 workers,10 seconds, first feasible assignment and the
original bank draws as hints. These are generation constraints, not source
key-recovery hints or conditioning on a parity-test result. All24 generation
solves and physical controls pass; no retries or target-informed selection.

Independent audit imports no producer and uses:

- Exhaustive card-identity words over every ordered two-pile split on3/4 cards:
  8,328 three-step traces, checking reversibility, membership parity and the
  repeated-card rank formula; producer instead branches on bank/rank inputs.
- Literal card-position replay of24 full-length controls:24,648 retained cells,
  all word ties, no adjacent doubles, balance bounds, exact keys/inputs/outputs
  and true membership equations checked. No unknown-key recovery claim.
- Direct slice occurrence counts rather than the producer's running parity.
- Binary Gaussian elimination rather than the producer's signed-forest test.
- All21 target cases, all three explicit XOR contradictions and18 consistent
  relaxation witnesses checked. Independent panel membership is also checked.

All target data were already exposed. No statistical significance, untouched
holdout, meaningful plaintext or general XGAK exclusion is claimed. The main
result is a cheap exact filter on one concrete family under stated hypotheses.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/transfer_pile_parity/run.py
uv.exe run --no-project python -B experiments/transfer_pile_parity/audit.py
```

Receipt SHA256:
78fc27e2871b390cc453256a246dc07cead603e70e102739687290ef6818eeb6.
Audit SHA256:
00e84a45531a313e8db17259f35b97e8bdf4911a562a7f0125f10885ca21ed12.
Exact corpus, key, source, input, plan, generation-correction and code hashes
are in result.json and the preserved abort record.
