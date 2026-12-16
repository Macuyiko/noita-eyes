# Refit the first three panels from one body entry deck

Use N1005's fixed three-slot chart, with E1, W1 and E2 and a single
arbitrary reset before raw 1. Input words are free. The identical
ciphertext opening is one deterministic decoding path, so it supplies
equal input codes by construction. Do not assume any of the later
isomorph equalities in the initial search. Keep the full alphabet of
41 inputs available.

First re-read the known N1005 shared raw-0 pair deck in both possible
framings to measure where it stops. Then solve with one chart and unknown
common root, tracking future-needed cards on the shared prefix tree.
Add the necessary endpoint-repeat clauses on observed returns of up to
eight cells of separation.
Use all positions of those three panels at successive horizons 40, 64,
84 and full body, with 16 workers and limits 18, 30, 50 and 75 seconds.
Use a prior shorter solved key as a hint for the next horizon, with no
hard requirement to retain its input words or chart positions. A target
stage runs only if the matched control solves at that stage. If there is
a full target witness, test H1 by imposing its 30 E2 code equalities
separately at the final horizon.

Generate a known-key control on the same fixed chart, matching the
ciphertext prefix branching and lengths with independently chosen legal
input words and one shuffled root. Verify every fitted key by literal
replay. Check exact encoding on tiny exhaustive decks. Freeze each
fit before replay on the rest of its panels. A timeout gives no exclusion.
All target cells were previously exposed and come only from data/corpus.json.
