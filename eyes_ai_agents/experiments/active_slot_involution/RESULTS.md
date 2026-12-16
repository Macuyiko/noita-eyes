# A common involution on the active slots

In this variant a read swaps its physical head with a hidden
slot, then one fixed involution permutes the active slots.
In a moving coordinate frame, only the selected active head
changes. A fixed physical head alternates between two
moving-frame slots. The planted replay verified that change
of frame at every read.

The same-phase first-use constraints force 47 initial labels
hidden under full139 and both repairs, so at most 36 are
available before the opposite-phase constraints. Requiring
one common involution gives a sharper upper bound of 30
active slots under each policy. An independent Boolean
matching encoding verifies that 31 are impossible and
checks the 30-slot assignments. Those assignments satisfy
the initial-slot constraints alone and supply no schedules.

There is also a bound on small active shuffles. A head fixed
by the involution must avoid all 69 labels forbidden in
N483, since its read position is the same in both phases.
Thus a move consisting of k active transpositions allows
at most 14+2k active slots, as well as the general cap of 30.

The full chronological and shared-branch searches timed out
after 20 solver seconds per case. Both the relaxed parity
heads and strict shared-involution cases remain unresolved
under all three policies. No physical key or broader
exclusion follows from those timeouts.

All 1036 exposed cells were loaded, raw 0 external.
Body index parity begins at zero. Raw witnesses are
zero-based and header-inclusive. No language or prediction
was tested. Inputs and programs are hashed in result.json
and capacity.json.
