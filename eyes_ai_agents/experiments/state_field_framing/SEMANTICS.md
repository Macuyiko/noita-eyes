# Conditional proof and scope

Write C[r] for the initial card in physical slot r. The hypothesized cipher
keeps physical top slot0 as its pivot. Its explicit state field is u=C[0].
Label each slot by its initial card. Initially card c occupies slot labelled c;
the pivot label is u. After emitting card c from slot x, swap that slot and the
pivot. If the previous top card was t, the new card-to-slot labels satisfy
R(t)=x and R(c)=u, with all others unchanged. The emitted carrier is x.
These are exactly the normalized updates in check.py. Induction gives identical
carriers for every finite stream, alphabet size, initial order and slot choice.
The unknown letter map becomes F(x)=H(C.index(x)); F(u) is never consulted.
The remaining physical ordering is a gauge, not a recovered key parameter.

The state-field interpretation uses raw full[0] only as retained metadata,
starts from the initial C at full[1], and encodes letters at full[2:]. It is not
licensed by merely calling full[0] a header. Noita's use of either field is
unknown. Shared initial state predicts the common full[1] under a common reset;
it does not independently establish that reset or explain metadata values.
It also does not by itself explain common full[2]=5 or identify any letter.

For comparison with N174 let h=full[0] and assume h!=u. N174 first exchanges
slots0 and C.index(h), emitting h as IV. Its next output u must come from the
same other slot, because card u moved there in the IV swap. Exchanging that
slot with top again restores C. Its first letter carrier was therefore h.
Every later physical operation starts from exactly the state in the new
framing. Thus new_carriers = N174_carriers(u)[1:] as an identity independent
of F, not an observed plaintext relationship.

N174's normalized formula is tau_(u,h)(base_carrier), where its base transform
starts identity with pivot h. Since base_carrier cannot be h, this reduces to
h if base_carrier=u, otherwise base_carrier. Combining this formula with the
two physical swaps proves the comparison without assuming a fitted letter map.
The finite check uses independently maintained physical card lists as well as
that formula and the new normalized recurrence.

When h=u, N174's IV is the identity, and the next output u is forbidden from a
non-top selector. The new framing still permits h=u because metadata is not a
cipher output. That boundary is a real difference, not a failed equivalence.
All actual panels happen to have h!=u. The new model predicts no doubles only
from the state field onward; its metadata->state boundary is unmodeled. It
therefore does not explain the complete raw no-double observation by itself.

Every nonrepeat sequence from the state field onward can be replayed for any
arbitrary initial C with top u: repeatedly find the next raw card and swap its
non-top slot with top. Mechanical compatibility has no language significance.
Future recovery needs one shared F that predicts coherent text and survives
calibrated frozen evaluation. No letters or selected N174 maps are inherited.

For each actual panel N174's old conditional carrier vector equals [h]+new.
The existing N174 controls fix both h and u, preserve the old conditional
prefix/suffix histograms for every possible u, and fix its pinned contexts.
Removing the identical prefix carrier h subtracts the same singleton count
from target and control. The original full cut remains unchanged. Raw and
new carrier histograms, and pinned contexts at full t>=2, consequently remain
equal. The checker additionally verifies these claims literally on every
existing control; it does not rely on this derivation alone. Those controls
are reused related data, not new independent replications or statistical tests.

Language scoring would differ from N174 even with u held at66, because its
first decoded character in each panel would be removed from all language
terms and the monogram mass would change679->670. N174 selected a head jointly
and included those nine characters. Its negative result does not evaluate
this new score, and a future result cannot retroactively change N174.
