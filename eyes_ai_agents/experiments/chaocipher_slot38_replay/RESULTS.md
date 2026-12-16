# Slot 38 cannot replay the Eyes

The two safe active triples at slot 38 are (0,2,42)
and (0,2,43), up to simultaneous deck rotation. The
common-reset raw1 search reaches only twelve edges
before exhausting the possible anonymous-left assignments.
An independent literal list search confirms that neither
triple can produce E1 raw[1:14).

A separate interior test selects W1 raw[20:52) by its
repeat count. Both triples fail after at most 24 cells.
Every safe pair and the singleton also fail, all within
the frozen budget. At any time in a universally safe
run, the right occupancy must still be universally safe,
so this interior result allows arbitrary panel resets
and either raw0 framing. The previous exact capacity
bound excludes four or more active symbols at slot 38.

The left deck was arbitrary. Its initial anonymous cards
were mapped bijectively to observed eyes only when read.
The two known-key plant paths passed. Independent literal
deck moves reproduce every node and depth count for all
43 interior cases. All 1,036 corpus cells were exposed.
The exclusion requires the tested left and right moves
and a universal no-double guarantee, with no plaintext
tie or language premise.
