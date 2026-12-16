# N53 — known-source key/offset recovery calibration

**Verified calibration: all eight positive recovery gates pass.** Each full source
scan has exactly one surviving offset: the planted one. Its normalized83position
wheel is recovered exactly. The learned increment keys contain22–25letters;
the other increments remain UNKNOWN, not a recovered complete26letter key.
Frozen suffix character accuracy is2777/2784, with7unknowns and0wrong known
characters. All four wrong-source controls have zero surviving offsets.

**Independent full-scan audit: PASS.** All3976284candidate classifications agree
with independently grouped equations/reverse pivots. The selected wheels,
learned increments and frozen suffix characters are also verified from the
original107variable cipher equations and direct coordinate decoding.

**No Noita key, plaintext, language or mechanism is identified.** This is a
calibration experiment on fresh synthetic keys with a known book and unknown
passage offset. Frankenstein is NOT adopted as an Eyes crib or source. The
original protocol authorizes ZERO target/real-control fits even after a pass.

## Different recovery method, unchanged earlier failures

N23/N24/N36/N38could not recover arbitrary mixed alphabets blindly. N53instead
uses candidate source plaintexts to eliminate81unknown q-coordinates and leave
26linear increment variables. `DERIVATION.md` states the exact algebra and
limitations. It is not another entropy neighborhood, longer SAT timeout or a
revision of those failed gates.

The model is q(current)-q(previous)=s(letter)mod83, common arbitrary83permutation
q, distinct nonzero deterministic letter increments, reset previousRAW0at each
panel, ordinary first symbols. Gauge q0=0,q1=1. Nine plaintext panels are
consecutive chunks of one1036letter source passage in canonical panel order.
No homophonic increments, headers, rearrangements or alternate normalization.
These are method hypotheses, not established Eyes properties.

## Exact source and training split

The existing Frankenstein resource normalizes to332392ASCIIletters. Every
start0..331356inclusive supplies one candidate1036letter passage. For each
candidate, only firstfloor(2n/3)positions per panel contribute equations:
688cells;348suffix cells stay out of inference. The full source book was
previously exposed and supplied to the scanner. This is known-source offset
recovery, not discovery of text in an unknown author/language corpus.

For each offset, linear inconsistency or forced q/s collisions are exact
rejections. Free affine forms remain LINEAR_UNKNOWN; no false claim that a
linearly consistent system is necessarily compatible. The FIRST survivor is
selected and its partial key frozen before suffix decoding. No suffix truth
selects offsets, fills unknown increments or repairs a failure.

## Verified full-size results

| Plant | Source | Unique selected / true offset | Learned letters | Frozen suffix characters |
|---:|---|---:|---:|---:|
|0|Frankenstein|207551|24|348/348|
|1|Frankenstein|13348|24|348/348|
|2|Frankenstein|173662|25|348/348|
|3|Frankenstein|208863|22|346/348;2unknown|
|4|Frankenstein|277126|24|347/348;1unknown|
|5|Frankenstein|162676|23|348/348|
|6|Frankenstein|108300|22|345/348;3unknown|
|7|Frankenstein|271691|23|347/348;1unknown|
|8–11|Holmes, wrong candidate source|none|none|not evaluated|

All12plants observe all83raw labels in training; no resampling or coverage
replacement occurs. Every positive selected q is EXACT on83positions; every
prefix-used letter increment is exact. Accuracy>=90percent was frozen before
execution, with unknowns counted wrong. Unknown increments for rare/absent
letters remain explicit. Four negative-source examples are genuine valid
cipher encryptions from Holmes, not invalid-cipher or shuffled-context data.
Their rejection excludes only this candidate book for these synthetic streams.

Each of12scans visits ALL331357offsets with the SAME400000candidate cap and
first-survivor rule:3976284actual tests. Eight positives each have331356linear
inconsistencies +1determined-q survivor; four negatives each have331357linear
inconsistencies. No forced-collision or LINEAR_UNKNOWN case occurs at full size.
The producer records66.209906seconds inside full scan calls, compilation/input/
evaluation outside; this is elapsed work, not an imposed realtime/conflict cap.

One byte per candidate records status at
`results/source_linear/plant_<i>_statuses.bin`; all twelve source/key/raw/plaintext
inputs, partial selected keys, frozen outputs, counts and hashes are retained
in `results/source_linear.json`. No early stop at the known planted offset.

## Independent preflight

