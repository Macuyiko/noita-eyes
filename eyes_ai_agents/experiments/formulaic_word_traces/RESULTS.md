# Retained formulaic sources under ordinary-deck word-trace constraints

N309 found that both Bible and Holmes admitted the nine-opening prefix shape.
This new pass adds a fixed cipher necessity to those exact retained sources,
without new books, normalization, language scoring, key fitting or selected cribs.

Under fixed plaintext-selected position permutations applied before emitting top,
repeated plaintext words must have isomorphic output traces INCLUDING the entry
card. The initial top is unknown, so only internal starts i>=1 are used. Body
input i emits at raw i+1; its entry-inclusive trace starts at raw i. No raw
ciphertext isomorph is being declared an identical plaintext word. Word identities
here come only from a hypothesized literal source passage. Alphabet size is free.

All N309 P24 prefix groups are eligible; within and across whole E1/W1/E2 bodies,
all internal repeated source substrings must respect the entry-trace invariant.
The three next characters must differ. This is a necessary-condition relaxation,
not a full key or globally consistent permutation history.

Results:

| Source | Prefix groups inspected | Triples considered | Pair predicates | Surviving P assignments | Status |
|---|---:|---:|---:|---:|---|
| Bible |917 of5266|1000001|46481|78793|UNKNOWN_LIMIT|
| Holmes |39 of39|435|134|12|COMPLETE P census|

Bible reached the frozen one-million Cartesian-assignment cap. The last group
is partial; 78793 are only observed P-clade survivors, not an exhaustive count
or full nine-panel sources. No exclusion or extension of the cap follows.
Holmes has a complete finite P-clade candidate set; its full extension is recorded
separately in nine_holmes/RESULTS.md. Neither P pass identifies plaintext.

The shared small current N251 helper derives constraints via partial bijections.
Only its substring-comparison loop is replaced by equivalent native ASCII bytes.
The independent checker derives trace conflicts from previous-occurrence
signatures, checks passing predicates by substring-LCP dynamic programming,
validates every saved failing source-word certificate, reconstructs all candidate
domains and the complete/limited Cartesian enumeration and survivor sets, and
checks hashes. Both source computations finished in under4seconds; the limit
is a prescribed assignment cap, not a native timeout.

Known supplied physical-key synthetic source truth is retained; bijective source
character relabeling preserves its outcome. These are mechanics controls, not
source probabilities or blind key recovery. Protocol deviation: the initial
negative preflight exercised only native byte equality, rather than the specified
explicit damaged-entry-trace case. That proper positive/negative trace comparison
was added by the independent checker AFTER target evaluation; the original
preflight is not retroactively compliant. No model, search, result or budget was
changed or refitted. The new full-nine extension has a separate complete
preflight before its evaluation. This timing limitation is retained in check.json.

All1036 sole corpus cells loaded unchanged; explicit P bodies98/102/117 only
are used here. Normalized-source offsets zero-based/half-open; raw coordinates
zero-based/header-inclusive/half-open. All target and source already exposed;
no independent holdout prediction, mechanism, key, language or solution is claimed.
Full-source hypothesis also requires h1/external first and common-reset locally
injective character encoding to justify the exact P24 prefix grouping. Other
framing, independent heads, state-dependent operation choices and encoders are
outside this test. No general source/language/deck exclusion follows.

Reproduce run.py then check.py via uv with numpy2.3.5/numba0.62.1/Python-Xutf8-B.
Exact inputs, helper, plan and code hashes: result.json. Independent result and
checker hashes: check.json. This branch adds full cipher information rather
than continuing the earlier prefix-only source hunt.
