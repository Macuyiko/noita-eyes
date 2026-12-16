# Kissat does not recover the unchanged planted Naugam instance in ten minutes

N824, requested solver substitution: **UNKNOWN**, no Boolean model, no physical
key or reserve prediction. Native standalone Kissat4.0.4 exits cleanly with code0
at its600-second alarm,600.598s measured wall time,598.79s CPU time. It performs
56062 conflicts,990963 decisions and4329897873 propagations. Peak resident set
1110315008bytes (1059MiB reported). The external630s guard is not used; no OOM
or unrelated process termination. No actual Eyes fit is run.

This tests the exact83-card Naugam D33/S8/K41 common arbitrary reset model from
N673, including its original three trimmed input-word hypotheses with untied
entries. Other D/S/K, reset assumptions, policies and encodings are outside
scope. The original source673000 is deliberately reused, already exposed.
Its original667-cell training split and360-cell reserve remain fixed. No new
source, key hint, learned-clause transfer, solver options sweep or selection
using reserved truth. No key exists to align or freeze.

Official [upstream Kissat](https://github.com/arminbiere/kissat), pinned commit
8af8e56f174b778aef3aa45af9f739b2a5f492c2, builds as4.0.4 with GCC7.4.0 in the
existing digest-pinned GAP Linux image. Archive SHA256
9268b6daaf76ea34ea9da503338beddc5539eb783d1a83a37a7af2a028f3b236;
binary SHA25604fcf08e11523362ff3b97b41d7788403831bc45cef7c79614d3b5645ee2c920.
All869 official build-test jobs pass. Standalone default solver options/seed,
one sequential process, container CPU cap1/RAM cap32GiB. Original CryptoMiniSat
used16threads and600 nominal seconds including encoding. This is a recovery
comparison on one unchanged instance, not an equal-CPU performance ranking or
evidence of general solver superiority/inferiority.

The frozen headerless clause payload is reused exactly, SHA256
fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0:
3124773 Booleans,12408575 clauses,285387701 bytes. Kissat requires a DIMACS
header even with --relaxed. The first smoke parse fails before any planted
solve; its code/log/receipt are preserved under run_headerless.py and
setup_headerless_*. Separate copies prepend only the correct DIMACS header;
every original payload byte and logical clause is unchanged. An earlier PySAT
Windows kissat404 smoke invocation exits1 without output, also before any
planted fit. These are setup failures, not solver outcomes on this instance.

The original12 tiny CNFs all return SAT; every returned literal assignment is
independently checked against its actual input clauses. Four corresponding
physical problems had been rejected by projection before full encoding and
their CNF files are satisfiable partial encodings; they are explicitly NOT
treated as UNSAT controls. Additional two-unit contradiction returns UNSAT and
a two-clause SAT smoke returns a verified model. Total6520 preflight clauses
are independently checked. No changed encoding is fitted after evaluation.

Native log records parsing, simplification, conflicts/restarts and interleaved
inprocessing. Thus it demonstrably searches; no inference from elapsed time
alone or claim that all later simplification is absent. It eventually returns
UNKNOWN on a formula with an existing independently checked satisfiable source
extension. This is not an exclusion of the tested cipher model.

An encoding-only count identifies1559122 one-hot position-choice Booleans,
1546858 sequential at-most-one auxiliaries and18793 swap-touch auxiliaries,
total3124773, representing19028 position variables. These counts do not prove
that a binary or other smaller encoding will solve faster. More ciphertext
restricts possible decks while adding state variables/constraints; factorial
brute-force size alone does not settle symbolic solver feasibility.

Independent audit PASS,8.776s: all13 header adapters have exact frozen payload
hashes and independently recounted variable/clause headers; build/archive/binary
hashes and tests agree; preflight models/terminal statuses are checked; native
container is terminal, not OOM, and all limits/log/input hashes agree. Reuses
N673's pinned known-key Boolean-extension certificate for all12408575 clauses;
it does not rerun or rewrite that old audit. No Boolean model is returned by
Kissat, so no new full-clause model validation or physical forecast is claimed.

Sole actual corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw coordinates zero-based/header-inclusive/half-open, original payload indices
raw-1. All actual data/source topology were exposed. No blind historical
prediction, p-value, language or puzzle solution is claimed. Source/input/key,
code, archive/binary/CNF and log hashes are retained in result.json/audit.json.

```text
uv.exe run --no-project python -B experiments/naugam_kissat/run.py
uv.exe run --no-project python -B experiments/naugam_kissat/check.py
```

A concrete CNF improvement or independent identifying information remains a
possible route. An unchanged longer default Kissat retry is not demonstrated
to have payoff by this run.
