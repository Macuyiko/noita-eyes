# Sparse cyclic shifts with 37 inputs

The fixed set of 37 nonconsecutive residues supports all four
keys. Both full keys independently replay all 1,009 encoded eyes
after the raw[1:3) warmup and satisfy all 153 generating ties.
Each of the 83 middle eyes has one 82-entry permutation, for
6,806 lookup entries per key. Together with the fixed shifts this
makes every input reversible, each state locally decodable, and
adjacent doubles impossible. Raw0 is external.

The frozen trimmed keys satisfy 19/66 and 21/66 omitted generating
ties for gaps 11 and 12. None is forced just by the modular
equalities for shared output slots and training ties, as checked
after the fit. Full permutation constraints and solver selection
can still bias the result. There is no matched control here, the
ties share cells, and the same ciphertext was used in the fit.
These scores do not establish that the omitted input equalities
are real or that the recovered keys encode language.

The 15-second recovery gate passed on one full-shape synthetic
case. All actual solves terminated within the gate. The separate
audit checks the planted and recovered keys, each full block,
every decoded shift and the literal replay. The sole actual
corpus is the previously exposed 1,036 cells. Coordinates are
zero-based and header-inclusive.
