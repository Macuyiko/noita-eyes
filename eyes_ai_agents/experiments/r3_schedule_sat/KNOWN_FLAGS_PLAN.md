# Isolate synthesis of a shared map after the flags are known

Use the same full N1167 controls. Supply their generating trigger flags
and landing, with no root or permutation hints. Add only the root/map
domains deduced by N1173 transport at that fixed landing. Solve the exact
joint card transport model with CP-SAT 9.15.6755, 16 workers, the same seed
and a 60-second cap per case. Replay any SAT key against all nine panels,
and compare the two recovered permutations and every head with the
generating ones. This is a privileged control to distinguish schedule
search from key synthesis. It neither changes the real-data gate nor
constitutes blind recovery. Record presolve and conflict-search activity.
