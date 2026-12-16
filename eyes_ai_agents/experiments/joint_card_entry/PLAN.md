# N706: infer cyclic cards with physical entry constraints

Frozen 2026-11-13 before evaluation. N705 invalidates the N704 partition under
the proposed rotate-selected-card/swap-pivot recipe and four identical-selector
word hypotheses. Refit prospectively with its missing necessary condition.
Free chart: all83 symbols,27 triples and2 individually fixed auxiliary symbols;
four relative C3-wreath actions, unknown auxiliary identities, full body pivot
taboo including across auxiliaries. Read-before-update, selected card rotates
+1 then swaps with unread pivot; auxiliary inputs leave state unchanged.
This is still a relaxation of complete reversible recipe histories.

For each frozen window pair enumerate possible preceding normal outputs.
Guard each candidate by normal endpoints and auxiliary-only intervening gaps.
Require its card class pair to follow that word's quotient permutation. Do NOT
add predecessor face pairs to raw face maps. Multiple candidates are mutually
exclusive for any fixed auxiliary pair. Backward scans stop when a gap contains
more than two distinct labels. Keep the N704 exact C3 orientation checker and
valid odd-cycle complete-triplet-pattern cuts, initially no cuts/no hints.

Falsifier: native INFEASIBLE excludes this necessary model under the four
hypotheses, without independent UNSAT certificate. UNKNOWN excludes nothing.
A compatible partition must pass independent complete-prefix entry transport
and exact C3 checks; it does not establish equal decoded input histories.

Controls: retain12 tiny exhaustive partition/orientation oracle cases (3360
partitions), test new guard activation against direct last-normal lookup on
all pairs of length3 prefixes over4 labels and all28 auxiliary pairs on8 labels.
Two fresh full1036-shape recipe positives with shared selector groups, seeds
706000/706001, known truth withheld from fitter. Both must pass before actual
run. Independently replay their full histories and all word/input ties. True
partitions must satisfy every new guard and survive every parity-pattern cut.
Prior N705 actual partition is a fixed negative sanity check, not a new control
ensemble or evidence that the whole family fails. Existing tiny negative
fixtures preserve their frozen ciphertext dependencies and receive same solver.

Budget: 180 seconds total per full phase, max64 fresh native calls,16 workers,
seed706, log progress and search start/branches/conflicts. Tiny phases10 seconds,
1worker for exact encoding checks. No disabling presolve or post-hoc restarts.
Same settings and selection budget for actual and full positives. Record actual
presolve/search diagnostics. Complete code/input/output hashes and ledger.

All1036 actual symbols solely data/corpus.json, previously exposed. Raw positions
zero-based/header-inclusive/half-open, body[1:L). Four hypothetical windows:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
No blind split, plaintext, language, key recovery or historical identification.
