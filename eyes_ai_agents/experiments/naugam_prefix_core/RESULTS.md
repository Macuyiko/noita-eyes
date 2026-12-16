# Whole head-word cores, not just separate column majorities

N889 extends N874/N875's model-conditional opening reasoning. Among m
distinct first outputs, suppose the following ciphertext prefix is shared
and avoids those first labels. There are nested nonempty subsets sharing
the ENTIRE input-head word after raw0. A new shared ciphertext label after
the second symbol loses at most one panel; repeated labels lose none.
Thus at least max(1,m-numberdistinct(prefix)+1) panels share the whole word.
The proof and boundaries are in THEOREM.md; this is not independent CT evidence.

For actual W2,E3,W3,E4,W4,E5 sharing raw[1:6)=[66,5,49,75,54]:

| Input-head interval | Minimum panels sharing that whole word |
|---|---:|
| raw[1:4) | 4 of6 |
| raw[1:5) | 3 of6 |
| raw[1:6) | 2 of6 |

Survivors can be chosen nested. The deduction does NOT identify which pair,
which panel is exceptional, any head value or letter. Separate per-column
majorities would not establish this common whole-word intersection. The
intervals overlap and are not independent replications. Only this precise
swap/rotate/commonroot/ordinaryfirst/universalnodouble model is asserted;
not arbitrary GAK/XGAK, isomorph policies, nonce first or different resets.

Finite calibration: all267220sharedprefixes through five post-header cells
on964starting configurations at n7/9/11/13, all relevant D/S for contiguous
half-size read windows, selected group sizes3..6, identity and one shuffled
root. Includes93944repeated-label cases. Producer uses rotated full decks
and a greedy nested core. Independent auditor uses stationary labelled
positions and exhaustive nested-subset transitions; all per-case full
input-word SHA256streams and counts agree. No sampled-only comparison.
Producer2.331s, auditor3.331s, separate180s guards, no caps/partial results.
General validity relies on the proof, not enumeration of all83!roots.

Boundary checks explicitly break (1) the initial-label exclusion, using the
N875n11case with three different third heads, and (2) universalno-doubles,
using N874n5's different second heads despite no observed doubles. Neither
is a statistical null or an Eyes contradiction. Card-label renaming/root
variants are semantic checks, not independent statistical replications.

All1036soleactualcorpus cells loaded/hashchecked. Extraction finds five
qualifying symbolic groups, three new depth>=3whole-word extensions above.
No actual root/head/key supplied, no native SAT fit of these channels, no
heldout data/pvalue/PTlanguage/cipher compatibility/exclusion/solution.
Exact full-case traces and input/code hashes are in result/audit; root keys
are explicit and separately SHA256pinned in key_manifest.json. Coordinates
zero-based/header-inclusive/half-open; tested head words start at raw1.

Next: implement EXISTENTIAL whole-word subset/nested-survivor channels,
preserve all physical clauses and validate complete tiny key sets before
fitting. Do not force a named pair or silently apply the argument to arbitrary
mid-message isomorphs. A future control should match this longer shared
opening, rather than assuming the existing27-cell match covers it.

Commands: uv.exe run --no-project python -B experiments/naugam_prefix_core/run.py
and uv.exe run --no-project python -B experiments/naugam_prefix_core/check.py
