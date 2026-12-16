# S7 revisit using proved opening and nested-word constraints

N892 tests the original Naugam model at 83 cards, D=34, right S=7,
K=41: emit deck[h], swap h with h+D modulo83, rotate right7.
All nine panels reset to one arbitrary deck before their ordinary raw0
input. All1036 cells are fitted. No plaintext ties, crib, language,
nonce, fixed key hints or unknown read window are imposed.

| Case | Native result | Native seconds |
|---|---|---:|
| actual | UNKNOWN | 609.676020 |
| control | UNKNOWN | 609.441367 |

UNKNOWN means unresolved. Native UNSAT is scoped solver evidence without
an independently checked proof. A planted-control UNKNOWN is not successful
key recovery. SAT witnesses are checked against every clause and physically
replayed; compatibility alone would not identify the historical cipher.

The earlier N880 S7 actual/control UNKNOWN results remain preserved. This
is a justified encoding change, not an unchanged retry: byte-identical
N890/N891 opening and nested whole-head-word channels replace N880's
redundant root-matrix/origin channels. Every original physical variable,
operation, state and first3372038 clauses is unchanged, checked bytewise.
The full new formulas contain703531 variables and3375954 clauses.
The new constraints are model-conditional consequences, not assumed
plaintext alignments or independent ciphertext observations.

One new seeded control892000 uses the frozen first-common-unused-token
constructor, matching the actual54 opening cells and full panel lengths,
all83 symbols and no doubles. Remaining key labels are shuffled once and
tails drawn once; no resampling. Its full known certificate was checked
before native fitting. Independent stationary-token regeneration matches
the complete key, inputs and construction. This differs from N880's old
827000 control; timing is not an isolated encoding-speed comparison.

Both cases used pinned Painless with16 Kissat4 workers and Horde sharing,
12CPU/24GiB each,600s soft/660s outer, concurrently. Native tiny SAT/UNSAT/SAT
checks passed. Independent audit checks every old/new clause, source and
returned states, hashes, worker search counters, mounts, limits and terminal
conditions. Unchanged31440 tiny-root and512 abstract-head checks are reused
by hash. N890 full83 exact recovery is the previous capability foundation;
it does not guarantee recovery on this new control. No restart or budget
increase was used.

Current slice coverage: {'UNSATISFIABLE': 14, 'UNKNOWN': 1, 'UNRUN': 59};
59 parameter cases remain unrun. The old S7
attempt remains a separate historical record. This normalized K41 slice
does not cover all K37/nonextendable read sets or alternative reset models.
All data were exposed; no held-out prediction, p-value, recovered plaintext,
language, historical key or solution is claimed. Coordinates raw0-based,
header-inclusive, half-open.

Reproduce with run.py, then check.py, coverage.py and report.py in this
directory. Native runs must not be restarted over existing results.
