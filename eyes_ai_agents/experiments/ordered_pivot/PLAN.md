# N689: ordered-pair pivot construction and direct adjacency test

Frozen before evaluation, 2026-11-12. New nine-card construction, not a
thirteen-card recovery retry. Prior N612/N494/N625 cover different readouts
or groups; no exclusion is transferred. Cipher remains unsolved.

Model: permutation deck of nine cards, unread pivot at position 0. Input
0..63 selects ordered positions i=1+input//8, j=1+input%8. Emit the ordered
card identities there, including diagonals. For i!=j rotate the three
positions either (pivot<-second, second<-first, first<-pivot), or its inverse;
choose one orientation globally. For i=j swap selected card with pivot.
Inputs 64/65 emit two separate auxiliary symbols and leave state unchanged.
All operations invertible and every input uniquely decodable given state.
Fixed position updates imply repeated input words give isomorphic outputs
from any two initial decks. This does not assert any actual equal plaintext.

Consequence: the card moved to the pivot cannot occur in the immediately
following normal output. Hence held coordinate (row or column) cannot repeat
on adjacent normal symbols, regardless of a row/column identity bridge.
Test only this necessary projection, skipping pairs touching auxiliaries.

Bounded static chart family: decode eye t to slot (a*t+b)%83, all a=1..82,
b=0..82; slots0..80 packed row-major9x9,81/82 auxiliary. Independent row and
column label orders permitted. Both global orientations, 13,612 cases total.
Falsifier: a same-held-coordinate adjacent normal pair, with raw coordinates.
All failing charts excludes only this affine-packed chart restriction and
fixed orientation, not arbitrary nine-card charts or the general construction.

Sole actual input data/corpus.json, full1036 symbols previously exposed.
Use adjacent pairs at positions [1:L), omitting the first symbol as an
explicit necessary-subset convention, not changing corpus. Raw zero-based,
header-inclusive, half-open coordinates. No cross-panel pairs or bridging
across auxiliaries. No plaintext alignment, language, or alphabet assumption.

Controls:16 pregenerated seeds689000..15, random deck/bridge/affine code and
orientation, same panel body lengths, common initial deck reset per panel,
uniform66-input words. Same exhaustive chart test; true chart must survive,
but survivor is not recovered key. Negative three distinct doubled symbols
cannot all occupy two auxiliaries; all chart/orientation cases must fail.
No resampling, conditioning on no repeats, or hyperparameter fitting.

Recovery check: exhaustive all24 n4 states,11 inputs,both orientations;
encrypt/decrypt, inverse state, adjacent normal taboo and state-renaming
equivariance. Independent card-position implementation checks transitions
and controls; independent direct scan checks every actual certificate and
enumeration coverage. This is necessary-condition chart screening, not full
key recovery. Allow proven coordinate reversal gauge; no uniqueness demand.

Budget120seconds total, deterministic enumeration, no CP-SAT/no worker setting.
No unseen split: retrospective structural test, no blind prediction claim.
Freeze results before any wider chart attempt; report hashes, ledger, baseline.
