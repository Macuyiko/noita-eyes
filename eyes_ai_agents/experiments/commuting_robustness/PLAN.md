# Robustness of the independent-reset commutation proof

Use N413 and both repaired policies, plus full139 with the six
potentially switched read groups omitted. First remove all
equality groups touched anywhere in the certificate's supporting
runs and rescan. If no disjoint certificate appears, test dropping
each supporting group individually from the original policy.
Outside the supporting groups the original certificate survives
unchanged. Recompute the shared runs after each deletion. At most
200000 path extensions per search and depth three, as in N413.
A found square excludes the commuting model for that deletion.
No square or cap is unresolved. Full exposed corpus, raw0 external.
Independently validate every retained certificate on the raw data.
