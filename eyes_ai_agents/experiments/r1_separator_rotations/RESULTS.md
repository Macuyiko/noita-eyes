# Short rotations at word boundaries

Seven of 32 cases exhausted the search without finding a common
separator schedule. The other 25 reached the preregistered time cap.
There was no complete target fit. The even/odd rotation pair
`(+1,-1)` is excluded in both tested reset framings.

| Framing | Exhausted pairs (even, odd) | Unresolved | Fit |
| --- | --- | ---: | ---: |
| Reset at raw 0 | `(+1,-1)`, `(+1,+1)`, `(+2,-1)`, `(+2,+1)` | 12 | 0 |
| Reset at raw 1 | `(-1,-1)`, `(-1,+1)`, `(+1,-1)` | 13 | 0 |

The deck has 83 positions and is shared across all panels at reset.
The modulo-four separator aliases are consecutive in phase order.
A separator updates the deck by `new[i] = old[(i+s) % 83]` with
the signed step selected by the preceding word length's parity.
One- and two-step rotations reuse respectively three and two of
the four separator slots. The ordinary pool locations are free.
The search uses the N1218 first-boundary histories and applies a
necessary modulo-two-or-three constraint to ordinary cells after
the longest possible avoid-previous fallback prefix. Exhaustion
under this relaxation excludes the corresponding exact model.
The scope is the consecutive-alias model and the listed steps.

All 1,036 corpus cells had already been exposed. The raw-0 run uses
all 1,036; the raw-1 framing starts each panel at raw 1 and uses
1,027. Result paths and prefix lengths are local to the framing.
To convert a boundary index to the repository's zero-based,
header-inclusive raw coordinate, add the framing offset. There
are no plaintext alignment, language, or held-out target claims.
No target deck reached the exact ordinary-pool completion stage.

Two full-size arbitrary-deck physical plants both produced blind
relaxed compatible schedules. Both schedules differed from the
generating schedules and both keys differed from the generating keys.
The search also agreed with full
six-slot deck enumeration on 80 tiny separator-only cases. The
audit independently replays the planted generating keys using
known plaintext, verifies each relaxed plant's returned schedule,
checks the ordinary residue condition on 128 extra physical
plants, and repeats the seven exhausted searches. Exact recovery
flags and ciphertext, plaintext and deck hashes for the plants
are in `audit.json`. Target corpus, first-history tables, source
hashes and all 32 outcomes are in `result.json`.

Run from the repository root with
`uv run --no-project python -B experiments/r1_separator_rotations/run.py`
and then
`uv run --no-project python -B experiments/r1_separator_rotations/audit.py`.
