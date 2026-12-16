# N209: conditional cycle-partition whole-assignment capability

Frozen before fresh source generation or fitting. N188 exact IV/cap30 model,
arbitrary reserve permutation, unchanged. This is explicitly an ORACLE
diagnostic: supply TRUE initial top u AND the sorted cycle lengths of the true
82-reserve permutation. Unknown token-to-slot ordering q and active mask S.
Do not supply true q, G, support, selector words, suffix or plaintext to fitter.
Even a pass authorizes NO actual Eyes or unknown-partition fit. N208 failed
local method and prior failed gates remain unchanged.

Canonical reserve R has consecutive forward cycles, sorted increasing length.
This represents every permutation of that supplied cycle type under unknown
q. It is additional mechanical key information, not an observed Noita fact.
No anchor token is forced into a particular cycle: that would not be a valid
gauge without knowing which cycle contains it. Cycle rotations/equal-cycle
interchanges remain gauges. The inferred G=q^-1 R q need not equal generator G.

For all679 prefix body occurrences, form H[x,t] counts (multiplicity retained,
unlike N208 unique-event objective). For mask S30, C[x,p] sums occurrences whose
R^t(p) is outside S. Solve the complete82x82 minimum-cost bijection q using
SciPy1.18.1 linear_sum_assignment / NumPy2.5.4. Backend tie choice is pinned,
not a lexicographic-optimum claim. Given q, exactly update S to the30 largest
decoded slot counts, ties smallest position. Each assignment and mask step is
non-increasing in prefix errors. This coordinates all token positions at once.

Budget EACH source/control view:8restarts x50alternations, all run even after
zero errors. Restart r uses Random(209501+pair_index+1000*r), uniform30sample
from82 for initial S. No planted-support/anchor starts, no mask perturbation,
restarts beyond8, move retuning or suffix-guided selection. Save every q/mask,
pre/postmask errors, histogram and cost-matrix hashes; include mask-before.
Select smallest final error, ties earliest restart/iteration. Freeze selected
q/S/G before suffix diagnostic. Safety120s checked BEFORE each restart; this is
not a hard asynchronous deadline, and an admitted restart may finish after it.
If exhausted, UNKNOWN_SAFETY with partial history and no aggregate pass.

Fresh source keys209001/209002, same physical draw order as N188: shuffle C83,
shuffle R82, sample30selector ranks, then random IV and IID selectors perpanel
at original lengths. No coverage conditioning/rejection. Related global
relabelings209101/209102 use transported token ordering (numeric sorted non-u
original / pi-image global); indexed inputs and fit seeds identical, invariance
NOTindependent recovery. Two split-token-shuffle controls209201/209202 preserve
IV and perpanelprefix/suffixtoken counts; use corresponding source cycle lengths
and fitseed, SAME8x50budget. Not motif/all-head preserving or Noita pvalue.

Gate ALL4original/global: FINISHED,0prefix errors, independently mechanical
replay with30support, and FROZEN q/S admits ALL348suffix cells. Compatibility
and prediction only; not literal/historical key uniqueness/character accuracy.
Source/control suffix never enters fitter or selected state. No actual fits
regardless of outcome. Actual sole1036data/corpus.json supplies ONLY lengths
and integrity SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
679bodyprefix+9IV/full[1:floor(2*n/3)),t=fullpos-1;348suffix excluded. Coordinates
zero-based/header-inclusive/half-open; actual corpus previously exposed.

Before full fits:32tiny random integer matrices n2..6 exhaust all assignments;
48random degree2..6 cyclic-permutation/count/mask fixtures verify EVERYcost
entry, histogram, direct errors and all masks of same size;16fresh tiny
2restartx5iteration traces verify assignment optimality/mask/descent/selection.
Preflight seeds209800/209900/209950 respectively. Fresh physical supplied keys
verify reduction/suffix before any fitting; these are not recovered keys.

Independent checker imports no producer/fitter/SciPy/old framework. Reconstruct
source RNG with card-position emitter and fixed-slot ownership. Construct costs
from literal occurrence lists and cycle offsets, rather than producer powers
and matrix product. Every chosen assignment gets an integer Bellman-Ford dual
certificate: all inequalities/equalities and primal=dual objective. Verify all
2400iterations, masks/counts/ties/errors/descent/selection/seeds/budget/suffix/
canonical physical replay/hash bindings; globals not independent replications.
Reject damaged assignment/mask/error/suffix receipts. Record any UNKNOWN and
no cipher exclusions from failures. Pin dependency binary hashes and exact
input/key/code hashes; terminal audit+producer and verify.py before registration.

Postfit only: compare inferred G with true G descriptively, after freezing;
derive true q for canonical cycle order by each original R cycle's smallest
physical member, cycles sorted by(length,smallestmember). Record truth prefix
errors and348suffix admission. Do not use truth score or literal agreement in
selection/gate. A different compatible key is not automatically incorrect.
