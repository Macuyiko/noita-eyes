# Joint early E1/W1 resynchronization remains unresolved

N833: **UNKNOWN** on the actual joint model. No actual key, resynchronization
witness, plaintext or exclusion was obtained. This is a new joint compatibility
test, not a longer retry of the full N825/N826 CNF.

The question closes a gap in N828's interpretation: separate entry-deck witnesses
for E1/W1 raw[25:29) and raw[33:37) do not establish that both can occur under one
entry deck, with the actual intervening ciphertext and a reachable common prefix.

Exact model: p83/D33/rightS8/K41, one arbitrary initial deck, raw first symbols
external. Fit E1/W1 raw[1:50), explicitly98 selected cells from the full1036-cell
sole corpus. Each divergent four-output region is required to act as pureR4
(right rotation32), allowing the decks to coalesce at raw29 and37. The shared
raw[1:25) prefix, raw[29:33) bridge and raw[37:50) tail are physically encoded.
These full-state reset assumptions are hypotheses, not observed ciphertext facts.
No language or other isomorphic plaintext-equality policies are imposed.

The physical-position CP-SAT model merges states only at those mandated resets.
Root positions for every used card are distinct. Unused cards may fill remaining
slots arbitrarily; all selected and unselected used-card swap/rotation updates
are exact. Four table constraints use the complete2241 four-head words whose
net permutation isR4. Thus merging does not just equate observed-card positions
while forgetting hidden-card changes: the table guarantees the full permutation.

| Case | Native result | Solve seconds | External seconds |
|---|---|---:|---:|
| Fresh833000 | SAT physical witness |36.824|40.853|
| Fresh833001 | SAT physical witness |47.174|48.621|
| Actual E1/W1 | UNKNOWN |121.036|122.442|

ORTools9.15.6755,16workers, no hints or parameter/seed retries. Controls have60s
native budgets, actual120s; subprocess guards90/150s. All terminate normally,
exit0, without the external guard. The actual native response wall time is
121.024s: its soft timeout overruns by about one second; no hard120s claim.
No explicit memory cap is claimed. All three
logs confirm actual search with16workers. The actual response reports307654
conflicts,1214560branches and59500406propagations; these response counters are
not claimed as an aggregate measure across every worker or distance to a key.

The two fresh controls preserve the hypothesized fork/reset/bridge architecture,
not every target ciphertext equality. Their known keys and solver-returned keys
independently replay all49 inputs per branch and all83-card reset states.
Passing establishes local compatibility-search capability, not recovery of the
original planted key, forecast accuracy or historical mechanism identification.

Preflight checks all2241 library words on the literal identity deck, and all
four-head words for tiny p5/p7 models. Independent audit reconstructs the complete
library by exhausting all68921 three-head prefixes and determining the unique
possible cancelling fourth edge. It independently regenerates both controls,
replays392 cells with inverse-position updates, checks all full-state reset
identities, input/key hashes, guards, logs and native statuses. PASS. The checker
does not independently reconstruct every CP-SAT assertion; the actual UNKNOWN
is not used as an exclusion.

The actual fit supplies no key, so the preregistered frozen-key test on unfitted
raw[50:end) cannot run. Those suffixes were neither fit nor silently dropped
from the corpus; this report addresses the explicit local hypothesis only.
All actual structure was previously exposed, and no blind prediction is claimed.
Coordinates are zero-based/header-inclusive/half-open; payload coordinates
are raw-1. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Exact source keys, generated inputs, code/input hashes, native logs and process
receipts are retained alongside result.json/audit.json.

This leaves general Naugam compatibility and the joint-resync hypothesis open.
Do not combine N828's separate witnesses into a global witness, or treat this
timeout as disproving them. A different identifying inference remains needed.

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_joint_resync/run.py
uv.exe run --no-project python -B experiments/naugam_joint_resync/check.py
```
