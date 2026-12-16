# N684: construct the shared chart with the stutter already exact

Frozen before fitting,2026-11-12. Same conditional13-card unordered-pair
readout78+5aux/four corrected trimmed read-head/equal-input word hypotheses.
No mechanism, plaintext, language or eye-to-pair chart is established.
All1036 symbols from data/corpus.json, all previously inspected; zero-based,
header-inclusive, half-open raw coordinates and offsets1..L-1 in the same
four windows as N682/N683. Reversibility required. No untouched holdout.

New identifying inference from N683: satisfy the ENTIRE observed stutter
exactly in every candidate. Enumerate all101 integer partitions of13, choose
one canonical card permutation per type, and its induced action q on78 pairs.
Observed stutter has ten self-loops, one three-label open path and one
two-label path. Every moving label lies in the >5-label component, hence is
a pair under all invariant auxiliary choices. Aux stutter observations are
self-loops only: identity completes them without restricting the visible
relative-map model. No complete cipher word/history relations are asserted.

For each invariant five-auxiliary set, r=8..10 observed fixed labels are pairs.
Admissible types have >=r fixed pair slots and disjoint consecutive q-segments
of lengths3 and2. Place fixed pair labels injectively in fixed slots; place
the two paths in those segments; fill all other pair slots bijectively with
unconstrained labels. Every valid full chart/stutter is represented up to a
single global card renaming, since every card permutation is conjugate to
a canonical cycle type. Selecting any three absent cards or a three-cycle
is NOT assumed. Enumerating marginal types is only preprocessing; the new
test seeks one SHARED chart for the other three maps too.

Fresh restart: uniform invariant aux set, uniform admissible cycle type,
uniform disjoint path frame, uniform fixed-slot injection/free-slot fill.
Not uniform sampling over full charts; no statistical inference. Exact
maximum-weight matching from N682 eliminates the other three permutations.
Zero total error gives all four observed maps on one complete pair chart,
but compatibility only, not an input alphabet/update recipe/key/plaintext.
Nonzero heuristic error is UNKNOWN, not exclusion or near-plaintext evidence.

Frozen search:16 native nogil threads,600 seconds checked between batches;
25000 proposals per batch, temperatures.5/1/2/4 geometrically to.05, every
fourth batch fresh and others reuse each worker's best chart/type. Explicit
uint64 states68400001..68400016 and independent Python restart seeds68410001
..68410016.70% matching-guided swap,20% random swap,5% three-path relocation,
5% two-path relocation. A guided swap must preserve stutter or fall back to
random valid swap (up to16 attempts); path moves relocate the whole component,
placing displaced unconstrained labels in freed slots. Invalid attempts
fall back to a random valid swap or no-op. All proposed charts are checked
for exact stutter. Rebuild weights after each valid proposal. JIT excluded;
allow bounded cleanup of one finite batch per worker. No CP-SAT/presolve.

Controls before fitting: four-card completeness oracle, enumerate all720
charts and24 possible card permutations for partial stutter paths3+2, with
zero or one fixed label. Compare canonical chart classes with the complete
constructor enumeration. The one-fixed case should have no chart. For every
eligible13-card type at r8/9/10 construct a chart and test all four move modes,
save transitions for independent full edge replay/bijection checks. Compare
incremental-free native objective to independent exact assignment. Verify
known source normalizes into this parametrization and has zero error.

Fresh source684000 uses frozen N682 generator with actual primary domain
sizes26/29/27 and a three-cycle stutter only as a calibration recipe. No graph
repair/resampling/truth hint. Record component and aux counts. Require a
complete zero-error source chart before actual fit with same600-second
configuration. Supplied-chart normalization and move checks are diagnostics,
not blind recovery. Independent audit regenerates source, checks constructors,
tiny completeness, all saved moves, full returned charts/actions/scores,
worker configs/gate and hashes. Old N682 failure remains unchanged.

Save corpus/code/helper/source/chart/parameter/result hashes; update ledger
and run baseline verifier. No unchanged N682 annealing retry: canonical
stutter types and constraint-preserving component moves change the search
space representation and exclude its demonstrated invalid-chart basins.

Pre-fit setup correction: before any timed recovery, a validation assertion
caught that15 of the fresh source's172 auxiliary choices leave r=7 fixed
pair labels. The actual r8..10 bound is not a control-graph invariant.
Keep source684000 unchanged, derive r for every auxiliary choice, and include
all eligible cycle types for each observed r. Extend move controls to r7 too.
The failed setup started no timed search and produced no fit/UNKNOWN status.
