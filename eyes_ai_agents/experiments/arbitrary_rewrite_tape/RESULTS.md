# Arbitrary rewrites on the 83-slot head tape

Both blind searches exhausted their budgets on the two planted
controls. Their physical routes nevertheless determine every entry
of each planted permutation. The current bottleneck is finding the
route. The Eyes were not searched for arbitrary rewrite keys.

This keeps the N1112 machine of 83 cyclic slots and one reversible
rewrite on the departing slot. The same rewrite applies in both
directions and all panels. The initial tape can be different in
every panel. The rewrite can now be any permutation on 83 labels.
The search infers each turn, propagates forced entries and exclusions
from previously visited sites, constrains never-visited sites to
keep output decoding unique, and checks completion to a permutation
by bipartite matching.

A five-cell clause couples these steps across panels. For A B C D E,
if D is the rewrite of B, the head turns to B's site. If the previous
and next moves do not turn, E must be the rewrite of A. The rule is
conditional on both neighboring moves. Literal simulation checks it
on all 6,840 admissible five-cell traces in the audit's small fixtures.

The first search advances one complete panel at a time. The second
uses the same controls and advances them in raw position order.
Each uses 16 shards, partitioned by the first four turn decisions
in the longest training panel, and 500,000 nodes per shard.
Every shard reached its cap in both methods. The second reached
partial assignments for 607 and 594 of the 795 training moves.
Neither returned a compatible key or excluded a control.

The controls are fresh full-shape samples with independently chosen
arbitrary rewrite permutations and starting tapes. Generation
requires unique moves and avoids adjacent repeated emissions.
Fitting uses the first seven panels so W4 and E5 can check a frozen
key. The recovery check never admitted these reserve evaluations or
the target. The full 1,036-symbol Eyes corpus was loaded for its shape
and hash. There were no inferred Eyes input equalities.

In a separate diagnostic using the supplied planted moves, direct
site revisits determine 64 and 73 entries from the first 48 cells
of each training panel. All 83 are directly forced when the common
prefix cap reaches 108 and 85 cells, respectively. The audit provides
the exact pair of visits for every forced entry. It also independently
replays and reverses each known physical tape. This is a diagnostic
with privileged route information. It does not show recovery from
ciphertext alone or rule out an arbitrary rewrite on the Eyes.
All coordinates are zero-based and header-inclusive, and the
receipts hash the corpus, code and known control keys.
