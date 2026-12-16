# N697: one common9x9 block partition plus auxiliary pair

Frozen before fits,2026-11-12. N696 product action rejected natively; do not
transfer to this strictly broader row-dependent action. Search one invariant
partition into9blocks of9 symbols and one separate2symbol block. Four maps
permute the9large blocks; within each source block each map may use its own
independent9permutation. Auxiliary pair may permute separately. This is
S9 wr S9 on81 plus S2, not two independent coordinate actions.

Concrete reversible multihead family:83card permutation state, input selects
a unique reading position, emit its card, then apply a fixed block-respecting
position permutation. Unique heads permit deterministic decryption; updates
are invertible. Repeated words induce the same common output block action.
We test only relative-action compatibility, not input alphabet/update recipe,
initial key/full history/meaning. Fixed-head single-orbit GAK cannot simply
be assumed to emit both81 and2 classes; no such claim is made.

Use ALL83 labels and all four corrected trimmed partial maps, not just68core.
Class variable0..9 per label; large classes0..8 capacityEXACT9, class9EXACT2.
Each map has an arbitrary S9 block permutation, extended by fixing index9;
edge x->y requires class[y]=blockperm[class[x]]. Main component cannot be
auxiliary. Break only global naming of nine equal blocks using first-use
restricted growth along largest component. Other names are not frozen.
No prior fitted partition, productchart or auxiliary pair supplied as hint.

If a partition exists, assign labels sorted within each block to slots0..8
(or0..1 auxiliary), extend each injective observed between-block map to a
full within-block bijection by ascending unmatched slots. This is sufficient
to construct four83point permutations replaying every supplied edge exactly.
It does not identify the intended chart or actual input operations.

Controls:two fresh seeds697000/1 with random83label chart, three randomwreath
actions and stutter block3cycle, identity withinblocks except a3cycle in one
fixed block. Stutter8largefixed+2auxfixed+two-edge trajectory+anothermove;
primary domains26/29/27, no repair/resampling. Recover any valid partition
and independently lift ALL83actions, with known truth withheld. Budget120sec
per case,16workers seed697 defaultsnohints. Both controls must pass before
actual. Tiny6symbol2blocks3 each: enumerate all10unordered partitions for
8positive/negative full-action fixtures, native decisions match oracle;
1worker10sec only tiny. Negative pair of6cycle+transposition generatesS6
and admits no2x3block system, independently verified finite oracle.

Actual maps E2[40:71)~E2[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50), rawzero-based,
header-inclusive,half-open. Sole data/corpus.json1036previouslyexposed. All
equal-input interpretations hypothetical. No blind split/prediction. No input
policy weakened after evaluation. Total390seconds; stop on failed control.
UNKNOWN notexcluded. NativeUNSAT without independent proof notcertified.
Independent audit:tiny partition oracle, source RNG/truth, native partition
counts/gauge/blockmaps, all lifted83actions and raw edges, coordinates/hashes/
phase statistics. Record ledger and verify.py. Compatibility is not solution.
