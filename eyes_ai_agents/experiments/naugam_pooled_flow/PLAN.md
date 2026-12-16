# Exact future-live card flow with an anonymous occupancy pool

Consulted N835: it already drops future-dead POSITION variables. This is
not a new discovery of liveness. New work adapts it to N846/N849's binary
occupancy/partner-flow model while preserving slot capacities explicitly.

At each shared ciphertext-prefix node, track the distinct labels appearing
on some later outgoing path. At root track all p labels to encode a complete
key. Add an anonymous pool row for every other card: binary occupancy per
slot, row sum p-number_live; each live card row sum1; every slot column sum1.
All variables binary. At output c, c is live at the parent and its position
selects the head, restricted to0..K-1. On that edge passive partner groups
are surviving non-c labels at the child, plus ONE anonymous group containing
the parent's pool and all dropped parent labels other than c. Group flows
sum to the one selected head and are bounded by their parent occupancy at
head+D. Transport each surviving label exactly by swap/right rotation;
child pool is the complementary occupancy. No label is dropped before its
last possible read on that subtree. No observed output is omitted.

Correctness: any physical execution gives these grouped occupancies/flows.
Conversely an integral root fixes the full deck. At an edge its c fixes
one head; exactly one partner group occupies head+D, so all surviving-card
updates are physical. Child pool is their complement. Induct along the
tree, keeping the full physical deck conceptually even when identities are
no longer represented. Thus root-key feasibility is unchanged, including
at forks with edge-specific dropped labels. This needs executable checks,
not merely a smaller variable count. LP relaxation strength may change.

Gate1 before substantial fitting: exhaustive full root permutations on
two p5 cases (one positive/one universally forbidden adjacent double) and
one p7 positive. For each fixed root solve the continuous grouped-flow LP;
root determinism implies it must agree with literal integer-array replay.
5280 root checks total; time budget180s external,2s native each, stop on
disagreement or nonterminal status. Independently check every returned
flow vector, and row/column liveness using explicit future suffix unions.
Small LP calls may use default threads; not a substantive parallel search.

Gate2 if all tiny checks pass: reuse both exposed N848/N84929-card sources
unchanged, p29/D12/rightS2/K14,261 training/87 reserve each. One zero-objective
all-binary grouped MIP each, same HiGHS1.8.0/SciPy1.16.3, threads16 and
parallel=True,120s native/180s process guard. Stop after first failed exact
key/87-reserve recovery. No hints, warm starts, source selection, objectives,
resampling or retries. The historical dense failures/successes stay frozen.

Before unknown fitting check full known source grouped flows independently,
never supply them to the worker. Fix N850's launcher monitoring: probe a
direct base-interpreter launch with the same SciPy environment, verify
Popen PID equals actual interpreter PID, then monitor THAT handle from
start (32GiB RSS/40GiB private/<8GiB available guards). If probe fails,
correct monitoring before search; do not silently monitor uv's stub.

First returned root frozen before physical training replay, exact source-key
comparison and87 reserved predictions under original source heads. Both
must pass before a separately frozen full83-card attempt. Independent audit
all tiny roots, all known/returned grouped flow equations, exact frozen
source/split/model/request hashes, integrality, process identity, native
phase/status and reserve replay. UNKNOWN not exclusion. No83-card or actual
fit in this plan. All1036 sole actual corpus cells loaded and hash checked;
benchmarks never replace it. Actual/source data already exposed; raw coords
zero-based/header-inclusive/half-open; source train/reserve explicitly above.
