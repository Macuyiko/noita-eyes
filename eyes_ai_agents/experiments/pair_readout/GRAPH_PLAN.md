# Supplied-intersection diagnostic after failed60s gate

Preserve the failed intersection gate. Do not run target fits or reinterpret
privileged information as recovery. Given a complete shared-card graph on
all pair labels, reconstruct its hidden card identities combinatorially.
For K_n, n>=5, the common neighbors of two intersecting edge labels are
a clique of size n-3 and one isolated vertex. The clique together with
the chosen two eyes recovers one n-1-element card star. Collect all n stars;
each eye lies in exactly two, giving the hidden pair labeling. A bipartite
matching then recovers a vertex permutation for each supplied partial map.

Test 27 fresh shuffled complete-pair fixtures (three seeds per n5..13)
and the failed613000 plant, using its true shared-card graph explicitly.
Check pair labels modulo one vertex renaming, and replay all partial maps.
This diagnoses whether a known graph suffices; it does not validate
learning that graph from ciphertext. No target graph, fit or plaintext.
No optimizer, ten-second budget or statistical inference is involved.
