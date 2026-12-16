# N50 pre-execution implementation details

These details are recorded before any N50 runtime fixture, full plant solve or
target search. They do not change PROTOCOL.md's model, solver or recovery gates.

- PHP20-to19 uses variable1+pigeon*19+hole, one positive hole clause per pigeon,
  pairwise at-most-one within each pigeon and pairwise exclusions for two
  pigeons sharing a hole. Exactly380variables/7,050clauses, no hints/proof.
- Runtime workers run the current pinned environment's Python executable with
  `-B`; they read a serialized job from stdin. The parent journals input/stdout/
  stderr/events/result bytes and never retries or overwrites job names. Native
  enter/exit markers distinguish time spent building a CNF from an interrupted
  native solve. A killed worker's output is preserved but never selected.
- Unknown-H tiny jobs are named tiny_0..tiny_63 and get exactly7requested seconds.
  First32supplied true assignments are checked separately before their worker;
  each worker receives ONLY raw input/n/cap, never truth. The remaining32do not
  have planted keys. Every case is checked against exhaustive existence.
- The seven malformed-witness fixtures use a fixed degree3identity-base example,
  top0, raw[1,2], selectors at both reserve ranks. Perturb duplicate top, dummy
  activity/fixity, reserve bijection, counter, conditional occurrences and
  physical active support. No new full-sized recovery selection is performed.
- Full plants' initial/selector pair hashes are checked against all comparable
  N41–N49records and one another. Actual physical and normalized F/A hashes are
  compared with N49's recorded arbitrary-base keys and new keys. Older recorded
  normalized bases have cycle types82,41+41or1+81: a different new cycle type
  proves those normalized keys cannot match. If a new plant lands in one of
  those types and exact old normalized-key comparison is unavailable, preserve
  UNKNOWN_EXPOSURE_FORMAT and skip its fit; do not silently claim unseen keys or
  resample. This is conservative exposure accounting, not a cipher restriction.
- All eight plants/exposure records and all available true prefix assignments
  are checked before the first full worker. Missing83prefix coverage, unavailable
  plants or exposure uncertainty fail admission; exact H/F/A+suffix gates remain
  unchanged. Such a failure never excludes the model or blocks the overall goal.
- Worker deadlines apply to the entire disposable process. Verification of
  already-frozen formulas/models is outside search and supplies no extra solve,
  restart, hint or candidate selection. No native conflict cap is asserted.
