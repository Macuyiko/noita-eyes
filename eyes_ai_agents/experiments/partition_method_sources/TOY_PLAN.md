# Exact applicability probes, frozen before computation

No search/recovery of Eyes plaintext. Primary papers reviewed: Ravi/Knight2011
and Hauer/Hayward/Kondrak2014. Third2025 general-bigram paper fetch timed out;
its mechanism/performance is UNREVIEWED, not rejected. Three initial queries
and three distinct paper-page opens completed; only the two accessible papers'
method sections were revisited. No links/code followed or executed.

Probe1: monographic type grouping reduction. Expand raw body c to two abstract
types (2c,2c+1), preserving each panel separately and all1036 input cells (9IVs,
1027blocks2054expanded types). A map from166 endpoint types to characters is
exactly a nonoverlap pair decoder; distinct-pair constraint is EXTRA, not implied
by monographic homophonic decoding. Record full expansion/hash, no plaintext.

Probe2: type consistency versus bijective pattern equivalence. Exhaustively
enumerate all four two-token raw strings over2 labels and all4-character words
over plaintext alphabets2 and3. Compare direct shared-endpoint assignment with
enumeration of all n^4 endpoint maps; also test which require distinct pairs.
388 cases. Explicit example [0,1] with pairs(no,on) -> noon is allowed with
distinct pairs but violates bijective endpoint-pattern equivalence. [0,0] cannot
give noon. This tests a transfer assumption, not source solver accuracy.

Probe3: collapsed channel under deterministic type assignments. Two fixed
8-token streams [0,1,2,3,0,1,2,3] and [0,1,0,2,0,1,3,3]; all16 maps from4
types to2 plaintext symbols; symmetric Dirichlet total concentration beta in
{1/100,1,10}, base uniform1/4. Compare exact Fraction sequential CRP product
with factorization into a map-independent numerator and denominators determined
only by total plaintext-symbol counts.96 cases. Same-count maps must have equal
channel probability for each beta. This is OUR restricted mathematical deduction
from the source model, NOT its full interpolated-word/source score or a claim
that beta never matters. No LM fitting, parameter retuning or target test.

Independent checker imports no producer, uses direct tuple codebook enumeration
and per-plaintext-row event probabilities, checks all finite cases and exact
source/model/corpus/snapshot/code hashes. Compatibility toys are not recovery.
The next action must name a concrete adapted move/model and separately calibrate
it; neither publication success nor these probes authorize an Eyes key claim.
