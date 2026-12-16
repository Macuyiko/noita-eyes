# N672: one persistent parallel CNF master

Same D33/S8/K41 arbitrary common reset83cards, raw0 external, three primary
trimmed input-word hypotheses, retained t=raw t+1. The final requirement is a
physical key, not satisfaction of a relaxed master. No language/key-order,
offset, alphabet or equality-policy change. All target data previously exposed.

Use CryptoMiniSat via pycryptosat5.18.0,16 threads,default solver options/no seed
override (source seed672000). One solver persists across all refinements,
retaining its learned work. Boolean one-hot positions with sequential AMO;
initial positions AllDifferent. Project original binary relations as N671,
protecting roots, learned-coupling variables AND all previously declared
integer variables. Add new domains/relations monotonically; old projections
are valid consequences of the unchanged original binary system. Never remove
clauses or restart/retune solver. Relation implication clauses in both directions.

Exact swap coupling uses a touch Boolean: selected head and before-card
position jointly force whether touch; touch fixes before=head+D and after=head+S;
not-touch fixes after=before+S. Before!=head. Same earliest16 failing whole
trie-edge selection,first candidate each call,no hints,max64 iterations.
600 nominal total wall seconds per recovery including all encoding/projection
and solves; pass remaining time to native solve. Save clause stream/hash-prefix
and assignment/cut traces/checkpoints. No competing heavy jobs. Native branch/
conflict/phase statistics unavailable through this Python API; report that.

Before substantial search:100 anchored tiny binary CSPs vs complete enumeration;
exhaustive exact-coupling truth tables including aliased variable identities;
12 existing5/7card fixtures enumerate30960 keys/preserve15 physical keys. Check
incremental SAT->SAT->UNSAT and a native short-timeout fixture. Independent
audit verifies encoder truth tables, source replay, original master assignments,
all learned cut admission/selection, CNF prefixes, key/gate and model hashes.

Fresh source672000 direct fixed random/greedy coloring, full exposed target
topology and copied-word classes, no optimizer/resampling/coverage repair.
Require83 eyes overall,>=82 training eyes,41 training heads. Train global
0,1,2,6,7,8 (667 retained); reserve3,4,5 (360). Freeze first training-physical
key satisfying input ties and training-only injective head-name alignment,
then require all360 physical reserve predictions. Only then actual fit with
identical budget/configuration/selection. Reserve is retrospective structural
conditioning, not a pristine holdout. Known source positions are diagnostic
assertions only; no source key/input enters constraints, hints or cut choice.

Falsifier for inference is no physical key/gate failure within budget. UNKNOWN,
iteration cap/timeouts are not exclusions. Source UNSAT signals an encoding
problem. Actual native UNSAT needs independent certification before exclusion.
Record exact hashes/coordinates, ledger and baseline verification. Preserve
N671's failed recovery; fresh sources prevent causal runtime comparisons.
