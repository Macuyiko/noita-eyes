# N427. Minimum local swap budget at the seam

Both P4 and the retained seam admit literal local witnesses
with E4/E5 swap counts (2,3), (3,2), and (1,4). The total
minimum is five, using N426 for (2,2) and the asymmetric
bounds below. This is local feasibility for the before and
after card maps, with arbitrary starting decks.

E5 cannot use just its mandatory swap, regardless of E4's
swap budget. In E4 pre-gap coordinates H holds 26 and the
E4 head holds 79. The E4 involution takes 26 to 79.
If E5 used only the mandatory swap, it would leave 79 fixed,
since its read head is distinct from E4's. The before map
would then send 79 to 19, requiring after(26)=19. The
observed after map gives 73.

If E4 uses only its mandatory swap, E5 must exchange 62 and
38 because before(38)=after(62)=8. It must also move 78 and
79, from before(78)=75 versus after(78)=70 and before(79)=19
versus after(26)=73. They cannot be paired together because
75 differs from 73. Neither can be E5's read head because
neither maps to the E5 gap card 9 before the update. Thus
E5 needs three extra swaps in addition to its mandatory one.

The checker physically replays every saved local witness
and verifies the raw values used in the lower bounds. An
initial producer mishandled overlapping no-op endpoints.
It was preserved and corrected before the final runs.
No full message key or plaintext is supplied. Full 1036
exposed cells, raw zero external.
