# Repeated coordinated descent fails fresh random-start recovery gate

N809 tests a complete frozen procedure on fresh sources809000/1, rather than
extending the exposed N807/N808 runs. Fixed exact emit/swap/rotate p83,D33,S8,
K41, common arbitrary initial deck, raw0 external, no PT ties or language.
Both sources pass the registered83 full-label/>=82 train-label/41 train-head
coverage gate. Full1036 target cells loaded;1027 synthetic payload cells,
817 prefix training reads and210 reserve. Full target topology/data were
previously exposed. Random-key/sibling-distinct-head generation was direct,
with no optimization or resampling. These are not blind historical holdouts.

Procedure alternates exact strict single-swap steepest descent with a complete
scan of183762 three-card cycles whenever swap descent stops. First minimum
in frozen lexicographic order; only strict score improvements, no annealing,
neutral moves or restarts. Identical120s/eight accepted-cycle limit per trial.
Random starts have no key information; near starts have16 disjoint true-key
swaps. Sources/starts were frozen before any optimization or reserve evaluation.

| Source | Start | Accepted cycles | Final train errors /817 | Reserve errors /210 | Exact source key | Stop |
|---|---|---:|---:|---:|---|---|
|809000|uniform random|1|135|107|no|swap and three-cycle minimum|
|809000|16 disjoint swaps|0|0|0|yes|zero|
|809001|uniform random|4|120|110|no|swap and three-cycle minimum|
|809001|16 disjoint swaps|2|47|54|no|swap and three-cycle minimum|

All four runs terminated naturally before either budget limit. No timeouts,
cycle-cap endpoints or partial scans. Ten complete cycle scans evaluated
1,837,620 candidates; elapsed79.999s total with NumPy2.3.4. The sole zero
endpoint is the exact planted key and replays all source plaintext heads and
all210 reserved cells. Reserved errors were computed only after endpoints
were frozen. Starts within a source are not independent cipher replications.

Both uninformed starts fail the practical recovery gate. Therefore no actual
Eyes/control fit follows. Repeated three-card escapes improve some scores but
still do not supply arbitrary-key recovery on these valid sources. More time
running this unchanged strict procedure cannot leave its terminal neighbourhood
minima. This does not exclude Naugam, bound the whole83! space, test every
two-swap move (disjoint swaps involve four cards), or exclude other inference
methods. No extra escape, new objective or retrospective parameter change
was applied after evaluation.

Independent audit PASS,3.600s: separate tuple-prefix implementation regenerates
both sources and all starts; literal rotating-deck physics checks all accepted
path transitions/scores, chosen cycles, preselected first/mid/last candidate
samples per batch, source-head and reserved replay. Each positive final key
has all3403 single-swap neighbours independently checked (10209 evaluations).
Cycle enumeration completeness and2400 small cycle-score oracles are explicitly
inherited from N808's hash-pinned implementation. Complete large-cycle scan
extremal statistics/histograms are producer results, NOT independently exhaustive
cycle certificates. Histograms, scan sizes, selected witnesses and fixed samples
are audited; no general cipher exclusion relies on these scans.

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Original source-key hashes are in sources.json; corpus/source/producer and
generator/evaluator/enumerator dependency hashes and frozen endpoint hashes
are in result.json. Audit pins result/checker/independent physics. Raw
coordinates zero-based/header-inclusive/half-open; raw0 explicitly external.
Next work needs materially different identifying inference or key structure,
not longer runs of this frozen descent or calling a source failure an exclusion.
