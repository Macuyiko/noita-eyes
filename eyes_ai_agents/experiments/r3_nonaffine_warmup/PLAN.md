# Short nonaffine warm-ups using the same trigger as the message

Start from deck 0 through 82, and use zero, one or two applications
of the trigger interleaved with any number of ordinary moves. For
nonzero stride, any run length is equivalent to one of 83 rotations.
Stride zero uses only the identity rotation. Test the same trigger
and ordinary stride in the messages. Include the exact SWAP01,
REV27, REV37, REV_TAIL, FARO82, MONGEAN and INV83 constructions
from N1048 and N1050, extending their formulas to all 83 strides.

Test both first-cell framings and width 42, including settings for
which adjacent doubles are only incidentally absent. All smaller
widths are covered. Load all nine panels, fail fast on E1 and
check every E1 survivor on the other panels. Count warm-up recipes
separately from distinct physical decks. Use no inferred plaintext
equalities.

Generate two full-shape controls with exactly two nonaffine trigger
steps in the hidden warm-up. Verify cold-start arithmetic, recover
the generating physical deck and rule using seven training panels,
and decode W4/E5 with that frozen key. Audit the target with separate
rotation enumeration and in-place literal card-state checking.
All target cells were previously exposed.
