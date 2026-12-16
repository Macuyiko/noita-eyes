# N52 — stationary overlapping-block dictionaries force constant plaintext

**Exact model-conditional result:** the688canonical prefix cells connect all
166endpoint variables in the stationary overlapping-block model. For ANY fixed
block length k>=2, a shared dictionary with advance-one/k-1overlap therefore
assigns the SAME constant block to every observed label. An injective dictionary
is impossible; allowing homophones leaves constant plaintext compatible.

This excludes nonconstant plaintext ONLY in this precisely stated construction.
It recovers no historical mechanism/key, language or meaningful plaintext. All
sixteen matched controls also collapse, so this is not a positive Noita signal.
Previous deck/search outcomes, including N50's failed gate, are unchanged.

## Frozen model and evidence

Every raw label has one fixed ordered k-symbol block shared by all nine panels.
Consecutive blocks overlap in k-1symbols and advance by one. Ordinary first
symbols, no supplied crib/alignment, free plaintext alphabet, homophones allowed.
The model is distinct from ordinary NONoverlapping digraph substitution or
Playfair, stateful encryption, variable widths, transposition and keyed panels.

For k2, a transition x,y forces right(x)=left(y). Union-find processes every
training transition once and retains its first-merge forest. Independent
adjacency-list reachability verifies the equality closure and forest, not the
producer's union-find. `DERIVATION.md` proves that connectedness lifts to every
k>=2 through identical adjacent-slot graphs. No block length is selected after
evaluation and no optimizer/native solver runs.

| Exact target observation | Value |
|---|---:|
| Canonical cells loaded |1036|
| Training cells: first floor(2n/3) in each panel |688|
| Raw labels present in training |83, exactly0..82|
| Training adjacency constraints, no cross-panel joins |679|
| Endpoint vertices / connected components |166 /1|
| First-merge spanning-forest edges |165|
| Frozen-partition entailed nontraining edges |348|
| Independently distinguishing suffix predictions |0|

The source-grounded forest is at `results/overlap_blocks.json` ->
`target.model.forest`. Each edge includes actual raw values and the panel's
zero-based, header-inclusive [t:t+2) interval. All edges are in the training
prefixes; none is a supplied plaintext equality. The original forest order is
retained, with merge counts64/29/35/15/16/4/1/1/0in canonical panel order.

Suffix edges include training/suffix boundaries. They were evaluated only after
freezing the prefix partition, but a one-component partition already entails
them. Calling them held-out predictive validation would be circular. All target
data and previous model outcomes had been exposed historically.

## Calibration before target inference

All twelve fresh planted overlapping encodings pass the ORIGINAL gate before
Noita/control inference, with no resampling or changed policy:

| Plants | True k / latent alphabet | Observed prefix labels | Recovered classes | Frozen suffix latent accuracy |
|---|---|---:|---:|---:|
|0–3|2 /9|81each|9each|348/348each|
|4–7|3 /4|64each|4each|348/348each|
|8–11|4 /3|81each|3each|348/348each|

These recover the complete latent equality partition and4176suffix symbols
modulo one global character renaming per plant. They do NOT recover semantic
character names or language. The learner sees raw prefixes only; true letters
are used afterward by evaluation. All prefix label/slot equivalences exactly
match true equivalences; no unknown suffix labels or overlap violations occur.
Key permutations, full dictionaries, raw/plaintext arrays and their exact hashes
are retained. The permutation-key hash convention is compact sorted-key JSON
of the permutation list; k/alphabet and lexicographic codeword enumeration are
explicit alongside it. These are synthetic structural examples, never analysis
corpora or known-true Noita keys.

Additional preflight checks:

-512binary two-panel graph cases (all256pairs of four-output panels at k2/3).
  Literal overlap enumeration checks20480binary dictionary assignments, including
  noninjective ones. Feasibility/constant-only/injective results agree exactly.
