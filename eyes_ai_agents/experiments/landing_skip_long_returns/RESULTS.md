# Longer returns close the eleven-skip case

The skip-on-landing model requires **at least twelve distinct
skipped trigrams** in the tied windows if all 93 proposed
equal-input matches hold. The bound covers arbitrary shared
rings and globally unambiguous codebooks.

The last open case at cap eleven was H1-only translated with
E4[87] ordinary. Two longer paired returns in H3, at aligned
offsets 16–29 and 22–32, give additional constraints in that
case. The rank test uses the H1 translation equations, the
local paired-input equations and the skipped midpoint rows.

| H3 interval, aligned offsets | Local assignments checked | Forced rank collisions | Surviving assignments |
| --- | ---: | ---: | ---: |
| 16–29 | 17,496 | 16,836 | 660 |
| 22–32 | 234 | 111 | 123 |

The input assignment enumeration already applies the ordinary
units and applicable shorter tables. The independent sparse
eliminator reproduced all retained masks. The longer checks
give 57 constraints beyond the previous Boolean formula:
two units, eleven binary clauses and 44 ternary clauses.
The two units force ordinary jumps at W4[90] and W4[91]
within this case.

The focused search reused the previously audited certificates,
added the 57 local constraints, and reported UNSAT in 53.556
seconds with 326 new rank certificates. Its binary proof
verified in 118.663 seconds. The independent audit checked
every lifted equation, the projected count bound and the exact
formula. No diagnostic cut was used.

N959 already excludes the E4[87] skip polarity, N958 excludes
the nontranslated and H2-only cases at cap eleven, and N955
excludes the H3 translation for all counts. Those results and
the new verified case cover every fit within the cap.

The 1,036-cell corpus and ties were exposed throughout.
Coordinates are zero-based, header-inclusive and half-open.
Counts of twelve and above were outside this search.
No Eyes key or plaintext was recovered. Hashes, clause
receipts and proof logs accompany the reports.
