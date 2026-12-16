# N671: whole-swap refinement advances prefixes but fails recovery

UNKNOWN after735.615 seconds against600 nominal total seconds, four masters,
three returned candidates, zero physical keys. Source gate fails; actual Eyes
native search was not admitted. No cipher exclusion, recovered input or language.

Same83card D33/S8/K41 common arbitrary reset, raw0 external, retained t=raw t+1,
three primary trimmed input-word hypotheses with untied entries. Full1036 raw
corpus loaded. Source conditioned on all exposed prefix topology and copied-word
classes, including reserve; retrospective control, not untouched holdout.
Train global0,1,2,6,7,8:667 retained cells. Reserve3,4,5:360. Fresh seed671000,
direct fixed random/greedy coloring, no optimizer/resampling/hints/coverage repair.
All83 eyes overall and in training, all41 training heads.

The master retains initial positions as AllDifferent, eliminates unneeded
degree<=2 variables from the binary position quotient, and adds complete exact
nonselected-card transitions at the earliest16 unlearned failing trie edges.
Every refinement uses the same selected head/partner and enforces before!=head.
First physically valid training key satisfying the three input ties would be
frozen, aligned on training only, then required to predict every reserve head.
No returned candidate passed physical replay, so no alignment/prediction exists.

CP-SAT9.15.6755,16 workers,seed671,first SAT per master,no hints,max64 iterations,
remaining total budget passed to each native call. Models rebuilt each time.
Full per-master phase logs/checkpoints retained. Native completion overran the
requested limit; the same process was observed through terminal exit, not restarted.

| Master | Retained positions | Exact card transitions | Before search (s) | Native total (s) | Result |
|---|---:|---:|---:|---:|---|
|0|177|0|4.09|4.851|SAT candidate, invalid physical key|
|1|1437|1284|25.63|94.328|SAT candidate, invalid physical key|
|2|2733|2564|58.48|217.943|SAT candidate, invalid physical key|
|3|3830|3678|115.92|408.408|UNKNOWN|

Before-search timing includes presolve/setup, not isolated pure presolve time.
All four masters entered parallel search. Final master11109 native variables,
25823 constraints,20042 branches,1131 conflicts.48 whole trie edges enforced.
Observed working set reached about20.4GB near nominal expiry (diagnostic tool
sample only). No claim of causal speedup relative to different source runs.

Posthoc literal training prefixes of the three returned keys are respectively
[4,4,4,5,5,5], [10,10,10,18,18,18], [20,20,20,21,20,20]. These diagnostics were
not used for selection or budget changes. Longer fitted prefixes are not source
recovery or reserve evidence.

Independent audit regenerates source draws/topology, replays original binary
constraints and root injectivity for all three candidate assignments, derives
all failing edges and exact earliest-edge choices, checks learned couplings,
and performs7526 cumulative known-key cut checks.100 anchored binary CSPs
match19044 exhaustive assignments;12 cipher fixtures enumerate30960 keys,
preserve all15 valid keys. PASS. These prove soundness/correct records, not
recovery. No native UNKNOWN is interpreted as exclusion.

The measured growth of before-search time suggests incremental clause learning
as a distinct possible inference method; another unchanged CP-SAT run is not
justified here. No such incremental recovery was run in this experiment.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Full source:bbfb254b494bf15f0e12c954b8277ac6239133cf945dc23c48c8a558ecdb1e1d
- Source heads:1ecd15db97753eaf3ca85debea7f1ac3f1ceb3c31b99d0873b810de480d43148
- Source key:522c1f00fc9997c16cb7a4b9fa9cf1968b2ef53d368407dd46ee446f5b5fd141
- Final model:1c9a70bef398ac4ab3a7c3ed2d5dc87eeee7636cb80ca23cae259ab8a020e1c1
- Receipt:c57443cda4d0d5ea560c5f1699dbb06a714c6e8aad7dd322ab586c07dd0ee8a2
- Audit code:416a4f9e183dba6df65a14dea8b4c8b5c9e254ba9e07be9fa2619848fc09cb89

Receipt pins corpus/producer/plan/helpers, complete source, every trace/checkpoint
and native log, preflight and control record. Standard-library audit:

```text
uv run --no-project python -B experiments/naugam_lazy_swaps/audit.py
```
