# N859: independently check the fixed-setting UNSAT certificate

N858 native Painless reports UNSAT on all1027 actual payload cells at
p83D33rightS8K41/common root/reset/header-external/no plaintext ties.
Its pinned Kissat build lacks proof support. This new run is CERTIFICATION
of that same exact CNF, not a different model, longer failed search, seed
sweep or parameter tuning. N858 control continues independently unchanged.

Copy the bundled Kissat4.0.2 source from the immutable N825 image into a new
derived image; configure default proof support, build with8jobs. Compile
independent bundled drat-trim.c (2017) with gcc. Record image, binaries and
source hashes. No network/source download or change to existing image.

Validate proof toolchain on exact tiny contradictory CNF, genuine SAT CNF,
and deliberately invalid proof; checker must accept genuine UNSAT proof and
reject invalid proof. No dummy proof accepted for SAT. Freeze input and
tool hashes before substantial run. One standalone Kissat --unsat --seed=0
--time=600 call with binary DRAT output; no retries/options sweep. Standalone
proof writer inherently single-threaded; native Painless comparison remains
16workers. Docker1CPU/16GiB660s external guard,8GiB proof-size cap.

If UNSAT with proof, run separate drat-trim on exact CNF/proof, one call,
600s checker native limit/660s external guard,1CPU/24GiB. Accept only
checker exit0 AND explicit VERIFIED. UNKNOWN/missing proof/checker timeout
remain unresolved certification. Keep container terminal inspections/logs.
No change to N858 outcome if this fails. A checked proof excludes only this
fixed setting and its model assumptions, not all D/S, header interpretations,
resets, alphabet representations or Noita mechanisms. CNF semantic validation
still rests on the independent small-root/full positive-source physical checks.

No predictive evaluation: exact previously inspected full corpus CNF already
native UNSAT, no held-out data. No p-value or fit-quality comparison claimed.
Hash actual CNF against N858 schema/source; keep both1027 input identities
and full1036 source-corpus hash. Append scoped result and verify baseline.
