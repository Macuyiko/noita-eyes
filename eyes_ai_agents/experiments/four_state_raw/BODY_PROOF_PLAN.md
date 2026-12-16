# Explicit first-symbol sensitivity, separate proof

The full850-bigram domain contradiction is already independently verified.
Avoid inheriting that conclusion when position0 might be external metadata.
For this separate sensitivity check, load the same full1036sole corpus, then
explicitly use each panel's raw[1:) body (1027symbols). This removes exactly7
unique bigram types and leaves843. Coordinates remain raw/header-inclusive;
this is an explicit exclusion of position0, not a replacement corpus.

Use the same14-domain necessary model, no capacities/reset/equality hypotheses.
Budget one additional Glucose4 proof job120s then drat-trim60s. No repeated
keys or model tuning. Independently regenerate body-only clauses and verify
proof hashes/log. UNKNOWN means no body-only conclusion; the frozen full proof
remains valid. Same universal-no-double/local-decodability premises. This is
a robustness check, not independent replication or a new plaintext fit.
