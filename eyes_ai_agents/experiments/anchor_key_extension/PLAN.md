# Extending the shared adjacent-anchor key by direct replay

Keep N1192's raw-1 shared reset, arbitrary common 83-card root, fixed map
to anchors 0 and 1, right rotation by one, and at most 37 scattered read
slots. Require both anchors to be used and exclude their two landing slots
from the read set. Allow a policy bit at every slot while searching. Given
the root and policy, replay observed labels as requested reads. The slips
at slots 1 and 2 and reads outside the 37 most used legal slots give an exact
violation count. A zero with both anchors used yields a physical reversible
key. No plaintext alignment or word score is applied.

Compare an annealed search that swaps initial cards or flips policy bits
with its unchanged 26-cell seed. At each depth keep prior fitted cells at
triple cost and newly added cells at unit cost. Use 12 deterministic restarts,
160,000 proposals per restart and six Numba threads at each depth, with
schedule and proposal distribution in the runner. Fit depths 30, 36, 42 in
order, up to 5.76 million proposals per dataset. Freeze the best exact key
at each passed depth. Stop on a failure, and use no late tuning in this run.

Use the fresh N1192 extension plant, which preserves the target prefix
branching. Obtain a blind 26-cell seed from the previous CP-SAT model with
the same 25-second limit and 16 workers. Verify the starting seed, the
known planted key, all returned scores, and every zero by independent
physical replay. Only attempt a target depth that the control recovered,
with the same proposal budget and the previously saved N1192 target seed.
Freeze each exact key before replaying further cells with no fitting.
No target cell is historically unseen. Caps and nonzero scores cannot
exclude the mechanistic hypothesis. The sole target corpus is data/corpus.json.
