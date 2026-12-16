# N73 — dropping the first quin breaks the registered exact isomorphs

**Zero of the 12 registered exact isomorphs survive the fixed `x mod25`
projection, including zero of the three primary windows.** All 1,024
motif-preserving controls also lose every one of those exact isomorphs. The
projection creates 30 adjacent payload doubles, versus zero raw doubles; controls
produce 13–51. Independent audit passes. No plaintext, key or language is found.

This tests a concrete part of the user's community lead. It does **not**
replicate or refute the undefined “around75percent isomorphic” metric. No metric,
window selection, code or control budget accompanied that number. Exact
isomorphism and an unspecified approximate score are different questions.

## Fixed reading and what follows arithmetically

For the existing canonical trigram reading, `x=25*d0+5*d1+d2`. The proposed
split is `tag=x//25` and `payload=x%25`, i.e. remove the most significant quin,
not shift a panel's grouping or remove its first symbol. All 1,036 cells,
including the ordinary indexing “headers”, are retained. No alternative order,
missing-A alphabet, letter assignment, mechanism or state transition is fitted.

Observed raw support is every integer 0–82. Consequently the projected support
is **exactly 25** values, not evidence that 25 plaintext letters were identified.
Tags 0–2 each permit all 25 residues; tag 3 permits only residues 0–7. This is
forced by `75<=x<=82`, not an independent statistical clue to a special state.
Payloads 0–7 each have four raw preimages; 8–24 each have three. Keeping tag and
payload together is lossless (`x=25*tag+payload`) and still has 83 distinct pairs.
Discarding tag is a many-to-one loss of information.

Full-corpus tag counts are **317,312,310,97**. Tag-3 payload counts at residues
0–7 are **18,8,10,13,12,15,14,7**, with zero at 8–24. All raw/joint/payload
counts and exact projection hashes are saved in the result. Those counts alone
establish neither tag independence nor a hidden-state, language or cipher model.

## Exact isomorphism criterion and source-grounded counterexamples

For a raw isomorphic window pair with observed partial bijection f, projection
pi preserves an exact isomorph iff, for every two aligned positions i,j,

`pi(A[i])=pi(A[j])` **iff** `pi(B[i])=pi(B[j])`.

Equivalently pi composed with f must descend to an **injective** partial function
on the observed payload fibers. A raw bijection does not guarantee this. For
example `[0,25,0] -> [0,1,0]` is raw-isomorphic but projects to
`[0,0,0] -> [0,1,0]`, which is not. Projection can create or destroy patterns.

The pre-existing 12 windows in `data/relations.json` are tested unchanged. They
include shifted, nested and overlapping examples, not 12 independent supports.
All 12 have exact raw partial bijections; all 12 fail the projected condition.
Here are the first lexicographic violating position pairs for the three primary
N01 windows. Positions are zero-based, header-inclusive; window intervals are
half-open. Each source payload repeats but its aligned target payload differs:

| Registered raw relation | Source positions/raw -> payload | Target positions/raw -> payload |
|---|---|---|
| `E2[39:71] -> E2[74:106]` | `E2{40,45}`: 56,6 -> **6,6** | `E2{75,80}`: 37,41 -> **12,16** |
| `E4[57:90] -> E5[58:91]` | `E4{57,63}`: 25,50 -> **0,0** | `E5{58,64}`: 26,71 -> **1,21** |
| `E4[68:102] -> W4[71:105]` | `E4{68,70}`: 79,4 -> **4,4** | `W4{71,73}`: 63,37 -> **13,12** |

The first example in quin notation is `211,011 -> 122,131`; dropping the first
digit gives `11,11 -> 22,31`. Thus no function on the source payload alone can
represent that registered window transformation. Every raw/payload pattern,
observed valid map or first conflicting pair, literal values and absolute source
cells is stored. No plaintext equality is asserted for any raw isomorph.

These are counterexamples to **automatic preservation of these exact raw
relations**. They do not exclude every state/tag cipher or imply that a cipher
must preserve an arbitrary quotient. A noisy/approximate relation or a mechanism
where tags remain necessary would require its own specified test. Random tag
claims also need a generative stochastic model: an isomorph does not make all
random-tag mechanisms logically impossible.

## Structure-preserving controls and alphabet-collapse effect

Each of 1,024 frozen controls applies one global seeded permutation of all 83
raw labels across every panel, then applies the same tag/payload split and all
12 registered-window tests. This preserves **every raw equality, copy, motif,
isomorph and panel shape**, plus raw-count multiplicities and the 4/3-sized
payload fibers. It preserves the allowed tag/payload support by keeping values
0–82. It does **not** fix numeric-label or payload histograms: their assignment
is precisely the convention being tested. No fitting or favorable-window
selection occurs on actual or controls.

All controls retain all exact raw isomorphs and lose all projected isomorphs:
the surviving-window count distribution is `{0:1024}` both over all 12 and
over the three primary cases. Therefore this registered exact-preservation test
does not distinguish the numerical projection from arbitrary label collapse.
No p-value, independent-replication count or evidence for a state cipher follows.

Within panels, projected adjacent doubles number:

| Panel | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw equal neighbors | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Payload equal neighbors | 1 | 4 | 2 | 2 | 3 | 4 | 5 | 5 | 4 | 30 |

