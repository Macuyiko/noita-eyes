# Five-state fragment compatibility and reverse ambiguity

Five hidden states suffice to generate each observed ordered pair in
isolation under universal no doubles. With N785's exact exclusion at
four states, this fixes the minimum at five for the pair test. Both
header treatments give that result. The exact three-eye test hit its
budget on the Eyes, the matched shuffle, and the known physical control.
Full-corpus five-state compatibility remains unresolved.

## What the fragment test checks

For each eye value the model chooses a partial deterministic state
transition. Every state that can emit an eye is disjoint from every
state reached by emitting that eye. This guarantees that it cannot
emit twice in a row, regardless of input. A pair is accepted if the
first eye can reach a state where the second can be emitted. A triple
needs the actual middle transition between those two boundaries.
Each fragment can choose its own starting state. There is no input
alphabet cap, common reset, passage equality, or per-input permutation
constraint in the formula.

All seven pair formulas were SAT. The two complete Eyes witnesses
fit all 850 and 843 distinct pairs, respectively. Their tables
accept 721/909 and 669/900 triples and zero complete panels.
Neither full nor first-seven blind triple search found a candidate
on the N786 plant, although pinning the known table satisfies both
triple formulas. All seven blind triple calls reached 300,000 or
300,001 conflicts and ended UNKNOWN.

For retrospective prediction, fit only the first seven panels and
freeze the pair tables before checking the last two.

| Case | Pairs on W4/E5 | Triples on W4/E5 | Complete panels |
|---|---:|---:|---:|
| Eyes, raw 0 retained | 180/206 | 127/212 | 0/2 |
| Directed-pair-preserving shuffle | 180/206 | 127/222 | 0/2 |
| N786 physical plant | 202/224 | 144/230 | 0/2 |

The trained Eyes and shuffle formulas for pairs are identical since
each panel's directed pairs and opening are preserved. The observed
differences in longer fragments are descriptive. This fit also fails
to extend on known physical data and supplies no predictive key.

## A sharp capacity bound for backward decoding

If only the emitted eye and new state are supplied, a reverse step
can be ambiguous even when every input selects a reversible state
permutation. For an eye with d source states and r distinct destination
states among H states, universal no doubles requires d+r≤H.
Backward determinism for that eye requires d=r, so d≤floor(H/2).
With K inputs at each state, unique local readout, and V available
output labels, backward determinism by eye alone thus requires
HK≤V·floor(H/2). At H=5 and K=37 this requires at least 93 labels.

With exactly 83 available labels, there are 185 readout edges and
the reverse-deterministic limit is 166. For d=0,1,2,3,4, the minimum
loss d−r is 0,0,0,1,3, respectively. In particular d−r≥d−2.
Summing gives at least **19** lost distinctions when looking backward
using (emitted eye, destination state). At least ten output labels
must be ambiguous somewhere, since each can supply at most two
edges beyond its reverse-deterministic capacity of two.

A separate explicit five-state, 37-input construction attains the
19-loss bound while using all 83 eyes. Its output transitions partition
into 37 perfect matchings, one for each input. Each matching is a
permutation of the five states. This verifies that the bound is sharp
as a capacity statement. The construction is a control independent of
the Eyes.

The audit independently enumerates starts for all accepted fragment
counts, replays the N786 control forward and backward, enumerates the
7,776 possible single-eye partial functions on five named states,
and checks all 6,845 adjacent input choices in the capacity example.
The target is the full previously exposed `data/corpus.json` in both
first-cell treatments. All raw coordinates are zero-based,
header-inclusive and half-open. The files record input, code, and key
hashes. No mechanism, plaintext, or key is established for the Eyes.
