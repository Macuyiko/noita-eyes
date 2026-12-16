# N2232. A sharp two-read context exception at 37 slots

Raw zero-based header-inclusive coordinates. All nine panels processed from raw 1
to end with one common reset. Headers excluded. All observations already seen.
Assume the five complete input alignments in branch_phase.windows, 154 pairs.
The stronger common-incoming-slot condition of N2230 is not imposed here.

## Machine

Read deck[h]. If the last input was 0 and h is 79 apply row -1. Otherwise
apply row h. Each row sends old slots to new slots. There are 37 legal input
slots H. Every row sends the emitted card outside H, including the override.
All inputs are used. Of 1027 reads, 997 rotate left one. The other 30 use
22 input-specific permutations and the override, giving 24 permutations
including rotation. W1[32:34) and E2[37:39) read (0,79). W1[62:64),
W1[92:94) and E2[72:74) read (73,79). The override fires exactly twice.
N2231 proves two is the minimum under these assumptions. Nothing establishes
minimality of the number of rows or the 30 nonrotations.

## Construction and checks

Use N2093 relative charts. Join starts and ends of corresponding transitions
under the 153 shared moves, identifying common ciphertext prefix states.
Cut the resulting graph into chains. Assign rotation to uncut edges.
In each chain a label read at offset t from input h occupies initial slot
h+t modulo 83. Intersect allowable initial slots across observations of
that label, match them injectively, and reserve one special input per cut
except the two transitions that share 79. Require each arriving cut's
emitted card to be outside H. The decks on both sides determine the cut row.

Exploratory search with lag_small.cpp, 2000 annealing restarts of 12000
proposals per layout specification. Initial 14 ordinary inputs with E2[37]
reserved as special left two missing placements. Revised 15 ordinary inputs
freed that predecessor, with its inequality checked during assembly. A near
fit from the second search worked after moving the W2 cut from 57 to 45.
This was an adaptive fit. No exclusion from search failure. The exact final
layout and seed are frozen in rebuild(). Run lag_small.py to regenerate
and compare to lag_small.json. Run lag_small_check.py for inverse decoding,
forward replay, 32 generated corpora including the override, and hashes.
The generated tests check implementation only.

## Why this leaves at least 2^423 distinct input tapes

Keep the initial chain fixed. In each other chain pair a used initial slot
with a completely unread slot, disjointly. Never touch special reads, the
predecessor of a read of 79, or an incoming guard location. At each read
of the used slot require that the replacement is still ordinary. Swapping
these initial slots and rotating them through the chain preserves the
ordinary motion. Recompute the cut permutations at the ends. Each cut
action has a single source and destination chain coordinate for all its
occurrences, so the coordinate changes compose on either side of one
shared row. The same change of slots applies to both sides of each tied
ordinary read. Only ordinary inputs change. The guard, overrides and all
154 ties survive any subset. This varies the special permutations, not
the nominal 37-slot alphabet, initial deck, or exceptional dates.

The audit finds 423 disjoint switches affecting 634 reads. Each changes
a nonempty disjoint set of positions. It checks every individual switch,
all together and 32 random subsets. The independent choices give a lower
bound on distinct indexed tapes, not meaningful texts or equally likely
keys. In the fitted example input 0 alone occurs 260 times. No language
claim, paperclip key, or unseen prediction follows.
