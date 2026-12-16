# Literal prefix-flip positional codec

Model hypothesis: each raw value r is a position 0..82 in an 83-card deck.
Read the card at r as a latent character ID, then reverse positions [0:r+1).
Each panel resets to one shared unknown initial ordering C. A shared arbitrary
map G from card IDs to characters allows homophones. Since all updates depend
only on positions, arbitrary C is absorbed exactly into H[i]=G[C[i]] with a
numeric initial deck. No initial-order search is required. This is a different
rule from the N293 move-front/back codecs; it is not a repair of their results.
There is no construction/source evidence selecting this rule. It is one
compact untested hypothesis, not an identified eye meaning.

Freeze numeric ranks, flip including selected position, no extra stage or
fitted rank relabeling. Test h0 (all symbols ordinary) and h1 (first external),
and unchanged N292 case-preserving EN63/FI69 alphanumeric-space profiles.
Four combinations only. No language/alphabet size is established. Full sole
data/corpus.json:1036 cells; explicit modeled1036/h0 or1027/h1. Raw coordinates
zero-based header-inclusive half-open. All actual data previously exposed.

Recovery before target: two fresh C/G homophone-carrier keys per combination,
known corpus panel shapes, plaintext from fixed offsets21000/24000 in last20%
of the retained N292 source books. Preflight every complete passage and both
profiles before any fit. Random pools; no conditioning on raw coverage or
adjacent repetitions. Prove/check initial-order absorption with known tiny
deck/stream fixtures BEFORE target. Physical supplied-key roundtrip is separate
from blind language-key recovery; source books are known, not blind new texts.

Budget: unchanged N06/N282 static fitter, eight starts*250000 proposals,
600-second between-start timeout. Same budget each plant, actual and control.
Both plants must recover >=90% of 348 reserve characters before target admission.
Prefix raw[h:floor(2n/3)] alone selects key; deck carries through split. Failed
gates leave actual/control UNRUN, never exclude language or mechanism.
Maximum16 fits/32m proposals. No extra seeds, sources, profiles or flip variants.

Control: same pinned N242 copy/bigram-preserving raw Euler control used in N293.
It preserves raw ranks/counts/bigrams/repeated contexts but not necessarily
the transformed-card statistics. One control is not a null distribution or
p-value; score advantage/short readable fragments do not establish plaintext.
All selected complete nine-panel outputs must be read for coherent meaning.

Independent check: per-card positions updated by pos<-r-pos for pos<=r, versus
producer list slicing. Replay true C/G plants physically, verify absorption,
selected plaintexts, scalar Counter scores, selection, all input/key/model/code
hashes and raw control invariants. Existing language builder is shared and
nonselected restart maps are not retained, so do not claim a full independent
model builder or complete optimization audit. No old workspace dependency.
