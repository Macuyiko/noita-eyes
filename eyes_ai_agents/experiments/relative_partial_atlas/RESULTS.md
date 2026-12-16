# Eyes step-ratio source test with partial structured charts

All 99,232 Eyes combinations fail. Each combines a 32-label fragment of a
structured rank chart with a specific shared starting position in a cached
English or Finnish Grimm text. The other 51 ranks can be arranged arbitrarily.
The contradictions use the first seven panels alone.

The comparison uses all 443 distinct charts from N1141. The four fragments
fix raw labels 0–31, 26–57, or 51–82, or the 32 labels selected for density of
fully specified training triples. The dense fragment depends on ciphertext
only. All 56 shared source starts compatible with the exact chart-free N1142
conditions are included. Those are 11 English letters-only, 2 English with
spaces, 33 Finnish letters-only and 10 Finnish with spaces. N1142's stored
ratio examples all belong to that shared-start set.

| Fragment | Training cells fully specified | Passed the fixed-table check | Admits a complete chart |
|---|---:|---:|---:|
| Raw labels 0–31 | 48 | 0 | 0 |
| Raw labels 26–57 | 34 | 189 | 0 |
| Raw labels 51–82 | 38 | 0 | 0 |
| Dense 32 labels | 154 | 0 | 0 |

For the 189 combinations that pass the first check, an unassigned label
has no legal rank. Each of the 51 unused ranks would create a code with
conflicting character assignments, either against an already specified
triple or between triples completed by placing that label. The independent
audit reconstructed the complete screening matrices and verified a concrete
empty domain for every surviving combination. No Eyes branch reached the
search cap.

Each control preserved one 32-label atlas fragment and shuffled the other
51 ranks. The test selected the generating fragment from all 443 candidates
and uniquely completed both charts. Frozen training tables decoded 225/225
and 226/226 covered characters respectively in W4/E5, out of 226 in each
control. The first control's missing reserve code appeared only outside
training. All 100,118 initial decisions across Eyes and controls were
independently replayed.

This rules out the tested joint explanation of step-ratio feedback, a static
meaning table, one of the four structured fragments, and a shared start in
the tested normalized texts. Independent starts other than the stored examples,
other fragments and sources, and freely chosen charts remain open. No language
or source is inferred.

The full 1,036-symbol corpus was loaded. Source and control text positions begin
at raw `[4:n)`; coordinates are zero-based, header-inclusive and half-open.
All Eyes data and source profiles were previously inspected. The synthetic
controls were generated for this experiment. `result.json` pins the inputs,
code, training tables, and keys. `audit.json` records all empty-domain
certificates and the independent replay.
