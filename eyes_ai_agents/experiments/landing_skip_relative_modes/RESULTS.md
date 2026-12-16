# The aligned Eyes need at least seven distinct skipped landings

The skip-on-landing rule cannot satisfy the 93 proposed input
matches with six or fewer distinct skipped trigrams in the tied
windows. The proof permits an arbitrary shared ring and any
globally unambiguous codebook.

A tied rank row has three possible shapes. Skipping on the
left only, skipping on the right only, and taking the same
mode on both sides determine the row up to a nonzero scalar.
When both sides skip, multiplying the row by two recovers the
ordinary row. That lets one collision certificate rule out
assignments with the same relative modes even if some absolute
modes change together. A used midpoint row still requires its
specific skip.

The conversion yields 1,348 distinct initial rank clauses from
the N947 library. It preserves the known two- and three-skip
patterns of the planted controls. On the Eyes, 39 new collision
queries yield an independently verified cap-six UNSAT proof.
The proof formula has 3,836 clauses, and the SAT run took
6.50 seconds. The next cap reached its 40-second guard after
131 new certificates. It yielded no surviving mode assignment,
and its status remains UNKNOWN.

The independent checker rebuilt the relative mode links, the
local tables, the count constraint and every rank clause. It
verified new certificates against the original additive rows
and checked the cap-six DRAT proof. The launcher reported a
nonzero session exit after the terminal result was written.
The artifacts and proof passed an independent run of the
checker, with no search rerun.

Both controls and the full target have 1,036 exposed cells.
Coordinates are zero-based, header-inclusive and half-open.
This result depends on the proposed equal-input matches.
Seven or more skips remain open, and there is no Eyes key or
plaintext. Hashes and proof files accompany result.json.
