# N29 — short-depth objective cannot identify a complete arbitrary wheel

**The published first8-per-message objective cannot uniquely recover an
arbitrary complete83symbol LEFT alphabet from these9panels.** The prefixes
leave59raw labels unseen, giving at least59!indistinguishable initial wheels,
even if an oracle supplied every true expanded plaintext code in those
prefixes. First12-per-panel still leaves at least46!indistinguishable wheels.

This is an identifiability limit on the unmodified short-depth input/objective,
NOT exclusion of Chaocipher, impossibility of using the remaining corpus, or
an overall goal blocker. No optimizer, key-recovery search or plaintext fit was
run. No mechanism/key/meaningful complete plaintext is recovered.

## Published method and source boundary

Lasry(2018), chapter8, sections8.4.1–8.4.2, Algorithm9, fixes a straight RIGHT
alphabet and hill-climbs LEFT using Partial IC on the first n=8letters of each
message. Each initial key is selected from1000random candidates, every swap
neighbor is examined, and multiple restarts are used. Only after LEFT recovery
does the method solve the remaining simple substitution. The reported26letter
experiments have sporadic success with<=50messages,67%with60and97%with80;
these figures are not universal message-count impossibility bounds.

The source explicitly warns that using whole messages causes diffusion to
destroy the local search landscape; n>12failed in most of its experiments.
We did not replace its8letter objective with a longer one and claim to have
replicated the same recovery method. The12letter diagnostic was frozen before
this audit, not selected afterward.

Source PDF SHA-256:
`4f9591d041d2890a5303d7d04b1008f2f2afad690c3a32e291e640dadd342b81`.
Only chapter8was extracted/read: printed pages149–172, one-based PDF
pages170–193. Exact text SHA-256:
`4dd8d0a0e6270348ea98669f3c0220f5e33ada4a75c8957f8af459e81962c216`.
The cached receipt pins URL/bytes/hash. Initial header-detection extraction
failed before any audit; verified page coordinates and fonttools corrected
it without changing a fitted experiment. No foreign cipher code was executed.
This literature is not Noita construction/authorship evidence.

## Exact ambiguity proof

Use N28's83symbol coupled-state mechanics/nadir41but now allow ANY initial
LEFT ordering. RIGHT starts numeric. Let S be the raw labels appearing in the
scored prefixes, and let tau permute only labels outside S.

Replace each label x in initial LEFT by tau(x). Inductively, the two LEFT
states are related by tau. Since each processed raw symbol cbelongs to S,
tau(c)=c: its current position is the same in both states. Both positional
updates are therefore the same, and the RIGHT states and emitted codes are
identical at every scored step. Thus ANY function of those codes, not just
Partial IC, ties on all(83-|S|)!such keys.

These keys remain distinct modulo circular rotation: every observed label
stays at its initial position, whereas any nonzero rotation moves it. The
factorial is a lower bound on tied keys; other IC ties may also exist.

This argument assumes arbitrary LEFT keys and no extra generation prior.
It does not prevent guessing a correct key by chance, identifying a partial
key, or introducing a separately calibrated method using later data.

## Canonical input and frozen witnesses

All1,036cells are loaded unchanged from `data/corpus.json`, SHA-256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based, header-inclusive, half-open. This is explicitly a
72/108cell short-depth method audit, NOT a silent substitute for the full
analysis corpus or N06's688/348split. The remaining964/928cells check frozen
continuations. All target values were previously exposed; no blind prediction.

At each depth keyAis identity. KeyBis fixed BEFORE continuation replay by
swapping the two smallest labels absent from the scored prefixes. Neither is
a proposed historical key. The entire prefix code stream, not just its score,
is identical under the two keys; the FULL continuations differ:

| Depth per panel | Scored cells | Observed raw labels | Unseen | Distinct-key lower bound | log2 bound | First divergence | Differing continuation cells |
|---|---:|---:|---:|---|---:|---|---:|
| 8 | 72 | 24 | 59 | 59! | 266.226bits | E1[24] | 403 |
| 12 | 108 | 37 | 46 | 46! | 191.810bits | E1[32] | 508 |

The8depth witness swaps raw0/1; the12depth witness swaps0/3. Key hashes:

- Identity keyA(both depths):
  `d7d138b25149544df897449bdeda314a4360c3a5f300ad5e66011b1f84320fce`.
- Depth8keyB:
  `e115c75fe39ca642e39ce87e8d31c38954527516935786df8355c3e8e45c6147`.
