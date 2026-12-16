# Check transitive input identification

Use the already archived satisfying modes, preserving the same cases
and equality policies. If two selected partial maps collide when
treated as distinct, they must have the same input. Take the transitive
closure of those forced identifications and merge the partial maps
in each component. Check injectivity and check all pairs of merged
maps again. If any collision now forces additional identifications,
continue to a fixed point. A contradiction diagnoses the particular
archived mode assignment. The surviving partial maps still require
completion and may still allow further input identifications.

Independently check the base mode assignment and the claimed distinct
input clique using each observed triple's two explicit branches and
injective unions. Check local cover minima by a separate SAT cardinality
query. Measure merged map counts and no more than 807 closure rounds
on the Eyes with ties, with the same bound of the number of classes for
each other case. Run both archived controls under both policies first.
