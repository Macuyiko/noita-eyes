# H3/H5 global symmetry requires at least84 observable states

Conditional on N604/N802/N804's finite minimal reversible global-perfect-
isomorphism model, and interpreting H3 and H5 as identical-input passages
inducing global A/B output actions, **all remaining state counts75..83 fail**.
Combined with the previous exclusions, at least84 distinguishable states are
required. This is not an observed state count or a decryption.

There is no H1/H2/stutter equality, alphabet cap, numeric label chart, common
reset or universal no-double premise. Finite ciphertext isomorphs alone do
not establish the two equal-input/global-action hypotheses or the global
all-word/all-start-state guarantee. General nonuniform machines and arbitrary
finite-pattern witnesses are outside this claim. Naugam's huge deck-state
space is not excluded.

## Bounded space and exact result

N802 forces at least23 output positions in one orbit and a point stabilizer
of size>=3. Thus m=n*h, n>=23,h>=3. The only arithmetically possible m in75..83
are75,78,81, with n25/26/27 and h3. The A/B-generated subgroup already needs
>=69 elements, so no proper subgroup of these orders can contain it.

The pinned GAP4.10.2/SmallGrp1.3 runtime exports all3/6/15 catalogue groups at
these three orders:24 groups total. Completeness is trusted to SmallGrp's
published classification, NOT independently reproved. Raw multiplication
tables and export/runtime provenance are retained; export exits0.

Enumerate all order3 subgroup conjugacy classes; normal stabilizers are
incompatible with AB fixing79 while moving13->31 in the same component.
For every nonnormal class construct the full coset action. A's observed
seven-vertex chain requires order>=7; B's four-vertex chain requires order>=4.
Enumerate A conjugacy representatives, F=AB order3 with a fixed point,
B=A^-1F, and <A,B>=G. Exhaust every coordinate of label77, then propagate
all component edges and injectivity. Arbitrary charts are allowed; the
component does not have to contain every observed ciphertext label.

There are38 nonnormal subgroup-action classes,10 eligible cases and788
generator pairs. **All21172 root-coordinate choices reject**, with explicit
forced-edge or injectivity-collision certificates. No UNKNOWN, timeout,
truncated enumeration or conditional post-evaluation filter. Producer
elapsed0.084s after export, versus120s budget. No other state orders were
silently substituted for the registered75/78/81 catalogue.

## Calibration and independent verification

Two fresh complete coset-action fixtures810000/1 use the first/last eligible
cases with seeded hidden charts and conjugated generators. Both fit through
the same complete per-group enumeration, giving104/324 compatibility
representatives without supplying the hidden chart/generators. These check
geometric fitting, not unique generating-key or whole-corpus plaintext recovery.

Independent audit PASS,0.571s: all24 group identities, inverses/Latin properties
and12,084,552 associativity triples; orders via permutation cycles, subgroup/
element conjugacy via separate generator-orbit walks, every candidate filter
and full coset action. Every rejected coordinate is forced by a checked path
from its root; its recorded conflict forbids all extensions. All source
charts/actions and compatibility witnesses are checked. The auditor shares
only hash-pinned N804 utility functions for raw maps, closure and permutation
orders; producer group construction and root propagation are independently
checked. The old N804 lower bound is an explicitly inherited prior result.

Full1036 sole-corpus cells loaded. Raw H3 E4[68:102)~W4[71:105), H5
W1[29:57)~E2[34:62) are used; one-cell-trimmed versions give the identical
tested component and stabilizer paths, not independent replications. All data
were exposed. There is no holdout/forecast/null p-value; map-preserving controls
would preserve the algebraic certificate. Coordinates raw zero-based,
header-inclusive, half-open; no cross-panel concatenation or PT crib.

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Catalogue SHA256:
abb1635eaf33a0f03d5cc6024a13b22b4147ba3e4c68ec73225e130ea5543cab.
Exact input/program/catalogue hashes are in result.json/audit.json; source
chart/generator key hashes in source_key_hashes.json (canonical sorted JSON).
This supplemental hash file was added after evaluation without changing or
rerunning the producer, fixtures or search. Audit can be rerun without Docker:
uv.exe run --no-project python -B experiments/catalogue_through83/check.py.

This closes the finite <=83-state question under the stated model. It is not
permission to expand catalogues indefinitely or an identification of the
historical mechanism, state count, key, language or message.
