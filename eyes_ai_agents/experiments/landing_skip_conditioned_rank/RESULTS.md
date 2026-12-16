# Full-trace chords rule out the H3 translation at every skip count

The skip-on-landing model cannot make H3 a translated window
while decoding the complete Eyes with one globally unambiguous
codebook. This exact exclusion has no skip-count or book-size cap.
It applies to the H3 translation case of the 93 proposed ties.

If the H3 map were a translation by d, the observed chains
79→63→31→69→17 and 3→22→43 would make the directed chords 17→79
and 43→3 have lengths -4d and -2d modulo 83. The first occurs
through 67 and 54, so it must be ordinary. The second occurs
through 71 at W2[49]. A skip there would put label 71 at the
midpoint, already occupied by 22. Thus both jumps are ordinary
and the book would contain a code and its double.

An independent checker reconstructed the chord implications
directly from the full traces. Its H3 2-CNF certificate has both
directions of a contradiction. Within H1-only it also proves
that (78,26,79), (78,26,57) and (26,8,34) must be ordinary.
Those three units were not entailed by the previous saved
Boolean constraints without a skip cap.

## Target cap ten

Each of the two exposed planted controls recovered the complete
generating ring and book again with modes hidden. The new target
solver uses each branch's exact translation rank equalities
and rejects a forced adjacent displacement equality in any
nontranslated window.

| Translated window | Result with at most ten distinct tied skips |
| --- | --- |
| None | Verified UNSAT |
| H1 only | Uncertified |
| H2 only | Verified UNSAT |
| H3 only | Verified UNSAT, separately excluded at every count |

The first H1 run used 982 new rank certificates and reached
its 65-second guard. The targeted follow-up retained those
certificates and added the three new chord units. It reported
UNSAT after 60.692 seconds, using 248 further certificates.
The original proof checker and a separate 180-second
plain RUP-only check both timed out on that archived proof.
The formula and all lifted rank certificates check, but
the H1 exclusion remains uncertified. There is no new global
skip-count lower bound. Cap eleven was not run.

All datasets use the full 1,036 cells. The equalities and
windows remain exposed hypotheses. Coordinates are zero-based,
header-inclusive and half-open. Input, model, solver logs,
certificates and exact hashes accompany the JSON results.
No Eyes ring or plaintext was recovered.
