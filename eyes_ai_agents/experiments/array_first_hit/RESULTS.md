# N140: exact exclusion of the explicit N139 rotating hold-array model

The unchanged N139 LOCAL model is impossible for the actual prefix, for ANY
shared initial83symbol permutation. This is a new exact necessary-condition
proof, not a reinterpretation of N139's capped UNKNOWN search. No key fitting
or plaintext identity/crib was used. The public Holdswap Array proposal remains
incompletely specified and is NOT excluded as a whole by this result.

Minimal certificate, zero-based/header-inclusive:

* W3[0]=34. Under the ordinary-first-cell/common-reset model, initial34 must
  occupy one of the26output positions0..25 in the57active array.
* W2[26]=34 and34does NOT occur in W2[0:26). Before its first output it cannot
  have been swapped into any hold: only an emitted active symbol is swapped.
  It therefore moves ONLY with the fixed left rotation, reaching position
  (r-26)mod57 at step26. For every r in0..25 this lies in31..56, wholly outside
  the output positions0..25. Thus the recorded output cannot occur.

Both cells and the first-occurrence condition are directly checked in the full
sole corpus. No assumption of equal plaintext between panels is involved.
The common reset and ordinary first symbols are MODEL hypotheses used by the
proof; their historical truth is not established or inferred from this failure.

Exact excluded scope:57active slots plus26stationary per-code hold slots,
all83symbols distinct; code p0..25 emits A[p], swaps with H[p], then all57active
slots rotate left1; arbitrary shared initial state reset for all panels;
ordinary first cells. Not different windows/steps/resets, headers with special
semantics, extra movements, homophonic access rules or general Array mechanisms.
Partition, fixed window and update were added locally in N139, not recovered
from the original source. No post-evaluation alteration of that model occurred.

General tested condition: initial active position r of a label first seen at
t must satisfy(r-t)modL<K. If the label starts in hold L+p, some release time
j<t must yield(p-t+j)modL<K. Intersect across panels, enforce distinct initial
slots by bipartite matching. These are necessary conditions only. A surviving
matching is not a full key or compatibility witness for the dynamic cipher.
The actual data give seven empty domains (raw34,36,50,63,76,77,80); the stored
Hall certificate is U={34},N(U)=empty. It already refutes every initial order.
All16global raw-renaming equivalents are also excluded, as expected. They are
exact transports of the same problem, not statistical negatives, independent
replications or evidence favoring any alternative mechanism.

Validation before target evaluation:19296physical words at degrees4/5,K1/2,
all initial permutations, all code words lengths0..6;95472output cells and
73104first-hit slot checks.32tiny two-panel cases enumerate3840initial keys;
no feasible physical key is removed.32fresh full-size known-key sources,
33152cells, retain EVERY true initial q coordinate and a complete necessary
matching. No source conditioning/retry or blind key recovery was used.

Independent check.py imports no producer. A one-token physical automaton
enumerates all code choices while forbidding emission before the tested first
hit. Its reachable initial slots are contained in the algebraic bound; for
K>=2 they agree exactly on all tested times. It independently replays all
small physical traces/first hits, all32tiny exact-key oracles, every full source,
all17actual/equivalent screens, and each complete matching/Hall certificate.
It separately verifies the two-coordinate contradiction and rejects3damaged
domain/Hall/coordinate certificates. No native solver or timeout was involved.
Audit PASS_FIRST_HIT_AUTOMATON_AND_MINIMAL_MODEL_EXCLUSION.

Exact corpus/protocol/producer/report/checker/source/key hashes and complete
domains/first-occurrence lists are in report.json,audit.json,sources.json.gz.
Runtime producer0.5415346seconds; independent audit completed normally. Commands:
uv run --no-project python -X utf8 -B experiments/array_first_hit/run.py and
check.py. No foreign/old-workspace framework or external fetch.

Full data/corpus.json1036cells retained, hash
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Constraints use688prefix[0:floor(2*n/3));348suffix unused. All coordinates
zero-based, header-inclusive, half-open. Actual data already exposed,
retrospective exact deduction. No inferred language, historical key/mechanism,
meaningful plaintext or solution. Goal remains active and unsolved.

Do not invest more search time in unchanged N139: its entire initial-key space
is now refuted, independently of the old node cap. Any other construction needs
independent motivation and a separately frozen model; changing the window,
rotation or first-cell policy after this proof cannot rescue the evaluated model.
