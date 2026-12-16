# N30 — synchronous additive wheel: UNKNOWN at cap30, necessary L>=29

**The frozen L<=30test returns UNKNOWN_SURVIVES_DEGREE_BOUND.** Its necessary
degree condition does not exclude the whole tested family, recover a key,
or prove compatibility. Label26has55distinct same-training-column neighbors,
so the registered inequality establishes the conditional bound L>=29. Thus
the model cannot use a contiguous active window of28or fewer positions.

This is NOT an English-language exclusion: English could use a different
mechanism, more positions, homophones spread around the wheel, panel-specific
phases, or other policies outside scope. No plaintext is recovered.

## Exact hypothesis and proof

The tested family allows ANY83label cipher ordering qand ANYshared synchronous
keystream K[i]:

```text
(q(cipher_panel[i]) + K[i]) mod83 = plaintext_position_panel[i] in[0:L)
```

q is a permutation. All panels share qand K, align at position0, and include
their first symbols as ordinary encoded text. The cap30was frozen before
evaluation as the maximum size of the previously named EN/FI alphabets. Any
character assignment, including repeated characters, is permitted within the
contiguous active window. There is no fitted keystream recipe, period, cipher
ordering, plaintext, crib or language score.

If two distinct raw labels canddoccur at the same position in different
panels, the shared Kcancels. Their qcoordinate difference must be in
{-(L-1),...,-1,1,...,L-1}mod83. With L<=30these are at most58distinct nonzero
differences. Since qis injective, one label can have at most58distinct
same-column neighbors. More generally, a vertex of degree drequires
L>=ceil(d/2)+1.

This necessary condition is not sufficient for a global circular ordering or
keystream to exist. The first tiny control demonstrates the distinction: a
three-cycle at n5/L2has degree2, so passes the degree bound, but cannot embed
into the five-position circular adjacency graph and fails the complete oracle.

N27is unchanged: it tested arbitrary wheel order/fixedstep/allL<=41. N30trades
a smaller cap for a completely unrestricted shared keystream. Neither result
repairs or generalizes the other beyond its exact scope.

## Input, frozen split and result

All1,036canonical symbols are loaded unchanged from `data/corpus.json`, SHA-256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions are zero-based, header-inclusive, half-open. Only the first
floor(2*n/3)positions per panel,688cells total, enter the graph. Two panels
are paired only where BOTH have a training cell at that same position.
All target values were previously exposed; this is retrospective, not blind.

The maximum training degree is55, attained only by label26; individual degrees
range14–55. The cap30exclusion threshold would require59distinct neighbors.
No such vertex exists, so no cap30certificate or compatible target key is
returned. The lower bound29is a direct consequence of the already registered
degree inequality, NOT a new fitted cap or a repaired post-evaluation test.

- Training prefix hash:
  `0a3baa6f77e283d714758b7b8c1faff408245211782d679b4138f57b4016f420`.
- Training adjacency-list hash:
  `1e4e6483fc62240c8da41957f4d6e9f394d16c5a9d6f4ef76475070f3dae10c6`.

The original report preserves all83degrees. The independent checker reconstructs
the complete graph directly from same-column sets, verifying the degree55
observation from the pinned corpus. No additional q/Kfitting, changed phase,
cap, alignment or suffix optimization was attempted. All348suffix cells remain
outside this bound test; no predictive plaintext claim is made.

Not covered: noncontiguous carrier support, larger active alphabets, panel-
specific q/phase/K, skipped headers, plaintext-dependent keystreams, free
realignment or general language/cipher classes. The degree condition by itself
does not establish existence for L29or30or for larger windows.

## Calibration, controls and independent verification

- All64tiny n5cases agree with the exhaustive q/phase oracle.37are compatible;
  27are impossible. Every actual degree exclusion is a true oracle rejection.
  Two impossible cases survive the bound and are correctly retained as UNKNOWN,
  including the predeclared three-cycle. All32known-compatible tiny plants
  survive; no false exclusion occurs.
- All32n7/L3boundary pairs pass. The degree4star is compatible under the
  complete oracle and survives the bound; adding the fifth neighbor is truly
  impossible and receives a checked degree certificate. This fixes the
  off-by-one threshold independently.
- All32full1,036cell plants have a fresh random shared qand nonconstant shared
  K, observe all83raw labels, and have no adjacent raw doubles.16useL26and
  16useL30. The chosen Kstep range guarantees no doubles for any permitted
  plaintext index; no carrier rejection/key/text replacement is involved.
  Independent physical-wheel replay exactly recovers the supplied random
  plaintext indices using the KNOWN planted keys and validates all degree
  bounds. This is soundness/mechanics evidence, not unknown-key recovery or
  meaningful-language calibration.
- All16global raw-renaming controls preserve every literal copy, equality/
  isomorph pattern, histogram shape, length, raw alphabet and no doubles.
  Their degree distributions and UNKNOWNstatus match the target exactly.
  Global renaming is a model invariance because qis arbitrary; agreement
  is a mechanics check, NOT statistical significance or a positive signal.

Exactly17target/control graphs,64tiny complete oracles,32boundary pairs and
32full-size plants are evaluated. Key and language fitting budgets are ZERO
for both target and controls. No control was resampled or threshold changed.

The independent checker imports no runner/optimizer. It constructs adjacency
by literal column membership rather than panel-pair edge accumulation, verifies
each actual certificate/witness and lexicographic edge-coordinate rule, uses
literal cyclic windows for exhaustive tiny/boundary compatibility, physically
rotates the full planted wheels, and regenerates all inputs/keys/controls from
fixed seeds. Source/corpus/code/key/graph hashes and exact scopes are checked.
All available checks pass. A green audit verifies these claims, not decryption.

## Reproduce and evidence

```text
uv run --no-project python -B experiments/shared_keystream/test_engine.py
uv run --no-project python -B experiments/shared_keystream/run.py
uv run --no-project python -B experiments/shared_keystream/check.py
uv run --no-project python -B verify.py
```

The runner refuses to overwrite its original evaluated report.

- Original report SHA-256:
  `82be0d435d3bc80a50bb2f3499c9a218576dcdd8e315f6b70bf620849ae7b9b8`.
- Independent audit SHA-256:
  `3e8e72401b947b0b7803caf28e18a0c2b995b3f4f92bc83f563654aedd3b4ba8`.

All generated plant key hashes and exact input/code/protocol hashes are in the
preserved report. No historical mechanism/key, target plaintext or supplied
crib was used or recovered.

After the reviewed ledgerN30addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/44scoped ledger entries. It verifies
baseline integrity/regression scope, not decryption or all historical claims.

## Actual-goal audit

| Required deliverable | Evidence/outcome |
|---|---|
| Complete evidenced mechanism/key decoding all9panels | Only a necessary bound; no compatible or historical target key recovered. NOT ACHIEVED. |
| Independently supported complete meaning | No target plaintext fitted or identified. NOT ACHIEVED. |
| Independent solution replay and distinguishing frozen predictions | Exact bound audit passes; no solution candidate or predictive plaintext check. NOT ACHIEVED. |

The goal stays active. A separately specified exact embedding/recovery method
could investigate survivors; this UNKNOWNdoes not permit either a broader
exclusion or treating the family as established. It is not an overall blocker.
