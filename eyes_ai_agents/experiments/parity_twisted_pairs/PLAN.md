# N740: parity-coupled ordered-pair readout

Frozen2026-11-14 before native fitting. New, specific readout outside N739:
phi_p(a,b)=(p(a),p(b)) if p even, (p(b),p(a)) if p odd. It is a group action
because sign is additive and coordinate reversal commutes with relabeling.
This is not independent per-edge orientation or arbitrary hidden-state freedom.
One shuffle determines both relabeling and reversal. Ordinary ordered-pair
N739exclusion does not transfer to this different action.

Necessary representation only:68connected labels injected into72off-diagonal
ordered pairs of9cards. All four same hypothetical equal-input words, from full
1036sole corpus, raw0based/header-inclusive/half-open:
E2[40:71)~[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
Unmodeled remaining labels are not a truncated replacement corpus or known
plaintext; a fitted68chart is a necessary compatibility witness, not a cipher.

Exact parity: for each permutation count all inverted card-index pairs modulo2.
No free orientation bits. Stutter has8fixed outputs and a distinct3-label chain.
An even permutation fixes f(f-1)ordered outputs; an odd permutation in this
action fixes2t outputs, t=number of card transpositions. Odd9-card permutations
cannot have8fixed outputs (4transpositions would have even parity). Thus stutter
is even, fixes>=4cards, noninvolutive: only1^6+3 or1^4+5. Check all30cycle
partitions by literal action before using this complete stutter reduction.
Card-conjugacy and global coordinate reversal gauges remain valid.

Prototype:9-card deck plus its parity (derived, not extra independent key).
Input selects ordered nonpivot i!=j, emits pair at i,j reversed if deck odd,
cycles0<-i<-j<-0 then swaps positions1/2 (odd total). Diagonal input i emits
(card_i,card_i), swaps0/i then1/2 (even);2static aux inputs. Pair/diagonal
inputs cannot immediately repeat their output; aux inputs can. No universal
no-doubles claim. This supplies reversible/simple semantics, not an Eyes key.

Tests: full S3/S4group-action composition; inverse for all n4heads/inputcodes;
all30n9cycle types vs fixed-count formula;12n3full-map fixtures and all720chart
oracles each (some may coincide in outcomes);2fresh partial-map9card plants
740000/1with domains26/28/27/11, stutter8fixed+chain. These are geometry
controls, NOT full-history/unknown plaintext recovery or difficulty/null tests.
Truth available only for separate audit, no hints. If either full plant fails
chart recovery in120s, stop actual. Actual180s if admitted,16CP-SATworkers,
seed740,no hints,retries/parameter changes. Tiny1worker/10s.
Preserve search-progress log/presolve-to-search time/branches/conflicts.

Falsifier: exact nativeINFEASIBLE rules out this encoded necessary scope only
pending an independently checked certificate. UNKNOWN is not exclusion. SAT
must replay actual parity-coupled maps literally; compatibility is not historical
identification or full cipher key. All data exposed, no blind prediction or
language claim. Independent action/codec/constraint/log/hash audit and concise
ledger entry before reporting. Stop unchanged solver variants after failed gate.
