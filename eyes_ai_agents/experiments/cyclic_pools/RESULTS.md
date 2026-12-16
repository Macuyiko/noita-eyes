# N119: exact bounded-alphabet fixed-cycle pool contradiction

Both first-symbol policies have a31symbol pairwise-incompatibility certificate
using only their declared prefixes. Therefore no partition into<=30fixed cyclic
homophone pools can encode these panels under the stated model. This is an exact
conditional contradiction, not an optimizer failure or a language identification.

| Scope | Analyzed cells | Witness labels | Raw pair certificates |
|---|---:|---:|---:|
| h0prefix: ordinary first symbols | 688 | 31 | 465 |
| h1prefix: first symbols unmodeled | 679 | 31 | 465 |
| h0full diagnostic | 1036 | 31 | 465 |
| h1full diagnostic | 1027 | 31 | 465 |

The model permits arbitrary nonempty pool sizes, including singletons; different
pool orders and starting phases per panel are allowed. On each occurrence of a
plaintext class, its pool emits the next member of that panel's fixed cyclic
order, advancing once. If two symbols share a pool, deleting every other symbol
leaves an alternating two-symbol sequence. A pair with two equal consecutive
projected symbols therefore cannot share a pool.31mutually incompatible symbols
need31different plaintext classes by pigeonhole. No plaintext words, alignments,
letter identities, homophone count or source language were assumed.

For example, E3positions44and67are both1, and no0or1occurs in between. Hence0and1
cannot be members of one such pool. The recorded h1prefix witness is
[0,1,2,5,6,7,9,10,12,13,16,18,19,20,21,25,26,28,29,30,32,34,37,39,40,42,43,44,45,47,48].
Every one of its465pairs has an explicit raw interval like this. Positions are
zero-based/header-inclusive; the example interval is[44:68), endpoints44and67.
The first symbols were retained in the full source; no analysis corpus was replaced.

Before target evaluation,66157exhaustive small cyclic cases checked139324known
same-pool pair necessities; all1099graphs on1..5vertices were checked against
brute maximum-clique oracles for sound bounded witnesses.16fresh full-length
mechanical sources with26/27/29/30pools passed,16504encoded cells, no coverage
retries and no false31certificate. These are mechanical necessity checks, not
recovered plaintext keys or language-model admission.

A separate checker imports no graph/search implementation. It independently
rebuilds all68graphs by two-symbol projection, replays greedy selection with
set-neighbor operations, checks all1860actual pair certificates,29760control
certificates and29760transported certificates, and replays all16known sources.
Changed endpoint, interval and duplicate-witness-label fixtures are rejected by
the same raw-certificate verifier. audit.json binds input/code/report hashes.

The16raw global-renaming controls preserve every equality/copy/motif context.
This model and its incompatibility graph are isomorphic under those renamings;
the checker verifies that relationship explicitly. Controls are invariance checks,
not independent replications or statistical evidence. The same max83start greedy
budget was applied to each graph, stopping at31. No larger bound or partition
search was added after evaluation. Fullscope graphs are separately labeled
diagnostics, not held-out forecasts; all target data were previously exposed.

The exact exclusion covers ONLY the stated fixed-cycle rule with<=30plaintext
classes under h0orh1. It does not exclude random homophony, reshuffling after a
round, skipped/extra cycle advances, changing pools/orders within a panel, global
clock advances on other letters, larger alphabets, deck ciphers or languages.
No mechanism, key, plaintext, or solution is recovered; the full goal remains active.

Reproduce independent audit:
`uv run --no-project python -X utf8 -B experiments/cyclic_pools/check.py`.
PROTOCOL.md/report.json/preflight.json contain complete semantics, all witnesses,
sourcekey/input/code hashes and the frozen search budget. Sole analysis corpus:
data/corpus.json1036symbols SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
