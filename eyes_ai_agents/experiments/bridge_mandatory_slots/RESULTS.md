# N443. Six extra swaps required on the W4/E5 bridge

At the left boundary, W4's next read slot holds card 21.
The E5 next read slot is the slot holding W4 card 57,
because the left map sends it to E5's next card 34.
W4 card 14 was just emitted and occupies a hidden slot.

These three slots are distinct from the 15 forced changes.
Each card is assigned in at least one partial map, so none
can supply either of the two extra changes required among
cards unassigned in both. Thus the union of all read and
hidden slots and extra swap endpoints must contain at least
20 slots. The count includes the identified hidden slot
even if no bridge update uses it. Seven reads and two
hidden slots contribute at most nine, so at least six
extra swap occurrences are required across the seven reads.

Independent raw audit verifies all three named slots and
the three disjoint contributions to the bound. This result
uses the retained equality policy and two hidden slots,
allows arbitrary starts, and supplies no key. Full 1036
cells loaded, raw0 external, all exposed.
