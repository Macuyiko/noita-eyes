# Affine swap partners on the 83-slot deck

Read slot i, emit its card, swap with j=A+u*i, then
rotate right by S modulo 83. The partner map is
injective, so u is nonzero. One starting deck is shared
across panels. The only target is the full 1,036-cell
corpus, or all 1,027 body cells when raw zero is
external. All positions are zero-based, header-inclusive
and half-open. No equality of plaintext is assumed.

## Exactly which slopes admit a wide contiguous window?

The emitted card lands at T+u*i, where T=A+S. For a
contiguous window R=[0,K), a double is impossible for
every input pair exactly when R and T+uR are disjoint.
Equivalently, T must avoid all differences r-u*h
with r,h in R. Independently enumerate all 82 slopes
and 83 offsets by these two equivalent definitions.

Only slopes +1 and -1 reach widths 29 through 41.
These are the fixed-distance and mirror rules. The
only other slopes reaching width 22 or higher are
2, -2 and their multiplicative inverses. Each reaches
28, with one compatible landing offset at that width.
This is an exact constraint on the geometry with a
contiguous window and universal avoidance of doubles.
It does not rely on ciphertext repeat alignments.
The constant-partner case is outside the injective
partner premise.

## Checking the four additional slopes

At each width, use the N1103 shared-prefix tree.
Every surviving head at a step must support a
compatible position for each card across that
swap and rotation. Require distinct positions
at forks and matching at the common root. At zero
rotation, at most 2K positions are ever touched,
which cannot cover all 83 labels on a shared deck.

| Width | Legal settings per framing | Ordinary survivors | External survivors |
|---:|---:|---:|---:|
| 28 | 328 | 270 | 172 |
| 27 | 1,312 | 922 | 588 |
| 26 | 2,296 | 1,396 | 802 |

These checks are necessary conditions for an arbitrary
starting deck. A survivor is an unresolved setting.

## A different window shape gives a different answer

If the read positions are arbitrary, they must form
an independent set on the cycles of the landing
permutation. When u differs from 1, translate its
fixed point to zero. The nonzero cycles have length
equal to the multiplicative order of u. Order two
gives a maximum of 41 read positions. Order 41 gives
two odd cycles and a maximum of 40. Order 82 gives
a single even cycle and a maximum of 41.

For order 82, a maximum read set must alternate along
the cycle. These are precisely the quadratic residues
or nonresidues around the fixed point. Affine relabeling
can put the read set on the residues and the landing
offset at zero. Scaling by a nonzero square preserves
that support and normalizes the nonzero rotation to
1 or 2 according to its residue class. This covers
the physical family by 80 normalized settings, two
for each of 40 primitive slopes.

All 80 pass the arbitrary-deck domain screen in both
framings. Any subset of a maximal residue window is
covered by an exclusion at its full width, should one
be found. Independent read sets that do not extend to
such a window are outside this residue experiment.

## Deterministic decoders and verification

For the four width-28 contiguous slopes and the
80 maximal residue settings, exhaust every affine
numeric deck order and all 720 common-glyph-relabel
and coordinate-permutation rank orders, with every
deck cut. Both framings give zero complete keys in
both deck families and both support shapes.
The four structured plants recover their exact keys
on seven panels with uniquely correct decoding of
the two withheld panels, 232 body cells each.

The arbitrary-order screen used all stated settings
and 12 backward-forward passes per case. Eight full
physical controls retain their true settings. The
audit independently checks the full geometry, every
control replay, sampled propagation outcomes by
literal head enumeration, and the structured search
coverage and physical results. No historical holdout,
language score, actual key or plaintext is claimed.
