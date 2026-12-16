# N130: combined ordering/phase recovery gate failed

Both first fresh synthetic cases returned UNKNOWN with no exact key after their
300-second native wall requests. The gate fails; the other two originals and
four conjugate pipelines are UNRUN. No actual Eyes-data fit occurred. This is
not an exclusion of the supplied-ring model or any broader cipher family.

The pipeline uses the same public community114-position/37-character input ring
as N128/N129. It remains a supplied hypothesis, not an authenticated Noita key.
N129's estimator bytes are unchanged and pinned: one stationary-kernel spectral
initialization, seven random starts, eight250000-proposal runs and664prefix
physical phase candidates. This stage supplies a SOFT candidate only, derived
from688raw prefix cells. Neither the true key, source text nor348suffix reaches
either search worker.

The new exact formulation separates an output order into relative positions r
and common phase h: q(c)=(r(c)+h)mod83, r(anchor)=0. Nonfirst movements depend
only on relative-position differences; initial movements depend on r(first)+h.
This is a bijection over all83!output permutations, not a hard neighborhood.
Backward-gap constraints enforce the literal ring's next-occurrence encoder.
The solver may replace every hint value. LEMMA.md explains the equivalence.

| Case | Estimator prefix violations | Distinct shared edges | Exact status | Native wall seconds | Recorded branches/conflicts |
|---|---:|---:|---|---:|---:|
| Plant0 |148|634|UNKNOWN|300.455637|39940/0|
| Plant1 |115|632|UNKNOWN|300.144940|40406/0|

No completed key means no recovered prefix/suffix text or character accuracy.
The estimator candidates alone violate physical constraints and are not keys.
Recorded zero native conflicts does not mean zero internal hint-repair work,
no computation or a solved model. Native counters do not identify why search
failed or establish comparative speed on different fresh inputs.

OR-Tools9.15.6755, one native worker, seed130, infinite deterministic limit,
repair_hint=True and hint_conflict_limit=10000 were fixed before calibration.
Observed deterministic times426.126698 and439.844670 are not wall caps.
Native300s requests slightly overshot; no exact300s ceiling is claimed. Parent
handles completed exit0/reaped, no120s estimator or360s exact-stage kill:
estimator process5.929433/5.974568s; exact process302.335454/301.932777s.
Original N128/N129 failures were not modified, extended or reclassified.

Correctness and audit:

-4164exhaustive modular equations verify the q<->(r,h) parameterization for all
  output permutations N2..5. All32tiny native oracles match independent all6q
  enumeration. All16generated positives obey their move bound and retain their
  true q; deliberately duplicate-value soft hints do not constrain feasibility.
  A zero native limit returns UNKNOWN. This avoids, but does not rewrite, the
  old N128 tiny-positive setup error.
-The independent pipeline audit rebuilds all8288given-key source cells, all
  private seed/codec/normalization steps, linear-system stationary probabilities,
  eigenpair checks, all16retained ordering profiles/RNG endpoints, all1328phase
  candidates and their selection. It verifies both exact hint lineages directly
  against unchanged estimator stdout/artifact hashes, plus native parameters,
  runtime/model/input hashes, stage events, process limits/reap, gate/UNRUN policy
  and three damaged-artifact rejections. Equivalent canonical conjugate inputs
  are checked; their search pipelines remain UNRUN, not statistical controls.
-A direct serialized-model interpreter checks known-key assignments against all
  27324variable domains and21594constraints across eight prepared models,
  including the two hinted models,5504prefix cells; three damaged assignments
  are rejected. No extra native Solve, true-key hint or recovery retry is used.
  This proves supplied-key compatibility of the encoding, not blind recovery.
-The main audit reuses pinned independent N129 checker helpers for scalar
  estimator verification, not the fitter. Rebuilding actual native prototypes
  uses the frozen constructor and then an independent constraint interpreter.
  Neither audit replays every full rejected proposal or native search branch.

The sole actual corpus remains full1036symbols, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only its nine lengths were used. Coordinates remain zero-based/header-inclusive/
half-open;688prefix/348suffix. All actual data and the input ring were already
exposed; output keys/text were fresh for N130. No actual key, language, historical
construction, plaintext or solution is established.

Further work requires substantively different identifying information or inference.
Additional repair time, hint-conflict limits, seeds or converting the hints into
hard bounds would not change this frozen failed outcome.