Controls yield 13–51 projected adjacent doubles; 68 controls have exactly 30.
This is descriptive accounting, not a significance or language claim. It shows
why an alphabet-size reduction creates repeats without recovering plaintext.
No cross-panel join or other lag is counted, and no new motif scan is performed.

## Soundness, accounting and independent audit

- Complete tiny oracle: all 125 n5 length-three rows times all 120 raw bijections,
  under projection `x mod2` (15,000 pairs). Raw patterns/maps, projected equality
  patterns, quotient-fiber condition and replay agree in every case: 6,360
  preserve isomorphism, 8,640 destroy it. These proportions are tiny-fixture
  accounting, not the community's75percent metric.
- Sixteen full 1,036-cell supplied quotient-compatible 83-label permutations
  preserve exact raw and projected relations. All 83 raw labels and 25 payload
  values are present, and observed maps replay their supplied full permutations.
  This is a correctness/sensitivity check with supplied alignment, not blind
  key, text or language recovery. No retries or oracle rescue.
- Six real artifact mutations reject wrong projection/support counts, an invalid
  factor map, a false preservation certificate, a changed source coordinate,
  a control that is not one global rename, and class IDs promoted to plaintext.
- The 1,025 actual/control datasets receive the same fixed diagnostics: 12,300
  paired raw/payload window checks. There are no extensions, variant projections,
  timeouts, native solver calls, key/language fits or network requests.
- Standalone `check.py` imports no producer. It reconstructs all canonical
  digits/decompositions, counts/support/adjacency, every raw/payload source map or
  first conflict, all 1,024 control permutations/data hashes/diagnostics, all tiny
  oracle outcomes, 16 positives and exact claim/scope boundaries. It verifies the
  full 1,036-cell corpus and all original relation coordinates without truncation.

Producer plus inline literal checks take 9.419492 seconds, excluding preflight
and standalone audit. Control gzip artifact: 1,927,379 bytes; complete tiny gzip:
106,845 bytes. No preflight, execution or audit failure occurs. Independent
same-agent code is not independent human review or community-source
authentication. The checker proves these finite structural results, not meaning
or historical construction. No result or model is changed after evaluation.

## Artifacts and reproduction

```text
uv run --no-project python -B experiments/quinary_projection/run.py --preflight
uv run --no-project python -B experiments/quinary_projection/run.py
uv run --no-project python -B experiments/quinary_projection/check.py
uv run --no-project python -B experiments/quinary_projection/summarize.py
uv run --no-project python -B verify.py
```

Writers refuse overwrite. Original results retain audit-pending status; a
separate audit supplies completed verification. The reporter is a read-only
post-run summary, not a new search or selected metric.

| File | SHA256 |
|---|---|
| `PROTOCOL.md` | `947e5f4579856fa4f854b498df6b00b6700c9e5c09dfd81fbf3c624cea667bb9` |
| `engine.py` | `39747b18acab3a455b2b56c4bd45e435db696440f79618fcdcc91fc77946c16e` |
| `check.py` | `80421f52135feebc9f4a742abf6a5be66e07f2c4ed0652a95f9872804c28db71` |
| `run.py` | `466073f4f96458780412b1195de0ec9468485cfea93d3ffc966caddf6b67bef9` |
| `summarize.py` | `273a66e88f8647c5ef582ad7340b7df9b38311300944e88e1c964c8f74ef84fb` |
| `results/quinary_projection_preflight.json` | `d8f489fdadda49beb191815b07f6242cb211d96f4670d92102ef8117caf6f33f` |
| `results/quinary_projection_tiny.json.gz` | `d97e842d3a31930847832fb3ad624b879d58e3ca7211874231970ee09248b891` |
| `results/quinary_projection.json` | `4367a9608edac875074f1e56c401da50cf3fe22ee20abd68a9b5f8f5e8acbd12` |
| `results/quinary_projection_controls.json.gz` | `78118c22233de49ff58382bcd1a71470aed3f506484b4ea4936fff57c30717e9` |
| `results/quinary_projection_audit.json` | `ad2aa570eb6400344b2db511c60f93a2caf22b66d4b4a5b54d44facf107a69eb` |

Code paths in the table are relative to `experiments/quinary_projection/`.
The indexes pin code/input dependencies and full evidence archives; actual and
every control bind exact raw/tag/payload hashes. Synthetic supplied permutation
bytes are bound by the preflight artifact, not described as historical keys.

The sole canonical corpus remains `data/corpus.json`, all 1,036 symbols, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
All target data was already exposed; this is retrospective full-data structural
inspection, not a frozen forecast. Positions are zero-based/header-inclusive/
half-open. The community's date/role labels, GoogleDoc, missing-A/altar reading
and source of the75percent number are not independently authenticated here.

After a reviewed ledger-only manifest update, `verify.py` passes 14 tests,
24 hash-pinned files and 87 scoped ledger entries. This is baseline consistency,
not a decryption or revalidation of every historical conclusion.

## Complete-objective boundary

Observation: the fixed split loses all registered exact isomorphs and adds 30
adjacent collisions. Conditional deduction: the three registered raw maps do
not descend to functions on payload alone. Hypothesis still open: tags might
participate in a separately specified mechanism. No plaintext alphabet, language,
omitted letter, historical key, general state/tag exclusion or meaning follows.
The full mechanism/key, meaningful all-nine plaintext and independently
distinguishing solution validation remain unfinished; the goal remains active.
