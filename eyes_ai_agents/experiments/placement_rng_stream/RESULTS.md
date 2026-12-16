# Direct placement-generator stream test

The direct carrier model uses Park-Miller 16807 modulo
2147483647 with binary64 bin scale 83*4.656612875e-10.
It discards only successive draws in the last emitted bin.
Every first-state bin contains about 25.9 million possible
states, all checked. The state is free independently per panel.

All nine panels fail by their fifth emitted eye with raw0
external. With raw0 included, six fail on the fifth eye and
three on the sixth. There are no surviving keys. The two
known-seed plants recover their seeds and complete streams.
The independent inverse search verifies the E1 counts at
the last surviving and first excluded lengths in both framings.

The placement code supplied the multiplier and scale constant.
The direct 83-bin mapping and repeat rejection are model
choices. This is an exclusion of that specified stream only.
Plaintext-selected skips, shuffled alphabets and other
uses of a generator are outside the model. The 1,036 corpus
cells were previously exposed and unchanged.
