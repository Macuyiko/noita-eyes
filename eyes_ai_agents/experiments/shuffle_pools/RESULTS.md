# N120: shuffled-round pool enumeration remains UNKNOWN

All four declared actual scopes reached the frozen200000DFS-node limit before
enumeration completed. No upper bounds on pool sizes, dual bound, compatible
partition, plaintext letters or cipher exclusion were produced.

| Scope | Nodes visited | Individually valid candidate pools | Result |
|---|---:|---:|---|
| h0prefix,688cells | 200000 | 70397 | UNKNOWN_INCOMPLETE |
| h0full,1036cells | 200000 | 81767 | UNKNOWN_INCOMPLETE |
| h1prefix,679cells | 200000 | 70398 | UNKNOWN_INCOMPLETE |
| h1full,1027cells | 200000 | 79866 | UNKNOWN_INCOMPLETE |

Individual valid subsets do not establish a partition of the alphabet into
<=30pools. The reported partial pool maxima cannot be used as upper bounds; all
maxima/dual/integer-lower-bound fields are explicitly null. The64associated raw
renaming-control scopes were UNRUN by the frozen actual-completion gate. They
would be model-equivalent invariance checks, not identifying negative controls.

The broader model permits any fixed disjoint plaintext pools, including singletons,
with arbitrary order in every without-replacement round and arbitrary partial
initial rounds in each panel. Its projected-pool block condition is hereditary.
N119's fixed-cycle exclusion does not cover this model and is unchanged. N120
does not validate homophones, source language, initial deck or plaintext alignment.

Preflight checked all20515length6words over universes1..5,551111subset predicates,
860580hereditary removals, exact tiny partition/dual oracles,8191binary words for
the pair-range equivalence, and two node-limit negatives.16fresh mechanical bag
sources cover16504cells and11799true-pool subset checks. Their57adjacent raw
duplicates were permitted, rather than importing the target's no-double observation
as an extra model restriction. These are mechanics/soundness checks, not key recovery.

The separate audit uses block-boundary residue masks and a set-based tree walker,
importing no enumerator. It verified all800000node decisions/302428valid subsets,
independently replayed all20515tiny cases through bag-set automata and exact
minimum partitions, and replayed all16full known sources. Changed phase, pool-size
bound, dual bound and tree certificates are rejected through the same validation
path. It confirms partial trees are sound while withholding completeness claims.

The budget clarification was recorded before actual search:200000DFS nodes plus
atmost3403fixed pair prechecks, all within a10second monotonic per-graph cap.
Actual searches stopped on the node limit in6.145/4.293/6.214/4.384seconds; no time
cap, retry, expanded enumeration, cover/LP fit or post-evaluation scheduling search
was added. All data were already exposed; full scopes are diagnostics, not blind
predictions. Source positions stay zero-based/header-inclusive/half-open. The
phase integer is an initial partial-block length in a pool's projected stream,
not a raw ciphertext coordinate.

PROTOCOL.md/LEMMAS.md specify the precise model and proof; BUDGET_CLARIFICATION.md
fixes counting. results/bindings.json pins actual/source/control/code hashes;
individual tree files record every checked candidate; results/report.json and
results/audit.json bind all terminal outcomes and exact coverage. Sole analysis
corpus remains data/corpus.json, full1036symbols, unchanged. No new key, plaintext,
language, mechanism, family exclusion or solution is claimed.

Independent audit command:
`uv run --no-project python -X utf8 -B experiments/shuffle_pools/check.py`.
