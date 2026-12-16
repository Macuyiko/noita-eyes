# A shared deck cannot reproduce the close two-panel fits

The seven-edit E1/W1 fit from N1227 cannot be reduced to one
starting deck, even if the second panel may start at any of its
83 cyclic rotations. This is an exclusion of every seven-edit
alignment under that entry rule, including the other necessary
survivors from N1227, rather than a property of the saved key alone.

The same bounds apply to both tested models: a common reset
with any fixed permutation, and a common 83-cycle with a free
per-panel rotation of the initial deck.

| Pair | Raw start | Proven lower bound on code edits | Next unresolved test |
| --- | ---: | ---: | --- |
| E1/W1 | 0 | 10 | 10 untested |
| E1/W1 | 1 | 9 | 9 capped |
| E4/W4 | 0 | 11 | 11 untested |
| E4/W4 | 1 | 10 | 10 capped |

The raw-0 tests exhaust through nine edits for E1/W1 and
ten for E4/W4. At the largest tested budget, the raw-1
searches hit 500,000 prefix nodes in both directions.
No compatible target alignment was seen. The two capped
cases leave open the corresponding exact edit budgets.
There is no new chart witness.

## Construction tested

Every input selects a fixed read head and the deck applies
the same update at every cell. A code match at positions i
and j imposes a clock edge from the left emitted label to
the right. Under a common reset its exponent is j-i.
For a full cycle and a free entry phase delta, it is
j-i+delta modulo 83. Both labels live in the same chart,
so a matched label at equal positions fixes phase zero.

For a full cycle, a connected component's label positions
are affine expressions in delta. A closed walk fixes or
rejects possible delta values. Two distinct labels at the
same position reject that delta as well. For a shared
arbitrary permutation at phase zero, each component needs
a cycle length consistent with every closed walk and with
distinct label positions. Neither test attempts to pack
separate components, so a failure is necessary evidence
against the physical model and a pass would need a lift.

The search counts exact completions beneath a contradictory
prefix and discards them together. For example, the raw-0
E4/W4 ten-edit case exhausts 20,577,235,920,409 candidate
alignments using 305,473 prefix visits. It does not inspect
each alignment separately. The reverse pass maps a reversed
offset d back to the original exponent `len(right)-len(left)-d`.

## Verification

All 1,036 target cells were previously exposed. Each query
uses its complete pair in the stated reset framing. There
are no plaintext correspondences or language assumptions.
The comparison counts edits of selected read-head codes.
The audit recomputes every path census independently and
agrees with direct per-phase propagation on 19,920 checks.
The primary run checks 260 small prime-size fixtures and
two physical 83-card plants. The reverse run retains the
planted phases under both shared and shifted entries.
Coordinates are zero-based and header-inclusive after
adding the framing offset to saved local positions.

```text
uv run --no-project python -B experiments/clock_reset_probe/probe.py
uv run --no-project python -B experiments/clock_reset_probe/next_budget.py
uv run --no-project python -B experiments/clock_reset_probe/reverse.py
uv run --no-project python -B experiments/clock_reset_probe/audit_probe.py
```
