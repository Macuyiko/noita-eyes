# Adjacent swaps constrain head pairs while leaving individual heads open

At D=33, right S=8 and K=41, the whole-panel card domains rule out
16,736 adjacent head pairs on the Eyes beyond the exclusions from
individual head domains and consecutive ciphertext equality. Chaining
the binary relations through every panel removes zero further pairs
and zero further individual heads. Every panel still admits head
sequences in this relaxation.

| Dataset | Candidate pairs | Surviving pairs | Extra binary exclusions | Surviving individual heads |
|---|---:|---:|---:|---:|
| N913 uniform | 1,741,885 | 1,726,765 | 10,323 | 42,800 |
| N913 biased | 1,741,885 | 1,728,208 | 8,880 | 42,800 |
| Eyes | 1,741,885 | 1,716,990 | 16,736 | 42,759 |

Each pair uses one shared head for each of two consecutive updates.
Every card must individually pass through all three precomputed boundary
domains using those updates. Forward/backward chaining then requires
successive pairs to agree on their common head. This is stronger than
unary head projections. It still lets different cards use incompatible
slots and lets successive pair tests rely on different card trajectories.
The 16,736 figure measures logical pair restrictions within this
relaxation. It provides neither a count of complete keys nor a measured
solver speedup. Shared-reset compatibility and plaintext remain open.

Both full known-key sources retained every planted pair and position.
Tiny checks compare the accelerated relation with literal swaps, and
the chain algorithm with exhaustive head words. The independent audit
recomputed all 5,225,655 candidate decisions using physical slot maps
and checked that adjacent relation projections agree. All three datasets
contain 1,036 cells and were previously exposed. The result records
corpus, source, key, prior-domain, and script hashes. Coordinates are raw
zero-based, header-inclusive, and half-open.
