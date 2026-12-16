# Drop common history and test the same rejection at all landings

Analyze every learned subset clause after the bounded master run. First
recheck its complete subset prefix with all outside-window landings. Next,
trim any leading columns for which every selected panel had identical
trigger flags. The trimmed interval starts from an arbitrary common deck.
Keep the shortest independently rejected window. Store its absolute
coordinates, selected panel flags and whether rejection covers all
landings. The resulting rule depends only on a shared state at its new
start and the local flags, not on its specific preceding shared history.
Compare overlapping windows by exact mask coverage and record unique
rules. This analysis does not change the completed solver budget or
retroactively count a synthesis success.
