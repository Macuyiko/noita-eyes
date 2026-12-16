# Forward checking also remains unresolved

N860 reuses N859's exact401440595-byte DRAT proof and exact original Eyes
CNF. Different algorithm: drat-trim `-f` forward checking, unchanged600s native
budget/660s outer guard. This is not a solver retry or a longer backward run.

Both native forward preflights pass: genuine tiny UNSAT proof VERIFIED, false
proof against SAT rejected. Main checker remains active through660s, then the
external guard stops its named container; overall666.598456s includes stop and
inspection. No native final verdict is printed (log remains buffered/empty),
so neither a completed check nor a native timeout/invalid proof is claimed.
Audit proof_verified=FALSE. Proof certification remains unresolved.

Pinned N859 checker/image,1CPU24GiB, original CNF and proof folders read-only.
Resource samples show actual CPU work; no OOM or source/proof modification.
All containers inspected terminal and removed. Input/proof hashes unchanged:
CNF2128b6b10e9bb1e3da6686c68821d9dae3c2bbaf3bebb0753eb7d8d93d5aae1e;
proof96589f4bffa214e00faccefe42666ed4a7655bbac5197df9334ef478e47b34c9.

Independent audit PASS means complete immutable hash/input identity, native
options/mounts/limits/terminal state, preflight result and acceptance-rule
checks. It does not turn incomplete verification into a proof. No additional
fitting, parameter search, model selection or target predictions occur.

N858's D33/rightS8/K41/common-root/body-reset native UNSAT evidence and N859's
standalone agreement remain qualified. This experiment establishes no formal
exclusion, recovered mechanism, plaintext, key or language. Other D/S/header/
reset variants remain open. All actual data already exposed; no holdout.

```text
uv.exe run --no-project python -B experiments/naugam_forward_check/check.py
```
