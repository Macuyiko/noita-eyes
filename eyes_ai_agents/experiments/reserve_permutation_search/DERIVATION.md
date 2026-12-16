# N50 joint top/dummy construction and recovery boundary

This explains the frozen model/search protocol; it changes no solver, deadline,
phase preference, key distribution or gate. It is not a solution claim.

## Why a fixed inactive dummy represents the unknown output card

N49's conditional model removes initial top H from its reserve token labels.
To search every H in ONE formula, use all n raw labels and one-hot Z[h].
When Z[h] is true, force F(h)=h and C[0,h]=false. The common recurrence then
forces C[t,h]=false at all times. The dummy forms its own inactive fixed cycle,
so removing it leaves an arbitrary permutation on the other n-1token labels.
No actual reserve slot is deleted or constrained by this dummy; the n-1remaining
labels still represent every reserve position and every cycle partition.

Every physically valid conditional N49 key embeds by fixing its omitted H,
making H inactive and setting Z[H]. Conversely every satisfying joint key has
one chosen H with that inactive fixed dummy and hence strips to an N49 key.
Its canonical physical deck/base/selectors replay the constrained raw cells.
Other inactive fixed reserve tokens are legal; Z need not identify the only
inactive fixed token. Their existence cannot introduce a false physical key.

For each proposed h the ciphertext yields a DIFFERENT ownership stream. Units
from that stream are guarded by Z[h]. Using a single unconditional stream or
mixing old n-1indices with raw-label indices would be a different, invalid
encoding. The code keeps all conditional observations and ordinary clocks,
including source first cells. A forbidden first selector gives not Z[h].

## Position gauge and exact recovery metric

Unknown physical initial reserve ordering q is absorbed into F=q^-1Rq and
A=q^-1S. Thus exact H/F/A recovery compares an identifiable normalized mechanism,
not a numerical physical card arrangement chosen by the author. The original
ordering alone is unidentifiable under arbitrary reserve-position conjugacy.

A SAT witness still need not be the planted key. Some raw prefixes can leave
alternate F/A or H choices, and even full raw coverage does not mathematically
guarantee uniqueness. The original full-size gate requires the actual returned
key to equal planted normalized H/F/A on ALL eight new cases. It cannot be
rescued by selecting another model, reading suffixes or supplying the true H.

N49's random bases sometimes had wholly inactive cycles, whose internal order
cannot be recovered from emitted cards. N50's separately frozen plants put an
active position in every orbit and require prefix coverage83, without rejecting/
resampling inconvenient seeds. These are calibration conditions, not extra
constraints in the target formula or a ban on inactive cycles in Noita.

## What the deadline policy guarantees

The worker receives only raw prefixes, n and cap, loads the fixed formula and
uses the pinned default Minisat22 once. The parent invokes communicate with the
declared timeout and, on expiration, kills and reaps the process. No interrupted
native state or partial stdout model becomes a selected candidate. No retry,
checkpoint continuation, native conflict-cap claim or hidden extra restart.

Observed elapsed time can exceed the requested timeout because process startup,
OS scheduling and termination are not hard realtime. All measured overshoot
and return codes are retained. The auditable claim is the PROCESS POLICY and
actual termination, not an exact conflict count or a hard CPU-second ceiling.
After killing the worker its native statistics are unavailable, not zero.

Runtime fixtures separately test no-launch0, Python CPU-spin termination,
termination while a real native PHP solve is active, and clean native shutdown
with truth-table checked Boolean results. The process journal binds job hash,
native enter/exit and CNF/source metadata. Independent audit checks actual
events/exit codes/artifacts rather than merely the requested settings.

## No unsupported exclusion or plaintext inference

This experiment disables native proof logging. Therefore even an UNSAT flag
is UNSAT_UNVERIFIED and excludes no cipher. A timeout is UNKNOWN. Known-positive
UNSAT, wrong keys, missing coverage or runtime failure stop admission to target
fits, without changing the historical model or blocking other research.

If admitted, a target SAT model is independently checked against every Boolean
clause and reconstructed physical prefix. Only then is its one key frozen for
suffix membership evaluation. Selector IDs are not letters, a wide support is
not meaningful text, and a compatible full replay is not historical authorship.
The full nine-panel meaning and independently distinguishing solution evidence
remain required by the unchanged active goal.
