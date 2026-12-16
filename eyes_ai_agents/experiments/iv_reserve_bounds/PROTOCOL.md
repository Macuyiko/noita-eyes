# N183: IV-swap rotating-reserve mechanics and necessary bounds

Frozen before computation. This is a model test, not a claim about Noita.
All target data have previously been inspected. Sole analysis corpus is
data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Positions are zero-based, header-inclusive, half-open. Fit/test observations
use full[1:floor(2*n/3)), 679 cells; body t=fullpos-1. Full 1036 cells load;
348 suffix body cells are not used in bounds or model selection.

Model: common arbitrary initial deck C of 83 cards; top u unknown. First raw
symbol h is IV: swap top and h's slot, including identity if h=u. No rotation
at IV. For each body cell choose a non-top physical rank from a shared set
of <=30 ranks, emit that card, swap with top, rotate the 82-card reserve by
fixed stride a (old reserve position p moves to p+a mod82). All panels reset C.
Reversibility follows from the supplied selectors and these reversible updates.
No letters, language, source text or crib is used.

Question: do token mechanics reduce to x_u=N174codec.decode(raw,u), followed
by selector residue (q(x_u[t])+a*t) mod82, with q a bijection on non-u labels?
Falsifier: ANY mismatch against literal physical deck, incorrect conjugacy,
or rejection of a supplied planted key. Mechanism failures stop actual bounds.

Budget: exhaust all permutations, IVs, strides and length-three non-top
selector words for deck sizes 2..5, no search/retry. Generate 32 known 83-card
keys, seeds183001..183032, one for each stride cycling [0,1,2,41], with 30
distinct shared selectors and nine original-length panels, random IVs.
Check all body cells, continuous state. Supplied key validation is NOT blind
key recovery. Check unit-scaling conjugacy by all 40 units/all82 strides.

Only necessary bounds follow: for each u (83) and stride (82), let V be
number of distinct derived prefix token labels and L=82/gcd(a,82) its orbit
length. Required support >=ceil(V/L). Also for each token x, its distinct
times a*t mod82 require that many support positions; maximum over tokens is
a second lower bound. If max bounds>30 the branch is excluded; otherwise
UNKNOWN, never SAT. No q search or posthoc additional bound in this run.
Store exact witness token/times for temporal bounds, coverage sets and every
stride result, not just the best head. All branches get identical computation.

Controls: same calculation on all16 N182 joint matched controls (retaining
their original generation/admission scope), plus one seed183999 global raw
relabeling of actual. Verify raw and conditional per-split counts/pins under
the same transformations against the saved source inputs. These controls are
related, previously inspected, and supply no independent p-value. Use exactly
the same 83 heads/82 strides/cap30 budget. Known keys must never be excluded.

Independent checker: no producer or N174 decoder imports; literal inverse
token ownership and physical deck replay, bound sets by separate loops,
conjugacy and all outputs/hashes. Include corrupted token, bound and stride
class negative fixtures. No general-model exclusion from UNKNOWN. If bounds
leave branches, stop and record that scope before proposing a new search.
