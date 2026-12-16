# N424. Direct physical key search calibration

On a planted 83-card example with 30 active heads and nine
panel-length messages, four annealing starts gave a best score
of 61 of 89 training ties. The recovered key reproduces 112
of 345 held-out physical read heads. It misses the frozen 90
percent calibration gate, so no Eyes key search was run.

The synthetic input uses uniformly sampled symbols and random
equality groups with N421 sizes. It preserves lengths and group
sizes but not the locality of the Eyes alignments. The hidden
slot is held fixed within a start and sampled between starts.
Independent physical replay verifies the planted and fitted keys,
the training score and reserve accuracy. This is a failed
method calibration, not a cipher exclusion. The full 1036
target cells were loaded to define lengths only.
