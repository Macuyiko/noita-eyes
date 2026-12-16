# A small generator explaining83 and no adjacent doubles

Hypothesis: raw values are affine-coded states z=a*raw+b mod83. A plaintext
symbol selects one of28 fixed-point-free shifts k in S, with either
POST: z'=z^3+k mod83, or PRE: z'=(z+k)^3 mod83.
S is the complement of {x-x^3 mod83: x in F83}. Verify its size rather than
assuming it. Since cubing permutes F83, each operation is invertible; S also
prevents adjacent repeated states under either rule. This would explain the
range and no doubles with one compact encoder, but is not established.

Free parameters: all82 nonzero a, all83 b, both placements of k. Arbitrary
plaintext-symbol assignments to S (no English/Finnish/crib assumption). Budget:
exactly13612 numeric keys per dataset; no other exponent, modulus, ordering,
panel-specific key, or post-evaluation repair. Initial states/header meaning
remain free; test necessary transitions only inside full[1:n], i.e. current
positions i>=2. This includes no header->body transition and makes rejection
independent of how the first two cells were initialized.

Sole target: data/corpus.json full1036, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. Prefix ends floor(2*n/3)
per panel. Fit on transitions with current i in[2:prefix_end), freeze all keys
whose decoded k lie in S, evaluate survivors on current i in[prefix_end:n).
All target data already exposed; retrospective, not blind discovery.

Primary falsifier: at least one prefix transition has k outside S for each
candidate. Record the first violating source position for EVERY rejected key.
Secondary predeclared check: count distinct decoded k for every candidate on
the prefix. If all exceed28, even an unrestricted static28-selector alphabet
cannot fit this numeric family. This does not exclude nonlinear encodings of
the raw states, other base permutations, or other numerical constructions.

Recovery before actual fitting: two fresh shape-matched plants, one per rule,
generated with fixed a29,b11 and known random S symbols. Both true keys must
survive and predict every reserved selector; assess key identifiability up
to sign (a,b,k)->(-a,-b,-k), rather than assuming unique historical key.
If either fails, actual fitting is UNRUN. No language solver or ngram resource.

Control: global affine renaming raw->17*raw+9 mod83, preserving every literal
copy, equality pattern, panel length, count up to renaming, and no doubles.
Same complete search budget; key transport must give the same answers. This
is gauge invariance, NOT an independent negative/null or significance test.
A deliberately corrupted synthetic transition must reject its supplied key;
this is a damage check, not a general negative distribution.

Verify all83 states and all28 shifts with a second direct-integer encoder,
including inverse decoding and no fixed points. Bind source, plan, datasets,
keys, and output hashes. A compatible generator remains only a hypothesis;
no solution claim without actual meaningful plaintext and independent evidence.
