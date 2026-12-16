# Game-book passages remain possible under arbitrary independent IVs, without source identification

This revisits the explicit initial-state gap in N264, not its valid common-reset
exclusion. Retain the same pinned2023localization snapshot,63English book/tablet
fields and three unchanged normalizers. Each complete plaintext body may be an
arbitrary contiguous passage inside one field. Fields may be reused; no joins.
Use one fixed position permutation per character, apply then emit top, shared
across panels but allow arbitrary independent initial decks. No alphabet cap
or shared-plaintext prefix tree is imposed; the first raw symbol is external.
Neither this mechanism nor its framing/source is established for the Eyes.

Within and across candidate passages, repeated literal source words must have
isomorphic ciphertext traces INCLUDING the entry top. Internal source starts
only are used because initial tops are unknown. This requirement is valid with
independent initial decks. Candidate source starts are exhausted, within-panel
contradictions removed, and MRV/forward checking finds at most one nine-passage
assignment meeting all pairwise necessities. This is a RELAXATION WITNESS:
it does not provide globally consistent character permutations, histories,
initial decks, a complete encryption key or established plaintext.

All six actual/control cases find such a witness under the frozen budgets:

| Profile | Case | Cached cross-pair tests | Producer DFS calls | Status |
|---|---|---:|---:|---|
| letters | actual | 16673 | 10 | RELAXATION_WITNESS |
| letters | control | 48417 | 1959 | RELAXATION_WITNESS |
| space | actual | 20755 | 10 | RELAXATION_WITNESS |
| space | control | 16338 | 10 | RELAXATION_WITNESS |
| printable | actual | 29524 | 29 | RELAXATION_WITNESS |
| printable | control | 18848 | 13 | RELAXATION_WITNESS |

The selected passages are ordinary alchemical/literary game quotations, often
starting inside words. Their readability is supplied by the known source, not
decrypted from ciphertext. The control also admits complete nine-passage
assignments. Therefore passing these necessities does not identify the game
books or establish a statistical preference. The actual source/model conjunction
remains UNKNOWN at the complete-key level. N264remains excluded only under its
common-reset assumptions; its result must not be applied to this different IV model.

Preflight: a supplied character-permutation key encrypts nine known source
passages using nine fresh independent initial83-card decks. Its true assignment
passes every predicate, and the same unknown-source decision search finds a
compatible nine-passage assignment. A damaged two-cycle trace negative and32tiny
CSPs versus exhaustive assignments pass before actual evaluation. These are
mechanics/decision fixtures, not blind unknown-key or literary-source recovery.

The independent checker reparses all63source fields and independently normalizes
HTML/escapes/whitespace, reconstructs every eligible source-start universe, derives
entry conflicts via previous-occurrence signatures instead of partial maps,
validates every cached failing substring certificate and passing predicate by
substring-LCP dynamic programming, and checks all selected nine-passage witnesses.
It also replays the fixture using inverse card positions, validates all true
passage predicates, tiny CSPs and exact hashes. No case needs a full UNSAT proof;
SAT search paths/node counts are reported producer counters, not independently
reproduced optimization histories. Cached predicates and full witnesses are audited.

Timing/serialization issue: the initial run completed four ASCII-profile cases,
then failed the printable-pool hash BEFORE searching that profile. It used
ensure_ascii=False while N264hashes used default JSONescaping. The same dictionary
with the original serializer exactly matches the pinned hash. Only hash
serialization changed; source characters, profiles, predicates, seed, budget
and model did not. run.initial.py/result.initial.json preserve the first run.
The independent checker verifies the one-line-only code correction and exact
logical reproduction of all four completed cases, excluding elapsed seconds.
The originally planned printable cases then run with unchanged budgets.
See AMENDMENT.md; this is not a successful source or cipher claim replacing
a failed model test.

Full1036sole data/corpus.json cells loaded unchanged; all9explicit h1bodies1027
characters modeled. Each profile uses the same100000cross-pair/10000DFS/60second
limits for actual and the pinned N242raw-copy/bigram control. No cap reached,
no added source/profile/header choice or key fit. That one control preserves
important raw structure but not every long entry-trace feature; it is not a
null distribution or p-value. All target/source data previously exposed.
Raw coordinates0based/header-inclusive/half-open; source(field,start,end) offsets
0based normalized-character intervals. Source snapshot is not a current-build
authentication claim. No language, original mechanism/key or solution recovered.

Decision: keep arbitrary-IV game-book compatibility unresolved, do not promote
any chosen quote assignment to a crib or run a bigger source search merely
because this relaxation has witnesses. A next source claim needs actual key
coupling or independent construction evidence. Exact source/input/key/helper/
plan/code hashes and witness passages are in result.json; check.json binds
the independent audit and archived serialization amendment. Reproduce run.py
and check.py with uv numpy2.3.5/numba0.62.1/Python-Xutf8-B.
