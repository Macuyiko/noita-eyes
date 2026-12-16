# An alternating clock and reversible visible-state memory

A shared clock leaves the E1/W1 stutter contradiction intact for
one to thirteen eyes of memory. A private starting phase avoids it.
Four complete two-phase, one-eye tables replay the observed transitions
and honor all eight proposed equal-input passages in their respective
entry policies. These tables were fitted to the full exposed corpus.

## Conditional phase rules

The state before a symbol consists of the last m eyes and a phase.
Phase at raw index t is t plus the panel's offset, modulo the period.
For any given input, the transitions must be deterministic and
invertible. Inputs at the eight recorded alignments are assumed equal.
Equal transitions force equal inputs because decoding from the entry
state and the next eye is unique.

- For m from 1 to 13, E1 and W1 must have **different starting
  phases**. They differ at raw 36, then share all of raw [37:50).
  At raw 36+m the aligned transition has identical exit histories
  and differing entry histories. If the phases agree there, the
  assumed common input merges two different states.
- For m=1 with full passage entry, the E4 offset minus the W4 offset
  must differ from 3 modulo the period. E4[67:69) is (26,79) and
  W4[70:72) is (26,63). Equal phases would make the proposed common
  input leave the same state in two different ways. Trimming the
  first aligned symbol removes this premise.
- At m=14, neither restriction is present. All assignments pass
  the local transition check.

These are the only constraints for observed partial transition
injectivity at the tested memory lengths, for **any** clock period.
To check sufficiency at arbitrary periods, the audit temporarily
identifies equal visible transitions even across different phases.
Every possible forward or reverse conflict in this larger graph
still needs one of the phase coincidences already forbidden above.
The independent audit also verifies all 72,800 assignments across
periods 1 through 4, both header framings, and both entry policies.
An exhaustive five-eye physical control verifies the effect of
private phases across 160 transitions and four invertible inputs.

## Complete two-phase compatibility witnesses

Set the W1 offset to 1 and every other offset to 0. For each phase
and each of 37 inputs, the next eye is a permutation of the 83
possible previous eyes, with no fixed points. Different inputs
emit different eyes at each state. Thus the 166-state machine
always decodes uniquely forward, reverses the update given the
input, and forbids doubles. The two tables in each key contain
6,142 entries in total. The four keys cover the two framing and
two entry choices.

| First raw cell | Cipher transitions replayed | Full ties | Trimmed ties |
|---|---:|---:|---:|
| Primer | 1,027 | 236/236 | 228/228 |
| External, raw 1 is primer | 1,018 | 236/236 | 228/228 |

The fit uses one fixed phase assignment and one deterministic
37-input matching completion per case. Independent replay checks
every transition in the tables, every observed input, and every
assumed tie. The arbitrary matching tables were fitted using all
available transitions, without a prediction split. No input
sequence has an established meaning, and the candidate keys have
no demonstrated predictive value. The full 1,036-symbol corpus
uses zero-based, header-inclusive coordinates and half-open ranges.
Input, source and key hashes are recorded in the JSON receipts.
