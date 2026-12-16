# Oriented reading oracle makes compatible-order recovery easy, not unique

The unchanged previous-output omission model restores a shared83-card order C,
deletes the previous output, and reads rank through F. N156/N291 failed to learn
C and F jointly. This diagnostic separates one part of that task. It supplies
both oriented readings of every card AND688 plaintext prefix characters from
four already exposed N291 synthetic datasets. These are strong oracle inputs,
not recovered information. No actual Eyes plaintext/readings or order is fitted.

For each card c, U[c]=F[q(c)] and L[c]=F[q(c)-1]. A lower reading means the
previous output precedes c in C; an upper reading means the reverse. Equal
readings impose no comparison. Neighboring cards a,b in C also require
U[a]=L[b]. The first card's lower reading is unconstrained. First ordinary
outputs must decode with U. Consequently the problem is an exact topological
ordering search with a color constraint on neighboring cards. Setting
F[i]=U[C[i]] proves sufficiency as well as necessity for the supplied prefixes.

Ascending-label DFS receives only those prefixes and oracle arrays, never true
C/F. Its first solution is frozen before reserve decoding. Four original cases
and four deterministic global renamings use identical1million-node/30s budgets.

| Plant | Correct reserve /348 | Renamed correct /348 |
|---|---:|---:|
| English0 |346|347|
| English1 |347|348|
| Finnish0 |340|341|
| Finnish1 |344|346|

Every primary search finishes in119–279 visited nodes. All688 training characters
replay exactly. **None recovers the true order.** After freezing/evaluation, a
second diagnostic search uses suffix truth to seek any training-compatible
order with a reserve error. All eight return such witnesses, including the
case whose primary order happens to decode348/348. Therefore the supplied
information does not logically force all reserve characters. The diagnostic
does not replace or improve the frozen primary result.

This makes the staged approach concrete: compatible-order reconstruction is
cheap in these oracle-assisted cases, while learning oriented readings and
plaintext remains untested and ambiguity remains. It does NOT demonstrate
blind key recovery, a language attack, superiority to N291 under equal inputs,
or the omission model's truth for Noita. Renamings are invariance checks, not
independent plaintext replications. No actual/control language fits follow.

Before large cases,300 exhaustive tiny candidate orders compare the exact
conditions with literal deletion, including constant-map nonidentification and
unsupported-plaintext negatives. A planned distinction was initially missed:
those negatives corrupt plaintext, not the oracle reading arrays. Six explicit
corrupted-reading negatives were added and passed AFTER the eight large cases
in postcheck_controls.py, without changing the producer, model, selection or
results and without rerunning large cases. This timing is retained explicitly.

An independent checker imports no fitter, computes ranks directly rather than
deleting lists, checks all16 returned orders, oracle construction, all original
comparisons, adjacency constraints, all output characters, frozen reserve
counts, wrong-reserve witnesses, renamings, input/key/producer/plan/prior hashes,
and independently repeats the300 tiny equivalence cases. All pass. These SAT
witnesses need no trusted UNSAT/optimality claim; all large queries returnedSAT.

All nine full1036 shapes are used; prefix688/reserve348. First cells are ordinary
in this model. Coordinates remain zero-based/header-inclusive/half-open. The
sole full analysis corpus is loaded/hashchecked unchanged, not replaced by these
explicit synthetic calibration datasets. All target and reused plant data were
already exposed. No unseen historical prediction or significance claim.

Result SHA-256: `31e16b1f638074f9d9792a199c59d8432cd2fd5f86f6c4c74f48e1a0e0789e19`.
Verification: `uv run --no-project python -B experiments/omission_reading_oracle/check.py`.
No mechanism, actual key, plaintext, language or solution is established.
