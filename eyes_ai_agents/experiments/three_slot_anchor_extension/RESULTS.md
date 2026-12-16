# Bidirectional extension from the E2 repeat window

A fixed anchor word and chart allow backward and forward growth
without guessing the whole entry deck. Begin with abstract card
numbers. Ciphertext emitted inside the anchor establishes a partial
bijection from abstract cards to labels. When extending to the
left, a previously mapped label must be in a tail. To the right
it must be in a head. Choices are made only for unused labels.
The remainder of the bijection can be filled after the whole row.

The known planted 71-cell anchor extends to all 115 body cells in
49 explored nodes. Two negative controls with an impossible
adjacent ciphertext duplicate at either fringe exhaust immediately.
The blind planted solve returns a different valid 71-cell witness
satisfying all 30 ties. Extending that particular word reaches
86 cells and stops at the 200,000-node cap. The actual anchor solve
times out, so no actual extension is attempted.

All three anchor formulas were independently regenerated. Every
positive returned assignment and physical replay passed. The sole
corpus contains 1,036 exposed cells. Anchor E2 raw [39:110), full
body [3:118), half-open, zero-based and header-inclusive. No
actual witness or exclusion.
