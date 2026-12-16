# N657: fixed pile-routing permutations cannot repair the transfer rule

**Exact conditional exclusion, not a recovered cipher.** Under the three
primary corrected repeated-input hypotheses and shared initial card-to-pile
membership, the following rule fails for any number of ordered piles and any
fixed permutation F of their names:

```text
input(b,r): emit pile[b][r]
remove that card and insert it at the front of pile[F(b)]
```

Only the selected card changes piles. Input determines b and r. Pile lengths,
F, initial orders and alphabet size are unknown; no cap on any of them is used
in the target proof. Within-pile orders may differ between panels. Operations
are required only on valid ranks in realized traces. The known-input inverse
takes the front of pile F(b) and returns it at rank r of pile b, including when
F(b)=b. This is a partial reversible rule, not a total fixed-state permutation
for arbitrary pile lengths.

## Why all cycle lengths can be checked together

Let c initially occupy phase x[c] of a length-k cycle of F. Before raw t,
its phase is x[c]+n[c,t] mod k, where n counts earlier retained outputs of c.
Aligned equal inputs selecting outputs c,d therefore require

```text
x[d] - x[c] = n[c,t] - n[d,u]  (mod k).
```

Every signed cycle in this label graph must have integer defect divisible by
k. A connected component's admissible cycle lengths divide the gcd of its
cycle defects; gcd0 means this necessary test imposes no restriction. Cards
connected by these equalities must lie in the same cycle of F, because powers
of a permutation cannot take cards from different pile cycles to the same pile.

For all three hypotheses, the largest component has68 labels. Two checked
signed cycles have defects-5 and-8, so its gcd is1. In particular,
3*(-5)-2*(-8)=1. Its F-cycle length must therefore be1: every one of these
68 labels belongs to the same fixed pile. No enumeration cutoff on k or on
the number of other F-cycles is needed for this deduction.

## The fixed-pile contradiction

Since F is a permutation and this pile is fixed, no other pile routes cards
into it. Its update is now ordinary move-to-front. A previously emitted card's
rank equals the number of distinct cards in its pile emitted since its previous
appearance. The following N629 certificate was recomputed from the corpus:

| E2 raw position | Eye | Previous occurrence | Intervening distinct eyes | Required rank |
|---:|---:|---:|---|---:|
|47|64|33|E2[34:47), all in the68-label component|12|
|82|57|34|E2[35:82), all in the68-label component|38|

These two positions are aligned equal inputs under the first hypothesis.
They cannot select two different ranks. Thus even fixed points of F cannot
repair the all-hypothesis model. The old static-list obstruction is used only
after the new integer-cycle calculation forces a fixed pile; static membership
was not silently imposed on the migrating cards.

## Assumptions and precise limits

The only plaintext assumptions are offsets1 onward in
E2[39:71)~E2[74:106), E4[57:90)~E5[58:91),
E4[68:102)~W4[71:105). These are not established plaintext equalities.
Positions are raw zero-based, header-inclusive and half-open. Retained starts
0,1,2 each yield the same68-label gcd1 and12-versus38 contradiction. Those
related framings are not independent replications.

Every individual hypothesis and every pair has only gcd0 components. They
survive this necessary modular test; no compatible complete key follows.
All target data were previously exposed. No language, header function,
statistical significance, predictive split or broad XGAK exclusion is claimed.

This extends N656's two-pile result through a proved invariant, not an
unregistered sweep over pile counts. Input-dependent destinations, additional
cross-pile transfers, different initial membership, non-permutation routing,
another readout or changed word hypotheses are outside the exclusion.
Changing the alphabet cap, order or number of fixed-routing piles cannot repair
the stated model. The result does not identify which outside mechanism is right.

## Controls and audit

Before target evaluation,164,616 three-step traces exhaust every ordered split
on3/4 cards into2/3 piles, every permutation F, and every card-identity word.
They verify membership evolution, inverse recovery and repeated-card ranks
when a pile is fixed. The independent audit enumerates bank assignments,
within-bank orders and valid input choices instead of producer card words.

Nine fixed fresh full-length sources cover cyclic3/4/5 piles and starts0/1/2,
seeds657000+10*k+start. Random initial decks and ranks1..3 are drawn once.
Source-only validity constraints keep each pile at size>=4. Generation uses
16 workers,10 seconds, first feasible assignment and drawn bank hints. All
nine succeed without retries/resampling. They copy the same input words and
have no adjacent retained ciphertext doubles. These validate an invariant;
they do not demonstrate unknown-key recovery or historical source identification.

Independent audit PASS:

- All164,616 tiny traces;9,243 retained source cells replayed via card positions.
- Source decks and random input ranks independently regenerated; native bank
  assignments physically checked, not claimed bitwise reproducible.
- All source word ties, isomorphic output patterns, size constraints and
  true modular phase assignments checked.
- Integer equations rebuilt using literal prefix slice counts.
- Components/gcd rebuilt with a breadth-first potential calculation, different
  from producer's incremental signed forest and path certificates.
-713 signed-cycle/basis certificates checked by cancellation of every phase
  variable; modular phase propagation for each k2..83 on all21 target cases
  and9 controls agrees with the gcd restrictions. The unbounded-k proof uses
  integer certificates, not this finite modular cross-check.
- The full68-label set, all rank intervals, previous occurrences and the
  selected equality between raw47/82 independently checked.

There is no native solver in the target inference and no timeout exclusion.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/transfer_cycle_modulus/run.py
uv.exe run --no-project python -B experiments/transfer_cycle_modulus/audit.py
```

Receipt SHA256:
43d966d6b9c8f650f3eea038d801747e0e0d0f9ec9e6d1aa37fac4e0ee45c3f8.
Independent audit SHA256:
4e486038733e3a0fd907b9ca512d5d4903a3102185f80dac769d190875595b5c.
Exact corpus, source/input/key, plan and code hashes are in result.json.
