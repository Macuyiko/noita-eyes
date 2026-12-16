# Fixed-parity 42/38-command triple rules: still unresolved

Two concrete restrictions of the nine-card moving-triple construction preserve
reversibility, perfect isomorphism and universal avoidance of neighboring equal
outputs. The even-only restriction has42 positional commands; the odd-only
restriction has38. Neither a historical rule nor a plaintext alphabet size is
identified by these counts.

The even-only necessary geometry test passes both planted recovery controls,
but all four actual cases remain UNKNOWN. Odd-only fails one recovery control,
so its actual cases are UNRUN. No actual chart, plaintext, key or new exclusion.

## Construction and distinguishing prediction

As N718: nine ordered cards,84 unordered triples carrying83 tiles and a blank.
Input selects three positions; stably extract those cards to the front, emit
the tile at their identity triple and swap it with the blank. Exclude selections
012/013/034/345 to avoid blank selection and immediate output return.

For selected positions i<j<k, stable-extraction sign is
`(-1)^(i+j+k-3)`. Exactly42 permitted selections are even and38 odd. Allow only
one set. The inverse still locates the emitted tile and uniquely recovers its
selected positions. Restrictions of N718 inherit its equal-input isomorphism
and no-double guarantees. All1764 even and1444 odd ordered command pairs check
no doubles directly; four1036-step physical streams independently roundtrip,
with all head signs checked. Input, initial-key and output hashes are retained.

If reset heads have the same parity, even-only keeps every head parity fixed;
odd-only flips it at every input. Hence relative action sign depends only on
the entry-position difference for odd-only. This supplies a test independent
of positional command-to-letter mapping:

| Hypothetical repeated input | Entry difference | Even-only action | Odd-only action |
|---|---:|---|---|
| H1 E2[40:71)~E2[75:106) |35|even|odd|
| H3 E4[69:102)~W4[72:105) |3|even|odd|
| H5 W1[29:57)~E2[34:62) |5|even|odd|
| Stutter E1[34:50)~W1[34:50) |0|even|even|

These hypotheses and the reset parity are not established ciphertext facts.
Different reset parities or tokenization/output-count changes leave this scope.
All1036 actual symbols, including first cells, are ordinary outputs here.

## Necessary joint-geometry formulation

Same arbitrary complete84-triple chart and initial-slot maps as N796. H2/E4-E5
is omitted. N796's five checked four-cycle exclusions leave three-cycle cases
0/2/4/7. Fix each of these stutter actions and add parity circuits for the
other three unknown card permutations. No N797lex constraints are used.

Each circuit computes all36 inversions of its nine-card permutation and XORs
them. Conditional inversion clauses are tied to the one-hot card images.
Unknown chart and other actions remain free. These are necessary constraints,
not full physical selector histories or an enforced42/38-command input decoder.
SAT would establish only geometry compatibility; UNSAT with a checked proof
would exclude that restricted model/branch.

## Frozen calibration and actual results

Four fresh arbitrary-chart geometric fixtures have map domains27/28/22/14,
stutter's ten fixed tokens and paths3/2/2, and true other-action signs for their
mode. Fixed stutter representatives are0/7. Supplied keys satisfy every clause,
but are not passed to unknown fits. These are geometric benchmarks, not physical
ciphertext sources or analysis corpus substitutions; no hardness match is claimed.

| Mode / source | Result | Native seconds | Conflicts |
|---|---|---:|---:|
| Even /798000|SAT geometry|0.049|1642|
| Even /798001|SAT geometry|9.702|144783|
| Odd /798100|UNKNOWN|20.259|224753|
| Odd /798101|SAT geometry|0.042|1553|

Each mode proceeds only when both its20-second recovery calls find valid
geometry. Even passes, odd fails. Four even actual cases receive one40-second
call each; all odd actual calls are UNRUN:

| Even actual case | Result | Native seconds | Conflicts |
|---|---|---:|---:|
|0|UNKNOWN|40.362|368620|
|2|UNKNOWN|40.135|370024|
|4|UNKNOWN|41.081|374381|
|7|UNKNOWN|40.366|368108|

Independent native processes, at most16workers, no hints/retries or input
changes. All native calls perform substantial search, with nonzero conflicts,
decisions and propagations; pure presolve time is not separately measured.
Soft budget overruns are retained. Producer and independent auditor exit0.
No UNSAT returned, so there are no new proof certificates or exclusions.

## Independent audit and limits

The audit reconstructs token histories by literal physical swaps, regenerates
every CNF independently, checks all known source assignments and found SAT
models/direct card images, and checks full parity circuits for every four-card
permutation under both required signs (48 cases). Its direct sign computation
uses cycle counts, separately from producer inversion counts. Physical known-key
forward/inverse/parity controls total4144 steps; all pass. Complete hashes are
in result.json/audit.json and exact native counts in per-case JSON records.

The restrictions are more specific than the unresolved80-command rule, but
the tests do not identify either. These UNKNOWNs are not evidence against
arbitrary charts or the model. No performance benefit, null probability,
language, character alphabet, plaintext or historical recipe is inferred.
Do not run an unchanged longer campaign after these frozen results.

All actual data were previously exposed; no blind holdout or output forecast.
Coordinates: zero-based, header-inclusive, half-open. Sole corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.

Audit: `uv.exe run --no-project python -B experiments/triple_fixed_parity/check.py`.
Producer run.py requires python-sat1.9.dev22; intentional reruns overwrite frozen
artifacts. There is no old-workspace executable dependency.
