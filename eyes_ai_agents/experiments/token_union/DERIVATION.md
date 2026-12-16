# N45 necessary constraints, exact scope and proof accounting

## From observed outputs to token patterns

Fix an initial top H. Every other initial raw card labels one reserve token b.
When the observed non-top card is selected, its token transfers to the old top;
the new top has no reserve token. This ownership change depends on the RAW
sequence and H, not the unknown reserve order q. All reserve slots advance1
after each output, so a token at initial slot q_b is selected at residue

```text
q_b + t mod82.
```

Physical selector rank is that residue+1, hence nonzero. The clock resets at
t=0for each panel, as specified. Since all panels share the initial deck and
active selector dictionary, every observed residue set O_bmust satisfy

```text
q_b + O_b subset U,   |U|<=26,   all q_b distinct in0..81.
```

Multiplicity is irrelevant to this cardinality condition; sets lose no needed
information. Counts are used only by the frozen subset-selection tie rule.
No language, letter map, supplied alignment or fitted N44q enters these sets.
The argument uses cyclic addition, not a prime-field assumption:82is composite.

A first output equal to Hrequires selector0, outside the frozen model. Such a
branch has a direct source-coordinate rejection. Adjacent body repeats would
also need selector0, but the canonical inputs/controls have none.

## Anchor gauge and selected subset

Subtracting q_anchor from every qand every active residue preserves every
membership statement and the reserve-cycle mechanics. Therefore the first
selected token can be fixed at position0without discarding a possible key.
It need not be raw label0or initial top H.

Any full solution restricts to an injective assignment on the eight selected
tokens, whose shifted union still has at most26elements. Consequently a complete
UNSATfor that small subset rules out the full key for that PARTICULARH. If the
subset is SAT, its unused positions can be assigned to the remaining tokens as
a permutation, but their additional pattern constraints may fail. It is NOTa
full-model compatibility witness, a recovered key or a plaintext prediction.

Every Hmust be refuted before a complete frozen-model exclusion follows.
Even one budget UNKNOWNor surviving necessary subset keeps the model UNKNOWN.

## Complete-state pruning and memoization

After assigning a fixed prefix of the selected rows, the remaining constraints
depend only on the next row, used positions and current union. Different prior
assignments with the same triple have the same possible continuations. Thus a
FULLYfailed triple can be memoized. An interrupted triple cannot be marked failed.

Used-position pruning enforces injectivity. Union cardinality can only grow,
so a partial union already larger than26cannot be repaired by future assignments.
Neither pruning step changes the model or substitutes a score for exactness.

The root consumes one position test. Every subsequent tried position consumes
one, even if already used or immediately union-pruned. The counter is checked
BEFOREeach test. Completing a proof/witness on the last allowed test is valid;
needing one more returns UNKNOWN_BUDGETand propagates interruption without
memoizing unproved parent states. Preflight checks limits0/1/7and a witness
that completes at exactly8tests, plus a one-test literal union contradiction.

## Independent validation

The producer represents sets as82bit integers and shifts by cyclic bit rotation.
The checker uses explicit residue sets, modular addition and inverse token
ownership. Its ascending-order traversal verifies every result, exact counter,
failed-state digest and ordered transcript. SATwitnesses also get direct union/
injectivity checks. Every UNSATis then independently enumerated in REVERSE
position order with its own failed-state cache. For a completely failed search
the reachable failed-state graph is the same; the ordered trace differs, but
the graph digest and full work counts agree. This is proof verification, not
extra selected key fits or a different target/control fitting budget.

The source prefix hash, selected patterns, ALLsupporting token occurrences,
scope/cap/subset/budget, full result and code are bound by SHA256. A hash alone
does not establish correctness; independent enumeration and the elementary
necessary-condition argument are both required.

Known-key positives check full physical/token mechanics, but their search gets
only the frozen pattern subset. Finding any legal subset assignment calibrates
this necessary test. It is deliberately not claimed as unknown full-deck or
character recovery. Raw controls retain the exact already-frozen N44context/
histogram/equality structure. Their outcomes are not discovery p-values.

N44's unsuccessful heuristic search remains unchanged and non-excluding. N45
can supply only its own explicitly scoped exact certificates; no outcome here
establishes the historical cipher, meaningful nine-panel text or a full solution.
