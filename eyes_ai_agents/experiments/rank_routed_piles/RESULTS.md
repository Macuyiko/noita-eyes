# N658: rank-dependent transfer survives the necessary parity equations

**No target mechanism or key is established.** Unlike fixed pile routing in
N656/N657, rank-parity routing is consistent with the necessary bank equations
from all three primary trimmed repeated-word hypotheses. This is parity
compatibility only, not a physical pile-order/rank witness or plaintext.

The concrete two-pile rule is:

```text
input(b,r): emit the card at zero-based rank r in pile b
remove it and insert it at the front of pile b XOR (r mod2) XOR phase
```

Phase0 crosses on odd ranks; phase1 crosses on even ranks. Both were fixed
before target evaluation and both pass. Given the input, inversion takes the
destination front and restores the card to source rank r. Valid ranks must
exist; operations are partial, not total permutations for every pile split.
The output identifies a unique card, so a known physical state also identifies
its input(b,r). Initial membership is shared across panels; within-pile orders
are arbitrary. No target alphabet/rank/pile-size cap or language is supplied.

## Exact scope of the equations

Each variable is either one card's initial pile bit or its post-output pile
bit at a particular retained position. A card's pre-output pile is its previous
post-output bit, or its initial bit at a panel's first appearance.

For a repeated card, let S be the distinct cards emitted since its previous
appearance. Its current rank equals the number of S cards currently in its
pile. Every output inserts at a front, so last-insertion order determines this
rank regardless of initial order. For binary pile bits, a same-pile indicator
equals1 XOR the two bank bits. Writing m=|S| mod2 gives the exact necessary
linear equation:

```text
post[t] XOR ((1 XOR m)*before[t]) XOR XOR(post[last[d]] for d in S)
    = m XOR phase
```

Equal inputs imply equal pre-output and equal post-output bits. The test uses
only offsets1 onward of E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). These are plaintext hypotheses,
not observed input equalities. Coordinates are raw zero-based, header-inclusive,
half-open. No additional stutter or Caboose equalities are applied.

First-appearance post bits are free in this relaxation. Full integer ranks,
initial within-pile orders, rank availability and the complete input alphabet
are not enforced. SAT assignments are therefore not physical cipher keys.
No target inference uses a native solver or time limit: exact Gaussian
elimination supplies matrix ranks, dimensions and checked binary assignments.

## How much do the word hypotheses constrain this relaxation?

| Retained start | Variables | Repeat-only rank | Repeat-only free bits | All-three rank | All-three free bits |
|---:|---:|---:|---:|---:|---:|
|raw0|1119|474|645|635|484|
|raw1|1110|469|641|630|480|
|raw2|1101|460|641|621|480|

Each alignment has two necessary bank-bit equalities, giving192 added rows.
Together they add161 independent binary constraints in every framing and both
routing phases. All individual and pair policies also remain consistent.
All48 phase/start/policy systems are SAT; the two phases have identical
coefficient matrices but different right-hand sides. They are not independent
replications or two discovered cipher keys.

These dimensions measure only this affine relaxation. They do not count
physical keys, legitimate plaintexts or historical cipher candidates, and give
no discovery probability or statistical significance. In particular, removing
161 free bits still leaves a large space, much of which may fail full rank and
order constraints. The meaningful next refinement is exact integer recency
ranks and first-appearance order feasibility, not treating the displayed
assignments as a decryption or collecting arbitrary affine witnesses.

## Controls and independent audit

Before target evaluation,16,656 three-step physical traces cover every ordered
two-pile split on3/4 cards and both routing phases. They verify exact repeated
ranks, bank-parity recurrence and known-input inverse. Sixty-four small linear
systems are checked by full Boolean enumeration, including inconsistent cases
and exact SAT solution counts versus the reported affine dimension.

Twenty-four fixed fresh full-length sources use four seeds per phase/start,
658000+100*phase+10*start+i. A random83-card deck is split41/42. Input ranks1..8
are drawn once and the same three input words copied. Source-only constraints
keep prefix size imbalance within24, so piles never shrink below17 cards.
Generation uses16 workers,10 seconds, first feasible assignment and drawn bank
hints; all24 pass without retries/resampling. Positive ranks guarantee no
adjacent ciphertext doubles in these controls; this rank restriction is not
imposed on the target. Controls validate the invariant, not unknown-key recovery.

The independent audit imports no producer. It regenerates source decks/ranks,
replays24,648 retained output cells by card positions, checks true initial/post
bank bits, word ties, output isomorphs, size bounds and input/key/output hashes.
It rebuilds equations using literal recency scans and same-pile indicators
rather than producer's simplified expression. It independently eliminates with
lowest pivots rather than highest, verifies all ranks/dimensions and every
returned assignment, and repeats the tiny physical and matrix oracles. PASS.

All target data were already exposed. No untouched predictive split, language
score, significance, full-key recovery or general compatibility claim is made.
The existing fixed-routing exclusions remain unchanged because this rule has
input-dependent destinations.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/rank_routed_piles/run.py
uv.exe run --no-project python -B experiments/rank_routed_piles/audit.py
```

Receipt SHA256:
30d0d802ead019ee9c6215f3b0c2b889e673da467b6093b5f4f888cdf5ece019.
Independent audit SHA256:
d56df0d7a4a72a19827cfbc91e4c56824940cac262ec5d0574a3ccd9d1a71bfd.
Exact corpus, source/input/initial-key, equation, code and plan hashes are in
result.json.
