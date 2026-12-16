# N420. Every single-group split of full139

Only three bipartitions of one equality group break all six
conflicts in the 47-cell E4/E5 run. All three pass fixed-head
slot transport with arbitrary starts. They are:

| Detached raw position | Retained group after detaching it | Common destination |
| --- | --- | --- |
| E4 67 | E5 68 alone | Collision |
| E5 69 | E4 68 and W4 71 | Collision |
| E4 68 | E5 69 and W4 71 | Open |

The first is P4_data. P4 instead discards the whole three-cell
group at E4 68, E5 69 and W4 71, so it is not a bipartition.
The third split preserves the E5/W4 equality that P4 discards
and still passes the common-destination transport check. This
is the only such split in the frozen enumeration. It is a
retrospective model-conditional repair, with no evidence that
the retained equality is actual plaintext identity.

The checker independently enumerates all group bipartitions
with a direct run scan and replays every transport proof. An
initial list-key error was corrected before the result run.
All 1036 cells loaded, raw zero external, all exposed.
