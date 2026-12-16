# Cube-flag blank frames fail the three old word hypotheses jointly

N844: **conditional exclusion**, not a solution or an exclusion of moving-blank
ciphers generally. The 84 flags (line inside affine plane) of the binary cube
give a concrete 83-tile-plus-blank carrier. Its 1344 affine frame actions
cannot realize all three tested relative maps on one common initial tile chart.
This holds separately when raw positions 0, 1, or 2 begin encryption.

The three repeated-plaintext hypotheses are E2[40:71)=E2[75:106),
E4[58:90)=E5[59:91), and E4[69:102)=W4[72:105).
They remain hypotheses. The observed ciphertext isomorphs are not invalidated.
All coordinates are zero-based, header-inclusive, half-open; the separately
tested payload index is raw-offset. All 1036 corpus cells were loaded.

## Exact finite test

Each individual partial map passes an exact cycle-extension test. In order,
the three maps permit 168, 608, and 420 affine elements. Thus simply checking
cycle lengths would have missed the obstruction.

H1's 168 permitted elements form one conjugacy class, verified by enumerating
all 1344 conjugators. Simultaneous chart relabeling therefore fixes H1 to one
representative without loss. Its two fixed flags are the only possible chart
images of token30, which H1 fixes. For each of the 608*420=255360 H2/H3 pairs,
both root images were propagated along the combined constraint graph.

| Encryption starts at raw | Connected root component | Root assignments | Embeddings |
|---|---:|---:|---:|
| 0 | 65 tokens | 510720 | 0 |
| 1 | 66 tokens | 510720 | 0 |
| 2 | 66 tokens | 510720 | 0 |

Every root-component assignment already contradicts an edge or chart
injectivity. Remaining components cannot repair this. No solver, timeout,
alphabet cap, language guess, or arbitrary operation fitting is involved.
The three cases reuse the same data and are not independent replications.

The producer took about 0.60 seconds per target case. Three fresh planted
geometry controls used the same partial-map domain sets, common charts,
candidate sets, search and budget. All returned complete chart witnesses
without truth pins (111748, 42268, and 3202 candidate pairs searched).
These controls are not physical encryption histories or statistical nulls.

## Independent checks

The auditor reconstructs planes as parity hyperplanes, enumerates affine
maps by filtering all 8! point permutations, and reconstructs transported
token edges with literal board swaps. A vectorized, depth-first propagation
checks all 510720 root assignments simultaneously, rather than reusing the
producer's per-tuple breadth-first search. All three cases have zero survivors.

All source truth charts and returned charts satisfy every edge and are full
bijections. The generic cycle/path packing criterion agrees with explicit
permutation extension for all partial injections and cycle signatures on
one through four points, including negatives. The individual-map producer
also checks 12096 known affine restrictions across the nine domain patterns.
Independent audit PASS, about 1.38 seconds; hashes in audit.json.

An initial auditor assertion compared tuple edges with JSON list edges;
normalizing their representations corrected that assertion. No source,
target, search configuration, or outcome changed.

## Scope and implication

This tests an arbitrary initial chart and arbitrary relative affine frames,
a relaxation of the proposed physical codec. Failure of that relaxation
rules out the codec with the stated common-chart/word premises. Different
initial tile layouts, different plaintext equalities, or frame actions
outside this affine group are not excluded. No physical command key was fit.

The construction was motivated by the open local-face case of N815, but
that much larger geometry remains outside this exclusion. This result does
not justify another unchanged Painless run. It illustrates a useful cheap
gate for a proposed simple frame group: test the joint relative maps before
trying to recover its physical commands or deck.

No blind target exists here; all ciphertext and word hypotheses were already
exposed. No plaintext, key, or language has been recovered.

Commands:

```text
uv.exe run --no-project python -B experiments/cube_flag_frames/run.py
uv.exe run --no-project python -B experiments/cube_flag_frames/joint.py
uv.exe run --no-project --with numpy==2.3.4 python -B experiments/cube_flag_frames/check.py
```

Sole analysis corpus data/corpus.json SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Exact maps, candidate counts, source charts, witnesses and code/input hashes
are in result.json, joint.json, sources.json and audit.json. PLAN.md and
JOINT_PLAN.md freeze the two stages before their respective searches.
