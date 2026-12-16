# Top-card exceptions do not rescue the move-to-front face readout

All eight tested nonconstant top-versus-moved orientation schedules are
excluded for a41-two-faced-card-plus-one-auxiliary readout. This includes
"flip only when moved to the front" and "flip only when already on top,"
with or without a global flip and with either auxiliary flip policy.
Every auxiliary-eye assignment fails for payload starts raw0, raw1 and
raw2. The result uses no plaintext ties, language model or alphabet cap.

Together with N619's eight constant schedules, this excludes all16
orientation schedules defined by fixed bits for (1) the extra selected
flip at rank0, (2) the extra selected flip at nonzero rank, (3) global
ordinary-step flipping and (4) auxiliary all-card flipping. This is a
finite family, not all position-dependent orientation mechanisms.

## Model and exact test

An ordinary step reads the current front face of the selected card, applies
global flip g and an additional selected flip f0 at rank0 or f1 otherwise,
and moves the selected card to the front. An auxiliary output J does not
change card positions and flips all cards by A. The two new cases have
f0!=f1; f0=f1 is already covered by N619. Initial order, orientation and
face pairing may be arbitrary. Fixed-rank move-to-front versions have
invertible position updates and preserve isomorphism for repeated input
words. Neither those word identities nor a known initial top are assumed
in the exclusion.

After each ordinary step, the top card is the card just emitted. For a
candidate pair x,y emitted at consecutive projected positions i<j, let p
be the last ordinary eye before i. If p is x or y, the selection at i was
rank0; otherwise it was nonzero. Thus the selected flip at i is known
without a guessed deck. If p does not yet exist, that first transition
is deliberately unconstrained and cannot supply a rejecting witness.

If k auxiliary outputs occur in[i:j), the required face change is

```
(g*(j-i-k) + A*k + (f0 if p belongs to{x,y} else f1)) mod2.
```

For every configuration, an ordinary eye is found with no possible mate.
All81 partner rejections have literal raw witnesses: two consecutive
emissions of the proposed card, their preceding ordinary eye, the exact
auxiliary count and the violated orientation equation. This certifies
that the82 ordinary symbols cannot all be assigned two-face cards.
If no such eye were found the outcome would have been UNRESOLVED, not
an automatically accepted key or an exclusion from a different test.

The top-card argument requires only that ordinary emissions put the
selected card on top and that auxiliary steps do not replace that top
card. Arbitrary rearrangements of the other cards do not affect it.
All unselected orientation changes must remain the stipulated global bit;
independent position- or input-dependent flips are outside the model.

## Calibration and independent audit

Two fresh full-shape physical examples for each new schedule give16
plants. All generating face pairs satisfy the condition at every framing.
The independent standard-library audit regenerates each key and all
move/marker choices, decodes ranks from known physical states, checks
the top-card identity, and reverses every step to restore the initial
deck and all orientations. It also checks54 exhaustive tiny top-identity
cases. This is a necessary-condition test, not unknown-key recovery.

The producer uses accumulated phase arrays and tracked previous output.
The audit independently counts auxiliary symbols in raw intervals and
searches backward for the previous ordinary eye. It verifies322704 new
partner-failure witnesses across1992 actual and1992 equally searched
global-relabel configurations, including unknown-initial-top handling.
The relabeling is a gauge/invariance check, not an independent statistical
negative. N619's constant-schedule audit and source hashes are retained
unchanged for the combined16-rule conclusion.

No observed isomorph is interpreted as repeated plaintext in this test.
All1036 symbols are loaded from the sole data/corpus.json and were already
exposed. Positions are zero-based, header-inclusive; [i:j) counts updates
after the first emission and before the second. Explicit payload starts
are0/1/2. There is no heldout prediction, recovered plaintext, language,
historical key or solution.

Commands: run.py and audit.py with standard-library uv Python. Exact hashes
and all witnesses are in result.json and audit.json. Packet turnover and
other rank-dependent subset flips are not ruled out by this result.
