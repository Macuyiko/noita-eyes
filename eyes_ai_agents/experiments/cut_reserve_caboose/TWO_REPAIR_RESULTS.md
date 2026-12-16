# Two Caboose repairs are insufficient on sparse bridges

Keep the N567 internal schedules, K=S=39, and a common deck
at raw25. Test omitting one of offsets 4/6 and one of 16/21
from the proposed shared word. The two offsets come from
separate earlier conflicts, N572 and N568.

The unrestricted arithmetic projection finds four fits when
omitting offset 6 and caps on the other eight schedules.
It caps on all 12 when omitting offset 4. The independent
Boolean encoding finds one relaxed fit after omitting 4
and caps on the remaining cases. The 36 exact follow-up
trials from the arithmetic projection give 29 infeasible
and seven UNKNOWN. There is no unrestricted conclusion.
The literal projection and exact known-move plants pass.

The finite check is decisive through five reversals per
bridge. Across the four repair policies and two gaps,
5,028 schedule-policy pairs pass the six remaining early
ties but fail as more of the word is enforced. Every one
fails before offset 15, regardless of the late deletion.
The necessary test ignores fixed classes, distinct-card
matching, and all eyes after the fixed internal spans.
An independent set-based audit reproduces every first
failure. Its first version mutated cached domains and
failed the comparison. Copying the domains fixed the
audit without changing any producer output.

Under these schedules, the common reset and sparse bridge
would need at least two changes before offset 15 plus one
at offset 16 or 21 to explain both complete tails. This
follows from the separate late conflict, not from treating
any one proposed equality as known plaintext. Denser
bridges and other internal schedules remain open.

All 1,036 corpus cells were exposed. Raw coordinates are
zero-based, header-inclusive, and half-open. No complete
key or plaintext was recovered.
