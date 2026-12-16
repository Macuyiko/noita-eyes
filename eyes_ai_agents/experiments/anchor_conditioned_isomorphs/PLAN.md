# N759: incremental repeat-isomorph signal conditional on the E4/W4 anchor

New controls, not a rerun of N234/N593. Hold the exact actual E4[68:102) and
W4[71:105) strings at their original coordinates. Use16fresh deterministic
seeds759000..15, at most32admission attempts each, >=64changed corpus cells,
distinctcontrols. Preserve panel counts/directedbigrams/first4/last/no-doubles,
the exact global repeated4gram counter, and every original protected path of
length>=4 as a within-panel substring with its original multiplicity.

Generate with frozen N233Euler trail helper, separately on prefix ending at
the anchor's first vertex and suffix beginning at its last vertex, joining
with the fixed anchor string. Thus allsegmentfirst4/endpoints are also retained;
this freezes3additional right-flank cells. State this extra conditioning, do
not remove it after evaluation. All otherpanels use the unchanged whole trail.
Freeze admitted controls before scoring. Any admission failure remains UNKNOWN;
do not replace seeds/relax constraints. Full1036soleactualcorpus, all data exposed.

Primary metric: global maximum R=length-distinct among FORWARD fully deranged
isomorphs, all window pairs; same-panel windows must be disjoint. Exclude the
ENTIRE E4/W4 alignment diagonal rightstart-leftstart=3, not only the anchored
34cells, to avoid counting guaranteed anchor submatches/flank extensions. Other
matches using either anchor against a third passage remain eligible. Tiebreak
length then firstpair in corpus order. Same search/selection budget for actual
and controls. Fixedregistered-window indicators are diagnostic only.

Calibration: repeated-pattern plantR23retained; alldistinctlong matchR0; exclude
anchor-diagonal toy; explicit-map and previous-occurrence pattern implementations
must independently agree. No plaintext fitting, family selection or pvalue.
Question: do other repeat patterns remain descriptively unusual after conditioning
on the strongest anchor and literal-copy context? Survival is not equalplaintext.
Budget180seconds forgeneration/scoring, no parameter changes/retries. Check all
control invariants and witness rawcoordinates, record exact hashes/ledger/verify.
