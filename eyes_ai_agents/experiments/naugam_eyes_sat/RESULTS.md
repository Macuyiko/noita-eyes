# Fixed-setting actual Eyes native UNSAT; full-length positive control recovered

N858 tests a real cipher instance after N857's synthetic compatible-key result.
This is an existence test, not a retroactive pass of N857's failed strict gate.

| Input | Cells | Native result | Resolution | Physical validation |
|---|---:|---|---:|---|
| Actual Eyes, first raw cell external | 1027 | UNSAT | 123.341057s | no SAT model |
| Exposed source850001, full-length | 1027 | SAT | 286.450309s | exact source root and all1027 inputs |

Both models have625692 variables/2999630 clauses and919 stored decks. Actual
and control share panel lengths/prefix topology. Overall container intervals
124.078s and287.175s. All16 workers launch13.67s/13.70s; active search, no
OOM, native limit, external guard, retry or setting sweep. Actual worker totals
3626728 conflicts/2557828225 propagations/108281 restarts/29329150 decisions;
control13405239/8002505627/334573/85239817 respectively.

Exact model:83 distinct cards, arbitrary common root reset per panel. Input
h in0..40 emits deck[h], swaps with deck[(h+33)%83], rotates right8. No
plaintext equalities, assumed repeated words, language, crib, root hint or
operation selection imported. First raw symbol being external is an explicit
hypothesis. All1036 actual corpus cells loaded/hash checked, all1027 remaining
cells fitted. No reserved actual cells or predictive evaluation; previously
exposed full data. Source850001 was also previously exposed, not blind truth.

Frozen N856/N857 complete-channel slot-ID encoder/oracle bytes unchanged.
Before either search the known full control assignment satisfies every clause
and all919 complete physical deck states. The independent audit repeats every
known and returned control clause/state check, exact root/input comparison,
source/corpus/schema/CNF hashes, immutable prior audits/image, read-only CNF-only
native mount, limits and terminal inspections. Audit PASS; no plaintext meaning
or historical authorship is implied by the synthetic recovery.

Native Painless/Kissat4.0.2 reports UNSAT for EXACTLY D33/rightS8/K41 under
these reset/header assumptions. Its build exports no proof. This result alone
is recorded as native solver evidence, not a proof-checked exclusion or a
rejection of all D/S and variants. Independent proof production/checking is
recorded separately under N859. UNKNOWN would not be an exclusion.

Prior strict N857 root/head/all-reserve gate remains FAILED; its source1 was
UNRUN there. Here source850001 full data is a newly frozen paired experiment
for existence testing, with the same600s native/660outer budget on target and
control,16Kissat/Horde workers,Docker16CPU/32GiB. First returned model only.
No post-evaluation parameter, model, control selection or source modification.

Coordinates raw0-based/header-inclusive/half-open; fitted raw[1:length] for
each of E1,W1,E2,W2,E3,W3,E4,W4,E5. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Exact code/input/CNF/key/log hashes in result.json/audit.json. Replay:

```text
uv.exe run --no-project python -B experiments/naugam_eyes_sat/check.py
```
