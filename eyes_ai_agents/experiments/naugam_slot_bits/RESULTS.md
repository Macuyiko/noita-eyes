# Direct slot-value CNF is exact but Painless fails its first29-card gate

N855: UNKNOWN after a normal120s native run, no key/reserve prediction,
source1 and83-card/actual fitting UNRUN. This is a new verified direct Boolean
encoding of the same Naugam cipher, not a recovered mechanism or exclusion.

Inspected N668 (persistent symbolic slot arrays) and N826 (binary per-card
positions). This encoding instead retains7-bit card IDs in fixed83 slots
(5bits for29 cards), one-hot read heads and explicit conditional swap muxes.
Exactly one head is true. Each candidate swap's TWO outputs use its SAME
pre-swap pair; rotate slot references afterward. Root IDs are in range and
pairwise distinct, so all later states remain complete permutations without
explicit per-state AllDifferent. No PT equalities/language/key hints.

## Correctness before unknown fitting

All24 XOR/mux input/output truth assignments match their Boolean functions;
62 exactly-one assignments pass. Complete5280 initial-deck checks across
p5/p7 positives and an impossible adjacent-double negative agree with literal
physical replay using incremental tiny root assumptions. Feasible roots
also satisfy every clause and every stored full deck state. Native Painless
tiny runs return SAT/UNSAT/SAT as independently established.

The source84800029-card circuit has45762 variables and183222 clauses,
including all261 training cells/262 full states. Its separately evaluated
known physical root/head valuation satisfies EVERY clause and reproduces
all262 stored decks. It is not an unknown-key recovery. The read-only Docker
mount contains ONLY CNFs, no source keys, schemas or known valuations.

## Unknown recovery and actual parallel search

Same immutable exposed N848/N849 source848000, p29/D12/rightS2/K14,
common arbitrary root,261 training/87 reserved. The encoder and first-model
selection are frozen before the native call. No warm start, imported tiny
clauses, source selection, seed or options sweep. No returned model means
no root freeze/reserve comparison; stop before source1 under the plan.

Pinned N825 Painless image
sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06,
Kissat4.0.2,16workers/default diversification/HordeSat local sharing,
Docker16CPU/32GiB,120s native/180s external container guard. Binary SHA256
a2dc2176ea91ab1c24558081de6a80154bed75bcb1509743c4f845c62442175f.

All16workers launch at0.80s, sharer at0.81s. Each has positive conflicts,
propagations and decisions at termination. Native UNKNOWN, resolution time
120.183545s; overall120.788s including container teardown, exit0. No outer
guard, OOM or missing native status. Container inspected terminal and removed.

| Aggregate raw worker counters | Reported |
|---|---:|
| Conflicts | 23742401 |
| Propagations | 8333221581 |
| Restarts | 559858 |
| Decisions | 89636467 |

Native user/system CPU1907.185435/2.185109s over about120s, consistent with
roughly16 cores in use. Docker samples1592..1601%CPU; this is actual parallel
search, not just a configured worker count. Native peak RSS1162236KiB (about
1.11GiB); samples peak1.069GiB. Sharing reports received1284232/shared1010741/
filtered22168470 events, not that many independent discoveries or unique
proofs. No single-worker comparison or general parallel speedup claim.

Thus large MIP initialization was avoided, but combinatorial recovery still
failed. Smaller input size and millions of decisions are not distance-to-key
measures. Dense N849's successful29-card result remains unchanged. No full83
attempt follows from this failed gate.

## Independent audit and scope

Audit PASS: all5280 roots re-enumerated with a stationary-board/rotation-clock
decoder, known tiny/native SAT models checked against all clauses and decks,
all183222 source clauses and262 source states checked, immutable source
bytes/input/image/binary hashes, read-only CNF-only mount,16CPU/32GiB limits,
launched workers/sharing and terminal non-OOM container verified. Full unknown
model does not exist. No source supplied as a solver hint.

All1036 sole actual corpus cells loaded/hash checked, not fitted or replaced
by benchmark fixtures. Actual raw coordinates0-based/header-inclusive/half-open;
benchmark87-cell prefixes and29-cell reserves explicit. Existing source keys/data
were exposed; this is diagnostic reuse, not blind historical prediction or a
statistical null. No cipher, key, plaintext or language identification.

```text
uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/naugam_slot_bits/preflight.py
uv.exe run --no-project python -B experiments/naugam_slot_bits/run.py
uv.exe run --no-project python -B experiments/naugam_slot_bits/check.py
```

Exact CNF/schema/known valuation/source/code/log/container hashes are in
result.json/audit.json. Sole corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
