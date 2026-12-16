# Painless on two fixed Naugam formulas

Four cooperating Kissat workers reproduced the certified width-39 root5=9 control in 15.33 s and returned native UNSAT for width-41 q=0 in 33.99 s. Both runs reached conflict search. The width-41 run shared 35,750 clauses. The exact CNF hashes match the proof jobs. Independent width-41 q=0 LRAT result at the 240 second cap: verified.

Both full-corpus formulas were previously exposed. This is a throughput pilot with one known contradiction control and one target. The same four-worker portfolio and 90-second deadline applied to both. CPU allocation and proof-output requirements differ from the independent CaDiCaL run. No general speedup estimate or new checked proof follows from Painless alone. The local image digest, arguments, conflicts and log hashes are in audit.json.
