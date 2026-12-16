# The archived H1 proof verifies at cap ten

The previous H1-only UNSAT claim at cap ten is now independently
verified. Together with N955's three other cap-ten certificates,
this means the skip-on-landing model needs **at least 11 distinct
skipped trigrams** in the tied windows if all 93 proposed input
matches hold. The bound applies to arbitrary shared rings and
globally unambiguous codebooks.

No search was rerun. The archived 216 MB ASCII proof was encoded
as a 101 MB binary proof, retaining every addition, deletion,
literal and record order. A separate decoder compared all
2,327,786 records and 52,002,610 literals with the original.
The exact 7,733-clause formula was independently reconstructed
from the audited rank certificates, three H1 units and counter.

The original Windows binary check stopped at the first 0x1A
byte, which text mode interpreted as end-of-file. A rebuild of
the same pinned drat-trim source changed its two proof opens
to binary mode. The first compilation lacked getc_unlocked,
so the rebuild substitutes standard getc for that byte reader.
The proof-checking logic is unchanged. The rebuild verified
a small valid proof containing 0x1A and rejected a truncated
version before checking the archived proof.

The corrected checker consumed the entire proof and verified it
in 115.9 seconds with deletions enabled and RUP-only checking.
The verified core contained 973,089 lemmas and used no RAT
steps. The audit checks the source change, exact conversion,
formula, archived bytes and terminal checker result.

Counts of eleven or higher were outside this verification.
This closes a conditional exclusion on the complete exposed
1,036-cell corpus and does not yield an Eyes key or plaintext.
All source, build, proof and checker hashes accompany the
JSON receipts. Coordinates are zero-based, header-inclusive
and half-open.
