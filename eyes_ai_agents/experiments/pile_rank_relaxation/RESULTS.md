# N664: routing-free two-pile rank obstruction

**Independently certified conditional exclusion, with no routing equations.**
The two-pile single-card front-insertion mechanism cannot satisfy the three
primary trimmed repeated-input hypotheses with shared initial membership,
even when each input may choose its destination arbitrarily. No parity gate,
alphabet limit, initial order or first-appearance feasibility bound is needed.
This proves a broader obstruction than the sixteen Boolean rules just tested.
The cipher remains unsolved; the input-word hypotheses are not established facts.

## Exact scope

Each input specifies a source pile, a rank in that pile, and a destination
pile. Emit the selected unique card and insert it at the destination front.
Only that card moves. The source/rank/destination may be assigned arbitrarily
per input; no particular formula or routing lookup is supplied. Repeated
inputs must make the same pile/rank/destination choices. Initial card-to-pile
membership is common across panels; within-pile initial orders may differ.

All1036 raw cells are retained starting at raw0. Hypothesize equal inputs only
at offsets1 onward of E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). Positions are raw zero-based,
header-inclusive and half-open. No other word, crib, key or language assumption.
Other framings are not certified by this experiment.

This covers fixed arbitrary destinations depending on bank/rank and, more
generally, fixed per-input destinations. It does not cover state-dependent
pile/rank/destination choices for the same input, other-card shuffles, a
different readout, different initial memberships or another word policy.
It does not exclude general GAK/XGAK or establish which hypothesis fails.

## The weaker model that already contradicts

Variables are83 initial pile bits and one post-output pile bit per cell:
1119 bits in total. A card's source pile at a later output is its last
post-output bit, or its initial bit at a panel's first appearance. There are
no constraints telling any output where to send its card.

The retained constraints are only:

1. Equal inputs select equal pre-output and post-output pile bits.
2. When both aligned cards have appeared before, their exact ranks agree.

If S and T are the distinct cards emitted since those cards' previous
appearances, and b is their common source pile, exact rank equality means

```text
sum(current pile bits over S) - sum(current pile bits over T)
    + (|S|-|T|)*b = |S|-|T|.
```

For bank1, ranks count1 bits; for bank0, they count0 bits. Every selected
card was previously put at a front, so recency gives its exact rank without
initial-order knowledge. Only38 aligned pairs need these integer equations.
The192 pre/post input-tie rows and38 explicit mod2 consequences give230
original XOR equations. No repeat-routing recurrence from N658 is retained.

The frozen N661 proof engine finds UNSAT in round1:179 XOR aliases and19
integer aliases. All19 integer aliases come from original rank equality9,
E2 raw65/100 (previous occurrences raw9/73). The final contradiction uses
original rank equality10, E2 raw68/103 (previous occurrences raw11/65).
Pairwise integer combinations were registered but not needed for those steps.

## Final checkable inequality

Write x[26] for card26's initial pile and z[t] for the post-output pile
of the card emitted at E2 raw t. After the certified equal/opposite
substitutions, the final rank equality becomes:

```text
28*x[26] - z[66] - z[68] - z[69] - z[70] - z[71] - z[72] = 11.
```

If x[26]=0, the left side lies in[-6,0]. If x[26]=1, it lies in[22,28].
Neither interval contains11. Equivalently, after centering bits as signs,
one coefficient has magnitude28 and the rest total only6. This is a literal
arithmetic contradiction, not an uncertified native solver status.

## Verification and controls

The recognizer is unchanged from N661: at most20 rounds, original integer
equations and their pairwise sums/differences, exact XOR reduction and
centered integer dominance/saturation. It is incomplete; STALLED/LIMIT would
not mean satisfiable. A separately planned60-second/16-worker native fallback
was available only if the recognizer stalled. The proof succeeded, so neither
the native source nor native target fallback was invoked. The false native
admission flag in result.json therefore denotes an unnecessary fallback,
not a failed positive gate.

All six previously exposed N662 full-length physical sources are used as
invariant controls. Their true trajectories satisfy every original and derived
constraint. They are not fresh recovery controls or statistical nulls. This
experiment does not claim key recovery, prediction or significance.

The independent audit imports no producer. It rebuilds initial/post variable
identities and pre/post tie rows from direct occurrence scans, reconstructs
all38 integer recency equations from the sole analysis corpus, and verifies
every proof step through the independent N661 checker. Exact combinations
of prior XOR rows justify the179 aliases; literal integer sign-bound saturation
justifies the19 additional aliases. The final28-versus6 contradiction and all
six positive truth assignments pass. The audit confirms that no routing
equations were accidentally retained. All code/input/source/engine hashes pass.

All target data were already exposed and all1036 symbols loaded. No native
solver is used to obtain or verify the contradiction. No physical target key,
plaintext, language or historical construction is identified.

## Consequence for the previous branch

N662 certified the affine routing half and N663 supplied only a native
negative for the nonlinear half. This weaker contradiction now independently
covers both: Boolean gate details were unnecessary. It also prevents endlessly
changing destination tables within this same two-pile/front-insertion scope.
Changing the actual move, reset, readout or repeated-input interpretation is a
different question; an arbitrary routing-table fit is not warranted here.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pile_rank_relaxation/run.py
uv.exe run --no-project python -B experiments/pile_rank_relaxation/audit.py
```

The producer imports the frozen encoder/proof module, whose environment includes
ORtools; the selected proof path invokes no solver. Independent verification
uses Python's standard library only.

Receipt SHA256:
aa8f222159f7dae823c75c581b1c8ea1907d7dfa31ee633e02a626eac9e9bc5f.
Independent audit SHA256:
d507f1e7193229faa552eb4f3dba6fb06798638137499a9c200f69d401e21f5b.
Exact corpus, source/control, engine, plan/code and proof hashes are recorded
in the JSON artifacts.
