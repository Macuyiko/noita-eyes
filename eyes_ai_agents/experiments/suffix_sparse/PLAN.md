# Sparse fixed shift alphabet

N517 ascending rank, raw0 external, shared (66,5) reset.
Freeze sorted sample of 37 residues modulo 82 from Random(518).
Fit only output-slot bijections and event shifts. Test either gap
and full or trimmed ties. One CP-SAT solve per case, 15 seconds,
one worker. An infeasible case excludes only this fixed set.
First recover a full-size known-key plant with tied inputs
under the same native budget. Plant recovery means exact replay,
with no expectation of identifying its generating key.
Abort actual runs if the plant fails. Independently replay
full keys and score trimmed reserve ties after freezing.
The reserve excludes ties only. All ciphertext was exposed.
