# N2156. The 13 crossing forces 49 under two self-inverse shuffles

Raw zero based, half-open. All data exposed. A retrospective test.
Different inputs read distinct fixed positions. Emit the card, then apply
the position permutation assigned to the input. Common reset at either
raw 0 or raw 1. In fact only an odd-length product relating the two entry
decks is needed. No card numbering, alphabet size or N2151 gap diversity
assumption. The ciphertext is observed. All input ties are hypotheses.

    relative       0   1   2   3   4
    E2[46,51)     13  64  29  49  64
    W1[71,76)     46  17  36  13  17
    guarded tie   H   S   .   H   .

H means the same read head, S only the same shuffle. The weak 60 ties
imply all three via W1 positions 41,42,44. The two gap inputs at offset
2 can differ. The cards at 1 and 4 coincide within each row.

## Two arbitrary involutions, structural no doubles

Each readable head's own shuffle sends that card outside the readable
set. Consider the return from 1 to 4. If the moves at 2 and 3 coincide
they cancel. The card would then still be outside, where move 1 sent it.
Thus 2 uses the opposite shuffle to 3. Since 3 uses the same head in
both rows, 2 uses the same shuffle across the two rows.

Consequently the three moves 0,1,2 agree between rows. There is a
single relabeling of the entry decks mapping both paired reads at 0 and
3. The starting times differ by 25, so this relabeling is conjugate to
an odd product of the two involutions. Inverses on the path back to
the common root cost one letter each. Cancel identical neighbors.
The remaining alternating odd word is a palindrome and self-inverse.

So 49 maps to 13 at offset 3, forcing 13 to map to 49 at offset 0.
W1[71] is 46. This uses only equality and inequality of labels.
It strengthens the N1889 contiguous-run test by bridging an untied input.

## Dropping the guard

Now require equal heads at offsets 0,1,3,4 as supplied by the weak ties.
Track the returning card from 1. Its slot immediately before move 2 and
immediately after move 2 must agree across the copies, by the common
heads and moves at 1 and 3. If the choices at 2 differ, both involutions
agree on that edge. Because each reverses its own edge, the card belongs
to a one- or two-slot component where both shuffles act identically.
This includes the head at 1 since the preceding move can be undone.
The head therefore reads the same label at every time of the same parity
within W1. But the weak ties also equate W1[42] and W1[72] as inputs,
and their labels are 48 and 17. Thus move 2 agrees, giving the same
contradiction as before. No PT alphabet bound or class balance needed.

## More than two rows on a transitive generalized dihedral action

The four tied heads also suffice without the guard if every odd product
of rows is self-inverse and the rows together act transitively. Indeed
any odd word conjugates each even word to its inverse, by squaring their
product. Consequently the even subgroup is abelian (inversion is then
an automorphism). Two rows agreeing at one position have an even quotient
fixing it. Conjugation by any word preserves or inverts this quotient,
so it fixes the whole orbit. Transitivity makes the rows identical.
Use the same return argument and odd-product contradiction. This includes
any number of reflections of a common odd prime circle with two distinct
axes. It does not cover three arbitrary involutions.

## Checks and boundaries

Run python -B experiments/odd_fork.py. With six slots, three readable,
all 76 involutions independently in each row and all binary selectors,
3072 guarded layouts give 43200 returning five-input words. Group by
the H,S,H premises, enumerate all odd relative actions and check every
crossing. 14688 nontrivial grouped crossings, no failure.

odd_fork_build.json stores local 83-card examples from odd_fork_build.py
(uv.exe run --no-project --with z3-solver python -B, ten seconds per job).
Direct physical replay checks the original observations after dropping
each H,S,H requirement separately, allowing unsafe pairs, allowing three
arbitrary involutions or changing relative parity. The last example
satisfies the guarded binary model with W1[71] changed to 49. Padding
uses pairs of identical moves to place the windows at their actual times
(except the even-parity control, shifted one step). Prefix outputs are
free. The unguarded example omits the extra W1[42] tie. One attempt to
drop offset 4 alone timed out and is ignored. The guarded proof does
not use offset 4 as a head tie. Hashes in odd_fork.json.
