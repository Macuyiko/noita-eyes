# One changed input per aligned passage does not rescue the additive model

Even allowing ONEchanged input in EACH of the three selected trace pairs cannot
make them jointly compatible with a single cyclic additive-feedback ordering.
All180nonredundant cases force q(a)=q(b) for distinct ciphertext labels. Exact
full-equation certificates independently verify every case. No key recovered.

This is a conditional exclusion of a particular cipher PLUS limited-input-
difference hypothesis. It does not establish what any plaintext says, whether
the real passages are identical, how many actual typos exist, or that general
GAK/XGAK/feedback ciphers are excluded. With more changed inputs, other hidden
state, non-additive updates or state-dependent input coding, this test says
nothing. No alphabet-size or language cap is imposed.

## Same cipher, relaxed equality premise

Model q(c_t)=q(c_(t-1))+s(p_t)mod83, q ANYbijection, s fixed per input. Each
paired trace has an arbitrary initial coordinate difference. Its first cell
is an entry state; the following L-1aligned inputs may differ at most once.
Thus d_j=q(b_j)-q(a_j) is constant or has one jump. This separately relaxes
N276a1's zero-difference premise; its original exact result remains unchanged.
First-symbol roles, panel resets, plaintext sources and ordinary-deck entry
assumptions are not borrowed. All named windows are interior raw coordinates:

| Trace | First interval | Second interval | Cells | Nonredundant cuts |
|---|---|---|---:|---:|
|H1|E2[39:71)|E2[74:106)|32|10|
|H2|E4[57:90)|E5[58:91)|33|9|
|H3|E4[68:102)|W4[71:105)|34|2|

A cut r means the sole changed input, if any, enters at rawstart+r in both
traces.0denotes no internal change, not an adopted special role for symbol0.
If the SAMEobserved pair(a,b) occurs on both sides of a proposed cut, its
coordinate difference is equal there, forcing left/right offsets equal.
That cut is then exactly equivalent to no cut. Removing these redundancies
reduces32*33*34=35904nominal choices to10*9*2=180, without discarding possible
bijective keys. A genuine offset jump cannot straddle such a repeated pair.

For each remaining case, the producer expresses qcoordinates by a spanning
forest and up to6offsets, then reduces cycle equations overF83. Two distinct
labels in one component with the same reduced coordinate form necessarily
collide under EVERY solution. All180cases have such a pair. The procedure
would retain a noncontradictory case as UNKNOWN, not assert an unknown-key
solution; there were none. The60second actual-analysis cap was not reached.

## Scope of checks

Before actual evaluation:12fresh83point known-qthree-pair fixtures with exactly
one changed nonzero input per trace survive. These are supplied-key mechanical
examples, not blind key recovery.32tiny degree5problems enumerate all120q
permutations for every reduced cut case; no physically compatible q is rejected.
An explicit fixed-segment q0=q1negative is detected. No source/key resampling.

Sixteen global raw-label bijections get the same complete cut/analysis budget,
preserving all counts/equality/copy/isomorph structure. Every result is again
rejected. These are exact invariance checks, not a null/p-value or independent
replications. The three observed windows also are not independent plaintext
replications; this is one JOINTconstraint test.

Independent check.py imports no producer and builds COMPLETElinear equations
on83qvariables plus offsets directly from source pairs, rather than using the
forest reduction. Sparse elimination finds an explicit row combination for
every reported q(a)-q(b)=0. A separate direct sum verifies those modular
certificates. All180proofs are retained in proofs.json. Their same coefficients
transport to and verify2880control cases against full renamed corpus windows.
Tiny bruteq outcomes, suppliedqsegment differences, cut redundancy, current
source coordinates and corpus/key/code/plan/result hashes also pass. The audit
does not assert an efficient complete solver for UNKNOWN finite-field cases.

All1036sole data/corpus.json cells loaded unchanged; only these99trace cells
per side constrain the model. Raw coordinates zero-based/header-inclusive/
half-open. All targets/windows previously exposed, with no withheld data or
semantic prediction. No language scorer, inferred character crib, initial
alphabet fitting, numerical key seeds, or stochastic optimizer was used.
No source repair, timeout, budget extension or post-result model change.

Result SHA256:a9950fb951daa69c0caca979e7616452c402704939be799f8d0c0fe43b160f71.
Proof SHA256:5e17f32c8f46b324a2e1fac7ac9a8546c0ac76406fc736debad3893d4d0a4718.
Exact input/key/code/plan hashes:result.json; independent receipt:check.json.
Run run.py then check.py using `uv.exe run --no-project python -X utf8 -B`.

Decision: the limited single-change explanation fails under this additive
model. At least one of the three aligned input words must differ in two or
more places IFthis cipher is correct. This is not a plaintext fact or a reason
to automatically increase the allowed edits and fit more parameters. No new
key or meaningful plaintext; overall puzzle remains unsolved.
