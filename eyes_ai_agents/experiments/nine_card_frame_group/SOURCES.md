# Catalogue source and pinned runtime

The [official TransGrp manual](https://docs.gap-system.org/pkg/transgrp/doc/manual.pdf)
describes catalogue equivalence up to point renumbering and the transitive
degree<=11 classification. The library's completeness is trusted, not reproved
by this experiment. [Official group-library documentation](https://docs.gap-system.org/doc/ref/chap50.html)
identifies TransGrp as the provider of the transitive-group library.

Observed local versions: GAP4.10.2, TransGrp2.0.4, NrTransitiveGroups(9)=34.
These are installed versions, not a claim to be latest. The corrected export
runs with network disabled in the same previously retrieved pinned official
container used by N804/N810:
gapsystem/gap-container@sha256:b93bd242335adf5d0fc575e8e9d1bda840e711ff133b528722deb8b43f9fc66a.
Only this experiment directory is mounted; no target corpus is mounted.

Initial export_initial.g used the nonexistent name NumberTransitiveGroups.
GAP printed a variable error and returned shell exit0 without a catalogue;
this was not treated as a successful export or a missing library. Official
documentation gives NrTransitiveGroups, and only that function name changed.
Corrected export exits0 and writes the complete34-record catalogue. Both
scripts are retained. Export generators/statistics are independently checked.
