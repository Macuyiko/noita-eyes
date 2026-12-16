# Blind joint lookahead for opening words

Use fresh generator indices 4 and 5 with the same width 27, English lexicon,
known Mongean rule and stride 31. Training and reserved panels remain as in
N1165. As in the prior frozen ranking, reject seeds only on zero local choices.
Probe every survivor on the seven full training panels with common chart pins
and 64 nodes per seed. Rank by peak jointly consistent training cells, then
dictionary order. Unlike the first ranking, this can discover contradictions
between panels. Record the count at every cap, the true word rank, its rank
range before tie-breaking and the dictionary-only rank. The probe is a search
ordering, not a proof that a cap rules out a word.

Try twelve seeds in order for 12,000 nodes or 12 seconds each. Allow 150 seconds
for the census of all seeds. If it caps, report the incomplete census and keep
the target sealed. Otherwise pass only on exact full charts and both 232-head
reserve predictions. Apply the same setup on the two frozen real rule settings
only after that gate. Full lexicon ordering is the comparator and both synthetic
control fixtures are evaluated only after ordering and fitting. Record every
seed's depth and stop reason, replay any full key, and verify input hashes.
