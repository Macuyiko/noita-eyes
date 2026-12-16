# Small-head reservoir schedules and their remaining conflicts

The first-use bound leaves 14 candidate active labels. I
tested all 8192 subsets containing 66 under each legacy
policy. Necessary domain propagation rejects 2048 and leaves
6144 open per policy. The exclusions have one short reason.
E1 and W2 share body prefix 66, 5 and then emit 48 or 49.
If 5 and 49 start hidden, the first two reads must use the
same head, which released 5. Eye 48 is already forced hidden.
Both alternative third eyes would need that one used head
in the same state. Thus at least one of 5 and 49 must start
active. The independent checker verifies this certificate.
An initial screen stored unnecessary domains for all open
cases. It was stopped and rerun with compact open records.

With the 14 candidate labels, the one-hot solver found
head words using five heads under full139 and P4_data and
seven under P4. From the shared reset, physical swaps replay
all 1027 body eyes and all assumed read-head equalities if
the destinations can vary by occurrence. This also checks
the distinct heads required by a diverging shared prefix.

These particular head words cannot use a deterministic
shared-prefix update. Full139 and P4_data have twelve
prefixes at which the same emitted head must load different
cards for its next use in two panels. P4 has eleven. These
conflicts follow from the heads, independently of choices
at the final use of a head. Each recorded schedule also has
69 conflicting two-eye contexts. This identifies a constraint
to add to a constructive search and is not an exclusion of
all small-head schedules.

All 1036 exposed cells, raw 0 external, zero-based coordinates.
No plaintext or historical key. Independent physical and
prefix audit passed. Input and program hashes are in
result.json, exact.json and audit.json.
