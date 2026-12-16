# Full83-card Painless returns a near-planted compatible key

N857: SAT after479.139767 native seconds (479.858463 overall). The first
returned root differs from the source by one transposition: slots9/13,
cards66/42. Both roots reproduce all817 training ciphertext cells, but
their decoded inputs differ at7 cells. The frozen returned root predicts
204/210 reserved ciphertext cells when supplied the source inputs.
No alternative-model selection, refit or reserve-driven adjustment occurred.

This demonstrates full83-card compatible-key search on this exposed synthetic
instance. It fails the frozen exact-root/head/all210-reserve gate. Source1
and actual Eyes fitting remain UNRUN. These two valid roots also prove that
these training observations with unknown inputs do not identify a unique
root under the fixed model. A different returned root is therefore not,
by itself, evidence of solver inaccuracy or encoding failure.

Model:83 cards, D33/rightS8/K41, same arbitrary common root reset per panel,
emit selected card, swap with position(head+D)%83, rotate rightS. No
plaintext-equality ties, language assumptions, hints or known-key access.
The first raw cell being external is a hypothesis. Immutable N850 source
850000: full1027 payload on actual prefix topology;817 training/210 reserve,
708 unique training edges/709 stored decks; all83 labels and41 heads.
Both source data and key were previously exposed: diagnostic reuse, not a
blind historical prediction. The full1036-cell analysis corpus was loaded
and hash checked, not fitted or replaced by the synthetic benchmark.

Exact N856 encoder/oracle bytes retained.488142 variables/2336870 clauses.
Complete pre/post emitted-card position channels remain consequences of
the swap/rotation model. Before unknown fitting, the planted assignment
satisfied every clause and its709 complete deck states checked physically.
Three native tiny controls pass SAT/UNSAT/SAT. Known assignments, schemas
and keys stay outside the native container's read-only CNF-only mount.

Pinned N825 Painless/Kissat4.0.2,16CPU/32GiB, HordeSat sharing,600s native
limit/660s container guard. All16 workers launch at10.56s; sharer10.57s.
All16 report search:35562696 conflicts,21916724430 propagations,
775529 restarts,172763335 decisions. CPU7509.621494s, native peak RSS
9430692KiB (~8.99GiB). Native SAT, no timeout/outer stop/OOM/restart.
Container inspected terminal and removed. No solver-option or seed sweep.

Independent audit PASS:5280 tiny root permutations, exact reused29-card
base/channel-clause comparison and encoder identity, all2336870 known AND
returned clauses, all709 known AND returned physical deck states, exact
source bytes/splits, immutable image/binary, read-only mount, limits,
terminal state and reserve replay. Full key/input differences and six
reserve errors are in differences.json. The seven training-head differences
are not proposed historical plaintext differences.

Interpretation: an encoding improvement made an83-card compatible-key search
practical on one synthetic source; exact recovery and complete prediction
were not achieved. No Noita compatibility, key, plaintext, language or
cipher exclusion is established. The failed strict gate is not rewritten
as a pass. Testing actual Eyes needs a separately justified, frozen policy
that acknowledges key nonuniqueness rather than silently relaxing this one.

Coordinates raw0-based/header-inclusive/half-open; diagnostic body positions
explicitly label the conversion raw=body+1. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Detailed CNF/key/input/code/log/image hashes: result.json and audit.json.

Reproduce verification (does not restart native search):

```text
uv.exe run --no-project python -B experiments/naugam_slot_channels83/diagnose.py
uv.exe run --no-project python -B experiments/naugam_slot_channels83/check.py
```
