# Global constraints for the unchanged seven-entry Hutton model

New recovery algorithm, not a budget extension/rerun of N332 enumeration.
Same executable model: n83, initial numeric deck, fixed shared seven ordinals
1..83, shift=ordinal+front-card+1, swap plaintext/ciphertext cards after output.
Plaintext values in literal Base83 digits/uppercase/underscore support37;
no initial keyword, language fit, crib, or inferred plaintext equalities.
Frames h0 raw0 ordinary; h1 external raw0 and reset. Other supports/orders/
periods are outside this experiment. Neither Hutton nor these conventions is
established as the Eyes construction.

Instead of completing early key prefixes, encode ALL training ciphertext
simultaneously as finite integer/array constraints. A[card]=position starts
identity. For observed c, plaintext p in support, i=A[c], j=A[p], front f:
i-j-key[t mod7]-f-1 in {-166,-83,0}. Swap A[c]=j, A[p]=i.
Next front is p if i=0, else c if j=0, else f. Bounds0..82 explicit.
Identical ciphertext prefixes share the same state; only exact rooted prefixes
are merged, never disjoint isomorphs. Reversibility follows literal swap rule.

Budget one Z3-solver4.15.3.0 process per profile, 120000ms native timeout,
max_memory2048MB, fixed random_seed333, one returned witness, no optimization,
no hints/true keys, no adaptive constraints, no restarts/parameter variants.
Parent watchdog180s including construction. UNKNOWN/timeouts not exclusion;
native UNSAT without independent proof recorded as native only. A SAT witness
must replay with an independently implemented physical deck.

Calibration: FOUR NEW passwords seeds333001+i, first h1 then h0 then h1/h0.
No reuse/replacement of N332 exposed keys. Source pinned English final20%,
nonoverlapping blocks shifted by9000 from N332. First7 inputs assigned along
actual frame's exact prefix trie with different inputs on sibling branches;
preserves shared opening branching, not all isomorphs. Each source full
rawshape retained. Solver sees only training raw[h:floor(2*n/3)], key length,
n, support; no plaintext/truth/seed/suffix. First returned key frozen to disk
before full replay/reserve. Each must recover true seven ordinals AND full
plaintext; stop on first failure, no subsequent actual jobs.

Before calibration:32 tiny n5/period2 cases enumerate all25 keys by separate
physical decoder, compare all SMT witnesses and exhaustion; include impossible
support. Also fixed-key n83 short physical fixture validates domain/carry size.
These validate encoding, not unknown-key recovery.

Only if ALL four fresh gates pass, fit actual+ONE unchanged N242 copy/bigram
control in both frames with same120s/one-witness budget. No p-value claim.
Allprefix679(h1)/688(h0),348reserve carried with frozen key. Full sole1036
corpus loaded unchanged; coordinates raw0based header-inclusive half-open.
All actual data previously exposed; retrospective evaluation, not blind.
Independent check rebuilds sources/keys/trie shapes, native formula by separate
position-list recurrence on tiny exhaustive cases, all retained source/witness
replays, job/formula/code/hash budgets. It does not certify native search or
UNSAT at83. Record failed recovery honestly, no exclusion/general cipher claim.
