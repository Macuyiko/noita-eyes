# N200: exact partial-permutation closure validated; pruning appears late

This establishes a sound small-support rejection rule inside the N188 model,
not a recovered Noita construction, key, plaintext or language. No actual Eyes
partial permutation was fitted or scored. No full unknown-key search was run.

## Conditional geometry

For an assigned path v0->...->v_(L-1), membership has the form
M[t,v_i]=a_(t+i). Observed positives force a finite set D of indices t+i.
The least forced membership closure consists exactly of the cells whose
indices are in D. Its forced count at time t is popcount(D intersect [t,t+L)).
For a closed cycle reduce indices modulo L; the forced count is constant,
popcount(D modulo L). Components add. If any row forces more than30 labels
active, no completing permutation/support<=30 can satisfy that partial choice.
Passing the test is only a necessary condition, not a completion witness.

The argument follows by traversing assigned-edge equalities
M[t+1,x]=M[t,G(x)]. Open components give diagonals; a closed component wraps
those diagonals modulo its length. Adding edges only joins equality components
and cannot remove forced positives. Thus a rejected partial injection cannot
be rescued by its remaining unknown edges within the specified model.

## Fresh supplied-edge profiles

Four fresh arbitrary-reserve source puzzles are generated at original panel
lengths, with30 selectors and IIDuniform choices. For each, reveal its TRUE82
edges in one frozen random order, then test every remaining tail->head option
at depths0,8,...,80,82. Both u and revealed edges are supplied oracle information.
This is not blind key recovery. The nested profiles are dependent.

| Source | First sampled depth with any rejection | Rejected at64 edges | Rejected at72 edges |
|---|---:|---:|---:|
| 200001 | 56 | 63/324 | 89/100 |
| 200002 | 56 | 65/324 | 90/100 |
| 200003 | 48 | 130/324 | 71/100 |
| 200004 | 56 | 67/324 | 86/100 |

No candidate was rejected at sampled depths0..40 on any original source;
three also reject none at48. Every remaining true edge survives at every depth.
At all82 assigned edges, every row forces exactly30 active tokens, matching
the exact required support of the supplied key. Related global relabelings
transport every candidate endpoint/count and profile exactly; they are not
independent sources. All12 datasets finish without safety interruption.

Split-token shuffled controls receive the SAME supplied source edge order/key.
Their first sampled rejection depths are48,48,40,40; by48 their partial source
keys already force31 active tokens and every extension is rejected. Full source
G requires81,81,80,81 active tokens on those controls. These statements reject
only the supplied partial/full key on those shuffled observations, not all
permutations or the general model. Controls preserve true-head per-panel split
counts/IVs, not motifs/all-head counts; no Noita statistical claim follows.

These results caution against launching plain edge DFS on the strength of
positive closure alone: it supplies little early filtering along the tested
true-edge orders. They do not prove all edge orders/branching policies/searches
are ineffective; wrong partial choices may behave differently.

## Independent checks

55,800 exhaustive tiny partial-injection/positive-mask cases at reserve sizes1..4,
two time rows, compare the formula's EVERY forced cell against an independent
finite equality-graph traversal.101,512 completion checks verify monotonicity
against every completing full permutation. These supplement the general proof.

The independent full-scale checker uses incremental Boolean time-bit propagation
along assigned edges and inverse edges, not the producer's component/diagonal
merge formula. It reconstructs4108 physical source body cells, all source RNG,
ownership normalization/global views/control shuffles,144 complete depth states,
and EVERY317328 candidate closure/row maximum. All true edges survive, and every
full supplied G agrees with its directly computed exact support. A dedicated
wrong-edge-direction graph fixture gives a different closure. Producer and
checker exit0; audit.json binds exact report/checker bytes. Source/key/input/
code hashes are retained in inputs/report. No native solver or foreign program
execution is involved; only the small hash-bound N198 mechanics helpers are
used by the producer, with no fitter imports in the independent checker.

The sole actual corpus remains the full1036-cell data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
It supplies lengths only; no actual conditional token score is evaluated.
Profiles use original full[0:floor(2*n/3)) cuts:9IV+679body,348suffix excluded.
Cipher positions remain zero-based/header-inclusive/half-open, t=fullpos-1.
Actual values were previously exposed. No key/letter/meaning or cipher-family
exclusion is claimed. Puzzle remains unsolved.

A stronger next constraint is N188's exact equal membership count at every
time, rather than only a cap on forced positives. On a partial path each optional
diagonal affects a contiguous interval of time rows. This suggests checking
whether optional intervals can fill every row to a COMMON count<=30 via a
lower-bounded interval-flow formulation. That is a proposed next deduction,
not an implemented/verified result of this experiment.

Commands: uv run --no-project python -X utf8 -B followed by
experiments/iv_path_geometry/run.py and check.py.
