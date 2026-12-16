# Unknown scattered read positions: small exact validation and29-card recovery

N870 extends fixed-window Naugam tests to an unknown STATIC read set R,
independent on the delta1 position cycle. Emit deck[h], swap h/h+D, rotate
right S; common root reset, all inputs ordinary, no PT ties/hints/language.
Translation gauges only first input0. Every nonzero delta at prime83 can be
scaled to1, with arbitrary roots/read sets transported. Universal no-doubles
is an assumption, not established from the Eyes' observed absence of doubles.

This scope differs from N503 (affine numeric roots only) and N864 (maximum41
read sets). Exhaustive40392 anchored tiny root permutations and independently
enumerated projected SAT root sets agree. At fixed D8/S2, the p9 example has a UNIQUE root,
used R={0,3,6}, and ZERO compatible roots whose used set extends to maximum4.
It establishes a real ciphertext distinction, not just a source-key difference.
The p5 adjacent-double negative has zero roots. Repeated prefixes/unused-mask
case included; root-only enumeration avoids counting arbitrary unused U bits.
All680 Boolean read-mask assignments through p9 and16 gate truth rows checked.

Fresh source870100: p29 D28/rightS2, R of11 positions, maximal and unable to
extend to maximum14. All29 card labels/all11 inputs appear in261 training
cells. Full known clause/state certificate checked BEFORE all native fitting.
Neither native mount nor solver sees key, head words, masks or valuations.

Painless16Kissat4.0.2/Horde,16CPU32GiB,120native180outer:

| Native result | Resolution | Exact anchored root | Exact training heads | Reserve |
|---|---:|---|---|---|
| SAT |23.016051s (23.799606s overall)|yes|261/261|87/87|

Strict frozen recovery gate PASSES on this one source.433573 clauses,
93387 variables,262 physical deck states checked for known and returned
models. Used read set recovered; unused legal U bits need not match. This
does not establish uniqueness of the29-card key or general83-card capability.
Native tiny SAT/UNSAT/SAT passes. All16 workers search,1854342 conflicts,
1439197065 propagations; launch2.22s, sharing active. No timeout/OOM/guard/
retry/seed sweep. Independent stationary-position oracle rechecks ALL tiny
roots, larger literal replay, source RNG/reencryption and all clause models.

No actual Eyes fit. All1036 sole-corpus cells loaded/hash checked, no silent
truncation or fixture substitution. All sources are exposed synthetic tests;
reserves are diagnostic, not blind historic forecasts/distribution-matched
nulls. No PT letter mapping, original key/mechanism, language or solution.
Raw coordinates zero-based/header-inclusive/half-open. Exact source/key/code/
CNF/image/log hashes in result/preflight/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

Next: separately freeze full83 planted recovery gate for nonextendable read
positions; no target fit until calibrated. Previous UNKNOWN/window results
remain unchanged and are not inherited as exclusions here.

```text
uv.exe run --no-project python -B experiments/naugam_unknown_readset/check.py
```
