# N362: exact frame normalization preserves keys; full-size recovery still fails

Both fresh83-card source queries time out without a key. The frozen actual-
printable/control-letters jobs were left UNRUN_GATE, as specified before fits.
No source assignment, key, plaintext or language is recovered or excluded.
The new result is an exact symmetry reduction, not additional information
about the historical key or evidence that the solver now works at full size.

| Source | Chosen reference | Trie nodes | Assertions | Formula bytes | Native seconds | Result |
|---|---|---:|---:|---:|---:|---|
| fresh362001 | E4 | 56202 | 7087 | 927222 | 30.091 | UNKNOWN timeout |
| fresh362002 | W3 | 56217 | 7087 | 927222 | 30.078 | UNKNOWN timeout |

Each had the same30secondnative/120secondparent/1536MiBsampled-private limits
as N361. Parent times31.482/31.487seconds; both workers exited0and were reaped,
with no parent guard trigger. Sampled private peaks367394816/368054272bytes.
No retry, alternate reference, longer budget, changed source or new head rule
was tried. Fresh keys differ from N361, so timings are not a causal performance
comparison. All observed full-size outcomes remain UNKNOWN.

The finite-action model is unchanged: shared ordinary position permutations,
distinct input heads, and arbitrary independent initial decks. For source
text p0..pt absorb its first operation into panel frame Q_m=D0_m o P_p0.
All frames and all permutations were unknown in N361, retaining a common
position-label symmetry fixing the top slot0.

For any bijection h fixing0, transform

    P'_a = h o P_a o h^-1
    Q'_m = Q_m o h^-1
    D0'_m = D0_m o h^-1.

All ciphertexts and distinct-head constraints are preserved. Choose one
reference panel r and let u=its first bodyoutput. Necessarily Q_r(0)=u.
Let Sswap0and u. Choosing h=S o Q_r then gives h(0)=0and Q'_r=S. Thus one
reference frame can be fixed to that known swap WITHOUTmaking any other
panel frame equal to it or revealing any unknown physical ordering.

For a fixed reference this is exactly one representative per orbit of the
position-label group fixing0. The group has82!elements, and acts freely on
the complete reference frame: Q_r o h^-1=Q_r implies h=identity. This counts
physical complete keys, not arbitrary uninterpreted-function assignments on
the45unused7bitvalues. It is a coordinate normalization, not a new constraint
on ciphertext or an identification of the author's key. The plan's reference
to an inference concerns this normalization; it supplies no new key information.

The proof relies on the arbitrary-permutation family being closed under
conjugation. It must not be applied unchanged to a fixed literal numeric shuffle
or a restricted positional grammar without transporting that restriction too.
This is distinct from N212's supplied-cycle centralizer gauge. No claim about
the actual Eyes group or state space follows.

The reference rule was fixed in advance: the panel with most distinct observed
body labels, ties by canonical panel order. It selects a coordinate frame, not
a different source model. Only one reference was tried. The implementation
reuses the pinned N361builder verbatim and adds83equalities fixing that frame;
all original finite range/inverse/head and source-prefix equations remain.

Pre-fit exhaustive gauge calibration covered249704physical keys for two
head-distinct operations and two independent decks, fixed words A=abba/B=baab:

| Degree | Physical keys | Distinct normalized keys | Preimages per normalized key |
|---|---:|---:|---:|
| 2 | 8 | 8 | 1 |
| 3 | 864 | 432 | 2 |
| 4 | 248832 | 41472 | 6 |

Every transformed key produces identical ciphertext, and every multiplicity
is(n-1)!. The independent checker derives the inverse gauge first, reconstructs
permutations/decks by explicit relabeling, replays with inverse positions, and
reproduces all counts and byte-stream digests. All26previously exposed tiny
decision cases also agree with complete physical-key/frame enumeration, with
every SATkey replayed. These are mathematical/mechanics checks, not new data
or unknown-key success.

Two full-shape fresh keys use9distinctnonzeroheads, random remaining generator
entries and independent decks/input strings. Neither was coverage-conditioned,
replaced or supplied to the fitter. Their original and normalized known keys
give identical2054bodyoutputs. The fitter receives only source words, observed
outputs and the reference rule. Independent setup verification does not cure
the failure to return any unknown full-size key.

The independent checker additionally checks old-builder/runtime/code/plan
hashes, exact frozen source jobs, source/job/formula hashes, assertion counts,
trie counts via unique substrings, fresh guard probes and process receipts.
PASS. It imports the pinned independent N361physical replay helper, not the
solver builder. It does not certify native search branches or a full-size
negative. No full-size UNSATwas returned here.

Fullsole1036corpus retained; raw0external in this hypothesis and all1027body
cells constrained in admitted jobs. Actual frozen jobs are unrun. There is
no held-out prediction or ciphertext-source ranking; all target assignments
are preexposed. Raw coordinates are zero-based/header-inclusive/half-open,
bodyt=rawt+1; first source operation remains explicitly absorbed in Q.

Inputs SHA256:
dd27fbae705f25505a9b25a2be6f3514ec2757e1e7df8feb79ca6e071f3cb345.
Processes SHA256:
074aca7f77fd33edbfe120ac849f28ed8df927f470bd04f4f0a8bdbb424e4a28.
Checker SHA256:
89563b3ad0d61607e4e8b3f54a73e351dbff80686766fd8990c084cd04846744.
Known original/normalized keys, gauge maps, tiny certificates, exact formulas,
guards and terminal logs are retained. No returned unknown key exists to hash.

This exact normalization is valid, but it has not produced a practical solver.
No further unchanged solver time or reference/encoding variants are justified
by the82!factor alone. The original objective remains unsolved.

Commands:

    uv run --no-project --with z3-solver==4.15.3.0 python -X utf8 -B experiments/frame_gauge_action/prepare.py
    uv run --no-project --with z3-solver==4.15.3.0 python -X utf8 -B experiments/frame_gauge_action/driver.py
    uv run --no-project python -X utf8 -B experiments/frame_gauge_action/check.py
    uv run --no-project python -X utf8 -B verify.py
