# Why register releases describe the whole cipher

Undo the active-row rotation in the coordinate system. At local time t,
physical active position p has fixed register index a=(p+t)modL. Holds
retain their fixed indices. The physical step is exactly a swap of active
register a and hold register p, emitting the old content of active a.

After an eye is emitted at u it occupies hold p_u. It cannot be emitted
again until that hold is next accessed at s>u, releasing it into active
a_s. It cannot then be emitted until that active register is next accessed
at t>s. Therefore consecutive appearances of an eye correspond exactly
to next-hold then next-active links:

    s = next time after u with p_s=p_u
    t = next time after s with a_t=a_s

The inverse representation introduces s for each observed return, imposes
both equalities and excludes all intervening accesses to the respective
register. It never needs83 card-position variables at every time step.

For the first appearance of an eye, either its initial active register
has not previously been accessed, or its initial hold is first accessed
at s and its released active register is next accessed at the observed
first-emission time. One initial register per eye is shared across panels,
and the all-different condition makes these a complete initial permutation.

Necessity follows from the physical swaps. Sufficiency follows by following
each distinct initial token: its first output is fixed by the first-hit
condition, and every later output by the next-hold/next-active links.
Different tokens start in different registers and a swap never duplicates
one. Thus all the emitted labels must agree with the observed trace.
The implementation additionally replays every returned key literally;
this mathematical description alone is not a validation of solver code.

Equal-input word hypotheses add identities among p variables. Shared
ciphertext prefixes also imply identical inputs because the supplied-state
inverse has at most one matching active read position. Neither condition
supplies a plaintext letter mapping. A fitting key is not necessarily
identified: the reserved-panel decoding gate checks predictive behavior
separately from the number of generating-key coordinates recovered.
