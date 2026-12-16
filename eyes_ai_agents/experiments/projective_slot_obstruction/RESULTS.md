# H3 alone obstructs a common-chart projective moving blank

**Conditional exact exclusion, independent of the tile chart or input alphabet.**
If H3 represents equal input words, no moving-blank cipher with a common initial
tile layout and fixed right-composed fractional-linear frame updates can realize
it. Both full H3 and its one-cell-trimmed interpretation give the same certificate.
This strengthens N794's numeric-chart result; it is not an exclusion of moving
blanks generally or a proof that H3 represents equal plaintext.

## Why the relative motion acts on initial slots

Give the initial blank slot token 0 and tile c's initial slot token c+1. These
are distinct position identifiers, not numeric coordinates or plaintext labels.
From ciphertext alone, follow the blank: when tile c is emitted, its current
position becomes the new blank, and tile c moves to the old blank. Thus every
output determines two initial-slot identifiers, before and after its swap.

Suppose two frame states g and h process the same input word. Every input
right-composes the same map, so their relative position map h g^-1 stays fixed.
It carries every before/after blank position on one trace to the corresponding
position on the other. With a common initial layout q, each observed token pair
x->y therefore requires h g^-1(q(x))=q(y). Different initial frames are allowed.
Only the common initial layout and fixed per-input right-composition matter.

## Four edges from H3

For E4[68:102) against W4[71:105), the transported partial map is injective on
28 tokens. The following edges are enough. The cited cell pair uses the blank
**after** emitting those outputs, not the raw ciphertext labels themselves.

| Token edge | E4 cell | W4 cell |
|---|---:|---:|
| 35 -> 44 | 73 | 76 |
| 44 -> 35 | 76 | 79 |
| 57 -> 58 | 71 | 74 |
| 58 -> 37 | 69 | 72 |

All four edges also lie in E4[69:102) against W4[72:105). No H1, H2, H5,
stutter equality, previous output equality, input alphabet cap, numeric tile
chart, or shared initial frame is assumed.

## Field-independent proof

Any fractional-linear map F with an exact two-cycle u<->v can be conjugated
so u and v are infinity and zero. Its matrix then has the form

```
[[0, b], [c, 0]],   b*c != 0.
```

Its square is b*c times the identity matrix, so F^2 is the identity projective
map. This works in every characteristic and over every field.

The first two edges force such a two-cycle. The other two require
F^2(q(57))=q(37), contrary to q(57)!=q(37). Arbitrary injective relabeling,
different reset frames, a larger field or unused projective points cannot
repair this certificate while retaining these premises.

## Validation and limits

The independent checker rebuilds all token traces by explicit physical board
swaps (producer uses last-occurrence location updates), checks all four edge
occurrences in both intervals, and checks two fresh full-1036-shape sources.
Those sources have arbitrary tile layouts, 37 commands, independently chosen
per-panel affine reset frames, and a planted H3 equal-input word. All 2072 source
cells replay, and each transported map agrees with its true relative frame.
These are supplied-key structural controls, not unknown-key recovery.

Additional checks enumerate all projective actions over F2/F3/F5/F7/F11 (1806
actions total) and every normalized map swapping zero/infinity over F83 (82).
They retain every true action and validate the cycle lemma. A non-projective
84-position permutation with a 2-cycle and a separate 3-cycle realizes all four
edges: the obstruction is genuinely specific to projective frame geometry.
The all-field conclusion follows from the proof, not finite sampling.

The raw H3 isomorph is an observation. Interpreting it as equal input words is
a hypothesis. Alternatively, panel-specific tile charts, state-dependent
frame rules, different readouts or non-projective position actions can leave
this scope. No plaintext, historical key or mechanism is recovered. No
statistical rarity, blind holdout or forecast is claimed. Do not attempt
arbitrary-chart projective fitting under the unchanged H3 premises.

This experiment audits the proposed H3 reading directly. N491 concerned direct
projective output-label maps and overlapping E4/E5 windows; N723 concerned
transported slots under nine-card actions. Neither is this certificate.

Reproduce with `uv.exe run --no-project python -B` followed by
`experiments/projective_slot_obstruction/run.py` and then its `check.py`.
Coordinates are zero-based, header-inclusive, half-open. Sole corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Exact input, source-key, source-command and program hashes are recorded in
result.json/audit.json; source keys and complete streams are in sources.json.
