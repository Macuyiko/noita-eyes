# Can the two E1/W1 bursts each return to one physical deck?

Use the fixed N1005 chart and the raw-1 common reset from N1203. The first
literal opening ends before raw 25. Test the two four-cell divergent
bursts [25:29) and [33:37) against the stronger hypothesis of an identical
83-card deck at both ends of each burst. Under that hypothesis the
operations in both panels must compose to the exact same permutation.
The second burst's entry equality is a separate hypothesis. It follows
from a reunion at raw 29 and the intervening literal run, but need not
hold otherwise.

Enumerate every one of 41^4 operation words. Group terminal permutations
by a deterministic fingerprint, then compare full permutations on every
same-fingerprint pair with the required ciphertext equality pattern.
Ciphertext labels are free up to an injective map from initial card
slots within each burst. Retain exact counts and witnesses for each
pattern. A fingerprint collision can add a comparison but cannot remove
an exact match. A zero count rules out only physical reunion conditional
on common entry, fixed chart and the observed burst.

Use one complete enumeration, with no partial verdict on timeout. Check
against literal exhaustive permutation-pair enumeration on small charts,
including commuting positive cases. Independently replay returned examples.
The full corpus has already been exposed. This is a local necessary test,
with no fitting of the prefixes or full body and no held-out prediction.
