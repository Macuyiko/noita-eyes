# Corrected16-task initial-deck-directed portfolio actually searches; still UNKNOWN

N837: **UNKNOWN**, no recovered key. This separately preregistered correction
closes N836's scheduling ambiguity. Final native statistics verify all16 named
root-directed tasks have positive conflicts and branches; no shared-tree tasks
are listed or contribute. Source1 and actual Eyes fitting are UNRUN.

The sole code/configuration change from N836 is shared_tree_num_workers=0.
Audit compares the two runner texts byte-for-byte after removing that one line,
and parameter texts after removing the corresponding one field. All other
choices remain fixed:16workers/16namedfullsubsolvers,83 initial-card positions,
minimum-domain/minimum-value strategy, frequency/card-ID tie order, randomized
top-four variable selection and seeds0..15. Default fallback completion after
the initial-deck strategy is retained. This is16 root-directed task searches,
not a trace-level proof that every individual decision concerned a root variable.

The cipher model/data remain identical to N835/N836: full1027 payload cells
from all1036 actual source-corpus cells;83D33/rightS8/K41/common arbitrary
initial deck/raw first symbols external; two conditional E1/W1 pureR4 resets
raw[25:29),[33:37), no other PT equalities or language assumptions. Core model
text hashes match a rebuilt N835 encoder before adding search_strategy. No
constraints, key values or hints change.

The known-key-pinned copy reproduces all1027 source835000 outputs and full
83-card resets. No key pins/learned clauses transfer to the separate unknown
process. Source835000 and earlier outcomes were exposed before this test;
source generation was not changed or repeated.

Unknown fit uses ORTools9.15.6755,60s native soft timeout/120s subprocess guard.
Search starts6.07s with16workers and exactly16 full-problem tasks root00..15.
All have positive counters,40910..49593 conflicts and938876..957186 branches.
The response itself reports47772 conflicts/946416branches/43767080propagations,
matching root04; these are not all-worker aggregates or distance-to-key scores.
It returns UNKNOWN at63.5923 native wall seconds,66.244 externally. Exit0,
no external guard. The soft overrun is preserved; no hard60s claim. There is no
independent peak-memory measurement or explicit memory cap.

The exact-key/input recovery gate fails because there is no model. No second
unknown control, actual fit, forecasts or additional configurations follow.
The result establishes neither a general root-first speed ranking nor a cipher
exclusion. It supplies no reason for another unchanged longer run.

Independent audit PASS: one-line change, parameter texts, unchanged model/input
hashes, all83 root strategy IDs, all16 positive native task counters, absence
of shared-tree tasks, process guards/status,1027 pinned solution cells and all
full-state reset identities via inverse-position replay. The prior N836 result
and its scheduling deviation remain unchanged. No setup failures occurred here.

Official [OR-Tools9.15 parameter definitions](https://github.com/google/or-tools/blob/v9.15/ortools/sat/sat_parameters.proto)
describe negative shared-tree worker counts as automatic selection and positive
counts as explicit allocation. Native logs here establish the zero-count
configuration's actual scheduling, rather than relying on an intended setting.

Sole actual corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open, external index=raw-1.
All source/target structure was exposed. Full controls are fitted, so no blind
holdout, statistical significance, plaintext/language or historical mechanism
identification is claimed. Exact keys/hashes/logs/receipts are retained alongside
result.json/audit.json and the source835000 record in N835 sources.json.

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_root16_corrected/run.py
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_root16_corrected/check.py
```
