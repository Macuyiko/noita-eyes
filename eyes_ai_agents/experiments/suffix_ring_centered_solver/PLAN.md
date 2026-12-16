# N930 rank differences with bounded signed representatives

Same full N927 ring model, raw0 external, raw1:3 warmup, all 82
offsets, joint H1/H2/H3 entry ties only. Same two exposed controls
and one target. Replace the modulo82 rank-difference encoding by
exact modulo83 equations on centered rank differences. The omitted
symbol's open-arc indicator is computed by three reified rank
comparisons. Subtract the two omission indicators for each tie.
N929's certified residue domains bound the rank differences. If
both sides are close enough to zero, the equation is now ordinary
integer equality, with no wrap variable. Add the N928 exact oriented
five-label order for the target under H3, fixing rotating/reflection
symmetry there. For controls fix the same generic q(0)=0 as N927.

Both controls and target each run once with 16 CP-SAT workers,
30 native seconds, same pinned solver 9.15.6755 and seed 927.
Before unhinted solving, independently replay both planted keys
and require complete known-key assignments to the new constraints.
Check them with a separate rank-pinned model clone, one worker and
a five-second cap, and record the resulting placements.
The planted rings are never used as solve hints. Verify the formula
and centered congruence on all seven-label cyclic orders and
triples. Return a ring only after full literal replay. Active search,
presolve and native counts are recorded. If no full joint witness
appears, report UNKNOWN or uncertified native infeasibility as
appropriate. No extension of the budget or policy changes.
Evaluate all 1,036 cells, document hashes and zero-based raw
header-inclusive half-open positions. All data exposed.
