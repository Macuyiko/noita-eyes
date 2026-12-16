# N57 — single-panel posterior proposals for a shared unknown deck

## Model and reason for reopening recovery

N08/N14failed local and macro deck/map optimization; N56validates an exact
single-panel initial-order marginal but disproves using its product as the
shared-deck likelihood. Test a genuinely coordinated proposal: sample an ENTIRE
initial deck from one panel's posterior, then use a Metropolis correction for
the full common-Qmodel. This is not another insertion width/seed/temperature
repair. All historical failures remain unchanged.

Hypothesis: n83cards, ONEunknown common initial permutation Qreset per panel;
emit selected card and move it to front. Unknown deterministic Fmaps ranks1..82
to English a..z, each letter at least once, rank0forbidden. Uniform within-letter
carrier selection. Every cell, including first, is ordinary. The normalized
plaintext prior is Holmes first70percent hierarchical Markov order3with
Dirichlet mass20and unigram half-counts (N06p1/P2/P3/P4); panel boundaries reset
the language prior. No KLbonus, crib, source index or supplied plaintext equality.

For fixed Q/F, use EXACTconditional generative loglikelihood:
sum_panels log P_LM(F(ranks(Q))) - sum_cells log count_F(decodedletter).
Forbidden rank0has probability0. Qprior uniform; Fprior uniform over surjective
maps on82ranks. Neither language nor this model is established for Noita.

## Posterior proposal and detailed-balance falsifier

Choose an anchor panel uniformly among nine TRAININGprefixes. Under the first-
order p1/P2projection of the same frozen language model, use N56emissions and
forward-filter/backward-sample its hidden letters. For each first occurrence
after Sdistinct cards, sample r>=Swith weight C[r,l]. Set j=r-S. Uniformly shuffle
the labels never observed in this prefix; in reverse first-occurrence order,
insert each new label at its sampled jinto that unseen list. This yields a
complete Q'from q_F(Q')=P2(anchor|Q',F)/(83!*Z_anchor(F)).

At temperature T, accept using logratio
    (L4(Q',F)-L4(Q,F))/T - (L2_anchor(Q',F)-L2_anchor(Q,F)).
The second term MUSTremain untempered: this is an independence proposal, not
a product-of-marginals objective. Qis shared in every likelihood evaluation.
Impossible proposals reject. If an anchor marginal is zero, record a proposal
failure/self-loop, not exclusion or a new key. Local moves remain available.

Before any full fit, exhaustively verify posterior Qprobabilities and detailed
balance on32tiny fixtures n3/4/5, alphabet2, length3, no adjacent doubles;
pi=(2/5,3/5), A=((3/4,1/4),(1/3,2/3)), Fnonzero ranks alternating0/1, rotate
by fixture index. Enumerate ALLhidden plaintext/rank paths, all leftover
permutations and physical decks. Match literal P2(raw|Q,F)/sum_QP2, including
zero states. For a second length3panel, verify the MHflow at T1andT2for every
positive pair. Failure means INVALID_TESTand no full search.

## Frozen search and input boundary

Only one mode: English letters. Four fresh positives, Random(seed('plant',i))
with seed(role,i)=first4SHA256bytes big-endian of N57|2026102957|role|i masked31bits.
Use full canonical nine lengths (1036cells); fit only floor(2n/3)per panel,
688cells; suffix348cells evaluate a training-selected frozen key. Construct
letter pool counts as N56: one per letter, allocate56extras by maxp1/(count+1),
alphabetical ties. Draw Q=sample83then shuffle Fmultiset. i0/1plaintext sampled
from frozen order3LM, resetting each panel; i2/3one random consecutive1036letter
passage from pinned Frankenstein (same normalization as N56), split into panels.
Draw offset after Q/Fand before carriers. No coverage retries/replacements.
Record full truth keys for audit; fitter receives ONLYprefix ciphertext and LM.

Four controls i0..3take corresponding positive plaintext, independently shuffle
characters WITHIN EACH panel using Random(seed('control',i)), draw fresh Q/Fand
carriers in that RNGafter shuffles. Preserve panel lengths/letter histograms,
carrier allocation/no-doubles/mechanism, destroy source-language order. These
are language-order sensitivity controls, not cipher-family exclusions. Give each
the EXACTsame fit/selection budget; do not use controls to choose search settings.

Per dataset:4restarts x20000iterations. Start with a random Qwhose first card is
not any panel's first output; Fis the shuffled preallocated multiset, but fitting
permits other surjective counts. T=8*(1/8)^(step/19999). At each iteration:
10percent whole-deck posterior proposal;45percent arbitrary Qtransposition;
45percent Fmove (80percent uniform rank/letter reassignment,20percent two-rank
swap; illegal empty-letter/rank0moves self-loop). A Qtransposition hitting an
observed initial top rejects. Local proposals symmetric. Evaluate full L4and
carrier count factors, no approximate score caches. Retain strict highest
training likelihood across all visited states/restarts, first tie. 640000total
iterations across8datasets,64000expected posterior draws (actual counts recorded).
No extension/restarts/gate/temperature/scoring changes after evaluation. Worker
wall limit600seconds PERDATASET; unfinished datasetUNKNOWN_TIMEOUT, no partial
candidate admitted. Compile/test time excluded; report actual wall and counters.

## Recovery, controls, evaluation and audit

All4positives must recover >=90percent characters on BOTHtraining and frozen
suffix to pass this recovery method. Exact Qidentity not required, but report
QKendall distance and Fagreement without selecting on them. If gate fails,
UNKNOWN_METHOD, never cipher/language exclusion; no actual Noita fit. Even if
passed, this N57does NOTauthorize target fits: a later protocol must predeclare
target/controlselection and common-key identifiability. No snippets as a solution.

Before full fits:128random short physical-deck versus rank/score checks,64
random sampled-posterior Qphysical likelihood checks and64transported global
renamings; reject altered MHratio, shared-key/product substitution, omitted
carrier factors, malformed Q/Fand suffix contamination. Independent checker
imports no producer; reconstructs resources/model/generator, checks all retained
restart/final Q/F/scores/selection/counters/accuracies and tiny posterior/flow
enumerations using literal deck/plaintext paths. Full-size rejected proposals
are NOTall independently replayed; record this limitation. Save deterministic
seeded counters, max/current/accepted scores per1000iterations (diagnostics not
independent samples), exact key/model/code/input hashes and original failures.

data/corpus.json sole analysis corpus, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
load all1036cells for lengths/integrity ONLY. Target values/suffixes historically
exposed; no new target statistics/fitting here. Synthetic keys domain-separated,
resources and possible text already exposed; not authenticated historical evidence.
Coordinates zero-based/header-inclusive/half-open. Holmes bytes
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0;
Frankenstein bytes2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42.
Record ledger scope and reviewed ledger manifest; run python -B verify.py.
Full actual mechanism/key, meaningful all-nine plaintext and independent
distinguishing validation remain required, not replaced by this capability test.
