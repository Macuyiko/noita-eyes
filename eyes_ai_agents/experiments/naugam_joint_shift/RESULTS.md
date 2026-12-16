# Joint unknown rotation/root encoding fails its29-card capability gate

N865: first planted29-card case returns UNKNOWN after120.628431native
seconds. No key, parameter, decoded inputs or predictions are returned.
Second control,83-card scaling gate and actual Eyes fitting remain UNRUN.
This is a solver-capability failure, not an exclusion of any cipher/parameter.

The new exact model shares one unknown S in0..p-1 across every panel,
D=(K-S)%p, p=2K+1, common arbitrary root, contiguous read0..K-1. This covers
the normalized maximum no-double family N864 rather than a fixed D/S.
There are no plaintext equalities, language, cribs, head hints or known root.

New formulation specializes ciphertext-driven card positions: rotate each
position q=pos+S, emitted card at h moves to y=h+K, another card moves to
w=h+S iff q=y, otherwise stays at q. Future-liveness drops positions never
observed again, preserving exact physical keys. Every tracked position is
anchored by the common root and deterministic updates, not freely chosen.
This differs from fixed-D/S N826 and the successful fixed-slot N856 encoding.

Correctness gates before search:

- All7813 variable modular-add cases at p3/5/7/29/83 pass.
- All36480 tiny root/S candidates agree exactly between literal physical
  decoding and complete projected native SAT enumeration. Feasible counts
  3/0/9, including valid zero rotation and an adjacent-double negative.
- Every feasible tiny complete assignment satisfies all clauses and complete
  physical states. Native16worker Painless SAT/UNSAT/SAT preflights pass.
- The full planted29-card key/S satisfies every913523clause and all262
  full physical deck states BEFORE unknown fitting. This certificate is not
  recovery. Keys/S/heads/schema/valuations never enter the native mount.

Source: immutable exposed848000 root/words, p29K14,S2,D12,261training and
87reserve cells, all29train labels14heads. Second predeclared source848001
was reencrypted atS5/D9 and stored but not searched after gate failure.
Diagnostic source reuse, not blind discovery. No reserve evaluation or model
selection occurs without a returned key. N857's older strict gate unchanged.

First model246395variables913523clauses. Pinned N825 Painless/Kissat4.0.2/
Horde16workers,Docker16CPU32GiB,120native180outerseconds. Workers launch3.74s;
all16 search,26461770conflicts4370704652propagations437538restarts126389900
decisions. CPU1875.506727s, peakRSS3668892KiB (~3.50GiB), clean nativeUNKNOWN,
noOOM/outer guard/retry/options sweep. Container terminal/inspected/removed.

Independent audit PASS: root/ALL-S enumeration through a separate LOCATION
oracle vs deck-array physical model, future-live sets reconstructed directly
from row suffixes, native tiny full models, every large known clause/state,
exact original source-root/words and reencrypted control rows, immutable
code/CNF/source hashes, mount/isolation/image/limits/logs/terminal counters.
It does not claim a passed recovery gate or83-card capability.

Practical next direction: enumerate the small normalized parameter set using
the already calibrated fixed-slot encoding. The failure here does not isolate
the effect of unknown S from the changed position/arithmetic representation;
N856's same29-card source success in seconds is not a general solver ranking.
No unchanged longer joint-encoding retry or automatic full83 attempt justified.

All1036 sole actual corpus symbols loaded/hash checked, not fitted/substituted.
Raw0-based/header-inclusive/half-open; synthetic261/87 split explicit.
No actual plaintext, key, language, historical mechanism or solution claim.
Exact input/key/code/CNF/image/binary/log hashes in result.json/audit.json.

Verify retained evidence without native retries:

```text
uv.exe run --no-project python -B experiments/naugam_joint_shift/check.py
```
