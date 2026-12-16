# N56 — integrate one unknown initial ordering, without losing the shared-key caveat

This is model-conditional mathematics, not an Eyes mechanism identification.
There are nraw cards, plaintext distribution pi/Markov A, and a column-stochastic
rank channel C[r,l]=P(selectrankr|letterl). Rank0is forbidden. Selecting a rank
emits that card and moves it to the front. A deterministic homophonic decoder F
is included by C[r,l]=1/n_lwhen F(r)=l, else0; n_lis its number of active ranks.

## Exact single-panel emission

Let Sdistinct cards have appeared before the current cell. They form a known
recency-ordered front block. The n-Sunseen cards remain a uniformly ordered tail
after integrating a uniform initial-deck prior. This statement remains true
conditional on any fixed previous plaintext history: removing a particular new
label at a weighted position does not distinguish the relative ordering of the
other unseen labels. Repeat observations rearrange only the known front block.

For an observed repeat, its rank k is its index in that recency block: the number
of distinct other cards since its previous occurrence. Thus

```text
P(observed repeat card | letter l, history) = C[k,l].
```

For a PARTICULAR observed new label, each unseen rank holds that label with
probability1/(n-S), so

```text
P(observed new card | letter l, history)
    = sum_(r=S,...,n-1) C[r,l] / (n-S).
```

The event that a card is new is informative; do NOT condition it away or replace
the emission with an unconstrained missing plaintext. For deterministic F the
new-card emission is the number of l's ranks at/above S divided by n_l*(n-S).
A known repeat emits only F(k), with probability1/n_F(k).

These emissions normalize over every possible next raw card: known front cards
contribute sum_(r<S)C[r,l]; the n-Spossible new labels contribute sum_(r>=S)C[r,l].
Total1. This also explains why first output is uniform1/nand adjacent identical
raw outputs have probability0under C[0,l]=0.

Standard forward recursion alpha_t(l)=E_t(l)*sum_j alpha_(t-1)(j)*A[j,l], with
initial pi, therefore gives the EXACTsingle-panel likelihood averaged over ALL
initial decks. First-order language is only the computational example; the
emission identity can be combined with another explicitly specified plaintext
prior. It is not a claim that Noita plaintext follows this language model.

## One common Q is not many independently redrawn Qs

Write f_m(Q)=P(raw panelm|Q,C,language). Under ONEuniform unknown initial key,

```text
shared joint J = sum_Q product_m f_m(Q) / n!
```

Multiplying the individually collapsed likelihoods instead computes

```text
independent product H = product_m [sum_Q f_m(Q) / n!].
```

This corresponds to a new independent initial order per panel, not N08's shared
reset. JandHcan be on EITHERside of each other. For n3, uniform binary first
letter and deterministic ranks1->a,2->b:

- Two separate one-card panels [0],[0]: each marginal1/3; J=1/6, H=1/9.
- Panels [0],[1]: each marginal1/3; J=1/12, H=1/9.

Concatenating [0],[0]as one panel would yield0instead, because it creates an
adjacent repeat. Neither joining panels nor treating H as an exact shared-key
likelihood/bound is justified. These exact counterexamples isolate key coupling
even when the panel plaintext priors themselves are independent.

For a FIXEDknownQand deterministic F, there is another useful identity:
P(raw|Q,F)=P_language(decoded plaintext)*product_t(1/n_F(rank_t)), provided every
selected rank is allowed. Rank0makes the probability0. This carrier factor is
not the same object as a decoded-text monogram-KL heuristic. No optimizer under
this objective is run in N56, and no old failed fit is retroactively rescored
or promoted as recovered.

## Tail identifiability of H, not automatically of J

Let Mbe the largest number of distinct cards in ANYtraining panel. A first
occurrence has S<=M-1; a repeat has rank k<=S-1<M. Therefore ranksM..n-1are
never addressed individually by a repeat and always appear together inside
each new-card tail sum. Permuting these channel rows leaves every E_tand thus
each marginal and Hunchanged, for ANYlanguage prior.

For the canonical688prefix cells, M=55, so this proposed marginal product can
depend on Crows55..82only through their per-letter SUMS, not their arrangement.
That is28rank positions. It does not mean28!different hard Fkeys necessarily
exist: duplicate rows can make a permutation trivial. For a hard map with tail
counts t_l, the distinct arrangements number28!/product_l(t_l!), possibly1.
No actual F/t_lis inferred here. The statement is a limitation of H, not a
whole-cipher or complete shared-key identifiability theorem.

The frozen n5tail fixture's shared joint also stays unchanged after its chosen
swap. It supplies NOevidence that shared-Qcoupling distinguishes those rows;
no alternate fixture was searched after that outcome. J!=Hcounterexamples and
the proven H-tail symmetry are separate findings.

There are14canonical suffix repeat observations whose causal rank is>=55.
They are potentially sensitive to a heterogeneous tail arrangement; they are
not14wrong predictions or recovered letters. No target C, likelihood or key is
fitted or evaluated. Full initial-key/plaintext recovery remains unachieved.
