# Affine motion of unread cards

Extend N457 from rotation to x -> a*x+b modulo 83. Fix a
multiplier rule, but leave an arbitrary additive lookup on emitted
value and phase. Allow arbitrary emitted-card auxiliary shuffles.
A common reset and one head per symbol and phase are assumed.
Use first appearances under full139 and both repairs.

Test all 82 constant nonzero multipliers and all sign multipliers
driven by one quinary digit or by phase. Deduplicate on the domain
of all 83 values and both phases. Exact necessary screen. The
falsifier is a row-space proof of equal reset slots for two cards.
Use a numeric affine replay fixture and the N457 rotation control.
Replay each certificate by evaluating the weighted equations on
a separate numeric basis. All 1036 exposed, raw 0 external, no
fit or prediction split.
