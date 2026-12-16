# N354: direct arbitrary-cycle pattern placement capability

Model unchanged from N188/N213: common83-card reset C; raw0 IV swaps its card
to top; each body symbol selects one of <=30 fixed non-top slots, emits that
card, swaps it to top, then applies an arbitrary fixed reserve permutation R.
No language or isomorph-plaintext premise. This is a hypothesis, not an Eyes fact.

This CAPABILITY experiment supplies the true initial top u and the true cycle
lengths of R, as earlier N209/N213 diagnostics did. Initial token ordering q
and support S remain jointly unknown. No actual Eyes fit, cycle-type sweep,
unknown-u fit or language fit is authorized by this diagnostic, even if it
passes. It does not rescue the earlier timed-out/failed methods.

Reduction: ownership decoding gives fixed tokens x at body times t. In canonical
cycle coordinates, q(x) advanced t times must lie in S. Precompute the full
bit-mask pattern for each token and each candidate slot. Search q and S jointly
by growing the support union. At every node compute all remaining token domains,
reject empty domains, and require a full slot matching (Hall necessary test).
Branch on the smallest domain; prefer the smallest resulting support union.
Unlike alternating mask/order optimization, assigned support constraints are
hard throughout. Unlike N213's CNF, this is direct finite pattern placement.

Symmetry: when assigning the first token to an empty cycle, only its first slot
is needed, by rotating that cycle and transporting all future q and S. Among
empty equal-length cycles only the first is needed, by swapping the cycles.
Already occupied cycles retain all unused slots. Hall domains MUST be computed
WITHOUT these branch-only restrictions: opening a cycle expands future rank
choices, so applying the restrictions to Hall would be unsound. Cache only
fully closed states (remaining tokens, occupied slots, support union).

Question/falsifier: can this materially different search recover a prefix-valid
key and predict at least90% of 348 reserved selector LABELS in both fresh source
cases? Prefix SAT alone is insufficient. Return the first prefix key, freeze
it on disk, then evaluate suffix; no alternate-witness selection. Normalized
reserve permutation/support equality with truth is diagnostic, not a fit input.
No fitting of selectors to characters is attempted.

Two fresh random C/R/S keys, seeds354001/354002, with full1036 nine-panel
lengths and uniform choices from30 random reserve slots. No coverage conditioning,
key rejection or replacement. True u/cycle lengths are supplied; no q/S/words/
suffix in fitter payloads. Each source has one fixed-token control: shuffle
its prefix and suffix separately, seeds354201/354202, then invert ownership.
These preserve IV and split token counts, not all raw motifs; they are diagnostic
controls, not a null model or statistical evidence about Eyes.

Fit raw[1:floor(2*n/3)),679cells; reserve raw[floor(2*n/3):n),348cells. Keep full
sole data/corpus.json1036cells for shapes/hash. Corpus is preexposed and unused
as target constraints. Fixtures have fresh keys and selectors, not new real data.
Coordinates raw0based/headerinclusive/halfopen; t=raw_position-1 for body time.

Before full search: 48 tiny m2..6 cases, exact enumeration of every q and direct
set-union oracle vs search; include positive and negative cases. Validate
all proof nodes and SAT witnesses independently. Known physical fixtures are
replayed by inverse positions rather than producer deck lists. Test zero-state
and zero-pattern-test caps, and reject corrupted SAT/UNSAT certificates.

Budget EACH source AND control:100000000 candidate-pattern tests,100000 entered
states,30seconds soft wall checked at search boundaries, whichever first; one
search, no starts/retries/extensions. UNKNOWN is not an exclusion. Full closed
subtrees are retained, including when a parent search remains UNKNOWN. On SAT
record the exact prefix key hash before evaluation. On full UNSAT require an
independent complete branch/Hall proof. Record exact input/key/code/plan hashes,
append ledger, and run verify.py. No extra source/parameter/gate changes after
outcomes.
