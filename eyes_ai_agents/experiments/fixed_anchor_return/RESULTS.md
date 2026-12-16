# Return bounds for absolute-anchor deck swaps

A single fixed swap anchor with a constant nonzero rotation requires at least
81 readable positions in a contiguous window, or at least 79 positions in an
arbitrary read set. This bound allows the absence of doubles to be incidental.
It holds with or without the first symbol of each panel. The zero-rotation
version needs at least 82 readable positions because only the read set and
anchor can emit any of the 83 observed labels.

## Why the single-anchor bound holds

The step reads a head, swaps its card with the absolute anchor `a`, then rotates
the entire deck right by `S`. The emitted card lands at `(a+S) mod 83`. Before
its next emission it cannot be read, and it can be moved by a swap on another
card only when it sits at `a`. Since 83 is prime, with `S != 0` it first returns
to `a` immediately before the read at lag 83. Therefore a return at lag `g <= 83`
forces `(a+g*S) mod 83` to be readable. Both framings give 79 distinct such
lags. Checking every `a` and nonzero `S` puts the shortest contiguous window
covering the required positions at width 81. These are necessary bounds.

## Two and three anchors

The complete one-card census covers 2,433,228 configurations at width 27 and
1,349,663 at width 37, each in both framings. It assumes a contiguous read
window and requires every allowed anchor to land outside that window after
rotation. This guarantees zero doubles. Each test keeps all possible
trajectories of a marked card, then requires one common starting deck to
satisfy the first-read constraints across panels. It allows the anchor choice
to vary by step. No plaintext equalities are imposed.

| Width | Anchors | Raw 0 included | Raw 0 external |
|---:|---:|---:|---:|
| 27 | 1 | 0 | 0 |
| 27 | 2 | 446 | 510 |
| 27 | 3 | 330,368 | 330,850 |
| 37 | 1 | 0 | 0 |
| 37 | 2 | 5,958 | 6,052 |
| 37 | 3 | 335,386 | 337,046 |

The paired check then tests every surviving two-anchor configuration on four
distinct local patterns. For example, W2 raw `[73:80)` reads
`23,32,31,64,23,35,32`. Tracking only 23 and 32 gives `A B · · A · B`, with
each step now required to update both cards using the same swap. The entry
state remains free for each window. The survivors are local compatibilities.

| Width | Raw 0 included | Raw 0 external |
|---:|---:|---:|
| 27 | 446 → 346 | 510 → 394 |
| 37 | 5,958 → 5,312 | 6,052 → 5,376 |

This scope concerns fixed absolute anchors and constant full-deck rotation.
The displacement rule `swap(i, i+D)` and per-letter rotation amounts are
outside it. The multi-anchor results do not cover scattered read sets or
incidental absence of doubles.

## Verification

All 1,036 target symbols come from `data/corpus.json` and were previously
exposed. Coordinates are zero-based and header-inclusive. The [census
receipt](result.json) and [paired receipt](joint.json) record hashes and
per-configuration results. The [independent audit](audit.json) checked 13,612
arithmetic cases, 2,580 scalar cases, all 1,538 paired rejections, 768 surviving
paired checks, four physically generated controls, and miniature exhaustive
scalar and pair tests. No jobs hit the cap. See [census plan](PLAN.md) and
[paired plan](JOINT_PLAN.md) for the budgets and model definitions.

```text
uv run --no-project python -B experiments/fixed_anchor_return/run.py
uv run --no-project python -B experiments/fixed_anchor_return/joint.py
uv run --no-project python -B experiments/fixed_anchor_return/audit.py
```
