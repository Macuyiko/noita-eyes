# Naugam local repair diagnostic

Model: exact emit/swap/rotate p83,D33,S8,K41 with one arbitrary common
initial deck and raw0 external. No plaintext ties. Load all1036 corpus cells;
reuse the two explicitly synthetic N805 sources805000/1 and their 817-prefix /
210-reserve split. Both sources and the entire target were previously exposed.
This is a source-key basin diagnostic, not blind recovery or target fitting.

Question/falsifier: does exact steepest descent on forbidden training reads
repair small perturbations of a planted key, or do local minima already occur
near the key? N503 already tried random-start annealing with illegal-head and
distance scores; do not repeat or claim novelty for those scores. Here enumerate
all3403 single transpositions per step, minimize illegal training reads alone,
accept strictly improving steps, lexicographically first tie. Stop at score0,
local minimum, or8steps. No changing objectives after evaluation.

Frozen budget: for each source, two starts at each of1,2,4,8,16 disjoint random
key transpositions, plus two independent uniformly random decks with the same
8-step/exhaustive-neighbour budget. Also score128 random decks per source.
Seeds806000+source_index; no resampling, tuning, or subsequent optimizer.
Source0 is diagnostic development; source1 uses identical frozen procedure.
Random starts control access to near-key information; they are NOT ciphertext
null controls or estimates of target key likelihood. Perturbation trials reuse
one source and are not independent cipher replications.

Recovery: score0 only proves training legality. Freeze each resulting key before
checking reserve legality and exact source plaintext-head identity. No inferred
language or source input renaming. All817 reads are scored per panel (shared
prefixes counted with their panel multiplicity), not as independent samples.
Known-key score must be0. Independent literal rotating-deck replay checks every
recorded score/path and reserve result; batch evaluator checked on all single
swaps and random decks. Include exact hashes, code/input/key hashes, timings,
raw zero-based/header-inclusive/half-open coordinate convention in results.

No actual Eyes optimization is authorized by this diagnostic result alone.
Ledger entry and baseline verification follow. This cannot exclude Naugam.
