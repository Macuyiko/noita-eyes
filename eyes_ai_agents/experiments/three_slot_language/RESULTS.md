# The fitted three-slot words collapse under shared-plaintext openings

N1003 supplies an exact three-slot replay of all 1,036 Eyes symbols with
the 93 selected input ties. Its chart and fitted words are the input to
this test, with independent entry decks for the nine panels. If the
literal shared openings also represent shared plaintext, any fixed
mapping from these codes to meanings must collapse most cells to the same
character. This holds even allowing every chart automorphism in the five
free panels, with E2, E4, E5 and W4 fixed to preserve the selected ties.

| Hypothesized equal plaintext | Leaf choices | Maximum distinct meanings | Cells guaranteed to have one meaning |
|---|---|---:|---:|
| Literal raw-1 openings across all panels | Preserve each panel's used codes | 3 | 956 of 1,036 |
| Openings plus four later matching runs | Preserve each panel's used codes | 2 | 991 of 1,036 |
| Literal raw-1 openings across all panels | All leaf permutations | 5 | 940 of 1,036 |
| Openings plus four later matching runs | All leaf permutations | 4 | 970 of 1,036 |
| Literal raw-1 openings in the four fixed panels only | Preserve each panel's used codes | 12 | 813 of 1,036 |

Equalities between codes outside the movable leaf families glue together
their meanings. Counting connected components supplies an upper bound.
For the used-set-preserving cases, an independent finite signature test
shows that E1 and W1 cannot jointly keep the last component separate.
For the enlarged cases the fixed-edge bound is attained. Every reported
maximum has an explicit compatible permutation and independent physical
replay, with all three originally selected alignments retained. Comparing
head and tail attachment subtrees shows that the full chart automorphism
group is exactly the two interchangeable leaf families, of sizes two
and seven. All 10,080 permutations satisfy physical conjugacy.

The guaranteed-cell count uses only codes tied by immutable equalities.
For the movable leaves it assigns the minimum possible occurrence count
to each such class, independently in every free panel. It is a lower
bound across all permitted factorizations of the code words. These are
conditional results on the frozen fit and its stated orbit. Ciphertext
prefix equality alone does not establish plaintext prefix equality when
the fitted entry decks differ.
[Used-set bounds](prefix.json) · [Full leaf bounds](gauge.json)

## Frozen language recovery

Separately, optimize one homophonic meaning map and one allowed leaf
permutation per free panel, without requiring the additional prefix ties.
Fit the first two thirds of each panel and score the remaining third with
the mapping frozen. The two synthetic plants per mode use the same
physical chart, 37 codes, independent entry decks, and the same 93 ties.

| Model | Correct reserve characters on the two plants, out of 348 | Eyes reserve score per character | Four control scores |
|---|---|---:|---|
| English, letters only | 345, 348 | −3.998 | −4.161 to −4.009 |
| Finnish, spaces | 342, 348 | −4.385 | −4.557 to −4.288 |
| Finnish, letters only | 344, 348 | −3.811 | −3.905 to −3.535 |
| English, spaces | 49, 346 | Unrun | Unrun |

The no-space English Eyes fit leads its four controls by only 0.011
per character over the best control and remains far below the positive
plants. Finnish target scores lie within the respective control ranges.
The fits yield no coherent plaintext. The spaced-English search did
not pass the calibration requirement. All comparisons are retrospective.
The frozen suffix cells were excluded from the language-score fit, but
were part of the prior physical code-word fit. The synthetic copies
retain the anchor ties across the train and reserve regions.
[Language search receipts](result.json)

The [audit](audit.json) independently recomputes the scalar language
scores and training-only selection for all 184 restarts, checks every
saved physical target permutation, and verifies the exact alphabet
bounds by finite enumeration. All ciphertext comes from
`data/corpus.json`. Coordinates are zero-based and header-inclusive.
No historical mechanism, language or plaintext is established.
