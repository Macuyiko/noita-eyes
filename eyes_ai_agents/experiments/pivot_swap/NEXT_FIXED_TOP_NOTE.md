# Untested extension: ordinary fixed top with a first IV swap

Hypothesis/conditional algebra only. No extra fitting, selected head, plaintext
crib or Noita construction evidence here. N173variable-pivot model stays distinct.

Alternative physical model: common deck C, fixed physical pivot0, unknown
initial top card u=C[0]. The displayed first symbol h is emitted by a first
IV swap between0andC^-1(h), allowing a zero-IV swap. All subsequent BODY
selectors avoid0; slot-letter key H is shared. H[0]is unused. Body outputs
are swapped persistently with0. This is closer to the ordinary fixed-top
operation but is NOT covered by N173's current tests.

Let b be the N173canonical carrier computed using observed h as pivot. Relabel
physical initial-slot labels by transposing u and h after the first IV swap.
The resulting card->slot state is identity and its pivot label is h. Consequently
the true physical initial-card carrier is tau_(u,h)(b). Since b!=h, this is
simply h if b==u, otherwise b. With F(x)=H(C^-1(x)), decode F(h)when b==u,
and F(b)otherwise. F(u)is never used. Arbitrary initial order is again absorbed;
only a common unknown u plus82letter-map entries remain. This statement needs
new independent full tiny/physical verification before use.

N173joint controls may remain appropriate for ALLu simultaneously: they fix
local h and preserve per-label b-prefix/suffix counts. Replacing occurrences
of u by h changes those counts by the same subtraction/addition in each
control. Pinned b-values/h also stay literal, hence conditional carrier contexts
stay fixed for allu. Equality structures are conjugated by tau_(u,h). Verify
this independently; do not assume it or relax controls after seeing outcomes.

A prospective recovery algorithm could jointly infer u and F rather than
perform83large independent fits. Changing u makes its formerly unused F-entry
active, so a coupled head/newly-active-letter proposal may be useful. It needs
a fully frozen budget, fresh fixed-top sources with TRUEu withheld, and genuine
character-recovery checks. English with/without space are hypotheses, not
plaintext facts. Do not inherit N173letter values or choose a head from a
readable fragment. Retain all original failures and explicitly assess exposure.
