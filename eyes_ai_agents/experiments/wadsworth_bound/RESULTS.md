# N22 — short plaintext-wheel Wadsworth family exactly rejected

**A three-cell ciphertext certificate rejects the precisely bounded family,
regardless of the unknown cipher-wheel ordering or initial phases. No key,
language or plaintext has been recovered, and the puzzle remains unsolved.**

## Source and family—not a repair of N21

The cached CodeWarrior0 Analytical Overview describes a Wadsworth device with
unequal plaintext and ciphertext alphabets advancing together. It is a
classical mechanism hypothesis, not authenticated developer construction.
Its plaintext-dependent movements differ from N21's fixed+1 positional clock;
no N21 output, phase, key or unavailable plant was altered.

This test fixes:

- A cipher wheel with **83 distinct raw labels, in any unknown cyclic order**.
- A plaintext wheel with **L<=41 positions**, in any order. This includes
  26/27/29/30-position letter/space wheels but not all possible spacer layouts.
- Both wheels advance forward by the same amount per emitted character, no
  more than one full plaintext revolution: movement in[0:L].
- Arbitrary initial wheel phases per panel. No changed output permutation,
  rewiring, backwards steps, hidden emissions or extra plaintext revolutions.

No plaintext alignment, isomorph interpretation, crib or character assignment
is assumed. Repeated symbols/blanks on a plaintext wheel do not enlarge the
maximum movement beyond its total Lpositions.

## Exact proof and source certificate

For a return x,y,x with x!=y, both movements must be positive: moving zero
positions cannot change a cipher label. Each is at most L. On a fixed
83-position wheel, returning to x requires their sum to be a positive multiple
of83. But

```text
2 <= step1 + step2 <= 2L <= 82 < 83.
```

That is impossible for **every** ordering of the wheel. This is not the result
of searching only numeric/affine initializations or failing to find a key.

The first preregistered training certificate is:

```text
W2[21:24] = [12, 21, 12]
```

All three cells are in W2's first floor(2*102/3)=68cells. Training already
excludes the family; no suffix key or plaintext forecast is claimed. This
interior certificate does not depend on interpreting the first cell as a header.

The separate full-corpus diagnostic finds five local return triples:

| Panel | Interval | Values | Entirely in training? |
|---|---|---|---|
| W2 | [21:24] | 12,21,12 | yes |
| E3 | [27:30] | 13,60,13 | yes |
| W3 | [26:29] | 19,43,19 | yes |
| W3 | [76:79] | 37,0,37 | yes |
| W3 | [94:97] | 11,71,11 | no |

There are also60reciprocal directed-bigram label pairs across observed panel
edges. Their exact occurrence coordinates are retained. These counts overlap
and are not independent replications; **one** training triple suffices for the
logical contradiction. No edge is invented across a panel join.

## Calibration and independent verification

- All120cipher orders on a5-position wheel are exhausted for80two-edge-return
  cases. Feasibility is exactly equivalent to2L>=5 for the tested L1..4.
- Another64tiny directed-graph cases agree with exhaustive completion. The
  one-sided bound excludes14, all exactly infeasible;50remain UNKNOWN, including
  some graphs this limited falsifier cannot settle. UNKNOWN is not compatibility.
- Sixteen arbitrary-key, full1,036-cell mechanical plants, four each at
  L26/27/29/30, encrypt/decrypt exactly and contain no reciprocal edges or
  two-step returns. These are mechanics/soundness checks, **not key recovery**.
- Sixteen boundary positive controls at L42 deliberately advance1,41,42 for
  their first three outputs. The latter two steps sum to83, producing x,y,x.
  This proves why L>=42is **not excluded** by the bound; it is not a larger-wheel
  Noita fit chosen after evaluation.
- Sixteen global raw-label permutations preserve all equality/copy/isomorph
  patterns, histogram shapes, lengths, no doubles and all certificate coordinates.
  All are excluded for the same logical reason. They are invariance controls,
  not informative null scores or a significance result.
- The independent checker imports no runner. It physically rotates both wheels
  instead of computing index differences, regenerates every mechanical/boundary
  case, exhausts the tiny orders and verifies every real return/reciprocal
  occurrence and the source certificate. All checks pass.

An initial implementation added an **unplanned** full-visitation assertion to
the synthetic tests. The fixed L27case seed2026102825 has an83-position wheel
but its1,036outputs visit82labels, missing0. Before any target evaluation, only
this extra assertion was corrected to check full length/range and report actual
coverage. No key, seed, phase, plaintext, walk, movement rule, bound or required
soundness check changed; no case was replaced or resampled. Both implementations
replay the same walk and verify its retained key/input hashes. All other31
mechanical/boundary walks visit all83labels. The analysis corpus is unchanged.

## Scope and implications

Under this exact mechanism, the observed return forces **L>=42**. Unknown wheel
keys, plaintext alphabet ordering, initial phases, homophones or repeated
positions cannot repair L<=41. The result does not determine that a larger
wheel is used or establish any actual plaintext-wheel alphabet.

Not excluded: spacer-filled/homophonic wheels of42+positions, extra full turns,
variable output maps, rewired/differently sized cipher wheels, reverse/hidden
movements, or other clocks/ciphers. No such variant was fitted to rescue this
evaluated model. No general language or clock-family exclusion is claimed.

The 83-label property and published lag observations were already exposed.
This is a retrospective exact falsifier, not a discovery p-value. Its purpose
is to avoid investing in key recovery for a mechanism whose rigid prediction
already fails, not to substitute a small successful audit for the full solve.

## Reproduce and evidence

```text
uv run --no-project python -B experiments/wadsworth_bound/run.py
uv run --no-project python -B experiments/wadsworth_bound/check.py
uv run --no-project python -B verify.py
```

- Canonical analysis input: all1,036symbols of `data/corpus.json`, SHA-256
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Results SHA-256:
  `0b40d9353d138074a12fd81e5d9ef47399134c9fe775b185530fc2fb41f99e75`.
- Independent audit SHA-256:
  `ca78e63fd961ffa8d5d5064a8e14bf29ee155f27173e64021d0dcb68bf530a62`.

Coordinates throughout are zero-based, header-inclusive, half-open. Reports
pin protocol/code/source/key hashes; target `key=null` because none was fitted.
Original reports are retained unchanged after evaluation. Baseline verification
does not establish a decryption. Historical mechanism/key, meaningful full-
corpus plaintext and independently distinguishing solution evidence remain
unrecovered; the solving goal stays active and unfinished.
