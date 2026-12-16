# N140 first-occurrence position domains for unchanged N139 array model

Frozen2026-11-04 before enumeration/target evaluation. Model EXACTLY N139:
83distinct symbols=57active+26holds, fixed code p0..25 emits A[p], exchanges
A[p] with H[p], then active array rotates left1. Holds stationary. Arbitrary
COMMON initial permutation reset per panel, ordinary first cells. Local added
assumptions, not original public Array implementation or developer clue.

Necessary condition for a raw label's FIRST output at index t: if its initial
slot r<57, it has never been swapped before t, so (r-t)mod57 must lie0..25.
If initial slot57+p is a hold, it must be released by selecting p at some
j<t; it then rotates without further selection until t, so
(p-t+j)mod57 in0..25 for SOMEj in[0:t). At t0 no hold is possible. We ignore
whether all per-label choices j can be realized together: necessity only.
Across panels intersect these slot sets for each label; missing appearances
give no restriction. Initial labels must occupy distinct slots, so absence of
a complete bipartite matching supplies an exact Hall exclusion certificate.
A surviving matching is NOT a full key, compatibility or plaintext.

Question/falsifier: do these new sound domains contradict the unchanged local
model on688Eyes prefix cells? Any valid physical key removed invalidates the
test; any exclusion must provide U with |union domains(U)|<|U|, independently
checked from literal first-occurrence arithmetic. No guessed key, crib, common
plaintext assumption, DFS cap extension or widened alphabet/header/reset policy.

Preflight: n4/5, K1/2, all initial permutations, all code words of lengths0..6;
literal physical array verifies every actual first-hit slot survives.32degree5
two-panel6cell cases (16freshpositive/16arbitrary) enumerate120initial keys each;
no feasible oracle may be excluded.32FRESH full-size positives seeds140001..32,
uniform0..25codes/arbitraryinitial83order/no retries or coverage conditioning.
Check every true q position and all source cells; supplied keys are validation,
NOT blind recovery. Include explicit malformed-Hall and altered-domain negatives.

Then evaluate actual corpus plus16globalrawrenamings seed140100+i with identical
finite algorithm. These preserve all equalities and are exact equivalences,
not negative statistical controls or independent samples. No language/model
selection, key fitting, SAT calls, native timeouts or unbounded search. Process
each item once, no parameter retuning after target. Save complete domains,
first-occurrence lists, matching/Hall certificate, data/key/code hashes and
counts. Independent checker replays physical positives, tiny oracles and each
certificate, without producer import. A failure stops exclusion reporting.

Corpus sole actualinput data/corpus.json1036cells SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Load full1036, constrain688prefix[0:floor(2*n/3));348suffix unused. Positions
zero-based/header-inclusive/half-open. All actual data exposed, retrospective
deduction. Exact exclusion (if any) is ONLY the explicit fixed N139 family.
N139's old UNKNOWN search remains unchanged, no broader Array exclusion.
