# Test of the fourteen-card pair cipher with eight missing ranks

Use fourteen cards and one unread pivot. For a selected pair of
positions i < j, emit the rank of the unordered pair of card identities.
Move the card at i to the pivot, the card at j to i, and the former
pivot to j. This gives 91 possible pair ranks and 78 possible inputs.
The observed labels 0..82 are mapped monotonically into the ranks,
leaving eight unused ranks. Test both lexicographic and colexicographic
pair rank. Every panel resets to a common initial deck. Treat raw 0
as external and use all 1,027 body cells. There are no plaintext ties,
letter assumptions, or language scores.

## Blind recovery with unknown chart and deck

The model allows any eight holes and any common initial order.
A planted corpus for each rank order is generated with a random deck
and random eight holes, with the input choices conditioned to emit only
visible ranks. Both plants use all 83 observed outputs. The recovery
test fits the first seven panels and reserves W4 and E5 for exact input
prediction with the frozen result. Both 20-second, 16-worker searches
reached active search, then returned UNKNOWN. The lex run reported
1,616 branches and the colex run 2,072. The full unknown-deck target was
gated on exact planted recovery and was not fitted. Four five-card
cases agree with exhaustive deck and chart enumeration.

## Exact fixed-deck subfamily

A direct search assigns monotone rank offsets only when a panel
needs them. Each shared occurrence currently at the frontier forbids
rank choices containing that panel's current pivot. Once an offset is
known, deterministically advance those panels before branching again.
For each order, test every cyclic cut of the increasing and decreasing
numeric initial decks. This is 28 initial orders per rank convention
with all choices of eight holes allowed. Every completed failure
excludes all such charts at that deck and convention. The target uses
a 100,000-node cap per deck and all nine body panels.

| Rank | Checked exclusions | Capped |
|---|---:|---:|
| Lexicographic | 7 | 21 |
| Colexicographic | 2 | 26 |

The increasing deck starting at card 0 is excluded for lexicographic
ranks. Both directions with pivot 12 are excluded for colexicographic
ranks at the opening alone. All nine exclusions were reproduced with
a separate inverse-position search, reverse branch ordering and a
300,000-node cap. Thirty-two small chart enumerations agreed with
the fixed-deck solver. At a known increasing reset, the colex planted
chart was recovered exactly after 99,626 nodes and replayed the two
reserve panels. The lex control hit the one-million-node cap.

## Local chart check

Across all nine bodies, 40 short words close a lag-2, lag-3 or lag-4
repeat and have a following symbol. For each word enumerate the monotone
offsets on just its labels, and test exact pivot-order feasibility with
an independent entry deck for the word. The short-word pass rejects
111 lex and 112 colex local offset tuples, counted by window. A single
chart for each rank convention survives all 40 local tests. These
charts do not establish a common-reset history.

All target cells were already exposed. Positions are zero-based,
header-inclusive and half-open. The receipts pin the corpus, code,
and when applicable the carried input or helper hashes. The audit
independently replays the two blind plants and the witnesses for the
local charts. No full target key, arbitrary initial-order exclusion,
or plaintext is established.
