# N915: implicit hitting-set repair of estimated root bindings

N913 frequency search and N914 strict physical repair both failed, unchanged.
New inference: exact physical SAT with 83 optional guards, one per estimated
root-slot card identity. Guard g[q] implies all root bits equal the frozen
N913 estimate. Guards are preferences, NEVER hard learned facts. A master
chooses minimum-cardinality released guards subject to all native UNSAT cores
seen so far. Solve full physical CNF under all unreleased positive guards.
UNSAT core => at least one guard in that core must be released; add hitting
constraint and repeat. SAT => check every clause and full physical trajectory.
UNKNOWN => stop that case, not exclusion. No oracle pin removal or warmstart.
An optimum master plus terminal SAT establishes minimum changed root slots
ONLY conditional on native core correctness; no independently checked UNSAT
proof is supplied. Do not call an intermediate master bound a certified bound.

Same83D33RIGHTS8K41/publicfirst83/commonroot/full1036/noPTties/crib/language.
Use byte-copied small N899 bare_core.py / bare_oracle.py, no causal extension,
same exact mux physics. New ONLY root guards/repair objective/master. Both
exposed N913 sources and selected roots ALWAYS run, uniform then biased.
Fullsource truth is used for preflight and final metrics, NEVER worker inputs.
Worker loads only CT/schema/CNF/predicted key. No actual Eyes fit in N915,
even if sources succeed. All case input/candidates previously exposed; this
is retrospective hybrid diagnosis. A future actual admission requires fresh
matching end-to-end recovery controls, not this pair alone.

Pinned pycryptosat5.18.0, ortools9.15.6755. Native SAT 16threads, master16workers
seed915, log_search_progress saved for EVERY master call (branches/conflicts,
status/walltime/response). Cases sequential in separate processes. Eachcase
600 seconds includes all master and SAT calls, excluding build/load; max4096
iterations. Master cap min(5,remaining) seconds, SAT cap remaining. Master
OPTIMAL/FEASIBLE permits continuation; UNKNOWN stops. No all-root distance cap,
frequency objective, changed model, seed retry, core minimization or resampling.
Outer native-worker900second guard includes load/runtime/cleanup. A live
worker must be polled before any restart; terminal outcomes never rerun.

Preflight: eight n5 full-physical examples exhaust all120 roots, compare SAT
projection with literal legality and minimum repair distance. Check every
returned core against ALL tiny valid roots; no lost feasible key. Fullsource
truth generated for all variables/guardbits, every CNF clause and every stored
board independently checked BEFORE any full native run. Known truth not a
recovery witness. Falsifiers: lost truth, core counterexample, incorrect guard
semantics, impossible returned model or no exact key+all-input recovery.
Alternate physical SAT key is compatibility only, reported separately.

Audit hashes/CNF guarded prefix, every assumption/core/master selection,
selected model/CNF/literal physical replay, source keys/inputs. Full cores
are native claims, not independently checked certificates; tiny exhaustive
correctness and source truth retention do not prove every full native core.
Report actual search progress and whether time ran in master or native SAT;
no CP-SAT presolve-only timeout passed off as completed search.

Soleactual data/corpus.json full1036 loaded/hashchecked ONLY. Coordinates
raw0based/header-inclusive/half-open; allactualpreexposed/no unseen prediction.
Record exact native/code/source/estimated key/words/CNF/result hashes. Append
concise ledger entry and run python -B verify.py. Goal remains unsolved Eyes.
