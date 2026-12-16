# Shared-deck recovery on the nine-panel prefix trie

Freeze D=33,S=8,K=41 and one unknown initial deck. No
Caboose head ties or assumed plaintext. Test raw0 included
and external. Optimize forbidden reads on distinct trie
edges so common openings are counted once. Evaluate
progressive prefixes 16,32,48, then per-panel two-thirds.
Four restarts, 80,000 proposals per stage, fixed seeded
annealing and same proposal policy in every case. Prior
stage best deck seeds the next stage. At the last stage
select by training score and freeze for the remaining
cells. Report full-panel physical replay and exact
unresolved scope of any nonzero fit.

For each framing plant nine panels on the exact target
prefix-trie topology with a random hidden key and randomly
selected valid heads, preserving branching by choosing
distinct heads at siblings. Run the same search. The
plants assess recovery rather than serving as a null
distribution for ciphertext statistics. Check the
unrestricted trie evaluator against literal panel replay
and verify every selected key and held-out prefix.
All 1036 corpus cells loaded and previously exposed.
No language search or ciphertext-key identification
from an arbitrary compatible fit.
