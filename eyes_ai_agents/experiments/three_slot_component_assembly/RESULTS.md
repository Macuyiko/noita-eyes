# An 83-card witness for the repeated E2 passage

Under the three-slot tree model, all thirty H1 input ties and the five
intervening inputs coexist in an exact replay of E2 raw[41:106).
The word in eyes.json uses twenty inputs, attaining the N997 lower
bound. An independently fitted deck in left_from_26.json reproduces
E2 raw[26:106), all 80 cells and all thirty ties. That longer word
uses 22 inputs overall, 21 in the 35-cell period. Another 71-cell
witness in left_from_35.json still uses only 20 inputs. These are fits
with arbitrary entry decks. The rest of E2 and the other panels were
not validated by any such deck.

Each input identity and each observed card label stays in one component
of the active triples. Group positions accordingly. Components may merge.
Construct candidate connected components for up to three groups by literal
deck replay with a shared local spare, up to five local actors and 300,000
search nodes per cluster. Glue disjoint solutions using separate spare
slots supplied by globally idle actors. The result remains a single
connected 83-slot chart. The original cover uses eleven independently
moving components in this passage. A second assembly uses CP-SAT with 16
workers over the candidate list. Some calls settled in presolve. No CP-SAT
verdict here excludes a mechanism. Full progress logs accompany the fits.
The local chart/node limits and merging budgets are substantive.

A matched 65-cell planted repeated-word source (seed 998) gave a blind
replay. An adjacent-double mutation gave no cover. A direct two-sided
extension of the original actual 65-cell word failed at the first step.
Refitting longer excerpts allowed extensions to the left. Adding raw
cell 106 defeated the three-group cover even in isolation from the left
fringe. Four-group candidates also failed on raw[40:107) and [39:110).
The full body raw[3:118) gave no three-group cover. Longer intervals
were selected adaptively on an exposed target. These failures only
describe the constructed candidate lists. No held-out forecast.

The standalone audit checks the literal corpus cells, forward and reverse
decoding, full transitivity, arbitrary entry deck bijections and the 30
ties in every reported actual witness. The complete keys, words, code
and full-corpus hash are pinned in audit.json. Full 1,036-cell corpus.
Raw coordinates are zero-based, header-inclusive, half-open.
