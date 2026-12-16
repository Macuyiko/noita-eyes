# Moving the right-deck reinsertion slot

For the fixed 83-card rule, removing right index 2 and
reinserting at any of zero-based positions 39 through 81
fails to guarantee no doubles with three active inputs.
All 82 tested slots were checked with complete two- and
three-input rotation-quotient graphs. The independent
forward audit agrees for all 164 graphs.

Slots 1 through 38 and slot 82 have safe triples. Slot 38,
the closest surviving position to the original midpoint
index 41, has exactly two safe triple occupancies. The
four-input sweep for positions 27 through 38 finds no
safe quadruple at slot 38, so its exact maximum is three.
An independent literal forward graph verifies all 22,140
quadruple configurations at that slot. At slots 27 through
37 the sweep found at least one safe quadruple.

With shared reset and raw0 external, the Eyes require at
least three active inputs. If raw0 is included they require
nine, excluding slot 38 under that framing. Safe occupancy
is a property of the right shuffle and does not establish
a left-deck key or reproduce a panel. The study treats
no doubles as a universal design requirement. The entire
1,036-cell corpus was already exposed.
