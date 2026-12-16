# Arbitrary-chart physical-history model: single-worker gate unresolved

The first source650000 recovery trial returns UNKNOWN after599.705 native
seconds, with2876267 reported branches and253548 conflicts. It returns no
chart; no actual Eyes search is admitted. This is not an exclusion of the
model, a key witness, or a statement about parallel search performance.

The model permits an arbitrary permutation assigning83 eyes to78 unordered
pairs of13 identities plus5 static auxiliaries. A common unknown initial
deck is absorbed into that chart by identity renaming, so the initial deck
is fixed to identity as a gauge. Auxiliary code names are sorted by eye
label. Inputs read i<j then cycle0<-i,i<-j,j<-0. A globally used-input set
of size<=37 among66 pair heads+5 auxiliaries is imposed as a hypothesis,
not an established alphabet. No numeric pair packing, PT ties or language.

The direct-position model has40123 variables and100567 constraints and
passes native model validation. Element/table constraints infer unknown
endpoints; reified zero/lo/hi updates execute the physical three-cycle,
with lo=hi=0 giving identity on auxiliary steps. All states and the eye
chart are all-different. This differs from N612-N615's relative-map models.

Twelve tiny cases agree with independently exhaustive chart search: eight
physical positives and four negatives requiring too many doubled eyes to
be auxiliary. The independent audit checks77473 candidate tiny charts.
The large source is independently regenerated (1036 cells) with random
arbitrary chart/deck,32 head pairs+5 auxiliaries, and no identical adjacent
auxiliary inputs, giving no ciphertext doubles. Training has673 cells,
all83 output eyes and all37 generating input codes; reserve has363 cells.
The canonical true chart physically decodes every source input exactly,
but is never supplied as a solver hint. Its existence is not blind recovery.

The frozen600-wall-second/128-projected-key trial used pinned ORTools
9.15.6755, one worker, seed650. Its key set is empty and incomplete;
there is no reserve inference or successful prediction. All target data
is historically exposed and used for lengths only. Coordinates raw
zero-based/header-inclusive/half-open. Actual_fits remains0.

During the run the user challenged the single-worker default. The machine
reports24 logical processors,127.46GB RAM and75.81GB then free. The workspace
protocol now defaults hard CP-SAT recovery to16 workers. The original run
and its hashes are preserved. PARALLEL_PLAN.md and parallel_run.py define
a separate same-source/model/budget16-worker comparison, launched after
the single-worker process exited. It is still running at this report's
creation; no result from it is incorporated into this trial's gate.
Its later completed result is recorded separately in PARALLEL_RESULTS.md.

The known-key pin-check plan is a separately registered feasibility-only
diagnostic; it has not been executed or counted as recovery here. The
independent audit confirms source/tiny cases and empty-key/gate semantics,
not native large search-tree correctness or completeness. This result
establishes neither an Eyes mechanism/key/plaintext nor an impossibility.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_unknown_chart/run.py
uv.exe run --no-project python -B experiments/pivot_unknown_chart/audit.py
```

Exact corpus, plan, encoder, preflight, source/input/canonical-key hashes
are in result.json and source.json. Receipt SHA256:
d47b0f0c0eb63b3dd45f1435bc27db3c221ae9423011dec6998a33e3251c2658.
Independent audit SHA256:
761b06219e21f7d63e2432541105e7cf635415c9022b4d38784a44d245589935.
