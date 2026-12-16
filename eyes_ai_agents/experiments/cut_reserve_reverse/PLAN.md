# Cut plus optional full reserve reversal

Freeze an 83-slot deck, contiguous read heads [0:K), and a fixed
right cut S after each read. Either leave the reserve [K:83) alone
or reverse it, selected by a fixed input class. Require the cut to
send every read slot into the reserve, giving universal no doubles.
Screen every K and S satisfying that requirement, with raw0 external
and with raw0 included as separate cases. Allow either class at each
step of a tracked card's path. Reject if any repeated card cannot
hit a read slot at all of its observed repeat offsets. Use both
arbitrary panel resets and a common reset via first-hit domains and
one-to-one initial-slot matching. No equality policy or language.

Use one exhaustive pass per framing, without optimizer restarts.
Check the relaxation against literal known-deck plants before the
target. Apply the same screen to a global relabeling as a mechanics
control, not a null. The complete corpus is exposed and used for
necessary consistency, with no evaluation holdout or recovery claim.
