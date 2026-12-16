# Reusing the trigger after the second event

The common-reset R3 model requires a **third global trigger column by raw 23
at width 27, and by raw 27 at width 37**. These bounds apply to the same 42
structurally no-double strides from N1167. They hold even if each trigger
chooses a fresh deck, provided the emitted trigger card always lands at the
same slot outside the read window.

| Width | Two-event prefixes | Compatible with the next cell column | Latest third trigger |
|---:|---:|---:|---:|
| 27 | 8,510 | 6,675 | 23 |
| 37 | 4,058 | 3,215 | 27 |

The one-column test first checks an independent matching for each frame and
intersects their supported landing slots. This rules out 2,678 prefixes.
Across the survivors it propagates the requirement that one fixed bijection
relates the before and after positions of every card at every trigger.
The fixed-map propagation added zero exclusions at this depth. This is a
local necessary test, and it leaves exact feasibility of the surviving fixed
maps unresolved.

The third-event projection uses the common landing alone. It intersects the
supported landing slots as ordinary rotations continue and tries every possible
trigger label in every active frame. A still-ordinary prefix can reach raw 23
or raw 27 respectively, but cannot continue past it. There is also no feasible
third-event column after those positions. Each latest third position is
attained by just one relaxed descriptor. The width-27 descriptor uses stride
39, first event `(7, 60)`, second event at raw 10 on virgin/changed labels
42/78, and landing 27–35. The width-37 descriptor uses stride 40, first event
`(6, 2)`, second event at raw 11 on labels 60/55, and landing 69–73.

The [one-column audit](audit.json) independently checked all 2,678 exclusions
and 118 retained candidates, 69,120 miniature physical keys and both large
controls. The [third-event audit](third_audit.json) checked 67 target
descriptors including both latest cases, 54 miniature descriptors, and
69,122 physical keys including the two large controls. Both physical plants
retain their true third event and landing. The two audits use the same
physical controls and do not provide two independent replications.

Run `run.py`, `audit.py`, `third.py` and `third_audit.py` from this directory
with `uv run --no-project python -B`. The [one-column plan](PLAN.md) and
[third-event plan](THIRD_PLAN.md) define the tests. All 1,036 previously exposed
Eyes symbols were loaded. Raw positions are zero-based and include the
external raw-0 symbol. The bounds leave the key and plaintext unresolved.
