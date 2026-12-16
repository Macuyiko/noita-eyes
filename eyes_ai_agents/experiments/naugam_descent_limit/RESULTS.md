# Strict single-swap descent reaches genuine planted-key traps

N807 independently registers fresh sources and a sufficient-step diagnostic
after N806's eight-step test. Exact emit/swap/rotate, p83,D33,S8,K41, common
arbitrary initial deck, raw0 external, no plaintext equality hypotheses.
The community's subsequent clarification agrees with these semantics and the
universal no-double condition K <= (D+S)%83 <= 83-K; no rerun or model change.

Both fresh sources807000/1 passed the registered83-label/full, >=82-label/train
and41-head/train coverage gates. They use random keys and random distinct heads
on sibling edges of the full target-payload prefix trie, with no optimization,
resampling or language. Target corpus1036 loaded, payload1027, prefix817 and
reserve210. Topology and all target data were previously exposed. This is a
synthetic capability test, not a blind test of historical construction.

At each step exhaust all3403 initial-deck transpositions, count illegal heads
in all per-panel training reads, take the lexicographically first best move,
and require strict improvement. Stop at zero or an exhaustive local minimum.
No experiment reached the180-second wall budget; producer elapsed26.467s with
NumPy2.3.4. All eight trials terminated naturally:

| Source | Start | Accepted swaps | Final illegal train reads | Illegal reserve reads | Exact planted key |
|---|---|---:|---:|---:|---|
|807000|16 disjoint swaps, first|24|50|36|no|
|807000|16 disjoint swaps, second|18|0|0|yes|
|807000|uniform random, first|41|153|100|no|
|807000|uniform random, second|41|152|110|no|
|807001|16 disjoint swaps, first|21|60|52|no|
|807001|16 disjoint swaps, second|16|0|0|yes|
|807001|uniform random, first|46|152|86|no|
|807001|uniform random, second|42|154|108|no|

Every positive-score endpoint is a verified single-transposition local minimum,
not a timeout or step-limit result. The two zero endpoints are exact source
keys, reproduce all source input heads, and predict all210 reserved cells.
Endpoints were frozen before reserved scoring. Starts within a source are
not independent cipher replications. Random starts control access to near-key
information; these are not ciphertext null controls or target p-values.

This falsifies global convergence of strict single-swap illegal-read descent
on valid Naugam data. Longer runtime of the unchanged procedure cannot leave
these endpoints. It does not exclude the cipher, show other methods cannot
recover it, or identify a universal radius of attraction. N806's successful
near-key repair remains valid; N807 shows that recovery from farther away
needs information or moves beyond this procedure. No target fit, restart,
plateau move, annealing or post-evaluation objective change was run.

Independent standard-library check regenerated sources and starts using a
separate tuple-prefix implementation, checked all saved path scores/swaps,
source-head and reserve replay, and rescored every3403-neighbour set at each
of the six claimed local minima:20418 literal rotating-deck evaluations.
Audit PASS, elapsed8.025s. It checks local-minimum certificates and recorded
strict improvements; it does not independently re-enumerate every intermediate
step's chosen argmin. The producer's deterministic full-neighbour evaluation
and its hash-pinned N806 dependency supply that selection rule.

Exact corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Sources contain original keys and their hashes; result.json contains corpus,
source-file, producer/dependency and endpoint key hashes; audit.json pins result
and independent checker. Raw coordinates zero-based/header-inclusive/half-open;
raw0 explicitly external. No ciphertext equality was promoted to a PT equality.
