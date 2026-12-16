# Single hidden partner refinement

Require every Caboose head to use the same hidden slot. With
one hub, a repeated eye at t whose previous emission was k must
read a head last used at k+1. An eye's first occurrence either
uses a new head or repeats the head used at local position 0
for the first time. Test both boundaries and same/distinct gap
symbols, with and without the legacy tie. Five seconds per case.
Validate SAT by deck replay and UNSAT by the direct chronology
constraints if possible. Same exposed input and local scope.
