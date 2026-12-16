# Route-free head-word construction

Keep all 1027 body reads, a shared reset and exactly 37 active
heads. Use full139 and separately the late Caboose groups.
Relax the destination lookup to a per-occurrence schedule.
A first emission of an initially active card reads its own
slot. A first emission of an initially hidden card needs an
earlier use of the same head. A repeated card needs such a use
strictly between its two emissions. Enforce shared head for
identical ciphertext prefixes including the current eye,
and distinct next heads when equal prior prefixes diverge.

This is a necessary relaxation: it does not initially require
that the card released at a shared prefix agree on all suffix
branches. Search 30 solver seconds per policy. On SAT,
construct the physical release schedule by loading the next
card scheduled on the same head; if no later use exists,
choose a hidden card absent from the remaining word.
Report failures to replay, shared-prefix route inconsistencies
and two-eye context conflicts explicitly. This is no
exclusion of other schedules. Positive physical toy and
negative first-read conflict. No language or prediction split,
all1036 exposed, raw0 external.
