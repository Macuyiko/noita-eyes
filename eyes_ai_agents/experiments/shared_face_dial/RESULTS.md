# N701: shared-dial corollary, already excluded by N699

This calculation is REDUNDANT with N699's certified3blocks27capacity result.
A shared three-position face dial partitions81normal symbols into3phase
classes of27 and permutes those classes, so N699already excludes it under
the same four equal-input hypotheses. It should have been used directly.
No additional cipher family is excluded by this experiment.

An alternative short proof for the rotation-only subcase is preserved: four
actual closed walks give independent phase-increment equations overF3, with
coefficient matrix

```
1 0 2 1
1 1 1 2
1 1 0 2
2 1 0 2
```

The stored inverse verifies rank4. All four relative phase increments must
therefore be0, putting all68connected core symbols in one phase class. Capacity
27is impossible. Walk lengths13/10/13/11, all steps independently bound to
current raw trimmed maps. Of81increment tuples,80violate a loop and the
zero tuple violates capacity. This is an exact corollary, not another
statistically independent observation or a general commuting-state test.

N76/N77used related loop reasoning on three UNTRIMMED maps. The present
certificate explicitly uses the FOUR current TRIMMED maps, so their old
certificates were not silently transferred. N699's newer broader certificate
already applies directly and is the reason this follow-up is redundant.

Independent audit checks16fresh global-phase positive fixtures,16negative
68cycle fixtures,32tiny exhaustive root-normalized3coloring cases, everyraw
map/walk, inverse-matrix product, all81increment decisions and capacities.
Producer0.018seconds, audit PASS, standardlibrary/no native solver. Sole actual
data/corpus.json remains1036symbols, raw0based/header-inclusive/half-open;
same four trimmed hypothetical equal-input relations as N699/N700, all exposed.
No plaintext, history, key or independent evaluation is claimed.

Result SHA-256: `f3e4c172a951a364dfbce57c701977abd70c98271997dba28a38d077bca70674`.
Auditor SHA-256: `4e58870c1bc82cfcc92fe685407788997212c7345e50fb8a46c37f7a680e056e`.
Exact corpus/plan/producer hashes and proof walks/inverse are in result.json;
audit.json explicitly records redundancy with N699. Commands run.py then
audit.py, standard-library Python -B through uv. Stop this shared-dial branch;
do not reinterpret the calculation as a new mechanism-identifying result.
