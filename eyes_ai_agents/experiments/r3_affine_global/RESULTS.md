# Full affine-state R3 solver on the compact arbitrary-deck control

Both global encodings entered active search and timed out without a
training fit. Supplying the true trigger schedule recovered all 83
starting slots and all 242 held-out inputs. For this control the
schedule determines the deck uniquely: its 86 allowed label-slot
edges include just the 83 edges supported by a perfect matching.

| Run | Active search began | Final elapsed | Branches | Result |
|---|---:|---:|---:|---|
| Known schedule, native product | 0.07 s | 0.08 s | 0 | Exact deck and reserve |
| Blind native product | 1.26 s | 85.83 s | 675,779 | UNKNOWN |
| Blind linear head bits | 2.60 s | 85.66 s | 892,750 | UNKNOWN |

Use 16 workers per run. The same 785 training cells and 242 reserve
cells as the compact N1155 control are used. The normal stride is 37.
The supplied trigger is the lookup `G(j) = 2j+1 modulo 83`.
The starting deck is an arbitrary shuffle, rather than a restricted
affine chart. Shared trigger shapes are true on the control.

The state at a tree node is a map from current head to initial slot,
`a*h+b modulo 83`. Normal moves advance the intercept by `37*a`.
The trigger doubles the multiplier and advances the intercept by `a`.
Every emission links the resulting slot to the same global label
position. Both encodings use bounded modular wraps. The native version
uses an integer product, while the bit version uses linear terms
conditionally equal to the multiplier. Both use the full training
tree at once and share the parent state across forks.

The audit independently replayed all 1,027 physical cells, checked
the oracle's affine states and emissions, verified the fixed-schedule
uniqueness by alternating paths, and checked 251,822 bit-and-wrap
cases. It also verified recovery when the schedule is pinned in the
bit formulation. The experiment leaves blind recovery unresolved,
both in this compact test and for arbitrary trigger permutations.
No Eyes key was fitted. The corpus, model and native logs are pinned.
