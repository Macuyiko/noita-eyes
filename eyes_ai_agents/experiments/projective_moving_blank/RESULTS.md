# A reversible projective moving-blank cipher; numeric chart fails compression

This construction is reversible and perfectly isomorphic. It universally
avoids neighboring equal outputs when input 0 is forbidden. Nevertheless,
**every valid initial affine frame needs all 82 input commands on the Eyes'
826 training cells**, exactly as on two structure-preserving controls.
No key, plaintext, language or historical mechanism was recovered.

## The rule

There are 84 positions, the projective line over F83: 0..82 and infinity.
Place tile c at position c and a blank at infinity. Maintain a projective
frame g; initially g(x)=a*x+b. An input p in 1..82 means:

```
old_blank = g(infinity)
new_blank = g(p)
emit board[new_blank]
swap board[old_blank], board[new_blank]
g = g composed_with (x -> p - 1/x)
```

To decrypt an emitted tile c, find its current position z. The unique input
is g^-1(z); then perform the same swap/frame update. The frame identifies
the current blank as g(infinity), so the decoded command is finite.

After a move, the emitted tile occupies the previous blank. Since
T_p(0)=infinity, that tile is now at frame coordinate 0. Thus p=0 would
immediately emit it again, and every permitted p=1..82 avoids it. Conversely,
every ciphertext with no adjacent duplicate can be decoded under any valid
initial frame. Replay alone is therefore uninformative.

For two states, pair their positions by equal frame coordinates and let the
initial board contents define a bijection of the 83 tile labels. Equal input
words access corresponding positions, swap corresponding cells, and update
both frames by the same right composition. The output sequences remain
related by that fixed label bijection. This proves perfect isomorphism for
equal input words; the reverse implication is not asserted. These are moving
boards, not N491's direct projective actions on output labels.

## Exhaustive numeric-chart test

Shared reset frame, numeric tile layout, raw first symbols treated as ordinary
outputs, no plaintext equalities. Search all 82*83=6806 (a,b) pairs; pairs
with b equal to any panel's first tile would decode a forbidden first input 0
and are invalid. Minimize the union of commands over nine floor(4L/5)
prefixes: 826 training symbols, 210 reserved. All target data were previously
exposed; this is retrospective. Actual reserved cells were not fitted/evaluated.

| Case | Minimum command support | Reserved source prediction |
|---|---:|---:|
| Planted 794000 | 37 | 210/210 |
| Planted 794001 | 37 | 210/210 |
| Eyes | 82 | Not evaluated |
| N770 control 770000 | 82 | Not evaluated |
| N770 control 770001 | 82 | Not evaluated |

First minimum key selected in (a,b) order without source input labels; global
input renaming established from training only before source suffix prediction.
No search-time cap was reached: about 0.06 seconds/case, under 120 seconds.

The short census uses an exact simplification: after first emitted tile c,
g T_p has matrix [[c,-a],[1,0]], independent of b. Therefore subsequent decoded
commands depend only on a. All 6806 support counts per case are retained,
with 84 used solely as an invalid-key sentinel. The independent checker uses
explicit 84-point permutations rather than matrix inversion, reproduces every
count, tests the post-first-frame identity in all 558092 applicable (a,b,p)
cases, and directly decodes thirteen selected/random valid keys per case.
It also checks 100 two-state equal-word covariance/inverse examples, every
permitted next command in those states, and the forbidden immediate return.

The planned independent physical audit was completed after the census; source
recovery passed before actual fitting. No result is presented as a blind test.

## Scope and consequence

This excludes a shared affine reset and **this fixed numeric tile chart** with
at most 81 distinct positional input commands, even without plaintext ties.
It does not exclude arbitrary tile charts, different resets, layered input
coding/homophones/tokens, or moving-blank ciphers generally. Positional command
support is not a plaintext character count. The actual/control equality gives
no statistical preference for the mechanism. Do not extend this unchanged
numeric-chart census; a new chart needs independent motivation.

The constructive payoff is narrower but concrete: a short invertible model
can combine perfect isomorphism, no output doubles, and board state that is
not recoverable from the last output alone. Those properties do not require
assuming that every observed isomorph represents repeated plaintext.

Reproduce:

```
uv.exe run --no-project python -B experiments/projective_moving_blank/run.py
uv.exe run --no-project python -B experiments/projective_moving_blank/check.py
```

Sole corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates: zero-based, header-inclusive, half-open intervals. Exact input,
source keys, programs and results are hash-recorded in result.json/audit.json;
source parameters and complete command streams are in inputs.json.
