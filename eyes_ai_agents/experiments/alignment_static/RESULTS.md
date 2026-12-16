# N19 — three plaintext-repeat hypotheses severely collapse a static map

**Conditional deduction, not a solution or an unconditional cipher exclusion.**
If all three registered alignments are repeated plaintext under one direct
static character map, **893/1,036 cells must decode to the same character**.
At most **15 distinct plaintext characters** can occur, and E2[30:118] is a
forced **88-character constant run**. This is a severe consequence of the
conjunction; the ciphertext alone does not establish any of its plaintext
alignment assumptions.

## Precisely what is assumed

One map F sends each raw label 0..82 to one character. Additionally:

- H1: E2[39:71] and E2[74:106] have identical plaintext.
- H2: E4[57:90] and E5[58:91] have identical plaintext.
- H3: E4[68:102] and W4[71:105] have identical plaintext.

These are the same three already-exposed N01 window relations. Their raw
isomorph patterns are observed; equal plaintext is **hypothetical**. No letter
assignment, language, crib, semantic interpretation or dynamic state is used.
All 1,036 symbols, including first symbols, come from `data/corpus.json`.
Coordinates are zero-based, header-inclusive, half-open.

Each aligned raw pair (a,b) forces F(a)=F(b). Transitive closure on 83 labels
therefore gives exactly the necessary and sufficient equality constraints.
Every allowed map factors through these connected components, and any such
factor map satisfies the assumed equalities. Component IDs are arbitrary
identifiers, not recovered letters; different components can still map alike.

## Frozen subset and split results

The joint hypothesis H1+H2+H3 was frozen as the primary conjunction. The other
seven subsets are diagnostics, not replacement hypotheses selected after seeing
the result. No source, window or fitting budget was changed.

| Assumptions | Training edges | Evaluation edges | Training components | Evaluation pairs already forced | Full components | Full forced adjacent equal pairs |
|---|---:|---:|---:|---:|---:|---:|
| none | 0 | 0 | 83 | 0 | 83 | 0 |
| H1 | 4 | 28 | 79 | 1 | 57 | 10 |
| H2 | 18 | 15 | 66 | 2 | 53 | 16 |
| H1+H2 | 22 | 43 | 62 | 4 | 28 | 245 |
| H3 | 9 | 25 | 74 | 4 | 56 | 14 |
| H1+H3 | 13 | 53 | 70 | 5 | 30 | 138 |
| H2+H3 | 27 | 40 | 57 | 6 | 26 | 352 |
| **H1+H2+H3** | **31** | **68** | **54** | **8** | **15** | **765** |

Training uses only edges whose two source coordinates are inside their panel's
first floor(2*n/3) cells. Closure is frozen before examining evaluation edges.
Under the joint training constraints, 8/68 evaluation label pairs are already
forced equal; accepting all evaluation equality hypotheses adds 39 merges.
These counts are **not verified plaintext predictions**: no actual plaintext
is known, and evaluation equalities remain assumptions. Full closure is a
separate conditional deduction, not a training-only forecast success.

The joint full component sizes are:

```text
68, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1
```

The 68-label component covers 893 corpus cells (86.20%). Its representative ID
is 0; that does **not** identify a plaintext zero or any letter. There are
exactly K^15 maps to a specified K-character alphabet, allowing unused
characters. No such map can produce more than 15 different characters, avoid
the E2 constant run, or distinguish any two cells inside that component.

The 893-cell mass and longest run are post-evaluation descriptive consequences
of the preregistered full class streams, separately checked and labeled in the
audit. They did not select another model, threshold or success criterion.

## Verification and controls

- 64 small graphs: exhaustive binary-map enumeration agrees exactly with
  closure and the 2^component_count assignment count.
- 16 dense planted partitions recover every homophone class exactly. Injecting
  an edge across two classes merges precisely those classes and violates the
  original planted character distinction.
- All 16 global-renaming controls preserve every full equality pattern,
  component-size profile, frozen closure count and forced adjacent-pair count.
  This is expected mathematical invariance, **not positive signal or a p-value**.
- The independent checker imports no runner. Bitset transitive closure verifies
  every subset/split, each edge's corpus coordinates, all class streams, and
  acyclic source-grounded spanning forests for every component. It independently
  checks calibration/control records and the derived mass/run witnesses.

All checks pass. There is no fitted key or character assignment, no optimizer
timeout and no claim to have recovered a plaintext alphabet. The original report
is unchanged after evaluation; the separate audit includes derived descriptions.

## Interpretation and limits

The test distinguishes the **joint static-map/repeated-plaintext interpretation**
from arbitrary dynamic encodings. Any proposed decode with more than 15 distinct
characters is incompatible with that precise conjunction. It does not determine
which assumption fails, establish that these isomorphs represent equal plaintext,
or exclude static maps without these alignment assumptions. A nontextual code,
other alphabets, different alignments or dynamic mechanisms are not ruled out.
Do not soften one of the alignments to rescue this evaluated model and describe
that changed model as this experiment's success.

This exact restriction makes repeated language-optimizer variations under the
same alignment interpretation less promising. It does not supply the missing
historical mechanism, key or meaningful text. N06/N18 and the full solving goal
remain unresolved rather than becoming broad cipher/language exclusions.

## Reproduce

```text
uv run --no-project python -B experiments/alignment_static/run.py
uv run --no-project python -B experiments/alignment_static/check.py
uv run --no-project python -B verify.py
```

- Corpus SHA-256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Results SHA-256:
  `d4fffca2598eda6c2e41e2919902bbc191e0b8f9e044dfc19f0842f265fde9b9`.
- Independent audit SHA-256:
  `5f1e772297ec738c433789d543a73b73940b51179f51a456b3a47206a84deed2`.

The report pins input/protocol/runner hashes; the audit pins its checker.
`key: null` records that no key was fitted. Baseline verification is not a
decryption or independent validation of a Noita solution.