- Depth12keyB:
  `9d55b23ad16dae89ec7e5a3777bda0bb8d91437fa7144a65b802fa115e8232ce`.

These are code-level ambiguity witnesses, not meaningful plaintext forecasts.
Their equal empirical ICs are83/1278and37/963respectively, computed from
ordered equal-code pairs over N*(N-1). An apparently language-like prefix IC
does not establish language, particularly with repeated literal openings.

## Homophonic IC caveat

The source's simple-substitution IC invariance is correct for a bijective
RIGHT-label permutation, and is independently replayed here. It does not imply
that an unknown many-to-one Fpreserves character IC in expanded83symbol codes.

With character probabilities p_aand uniform m_acarriers per character, the
population collision probabilities are:

```text
character: sum p_a^2
expanded code: sum p_a^2/m_a
```

An exact toy counterexample assigns probabilities82/83and1/83to two characters,
with82and1carriers: character collision probability is6725/6889but code
collision probability is1/83. This is a mathematical example, not a Noita
plaintext claim or an empirical unbiased IC value. Homophony and the small
depth both need separate capability calibration before transferring the method.

## Recovery checks, negative controls and independent audit

- All64tiny n5cases enumerate all120LEFT keys. The oracle-code-equivalent
  classes have1,2,6or24keys and obey the factorial bound. Every unseen-label
  permutation is replayed exhaustively. In the16full-observation cases the
  oracle codes uniquely recover the planted key; this is explicitly oracle/
  known-code recovery, not ciphertext-only recovery.
- All32fresh full1,036cell synthetic cases observe all83raw labels overall.
  Cyclically permuting all unseen8-prefix labels leaves the oracle prefixes
  identical but changes the continuation in every case. Random expanded code
  streams are mechanics fixtures, not language recovery gates or replacement
  Noita analysis data. Their raw streams may contain doubles.
- All32negative controls move the FIRST observed raw label with RIGHT held
  fixed, and the first decoded code changes. This detects an incorrectly
  universal/vacuous invariance checker. All32RIGHT-label gauge checks pass.
- All16global raw-renaming controls preserve every literal copy/equality/
  isomorph pattern, histogram shape, length, full alphabet and no doubles.
  Relabeling keys with the same permutation preserves both depth results,
  prefix codes/IC and continuation-divergence coordinates. These32control
  analyses are invariance checks, NOT significance or independent replications.

No fitting/selection budget is spent on target or controls. No longer depth,
alternative score, larger budget, header policy or key prior was tried after
evaluation. The independent checker imports no runner, optimizer or external
cipher implementation. It rebuilds glyph-to-position updates, regenerates all
fixtures/controls, enumerates tiny keys, directly counts ordered prefix pairs,
checks non-rotation-equivalent keys and replays both FULL continuations. Every
actual input/code/key/source hash and result passes its checks.

## Reproduce and objective audit

```text
uv run --no-project --with pypdf --with fonttools python -B experiments/chaocipher_depth/prepare.py
uv run --no-project python -B experiments/chaocipher_depth/test_engine.py
uv run --no-project python -B experiments/chaocipher_depth/run.py
uv run --no-project python -B experiments/chaocipher_depth/check.py
uv run --no-project python -B verify.py
```

The runner refuses to overwrite an existing original report.

- Original report SHA-256:
  `194ad892b2defadfaa69e51c17190a5900ecb014f6887556c2f87da3e1e3b6ed`.
- Independent audit SHA-256:
  `60c7d10659f087338ebaea6de460f08cbd9090c778ad6b086158066de29fc6ab`.

After the reviewed N29ledger addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/43scoped ledger entries. This verifies
baseline consistency, not a decryption or all historical conclusions.

| Actual solving requirement | Current evidence |
|---|---|
| Complete evidenced mechanism/key and all9decoded panels | Only method-input ambiguity witnesses; no historical key recovered. NOT ACHIEVED. |
| Independently supported complete meaning | No Noita plaintext fitted or identified. NOT ACHIEVED. |
| Independent solution replay and distinguishing frozen predictions | Exact method audit passes, not solution validation. NOT ACHIEVED. |

The goal remains active. A full-data recovery method or independently
supported key-generation/meaning clue could provide information absent from
these prefixes; the unmodified short-depth objective alone cannot identify
the complete arbitrary wheel. This is not an overall research blocker.
