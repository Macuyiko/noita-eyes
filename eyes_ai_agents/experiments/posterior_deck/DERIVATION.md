# N57 — a whole-key posterior proposal, not a shared-key marginal shortcut

These deductions are conditional on the move-front/homophonic model; they are
not observations of Noita's construction or language.

## Target density

For a fixed initial permutation Qand surjective hard rank map F, the raw panel
deterministically specifies all ranks and plaintext. If any rank is0the raw
likelihood is0. Otherwise let n_lbe the number of active ranks mapped to letterl:

```text
L_m(Q,F) = log P_order3_language(decoded panel)
           - sum_t log n_(decoded_letter_t).
L(Q,F)   = sum_m L_m(Q,F).
```

The language starts with p1then p2then p3then p4conditionals, resetting per panel.
Thus all cells contribute to a normalized generative probability. This is not
N08's overlapping quadgram score minus decoded-frequency KL. The carrier factors
are required even when a proposal changes letter pool sizes; every full trial
score recomputes them. Independent panel plaintext priors do not make Qindependent:
each trial uses the SAMEexplicit Qfor all nine panels.

Uniform priors on Qand all surjective Fgive constant factors on valid states.
The state space is not restricted to the particular pool allocation used to
initialize/generate the positives. Uniform-rank/letter reassignment (rejecting
an empty pool) and pair swaps are symmetric proposals on that space.

## Exact single-panel Qposterior sampler

For the proposal ONLY, use p1and p2as a first-order language model. N56gives the
exact marginal emission E_t(l)after integrating ONEuniform initial deck:

```text
repeat of causal rankk:   E_t(l) = 1/n_l if F(k)=l, else0
new label after Sseen:   E_t(l) = #{r>=S, r>0: F(r)=l} / [n_l*(n-S)].
```

1. Forward-filter normalized letter states with p1/p2and these emissions. If
   Z=0, there is no single-panel posterior; record failure and leave the chain
   state unchanged. Never call this a cipher exclusion.
2. Backward-sample the entire letter path: last distribution alpha_T;
   preceding conditional weights alpha_t(l)*p2(l,next_letter).
3. For each NEWlabel, conditionally sample its rank r>=Sfrom its matching Fpool,
   uniformly among matching ranks (the generic channel version would use C[r,l]).
   Keep its unseen-list index j=r-S.
4. Uniformly order all labels not observed in the anchor. Walk new labels in
   reverse occurrence order, inserting each at its j. The final list is Q'.

Why reverse insertion works: the seen labels form the known recency front block;
removing a fresh label from unseen indexjleaves the other unseen labels in their
previous relative order. Reversing all these removals reconstructs the complete
initial order, including an explicitly sampled never-seen tail. That tail is
sampled, NOTrecovered or identified.

In the uniform permutation prior, each successive unseen-removal index is
uniform over0..n-S-1, and the terminal unseen order is uniform. After multiplying
the collapsed new-label emission by its conditional sampled-rank weight, the
tail sum cancels, leaving C[r,l]/(n-S). Repeated-rank factors stay C[k,l]. Including
the final1/(n-D)!uniform tail probability therefore assigns each Qits exact
joint raw/letter/prior mass. Summing letters and dividing by Zgives

```text
q_F(Q | anchor) = P_order1(anchor | Q,F) / [n! * Z_anchor(F)].
```

The exact Fraction preflight enumerates these paths and reconstructs every deck,
then compares this distribution with a SEPARATEphysical-deck likelihood. Merely
checking that the sampler outputs a compatible deck would not prove this law.
Full-size sample checks separately test the compiled implementation's mechanics
and forward normalizers; they are not an exhaustive83!sampler-distribution proof.

## Metropolis correction preserves one shared deck

During a Qproposal Fis fixed. Let B_m(Q,F)be the first-order anchor likelihood.
At temperature Tthe intended target is proportional to exp(L(Q,F)/T). Because
the proposal is independent of the OLDQ, the Hastings correction is

```text
log alpha = min(0, [L(Q',F)-L(Q,F)]/T
                   - [log B_anchor(Q',F)-log B_anchor(Q,F)]).
```

The normalizer Z_anchorand uniform-deck prior cancel. The Bterm is NOTdivided
by T: the proposal itself was sampled at temperature1. A surrogate first-order
proposal can therefore target the full order3likelihood exactly; it does not
replace its objective or declare the panel marginals independent.

At T1, if the target were also first-order, the anchor contribution cancels,
leaving just the other panels' likelihood ratio. With order3target, correction
also includes the anchor's higher-order-language difference. Large shared-key
changes may still have tiny acceptance; the sampler does not promise recovery.

Each fixed-anchor independence kernel obeys detailed balance, as does their
uniform mixture with the symmetric local Q/Fkernels at a FIXEDtemperature. The
declared changing-temperature finite search is not a stationary posterior
sample or proof of mixing/global optimality. Highest visited training likelihood
is only a heuristic selection rule; suffixes must not select states.

## Information and evaluation limits

The model has one83!initial-order choice and 26!*S(82,26)surjective rank maps,
before any model/resource/selection costs. Arbitrary unused-label order and
homophonic row symmetries can leave multiple keys compatible. Exact Qidentity
is therefore reported diagnostically, not imposed as a plaintext gate.

The four shuffled controls preserve plaintext letter counts and the mechanical
channel, not every named ciphertext histogram or cross-panel copy. They test
language-order sensitivity at matched search budgets; they are not controls for
a Noita signal (no target likelihood is evaluated). Fresh simulated keys and
retrospective source passages are not authenticated historical mechanisms.

The real full objective remains an evidenced mechanism/key, meaningful complete
nine-panel plaintext, and independent distinguishing validation. Neither a
correct proposal distribution nor synthetic recovery by itself satisfies it.
