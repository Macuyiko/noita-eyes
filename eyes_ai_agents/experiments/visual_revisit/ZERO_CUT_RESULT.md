# Literal zero-cut result

Six panels have one zero each: E1[32], W1[32], E2[78], E3[128], W3[77],
W4[43]. W2, E4 and E5 have none. These are zero-based, header-inclusive
positions in the sole full 1036-symbol analysis corpus, not glyph coordinates.

Moving each eligible panel's start to just after its zero yields first values
40,25,11,46,37,25 respectively. Of fifteen pair comparisons, only W1/W4 match
after the cut, for one symbol (25). The longest match immediately before zero
is E1/W1's three values 81,21,19. Every other backward match has length zero.
No matched run crosses either panel's original boundary. Thus the zero cut
produces no new literal alignment under the fixed test. It does not establish
that zero is ordinary text or exclude separators, nonlinear encodings, cyclic
messages, panel concatenation, or different read orders.

All unrotated FULL pair prefixes are zero because their first symbols differ;
this is not a meaningful advantage for either framing. The already known
shared [66,5] at full[1:3] remains present inside each rotated message, at
different positions. No header-removal variant was fitted or selected.

This is a descriptive, fully exposed check, not a significance calculation or
plaintext test. All nine panels were loaded without truncation. Only six have
the proposed marker; that coverage limitation is part of the result. Input,
code and frozen-plan hashes are in zero_cut.json. No keys are fitted.
An independent original-index/modular scan checks every reported run and
boundary flag in check_zero_cut.py. No additional variants follow this result.
