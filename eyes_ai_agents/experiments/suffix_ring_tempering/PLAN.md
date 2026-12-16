# N936 incremental order search on the inside-window ring

Use all 93 N933 ties and exact N927 ring arithmetic. Energy is
the sum of squared shortest residues modulo83 of differences
between the two jumps. Their actual values range from 0 to 81,
so zero energy is exactly all ties satisfied. A candidate move
changes only the terms touching moved labels. Use 80 percent
uniform position swaps and 20 percent length-2-through-8 cyclic
block rotations by one slot in either direction. Update terms
incrementally with full consistency checks.

Run 16 process workers and 16 replicas with temperatures
0.5*512^(i/15), alternating neighboring exchanges after each
8192 proposals per replica. Fixed 256-round and 120-second
between-round caps per dataset. Independent seeds derived
from 936000/936100/936200 for starts, native proposals and
exchanges, reinitialized for each case. Stop a case at a
completed round containing zero. Keep all results. Both full
known N927 sources and the full actual dataset always run.
Controls receive no true ranks as hints. Compare recovered
zero-energy rings to keys up to rotation/reflection.

Preflight: compare native energies to literal reduced-ring
jumps on 300 full random rings per dataset and the true
controls. Audit all recorded native endpoints, exact exchanges,
budgets and full saved-best replays. Save exact datasets,
input order, code, native/compiler, logs and key hashes.
Positive energy or time cap cannot establish infeasibility.
Zero means compatibility of this conditional ring policy.
All data exposed, raw zero-based/header-inclusive/half-open.
