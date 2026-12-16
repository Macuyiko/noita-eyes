# N35 — verified conditional deduction, no identified Noita group

**IF**the ordinary83-card/shared-reset deck model holds ANDthe same three
registered window pairs use identical selector words, THENits generated group
must be A83orS83, **trusting the pinned external primitive-group classification**.
Those model/selector premises are NOTestablished. No cipher, key, language or
plaintext is recovered, and no unconditional deck-family exclusion follows.

The formal proof and trust boundaries are in `THEOREM.md`. This is new
model-conditional scope for the preserved N04result, not a retuned key search.

## Evidence chain

1. All1,036canonical cells are loaded unchanged from `data/corpus.json`, SHA256
   `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
   All83raw labels occur. The trigram reading remains a convention, not proof
   of the author's mechanism. Coordinates zero-based/header-inclusive/half-open.
2. With one initial deck and fixed selector permutations, every output lies in
   the generated group's orbit of position0. Full card coverage makes it
   transitive; prime degree83makes it primitive.
3. Equal SELECTORwords after different histories induce a constant relative
   raw-label permutation in ONEconjugate of that generated group. Raw isomorphs
   do not establish this premise; equal homophonic character words do not suffice.
4. Pinned GAPPrimGrp lists exactly Prime1/2/41/82,Alt,Sym at degree83. Source
   dispatch/implementation semantics and matching socle cohorts were inspected,
   not merely names. The first four lie in AGL(1,83); the last two contain A83.
   Completeness is externally trusted, NOTindependently reclassified here.
5. N04's exact common-conjugate-AGLexclusion for the unchanged three relations
   is independently rechecked, leaving only the two alternating/symmetric cases
   UNDERALLthese assumptions. No selector-word equality is newly inferred.

The three pairs remain:

```text
E2[39:71] / E2[74:106]
E4[57:90] / E5[58:91]
E4[68:102] / W4[71:105]
```

There is no Noita train/holdout forecast or key/language fit. All target data,
window choices and the earlier exclusion were exposed; this is retrospective
algebraic deduction, not discovery significance or independent replications.

## Source and dependency audits

Nine GAPsource/license/documentation files are cached at commit
`d156c77517883c8fc4f58d5e8f601a4bc9de8844`. Each has a SHA256and checked Git-blob
SHA1/length against the pinned tree receipt. Only literal degree83descriptions
and relevant implementation/documentation are interpreted as data. No foreign
code was executed/installed. The old workspace is not an executable dependency.

Degree83groups have orders83,166,3403,6806,83!/2,83!. The cached documentation
claims all primitive groups below8192up to conjugacy; it does not itself prove
completeness in this experiment. The pinned source lacks the older hosted
HTML's "believed to be complete" wording; we still retain external classification
trust rather than representing a local completeness proof. Source hashes do
not establish an authenticated Noita authoring clue.

N04target proof verification was run ONCEthrough its existing independent
DFS/Cramer's-rule checker, not the fitter or an enlarged search. It checks all
551,368slope triples on the68-label component; all are rank-two inconsistent,
with15cycle equations,0unsettledcases,1.631312seconds recorded. Original
N04result/audit files remain byte-for-byte unchanged. A separate dependency
artifact records the invocation, hashes, exact window coordinates and counts.
No old audit is overwritten to update runtime fields.

## Frozen finite tests and their limits

All preregistered checks pass:

| Check | Actual result |
|---|---|
| Known-history n5/n7common-word action cases | 64/64;1,024second-half outputs predicted by actions frozen from supplied keys/histories |
| Tiny degree<=7groups | 32closures, each<=5,040elements; inverse/group/orbit checks pass;14nontransitive cases retained |
| Prime-degree generalization negative | GL(3,2)on7points has order168, is transitive, non-affine and does NOTcontain A7 |
| Different-reset negatives | 16/16show a relative map outside the common cyclic group |
| Homophonic-selector negatives | 16/16equal character strings with unequal selector words have an explicit repeated-source/different-image conflict |
| Simple S83recipe | All82adjacent swaps are cycle/single-swap conjugates;64random83permutations factor/replay exactly |
| Full-target global relabelings | 16/16preserve equality/copy/isomorph structure and conjugate the exact window relations |

The known-key synthetic action predictions calibrate the theorem/mechanics,
NOTunknown-key recovery. Their shared/overlapping outputs are not independent
Noita replications. Global relabelings are invariances, not statistical nulls.

One initial preflight failed only because in-memory permutation tuples were
passed to a checker consuming JSON lists. Its failure is documented in the
protocol; serialization/deserialization now matches the actual artifact input.
No algebra assertion, seed, budget, control or model was weakened, and all
preflight checks reran successfully BEFOREtarget deduction/report creation.

The independent N35checker imports no producer/group builder. It uses inverse
card-position tables instead of physical deck updates, left instead of right
group closure, separate bit-coordinate GL(3,2)actions, inverse factor replay,
separate literal-source parsing, complete resource/hash verification and exact
N04dependency bindings. All checks pass. It does not independently reprove
the imported classification or repeat the N04proof computation a second time.

## Interpretation boundary

- **Observation:** full83label coverage and the literal raw partial bijections.
- **Model-conditional deduction:** the group action/orbit lemmas, plus N04and
  trusted classification, force A83/S83IFthe deck/selector premises hold.
- **Hypothesis:** those windows really use identical selector words and this
  fixed-permutation/common-reset model is the historical cipher.

Even the conditional large-group statement does NOTmean a complicated cipher:
an83cycle and one adjacent swap, two simple recipes, generate S83. Group order
is not key-description length, operation count, proof of hardness or authorship.
No hypothesis was promoted to an observation, and no candidate key was fitted.

## Reproduce and hashes

```text
uv run --no-project python -B experiments/prime_degree_group/prepare.py
uv run --no-project --with numpy python -B experiments/prime_degree_group/dependency_check.py
uv run --no-project python -B experiments/prime_degree_group/test_engine.py
uv run --no-project python -B experiments/prime_degree_group/run.py
uv run --no-project python -B experiments/prime_degree_group/check.py
uv run --no-project python -B verify.py
```

Acquisition/dependency/result writers refuse to overwrite original receipts or
outcomes; test/check commands can validate existing artifacts without refitting.
The result's original pending-audit status string is preserved; the separate
audit records verification.

- Result SHA256:
  `12c61a751288201d3017872f21f0036fb2c4ac0217153ce767bafd60dc2ef632`.
- Independent audit SHA256:
  `601108108a3fd3817561ccd0ca146850fa48ba2183d1761fec06e0020b50c094`.
- Separate N04dependency recheck SHA256:
  `621dd1aed797c13b3012877f3eabaf0a93e2431f1d1b355ad18adc418d2134e6`.

After the reviewed ledgerN35addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/49scoped ledger entries. This confirms
baseline integrity, not classification completeness or decryption.

## Full solving objective audit

| Required deliverable | Evidence/status |
|---|---|
| Evidenced mechanism/key decoding every canonical symbol meaningfully | Zero key/plaintext fits; neither deck model nor selector equalities established. NOT ACHIEVED. |
| Independently supported full plaintext meaning | No Noita language/plaintext recovered. NOT ACHIEVED. |
| Independent solution replay and distinguishing frozen predictions | Only conditional theorem/mechanical tests, not solution predictions. NOT ACHIEVED. |

This research phase may finish, but the solving goal remains active. No overall
impossibility/blocker is asserted. Do not repeat flexible full-corpus fits as
identification or use this theorem to blanket-ban simple deck recipes.
