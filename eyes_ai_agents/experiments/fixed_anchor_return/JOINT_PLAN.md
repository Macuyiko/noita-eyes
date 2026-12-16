# One-anchor width bound and coupled two-card windows

For one absolute anchor and a nonzero rotation, an emitted card first lands
one ordinary step past the anchor. The next passive touch cannot occur
until the card has travelled an entire 83-slot cycle. Therefore every
observed same-card return at lag at most 83 must satisfy
`(anchor + lag*stride) mod 83` in the read window. Test every anchor and
stride and derive the minimum width implied by these lags, allowing
incidental absence of doubles. This is a necessary lag projection, not a
full match. The zero-stride single-anchor model can access only the read
window plus its anchor and must account for all 83 symbols.

For the two-anchor survivors at K=27 and K=37, retain both distinct
marked cards through seven-to-nine-cell windows that repeat both labels.
Choose each pair of repeated labels independently, deduplicate the observed
two-mark output patterns, and test exact legal shared moves for the two
cards from any entry deck. Continue to allow independent pivot selection
per step. Do not impose identities for any other card or assume a
common entry state between windows. Test every two-anchor survivor, both
framings, and reuse cases common to the framings when their window sets
agree. Use six workers and a 180-second window-census cap. Cap cases stay
unresolved. Verify all one-anchor arithmetic against literal trajectories,
and paired move semantics by exhaustive small decks and stratified
physical checks. All target data were previously exposed.
