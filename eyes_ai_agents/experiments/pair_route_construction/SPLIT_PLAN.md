# Exact split of a route in the 45-slot witness

Freeze the constructed witness. Keep all but one route unchanged.
Test whether a route can be split into two destinations with its
original hidden card and an unused hidden card. Each half must
satisfy its own initial-release and return clauses. Prune choices
whose original class does not meet the new card's initial clauses.
Try classes largest first and new card labels ascending. Stop at
the first physical 46-destination witness, or after all viable
splits. Each decision has a one-second limit. No claim about
multi-route rearrangements if this fails.
