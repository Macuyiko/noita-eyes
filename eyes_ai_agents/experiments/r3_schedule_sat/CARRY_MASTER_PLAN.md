# One rerun with long-lag shared-state transport in the master

Keep both full synthetic fixtures and rebuild the same first-round master.
Insert all independently calibrated longer echo clauses before solving.
Each clause is conditional on the shared-history Boolean at its source.
Use one 20-second solve with the same 16 workers, seed and minimum-trigger
objective per fixture. Replay any selected flag assignment and classify it
with the same fixed-map projection, recording a new checked prefix if it
fails. This diagnostic does not reopen the real-data gate. Avoid running
both native portfolios at the same time.
