# Independent nonlinear lag lookups

Generalize the model to u=q[current]-f[previous]-g[two
back], with arbitrary f and g and one bijective q, all
modulo83. No alphabet-size constraint. Eliminate f,g
first, retaining only exact equations on q. Require a
permutation q using CP-SAT, one 12-second solve per case,
then back-substitute a deterministic f,g completion.
Test registered, each gap alone, and both combinations.
Check every returned decoder and its inverse. If a
joint case is SAT, refit with just the first 16 Caboose
columns and freeze for the last eight, using a fixed
solver seed and no reserve selection. The target was
previously exposed. A full fit proves compatibility
only. Reuse the generated plants as positive checks.
