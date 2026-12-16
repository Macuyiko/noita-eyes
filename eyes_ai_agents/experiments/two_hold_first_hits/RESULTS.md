# Two holding registers require a wide contiguous read window

For83 distinct cards split into an81-card active row and two holding
registers, the common-reset construction cannot use a contiguous read
window narrower than59 positions at ANY constant rotation stride. With
the simplest unit rotation, it needs at least66 positions. This uses
no plaintext equalities, isomorph policy, language or alphabet-size prior.

This bounds the circular width of a contiguous read window, not the
number of distinct input symbols. A37-symbol key selecting scattered
positions across a wider window is not excluded. Larger-window relaxed
matchings are not working cipher keys. Common arbitrary initial layout,
fixed clock rotation and two holding registers are material assumptions.

## Construction and necessary first-hit condition

An input selects active position p, emits its card, swaps it with one
of two holds, then rotates all81 active positions by a constant stride k.
A fixed hold choice per input permits unique supplied-state inversion.
For exclusion, the test even allows an arbitrary hold schedule, rather
than requiring the schedule to be a function of input.

Until an initially active card first emits, no swap has selected it.
Its initial position q therefore evolves solely by the clock. A first
output at time t requires(q-k*t)mod81 in the read window. Intersect this
condition across all panels containing the card. A card initially in a
hold cannot be the time0 output; otherwise grant it either hold without
release constraints. This conservative relaxation has83 initial-position
slots and needs one distinct slot per card. A Hall deficit excludes it.
The circular location of the contiguous window can be absorbed into the
arbitrary initial active-row coordinates, so fixing its start at0 loses
no such window placements.

## Exact finite frontiers

| Payload raw offset | Unit-stride minimum | Minimum over all81 strides |
|---|---:|---:|
| 0 | 66 | 59 |
| 1 | 66 | 59 |
| 2 | 66 | 59 |

All sizes1..81 were evaluated for unit stride. STRIDE_PLAN.md then freezes
a separate extension over every k0..80, preserving the original result.
For each of243 stride/framing cases, domain inclusion is monotone in
window width. Binary search finds the exact relaxed minimum, with a
perfect matching at that minimum and a Hall deficit immediately below.
These two certificates establish the whole frontier; no key fitting or
heuristic score is used. Every minimum is retained, not just the best one.

At offset0, strides17,20,61,64 attain the59 boundary. At offsets1/2,
24 and57 also attain it. As one concrete certificate, for stride17 and
width58 at offset0, cards18,22,46 have no possible initial active slot.
All three would have to occupy the two holds. Separate Hall certificates
cover the other strides; this example is not claimed to cover them all.

No decoding or full compatibility follows at width59. The grants to
initially held cards omit their actual releases, and fitting every first
output says nothing about subsequent exchanges. An arbitrary head-set
shape, input-dependent rotations or per-panel initial layouts remain open.
The result excludes the simple packed37-position version regardless of
constant stride; it does not establish a59-character plaintext alphabet.

## Controls, independent audit and scope

Eight fresh physical sources use windows1,2,5,13,27,37,55,81 under unit
rotation. Nine further fresh37-window sources use strides0,1,2,3,9,27,40,54,80.
Each has arbitrary common initial cards, target-length panels and holding
route pmod2; there is no coverage conditioning. All true initial positions
survive, and full stride-frontier controls have minima no larger than37.
Exact source/input/key hashes are in result.json and strides.json.

The full-stride tiny check covers22073 six-input words across arrays of
size3..6, all valid window sizes and strides. The independent audit uses
unrotated active registers rather than the producer's rotating lists.
It regenerates all17 sources and17459 physical moves, verifies every
source/key hash, independently rebuilds domains by translating read windows
back from raw first-occurrence times, and checks438 target Hall deficits
and291 relaxed matchings. It also independently runs the22073 tiny cases.
These overlapping checks are not independent statistical replications.

All1036 data/corpus.json symbols retained. Payload offsets0/1/2 explicitly
model1036/1027/1018 cells respectively. All data previously exposed, no
heldout prediction, native solver, language score or significance. Raw
coordinates zero-based/header-inclusive/half-open. This is distinct from
N323's one-hold-per-input array, where active size changes with input count;
N237 already covers the different single-buffer clock under its word
hypotheses and was not rerun. Hashes:

- Unit result.json:
  `201396b95ce9ecdda5beb7d278261358d0ab6186dc800ee0e3ab4489f4250767`.
- All-stride strides.json:
  `73d059ef48030a5de0d7ba379b9c6e0fe0e36059d8cee92143c931c1c6bd964c`.
- Independent audit.py:
  `ea6de46207f36904df733d7bcb6755b2e28b79071895b7a6f6afe7e5251fe587`.

More initial-key or plaintext fitting cannot repair windows below the
certified frontier in this construction. The broader puzzle is unsolved.
