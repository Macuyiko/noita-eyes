# Slot 82 right spacing and short repeats

For the tested left move and right reinsertion at slot 82,
universal no doubles is equivalent to all active clockwise
gaps being at least four. Relative to the chosen input,
the right move changes the cyclic segment (1,2,3) to
(3,1,2). Gap one allows a double immediately. Gap three
turns into one after a read, and gap two turns into three.
When every gap is at least four, that segment holds only
inactive cards for any read, so active sites stay fixed.
The exact capacity is floor(83/4)=20. This reproduces the
earlier exact counts of 38 pairs and 876 triples.

Restoring the original active right frame after a read
at r gives the left position drift. A token at offset
u from r moves by 42 for u=1, by one for 2<=u<=41,
and by two otherwise. A read token therefore advances
two positions immediately. For a lag-two repeat it must
advance two again to land at the next permitted active
site r+4. An ABAB output would require two such second
advances. The relevant offsets for the two moves are
opposites modulo 83, and active spacing places at least
one in 2..41, so both advances cannot occur.

The corpus has no ABAB body window. All five lag-two
and nine lag-three repeats are compatible with the short
transport constraints, both without input ties and under
the four full/trimmed policies. A literal deck audit
replays every reported local repeat. The plant verifies
the frame formula through 149 reads. The fit does not
enforce all longer repeats, inequality of unlike eyes,
or a full left permutation. Slot 82 therefore remains
open. The full corpus was previously exposed.
