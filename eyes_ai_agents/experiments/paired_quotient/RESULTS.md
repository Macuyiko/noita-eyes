# Paired-eye mechanisms need more than cuts, reversals and face flips

Under the corrected main repeated-input/common-visible-action hypotheses,
any invariant two-eye pairing of the large orbit requires a nonidentity
card-position permutation fixing at least four cards. Adding full
gap-independent Caboose raises that requirement to five cards. Therefore
a paired-eye readout whose card positions change only through cyclic cuts
and reversals is excluded under these hypotheses, even with arbitrary
independent face flips, arbitrary initial card order and arbitrary pairing
of the eye labels. No input alphabet cap or language is assumed.

This is a restriction on the induced block action, not a rejection of the
general pair-preserving models shown compatible in N611. Those models can
rearrange cards much more freely. No historical mechanism is identified.

## Direct proof

The stutter correspondence E1[33:50]~W1[33:50], also with the entry omitted,
contains51->26->20 with three distinct labels. Among its fixed eyes,
eight lie in the68-eye component linked by the main relative maps:
13,19,21,42,44,47,49,70. With full Caboose,48 joins that component, giving
nine fixed eyes in a74-eye component. Raw cell pairs and explicit paths
connecting them to51 are saved in result.json.

If the stutter's induced card-position permutation were identity, every
eye would stay within its two-eye block. Its visible action would then be
a product of disjoint swaps and fixed points. It cannot contain the
observed three-distinct-eye chain. The card-position permutation is
therefore nonidentity. Each fixed eye belongs to a fixed card block, with
at most two fixed eyes per card. Eight fixed eyes force at least four
fixed cards; nine force at least five.

A nonidentity cyclic rotation fixes no card positions. A nonidentity
rotation or reversal of a cyclic order fixes at most two. Arbitrary
face flips can only reduce the number of fixed eyes on those fixed cards,
so they permit at most four fixed eyes in the nonidentity case. The
identity card-position case is already rejected by the three-eye chain.
This excludes both cyclic and dihedral card-position actions in the
paired component. More generally, any proposed quotient group must admit
a nonidentity element with at least four fixed blocks (five with full
Caboose). This statement alone does not constrain all other group elements.

The group premise matters. Fixed-position updates selected by input and
built from cuts/reversals and pairwise face flips stay in this group, as
do their relative histories after a common arbitrary relabeling. Arbitrary
state-dependent readouts or update choices that do not yield these common
relative actions are outside the proof. So are unpaired readouts, cross-card
swaps or insertions that generate a larger position group, and accidental
isomorphs with different underlying inputs.

## Equality-policy sensitivity

No Caboose hypothesis is needed for the main exclusion. Keeping the stutter
and any two of the other three main windows still puts at least six
stutter-fixed eyes in its connected component. Thus deleting any one of
those three window hypotheses does not repair the dihedral obstruction,
provided this component belongs to the paired-eye readout. This holds with
both entry conventions. Component sizes are46..57 for the trimmed cases.

Stutter plus E4/E5 alone or stutter plus E4/W4 alone already excludes a
cyclic quotient in that component, but not a dihedral quotient by this
certificate. Stutter alone and stutter plus E2 alone yield no fixed-eye
connection and are unresolved by this argument. All sixteen subsets/entry
cases, including these negative outcomes, are retained in subsets.json.
This does not decide which repeated-input hypotheses are true. If a model
has auxiliary non-paired orbits, the component must not silently be assigned
to the paired part. In an82-paired-plus-one-singleton model, the three-eye
chain cannot be the singleton, so that caveat cannot provide an escape.

## Calibration and audit

All1720 rotation/reflection position maps on2..41 cards obey the claimed
fixed-position bound. All7168 small signed maps (2..8 cards, every flip mask)
fail to combine five fixed eyes with a three-distinct-eye chain. Independent
ordered-pair-state enumeration reproduces these results. Positive boundary
examples on six/seven cards exhibit eight/ten fixed eyes, a four-cycle
containing a three-eye chain, and a transitive action after adding a cyclic
generator. Thus the general paired action can meet the numerical bounds;
the obstruction comes from restricting the position group.

All26 explicit N611 compatible completions have a nonidentity stutter
quotient and satisfy the fixed-block bounds. Their minimum observed fixed
block counts are six for main and nine for full. These are counts in
existing example completions, not optimized lower bounds. The independent
audit reconstructs raw maps, validates orbit paths, checks the signed-map
enumerations and checks quotient images as sets rather than using the
producer's block indices. Subset paths have a separate independent
edge-closure check. No key search or solver timeout is involved.

Commands: run.py, audit.py and subsets.py with standard-library uv Python.
Receipts contain exact input, code and plan hashes. Full1036 sole-corpus
symbols loaded and previously exposed. All positions are zero-based,
header-inclusive, half-open intervals; subset window numbering is0-based.
No plaintext, language, key or solution is established.
