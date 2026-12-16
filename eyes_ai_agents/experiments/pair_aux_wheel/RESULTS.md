# Independent two-step auxiliary wheel rejected

The registered five-output auxiliary wheel does not fit any of the1573
invariant auxiliary classes permitted by the four corrected repeated-word
hypotheses. All classes fail at each raw payload offset0,1,2. The pair
chart, initial card arrangement, and pair-head alphabet need not be fitted
to establish this necessary contradiction.

## Construction and scope

The N635 pair branch reads two varying nonpivot positions, emits their
unordered card pair, and cycles the two cards through a fixed pivot.
Its five auxiliary outputs are replaced here by a phase z mod5. Either
of at most two distinct nonzero steps advances z, then emits its wheel
label. Pair steps leave z unchanged; auxiliary steps leave cards unchanged.
The known-state output identifies the input and the update inverts. Card
renaming together with an auxiliary phase shift preserves equality
patterns under repeated input words. Both branches guarantee no adjacent
doubles for arbitrary inputs. A35-pair-head plus2-step instance has37
inputs, without an arbitrary per-letter permutation table.

The test permits every wheel chart up to phase rotation, every nonempty
nonzero step set of size<=2, arbitrary per-panel initial phases, and
partial-map relative shifts. No pair chart or language is assumed. The
four trimmed hypotheses are E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105), and
E1[33:50)~W1[33:50), applied at offsets1..L-1.
Their auxiliary class is a union of observed relative-map components,
giving1573 five-sets. These plaintext ties remain hypotheses.

## Simpler certificate and model-conditional corollary

Every candidate auxiliary set has a panel fragment of this form:

```text
auxiliary eye x, zero or more nonauxiliary eyes, auxiliary eye x
```

with no auxiliary eye inside the gap. Consequently the auxiliary-only
subsequence repeats an eye immediately. Nonzero wheel steps cannot do
that. All1573 choices fail this preliminary obstruction; no target
rejection depends on step-count or phase-chart optimization.

loop_certificates.json saves one raw witness per auxiliary class after
raw offset2; the same witnesses also lie in offsets0 and1. Each witness
is [panel_index,first_raw_position,last_raw_position,eye]. Coordinates
are zero-based/header-inclusive; intervals elsewhere are half-open.
The audit checks equal endpoints and absence of auxiliary symbols in
each intervening raw interval. All1036 corpus symbols are retained and
were previously exposed. No cap/UNKNOWN occurs.

This gives a separately stated broader deduction: an independent auxiliary
subsystem cannot both (a) have its state unchanged by pair inputs and its
output/update depend only on auxiliary state/input, and (b) forbid adjacent
auxiliary output doubles for every auxiliary input word. Deleting the
pair steps would preserve its execution, contradicting these certificates.
This deduction does not require a cyclic wheel, two-step cap, or particular
pair update. It still requires the four input-word hypotheses to limit
auxiliary membership. It does not exclude independent auxiliary mechanisms
that can double for some input words, pair steps advancing auxiliary state,
or auxiliary readouts depending on the card arrangement.

Universal no-doubles is an added construction requirement, not a consequence
of the observed absence of adjacent doubles in this finite corpus. N635's
static-auxiliary prototype remains a compatibility construction rather than
an Eyes fit; this experiment rejects the registered attempted completion.

## Checks

Four fresh physical sources640000..640003 use random pair/wheel charts,
independent panel starts, random two-step choices, and uniform inputs over
35 pair heads plus2 wheel steps copied at the four windows. Their invariant
auxiliary-set counts are262,373,70,16. Each true class is the sole surviving
class for every framing; each has four equivalent phase-multiplier key
representations, including the generating normalized chart/steps. This is
auxiliary recovery on controls, not recovery of pair charts or plaintext.

The independent audit regenerates4144 source outputs via identity-to-
position updates and independently constructed input-equality components.
It reuses the hash-pinned independent N639 map/class enumerator, imports
neither producer nor producer helper, and checks6882 class/framing cases.
Its wheel checker uses powers of five-cycle successor permutations.
All1940 length-six wheel words across permitted step sets and starting
phases verify inverse updates, unique known-state decoding, isomorphism,
and no-doubles. No statistical significance or predictive target key is
claimed. The failed registered model was not expanded after evaluation.

Commands:

```text
uv.exe run --no-project python -B experiments/pair_aux_wheel/run.py
uv.exe run --no-project python -B experiments/pair_aux_wheel/audit.py
```

result.json pins corpus, helper, plan and producer hashes and all source,
input and key hashes. Receipt SHA256:
f9d3b7db16cbc1d01487eae69d22bb5c9f5bc81748d24dd970d61a32664422c2.
Independent audit SHA256:
63731cc991c7302d3bb0e0a3b6955ee10c4be10b40ab306449b1c906b7d22587.
Raw loop-certificate SHA256:
03a5b45f12bd92fac7fb4ce52761101fa99fe3803cad5e2dcd0113cf6061b1a3.
