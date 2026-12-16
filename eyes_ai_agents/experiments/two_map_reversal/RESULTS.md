# Two strong maps violate the counter-reversal identity

**Exact conditional exclusion, no key or plaintext.** The observed partial maps

    A: E4[68:102) -> W4[71:105)
    B: W1[29:57) -> E2[34:62)

cannot extend to permutations satisfying `B A B^-1 = A^-1`. Here a product
of maps uses ordinary function composition. All1036solecorpus cells are loaded;
coordinates zero-based/header-inclusive/half-open. No language, input alphabet
cap, first-symbol/reset semantics, stutter, E2 self-repeat or E4/E5 tie is used.

## A four-edge certificate

The inversion relation implies `A o B = B o A^-1`. Raw edges give:

| Map edge | First occurrence in the two windows |
|---|---|
| A(26)=21 | E4[90] -> W4[93] |
| B(26)=16 | W1[34] -> E2[39] |
| B(21)=40 | W1[30] -> E2[35] |
| A(40)=67 | E4[84] -> W4[87] |

Therefore:

    B(A^-1(21)) = B(26) = 16
    A(B(21))    = A(40) = 67

Distinct raw labels16and67 cannot coincide. Unknown map entries, extra unseen
symbols, multiple orbits and arbitrary permutation orders cannot repair this
identity. The raw observations alone do not assert the inversion law or identify
the two maps as global actions of the historical cipher.

## Why the simple reversal families fail under shared action premises

Known directed chains are:

    A: 33 -> 77 -> 79 -> 63 -> 31 -> 69 -> 17
    B: 20 -> 19 -> 49 -> 31

A permutation completion of A has a point-cycle of length at least7; B has one
of length at least4. The earlier observed commutation square is also checked:

    A(B^-1(63)) = 60
    B^-1(A(63)) = 49

Now consider an abstract group action with an abelian subgroup C of index2.
If every element outside C has order2, both A and B must come from C because
their observed chains prohibit involutions. They would commute, contradiction.
This covers the usual abelian-counter/one-reversal-bit action (generalized
dihedral form), conditional on global output-map actions.

If instead every outside element has order4 and conjugates C by inversion,
A must be in C; B cannot also be in C because the observed maps do not commute.
Thus B is outside and must invert A. The new four-edge certificate rules this
out as well. This includes the usual generalized dicyclic form under exactly
those defining assumptions. No classification of all small groups is used.

The scope is coherent global output permutations associated with the two
alignments. A generic finite-state encoder need not admit such maps. An
arbitrary many-to-one projection from hidden counter states, accidental local
isomorphs, time-dependent output charts, or false equal-input interpretations
can escape these premises. N585's noninjective hidden-state counter bounds are
not replaced by this result. It is not an exclusion of every device containing
a counter or reversal operation, nor a consequence of equal plaintext alone.

## Search and independent checks

The registered finite budget was1457freely reduced words through length6 on
A,A^-1,B,B^-1, with paths stopped at every unknown edge. The actual certificate
appeared at length2 (211completed paths before the deterministic stop). No
extension or missing-edge imputation was used. Words normalize to A^m B^n in
the group defined by BA=A^-1B, with unrestricted integer m,n.

Four full finite reversing actions of sizes16,20,28,44 pass all1457words;
their A orders are8,10,14,22 and their B order is4, so these are genuinely
noncommuting positive examples. Four seeded arbitrary permutation controls
yield contradictions under the same bounded algorithm. These are algebraic
mechanics controls, not matched nulls, independent target supports or a
statistical significance test. No unknown key recovery is attempted.

check.py imports no producer. It replays raw paths/coordinates, checks longest
chains and the commutation square, and checks word equality using a separate
faithful integer affine-matrix representation:

    A(x,y) = (x+1,y)
    B(x,y) = (-x,y+1)

Its matrices represent A^mB^n as ((-1)^n*x+m,y+n); the normal form is faithful.
It checks the positive actions' inversion/fourth-power identities literally,
their full path counts, and all negative certificates. audit.json PASS.
Exact corpus/plan/code/result/checker and source-action hashes are retained.
All target data exposed, no unseen evaluation split, historical key, language
or solution claim. Old workspace unused.