-128GF5linear systems match6540exhaustive assignments.
-64degree5two-letter cipher examples ×256candidate plaintexts =16384tiny cases
  are checked with direct q/s equations and exhaustive permutation/increment
  keys.12800exact rejections and3584LINEAR_UNKNOWN outcomes agree with their
  stated scopes. There are ZERO full-q tiny recoveries in these sparse cases;
  they validate sound rejection/uncertainty, not a tiny full-recovery claim.
- Budget0tests no candidate; budget1of2stays incomplete; budget2finishes both.
-4malformed-key fixtures reject duplicate q, zero s, duplicate s and wrong gauge.
-64source-suffix changes leave inference/key selection unchanged.
- Pinned sources and unchanged canonical corpus hash/full1036shape are checked.
  No canonical target equation is built.

Preflight's checker imports no producer code. It uses reverse-column Gauss-
Jordan, original q/s equations and exhaustive field/permutation oracles. Both
preflight reports are preserved. A separate `audit.py` groups path equations
by raw label and reverses pivot order, independently reconstructs source counts
and new plant keys, and checks ALL full status bytes. Selected keys are also
recovered from the original107variable system, then suffix output independently
decoded by actual coordinates. It is independent same-agent implementation,
not independent human review or historical execution authentication.

The completed full audit checked another3976284candidate offsets; its twelve
independent scan calls total682.040762seconds, including first-call compilation
where incurred. This verification work is separate from the producer's66.209906
scan seconds and is not a source of additional candidate selection. All eight
positive gates and four empty negative-source scans agree exactly.

The original producer JSON retains its historical
`FINISHED_CALIBRATION_ONLY_INDEPENDENT_FULL_AUDIT_PENDING` status and original
hash. It is NOT rewritten after verification. The separate completed
`results/source_linear_audit.json` supplies the audit evidence; its progress
journal also remains retained. Neither the selected keys nor outcomes changed.

## Exact bindings and reproducibility

- Frankenstein bytes SHA256:
  `2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42`.
- Frankenstein normalized letters:
  `63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433`.
- Holmes bytes SHA256:
  `922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
- Holmes normalized letters:
  `3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331`.
- Original preflight:
  `b11ac5fc435c4c03f7b749b958a539423ec2a6b838b202c905fddcfe7e3ce8b4`.
- Independent preflight audit:
  `1511299ed161c19377e7ab913839bf2546ed9c0c8583f28ce910a1eee9802ae5`.
- Full producer result:
  `4545a3695d82844bb11a50d8e2471a28be6d012457dcb8575216a6b89842d0f7`.
- Independent full-scan audit:
  `e46ff8ffe791ae46a83e507c9553dec3b8e6c90281ee276d21f80c458f6f3d02`.
- Sole analysis corpus unchanged:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.

Source offsets are zero-based normalized ASCII-letter offsets. Cipher positions
are zero-based/header-inclusive/half-open. Compact sorted-key JSON hashes bind
keys as {q,s}, raw and plaintext dictionaries and frozen {source_offset,key}.
Exact protocol/code/resource and Python/NumPy/Numba binary hashes are recorded.
The two resources and some excerpts were exposed earlier; only new seeded keys
and hidden offsets are claimed. Twelve new key hashes are mutually distinct;
that does not independently authenticate historical provenance or language.

```text
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/source_linear/test_engine.py
uv run --no-project python -B experiments/source_linear/check.py
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/source_linear/run.py
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/source_linear/audit.py
uv run --no-project python -B verify.py
```

Original experiment writers refuse overwrite. A full audit is additional
verification, not another selected fit; its work is recorded separately.

After the reviewed N53ledger addition and ledger-only manifest update,
`verify.py` passes14tests,24hash-pinned files and67scoped ledger entries. That
checks baseline consistency, not a Noita decryption or actual-source identity.

## Full objective remains unfinished

| Required deliverable | Current evidence |
|---|---|
| Actual complete Noita mechanism/key | None recovered. These are synthetic known-source keys;22–25increment letters, not all26, are identified. |
| Meaningful complete nine-panel plaintext | None identified. No target letter or source hypothesis fitted. |
| Independent distinguishing solution validation | Not achieved. Method calibration is not actual-source/mechanism validation. |

This successful full audit authorizes only designing a separately justified
frozen source/mechanism test. Do not treat the convenient calibration
book as a Noita crib or silently enable target fits. N16/N23/N24/N36/N38/N50–N52
retain their original scoped outcomes. The full active goal remains unachieved.
