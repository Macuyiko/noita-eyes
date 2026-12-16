# N56 — exact initial-deck marginalization, and its shared-reset boundary

## Question and relation to failed recovery

N08/N13failed unknown-deck/rank-map recovery. N13's composite masked-quadgram
score preferred wrong maps; it did not model carrier probabilities or the
history-dependent first-occurrence event. N39excluded only deterministic rank
support<=30, NOT homophonic selection among82nonzero ranks. Preserve all outcomes.

Before designing another optimizer, derive and verify a genuine generative
likelihood with hidden plaintext and an unknown initial deck. This is a new
analytical reduction/validation experiment, NOT another N13temperature/budget,
N55beam repair, key recovery or target fit. Full historical mechanism/key,
meaningful complete plaintext and distinguishing validation remain the goal.

## Exact model and proposed reduction

A panel starts from a uniformly random permutation of nraw cards. At time t,
plaintext letter l comes from initial distribution pi and first-order Markov A.
Choose rank r with column-stochastic probability C[r,l], emit the card currently
at that rank, then move it to front. Rank0is forbidden: C[0,l]=0. No special
first symbol or null. This broader stochastic channel includes a deterministic
homophonic decoder F via C[r,l]=1/|F^-1(l)| when F(r)=l, otherwise0.

For a repeat card, causal rank k is the number of distinct other cards since
its previous appearance, independent of initial deck. Its emission vector is
C[k,:]. For a first occurrence after Sdistinct cards, unseen cards' relative
order is exchangeable under the uniform initial-deck prior. Proposed exact
emission for that PARTICULAR new raw label is:

    E_t(l) = sum_(r>=S) C[r,l] / (n-S).

Known-repeat emission is C[k,l], including0for adjacent identical raw symbols.
Use an ordinary forward HMM sum with these emissions. Test exact equality with
literal averaging over ALLinitial decks and ALLplaintexts in tiny cases.

Important boundary: each panel has this marginal even when one unknown Q is
shared, but PRODUCT of panel marginals need not equal the SHARED-Q joint
likelihood. Verify exact counterexamples; never call the product an exact
elimination of the common83-card key for all nine panels.

## Frozen finite tests, before any new target statistics

Seed(role,i)=first4SHA256bytes big-endian of N56|2026102956|role|i masked31bits.

1.64tiny fixtures i0..63, Random(seed('tiny',i)), n=3+i%3, alphabet2. Draw pi
   positive integer weights1..7, then two Arows likewise; normalize each with
   exact Fractions. i0..31use generic C: for each letter draw n-1positive
   weights1..7in rank order and normalize. i32..63use deterministic F: list
   [0,1]+(n-3)uniform binary letters, shuffle, assign ranks1..n-1; uniform
   within letter. Then draw TWOraw panels length3uniform0..n-1, no resampling
   for adjacent doubles/zero likelihood. Compare exact Fraction collapsed
   marginals and literal deck/plaintext sums. Joint shared-Q versus independent
   product is computed separately and all agreements/disagreements recorded.
2.For n3and4, use fixture0and1's pi/A/C and enumerate ALLn^3raw panels. Exact
   total probability must be1. Adjacent-double raw paths must have probability0.
   At first output every card has probability1/n, regardless of language/channel.
3.Frozen shared-Q witnesses: n3, C rank1->letter0/rank2->letter1, pi=(1/2,1/2),
   Arows(1/2,1/2). Panels[0],[0]must have joint1/6vs product1/9; panels[0],[1]
   joint1/12vs product1/9. No optimizer/key inference is involved.
4.Frozen tail-information witness: n5, pi=(2/5,3/5), A=((3/4,1/4),(1/3,2/3));
   C ranks1..4 columns (1,2,3,4)/10and(4,3,2,1)/10. Panels[0,1,0]and[0,2,0].
   Both see at most M2distinct cards. Swap Crows2and4. Their separate collapsed
   marginals MUSTremain identical. Check whether the shared-Q joint changes;
   if not, record no distinguishing witness, do not search another fixture.
5.Prove tail symmetry: if M=max distinct training cards in any panel, ranks
   M..n-1never appear as repeat ranks and always belong to the unseen-rank
   tails. Permuting those Crows leaves PRODUCT OF MARGINALS unchanged. This is
   not automatically a symmetry of the shared-Q joint. Validate tiny cases
   where the tail is nontrivial and32full global raw-label conjugations.

Independent checker imports no new producer. Use position-table move-front
mechanics, literal enumeration of hidden plaintexts rather than a forward
recurrence on tiny cases, exact Fraction channel/probability reconstruction,
and a separate log-domain implementation for full-size validation. Reject bad
tail bounds, omitted1/(n-S), cross-panel joins, false shared-product claims and
altered probability/source fixtures. Exact-zero cases are not timeouts.

## Full-size supplied-key/channel validation, no unknown-key recovery

Use16fresh known positive streams, canonical nine lengths, English26letters.
Pinned Holmes bytes922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0,
N06letters normalization and first70percent p1/P2model. Give each letter one
rank, allocate remaining56by largest p1(l)/(count(l)+1), ties alphabetically;
draw Fby shuffling this fixed multiset. Random(seed('positive',i)) draws common
initial Q=sample(0..82,83), shuffled Fmultiset, then source offset uniformly in
the complete pinned Frankenstein normalized text, then uniform carrier choices
per cell in panel order. No carrier coverage retry/replacement. All supplied
keys/channels are explicitly validation inputs, not recovered keys.

Validate all1036physical outputs/ranks and causal first/repeat summaries. Compute
scaled forward probabilities for each prefix/full panel, independent log-domain
checks, and full-minus-prefix conditional suffix logprobabilities. These are
model-conditional probabilities with supplied C, NOT plaintext accuracy/prediction.

For each full fixture, set Mfrom688prefix cells and swap Crows Mand82(if M<82).
Training marginal product must be invariant; report actual suffix logprobability
change and affected rank coverage without selection/refitting. Include32raw
global relabelings of fixture0, transporting Q, invariance only. No fabricated
decoder letters from hidden posterior or language-favored snippets.

## Actual corpus, coordinate/input integrity and stop

Load ALL1036canonical symbols solely from unchanged data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Zero-based/header-inclusive/half-open. Report only causal repeat-rank coverage,
Mfrom688prefix cells, and the resulting exact unidentifiable-tail scope for the
proposed INDEPENDENT-PANEL marginal likelihood. No target F/C/Qfit, target
likelihood/key search, source/word/letter fit, or plaintext claim. Suffix348cells
are already exposed; rank-coverage diagnostics are not independent predictions.

Budget:64tiny fixtures with at most5!decks×2^3plaintexts per panel,2complete
small raw distributions,3fixed counterexample tests,16full supplied-key streams,
16tail transports,32renamings. No native solver/optimizer, unknown-key fit,
extra literature acquisition, or enlarged test after outcomes.

Save exact protocol/code/input/key/channel/model/resource hashes, all Fraction
values, original likelihoods/aliases/UNKNOWNs and independent audit. Append one
scoped ledger entry, review only ledger manifest hash, run python -B verify.py.
Any later optimizer must respect the common-Qjoint/identifiability limitations
and have separately frozen recovery/selection/controls gates. This is not a
replacement of the actual full solving objective by a probability identity.
