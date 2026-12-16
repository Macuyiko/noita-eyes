# N826: exact binary-position physical CNF, same planted Naugam instance

Before coding/evaluation. N825 shared-clause16Kissat recovered no key on the
N673 one-hot CNF. Change the representation, not the cipher: each physical
position is ceil(log2(p)) bits, with exact domain clauses, modular constant-add
circuits, bit-vector equalities and conditional swap updates. No one-hot
position indicators or sequential at-most-one auxiliaries. Root pairwise binary
inequalities enforce a permutation; exact physical updates preserve occupancy.

Exact model p83,D33,S8,K41/common arbitrary reset/emit before swap and rotation,
original N673 three trimmed word hypotheses with untied entries. Reuse N669's
independent physical-prefix/word quotient constructor (no old workspace import)
but encode full exact swaps directly. No generic projected binary support
tables, AC/Hall prefilter or lazy refinement. Those necessary tables are
redundant once every physical update is encoded. All live-card selected and
nonselected transitions are present; dead cards need not be stored after their
last output because full permutation evolution is fixed by the selected heads.

For selected head x and another live card at y:
partner = (x+D) mod p; output-head range x<K;
selected next = (x+D+S) mod p;
other next = ((x if y==partner else y)+S) mod p.
Encode modular addition by comparing x >= p-c and multiplexing the low bits
of x+c and x+c-p. Encode bit additions using constant ripple-carry gates.
Hash identical gates/modular-add expressions. Enforce all position domains
0..p-1 (selected heads0..K-1) using exact upper-bound prefix clauses. Constant,
tautology and identical-expression simplifications are allowed, no approximate
arithmetic or sampled physical constraints. Individual updates are reversible.

Input: same exposed source673000 from N673, same667 training cells and360reserve.
Source key and supplied inputs are used only for physical correctness checks and
evaluation, never SAT hints/pins in the unknown model. Train panels0,1,2,6,7,8,
reserve3,4,5. Actual Eyes fitting UNRUN in this experiment. Same source makes
this a fixed-instance representation capability comparison, not independent
confirmation or a blind benchmark. No source resampling or score tuning.

Falsifier/gate: first unknown SAT model only. Independently check every generated
clause, extract initial deck, physically replay all training cells/word hypotheses,
freeze a training-only bijective input-name alignment and predict all360 reserve
ciphertext cells from supplied source inputs. Compatibility alone is not recovery.
UNKNOWN is not an exclusion. A failed gate stops; no actual search here. If the
gate passes, fresh-source recovery/prediction must be separately registered before
any actual cipher claim, since this source/key were previously exposed.

Preflight: literal full bit-gate truth checks, exhaustive modular additions for
all x=0..p-1 and c=0..p-1 at p5,7,83, plus original12 tiny eager cipher cases:
enumerate all30960 physical initial keys, compare physical word/range validity
with CNF under root-position assumptions. Small oracle SAT calls may be single
threaded. Negative tiny problems must be fully encoded here, not confused with
N673's partial CNFs. Full known-key extension assigns every primary bit from
independent physical replay and every Tseitin auxiliary from topological gates;
validate EVERY input clause. This supplied-key check is not unknown recovery.

Budget: construction/preflight<=120s each, then one unchanged Painless image
from N825,16 Kissat workers/local HordeSatsharing1/no distributed MPI, default
diversification, native600s/external660s16CPU64GiB cap. No solver options sweep,
new seeds, alternate encoding after evaluation or unchanged longer retry.
Record encoding counts/bytes/time, exact input/key/code/model/image/log hashes,
worker/search/sharing diagnostics. Smaller CNF alone is not a speedup claim.

Independent audit rebuilds the physical quotient and gate semantics, checks all
supplied-key clauses, tiny physical key sets/statuses, fixed arguments/hashes,
terminal state and any returned physical forecast. Keep experiments outside core.
Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw zero-based/header-inclusive/half-open, original source payload raw-1. All
actual/source topology exposed; no language, p-value, blind historic forecast or
family exclusion from nonrecovery. Append ledger and verify baseline afterward.
