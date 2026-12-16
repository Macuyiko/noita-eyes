# Sixteen shared-clause Kissat workers do not recover the planted Naugam key

N825: **UNKNOWN**, no Boolean model or physical key, no reserve forecast and
no actual Eyes fit. The requested Painless run terminates normally with code0
at native600.012888s,601.015s externally measured including teardown. No OOM
or external660s guard stop. This does not exclude Naugam's cipher.

All16 Kissat workers launch at55.61s, the sharing thread at55.62s. Native parsing
finishes at49.78s and confirms all12408575 clauses/3124773 variables, filtered0.
All workers subsequently perform search, with positive conflicts/decisions.
This is a coordinated parallel run, not independent sequential retries:

| Measure | Observed |
|---|---:|
| Aggregate conflicts | 406641 |
| Aggregate decisions | 5854939 |
| Aggregate propagations | 24928313788 |
| Aggregate restarts | 12700 |
| Sharing rounds | 1088 |
| Clauses received by sharer | 391556 |
| Broadcast clause selections | 182677 |
| Filtered at sharer import | 9993 |
| Process user/system CPU seconds | 8724.883429 / 74.916602 |
| Peak resident set | 15548936 KiB |

Broadcast selections are recorded sharing events, not182677 independently
validated new discoveries or a count of successful native imports per worker.
OS samples show approximately16 cores in use; max sampled CPU1605.35% and24
OS threads, including transient initialization threads. Worker count is16,
not24. Memory samples settle around13GiB; the configured cap is64GiB and the
backend's displayed available limit is about62.53GiB. Native startup and
inprocessing count toward the600-second budget;544s after worker launch is
not claimed to be isolated search time.

Model/inputs unchanged from N673/N824:83-card Naugam D33/S8/K41, common arbitrary
initial deck, emit-before-swap then full right rotation, original three trimmed
word hypotheses with untied entries. Exposed source673000,667training cells
(panels0,1,2,6,7,8),360reserved cells(panels3,4,5). Exact original CNF clause
payload SHA256fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0.
Use N824's independently verified header-only adapter, without logical changes.
No hints, source key pins, new encoder, source selection or learned-clause import.
First-model/training-renaming/reserve gate cannot run because no model exists.

Stock [Painless](https://github.com/lip6/painless) pinned commit
31e6cf957cd2bb442b41f075cf2ece789f9f1d34, archive SHA256
40fdadbde7f924275508949b75dc98ab9afac2e068ac2bd66a3d71b77a0e5e6e.
Release build succeeds in67.610s with GCC12.2.0, OpenMPI4.1.4, Boost1.74.0.3.
Its integrated Kissat is4.0.2, unlike standalone4.0.4 in N824. Binary SHA256
a2dc2176ea91ab1c24558081de6a80154bed75bcb1509743c4f845c62442175f;
exact immutable image ID and base-image digest are in image.json/PLAN.md.
No upstream algorithm patches; build in isolated container. Other solver
libraries are built for linking, but only Kissat workers are selected.

Frozen options: -c=16 -solver=k -shr-strat=1 -gshr-strat=-1 -v=1 -t=600.
Default Simple portfolio/diversification and one HordeSat local sharing group;
distributed mode, PRS and SBVA portfolios are not selected. No seed/configuration
sweep or rerun. Original CMS16thread and standalone Kissat results are scope
references, not a controlled general solver ranking or isolated causal test of
sharing: defaults, engine versions, preprocessing and runtime boundaries differ.

Preflight14 formulas pass with the same16worker/sharing options and10-second
budgets:12 original tiny CNFs plus SAT/UNSAT smoke. Every returned SAT model is
independently checked against its actual clauses,6520clauses total. The four
projection-empty physical fixtures have satisfiable partial CNFs; they are
explicitly not called UNSAT physical controls. The separate unit contradiction
is the UNSAT smoke.

Independent audit PASS,1.571s: archive, image/binary/configuration hashes; exact
header-adapter payload hashes; all preflight SAT literals; terminal container,
limits, worker IDs/launch times, counters, sharing and OS samples. Four critical
compiled source files match the pinned archive, including the Kissat C statistics
adapter. N673's pinned full known-key Boolean certificate is reused unchanged;
this is not a fresh unknown-key recovery or a repeat of that old audit.

An initial auditor used misleading *PerSec/*PerConf C field names as semantic
labels, and ANSI colour resets prevented timestamp extraction. The C adapter
actually assigns raw counters to those fields. check_initial.py/audit_initial.json
are retained; the corrected checker reports totals and strips ANSI for timestamp
parsing. No search code, options, input, native log, status or selection changed.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
This run reuses the frozen source CNF rather than refitting actual ciphertext.
Raw coordinates zero-based/header-inclusive/half-open; source payload indices
are raw-1. All source/target topology was exposed. No blind historical prediction,
language, p-value or cipher-family exclusion. Source/key/input/code/image/log
hashes are in result.json/audit.json. Commands:

```text
uv.exe run --no-project python -B experiments/naugam_painless/run.py
uv.exe run --no-project python -B experiments/naugam_painless/check.py
```

This closes the untested16-worker coordinated Kissat question for this frozen
instance/configuration/budget. Further unchanged solver runs have no demonstrated
payoff here; a concrete identifying constraint or encoding improvement remains
a possible next route.
