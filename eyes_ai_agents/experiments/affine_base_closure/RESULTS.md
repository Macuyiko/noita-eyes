# N207: affine-position-base closure at selector cap 30

**Excluded in the exact model below, for both specified first-cell framings.**
This is a structural contradiction, not a recovered mechanism, plaintext,
language, key, or solution. It does not exclude general affine ciphers or
general deck mechanisms.

The model has 83 distinct cards, an arbitrary unknown common initial deck C,
one fixed permutation f of positions, and a globally shared selector support
of at most 30 positions. An ordinary step applies f, swaps position 0 with
the selected position, then emits the top card. Framing A treats every cell
as ordinary. Framing B first swaps the observed first card into the top slot,
without f, then uses ordinary steps. The tested f may be any hidden-coordinate
conjugate of an affine bijection z -> a*z+b over F83.

All 6,806 affine bijections fall into these branches:

| Branch | Affine representatives | Certificate |
|---|---:|---|
| All cycles have length at most two | 84 | Reachable alphabet upper bound |
| Output slot lies in a cycle of length 41, 82, or 83 | 6,642 | 31 distinct necessary selectors from repeat gaps |
| Output fixed; reserve is one 82-cycle or two 41-cycles | 80 | Exact conversion to independently audited N187 contradiction |

There are no unclassified representatives. These branches are invariant under
arbitrary coordinate conjugacy, including the designated output-slot orbit.
They therefore cover all the claimed hidden orderings, rather than only
affine arithmetic in the visible ciphertext numbering. An arbitrary conjugacy
can move the affine distinguished point; enumerating all b covers every choice
of that point's affine coordinate, or equivalently every output-orbit type.

For the first branch, U is the union of f-orbits intersecting {0} union S.
It is preserved by every base/top-swap operation. Its size is at most
2*(30+1)=62. Framing A can emit at most 62 labels. In B an IV can introduce
only its own header label into U, giving at most 62+9=71 labels across the
nine panels. The observed prefix contains all 83 labels, contradicting both.
This argument actually covers every involution f, not just affine examples.

For the second branch, an emitted card is at position 0. Until its next
emission, at gap d no greater than the output cycle length, it follows
f^d(0). Intermediate swaps cannot select that card without emitting it, and
the card does not return to position 0 earlier. Thus each distinct such gap
requires a distinct selector. Both the ordinary prefix and the independently
recomputed header-omitted body prefix contain every gap 2 through 32.
Those 31 selectors exceed the frozen cap. Source-coordinate certificates are
in report.json. There are 240 ordinary-prefix nearest-repeat events and 237
body-prefix events; overlapping events are not independent replications.

For the third branch, f fixes position 0, so T_s*f = f*T_(f^-1(s)).
The body is exactly swap-then-reserve-permutation with transformed selector
support of the same cardinality. Selecting 0 would emit the preceding card
again; the corpus has no adjacent doubles, so it is unused in the body.
Conjugating the reserve to stride 1 or 2 gives the N187 model. For A absorb
the first f into the shared reset C'=f(C); the first swap becomes a free IV
swap. Dropping restrictions on this first swap only enlarges the candidate
family. For B the IV is already in the required form. N187 excludes every
initial top and both reserve classes at cap 30. This reuse is of its saved
independent logical audit, not an unproved native negative or a new solver run.

Validation and limits:

- All 5,896 involution/selector-subset cases at n=2..6 checked by forward
  position BFS and independently by inverse operator BFS. Empty supports are
  included as bound edge cases, not emitting encoders.
- 32 fresh supplied keys, seeds 207001..207032, each in both framings:
  64 views / 66,304 full cells. Arbitrary initial decks and hidden position
  conjugacies; no coverage resampling. These verify mechanics, not blind recovery.
  The independent card-position checker also verifies 41,080 converted body
  states, including reserve conjugacy and the ordinary-first reset conversion.
- All 6,806 affine representatives and 80 fixed-output conjugators checked
  independently using multiplicative orders and explicit position maps.
- First two N182 joint controls and N183's global relabeling receive exactly
  the same prefix/cap/selection test. All three controls are also excluded in
  both framings. No statistical discrimination or independent replication is
  claimed; the global control is an invariance check.
- N40/N183/N187 report/checker/input bindings checked. All 668 retained N187
  proof-file hashes checked; all 664 actual/control roots linked to the prior
  independent audit. Their million closed nodes were not reaudited here.
- Four damaged structural certificates rejected: wrong gap, upper bound,
  fixed-output branch flag, and source coordinate.

Input: sole analysis corpus data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All 1,036 cells loaded; evaluated prefixes are full[0:floor(2*n/3)) = 688
cells (A), or full[1:floor(2*n/3)) = 679 body cells plus nine IV headers (B).
The 348 suffix cells were not used in target bounds or selection. All data
were previously exposed. Coordinates are zero-based, header-inclusive,
half-open; each repeat records [previous:current+1). Input, source key,
state, producer, checker, and dependency hashes are in the JSON artifacts.
The protocol preceded new target evaluation; the independent checker was
written afterward and makes no fitting or selection decisions.

Commands, all terminal exit 0:

```text
uv run --no-project python -X utf8 -B experiments/affine_base_closure/run.py
uv run --no-project python -X utf8 -B experiments/affine_base_closure/check.py
uv run --no-project python -X utf8 -B verify.py
```

Audit status: PASS_AFFINE_BASE_CLOSURE_AUDIT.
Audit SHA256: 3c471fa0e27ced1945cb089e2062b34c68c6b53c190619d0f1e70b9d7d8935de.
The Eyes puzzle remains unsolved. Different update/reset rules, more selectors,
or other base cycle types remain outside this exclusion. No prior timeout or
failed recovery gate has been changed into an exclusion.
