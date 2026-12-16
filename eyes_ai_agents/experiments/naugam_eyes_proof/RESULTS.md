# Independent proof production succeeds; verification times out

N859: standalone proof-enabled Kissat also reports UNSAT on the exact N858
actual Eyes CNF. It emits a401440595-byte binary DRAT certificate. Independent
drat-trim reads the entire file and begins backward verification, but returns
`s TIMEOUT` at600s. **No checked proof or formal exclusion is established.**
The old checker returns exit0 on timeout; acceptance correctly also requires
explicit `s VERIFIED`, so this does not become an accidental certificate pass.

Standalone Kissat CPU198.48s/overall202.640137s,1013347 conflicts,
12750690 decisions/647057508 propagations. Checker overall601.280514s;
no external guard, memory OOM, proof-size cap, option sweep or search retry.
The actual CNF is unchanged625692vars2999630clauses, SHA256
2128b6b10e9bb1e3da6686c68821d9dae3c2bbaf3bebb0753eb7d8d93d5aae1e.
Proof SHA25696589f4bffa214e00faccefe42666ed4a7655bbac5197df9334ef478e47b34c9.

Toolchain: local immutable N825 image's bundled patched Kissat4.0.2 source
copied into a new directory, default proof-enabled build, and separate bundled
drat-trim.c (2017) compiled with gcc-O2. No source downloads or modifications
to the original solver image. Dockerfile records build. Proof image
sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9.
Solver binary5298fa13c07706aeb9fa4c41f20a6e77f0d9b7e089d84c2bd25fa2088a95cdce;
checker18ecb7e6f9b36917f9aea11b3122873f4fced11498d318a945e38e38fcf85188.
Full source/tool hashes in tool_hashes.txt.

Before substantial run: genuine tiny UNSAT proof accepted; genuine SAT solved
SAT; deliberately false empty-clause proof against SAT rejected NOT VERIFIED
with nonzero exit. Standalone `--unsat --seed=0 --time=600`, one run,
Docker1CPU/16GiB,660s guard/8GiB proof cap. Checker one call `-t600`,
1CPU/24GiB/660s guard. Standalone writer/checker inherently serial; N858
actual/control remain16worker Painless. Containers terminal/inspected/removed.
Inputs read-only, proof output separate. No data, key or parameter adjustments.

Audit PASS means retained records/hashes/controls/limits/input identity checked;
its explicit proof_verified field is FALSE. No exclusion is established. It links
N858's independent full positive-control exact-key/1027-input replay and
known/returned clause/state audit, as well as all1036 corpus cells/hash and
the exact1027 payload translation. TRANSLATION.md gives the conditional semantic
argument; it is not a claim that the large proof has been verified.

Interpretation: two native executions (Painless portfolio and standalone
Kissat, not independent solver implementations) agree on UNSAT for p83/D33/
rightS8/K41/common reset/header-external, without PT equalities. Certifying the
refutation remains unresolved. Other D/S/header/reset/read-window variants
are open; no historical solution, language or plaintext claim. All actual
data already inspected; no forecast, held-out score or p-value.

Replay evidence audit only (does not retry solver or checker):

```text
uv.exe run --no-project python -B experiments/naugam_eyes_proof/check.py
```
