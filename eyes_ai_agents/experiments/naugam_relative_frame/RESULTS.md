# Exact label-frame dynamics and conservative current-input protection

N916 establishes an exact model-conditional update law and a sound sufficient
condition for equal current input positions AFTER earlier differences. It does
not recover an Eyes key or plaintext, identify Naugam as the cipher, or show
faster solver recovery. Actual Eyes fitting was UNRUN. N828's existing proof
that identical ciphertext cannot merge distinct decks is reused, not claimed
as new. N901/902 remain valid; N903's reference-legality counterexample passes.

For the emit/swap(h,h+D)/RIGHT S mechanism, write A=phi(B), applying a permutation
phi to the card LABELS of a virtual reference B. Both now consume ciphertext c.
Let x=phi^-1(c), qx=B[position_B(x)+D], qc=B[position_B(c)+D], positions modulo n.
Then, with rightmost map applied first,

    phi_next = phi o tau(x,qx) o tau(c,qc).

Proof: the actual deck reads B's label x and swaps x/qx in B's frame, then
renames with phi. The reference instead swaps c/qc. Both rotate identically,
and card renaming commutes with rotation. Substitution gives the stated law.
The current input positions are equal exactly when phi fixes c; in that case
the two transpositions cancel and phi stays unchanged. The fixed/nonfixed
status of c is unchanged across its own step. Support can gain at most qx/qc,
and frame parity is preserved. None of this assumes equal plaintext words.

After a nonce, take B=R(root), omitting the nonce swap. Initially phi swaps the
header label H with its passive partner P. At the first affected output, four
distinct H/P/qx/qc produce a four-cycle; overlap gives a transposition. The
24,000 immediate-after-nonce cases are ALL degenerate: H/P are still D apart.
Intervening unaffected outputs can move their positions and allow four-cycles.
The independent audit explicitly checks 7,544 generic four-cycle and38,112
degenerate transposition branches in the already-frozen finite cases. Full
known sources also exercise both first-hit branches. This is not a claim that
the immediate-nonce test alone covered generic four-cycles.

A simpler symbolic corollary maintains a monotone envelope E containing all
possibly displaced labels. Start E={H,P}. Before output c:

    if c not in E: actual_head == reference_head
    else: E = E union {qx,qc}

The q values are read BEFORE the step. Support inclusion follows inductively
from the exact law. E can overestimate displacement, never justify a false
equality. This restores protection for a CURRENT LABEL after an earlier hit,
instead of permanently abandoning all equality information. If at least one
real panel on the SAME reference ciphertext path is protected, the reference
head is legal. If none is protected, no reference head cap follows. H/P/qx/qc
depend on unknown states: this is a conditional constraint for a solver, not
a ciphertext-only method for reading plaintext without its key.

The envelope corollary was separately declared in SUPPORT_PLAN.md AFTER the
initial formula evaluation, before its own replay. No source, parameter or
selection budget changed. All data were exposed; no blind efficacy inference.
It was tested on every frozen source/boundary cell, not selected windows.

| Known source | Post-hit equal heads | Envelope guarantees | First-five extra ties | Virtual illegal heads | Maximum envelope |
|---|---:|---:|---:|---:|---:|
| 899000 | 575 | 565 | 3 | 24 | 8 |
| 913uniform | 502 | 492 | 0 | 17 | 8 |
| 913biased | 491 | 480 | 0 | 25 | 8 |

Each83-card source has all1036cells, 1027body updates. Counts are known-key
comparisons of actual panels with their VIRTUAL references; beyond a literal
common-prefix group the reference paths differ between panels. These are not
observed equalities between unknown Eyes plaintexts, independent replications,
or565new target equations. The first-five horizon is N902's existing horizon.
There, source899000's W4 first differs at raw2 and is protected again at raw3/4/5,
yielding3conditional head ties beyond the old stop-after-first-hit condition.
This preexposed expected example is not an unseen prediction. The913sources
were generated with safe prefixes, so provide no first-five extra ties.

The monotone envelope misses only10/10/11 of the exact post-hit head equalities
on these particular full sources. Its maximum size8 is an empirical control
fact, NOT a universal bound or permitted hard cap on target states. Falsely
freezing the initial pair forever creates11/12/16wrong equality assertions on
the same sources (four more on the7-card boundary). Updating the envelope is
necessary; this negative check is not criticism of N899's conservative old rule.

The N9037-card two-panel common-body witness still ends with reference head4
outside K3 while both actual heads are legal; neither envelope protects its last
symbol. Thus this corollary avoids the disproved unconditional legality claim.
The83-card illegal-reference counts in the table compare individual paths;
they do NOT establish an83-card multi-nonce common-body counterexample.

Producer passed259428finite algebra cases in1.164s under its60s guard, including
all n3/n4 pair states/all D/S/c, n5 identity-reference/all parameters plus all
pair states atD2S1, all5-card nonce first hits, and110592tracked multistep updates.
Independent checker uses stationary positions and clock-based movement,
domain-entry transpositions rather than the producer's scalar composition,
cycle parity rather than inversion parity, and complete matching SHA256 receipts.
All3108physical source cells/3081body frame updates and26boundary updates replay.
It independently reconstructs the support envelopes and all reported counts.
No solver, fitting, seed sweep, source resampling or recovery gate was run.

Exact source-file/key/input/CT hashes and canonical serialization are in
audit.json.input_bindings; code/corpus/trace hashes in result.json/audit.json.
Full sole actual data/corpus.json was loaded/hashchecked only, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Allactualpreexposed, coordinates zero-based/header-inclusive/half-open.
The theorem proof supplies generality; finite validation is not statistical
evidence that Noita uses this model or that a new encoding will solve it.

Before another expensive run, implement and audit the symbolic support guards,
then measure a declared propagation payoff versus the unchanged first-hit
encoding. The5cell controlled example adds only3head ties; do not assume that
alone warrants another unchanged ten-minute search. Reference paths longer than
N902's protected horizon must remain virtual or have proved protection guards.

Commands: uv.exe run --no-project python -B followed by
experiments/naugam_relative_frame/run.py, support.py, check.py, report.py.
Use a new copy for reproduction; terminal artifacts are protected from reruns.
