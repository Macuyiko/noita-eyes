# Forced decoding for the 32 N389 cases

Use the frozen N389 closures. All symbols available at each reached
state, unique read slots, and no adjacent doubles for any input.
If an observed card is forced to an active head, infer its symbol.
Fixed groups sharing a forced head must merge their update classes.
A fixed head cannot be A or B, since both switch settings occur.
Reclose transported slots after each added assignment or merge.
At each internal next state test the previous emitted card against
all forced active heads. Falsifier is a forced double, ambiguity
or physical collision. Cap 16 closure passes per case, each
128 transport sweeps. Check reversible and forced-double fixtures.
All 1036 cells loaded, exposed corpus, no statistical inference.
