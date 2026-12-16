# All constant selected/unselected face-flip schedules fail

The83-symbol corpus cannot be represented by41 two-faced cards plus one
auxiliary eye under any of the eight constant orientation schedules below,
with front-face-only emission and arbitrary card rearrangement. The result
holds with payload starting at raw0, raw1 or raw2, for every auxiliary eye
assignment, arbitrary initial orientations and no plaintext equalities.

The three binary choices are:

* Ordinary unselected cards flip or stay unchanged (global bit g).
* The selected card receives an additional flip or not (bit s), so its net
  flip is g xor s.
* Auxiliary emissions flip all cards or none (bit A).

This covers flipping only the selected card, only unselected cards,
every card, or no ordinary card, with both auxiliary behaviours. N618
already covers g0s1A0; this experiment tests the other seven schedules.
It includes constant-rule fixed-rank move-to-front constructions whose
state updates are reversible permutations and guarantee isomorphism.
The necessary condition relaxes card motion completely, so changing the
rearrangement alone cannot rescue a rejected orientation schedule.

## Exact condition and certificates

Let two consecutive emissions of the same physical card occur at raw
positions i<j. Suppose k auxiliary eyes occur in the half-open interval
[i:j). No other emission of this card occurs between them. The two face
labels must differ exactly when

```
(g*(j-i-k) + A*k + s) mod2 ==1.
```

The selected card receives its additional flip once, after its first
emission. Global advances count all ordinary steps and the selected
auxiliary policy. The equation is independent of all card rearrangements
and panel starting orientation.

For each proposed auxiliary eye, the algorithm finds an ordinary eye that
has no compatible partner among the81 other ordinary eyes. It stores one
violating pair of consecutive projected emissions for every partner. That
eye cannot be assigned a two-face card, certifying the proposed auxiliary
assignment impossible. If no such certificate existed the algorithm would
report UNRESOLVED rather than claim a compatible matching; all tested
assignments here do have certificates.

The complete finite classification consists of8 schedules times3 framings
times83 auxiliary assignments =1992 actual configurations. Every one is
excluded. Including equally searched globally relabeled data, the audit
checks322704 individual partner-failure witnesses. The relabeling is a
mechanical invariance check, not an independent statistical null.

## Calibration and independence

Eight fresh full-shape physical examples exercise the four g1 schedules,
and six more exercise the three missing g0 schedules. All generating face
pairs pass the gap condition in all framings. The audit independently
regenerates face assignments, initial card orders, orientations, markers
and ranks; decodes each input from its known physical state; and reverses
every update to recover the initial state. N618's six earlier physical
examples and selected-only certificates remain unchanged and are referenced
for the remaining schedule. No unknown physical key is claimed recovered.

The producer uses cumulative orientation-clock arrays. The independent
standard-library audit counts raw auxiliary occurrences directly within
each saved interval and checks the equation, both endpoints, absence of
the two candidate faces between them, and coverage of all81 partners.
It also checks2040 short literal step simulations against the formula.
The old selected-only certificates are independently replayed for every
auxiliary choice, completing the eight-schedule coverage. There is no
optimizer, timeout, fitted language model, input-alphabet cap or trusted
isomorph policy.

## Limits and the next distinction

This excludes constant selected/unselected orientation updates for the
specified paired readout, not all orientation ciphers or deck ciphers.
Reading either face via an input choice, flipping a position-dependent
subset, using input-dependent flip rules, more auxiliary symbols or
different output states are outside the model. A packet turnover, for
example, can flip selected and unselected cards according to their current
positions rather than the two constant categories; it has not been tested
or validated here. No new exception was added to repair the rejected rules.

All1036 symbols are loaded from the sole data/corpus.json and previously
exposed. Raw positions are zero-based/header-inclusive; [i:j) is the
clock-advance interval and i,j themselves are emission indices. Whole
panel payloads are checked, with explicit first-cell omissions. There is
no heldout prediction, language, plaintext, key or historical mechanism.

Commands: run.py, schedules.py and audit.py with standard-library uv Python.
Exact input/code/plan hashes and witnesses are in result.json,
schedules.json and audit.json. Baseline verification remains separate.
