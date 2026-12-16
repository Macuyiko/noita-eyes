#216 equivalent chart keys exceed the128-key completion cap

Source650000 has216 distinct chart keys in one constructed position-
renaming gauge orbit. All decode its1036 ciphertext cells using37 inputs.
Every decoded numeric sequence is different, but each is related to the
generating input sequence by one global bijection of symbol names. Their
plaintext equality patterns therefore agree across all nine panels.

N650/N651 require complete projected chart enumeration but stop at128
keys. Since all216 fit train and reserve, this gate cannot pass on this
source even if key inference succeeds. Their actual outcomes remain
UNKNOWN with zero returned charts. This does not explain the failure to
find even one key, or retroactively turn either trial into recovery.

## Construction

Let H be the allowed head pairs i<j. A position permutation sigma fixes0
and obeys sigma(i)<sigma(j) on every edge in H. Simultaneously conjugate
positions and card identities by sigma. Initial identity remains identity;
the forward three-cycle at(i,j) becomes the forward three-cycle at
(sigma(i),sigma(j)). Transform each eye's hidden identity pair by sigma
and leave auxiliary codes fixed. Rename each input head by the same map.
Ciphertext is unchanged for every word over the allowed palette, under
that global input-symbol renaming.

Only allowed edges must preserve orientation. Source650000 has32 allowed
pair heads plus5 static auxiliaries. Its32 directed head edges define a
DAG on positions1..12. Its linear extensions are precisely the permitted
position renamings in this orbit. A4096-subset DP counts216; independent
maximal-vertex recursion agrees. Every transformed83-entry chart is
different and retains the sorted auxiliary naming gauge. Each mapped
palette has37 elements, so the cap37 arbitrary-chart model permits them.
They are distinct projected chart values, not duplicated internal CP states.

## Independent checks and scope

All216 charts are physically replayed on223776 source cells. The independent
auditor regenerates the source, uses inverse-position decoding, verifies
each chart and global input-code bijection, and checks6912 large-source
generator conjugacies. It also checks all1098 small allowed-head subsets
at sizes3..6 by exhaustive position permutations and1364 individual tiny
generator conjugacies. Reversing a used head gives the inverse cycle,
confirming why the order condition is necessary for this construction.

This counts one gauge orbit, not all compatible source keys or plaintext
patterns. The source and its true palette are exposed, used for a post-
evaluation construction, not blind recovery. No actual Eyes fitting occurs.
Actual data supplied only the source lengths and was previously exposed.
Coordinates remain raw zero-based/header-inclusive/half-open. No language
or puzzle plaintext is recovered.

The N647 fixed-chart ambiguity remains different: its alternative key has
inconsistent input renamings, so this argument does not repair that failed
prediction. N649's numerical-chart exclusion is unchanged: transformed
arbitrary charts need not remain in that restricted numerical family.

Future calibration must quotient proven key symmetries or evaluate recovery
up to a justified global input-symbol bijection. Any label alignment must
be frozen from training evaluation before reserve comparison, without
using held-out truth to choose a key. Actual fitting witnesses still do
not establish meaningful plaintext. No new metric is applied retroactively.

Commands:

```text
uv.exe run --no-project python -B experiments/pivot_head_gauge/run.py
uv.exe run --no-project python -B experiments/pivot_head_gauge/audit.py
```

Exact source/plan/code hashes are in result.json. Receipt SHA256:
9d090d48419104c45d1d825304669a5f3e6a26ae89bfeb2507623f37d8501c17.
Independent audit SHA256:
e13663980140c3215af633f37026f96b23f65b666e6c01eb4669507723db2b81.
