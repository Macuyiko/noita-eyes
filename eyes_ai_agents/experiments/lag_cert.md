# N2241. A single optional trigger cannot fit the guarded common body start

All nine raw [1,40) prefixes, zero-based header-inclusive. Previously
seen, no holdout, plaintext equalities, label arithmetic or language.
One arbitrary common deck at raw 1. Read the current input slot. Only
on one fixed input may we exchange the card there with the card at
the preceding numeric input slot before rotating. No first swap.
The decision may depend deterministically on the entire input history.
As in N2239 require H disjoint from H plus the fixed nonzero rotation.
Units of that stride from the trigger give stride 1 and trigger 0.
Extend H to any maximal independent set without changing the inputs.
This covers every size and spacing. A never-used trigger can likewise
be chosen from H with swaps disabled.

## Necessary conditions

See lag_dense.md for the common-prefix and backward path constraints
and lag_route.md for the eight initial cases. For an actual key mark
every event that moves a different card c into zero as a victim event
for c when the tag exists. Whenever c is next read at t, such a move
since the last read must occur by t-2 since slot 1 is forbidden.
For the present prefix all these tags exist. The last move at j gives
input t-j. Consecutive victim moves at j and l for c require the input
at l-1 to equal l-j. At the first such move the previous input must
be the position of c advanced from its initial slot or its position
after the last read. A direct read follows the same rule if no move
intervenes. These are forward implications in lag_native and lag_chain.
At the first appearance of c a read at 0 fixes its initial slot to 1-t
mod 83 because no victim can rotate back to zero in this prefix.

An exchange at j writing the emitted card into p, the preceding input,
precludes reading c from p+t-j < 83 if j is strictly between the last
read of c and t (or before the first read). The slot does not cross 0
and any further write there must also deposit a card other than c.
These constraints need only be necessary for UNSAT to exclude a case.

## Exhaustive cover, with overlaps allowed

1. By N2239 and N2240 the fork at 52 yields eight cases. lag_native
   used 50000 conflicts per case. Cases 1,4,5 failed. lag_native_run
   used 500000 each and ruled out cases 1 through 7 including rechecking
   1,4,5 with the original lag_dense encoder. The outstanding case 0
   needs E2 input 0 at 25, W2 input 64 at 6 and H containing 2.
2. W1[7] and E3[8] are 29. Without a displacement after divergence
   at 3 the two inputs would be neighbors. The last displacement must
   produce W1 input 2 or 4, or E3 input 2,4,5. Delay 3 is forbidden.
   lag_last excludes E3 input 5 at 500000 conflicts, lag_chain excludes
   E3 inputs 2 and 4 at the same cap. Thus W1 displaces 29 at 5 or 3.
3. W3[11] and W2[12] are 26. The split is at 6, W2 cannot swap at 6,
   and hence the last displacement in one of these arms must give
   input 2,4 or 5. lag_second at 180000 per case excludes five of six.
   W3 must move 26 at 7 and read it at 11 from 4.
4. W2[11] and E3[12] are 60. All of W3, W2 and E3 emit different
   first appearances at 7. Only W3 can use zero then, since a fresh
   read at zero fixes the same initial card. W2 cannot swap at 6,
   and E3 cannot displace 60 at 6 and read it at 7. E3 cannot
   displace it at 8 either since it just read it at 7 and it has
   advanced one step away from that input. The read at 7 itself
   cannot exchange. Hence at least one of W2 and E3 must displace
   60 with delay 2, since delay 3 is forbidden and without a move
   the two reads would be neighbors. Cross these two possibilities
   with the two W1 inputs. lag_third rules out all four at 250000
   conflicts each. Total excluded leaves = 7 + 3 + 5 + 4 = 19.

## Audit

lag_forward tracks only 29,52,69,75 directly forward through W1 [1,29),
E2 [1,28), W2 [1,7), E3 [1,9). Blocking all seven initial alternatives
and the five subdivisions of case 0 is UNSAT. lag_partition independently
tracks 26,29,60,74,46 through W1 [1,8), W2 and E3 [1,13), W3 [1,12).
It checks the W1 victim requirement when E3 alternatives are blocked,
the six 26 cases, and the two 60 cases given W3's displacement.
All three negations are UNSAT. These checks use physical slot evolution
without the fork, adjacency deductions or backward path code. They
verify coverage, not the 19 contradictions themselves.

The old backward-only coverage pilot lag_check_routes capped at 50000.
The unsplit lag_last run capped at 1200000, and both lag_unified runs
at 300000. None supplies an exclusion. The case results are solver
reports, not independently proof-checked SAT certificates.

Six generated fork controls were pinned for both native and chain.
lag_cert checks 12 further frequent-swap plants with initial cards,
inputs and actual events pinned, including a twice-displaced read.
These are preservation checks, not blind key recovery.

Run the lag_ scripts in this order with uv run --no-project --with
python-sat python -B from the repository root, prefixing each name
with experiments/lag_ and appending .py. Order is native, native_run,
last, chain, second, third, forward, partition, check_routes, unified,
cert, cert_verify. Output hashes in lag_cert_verify.json, plant key
hashes in lag_cert.json. The verifier checks the recorded case results.
No conclusion for raw 0 reset, different initial decks, multiple
triggers, an unguarded alphabet, or other swap partners.
