# Recover from the Windows bind-mount trace write bottleneck

Only if the original direct LRAT solve reaches its outer limit after
spending less than half of that time on solver CPU, retry once on the
same audited DIMACS, image, default solver settings and LRAT writer.
Stage the CNF and proof on the container's Linux filesystem. Use a
150s solve wall cap, then an independent 140s LRAT proof check. Leave
the first partial proof and log immutable. Hash the complete staged
proof inside the container and verify the identical hash on export.
Any timeout or bad check remains unresolved. Keep earlier positive
and deliberately negative checker tests. No new topology, algebra,
constraint, seed, or changes to either input.