-16global raw-label renamings of plant0transport the entire learned partition.
-64random binary panel pairs have connected k2antecedents; all320graphs at
  k2..6agree with the connectedness lift. The all-k proof is mathematical,
  not inferred from testing only these five widths.
-6malformed forest/partition/conclusion fixtures are rejected: wrong source
  coordinate, wrong raw value, missing edge, duplicate edge, wrong class and
  false nonconstant conclusion. A two-singleton-panel guard confirms no
  inter-panel edge is invented.

`check.py` imports no producer code. Its independent literal-slot oracle, BFS
closure, RNG/source reconstruction, full key replay and suffix evaluation audit
all preflight results before target inference. This is separate same-agent code,
not independent human review. All12gates pass; no failed gate was repaired.

## Controls, invariances and actual work

The same16N44raw controls regenerate with EXACT original raw/permutation hashes.
Every panel's equality pattern, labeled prefix/suffix histograms, no-doubles and
N15known copy/context values remain preserved. No control fitting/selection
budget differs: deterministic closure visits every permitted edge once. Each
control has83prefix labels,166endpoint vertices,165forest edges and ONEcomponent.

Sixteen target-wide random raw-label renamings also transport the partition
exactly. These are invariances, not independent replications or a statistical
null. In total: one target +16controls +16global invariances =33deterministic
inferences; each has679training equality edges. No parameter/key/language fit,
restart, target word/phrase search or downloadable resource is involved.

These results eliminate this nonconstant stationary overlap construction, not
the possibility of a meaningful Eyes puzzle. Constant homophonic blocks remain
a compatibility witness only. A corpus-specific rank/p-value is neither useful
nor reported when all controls share the same exact conclusion.

## Input and output binding

- Sole analysis corpus, full1036symbols, unchanged SHA256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Compact-JSON canonical raw mapping hash:
  `28eb9da4fcce96c4930a9a0188e8fe3ebc170df3b79cefcbf826c89d13817fac`.
- Compact-JSON canonical prefix mapping hash:
  `0a3baa6f77e283d714758b7b8c1faff408245211782d679b4138f57b4016f420`.
- Preflight result SHA256:
  `170401034b2c8629e1304b03beb185ad85f4836549173b2a5e7835fb5d8c5168`.
- Main result SHA256:
  `44e4bc570c5ea8fa9ccf678aab026502e7fa522f872e7e2c4c1ea10551ffb44a`.
- Independent audit SHA256:
  `58970a1ba1ad54ee86bd15cfacad9e97c4814a3222d7176b473a5f6fccaab01e`.

Exact protocol/code/N15context/N44control-metadata hashes are bound in the
results. No target key exists to hash. Positions remain zero-based,
header-inclusive, half-open. No core files or historical reports were changed.

```text
uv run --no-project python -B experiments/overlap_blocks/run.py preflight
uv run --no-project python -B experiments/overlap_blocks/run.py target
uv run --no-project python -B experiments/overlap_blocks/check.py
uv run --no-project python -B verify.py
```

Original writers refuse overwrite. The checker permits an existing audit only
if its entire serialized content matches exactly. Its PASS validates the stated
conditional equalities and checks, NOT a decryption or author intent.

After the reviewed N52ledger addition and ledger-only manifest update,
`verify.py` passes14tests/24hash-pinned files/66scoped ledger entries. The N52
checker also passes a repeat audit with the identical digest above. Baseline
consistency is not evidence that the full solving deliverables below are met.

## Full-goal completion checklist — still unachieved

| Required deliverable | Evidence/state after N52 |
|---|---|
| Historical mechanism/key decoding all nine panels without exceptions | Not recovered. This alternative permits only constant plaintext; no actual key identified. |
| Independently supported full plaintext meaning | Not achieved. No language or meaningful plaintext identified. |
| Independent full solution replay plus distinguishing frozen prediction | Not achieved. Independent conditional proof checked, but348suffix equalities are entailed and controls behave identically. |

The full goal remains active, without an overall blocker. This experiment is a
scoped negative result, not a smaller substitute for the requested solution.
