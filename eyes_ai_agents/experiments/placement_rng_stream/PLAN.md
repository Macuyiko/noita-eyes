# Direct Park-Miller carrier stream

Test multiplier 16807 modulo 2147483647 and bin by the
binary64 scale 83*4.656612875e-10. Skip only draws equal to
the last emitted bin. Test both raw0 framings and arbitrary
initial state per panel. Exhaustively scan each first bin.
There are no plaintext ties. This tests direct draws, distinct
from N221's plaintext-selected skip ordinals. Two full-length
known-seed recovery controls precede the exposed target.
