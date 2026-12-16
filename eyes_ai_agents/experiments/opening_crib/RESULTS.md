# Supplied "the" opening: no coherent continuation

The shared full[1:3]=[66,5] opening motivated ONE supplied crib: every panel
starts with plaintext "the" under one static homophonic map. Nine first-symbol
values were forced to t,66toh,5toe. These are ELEVEN INPUT ASSIGNMENTS, not
recovered letters. No other opening or language was tried afterward.

The necessary first-letter pooling itself causes no immediate long-run issue:
the nine-label set occurs93times and has three two-cell runs, at W2[14:16],
W2[50:52], E4[63:65], with no triple. This is a conditional consequence of a
static same-first-letter hypothesis, not probability evidence for it or "the".

Both fresh planted fits passed the98percent reserved-character gate:345/348
and342/348. Their private source texts were explicitly modified to start each
synthetic panel with "the" BEFORE encoding. No source edit followed results.
These tests validate capability on those examples, not universal key recovery.

| Case | Training objective/character | Reserved objective/character | Whole text |
|---|---:|---:|---|
| Plant0 | -1.874970 | -1.894183 | 345/348 reserved letters correct |
| Plant1 | -1.926616 | -1.838378 | 342/348 reserved letters correct |
| Actual | -2.652411 | -4.184912 | Incoherent beyond forced opening |
| Matched control | -2.674659 | -4.059452 | Incoherent beyond forced opening |

All four fits completed8x250000attempts with no timeout, extra seeds, changed
objective or suffix-based selection. All nine actual strings and all nine
control strings were inspected in full. Fragments such as fitted "thereis..."
are NOT plaintext discoveries and were not promoted into new cribs. The supplied
"the" cannot count as decoder success. Actual reserved score is below control;
one control is not a calibrated significance test.

The control changes554cells while preserving per-panel train/suffix histograms,
all pinned-value positions, every occurrence of repeated raw4grams and every
registered isomorph window, plus the no-adjacent-double property. It does not
preserve every unregistered dependency. A global label renaming would have been
merely a key reparameterization here, so that degenerate control was not used.

## Validation and scope

The small N06 engine and language functions in THIS workspace were reused as
read-only hash-pinned dependencies. No old-workspace framework or old fitted
key was imported. A dedicated annealer changes only pinned initialization and
mutation domains; Markov3/monogramKL scoring remains unchanged. The native
annealer receives the688prefix cells only. The wrapper holds the full corpus
and synthetic truth in the same process, but uses348suffix cells/plant truth
only AFTER training-selected maps are frozen. All actual/resource data were
previously exposed, so this is retrospective, not blind evaluation.

Independent scalar Counter/backoff scoring verifies all32restart keys, every
constraint and final score, selected-key rule, complete frozen outputs, planted
truth/key/source intervals and accuracies, control invariants and hash bindings.
It does not replay every proposal or prove global optimality. audit.json includes
every restart-key hash and runtime versions observed AFTER fitting (Python3.13.11,
NumPy2.5.4,Numba0.68.1), not falsely presented as prelaunch runtime pins. inputs.json
binds source/corpus/model/producer/plan/dependency hashes and exact private keys.

Sole full1036 corpus unchanged; canonical zero-based header-inclusive half-open
positions, no header omission. The result is no plaintext lead under this exact
English-letter static map plus supplied opening. It does not exclude English,
homophony, a different first-symbol role, dynamic encryption or another model.
N06's original uncribbed results are not changed. No additional openings follow.
