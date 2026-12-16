# N117: numerical mechanics and cost passed; recovery untested

The new arbitrary-initial-deck population state kernel agrees with independent
literal CPU MTF/full-score calculations on18432proposals. Coverage includes
6140accepted/2163rejected qswaps,3illegal rank0opening rejections, both accepted/
rejected Fmove kinds,2196Fnoops, split launches, best-state snapshots, cloned-state
continuation with independent fresh RNGs, full cache/frequency/monogram states,
and256systematic-resampling oracle cases. Maximum trace error6.3665e-12; no best
state tie discrepancies. This used random integer streams/normalized numeric
quad tables, not language, planted prose or Noita fitting.

Random-data8192particle benchmark:10000moves/particle0.725965s; full fresh-score
and systematic resampling0.045152s; init7.741230s. Frozen cost rule selects8192
particles/128epochs,10000moves per epoch (10485760000moves/fit), extrapolated
106.444s. Real language timing is not yet measured; unchanged900sworker/1000s
owned-parent caps will apply. No fitting budget was selected from recovery data.

The method uses interacting population annealing with systematic resampling and
fresh RNGs per offspring, while N08used independent serial starts. It changes
coordination, breadth, budget/hardware together; no isolated causal claim about
resampling is justified. Arbitrary Q absorbs global raw-label renaming, so those
renamings are equivalent models and are not identifying negative controls here.
Any later target comparison requires separately justified controls. The immediate
next question is fresh unknown-key recovery capability only.

preflight.json and benchmark.json bind all code/environment/protocol hashes.
Reproduce with pinned CuPyCUDA13x14.2.0/toolkit13.4.3 in the same uv environment;
preflight.py uses a separate literal CPU oracle, engine.py never loads corpus or
language resources. Kernel uses FP64withoutfastmath/FMA and<=1000moves/launch.
No model/language admission, Noita key/plaintext, cipher exclusion or solution.
N08/N13/N14failed calibrations and N116incoherent target readings remain unchanged.
