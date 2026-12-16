# Hidden-partner replay of the Caboose passage

With arbitrary hidden partners and independent entry decks,
the full 24-column words and the two extra W1 reads replay
in the same eleven cases that passed the N474 bridge test.
Every replay uses a shared head and partner table. The early
repeated gap with the legacy tie is the only excluded case
in this multi-partner test.

If every head uses one common hidden slot, the choices narrow.
Both repeated-symbol gap placements fail. With distinct gap
symbols and the legacy tie, the early placement fails and the
late placement has a physical replay. Without that tie, both
distinct-symbol placements replay.

With one hidden slot, a repeated eye whose previous emission
is at position k must read the head last used at k+1.
Conversely, a head last used anywhere except the first local
position receives a card already emitted in the passage.
W1 raw 53 is a first appearance within the passage. The early
gap with the legacy tie requires that same head at raw 51,
so the one-slot mechanism cannot produce the first appearance.
Both repeated gaps fail the same rule at their second
inserted read. The independent equality/disequality checker
reproduced all eight single-partner decisions and recorded
the direct contradictions.

A positive planted replay and a negative control passed.
The initial negative fixture allowed its nominally distinct
heads to merge, which made it satisfiable. Adding the intended
distinct-head condition corrected the fixture before any
target solve. All fourteen positive target cases were replayed
as physical 83-card decks, and each emitted eye left all read
heads. Entry decks are independent and the test concerns the
24-column passage and two added reads, with no prefix-to-entry
or full-panel key recovery. The legacy tie and shared-word
alignments remain hypotheses. All 1036 exposed cells loaded,
raw 0 external, zero-based coordinates, no prediction split.
Inputs and programs are hashed in result.json and one.json.
