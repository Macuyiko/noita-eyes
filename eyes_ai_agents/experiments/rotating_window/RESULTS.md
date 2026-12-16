# N27 — exact rejection of the bounded rotating-window family

**All83fixed steps0..82are excluded on training data, for ANY ordering of the
83cipher labels, when the active plaintext window is contiguous and L<=41.**
The independent physical-wheel checker verifies every empty-domain/Hall
certificate. This is a scoped mechanism rejection, not a recovered key,
meaningful plaintext, general clock-cipher exclusion or solved puzzle.

## Public source and precise scope

A bounded3-query lookup found no usable full-corpus decoder or authenticated
authoring code in the inspected sources. Azertinv's2022community proposal
does provide a specific construction: rotate a field right by step*position,
take its first Lentries, and select a plaintext index. The code uses a shuffled
83label field and demonstrates step40; it does not decode the canonical Eyes.

Pinned commit: `359a5162d76bbc51f8fc5cc30e777eb16a829091`. Exact inert-text
source caches and URL/hash receipt are in this experiment's `resources/`.
No downloaded Python was imported or executed. The source is community prior
art, not primary developer evidence; its chosen orb texts were never Noita cribs.

The tested FAMILY is broader than that example's wheel seed and step:

```text
(q(raw_i) + step*i) mod83 = plaintext_index_i in[0:L)
```

q is ANY permutation of0..82; step is ANY fixed0..82; all panels share that q
and initial phase. A common initial phase is absorbed into q. Position resets
to0at each panel, including the first symbol as ordinary plaintext. The cap
L<=41is tested at41because all smaller windows are nested subsets. Characters
may be assigned arbitrarily to positions, including repetitions, within that
contiguous active window.

Not covered: arbitrary noncontiguous active positions, L>=42, panel-specific
phase/order, omitted headers, plaintext-dependent clocks, nonlinear schedules,
or any general cipher/language claim. This is distinct from N21's numeric
alphabet/step1with an unrestricted83entry F, and from N22's plaintext-dependent
Wadsworth movement. Neither prior outcome is repaired or reinterpreted here.

## Exact prefix-domain certificate

All1,036symbols are loaded unchanged from `data/corpus.json`, SHA-256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based, header-inclusive, half-open. Only688training cells
(first floor(2*n/3)per panel) constrain the wheel;348suffix cells were reserved
for frozen evaluation of any surviving q. All target data were previously
exposed, so the split is retrospective, not blind.

For a raw label c at training positions i, intersect its possible initial
wheel positions:

```text
D_c = intersection_i { (p-step*i)mod83 : p=0..40 }
```

Any empty D_c proves impossibility. Otherwise allDifferent q is exactly a
bipartite perfect matching between labels and their allowed wheel positions.
A failed maximum matching supplies a Hall set with fewer neighboring wheel
positions than labels. No heuristic timeout/UNKNOWN is interpreted as excluded.

All82nonzero steps yield an empty domain for label0,1or2. Step0has a Hall
certificate: all83labels occur in training, but each can use only the same
41positions. Thus every step is excluded without suffix use, and no target
wheel or plaintext candidate is returned.

### Readable certificate for the source's step40

These three training occurrences have raw value0:

```text
W1[32] = W3[77] = W4[43] = 0
```

Their step40phase residues modulo83are35,9and60. Therefore q(0)must lie in
all three sets:

```text
{0..5} union {48..82}
{0..31} union {74..82}
{23..63}
```

The intersection is empty. This concise explanatory core was extracted AFTER
the frozen test only to present the already recorded full-domain certificate;
it did not select/repair a model or refit data. It relies on the tested shared
panel phase; staggered phases are outside scope.

## Gates, controls and limits of recovery

- All64tiny n5cases agree with complete enumeration of120wheel permutations:
  38compatible and26excluded. Every returned witness or empty/Hall certificate
  is independently checked.
- All32designed rich-coverage plants recover their complete n7/n11wheel at the
  known step from training alone, then predict all1,040suffix indices exactly.
  The constant-prefix training panels deliberately supply complete phase
  information; this is not typical-data recovery evidence.
- All16full1,036cell plants return a compatible prefix witness at the true
  step and cap. Independently regenerated true qlies in every domain. The
  L26/step40and L41/step41choices guarantee no raw doubles without carrier
  rejection. None of the16selected witnesses equals the planted q. Their
  frozen suffix-window coverage is299–335of348cells; these are compatibility
  checks, NOT successful full-size key/plaintext recoveries. The exact
  exclusion capability relies on checked impossibility certificates, not a
  claim that a compatible matching identifies a unique historical key.
- The16global-renaming controls run all83steps with the SAME domain/matching
  budget. All1,328control results agree with the target exclusions. Global raw
  renaming is an exact invariance because qis arbitrary; this is a mechanics
  check, not statistical significance or a positive target signal. All copies,
  equalities, isomorphs, histogram shapes, lengths and no doubles are preserved.

Exactly1,411target/control step checks are recorded, plus the112frozen gate
cases. No language optimizer, corpus truncation, plaintext alignment, posthoc
cap/phase/step subset, or larger search budget was used. No surviving target
qexists, so no target suffix prediction or translation fitting was performed.

## Independent audit and reproduction

The checker imports neither runner nor matcher. It physically rotates a wheel
to reconstruct domains and replay encryption/decryption, verifies all tiny
oracle counts and all actual certificates/witnesses, regenerates rich/full
plants and controls from fixed seeds, checks rich exact-key/suffix recovery,
retains full-size non-recovery, and verifies corpus/source/code/key hashes.
All checks pass. No original result was changed after evaluation.

```text
uv run --no-project python -B experiments/rotating_window/prepare.py
uv run --no-project python -B experiments/rotating_window/test_engine.py
uv run --no-project python -B experiments/rotating_window/run.py
uv run --no-project python -B experiments/rotating_window/check.py
uv run --no-project python -B verify.py
```

The runner refuses to overwrite an existing original report.

- Original report SHA-256:
  `64d9aec171becfce556644728941609c9f613484435fa63de4574ddfec01a9fd`.
- Independent audit SHA-256:
  `76c9531b05cbea2398b810736826be5198a9c0fdf589be5295d51ef0017ffb08`.
- Inert cipher.py source SHA-256:
  `213bd9bcf70b882f924c86114433caec2496c894698307dcf33b4a2255b0bca2`.
- Inert scheduler.py source SHA-256:
  `75942e1f32778d7d24d35e03de0809e3b1d4312042ea1212f4994882410178b4`.

Exact protocol, input, source receipt, runner/checker hashes and all generated
plant/returned-key hashes are recorded. Source caches are research references,
not executable dependencies or authentication of a game build.

After the reviewed ledgerN27addition and ledger-only manifest update,
`verify.py` passes14tests/24hash-pinned files/41scoped ledger entries. It verifies
the baseline, not decryption or all historical conclusions.

## Audit against the solving objective

| Required deliverable | Evidence/outcome |
|---|---|
| Complete mechanism/key decoding all9panels | No surviving bounded-family key; no historical mechanism/key recovered. NOT ACHIEVED. |
| Independently supported complete plaintext meaning | No target plaintext returned. NOT ACHIEVED. |
| Independently checked solution replay and distinguishing predictions | Exact exclusion audit passes, but this is not validation of a solution. NOT ACHIEVED. |

This rejects a separately specified source model, not the puzzle or general
recovery problem. The goal remains active. Do not rescue this result by adding
phases, noncontiguous alphabets or a larger window after evaluation.
