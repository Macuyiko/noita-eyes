# Return gaps constrain two-step wheels

Consider an 83-card wheel in any initial order. An input reads from one
fixed interval of width K, then rotates the wheel by one of a small set
of fixed steps. Eligibility requires every step to be in `[K,83-K]`,
moving the emitted card out of reach and making adjacent doubles
impossible. The rule is reversible because the emitted card determines
its read slot from the current wheel state.

If the wheel turns by either +S or -S, a repeat after three steps can
only move the card by ±S or ±3S. The Eyes include nine such returns.
For example, E1 raw 42 and 45 are both 48. A repeat requires a cyclic
displacement of magnitude at most K−1. Under the no-doubles premise,
±S is already too far. This rules out any step magnitude from 1 through
20 at **any** eligible width. At width 27 it rules out magnitudes 37–41,
and at width 37 it rules out 40–41. Even gaps can net zero, and every
longer odd gap admits all the length-three net displacements because
extra steps can cancel. Thus lag three gives the sharp independent
gap bound for opposite steps. Across all 861 eligible positive-width
and step-magnitude combinations, this excludes 574 in either framing.

## Any two fixed steps

For arbitrary distinct steps a and b, a return after d steps allows
only `d*a + j*(b-a)` modulo 83, for `0 <= j <= d`. We checked all 3,321
unordered step pairs at every eligible width, in both framings. On
this projection the counts agree between framings.

| Read width | Eligible pairs | Excluded by a repeat gap | Remain after the gap test |
|---:|---:|---:|---:|
| 27 | 435 | 111 | 324 |
| 37 | 45 | 6 | 39 |
| 40 | 6 | 1 | 5 |
| 41 | 1 | 0 | 1 |

Each rejected pair and width comes with an explicit limiting repeat. This
tests each return separately. It does not recover a common schedule, an
input-to-step rule, or a wheel order. [Two-step census](two_step.json)

## Coupled trace and uniform-input diagnostics

All 26 remaining signed-step and framing settings at widths 27 and 37
admit a common-prefix plus/minus trace satisfying the repeat gaps. This
relaxation drops the common chart and the requirement that each read slot
always chooses the same direction. All 26 exact planted-key searches
entered solver search after 9.43–12.91 seconds and timed out at the
15-second configured limit. The matching exact target solves were left
unrun. The repeat-gap exclusions are independent of that gate.

The interval-quota
bounds show that a valid width-37 cipher with raw 0 external needs at least
22, 28, or 38 uses of **each** direction across the nine panels for
S=37, 38, or 39 respectively. The corresponding direction-change lower
bounds are 21, 18, and 24. [Quota receipt](quota.json)

If input slots are sampled independently and uniformly, the probability
of a lag-two repeat is at least `max(0,K-D)/K²`, where D is the cyclic
distance of 2S. For m positive slots, there are `2*m*(K-m)` ordered pairs
of first and second slots whose steps cancel. Same-sign pairs contribute
at least `m*(m-D)+(K-m)*(K-m-D)` further triples with a repeated card,
since at most D slots leave the interval. Dividing their sum by K³
gives the bound, with zero used when it is stronger. Exhaustive tiny
sign tables confirm the formula.

After removing each panel's common opening and first differing cell,
the three nonoverlapping raw phase classes have 2, 2 and 1 lag-two returns
among 282, 283 and 284 triples. At width 37, the conservative three-phase
lower-tail values for S=37, 38 and 39 are 0.0588, 0.0409 and 0.0283.
These are descriptive results for uniform independent inputs with private
tails. They do not exclude structured plaintext or a particular wheel key.
[Private-tail receipt](private_tail.json)

All 1,036 target cells were previously exposed and come from
`data/corpus.json`. Coordinates are zero-based and header-inclusive.
The gap exclusions use neither hypothetical plaintext ties nor a selected
wheel chart. The [case receipt](result.json) and [audit](audit.json) record
hashes, physical control keys, and solver timing.
