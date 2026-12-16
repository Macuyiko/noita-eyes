# Wide-alphabet OMIT_PREV startup bound and solver calibration

The repeat-crossing bound also holds at widths 63 and 82 for all
30 tested recipes at strides 1 and 37. Across the 60 local tests,
neither H5 nor W1S can keep using different slots long enough to
reach the first repeat-compatible cut beyond one. This assumes
equal input ranks for the aligned passages, and the exact listed
ordinary step and trigger permutation. The local solver also passed
a physical 19-cell positive control.

The common-deck search requires matching rank words on the entirety
of H5 and W1S, one arbitrary initial deck before raw 1, and a trigger
on rank zero. It uses the complete W1 and E2 bodies, with exact
prefix verification and further tail domains. A completed width-82
negative can be carried to width 63 only for an identical trigger
permutation and stride.

## What changed in the recovery engine

The original search capped on both wide plants. At width 82 it tried
one viable private trigger fork. Propagating all 33 repeated W1S
trigger decisions before assigning the full deck still capped on
both plants. This stricter propagation passes the older width-37
dirty-start control. The audit checks 30,282 legal current/previous
slot pairs in example domains against the added read constraints.

The third search tries private trigger forks in ascending total
trigger count and caps each at 24,000 nodes. It can reach more
forks within the same global budget. Any abandoned fork preserves
an UNKNOWN result unless the solver finds a positive key. This
method also passed the same width-37 control.

| Method | Width 63 viable forks | Width 82 viable forks | Wide control result |
|---|---:|---:|---|
| Original | 44 | 1 | Both UNKNOWN at 50 s |
| Full repeat schedule | 63 | 1 | Both UNKNOWN at 70 s |
| Limit each private fork | 2,487 | 1,509 | Both UNKNOWN at 75 s |

The broader fork search shows that early fork starvation only explains
part of the recovery problem. The 30 full target solves at widths 63
and 82 stayed unrun because neither control recovered a key. The
completed local bounds do not exclude any of the 30 wide rules.

The wide plants use the same frozen input through all three
solver variants. The controls use an arbitrary shuffled deck at
stride 37, the exact rank ties and the full panel lengths. Each
uses ranks within two of its width limit. The corpus was exposed
before all runs. Coordinates are zero-based and header-inclusive.

## Two remaining width-37 rules excluded

The completed schedule propagation gives stronger results on the
three unresolved N1216 rules at width 37, using the same exact
rank ties and the certified one-cell startup allowance.

| Previously capped rule | New verdict | Native time |
|---|---|---:|
| Milk-a plus rotation, stride 2 | NO | 21.56 s |
| Three-pile plus rotation, stride 2 | NO | 21.22 s |
| Tail reversal, stride 1 | UNKNOWN | 100.00 s |

The accumulated N1216 catalogue has 1,309 exclusions and one
unresolved case. The remaining tail-reversal cap is preserved.
Every exclusion is conditional on the listed exact update rule,
one common raw-1 deck, rank-zero trigger and full H5/W1S rank ties.
The wider recipes remain open. No known historical key or plaintext
was recovered.
